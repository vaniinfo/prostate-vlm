"""INSTRUCTOR-ONLY reference solutions for advanced exercises A1-A6.

A toy CLIP-style pipeline on SYNTHETIC image/text pairs:

* image  = one 2-channel (T2W, ADC) axial slice per synthetic patient
           (the slice with the largest lesion, or a random gland slice if no lesion)
* text   = that patient's templated, annotation-derived report-like sentence
           (the CSV column is called ``report`` but this is NOT a radiology report)

By default 300 synthetic patients are generated in memory (more pairs than the 60
on disk make contrastive training meaningful). Pass ``--data`` to use a saved
dataset instead.

    python docs/onboarding/solutions/advanced_solutions.py
    python docs/onboarding/solutions/advanced_solutions.py --skip-ablation   # faster

CPU runtime: about 1-2 minutes including the ablation (6 short training runs).
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402, N812
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402
from torch import nn  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
from synthetic_prostate import load_case, make_dataset  # noqa: E402

from prostate_vlm.experiments import ExperimentRun  # noqa: E402
from prostate_vlm.utils.seed import seed_everything  # noqa: E402

TOKEN_RE = re.compile(r"[a-z]+|\d+")


# ------------------------------------------------------------------ data pairs
@dataclass
class PairSet:
    images: np.ndarray  # (N, C, H, W) float32
    texts: list[str]
    meta: pd.DataFrame  # one row per pair, same order


def build_pairs(
    data_dir: Path | None, n_patients: int, data_seed: int, channels: tuple[str, ...]
) -> PairSet:
    """One (slice, text) pair per patient."""
    rng = np.random.default_rng(data_seed)
    if data_dir is not None:
        meta = pd.read_csv(data_dir / "metadata.csv")
        texts_by_id = pd.read_csv(data_dir / "reports.csv").set_index("patient_id")["report"]
        cases = [(pid, load_case(data_dir / "volumes" / f"{pid}.npz")) for pid in meta.patient_id]
        texts = [texts_by_id[pid] for pid, _ in cases]
    else:
        synth = make_dataset(n_patients, seed=data_seed)
        meta = pd.DataFrame([c.meta for c in synth])
        cases = [
            (
                c.patient_id,
                {
                    "t2w": c.t2w,
                    "adc": c.adc,
                    "lesion_mask": c.lesion_mask,
                    "gland_mask": c.gland_mask,
                },
            )
            for c in synth
        ]
        texts = [c.report for c in synth]

    images = []
    for _, case in cases:
        lesion_area = case["lesion_mask"].sum(axis=(1, 2))
        if lesion_area.max() > 0:
            k = int(np.argmax(lesion_area))
        else:  # random slice that contains gland, so 'no lesion' is not just 'no gland'
            k = int(rng.choice(np.flatnonzero(case["gland_mask"].any(axis=(1, 2)))))
        chans = []
        for name in channels:
            vol = case[name]
            vol = (vol - vol.mean()) / (vol.std() + 1e-6) if name == "t2w" else vol / 1000.0
            chans.append(vol[k])
        images.append(np.stack(chans))
    return PairSet(np.stack(images).astype(np.float32), texts, meta.reset_index(drop=True))


def patient_split(meta: pd.DataFrame, seed: int = 0) -> dict[str, np.ndarray]:
    """Row indices for a stratified 60/20/20 patient-level split (one pair per patient)."""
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
    """Word-level vocabulary built from TRAINING texts only; index 0 = unknown."""

    def __init__(self, texts: list[str]) -> None:
        words = sorted({w for t in texts for w in TOKEN_RE.findall(t.lower())})
        self.index = {w: i + 1 for i, w in enumerate(words)}

    def __len__(self) -> int:
        return len(self.index) + 1

    def encode(self, texts: list[str]) -> tuple[torch.Tensor, torch.Tensor]:
        """Flat token tensor + offsets, the input format of nn.EmbeddingBag."""
        ids, offsets = [], []
        for t in texts:
            offsets.append(len(ids))
            ids += [self.index.get(w, 0) for w in TOKEN_RE.findall(t.lower())]
        return torch.tensor(ids, dtype=torch.long), torch.tensor(offsets, dtype=torch.long)


# -------------------------------------------------------------------------- A1
class ImageEncoder(nn.Module):
    def __init__(self, in_channels: int, width: int = 32) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(in_channels, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(8, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, width, 3, padding=1), nn.ReLU(),
            nn.AdaptiveMaxPool2d(1), nn.Flatten(),
        )  # fmt: skip
        self.out_dim = width

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.net(x)


class TextEncoder(nn.Module):
    """Bag-of-words: average word embeddings, then a small MLP. Ignores word order."""

    def __init__(self, vocab_size: int, width: int = 64) -> None:
        super().__init__()
        self.bag = nn.EmbeddingBag(vocab_size, width, mode="mean")
        self.mlp = nn.Sequential(nn.Linear(width, width), nn.ReLU())
        self.out_dim = width

    def forward(self, ids: torch.Tensor, offsets: torch.Tensor) -> torch.Tensor:
        return self.mlp(self.bag(ids, offsets))


class DualEncoder(nn.Module):
    """CLIP-style: two encoders, two linear projections into one shared, L2-normalised space."""

    def __init__(
        self,
        in_channels: int,
        vocab_size: int,
        embed_dim: int = 32,
        init_temperature: float = 0.07,
        learn_temperature: bool = True,
    ) -> None:
        super().__init__()
        self.image_encoder = ImageEncoder(in_channels)
        self.text_encoder = TextEncoder(vocab_size)
        self.image_proj = nn.Linear(self.image_encoder.out_dim, embed_dim)
        self.text_proj = nn.Linear(self.text_encoder.out_dim, embed_dim)
        # Learn log(1/temperature), as in CLIP, so the scale stays positive.
        log_scale = torch.tensor(math.log(1.0 / init_temperature))
        if learn_temperature:
            self.log_scale = nn.Parameter(log_scale)
        else:
            self.register_buffer("log_scale", log_scale)

    def encode_image(self, x: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.image_proj(self.image_encoder(x)), dim=-1)

    def encode_text(self, ids: torch.Tensor, offsets: torch.Tensor) -> torch.Tensor:
        return F.normalize(self.text_proj(self.text_encoder(ids, offsets)), dim=-1)

    @property
    def temperature(self) -> float:
        return float(torch.exp(-self.log_scale.detach()))


# -------------------------------------------------------------------------- A2
def clip_loss(
    image_emb: torch.Tensor, text_emb: torch.Tensor, temperature: float | torch.Tensor
) -> torch.Tensor:
    """Symmetric InfoNCE. Row i of both inputs is a matching pair; all other rows are negatives.

    logits[i, j] = sim(image_i, text_j) / temperature
    loss = (CE over rows [image->text] + CE over columns [text->image]) / 2
    """
    logits = image_emb @ text_emb.T / temperature
    targets = torch.arange(len(logits))
    return (F.cross_entropy(logits, targets) + F.cross_entropy(logits.T, targets)) / 2


def a2_check_loss() -> float:
    """Compare clip_loss with a hand computation on a 3x3 similarity matrix."""
    sim = np.array([[0.9, 0.1, 0.2],
                    [0.3, 0.8, 0.1],
                    [0.0, 0.2, 0.7]])  # fmt: skip
    t = 0.5
    logits = sim / t
    row_loss = [-math.log(math.exp(logits[i, i]) / np.exp(logits[i]).sum()) for i in range(3)]
    col_loss = [-math.log(math.exp(logits[i, i]) / np.exp(logits[:, i]).sum()) for i in range(3)]
    by_hand = (np.mean(row_loss) + np.mean(col_loss)) / 2
    # Choose image_emb = identity so that image_emb @ text_emb.T == sim.
    ours = clip_loss(torch.eye(3, dtype=torch.float64), torch.tensor(sim).T, t).item()
    print(f"[A2] per-row (image->text) losses: {np.round(row_loss, 4).tolist()}")
    print(f"[A2] per-col (text->image) losses: {np.round(col_loss, 4).tolist()}")
    print(f"[A2] by hand = {by_hand:.4f}, clip_loss = {ours:.4f}")
    assert abs(by_hand - ours) < 1e-9
    shuffled = clip_loss(torch.eye(3, dtype=torch.float64), torch.tensor(sim)[[1, 2, 0]].T, t)
    print(f"[A2] same matrix with mismatched pairs -> loss {shuffled.item():.4f} (higher)")
    return ours


# -------------------------------------------------------------------------- A3
def a3_train(
    pairs: PairSet,
    split: dict[str, np.ndarray],
    seed: int = 0,
    epochs: int = 40,
    batch_size: int = 32,
    learn_temperature: bool = True,
    out_dir: Path | None = None,
    verbose: bool = True,
) -> tuple[DualEncoder, Vocab, list[float]]:
    seed_everything(seed)
    train_texts = [pairs.texts[i] for i in split["train"]]
    vocab = Vocab(train_texts)
    model = DualEncoder(pairs.images.shape[1], len(vocab), learn_temperature=learn_temperature)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    images = torch.from_numpy(pairs.images[split["train"]])
    gen = torch.Generator().manual_seed(seed)
    history = []
    for epoch in range(epochs):
        model.train()
        perm = torch.randperm(len(images), generator=gen)
        total, n = 0.0, 0
        for i in range(0, len(perm), batch_size):
            idx = perm[i : i + batch_size]
            if len(idx) < 2:  # a contrastive batch needs at least one negative
                continue
            ids, offsets = vocab.encode([train_texts[j] for j in idx])
            img = model.encode_image(images[idx])
            txt = model.encode_text(ids, offsets)
            loss = clip_loss(img, txt, torch.exp(-model.log_scale))
            opt.zero_grad()
            loss.backward()
            opt.step()
            with torch.no_grad():
                model.log_scale.clamp_(0, math.log(100))  # temperature in [0.01, 1]
            total += loss.item() * len(idx)
            n += len(idx)
        history.append(total / n)
        if verbose and (epoch == 0 or (epoch + 1) % 10 == 0):
            print(
                f"[A3] epoch {epoch + 1:2d} loss {history[-1]:.3f} "
                f"temperature {model.temperature:.3f}"
            )
    if out_dir is not None:
        fig, ax = plt.subplots(figsize=(5, 3.5))
        ax.plot(range(1, epochs + 1), history)
        ax.axhline(math.log(batch_size), ls="--", c="gray", label="log(batch) = chance")
        ax.set_xlabel("epoch")
        ax.set_ylabel("symmetric InfoNCE loss")
        ax.set_title("A3: training loss (SYNTHETIC pairs)")
        ax.legend()
        out_dir.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_dir / "a3_loss.png", dpi=100, bbox_inches="tight")
        plt.close(fig)
    return model, vocab, history


# -------------------------------------------------------------------------- A4
@torch.no_grad()
def similarity_matrix(
    model: DualEncoder, vocab: Vocab, pairs: PairSet, idx: np.ndarray
) -> np.ndarray:
    model.eval()
    img = model.encode_image(torch.from_numpy(pairs.images[idx]))
    txt = model.encode_text(*vocab.encode([pairs.texts[i] for i in idx]))
    return (img @ txt.T).numpy()  # rows = images, columns = texts


def recall_at_k(sim: np.ndarray, k: int) -> float:
    """Fraction of rows whose matching column (the diagonal) is among the top-k columns."""
    topk = np.argsort(-sim, axis=1)[:, :k]
    return float(np.mean([i in topk[i] for i in range(len(sim))]))


def a4_retrieval(
    model: DualEncoder, vocab: Vocab, pairs: PairSet, idx: np.ndarray, verbose: bool = True
) -> dict[str, float]:
    sim = similarity_matrix(model, vocab, pairs, idx)
    n = len(sim)
    res: dict[str, float] = {"n_pairs": n}
    for k in (1, 5, 10):
        res[f"i2t_R@{k}"] = recall_at_k(sim, k)
        res[f"t2i_R@{k}"] = recall_at_k(sim.T, k)
    # Label-aware: does the top-1 retrieved text describe the same finding?
    meta = pairs.meta.iloc[idx].reset_index(drop=True)
    top1 = sim.argmax(axis=1)
    for col in ("lesion_present", "pirads", "lesion_zone"):
        res[f"i2t_top1_same_{col}"] = float((meta[col].to_numpy()[top1] == meta[col]).mean())
    if verbose:
        print(f"[A4] test pairs = {n}; chance R@1/5/10 = {1 / n:.3f}/{5 / n:.3f}/{10 / n:.3f}")
        print("[A4] " + ", ".join(f"{k}={v:.3f}" for k, v in res.items() if k != "n_pairs"))
    return res


# -------------------------------------------------------------------------- A5
@torch.no_grad()
def image_features(model: DualEncoder, images: np.ndarray) -> np.ndarray:
    model.eval()
    return model.image_encoder(torch.from_numpy(images)).numpy()


def linear_probe_auroc(model: DualEncoder, pairs: PairSet, split: dict[str, np.ndarray]) -> float:
    """Freeze the image encoder, fit logistic regression on train features, AUROC on test."""
    y = pairs.meta["lesion_present"].to_numpy()
    xtr = image_features(model, pairs.images[split["train"]])
    xte = image_features(model, pairs.images[split["test"]])
    scaler = StandardScaler().fit(xtr)
    clf = LogisticRegression(max_iter=2000).fit(scaler.transform(xtr), y[split["train"]])
    return float(roc_auc_score(y[split["test"]], clf.predict_proba(scaler.transform(xte))[:, 1]))


def a5_probe(
    trained: DualEncoder, pairs: PairSet, split: dict[str, np.ndarray], seed: int = 0
) -> dict[str, float]:
    seed_everything(seed)
    random_init = DualEncoder(pairs.images.shape[1], 2)  # same architecture, untrained
    res = {
        "random_init_probe_auroc": linear_probe_auroc(random_init, pairs, split),
        "contrastive_probe_auroc": linear_probe_auroc(trained, pairs, split),
    }
    print(
        f"[A5] linear-probe AUROC (lesion_present): random init "
        f"{res['random_init_probe_auroc']:.3f} vs contrastively trained "
        f"{res['contrastive_probe_auroc']:.3f}"
    )
    return res


# -------------------------------------------------------------------------- A6
def a6_ablation(args: argparse.Namespace, seeds: tuple[int, ...] = (0, 1, 2)) -> pd.DataFrame:
    rows = []
    for channels in (("t2w",), ("t2w", "adc")):
        pairs = build_pairs(args.data, args.n_patients, args.data_seed, channels)
        split = patient_split(pairs.meta, seed=0)  # SAME split for every condition
        for seed in seeds:
            config = {
                "exercise": "A6",
                "channels": list(channels),
                "seed": seed,
                "epochs": args.epochs,
                "n_patients": len(pairs.texts),
                "data_seed": args.data_seed,
            }
            model, vocab, hist = a3_train(
                pairs, split, seed=seed, epochs=args.epochs, verbose=False
            )
            ret = a4_retrieval(model, vocab, pairs, split["test"], verbose=False)
            row = {
                "channels": "+".join(channels),
                "seed": seed,
                "final_loss": hist[-1],
                "i2t_R@5": ret["i2t_R@5"],
                "i2t_top1_same_lesion": ret["i2t_top1_same_lesion_present"],
                "probe_auroc": linear_probe_auroc(model, pairs, split),
            }
            rows.append(row)
            run = ExperimentRun.create(config, f"a6-{row['channels']}-s{seed}", args.out / "runs")
            run.save_results(
                {"unit": "patient (one slice-text pair each)", "n": ret["n_pairs"], **row}
            )
    df = pd.DataFrame(rows)
    summary = df.groupby("channels")[["i2t_R@5", "i2t_top1_same_lesion", "probe_auroc"]]
    table = summary.agg(["mean", "std"]).round(3)
    print("[A6] per-run results:\n" + df.round(3).to_string(index=False))
    print("[A6] mean and std over seeds:\n" + table.to_string())
    return df


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--data",
        type=Path,
        default=None,
        help="saved synthetic dataset; default: generate in memory",
    )
    parser.add_argument("--n-patients", type=int, default=300)
    parser.add_argument("--data-seed", type=int, default=1)
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--out", type=Path, default=Path("outputs/onboarding"))
    parser.add_argument("--skip-ablation", action="store_true")
    args = parser.parse_args()

    pairs = build_pairs(args.data, args.n_patients, args.data_seed, ("t2w", "adc"))
    split = patient_split(pairs.meta, seed=0)
    print(
        f"[A1] {len(pairs.texts)} pairs, image shape {pairs.images.shape[1:]}, "
        f"split sizes { {k: len(v) for k, v in split.items()} }"
    )
    print(f"[A1] example text: {pairs.texts[split['train'][0]]}")
    a2_check_loss()
    model, vocab, _ = a3_train(pairs, split, seed=0, epochs=args.epochs, out_dir=args.out)
    n_params = sum(p.numel() for p in model.parameters())
    print(
        f"[A1] dual encoder: vocab {len(vocab)}, parameters {n_params:,}, "
        f"embedding dim {model.image_proj.out_features}"
    )
    a4_retrieval(model, vocab, pairs, split["test"])
    a5_probe(model, pairs, split)
    if not args.skip_ablation:
        a6_ablation(args)


if __name__ == "__main__":
    main()
