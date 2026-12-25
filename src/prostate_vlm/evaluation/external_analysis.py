"""Statistics engine of the external evaluation protocol (v0.3, §5-6).

Pure functions on arrays, so the whole analysis can be tested on synthetic and
development data before any external outcome is read. Key rule: one matrix of
patient-level bootstrap resamples is generated once and shared by every model,
seed, ensemble and baseline (paired by construction).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from scipy import optimize, stats

from prostate_vlm.evaluation import metrics as M

REFERENCE_PREVALENCES = (0.28, 0.51)
MIN_PER_CLASS = 20
THRESHOLD_NOTE = (
    "The locked threshold did not hold its target sensitivity on the internal test "
    "(0.68-1.00, D-24.18). These numbers describe this operating point only."
)
FULL_BPMRI_NOTE = (
    "Full bpMRI: the threshold-correction experiment kept method A, whose operating point "
    "is not reliably transferable (development sensitivity 0.67-1.00; D-24.24)."
)
METHOD_C_NOTE = (
    "Method C is a distinct predictor: an ensemble of the 5 CV fold models per seed, "
    "score = mean_f(logit_f - t_f), flag if > 0. It is not a recalibrated threshold for "
    "the final refit (method A). Pre-specified secondary analysis; A remains the original "
    "comparator. Higher sensitivity is bought with lower specificity; neither method is "
    "selected on external results."
)
SCENARIO_NOTE = (
    "PPV/NPV at 0.28 (PI-CAI development) and 0.51 (this cohort) are illustrative "
    "scenarios from Bayes' rule, not estimates for any clinical population."
)


def _r(x, n=4):
    return None if x is None or not np.isfinite(x) else round(float(x), n)


# ------------------------------------------------------------- resampling
def bootstrap_indices(y: np.ndarray, n_boot: int, seed: int) -> tuple[np.ndarray, int]:
    """[n_boot, n] patient indices; a draw lacking a class is redrawn (counted)."""
    rng = np.random.default_rng(seed)
    y = np.asarray(y)
    n, out, redrawn = len(y), np.empty((n_boot, len(y)), np.int32), 0
    for b in range(n_boot):
        while True:
            idx = rng.integers(0, n, n)
            if 0 < y[idx].sum() < n:
                break
            redrawn += 1
        out[b] = idx
    return out, redrawn


def fast_auroc(y: np.ndarray, s: np.ndarray) -> float:
    """Mann-Whitney AUROC with midranks (identical to sklearn's roc_auc_score)."""
    pos = y == 1
    n1, n0 = int(pos.sum()), int((~pos).sum())
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = stats.rankdata(s)
    return float((r[pos].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def boot_metric(fn, y, s, idx, mask=None) -> np.ndarray:
    """Metric on each shared resample; ``mask`` restricts to a subgroup."""
    out = np.empty(len(idx))
    for b, ii in enumerate(idx):
        if mask is not None:
            ii = ii[mask[ii]]
        out[b] = fn(y[ii], s[ii])
    return out


def _ci(v: np.ndarray) -> list:
    v = v[np.isfinite(v)]
    return [_r(np.percentile(v, 2.5)), _r(np.percentile(v, 97.5))] if len(v) else [None, None]


def boot_p(diff: np.ndarray) -> float:
    d = diff[np.isfinite(diff)]
    p = 2 * min((d <= 0).mean(), (d >= 0).mean())
    return float(min(1.0, max(p, 1 / len(d))))


def holm(ps: Sequence[float]) -> list[float]:
    order = np.argsort(ps)
    m, adj, running = len(ps), np.empty(len(ps)), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * ps[i]))
        adj[i] = running
    return adj.tolist()


# ------------------------------------------------------------- per-seed summaries
def seed_auroc(y, seeds: Sequence[np.ndarray], idx, fn=fast_auroc, mask=None) -> dict:
    sel = np.ones(len(y), bool) if mask is None else mask
    point = [fn(y[sel], s[sel]) for s in seeds]
    boots = np.stack([boot_metric(fn, y, s, idx, mask) for s in seeds])
    mean_boot = boots.mean(0)
    return {
        "per_seed": [_r(p) for p in point],
        "mean": _r(np.mean(point)),
        "sd_over_seeds": _r(np.std(point, ddof=1)) if len(point) > 1 else None,
        "ci_of_mean": _ci(mean_boot),
        "_boot_mean": mean_boot,
    }


def single(y, s, idx, fn=fast_auroc, mask=None) -> dict:
    sel = np.ones(len(y), bool) if mask is None else mask
    b = boot_metric(fn, y, s, idx, mask)
    return {"estimate": _r(fn(y[sel], s[sel])), "ci": _ci(b), "_boot": b}


def compare(a: dict, b: dict) -> dict:
    """Difference of two bootstrapped estimates sharing the same resamples."""
    ka = "_boot_mean" if "_boot_mean" in a else "_boot"
    kb = "_boot_mean" if "_boot_mean" in b else "_boot"
    ea = a["mean"] if "mean" in a else a["estimate"]
    eb = b["mean"] if "mean" in b else b["estimate"]
    d = a[ka] - b[kb]
    return {"difference": _r(ea - eb), "ci": _ci(d), "bootstrap_p": _r(boot_p(d))}


def strip(o: Any) -> Any:
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not k.startswith("_")}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o


