"""Preprocess exams into model-ready arrays (one .npz + .json sidecar per exam).

Reads data-contract records written by ``inspect_dataset.py`` and applies
:func:`prostate_vlm.data.preprocessing.preprocess_exam`. Every output records
the full preprocessing configuration and the residual-alignment estimates.

Usage:
    python scripts/preprocess.py --records <data_root>/interim/picai/subset/exams.jsonl \
        --version v1 --check-reproducibility 3

Outputs go to ``<data_root>/processed/picai/<version>/`` (git-ignored).
"""

from __future__ import annotations

import argparse
import json
import logging
import time
from dataclasses import asdict

import numpy as np

from prostate_vlm.data import contract
from prostate_vlm.data import io as dio
from prostate_vlm.data import preprocessing as pp
from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths

logger = logging.getLogger("preprocess")


def load_inputs(rec: contract.ExamRecord, raw, gland_source: str):
    images = {s: dio.read_image(raw / r.path) for s, r in rec.sequences.items()}
    lesion = next(
        (a for a in rec.annotations if a.kind == "lesion_mask" and a.origin == "human_expert"), None
    )
    gland = next(
        (a for a in rec.annotations if a.kind == "gland_mask" and gland_source in a.source), None
    )
    return (
        images,
        dio.read_image(raw / lesion.path) if lesion else None,
        dio.read_image(raw / gland.path) if gland else None,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Preprocess exams into model-ready arrays.")
    ap.add_argument("--config", default="configs/base.yaml")
    ap.add_argument("--dataset", default="picai")
    ap.add_argument("--records", required=True, help="exams.jsonl from inspect_dataset.py")
    ap.add_argument("--version", default="v1")
    ap.add_argument("--spacing", type=float, nargs=3, default=(0.5, 0.5, 3.0), help="x y z mm")
    ap.add_argument("--crop", type=int, nargs=3, default=(256, 256, 24), help="x y z voxels")
    ap.add_argument(
        "--gland-source", default=None, help="substring of gland mask source (default per dataset)"
    )
    ap.add_argument("--no-alignment", action="store_true")
    ap.add_argument("--check-reproducibility", type=int, default=2, help="re-run N exams")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    setup_logging("INFO")

    paths = ProjectPaths.from_config(load_config(args.config))
    # record paths are relative to the dataset raw dir (PI-CAI) or the data root (DICOM sets)
    raw = paths.raw / args.dataset if args.dataset == "picai" else paths.data_root
    if args.gland_source is None:
        args.gland_source = "Bosma22b" if args.dataset == "picai" else ""
    out_dir = paths.processed / args.dataset / args.version
    records = list(contract.read_records(args.records))
    if args.limit:
        records = records[: args.limit]
    cfg = pp.PreprocessConfig(
        target_spacing_xyz=tuple(args.spacing),
        crop_size_xyz=tuple(args.crop),
        estimate_alignment=not args.no_alignment,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "preprocess_config.json").write_text(
        json.dumps({"config": cfg.to_dict(), "gland_source": args.gland_source}, indent=1),
        encoding="utf-8",
    )

    log, hashes, t0 = [], {}, time.time()
    for i, rec in enumerate(records):
        entry = {"exam_key": rec.key, "status": "ok"}
        try:
            images, lesion, gland = load_inputs(rec, raw, args.gland_source)
            if gland is None:
                entry["note"] = "no gland mask: crop centred on image centre"
            res = pp.preprocess_exam(images, cfg, lesion, gland, rec.key)
            res.save(out_dir / f"{rec.patient_id}_{rec.exam_id}.npz")
            hashes[rec.key] = dio.array_sha256(res.image)
            entry.update(
                shape=list(res.image.shape),
                available=res.available.tolist(),
                lesion_ml=round(
                    float(res.lesion_mask.astype(bool).sum())
                    * float(np.prod(res.spacing_xyz))
                    / 1000,
                    4,
                )
                if res.lesion_mask is not None
                else None,
                lesion_ml_in_source=round(sum(m.volume_ml for m in rec.mask_lesions), 4),
                gland_in_crop=bool(res.gland_mask.any()) if res.gland_mask is not None else None,
                alignment={
                    a["moving"]: a["shift_mm"] for a in res.provenance["alignment"] if a["reliable"]
                },
            )
            if rec.mask_lesions and not entry["lesion_ml"]:
                entry["status"] = "warning"
                entry["note"] = "lesion lost after crop/resampling"
        except Exception as exc:  # record and continue; reported below
            entry.update(status="error", error=f"{type(exc).__name__}: {exc}"[:300])
        log.append(entry)
        if (i + 1) % 10 == 0:
            logger.info("preprocessed %d/%d", i + 1, len(records))

    repro = []
    for rec in records[: args.check_reproducibility]:
        if rec.key not in hashes:
            continue
        images, lesion, gland = load_inputs(rec, raw, args.gland_source)
        again = pp.preprocess_exam(images, cfg, lesion, gland, rec.key)
        repro.append(
            {"exam_key": rec.key, "identical": dio.array_sha256(again.image) == hashes[rec.key]}
        )

    shifts = {
        s: [e["alignment"][s] for e in log if e.get("alignment", {}).get(s) is not None]
        for s in ("HBV", "ADC")
    }
    summary = {
        "n": len(log),
        "status": {s: sum(e["status"] == s for e in log) for s in ("ok", "warning", "error")},
        "output_shape": log[0].get("shape") if log else None,
        # lesion volume kept inside the output grid (crop + resampling), mL ratio
        "lesion_volume_ratio_after_vs_source": [
            round(e["lesion_ml"] / e["lesion_ml_in_source"], 3)
            for e in log
            if e.get("lesion_ml_in_source")
        ],
        "alignment_shift_mm": {
            s: {
                "median": round(float(np.median(v)), 2),
                "p90": round(float(np.percentile(v, 90)), 2),
                "max": round(float(np.max(v)), 2),
            }
            for s, v in shifts.items()
            if v
        },
        "reproducibility": repro,
        "runtime_s": round(time.time() - t0, 1),
        "config": asdict(cfg),
    }
    (out_dir / "preprocess_log.json").write_text(json.dumps(log, indent=1), encoding="utf-8")
    (out_dir / "preprocess_summary.json").write_text(
        json.dumps(summary, indent=1), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "config"}, indent=1))


if __name__ == "__main__":
    main()
