"""Tests for paths, seeding, logging and environment inspection."""

from __future__ import annotations

import importlib
import logging
import pkgutil
import random
from pathlib import Path

import numpy as np
import pytest

import prostate_vlm
from prostate_vlm.utils.environment import collect_environment, environment_to_markdown
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths, project_root, resolve_path
from prostate_vlm.utils.seed import seed_everything


def test_all_modules_import() -> None:
    names = [m.name for m in pkgutil.walk_packages(prostate_vlm.__path__, prefix="prostate_vlm.")]
    assert names, "no submodules discovered"
    for name in names:
        importlib.import_module(name)


def test_project_root_contains_pyproject(repo_root: Path) -> None:
    assert (repo_root / "pyproject.toml").is_file()


def test_project_root_env_override(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("PROSTATE_VLM_ROOT", str(tmp_path))
    assert project_root() == tmp_path.resolve()


def test_paths_from_config_relative_and_absolute(tmp_path: Path) -> None:
    abs_out = tmp_path / "elsewhere"
    paths = ProjectPaths.from_config(
        {"paths": {"data_root": "data", "output_root": str(abs_out)}}, root=tmp_path
    )
    assert paths.data_root == (tmp_path / "data").resolve()
    assert paths.raw == paths.data_root / "raw"
    assert paths.splits == paths.data_root / "splits"
    assert paths.output_root == abs_out.resolve()
    assert paths.checkpoints == paths.output_root / "checkpoints"


def test_resolve_path_relative(tmp_path: Path) -> None:
    assert resolve_path("a/b", tmp_path) == (tmp_path / "a" / "b").resolve()


def test_seed_reproducible_python_numpy() -> None:
    seed_everything(123)
    a = (random.random(), np.random.rand(3).tolist())
    seed_everything(123)
    b = (random.random(), np.random.rand(3).tolist())
    assert a == b


def test_seed_reproducible_torch() -> None:
    torch = pytest.importorskip("torch")
    seed_everything(7)
    a = torch.rand(4)
    seed_everything(7)
    assert torch.equal(a, torch.rand(4))


def test_seed_rejects_negative() -> None:
    with pytest.raises(ValueError):
        seed_everything(-1)


def test_setup_logging_idempotent_and_writes_file(tmp_path: Path) -> None:
    log_file = tmp_path / "logs" / "run.log"
    setup_logging(log_file=log_file)
    setup_logging(log_file=log_file)
    tagged = [h for h in logging.getLogger().handlers if getattr(h, "_prostate_vlm_handler", False)]
    assert len(tagged) == 2  # one console + one file, not duplicated
    logging.getLogger("t").info("hello-log")
    for h in tagged:
        h.flush()
    assert "hello-log" in log_file.read_text(encoding="utf-8")
    setup_logging()  # release the file handle


def test_environment_collect_and_render(tmp_path: Path) -> None:
    info = collect_environment({"tmp": tmp_path})
    for key in ("os", "python", "cpu", "memory", "torch", "gpus", "disk", "packages"):
        assert key in info
    assert info["packages"]["numpy"] is not None
    md = environment_to_markdown(info)
    assert md.startswith("# Environment")
    assert "## Key packages" in md


def test_environment_report_has_no_absolute_paths(tmp_path: Path) -> None:
    """The committed report must not leak usernames via absolute paths."""
    md = environment_to_markdown(collect_environment({"tmp": tmp_path}))
    assert str(tmp_path) not in md
    assert str(Path.home()) not in md
