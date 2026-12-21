"""INSTRUCTOR-ONLY reference solutions for intermediate exercises I1-I7.

Order of execution follows dependencies, not numbering: I7 (patient-level split) is
needed by I1/I2, I2 trains the CNN that I3 uses, and I6 evaluates I1's predictions.

    python docs/onboarding/solutions/intermediate_solutions.py --data data/synthetic_onboarding

CPU runtime: well under a minute on a laptop.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from sklearn.feature_extraction.text import TfidfVectorizer  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import f1_score, roc_auc_score  # noqa: E402
from sklearn.preprocessing import StandardScaler  # noqa: E402
from torch import nn  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
from synthetic_prostate import load_case  # noqa: E402

from prostate_vlm.utils.seed import seed_everything  # noqa: E402


# --------------------------------------------------------------------------- I7
def i7_patient_split(
    meta: pd.DataFrame, seed: int = 0, fractions: tuple[float, float, float] = (0.6, 0.2, 0.2)
) -> dict[str, list[str]]:
    """Split *patients* (not slices) into train/val/test, stratified by lesion_present."""
    rng = np.random.default_rng(seed)
    split: dict[str, list[str]] = {"train": [], "val": [], "test": []}
    for _, group in meta.groupby("lesion_present"):
        ids = group["patient_id"].to_numpy().copy()
        rng.shuffle(ids)
        n_train = round(fractions[0] * len(ids))
        n_val = round(fractions[1] * len(ids))
        split["train"] += ids[:n_train].tolist()
        split["val"] += ids[n_train : n_train + n_val].tolist()
        split["test"] += ids[n_train + n_val :].tolist()
    for a, b in (("train", "val"), ("train", "test"), ("val", "test")):
        assert not set(split[a]) & set(split[b]), f"patient overlap between {a} and {b}"
    pos = set(meta.loc[meta["lesion_present"] == 1, "patient_id"])
    for name, ids in split.items():
        print(f"[I7] {name:5s}: {len(ids):3d} patients, {sum(i in pos for i in ids)} with lesion")
    return split


def i7_leakage_demo(meta: pd.DataFrame, n_slices: int = 16, seed: int = 0) -> int:
    """Random *slice-level* split: count patients whose slices land in both train and test."""
    rng = np.random.default_rng(seed)
    rows = [(pid, k) for pid in meta["patient_id"] for k in range(n_slices)]
    order = rng.permutation(len(rows))
    cut = int(0.8 * len(rows))
    train_p = {rows[i][0] for i in order[:cut]}
    test_p = {rows[i][0] for i in order[cut:]}
    leaked = len(train_p & test_p)
    print(
        f"[I7] slice-level random split: {leaked} of {len(test_p)} test patients "
        "also have slices in train  <-- data leakage"
    )
    return leaked


# --------------------------------------------------------------------------- I1
FEATURES = ["age", "psa_ng_ml", "prostate_volume_ml", "psa_density"]


def i1_logistic_regression(meta: pd.DataFrame, split: dict[str, list[str]]) -> np.ndarray:
    """Predict csPCa from clinical metadata with logistic regression."""
    train = meta[meta["patient_id"].isin(split["train"])]
    test = meta[meta["patient_id"].isin(split["test"])]
    scaler = StandardScaler().fit(train[FEATURES])  # fit on TRAIN only
    clf = LogisticRegression(class_weight="balanced", max_iter=1000)
    clf.fit(scaler.transform(train[FEATURES]), train["cspca"])
    prob = clf.predict_proba(scaler.transform(test[FEATURES]))[:, 1]
    auc = roc_auc_score(test["cspca"], prob)
    coefs = {f: round(float(c), 2) for f, c in zip(FEATURES, clf.coef_[0], strict=True)}
    print(f"[I1] test patients={len(test)}, positives={test['cspca'].sum()}, AUROC={auc:.3f}")
    print(f"[I1] standardised coefficients: {coefs}")
    return np.column_stack([test["cspca"].to_numpy(), prob])


# --------------------------------------------------------------------------- I2
def load_slices(
    data_dir: Path, patient_ids: list[str], channels: tuple[str, ...] = ("t2w", "adc")
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """All slices of the given patients as (N, C, H, W) float32, with labels and patient IDs.

    T2W has no physical unit, so it is z-scored per volume. ADC is quantitative,
    so it is only rescaled by a fixed constant (keeps values comparable across patients).
    """
    xs, ys, pids = [], [], []
    for pid in patient_ids:
        case = load_case(data_dir / "volumes" / f"{pid}.npz")
        chans = []
        for name in channels:
            vol = case[name]
            if name == "t2w":
                vol = (vol - vol.mean()) / (vol.std() + 1e-6)
            else:
                vol = vol / 1000.0
            chans.append(vol)
        x = np.stack(chans, axis=1)  # (D, C, H, W)
        xs.append(x)
        ys.append(case["lesion_mask"].any(axis=(1, 2)).astype(np.float32))
        pids += [pid] * x.shape[0]
    return np.concatenate(xs).astype(np.float32), np.concatenate(ys), np.array(pids)


class SmallCNN(nn.Module):
    """Three conv blocks -> global MAX pool -> 32-d embedding -> 1 logit.

    Max pooling suits "is there a small dark spot anywhere?"; average pooling
    dilutes a 7-mm lesion over the whole 64x64 slice and learns much more slowly.
    """

    def __init__(self, in_channels: int = 2, embed_dim: int = 32) -> None:
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(in_channels, 8, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(8, 16, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(16, embed_dim, 3, padding=1), nn.ReLU(),
            nn.AdaptiveMaxPool2d(1), nn.Flatten(),
        )  # fmt: skip
        self.head = nn.Linear(embed_dim, 1)

    def embed(self, x: torch.Tensor) -> torch.Tensor:
        return self.features(x)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.head(self.embed(x)).squeeze(1)


def i2_train_cnn(
    data_dir: Path, split: dict[str, list[str]], epochs: int = 20, seed: int = 0
) -> tuple[SmallCNN, dict[str, float]]:
    seed_everything(seed)
    xtr, ytr, _ = load_slices(data_dir, split["train"])
    xva, yva, _ = load_slices(data_dir, split["val"])
    xte, yte, _ = load_slices(data_dir, split["test"])
    print(
        f"[I2] slices train/val/test = {len(xtr)}/{len(xva)}/{len(xte)}; "
        f"positive fraction train = {ytr.mean():.3f}; x shape = {xtr.shape[1:]}"
    )
    model = SmallCNN(in_channels=xtr.shape[1])
    pos_weight = torch.tensor((1 - ytr.mean()) / ytr.mean())  # counter class imbalance
    loss_fn = nn.BCEWithLogitsLoss(pos_weight=pos_weight)
    opt = torch.optim.Adam(model.parameters(), lr=1e-3)
    xtr_t, ytr_t = torch.from_numpy(xtr), torch.from_numpy(ytr)
    gen = torch.Generator().manual_seed(seed)
    for epoch in range(epochs):
        model.train()
        perm = torch.randperm(len(xtr_t), generator=gen)
        total = 0.0
        for i in range(0, len(perm), 32):
            idx = perm[i : i + 32]
            opt.zero_grad()
            loss = loss_fn(model(xtr_t[idx]), ytr_t[idx])
            loss.backward()
            opt.step()
            total += loss.item() * len(idx)
        if epoch % 5 == 4 or epoch == 0:
            val_auc = roc_auc_score(yva, predict(model, xva))
            print(
                f"[I2] epoch {epoch + 1:2d} train loss {total / len(perm):.3f} "
                f"val AUROC {val_auc:.3f}"
            )
    p_te = predict(model, xte)
    metrics = {
        "test_auroc": float(roc_auc_score(yte, p_te)),
        "test_f1@0.5": float(f1_score(yte, p_te >= 0.5)),
    }
    print(
        f"[I2] TEST (slice level): AUROC={metrics['test_auroc']:.3f} "
        f"F1@0.5={metrics['test_f1@0.5']:.3f}"
    )
    return model, metrics


@torch.no_grad()
def predict(model: SmallCNN, x: np.ndarray) -> np.ndarray:
    model.eval()
    return torch.sigmoid(model(torch.from_numpy(x))).numpy()


# --------------------------------------------------------------------------- I3
@torch.no_grad()
def i3_embeddings(
    model: SmallCNN, data_dir: Path, split: dict[str, list[str]], out_dir: Path
) -> np.ndarray:
    """Penultimate-layer embeddings of test slices; compare within/between class similarity."""
    x, y, _ = load_slices(data_dir, split["test"])
    model.eval()
    emb = model.embed(torch.from_numpy(x)).numpy()
    print(f"[I3] embeddings shape = {emb.shape}")
    unit = emb / (np.linalg.norm(emb, axis=1, keepdims=True) + 1e-8)
    sim = unit @ unit.T
    pos, neg = y == 1, y == 0
    print(
        f"[I3] mean cosine: lesion-lesion {sim[np.ix_(pos, pos)].mean():.3f}, "
        f"normal-normal {sim[np.ix_(neg, neg)].mean():.3f}, "
        f"lesion-normal {sim[np.ix_(pos, neg)].mean():.3f}"
    )
    # 2-D view with PCA (via SVD) for intuition only
    centred = emb - emb.mean(0)
    _, _, vt = np.linalg.svd(centred, full_matrices=False)
    xy = centred @ vt[:2].T
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(xy[neg, 0], xy[neg, 1], s=8, alpha=0.5, label="no lesion")
    ax.scatter(xy[pos, 0], xy[pos, 1], s=14, alpha=0.9, label="lesion")
    ax.set_title("I3: CNN slice embeddings (PCA, SYNTHETIC)")
    ax.legend()
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / "i3_embeddings_pca.png", dpi=100, bbox_inches="tight")
    plt.close(fig)
    return emb


# --------------------------------------------------------------------------- I4
def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """cos(a, b) = (a . b) / (||a|| * ||b||)."""
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))


def i4_cosine_demo() -> None:
    a = np.array([1.0, 2.0, 0.0])
    b = np.array([2.0, 4.0, 0.0])  # same direction, twice as long
    c = np.array([0.0, 0.0, 3.0])  # perpendicular
    d = -a  # opposite
    for name, v in (("b (2a)", b), ("c (perp.)", c), ("d (-a)", d)):
        mine = cosine_similarity(a, v)
        ref = torch.nn.functional.cosine_similarity(
            torch.tensor(a).unsqueeze(0), torch.tensor(v).unsqueeze(0)
        ).item()
        print(f"[I4] cos(a, {name:9s}) = {mine:+.3f}  (torch: {ref:+.3f})")


# --------------------------------------------------------------------------- I5
def i5_text_embeddings(data_dir: Path) -> np.ndarray:
    """TF-IDF vectors of the templated report-like text and their cosine similarities."""
    reports = pd.read_csv(data_dir / "reports.csv")
    meta = pd.read_csv(data_dir / "metadata.csv")
    vec = TfidfVectorizer(lowercase=True, token_pattern=r"(?u)\b\w+\b")
    tfidf = vec.fit_transform(reports["report"]).toarray()  # rows are L2-normalised
    sim = tfidf @ tfidf.T
    print(f"[I5] vocabulary size = {len(vec.vocabulary_)}, matrix = {tfidf.shape}")
    lesion = meta.set_index("patient_id").loc[reports["patient_id"], "lesion_present"].to_numpy()
    pos, neg = lesion == 1, lesion == 0
    off = ~np.eye(len(sim), dtype=bool)  # ignore each report's similarity with itself
    pp = sim[np.ix_(pos, pos)][off[np.ix_(pos, pos)]].mean()
    nn_ = sim[np.ix_(neg, neg)][off[np.ix_(neg, neg)]].mean()
    print(
        f"[I5] mean cosine: lesion-lesion {pp:.3f}, normal-normal {nn_:.3f}, "
        f"lesion-normal {sim[np.ix_(pos, neg)].mean():.3f}"
    )
    n_dupes = int((np.triu(sim, 1) > 0.999).sum())
    print(f"[I5] report pairs with cosine > 0.999 (near-duplicates): {n_dupes}")
    i, j = np.unravel_index(np.argmax(np.where(off, sim, -1)), sim.shape)
    print(
        f"[I5] most similar pair ({sim[i, j]:.3f}):\n     {reports['report'][i]}\n"
        f"     {reports['report'][j]}"
    )
    return sim


# --------------------------------------------------------------------------- I6
def auroc_by_hand(y: np.ndarray, score: np.ndarray) -> float:
    """Probability that a random positive scores higher than a random negative (ties = 0.5)."""
    pos, neg = score[y == 1], score[y == 0]
    wins = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(wins / (len(pos) * len(neg)))


def f1_by_hand(y: np.ndarray, pred: np.ndarray) -> tuple[float, float, float]:
    tp = int(((pred == 1) & (y == 1)).sum())
    fp = int(((pred == 1) & (y == 0)).sum())
    fn = int(((pred == 0) & (y == 1)).sum())
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return precision, recall, f1


def i6_metrics(y_and_prob: np.ndarray) -> None:
    toy_y = np.array([1, 1, 0, 0, 0])
    toy_s = np.array([0.9, 0.4, 0.6, 0.2, 0.1])
    print(
        f"[I6] toy AUROC by hand = {auroc_by_hand(toy_y, toy_s):.3f} "
        f"(sklearn {roc_auc_score(toy_y, toy_s):.3f})"
    )
    y, prob = y_and_prob[:, 0].astype(int), y_and_prob[:, 1]
    pred = (prob >= 0.5).astype(int)
    p, r, f1 = f1_by_hand(y, pred)
    print(
        f"[I6] I1 model: AUROC by hand {auroc_by_hand(y, prob):.3f} "
        f"(sklearn {roc_auc_score(y, prob):.3f}); precision {p:.2f} recall {r:.2f} "
        f"F1 {f1:.3f} (sklearn {f1_score(y, pred):.3f}); accuracy {(pred == y).mean():.2f}"
    )
    print(f"[I6] 'always negative' baseline accuracy = {(y == 0).mean():.2f}, F1 = 0.00")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/synthetic_onboarding"))
    parser.add_argument("--out", type=Path, default=Path("outputs/onboarding"))
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()

    meta = pd.read_csv(args.data / "metadata.csv")
    split = i7_patient_split(meta, seed=args.seed)
    i7_leakage_demo(meta, seed=args.seed)
    y_and_prob = i1_logistic_regression(meta, split)
    model, _ = i2_train_cnn(args.data, split, seed=args.seed)
    i3_embeddings(model, args.data, split, args.out)
    i4_cosine_demo()
    i5_text_embeddings(args.data)
    i6_metrics(y_and_prob)


if __name__ == "__main__":
    main()
