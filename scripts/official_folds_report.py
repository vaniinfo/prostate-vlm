"""Aggregate the official PI-CAI 5-fold runs, apart from the research split.

For full bpMRI (fixed epoch index 25, D-22.5) and HBV (fixed epoch index 22,
D-24.17), seeds 42/43/44:

* per run: per-fold AUROC (bootstrap CI) and AUPRC, mean ± SD over folds,
  and the pooled AUROC over the 5 fold models (descriptive only);
* per input: mean ± SD over seeds of the mean fold AUROC (training seed
  variability), next to the mean fold SD (fold/patient sampling);
* overlap of every official fold with the research-split cohorts (patient
  counts only).

Threshold-free metrics only. Never pooled with research-split results. Not
comparable to the PI-CAI leaderboard: no lesion-level detection, different
labels and scoring, public training data only. Output is aggregate only:
``outputs/reports/e1off_v2_official_folds.json``.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation.cohorts import load_cohorts  # noqa: E402
from prostate_vlm.evaluation.cv_runs import SEEDS, find_run  # noqa: E402

ARMS = {
    "t2w-hbv-adc": {"epoch": 25, "status": "pre-declared (D-22.5)"},
    "hbv": {"epoch": 22, "status": "selected primary input; same median rule (D-24.17)"},
}
OUT = ROOT / "outputs/reports/e1off_v2_official_folds.json"


def _r(x, n=4):
    return round(float(x), n)


def overlap() -> list[dict]:
    co = load_cohorts(ROOT / "data/splits/eval_cohorts_v1.json")
    test = set(co["picai_research_test"].patient_keys)
    dev = set(co["picai_dev_pool_eval"].patient_keys)
    rows = []
    for k in range(5):
        va, tr = co[f"picai_official_fold{k}"], co[f"picai_official_fold{k}_trainside"]
        vp, tp = set(va.patient_keys), set(tr.patient_keys)
        rows.append(
            {
                "fold": k,
                "val_patients": len(vp),
                "val_pos": int(sum(va.labels)),
                "val_patients_in_research_test": len(vp & test),
                "val_patients_in_dev_pool": len(vp & dev),
                "trainside_exams": len(tr.labels),
                "trainside_patients_in_research_test": len(tp & test),
            }
        )
    return rows


def main() -> None:
    runs, per_input = {}, {}
    for inp, arm in ARMS.items():
        means = []
        for s in SEEDS:
            d = find_run(ROOT / "outputs/runs", f"e1off-cnn3d-{inp}-s{s}")
            if d is None:
                raise SystemExit(f"official run {inp}-s{s} not finished")
            res = json.loads((d / "results/results.json").read_text(encoding="utf-8"))
            meta = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
            if res["fixed_epoch"] != arm["epoch"] or res["seed"] != s or meta["git"]["dirty"]:
                raise SystemExit(f"{inp}-s{s}: epoch/seed/clean-tree mismatch")
            runs[f"{inp}-s{s}"] = {
                "run_dir": d.name,
                "git_commit": meta["git"]["commit"][:7],
                "fixed_epoch_index": res["fixed_epoch"],
                "per_fold": [
                    {
                        "fold": p["fold"],
                        "n": p["n"],
                        "pos": p["pos"],
                        "auroc": [
                            _r(p["auroc"]["estimate"]),
                            _r(p["auroc"]["ci_low"]),
                            _r(p["auroc"]["ci_high"]),
                        ],
                        "auprc": p["auprc"],
                        "train_s": p["train_s"],
                    }
                    for p in res["per_fold"]
                ],
                "mean_fold_auroc": _r(res["mean_fold_auroc"]),
                "sd_fold_auroc": _r(res["sd_fold_auroc"]),
                "mean_fold_auprc": _r(np.mean([p["auprc"] for p in res["per_fold"]])),
                "pooled_auroc_descriptive": _r(res["pooled_auroc"]),
                "total_runtime_s": res["total_runtime_s"],
            }
            means.append(res["mean_fold_auroc"])
        rs = [runs[f"{inp}-s{s}"] for s in SEEDS]
        per_input[inp] = {
            **arm,
            "mean_fold_auroc_over_seeds": {
                "mean": _r(np.mean(means)),
                "sd": _r(np.std(means, ddof=1)),
                "values": [_r(m) for m in means],
            },
            "mean_within_run_fold_sd": _r(np.mean([r["sd_fold_auroc"] for r in rs])),
            "mean_fold_auprc_over_seeds": _r(np.mean([r["mean_fold_auprc"] for r in rs])),
            "gpu_hours_total": _r(sum(r["total_runtime_s"] for r in rs) / 3600, 2),
        }
    out = {
        "status": "complete",
        "protocol": "official PI-CAI 5-fold (picai_baseline 2f31d8e); separate from research split",
        "not_comparable": "not the PI-CAI leaderboard: patient-level classification only, public "
        "training data, research labels; no direct comparability claimed",
        "overlap_with_research_split": overlap(),
        "overlap_note": "every research-test patient is in exactly one official validation fold "
        "and in the training side of the other four; the fixed epochs were chosen on the "
        "development pool, which overlaps the official validation folds",
        "per_input": per_input,
        "per_run": runs,
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    for inp, v in per_input.items():
        m = v["mean_fold_auroc_over_seeds"]
        print(f"{inp:12s} epoch {v['epoch']}: mean fold AUROC {m['mean']:.3f} ± {m['sd']:.3f}")
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
