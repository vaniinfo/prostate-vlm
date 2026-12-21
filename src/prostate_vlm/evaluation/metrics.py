"""Patient-level classification metrics, calibration, bootstrap CIs and paired tests.

Conventions
-----------
* ``y`` is 0/1 (1 = csPCa), ``score`` is a continuous score where higher means
  more likely csPCa. Probabilities are needed only for calibration and Brier.
* One row = one **patient** (evaluation cohorts keep one exam per patient).
  ``groups`` lets the bootstrap resample patients when a caller evaluates
  several rows per patient (e.g. lesions).
* Thresholds are chosen on development data (:func:`threshold_for_sensitivity`,
  :func:`threshold_youden`) and then **applied** unchanged to test data.
* PPV and NPV depend on prevalence. :func:`threshold_metrics` reports them at
  the cohort's own prevalence and, optionally, at a reference prevalence via
  Bayes' rule, so PI-CAI (28 %) and the external cohort (51 %) can be compared.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from typing import Any

import numpy as np
from scipy import stats
from sklearn.metrics import average_precision_score, roc_auc_score


def _arr(y, score) -> tuple[np.ndarray, np.ndarray]:
    y = np.asarray(y).astype(int).ravel()
    s = np.asarray(score, float).ravel()
    if y.shape != s.shape:
        raise ValueError("y and score must have the same length")
    if not set(np.unique(y)) <= {0, 1}:
        raise ValueError("y must be 0/1")
    if not np.isfinite(s).all():
        raise ValueError("scores must be finite (handle invalid model outputs explicitly)")
    return y, s


def auroc(y, score) -> float:
    y, s = _arr(y, score)
    return float(roc_auc_score(y, s)) if 0 < y.sum() < y.size else float("nan")


def auprc(y, score) -> float:
    """Average precision (step-wise area under the precision-recall curve).
    Its chance level equals the prevalence, so always report prevalence with it."""
    y, s = _arr(y, score)
    return float(average_precision_score(y, s)) if y.sum() > 0 else float("nan")


def brier(y, prob) -> float:
    y, p = _arr(y, prob)
    if (p < 0).any() or (p > 1).any():
        raise ValueError("Brier score needs probabilities in [0, 1]")
    return float(np.mean((p - y) ** 2))


def confusion(y, score, threshold: float) -> dict[str, int]:
    """Positive prediction = score >= threshold."""
    y, s = _arr(y, score)
    pred = s >= threshold
    return {
        "tp": int((pred & (y == 1)).sum()),
        "fp": int((pred & (y == 0)).sum()),
        "tn": int((~pred & (y == 0)).sum()),
        "fn": int((~pred & (y == 1)).sum()),
    }


def _div(a: float, b: float) -> float:
    return float(a / b) if b else float("nan")


def ppv_npv_at_prevalence(sens: float, spec: float, prevalence: float) -> tuple[float, float]:
    """Bayes' rule: predictive values a test with this sensitivity and
    specificity would have in a population with the given prevalence."""
    p = prevalence
    ppv = _div(sens * p, sens * p + (1 - spec) * (1 - p))
    npv = _div(spec * (1 - p), spec * (1 - p) + (1 - sens) * p)
    return ppv, npv


def threshold_metrics(
    y, score, threshold: float, reference_prevalence: float | None = None
) -> dict[str, Any]:
    c = confusion(y, score, threshold)
    tp, fp, tn, fn = c["tp"], c["fp"], c["tn"], c["fn"]
    sens, spec = _div(tp, tp + fn), _div(tn, tn + fp)
    prec = _div(tp, tp + fp)
    out = {
        "threshold": float(threshold),
        "confusion": c,
        "sensitivity": sens,
        "specificity": spec,
        "balanced_accuracy": (sens + spec) / 2,
        "precision": prec,
        "ppv": prec,
        "npv": _div(tn, tn + fn),
        "f1": _div(2 * tp, 2 * tp + fp + fn),
        "prevalence": _div(tp + fn, tp + fp + tn + fn),
    }
    if reference_prevalence is not None:
        ppv, npv = ppv_npv_at_prevalence(sens, spec, reference_prevalence)
        out["reference_prevalence"] = reference_prevalence
        out["ppv_at_reference_prevalence"] = ppv
        out["npv_at_reference_prevalence"] = npv
    return out


# ------------------------------------------------------------ threshold selection
def threshold_for_sensitivity(y, score, target: float = 0.9) -> float:
    """Highest threshold whose sensitivity is >= ``target`` (development data only)."""
    y, s = _arr(y, score)
    pos = np.sort(s[y == 1])[::-1]
    if pos.size == 0:
        raise ValueError("no positives")
    k = int(np.ceil(target * pos.size)) - 1
    return float(pos[max(0, min(k, pos.size - 1))])


def threshold_for_specificity(y, score, target: float = 0.9) -> float:
    """Lowest threshold whose specificity is >= ``target``."""
    y, s = _arr(y, score)
    neg = np.sort(s[y == 0])
    if neg.size == 0:
        raise ValueError("no negatives")
    k = int(np.ceil(target * neg.size)) - 1
    t = neg[max(0, min(k, neg.size - 1))]
    return float(np.nextafter(t, np.inf))


def threshold_youden(y, score) -> float:
    y, s = _arr(y, score)
    best, best_t = -np.inf, float(np.median(s))
    for t in np.unique(s):
        m = threshold_metrics(y, s, t)
        j = m["sensitivity"] + m["specificity"] - 1
        if j > best:
            best, best_t = j, float(t)
    return best_t


# ------------------------------------------------------------------- calibration
def calibration_curve(y, prob, n_bins: int = 10, strategy: str = "quantile") -> dict[str, Any]:
    """Reliability diagram data and expected calibration error (ECE).

    ``strategy='quantile'`` gives bins with equal numbers of patients, which is
    more stable for small cohorts than equal-width bins.
    """
    y, p = _arr(y, prob)
    if strategy == "quantile":
        edges = np.unique(np.quantile(p, np.linspace(0, 1, n_bins + 1)))
    else:
        edges = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.searchsorted(edges, p, side="right") - 1, 0, len(edges) - 2)
    bins = []
    ece = 0.0
    for b in range(len(edges) - 1):
        m = idx == b
        if not m.any():
            continue
        conf, freq = float(p[m].mean()), float(y[m].mean())
        bins.append(
            {
                "lo": float(edges[b]),
                "hi": float(edges[b + 1]),
                "n": int(m.sum()),
                "mean_predicted": conf,
                "observed_rate": freq,
            }
        )
        ece += m.mean() * abs(conf - freq)
    return {"bins": bins, "ece": float(ece), "brier": brier(y, p), "strategy": strategy}


# --------------------------------------------------------------------- bootstrap
@dataclass
class BootstrapResult:
    estimate: float
    ci_low: float
    ci_high: float
    n_boot: int
    n_valid: int
    samples: np.ndarray = field(repr=False, default_factory=lambda: np.empty(0))

    def to_dict(self) -> dict[str, float]:
        return {
            "estimate": self.estimate,
            "ci_low": self.ci_low,
            "ci_high": self.ci_high,
            "n_boot": self.n_boot,
            "n_valid": self.n_valid,
        }


def _group_index(groups: Sequence | None, n: int) -> list[np.ndarray]:
    if groups is None:
        return [np.array([i]) for i in range(n)]
    by: dict[Any, list[int]] = {}
    for i, g in enumerate(groups):
        by.setdefault(g, []).append(i)
    return [np.asarray(v) for v in by.values()]


def bootstrap(
    metric: Callable[..., float],
    *arrays,
    groups: Sequence | None = None,
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> BootstrapResult:
    """Percentile CI by resampling **patients** (``groups``) with replacement.

    ``metric(*resampled_arrays)``; resamples where the metric is undefined (e.g.
    one class only) are skipped and counted in ``n_valid``.
    """
    arrays = [np.asarray(a) for a in arrays]
    n = len(arrays[0])
    units = _group_index(groups, n)
    rng = np.random.default_rng(seed)
    est = float(metric(*arrays))
    vals = []
    for _ in range(n_boot):
        pick = np.concatenate([units[i] for i in rng.integers(0, len(units), len(units))])
        v = metric(*(a[pick] for a in arrays))
        if np.isfinite(v):
            vals.append(v)
    v = np.asarray(vals, float)
    lo, hi = np.quantile(v, [alpha / 2, 1 - alpha / 2]) if v.size else (np.nan, np.nan)
    return BootstrapResult(est, float(lo), float(hi), n_boot, int(v.size), v)


def paired_bootstrap_difference(
    metric: Callable[[np.ndarray, np.ndarray], float],
    y,
    score_a,
    score_b,
    groups: Sequence | None = None,
    n_boot: int = 2000,
    alpha: float = 0.05,
    seed: int = 0,
) -> dict[str, float]:
    """metric(A) - metric(B) on the **same** resampled patients each time.
    Two-sided p-value from the bootstrap distribution of the difference."""
    y = np.asarray(y)
    a, b = np.asarray(score_a, float), np.asarray(score_b, float)
    res = bootstrap(
        lambda yy, aa, bb: metric(yy, aa) - metric(yy, bb),
        y,
        a,
        b,
        groups=groups,
        n_boot=n_boot,
        alpha=alpha,
        seed=seed,
    )
    d = res.samples
    p = float(min(1.0, 2 * min((d <= 0).mean(), (d >= 0).mean()))) if d.size else float("nan")
    return {**res.to_dict(), "p_value": p}


def delong_test(y, score_a, score_b) -> dict[str, float]:
    """DeLong et al. (1988) test for two correlated AUROCs on the same patients
    (fast midrank implementation, Sun & Xu 2014)."""
    y, a = _arr(y, score_a)
    _, b = _arr(y, score_b)
    pos, neg = y == 1, y == 0
    m, n = int(pos.sum()), int(neg.sum())
    if m == 0 or n == 0:
        raise ValueError("need both classes")

    def components(s):
        tx = stats.rankdata(s[pos])
        ty = stats.rankdata(s[neg])
        tz = stats.rankdata(np.concatenate([s[pos], s[neg]]))
        auc = (tz[:m].sum() - m * (m + 1) / 2) / (m * n)
        v01 = (tz[:m] - tx) / n
        v10 = 1 - (tz[m:] - ty) / m
        return auc, v01, v10

    auc_a, v01a, v10a = components(a)
    auc_b, v01b, v10b = components(b)
    s01 = np.cov(np.vstack([v01a, v01b]))
    s10 = np.cov(np.vstack([v10a, v10b]))
    cov = s01 / m + s10 / n
    var = cov[0, 0] + cov[1, 1] - 2 * cov[0, 1]
    diff = auc_a - auc_b
    z = diff / np.sqrt(var) if var > 0 else 0.0
    p = 2 * stats.norm.sf(abs(z)) if var > 0 else 1.0
    return {
        "auroc_a": float(auc_a),
        "auroc_b": float(auc_b),
        "difference": float(diff),
        "z": float(z),
        "p_value": float(p),
    }


# --------------------------------------------------------------------- reporting
def classification_report(
    y,
    score,
    threshold: float,
    prob=None,
    groups: Sequence | None = None,
    reference_prevalence: float | None = None,
    n_boot: int = 2000,
    seed: int = 0,
) -> dict[str, Any]:
    """Everything the evaluation protocol asks for, with patient-level CIs.

    ``threshold`` must come from development data. ``prob`` (calibrated
    probabilities) is optional; without it Brier/calibration are omitted.
    """
    y, s = _arr(y, score)

    def at(name):
        return lambda yy, ss: threshold_metrics(yy, ss, threshold)[name]

    out: dict[str, Any] = {
        "n": int(y.size),
        "n_pos": int(y.sum()),
        "prevalence": float(y.mean()),
        "auroc": bootstrap(auroc, y, s, groups=groups, n_boot=n_boot, seed=seed).to_dict(),
        "auprc": bootstrap(auprc, y, s, groups=groups, n_boot=n_boot, seed=seed).to_dict(),
        "at_threshold": threshold_metrics(y, s, threshold, reference_prevalence),
    }
    for name in ("sensitivity", "specificity", "balanced_accuracy", "ppv", "npv", "f1"):
        out[f"{name}_ci"] = bootstrap(
            at(name), y, s, groups=groups, n_boot=n_boot, seed=seed
        ).to_dict()
    if prob is not None:
        _, p = _arr(y, prob)
        out["calibration"] = calibration_curve(y, p)
        out["brier_ci"] = bootstrap(brier, y, p, groups=groups, n_boot=n_boot, seed=seed).to_dict()
    return out
