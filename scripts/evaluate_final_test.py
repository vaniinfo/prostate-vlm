"""Research-test report of the 12 locked protocol-v2 final refits (written before the results).

For every locked configuration in ``configs/locks/e1cv_v2_final.lock.json``:

1. Verify that the final run used exactly the locked CV run, seed, channels,
   epoch, threshold and Platt calibration, the locked development pool and
   the locked test cohort, from a clean commit. Any mismatch is an error.
2. Per run: test AUROC / AUPRC, sensitivity, specificity, PPV, NPV (with
   patient-bootstrap CIs, as computed once by ``run_final``), PPV / NPV at the
   reference prevalence 0.51, Brier and ECE of the transferred Platt
   calibration, and compute. Plus the pre-declared reference analyses: the
   biopsy-verified subset, the gland-volume comparator (DeLong, within-tertile
   AUROC, Spearman) and radiologist max PI-RADS as context.
3. Per input: mean ± SD over seeds (training variability), reported apart
   from the mean bootstrap-CI width (patient-sampling uncertainty).
4. Paired comparisons on the same 444 patients, per seed: DeLong and paired
   bootstrap. The three "full bpMRI − single sequence" comparisons are
   pre-declared. The other three pairs are descriptive. No multiplicity
   correction; the number of comparisons is reported.

Nothing here selects or changes anything. The combined [volume + CNN]
predictor is **not** evaluated on test (not approved). Output is aggregate
only: ``outputs/reports/e1final_v2_test.json``.
"""

from __future__ import annotations

import csv
import itertools
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from reference_analyses import _ci, analyse, baselines, context  # noqa: E402

from prostate_vlm.evaluation import metrics as M  # noqa: E402
from prostate_vlm.evaluation.cv_runs import FULL, INPUTS, SEEDS, find_run  # noqa: E402

LOCK = ROOT / "configs/locks/e1cv_v2_final.lock.json"
OUT = ROOT / "outputs/reports/e1final_v2_test.json"
N_BOOT = 2000


def _r(x, n=4):
    return None if x is None else round(float(x), n)


def _est(d: dict) -> list:
    return [_r(d["estimate"]), _r(d["ci_low"]), _r(d["ci_high"])]


def load_final(key: str, lock_cfg: dict, lock: dict, keys) -> tuple[dict, np.ndarray, Path]:
    d = find_run(ROOT / "outputs/runs", f"e1final-cnn3d-{key}")
    if d is None:
        raise SystemExit(f"final run for {key} not finished")
    res = json.loads((d / "results/results.json").read_text(encoding="utf-8"))
    meta = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
    t = res.get("test")
    checks = {
        "stage": res["stage"] == "final",
        "cv_run": res["cv_run"] == lock_cfg["cv_run"],
        "seed": res["seed"] == lock_cfg["seed"],
        "channels": res["channels"] == lock_cfg["channels"],
        "epochs": res["trained_epochs"] == lock_cfg["epochs_trained_in_final_refit"],
        "threshold": res["threshold_logit"] == lock_cfg["threshold_logit"],
        "platt": res["platt"] == lock_cfg["platt"],
        "train_pool": res["train_pool"]["sha256"] == lock["data"]["train_pool"]["sha256"],
        "test_evaluated": t is not None,
        "test_cohort": t is not None
        and t["cohort_sha256"] == lock["data"]["research_test"]["sha256"],
        "git_clean": meta["git"]["dirty"] is False,
    }
    bad = [k for k, ok in checks.items() if not ok]
    if bad:
        raise SystemExit(f"{key}: final run does not match the lock: {bad}")
    with (d / "results/predictions_test.csv").open(encoding="utf-8") as fh:
        rows = {r["exam_key"]: float(r["logit"]) for r in csv.DictReader(fh)}
    if set(rows) != set(keys):
        raise SystemExit(f"{key}: test predictions do not cover the test cohort exactly")
    return {"res": res, "meta": meta, "run_dir": d.name}, np.array([rows[k] for k in keys]), d


def per_run(info: dict, logit: np.ndarray, ctx: dict, lock_cfg: dict) -> dict:
    res, t = info["res"], info["res"]["test"]
    at = t["at_threshold"]
    y, b = ctx["y"], ctx["biopsied"]
    bv = M.threshold_metrics(y[b], logit[b], lock_cfg["threshold_logit"])
    ref = analyse(logit, ctx)
    pir = M.delong_test(y[b], logit[b], ctx["pirads"][b])
    return {
        "run_dir": info["run_dir"],
        "git_commit": info["meta"]["git"]["commit"][:7],
        "cv_run": res["cv_run"],
        "trained_epochs": res["trained_epochs"],
        "threshold_logit": res["threshold_logit"],
        "auroc": _est(t["auroc"]),
        "auprc": _est(t["auprc"]),
        "sensitivity": _est(t["sensitivity_ci"]),
        "specificity": _est(t["specificity_ci"]),
        "ppv": _est(t["ppv_ci"]),
        "npv": _est(t["npv_ci"]),
        "balanced_accuracy": _est(t["balanced_accuracy_ci"]),
        "confusion": at["confusion"],
        "ppv_npv_at_prevalence_0.51": [
            _r(at["ppv_at_reference_prevalence"]),
            _r(at["npv_at_reference_prevalence"]),
        ],
        "brier": _est(t["brier_ci"]),
        "ece": _r(t["calibration"]["ece"]),
        "calibration_bins": [
            {k: _r(v) if isinstance(v, float) else v for k, v in bn.items()}
            for bn in t["calibration"]["bins"]
        ],
        "biopsy_verified": {
            "auroc": ref["auroc_biopsy_verified"],
            "sensitivity": _r(bv["sensitivity"]),
            "specificity": _r(bv["specificity"]),
        },
        "vs_gland_volume": ref["vs_gland_volume"],
        "auroc_within_gland_volume_tertiles": ref["auroc_within_gland_volume_tertiles"],
        "spearman_with_small_gland": ref["spearman_with_small_gland"],
        "vs_max_pirads_biopsy_verified_context": {
            "delta_auroc": _r(pir["difference"], 3),
            "delong_p": _r(pir["p_value"], 4),
        },
        "compute": {
            "train_runtime_s": res["train_runtime_s"],
            "total_runtime_s": res["total_runtime_s"],
            "gpu_peak_memory_gb": res["gpu_peak_memory_gb"],
            "inference_s_per_exam": res.get("inference_s_per_exam"),
        },
    }


