"""Reference solution for exercise P2 "Baselines and fair evaluation" -- MENTORS ONLY.

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P2).
Background:   docs/onboarding/MODULE_14_BASELINES_AND_EVALUATION.md
Starter:      docs/onboarding/exercises/phase3_evaluation.py

Run from the repository root:

    .venv/Scripts/python docs/onboarding/solutions/phase3_evaluation_solutions.py

EVERYTHING HERE IS SYNTHETIC. Scores, "embeddings", texts, model answers and
cohorts are made up with fixed seeds. There is no patient, no image and no
real model output anywhere in this file. The only real numbers are a few
*aggregate* project facts quoted from the docs (prevalence 28 % and 51 %, and
the sizes of the four label-free text groups), used to make the toy data
realistic in shape.

The one figure goes to ``--out`` (default ``outputs/onboarding/phase3``), which
Git ignores.
"""

from __future__ import annotations

import argparse
import tempfile
import time
from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from prostate_vlm.evaluation import cohorts as C  # noqa: E402
from prostate_vlm.evaluation import metrics as M  # noqa: E402
from prostate_vlm.evaluation import probes as P  # noqa: E402
from prostate_vlm.evaluation import vqa as V  # noqa: E402

# Aggregate project facts (see Module 14, section 6). Not patient data.
PREV_PICAI = 0.28  # PI-CAI development cohorts: about 28 % csPCa
PREV_EXTERNAL = 0.51  # external primary cohort (750 patients): about 51 % csPCa
# Label-free annotation-derived text on the 1,500 PI-CAI exams: only 4 distinct
# texts ("N lesion(s) listed on MRI", N = 1..4). Group sizes and csPCa rates:
TEXT_GROUP_SIZES = (1095, 330, 67, 8)
TEXT_GROUP_CSPCA = (0.248, 0.355, 0.493, 0.375)

# --------------------------------------------------------------------------- helpers (given)


def toy_ten_patients() -> tuple[np.ndarray, np.ndarray]:
    """The 10-patient example of Module 11, section 4.6 (1 = csPCa)."""
    s = np.array([0.95, 0.85, 0.80, 0.70, 0.55, 0.45, 0.40, 0.30, 0.20, 0.10])
    y = np.array([1, 1, 0, 1, 0, 0, 1, 0, 0, 0])
    return y, s


def simulate_scores(n: int, prevalence: float, seed: int, separation: float = 1.2):
    """A made-up model: scores ~ Normal(separation, 1) for csPCa, Normal(0, 1) otherwise.
    The *model* is the same whatever the prevalence; only the mix of patients changes."""
    rng = np.random.default_rng(seed)
    n_pos = round(n * prevalence)
    y = np.r_[np.ones(n_pos, int), np.zeros(n - n_pos, int)]
    s = np.where(y == 1, rng.normal(separation, 1, n), rng.normal(0, 1, n))
    order = rng.permutation(n)
    return y[order], s[order]


def make_embeddings(n: int, dim: int, signal: float, seed: int, prevalence: float = PREV_PICAI):
    """Pretend output of a *frozen* encoder: one ``dim``-number vector per patient.
    csPCa patients are shifted by ``signal`` along the first 3 dimensions;
    ``signal=0`` is an encoder whose embeddings carry no csPCa information."""
    rng = np.random.default_rng(seed)
    y = (rng.random(n) < prevalence).astype(int)
    x = rng.normal(size=(n, dim))
    x[:, :3] += signal * y[:, None]
    return x, y


def unit(v) -> np.ndarray:
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def toy_zero_shot_data(seed: int = 3, n: int = 400, dim: int = 16):
    """Toy image embeddings plus text-prompt embeddings in the same space.

    Direction ``c_pos`` stands for the concept "csPCa", ``c_neg`` for "no csPCa".
    Every image also shares a big generic "this is a prostate MRI" direction.
    Each prompt wording is the concept plus its own wording noise; wording "C"
    is a poorly phrased prompt whose embedding is mostly noise.
    """
    rng = np.random.default_rng(seed)
    generic, c_pos, c_neg = (unit(rng.normal(size=dim)) for _ in range(3))
    y = (rng.random(n) < PREV_PICAI).astype(int)
    concept = np.where(y[:, None] == 1, c_pos, c_neg)
    img = 3.0 * generic + 0.6 * concept + rng.normal(scale=0.35, size=(n, dim))
    noise = {"A": 0.3, "B": 0.5, "C": 2.0}
    prompts = {}
    for w, sd in noise.items():
        neg = 1.5 * generic + c_neg + rng.normal(scale=sd / np.sqrt(dim), size=dim) * 3
        pos = 1.5 * generic + c_pos + rng.normal(scale=sd / np.sqrt(dim), size=dim) * 3
        prompts[w] = (neg, pos)
    return img, y, prompts


