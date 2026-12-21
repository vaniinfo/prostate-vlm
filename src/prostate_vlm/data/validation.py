"""Data quality assurance (QA) for examination records and their images.

Two levels:

* :func:`qa_record` -- header/contract checks, no voxel data (fast).
* :func:`qa_exam_images` -- loads voxels: intensity distributions, masks,
  duplicate hashes, residual misalignment between sequences.

Each problem is a :class:`QAIssue` with a severity:

* ``error``   -- the exam cannot be used as is (unreadable file, missing T2W ...)
* ``warning`` -- usable, but needs a look (misalignment > threshold, mask problem ...)
* ``info``    -- noteworthy property (oblique acquisition, optional sequence missing)

Thresholds live in :class:`QAThresholds` and are written into every report.
"""

from __future__ import annotations

import logging
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np

from prostate_vlm.data import sequences as seqs
from prostate_vlm.data.contract import ExamRecord

logger = logging.getLogger(__name__)


@dataclass
class QAThresholds:
    min_size_xy: int = 64
    min_slices: int = 8
    max_inplane_spacing_mm: float = 2.5  # ADC/DWI often ~1.5-2 mm
    min_inplane_spacing_mm: float = 0.1
    max_slice_spacing_mm: float = 6.0
    max_oblique_deg: float = 20.0
    min_fov_overlap: float = 0.5  # fraction of T2W grid covered by HBV/ADC
    max_shift_mm: float = 5.0  # residual rigid misalignment in the gland region
    adc_plausible_median: tuple[float, float] = (400.0, 2500.0)  # gland, 1e-6 mm^2/s
    max_lesion_outside_gland: float = 0.5  # fraction of lesion voxels outside the gland mask
    min_lesion_voxels: int = 5
    max_constant_fraction: float = 0.95  # fraction of voxels equal to the mode


@dataclass
class QAIssue:
    exam_key: str
    check: str
    severity: str  # error | warning | info
    detail: str


@dataclass
class ExamQA:
    exam_key: str
    issues: list[QAIssue] = field(default_factory=list)
    metrics: dict[str, Any] = field(default_factory=dict)
    content_hashes: dict[str, str] = field(default_factory=dict)

    def add(self, check: str, severity: str, detail: str) -> None:
        self.issues.append(QAIssue(self.exam_key, check, severity, detail))

    @property
    def worst(self) -> str:
        sev = {i.severity for i in self.issues}
        return "error" if "error" in sev else "warning" if "warning" in sev else "ok"


def qa_record(rec: ExamRecord, th: QAThresholds | None = None) -> ExamQA:
    """Header-level checks on one record."""
    th = th or QAThresholds()
    qa = ExamQA(rec.key)
    for problem in rec.validate():
        qa.add("contract", "error", problem)
    for flag in rec.qa_flags:
        if flag.startswith(("unreadable", "not_in_marksheet", "no_t2w")):
            sev = "error"
        elif flag.startswith("acquisition:"):
            sev = "info"  # protocol subgroup, reported separately
        else:
            sev = "warning"
        qa.add("record_flag", sev, flag)

    for m in rec.missing_sequences:
        qa.add("missing_sequence", "error" if m == seqs.T2W else "warning", m)

    orientations = {}
    for name, s in rec.sequences.items():
        if s.readable is False:
            qa.add("corrupted_file", "error", f"{name}: {s.error}")
            continue
        if s.size_xyz is None:
            continue
        x, y, z = s.size_xyz
        if min(x, y) < th.min_size_xy or z < th.min_slices:
            qa.add("invalid_dimensions", "warning", f"{name}: size {s.size_xyz}")
        sx, sy, sz = s.spacing_xyz
        if not (
            th.min_inplane_spacing_mm <= min(sx, sy) and max(sx, sy) <= th.max_inplane_spacing_mm
        ):
            qa.add("voxel_spacing", "warning", f"{name}: in-plane spacing {sx:g}x{sy:g} mm")
        if not 0 < sz <= th.max_slice_spacing_mm:
            qa.add("voxel_spacing", "warning", f"{name}: slice spacing {sz:g} mm")
        if s.oblique_deg is not None and s.oblique_deg > th.max_oblique_deg:
            qa.add("oblique_acquisition", "info", f"{name}: {s.oblique_deg:.1f} deg")
        if name in seqs.BPMRI:
            orientations[name] = s.orientation
    if len(set(orientations.values())) > 1:
        qa.add("inconsistent_orientation", "info", str(orientations))

    for ann in rec.annotations:
        if (
            ann.kind == "lesion_mask"
            and ann.reference_sequence == "T2W"
            and ann.matches_reference_grid is False
        ):
            qa.add("annotation_grid_mismatch", "warning", f"{ann.source}: size {ann.size_xyz}")
    return qa


