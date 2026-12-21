"""Inspect a downloaded dataset: inventory, data-contract records, QA, figures,
annotation-derived text examples and an aggregate dataset report.

Usage (PI-CAI, small representative subset first):
    python scripts/inspect_dataset.py --dataset picai --subset 40
    python scripts/inspect_dataset.py --dataset picai             # all exams on disk

Outputs:
* ``<data_root>/interim/picai/``  -- per-exam records, QA issues, inventory
  (contain patient IDs; git-ignored)
* ``<output_root>/reports/picai/`` -- aggregate report (counts only) and QA figures

Nothing here modifies the raw data.
"""

from __future__ import annotations

import argparse
import csv
import json
import logging
import time
from collections import Counter
from pathlib import Path

import numpy as np

from prostate_vlm.data import contract, inventory, picai, pmub, text, validation
from prostate_vlm.data import io as dio
from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths

logger = logging.getLogger("inspect_dataset")


def representative_subset(records: list[contract.ExamRecord], n: int, seed: int) -> list:
    """Deterministic subset covering centres x csPCa label, plus edge cases
    (multi-exam patients, MRI-negative-only, lesions not on MRI, Pooch25 masks)."""
    rng = np.random.default_rng(seed)
    chosen: dict[str, contract.ExamRecord] = {}

    def take(pool, k):
        pool = [r for r in pool if r.key not in chosen]
        for i in rng.permutation(len(pool))[:k]:
            chosen[pool[i].key] = pool[i]

    by_patient = Counter(r.patient_id for r in records)
    take([r for r in records if by_patient[r.patient_id] > 1], 2)
    take(
        [r for r in records if any(x.pirads_status == "not_identified_on_mri" for x in r.lesions)],
        2,
    )
    take([r for r in records if r.lesion_mask_source and "Pooch25" in r.lesion_mask_source], 2)
    take([r for r in records if r.label_provenance == "mri_negative_no_histopathology"], 2)
    strata: dict[tuple, list] = {}
    for r in records:
        strata.setdefault((r.center, r.case_cspca), []).append(r)
    keys = sorted(strata, key=str)
    i = 0
    while len(chosen) < n and any(
        len([r for r in v if r.key not in chosen]) for v in strata.values()
    ):
        take(strata[keys[i % len(keys)]], 1)
        i += 1
    # keep whole patients together
    pids = {r.patient_id for r in chosen.values()}
    return sorted((r for r in records if r.patient_id in pids), key=lambda r: r.key)


