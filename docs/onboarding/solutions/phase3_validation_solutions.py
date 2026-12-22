"""Reference solution for exercise P3 "Validation, cross-validation and simple baselines"
-- MENTORS ONLY.

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P3).
Background:   docs/onboarding/MODULE_15_VALIDATION_AND_HONEST_RESULTS.md
Starter:      docs/onboarding/exercises/phase3_validation.py

Run from the repository root (needs PyTorch for prostate_vlm.training.cv):

    .venv/Scripts/python docs/onboarding/solutions/phase3_validation_solutions.py

EVERYTHING HERE IS SYNTHETIC: made-up patients, scores, gland volumes, PI-RADS
reads and training runs, with fixed seeds. The only real numbers are a few
*aggregate* cohort sizes from the project (1,031 development patients with 292
csPCa; validation 148 / 42; test 444 / 126), used to give the toy data the
same shape as the real cohorts. No patient data, no images, no real model
outputs. Numbers produced here say nothing about any real model.
"""

from __future__ import annotations

import hashlib
import time

import numpy as np
from scipy.stats import norm

from prostate_vlm.evaluation import metrics as M
from prostate_vlm.evaluation.cohorts import Cohort
from prostate_vlm.evaluation.probes import LinearProbe
from prostate_vlm.training.cv import folds_hash, make_folds, select_epoch, threshold_transfer

# Aggregate cohort sizes of the project (not patient data)
DEV_N, DEV_POS = 1031, 292  # development pool used for 5-fold CV (protocol v2)
VAL_N, VAL_POS = 148, 42  # the single validation split of protocol v1
TEST_N, TEST_POS = 444, 126  # research test cohort
FOLD_SEED = 20261221  # the seed of the project's fixed folds

# --------------------------------------------------------------------------- helpers (given)


def labels(n: int, n_pos: int, rng) -> np.ndarray:
    """``n`` made-up patients, exactly ``n_pos`` of them csPCa (1), in random order."""
    y = np.r_[np.ones(n_pos, int), np.zeros(n - n_pos, int)]
    return y[rng.permutation(n)]


def separation_for_auc(auc: float, noise_var: float = 0.0) -> float:
    """Gap between the class means of two normal score distributions (each with
    variance 1 + noise_var) that gives the requested AUROC."""
    return float(np.sqrt(2 * (1 + noise_var)) * norm.ppf(auc))


def toy_cohort(name: str, y: np.ndarray) -> Cohort:
    """A development Cohort with made-up keys 'toy:<patient>:<exam>'."""
    keys = tuple(f"toy:P{i:04d}:E1" for i in range(len(y)))
    return Cohort(name, keys, tuple(int(v) for v in y), "development", "research_split")


def training_curve(y: np.ndarray, epochs: int, rng, true_auc: float = 0.70, wobble: float = 0.5):
    """Scores of one made-up model after every epoch: [epochs, patients].

    Each patient has a fixed "how cancer-like" value; every epoch adds fresh
    noise (``wobble``), the way a network's scores move a little from epoch to
    epoch. The TRUE AUROC is the same (``true_auc``) at every epoch, so no
    epoch is really better than another.
    """
    d = separation_for_auc(true_auc, wobble**2)
    z = d * y + rng.normal(size=len(y))
    return z + wobble * rng.normal(size=(epochs, len(y)))


def toy_gland_volumes(y: np.ndarray, rng):
    """Made-up gland volumes (mL) and a made-up "CNN" score for patients ``y``.

    csPCa patients get somewhat SMALLER glands (in PI-CAI, smaller glands had a
    higher csPCa rate). The "CNN" score uses gland size *and* a second,
    independent cancer signal that size does not capture.
    """
    shift = 0.45 * np.sqrt(2) * norm.ppf(0.69)  # log-volume gap for AUROC ~0.69
    log_v = np.log(50) - shift * y + rng.normal(0, 0.45, len(y))
    other = 0.6 * y + rng.normal(size=len(y))  # what the image shows beyond size
    size_z = -(log_v - np.log(50)) / 0.45
    cnn = 0.4 * size_z + 0.8 * other + rng.normal(0, 0.5, len(y))
    return np.exp(log_v), cnn


