"""Development-only model selection by patient-level cross-validation (protocol v2).

See docs/EVALUATION_PROTOCOL.md section 4. Two stages:

``run_cv`` (selection, development data only)
    The development pool (research train + research val patients) is split
    into K patient-level, label-stratified folds that are fixed for all seeds
    and input variants (``data/splits/picai_dev_cv5_v1.json``). For each fold a
    model is trained on all exams of the other folds' patients, with the same
    recipe as E1, and its logits on the held-out patients (earliest exam per
    patient) are recorded after **every** epoch. From these out-of-fold (OOF)
    predictions:

    * the epoch is chosen as the argmax of the 3-epoch centred moving average
      of the mean per-fold AUROC (pre-declared; no other selection);
    * Platt calibration and the threshold (sensitivity >= target) are fitted on
      the pooled OOF predictions at that epoch;
    * threshold transfer is measured honestly by choosing the threshold on
      K-1 folds and applying it to the remaining fold;
    * calibration is measured by cross-fitting Platt scaling the same way.

``run_final`` (one model for later evaluation)
    Retrains on the whole development pool with the CV recipe and stops after
    the selected epoch (same learning-rate schedule as in CV), then applies the
    CV Platt calibration and threshold unchanged. It evaluates the research test
    cohort only when ``final.evaluate_test`` is true, and never touches
    external data.

The training loop mirrors :func:`prostate_vlm.training.baseline.run_baseline`
(that function is left unchanged so committed E1 results stay reproducible).
"""

from __future__ import annotations

import hashlib
import json
import logging
import math
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import torch

from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import Cohort, load_cohorts
from prostate_vlm.experiments.run import ExperimentRun
from prostate_vlm.models.cnn3d import build_model, n_parameters
from prostate_vlm.training.baseline import platt, predict
from prostate_vlm.training.data import AugmentConfig, VolumeCache, augment
from prostate_vlm.utils.seed import seed_everything

logger = logging.getLogger(__name__)


# ------------------------------------------------------------------ folds
def make_folds(eval_cohort: Cohort, k: int, seed: int) -> dict[str, int]:
    """Patient -> fold, stratified by the label of the patient's evaluation exam."""
    rng = np.random.default_rng(seed)
    pats = np.array(eval_cohort.patient_keys)
    if len(set(pats)) != len(pats):
        raise ValueError("evaluation cohort must have one exam per patient")
    y = np.asarray(eval_cohort.labels)
    folds: dict[str, int] = {}
    for cls in (1, 0):
        members = pats[y == cls]
        members = members[rng.permutation(len(members))]
        offset = len(folds) % k  # continue the round-robin so fold sizes stay balanced
        for i, p in enumerate(members):
            folds[str(p)] = (i + offset) % k
    return dict(sorted(folds.items()))


def folds_hash(folds: dict[str, int]) -> str:
    return hashlib.sha256(json.dumps(sorted(folds.items())).encode()).hexdigest()


def load_folds(path: str | Path) -> dict[str, Any]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if folds_hash(data["folds"]) != data["sha256"]:
        raise ValueError(f"{path}: fold assignment does not match its hash")
    return data


def _restrict(c: Cohort, patients: set[str], name: str) -> Cohort:
    idx = [i for i, p in enumerate(c.patient_keys) if p in patients]
    return Cohort(
        name,
        tuple(c.exam_keys[i] for i in idx),
        tuple(c.labels[i] for i in idx),
        c.role,
        c.protocol,
        f"{c.name} restricted",
    )


# ------------------------------------------------------------------ training
@dataclass
class FitResult:
    model: torch.nn.Module
    history: list[dict] = field(default_factory=list)
    eval_logits: dict[str, list[np.ndarray]] = field(default_factory=dict)
    train_s: float = 0.0
    peak_gb: float | None = None


