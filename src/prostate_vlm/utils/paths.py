"""Project path resolution. No absolute paths are hardcoded anywhere in the code.

Data and output roots come from the config (which typically reads
``PROSTATE_VLM_DATA_ROOT`` / ``PROSTATE_VLM_OUTPUT_ROOT``). Relative paths are
resolved against the repository root, so the same config works locally, on
Colab/Kaggle, and on cloud instances.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT_ENV_VAR = "PROSTATE_VLM_ROOT"


def project_root() -> Path:
    """Return the repository root.

    Uses ``PROSTATE_VLM_ROOT`` if set, otherwise walks up from this file looking
    for ``pyproject.toml``, falling back to the current working directory
    (e.g. when installed as a non-editable package).
    """
    env_root = os.environ.get(ROOT_ENV_VAR)
    if env_root:
        return Path(env_root).expanduser().resolve()
    for parent in Path(__file__).resolve().parents:
        if (parent / "pyproject.toml").is_file():
            return parent
    return Path.cwd().resolve()


def resolve_path(path: str | Path, root: Path | None = None) -> Path:
    """Expand ``~`` and resolve relative paths against ``root`` (default: project root)."""
    p = Path(path).expanduser()
    if not p.is_absolute():
        p = (root or project_root()) / p
    return p.resolve()


@dataclass(frozen=True)
class ProjectPaths:
    """Canonical directory layout for data and outputs."""

    root: Path
    data_root: Path
    output_root: Path

    @property
    def raw(self) -> Path:
        return self.data_root / "raw"

    @property
    def interim(self) -> Path:
        return self.data_root / "interim"

    @property
    def processed(self) -> Path:
        return self.data_root / "processed"

    @property
    def annotations(self) -> Path:
        return self.data_root / "annotations"

    @property
    def splits(self) -> Path:
        return self.data_root / "splits"

    @property
    def checkpoints(self) -> Path:
        return self.output_root / "checkpoints"

    @property
    def logs(self) -> Path:
        return self.output_root / "logs"

    @property
    def figures(self) -> Path:
        return self.output_root / "figures"

    @property
    def results(self) -> Path:
        return self.output_root / "results"

    @property
    def runs(self) -> Path:
        return self.output_root / "runs"

    @classmethod
    def from_config(cls, config: Mapping[str, Any], root: Path | None = None) -> ProjectPaths:
        """Build from the ``paths`` section of a resolved config."""
        root = (root or project_root()).resolve()
        section = config.get("paths", {}) or {}
        return cls(
            root=root,
            data_root=resolve_path(section.get("data_root", "data"), root),
            output_root=resolve_path(section.get("output_root", "outputs"), root),
        )
