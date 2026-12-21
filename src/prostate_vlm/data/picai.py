"""PI-CAI public dataset adapter -> :class:`~prostate_vlm.data.contract.ExamRecord`.

Sources (verified 2026-12-21):

* Images: Zenodo record 6624726 (v2.0, CC BY-NC 4.0), five fold zips. Layout
  ``<images_root>/<patient_id>/<patient_id>_<study_id>_<seq>.mha`` with
  ``seq`` in {t2w, hbv, adc, sag, cor}.
* Labels: ``github.com/DIAGNijmegen/picai_labels``. Clinical table
  ``clinical_information/marksheet.csv``; csPCa lesion masks
  (``human_expert/resampled`` on the T2W grid for 1,295 cases,
  ``human_expert/Pooch25`` for 205 positive cases, AI masks ``AI/Bosma22a``);
  AI-derived gland (Bosma22b, Guerbet23) and zonal (HeviAI23, Yuan23) masks.

Facts checked against the marksheet itself (see docs/DATASETS_PHASE2.md):

* ``lesion_ISUP`` omits lesions whose ``lesion_GS`` is ``N/A``; ISUP values
  therefore align with the non-``N/A`` Gleason entries *in order* (true for
  all 1,500 rows; re-checked per row here, mismatches are flagged).
* An empty ``histopath_type`` means no tissue was sampled: the exam is a
  negative MRI study (all such rows have max PI-RADS <= 2).
"""

from __future__ import annotations

import csv
import logging
from collections.abc import Iterable
from pathlib import Path

import numpy as np

from prostate_vlm.data import sequences as seqs
from prostate_vlm.data.contract import (
    AnnotationRecord,
    ClinicalLesion,
    ExamRecord,
    MaskLesion,
    SequenceRecord,
)

logger = logging.getLogger(__name__)

DATASET = "picai"
CSPCA_DEFINITION = (
    "PI-CAI: ISUP >= 2 on histopathology; negatives are ISUP <= 1 on histopathology "
    "or PI-RADS <= 2 on MRI without histopathology (no follow-up)"
)

# Lesion-mask sources in order of preference, with their voxel-value semantics
# (picai_labels README, "Label Mapping of csPCa Annotations").
LESION_MASK_SOURCES = [
    (
        "csPCa_lesion_delineations/human_expert/resampled",
        "human_expert",
        "0 = background or ISUP<=1; 2-5 = ISUP grade group of the lesion",
        "T2W",
    ),
    (
        "csPCa_lesion_delineations/human_expert/Pooch25",
        "human_expert",
        "0 = background or ISUP<=1; 1 = ISUP>=2 (binary)",
        None,
    ),
]
AI_LESION_SOURCE = (
    "csPCa_lesion_delineations/AI/Bosma22a",
    "ai_model",
    "0 = background or ISUP<=1; 1 = ISUP>=2 (binary)",
    None,
)
GLAND_SOURCES = [
    ("anatomical_delineations/whole_gland/AI/Bosma22b", "gland_mask", "0 = outside, 1 = gland"),
    ("anatomical_delineations/whole_gland/AI/Guerbet23", "gland_mask", "0 = outside, 1 = gland"),
    ("anatomical_delineations/zonal_pz_tz/AI/HeviAI23", "zonal_mask", "see picai_labels README"),
    ("anatomical_delineations/zonal_pz_tz/AI/Yuan23", "zonal_mask", "see picai_labels README"),
]


def gleason_to_isup(gleason: str) -> int:
    """ISUP grade group from a Gleason score ``"p+s"`` (``"0+0"`` -> 0, benign)."""
    p, s = (int(x) for x in gleason.split("+"))
    total = p + s
    if total == 0:
        return 0
    if total <= 6:
        return 1
    if total == 7:
        return 2 if p <= 3 else 3
    if total == 8:
        return 4
    return 5


def _float_or_none(value: str) -> float | None:
    value = (value or "").strip()
    return float(value) if value else None


def _split(value: str) -> list[str]:
    value = (value or "").strip()
    return [v.strip() for v in value.split(",")] if value else []


