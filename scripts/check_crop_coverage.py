"""Cohort-wide check that the preprocessed crops contain the prostate and the lesions.

For every preprocessed exam the crop grid (origin, spacing, direction, size) is
rebuilt and source masks are resampled onto it (nearest neighbour):

* prostate coverage = volume of an *independent* gland mask inside the crop /
  its total volume. For PI-CAI the crop was centred on Bosma22b, so coverage is
  measured with the zonal models Yuan23 and HeviAI23 (a failure of the centring
  mask cannot hide itself). For Prostate-MRI-US-Biopsy only one gland mask
  exists, so its coverage detects truncation, not a wrong centre.
* lesion coverage = expert lesion (or target ROI) volume inside the crop / total.

Lesion masks are used only to *check* crops after the fact, never to place them.
Per-exam results go to the git-ignored processed folder; the summary has counts.

Usage:
    python scripts/check_crop_coverage.py --dataset picai --records <...>/exams.jsonl
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import numpy as np
import SimpleITK as sitk

from prostate_vlm.data import contract
from prostate_vlm.data import io as dio

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
logger = logging.getLogger("crop_coverage")


def crop_grid(meta: dict, size_zyx: tuple[int, ...]) -> sitk.Image:
    g = sitk.Image([int(s) for s in size_zyx[::-1]], sitk.sitkUInt8)
    g.SetSpacing(meta["spacing_xyz"])
    g.SetOrigin(meta["origin"])
    g.SetDirection(meta["direction"])
    return g


def coverage(mask: sitk.Image, grid: sitk.Image) -> tuple[float, float]:
    """(fraction of mask volume inside the crop, total mask volume in mL).

    Exact, without resampling: every non-zero source voxel centre is mapped to
    the crop's continuous index space and counted as inside or outside. (A
    resampling-based ratio would mix truncation with partial-volume loss of
    small lesions when going to 3 mm slices.)
    """
    arr = sitk.GetArrayViewFromImage(mask) > 0
    idx_zyx = np.argwhere(arr)
    total = float(idx_zyx.shape[0] * np.prod(mask.GetSpacing()) / 1000)
    if total == 0:
        return float("nan"), 0.0
    idx = idx_zyx[:, ::-1].astype(float)  # x, y, z
    d_m = np.asarray(mask.GetDirection(), float).reshape(3, 3)
    phys = np.asarray(mask.GetOrigin()) + (idx * np.asarray(mask.GetSpacing())) @ d_m.T
    d_g = np.asarray(grid.GetDirection(), float).reshape(3, 3)
    cidx = ((phys - np.asarray(grid.GetOrigin())) @ d_g) / np.asarray(grid.GetSpacing())
    size = np.asarray(grid.GetSize(), float)
    inside = np.all((cidx >= -0.5) & (cidx <= size - 0.5), axis=1)
    return float(inside.mean()), total


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", default="picai")
    ap.add_argument("--records", required=True)
    ap.add_argument("--version", default="v1")
    ap.add_argument("--min-coverage", type=float, default=0.9)
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    base = DATA / "raw" / "picai" if args.dataset == "picai" else DATA
    out_dir = DATA / "processed" / args.dataset / args.version
    gland_sources = ("Yuan23", "HeviAI23") if args.dataset == "picai" else ("",)
    rows = []
    for i, rec in enumerate(contract.read_records(args.records)):
        meta_p = out_dir / f"{rec.patient_id}_{rec.exam_id}.json"
        npz_p = meta_p.with_suffix(".npz")
        if not npz_p.exists():
            continue
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        with np.load(npz_p) as z:
            shape = z["image"].shape[1:]
        grid = crop_grid(meta, shape)
        row = {"exam_key": rec.key, "cspca": rec.case_cspca}
        for src in gland_sources:
            ann = next(
                (
                    a
                    for a in rec.annotations
                    if a.kind in ("gland_mask", "zonal_mask") and src in a.source
                ),
                None,
            )
            if ann is None:
                continue
            cov, vol = coverage(dio.read_image(base / ann.path), grid)
            row[f"prostate_cov_{src or 'gland'}"] = round(cov, 4)
            row[f"prostate_ml_{src or 'gland'}"] = round(vol, 1)
        les = next(
            (a for a in rec.annotations if a.kind == "lesion_mask" and a.origin == "human_expert"),
            None,
        )
        if les is not None:
            cov, vol = coverage(dio.read_image(base / les.path), grid)
            if vol > 0:
                row["lesion_cov"], row["lesion_ml"] = round(cov, 4), round(vol, 3)
        rows.append(row)
        if (i + 1) % 100 == 0:
            logger.info("%d exams", i + 1)

    (out_dir / "crop_coverage.json").write_text(json.dumps(rows, indent=0), encoding="utf-8")
    summary: dict = {
        "dataset": args.dataset,
        "version": args.version,
        "n_exams": len(rows),
        "threshold": args.min_coverage,
    }
    for key in sorted({k for r in rows for k in r if k.startswith(("prostate_cov", "lesion_cov"))}):
        v = np.array([r[key] for r in rows if key in r and not np.isnan(r[key])])
        summary[key] = {
            "n": int(v.size),
            "median": round(float(np.median(v)), 4),
            "p1": round(float(np.percentile(v, 1)), 4),
            "min": round(float(v.min()), 4),
            f"below_{args.min_coverage}": int((v < args.min_coverage).sum()),
            "below_0.5": int((v < 0.5).sum()),
        }
    summary["exams_failing_any"] = sum(
        any(
            k.startswith(("prostate_cov", "lesion_cov")) and r[k] < args.min_coverage
            for k in r
            if isinstance(r[k], float) and not np.isnan(r[k])
        )
        for r in rows
    )
    rep = ROOT / "outputs" / "reports" / args.dataset / f"crop_coverage_{args.version}.json"
    rep.parent.mkdir(parents=True, exist_ok=True)
    rep.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
