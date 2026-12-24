"""Does the CNN add information beyond gland volume? Development data only.

    python scripts/gland_volume_dev_analysis.py [--allow-incomplete]

Uses the protocol-v2 OOF logits of each CV run (``picai_dev_pool_eval``,
1,031 patients) and the AI gland volume (Bosma22b mask, qa_metrics). Writes
aggregate numbers only to ``outputs/reports/gland_volume_dev_v2.json``.

Arms, each scored out-of-fold on the SAME 5 development folds:
* ``volume``   - logistic regression (LR) on standardized gland volume;
* ``cnn``      - the CNN OOF logit at the CV-selected epoch (no refitting);
* ``combined`` - LR on [standardized gland volume, CNN OOF logit].
Each LR is fitted on 4 folds and applied to the 5th (cross-fitted). The CNN
logits fed to the LR are themselves OOF, so no patient's own label reaches
its own score.

Pre-declared (docs/PHASE_3_EXPERIMENT_PLAN.md, gland-volume comparator and
reference-standard analyses): DeLong CNN vs volume; AUROC within gland-volume
tertiles (cuts from the development pool); incremental value, i.e. OOF AUROC
of [volume] vs [volume + CNN]; everything also on the biopsy-verified subset;
radiologist max PI-RADS as context.

Exploratory (flagged ``exploratory`` in the output): log-volume sensitivity
analysis, paired-bootstrap CI of the incremental AUROC, nested-LR likelihood
ratio test (in-sample, descriptive), Spearman correlation within each label
class, combined-model AUROC within tertiles, and the reference-standard
split (positives vs biopsied negatives, positives vs MRI-negative
unbiopsied negatives).

An association between the CNN score and gland volume is NOT evidence that
the CNN uses volume as a shortcut: small glands genuinely carry higher csPCa
risk and a lesion occupies a larger share of a small gland.
"""

from __future__ import annotations

import argparse
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np
from scipy.stats import chi2, spearmanr
from sklearn.linear_model import LogisticRegression

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation import metrics as M  # noqa: E402
from prostate_vlm.evaluation.cv_runs import (  # noqa: E402
    INPUTS,
    SEEDS,
    check_aligned,
    dev_context,
    load_all,
)

N_BOOT = 2000


def r4(x) -> float:
    return round(float(x), 4)


def ci(y, s) -> list[float]:
    b = M.bootstrap(M.auroc, y, s, n_boot=N_BOOT, seed=42)
    return [r4(b.estimate), r4(b.ci_low), r4(b.ci_high)]


def crossfit_lr(X: np.ndarray, y: np.ndarray, fold: np.ndarray) -> np.ndarray:
    """OOF probabilities: standardize and fit on 4 folds, predict the 5th."""
    out = np.empty(len(y))
    for k in np.unique(fold):
        tr, te = fold != k, fold == k
        mu, sd = X[tr].mean(0), X[tr].std(0)
        lr = LogisticRegression(C=1e6, max_iter=1000).fit((X[tr] - mu) / sd, y[tr])
        out[te] = lr.predict_proba((X[te] - mu) / sd)[:, 1]
    return out


def loglik(X: np.ndarray, y: np.ndarray) -> float:
    Xs = (X - X.mean(0)) / X.std(0)
    p = LogisticRegression(C=1e6, max_iter=1000).fit(Xs, y).predict_proba(Xs)[:, 1]
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return float(np.sum(y * np.log(p) + (1 - y) * np.log(1 - p)))


def arms_for(vol: np.ndarray, logit: np.ndarray, y, fold) -> dict[str, np.ndarray]:
    return {
        "volume": crossfit_lr(vol[:, None], y, fold),
        "cnn": logit,
        "combined": crossfit_lr(np.c_[vol, logit], y, fold),
    }


def fold_mean(y, s, fold) -> float:
    return float(np.mean([M.auroc(y[fold == k], s[fold == k]) for k in np.unique(fold)]))