def _ms(vals) -> dict:
    v = np.array(vals, float)
    return {"mean": _r(v.mean()), "sd": _r(v.std(ddof=1)), "values": [_r(x) for x in v]}


def per_input(runs: dict) -> dict:
    out = {}
    for inp in INPUTS:
        rs = [runs[f"{inp}-s{s}"] for s in SEEDS]
        g = {
            m: _ms([r[m][0] for r in rs])
            for m in ("auroc", "auprc", "sensitivity", "specificity", "ppv", "npv", "brier")
        }
        g["ece"] = _ms([r["ece"] for r in rs])
        g["auroc_biopsy_verified"] = _ms([r["biopsy_verified"]["auroc"][0] for r in rs])
        g["delta_auroc_vs_gland_volume"] = _ms([r["vs_gland_volume"]["delta_auroc"] for r in rs])
        out[inp] = {
            "training_seed_variability": g,
            "patient_sampling": {
                "auroc_ci_width_mean": _r(np.mean([r["auroc"][2] - r["auroc"][1] for r in rs])),
                "sensitivity_ci_width_mean": _r(
                    np.mean([r["sensitivity"][2] - r["sensitivity"][1] for r in rs])
                ),
            },
            "compute": {
                "train_runtime_s": _ms([r["compute"]["train_runtime_s"] for r in rs]),
                "gpu_peak_memory_gb": max(r["compute"]["gpu_peak_memory_gb"] for r in rs),
                "gpu_hours_total": _r(sum(r["compute"]["total_runtime_s"] for r in rs) / 3600, 2),
            },
        }
    return out


def comparisons(scores: dict, y: np.ndarray) -> dict:
    out = {}
    for a, b in itertools.combinations(INPUTS, 2):
        pre = FULL in (a, b)
        per_seed = {}
        for s in SEEDS:
            sa, sb = scores[f"{a}-s{s}"], scores[f"{b}-s{s}"]
            dl = M.delong_test(y, sa, sb)
            pb = M.paired_bootstrap_difference(M.auroc, y, sa, sb, n_boot=N_BOOT, seed=s)
            per_seed[f"s{s}"] = {
                "delta_auroc": _r(dl["difference"]),
                "delong_p": _r(dl["p_value"]),
                "paired_bootstrap_ci": [_r(pb["ci_low"]), _r(pb["ci_high"])],
            }
        out[f"{a} - {b}"] = {
            "status": "pre-declared" if pre else "descriptive (not pre-declared)",
            "delta_auroc_seed_mean": _r(np.mean([v["delta_auroc"] for v in per_seed.values()])),
            "per_seed": per_seed,
        }
    return out


def main() -> None:
    lock = json.loads(LOCK.read_text(encoding="utf-8"))
    ctx = context()
    keys = list(ctx["cohort"].exam_keys)
    runs, scores = {}, {}
    for key, lc in lock["configurations"].items():
        info, logit, _ = load_final(key, lc, lock, keys)
        runs[key] = per_run(info, logit, ctx, lc)
        scores[key] = logit
    base = baselines(ctx)
    y = ctx["y"]
    out = {
        "status": "complete",
        "cohort": {
            "name": ctx["cohort"].name,
            "sha256": lock["data"]["research_test"]["sha256"],
            "note": "already observed once under protocol v1; not an untouched test set",
        },
        "lock": {
            "file": str(LOCK.relative_to(ROOT)),
            "decisions_commit": lock["locked_decisions_commit"],
        },
        "primary_input": lock["selection"]["selected_primary_input"],
        "baselines": base,
        "per_run": runs,
        "per_input": per_input(runs),
        "paired_comparisons": {
            "n_comparisons": "6 pairs x 3 seeds; 3 pairs pre-declared (full bpMRI vs each single); "
            "no multiplicity correction",
            "results": comparisons(scores, y),
        },
        "gland_volume_test_auroc": _ci(y, ctx["vol_score"]),
        "not_evaluated": "combined [gland volume + CNN] predictor (exploratory on development "
        "only; not approved for test)",
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    pi = out["per_input"]
    for inp in INPUTS:
        g = pi[inp]["training_seed_variability"]
        print(
            f"{inp:12s} AUROC {g['auroc']['mean']:.3f} ± {g['auroc']['sd']:.3f}  "
            f"sens {g['sensitivity']['mean']:.3f}  spec {g['specificity']['mean']:.3f}"
        )
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
