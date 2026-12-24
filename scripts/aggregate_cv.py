"""Aggregate the protocol-v2 CV runs (development data only) and apply the
pre-declared selection rules (docs/EVALUATION_PROTOCOL.md §4.3, 3B-2 plan).

    python scripts/aggregate_cv.py [--allow-incomplete]

Reads the OOF results of the 12 runs ``e1cv-cnn3d-<input>-s<seed>``; never
reads test or external predictions. Writes aggregate numbers only to
``outputs/reports/e1cv_v2_aggregate.json``.

Reported, separately:
* training-seed variability: mean ± SD across seeds of each CV metric;
* patient-sampling uncertainty: the bootstrap CI of each run's pooled OOF
  metric and the per-fold spread within a run.

Selection (pre-declared): each configuration keeps its own CV-selected epoch,
Platt calibration and sensitivity-0.90 threshold. The primary input set is
chosen by the seed-averaged CV mean per-fold AUROC with the tolerance rule:
if the best input set beats the full bpMRI set by less than the seed-to-seed
SD, the full set is kept. The SD used is the larger of the two configurations'
seed SDs (operational detail, recorded in DECISIONS.md before aggregation).

Exploratory, flagged as such: late fusion (mean of the three single-sequence
OOF logits) and the learning curve.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation import metrics as M  # noqa: E402
from prostate_vlm.evaluation.cv_runs import (  # noqa: E402
    FULL,
    INPUTS,
    SEEDS,
    CVRun,
    check_aligned,
    dev_context,
    load_all,
)

N_BOOT = 2000


def ci(metric, y, s, seed=42) -> list[float]:
    b = M.bootstrap(metric, y, s, n_boot=N_BOOT, seed=seed)
    return [round(b.estimate, 4), round(b.ci_low, 4), round(b.ci_high, 4)]


def msd(xs: list[float], nd: int = 4) -> dict:
    xs = [float(x) for x in xs]
    return {
        "mean": round(st.mean(xs), nd),
        "sd": round(st.stdev(xs), nd) if len(xs) > 1 else None,
        "values": [round(x, nd) for x in xs],
    }


def fold_aurocs(y, s, fold) -> list[float]:
    return [float(M.auroc(y[fold == k], s[fold == k])) for k in sorted(set(fold.tolist()))]


def run_summary(r: CVRun, ctx: dict) -> dict:
    a = r.results["at_selected_epoch"]
    y, b = ctx["y"], ctx["biopsy_verified"]
    po = a["pooled_oof"]
    tt = a["threshold_transfer"]
    fi = r.results["fold_info"]
    return {
        "run_dir": r.run_dir.name,
        "git_commit": json.loads((r.run_dir / "metadata.json").read_text("utf-8"))["git"],
        "selected_epoch": r.selected_epoch,
        "per_fold_auroc": a["per_fold_auroc"],
        "mean_fold_auroc": round(a["mean_fold_auroc"], 4),
        "sd_fold_auroc": round(a["sd_fold_auroc"], 4),
        "pooled_oof_auroc": [round(po["auroc"][k], 4) for k in ("estimate", "ci_low", "ci_high")],
        "pooled_oof_auprc": [round(po["auprc"][k], 4) for k in ("estimate", "ci_low", "ci_high")],
        "pooled_oof_auroc_biopsy_verified": ci(M.auroc, y[b], r.logit[b]),
        "threshold_logit": r.results["threshold_logit"],
        "at_threshold_in_sample": {
            k: round(po["at_threshold"][k], 4) for k in ("sensitivity", "specificity")
        },
        "threshold_transfer": {
            "pooled_sensitivity": round(tt["pooled_transferred_sensitivity"], 4),
            "pooled_specificity": round(tt["pooled_transferred_specificity"], 4),
            "threshold_sd_across_folds": round(tt["threshold_sd_across_folds"], 4),
            "per_fold_sensitivity": [round(p["sensitivity"], 3) for p in tt["per_fold"]],
        },
        "crossfit_calibration": {
            k: round(a["crossfit_calibration"][k], 4) for k in ("brier", "ece")
        },
        "platt": r.results["platt"],
        "compute": {
            "total_runtime_s": r.results["total_runtime_s"],
            "fold_train_s": [f["train_s"] for f in fi],
            "gpu_peak_memory_gb": max(f["gpu_peak_memory_gb"] for f in fi),
            "n_parameters": r.results["n_parameters"],
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--allow-incomplete", action="store_true", help="for dry runs only")
    ap.add_argument("--out", type=Path, default=ROOT / "outputs/reports/e1cv_v2_aggregate.json")
    args = ap.parse_args()

    runs = load_all(ROOT / "outputs/runs")
    missing = [f"{i}-s{s}" for i in INPUTS for s in SEEDS if (i, s) not in runs]
    if missing and not args.allow_incomplete:
        raise SystemExit(f"missing runs: {missing}")
    keys = check_aligned(runs)
    ctx = dev_context(ROOT / "data", keys)
    y, fold = ctx["y"], next(iter(runs.values())).fold
    if not all(np.array_equal(r.label, y) for r in runs.values()):
        raise SystemExit("OOF labels differ from the cohort labels")

    per_run = {f"{i}-s{s}": run_summary(r, ctx) for (i, s), r in runs.items()}

    # ---- per configuration: training-seed variability vs patient sampling
    configs = {}
    for inp, ch in INPUTS.items():
        rs = [per_run[f"{inp}-s{s}"] for s in SEEDS if f"{inp}-s{s}" in per_run]
        if not rs:
            continue
        configs[inp] = {
            "channels": ch,
            "n_seeds": len(rs),
            "seed_variability": {
                "cv_mean_fold_auroc": msd([r["mean_fold_auroc"] for r in rs]),
                "pooled_oof_auroc": msd([r["pooled_oof_auroc"][0] for r in rs]),
                "pooled_oof_auprc": msd([r["pooled_oof_auprc"][0] for r in rs]),
                "pooled_oof_auroc_biopsy_verified": msd(
                    [r["pooled_oof_auroc_biopsy_verified"][0] for r in rs]
                ),
                "selected_epoch": msd([r["selected_epoch"] for r in rs], 1),
                "threshold_logit": msd([r["threshold_logit"] for r in rs]),
                "transferred_sensitivity": msd(
                    [r["threshold_transfer"]["pooled_sensitivity"] for r in rs]
                ),
                "transferred_specificity": msd(
                    [r["threshold_transfer"]["pooled_specificity"] for r in rs]
                ),
                "threshold_sd_across_folds": msd(
                    [r["threshold_transfer"]["threshold_sd_across_folds"] for r in rs]
                ),
                "crossfit_brier": msd([r["crossfit_calibration"]["brier"] for r in rs]),
                "crossfit_ece": msd([r["crossfit_calibration"]["ece"] for r in rs]),
            },
            "patient_sampling": {
                "pooled_oof_auroc_ci_width_mean": round(
                    st.mean(r["pooled_oof_auroc"][2] - r["pooled_oof_auroc"][1] for r in rs), 4
                ),
                "within_run_fold_sd_mean": round(st.mean(r["sd_fold_auroc"] for r in rs), 4),
            },
            "compute": {
                "runtime_s_per_cv_run": msd([r["compute"]["total_runtime_s"] for r in rs], 1),
                "gpu_peak_memory_gb": max(r["compute"]["gpu_peak_memory_gb"] for r in rs),
                "gpu_hours_total": round(
                    sum(r["compute"]["total_runtime_s"] for r in rs) / 3600, 2
                ),
            },
            "learning_curve_mean_fold_auroc_by_epoch": [
                round(float(v), 4)
                for v in np.mean(
                    [
                        runs[(inp, s)].results["mean_fold_auroc_by_epoch"]
                        for s in SEEDS
                        if (inp, s) in runs
                    ],
                    axis=0,
                )
            ],
        }

    # ---- primary CV comparison: full bpMRI vs each single sequence (descriptive)
    comparisons = {}
    if FULL in configs:
        for inp in INPUTS:
            if inp == FULL or inp not in configs:
                continue
            seeds = [s for s in SEEDS if (FULL, s) in runs and (inp, s) in runs]
            d_seed = [
                per_run[f"{FULL}-s{s}"]["mean_fold_auroc"]
                - per_run[f"{inp}-s{s}"]["mean_fold_auroc"]
                for s in seeds
            ]
            per_fold = np.mean(
                [
                    np.array(per_run[f"{FULL}-s{s}"]["per_fold_auroc"])
                    - np.array(per_run[f"{inp}-s{s}"]["per_fold_auroc"])
                    for s in seeds
                ],
                axis=0,
            )
            comparisons[f"{FULL} minus {inp}"] = {
                "difference_cv_mean_fold_auroc": msd(d_seed),
                "per_fold_difference_seed_mean": [round(float(v), 4) for v in per_fold],
                "folds_favouring_full": int((per_fold > 0).sum()),
            }

    # ---- selection (pre-declared tolerance rule)
    sel = None
    if FULL in configs:
        means = {i: c["seed_variability"]["cv_mean_fold_auroc"]["mean"] for i, c in configs.items()}
        sds = {
            i: c["seed_variability"]["cv_mean_fold_auroc"]["sd"] or 0.0 for i, c in configs.items()
        }
        best = max(means, key=means.get)
        tol = max(sds[best], sds[FULL])
        margin = means[best] - means[FULL]
        chosen = FULL if best == FULL or margin < tol else best
        sel = {
            "rule": "argmax seed-mean CV mean per-fold AUROC; keep full bpMRI unless the best "
            "beats it by >= max(seed SD of the two)",
            "seed_mean_cv_auroc": means,
            "seed_sd_cv_auroc": sds,
            "best": best,
            "margin_best_minus_full": round(margin, 4),
            "tolerance": round(tol, 4),
            "selected_primary_input": chosen,
            "complete": not missing,
        }

    # ---- final configurations to lock (each keeps its own CV epoch/threshold/Platt)
    lock = {
        f"{i}-s{s}": {
            "cv_run": per_run[f"{i}-s{s}"]["run_dir"],
            "channels": INPUTS[i],
            "seed": s,
            "epoch": per_run[f"{i}-s{s}"]["selected_epoch"],
            "threshold_logit": per_run[f"{i}-s{s}"]["threshold_logit"],
            "platt": per_run[f"{i}-s{s}"]["platt"],
        }
        for i in INPUTS
        for s in SEEDS
        if f"{i}-s{s}" in per_run
    }
    official_epoch = None
    if FULL in configs:
        official_epoch = int(
            st.median(
                per_run[f"{FULL}-s{s}"]["selected_epoch"]
                for s in SEEDS
                if f"{FULL}-s{s}" in per_run
            )
        )

    # ---- exploratory: late fusion of the single-sequence OOF logits
    late = {}
    for s in SEEDS:
        singles = [("t2w", s), ("adc", s), ("hbv", s)]
        if all(k in runs for k in singles) and (FULL, s) in runs:
            lf = np.mean([runs[k].logit for k in singles], axis=0)
            ef = runs[(FULL, s)].logit
            late[f"s{s}"] = {
                "late_fusion_mean_fold_auroc": round(float(np.mean(fold_aurocs(y, lf, fold))), 4),
                "early_fusion_mean_fold_auroc": round(float(np.mean(fold_aurocs(y, ef, fold))), 4),
                "late_fusion_pooled_auroc": ci(M.auroc, y, lf),
                "delong_late_minus_early": {
                    k: round(v, 4) for k, v in M.delong_test(y, lf, ef).items()
                },
            }

    b = ctx["biopsy_verified"]
    out = {
        "status": "complete" if not missing else f"INCOMPLETE (missing {missing})",
        "data": "development pool only (picai_dev_pool_eval OOF); no test or external data",
        "pool": {
            "n": int(len(y)),
            "pos": int(y.sum()),
            "biopsy_verified_n": int(b.sum()),
            "biopsy_verified_pos": int(y[b].sum()),
            "fold_sha256_16": next(iter(runs.values())).results["folds"]["sha256"][:16],
        },
        "context_dev_pool": {
            "note": "radiologist max PI-RADS: needs a radiologist read; context only",
            "max_pirads_auroc": ci(M.auroc, y, ctx["max_pirads"]),
            "max_pirads_auroc_biopsy_verified": ci(M.auroc, y[b], ctx["max_pirads"][b]),
        },
        "per_run": per_run,
        "configs": configs,
        "primary_comparison": comparisons,
        "selection": sel,
        "final_configurations": lock,
        "official_folds_fixed_epoch": {
            "rule": "median of the full-bpMRI CV-selected epochs over seeds",
            "epoch": official_epoch,
        },
        "exploratory_late_fusion": late,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("status", "pool", "selection")}, indent=1))
    print("->", args.out)


if __name__ == "__main__":
    main()