PROMPT_WORDINGS = {
    "A": ("axial prostate MRI without clinically significant cancer", "... with csPCa"),
    "B": ("normal prostate", "prostate cancer"),
    "C": ("benign", "malignant"),
}


def toy_retrieval_data(n: int = 500, seed: int = 5, dim: int = 16, unique_texts: bool = False):
    """Image->text retrieval data shaped like label-free B1 text on PI-CAI.

    Each item gets one of 4 text keys in the proportions 1095 : 330 : 67 : 8.
    Identical texts have identical text embeddings (a text encoder is a
    deterministic function). With ``unique_texts=True`` every item gets its own
    text, which is what standard CLIP evaluation assumes.
    Returns (image_emb, text_emb, keys, labels).
    """
    rng = np.random.default_rng(seed)
    p = np.array(TEXT_GROUP_SIZES) / sum(TEXT_GROUP_SIZES)
    group = rng.choice(len(p), size=n, p=p)
    labels = (rng.random(n) < np.array(TEXT_GROUP_CSPCA)[group]).astype(int)
    if unique_texts:
        keys = [f"text-{i:03d}" for i in range(n)]
        text_emb = rng.normal(size=(n, dim))
    else:
        keys = [f"{g + 1} lesion(s) listed on MRI" for g in group]
        group_emb = rng.normal(size=(len(p), dim))
        text_emb = group_emb[group]
    image_emb = rng.normal(size=(n, dim))  # this toy "model" knows nothing about images
    return image_emb, text_emb, keys, labels


DETECT = V.Question(
    "det1",
    "patient_detection",
    "Is there a suspicious focal lesion in this prostate MRI?",
    ("yes", "no"),
    reference_field="case_cspca",
)
SEQUENCE = V.Question(
    "seq1",
    "anatomy_vqa",
    "Which MRI sequence is shown?",
    ("t2w", "adc", "dwi"),
    synonyms={"t2w": ("t2-weighted", "t2 weighted"), "adc": ("apparent diffusion",)},
    reference_field="sequence",
)
# (question, made-up model response, reference answer)
VQA_CASES = [
    (SEQUENCE, "This is a T2-weighted image.", "t2w"),
    (SEQUENCE, "ADC map.", "t2w"),
    (SEQUENCE, "It could be T2W or ADC.", "t2w"),
    (SEQUENCE, "A banana.", "adc"),
    (DETECT, "Yes.", "yes"),
    (DETECT, "No, the gland looks normal.", "yes"),
    (DETECT, "I cannot determine this from a single slice.", "no"),
    (DETECT, "", "no"),
    (DETECT, "Yes, with extraprostatic extension.", "yes"),
    (DETECT, "No focal lesion; the lymph nodes are normal.", "no"),
    (DETECT, "Yes. There is no extraprostatic extension.", "yes"),
    (DETECT, "Yes - unclear margins.", "yes"),
]


def toy_cohorts(seed: int = 11):
    """A development cohort (28 % csPCa) and an external cohort (51 %), with
    made-up keys 'toy:<patient>:<exam>' and made-up model scores for each."""
    y_dev, s_dev = simulate_scores(300, PREV_PICAI, seed)
    y_ext, s_ext = simulate_scores(200, PREV_EXTERNAL, seed + 1, separation=0.9)  # domain shift
    dev = C.Cohort(
        "toy_dev",
        tuple(f"toy:D{i:04d}:E1" for i in range(len(y_dev))),
        tuple(int(v) for v in y_dev),
        "development",
        "research_split",
    )
    ext = C.Cohort(
        "toy_external",
        tuple(f"toy:X{i:04d}:E1" for i in range(len(y_ext))),
        tuple(int(v) for v in y_ext),
        "external_test",
        "external",
    )
    return dev, s_dev, ext, s_ext


