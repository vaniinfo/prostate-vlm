"""Train and evaluate the supervised 3D CNN baseline (E1) on locked cohorts.

Protocol (see docs/EVALUATION_PROTOCOL.md):
1. Train on the training cohort (all exams of training patients).
2. After every epoch compute AUROC on the validation cohort; keep the best
   epoch. This is the only model selection, and it uses development data.
3. Fit Platt scaling (1-D logistic regression on the logit) on validation, and
   choose the decision threshold on validation (default: sensitivity >= 0.9).
4. Apply model + calibration + threshold unchanged to the test cohort, once.
External cohorts are never touched here.
"""

from __future__ import annotations

import copy
import logging
import math
import time
from typing import Any

import numpy as np
import torch
from sklearn.linear_model import LogisticRegression

from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import Cohort, load_cohorts
from prostate_vlm.experiments.run import ExperimentRun
from prostate_vlm.models.cnn3d import build_model, n_parameters
from prostate_vlm.training.data import AugmentConfig, VolumeCache, augment
from prostate_vlm.utils.seed import seed_everything

logger = logging.getLogger(__name__)


def _subset(c: Cohort, n: int, seed: int) -> Cohort:
    """Deterministic, label-stratified subset (for the pipeline smoke test)."""
    if not n or n >= len(c.exam_keys):
        return c
    rng = np.random.default_rng(seed)
    idx = np.arange(len(c.exam_keys))
    pos, neg = idx[np.asarray(c.labels) == 1], idx[np.asarray(c.labels) == 0]
    k = round(n * len(pos) / len(idx))
    pick = np.sort(np.r_[rng.choice(pos, k, replace=False), rng.choice(neg, n - k, replace=False)])
    return Cohort(
        f"{c.name}_subset{n}",
        tuple(c.exam_keys[i] for i in pick),
        tuple(c.labels[i] for i in pick),
        c.role,
        c.protocol,
        f"subset of {c.name}",
    )


@torch.no_grad()
def predict(model, x: np.ndarray, device, batch_size: int = 16, amp: bool = True) -> np.ndarray:
    model.eval()
    out = []
    for i in range(0, len(x), batch_size):
        xb = torch.from_numpy(np.asarray(x[i : i + batch_size], np.float32)).to(device)
        with torch.autocast(
            device.type, dtype=torch.bfloat16, enabled=amp and device.type == "cuda"
        ):
            out.append(model(xb).float().squeeze(1).cpu().numpy())
    return np.concatenate(out)


def platt(val_logits, val_y) -> LogisticRegression:
    return LogisticRegression(alpha=1e-6, max_iter=1000).fit(
        np.asarray(val_logits).reshape(-1, 1), val_y
    )