# ------------------------------------------------------------- threshold & calibration
def operating_point(y, logit, thr: float, idx, strict: bool = False) -> dict:
    """Flag = logit >= thr (method A), or logit > thr when ``strict`` (method C)."""
    flag = logit > thr if strict else logit >= thr

    def sens(yy, ff):
        return ff[yy == 1].mean() if (yy == 1).any() else np.nan

    def spec(yy, ff):
        return (~ff)[yy == 0].mean() if (yy == 0).any() else np.nan

    def ppv(yy, ff):
        return yy[ff].mean() if ff.any() else np.nan

    def npv(yy, ff):
        return 1 - yy[~ff].mean() if (~ff).any() else np.nan

    out = {}
    for name, fn in (("sensitivity", sens), ("specificity", spec), ("ppv", ppv), ("npv", npv)):
        out[name] = {"estimate": _r(fn(y, flag)), "ci": _ci(boot_metric(fn, y, flag, idx))}
    se, sp = out["sensitivity"]["estimate"], out["specificity"]["estimate"]
    out["scenario_ppv_npv"] = {
        str(p): [_r(v) for v in M.ppv_npv_at_prevalence(se, sp, p)] for p in REFERENCE_PREVALENCES
    }
    out["fraction_flagged"] = _r(flag.mean())
    return out


def calibration(y, logit, platt: Mapping[str, float]) -> dict:
    lp = platt["coef"] * logit + platt["intercept"]
    prob = 1 / (1 + np.exp(-lp))
    cal = M.calibration_curve(y, prob)

    def nll_offset(a):
        p = 1 / (1 + np.exp(-(a + lp)))
        return -np.sum(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))

    citl = optimize.minimize_scalar(nll_offset, bounds=(-10, 10), method="bounded").x

    def nll_slope(w):
        p = 1 / (1 + np.exp(-(w[0] + w[1] * lp)))
        return -np.sum(y * np.log(p + 1e-12) + (1 - y) * np.log(1 - p + 1e-12))

    slope = optimize.minimize(nll_slope, x0=[0.0, 1.0], method="Nelder-Mead").x[1]
    return {
        "brier": _r(cal["brier"]),
        "ece": _r(cal["ece"]),
        "calibration_in_the_large": _r(citl),
        "calibration_slope": _r(slope),
        "bins": cal["bins"],
    }


def _sens(yy, ff):
    return ff[yy == 1].mean() if (yy == 1).any() else np.nan


def _spec(yy, ff):
    return (1 - ff)[yy == 0].mean() if (yy == 0).any() else np.nan


def method_c_block(
    y,
    c_scores: Sequence[np.ndarray],
    a_logits: Sequence[np.ndarray],
    a_thresholds: Sequence[float],
    idx,
) -> dict:
    """Method C (secondary) next to method A; differences are descriptive only."""
    c_flags = [(s > 0).astype(float) for s in c_scores]
    a_flags = [(s >= t).astype(float) for s, t in zip(a_logits, a_thresholds, strict=True)]
    c_auc, a_auc = seed_auroc(y, c_scores, idx), seed_auroc(y, a_logits, idx)
    rates = {
        m: {
            "sensitivity": seed_auroc(y, f, idx, fn=_sens),
            "specificity": seed_auroc(y, f, idx, fn=_spec),
        }
        for m, f in (("C", c_flags), ("A", a_flags))
    }
    return {
        "note": METHOD_C_NOTE,
        "scenario_note": SCENARIO_NOTE,
        "auroc_C": c_auc,
        "operating_point_C_per_seed": [
            operating_point(y, s, 0.0, idx, strict=True) for s in c_scores
        ],
        "sens_spec_mean_over_seeds": rates,
        "descriptive_differences_C_minus_A": {
            "status": "descriptive; no hypothesis test, no selection",
            "auroc": compare(c_auc, a_auc),
            "sensitivity": compare(rates["C"]["sensitivity"], rates["A"]["sensitivity"]),
            "specificity": compare(rates["C"]["specificity"], rates["A"]["specificity"]),
        },
    }


