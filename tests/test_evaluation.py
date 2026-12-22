"""Tests for prostate_vlm.evaluation (synthetic numbers only, no patient data)."""

from __future__ import annotations

import json

import numpy as np
import pytest
from sklearn.metrics import roc_auc_score

from prostate_vlm.evaluation import cohorts as C
from prostate_vlm.evaluation import lesion as L
from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation import probes as P
from prostate_vlm.evaluation import vqa as V


@pytest.fixture
def scores():
    rng = np.random.default_rng(0)
    y = np.r_[np.ones(60), np.zeros(140)].astype(int)
    s = np.r_[rng.normal(1.0, 1, 60), rng.normal(0, 1, 140)]
    return y, s


# ---------------------------------------------------------------- metrics
def test_auroc_matches_sklearn_and_ranks_only(scores):
    y, s = scores
    assert M.auroc(y, s) == pytest.approx(roc_auc_score(y, s))
    assert M.auroc(y, np.exp(s)) == pytest.approx(M.auroc(y, s))  # monotone invariance
    assert np.isnan(M.auroc(np.ones(5), np.arange(5.0)))


def test_threshold_metrics_by_hand():
    y = [1, 1, 0, 0, 0]
    s = [0.9, 0.4, 0.6, 0.2, 0.1]
    m = M.threshold_metrics(y, s, 0.5)
    assert m["confusion"] == {"tp": 1, "fp": 1, "tn": 2, "fn": 1}
    assert m["sensitivity"] == 0.5 and m["specificity"] == pytest.approx(2 / 3)
    assert m["ppv"] == 0.5 and m["npv"] == pytest.approx(2 / 3)
    assert m["f1"] == pytest.approx(0.5)


def test_ppv_depends_on_prevalence():
    ppv_low, npv_low = M.ppv_npv_at_prevalence(0.8, 0.8, 0.1)
    ppv_high, npv_high = M.ppv_npv_at_prevalence(0.8, 0.8, 0.5)
    assert ppv_low == pytest.approx(0.08 / (0.08 + 0.18))
    assert ppv_high == pytest.approx(0.8) and ppv_low < ppv_high and npv_low > npv_high


def test_dev_threshold_reaches_target_sensitivity(scores):
    y, s = scores
    t = M.threshold_for_sensitivity(y, s, 0.9)
    assert M.threshold_metrics(y, s, t)["sensitivity"] >= 0.9
    t2 = M.threshold_for_specificity(y, s, 0.8)
    assert M.threshold_metrics(y, s, t2)["specificity"] >= 0.8


def test_bootstrap_ci_contains_estimate_and_is_reproducible(scores):
    y, s = scores
    a = M.bootstrap(M.auroc, y, s, n_boot=300, seed=1)
    b = M.bootstrap(M.auroc, y, s, n_boot=300, seed=1)
    assert a.ci_low <= a.estimate <= a.ci_high and a.to_dict() == b.to_dict()


def test_bootstrap_resamples_patients_not_rows():
    # two rows per patient with identical values: grouped CI must be wider-or-equal
    y = np.repeat([1, 0, 1, 0, 1, 0, 0, 0], 2)
    s = np.repeat([0.9, 0.1, 0.4, 0.5, 0.8, 0.3, 0.2, 0.6], 2)
    g = np.repeat(np.arange(8), 2)
    rows = M.bootstrap(M.auroc, y, s, n_boot=500, seed=0)
    pats = M.bootstrap(M.auroc, y, s, groups=g, n_boot=500, seed=0)
    assert (pats.ci_high - pats.ci_low) >= (rows.ci_high - rows.ci_low) - 1e-9


def test_delong_identical_models_and_clear_difference(scores):
    y, s = scores
    same = M.delong_test(y, s, s)
    assert same["difference"] == 0 and same["p_value"] == 1.0
    rng = np.random.default_rng(1)
    noise = rng.normal(size=s.size)
    diff = M.delong_test(y, s, noise)
    assert diff["auroc_a"] == pytest.approx(M.auroc(y, s)) and diff["p_value"] < 0.01
    pb = M.paired_bootstrap_difference(M.auroc, y, s, noise, n_boot=500)
    assert pb["ci_low"] > 0 and pb["p_value"] < 0.05


