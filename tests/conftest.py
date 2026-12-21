from __future__ import annotations

from pathlib import Path

import pytest

from prostate_vlm.utils.paths import project_root


@pytest.fixture(scope="session")
def repo_root() -> Path:
    return project_root()
