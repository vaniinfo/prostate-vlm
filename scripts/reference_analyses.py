"""Pre-declared reference-standard and simple-baseline analyses for test scores.

For each model score on ``picai_research_test`` (docs/PHASE_3_EXPERIMENT_PLAN.md,
"Reference-standard analyses" and "Gland-volume comparator"):

* AUROC on all patients and on the biopsy-verified subset
  (``label_provenance == histopathology``);
* radiologist comparator: AUROC of the highest PI-RADS (not image-only);
* gland-volume comparator: AI gland volume (Bosma22b; smaller = higher risk,
  direction fixed on the development pool), DeLong test vs the model;
* AUROC within gland-volume tertiles (cut points from the development pool);
* Spearman correlation between model score and (negative) gland volume.

Inputs are local score files keyed by exam; output is aggregate only.

    python scripts/reference_analyses.py --name clip-bench-v1 \
        --scores "openclip t2w probe=outputs/embeddings/clip-bench-v1/...npz:probe" ...
    python scripts/reference_analyses.py --name e1_v1 --runs e1-cnn3d-t2w-hbv-adc ...
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import spearmanr

from prostate_vlm.data import contract
from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import load_cohorts

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _ci(y, s, n_boot=2000):
    b = M.bootstrap(M.auroc, y, s, n_boot=n_boot, seed=42)
    return [round(b.estimate, 3), round(b.ci_low, 3), round(b.ci_high, 3)]


def context(test_name="picai_research_test", dev_name="picai_dev_pool_eval") -> dict:
    co = load_cohorts(DATA / "splits/eval_cohorts_v1.json")
    te, dev = co[test_name], co[dev_name]
    recs = {r.key: r for r in contract.read_records(DATA / "interim/picai/full/exams.jsonl")}
    qa = json.loads((DATA / "interim/picai/full/qa_metrics.json").read_text(encoding="utf-8"))
    vol_dev = np.array([qa[k]["gland_volume_ml"] for k in dev.exam_keys], float)
    sign = -1.0 if M.auroc(np.array(dev.labels), -vol_dev) >= 0.5 else 1.0
    cuts = np.quantile(vol_dev, [1 / 3, 2 / 3])
    y = np.array(te.labels)
    vol = np.array([qa[k]["gland_volume_ml"] for k in te.exam_keys], float)
    biopsied = np.array([recs[k].label_provenance == "histopathology" for k in te.exam_keys], bool)
    pirads = np.array([recs[k].max_pirads or 0 for k in te.exam_keys], float)
    return {
        "cohort": te,
        "y": y,
        "vol_score": sign * vol,
        "vol_sign": sign,
        "tertile": np.digitize(vol, cuts),
        "cuts": cuts,
        "biopsied": biopsied,
        "pirads": pirads,
    }


def analyse(score: np.ndarray, ctx: dict) -> dict:
    y, b, t = ctx["y"], ctx["biopsied"], ctx["tertile"]
    d = M.delong_test(y, score, ctx["vol_score"])
    return {
        "auroc_all": _ci(y, score),
        "auroc_biopsy_verified": _ci(y[b], score[b]),
        "vs_gland_volume": {
            "delta_auroc": round(d["difference"], 3),
            "delong_p": round(d["p_value"], 3),
        },
        "auroc_within_gland_volume_tertiles": [
            round(M.auroc(y[t == j], score[t == j]), 3) for j in range(3)
        ],
        "spearman_with_small_gland": round(float(spearmanr(score, ctx["vol_score"]).statistic), 2),
    }


def baselines(ctx: dict) -> dict:
    y, b, t = ctx["y"], ctx["biopsied"], ctx["tertile"]
    return {
        "n": int(len(y)),
        "pos": int(y.sum()),
        "biopsy_verified_n": int(b.sum()),
        "biopsy_verified_pos": int(y[b].sum()),
        "tertile_cuts_ml_from_dev": [round(float(c), 1) for c in ctx["cuts"]],
        "tertile_n_pos": [[int((t == j).sum()), int(y[t == j].sum())] for j in range(3)],
        "gland_volume": {
            "direction": "smaller gland = higher score" if ctx["vol_sign"] < 0 else "larger",
            "auroc_all": _ci(y, ctx["vol_score"]),
            "auroc_biopsy_verified": _ci(y[b], ctx["vol_score"][b]),
        },
        "radiologist_max_pirads": {
            "note": "requires a radiologist read; context only, not an image-only model",
            "auroc_all": _ci(y, ctx["pirads"]),
            "auroc_biopsy_verified": _ci(y[b], ctx["pirads"][b]),
        },
    }


def _load_npz(spec: str, keys) -> np.ndarray:
    path, field = spec.rsplit(":", 1)
    return np.load(ROOT / path)[field]


def _load_run(experiment: str, keys) -> np.ndarray:
    runs = sorted(
        p
        for p in (ROOT / "outputs/runs").glob(f"*_{experiment}_*")
        if (p / "results/predictions_test.csv").exists()
    )
    if not runs:
        raise FileNotFoundError(experiment)
    with (runs[-1] / "results/predictions_test.csv").open(encoding="utf-8") as f:
        rows = {r["exam_key"]: float(r["logit"]) for r in csv.DictReader(f)}
    return np.array([rows[k] for k in keys])


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--name", required=True)
    ap.add_argument("--scores", nargs="*", default=[], help="label=path.npz:field (test order)")
    ap.add_argument("--runs", nargs="*", default=[], help="experiment names with test predictions")
    args = ap.parse_args()
    ctx = context()
    keys = ctx["cohort"].exam_keys
    out = {"cohort": ctx["cohort"].name, "baselines": baselines(ctx), "models": {}}
    for s in args.scores:
        label, spec = s.split("=", 1)
        out["models"][label] = analyse(_load_npz(spec, keys), ctx)
    for e in args.runs:
        out["models"][e] = analyse(_load_run(e, keys), ctx)
    path = ROOT / "outputs/reports" / f"reference_analyses_{args.name}.json"
    path.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
