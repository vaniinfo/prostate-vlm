"""Starter code for advanced exercises A1-A6: a toy CLIP-style model on synthetic pairs.

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md
Run:          python docs/onboarding/exercises/advanced.py

Each pair = one 2-channel (T2W, ADC) slice + that synthetic patient's templated,
annotation-derived report-like sentence. These sentences are generated from labels;
they are NOT radiology reports. By default 300 synthetic patients are generated in
memory; ``--data`` loads a saved dataset instead.

The data pipeline (``build_pairs``, ``patient_split``, ``Vocab``) is provided so you can
focus on the model, the loss, training and evaluation.
"""

from __future__ import annotations

import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402, N812, F401  (you will need F)
from synthetic_prostate import load_case, make_dataset  # noqa: E402
from torch import nn  # noqa: E402

TOKEN_RE = re.compile(r"[a-z]+|\d+")


# ------------------------------------------------------------- provided: data
@dataclass
class PairSet:
    images: np.ndarray  # (N, C, H, W) float32
    texts: list[str]
    meta: pd.DataFrame  # one row per pair, same order


def build_pairs(
    data_dir: Path | None, n_patients: int, data_seed: int, channels: tuple[str, ...]
) -> PairSet:
    """One (slice, text) pair per patient: largest-lesion slice, else a random gland slice."""
    rng = np.random.default_rng(data_seed)
    if data_dir is not None:
        meta = pd.read_csv(data_dir / "metadata.csv")
        by_id = pd.read_csv(data_dir / "reports.csv").set_index("patient_id")["report"]
        cases = [load_case(data_dir / "volumes" / f"{pid}.npz") for pid in meta.patient_id]
        texts = [by_id[pid] for pid in meta.patient_id]
    else:
        synth = make_dataset(n_patients, seed=data_seed)
        meta = pd.DataFrame([c.meta for c in synth])
        cases = [
            {"t2w": c.t2w, "adc": c.adc, "lesion_mask": c.lesion_mask, "gland_mask": c.gland_mask}
            for c in synth
        ]
        texts = [c.report for c in synth]
    images = []
    for case in cases:
        area = case["lesion_mask"].sum(axis=(1, 2))
        if area.max() > 0:
            k = int(np.argmax(area))
        else:
            k = int(rng.choice(np.flatnonzero(case["gland_mask"].any(axis=(1, 2)))))
        chans = []
        for name in channels:
            vol = case[name]
            vol = (vol - vol.mean()) / (vol.std() + 1e-6) if name == "t2w" else vol / 1000.0
            chans.append(vol[k])
        images.append(np.stack(chans))
    return PairSet(np.stack(images).astype(np.float32), texts, meta.reset_index(drop=True))


def patient_split(meta: pd.DataFrame, seed: int = 0) -> dict[str, np.ndarray]:
    """Row indices of a stratified 60/20/20 patient-level split (one pair per patient)."""
    rng = np.random.default_rng(seed)
    out: dict[str, list[int]] = {"train": [], "val": [], "test": []}
    for _, group in meta.groupby("lesion_present"):
        idx = group.index.to_numpy().copy()
        rng.shuffle(idx)
        a, b = round(0.6 * len(idx)), round(0.8 * len(idx))
        out["train"] += idx[:a].tolist()
        out["val"] += idx[a:b].tolist()
        out["test"] += idx[b:].tolist()
    return {k: np.array(sorted(v)) for k, v in out.items()}


class Vocab:
    """Word vocabulary built from TRAINING texts only; id 0 = unknown word."""

    def __init__(self, texts: list[str]) -> None:
        words = sorted({w for t in texts for w in TOKEN_RE.findall(t.lower())})
        self.index = {w: i + 1 for i, w in enumerate(words)}

    def __len__(self) -> int:
        return len(self.index) + 1

    def encode(self, texts: list[str]) -> tuple[torch.Tensor, torch.Tensor]:
        """Flat token ids + offsets: the input format of ``nn.EmbeddingBag``."""
        ids, offsets = [], []
        for t in texts:
            offsets.append(len(ids))
            ids += [self.index.get(w, 0) for w in TOKEN_RE.findall(t.lower())]
        return torch.tensor(ids, dtype=torch.long), torch.tensor(offsets, dtype=torch.long)


