"""Exercise P3 "Validation, cross-validation and simple baselines" (starter).

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P3).
Background:   docs/onboarding/MODULE_15_VALIDATION_AND_HONEST_RESULTS.md

Run from the repository root (needs PyTorch, because prostate_vlm.training.cv
imports it):

    .venv/Scripts/python docs/onboarding/exercises/phase3_validation.py

Fill in the eight ``partN_...`` functions. The helpers above them are given;
do not change them, so your numbers can be compared with the expected output.

EVERYTHING HERE IS SYNTHETIC: made-up patients, scores, gland volumes, PI-RADS
reads and training runs, with fixed seeds. The only real numbers are a few
*aggregate* cohort sizes from the project (1,031 development patients with 292
csPCa; validation 148 / 42; test 444 / 126), used to give the toy data the
same shape as the real cohorts. No patient data, no images, no real model
outputs. Numbers produced here say nothing about any real model.
"""

from __future__ import annotations

import hashlib  # noqa: F401
import time

import numpy as np
from scipy.stats import norm

from prostate_vlm.evaluation import metrics as M  # noqa: F401
from prostate_vlm.evaluation.cohorts import Cohort
from prostate_vlm.evaluation.probes import LinearProbe  # noqa: F401
from prostate_vlm.training.cv import (  # noqa: F401
    folds_hash,
    make_folds,
    select_epoch,
    threshold_transfer,
)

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
    """P3.1 Patient-level folds.

    1. rng = np.random.default_rng(1); y = labels(DEV_N, DEV_POS, rng).
    2. Wrap y in toy_cohort(...) and call make_folds(cohort, k=5, seed=FOLD_SEED).
    3. Print, for each fold, how many patients and how many csPCa it has.
    4. Check that every patient is in exactly one fold.
    5. Use folds_hash to show that the same seed gives the same folds and
       FOLD_SEED + 1 gives different ones.
    """
    raise NotImplementedError("TODO: P3.1")


# --------------------------------------------------------------------------- P3.2


def part2_validation_optimism(n_repeats: int = 50, epochs: int = 40) -> dict:
    """P3.2 Why a high validation score may not generalize.

    Repeat n_repeats times (rng = np.random.default_rng(2)):
      * Protocol v1: make a validation set (VAL_N, VAL_POS) and a test set
        (TEST_N, TEST_POS) with training_curve(...). Pick the epoch with the
        best validation AUROC. Record that validation AUROC and the test AUROC
        at the same epoch.
      * Protocol v2: make a development pool (DEV_N, DEV_POS), split it with
        make_folds, compute AUROC per fold per epoch (array [5, epochs]) and
        call select_epoch(per_fold, window=3). Record smooth[epoch] and the
        test AUROC at that epoch.
    Print the mean of each and the "optimism" (selection score - test score),
    and how often the v1 gap exceeds 0.08. Remember: the true AUROC is 0.70
    at EVERY epoch.
    """
    raise NotImplementedError("TODO: P3.2")


# --------------------------------------------------------------------------- P3.3


def part3_threshold_transfer(n_repeats: int = 300) -> dict:
    """P3.3 Thresholds do not transfer exactly.

    v1 (rng = np.random.default_rng(3), d = separation_for_auc(0.70)):
    repeat n_repeats times: scores d*y + noise for a validation and a test
    set; threshold = M.threshold_for_sensitivity(yv, sv, 0.90); record the
    TEST sensitivity at that threshold (M.threshold_metrics). Print the 5th,
    50th and 95th percentiles, and 1 / VAL_POS.
    v2: one development pool, folds from make_folds, then
    threshold_transfer(y, s, fold, "sensitivity", 0.90). Print the per-fold
    sensitivities, the pooled transferred sensitivity and specificity, and
    the threshold SD across folds.
    """
    raise NotImplementedError("TODO: P3.3")


# --------------------------------------------------------------------------- P3.4


def part4_auroc_ci() -> dict:
    """P3.4 AUROC with a confidence interval, and comparing two models.

    rng = np.random.default_rng(4); y = labels(TEST_N, TEST_POS, rng);
    z = separation_for_auc(0.70, 0.36) * y + rng.normal(size=TEST_N);
    a = z + 0.6 * noise (model A); b = z + 0.6 * noise + 0.12 * y (model B).
    Use M.bootstrap(M.auroc, y, scores, n_boot=2000, seed=0) for both CIs,
    M.delong_test(y, b, a) for the paired comparison, and finally the CI
    width of model A on a random half of the patients.
    """
    raise NotImplementedError("TODO: P3.4")


# --------------------------------------------------------------------------- P3.5


def part5_simple_baseline() -> dict:
    """P3.5 Always compare against a simple baseline.

    rng = np.random.default_rng(5); development and test labels; then
    toy_gland_volumes(...) for each. Fix the direction of the volume
    baseline on DEVELOPMENT data, then report test AUROC (+ bootstrap CI) of
    volume alone and of the toy CNN, with a DeLong p-value. Split the test
    set into volume tertiles (cut points from development data) and report
    the CNN AUROC inside each tertile. Finally fit LinearProbe on [log volume]
    and on [log volume, CNN] (train = first 800 development patients,
    validation = the rest) and compare their test AUROCs.
    """
    raise NotImplementedError("TODO: P3.5")


# --------------------------------------------------------------------------- P3.6


def part6_seed_vs_sampling(n_seeds: int = 5) -> dict:
    """P3.6 Training-seed variability vs patient-sampling uncertainty.

    rng = np.random.default_rng(6); y = labels(TEST_N, TEST_POS, rng);
    z as in part 4. Each "training seed" s adds its own noise:
    z + 0.6 * np.random.default_rng(100 + s).normal(size=TEST_N).
    Print the AUROC of each seed, their mean, SD and range, and compare with
    the bootstrap 95% CI half-width of seed 0.
    """
    raise NotImplementedError("TODO: P3.6")


# --------------------------------------------------------------------------- P3.7


def part7_reproducibility() -> dict:
    """P3.7 Same seed, same result.

    Write train(seed): seed_everything(seed, deterministic=True)
    (from prostate_vlm.utils.seed), a tiny torch.nn.Linear(8, 1) trained
    with SGD for 100 steps on random data; return the model and a sha256
    hash of its predictions. Train with seed 42 twice and seed 43 once; check
    with torch.equal whether the weights are bitwise identical.
    """
    raise NotImplementedError("TODO: P3.7")


# --------------------------------------------------------------------------- P3.8


def part8_reference_standard() -> dict:
    """P3.8 The label is only as good as the reference standard.

    pirads, truth, biopsied, label = toy_pirads_cohort(). Count the
    negatives that were never biopsied and the csPCa hidden among the
    unbiopsied. Compute the PI-RADS AUROC against the label on all exams,
    on biopsied exams only, and against the TRUE status.
    """
    raise NotImplementedError("TODO: P3.8")


# --------------------------------------------------------------------------- main


def main() -> None:
    t0 = time.perf_counter()
    print("[data] all data below are synthetic; no patient data, no real model outputs")
    for i, part in enumerate(
        (
            part1_folds,
            part2_validation_optimism,
            part3_threshold_transfer,
            part4_auroc_ci,
            part5_simple_baseline,
            part6_seed_vs_sampling,
            part7_reproducibility,
            part8_reference_standard,
        ),
        start=1,
    ):
        try:
            part()
        except NotImplementedError:
            print(f"[P3.{i}] TODO: not implemented yet")
    print(f"[done] {time.perf_counter() - t0:.1f} s")


if __name__ == "__main__":
    main()