# --------------------------------------------------------------------------- P2.1


def part1_by_hand_vs_library() -> dict:
    y, s = toy_ten_patients()
    t = 0.5
    pred = s >= t
    tp = int(np.sum(pred & (y == 1)))
    fp = int(np.sum(pred & (y == 0)))
    tn = int(np.sum(~pred & (y == 0)))
    fn = int(np.sum(~pred & (y == 1)))
    by_hand = {
        "sensitivity": tp / (tp + fn),
        "specificity": tn / (tn + fp),
        "ppv": tp / (tp + fp),
        "npv": tn / (tn + fn),
    }
    # AUROC by pair counting: fraction of (positive, negative) pairs ranked correctly
    pos, neg = s[y == 1], s[y == 0]
    wins = sum(float(a > b) + 0.5 * float(a == b) for a in pos for b in neg)
    by_hand["auroc"] = wins / (len(pos) * len(neg))
    # Average precision: mean precision at the rank of each positive
    order = np.argsort(-s)
    hits, precisions = 0, []
    for rank, i in enumerate(order, start=1):
        if y[i] == 1:
            hits += 1
            precisions.append(hits / rank)
    by_hand["auprc"] = float(np.mean(precisions))

    lib = M.threshold_metrics(y, s, t)
    lib = {k: lib[k] for k in ("sensitivity", "specificity", "ppv", "npv")}
    lib["auroc"], lib["auprc"] = M.auroc(y, s), M.auprc(y, s)
    print(f"[P2.1] confusion at threshold {t}: TP={tp} FP={fp} TN={tn} FN={fn}")
    print(f"[P2.1] {'metric':<12}{'by hand':>9}{'library':>9}")
    for k in by_hand:
        flag = "ok" if np.isclose(by_hand[k], lib[k]) else "MISMATCH"
        print(f"[P2.1] {k:<12}{by_hand[k]:>9.3f}{lib[k]:>9.3f}  {flag}")
    print(f"[P2.1] chance level: AUROC 0.5; AUPRC = prevalence = {y.mean():.2f}")
    return {"by_hand": by_hand, "library": lib}


# --------------------------------------------------------------------------- P2.2


def part2_prevalence(out_dir: Path) -> dict:
    sens = spec = 0.8
    print(f"[P2.2] Bayes' rule, sensitivity = specificity = {sens}")
    table = {}
    for prev in (0.05, 0.10, PREV_PICAI, 0.50, PREV_EXTERNAL, 0.90):
        ppv, npv = M.ppv_npv_at_prevalence(sens, spec, prev)
        table[prev] = (ppv, npv)
        print(f"[P2.2]   prevalence {prev:4.0%}: PPV {ppv:.3f}  NPV {npv:.3f}")
    # By hand at 10 %: of 1,000 people, 100 ill -> 80 TP; 900 healthy -> 180 FP
    print(f"[P2.2]   by hand at 10%: PPV = 80 / (80 + 180) = {80 / 260:.3f}")

    print("[P2.2] same made-up model, two cohorts, fixed threshold 0.6:")
    out = {}
    for name, prev, seed in (("PI-CAI-like", PREV_PICAI, 1), ("external-like", PREV_EXTERNAL, 2)):
        y, s = simulate_scores(2000, prev, seed)
        m = M.threshold_metrics(y, s, 0.6)
        out[name] = {
            "prevalence": float(y.mean()),
            "auroc": M.auroc(y, s),
            "auprc": M.auprc(y, s),
            **{k: m[k] for k in ("sensitivity", "specificity", "ppv", "npv")},
        }
        r = out[name]
        print(
            f"[P2.2]   {name:<13} prev {r['prevalence']:.2f}  AUROC {r['auroc']:.3f}  "
            f"AUPRC {r['auprc']:.3f}  sens {r['sensitivity']:.2f}  spec {r['specificity']:.2f}  "
            f"PPV {r['ppv']:.2f}  NPV {r['npv']:.2f}"
        )
    a = out["PI-CAI-like"]
    pred_ppv, _ = M.ppv_npv_at_prevalence(a["sensitivity"], a["specificity"], PREV_EXTERNAL)
    print(
        f"[P2.2]   PPV predicted for 51% from the PI-CAI-like cohort: {pred_ppv:.2f} "
        f"(observed {out['external-like']['ppv']:.2f})"
    )

    # Figure: PPV and NPV against prevalence
    prev = np.linspace(0.01, 0.99, 99)
    ppv, npv = zip(*(M.ppv_npv_at_prevalence(sens, spec, p) for p in prev), strict=True)
    fig, ax = plt.subplots(figsize=(6.4, 4.2), dpi=120)
    ax.plot(prev, ppv, color="#257de0", lw=2)
    ax.plot(prev, npv, color="#f47230", lw=2)
    ax.text(0.99, ppv[-1], " PPV", color="#191919", va="center", ha="left")
    ax.text(0.99, npv[-1], " NPV", color="#191919", va="center", ha="left")
    for p, lab in ((PREV_PICAI, "PI-CAI 28%"), (PREV_EXTERNAL, "external 51%")):
        ax.axvline(p, color="#666666", lw=1, ls=":")
        ax.text(
            p,
            1.02,
            lab,
            color="#666666",
            ha="center",
            va="bottom",
            fontsize=8,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 1},
        )
    ax.set_xlim(0, 1.1)
    ax.set_ylim(0, 1.08)
    ax.set_xlabel("prevalence of csPCa in the tested group")
    ax.set_ylabel("predictive value")
    ax.set_title(
        "Same test (sensitivity = specificity = 0.8), different prevalence", fontsize=10, pad=16
    )
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", lw=0.8)
    fig.tight_layout()
    path = out_dir / "p2_ppv_npv_vs_prevalence.png"
    fig.savefig(path)
    plt.close(fig)
    print(f"[P2.2] figure: {path.as_posix()}")
    return {"bayes": table, "cohorts": out}


