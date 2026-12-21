"""Starter code for exercise P2 "Baselines and fair evaluation" (Phase 3 skills).

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md (section P2).
Background:   docs/onboarding/MODULE_14_BASELINES_AND_EVALUATION.md

1. Install once (PyTorch first, from https://pytorch.org, then):
       pip install -e ".[dev,viz]" scikit-learn scipy
   Part 9 also needs MONAI ("ml" extra). Without it, run with --skip-cnn.
2. Run from the repository root:

       python docs/onboarding/exercises/phase3_evaluation.py

   Unfinished parts print TODO; finished parts print their results.
3. Replace each ``raise NotImplementedError`` with your code, one part at a time.
   Before running a part, WRITE DOWN what you expect it to print. The surprises
   are the lesson.

DATA. Everything is synthetic: made-up scores, made-up "embeddings", made-up
texts and made-up model answers, all with fixed seeds. There is no patient, no
image and no real model output here. The only real numbers are a few
*aggregate* project facts (prevalence 28 % and 51 %; the sizes of the four
label-free text groups), used to give the toy data a realistic shape.

The one figure goes to ``--out`` (default ``outputs/onboarding/phase3``), which
Git ignores.
"""

from __future__ import annotations

import argparse
import tempfile
from dataclasses import replace  # noqa: F401  (you will need it in part 8)
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save figures to files instead of opening windows
import matplotlib.pyplot as plt  # noqa: E402, F401  (you will need plt)
import numpy as np  # noqa: E402

from prostate_vlm.evaluation import cohorts as C  # noqa: E402
from prostate_vlm.evaluation import metrics as M  # noqa: E402, F401
from prostate_vlm.evaluation import probes as P  # noqa: E402, F401
from prostate_vlm.evaluation import vqa as V  # noqa: E402

# --------------------------------------------------------------------------- helpers (given)
# You do not need to change these. Read them: they define the toy data.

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


# --------------------------------------------------------------------------- P2.1 metrics


def part1_by_hand_vs_library() -> dict:
    """Part 1: compute metrics yourself, then check them against the library.

    Use ``y, s = toy_ten_patients()`` and the threshold 0.5 ("positive if s >= 0.5").
    a) Count TP, FP, TN and FN with NumPy (``pred = s >= 0.5``; ``&``; ``.sum()``).
       Do it on paper first: Module 11, section 4.6 has the same 10 patients.
    b) From the counts compute sensitivity, specificity, PPV and NPV.
    c) AUROC by pair counting: the fraction of (csPCa, no-csPCa) pairs in which
       the csPCa patient has the higher score (count ties as 1/2).
    d) AUPRC as average precision: sort by score (``np.argsort(-s)``), and average
       the precision (hits so far / rank) at the rank of each csPCa patient.
    e) Library: ``M.threshold_metrics(y, s, 0.5)``, ``M.auroc(y, s)``, ``M.auprc(y, s)``.
       Print both columns side by side and say "ok" when they agree (``np.isclose``).
    Return ``{"by_hand": {...}, "library": {...}}``.
    """
    raise NotImplementedError("P2.1")


# --------------------------------------------------------------------------- P2.2 prevalence


def part2_prevalence(out_dir: Path) -> dict:
    """Part 2: the same test gives different PPV and NPV at different prevalence.

    a) For prevalence 5 %, 10 %, 28 %, 50 %, 51 % and 90 %, print the PPV and NPV of
       a test with sensitivity = specificity = 0.8: ``M.ppv_npv_at_prevalence(0.8, 0.8, p)``.
       Check 10 % by hand with 1,000 imaginary people (Module 14, section 4.7).
    b) Make two cohorts with the SAME made-up model:
       ``simulate_scores(2000, PREV_PICAI, seed=1)`` and
       ``simulate_scores(2000, PREV_EXTERNAL, seed=2)``. For each print prevalence,
       AUROC, AUPRC and, at the fixed threshold 0.6 (``M.threshold_metrics``),
       sensitivity, specificity, PPV and NPV. Which numbers move, and which stay?
    c) Predict the PPV at 51 % from the first cohort's sensitivity and specificity
       with ``M.ppv_npv_at_prevalence``, and compare with what the second cohort shows.
    d) Plot PPV and NPV against prevalence (0.01 to 0.99) and save the figure to
       ``out_dir / "p2_ppv_npv_vs_prevalence.png"``. Mark 28 % and 51 %.
    """
    raise NotImplementedError("P2.2")


