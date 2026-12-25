"""Development-only nested CV for the threshold-correction protocol.

See docs/THRESHOLD_CORRECTION_PROTOCOL.md (amendment 1, D-24.21). Two job types,
both reading the exact recipe (config, channels, seed) from a protocol-v2 CV run:

``run_nested_outer_fold`` (one outer fold k)
    The 4 outer-training folds of ``picai_dev_cv5_v1`` are the inner folds. For
    each inner fold j, a model is trained on the other 3 inner folds with the
    40-epoch recipe. After every epoch its logits are recorded on (a) its inner
    held-out fold and (b) outer fold k. Outer fold k is never used for training,
    epoch selection, threshold or calibration fitting: those are all done on the
    inner OOF predictions by the analysis script. The outer fold's logits are
    only *scored* later.

``run_verify_fold`` (integrity check)
    Retrains CV fold f exactly as ``run_cv`` did and compares its per-epoch
    held-out logits with the stored ``oof_logits_by_epoch.npy`` of the CV run.

``run_fold_model`` (method C deployment; D-24.25)
    Retrains CV fold f to the CV-selected epoch e* (40-epoch LR schedule,
    truncated, as the final refit does), checks its held-out logits at every
    epoch 0..e* against the stored OOF logits, and saves the weights with the
    fold's own sensitivity-0.90 threshold t_f on its held-out fold.

Outputs per-exam logits to the (git-ignored) run directory only.
"""

from __future__ import annotations

import time
from pathlib import Path
from typing import Any

import numpy as np
import torch

from prostate_vlm.evaluation import metrics as M
from prostate_vlm.experiments.run import ExperimentRun
from prostate_vlm.training.cv import _restrict, _setup, fit, load_folds
from prostate_vlm.training.data import VolumeCache


def _common(cfg: dict[str, Any]):
    d = cfg["data"]
    _, pool_all, pool_eval = _setup(cfg)
    fd = load_folds(cfg["cv"]["folds"])
    if set(fd["folds"]) != set(pool_eval.patient_keys):
        raise ValueError("fold file does not cover exactly the development evaluation pool")
    return pool_all, pool_eval, fd, VolumeCache(d["cache"]), list(d["channels"])


def run_nested_outer_fold(cfg: dict[str, Any], run: ExperimentRun, outer: int) -> dict[str, Any]:
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pool_all, pool_eval, fd, cache, channels = _common(cfg)
    folds, k = fd["folds"], int(fd["k"])
    if not 0 <= outer < k:
        raise ValueError(f"outer fold {outer} out of range")
    inner_ids = [f for f in range(k) if f != outer]
    c_outer = _restrict(pool_eval, {p for p, f in folds.items() if f == outer}, f"outer{outer}")
    x_out, y_out = cache.select(c_outer, channels)
    outer_pats = set(c_outer.patient_keys)

    epochs = int(cfg["train"]["epochs"])
    eval_keys = [i for i, p in enumerate(pool_eval.patient_keys) if folds[p] != outer]
    inner_eval_fold = np.array([folds[pool_eval.patient_keys[i]] for i in eval_keys])
    inner_y = np.array([pool_eval.labels[i] for i in eval_keys], np.int8)
    inner_oof = np.full((epochs, len(eval_keys)), np.nan, np.float32)
    outer_logits = np.full((len(inner_ids), epochs, len(y_out)), np.nan, np.float32)
    info = []
    for m, j in enumerate(inner_ids):
        tr_pat = {p for p, f in folds.items() if f not in (outer, j)}
        ho_pat = {p for p, f in folds.items() if f == j}
        if tr_pat & outer_pats or ho_pat & outer_pats:
            raise RuntimeError("outer-fold patients leaked into inner training/selection")
        c_tr = _restrict(pool_all, tr_pat, f"outer{outer}_inner{j}_train")
        c_ho = _restrict(pool_eval, ho_pat, f"outer{outer}_inner{j}_heldout")
        x_tr, y_tr = cache.select(c_tr, channels)
        x_ho, y_ho = cache.select(c_ho, channels)
        r = fit(
            cfg,
            x_tr,
            y_tr,
            len(channels),
            device,
            eval_sets={"inner": x_ho, "outer": x_out},
            eval_labels={"inner": y_ho},  # outer labels deliberately not passed
            log_prefix=f"o{outer}i{j}",
            run=run,
        )
        cols = np.flatnonzero(inner_eval_fold == j)
        for e in range(epochs):
            inner_oof[e, cols] = r.eval_logits["inner"][e]
            outer_logits[m, e] = r.eval_logits["outer"][e]
        info.append(
            {
                "inner_fold": j,
                "train_exams": len(y_tr),
                "train_pos": int(y_tr.sum()),
                "heldout_patients": len(y_ho),
                "train_s": round(r.train_s, 1),
                "gpu_peak_memory_gb": round(r.peak_gb, 2) if r.peak_gb else None,
            }
        )
        del x_tr, r
    if np.isnan(inner_oof).any() or np.isnan(outer_logits).any():
        raise RuntimeError("missing nested predictions")
    np.savez_compressed(
        run.results_dir / "nested_logits.npz",
        inner_oof=inner_oof,
        inner_fold=inner_eval_fold,
        inner_y=inner_y,
        inner_rows=np.array(eval_keys),  # row indices into picai_dev_pool_eval
        outer_rows=np.array([i for i, p in enumerate(pool_eval.patient_keys) if folds[p] == outer]),
        outer_logits=outer_logits,
        inner_ids=np.array(inner_ids),
    )
    res = {
        "stage": "nested",
        "experiment": cfg["experiment"]["name"],
        "channels": channels,
        "seed": int(cfg["seed"]),
        "outer_fold": outer,
        "inner_folds": inner_ids,
        "folds_sha256": fd["sha256"],
        "eval_pool_sha256": pool_eval.content_hash(),
        "outer_patients": len(y_out),
        "inner_models": info,
        "total_runtime_s": round(time.time() - t0, 1),
    }
    run.save_results(res, "results")
    return res