def fit(
    cfg: dict[str, Any],
    x_tr: np.ndarray,
    y_tr: np.ndarray,
    n_channels: int,
    device: torch.device,
    eval_sets: dict[str, np.ndarray] | None = None,
    eval_labels: dict[str, np.ndarray] | None = None,
    stop_after_epoch: int | None = None,
    log_prefix: str = "",
    run: ExperimentRun | None = None,
) -> FitResult:
    """Train with the E1 recipe. The LR schedule always spans ``train.epochs``;
    ``stop_after_epoch`` truncates training (used by the final refit)."""
    seed = int(cfg["seed"])
    seed_everything(seed, bool(cfg.get("deterministic", False)))
    tr = cfg["train"]
    eval_sets = eval_sets or {}
    eval_labels = eval_labels or {}
    t0 = time.time()
    model = build_model(cfg["model"]["arch"], n_channels, cfg["model"].get("dropout", 0.0))
    model.to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=tr["lr"], weight_decay=tr["weight_decay"])
    epochs, bs = int(tr["epochs"]), int(tr["batch_size"])
    steps_per_epoch = math.ceil(len(x_tr) / bs)
    warm = int(tr.get("warmup_epochs", 1)) * steps_per_epoch
    total = epochs * steps_per_epoch
    sched = torch.optim.lr_scheduler.LambdaLR(
        opt,
        lambda s: (
            (s + 1) / warm
            if s < warm
            else 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, total - warm)))
        ),
    )
    pos_w = (
        (len(y_tr) - y_tr.sum()) / max(1.0, y_tr.sum()) if tr.get("pos_weight") == "auto" else 1.0
    )
    loss_fn = torch.nn.BCEWithLogitsLoss(pos_weight=torch.tensor(pos_w, device=device))
    aug_cfg = AugmentConfig(**cfg.get("augment", {}))
    gen = torch.Generator().manual_seed(seed)
    amp = tr.get("amp", "bf16") == "bf16" and device.type == "cuda"
    if device.type == "cuda":
        torch.cuda.reset_peak_memory_stats()

    res = FitResult(model=model, eval_logits={k: [] for k in eval_sets})
    last = epochs - 1 if stop_after_epoch is None else min(int(stop_after_epoch), epochs - 1)
    for epoch in range(last + 1):
        model.train()
        te = time.time()
        order = torch.randperm(len(x_tr), generator=gen).numpy()
        losses = []
        for i in range(0, len(order), bs):
            idx = np.sort(order[i : i + bs])
            if len(idx) < 2:  # BatchNorm cannot train on one sample; never hit at bs 8 here
                continue
            xb = torch.from_numpy(np.asarray(x_tr[idx], np.float32)).to(device)
            yb = torch.from_numpy(y_tr[idx]).to(device)
            xb = augment(xb, aug_cfg, gen)
            with torch.autocast(device.type, dtype=torch.bfloat16, enabled=amp):
                logit = model(xb).float().squeeze(1)
            loss = loss_fn(logit, yb)
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            losses.append(loss.item())
        rec: dict[str, Any] = {
            "epoch": epoch,
            "train_loss": float(np.mean(losses)),
            "lr": sched.get_last_lr()[0],
        }
        for name, x in eval_sets.items():
            lg = predict(model, x, device, amp=amp)
            res.eval_logits[name].append(lg)
            if name in eval_labels:
                rec[f"{name}_auroc"] = M.auroc(eval_labels[name], lg)
        rec["epoch_s"] = round(time.time() - te, 1)
        res.history.append(rec)
        if run is not None:
            run.log_metrics(rec, step=epoch, split=log_prefix or "train")
        logger.info(
            "%sepoch %d loss %.4f %s (%.0fs)",
            f"[{log_prefix}] " if log_prefix else "",
            epoch,
            rec["train_loss"],
            " ".join(f"{k} {v:.4f}" for k, v in rec.items() if k.endswith("_auroc")),
            rec["epoch_s"],
        )
    res.train_s = time.time() - t0
    if device.type == "cuda":
        res.peak_gb = torch.cuda.max_memory_allocated() / 1e9
    return res


