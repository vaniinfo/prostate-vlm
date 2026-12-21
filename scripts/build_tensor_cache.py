"""Build a compact training cache from preprocessed exams (Phase 3 baselines).

Each ``processed/<dataset>/<version>/<pid>_<sid>.npz`` image ``[3, 24, 256, 256]``
(T2W, HBV, ADC at 0.5 x 0.5 x 3 mm) is downsampled 2x in-plane by 2 x 2
averaging (area interpolation, no aliasing) to ``[3, 24, 128, 128]`` at
1 x 1 x 3 mm and stored as float16 in one memory-mapped array:

    processed/<dataset>/<version>_ds2/images.npy   [N, 3, 24, 128, 128] float16
    processed/<dataset>/<version>_ds2/index.json   exam keys, channels, availability

The cache contains no labels. It is derived data and stays git-ignored.
"""

from __future__ import annotations

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from prostate_vlm.data import contract

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _load(path: str) -> tuple[np.ndarray, list[bool]]:
    with np.load(path) as z:
        img = z["image"].astype(np.float32)
        avail = z["available"].tolist()
    c, d, h, w = img.shape
    img = img.reshape(c, d, h // 2, 2, w // 2, 2).mean(axis=(3, 5))
    return img.astype(np.float16), avail


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--dataset", default="picai")
    ap.add_argument("--records", required=True)
    ap.add_argument("--version", default="v1")
    ap.add_argument("--workers", type=int, default=16)
    args = ap.parse_args()

    src = DATA / "processed" / args.dataset / args.version
    out = DATA / "processed" / args.dataset / f"{args.version}_ds2"
    out.mkdir(parents=True, exist_ok=True)
    keys, paths = [], []
    for r in contract.read_records(args.records):
        p = src / f"{r.patient_id}_{r.exam_id}.npz"
        if p.exists():
            keys.append(r.key)
            paths.append(str(p))
    first, _ = _load(paths[0])
    arr = np.lib.format.open_memmap(
        out / "images.npy", mode="w+", dtype=np.float16, shape=(len(paths), *first.shape)
    )
    avail = []
    with ProcessPoolExecutor(args.workers) as ex:
        for i, (img, a) in enumerate(ex.map(_load, paths, chunksize=8)):
            arr[i] = img
            avail.append(a)
    arr.flush()
    meta = json.loads(Path(paths[0]).with_suffix(".json").read_text(encoding="utf-8"))
    (out / "index.json").write_text(
        json.dumps(
            {
                "exam_keys": keys,
                "available": avail,
                "channels": meta["channels"],
                "shape": list(first.shape),
                "spacing_xyz_mm": [1.0, 1.0, 3.0],
                "source": f"{args.dataset}/{args.version}",
                "downsampling": "2x2 in-plane mean (area)",
            }
        ),
        encoding="utf-8",
    )
    print(f"{len(keys)} exams -> {out} {arr.shape} {arr.nbytes / 1e9:.2f} GB")


if __name__ == "__main__":
    main()
