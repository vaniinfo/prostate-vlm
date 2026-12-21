"""Check for identical image content across datasets (Phase 2, section 4.4).

Compares voxel-content hashes (SHA-256 of the decoded array, so DICOM vs MHA
containers do not matter) of every sequence in two or more inspected datasets.
Hashes are read from ``data/interim/<ds>/<tag>/content_hashes.json``; when that
file is missing they are computed from ``exams.jsonl`` and saved.

This only detects *bit-identical* voxel arrays. A copy that was resampled,
re-quantised or cropped is not detected; the report states this limitation.
Only counts and exam keys are written, to git-ignored locations.

Usage:
    python scripts/check_cross_dataset_duplicates.py \
        picai:full prostate_mri_us_biopsy:full
"""

from __future__ import annotations

import argparse
import json
import logging
from collections import defaultdict
from pathlib import Path

from prostate_vlm.data import contract, io

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
logger = logging.getLogger("cross_dataset_duplicates")


def base_dir(dataset: str) -> Path:
    return DATA / "raw" / "picai" if dataset == "picai" else DATA


def load_or_compute(dataset: str, tag: str) -> dict[str, dict[str, str]]:
    interim = DATA / "interim" / dataset / tag
    path = interim / "content_hashes.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    records = contract.read_records(interim / "exams.jsonl")
    base = base_dir(dataset)
    out: dict[str, dict[str, str]] = {}
    for i, rec in enumerate(records):
        out[rec.key] = {}
        for name, s in rec.sequences.items():
            try:
                out[rec.key][name] = io.array_sha256(io.to_array(io.read_image(base / s.path)))
            except Exception as exc:  # noqa: BLE001 - recorded, not fatal
                logger.warning("%s/%s unreadable: %s", rec.key, name, exc)
        if (i + 1) % 100 == 0:
            logger.info("%s: hashed %d/%d", dataset, i + 1, len(records))
    path.write_text(json.dumps(out, indent=0), encoding="utf-8")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sources", nargs="+", help="dataset:tag pairs")
    default_out = ROOT / "outputs" / "reports" / "cross_dataset_duplicates.json"
    ap.add_argument("--out", default=str(default_out))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")

    owner: dict[str, list[tuple[str, str]]] = defaultdict(list)
    n_hashes = {}
    for src in args.sources:
        ds, tag = src.split(":", 1)
        hashes = load_or_compute(ds, tag)
        n_hashes[src] = sum(len(v) for v in hashes.values())
        for exam, by_seq in hashes.items():
            for seq, h in by_seq.items():
                owner[h].append((ds, f"{exam}/{seq}"))

    within = [v for v in owner.values() if len(v) > 1 and len({d for d, _ in v}) == 1]
    across = [v for v in owner.values() if len({d for d, _ in v}) > 1]
    report = {
        "sources": args.sources,
        "sequence_hashes": n_hashes,
        "within_dataset_duplicate_groups": len(within),
        "cross_dataset_duplicate_groups": len(across),
        "cross_dataset_groups": [[f"{d}:{k}" for d, k in v] for v in across],
        "limitation": "bit-identical voxel arrays only; resampled/re-quantised copies not detected",
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    logger.info(
        "within-dataset groups=%d cross-dataset groups=%d -> %s", len(within), len(across), out
    )


if __name__ == "__main__":
    main()
