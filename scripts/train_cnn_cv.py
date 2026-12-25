"""Cross-validated model selection (stage ``cv``) and final refit (stage ``final``).

    # stage 1: 5-fold CV on the development pool (no test, no external data)
    python scripts/train_cnn_cv.py cv --config configs/cv_cnn3d.yaml \
        data.channels=[ADC] seed=43 experiment.name=e1cv-cnn3d-adc-s43

    # official PI-CAI folds (separate protocol), epoch fixed from the research CV
    python scripts/train_cnn_cv.py official --epoch 24 experiment.name=e1off-cnn3d-t2w-hbv-adc

    # stage 2: refit on the whole development pool, stop at the CV-selected epoch
    python scripts/train_cnn_cv.py final --cv-run outputs/runs/<cv_run_id> \
        final.evaluate_test=true

    # threshold-correction protocol (development only; D-24.21)
    python scripts/train_cnn_cv.py nested --cv-run outputs/runs/<cv_run_id> --outer-fold 0
    python scripts/train_cnn_cv.py verify-fold --cv-run outputs/runs/<cv_run_id> --fold 0

    # method C deployment: CV fold model to e*, integrity-checked, weights saved (D-24.25)
    python scripts/train_cnn_cv.py fold-model --cv-run outputs/runs/<cv_run_id> --fold 0

The final, nested, verify-fold and fold-model stages read channels, seed and config from
the CV run, so the stages cannot drift apart. Checks GPU memory first; never stops other services.
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import yaml

from prostate_vlm.experiments.run import ExperimentRun
from prostate_vlm.training.cv import run_cv, run_final, run_official
from prostate_vlm.training.nested import run_fold_model, run_nested_outer_fold, run_verify_fold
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


def _apply(cfg: dict, overrides: list[str]) -> dict:
    for o in overrides:
        key, val = o.split("=", 1)
        node = cfg
        *parents, leaf = key.split(".")
        for p in parents:
            node = node.setdefault(p, {})
        node[leaf] = yaml.safe_load(val)
    return cfg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument(
        "stage", choices=["cv", "final", "official", "nested", "verify-fold", "fold-model"]
    )
    ap.add_argument("--epoch", type=int, help="fixed epoch (stage official)")
    ap.add_argument("--config", default="configs/cv_cnn3d.yaml")
    ap.add_argument("--cv-run", help="CV run directory (stages final, nested, verify-fold)")
    ap.add_argument("--outer-fold", type=int, help="outer fold (stage nested)")
    ap.add_argument("--fold", type=int, help="CV fold to retrain (stages verify-fold, fold-model)")
    ap.add_argument("overrides", nargs="*", help="key=value overrides")
    args = ap.parse_args()

    cv_res = None
    if args.stage in ("final", "nested", "verify-fold", "fold-model"):
        if not args.cv_run:
            raise SystemExit(f"--cv-run is required for the {args.stage} stage")
        cv_dir = Path(args.cv_run)
        cfg = yaml.safe_load((cv_dir / "config.yaml").read_text(encoding="utf-8"))
        allowed = (
            {"final.evaluate_test", "experiment.name"}
            if args.stage == "final"
            else {"experiment.name"}
        )
        bad = [o for o in args.overrides if o.split("=", 1)[0] not in allowed]
        if bad:
            raise SystemExit(f"final stage only accepts overrides of {sorted(allowed)}: {bad}")
        cfg = _apply(cfg, args.overrides)
        if not any(o.startswith("experiment.name=") for o in args.overrides):
            prefix = {
                "final": "e1final-",
                "nested": "e1nest-",
                "verify-fold": "e1verify-",
                "fold-model": "e1fold-",
            }
            cfg["experiment"]["name"] = cfg["experiment"]["name"].replace(
                "e1cv-", prefix[args.stage]
            )
        cv_res = json.loads((cv_dir / "results" / "results.json").read_text(encoding="utf-8"))
        cv_res["run_id"] = cv_dir.name
    else:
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
    if args.stage == "official":
        if args.epoch is None:
            raise SystemExit("--epoch (fixed from the research-protocol CV) is required")
        res = run_official(cfg, run, args.epoch)
        out = {k: res[k] for k in ("experiment", "channels", "seed", "fixed_epoch")}
        out["mean_fold_auroc"] = res["mean_fold_auroc"]
    elif args.stage == "nested":
        if args.outer_fold is None:
            raise SystemExit("--outer-fold is required for the nested stage")
        res = run_nested_outer_fold(cfg, run, args.outer_fold)
        out = {k: res[k] for k in ("experiment", "channels", "seed", "outer_fold")}
    elif args.stage == "verify-fold":
        if args.fold is None:
            raise SystemExit("--fold is required for the verify-fold stage")
        res = run_verify_fold(cfg, run, Path(args.cv_run), args.fold)
        out = {k: res[k] for k in ("experiment", "seed", "fold", "bitwise_identical")}
        out["max_abs_diff"] = res["max_abs_diff"]
    elif args.stage == "fold-model":
        if args.fold is None:
            raise SystemExit("--fold is required for the fold-model stage")
        res = run_fold_model(cfg, run, Path(args.cv_run), cv_res, args.fold)
        out = {k: res[k] for k in ("experiment", "seed", "fold", "epoch", "bitwise_identical")}
        out["fold_threshold_logit"] = res["fold_threshold_logit"]
    elif args.stage == "cv":
        res = run_cv(cfg, run)
        out = {k: res[k] for k in ("experiment", "channels", "seed", "selected_epoch")}
        out["mean_fold_auroc"] = res["at_selected_epoch"]["mean_fold_auroc"]
    else:
        res = run_final(cfg, run, cv_res)
        out = {k: res[k] for k in ("experiment", "channels", "seed", "trained_epochs")}
        if "test" in res:
            out["test_auroc"] = res["test"]["auroc"]
    logging.getLogger("train_cnn_cv").info("run %s done", run.experiment_id)
    print(json.dumps({"run": run.experiment_id, **out}, indent=1))


if __name__ == "__main__":
    main()