def analyse(logit, ctx, fold, tert) -> dict:
    y, b, vol = ctx["y"], ctx["biopsy_verified"], ctx["gland_volume_ml"]
    a = arms_for(vol, logit, y, fold)
    small = -vol
    d_cv = M.delong_test(y, a["cnn"], a["volume"])
    inc = M.paired_bootstrap_difference(
        M.auroc, y, a["combined"], a["volume"], n_boot=N_BOOT, seed=42
    )
    ll0, ll1 = loglik(vol[:, None], y), loglik(np.c_[vol, logit], y)
    lr_stat = 2 * (ll1 - ll0)
    logv = np.log(vol)
    a_log = arms_for(logv, logit, y, fold)
    neg = y == 0
    biopsied_neg, mri_neg = neg & b, neg & ~b
    pos = y == 1
    out = {
        "pre_declared": {
            "auroc": {k: ci(y, s) for k, s in a.items()},
            "mean_fold_auroc": {k: r4(fold_mean(y, s, fold)) for k, s in a.items()},
            "delong_cnn_vs_volume": {k: r4(v) for k, v in d_cv.items()},
            "incremental_value_combined_minus_volume": r4(
                M.auroc(y, a["combined"]) - M.auroc(y, a["volume"])
            ),
            "auroc_within_volume_tertiles": {
                k: [r4(M.auroc(y[tert == j], a[k][tert == j])) for j in range(3)]
                for k in ("cnn", "volume")
            },
            "biopsy_verified": {
                "auroc": {k: ci(y[b], s[b]) for k, s in a.items()},
                "delong_cnn_vs_volume": {
                    k: r4(v) for k, v in M.delong_test(y[b], a["cnn"][b], a["volume"][b]).items()
                },
                "incremental_value_combined_minus_volume": r4(
                    M.auroc(y[b], a["combined"][b]) - M.auroc(y[b], a["volume"][b])
                ),
            },
        },
        "exploratory": {
            "incremental_paired_bootstrap": {
                k: r4(inc[k]) for k in ("estimate", "ci_low", "ci_high", "p_value")
            },
            "combined_minus_cnn": r4(M.auroc(y, a["combined"]) - M.auroc(y, a["cnn"])),
            "nested_lr_test_in_sample": {"lr_stat": r4(lr_stat), "p": float(chi2.sf(lr_stat, 1))},
            "log_volume_sensitivity": {
                "auroc": {k: ci(y, s) for k, s in a_log.items()},
                "incremental_value": r4(
                    M.auroc(y, a_log["combined"]) - M.auroc(y, a_log["volume"])
                ),
            },
            "spearman_cnn_vs_small_gland": {
                "all": r4(spearmanr(logit, small).statistic),
                "positives": r4(spearmanr(logit[pos], small[pos]).statistic),
                "negatives": r4(spearmanr(logit[neg], small[neg]).statistic),
            },
            "combined_auroc_within_volume_tertiles": [
                r4(M.auroc(y[tert == j], a["combined"][tert == j])) for j in range(3)
            ],
            "reference_standard_split": {
                "positives_vs_biopsied_negatives": {
                    k: r4(M.auroc(y[pos | biopsied_neg], s[pos | biopsied_neg]))
                    for k, s in a.items()
                },
                "positives_vs_mri_negative_unbiopsied": {
                    k: r4(M.auroc(y[pos | mri_neg], s[pos | mri_neg])) for k, s in a.items()
                },
            },
        },
    }
    return out


def collect(results: list[dict], path: list[str]) -> list[float]:
    vals = []
    for r in results:
        v = r
        for p in path:
            v = v[p]
        vals.append(v[0] if isinstance(v, list) else v)
    return vals