def test_calibration_perfect_and_brier():
    rng = np.random.default_rng(0)
    p = rng.uniform(size=20000)
    y = (rng.uniform(size=p.size) < p).astype(int)
    cal = M.calibration_curve(y, p, n_bins=10)
    assert cal["ece"] < 0.02
    with pytest.raises(ValueError):
        M.brier([0, 1], [0.5, 1.5])


def test_classification_report_fields(scores):
    y, s = scores
    p = 1 / (1 + np.exp(-s))
    r = M.classification_report(y, s, threshold=0.5, prob=p, reference_prevalence=0.5, n_boot=100)
    for k in (
        "auroc",
        "auprc",
        "at_threshold",
        "sensitivity_ci",
        "npv_ci",
        "brier_ci",
        "calibration",
    ):
        assert k in r
    assert "ppv_at_reference_prevalence" in r["at_threshold"]


def test_nonfinite_scores_rejected():
    with pytest.raises(ValueError):
        M.auroc([0, 1], [0.1, np.nan])


# ---------------------------------------------------------- lesion metrics
def _blob(shape, z, y, x, r=2):
    m = np.zeros(shape, bool)
    m[z, y - r : y + r, x - r : x + r] = True
    return m


def test_lesion_matching_hits_and_false_positives():
    shape = (4, 32, 32)
    ref = _blob(shape, 1, 8, 8).astype(int) + 2 * _blob(shape, 2, 24, 24)
    cands = [
        L.Candidate(_blob(shape, 1, 8, 9), 0.9),  # hits lesion 1
        L.Candidate(_blob(shape, 3, 16, 4), 0.8),
    ]  # false positive
    ex = L.ExamDetections("e1", ref, cands)
    assert L.match_exam(ex, 0.5) == {"tp": 1, "fn": 1, "fp": 1}
    fr = L.froc([ex, L.ExamDetections("e2", np.zeros(shape, int), [])])
    assert fr["n_lesions"] == 2 and fr["sensitivity_at_fp_per_exam"]["0.5"] == 0.5


def test_patient_level_outputs_rejected_by_lesion_metrics():
    with pytest.raises(L.NotLesionLevelError):
        L.ExamDetections("e", np.zeros((2, 4, 4)), 0.7)
    with pytest.raises(L.NotLesionLevelError):
        L.froc([0.3, 0.9])


def test_candidates_from_detection_map():
    m = np.zeros((2, 10, 10))
    m[0, 1:3, 1:3] = 0.4
    m[1, 6:8, 6:8] = 0.9
    c = L.candidates_from_map(m)
    assert sorted(x.confidence for x in c) == [0.4, 0.9]


# ------------------------------------------------------------- cohorts/lock
def _cohort(role="external_test"):
    return C.Cohort("ext", ("d:1:a", "d:2:b"), (1, 0), role, "external")


def test_cohort_hash_tamper_detected(tmp_path):
    p = C.save_cohorts([_cohort()], tmp_path / "c.json", {})
    assert C.load_cohorts(p)["ext"].prevalence == 0.5
    data = json.loads(p.read_text())
    data["cohorts"]["ext"]["exams"][1][1] = 1  # relabel an exam after locking
    p.write_text(json.dumps(data))
    with pytest.raises(C.ProtocolError):
        C.load_cohorts(p)


def test_cohort_definition_lock(tmp_path):
    ext = C.Cohort("ext", ("a:1:1", "a:2:2"), (1, 0), "external_test", "external")
    path = C.lock_cohort_definitions(tmp_path / "lock.json", [ext], "ext")
    assert C.verify_cohort_definition(path, ext)["n"] == 2
    assert "a:1:1" not in path.read_text()  # hashes and counts only
    changed = C.Cohort("ext", ("a:1:1", "a:2:2"), (1, 1), "external_test", "external")
    with pytest.raises(C.ProtocolError):
        C.verify_cohort_definition(path, changed)
    with pytest.raises(C.ProtocolError):  # write-once
        C.lock_cohort_definitions(path, [ext], "ext")
    dev = C.Cohort("dev", ("b:1:1",), (1,), "development", "research_split")
    with pytest.raises(C.ProtocolError):
        C.lock_cohort_definitions(tmp_path / "l2.json", [dev], "dev")


