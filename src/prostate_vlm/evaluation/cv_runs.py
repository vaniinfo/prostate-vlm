"""Load completed protocol-v2 CV runs and development-pool context.

Development data only: the out-of-fold (OOF) predictions of ``run_cv`` on
``picai_dev_pool_eval`` and label-independent / reference-standard fields of
the same exams. Nothing here reads the research test or external cohorts.
"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

from prostate_vlm.data import contract
from prostate_vlm.evaluation.cohorts import load_cohorts

INPUTS = {  # short name -> channels, in the pre-declared order
    "t2w-hbv-adc": ["T2W", "HBV", "ADC"],
    "adc": ["ADC"],
    "t2w": ["T2W"],
    "hbv": ["HBV"],
}
SEEDS = (42, 43, 44)
FULL = "t2w-hbv-adc"


def experiment_name(inp: str, seed: int) -> str:
    return f"e1cv-cnn3d-{inp}-s{seed}"


@dataclass
class CVRun:
    name: str
    run_dir: Path
    results: dict[str, Any]
    keys: tuple[str, ...]
    fold: np.ndarray
    label: np.ndarray
    logit: np.ndarray  # OOF logit at the selected epoch

    @property
    def selected_epoch(self) -> int:
        return int(self.results["selected_epoch"])


def find_run(runs_root: Path, name: str) -> Path | None:
    """Latest run directory of ``name`` that finished (has results.json)."""
    done = sorted(
        p for p in runs_root.glob(f"*_{name}_*") if (p / "results" / "results.json").is_file()
    )
    return done[-1] if done else None


def load_run(run_dir: Path) -> CVRun:
    res = json.loads((run_dir / "results" / "results.json").read_text(encoding="utf-8"))
    if res.get("stage") != "cv":
        raise ValueError(f"{run_dir.name}: not a CV-stage run")
    keys, fold, label, logit = [], [], [], []
    with (run_dir / "results" / "predictions_oof.csv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            keys.append(r["exam_key"])
            fold.append(int(r["fold"]))
            label.append(int(r["label"]))
            logit.append(float(r["logit"]))
    return CVRun(
        res["experiment"],
        run_dir,
        res,
        tuple(keys),
        np.array(fold),
        np.array(label),
        np.array(logit, float),
    )


def load_all(runs_root: Path) -> dict[tuple[str, int], CVRun]:
    out = {}
    for inp in INPUTS:
        for s in SEEDS:
            d = find_run(runs_root, experiment_name(inp, s))
            if d is not None:
                out[(inp, s)] = load_run(d)
    return out


def check_aligned(runs: dict[tuple[str, int], CVRun]) -> tuple[str, ...]:
    """All runs must score the same exams, in the same order, with the same folds."""
    ref = next(iter(runs.values()))
    for r in runs.values():
        if r.keys != ref.keys or not np.array_equal(r.fold, ref.fold):
            raise ValueError(f"{r.name}: OOF exams/folds differ from {ref.name}")
        if not np.array_equal(r.label, ref.label):
            raise ValueError(f"{r.name}: labels differ from {ref.name}")
        if r.results["folds"]["sha256"] != ref.results["folds"]["sha256"]:
            raise ValueError(f"{r.name}: different fold file")
    return ref.keys


def dev_context(data_root: Path, keys: tuple[str, ...]) -> dict[str, np.ndarray]:
    """Gland volume, label provenance and max PI-RADS for the OOF exams.

    The exams must be exactly ``picai_dev_pool_eval`` (checked)."""
    co = load_cohorts(data_root / "splits" / "eval_cohorts_v1.json")
    pool = co["picai_dev_pool_eval"]
    if set(pool.exam_keys) != set(keys) or len(keys) != len(pool.exam_keys):
        raise ValueError("OOF exams are not picai_dev_pool_eval")
    lab = pool.label_of()
    recs = {r.key: r for r in contract.read_records(data_root / "interim/picai/full/exams.jsonl")}
    qa = json.loads((data_root / "interim/picai/full/qa_metrics.json").read_text(encoding="utf-8"))
    return {
        "y": np.array([lab[k] for k in keys]),
        "gland_volume_ml": np.array([qa[k]["gland_volume_ml"] for k in keys], float),
        "biopsy_verified": np.array(
            [recs[k].label_provenance == "histopathology" for k in keys], bool
        ),
        "max_pirads": np.array([recs[k].max_pirads or 0 for k in keys], float),
    }
