# Module 14: Baselines and Fair Evaluation (Phase 3)

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 7: Project-specific training | 5 hours | [Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md), [Module 11](MODULE_11_EVALUATION_METRICS.md) | P2 (and I6, A4, A5) |

---

## 1. What are we learning?

Module 11 taught you the metrics: AUROC, AUPRC, sensitivity, Recall@K and the rest. This module is about using them **fairly** in Phase 3 of the project, where we compare models with each other. It covers eight ideas:

| # | Idea | One-line version |
|---|---|---|
| 1 | Baseline model | The simple method a new method must beat |
| 2 | Conventional CNN as a comparator | A vision-language model (VLM) is only interesting if it beats a plain supervised CNN |
| 3 | Frozen encoders and linear probes | Keep a model's weights fixed, and fit only a tiny classifier on its outputs |
| 4 | Zero-shot classification | Classify by comparing an image with text prompts, with no training at all |
| 5 | VQA vs classification | Free-text answers need parsing, and some answers are neither right nor wrong |
| 6 | External validation | Test once, on another hospital's data, with everything locked in advance |
| 7 | Prevalence and metrics | PPV and NPV change with prevalence; AUROC does not |
| 8 | Repeated texts and contrastive learning | When many patients share one sentence, CLIP's training signal breaks down |

Every idea comes with small numbers you can check by hand, and with the project code that implements it.

## 2. Why does it matter to Prostate-VLM?

Phase 3 builds the **evaluation framework** and the **first baselines** for both studies in the approved plan ([Module 10, section 4.2](MODULE_10_RESEARCH_METHODOLOGY.md#42-the-approved-research-plan); the full plan is in [PHASE_3_EXPERIMENT_PLAN.md](../PHASE_3_EXPERIMENT_PLAN.md)):

- **Study 1** benchmarks existing VLMs on prostate MRI. That means zero-shot scoring, linear probes on frozen encoders, and visual question answering (VQA).
- **Study 2** asks whether annotation-derived text helps an image encoder. Its first experiment, **E1**, is a plain supervised 3D CNN. Every later experiment (E2–E4) is compared against it.

Without fair evaluation, a model can look good for the wrong reasons: a prompt picked after seeing the test results, a threshold tuned on the external data, or a retrieval score that a model ignoring the image could also reach. This module shows you how each of these traps works and how the project's code blocks it.

## 3. Prerequisite knowledge

- Confusion matrix, sensitivity, specificity, PPV, AUROC, AUPRC, Recall@K ([Module 11](MODULE_11_EVALUATION_METRICS.md))
- Embeddings, cosine similarity, the InfoNCE loss and false negatives ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), sections 4 and 6.3)
- Train / validation / test, logistic regression ([Module 05](MODULE_05_MACHINE_LEARNING.md))
- What a CNN layer does ([Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md))
- Baselines, internal vs external validation, the three evaluation settings ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md), sections 4.4, 4.7, 4.8)
- Fractions and the exponential function `e^x`. No calculus.

## 4. Conceptual explanation

### 4.1 What is a baseline model?

**Intuition:** before you celebrate jumping 1.5 m, you need to know where the bar was. A baseline is the bar.

**Technical definition:** a **baseline** is a reference method evaluated on **exactly the same patients, labels and metrics** as the new method. A new method's result means something only as a *difference* from its baselines.

Baselines range from trivial to strong:

| Baseline | What it does | What it scores on a PI-CAI-like test set (28% csPCa) |
|---|---|---|
| Chance | Random scores | AUROC 0.5; AUPRC ≈ 0.28 |
| Majority class | Always says "no csPCa" | Accuracy 0.72, sensitivity 0, AUROC 0.5 |
| Clinical-only | Logistic regression on PSA density and gland volume | Unknown until measured. Clinical numbers alone often carry real signal |
| Supervised CNN (E1) | A 3D CNN trained directly on the csPCa labels | The bar a VLM must clear (section 4.2) |

**Worked example.** A student reports "our VLM gets 70% accuracy on PI-CAI". The majority baseline gets 72% (Module 11, section 4.4). The VLM is *worse* than a rule that never looks at the image. Without the baseline, 70% sounds fine.

**In Prostate-VLM:** every Phase 3 result is reported next to its baselines, on the same locked cohort. The cohort's content hash (section 5.1) proves that both numbers were computed on the same patients.

### 4.2 Why conventional CNNs are important comparators

**Intuition:** a VLM is a powerful, expensive tool with a language part. If a plain image model, trained only on yes/no labels, does just as well, the language part has not earned its place.