# ------------------------------------------------------------------ selection helpers
def select_epoch(per_fold_auroc: np.ndarray, window: int = 3) -> tuple[int, np.ndarray]:
    """argmax of the centred moving average of the mean per-fold AUROC.
    ``per_fold_auroc``: [folds, epochs]. Edges use the available neighbours."""
    mean = np.nanmean(per_fold_auroc, axis=0)
    h = window // 2
    smooth = np.array(
        [np.mean(mean[max(0, e - h) : e + h + 1]) for e in range(len(mean))], dtype=float
    )
    return int(np.argmax(smooth)), smooth


def _threshold(y, s, rule: str, target: float) -> float:
    if rule == "sensitivity":
        return M.threshold_for_sensitivity(y, s, target)
    if rule == "specificity":
        return M.threshold_for_specificity(y, s, target)
    return M.threshold_youden(y, s)


def threshold_transfer(
    y: np.ndarray, s: np.ndarray, fold: np.ndarray, rule: str, target: float
) -> dict[str, Any]:
    """Choose the threshold on K-1 folds' OOF predictions, apply it to the
    held-out fold. Returns per-fold thresholds and the pooled transferred
    sensitivity/specificity (an honest estimate of threshold behaviour)."""
    pred = np.zeros_like(y)
    per_fold = []
    for f in sorted(set(fold.tolist())):
        out = fold == f
        thr = _threshold(y[~out], s[~out], rule, target)
        pred[out] = (s[out] >= thr).astype(int)
        own = _threshold(y[out], s[out], rule, target)
        yf, pf = y[out], (s[out] >= thr)
        per_fold.append(
            {
                "fold": int(f),
                "threshold_from_other_folds": float(thr),
                "threshold_on_own_fold": float(own),
                "sensitivity": float(pf[yf == 1].mean()) if (yf == 1).any() else float("nan"),
                "specificity": float((~pf)[yf == 0].mean()) if (yf == 0).any() else float("nan"),
            }
        )
    tp = int(((pred == 1) & (y == 1)).sum())
    tn = int(((pred == 0) & (y == 0)).sum())
    thrs = [p["threshold_from_other_folds"] for p in per_fold]
    return {
        "per_fold": per_fold,
        "pooled_transferred_sensitivity": tp / max(1, int((y == 1).sum())),
        "pooled_transferred_specificity": tn / max(1, int((y == 0).sum())),
        "threshold_sd_across_folds": float(np.std(thrs, ddof=1)) if len(thrs) > 1 else 0.0,
    }


def crossfit_calibration(y: np.ndarray, s: np.ndarray, fold: np.ndarray) -> dict[str, Any]:
    """Platt scaling fitted on K-1 folds and applied to the held-out fold."""
    prob = np.zeros(len(y), float)
    for f in sorted(set(fold.tolist())):
        out = fold == f
        prob[out] = platt(s[~out], y[~out]).predict_proba(s[out].reshape(-1, 1))[:, 1]
    cal = M.calibration_curve(y, prob)
    return {"brier": cal["brier"], "ece": cal["ece"], "bins": cal["bins"]}


# ------------------------------------------------------------------ stage 1: CV
def _setup(cfg):
    d = cfg["data"]
    cohorts = load_cohorts(d["cohorts"])
    pool_all, pool_eval = cohorts[d["cv_train_pool"]], cohorts[d["cv_eval_pool"]]
    for c in (pool_all, pool_eval):
        if c.role != "development":
            raise RuntimeError(f"{c.name}: model selection uses development data only")
    return cohorts, pool_all, pool_eval


