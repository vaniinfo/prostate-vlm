"""Train + evaluate the E1 3D CNN baseline on the locked development cohorts.

Usage:
    python scripts/train_cnn_baseline.py --config configs/baseline_cnn3d.yaml \
        data.channels=[T2W] experiment.name=e1-cnn3d-t2w

Writes a run directory under ``outputs/runs/`` (config, metadata with git
commit and package versions, metrics.jsonl, results/results.json,
patient-level predictions, checkpoint). Checks GPU memory first.
"""

from __future__ import annotations

import argparse
import json
import logging

from prostate_vlm.experiments.run import ExperimentRun
from prostate_vlm.training.baseline import run_baseline
from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.environment import collect_environment
from prostate_vlm.utils.log import setup_logging
from prostate_vlm.utils.paths import ProjectPaths

MIN_FREE_GPU_GB = 4.0


def gpu_free_gb() -> float | None:
    import torch

    if not torch.cuda.is_available():
        return None
    free, _ = torch.cuda.mem_get_info()
    return free / 1e9


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", default="configs/baseline_cnn3d.yaml")
    ap.add_argument("overrides", nargs="*", help="key=value overrides")
    args = ap.parse_args()
    cfg = load_config(args.config, args.overrides)
    paths = ProjectPaths.from_config(cfg)

    free = gpu_free_gb()
    if free is not None and free < MIN_FREE_GPU_GB:
        raise SystemExit(
            f"only {free:.1f} GB GPU memory free (need {MIN_FREE_GPU_GB}); "
            "not stopping other services - free memory manually and retry"
        )
    run = ExperimentRun.create(cfg, cfg["experiment"]["name"], paths.output_root / "runs")
    setup_logging(cfg.get("logging", {}).get("level", "INFO"), run.log_file)
    env = collect_environment()
    env["gpu_free_gb_at_start"] = free
    (run.run_dir / "environment.json").write_text(json.dumps(env, indent=1, default=str))
    res = run_baseline(cfg, run)
    logging.getLogger("train_cnn_baseline").info("run %s done", run.experiment_id)
    summary = {
        k: res[k]
        for k in ("experiment", "channels", "best_epoch", "train_runtime_s", "gpu_peak_memory_gb")
    }
    for split in ("val", "test"):
        if split in res:
            summary[f"{split}_auroc"] = res[split]["auroc"]
    print(json.dumps({"run": run.experiment_id, **summary}, indent=1))


if __name__ == "__main__":
    main()