**Technical definition:** a **conventional supervised CNN** learns from (image, label) pairs only. It has no text input. It is the standard approach in medical image classification, and on PI-CAI it is the established reference: supervised CNN-based systems (for example nnU-Net-style models) are what the PI-CAI literature compares against. One published nnU-Net-style model trained on the 1,500 public PI-CAI cases reports a patient-level AUROC of about 0.89. That is a literature value, not a project result ([LITERATURE_REVIEW.md](../LITERATURE_REVIEW.md), section 9).

Three reasons the CNN is the comparison that matters most:

1. **It isolates the effect of language.** Study 2 compares E1 (labels only), E3 (structured labels) and E4 (text). If E4 does not beat E1 and E3 on the same data, the *language* added nothing ([Module 10, section 4.4](MODULE_10_RESEARCH_METHODOLOGY.md#44-baselines-and-ablations)).
2. **It is honest about what is easy.** If a frozen VLM encoder with a linear probe scores far below a CNN trained on the same patients, the VLM's features are not yet useful for this task. That is a real finding, not a failure.
3. **It catches broken pipelines.** If a simple CNN cannot learn anything either, the problem may be the data or the preprocessing, not the model.

**In Prostate-VLM:** experiment **E1** is a 3D ResNet-18 ([cnn3d.py](../../src/prostate_vlm/models/cnn3d.py)) that sees the whole cropped exam as a `[3, 24, 128, 128]` volume (channels T2W, HBV, ADC; 24 slices of 3 mm; 128 × 128 voxels of 1 mm) and outputs **one score per exam**. Because it is trained on the patient-level label, no single slice is given a label it may not have. Section 5.2 walks through how it is trained. The E1 results are still being checked and are deliberately not quoted here.

### 4.3 Frozen encoders and linear probes

**Intuition:** imagine judging how much a student learned in biology by giving them a single, simple quiz with no time to study. You are not teaching them anything new. You only check what is already in their head. A linear probe does that to an image encoder.

**Technical definition:**

- An **encoder** turns an image into an **embedding**, a list of numbers (for example 512).
- **Frozen** means its weights are **not changed**. We only run it forwards.
- A **linear probe** is a logistic regression fitted on those embeddings: `score = w · embedding + b`. With a 512-number embedding it learns 513 numbers. The encoder, with millions of weights, learns none.
- If the probe reaches a high AUROC, the information was already present in the embeddings in a simple (linear) form. If it fails, either the information is missing, or it is there but tangled in a way a straight line cannot separate.

**Worked example (by hand).** A 2-number embedding `(2.0, −1.0)`, probe weights `w = (1.5, 0.5)` and bias `b = −1`:

- `z = 1.5 × 2.0 + 0.5 × (−1.0) − 1 = 3.0 − 0.5 − 1 = 1.5`
- `probability = 1 / (1 + e^(−1.5)) = 1 / (1 + 0.223) = 0.818`

**Rules that keep a probe honest** (all built into `LinearProbe` in [probes.py](../../src/prostate_vlm/evaluation/probes.py)):

| Rule | Why | How the code does it |
|---|---|---|
| Scale features using the **training** split only | Statistics from val/test would leak information about them | `StandardScaler` is fitted on `x_train` |
| Choose the regularisation strength `C` on the **validation** split | Choosing it on test makes the test score optimistic | `fit(x_train, y_train, x_val, y_val)` tries every `C` in `c_grid` and keeps the best validation AUROC |
| Report the probe's test AUROC with a CI | A single number hides the uncertainty | `metrics.bootstrap` |
| Do not read `predict_proba` as a calibrated risk | `class_weight="balanced"` shifts the probabilities | Recalibrate on development data before Brier/ECE |

**In Prostate-VLM:** Study 1 probes the vision encoders of existing VLMs. Study 2 probes the encoders trained in E1–E4. The same probe code is used for all of them, so differences come from the embeddings, not from the probe. The E1 CNN can be probed too: `embed(model, x)` in `cnn3d.py` returns its 512-number pooled features.

### 4.4 Zero-shot classification

**Intuition:** you have never seen a photo of an okapi, but someone tells you "it looks like a zebra-striped giraffe". You can now recognise one with zero examples. A CLIP-style model does something similar with text prompts.

**Technical definition:** for a model with an image encoder and a text encoder that share one embedding space ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)):