# --------------------------------------------------------------------------- P2.3


def part3_bootstrap() -> dict:
    out = {}
    for n in (60, 600):
        y, s = simulate_scores(n, PREV_PICAI, seed=7)
        r = M.bootstrap(M.auroc, y, s, n_boot=1000, seed=0)
        out[n] = r
        print(
            f"[P2.3] n={n:>3} patients ({int(y.sum())} csPCa): AUROC {r.estimate:.3f} "
            f"95% CI [{r.ci_low:.3f}, {r.ci_high:.3f}]  width {r.ci_high - r.ci_low:.3f}"
        )
    again = M.bootstrap(M.auroc, *simulate_scores(60, PREV_PICAI, seed=7), n_boot=1000, seed=0)
    print(f"[P2.3] same seed again -> identical CI: {again.to_dict() == out[60].to_dict()}")
    return out


# --------------------------------------------------------------------------- P2.4


def part4_linear_probe() -> dict:
    out = {}
    for name, signal in (("informative encoder", 0.6), ("uninformative encoder", 0.0)):
        x, y = make_embeddings(600, dim=32, signal=signal, seed=4)
        tr, va, te = slice(0, 360), slice(360, 480), slice(480, 600)
        probe = P.LinearProbe(seed=0).fit(x[tr], y[tr], x[va], y[va])
        r = M.bootstrap(M.auroc, y[te], probe.score(x[te]), n_boot=1000, seed=0)
        out[name] = {"chosen_c": probe.chosen_c, "test_auroc": r}
        val = ", ".join(f"{c:g}: {a:.3f}" for c, a in probe.val_auroc_by_c.items())
        print(f"[P2.4] {name}: validation AUROC by C  {val}")
        print(
            f"[P2.4] {name}: chosen C = {probe.chosen_c:g}; test AUROC {r.estimate:.3f} "
            f"[{r.ci_low:.3f}, {r.ci_high:.3f}]  (trainable numbers: {x.shape[1] + 1})"
        )
    return out


# --------------------------------------------------------------------------- P2.5