def test_external_evaluation_requires_matching_lock(tmp_path):
    co = _cohort()
    with pytest.raises(C.ProtocolError):
        C.require_external_lock(tmp_path, "exp1", "m@1", 0.3, "v1", co)
    C.lock_external_protocol(tmp_path, "exp1", "m@1", 0.3, "v1", co)
    assert C.require_external_lock(tmp_path, "exp1", "m@1", 0.3, "v1", co)["threshold"] == 0.3
    with pytest.raises(C.ProtocolError):  # threshold changed after the lock
        C.require_external_lock(tmp_path, "exp1", "m@1", 0.25, "v1", co)
    with pytest.raises(C.ProtocolError):  # locks are write-once
        C.lock_external_protocol(tmp_path, "exp1", "m@1", 0.25, "v1", co)
    with pytest.raises(C.ProtocolError):  # development cohorts are not locked this way
        C.lock_external_protocol(tmp_path, "exp2", "m", 0.3, "v1", _cohort("development"))


def test_results_on_different_cohorts_not_comparable():
    a = {"cohort": "x", "cohort_sha256": "1"}
    C.check_same_cohort(a, dict(a))
    with pytest.raises(C.ProtocolError):
        C.check_same_cohort(a, {"cohort": "x", "cohort_sha256": "2"})


# ------------------------------------------------------- probes / zero-shot
def test_linear_probe_selects_c_on_validation():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(300, 8))
    y = (x[:, 0] + 0.5 * rng.normal(size=300) > 0).astype(int)
    probe = P.LinearProbe().fit(x[:200], y[:200], x[200:250], y[200:250])
    assert probe.chosen_c in probe.c_grid and len(probe.val_auroc_by_c) == len(probe.c_grid)
    assert M.auroc(y[250:], probe.score(x[250:])) > 0.8


def test_zero_shot_and_prompt_ensembles():
    img = np.array([[1.0, 0.0], [0.0, 1.0]])
    prompts = [np.array([[1.0, 0.1], [1.0, -0.1]]), np.array([0.0, 1.0])]
    p = P.zero_shot_scores(img, prompts)
    assert p.shape == (2, 2) and p[0, 0] > 0.9 and p[1, 1] > 0.9
    ps = P.prompt_sensitivity([1, 0], {"a": p[:, 0], "b": p[:, 1]})
    assert ps["range"] == 1.0


def test_retrieval_multi_positive_and_chance():
    img = np.eye(3)
    txt = np.eye(3)
    r = P.retrieval_recall_at_k(img, txt, ["k1", "k2", "k1"], ["k1", "k2", "k1"], ks=(1,))
    assert r["recall"]["R@1"] == 1.0
    # many duplicate texts -> high chance level that must be reported
    assert r["approx_chance"]["R@1"] == pytest.approx((2 / 3 + 1 / 3 + 2 / 3) / 3)


# ---------------------------------------------------------------------- VQA
Q = V.Question(
    "seq1",
    "anatomy_vqa",
    "Which MRI sequence is shown?",
    ("t2w", "adc", "dwi"),
    synonyms={"t2w": ("t2-weighted", "t2 weighted")},
)


@pytest.mark.parametrize(
    ("response", "outcome"),
    [
        ("This is a T2-weighted image.", "correct"),
        ("ADC map", "incorrect"),
        ("It could be T2W or ADC", "invalid"),  # two different answers
        ("I cannot determine the sequence.", "abstain"),
        ("", "invalid"),
        ("A banana", "invalid"),
        ("Not sure.", "abstain"),
        ("Unclear, possibly ADC.", "abstain"),  # abstention before the answer
        ("T2W. It is unclear whether DWI was acquired.", "correct"),  # answer first
        ("T2W. It is not ADC.", "correct"),  # first sentence decides
    ],
)
def test_vqa_scoring(response, outcome):
    assert V.score_response(response, Q, "t2w")["outcome"] == outcome


def test_vqa_unsupported_findings_and_summary():
    s = V.score_response("T2W; there is extraprostatic extension", Q, "t2w")
    assert s["outcome"] == "correct" and s["unsupported_findings"]
    summ = V.summarize([s, V.score_response("", Q, "t2w")])
    assert summ["accuracy_all"] == 0.5 and summ["accuracy_answered"] == 1.0
    assert summ["responses_with_unsupported_findings"] == 1
    with pytest.raises(ValueError):
        V.score_response("t2w", Q, "flair")


def test_clip_slice_selection_uses_gland_area_only():
    from prostate_vlm.models.clip_adapters import select_slices

    assert select_slices([0, 5, 50, 100, 9, 0], 0.1) == [2, 3]
    assert select_slices([0, 0, 0], 0.1) == [0, 1, 2]  # no mask: all slices, flagged upstream