def msd(xs) -> dict:
    xs = [float(x) for x in xs]
    return {
        "mean": r4(st.mean(xs)),
        "sd": r4(st.stdev(xs)) if len(xs) > 1 else None,
        "values": [r4(x) for x in xs],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--allow-incomplete", action="store_true", help="for dry runs only")
    ap.add_argument("--out", type=Path, default=ROOT / "outputs/reports/gland_volume_dev_v2.json")
    args = ap.parse_args()

    runs = load_all(ROOT / "outputs/runs")
    missing = [f"{i}-s{s}" for i in INPUTS for s in SEEDS if (i, s) not in runs]
    if missing and not args.allow_incomplete:
        raise SystemExit(f"missing runs: {missing}")
    keys = check_aligned(runs)
    ctx = dev_context(ROOT / "data", keys)
    y, b, vol = ctx["y"], ctx["biopsy_verified"], ctx["gland_volume_ml"]
    fold = next(iter(runs.values())).fold
    cuts = np.quantile(vol, [1 / 3, 2 / 3])
    tert = np.digitize(vol, cuts)
    neg = y == 0

    per_run = {f"{i}-s{s}": analyse(r.logit, ctx, fold, tert) for (i, s), r in runs.items()}
    by_input = {}
    for inp in INPUTS:
        rs = [per_run[f"{inp}-s{s}"] for s in SEEDS if f"{inp}-s{s}" in per_run]
        if not rs:
            continue
        P = ["pre_declared"]
        by_input[inp] = {
            "n_seeds": len(rs),
            "cnn_auroc": msd(collect(rs, [*P, "auroc", "cnn"])),
            "combined_auroc": msd(collect(rs, [*P, "auroc", "combined"])),
            "incremental_value": msd(collect(rs, [*P, "incremental_value_combined_minus_volume"])),
            "delong_cnn_minus_volume": msd(collect(rs, [*P, "delong_cnn_vs_volume", "difference"])),
            "delong_p": [r["pre_declared"]["delong_cnn_vs_volume"]["p_value"] for r in rs],
            "incremental_bootstrap_ci": [
                [
                    r["exploratory"]["incremental_paired_bootstrap"][k]
                    for k in ("estimate", "ci_low", "ci_high")
                ]
                for r in rs
            ],
            "biopsy_verified_cnn_auroc": msd(collect(rs, [*P, "biopsy_verified", "auroc", "cnn"])),
            "biopsy_verified_incremental_value": msd(
                collect(rs, [*P, "biopsy_verified", "incremental_value_combined_minus_volume"])
            ),
            "spearman_all": msd(collect(rs, ["exploratory", "spearman_cnn_vs_small_gland", "all"])),
            "cnn_auroc_within_tertiles_seed_mean": [
                r4(st.mean(r["pre_declared"]["auroc_within_volume_tertiles"]["cnn"][j] for r in rs))
                for j in range(3)
            ],
        }

    out = {
        "status": "complete" if not missing else f"INCOMPLETE (missing {missing})",
        "data": "development pool only (picai_dev_pool_eval OOF, 5 folds); "
        "no test or external data",
        "volume_source": "AI gland mask (Bosma22b) volume from qa_metrics; label-independent",
        "lr": "sklearn LogisticRegression C=1e6 (effectively unpenalized), standardized on the "
        "4 training folds",
        "pool": {
            "n": int(len(y)),
            "pos": int(y.sum()),
            "biopsy_verified_n": int(b.sum()),
            "biopsy_verified_pos": int(y[b].sum()),
        },
        "tertiles": {
            "cuts_ml": [round(float(c), 1) for c in cuts],
            "n_pos": [[int((tert == j).sum()), int(y[tert == j].sum())] for j in range(3)],
        },
        "volume_by_group_median_ml": {
            "positives": round(float(np.median(vol[y == 1])), 1),
            "biopsied_negatives": round(float(np.median(vol[neg & b])), 1),
            "mri_negative_unbiopsied": round(float(np.median(vol[neg & ~b])), 1),
        },
        "volume_only": {
            "raw_small_gland_auroc": ci(y, -vol),
            "raw_small_gland_auroc_biopsy_verified": ci(y[b], -vol[b]),
            "within_tertiles_raw": [r4(M.auroc(y[tert == j], -vol[tert == j])) for j in range(3)],
        },
        "context_max_pirads": {
            "note": "needs a radiologist read; context only",
            "auroc": ci(y, ctx["max_pirads"]),
            "auroc_biopsy_verified": ci(y[b], ctx["max_pirads"][b]),
        },
        "by_input": by_input,
        "per_run": per_run,
        "interpretation_rule": "association with gland volume is not by itself evidence of a "
        "shortcut; incremental value is judged by the OOF AUROC gain of [volume + CNN] over "
        "[volume] and its CI",
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(
        json.dumps(
            {
                k: out[k]
                for k in ("status", "pool", "tertiles", "volume_only", "volume_by_group_median_ml")
            },
            indent=1,
        )
    )
    for i, v in by_input.items():
        print(
            i,
            "cnn",
            v["cnn_auroc"]["mean"],
            "combined",
            v["combined_auroc"]["mean"],
            "inc",
            v["incremental_value"]["mean"],
        )
    print("->", args.out)


if __name__ == "__main__":
    main()
