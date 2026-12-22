"""Tests for cross-validated model selection (protocol v2) on tiny synthetic data (CPU)."""

from __future__ import annotations

import json

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("monai")

from prostate_vlm.evaluation.cohorts import Cohort, save_cohorts  # noqa: E402
from prostate_vlm.experiments.run import ExperimentRun  # noqa: E402
from prostate_vlm.training import cv  # noqa: E402

SHAPE = (3, 8, 32, 32)


def _cohort(name, keys, y, role="development"):
    return Cohort(name, tuple(keys), tuple(int(v) for v in y), role, "research_split")


@pytest.fixture
def tiny(tmp_path):
    rng = np.random.default_rng(0)
    n_pool, n_test = 40, 12
    n = n_pool + n_test + 2  # two extra exams = second exams of two pool patients
    y = (rng.random(n) < 0.35).astype(int)
    y[:8] = 1
    x = rng.normal(0, 0.1, (n, *SHAPE)).astype(np.float16)
    x[y == 1, 1, 3:5, 12:18, 12:18] += 1.0
    keys = [f"syn:{90000 + i}:{9900000 + i}" for i in range(n_pool + n_test)]
    keys += ["syn:90000:9999998", "syn:90001:9999999"]  # repeat exams (training side only)
    cache = tmp_path / "cache"
    cache.mkdir()
    np.save(cache / "images.npy", x)
    (cache / "index.json").write_text(
        json.dumps({"exam_keys": keys, "channels": ["T2W", "HBV", "ADC"]})
    )
    pool_eval = list(range(n_pool))
    pool_all = pool_eval + [n - 2, n - 1]
    test = list(range(n_pool, n_pool + n_test))
    cohorts = [
        _cohort("pool_all", [keys[i] for i in pool_all], y[pool_all]),
        _cohort("pool_eval", [keys[i] for i in pool_eval], y[pool_eval]),
        _cohort("test", [keys[i] for i in test], y[test]),
        _cohort("ext", [keys[0]], [1], role="external_test"),
    ]
    save_cohorts(cohorts, tmp_path / "cohorts.json", {})
    folds = cv.make_folds(cohorts[1], 3, seed=7)
    (tmp_path / "folds.json").write_text(
        json.dumps({"k": 3, "folds": folds, "sha256": cv.folds_hash(folds)})
    )
    cfg = {
        "seed": 3,
        "deterministic": True,
        "experiment": {"name": "tinycv"},
        "data": {
            "cache": str(cache),
            "cohorts": str(tmp_path / "cohorts.json"),
            "cv_train_pool": "pool_all",
            "cv_eval_pool": "pool_eval",
            "test": "test",
            "channels": ["T2W", "HBV", "ADC"],
        },
        "cv": {"folds": str(tmp_path / "folds.json"), "smooth_window": 3},
        "model": {"arch": "resnet10_3d"},
        "train": {
            "epochs": 3,
            "batch_size": 4,
            "lr": 1e-3,
            "weight_decay": 0.0,
            "warmup_epochs": 1,
            "amp": "none",
            "pos_weight": "auto",
        },
        "augment": {"max_shift_vox": 2},
        "eval": {"threshold_rule": "sensitivity", "target_sensitivity": 0.9, "n_boot": 30},
        "final": {"evaluate_test": True},
    }
    return tmp_path, cfg, cohorts


def test_make_folds_stratified_deterministic_and_patient_level(tiny):
    _, _, cohorts = tiny
    pe = cohorts[1]
    a, b = cv.make_folds(pe, 3, 7), cv.make_folds(pe, 3, 7)
    assert a == b and set(a) == set(pe.patient_keys)
    lab = dict(zip(pe.patient_keys, pe.labels, strict=True))
    pos = [sum(lab[p] for p, f in a.items() if f == k) for k in range(3)]
    size = [sum(f == k for f in a.values()) for k in range(3)]
    assert max(pos) - min(pos) <= 1 and max(size) - min(size) <= 1
    with pytest.raises(ValueError):
        cv.make_folds(cohorts[0], 3, 7)  # two exams for one patient


