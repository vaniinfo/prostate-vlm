"""Frozen-encoder evaluation: linear probes, zero-shot scoring and retrieval.

All three take **pre-computed embeddings**, so they work for any encoder
(CNN features, CLIP image towers, VLM vision encoders) and cannot touch model
weights.

* Linear probe: L2-regularised logistic regression fitted on the training
  split; the regularisation strength is chosen on the validation split only.
* Zero-shot: cosine similarity between an image embedding and class prompt
  embeddings, softmax over classes; prompt ensembles are averaged in embedding
  space. Prompt choice is a hyperparameter: development data only.
* Retrieval: recall@k where *every* text whose canonical key equals the
  query's counts as a correct match. With annotation-derived text many exams
  share one text, so single-positive recall@k would be meaningless.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from prostate_vlm.evaluation import metrics as M


@dataclass
class LinearProbe:
    c_grid: Sequence[float] = (1e-3, 1e-2, 1e-1, 1.0, 10.0)
    class_weight: str | None = "balanced"
    seed: int = 0
    chosen_c: float | None = None
    val_auroc_by_c: dict = field(default_factory=dict)

    def fit(self, x_train, y_train, x_val, y_val) -> LinearProbe:
        self.scaler_ = StandardScaler().fit(x_train)  # fitted on train only
        xt, xv = self.scaler_.transform(x_train), self.scaler_.transform(x_val)
        best = (-np.inf, None)
        for c in self.c_grid:
            clf = LogisticRegression(
                alpha=1.0 / c, class_weight=self.class_weight, max_iter=5000, random_state=self.seed
            ).fit(xt, y_train)
            a = M.auroc(y_val, clf.decision_function(xv))
            self.val_auroc_by_c[c] = a
            if a > best[0]:
                best = (a, c)
        self.chosen_c = best[1]
        self.clf_ = LogisticRegression(
            alpha=1.0 / self.chosen_c,
            class_weight=self.class_weight,
            max_iter=5000,
            random_state=self.seed,
        ).fit(xt, y_train)
        return self

    def score(self, x) -> np.ndarray:
        return self.clf_.decision_function(self.scaler_.transform(x))

    def predict_proba(self, x) -> np.ndarray:
        """Note: with class_weight='balanced' these are not calibrated to the
        cohort prevalence; recalibrate on development data before Brier/ECE."""
        return self.clf_.predict_proba(self.scaler_.transform(x))[:, 1]


def _norm(x) -> np.ndarray:
    x = np.asarray(x, float)
    return x / np.clip(np.linalg.norm(x, axis=-1, keepdims=True), 1e-12, None)


def zero_shot_scores(
    image_emb, class_prompt_embs: Sequence, temperature: float = 100.0
) -> np.ndarray:
    """Class probabilities [n_images, n_classes]. ``class_prompt_embs[c]`` is
    an array [n_prompts, d] (a prompt ensemble) or [d]."""
    img = _norm(image_emb)
    cls = np.stack([_norm(_norm(np.atleast_2d(p)).mean(0)) for p in class_prompt_embs])
    logits = temperature * img @ cls.T
    logits -= logits.max(1, keepdims=True)
    e = np.exp(logits)
    return e / e.sum(1, keepdims=True)


def prompt_sensitivity(y, per_prompt_scores: dict[str, np.ndarray]) -> dict:
    """AUROC per prompt (variant) and their spread; report, do not cherry-pick."""
    a = {k: M.auroc(y, s) for k, s in per_prompt_scores.items()}
    v = np.array([x for x in a.values() if np.isfinite(x)])
    return {
        "auroc_by_prompt": a,
        "min": float(v.min()) if v.size else float("nan"),
        "max": float(v.max()) if v.size else float("nan"),
        "range": float(v.max() - v.min()) if v.size else float("nan"),
    }


def retrieval_recall_at_k(
    image_emb,
    text_emb,
    image_text_keys: Sequence[str],
    text_keys: Sequence[str],
    ks: Sequence[int] = (1, 5, 10),
) -> dict:
    """Image->text recall@k with multiple positives (same canonical key).

    Also reports the chance level of each k, which with heavily duplicated texts
    can be high: e.g. if 60 % of texts share the query's key, random recall@1 is 0.6.
    """
    sim = _norm(image_emb) @ _norm(text_emb).T
    tk = np.asarray(text_keys)
    out, chance = {}, {}
    order = np.argsort(-sim, axis=1)
    for k in ks:
        hits, rand = [], []
        for i, key in enumerate(image_text_keys):
            pos = tk == key
            hits.append(bool(pos[order[i, :k]].any()))
            p = pos.mean()
            rand.append(1 - (1 - p) ** k)
        out[f"R@{k}"] = float(np.mean(hits))
        chance[f"R@{k}"] = float(np.mean(rand))
    return {"recall": out, "approx_chance": chance, "n_distinct_texts": len(set(text_keys))}