1. Write one **prompt** per class, e.g. "an MRI of a prostate without clinically significant cancer" and "an MRI of a prostate with clinically significant cancer". Encode them to text embeddings.
2. Encode the image. Compute its **cosine similarity** with each prompt.
3. Multiply the similarities by a scale (the inverse temperature; CLIP models typically use about 100), and apply **softmax** to get one probability per class.

No labelled training example is used. That is what "zero-shot" means: zero training examples *for this task*. The labels are used only to evaluate.

**Worked example (by hand).** Image embedding `(0.8, 0.6)` (length 1). Prompt embeddings: "no csPCa" `(1, 0)` and "csPCa" `(0, 1)`.

- Cosine similarities: 0.8 (no csPCa) and 0.6 (csPCa).
- With scale 10: logits 8 and 6, so `P(csPCa) = e^6 / (e^8 + e^6) = 1 / (1 + e^2) = 0.119`.
- With scale 100: logits 80 and 60, so `P(csPCa) = 1 / (1 + e^20) ≈ 0.000000002`.

The scale changes the "probability" enormously, but not the **order** of patients: with two classes, `P(csPCa)` only depends on `(similarity to csPCa prompt − similarity to no-csPCa prompt)`. So the **AUROC is the same for any scale**, while the probabilities are not calibrated risks.

**Prompts are hyperparameters.** Different wordings of the same idea can give very different results. In exercise P2.5, three wordings give AUROCs from 0.68 to 0.91 on the *same* toy embeddings. Therefore:

- choose prompts (or a **prompt ensemble**: the average embedding of several wordings) on **development data only**;
- report **prompt sensitivity**: the AUROC of every wording you tried, and their range. Picking the best wording after looking at the test results is cherry-picking.