def run_cv(cfg: dict[str, Any], run: ExperimentRun) -> dict[str, Any]:
    t0 = time.time()
    d, ev, cv = cfg["data"], cfg["eval"], cfg["cv"]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    _, pool_all, pool_eval = _setup(cfg)
    fd = load_folds(cv["folds"])
    folds = fd["folds"]
    if set(folds) != set(pool_eval.patient_keys):
        raise ValueError("fold file does not cover exactly the development evaluation pool")
    cache = VolumeCache(d["cache"])
    channels = list(d["channels"])
    k = int(fd["k"])
    rule, target = ev.get("threshold_rule", "sensitivity"), float(ev.get("target_sensitivity", 0.9))

    n_eval = len(pool_eval.exam_keys)
    eval_fold = np.array([folds[p] for p in pool_eval.patient_keys])
    y_eval = np.asarray(pool_eval.labels)
    epochs = int(cfg["train"]["epochs"])
    oof = np.full((epochs, n_eval), np.nan, np.float32)
    per_fold_auroc = np.full((k, epochs), np.nan)
    fold_info = []
    for f in range(k):
        tr_pat = {p for p, ff in folds.items() if ff != f}
        ho_pat = {p for p, ff in folds.items() if ff == f}
        c_tr = _restrict(pool_all, tr_pat, f"cv{k}_fold{f}_train")
        c_ho = _restrict(pool_eval, ho_pat, f"cv{k}_fold{f}_heldout")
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
            log_prefix=f"fold{f}",
            run=run,
        )
        rows = np.flatnonzero(eval_fold == f)
        for e, lg in enumerate(r.eval_logits["heldout"]):
            oof[e, rows] = lg
            per_fold_auroc[f, e] = M.auroc(y_ho, lg)
        fold_info.append(
            {
                "fold": f,
                "train_exams": len(y_tr),
                "train_pos": int(y_tr.sum()),
                "heldout_patients": len(y_ho),
                "heldout_pos": int(y_ho.sum()),
                "train_s": round(r.train_s, 1),
                "gpu_peak_memory_gb": round(r.peak_gb, 2) if r.peak_gb else None,
            }
        )
        del x_tr, r

    if np.isnan(oof).any():
        raise RuntimeError("some out-of-fold predictions are missing")
    e_star, smooth = select_epoch(per_fold_auroc, int(cv.get("smooth_window", 3)))
    s = oof[e_star].astype(float)
    cal = platt(s, y_eval)
    thr = _threshold(y_eval, s, rule, target)
    prob = cal.predict_proba(s.reshape(-1, 1))[:, 1]
    n_boot = int(ev.get("n_boot", 2000))
    seed = int(cfg["seed"])
    results: dict[str, Any] = {
        "unit": "patient",
        "stage": "cv",
        "experiment": cfg["experiment"]["name"],
        "channels": channels,
        "seed": seed,
        "folds": {"file": Path(cv["folds"]).name, "k": k, "sha256": fd["sha256"]},
        "train_pool": {"name": pool_all.name, "sha256": pool_all.content_hash()},
        "eval_pool": {
            "name": pool_eval.name,
            "sha256": pool_eval.content_hash(),
            "n": n_eval,
            "pos": int(y_eval.sum()),
        },
        "selection_rule": f"argmax of {cv.get('smooth_window', 3)}-epoch moving average "
        "of mean per-fold AUROC",
        "selected_epoch": e_star,
        "per_fold_auroc_by_epoch": per_fold_auroc.round(4).tolist(),
        "mean_fold_auroc_by_epoch": np.nanmean(per_fold_auroc, 0).round(4).tolist(),
        "smoothed_mean_fold_auroc_by_epoch": smooth.round(4).tolist(),
        "pooled_oof_auroc_by_epoch": [round(M.auroc(y_eval, oof[e]), 4) for e in range(epochs)],
        "at_selected_epoch": {
            "per_fold_auroc": per_fold_auroc[:, e_star].round(4).tolist(),
            "mean_fold_auroc": float(np.mean(per_fold_auroc[:, e_star])),
            "sd_fold_auroc": float(np.std(per_fold_auroc[:, e_star], ddof=1)),
            "pooled_oof": M.classification_report(
                y_eval,
                s,
                thr,
                prob=prob,
                reference_prevalence=ev.get("reference_prevalence"),
                n_boot=n_boot,
                seed=seed,
            ),
            "threshold_transfer": threshold_transfer(y_eval, s, eval_fold, rule, target),
            "crossfit_calibration": crossfit_calibration(y_eval, s, eval_fold),
        },
        "threshold_rule": rule,
        "target": target,
        "threshold_logit": float(thr),
        "platt": {"coef": float(cal.coef_[0][0]), "intercept": float(cal.intercept_[0])},
        "fold_info": fold_info,
        "n_parameters": n_parameters(build_model(cfg["model"]["arch"], len(channels))),
        "total_runtime_s": round(time.time() - t0, 1),
    }
    np.save(run.results_dir / "oof_logits_by_epoch.npy", oof)  # local; row order = eval pool
    with (run.results_dir / "predictions_oof.csv").open("w", encoding="utf-8") as fh:
        fh.write("exam_key,fold,label,logit,prob\n")
        for key, ff, yy, a, b in zip(pool_eval.exam_keys, eval_fold, y_eval, s, prob, strict=True):
            fh.write(f"{key},{ff},{yy},{a:.6f},{b:.6f}\n")
    run.save_results(results, "results")
    return results