def run_baseline(cfg: dict[str, Any], run: ExperimentRun) -> dict[str, Any]:
    t0 = time.time()
    seed = int(cfg["seed"])
    seed_everything(seed, bool(cfg.get("deterministic", False)))
    d, tr, ev = cfg["data"], cfg["train"], cfg["eval"]
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    cohorts = load_cohorts(d["cohorts"])
    c_train = _subset(cohorts[d["train"]], int(d.get("subset", 0)), seed)
    c_val = _subset(cohorts[d["val"]], int(d.get("val_subset", 0)), seed)
    c_test = cohorts[d["test"]] if d.get("test") else None
    for c in (c_train, c_val, *([c_test] if c_test else [])):
        if c.role != "development":
            raise RuntimeError(f"{c.name}: baseline training/selection uses development data only")

    cache = VolumeCache(d["cache"])
    channels = list(d["channels"])
    x_tr, y_tr = cache.select(c_train, channels)
    x_va, y_va = cache.select(c_val, channels)

    model = build_model(cfg["model"]["arch"], len(channels), cfg["model"].get("dropout", 0.0))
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

    best = {"auroc": -1.0, "epoch": -1, "state": None}
    history = []
    for epoch in range(epochs):
        model.train()
        te = time.time()
        order = torch.randperm(len(x_tr), generator=gen).numpy()
        losses = []
        for i in range(0, len(order), bs):
            idx = np.sort(order[i : i + bs])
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
        val_logits = predict(model, x_va, device, amp=amp)
        val_auc = M.auroc(y_va, val_logits)
        rec = {
            "epoch": epoch,
            "train_loss": float(np.mean(losses)),
            "val_auroc": val_auc,
            "lr": sched.get_last_lr()[0],
            "epoch_s": round(time.time() - te, 1),
        }
        history.append(rec)
        run.log_metrics(rec, step=epoch, split="train/val")
        logger.info(
            "epoch %d loss %.4f val AUROC %.4f (%.0fs)",
            epoch,
            rec["train_loss"],
            val_auc,
            rec["epoch_s"],
        )
        if val_auc > best["auroc"]:
            best = {
                "auroc": val_auc,
                "epoch": epoch,
                "state": copy.deepcopy({k: v.cpu() for k, v in model.state_dict().items()}),
            }

    model.load_state_dict(best["state"])
    torch.save(
        {
            "state_dict": best["state"],
            "epoch": best["epoch"],
            "channels": channels,
            "arch": cfg["model"]["arch"],
        },
        run.checkpoint_dir / "best.pt",
    )
    train_s = time.time() - t0
    peak_gb = torch.cuda.max_memory_allocated() / 1e9 if device.type == "cuda" else None

    # ---- calibration + threshold on validation (development data only)
    val_logits = predict(model, x_va, device, amp=amp)
    cal = platt(val_logits, y_va)
    rule = ev.get("threshold_rule", "sensitivity")
    if rule == "sensitivity":
        thr = M.threshold_for_sensitivity(
            y_va, val_logits, float(ev.get("target_sensitivity", 0.9))
        )
    else:
        thr = M.threshold_youden(y_va, val_logits)
    n_boot = int(ev.get("n_boot", 2000))
    ref_prev = ev.get("reference_prevalence")
    results: dict[str, Any] = {
        "unit": "patient",
        "experiment": cfg["experiment"]["name"],
        "channels": channels,
        "best_epoch": best["epoch"],
        "threshold_rule": rule,
        "threshold_logit": thr,
        "train_cohort": {
            "name": c_train.name,
            "sha256": c_train.content_hash(),
            "n": len(y_tr),
            "pos": int(y_tr.sum()),
        },
        "n_parameters": n_parameters(model),
        "train_runtime_s": round(train_s, 1),
        "gpu_peak_memory_gb": round(peak_gb, 2) if peak_gb else None,
        "history": history,
    }
    val_prob = cal.predict_proba(val_logits.reshape(-1, 1))[:, 1]
    results["val"] = {
        "cohort": c_val.name,
        "cohort_sha256": c_val.content_hash(),
        **M.classification_report(
            y_va,
            val_logits,
            thr,
            prob=val_prob,
            reference_prevalence=ref_prev,
            n_boot=n_boot,
            seed=seed,
        ),
    }
    preds = {"val": (c_val, val_logits, val_prob)}
    if c_test is not None:
        ti = time.time()
        x_te, y_te = cache.select(c_test, channels)
        te_logits = predict(model, x_te, device, amp=amp)
        te_prob = cal.predict_proba(te_logits.reshape(-1, 1))[:, 1]
        results["inference_s_per_exam"] = round((time.time() - ti) / len(x_te), 4)
        results["test"] = {
            "cohort": c_test.name,
            "cohort_sha256": c_test.content_hash(),
            **M.classification_report(
                y_te,
                te_logits,
                thr,
                prob=te_prob,
                reference_prevalence=ref_prev,
                n_boot=n_boot,
                seed=seed,
            ),
        }
        preds["test"] = (c_test, te_logits, te_prob)
    # patient-level predictions stay in the (git-ignored) run directory
    for split, (c, lg, pr) in preds.items():
        with (run.results_dir / f"predictions_{split}.csv").open("w", encoding="utf-8") as f:
            f.write("exam_key,label,logit,prob\n")
            for k, y, a, b in zip(c.exam_keys, c.labels, lg, pr, strict=True):
                f.write(f"{k},{y},{a:.6f},{b:.6f}\n")
    results["total_runtime_s"] = round(time.time() - t0, 1)
    run.save_results(results, "results")
    return results