def test_select_epoch_uses_smoothed_mean():
    auc = np.array([[0.5, 0.9, 0.5, 0.7, 0.72], [0.5, 0.9, 0.5, 0.7, 0.72]])
    e, smooth = cv.select_epoch(auc, 3)
    assert e == 4 and len(smooth) == 5  # a single spike at epoch 1 is not chosen
    assert cv.select_epoch(auc, 1)[0] == 1


def test_threshold_transfer_and_crossfit():
    rng = np.random.default_rng(1)
    y = np.r_[np.ones(30), np.zeros(70)].astype(int)
    s = y * 1.0 + rng.normal(0, 0.7, 100)
    fold = np.arange(100) % 5
    tt = cv.threshold_transfer(y, s, fold, "sensitivity", 0.9)
    assert len(tt["per_fold"]) == 5 and 0 <= tt["pooled_transferred_sensitivity"] <= 1
    cal = cv.crossfit_calibration(y, s, fold)
    assert 0 <= cal["brier"] <= 1


def test_run_cv_then_final_is_reproducible(tiny):
    root, cfg, cohorts = tiny
    out = []
    for i in range(2):
        run = ExperimentRun.create(cfg, f"cv{i}", root / "runs")
        out.append(cv.run_cv(cfg, run))
        assert (run.results_dir / "predictions_oof.csv").exists()
    r = out[0]
    assert r["selected_epoch"] in range(3) and r["eval_pool"]["n"] == 40
    assert len(r["per_fold_auroc_by_epoch"]) == 3
    assert out[0]["per_fold_auroc_by_epoch"] == out[1]["per_fold_auroc_by_epoch"]
    r["run_id"] = "cv0"
    fin = cv.run_final(cfg, ExperimentRun.create(cfg, "fin", root / "runs"), r)
    assert fin["trained_epochs"] == r["selected_epoch"] + 1
    assert fin["test"]["cohort"] == "test" and fin["threshold_logit"] == r["threshold_logit"]


def test_cv_refuses_external_and_mismatched_final(tiny):
    root, cfg, _ = tiny
    bad = json.loads(json.dumps(cfg))
    bad["data"]["cv_eval_pool"] = "ext"
    with pytest.raises(RuntimeError, match="development data only"):
        cv.run_cv(bad, ExperimentRun.create(bad, "bad", root / "runs"))
    with pytest.raises(ValueError, match="channels and seed"):
        cv.run_final(
            cfg,
            ExperimentRun.create(cfg, "bad2", root / "runs"),
            {"channels": ["ADC"], "seed": 3, "train_pool": {"sha256": ""}},
        )


def test_run_official_uses_official_cohorts_only(tiny):
    root, cfg, cohorts = tiny
    pe = cohorts[1]
    off = []
    for k in range(5):
        va = [i for i in range(len(pe.exam_keys)) if i % 5 == k]
        tr = [i for i in range(len(pe.exam_keys)) if i % 5 != k]
        for name, idx in (
            (f"picai_official_fold{k}", va),
            (f"picai_official_fold{k}_trainside", tr),
        ):
            off.append(
                Cohort(
                    name,
                    tuple(pe.exam_keys[i] for i in idx),
                    tuple(pe.labels[i] for i in idx),
                    "development",
                    "official_folds",
                )
            )
    save_cohorts(off, root / "off.json", {})
    c = json.loads(json.dumps(cfg))
    c["data"]["cohorts"] = str(root / "off.json")
    r = cv.run_official(c, ExperimentRun.create(c, "off", root / "runs"), epoch=1)
    assert len(r["per_fold"]) == 5 and r["n_total"] == 40 and r["fixed_epoch"] == 1
    bad = [Cohort(o.name, o.exam_keys, o.labels, "development", "research_split") for o in off]
    save_cohorts(bad, root / "bad.json", {})
    c["data"]["cohorts"] = str(root / "bad.json")
    with pytest.raises(RuntimeError, match="official-fold"):
        cv.run_official(c, ExperimentRun.create(c, "off2", root / "runs"), epoch=1)