def aggregate_report(records, qas, inv_summary, build_summary, text_stats) -> dict:
    def dist(values):
        v = [x for x in values if x is not None]
        if not v:
            return None
        q = np.percentile(v, [0, 25, 50, 75, 100])
        return {"n": len(v), "min": q[0], "q1": q[1], "median": q[2], "q3": q[3], "max": q[4]}

    geo = {}
    for seq in ("T2W", "HBV", "ADC", "T2W_SAG", "T2W_COR"):
        srs = [
            r.sequences[seq] for r in records if seq in r.sequences and r.sequences[seq].size_xyz
        ]
        if not srs:
            continue
        geo[seq] = {
            "n": len(srs),
            "size_xyz_top": Counter("x".join(map(str, s.size_xyz)) for s in srs).most_common(5),
            "spacing_xyz_top": Counter(
                "x".join(f"{v:.3g}" for v in s.spacing_xyz) for s in srs
            ).most_common(5),
            "inplane_mm": dist([s.spacing_xyz[0] for s in srs]),
            "slice_mm": dist([s.spacing_xyz[2] for s in srs]),
            "n_slices": dist([s.size_xyz[2] for s in srs]),
            "orientation": dict(Counter(s.orientation for s in srs)),
            "oblique_deg": dist([s.oblique_deg for s in srs]),
            "pixel_type": dict(Counter(s.pixel_type for s in srs)),
        }
    lesion_vol = [m.volume_ml for r in records for m in r.mask_lesions]
    ann_match = Counter(
        (a.source.split("/")[-1], a.matches_reference_grid)
        for r in records
        for a in r.annotations
        if a.kind == "lesion_mask"
    )
    return {
        "n_exams": len(records),
        "n_patients": len({r.patient_id for r in records}),
        "patients_with_multiple_exams": sum(
            1 for v in Counter(r.patient_id for r in records).values() if v > 1
        ),
        "centers": dict(Counter(r.center for r in records)),
        "cspca": dict(Counter(str(r.case_cspca) for r in records)),
        "label_provenance": dict(Counter(r.label_provenance for r in records)),
        "histopath_type": dict(Counter(str(r.histopath_type) for r in records)),
        "case_isup": dict(Counter(str(r.case_isup) for r in records)),
        "max_pirads": dict(Counter(str(r.max_pirads) for r in records)),
        "lesion_mask_source": dict(Counter(str(r.lesion_mask_source) for r in records)),
        "n_mask_lesions": dict(Counter(len(r.mask_lesions) for r in records)),
        "mask_lesion_volume_ml": dist(lesion_vol),
        "lesion_mask_grid_matches_t2w": {f"{k[0]}={k[1]}": v for k, v in ann_match.items()},
        "missing_sequences": dict(Counter(s for r in records for s in r.missing_sequences)),
        "optional_sequences": dict(
            Counter(s for r in records for s in r.sequences if s in ("T2W_SAG", "T2W_COR"))
        ),
        "missing_clinical": {
            "psa": sum(r.psa is None for r in records),
            "psad": sum(r.psad is None for r in records),
            "prostate_volume": sum(r.prostate_volume_ml is None for r in records),
        },
        "record_flags": dict(Counter(f.split(":")[0] for r in records for f in r.qa_flags)),
        "geometry": geo,
        "qa": validation.summarize(qas) if qas else None,
        "inventory": inv_summary,
        "build": {k: (len(v) if isinstance(v, list) else v) for k, v in build_summary.items()},
        "annotation_text": text_stats,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Inspect a dataset and write QA reports.")
    ap.add_argument("--dataset", default="picai", choices=["picai", pmub.DATASET])
    ap.add_argument("--config", default="configs/base.yaml")
    ap.add_argument("--subset", type=int, default=0, help="representative subset size (0 = all)")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--no-voxel-qa", action="store_true", help="header checks only")
    ap.add_argument("--no-alignment", action="store_true", help="skip registration-based check")
    ap.add_argument("--figures", type=int, default=12, help="number of QA figures")
    ap.add_argument("--tag", default="", help="suffix for output folders")
    args = ap.parse_args()
    setup_logging("INFO")

    paths = ProjectPaths.from_config(load_config(args.config))
    raw = paths.raw / args.dataset
    tag = args.tag or ("subset" if args.subset else "full")
    interim = paths.interim / args.dataset / tag
    report_dir = paths.output_root / "reports" / args.dataset / tag
    interim.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)
    t0 = time.time()

    if args.dataset == "picai":
        base, gland_source = raw, "Bosma22b"
        logger.info("building records (headers only) from %s", raw)
        records, build_summary = picai.build_records(raw, lesion_stats=False)
        logger.info("%d exams with images on disk", len(records))
        if args.subset:
            records = representative_subset(records, args.subset, args.seed)
        keys = [(r.patient_id, r.exam_id) for r in records]
        records, _ = picai.build_records(raw, cases=keys, hash_files=True, lesion_stats=True)
        inv_rows = inventory.file_inventory(raw / "images", read_headers=False)
        if args.subset:
            inv_rows = [r for r in inv_rows if any(f"{p}_{s}_" in r.path for p, s in keys)]
    else:  # external test set: DICOM, paths relative to the data root
        base, gland_source = paths.data_root, None
        index = pmub.read_series_index(paths.data_root)
        patients = sorted({r["patient_id"] for r in index})
        if args.subset:
            rng = np.random.default_rng(args.seed)
            patients = sorted(
                rng.choice(patients, size=min(args.subset, len(patients)), replace=False)
            )
        records, build_summary = pmub.build_records(paths.data_root, patients=list(patients))
        wanted = set(patients)
        # one row per DICOM series directory; bytes = sum over its files
        inv_rows = [
            inventory.InventoryRow(
                r["path"],
                r["modality"],
                sum(
                    f.stat().st_size
                    for f in Path(pmub.long_path(paths.data_root / r["path"])).iterdir()
                ),
            )
            for r in index
            if r["patient_id"] in wanted
        ]
    logger.info(
        "records: %d exams / %d patients", len(records), len({r.patient_id for r in records})
    )
    contract.write_records(records, interim / "exams.jsonl")
    inventory.write_inventory(inv_rows, interim / "inventory.csv")

    qas = []
    if not args.no_voxel_qa:
        for i, r in enumerate(records):
            qas.append(
                validation.qa_exam_images(
                    r, base, alignment=not args.no_alignment, gland_source=gland_source
                )
            )
            if (i + 1) % 10 == 0:
                logger.info("voxel QA %d/%d", i + 1, len(records))
    else:
        qas = [validation.qa_record(r) for r in records]
    with (interim / "qa_issues.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["exam_key", "check", "severity", "detail"])
        for q in qas:
            for iss in q.issues:
                w.writerow([iss.exam_key, iss.check, iss.severity, iss.detail])
    (interim / "qa_metrics.json").write_text(
        json.dumps({q.exam_key: q.metrics for q in qas}, indent=1, default=float), encoding="utf-8"
    )
    (interim / "content_hashes.json").write_text(
        json.dumps({q.exam_key: q.content_hashes for q in qas}, indent=0), encoding="utf-8"
    )
    dups = validation.find_duplicates({q.exam_key: q.content_hashes for q in qas})
    (interim / "duplicates.json").write_text(json.dumps(dups, indent=1), encoding="utf-8")

    # annotation-derived text examples
    texts = []
    with (interim / "annotation_text.jsonl").open("w", encoding="utf-8") as f:
        for r in records:
            for variant in text.TEXT_VARIANTS:
                t = text.generate(r, variant)
                texts.append(t)
                f.write(json.dumps(t.to_dict(), default=str) + "\n")
    text_stats = {
        v: text.duplicate_text_stats([t for t in texts if t.variant == v])
        for v in text.TEXT_VARIANTS
    }

    # QA figures: representative normal, abnormal and problem cases
    if args.figures:
        from prostate_vlm.data.visualization import qa_figure

        problem = [r for r, q in zip(records, qas, strict=True) if q.worst != "ok"]
        pos = [r for r in records if r.case_cspca]
        neg = [r for r in records if r.case_cspca is False]
        k = max(1, args.figures // 3)
        pick = {r.key: r for r in pos[:k] + neg[:k] + problem[:k]}
        for r in pick.values():
            imgs = {
                s: dio.read_image(base / r.sequences[s].path)
                for s in ("T2W", "HBV", "ADC")
                if s in r.sequences
            }
            les = next(
                (
                    a
                    for a in r.annotations
                    if a.kind == "lesion_mask" and a.origin == "human_expert"
                ),
                None,
            )
            gl = next((a for a in r.annotations if a.kind == "gland_mask"), None)
            label = "csPCa+" if r.case_cspca else "csPCa-"
            q = next(q for q in qas if q.exam_key == r.key)
            qa_figure(
                imgs,
                dio.read_image(base / les.path) if les else None,
                dio.read_image(base / gl.path) if gl else None,
                title=f"{r.patient_id}_{r.exam_id} {label} QA={q.worst}",
                out_path=report_dir / "figures" / f"{r.patient_id}_{r.exam_id}.png",
            )

    report = aggregate_report(
        records, qas, inventory.summarize_inventory(inv_rows), build_summary, text_stats
    )
    report["runtime_s"] = round(time.time() - t0, 1)
    report["subset"] = {"requested": args.subset, "seed": args.seed}
    (report_dir / "dataset_report.json").write_text(
        json.dumps(report, indent=1, default=float), encoding="utf-8"
    )
    logger.info("report: %s", report_dir / "dataset_report.json")
    print(
        json.dumps(
            {k: report[k] for k in ("n_exams", "n_patients", "cspca", "qa")},
            indent=1,
            default=float,
        )
    )


if __name__ == "__main__":
    main()
