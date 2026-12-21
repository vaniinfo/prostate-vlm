from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

from prostate_vlm.experiments import ExperimentRun, make_experiment_id

FIXED = datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_experiment_id_format() -> None:
    eid = make_experiment_id("CLIP T2 / ADC", {"a": 1}, now=FIXED)
    stamp, slug, digest = eid.split("_")
    assert stamp == "20260102-030405"
    assert slug == "clip-t2-adc"
    assert len(digest) == 12
    assert make_experiment_id("x", {"a": 1}, now=FIXED) != make_experiment_id(
        "x", {"a": 2}, now=FIXED
    )


def test_create_writes_config_and_metadata(tmp_path: Path) -> None:
    cfg = {"seed": 5, "model": {"name": "dummy"}}
    run = ExperimentRun.create(cfg, "smoke", tmp_path, now=FIXED)
    assert run.run_dir.parent == tmp_path
    assert (run.run_dir / "config.yaml").is_file()
    assert run.checkpoint_dir.is_dir() and run.results_dir.is_dir()
    meta = json.loads((run.run_dir / "metadata.json").read_text(encoding="utf-8"))
    assert meta["experiment_id"] == run.experiment_id
    assert meta["seed"] == 5
    assert set(meta["git"]) == {"commit", "dirty"}


def test_create_refuses_to_overwrite(tmp_path: Path) -> None:
    ExperimentRun.create({"a": 1}, "dup", tmp_path, now=FIXED)
    with pytest.raises(FileExistsError):
        ExperimentRun.create({"a": 1}, "dup", tmp_path, now=FIXED)


def test_metrics_and_results_roundtrip_and_resume(tmp_path: Path) -> None:
    run = ExperimentRun.create({"seed": 1, "path": "${literal}"}, "m", tmp_path, now=FIXED)
    run.log_metrics({"loss": np.float32(0.5)}, step=1, split="train")
    run.log_metrics({"loss": 0.25}, step=2, split="train")
    out = run.save_results({"unit": "patient", "n": 10, "auroc": np.float64(0.7)})
    assert json.loads(out.read_text(encoding="utf-8"))["auroc"] == pytest.approx(0.7)

    resumed = ExperimentRun.resume(run.run_dir)
    assert resumed.experiment_id == run.experiment_id
    assert resumed.config == run.config
    losses = [r["loss"] for r in resumed.read_metrics()]
    assert losses == pytest.approx([0.5, 0.25])


def test_resume_rejects_non_run_dir(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        ExperimentRun.resume(tmp_path)
