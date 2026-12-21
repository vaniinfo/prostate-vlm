"""Starter code for intermediate exercises I1-I7.

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md
Run:          python docs/onboarding/exercises/intermediate.py

Suggested order (dependencies): I7 -> I1 -> I6, and I7 -> I2 -> I3; I4 and I5 are
independent. ``main`` runs them in that order and skips steps whose inputs are missing.
Everything here uses SYNTHETIC toy data.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from synthetic_prostate import load_case  # noqa: E402
from torch import nn  # noqa: E402


# ----------------------------------------------------------------------------- I7
def i7_patient_split(meta: pd.DataFrame, seed: int = 0) -> dict[str, list[str]]:
    """I7a: split PATIENT IDs 60/20/20 into train/val/test, stratified by lesion_present.

    Return {"train": [...ids], "val": [...], "test": [...]}. Assert that no patient
    appears in two splits. Print the number of patients and lesion patients per split.
    Hint: shuffle the IDs of each class separately with ``np.random.default_rng(seed)``.
    """
    raise NotImplementedError("I7 split")


def i7_leakage_demo(meta: pd.DataFrame, n_slices: int = 16, seed: int = 0) -> int:
    """I7b: show what goes wrong with a random SLICE-level 80/20 split.

    Build one row per (patient_id, slice_index), shuffle the rows, cut 80/20, and
    count how many test patients also have slices in train. Return that count.
    """
    raise NotImplementedError("I7 leakage demo")


# ----------------------------------------------------------------------------- I1
FEATURES = ["age", "psa_ng_ml", "prostate_volume_ml", "psa_density"]


def i1_logistic_regression(meta: pd.DataFrame, split: dict[str, list[str]]) -> np.ndarray:
    """I1: predict ``cspca`` from FEATURES with scikit-learn LogisticRegression.

    Fit a StandardScaler and the model on TRAIN patients only; predict probabilities
    for TEST patients; print the test AUROC and the coefficients.
    Return an array of shape (n_test, 2): column 0 = true label, column 1 = probability.
    """
    raise NotImplementedError("I1")


# ----------------------------------------------------------------------------- I2
def load_slices(
    data_dir: Path, patient_ids: list[str], channels: tuple[str, ...] = ("t2w", "adc")
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Provided helper: every slice of the given patients as (N, C, H, W) float32.

    Returns (images, labels, patient_ids_per_slice); label = 1 if the slice has lesion.
    T2W is z-scored per volume (no physical unit); ADC is divided by 1000 (quantitative).
    """
    xs, ys, pids = [], [], []
    for pid in patient_ids:
        case = load_case(data_dir / "volumes" / f"{pid}.npz")
        chans = []
        for name in channels:
            vol = case[name]
            vol = (vol - vol.mean()) / (vol.std() + 1e-6) if name == "t2w" else vol / 1000.0
            chans.append(vol)
        xs.append(np.stack(chans, axis=1))
        ys.append(case["lesion_mask"].any(axis=(1, 2)).astype(np.float32))
        pids += [pid] * case["t2w"].shape[0]
    return np.concatenate(xs).astype(np.float32), np.concatenate(ys), np.array(pids)


class SmallCNN(nn.Module):
    """I2: a small CNN. Fill in ``self.features`` and ``self.head``.

    Suggested: 3 x [Conv2d(3x3, padding=1) -> ReLU], MaxPool2d(2) after the first two,
    then a global pooling layer and Flatten -> ``embed_dim`` features, then
    Linear(embed_dim, 1). Think about whether global AVERAGE or global MAX pooling suits
    "is there a small dark spot anywhere in this slice?".
    """

    def __init__(self, in_channels: int = 2, embed_dim: int = 32) -> None:
        super().__init__()
        self.features: nn.Module = nn.Identity()  # TODO replace
        self.head: nn.Module = nn.Identity()  # TODO replace

    def embed(self, x: torch.Tensor) -> torch.Tensor:
        """(N, C, H, W) -> (N, embed_dim). Used again in I3."""
        return self.features(x)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """(N, C, H, W) -> (N,) logits."""
        return self.head(self.embed(x)).squeeze(1)


