"""Pre-declared analysis of the threshold-correction nested CV (development only).

Protocol: docs/THRESHOLD_CORRECTION_PROTOCOL.md (with amendment 1, D-24.21).
Committed before any nested result exists. Reads only development-pool runs:

* ``e1cv-cnn3d-<inp>-s<seed>``          stored outer-fold models (per-epoch OOF logits)
* ``e1nest-cnn3d-<inp>-s<seed>-o<k>``   inner models of outer fold k
* ``e1verify-cnn3d-<inp>-s<seed>-f0``   integrity check (retrained CV fold 0)

For each configuration (HBV, full bpMRI) x seed x outer fold k (15 replicates):

1. e_in = argmax of the 3-epoch moving average of the mean inner-fold AUROC,
   from the inner OOF logits only (outer fold k unused).
2. t = smallest threshold with sensitivity >= 0.90 on the pooled inner OOF at e_in.
3. Methods, scored on outer fold k at epoch e_in:
   A  stored CV model of outer fold k (trained on all 4 inner folds), threshold t;
   B  mean logit of the 4 inner models, threshold t;
   C  mean over inner models j of (logit_j - t_j), t_j = model j's own
      sensitivity-0.90 threshold on its inner held-out fold; flag if > 0.

Decision rule (per configuration; protocol section 4): B or C replaces A only if
mean |sens - 0.90| is lower by >= 0.03, the SD of sensitivity is lower by >= 25%
(relative) and mean AUROC is not lower by > 0.01; both qualify -> lower mean
|delta sens|; tie within 0.005 -> B. Otherwise A is kept and the operating point
is reported as not reliably transferable.

Secondary, pre-declared (external-protocol item 2): volume + CNN combination.
Logistic regression on [gland volume, CNN logit] (standardized, C = 1e6, the
D-24.4 recipe) fitted on the pooled inner OOF at e_in, applied to outer fold k
with A logits and with B logits; compared with volume alone and CNN alone.
Feasibility (development part): mean AUROC(combined, A) - AUROC(volume) > 0 and
the paired difference positive in >= 10 of 15 replicates for HBV.

The integrity check must pass (bitwise, or max |diff| <= 1e-5) for every
configuration and seed before any method comparison is reported.

Output (aggregate only): outputs/reports/threshold_correction_v1.json
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation import metrics as M  # noqa: E402
from prostate_vlm.evaluation.cohorts import load_cohorts  # noqa: E402
from prostate_vlm.evaluation.cv_runs import SEEDS, experiment_name, find_run  # noqa: E402
from prostate_vlm.training.cv import select_epoch  # noqa: E402

CONFIGS = ("hbv", "t2w-hbv-adc")
TARGET = 0.90
RUNS = ROOT / "outputs/runs"
OUT = ROOT / "outputs/reports/threshold_correction_v1.json"
RULE = {"min_abs_gain": 0.03, "min_sd_rel_reduction": 0.25, "max_auroc_loss": 0.01, "tie": 0.005}


def _r(x, n=4):
    return round(float(x), n)


def _load(name: str, what: str) -> tuple[Path, dict]:
    d = find_run(RUNS, name)
    if d is None:
        raise SystemExit(f"{what} run {name} not finished")
    return d, json.loads((d / "results/results.json").read_text(encoding="utf-8"))


def _op(y, flag) -> dict:
    flag = np.asarray(flag, bool)
    return {
        "sens": float(flag[y == 1].mean()),
        "spec": float((~flag)[y == 0].mean()),
        "flagged": float(flag.mean()),
    }


def _combo(vol_in, s_in, y_in, vol_out, s_out) -> np.ndarray:
    x_in = np.c_[vol_in, s_in]
    sc = StandardScaler().fit(x_in)
    lr = LogisticRegression(C=1e6, max_iter=1000).fit(sc.transform(x_in), y_in)
    return lr.decision_function(sc.transform(np.c_[vol_out, s_out]))


def volumes(pool) -> np.ndarray:
    qa = json.loads((ROOT / "data/interim/picai/full/qa_metrics.json").read_text(encoding="utf-8"))
    return np.array([qa[k]["gland_volume_ml"] for k in pool.exam_keys], float)


def replicate(inp: str, seed: int, k: int, oof_outer: np.ndarray, y_all, vol_all) -> dict:
    d, res = _load(f"e1nest-cnn3d-{inp}-s{seed}-o{k}", "nested")
    z = np.load(d / "results/nested_logits.npz")
    inner_oof, inner_fold, y_in = z["inner_oof"], z["inner_fold"], z["inner_y"].astype(int)
    rows_in, rows_out, outer = z["inner_rows"], z["outer_rows"], z["outer_logits"]
    if not np.array_equal(y_in, y_all[rows_in]):
        raise SystemExit("inner labels do not match the evaluation pool")
    if (inner_fold == k).any() or set(rows_in) & set(rows_out):
        raise SystemExit("outer fold present in inner data")
    ids = z["inner_ids"].tolist()
    per_fold = np.array(
        [
            [
                M.auroc(y_in[inner_fold == j], inner_oof[e, inner_fold == j])
                for e in range(len(inner_oof))
            ]
            for j in ids
        ]
    )
    e_in, _ = select_epoch(per_fold, 3)
    s_in = inner_oof[e_in].astype(float)
    t = M.threshold_for_sensitivity(y_in, s_in, TARGET)
    y_out = y_all[rows_out]
    a = oof_outer[e_in, rows_out].astype(float)
    b = outer[:, e_in].astype(float).mean(0)
    t_j = [
        M.threshold_for_sensitivity(y_in[inner_fold == j], s_in[inner_fold == j], TARGET)
        for j in ids
    ]
    c = np.mean([outer[m, e_in].astype(float) - t_j[m] for m in range(len(ids))], axis=0)
    vin, vout = vol_all[rows_in], vol_all[rows_out]
    combo_a = _combo(vin, s_in, y_in, vout, a)
    combo_b = _combo(vin, s_in, y_in, vout, b)
    return {
        "seed": seed,
        "outer_fold": k,
        "inner_selected_epoch": e_in,
        "threshold_inner_oof": _r(t),
        "A": {**_op(y_out, a >= t), "auroc": M.auroc(y_out, a)},
        "B": {**_op(y_out, b >= t), "auroc": M.auroc(y_out, b)},
        "C": {**_op(y_out, c > 0), "auroc": M.auroc(y_out, c)},
        "combo": {
            "volume_auroc": M.auroc(y_out, -vout),
            "cnn_A_auroc": M.auroc(y_out, a),
            "combined_A_auroc": M.auroc(y_out, combo_a),
            "combined_B_auroc": M.auroc(y_out, combo_b),
        },
        "runtime_s": res["total_runtime_s"],
    }


def summarise(reps: list[dict]) -> dict:
    out = {}
    for m in "ABC":
        sens = np.array([r[m]["sens"] for r in reps])
        out[m] = {
            "mean_abs_dev_sens": _r(np.mean(np.abs(sens - TARGET))),
            "sd_sens": _r(np.std(sens, ddof=1)),
            "mean_sens": _r(sens.mean()),
            "range_sens": [_r(sens.min()), _r(sens.max())],
            "mean_spec": _r(np.mean([r[m]["spec"] for r in reps])),
            "mean_flagged": _r(np.mean([r[m]["flagged"] for r in reps])),
            "mean_auroc": _r(np.mean([r[m]["auroc"] for r in reps])),
        }
    return out


def decide(s: dict) -> dict:
    a = s["A"]
    ok = {}
    for m in "BC":
        x = s[m]
        ok[m] = {
            "abs_gain": _r(a["mean_abs_dev_sens"] - x["mean_abs_dev_sens"]),
            "sd_rel_reduction": _r(1 - x["sd_sens"] / a["sd_sens"]) if a["sd_sens"] > 0 else 0.0,
            "auroc_loss": _r(a["mean_auroc"] - x["mean_auroc"]),
        }
        ok[m]["qualifies"] = (
            ok[m]["abs_gain"] >= RULE["min_abs_gain"]
            and ok[m]["sd_rel_reduction"] >= RULE["min_sd_rel_reduction"]
            and ok[m]["auroc_loss"] <= RULE["max_auroc_loss"]
        )
    q = [m for m in "BC" if ok[m]["qualifies"]]
    if not q:
        sel = "A"
    elif len(q) == 1:
        sel = q[0]
    else:
        db, dc = s["B"]["mean_abs_dev_sens"], s["C"]["mean_abs_dev_sens"]
        sel = "B" if abs(db - dc) <= RULE["tie"] or db < dc else "C"
    return {"criteria": ok, "selected": sel, "rule": RULE}


def main() -> None:
    co = load_cohorts(ROOT / "data/splits/eval_cohorts_v1.json")
    pool = co["picai_dev_pool_eval"]
    y_all = np.asarray(pool.labels, int)
    vol_all = volumes(pool)
    report = {"status": "complete", "target_sensitivity": TARGET, "configs": {}}
    for inp in CONFIGS:
        integrity, reps = [], []
        for seed in SEEDS:
            cv_dir, cv_res = _load(experiment_name(inp, seed), "CV")
            _, v = _load(f"e1verify-cnn3d-{inp}-s{seed}-f0", "verify")
            if v["cv_run"] != cv_dir.name:
                raise SystemExit(f"verify run of {inp}-s{seed} checked a different CV run")
            integrity.append(
                {
                    k: v[k]
                    for k in ("seed", "fold", "bitwise_identical", "max_abs_diff", "within_1e-5")
                }
            )
            oof = np.load(cv_dir / "results/oof_logits_by_epoch.npy")
            reps += [replicate(inp, seed, k, oof, y_all, vol_all) for k in range(5)]
        passed = all(i["bitwise_identical"] or i["within_1e-5"] for i in integrity)
        s = summarise(reps)
        cmb = {
            key: _r(np.mean([r["combo"][key] for r in reps]))
            for key in ("volume_auroc", "cnn_A_auroc", "combined_A_auroc", "combined_B_auroc")
        }
        diff = np.array([r["combo"]["combined_A_auroc"] - r["combo"]["volume_auroc"] for r in reps])
        cmb["combined_A_minus_volume_mean"] = _r(diff.mean())
        cmb["combined_A_minus_volume_positive_replicates"] = int((diff > 0).sum())
        cmb["development_feasible"] = bool(diff.mean() > 0 and (diff > 0).sum() >= 10)
        report["configs"][inp] = {
            "integrity_check": {"passed": passed, "runs": integrity},
            "summary": s if passed else "withheld: integrity check failed",
            "decision": decide(s) if passed else None,
            "combined_volume_cnn": cmb if passed else None,
            "replicates": reps if passed else None,
            "gpu_hours_nested": _r(sum(r["runtime_s"] for r in reps) / 3600, 2),
        }
    OUT.write_text(json.dumps(report, indent=1), encoding="utf-8")
    for inp, r in report["configs"].items():
        print(inp, "integrity", r["integrity_check"]["passed"])
        if r["decision"]:
            for m in "ABC":
                print(" ", m, r["summary"][m])
            print("  selected:", r["decision"]["selected"], r["decision"]["criteria"])
            print("  combo:", r["combined_volume_cnn"])
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
