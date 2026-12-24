"""Write and verify the lock record of the protocol-v2 final configurations.

Reads every locked CV run directly (config.yaml, metadata.json,
results/results.json), cross-checks it against the development aggregate
(outputs/reports/e1cv_v2_aggregate.json) and the current cohort and cache
hashes, and writes ``configs/locks/e1cv_v2_final.lock.json``. Aggregate,
non-patient information only. Fails loudly on any mismatch.

    python scripts/lock_final_configs.py --locked-commit 77a76a0 [--check]

``--check`` verifies an existing lock file instead of writing it.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prostate_vlm.evaluation.cohorts import load_cohorts  # noqa: E402
from prostate_vlm.evaluation.cv_runs import INPUTS, SEEDS, experiment_name, find_run  # noqa: E402

LOCK = ROOT / "configs/locks/e1cv_v2_final.lock.json"
AGG = ROOT / "outputs/reports/e1cv_v2_aggregate.json"


def _sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def build(locked_commit: str) -> dict:
    agg = json.loads(AGG.read_text(encoding="utf-8"))
    if agg.get("status") != "complete":
        raise SystemExit("aggregate is not complete")
    full = subprocess.run(
        ["git", "rev-parse", locked_commit], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.strip()
    reg = subprocess.run(
        ["git", "show", f"{full}:docs/EXPERIMENT_REGISTRY.md"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    ).stdout
    configs, cache_paths, prep = {}, set(), set()
    for inp in INPUTS:
        for seed in SEEDS:
            key = f"{inp}-s{seed}"
            d = find_run(ROOT / "outputs/runs", experiment_name(inp, seed))
            cfg = yaml.safe_load((d / "config.yaml").read_text(encoding="utf-8"))
            meta = json.loads((d / "metadata.json").read_text(encoding="utf-8"))
            res = json.loads((d / "results" / "results.json").read_text(encoding="utf-8"))
            fc = agg["final_configurations"][key]
            checks = {
                "cv_run": fc["cv_run"] == d.name,
                "seed": res["seed"] == seed == int(cfg["seed"]) == fc["seed"],
                "channels": res["channels"] == cfg["data"]["channels"] == fc["channels"],
                "epoch": res["selected_epoch"] == fc["epoch"],
                "threshold": res["threshold_logit"] == fc["threshold_logit"],
                "platt": res["platt"] == fc["platt"],
                "git_clean": meta["git"]["dirty"] is False,
                "in_committed_registry": d.name in reg,
            }
            bad = [k for k, ok in checks.items() if not ok]
            if bad:
                raise SystemExit(f"{key}: mismatch in {bad}")
            cache_paths.add(cfg["data"]["cache"])
            prep.add(cfg["data"]["preprocessing_version"])
            configs[key] = {
                "input": inp,
                "channels": res["channels"],
                "seed": seed,
                "cv_run": d.name,
                "cv_run_git_commit": meta["git"]["commit"],
                "config_hash": meta["config_hash"],
                "selected_epoch_index": res["selected_epoch"],
                "epochs_trained_in_final_refit": res["selected_epoch"] + 1,
                "threshold_logit": res["threshold_logit"],
                "threshold_rule": f"{res['threshold_rule']} >= {res['target']} (pooled OOF)",
                "platt": res["platt"],
                "n_parameters": res["n_parameters"],
                "arch": cfg["model"]["arch"],
                "train_recipe": {k: cfg["train"][k] for k in sorted(cfg["train"])},
                "augment": cfg["augment"],
                "primary": inp == agg["selection"]["selected_primary_input"],
            }
    if len(cache_paths) != 1 or len(prep) != 1:
        raise SystemExit(f"runs disagree on cache/preprocessing: {cache_paths} {prep}")
    cache = ROOT / cache_paths.pop()
    co = load_cohorts(ROOT / "data/splits/eval_cohorts_v1.json")
    test = co["picai_research_test"]
    one = json.loads(
        (ROOT / "outputs/runs" / configs["hbv-s42"]["cv_run"] / "results/results.json").read_text(
            encoding="utf-8"
        )
    )
    return {
        "name": "e1cv_v2_final",
        "purpose": "Locked protocol-v2 final configurations; approved by the lead 2026-12-24 "
        "before any v2 test evaluation. Aggregate, non-patient data only.",
        "locked_decisions_commit": full,
        "selection_rule": agg["selection"]["rule"],
        "selection": {
            k: agg["selection"][k]
            for k in (
                "seed_mean_cv_auroc",
                "seed_sd_cv_auroc",
                "best",
                "margin_best_minus_full",
                "tolerance",
                "selected_primary_input",
            )
        },
        "epoch_rule": one["selection_rule"] + " (0-based epoch index)",
        "calibration_rule": "Platt scaling fitted on pooled OOF logits at the selected epoch; "
        "applied unchanged to the final refit",
        "official_folds_fixed_epoch_index": agg["official_folds_fixed_epoch"],
        "preprocessing_version": prep.pop(),
        "tensor_cache": {
            "path": str(cache.relative_to(ROOT)).replace("\\", "/"),
            "images_npy_sha256": _sha256(cache / "images.npy"),
            "index_json_sha256": _sha256(cache / "index.json"),
        },
        "data": {
            "folds": one["folds"],
            "train_pool": one["train_pool"],
            "eval_pool": one["eval_pool"],
            "research_test": {
                "name": test.name,
                "sha256": test.content_hash(),
                "n": len(test.labels),
                "pos": int(sum(test.labels)),
                "status": "already observed once under protocol v1 (checkpoint 1)",
            },
        },
        "configurations": configs,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--locked-commit", default="77a76a0")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    lock = build(a.locked_commit)
    if a.check:
        old = json.loads(LOCK.read_text(encoding="utf-8"))
        if old != lock:
            raise SystemExit("lock file does not match the current run artifacts")
        print(f"lock OK: {LOCK.relative_to(ROOT)}")
        return
    LOCK.write_text(json.dumps(lock, indent=1) + "\n", encoding="utf-8")
    print(f"-> {LOCK.relative_to(ROOT)}: {len(lock['configurations'])} configurations")


if __name__ == "__main__":
    main()