def run_verify_fold(
    cfg: dict[str, Any], run: ExperimentRun, cv_run: Path, fold: int
) -> dict[str, Any]:
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pool_all, pool_eval, fd, cache, channels = _common(cfg)
    folds = fd["folds"]
    c_tr = _restrict(pool_all, {p for p, f in folds.items() if f != fold}, f"fold{fold}_train")
    c_ho = _restrict(pool_eval, {p for p, f in folds.items() if f == fold}, f"fold{fold}_ho")
    x_tr, y_tr = cache.select(c_tr, channels)
    x_ho, y_ho = cache.select(c_ho, channels)
    r = fit(
        cfg,
        x_tr,
        y_tr,
        len(channels),
        device,
        eval_sets={"heldout": x_ho},
        eval_labels={"heldout": y_ho},
        log_prefix=f"verify{fold}",
        run=run,
    )
    stored = np.load(cv_run / "results" / "oof_logits_by_epoch.npy")
    rows = np.array([i for i, p in enumerate(pool_eval.patient_keys) if folds[p] == fold])
    new = np.stack(r.eval_logits["heldout"])  # [epochs, n]
    old = stored[:, rows]
    diff = np.abs(new.astype(np.float64) - old.astype(np.float64))
    res = {
        "stage": "verify_fold",
        "experiment": cfg["experiment"]["name"],
        "cv_run": cv_run.name,
        "channels": channels,
        "seed": int(cfg["seed"]),
        "fold": fold,
        "bitwise_identical": bool(np.array_equal(new, old)),
        "max_abs_diff": float(diff.max()),
        "max_abs_diff_by_epoch": diff.max(axis=1).round(8).tolist(),
        "auroc_new_vs_stored_last_epoch": [
            round(M.auroc(y_ho, new[-1]), 6),
            round(M.auroc(y_ho, old[-1]), 6),
        ],
        "within_1e-5": bool(diff.max() <= 1e-5),
        "total_runtime_s": round(time.time() - t0, 1),
    }
    run.save_results(res, "results")
    return res


def run_fold_model(
    cfg: dict[str, Any], run: ExperimentRun, cv_run: Path, cv_results: dict[str, Any], fold: int
) -> dict[str, Any]:
    t0 = time.time()
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    pool_all, pool_eval, fd, cache, channels = _common(cfg)
    if cv_results["channels"] != channels or int(cv_results["seed"]) != int(cfg["seed"]):
        raise ValueError("fold model must use the channels and seed of its CV run")
    folds = fd["folds"]
    e_star = int(cv_results["selected_epoch"])
    target = float(cfg["eval"].get("target_sensitivity", 0.9))
    c_tr = _restrict(pool_all, {p for p, f in folds.items() if f != fold}, f"fold{fold}_train")
    c_ho = _restrict(pool_eval, {p for p, f in folds.items() if f == fold}, f"fold{fold}_ho")
    x_tr, y_tr = cache.select(c_tr, channels)
    x_ho, y_ho = cache.select(c_ho, channels)
    r = fit(
        cfg,
        x_tr,
        y_tr,
        len(channels),
        device,
        eval_sets={"heldout": x_ho},
        eval_labels={"heldout": y_ho},
        stop_after_epoch=e_star,
        log_prefix=f"fold{fold}",
        run=run,
    )
    stored = np.load(cv_run / "results" / "oof_logits_by_epoch.npy")
    rows = np.array([i for i, p in enumerate(pool_eval.patient_keys) if folds[p] == fold])
    new = np.stack(r.eval_logits["heldout"])  # [e*+1, n]
    old = stored[: e_star + 1, rows]
    diff = np.abs(new.astype(np.float64) - old.astype(np.float64))
    t_new = M.threshold_for_sensitivity(y_ho, new[e_star].astype(float), target)
    t_old = M.threshold_for_sensitivity(y_ho, old[e_star].astype(float), target)
    ok = bool(diff.max() <= 1e-5)
    ck = run.checkpoint_dir / "fold_model.pt"
    torch.save(
        {
            "state_dict": {k: v.cpu() for k, v in r.model.state_dict().items()},
            "epoch": e_star,
            "fold": fold,
            "channels": channels,
            "arch": cfg["model"]["arch"],
            "fold_threshold_logit": t_new,
            "cv_run": cv_run.name,
            "integrity_ok": ok,
        },
        ck,
    )
    res = {
        "stage": "fold_model",
        "experiment": cfg["experiment"]["name"],
        "cv_run": cv_run.name,
        "channels": channels,
        "seed": int(cfg["seed"]),
        "fold": fold,
        "epoch": e_star,
        "target_sensitivity": target,
        "fold_threshold_logit": t_new,
        "fold_threshold_logit_from_stored_oof": t_old,
        "heldout_auroc_at_epoch": round(M.auroc(y_ho, new[e_star]), 6),
        "bitwise_identical": bool(np.array_equal(new, old)),
        "max_abs_diff": float(diff.max()),
        "within_1e-5": ok,
        "checkpoint": str(ck.relative_to(run.run_dir)),
        "total_runtime_s": round(time.time() - t0, 1),
    }
    run.save_results(res, "results")
    return res
