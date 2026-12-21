"""File-based experiment runs: the single source of truth for every experiment.

Each run gets a directory ``<output_root>/runs/<experiment_id>/`` containing:

* ``config.yaml``    fully resolved configuration (after overrides/env vars)
* ``metadata.json``  experiment ID, name, seed, config hash, git commit and
                     dirty flag, timestamps, Python/package versions
* ``metrics.jsonl``  append-only metric records (one JSON object per line)
* ``results/``       final evaluation outputs (JSON, and CSV via callers)
* ``checkpoints/``   model checkpoints
* ``run.log``        log file

External trackers (TensorBoard, MLflow) are optional mirrors of this
directory, never the only copy, so results stay readable without any service.
"""

from __future__ import annotations

import json
import logging
import platform
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from prostate_vlm.utils.config import config_hash, save_config
from prostate_vlm.utils.environment import package_versions
from prostate_vlm.utils.paths import project_root

logger = logging.getLogger(__name__)

CONFIG_FILE = "config.yaml"
METADATA_FILE = "metadata.json"
METRICS_FILE = "metrics.jsonl"


def _slug(name: str) -> str:
    cleaned = "".join(c if c.isalnum() or c in "-_" else "-" for c in name.strip().lower())
    return "-".join(part for part in cleaned.split("-") if part) or "run"


def make_experiment_id(name: str, config: Mapping[str, Any], now: datetime | None = None) -> str:
    """``<UTC timestamp>_<name slug>_<config hash>``, e.g. ``20261221-160402_clip-t2_3f9a1c2b7d10``.

    The timestamp keeps IDs unique across repeated runs of the same config; the
    hash makes runs of identical configs easy to group.
    """
    stamp = (now or datetime.now(UTC)).strftime("%Y%m%d-%H%M%S")
    return f"{stamp}_{_slug(name)}_{config_hash(config)}"


def git_state(repo: Path | None = None) -> dict[str, Any]:
    """Current commit and whether the working tree has uncommitted changes."""
    repo = repo or project_root()

    def run(*args: str) -> str | None:
        try:
            return subprocess.run(
                ["git", *args], cwd=repo, capture_output=True, text=True, timeout=10, check=True
            ).stdout.strip()
        except (subprocess.SubprocessError, OSError):
            return None

    commit = run("rev-parse", "HEAD")
    status = run("status", "--porcelain")
    return {"commit": commit, "dirty": bool(status) if status is not None else None}


def _to_jsonable(value: Any) -> Any:
    """Convert NumPy/torch scalars and paths to plain JSON types."""
    if hasattr(value, "item") and callable(value.item):
        try:
            return value.item()
        except (TypeError, ValueError):
            pass
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Object of type {type(value).__name__} is not JSON serialisable")


@dataclass
class ExperimentRun:
    """Handle to an experiment run directory."""

    experiment_id: str
    run_dir: Path
    config: dict[str, Any]
    metadata: dict[str, Any]

    @property
    def checkpoint_dir(self) -> Path:
        return self.run_dir / "checkpoints"

    @property
    def results_dir(self) -> Path:
        return self.run_dir / "results"

    @property
    def log_file(self) -> Path:
        return self.run_dir / "run.log"

    @classmethod
    def create(
        cls,
        config: Mapping[str, Any],
        name: str,
        runs_root: str | Path,
        seed: int | None = None,
        now: datetime | None = None,
    ) -> ExperimentRun:
        """Create a new run directory and write config + metadata.

        Args:
            config: Fully resolved configuration.
            name: Short human-readable experiment name.
            runs_root: Parent directory for run directories.
            seed: Random seed; defaults to ``config["seed"]`` if present.
        """
        config = dict(config)
        experiment_id = make_experiment_id(name, config, now=now)
        run_dir = Path(runs_root) / experiment_id
        if run_dir.exists():
            raise FileExistsError(f"Run directory already exists: {run_dir}")
        for sub in ("checkpoints", "results"):
            (run_dir / sub).mkdir(parents=True, exist_ok=True)

        metadata = {
            "experiment_id": experiment_id,
            "name": name,
            "seed": seed if seed is not None else config.get("seed"),
            "config_hash": config_hash(config),
            "created_at_utc": (now or datetime.now(UTC)).isoformat(timespec="seconds"),
            "git": git_state(),
            "python": platform.python_version(),
            "packages": {k: v for k, v in package_versions().items() if v is not None},
        }
        save_config(config, run_dir / CONFIG_FILE)
        (run_dir / METADATA_FILE).write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        if metadata["git"].get("dirty"):
            logger.warning("Run %s created from a dirty working tree", experiment_id)
        logger.info("Created experiment run %s", experiment_id)
        return cls(experiment_id, run_dir, config, metadata)

    @classmethod
    def resume(cls, run_dir: str | Path) -> ExperimentRun:
        """Re-open an existing run directory (e.g. to continue training)."""
        run_dir = Path(run_dir)
        meta_path = run_dir / METADATA_FILE
        if not meta_path.is_file():
            raise FileNotFoundError(f"Not an experiment run directory: {run_dir}")
        metadata = json.loads(meta_path.read_text(encoding="utf-8"))
        # Config was saved fully resolved: read it verbatim, without re-interpolation.
        config = yaml.safe_load((run_dir / CONFIG_FILE).read_text(encoding="utf-8")) or {}
        return cls(metadata["experiment_id"], run_dir, config, metadata)

    def log_metrics(
        self, metrics: Mapping[str, Any], step: int | None = None, split: str = ""
    ) -> None:
        """Append one metrics record to ``metrics.jsonl``."""
        record: dict[str, Any] = {"time_utc": datetime.now(UTC).isoformat(timespec="seconds")}
        if step is not None:
            record["step"] = step
        if split:
            record["split"] = split
        record.update(metrics)
        with (self.run_dir / METRICS_FILE).open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, default=_to_jsonable) + "\n")

    def read_metrics(self) -> list[dict[str, Any]]:
        """All metric records logged so far."""
        path = self.run_dir / METRICS_FILE
        if not path.is_file():
            return []
        with path.open(encoding="utf-8") as fh:
            return [json.loads(line) for line in fh if line.strip()]

    def save_results(self, results: Mapping[str, Any], name: str = "results") -> Path:
        """Write final results to ``results/<name>.json``.

        Callers must include the evaluation population and unit of analysis
        (e.g. ``{"unit": "patient", "n": 120, ...}``) alongside metrics.
        """
        path = self.results_dir / f"{name}.json"
        path.write_text(json.dumps(dict(results), indent=2, default=_to_jsonable), encoding="utf-8")
        return path
