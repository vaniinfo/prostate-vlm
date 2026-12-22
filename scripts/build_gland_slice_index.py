"""Per-exam, per-slice AI gland-mask area in the v1 crop (for slice selection).

Slice selection for 2D models uses only the **AI-derived anatomical gland
mask** stored with each preprocessed exam (never a lesion mask). Writes
``<data_root>/processed/<dataset>/v1/gland_slices.json`` (local: exam keys).

    python scripts/build_gland_slice_index.py --dataset picai
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _areas(path: str) -> tuple[str, list[int]]:
    with np.load(path, allow_pickle=False) as z:
        m = z["gland_mask"]
    meta = json.loads(Path(path).with_suffix(".json").read_text(encoding="utf-8"))
    key = meta["provenance"]["exam"]
    return key, [int(x) for x in (m > 0).sum(axis=(1, 2))]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", default="picai")
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()
    d = ROOT / "data" / "processed" / args.dataset / "v1"
    files = sorted(str(p) for p in d.glob("*.npz"))
    with ProcessPoolExecutor(args.workers) as ex:
        rows = dict(ex.map(_areas, files, chunksize=8))
    if None in rows:
        raise RuntimeError("exam key missing from preprocessing metadata")
    (d / "gland_slices.json").write_text(json.dumps(rows), encoding="utf-8")
    n_gland = [sum(a > 0 for a in v) for v in rows.values()]
    print(
        f"{len(rows)} exams; slices with gland: median {np.median(n_gland):.0f}, "
        f"min {min(n_gland)}, max {max(n_gland)}"
    )


if __name__ == "__main__":
    main()