def part5_zero_shot() -> dict:
    img, y, prompts = toy_zero_shot_data()
    per_prompt = {}
    for w, (neg, pos) in prompts.items():
        prob = P.zero_shot_scores(img, [neg, pos])  # columns: [no csPCa, csPCa]
        per_prompt[f"wording {w}"] = prob[:, 1]
    ens = P.zero_shot_scores(
        img,
        [np.stack([p[0] for p in prompts.values()]), np.stack([p[1] for p in prompts.values()])],
    )
    per_prompt["ensemble A+B+C"] = ens[:, 1]
    sens = P.prompt_sensitivity(y, per_prompt)
    for k, a in sens["auroc_by_prompt"].items():
        print(f"[P2.5] zero-shot AUROC, {k:<15}: {a:.3f}")
    print(
        f"[P2.5] prompt sensitivity: min {sens['min']:.3f}  max {sens['max']:.3f}  "
        f"range {sens['range']:.3f}  (no training labels were used to score)"
    )
    return sens


# --------------------------------------------------------------------------- P2.6


def part6_retrieval() -> dict:
    out = {}
    img, txt, keys, labels = toy_retrieval_data()
    n_largest = max(keys.count(k) for k in set(keys))
    r = P.retrieval_recall_at_k(img, txt, keys, keys, ks=(1, 5, 10))
    out["random_model_4_texts"] = r
    print(f"[P2.6] {len(keys)} items, {r['n_distinct_texts']} distinct texts")
    print(f"[P2.6] random image embeddings      : R@1 {r['recall']['R@1']:.3f}")
    print(
        f"[P2.6] approx. chance (random ranking): R@1 {r['approx_chance']['R@1']:.3f}  "
        f"R@5 {r['approx_chance']['R@5']:.3f}  R@10 {r['approx_chance']['R@10']:.3f}"
    )
    # A "model" that ignores the image: every image points at the most common text
    common = max(set(keys), key=keys.count)
    const = np.tile(txt[keys.index(common)], (len(keys), 1))
    rc = P.retrieval_recall_at_k(const, txt, keys, keys, ks=(1,))
    out["constant_model_4_texts"] = rc
    print(
        f"[P2.6] constant model (ignores image) : R@1 {rc['recall']['R@1']:.3f} "
        f"= share of the largest group {n_largest}/{len(keys)} = {n_largest / len(keys):.3f}"
    )
    img_u, txt_u, keys_u, _ = toy_retrieval_data(unique_texts=True)
    const_u = np.tile(txt_u[0], (len(keys_u), 1))
    ru = P.retrieval_recall_at_k(const_u, txt_u, keys_u, keys_u, ks=(1,))
    out["constant_model_unique_texts"] = ru
    print(
        f"[P2.6] same constant model, {ru['n_distinct_texts']} unique texts: "
        f"R@1 {ru['recall']['R@1']:.3f} (chance {ru['approx_chance']['R@1']:.3f})"
    )
    # Even "label-free" text carries a weak label signal: score = csPCa rate of the text group
    rate = {f"{g + 1} lesion(s) listed on MRI": c for g, c in enumerate(TEXT_GROUP_CSPCA)}
    text_only = M.auroc(labels, [rate[k] for k in keys])
    out["text_only_auroc"] = text_only
    print(f"[P2.6] text-only AUROC (label-free text, no image): {text_only:.3f}")
    return out


# --------------------------------------------------------------------------- P2.7


def part7_vqa() -> dict:
    scored = []
    for q, response, ref in VQA_CASES:
        s = V.score_response(response, q, ref)
        scored.append(s)
        extra = f"  unsupported: {s['unsupported_findings']}" if s["unsupported_findings"] else ""
        print(f"[P2.7] {q.qid} ref={ref:<4} {response!r:<48} -> {s['outcome']}{extra}")
    summ = V.summarize(scored)
    print(
        f"[P2.7] n={summ['n']}: correct {summ['correct']}, incorrect {summ['incorrect']}, "
        f"abstain {summ['abstain']}, invalid {summ['invalid']}; "
        f"responses with unsupported findings {summ['responses_with_unsupported_findings']}"
    )
    print(
        f"[P2.7] accuracy (all questions) {summ['accuracy_all']:.3f}   "
        f"accuracy (answered only) {summ['accuracy_answered']:.3f}"
    )
    return summ


# --------------------------------------------------------------------------- P2.8