def _intensity_metrics(arr: np.ndarray) -> dict[str, float]:
    finite = np.isfinite(arr)
    vals = arr[finite].astype(np.float64)
    p = np.percentile(vals, [1, 50, 99]) if vals.size else [np.nan] * 3
    uniq, counts = np.unique(vals[:: max(1, vals.size // 200_000)], return_counts=True)
    return {
        "nonfinite_fraction": float(1 - finite.mean()),
        "p01": float(p[0]),
        "median": float(p[1]),
        "p99": float(p[2]),
        "min": float(vals.min()) if vals.size else float("nan"),
        "max": float(vals.max()) if vals.size else float("nan"),
        "negative_fraction": float((vals < 0).mean()) if vals.size else 0.0,
        "mode_fraction": float(counts.max() / counts.sum()) if counts.size else 1.0,
    }


def qa_exam_images(
    rec: ExamRecord,
    raw_root: str | Path,
    th: QAThresholds | None = None,
    alignment: bool = True,
    gland_source: str | None = None,
) -> ExamQA:
    """Voxel-level checks. Loads every sequence and annotation of the exam.

    ``raw_root`` is the directory record paths are relative to. ``gland_source``
    selects the gland mask by substring of its source (default: first one).
    """
    from prostate_vlm.data import io
    from prostate_vlm.data import preprocessing as pp

    th = th or QAThresholds()
    raw_root = Path(raw_root)
    qa = qa_record(rec, th)
    images = {}
    for name, s in rec.sequences.items():
        try:
            img = io.read_image(raw_root / s.path)
        except Exception as exc:
            qa.add("corrupted_file", "error", f"{name}: {type(exc).__name__}: {exc}")
            continue
        images[name] = img
        arr = io.to_array(img)
        qa.content_hashes[name] = io.array_sha256(arr)
        m = _intensity_metrics(arr)
        qa.metrics[f"intensity_{name}"] = m
        if m["nonfinite_fraction"] > 0:
            qa.add("intensity", "error", f"{name}: {m['nonfinite_fraction']:.2%} non-finite voxels")
        if m["mode_fraction"] > th.max_constant_fraction:
            qa.add(
                "intensity", "warning", f"{name}: {m['mode_fraction']:.0%} voxels share one value"
            )
        if m["p99"] <= m["p01"]:
            qa.add("intensity", "error", f"{name}: no intensity range (p1 == p99)")
        if name == seqs.ADC:
            qa.metrics["adc_zero_fraction"] = round(float((arr == 0).mean()), 3)
            if m["negative_fraction"] > 0.01:
                qa.add("intensity", "warning", f"ADC {m['negative_fraction']:.1%} negative voxels")

    t2w = images.get(seqs.T2W)
    gland = lesion = None
    for ann in rec.annotations:
        path = raw_root / ann.path
        try:
            mimg = io.read_image(path)
        except Exception as exc:
            qa.add("corrupted_file", "error", f"{ann.source}: {type(exc).__name__}")
            continue
        marr = io.to_array(mimg)
        if not np.issubdtype(marr.dtype, np.integer) and not np.all(marr == np.round(marr)):
            qa.add("invalid_mask", "warning", f"{ann.source}: non-integer values")
        values = sorted(int(v) for v in np.unique(marr))
        qa.metrics.setdefault("mask_values", {})[ann.source] = values
        if (
            ann.kind == "gland_mask"
            and gland is None
            and (gland_source is None or gland_source in ann.source)
        ):
            gland = mimg
            if not marr.any():
                qa.add("empty_mask", "warning", f"{ann.source}: empty gland mask")
            elif t2w is not None:
                # gland volume as a plausibility check (ml)
                vol = float(marr.astype(bool).sum() * np.prod(mimg.GetSpacing()) / 1000)
                qa.metrics["gland_volume_ml"] = round(vol, 1)
        if ann.kind == "lesion_mask" and ann.origin == "human_expert" and lesion is None:
            lesion = mimg
            # only meaningful when the mask marks pathology-confirmed csPCa
            if marr.any() and rec.case_cspca is False and "ISUP" in ann.label_semantics:
                qa.add(
                    "image_annotation_mismatch",
                    "warning",
                    "non-empty lesion mask in csPCa-negative exam",
                )
            small = [ml for ml in rec.mask_lesions if ml.n_voxels < th.min_lesion_voxels]
            if small:
                qa.add(
                    "invalid_mask",
                    "warning",
                    f"{len(small)} lesion component(s) < {th.min_lesion_voxels} voxels",
                )
            if t2w is not None:
                overlap = pp.fov_overlap(mimg, t2w)
                if overlap < 0.99:
                    qa.add(
                        "image_annotation_mismatch",
                        "warning",
                        f"lesion-mask grid covers only {overlap:.0%} of the T2W field of view"
                        " (geometry mismatch)",
                    )

    if gland is not None and seqs.ADC in images:
        # ADC plausibility inside the gland (background is often zero-filled)
        adc_img = images[seqs.ADC]
        g_adc = io.to_array(pp.resample_to_reference(gland, adc_img, "nearest", 0)) > 0
        if g_adc.any():
            vals = io.to_array(adc_img)[g_adc].astype(float)
            med = float(np.median(vals))
            qa.metrics["adc_gland_median"] = med
            qa.metrics["adc_gland_zero_fraction"] = round(float((vals == 0).mean()), 3)
            lo, hi = th.adc_plausible_median
            if not lo <= med <= hi:
                qa.add("intensity", "warning", f"ADC gland median {med:.0f} outside [{lo}, {hi}]")
            if (vals == 0).mean() > 0.05:
                qa.add("intensity", "warning", f"ADC {(vals == 0).mean():.0%} zero voxels in gland")

    if gland is not None and lesion is not None and t2w is not None:
        g = io.to_array(pp.resample_to_reference(gland, t2w, "nearest", 0)) > 0
        les = io.to_array(pp.resample_to_reference(lesion, t2w, "nearest", 0)) > 0
        if les.any():
            outside = float((les & ~g).sum() / les.sum())
            qa.metrics["lesion_outside_gland"] = round(outside, 3)
            if outside > th.max_lesion_outside_gland:
                qa.add(
                    "image_annotation_mismatch",
                    "warning",
                    f"{outside:.0%} of lesion voxels outside the gland mask",
                )

    if t2w is not None:
        region = None
        if gland is not None:
            import SimpleITK as sitk

            g_t2 = pp.resample_to_reference(gland, t2w, "nearest", 0)
            if io.to_array(g_t2).any():
                radius = [max(1, round(10.0 / s)) for s in t2w.GetSpacing()]
                region = sitk.BinaryDilate(sitk.Cast(g_t2 > 0, sitk.sitkUInt8), radius)
        for name in (seqs.HBV, seqs.ADC):
            if name not in images:
                continue
            ov = pp.fov_overlap(images[name], t2w)
            qa.metrics[f"fov_overlap_{name}"] = round(ov, 3)
            if ov < th.min_fov_overlap:
                qa.add("spatial_alignment", "warning", f"{name} covers {ov:.0%} of T2W grid")
            if alignment:
                res = pp.estimate_misalignment(t2w, images[name], region, "T2W", name)
                qa.metrics[f"alignment_{name}"] = asdict(res)
                if not res.reliable:
                    qa.add("spatial_alignment", "info", f"{name}: estimate unreliable ({res.note})")
                elif res.shift_mm > th.max_shift_mm:
                    qa.add(
                        "spatial_alignment",
                        "warning",
                        f"{name}: estimated shift {res.shift_mm:.1f} mm vs T2W",
                    )
    return qa


def find_duplicates(content_hashes: dict[str, dict[str, str]]) -> list[list[str]]:
    """Groups of ``exam_key/sequence`` with identical voxel content."""
    owner: dict[str, list[str]] = defaultdict(list)
    for exam, by_seq in content_hashes.items():
        for seq, h in by_seq.items():
            owner[h].append(f"{exam}/{seq}")
    return [sorted(v) for v in owner.values() if len(v) > 1]


def summarize(qas: list[ExamQA], th: QAThresholds | None = None) -> dict[str, Any]:
    """Aggregate QA results (counts only; safe to publish)."""
    th = th or QAThresholds()
    by_check: Counter = Counter()
    by_sev: Counter = Counter()
    for q in qas:
        for i in q.issues:
            by_check[(i.check, i.severity)] += 1
            by_sev[i.severity] += 1
    worst = Counter(q.worst for q in qas)
    dups = find_duplicates({q.exam_key: q.content_hashes for q in qas if q.content_hashes})
    shifts = defaultdict(list)
    unreliable: Counter = Counter()
    for q in qas:
        for seq in (seqs.HBV, seqs.ADC):
            a = q.metrics.get(f"alignment_{seq}")
            if a and a.get("shift_mm") is not None and a.get("reliable"):
                shifts[seq].append(a["shift_mm"])
            elif a:
                unreliable[seq] += 1
    align = {
        seq: {
            "n": len(v),
            "median_mm": round(float(np.median(v)), 2),
            "p90_mm": round(float(np.percentile(v, 90)), 2),
            "max_mm": round(float(np.max(v)), 2),
            "n_over_threshold": int(sum(x > th.max_shift_mm for x in v)),
            "n_unreliable_excluded": int(unreliable[seq]),
        }
        for seq, v in shifts.items()
        if v
    }
    return {
        "n_exams": len(qas),
        "exam_status": dict(worst),
        "issues_by_severity": dict(by_sev),
        "issues_by_check": {f"{c} ({s})": n for (c, s), n in sorted(by_check.items())},
        "duplicate_groups": len(dups),
        "alignment": align,
        "thresholds": asdict(th),
    }