def i2_train_cnn(
    data_dir: Path, split: dict[str, list[str]], epochs: int = 20, seed: int = 0
) -> SmallCNN:
    """I2: train SmallCNN to classify slices as lesion / no lesion.

    Steps: call ``prostate_vlm.utils.seed.seed_everything(seed)``; load train/val/test
    slices with ``load_slices``; use ``nn.BCEWithLogitsLoss(pos_weight=...)`` to counter
    class imbalance, Adam(lr=1e-3), mini-batches of 32. Print train loss and validation
    AUROC every few epochs, then the TEST AUROC and F1 at threshold 0.5. Return the model.
    """
    raise NotImplementedError("I2")


# ----------------------------------------------------------------------------- I3
def i3_embeddings(model: SmallCNN, data_dir: Path, split: dict[str, list[str]]) -> np.ndarray:
    """I3: compute ``model.embed`` for all TEST slices (inside ``torch.no_grad()``).

    Print the embedding shape and the mean cosine similarity lesion-lesion,
    normal-normal and lesion-normal. Optional: a 2-D PCA scatter plot.
    """
    raise NotImplementedError("I3")


# ----------------------------------------------------------------------------- I4
def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """I4: cos(a, b) = (a . b) / (||a|| * ||b||). Use only NumPy."""
    raise NotImplementedError("I4")


def i4_cosine_demo() -> None:
    """I4: print cos(a, 2a), cos(a, perpendicular), cos(a, -a) for a = [1, 2, 0], and
    check each against ``torch.nn.functional.cosine_similarity``."""
    raise NotImplementedError("I4 demo")


# ----------------------------------------------------------------------------- I5
def i5_text_embeddings(data_dir: Path) -> np.ndarray:
    """I5: TF-IDF vectors (sklearn TfidfVectorizer) of the templated texts in reports.csv.

    Print the vocabulary size, the mean cosine similarity lesion-lesion / normal-normal /
    lesion-normal (exclude each text's similarity with itself), and the most similar pair.
    Tip: the default ``token_pattern`` drops 1-character tokens such as the "4" in
    "PI-RADS 4"; try ``token_pattern=r"(?u)\\b\\w+\\b"``. Return the similarity matrix.
    """
    raise NotImplementedError("I5")


# ----------------------------------------------------------------------------- I6
def auroc_by_hand(y: np.ndarray, score: np.ndarray) -> float:
    """I6: probability that a random positive scores higher than a random negative
    (count ties as 0.5). Do not use scikit-learn here."""
    raise NotImplementedError("I6 AUROC")


def f1_by_hand(y: np.ndarray, pred: np.ndarray) -> tuple[float, float, float]:
    """I6: return (precision, recall, F1) from counts of TP, FP and FN."""
    raise NotImplementedError("I6 F1")


def i6_metrics(y_and_prob: np.ndarray) -> None:
    """I6: check your functions on y=[1,1,0,0,0], score=[.9,.4,.6,.2,.1] (AUROC = 0.833),
    then on I1's predictions; compare with sklearn and with an 'always negative' model."""
    raise NotImplementedError("I6")


def main() -> None:
    parser = argparse.ArgumentParser(description="Intermediate exercises I1-I7")
    parser.add_argument("--data", type=Path, default=Path("data/synthetic_onboarding"))
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    meta = pd.read_csv(args.data / "metadata.csv")

    results: dict[str, object] = {}

    def run(name: str, fn, *needs: str) -> None:  # noqa: ANN001
        if any(n not in results for n in needs):
            print(f"[{name}] skipped - needs {', '.join(needs)} first")
            return
        try:
            results[name] = fn()
            print(f"[{name}] done")
        except NotImplementedError:
            print(f"[{name}] TODO - not implemented yet")

    run("I7", lambda: i7_patient_split(meta, args.seed))
    run("I7-leak", lambda: i7_leakage_demo(meta, seed=args.seed))
    run("I1", lambda: i1_logistic_regression(meta, results["I7"]), "I7")
    run("I2", lambda: i2_train_cnn(args.data, results["I7"], seed=args.seed), "I7")
    run("I3", lambda: i3_embeddings(results["I2"], args.data, results["I7"]), "I2")
    run("I4", i4_cosine_demo)
    run("I5", lambda: i5_text_embeddings(args.data))
    run("I6", lambda: i6_metrics(results["I1"]), "I1")


if __name__ == "__main__":
    main()