def parse_lesions(row: dict[str, str]) -> tuple[list[ClinicalLesion], list[str]]:
    """Clinical lesion list from a marksheet row. Returns (lesions, problems)."""
    pirads = _split(row.get("lesion_PIRADS", ""))
    gleason = _split(row.get("lesion_GS", ""))
    isup = _split(row.get("lesion_ISUP", ""))
    problems: list[str] = []
    n = max(len(pirads), len(gleason))
    if gleason and len(gleason) != len(pirads):
        problems.append(f"lesion_GS has {len(gleason)} entries, lesion_PIRADS {len(pirads)}")
    graded = [g for g in gleason if g != "N/A"]
    if len(graded) != len(isup):
        problems.append(f"{len(isup)} ISUP values for {len(graded)} graded lesions")
        isup_iter = iter([None] * len(graded))
    else:
        isup_iter = iter(int(x) for x in isup)

    lesions = []
    for i in range(n):
        p = pirads[i] if i < len(pirads) else ""
        g = gleason[i] if i < len(gleason) else ""
        if p == "N/A":
            p_val, p_st = None, "not_identified_on_mri"
        elif p:
            p_val, p_st = int(p), "reported"
        else:
            p_val, p_st = None, "not_reported"
        if g == "N/A":
            g_val, g_st, i_val, i_st = None, "not_sampled", None, "not_sampled"
        elif g:
            g_val, g_st = g, "reported"
            i_val = next(isup_iter)
            i_st = "reported" if i_val is not None else "not_reported"
            if i_val is not None and gleason_to_isup(g) != i_val:
                problems.append(f"lesion {i}: Gleason {g} vs ISUP {i_val}")
        else:  # no histopathology for this exam
            g_val, g_st, i_val, i_st = None, "not_reported", None, "not_reported"
        lesions.append(ClinicalLesion(i, p_val, p_st, g_val, g_st, i_val, i_st))
    return lesions, problems


def load_marksheet(path: str | Path) -> dict[tuple[str, str], dict[str, str]]:
    with Path(path).open(newline="", encoding="utf-8") as f:
        return {(r["patient_id"], r["study_id"]): r for r in csv.DictReader(f)}


def scan_images(images_root: str | Path) -> tuple[dict[tuple[str, str], dict[str, Path]], list]:
    """Find PI-CAI image files. Returns ({(patient, study): {sequence: path}}, unparsed)."""
    images_root = Path(images_root)
    found: dict[tuple[str, str], dict[str, Path]] = {}
    unparsed: list[Path] = []
    for p in sorted(images_root.rglob("*.mha")):
        parsed = seqs.parse_picai_filename(p)
        if parsed is None or parsed[2].ambiguous:
            unparsed.append(p)
            continue
        patient, study, match = parsed
        if p.parent.name != patient:
            unparsed.append(p)  # file in the wrong patient folder
            continue
        found.setdefault((patient, study), {})[match.sequence] = p
    return found, unparsed


def mask_components(mask_image, label_meaning) -> list[MaskLesion]:
    """Connected components (26-connectivity) per non-zero label value."""
    from scipy import ndimage

    from prostate_vlm.data.io import to_array

    arr = to_array(mask_image)
    spacing = mask_image.GetSpacing()
    voxel_ml = float(np.prod(spacing)) / 1000.0
    out: list[MaskLesion] = []
    comp_id = 0
    for value in sorted(int(v) for v in np.unique(arr) if v != 0):
        lab, n = ndimage.label(arr == value, structure=np.ones((3, 3, 3)))
        for k in range(1, n + 1):
            idx = np.argwhere(lab == k)
            c_zyx = idx.mean(axis=0)
            centroid = mask_image.TransformContinuousIndexToPhysicalPoint(
                [float(c_zyx[2]), float(c_zyx[1]), float(c_zyx[0])]
            )
            lo, hi = idx.min(axis=0), idx.max(axis=0) + 1
            out.append(
                MaskLesion(
                    component=comp_id,
                    label_value=value,
                    label_meaning=label_meaning(value),
                    n_voxels=int(len(idx)),
                    volume_ml=round(len(idx) * voxel_ml, 4),
                    centroid_mm=[round(float(c), 2) for c in centroid],
                    bbox_zyx=[int(x) for x in (*lo, *hi)],
                )
            )
            comp_id += 1
    return out