def toy_pirads_cohort(n: int = 1500, seed: int = 8):
    """Made-up PI-RADS reads, biopsy decisions and labels, PI-CAI-like in shape.

    Returns (pirads, true_cspca, biopsied, label). Rules, as in PI-CAI:
    every read of PI-RADS >= 3 is biopsied; reads of 1-2 are biopsied only
    sometimes; an unbiopsied exam is labelled NEGATIVE without anyone looking
    for cancer. ``true_cspca`` is known only because the data are made up.
    """
    rng = np.random.default_rng(seed)
    truth = (rng.random(n) < 0.30).astype(int)
    p_pos = [0.02, 0.06, 0.12, 0.35, 0.45]
    p_neg = [0.12, 0.48, 0.16, 0.16, 0.08]
    pirads = np.where(
        truth == 1, rng.choice(5, n, p=p_pos) + 1, rng.choice(5, n, p=p_neg) + 1
    ).astype(int)
    biopsied = (pirads >= 3) | (rng.random(n) < 0.24)
    label = np.where(biopsied, truth, 0)
    return pirads, truth, biopsied, label


# --------------------------------------------------------------------------- P3.1


def part1_folds() -> dict:
    rng = np.random.default_rng(1)
    y = labels(DEV_N, DEV_POS, rng)
    cohort = toy_cohort("toy_dev_pool", y)
    folds = make_folds(cohort, k=5, seed=FOLD_SEED)
    fold = np.array([folds[p] for p in cohort.patient_keys])
    print(f"[P3.1] {DEV_N} patients, {DEV_POS} csPCa -> 5 patient-level folds")
    for f in range(5):
        m = fold == f
        print(f"[P3.1]   fold {f}: {m.sum()} patients, {y[m].sum()} csPCa")
    print(f"[P3.1] every patient in exactly one fold: {len(folds) == DEV_N}")
    same = folds_hash(make_folds(cohort, k=5, seed=FOLD_SEED)) == folds_hash(folds)
    other = folds_hash(make_folds(cohort, k=5, seed=FOLD_SEED + 1)) == folds_hash(folds)
    print(f"[P3.1] same seed -> same folds: {same}; different seed -> same folds: {other}")
    return {"fold": fold, "y": y}


# --------------------------------------------------------------------------- P3.2


def part2_validation_optimism(n_repeats: int = 50, epochs: int = 40) -> dict:
    rng = np.random.default_rng(2)
    v1_val, v1_test, cv_sel, cv_test = [], [], [], []
    for _ in range(n_repeats):
        # Protocol v1: pick the best epoch on 148 validation patients (42 csPCa)
        yv, yt = labels(VAL_N, VAL_POS, rng), labels(TEST_N, TEST_POS, rng)
        sv, st = training_curve(yv, epochs, rng), training_curve(yt, epochs, rng)
        val_auc = np.array([M.auroc(yv, sv[e]) for e in range(epochs)])
        best = int(np.argmax(val_auc))
        v1_val.append(val_auc[best])
        v1_test.append(M.auroc(yt, st[best]))
        # Protocol v2: 5 folds over 1,031 patients, smoothed mean fold AUROC
        yd = labels(DEV_N, DEV_POS, rng)
        fold = np.array(list(make_folds(toy_cohort("d", yd), 5, FOLD_SEED).values()))
        sd = training_curve(yd, epochs, rng)
        per_fold = np.array(
            [[M.auroc(yd[fold == f], sd[e, fold == f]) for e in range(epochs)] for f in range(5)]
        )
        e_star, smooth = select_epoch(per_fold, window=3)
        cv_sel.append(smooth[e_star])
        cv_test.append(M.auroc(yt, st[e_star]))
    out = {
        k: float(np.mean(v))
        for k, v in (
            ("v1_val", v1_val),
            ("v1_test", v1_test),
            ("cv_sel", cv_sel),
            ("cv_test", cv_test),
        )
    }
    print(
        f"[P3.2] true AUROC at EVERY epoch = 0.70; {epochs} epochs; {n_repeats} simulated studies"
    )
    print(
        f"[P3.2] v1 (best of {epochs} on 42 positives): validation {out['v1_val']:.3f}  "
        f"test {out['v1_test']:.3f}  optimism {out['v1_val'] - out['v1_test']:+.3f}"
    )
    print(
        f"[P3.2] v2 (5-fold CV, 292 positives, smoothed): selection {out['cv_sel']:.3f}  "
        f"test {out['cv_test']:.3f}  optimism {out['cv_sel'] - out['cv_test']:+.3f}"
    )
    print(
        f"[P3.2] v1 validation-test gap > 0.08 in {np.mean(np.array(v1_val) - v1_test > 0.08):.0%}"
        " of simulated studies"
    )
    return out