**In Prostate-VLM:** `zero_shot_scores` and `prompt_sensitivity` in [probes.py](../../src/prostate_vlm/evaluation/probes.py). Phase 1 found that the only published zero-shot results on prostate MRI were at or below chance ([Module 10, section 4.2](MODULE_10_RESEARCH_METHODOLOGY.md#42-the-approved-research-plan)), so a careful negative result is a real possibility.

### 4.5 How VQA differs from classification

**Intuition:** a multiple-choice test is easy to mark. An essay answer is not: you have to read it, decide what the student actually claimed, and notice when they said something true but unrelated, or something you cannot check.

**Technical definition:** in **visual question answering (VQA)** a generative VLM receives an image and a question, and **writes** an answer. A classifier outputs a number per class. A VQA model outputs free text, which must be turned into an answer before it can be scored. That creates outcomes a classifier never has:

| Outcome | Meaning | Example (question: "Is there a suspicious focal lesion?", reference "yes") |
|---|---|---|
| `correct` | One allowed answer, matching the reference | "Yes." |
| `incorrect` | One allowed answer, not matching | "No, the gland looks normal." |
| `abstain` | The model explicitly declines | "I cannot determine this from a single slice." |
| `invalid` | No single allowed answer can be found | "", "A banana.", "It could be yes or no." |
| *unsupported finding* (a flag, counted separately) | The answer asserts something the reference data cannot verify | "Yes, with extraprostatic extension." Extraprostatic extension is not annotated in our datasets |

**Worked example.** 10 questions: 5 correct, 2 incorrect, 2 abstain, 1 invalid.

- Accuracy over **all** questions: 5 / 10 = **0.50** (abstain and invalid count as not correct).
- Accuracy over **answered** questions: 5 / (5 + 2) = **0.71**.

Both numbers are reported, together with the abstain and invalid rates. A model that abstains on every hard case can look excellent on "answered" accuracy alone.

**Why the project scores with fixed rules, not with an LLM judge.** An "LLM judge" is a second language model asked to decide whether an answer is right. The project does not rely on one, because a judge is itself a model: it can be wrong, it can change when its version changes, and its mistakes are hard to audit. Rules are reproducible: the same answer always gets the same score, and you can read exactly why. Rules have their own blind spots, which exercise P2.7 makes you find. The current rules read the answer from the **first sentence** (so in "Yes. There is no extraprostatic extension." the answer is "yes"), and an abstain phrase only counts if it comes **before** the answer ("Yes - unclear margins." is a "yes"; "Unclear, possibly ADC." is an abstention). One blind spot remains: the unsupported-finding check looks for words, not meaning, so "There is **no** extraprostatic extension" is still flagged as an unsupported finding. The rules are written **before** any model output is seen, and a sample of scored answers is checked by a person.

**Fairness rules specific to VQA in this project:**

- The question, its allowed answers and the source of the reference answer are fixed in advance (`Question` in [vqa.py](../../src/prostate_vlm/evaluation/vqa.py)).
- For patient-level detection, the image slices shown to the model are chosen **without** the lesion mask, by a fixed, label-independent rule. Showing the slice where the lesion is largest would give away the answer ([Module 10, section 4.8](MODULE_10_RESEARCH_METHODOLOGY.md#48-three-evaluation-settings-never-mix-them)).
- Controls: the question **without** the image (a text-only control) and with an image from **another** patient (shuffled image). If the model scores the same, it is not using the image.
- Prompt sensitivity applies here too: several phrasings of each question are tested and all are reported.

### 4.6 Why external validation is important

**Intuition:** practising with last year's exam papers and then sitting the same papers tells you little. A new paper, set by a different teacher, tells you whether you actually learned the subject.

**Technical definition:** **external validation** tests a finished model on data from a different source: another hospital, other scanners, another patient population, often a different reference standard. Models usually perform worse there, and that drop is the honest measure of how well they generalise ([Module 10, section 4.7](MODULE_10_RESEARCH_METHODOLOGY.md#47-internal-vs-external-validation)).

**How different our external data are:**

| | PI-CAI (development) | Prostate-MRI-US-Biopsy (external) |
|---|---|---|
| Where | 3 Dutch centres | UCLA, USA |
| Scanners | Siemens and Philips; 2D T2W | Mostly Siemens 3 T; mostly 3D T2W |
| Who | Includes MRI-negative men who were never biopsied | Every patient was biopsied |
| Reference standard | Biopsy or prostatectomy; 468 MRI-negative exams labelled negative without histopathology | Systematic + fusion biopsy within 180 days of the MRI |
| csPCa prevalence | about 28% | about 51% |

**A locked protocol.** The external test is worth something only if nothing about the model was adjusted after looking at it. Before any external result exists, the project writes a **lock** that fixes:

- the model (name and checkpoint);
- the decision threshold, chosen on development data;
- the preprocessing version;
- the external cohort, identified by its content hash.

The evaluation code refuses to run without a matching lock. Locks are write-once: you cannot quietly replace one after seeing the results. The external data are **never** used for training, model selection, threshold choice, prompt choice or calibration.

**In Prostate-VLM:** `lock_external_protocol` and `require_external_lock` in [cohorts.py](../../src/prostate_vlm/evaluation/cohorts.py) raise a `ProtocolError` when the lock is missing, when anything differs from it (e.g. a re-tuned threshold), or when the cohort itself has changed. Exercise P2.8 makes you trigger each of these errors on purpose.

### 4.7 Why prevalence affects evaluation metrics

**Intuition:** a smoke alarm that is 80% reliable is mostly crying wolf in a house where fires are rare, and is usually right in a building that is actually on fire. The alarm is the same; the situation is different.

**Technical definition:** **prevalence** is the fraction of patients in the tested group who have the condition. Some metrics depend on it; others do not.

| Metric | Computed from | Changes with prevalence? |
|---|---|---|
| Sensitivity | csPCa patients only | No |
| Specificity | non-csPCa patients only | No |
| AUROC | Pairs of one csPCa and one non-csPCa patient | No |
| PPV (precision) | Everyone the test calls positive, a **mix** of both groups | **Yes**: rises with prevalence |
| NPV | Everyone the test calls negative, a mix | **Yes**: falls with prevalence |
| AUPRC | Precision at every recall level | **Yes**: its chance level **equals** the prevalence |
| Accuracy | Everyone | Yes, it leans towards whichever group is bigger |

**Worked example (by hand).** A test with sensitivity = specificity = 0.8, used on 1,000 people.

*At 10% prevalence:* 100 have csPCa, 900 do not.

- True positives = 0.8 × 100 = 80; false negatives = 20.
- True negatives = 0.8 × 900 = 720; false positives = 180.
- **PPV** = 80 / (80 + 180) = **0.308**. Most positive results are false alarms.
- **NPV** = 720 / (720 + 20) = **0.973**.

*At 50% prevalence:* 500 and 500.

- TP = 400, FN = 100, TN = 400, FP = 100.
- **PPV** = 400 / 500 = **0.80**; **NPV** = 400 / 500 = **0.80**.

The same test, with the same sensitivity and specificity, has a PPV of 0.31 in one group and 0.80 in the other. At the project's two prevalences (Bayes' rule, `ppv_npv_at_prevalence`):

| Prevalence | PPV | NPV |
|---|---|---|
| 28% (PI-CAI development) | 0.609 | 0.911 |
| 51% (external primary cohort) | 0.806 | 0.794 |

**Consequences for Prostate-VLM:**

- **Never compare PPV, NPV or AUPRC across cohorts with different prevalence** as if they measured model quality. A model can look "better" on the external set purely because more of its patients have csPCa. `threshold_metrics(..., reference_prevalence=0.51)` also reports what PPV and NPV *would be* at another prevalence, so like can be compared with like.
- **AUPRC's chance level is the prevalence**: 0.28 on PI-CAI, 0.51 on the external set. An AUPRC of 0.55 is well above chance on PI-CAI and barely above chance externally.
- **AUROC does not depend on prevalence**, but external AUROC can still differ, because the *kind* of patients differs (every external patient was biopsied, scanners differ). That is a change in case mix, not in prevalence.

### 4.8 Why repeated text descriptions cause problems for contrastive learning

**Intuition:** imagine a class photo game. Each student gets a card with a description of their photo and must pick their own photo out of the pile; every other photo counts as "wrong". Now give 22 of the 32 students the identical card "a student with brown hair". For those 22, the "right" answer is one specific photo, but 21 other photos match the card just as well, and the game marks them wrong. The game is now punishing correct matches.

**Technical definition.** CLIP-style training ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), sections 4.5–4.6) uses the **InfoNCE** loss: in a batch of N image–text pairs, each image's own text is the one correct answer, and the other N − 1 texts are treated as **negatives**. This assumes every text in the batch is different. When two patients have the **identical** text, the "negative" is in fact a perfect match: a **false negative** ([Module 08, section 6.3](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md#63-false-negatives-in-a-batch)).

**How bad is it with our text? (measured, aggregate numbers)**

When the annotation-derived text for the 1,500 PI-CAI exams is made **label-free** (no csPCa, ISUP or PI-RADS) and **without clinical numbers** (no PSA, volume or age), it collapses to only **4 distinct texts**. They differ only in "*N* lesion(s) listed on MRI":

| Text (after the shared first sentence) | Exams | csPCa rate |
|---|---|---|
| "1 lesion(s) listed on MRI." | 1,095 | 25% |
| "2 lesion(s) listed on MRI." | 330 | 36% |
| "3 lesion(s) listed on MRI." | 67 | 49% |
| "4 lesion(s) listed on MRI." | 8 | 38% |

The **radiology-only** variant (only what the radiologist reported, e.g. PI-RADS scores) has **73 distinct texts** for the same 1,500 exams. On the external dataset the corresponding numbers are 15 and 68. Source: [ANNOTATION_TEXT_ANALYSIS.md](../ANNOTATION_TEXT_ANALYSIS.md).

**Three consequences, with numbers:**

1. **False negatives everywhere.** 1,095 / 1,500 = 73% of exams share text 1. In a random batch of 32, an exam with text 1 has on average 31 × 0.73 ≈ **23 batch-mates with the identical text**, all treated as "wrong". Over all pairs, about 0.73² + 0.22² + 0.045² + 0.005² ≈ **58%** of pairs in a batch share the same text.
2. **An impossible target.** Identical texts get identical text embeddings, because the text encoder is a fixed function. The loss asks the model to score a patient's own copy of "1 lesion(s) listed on MRI." higher than another patient's identical copy. No model can do that, so training fights its own target.
3. **Retrieval looks good for free.** If every image simply returns the most common text, it is "correct" for **73%** of exams: Recall@1 = 0.73 from a model that never looks at the image. With unique texts, the same trick would score 1/N. So retrieval on these texts must be reported with its chance level and the number of distinct texts, and treated as a pipeline check, not as evidence of understanding. `retrieval_recall_at_k` counts **every** text with the same key as correct (multi-positive), and reports an approximate chance level.

There is a fourth, subtler point: the csPCa rates in the table differ (25% to 49%), so even "label-free" text carries a **weak label signal**. In exercise P2.6, scoring patients only by their text group gives an AUROC of about 0.56 on toy data with these rates.

**Alternatives being investigated (not yet shown to work in this project):**

| Approach | Idea |
|---|---|
| **Multi-positive contrastive loss** | Every item in the batch with the same text key counts as a correct match (soft targets, [Module 08, section 6.3](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md#63-false-negatives-in-a-batch)) |
| **Supervised contrastive learning (SupCon)** | All items with the same *label* are positives, all others negatives (Khosla et al., 2020) |
| **Structured-label supervision** | Skip the sentences and use the fields directly as prediction targets. This is experiment E3, and comparing it with E4 tests whether the *language* adds anything |

None of these has been run on our data yet. Contrastive training belongs to Phase 4, which starts only after the project lead's review.

## 5. Technical explanation

### 5.1 The evaluation package

Phase 3 added `src/prostate_vlm/evaluation/`. Every function below is tested on synthetic numbers in [tests/test_evaluation.py](../../tests/test_evaluation.py), which is also a good place to see working usage.

| File | Main functions | What they are for |
|---|---|---|
| [metrics.py](../../src/prostate_vlm/evaluation/metrics.py) | `auroc`, `auprc`, `threshold_metrics`, `ppv_npv_at_prevalence`, `threshold_for_sensitivity`, `threshold_youden`, `calibration_curve`, `bootstrap`, `paired_bootstrap_difference`, `delong_test`, `classification_report` | Patient-level metrics, thresholds chosen on development data, calibration, confidence intervals, comparing two models |
| [probes.py](../../src/prostate_vlm/evaluation/probes.py) | `LinearProbe`, `zero_shot_scores`, `prompt_sensitivity`, `retrieval_recall_at_k` | Frozen-encoder evaluation from pre-computed embeddings |
| [vqa.py](../../src/prostate_vlm/evaluation/vqa.py) | `Question`, `parse_answer`, `score_response`, `summarize` | Rule-based VQA scoring with abstain / invalid / unsupported |
| [cohorts.py](../../src/prostate_vlm/evaluation/cohorts.py) | `Cohort`, `content_hash`, `check_same_cohort`, `lock_external_protocol`, `require_external_lock`, `ProtocolError` | Locked evaluation cohorts and the external-evaluation lock |
| [lesion.py](../../src/prostate_vlm/evaluation/lesion.py) | `ExamDetections`, `froc` | Lesion-level detection metrics (refuses patient-level inputs) |

**Cohort hashes.** A `Cohort` lists its exams and labels. Its `content_hash()` is a fingerprint of that list: change one label or one exam and the hash changes. Every result records the hash of the cohort it was computed on, and `check_same_cohort` refuses to compare results from different cohorts.

### 5.2 The E1 baseline, step by step

The training code is in [training/baseline.py](../../src/prostate_vlm/training/baseline.py) and the settings in [configs/baseline_cnn3d.yaml](../../configs/baseline_cnn3d.yaml).

1. **Train** the 3D ResNet-18 (random initial weights) on the training cohort with a weighted loss (`pos_weight` = negatives / positives, because only about 28% are positive) and simple label-preserving augmentation (left-right flip, small shifts, intensity changes, noise).
2. After each epoch, compute **AUROC on the validation cohort**, and keep the best epoch. This is the only model selection.
3. **On validation only:** fit Platt scaling (a 1-D logistic regression that turns scores into calibrated probabilities), and choose the **threshold** that reaches sensitivity ≥ 0.9.
4. **Apply** model, calibration and threshold, unchanged, to the test cohort, **once**.
5. External cohorts are never touched by this script. They are evaluated separately, behind a lock.

Two small engineering details you may notice in `cnn3d.py`. First, the first convolution does not shrink the coarse slice axis (24 slices of 3 mm). Second, the pooling layers are written as reshape-and-average so that the same seed gives the same result on a GPU.

### 5.3 Comparing two models on the same patients

When two models are tested on the **same** patients, their errors are correlated, and the comparison must use that:

- `delong_test(y, score_a, score_b)`: the classic test for two correlated AUROCs (DeLong et al., 1988).
- `paired_bootstrap_difference(M.auroc, y, a, b)`: resamples patients and computes the AUROC difference on the *same* resample each time, giving a CI for the difference.

Overlapping individual CIs do **not** prove two models are equal, and a difference of 0.01 AUROC on a few hundred patients is usually within noise.

### 5.4 What every Phase 3 result must record

Following the project's reproducibility rules ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)): experiment ID, Git commit, model and checkpoint, dataset and preprocessing version, cohort name **and hash**, configuration, seed, hardware, training and inference time, metrics **with 95% CIs**, prevalence, unit of analysis (patient), where the threshold came from, and known limitations. Patient-level outputs stay on the local machine. Only aggregate results are committed.

## 6. Real project example

**The locked evaluation cohorts (aggregate counts; Phase 3, version 1):**

| Cohort | Role | Patients | csPCa | Prevalence |
|---|---|---|---|---|
| PI-CAI research split: train | development | 883 (895 exams) | 253 exams | 28% |
| PI-CAI research split: validation | development | 148 | 42 | 28% |
| PI-CAI research split: test | development (held out) | 444 | 126 | 28% |
| Prostate-MRI-US-Biopsy, primary | external test | 750 | 382 | 51% |
| Prostate-MRI-US-Biopsy, secondary | external test (robustness) | 793 | 413 | 52% |

Notes on how these were built:

- **One PI-CAI exam was excluded** before any experiment: the automatic crop missed the prostate, because the AI gland mask used for cropping outlined bowel instead. It was not re-centred by hand, and lesion annotations were never used to place crops.
- **The external primary cohort** contains one exam per patient with **usable** T2W, HBV and ADC and an unambiguous biopsy label within 180 days. Usability was decided only from image-quality measurements (for example, whether the ADC map covers enough of the image and has plausible values inside the gland), never from labels or model outputs. Phase 2 counted 764 patients before these checks; 750 remain. The **secondary** cohort keeps exams with missing or poor sequences, for robustness experiments.
- The PI-CAI **official challenge folds** are also supported, as a separate protocol. Results from the two protocols are kept apart, and project numbers are not claimed to be equivalent to the challenge leaderboard.

**How an E1 result will be read.** Suppose E1 reports a test AUROC with a 95% CI. A Study 1 VLM, probed on the same 444 test patients (same cohort hash), is then compared with it using `delong_test` or `paired_bootstrap_difference`. PPV and NPV are reported at the cohort's own prevalence and, for the external comparison, at 51% (`reference_prevalence: 0.51` in the config). E1's actual numbers are being finalised and are recorded in [BASELINE_MODELS.md](../BASELINE_MODELS.md). They are intentionally not quoted in this module. The full rules are in [EVALUATION_PROTOCOL.md](../EVALUATION_PROTOCOL.md), and how the external cohorts were built and checked is in [EXTERNAL_COHORT_VALIDATION.md](../EXTERNAL_COHORT_VALIDATION.md).

## 7. Visual explanation

```mermaid
flowchart TD
    DEV["PI-CAI development data<br/>(train + validation)"] --> TRAIN["Train model / fit probe<br/>(train split)"]
    TRAIN --> SEL["Choose epoch, C, prompts,<br/>calibration, threshold<br/>(validation split only)"]
    SEL --> TEST["Internal test, once<br/>(PI-CAI test cohort, 28% csPCa)"]
    SEL --> LOCK["Write external lock:<br/>model, threshold, preprocessing,<br/>cohort hash"]
    LOCK --> EXT["External test, once<br/>(750 patients, 51% csPCa)"]
    EXT -. "never feeds back into" .-> SEL
```

*Caption: every choice is made on development data. The external test runs only behind a lock, and nothing learned from it may change the model.*

```mermaid
flowchart LR
    Q["Free-text answer"] --> E{"Empty?"}
    E -->|yes| INV["invalid"]
    E -->|no| A{"Abstain phrase before<br/>the first answer word,<br/>or no answer at all?"}
    A -->|yes| ABS["abstain"]
    A -->|no| P{"Exactly one allowed answer<br/>(first sentence, else<br/>whole response)?"}
    P -->|no| INV2["invalid"]
    P -->|yes| M{"Matches reference?"}
    M -->|yes| COR["correct"]
    M -->|no| INC["incorrect"]
    Q --> U["Separately: flag unsupported findings"]
```

*Caption: the VQA scoring rules. Every answer gets exactly one outcome; unsupported findings are counted on top.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Our VLM scored AUROC 0.70, so it works." | Compared with what? Report chance, the majority class and the supervised CNN on the same cohort. |
| "A linear probe trains the VLM." | The encoder is frozen. Only the small logistic regression on top is fitted. |
| "Zero-shot means the model never saw medical images." | It means no labelled examples *for this task* were used. The model may have seen many medical images during pretraining, possibly even this dataset. |
| "Zero-shot probabilities are risks." | They depend on the temperature and are not calibrated. AUROC is unaffected; the probabilities are not meaningful on their own. |
| "We tried 10 prompts; we report the best one." | That is selection on the test set. Choose on development data, and report all prompts and their range. |
| "Abstaining is safe, so it should not count against the model." | Report both: accuracy over all questions (abstain = not correct) and over answered ones, plus the abstain rate. |
| "An LLM can grade the answers for us." | A judge model can be wrong and changes with its version. The project uses fixed, auditable rules, checked by a person on a sample. |
| "The external AUROC dropped, so the model is broken." | Some drop is normal and expected. The size of the drop is the finding. Also check how the populations differ. |
| "PPV is higher externally, so the model generalises better." | Prevalence is 51% externally vs 28% on PI-CAI. Compare PPV at the same prevalence. |
| "Recall@1 of 0.73 on annotation-derived text is excellent." | A model ignoring the image gets 0.73 by always returning the most common of the 4 texts. |
| "Label-free text cannot leak the label." | The 4 texts have different csPCa rates (25–49%). Even the lesion count carries a weak label signal. |

## 9. Hands-on exercise

**P2 — Baselines and fair evaluation** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md#p2--baselines-and-fair-evaluation): nine short parts on synthetic data that use the real `prostate_vlm.evaluation` package. Metrics by hand vs the library, PPV vs prevalence, bootstrap CIs, a linear probe, zero-shot prompts, retrieval with 4 shared texts, VQA scoring, the external lock, and the shapes inside the E1 CNN.

**In-module activity (30 min, no computer):**

1. Redo the 1,000-person table of section 4.7 at 28% and at 51% prevalence. Check your PPV and NPV against the table.
2. Using section 4.8: in a batch of 16 PI-CAI exams with label-free text, how many batch-mates with the identical text does an exam with text 1 have on average? (Answer: 15 × 0.73 ≈ 11.)
3. Score these answers to "Which MRI sequence is shown? (t2w / adc / dwi)" with reference `adc`: "ADC.", "apparent diffusion coefficient map", "Not sure.", "T2W and DWI", "Unclear, possibly ADC.", "ADC. It is unclear whether there is a lesion." Then check your answers with `score_response`, as in exercise P2.7.

## 10. Knowledge check

Quick self-check:

1. Why must a VLM be compared with a supervised CNN trained on the same patients, and not only with chance?
2. A test has sensitivity 0.9 and specificity 0.9. What is its PPV at 10% prevalence?
3. Why does Recall@1 on label-free annotation text need a chance level next to it?

Full set: [Knowledge checks → Module 14](KNOWLEDGE_CHECKS.md#module-14)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [CLIP paper (arXiv 2103.00020)](https://arxiv.org/abs/2103.00020) | Section 3.1 (zero-shot transfer and prompt engineering) and the linear-probe evaluation |
| [Supervised Contrastive Learning (Khosla et al., arXiv 2004.11362)](https://arxiv.org/abs/2004.11362) | The SupCon loss: several positives per anchor. Read the abstract and the introduction |
| [MedCLIP (arXiv 2210.10163)](https://arxiv.org/abs/2210.10163) | Handling false negatives in medical image–text learning |
| [ANNOTATION_TEXT_ANALYSIS.md](../ANNOTATION_TEXT_ANALYSIS.md) | The project's measured analysis of the annotation-derived text |
| [Roberts et al., 2021 (*Nature Machine Intelligence*)](https://www.nature.com/articles/s42256-021-00307-0) | How missing baselines and missing external validation mislead medical AI studies |
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | Classification thresholds, precision and recall, with interactive examples |
| [CLAIM 2024](https://pubs.rsna.org/doi/10.1148/ryai.240300) | What a medical imaging AI paper must report about its test sets and baselines |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Name four baselines for csPCa classification and say what each one rules out.
- [ ] Explain why the supervised CNN (E1) is the key comparator for VLMs and for Study 2.
- [ ] Explain "frozen encoder" and "linear probe", and compute a probe's output by hand for a 2-number embedding.
- [ ] Do zero-shot scoring by hand for two prompts, and explain why the temperature does not change AUROC.
- [ ] List the VQA outcomes and compute both VQA accuracies from counts.
- [ ] List what an external lock fixes, and explain why the external set is never used for tuning.
- [ ] Compute PPV and NPV at two prevalences with the 1,000-person table.
- [ ] Explain, with the numbers 4 texts / 73% / 0.73, why repeated texts break plain contrastive learning and retrieval, and name three alternatives being investigated.
- [ ] Complete exercise P2.

---

← Previous: [Module 13 — Reproducible Experiments](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 15 — Validation, Uncertainty and Honest Results](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) →

<!-- Maintainers: numbers in sections 4.6-4.8 and 6 are aggregate project facts (outputs/reports/eval_cohorts_v1.json and annotation_text_analysis.json, 2026-12-21). Re-check them when the cohorts or the text generator change. Do not add E1 results until they are final. -->