# --------------------------------------------------------------------------- P2.3 bootstrap


def part3_bootstrap() -> dict:
    """Part 3: how sure are we? A bootstrap confidence interval.

    For n = 60 and n = 600 patients (``simulate_scores(n, PREV_PICAI, seed=7)``) run
    ``M.bootstrap(M.auroc, y, s, n_boot=1000, seed=0)`` and print the estimate, the
    95 % CI (``.ci_low``, ``.ci_high``) and its width. Then run the n = 60 case again
    with the same seed and check that ``.to_dict()`` is identical.
    Question for your notes: roughly how much narrower is the interval with 10x
    more patients? (Hint: think square root.)
    """
    raise NotImplementedError("P2.3")


# --------------------------------------------------------------------------- P2.4 linear probe


def part4_linear_probe() -> dict:
    """Part 4: a linear probe on the embeddings of a frozen encoder.

    For two pretend encoders, ``make_embeddings(600, dim=32, signal=0.6, seed=4)``
    ("informative") and ``signal=0.0`` ("uninformative"):
    a) Split rows 0-359 / 360-479 / 480-599 into train / validation / test
       (one row = one patient, so this is a patient-level split).
    b) ``probe = P.LinearProbe(seed=0).fit(x_train, y_train, x_val, y_val)``.
       Print ``probe.val_auroc_by_c`` and ``probe.chosen_c``. Which split chose C?
    c) Test AUROC with a bootstrap CI: ``M.bootstrap(M.auroc, y_test,
       probe.score(x_test), n_boot=1000, seed=0)``.
    d) Print how many numbers the probe learns (dimension + 1). The encoder learns none.
    """
    raise NotImplementedError("P2.4")


# --------------------------------------------------------------------------- P2.5 zero-shot


def part5_zero_shot() -> dict:
    """Part 5: zero-shot classification with text prompts, and prompt sensitivity.

    ``img, y, prompts = toy_zero_shot_data()``. ``prompts[w]`` is a pair
    ``(no_csPCa_embedding, csPCa_embedding)`` for wording ``w`` (see PROMPT_WORDINGS).
    a) For each wording: ``P.zero_shot_scores(img, [neg, pos])[:, 1]`` is the
       zero-shot csPCa probability. Note that ``y`` is NOT used to make it.
    b) Prompt ensemble: pass ``np.stack`` of all three "no" embeddings and all three
       "yes" embeddings as the two classes.
    c) ``P.prompt_sensitivity(y, {name: scores, ...})`` gives the AUROC of every
       prompt and their min, max and range. Print them.
    Question: if you reported only the best wording, what would be wrong with that?
    """
    raise NotImplementedError("P2.5")


# --------------------------------------------------------------------------- P2.6 retrieval


def part6_retrieval() -> dict:
    """Part 6: retrieval recall@k when many items share one text.

    ``img, txt, keys, labels = toy_retrieval_data()`` gives 500 items whose texts come
    from only 4 distinct texts, in the proportions of the real label-free text.
    a) ``P.retrieval_recall_at_k(img, txt, keys, keys, ks=(1, 5, 10))``. Print the
       recall, ``approx_chance`` and ``n_distinct_texts``. (The image embeddings are
       random: this "model" knows nothing.)
    b) A model that ignores the image: give every image the embedding of the most
       common text (``np.tile``). What is its R@1? Compare with the share of the
       largest text group.
    c) Repeat (b) with ``toy_retrieval_data(unique_texts=True)``. What changes?
    d) Text-only AUROC: score each item by the csPCa rate of its text group
       (``TEXT_GROUP_CSPCA``) and compute ``M.auroc(labels, scores)``. Is "label-free"
       text really free of label information?
    """
    raise NotImplementedError("P2.6")