# --------------------------------------------------------------------------- P3.3


def part3_threshold_transfer(n_repeats: int = 300) -> dict:
    rng = np.random.default_rng(3)
    d = separation_for_auc(0.70)
    sens = []
    for _ in range(n_repeats):
        yv, yt = labels(VAL_N, VAL_POS, rng), labels(TEST_N, TEST_POS, rng)
        sv, st = d * yv + rng.normal(size=VAL_N), d * yt + rng.normal(size=TEST_N)
        thr = M.threshold_for_sensitivity(yv, sv, 0.90)
        sens.append(M.threshold_metrics(yt, st, thr)["sensitivity"])
    sens = np.array(sens)
    q = np.quantile(sens, [0.05, 0.5, 0.95])
    print(
        f"[P3.3] v1: threshold for sensitivity 0.90 on 42 positives -> test sens. "
        f"5th/50th/95th pct {q[0]:.2f} / {q[1]:.2f} / {q[2]:.2f}"
    )
    print(f"[P3.3]     one validation positive = {1 / VAL_POS:.3f} of sensitivity")
    yd = labels(DEV_N, DEV_POS, rng)
    fold = np.array(list(make_folds(toy_cohort("d", yd), 5, FOLD_SEED).values()))
    sd = d * yd + rng.normal(size=DEV_N)
    tt = threshold_transfer(yd, sd, fold, "sensitivity", 0.90)
    per = [p["sensitivity"] for p in tt["per_fold"]]
    print(
        "[P3.3] v2 transfer (choose on 4 folds, apply to the 5th): per-fold sensitivity "
        + " ".join(f"{s:.2f}" for s in per)
    )
    print(
        f"[P3.3]     pooled transferred sensitivity {tt['pooled_transferred_sensitivity']:.3f}, "
        f"specificity {tt['pooled_transferred_specificity']:.3f}, "
        f"threshold SD {tt['threshold_sd_across_folds']:.3f}"
    )
    return {"v1_quantiles": q, "transfer": tt}


# --------------------------------------------------------------------------- P3.4