# ------------------------------------------------------------------------ A1
class DualEncoder(nn.Module):
    """A1: CLIP-style dual encoder.

    Build: an image encoder (small CNN, (N, C, 64, 64) -> (N, d_img)); a text encoder
    (``nn.EmbeddingBag(vocab_size, 64, mode="mean")`` + small MLP -> (N, d_txt)); two
    linear projections into a shared ``embed_dim`` space; and a learnable
    ``self.log_scale = nn.Parameter(torch.tensor(math.log(1 / 0.07)))`` (CLIP's
    temperature trick). ``encode_image`` / ``encode_text`` must return L2-normalised
    vectors (``F.normalize(..., dim=-1)``).
    """

    def __init__(self, in_channels: int, vocab_size: int, embed_dim: int = 32) -> None:
        super().__init__()
        self.log_scale = nn.Parameter(torch.tensor(math.log(1 / 0.07)))
        # TODO: define image encoder, text encoder and the two projections

    def encode_image(self, x: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError("A1 encode_image")

    def encode_text(self, ids: torch.Tensor, offsets: torch.Tensor) -> torch.Tensor:
        raise NotImplementedError("A1 encode_text")


# ------------------------------------------------------------------------ A2
def clip_loss(
    image_emb: torch.Tensor, text_emb: torch.Tensor, temperature: float | torch.Tensor
) -> torch.Tensor:
    """A2: symmetric InfoNCE. Row i of both inputs is a matching pair.

    logits = image_emb @ text_emb.T / temperature; targets = 0..N-1;
    loss = (cross_entropy(logits, targets) + cross_entropy(logits.T, targets)) / 2
    """
    raise NotImplementedError("A2")


def a2_check_loss() -> None:
    """A2: verify ``clip_loss`` against a hand computation.

    Use sim = [[0.9, 0.1, 0.2], [0.3, 0.8, 0.1], [0.0, 0.2, 0.7]] and temperature 0.5.
    Compute the loss by hand with ``math.exp``/``math.log`` (row-wise and column-wise
    softmax), then call ``clip_loss(torch.eye(3), torch.tensor(sim).T, 0.5)`` (why does
    this choice of inputs reproduce ``sim``?). The two numbers must agree.
    """
    raise NotImplementedError("A2 check")


# ------------------------------------------------------------------------ A3
def a3_train(
    pairs: PairSet, split: dict[str, np.ndarray], seed: int = 0, epochs: int = 40
) -> tuple[DualEncoder, Vocab, list[float]]:
    """A3: train the dual encoder on TRAIN pairs with Adam(lr=1e-3), batch size 32.

    Seed with ``prostate_vlm.utils.seed.seed_everything(seed)``. Build ``Vocab`` from
    training texts only. Per batch: encode images and texts, loss = clip_loss(img, txt,
    exp(-log_scale)). Record the mean loss per epoch; save a loss-curve plot with a
    dashed line at log(batch_size) (the loss of random guessing). Return
    (model, vocab, loss_history).
    """
    raise NotImplementedError("A3")


# ------------------------------------------------------------------------ A4
def recall_at_k(sim: np.ndarray, k: int) -> float:
    """A4: fraction of rows i whose correct column i is among the k highest columns."""
    raise NotImplementedError("A4 recall@k")


def a4_retrieval(
    model: DualEncoder, vocab: Vocab, pairs: PairSet, idx: np.ndarray
) -> dict[str, float]:
    """A4: on TEST pairs build sim[i, j] = image_i . text_j and report Recall@1/5/10 for
    image->text (rows) and text->image (columns), the chance levels k/N, and a
    label-aware score: how often the top-1 retrieved text has the same
    lesion_present / pirads / lesion_zone as the query image's patient."""
    raise NotImplementedError("A4")


# ------------------------------------------------------------------------ A5
def a5_probe(trained: DualEncoder, pairs: PairSet, split: dict[str, np.ndarray]) -> None:
    """A5: linear probe. Freeze image encoders (an untrained one with the same architecture
    and your trained one), extract features for train/test images, fit
    LogisticRegression on train features to predict lesion_present, report test AUROC
    for both."""
    raise NotImplementedError("A5")


# ------------------------------------------------------------------------ A6
def a6_ablation(args: argparse.Namespace) -> pd.DataFrame:
    """A6: compare channels ("t2w",) vs ("t2w", "adc") with seeds 0, 1, 2 on the SAME
    patient split. Report mean and std of i2t Recall@5, label-aware top-1 and probe AUROC.
    Optional: record each run with ``prostate_vlm.experiments.ExperimentRun``."""
    raise NotImplementedError("A6")


def main() -> None:
    parser = argparse.ArgumentParser(description="Advanced exercises A1-A6")
    parser.add_argument("--data", type=Path, default=None)
    parser.add_argument("--n-patients", type=int, default=300)
    parser.add_argument("--data-seed", type=int, default=1)
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--out", type=Path, default=Path("outputs/onboarding"))
    args = parser.parse_args()

    pairs = build_pairs(args.data, args.n_patients, args.data_seed, ("t2w", "adc"))
    split = patient_split(pairs.meta)
    print(f"{len(pairs.texts)} pairs; image shape {pairs.images.shape[1:]}")
    print(f"example text: {pairs.texts[0]}")

    try:
        a2_check_loss()
        print("[A2] done")
    except NotImplementedError:
        print("[A2] TODO - not implemented yet")
    try:
        model, vocab, _ = a3_train(pairs, split, epochs=args.epochs)
        print("[A1/A3] done")
    except NotImplementedError:
        print("[A1/A3] TODO - A4-A6 need a trained model")
        return
    for name, step in (
        ("A4", lambda: a4_retrieval(model, vocab, pairs, split["test"])),
        ("A5", lambda: a5_probe(model, pairs, split)),
        ("A6", lambda: a6_ablation(args)),
    ):
        try:
            step()
            print(f"[{name}] done")
        except NotImplementedError:
            print(f"[{name}] TODO - not implemented yet")


if __name__ == "__main__":
    main()
