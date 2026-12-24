"""Synthetic tests for the CV-run loader and the cross-fitted gland-volume arms."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from prostate_vlm.evaluation.cv_runs import check_aligned, find_run, load_run

ROOT = Path(__file__).resolve().parents[1]


def _script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _fake_run(root: Path, name: str, keys, fold, y, logit, stamp="20990101-000000") -> Path:
    d = root / f"{stamp}_{name}_abc"
    (d / "results").mkdir(parents=True)
    (d / "results" / "results.json").write_text(
        json.dumps(
            {"stage": "cv", "experiment": name, "selected_epoch": 7, "folds": {"sha256": "f"}}
        ),
        encoding="utf-8",
    )
    rows = ["exam_key,fold,label,logit,prob"]
    rows += [f"{k},{f},{a},{b:.4f},0.5" for k, f, a, b in zip(keys, fold, y, logit, strict=True)]
    (d / "results" / "predictions_oof.csv").write_text("\n".join(rows), encoding="utf-8")
    return d


def test_find_and_load_run_skips_incomplete(tmp_path):
    keys = [f"x:{i}:{i}" for i in range(10)]
    fold, y = np.arange(10) % 5, np.arange(10) % 2
    (tmp_path / "20990102-000000_e1cv-a-s42_abc").mkdir()  # interrupted: no results
    d = _fake_run(tmp_path, "e1cv-a-s42", keys, fold, y, np.linspace(0, 1, 10))
    assert find_run(tmp_path, "e1cv-a-s42") == d
    assert find_run(tmp_path, "e1cv-a-s4") is None  # exact-name match only
    r = load_run(d)
    assert r.selected_epoch == 7 and r.keys == tuple(keys)
    np.testing.assert_array_equal(r.fold, fold)


def test_check_aligned_rejects_different_folds(tmp_path):
    keys = [f"x:{i}:{i}" for i in range(10)]
    y = np.arange(10) % 2
    a = load_run(_fake_run(tmp_path, "e1cv-a-s42", keys, np.arange(10) % 5, y, np.zeros(10)))
    b = load_run(_fake_run(tmp_path, "e1cv-b-s42", keys, np.arange(10) % 2, y, np.zeros(10)))
    assert check_aligned({("a", 42): a}) == tuple(keys)
    with pytest.raises(ValueError):
        check_aligned({("a", 42): a, ("b", 42): b})


def test_crossfit_lr_is_out_of_fold_and_adds_information():
    gv = _script("gland_volume_dev_analysis")
    rng = np.random.default_rng(0)
    n = 1000
    fold = np.arange(n) % 5
    vol = rng.normal(size=n)
    cnn = rng.normal(size=n)
    y = (rng.random(n) < 1 / (1 + np.exp(-(-vol + 1.5 * cnn)))).astype(int)
    arms = gv.arms_for(vol, cnn, y, fold)
    from prostate_vlm.evaluation import metrics as M

    assert M.auroc(y, arms["combined"]) > M.auroc(y, arms["volume"]) + 0.05
    # out-of-fold: flipping fold-0 labels must not change fold-0 predictions
    y2 = y.copy()
    y2[fold == 0] = 1 - y2[fold == 0]
    p1 = gv.crossfit_lr(vol[:, None], y, fold)
    p2 = gv.crossfit_lr(vol[:, None], y2, fold)
    np.testing.assert_allclose(p1[fold == 0], p2[fold == 0])