def _isup_meaning(value: int) -> str:
    return f"ISUP {value}" if value >= 2 else "unexpected value"


def _binary_meaning(value: int) -> str:
    return "ISUP >= 2 (binary)" if value == 1 else "unexpected value"


def build_exam_record(
    patient_id: str,
    study_id: str,
    row: dict[str, str] | None,
    image_paths: dict[str, Path],
    raw_root: Path,
    labels_root: Path,
    read_headers: bool = True,
    hash_files: bool = False,
    lesion_stats: bool = True,
) -> ExamRecord:
    """Assemble one examination record from marksheet row, images and labels."""
    from prostate_vlm.data import io

    rec = ExamRecord(dataset=DATASET, patient_id=patient_id, exam_id=study_id)

    def rel(p: Path) -> str:
        try:
            return p.resolve().relative_to(raw_root.resolve()).as_posix()
        except ValueError:
            return p.as_posix()

    # --- images
    t2w_header = None
    for seq, path in sorted(image_paths.items()):
        sr = SequenceRecord(sequence=seq, path=rel(path), identified_by="filename_convention")
        if read_headers:
            try:
                hdr = io.read_header(path)
                g = io.image_geometry(hdr)
                sr.size_xyz, sr.spacing_xyz = list(g.size), list(g.spacing)
                sr.origin, sr.direction = list(g.origin), list(g.direction)
                sr.orientation, sr.oblique_deg, sr.pixel_type = (
                    g.orientation,
                    g.oblique_deg,
                    g.pixel_type,
                )
                sr.readable = True
                if seq == seqs.T2W:
                    t2w_header = hdr
            except Exception as exc:  # corrupted / unreadable file
                sr.readable, sr.error = False, f"{type(exc).__name__}: {exc}"
                rec.qa_flags.append(f"unreadable:{seq}")
        if hash_files:
            sr.file_sha256 = io.file_sha256(path)
        rec.sequences[seq] = sr
    rec.missing_sequences = [s for s in seqs.BPMRI if s not in image_paths]

    # --- clinical table
    if row is None:
        rec.qa_flags.append("not_in_marksheet")
    else:
        rec.center = row.get("center") or None
        rec.exam_date = row.get("mri_date") or None
        rec.age = _float_or_none(row.get("patient_age", ""))
        for attr, col in (
            ("psa", "psa"),
            ("psad", "psad"),
            ("prostate_volume_ml", "prostate_volume"),
        ):
            val = _float_or_none(row.get(col, ""))
            setattr(rec, attr, val)
            status_attr = (
                "prostate_volume_status" if attr == "prostate_volume_ml" else f"{attr}_status"
            )
            setattr(rec, status_attr, "reported" if val is not None else "not_reported")
        rec.lesions, problems = parse_lesions(row)
        rec.qa_flags.extend(f"marksheet:{p}" for p in problems)
        reported = [x.pirads for x in rec.lesions if x.pirads is not None]
        rec.max_pirads = max(reported) if reported else None
        rec.histopath_type = row.get("histopath_type") or None
        case_isup = row.get("case_ISUP", "").strip()
        rec.case_isup = int(case_isup) if case_isup else None
        cs = row.get("case_csPCa", "").strip().upper()
        rec.case_cspca = {"YES": True, "NO": False}.get(cs)
        rec.cspca_definition = CSPCA_DEFINITION if rec.case_cspca is not None else None
        if rec.histopath_type:
            rec.label_provenance = "histopathology"
        elif rec.case_cspca is False:
            rec.label_provenance = "mri_negative_no_histopathology"
            rec.notes.append(
                "case_ISUP=0 here means 'no csPCa by MRI', not a histopathology result"
            )

    # --- annotations
    case = f"{patient_id}_{study_id}"
    lesion_mask_path = None
    for src, origin, semantics, ref in LESION_MASK_SOURCES:
        p = labels_root / src / f"{case}.nii.gz"
        if p.is_file():
            rec.annotations.append(
                AnnotationRecord(
                    "lesion_mask", rel(p), f"picai_labels/{src}", origin, semantics, ref
                )
            )
            if lesion_mask_path is None:
                lesion_mask_path, lesion_src, meaning = (
                    p,
                    src,
                    (_isup_meaning if "resampled" in src else _binary_meaning),
                )
    src, origin, semantics, ref = AI_LESION_SOURCE
    p = labels_root / src / f"{case}.nii.gz"
    if p.is_file():
        rec.annotations.append(
            AnnotationRecord("lesion_mask", rel(p), f"picai_labels/{src}", origin, semantics, ref)
        )
    for src, kind, semantics in GLAND_SOURCES:
        p = labels_root / src / f"{case}.nii.gz"
        if p.is_file():
            rec.annotations.append(
                AnnotationRecord(kind, rel(p), f"picai_labels/{src}", "ai_model", semantics)
            )

    if lesion_mask_path is None:
        rec.qa_flags.append("no_expert_lesion_annotation")
    else:
        rec.lesion_mask_source = f"picai_labels/{lesion_src}"
        if lesion_stats:
            try:
                mimg = io.read_image(lesion_mask_path)
                rec.mask_lesions = mask_components(mimg, meaning)
                if any(m.label_meaning == "unexpected value" for m in rec.mask_lesions):
                    rec.qa_flags.append("lesion_mask_unexpected_values")
            except Exception as exc:
                rec.qa_flags.append(f"lesion_mask_unreadable:{type(exc).__name__}")
        if rec.case_cspca and lesion_stats and not rec.mask_lesions:
            rec.qa_flags.append("cspca_positive_but_empty_lesion_mask")
        if rec.case_cspca is False and rec.mask_lesions:
            rec.qa_flags.append("cspca_negative_but_nonempty_lesion_mask")

    # annotation geometry vs T2W grid
    if read_headers and t2w_header is not None:
        for ann in rec.annotations:
            try:
                g = io.image_geometry(io.read_header(_abs(raw_root, ann.path)))
            except Exception:
                rec.qa_flags.append(f"annotation_unreadable:{ann.source}")
                continue
            ann.size_xyz, ann.spacing_xyz = list(g.size), list(g.spacing)
            ann.matches_reference_grid = io.grids_match(
                io.read_header(_abs(raw_root, ann.path)), t2w_header
            )
    return rec


