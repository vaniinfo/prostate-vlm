"""Create the fixed patient-level CV folds for development-only model selection.

The folds cover the development pool (research train + val patients) and are
shared by every seed and input variant, so CV comparisons are paired. The
research test patients and external data are never included.

Writes ``data/splits/picai_dev_cv<k>_v1.json`` (git-ignored: patient keys) and
an aggregate summary to ``outputs/reports/picai_dev_cv<k>_v1.json``.

    python scripts/make_cv_folds.py --k 5
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

from prostate_vlm.evaluation.cohorts import load_cohorts
from prostate_vlm.training.cv import folds_hash, make_folds

ROOT = Path(__file__).resolve().parents[1]
FOLD_SEED = 20261221


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--cohorts", default=str(ROOT / "data/splits/eval_cohorts_v1.json"))
    args = ap.parse_args()

    co = load_cohorts(args.cohorts)
    pool_eval, pool_all, test = (
        co["picai_dev_pool_eval"],
        co["picai_dev_pool_all"],
        co["picai_research_test"],
    )
    folds = make_folds(pool_eval, args.k, FOLD_SEED)
    if set(folds) & set(test.patient_keys):
        raise RuntimeError("test patients in the CV pool")
    if set(pool_all.patient_keys) != set(folds):
        raise RuntimeError("training-side and evaluation-side pools cover different patients")
    lab = dict(zip(pool_eval.patient_keys, pool_eval.labels, strict=True))
    out = {
        "name": f"picai_dev_cv{args.k}_v1",
        "k": args.k,
        "seed": FOLD_SEED,
        "strategy": "patient-level, stratified by label of the earliest exam, round-robin",
        "pool": {
            "eval": pool_eval.name,
            "eval_sha256": pool_eval.content_hash(),
            "train": pool_all.name,
            "train_sha256": pool_all.content_hash(),
        },
        "folds": folds,
        "sha256": folds_hash(folds),
    }
    path = ROOT / "data/splits" / f"{out['name']}.json"
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")

    n = Counter(folds.values())
    pos = Counter(f for p, f in folds.items() if lab[p] == 1)
    exams = Counter(folds[p] for p in pool_all.patient_keys)
    summary = {k: v for k, v in out.items() if k not in ("folds",)} | {
        "per_fold": {
            f: {
                "patients": n[f],
                "positives": pos[f],
                "prevalence": round(pos[f] / n[f], 4),
                "training_side_exams_excluding_this_fold": len(pool_all.exam_keys) - exams[f],
            }
            for f in range(args.k)
        }
    }
    rep = ROOT / "outputs/reports" / f"{out['name']}.json"
    rep.write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