# ------------------------------------------------------------------ stage 2: final refit
def run_final(cfg: dict[str, Any], run: ExperimentRun, cv_results: dict[str, Any]) -> dict:
    t0 = time.time()
    d, ev = cfg["data"], cfg["eval"]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    cohorts, pool_all, pool_eval = _setup(cfg)
    channels = list(d["channels"])
    if cv_results["channels"] != channels or cv_results["seed"] != int(cfg["seed"]):
        raise ValueError("final refit must use the channels and seed of its CV run")
    if cv_results["train_pool"]["sha256"] != pool_all.content_hash():
        raise ValueError("development pool changed since the CV run")
    cache = VolumeCache(d["cache"])
    x_tr, y_tr = cache.select(pool_all, channels)
    e_star = int(cv_results["selected_epoch"])
    r = fit(
        cfg, x_tr, y_tr, len(channels), device, stop_after_epoch=e_star, run=run, log_prefix="final"
    )
    torch.save(
        {
            "state_dict": {k: v.cpu() for k, v in r.model.state_dict().items()},
            "epoch": e_star,
            "channels": channels,
            "arch": cfg["model"]["arch"],
            "threshold_logit": cv_results["threshold_logit"],
            "platt": cv_results["platt"],
        },
        run.checkpoint_dir / "final.pt",
    )
    results: dict[str, Any] = {
        "unit": "patient",
        "stage": "final",
        "experiment": cfg["experiment"]["name"],
        "cv_run": cv_results.get("run_id"),
        "channels": channels,
        "seed": int(cfg["seed"]),
        "trained_epochs": e_star + 1,
        "train_pool": {
            "name": pool_all.name,
            "sha256": pool_all.content_hash(),
            "n": len(y_tr),
            "pos": int(y_tr.sum()),
        },
        "threshold_logit": cv_results["threshold_logit"],
        "platt": cv_results["platt"],
        "train_runtime_s": round(r.train_s, 1),
        "gpu_peak_memory_gb": round(r.peak_gb, 2) if r.peak_gb else None,
    }
    if cfg.get("final", {}).get("evaluate_test"):
        c_test = cohorts[d["test"]]
        if c_test.role != "development":
            raise RuntimeError(f"{c_test.name}: external data is never evaluated here")
        if set(c_test.patient_keys) & set(pool_all.patient_keys):
            raise RuntimeError("test patients overlap the development pool")
        x_te, y_te = cache.select(c_test, channels)
        ti = time.time()
        lg = predict(r.model, x_te, device, amp=cfg["train"].get("amp") == "bf16")
        results["inference_s_per_exam"] = round((time.time() - ti) / len(x_te), 4)
        a, b = cv_results["platt"]["coef"], cv_results["platt"]["intercept"]
        prob = 1 / (1 + np.exp(-(a * lg + b)))
        results["test"] = {
            "cohort": c_test.name,
            "cohort_sha256": c_test.content_hash(),
            **M.classification_report(
                y_te,
                lg,
                cv_results["threshold_logit"],
                prob=prob,
                reference_prevalence=ev.get("reference_prevalence"),
                n_boot=int(ev.get("n_boot", 2000)),
                seed=int(cfg["seed"]),
            ),
        }
        with (run.results_dir / "predictions_test.csv").open("w", encoding="utf-8") as fh:
            fh.write("exam_key,label,logit,prob\n")
            for key, yy, aa, bb in zip(c_test.exam_keys, c_test.labels, lg, prob, strict=True):
                fh.write(f"{key},{yy},{aa:.6f},{bb:.6f}\n")
    results["total_runtime_s"] = round(time.time() - t0, 1)
    run.save_results(results, "results")
    return results