def part4_auroc_ci() -> dict:
    rng = np.random.default_rng(4)
    y = labels(TEST_N, TEST_POS, rng)
    z = separation_for_auc(0.70, 0.36) * y + rng.normal(size=TEST_N)
    a = z + 0.6 * rng.normal(size=TEST_N)  # model A
    b = z + 0.6 * rng.normal(size=TEST_N) + 0.12 * y  # model B, slightly better
    ra = M.bootstrap(M.auroc, y, a, n_boot=2000, seed=0)
    rb = M.bootstrap(M.auroc, y, b, n_boot=2000, seed=0)
    for name, r in (("A", ra), ("B", rb)):
        print(
            f"[P3.4] model {name}: AUROC {r.estimate:.3f} (95% CI {r.ci_low:.3f}-{r.ci_high:.3f}), "
            f"width {r.ci_high - r.ci_low:.3f}"
        )
    dl = M.delong_test(y, b, a)
    print(
        f"[P3.4] B - A = {dl['difference']:+.3f}, DeLong p = {dl['p_value']:.2f} "
        f"(same {TEST_N} patients)"
    )
    half = rng.choice(TEST_N, TEST_N // 2, replace=False)
    rh = M.bootstrap(M.auroc, y[half], a[half], n_boot=2000, seed=0)
    print(f"[P3.4] model A on half the patients: CI width {rh.ci_high - rh.ci_low:.3f}")
    return {"a": ra, "b": rb, "delong": dl}


# --------------------------------------------------------------------------- P3.5


def part5_simple_baseline() -> dict:
    rng = np.random.default_rng(5)
    y_dev, y_te = labels(DEV_N, DEV_POS, rng), labels(TEST_N, TEST_POS, rng)
    vol_dev, cnn_dev = toy_gland_volumes(y_dev, rng)
    vol_te, cnn_te = toy_gland_volumes(y_te, rng)
    # Direction of the one-number baseline is fixed on DEVELOPMENT data
    sign = 1.0 if M.auroc(y_dev, vol_dev) >= 0.5 else -1.0
    print(
        f"[P3.5] development: AUROC of raw volume {M.auroc(y_dev, vol_dev):.3f} -> use "
        f"{'larger' if sign > 0 else 'smaller'} gland = higher risk"
    )
    base = M.bootstrap(M.auroc, y_te, sign * vol_te, n_boot=2000, seed=0)
    cnn = M.bootstrap(M.auroc, y_te, cnn_te, n_boot=2000, seed=0)
    dl = M.delong_test(y_te, cnn_te, sign * vol_te)
    print(
        f"[P3.5] test: gland volume alone AUROC {base.estimate:.3f} "
        f"({base.ci_low:.3f}-{base.ci_high:.3f})"
    )
    print(
        f"[P3.5] test: toy CNN            AUROC {cnn.estimate:.3f} "
        f"({cnn.ci_low:.3f}-{cnn.ci_high:.3f});  DeLong p = {dl['p_value']:.2f}"
    )
    cuts = np.quantile(vol_dev, [1 / 3, 2 / 3])  # tertile cut points from DEVELOPMENT data
    tert = np.digitize(vol_te, cuts)
    within = []
    for t, name in enumerate(("small", "middle", "large")):
        m = tert == t
        within.append(M.auroc(y_te[m], cnn_te[m]))
        print(
            f"[P3.5]   {name:<6} glands: n={m.sum():>3}, csPCa {y_te[m].mean():.2f}, "
            f"toy CNN AUROC {within[-1]:.3f}, volume AUROC {M.auroc(y_te[m], -vol_te[m]):.3f}"
        )
    # Incremental value: [log volume] vs [log volume + CNN score], probe C chosen on validation
    tr, va = np.arange(DEV_N) < 800, np.arange(DEV_N) >= 800
    x1_dev, x1_te = np.log(vol_dev)[:, None], np.log(vol_te)[:, None]
    x2_dev, x2_te = np.c_[x1_dev, cnn_dev], np.c_[x1_te, cnn_te]
    p1 = LinearProbe().fit(x1_dev[tr], y_dev[tr], x1_dev[va], y_dev[va])
    p2 = LinearProbe().fit(x2_dev[tr], y_dev[tr], x2_dev[va], y_dev[va])
    inc = (M.auroc(y_te, p1.score(x1_te)), M.auroc(y_te, p2.score(x2_te)))
    print(f"[P3.5] logistic regression: volume only {inc[0]:.3f} -> volume + CNN {inc[1]:.3f}")
    return {"volume": base, "cnn": cnn, "within_tertiles": within, "incremental": inc}


# --------------------------------------------------------------------------- P3.6


def part6_seed_vs_sampling(n_seeds: int = 5) -> dict:
    rng = np.random.default_rng(6)
    y = labels(TEST_N, TEST_POS, rng)
    z = separation_for_auc(0.70, 0.36) * y + rng.normal(size=TEST_N)
    aucs = []
    for seed in range(n_seeds):
        s = z + 0.6 * np.random.default_rng(100 + seed).normal(size=TEST_N)  # one training run
        aucs.append(M.auroc(y, s))
    aucs = np.array(aucs)
    one = M.bootstrap(
        M.auroc, y, z + 0.6 * np.random.default_rng(100).normal(size=TEST_N), n_boot=2000, seed=0
    )
    print("[P3.6] same patients, 5 training seeds: AUROC " + " ".join(f"{a:.3f}" for a in aucs))
    print(
        f"[P3.6] training-seed variability: mean {aucs.mean():.3f}, SD {aucs.std(ddof=1):.3f}, "
        f"range {aucs.max() - aucs.min():.3f}"
    )
    print(
        f"[P3.6] patient-sampling uncertainty (seed 0, bootstrap): 95% CI "
        f"{one.ci_low:.3f}-{one.ci_high:.3f}, half-width {(one.ci_high - one.ci_low) / 2:.3f}"
    )
    return {"seed_aucs": aucs, "bootstrap": one}


# --------------------------------------------------------------------------- P3.7


def part7_reproducibility() -> dict:
    import torch

    from prostate_vlm.utils.seed import seed_everything

    def train(seed: int):
        seed_everything(seed, deterministic=True)
        x = torch.randn(256, 8)
        y = (x[:, 0] + 0.5 * torch.randn(256) > 0).float()
        model = torch.nn.Linear(8, 1)
        opt = torch.optim.SGD(model.parameters(), lr=0.1)
        for _ in range(100):
            idx = torch.randint(0, 256, (32,))
            loss = torch.nn.functional.binary_cross_entropy_with_logits(
                model(x[idx]).squeeze(1), y[idx]
            )
            opt.zero_grad()
            loss.backward()
            opt.step()
        with torch.no_grad():
            pred = model(x).squeeze(1)
        return model, hashlib.sha256(pred.numpy().tobytes()).hexdigest()[:12]

    m1, h1 = train(42)
    m2, h2 = train(42)
    m3, h3 = train(43)
    same = all(torch.equal(a, b) for a, b in zip(m1.parameters(), m2.parameters(), strict=True))
    diff = all(torch.equal(a, b) for a, b in zip(m1.parameters(), m3.parameters(), strict=True))
    print(f"[P3.7] seed 42 twice: weights bitwise identical {same}; prediction hashes {h1} {h2}")
    print(f"[P3.7] seed 43      : weights identical to seed 42 {diff}; prediction hash {h3}")
    return {"same": same, "different_seed_same": diff}


# --------------------------------------------------------------------------- P3.8


def part8_reference_standard() -> dict:
    pirads, truth, biopsied, label = toy_pirads_cohort()
    neg = label == 0
    print(
        f"[P3.8] {len(label)} exams, {label.sum()} labelled csPCa; "
        f"{(neg & ~biopsied).sum()} of {neg.sum()} negatives never biopsied "
        f"({(neg & ~biopsied).sum() / neg.sum():.1%})"
    )
    print(
        f"[P3.8] csPCa hidden among the unbiopsied (known only in toy data): "
        f"{truth[~biopsied].sum()}"
    )
    a_all = M.auroc(label, pirads)
    a_bx = M.auroc(label[biopsied], pirads[biopsied])
    a_truth = M.auroc(truth, pirads)
    print(f"[P3.8] PI-RADS AUROC vs label, all exams      : {a_all:.3f}")
    print(f"[P3.8] PI-RADS AUROC vs label, biopsied only  : {a_bx:.3f}")
    print(f"[P3.8] PI-RADS AUROC vs TRUE status (toy only): {a_truth:.3f}")
    return {"all": a_all, "biopsied": a_bx, "truth": a_truth}


# --------------------------------------------------------------------------- main


def main() -> None:
    t0 = time.perf_counter()
    print("[data] all data below are synthetic; no patient data, no real model outputs")
    part1_folds()
    part2_validation_optimism()
    part3_threshold_transfer()
    part4_auroc_ci()
    part5_simple_baseline()
    part6_seed_vs_sampling()
    part7_reproducibility()
    part8_reference_standard()
    print(f"[done] {time.perf_counter() - t0:.1f} s")


if __name__ == "__main__":
    main()
