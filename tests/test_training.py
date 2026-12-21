"""Tests for the E1 baseline model and training loop (tiny synthetic data, CPU)."""

from __future__ import annotations

import json

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("monai")

from prostate_vlm.evaluation.cohorts import Cohort, save_cohorts  # noqa: E402
from prostate_vlm.experiments.run import ExperimentRun  # noqa: E402
from prostate_vlm.models.cnn3d import GlobalMean, MeanPool2, build_model  # noqa: E402
from prostate_vlm.training import baseline  # noqa: E402
from prostate_vlm.training.data import AugmentConfig, VolumeCache, augment  # noqa: E402

SHAPE = (3, 8, 32, 32)


@pytest.fixture
def tiny(tmp_path):
    """Synthetic cache: positives have a bright blob in channel 1 (an 'HBV focus')."""
    rng = np.random.default_rng(0)
    n = 48
    y = np.r_[np.ones(16), np.zeros(32)].astype(int)
    x = rng.normal(0, 0.1, (n, *SHAPE)).astype(np.float16)
    x[y == 1, 1, 3:5, 12:18, 12:18] += 1.0
    keys = [f"syn:{90000 + i}:{9900000 + i}" for i in range(n)]
    cache = tmp_path / "cache"
    cache.mkdir()
    np.save(cache / "images.npy", x)
    (cache / "index.json").write_text(
        json.dumps(
            {"exam_keys": keys, "channels": ["T2W", "HBV", "ADC"], "available": [[True] * 3] * n}
        )
    )
    idx = rng.permutation(n)
    parts = {"train": idx[:28], "val": idx[28:38], "test": idx[38:]}
    cohorts = []
    for name, ii in parts.items():
        ii = sorted(ii)
        cohorts.append(
            Cohort(
                f"syn_{name}",
                tuple(keys[i] for i in ii),
                tuple(int(y[i]) for i in ii),
                "development",
                "research_split",
            )
        )
    cohorts.append(Cohort("syn_ext", (keys[0],), (1,), "external_test", "external"))
    save_cohorts(cohorts, tmp_path / "cohorts.json", {})
    cfg = {
        "seed": 3,
        "deterministic": True,
        "experiment": {"name": "tiny"},
        "data": {
            "cache": str(cache),
            "cohorts": str(tmp_path / "cohorts.json"),
            "train": "syn_train",
            "val": "syn_val",
            "test": "syn_test",
            "channels": ["T2W", "HBV", "ADC"],
        },
        "model": {"arch": "resnet10_3d"},
        "train": {
            "epochs": 2,
            "batch_size": 4,
            "lr": 1e-3,
            "weight_decay": 0.0,
            "warmup_epochs": 1,
            "amp": "none",
            "pos_weight": "auto",
        },
        "augment": {"max_shift_vox": 2},
        "eval": {"threshold_rule": "sensitivity", "target_sensitivity": 0.9, "n_boot": 50},
    }
    return tmp_path, cfg


def test_model_shapes_and_pools():
    m = build_model("resnet10_3d", in_channels=1)
    assert m(torch.randn(2, 1, 8, 32, 32)).shape == (2, 1)
    assert isinstance(m.maxpool, MeanPool2) and isinstance(m.avgpool, GlobalMean)
    x = torch.arange(16.0).reshape(1, 1, 2, 2, 4)
    assert MeanPool2()(x).shape == (1, 1, 1, 1, 2)
    assert MeanPool2()(x).flatten().tolist() == [x[..., :2].mean().item(), x[..., 2:].mean().item()]
    with pytest.raises(ValueError):
        build_model("vit_giant")


def test_augment_preserves_shape_and_is_seeded():
    x = torch.randn(4, 3, 8, 32, 32)
    a = augment(x, AugmentConfig(), torch.Generator().manual_seed(1))
    b = augment(x, AugmentConfig(), torch.Generator().manual_seed(1))
    assert a.shape == x.shape and torch.equal(a, b)
    off = AugmentConfig(
        flip_lr=False, max_shift_vox=0, intensity_scale=0, intensity_shift=0, noise_std=0
    )
    assert torch.equal(augment(x, off, torch.Generator()), x)


def test_cache_select_channels_and_missing(tiny):
    root, cfg = tiny
    cache = VolumeCache(cfg["data"]["cache"])
    c = Cohort("c", (cache.index["exam_keys"][0],), (1,), "development", "x")
    x, y = cache.select(c, ["ADC"])
    assert x.shape == (1, 1, *SHAPE[1:]) and y.tolist() == [1.0]
    with pytest.raises(KeyError):
        cache.select(Cohort("m", ("syn:1:2",), (0,), "development", "x"), ["T2W"])


def test_baseline_runs_end_to_end_and_is_reproducible(tiny):
    root, cfg = tiny
    res = []
    for i in range(2):
        run = ExperimentRun.create(cfg, f"tiny{i}", root / "runs")
        res.append(baseline.run_baseline(cfg, run))
        assert (run.results_dir / "predictions_test.csv").exists()
        assert (run.checkpoint_dir / "best.pt").exists()
    r = res[0]
    assert r["unit"] == "patient" and "test" in r and "calibration" in r["test"]
    assert r["test"]["cohort"] == "syn_test" and len(r["history"]) == 2
    assert r["val"]["at_threshold"]["sensitivity"] >= 0.9  # threshold chosen on val
    assert res[0]["test"]["auroc"] == res[1]["test"]["auroc"]  # same seed, same result


def test_baseline_refuses_external_cohorts(tiny):
    root, cfg = tiny
    cfg["data"]["test"] = "syn_ext"
    run = ExperimentRun.create(cfg, "tiny_ext", root / "runs")
    with pytest.raises(RuntimeError, match="development data only"):
        baseline.run_baseline(cfg, run)
