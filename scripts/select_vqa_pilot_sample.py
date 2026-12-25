"""Select the 3E pilot sample (configs/vqa_pilot_3e.yaml), development data only.

Writes the patient list locally (git-ignored, contains exam keys) and prints only
its hash and counts, which may be recorded in the registry.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation.cohorts import load_cohorts  # noqa: E402
from prostate_vlm.utils.config import load_config  # noqa: E402


def main() -> None:
    cfg = load_config(ROOT / "configs/vqa_pilot_3e.yaml", [])
    s = cfg["sample"]
    co = load_cohorts(ROOT / "data/splits/eval_cohorts_v1.json")[s["cohort"]]
    if co.role != "development":
        raise SystemExit("the pilot sample must come from development data")
    keys, y = np.array(co.exam_keys), np.asarray(co.labels)
    rng = np.random.default_rng(int(s["seed"]))
    pos = sorted(rng.choice(np.sort(keys[y == 1]), int(s["n_pos"]), replace=False).tolist())
    neg = sorted(rng.choice(np.sort(keys[y == 0]), int(s["n_neg"]), replace=False).tolist())
    out = {"version": cfg["version"], "cohort": co.name, "positive": pos, "negative": neg}
    Path(s["output"]).write_text(json.dumps(out, indent=1), encoding="utf-8")
    h = hashlib.sha256(json.dumps(out, sort_keys=True).encode()).hexdigest()[:16]
    print(json.dumps({"n_pos": len(pos), "n_neg": len(neg), "sha16": h}))


if __name__ == "__main__":
    main()