def _abs(raw_root: Path, rel_path: str) -> Path:
    p = Path(rel_path)
    return p if p.is_absolute() else raw_root / p


def build_records(
    raw_root: str | Path,
    images_subdir: str = "images",
    labels_subdir: str = "labels/repo",
    cases: Iterable[tuple[str, str]] | None = None,
    read_headers: bool = True,
    hash_files: bool = False,
    lesion_stats: bool = True,
    include_marksheet_only: bool = False,
) -> tuple[list[ExamRecord], dict]:
    """Build records for all (or selected) PI-CAI exams found on disk.

    Returns (records, summary) where summary lists files that could not be
    parsed and marksheet rows without images.
    """
    raw_root = Path(raw_root)
    labels_root = raw_root / labels_subdir
    marks = load_marksheet(labels_root / "clinical_information" / "marksheet.csv")
    images, unparsed = scan_images(raw_root / images_subdir)
    keys = list(cases) if cases is not None else sorted(images)
    if include_marksheet_only and cases is None:
        keys = sorted(set(keys) | set(marks))
    records = []
    for i, (pid, sid) in enumerate(keys):
        records.append(
            build_exam_record(
                pid,
                sid,
                marks.get((pid, sid)),
                images.get((pid, sid), {}),
                raw_root,
                labels_root,
                read_headers=read_headers,
                hash_files=hash_files,
                lesion_stats=lesion_stats,
            )
        )
        if (i + 1) % 100 == 0:
            logger.info("built %d/%d records", i + 1, len(keys))
    summary = {
        "n_image_exams": len(images),
        "n_marksheet_rows": len(marks),
        "unparsed_files": [p.relative_to(raw_root).as_posix() for p in unparsed],
        "marksheet_rows_without_images": len(set(marks) - set(images)),
        "image_exams_without_marksheet_row": sorted(
            f"{p}_{s}" for p, s in set(images) - set(marks)
        ),
    }
    return records, summary