# ------------------------------------------------------------- full analysis
def analyse(
    y: np.ndarray,
    logits: Mapping[str, Sequence[np.ndarray]],  # config -> per-seed raw logits
    volume_ml: np.ndarray,
    thresholds: Mapping[str, Sequence[float]],
    platt: Mapping[str, Sequence[Mapping[str, float]]],
    subgroups: Mapping[str, Mapping[str, np.ndarray]] | None = None,
    context_score: np.ndarray | None = None,
    n_boot: int = 2000,
    seed: int = 20261224,
    primary: str = "hbv",
    comparator: str = "t2w-hbv-adc",
    method_c: Sequence[np.ndarray] | None = None,  # per-seed method C scores of ``primary``
) -> dict[str, Any]:
    y = np.asarray(y, int)
    idx, redrawn = bootstrap_indices(y, n_boot, seed)
    vol = single(y, -np.asarray(volume_ml, float), idx)
    res: dict[str, Any] = {
        "n": int(len(y)),
        "pos": int(y.sum()),
        "prevalence": _r(y.mean()),
        "bootstrap": {"n_boot": n_boot, "seed": seed, "redrawn": redrawn},
        "volume_baseline_auroc": vol,
    }
    per_cfg, ens = {}, {}
    for cfg, seeds in logits.items():
        per_cfg[cfg] = seed_auroc(y, seeds, idx)
        ens[cfg] = single(y, np.mean(np.stack(seeds), 0), idx)
    res["per_seed_auroc"] = per_cfg
    res["primary"] = {
        "config": primary,
        "mean_per_seed_auroc": per_cfg[primary]["mean"],
        "sd_over_seeds": per_cfg[primary]["sd_over_seeds"],
        "ci_of_mean": per_cfg[primary]["ci_of_mean"],
        "above_chance": bool((per_cfg[primary]["ci_of_mean"][0] or 0) > 0.5),
    }
    comps = {
        f"{primary} - {comparator}": compare(per_cfg[primary], per_cfg[comparator]),
        f"{primary} - volume": compare(per_cfg[primary], vol),
    }
    adj = holm([c["bootstrap_p"] for c in comps.values()])
    for c, a in zip(comps.values(), adj, strict=True):
        c["holm_p"] = _r(a)
        c["claim_different"] = bool(a < 0.05 and not (c["ci"][0] <= 0 <= c["ci"][1]))
    neg_vol = -np.asarray(volume_ml, float)
    comps[f"{primary} - {comparator}"]["per_seed_delong_p"] = [
        _r(M.delong_test(y, a, b)["p_value"])
        for a, b in zip(logits[primary], logits[comparator], strict=True)
    ]
    comps[f"{primary} - volume"]["per_seed_delong_p"] = [
        _r(M.delong_test(y, a, neg_vol)["p_value"]) for a in logits[primary]
    ]
    res["pre_declared_comparisons"] = comps
    res["ensembles"] = {
        "aggregation": "arithmetic mean of the seeds' raw logits (before Platt)",
        "auroc": ens,
        f"{primary}_ensemble - volume": compare(ens[primary], vol),
        f"{primary}_ensemble - {comparator}_ensemble": compare(ens[primary], ens[comparator]),
        "status": "pre-specified secondary; not selected over per-seed results",
    }
    res["auprc_per_seed"] = {
        cfg: seed_auroc(y, seeds, idx, fn=lambda yy, ss: M.auprc(yy, ss))
        for cfg, seeds in logits.items()
    }
    res["auprc_chance_level"] = _r(y.mean())
    res["threshold_metrics"] = {
        "note": THRESHOLD_NOTE,
        "scenario_note": SCENARIO_NOTE,
        "full_bpmri_note": FULL_BPMRI_NOTE,
        **{
            cfg: [
                operating_point(y, s, t, idx) for s, t in zip(seeds, thresholds[cfg], strict=True)
            ]
            for cfg, seeds in logits.items()
        },
    }
    res["calibration"] = {
        cfg: [calibration(y, s, p) for s, p in zip(seeds, platt[cfg], strict=True)]
        for cfg, seeds in logits.items()
    }
    if method_c is not None:
        res["method_c"] = method_c_block(y, method_c, logits[primary], thresholds[primary], idx)
    sub_out: dict[str, Any] = {}
    for sname, levels in (subgroups or {}).items():
        sub_out[sname] = {}
        for lev, mask in levels.items():
            npos, nneg = int(y[mask].sum()), int((y[mask] == 0).sum())
            row: dict[str, Any] = {"n_pos": npos, "n_neg": nneg}
            if npos >= MIN_PER_CLASS and nneg >= MIN_PER_CLASS:
                for cfg, seeds in logits.items():
                    row[cfg] = seed_auroc(y, seeds, idx, mask=mask)
                row["volume"] = single(y, -np.asarray(volume_ml, float), idx, mask=mask)
            else:
                row["reported"] = "counts only (< 20 per class)"
            sub_out[sname][lev] = row
    res["subgroups"] = {"status": "exploratory", **sub_out}
    if context_score is not None:
        m = np.isfinite(context_score)
        res["context_score_auroc"] = {
            "n": int(m.sum()),
            **single(y, np.nan_to_num(context_score, nan=-1.0), idx, mask=m),
        }
    return strip(res)