def part8_external_lock(lock_dir: Path) -> dict:
    dev, s_dev, ext, s_ext = toy_cohorts()
    thr = M.threshold_for_sensitivity(np.array(dev.labels), s_dev, 0.9)
    print(
        f"[P2.8] development: {len(dev.labels)} patients, prevalence {dev.prevalence:.2f}; "
        f"threshold for sensitivity 0.9 = {thr:.3f}"
    )
    args = dict(
        experiment_id="toy-e1",
        model_ref="toy-model@1",
        preprocessing_version="toy-v1",
    )
    events = []
    try:
        C.require_external_lock(lock_dir, threshold=thr, cohort=ext, **args)
    except C.ProtocolError as e:
        events.append("no lock -> refused")
        print(f"[P2.8] 1) evaluate before locking   -> ProtocolError: {e}")
    C.lock_external_protocol(lock_dir, threshold=thr, cohort=ext, **args)
    lock = C.require_external_lock(lock_dir, threshold=thr, cohort=ext, **args)
    m = M.threshold_metrics(np.array(ext.labels), s_ext, lock["threshold"])
    events.append("locked -> evaluated once")
    print(
        f"[P2.8] 2) lock, then evaluate      -> external n={len(ext.labels)}, "
        f"prevalence {ext.prevalence:.2f}: AUROC {M.auroc(ext.labels, s_ext):.3f}, "
        f"sensitivity {m['sensitivity']:.2f}, specificity {m['specificity']:.2f}"
    )
    peeked = M.threshold_for_sensitivity(np.array(ext.labels), s_ext, 0.9)
    try:
        C.require_external_lock(lock_dir, threshold=peeked, cohort=ext, **args)
    except C.ProtocolError:
        events.append("re-tuned threshold -> refused")
        print(f"[P2.8] 3) re-tune threshold on external ({peeked:.3f}) -> ProtocolError")
    try:
        C.lock_external_protocol(lock_dir, threshold=peeked, cohort=ext, **args)
    except C.ProtocolError:
        events.append("overwrite lock -> refused")
        print("[P2.8] 4) overwrite the lock        -> ProtocolError (locks are write-once)")
    flipped = replace(ext, labels=(1 - ext.labels[0], *ext.labels[1:]))
    try:
        C.require_external_lock(lock_dir, threshold=thr, cohort=flipped, **args)
    except C.ProtocolError:
        events.append("changed cohort -> refused")
        print(
            f"[P2.8] 5) change one label          -> hash {ext.content_hash()[:8]} != "
            f"{flipped.content_hash()[:8]} -> ProtocolError"
        )
    return {"threshold": thr, "events": events}


# --------------------------------------------------------------------------- P2.9


def part9_cnn_shapes() -> dict | None:
    try:
        import torch

        from prostate_vlm.models.cnn3d import build_model, embed, n_parameters
    except ImportError as e:  # torch / MONAI come with the "ml" extra
        print(f"[P2.9] skipped: {e} (install PyTorch and the 'ml' extra)")
        return None
    torch.manual_seed(0)
    model = build_model("resnet18_3d", in_channels=3).eval()
    x = torch.randn(2, 3, 24, 128, 128)  # 2 RANDOM "exams": channels T2W, HBV, ADC
    with torch.no_grad():
        logits = model(x)
    feats = embed(model, x)
    print(f"[P2.9] input  {tuple(x.shape)}  = [batch, channels, slices, height, width]")
    print(f"[P2.9] output {tuple(logits.shape)}  = one csPCa logit per exam (untrained)")
    print(f"[P2.9] embed  {tuple(feats.shape)}  = features a linear probe would use")
    print(f"[P2.9] parameters: {n_parameters(model):,}")
    return {"logits": tuple(logits.shape), "embedding": tuple(feats.shape)}


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description="Exercise P2: baselines and fair evaluation")
    ap.add_argument("--out", type=Path, default=Path("outputs/onboarding/phase3"))
    ap.add_argument("--skip-cnn", action="store_true", help="skip part 9 (needs torch + MONAI)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    print("[data] all data below are synthetic; no patient data, no real model outputs")

    part1_by_hand_vs_library()
    part2_prevalence(args.out)
    part3_bootstrap()
    part4_linear_probe()
    part5_zero_shot()
    part6_retrieval()
    part7_vqa()
    with tempfile.TemporaryDirectory() as tmp:
        part8_external_lock(Path(tmp))
    if not args.skip_cnn:
        part9_cnn_shapes()
    print(f"[done] {time.perf_counter() - t0:.1f} s; figure in {args.out.as_posix()}")


if __name__ == "__main__":
    main()
