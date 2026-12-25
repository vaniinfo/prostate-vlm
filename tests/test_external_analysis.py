"""External-analysis engine on synthetic data (no external data is read)."""

import json

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from prostate_vlm.evaluation import external_analysis as X


def _synthetic(n=400, seed=0):
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < 0.5).astype(int)
    base = y * 1.0
    logits = {
        "hbv": [base + rng.normal(0, 1.2, n) for _ in range(3)],
        "t2w-hbv-adc": [base + rng.normal(0, 1.4, n) for _ in range(3)],
    }
    vol = 50 - 8 * y + rng.normal(0, 15, n)
    return y, logits, vol


def test_fast_auroc_matches_sklearn_with_ties():
    rng = np.random.default_rng(1)
    y = rng.integers(0, 2, 300)
    s = np.round(rng.normal(size=300) + y, 1)
    assert X.fast_auroc(y, s) == pytest.approx(roc_auc_score(y, s), abs=1e-12)


def test_bootstrap_indices_deterministic_and_two_class():
    y = np.array([1] + [0] * 30)
    a, ra = X.bootstrap_indices(y, 200, 7)
    b, rb = X.bootstrap_indices(y, 200, 7)
    assert np.array_equal(a, b) and ra == rb
    assert all(0 < y[i].sum() < len(y) for i in a)
    assert ra > 0  # with one positive, some draws must have been redrawn


def test_holm():
    assert X.holm([0.01, 0.04]) == pytest.approx([0.02, 0.04])
    assert X.holm([0.04, 0.01]) == pytest.approx([0.04, 0.02])
    assert X.holm([0.03, 0.03]) == pytest.approx([0.06, 0.06])


def test_analyse_structure_and_pairing():
    y, logits, vol = _synthetic()
    thr = {k: [0.0, 0.0, 0.0] for k in logits}
    platt = {k: [{"coef": 1.0, "intercept": -0.5}] * 3 for k in logits}
    sub = {"S2": {"low": vol < 45, "high": vol >= 45}, "tiny": {"x": np.arange(len(y)) < 10}}
    ctx = np.where(np.arange(len(y)) % 3 == 0, np.nan, y + 0.5)
    r = X.analyse(y, logits, vol, thr, platt, sub, context_score=ctx, n_boot=200)
    p = r["primary"]
    per = [roc_auc_score(y, s) for s in logits["hbv"]]
    assert p["mean_per_seed_auroc"] == pytest.approx(np.mean(per), abs=1e-4)
    assert p["ci_of_mean"][0] < p["mean_per_seed_auroc"] < p["ci_of_mean"][1]
    assert p["above_chance"]
    comps = r["pre_declared_comparisons"]
    assert set(comps) == {"hbv - t2w-hbv-adc", "hbv - volume"}
    for c in comps.values():
        assert c["holm_p"] >= c["bootstrap_p"]
        assert len(c["per_seed_delong_p"]) == 3
    assert r["subgroups"]["tiny"]["x"]["reported"].startswith("counts only")
    assert "hbv" in r["subgroups"]["S2"]["low"]
    assert r["context_score_auroc"]["n"] == int(np.isfinite(ctx).sum())
    tm = r["threshold_metrics"]["hbv"][0]
    assert set(tm["scenario_ppv_npv"]) == {"0.28", "0.51"}
    assert "D-24.18" in r["threshold_metrics"]["note"]
    json.dumps(r)  # internal bootstrap arrays stripped; output is plain JSON


def test_identical_models_give_zero_difference():
    y, logits, vol = _synthetic(seed=3)
    same = {"hbv": logits["hbv"], "t2w-hbv-adc": logits["hbv"]}
    thr = {k: [0.0] * 3 for k in same}
    platt = {k: [{"coef": 1.0, "intercept": 0.0}] * 3 for k in same}
    r = X.analyse(y, same, vol, thr, platt, n_boot=100)
    c = r["pre_declared_comparisons"]["hbv - t2w-hbv-adc"]
    assert c["difference"] == 0 and c["ci"] == [0, 0] and not c["claim_different"]


def test_calibration_perfect_model_has_zero_citl_and_unit_slope():
    rng = np.random.default_rng(5)
    lp = rng.normal(0, 1.5, 20000)
    y = (rng.random(20000) < 1 / (1 + np.exp(-lp))).astype(int)
    c = X.calibration(y, lp, {"coef": 1.0, "intercept": 0.0})
    assert abs(c["calibration_in_the_large"]) < 0.05
    assert abs(c["calibration_slope"] - 1) < 0.05


def test_method_c_block_strict_flag_and_descriptive_differences():
    y, logits, vol = _synthetic(seed=7)
    thr = {k: [0.0] * 3 for k in logits}
    platt = {k: [{"coef": 1.0, "intercept": 0.0}] * 3 for k in logits}
    # C score exactly 0 for some exams: they must NOT be flagged (C flags score > 0)
    c = [np.where(np.arange(len(y)) % 5 == 0, 0.0, s - 0.3) for s in logits["hbv"]]
    r = X.analyse(y, logits, vol, thr, platt, n_boot=100, method_c=c)
    mc = r["method_c"]
    want = [np.mean((s > 0)[y == 1]) for s in c]
    got = [op["sensitivity"]["estimate"] for op in mc["operating_point_C_per_seed"]]
    assert got == pytest.approx(want, abs=1e-4)
    rates = mc["sens_spec_mean_over_seeds"]
    a_sens = np.mean([np.mean((s >= 0)[y == 1]) for s in logits["hbv"]])
    assert rates["A"]["sensitivity"]["mean"] == pytest.approx(a_sens, abs=1e-4)
    d = mc["descriptive_differences_C_minus_A"]
    assert set(d) == {"status", "auroc", "sensitivity", "specificity"}
    assert "distinct predictor" in mc["note"]
    assert "full_bpmri_note" in r["threshold_metrics"]
    # the primary analysis is unchanged by adding method C
    r0 = X.analyse(y, logits, vol, thr, platt, n_boot=100)
    assert r0["primary"] == r["primary"]
    assert r0["pre_declared_comparisons"] == r["pre_declared_comparisons"]
    json.dumps(r)