# ------------------------------------------------------------------ official PI-CAI folds
def run_official(cfg: dict[str, Any], run: ExperimentRun, epoch: int) -> dict[str, Any]:
    """Official PI-CAI 5-fold protocol, reported separately from the research split.

    For each official fold k: train on ``picai_official_fold{k}_trainside`` with
    the E1 recipe, stop after ``epoch`` (fixed in advance from the research-
    protocol CV; nothing is tuned on official folds), score
    ``picai_official_fold{k}`` (earliest exam per patient). Threshold-free
    metrics only (AUROC, AUPRC), per fold and pooled. Official validation folds
    contain research-test patients, so these results say nothing about the
    research test cohort and are never pooled with research-protocol results.
    """
    t0 = time.time()
    d = cfg["data"]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    cohorts = load_cohorts(d["cohorts"])
    cache = VolumeCache(d["cache"])
    channels = list(d["channels"])
    seed = int(cfg["seed"])
    per_fold, ys, ss = [], [], []
    for k in range(5):
        c_tr = cohorts[f"picai_official_fold{k}_trainside"]
        c_va = cohorts[f"picai_official_fold{k}"]
        for c in (c_tr, c_va):
            if c.role != "development" or c.protocol != "official_folds":
                raise RuntimeError(f"{c.name}: not an official-fold development cohort")
        if set(c_tr.patient_keys) & set(c_va.patient_keys):
            raise RuntimeError(f"fold {k}: patient overlap between train side and fold")
        x_tr, y_tr = cache.select(c_tr, channels)
        x_va, y_va = cache.select(c_va, channels)
        r = fit(
            cfg,
            x_tr,
            y_tr,
            len(channels),
            device,
            stop_after_epoch=epoch,
            run=run,
            log_prefix=f"official{k}",
        )
        lg = predict(r.model, x_va, device, amp=cfg["train"].get("amp") == "bf16")
        per_fold.append(
            {
                "fold": k,
                "cohort_sha256": c_va.content_hash()[:16],
                "n": len(y_va),
                "pos": int(y_va.sum()),
                "auroc": M.bootstrap(
                    M.auroc, y_va, lg, n_boot=int(cfg["eval"]["n_boot"]), seed=seed
                ).to_dict(),
                "auprc": round(M.auprc(y_va, lg), 4),
                "train_s": round(r.train_s, 1),
            }
        )
        ys.append(y_va)
        ss.append(lg)
        with (run.results_dir / f"predictions_official_fold{k}.csv").open(
            "w", encoding="utf-8"
        ) as fh:
            fh.write("exam_key,label,logit\n")
            for key, yy, a in zip(c_va.exam_keys, c_va.labels, lg, strict=True):
                fh.write(f"{key},{yy},{a:.6f}\n")
        del x_tr, r
    aucs = [p["auroc"]["estimate"] for p in per_fold]
    y_all, s_all = np.concatenate(ys), np.concatenate(ss)
    results = {
        "unit": "patient",
        "stage": "official_folds",
        "protocol": "official PI-CAI 5-fold (picai_baseline 2f31d8e); separate from research split",
        "experiment": cfg["experiment"]["name"],
        "channels": channels,
        "seed": seed,
        "fixed_epoch": epoch,
        "per_fold": per_fold,
        "mean_fold_auroc": float(np.mean(aucs)),
        "sd_fold_auroc": float(np.std(aucs, ddof=1)),
        "pooled_auroc_note": "pooled over 5 different models; descriptive only",
        "pooled_auroc": float(M.auroc(y_all, s_all)),
        "n_total": int(len(y_all)),
        "pos_total": int(y_all.sum()),
        "total_runtime_s": round(time.time() - t0, 1),
    }
    run.save_results(results, "results")
    return results
