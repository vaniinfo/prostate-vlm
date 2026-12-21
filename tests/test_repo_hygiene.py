"""Guards against committing patient data, weights or credentials."""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

MUST_BE_IGNORED = [
    "data/raw/PICAI/10000/10000_1000000_t2w.mha",
    "data/processed/sample.npz",
    "data/splits/split_v1.json",
    "somewhere/else/scan.dcm",
    "somewhere/else/vol.nii.gz",
    "somewhere/else/vol.nrrd",
    "outputs/runs/x/checkpoints/model.pt",
    "weights/model.safetensors",
    ".env",
    "configs/local.yaml",
    "credentials.json",
]
MUST_BE_TRACKABLE = ["data/README.md", ".env.example", "configs/base.yaml", "src/x.py"]


def _git_ignored(repo: Path, rel: str) -> bool:
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", "-q", rel], cwd=repo, capture_output=True
    )
    return result.returncode == 0


@pytest.fixture(scope="module")
def git_repo(repo_root: Path) -> Path:
    if shutil.which("git") is None or not (repo_root / ".git").exists():
        pytest.skip("not a git checkout")
    return repo_root


@pytest.mark.parametrize("rel", MUST_BE_IGNORED)
def test_sensitive_paths_ignored(git_repo: Path, rel: str) -> None:
    assert _git_ignored(git_repo, rel), f"{rel} is not git-ignored"


@pytest.mark.parametrize("rel", MUST_BE_TRACKABLE)
def test_project_files_not_ignored(git_repo: Path, rel: str) -> None:
    assert not _git_ignored(git_repo, rel), f"{rel} should be trackable"