# --------------------------------------------------------------------------- P2.7 VQA


def part7_vqa() -> dict:
    """Part 7: score free-text answers with fixed rules (no LLM judge).

    FIRST, on paper, predict the outcome (correct / incorrect / abstain / invalid)
    of every row of ``VQA_CASES``, and whether it contains an unsupported finding.
    THEN for each ``(question, response, reference)`` call
    ``V.score_response(response, question, reference)`` and print the outcome and
    ``unsupported_findings``. Finish with ``V.summarize(scored)`` and print
    ``accuracy_all`` and ``accuracy_answered``.
    Which rows did the rules get "wrong" compared with what a human would say?
    """
    raise NotImplementedError("P2.7")


# --------------------------------------------------------------------------- P2.8 external lock


def part8_external_lock(lock_dir: Path) -> dict:
    """Part 8: the external test set is locked before anyone looks at it.

    ``dev, s_dev, ext, s_ext = toy_cohorts()`` gives a toy development cohort and a
    toy external cohort (``C.Cohort``) with made-up scores. Use
    ``experiment_id="toy-e1"``, ``model_ref="toy-model@1"`` and
    ``preprocessing_version="toy-v1"`` throughout.
    1) Choose the threshold on DEVELOPMENT data:
       ``thr = M.threshold_for_sensitivity(np.array(dev.labels), s_dev, 0.9)``.
    2) Try ``C.require_external_lock(lock_dir, ..., threshold=thr, cohort=ext)``
       before locking. Catch ``C.ProtocolError`` and print its message.
    3) ``C.lock_external_protocol(lock_dir, ...)``, then ``require_external_lock``
       again, and evaluate the external cohort ONCE at the locked threshold.
    4) "Peek": choose a new threshold on the external cohort and call
       ``require_external_lock`` with it. What happens? Try to lock again, too.
    5) Flip one external label (``replace(ext, labels=...)``) and call
       ``require_external_lock``. Compare ``ext.content_hash()`` before and after.
    """
    raise NotImplementedError("P2.8")


# --------------------------------------------------------------------------- P2.9 CNN baseline


def part9_cnn_shapes() -> dict | None:
    """Part 9: look inside the E1 baseline model (no training, no real data).

    a) ``from prostate_vlm.models.cnn3d import build_model, embed, n_parameters``
       (inside the function, so the rest of the file runs without PyTorch/MONAI).
    b) ``torch.manual_seed(0)``; ``model = build_model("resnet18_3d", in_channels=3).eval()``.
    c) ``x = torch.randn(2, 3, 24, 128, 128)``: two RANDOM "exams". Print the shapes of
       ``model(x)`` (under ``torch.no_grad()``) and of ``embed(model, x)``, and
       ``n_parameters(model)``. Explain each dimension of each shape.
    """
    raise NotImplementedError("P2.9")


# --------------------------------------------------------------------------- main


def main() -> None:
    ap = argparse.ArgumentParser(description="Exercise P2: baselines and fair evaluation")
    ap.add_argument("--out", type=Path, default=Path("outputs/onboarding/phase3"))
    ap.add_argument("--skip-cnn", action="store_true", help="skip part 9 (needs torch + MONAI)")
    args = ap.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    print("[data] all data below are synthetic; no patient data, no real model outputs")

    with tempfile.TemporaryDirectory() as tmp:
        steps = [
            ("P2.1", part1_by_hand_vs_library),
            ("P2.2", lambda: part2_prevalence(args.out)),
            ("P2.3", part3_bootstrap),
            ("P2.4", part4_linear_probe),
            ("P2.5", part5_zero_shot),
            ("P2.6", part6_retrieval),
            ("P2.7", part7_vqa),
            ("P2.8", lambda: part8_external_lock(Path(tmp))),
        ]
        if not args.skip_cnn:
            steps.append(("P2.9", part9_cnn_shapes))
        for name, step in steps:
            try:
                step()
                print(f"[{name}] done")
            except NotImplementedError:
                print(f"[{name}] TODO - not implemented yet")


if __name__ == "__main__":
    main()
