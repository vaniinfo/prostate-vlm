# Module 11: Evaluation Metrics

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 6: Medical AI research | 5 hours | [Module 05](MODULE_05_MACHINE_LEARNING.md), [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md) | I6, A4 |

---

## 1. What are we learning?

This module covers how to measure whether a model is any good, and how to pick the measurement that answers *your* question. We cover:

| Group | Metrics |
|---|---|
| Classification (yes/no) | Confusion matrix, accuracy, precision, recall = sensitivity, specificity, F1 |
| Multi-class | Macro-F1 (vs weighted F1 and accuracy) |
| Ranking / threshold-free | AUROC, AUPRC |
| Segmentation | Dice, IoU |
| Retrieval | Recall@K |

We also cover unit of analysis, threshold selection, confidence intervals and calibration.

## 2. Why does it matter to Prostate-VLM?

Every research question in [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md) ends in a number. Each track uses different metrics:

- **Track A** compares existing VLMs on classification (AUROC), retrieval (Recall@K), VQA (accuracy) and localisation (Dice/IoU).
- **Track B** evaluates the prostate-specific CLIP on retrieval (Recall@K) and on downstream classification of clinically significant prostate cancer (csPCa) (AUROC with a linear probe).

Choosing the wrong metric can make a useless model look excellent. This happens especially often with **imbalanced** medical data, where most patients do *not* have csPCa.

## 3. Prerequisite knowledge

- Classification, labels and predictions; train/validation/test ([Module 05](MODULE_05_MACHINE_LEARNING.md))
- Embeddings and cosine similarity ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md))
- Confidence intervals and the bootstrap, basic idea ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md))
- Fractions and percentages: no calculus needed

## 4. Conceptual explanation

### 4.1 The shared example

Throughout Sections 4.2–4.4 we use **one** imaginary test set of **100 patients**:
- **28 have csPCa** (positive) and **72 do not** (negative). Prevalence is 28%, similar to PI-CAI's 425/1,500 ≈ 28%.
- A model outputs a probability for each patient. We call a patient positive if the probability is ≥ 0.5.

### 4.2 The confusion matrix

**Intuition:** A confusion matrix is a scoreboard of the four ways a yes/no prediction can turn out.

**Technical definition:** For binary classification it is a 2×2 table counting:
- **true positives (TP)**: predicted positive, actually positive;
- **false negatives (FN)**: predicted negative, actually positive (missed cancer);
- **false positives (FP)**: predicted positive, actually negative (false alarm);
- **true negatives (TN)**: predicted negative, actually negative.

|  | Predicted csPCa | Predicted no csPCa | Total |
|---|---|---|---|
| **Actually csPCa** | **TP = 21** | **FN = 7** | 28 |
| **Actually no csPCa** | **FP = 12** | **TN = 60** | 72 |
| **Total** | 33 | 67 | 100 |

**In Prostate-VLM:** an FN is a missed clinically significant cancer. An FP could mean an unnecessary biopsy. They have very different costs, which is why one number is never enough.

### 4.3 Metrics from the confusion matrix

| Metric | Formula | Shared example | Plain meaning |
|---|---|---|---|
| **Accuracy** | (TP + TN) / all | (21 + 60) / 100 = **0.81** | Fraction of all patients classified correctly |
| **Precision** (positive predictive value, PPV) | TP / (TP + FP) | 21 / 33 = **0.636** | Of patients flagged positive, how many really are |
| **Recall** = **Sensitivity** (true positive rate, TPR) | TP / (TP + FN) | 21 / 28 = **0.750** | Of real csPCa patients, how many we caught |
| **Specificity** (true negative rate) | TN / (TN + FP) | 60 / 72 = **0.833** | Of patients without csPCa, how many we correctly cleared |
| **False positive rate** (FPR) | FP / (FP + TN) = 1 − specificity | 12 / 72 = **0.167** | Of patients without csPCa, how many we falsely flagged |
| **F1** | 2 × precision × recall / (precision + recall) | 2 × 0.636 × 0.750 / 1.386 = **0.689** | Single summary that is low if *either* precision or recall is low |

F1 is the *harmonic mean* of precision and recall. Unlike a simple average, it is dragged down by whichever of the two is lower.

Verified with scikit-learn:

```python
import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, precision_score, recall_score

y_true = np.array([1] * 28 + [0] * 72)                      # 28 csPCa, 72 without
y_pred = np.array([1] * 21 + [0] * 7 + [1] * 12 + [0] * 60)  # TP 21, FN 7, FP 12, TN 60

print(confusion_matrix(y_true, y_pred, labels=[1, 0]))
print("accuracy   ", accuracy_score(y_true, y_pred))
print("precision  ", round(precision_score(y_true, y_pred), 3))
print("recall     ", recall_score(y_true, y_pred))
print("specificity", round(recall_score(y_true, y_pred, pos_label=0), 3))
print("F1         ", round(f1_score(y_true, y_pred), 3))
```

```text
[[21  7]
 [12 60]]
accuracy    0.81
precision   0.636
recall      0.75
specificity 0.833
F1          0.689
```

Specificity is simply recall computed for the negative class (`pos_label=0`).

### 4.4 The accuracy trap

Now take a "model" that **always says no csPCa**:

|  | Predicted csPCa | Predicted no csPCa |
|---|---|---|
| Actually csPCa | TP = 0 | FN = 28 |
| Actually no csPCa | FP = 0 | TN = 72 |

- Accuracy = 72 / 100 = **0.72**
- Sensitivity = 0 / 28 = **0**

This model misses **every** cancer, yet its accuracy (72%) is not far below our real model's (81%). **On imbalanced data, accuracy mostly measures the majority class.** Always report sensitivity and specificity, or threshold-free metrics such as AUROC and AUPRC, and compare against the majority-class baseline.

### 4.5 Macro-F1 for more than two classes

**Intuition:** If a class has few examples, plain accuracy barely notices when the model gets it wrong. Macro-F1 gives every class an equal vote.

**Technical definition:**
- Compute F1 for each class separately (treating it as "positive" and everything else as "negative").
- **Macro-F1** is their unweighted average.
- **Weighted F1** averages the per-class F1s weighted by class size, so large classes dominate again.

**Example:** 100 patients grouped into three PI-RADS-like suspicion groups: low (50), intermediate (30), high (20).

| Actual \ Predicted | Low | Intermediate | High |
|---|---|---|---|
| **Low (50)** | 45 | 5 | 0 |
| **Intermediate (30)** | 6 | 18 | 6 |
| **High (20)** | 0 | 8 | 12 |

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Low | 45 / 51 = 0.882 | 45 / 50 = 0.900 | 0.891 |
| Intermediate | 18 / 31 = 0.581 | 18 / 30 = 0.600 | 0.590 |
| High | 12 / 18 = 0.667 | 12 / 20 = 0.600 | 0.632 |

- Accuracy = (45 + 18 + 12) / 100 = **0.75**
- Weighted F1 = **0.749**
- **Macro-F1 = (0.891 + 0.590 + 0.632) / 3 = 0.704**

Macro-F1 is lowest because it exposes the weaker performance on the smaller, clinically more important classes.

### 4.6 AUROC: performance across all thresholds

**Intuition:** Line the patients up from "most suspicious" to "least suspicious" according to the model. AUROC asks: *if I pick one random patient with csPCa and one without, how often does the model rank the csPCa patient higher?*

**Technical definition:**
- The **receiver operating characteristic (ROC) curve** plots sensitivity (TPR, y-axis) against FPR (x-axis) as the decision threshold sweeps from high to low.
- **AUROC** is the area under that curve, between 0 and 1.
- It equals the probability that a randomly chosen positive gets a higher score than a randomly chosen negative.
- Interpretation: **0.5 = chance**, **1.0 = perfect ranking**, below 0.5 = worse than chance.

**Small example:** 10 patients, 4 with csPCa (marked ●) and 6 without (○), sorted by model score:

| Rank | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Score | 0.95 | 0.85 | 0.80 | 0.70 | 0.55 | 0.45 | 0.40 | 0.30 | 0.20 | 0.10 |
| Truth | ● | ● | ○ | ● | ○ | ○ | ● | ○ | ○ | ○ |

**Pair counting:** there are 4 × 6 = 24 (positive, negative) pairs. Count how many pairs have the positive ranked above the negative:
- The positive at 0.95 beats all 6 negatives.
- The positive at 0.85 beats all 6.
- The positive at 0.70 beats 5 (all except the negative at 0.80).
- The positive at 0.40 beats 3 (0.30, 0.20, 0.10).

Total = 6 + 6 + 5 + 3 = 20, so **AUROC = 20 / 24 = 0.833**.

**Threshold sweep** (each row is one point on the ROC curve):

| Threshold ("positive if score ≥ …") | TPR (sensitivity) | FPR (1 − specificity) |
|---|---|---|
| above 0.95 | 0.00 | 0.000 |
| 0.95 | 0.25 | 0.000 |
| 0.85 | 0.50 | 0.000 |
| 0.80 | 0.50 | 0.167 |
| 0.70 | 0.75 | 0.167 |
| 0.55 | 0.75 | 0.333 |
| 0.45 | 0.75 | 0.500 |
| 0.40 | 1.00 | 0.500 |
| 0.30 | 1.00 | 0.667 |
| 0.20 | 1.00 | 0.833 |
| 0.10 | 1.00 | 1.000 |

AUROC is threshold-free and does not change if you rescale scores, as long as their order stays the same. That makes it the standard primary metric for csPCa classification and for comparing VLM embeddings with a linear probe.

### 4.7 AUPRC (average precision)

**Intuition:** AUROC asks "is the ranking good overall?" AUPRC asks "when the model says *positive*, can I trust it, at every level of recall?" When positives are rare, AUPRC is the stricter question.

**Technical definition:**
- The **precision-recall (PR) curve** plots precision against recall across thresholds.
- **AUPRC** is the area under it. It is commonly computed as **average precision (AP)**: the mean of the precision values at each rank where a true positive appears.

**Same 10 patients:** positives appear at ranks 1, 2, 4 and 7, where precision is 1/1, 2/2, 3/4 and 4/7.

AP = (1.000 + 1.000 + 0.750 + 0.571) / 4 = **0.830**

**Baseline:** a random ranking has AUPRC ≈ **prevalence**. Here that is 4/10 = 0.40. In the 100-patient set it would be 0.28. Unlike AUROC, where chance is always 0.5, an "AUPRC of 0.40" can be excellent or useless depending on prevalence. **Always report prevalence next to AUPRC.**

### 4.8 Dice and IoU for segmentation and localisation

**Intuition:** Draw the true lesion and the predicted lesion as two shapes. How much do they overlap?

**Technical definition:** with A = set of true voxels and B = set of predicted voxels:

- **Dice** = 2 |A ∩ B| / (|A| + |B|)
- **IoU** (intersection over union, also called the Jaccard index) = |A ∩ B| / |A ∪ B|

Here |A| means "number of voxels in A", ∩ means "in both" and ∪ means "in either". Both metrics range from 0 (no overlap) to 1 (perfect overlap), and they are linked by **Dice = 2·IoU / (1 + IoU)**.

**Example (6 × 6 grid):** truth = 3 × 3 square (9 pixels); prediction = the same square shifted one pixel down and right (9 pixels).

```text
truth (A)        prediction (B)    overlap
. . . . . .      . . . . . .       . . . . . .
. A A A . .      . . . . . .       . . . . . .
. A A A . .      . . B B B .       . . X X . .
. A A A . .      . . B B B .       . . X X . .
. . . . . .      . . B B B .       . . . . . .
. . . . . .      . . . . . .       . . . . . .
```

- |A ∩ B| = 4 and |A ∪ B| = 9 + 9 − 4 = 14
- Dice = 2 × 4 / 18 = **0.444**
- IoU = 4 / 14 = **0.286**
- Check: 2 × 0.286 / 1.286 = 0.444 ✓

A one-pixel shift of a small lesion halves the Dice score. That is why **small structures (like small lesions) get much lower Dice than large ones (like the whole gland)**, even when the prediction looks "close". Dice is undefined (0/0) when both truth and prediction are empty. Decide in advance how to handle such cases.

### 4.9 Recall@K for image-text retrieval

**Intuition:** Give the search engine an image and ask it to rank all texts. Did the correct text show up in the top K results?

**Technical definition:** for each query (e.g. an image), rank all candidates (texts) by similarity. **Recall@K** is the fraction of queries whose correct match appears among the top K. It is reported for both directions (image→text and text→image), typically for K = 1, 5 and 10.

**Example:** 4 images × 4 texts. Cosine similarities are in the table, with the correct pair on the diagonal (bold).

| | Text 1 | Text 2 | Text 3 | Text 4 | Rank of correct text |
|---|---|---|---|---|---|
| **Image 1** | **0.62** | 0.10 | 0.35 | 0.05 | 1 |
| **Image 2** | 0.20 | **0.31** | 0.44 | 0.12 | 2 |
| **Image 3** | 0.15 | 0.25 | **0.58** | 0.40 | 1 |
| **Image 4** | 0.30 | 0.05 | 0.22 | **0.18** | 3 |

- Image→text **Recall@1 = 2/4 = 0.50**
- Image→text **Recall@2 = 3/4 = 0.75**
- Image→text **Recall@3 = 4/4 = 1.00**

**Chance level** for Recall@K with N candidates is K/N. Recall@5 = 0.5 is impressive among 1,000 candidates (chance 0.005) and meaningless among 10 (chance 0.5). **Always report N.**

> **Prostate-VLM caveat:** annotation-derived text (Track B1) is templated, so many patients without lesions get *identical* sentences. If image 7's text is word-for-word the same as image 12's, retrieving text 12 for image 7 is not really wrong. Decide, and report, whether identical texts count as correct matches.

## 5. Technical explanation

### 5.1 Unit of analysis

The same model can be scored per **slice**, **lesion**, **study** or **patient**, and the numbers will differ. For a csPCa classification question, the clinically meaningful unit is usually the **patient** (or study). Slice-level scores must be **aggregated**, for example by taking the maximum slice probability per patient.

- Slice-level metrics treat correlated slices as independent and give falsely narrow confidence intervals.
- `ExperimentRun.save_results` in [run.py](../../src/prostate_vlm/experiments/run.py) states that callers **must** include the evaluation population and unit of analysis, e.g. `{"unit": "patient", "n": 120, "auroc": ...}`.

### 5.2 Choosing a threshold

Sensitivity, specificity, precision and F1 all depend on a threshold.

- **Choose the threshold on the validation split** (e.g. "the threshold giving 90% sensitivity on validation"), then apply it **unchanged** to the test split.
- Choosing it on the test set makes the reported numbers optimistic.
- The default 0.5 is arbitrary for imbalanced or poorly calibrated models.

### 5.3 Confidence intervals

Every metric on a finite test set is an estimate. Report a **95% bootstrap CI**, resampling **patients** (see the runnable `bootstrap_auroc_ci` example in [Module 10 §4.6](MODULE_10_RESEARCH_METHODOLOGY.md#46-statistical-significance-in-plain-words)). With small test sets, intervals are wide: around ±0.1 AUROC with ~100 patients.

### 5.4 Calibration

**AUROC only measures ranking.** A model could output 0.51 for every csPCa patient and 0.49 for every other patient: perfect AUROC, but useless as a "probability".

**Calibration** asks whether predicted probabilities match observed frequencies: of patients given 0.3, about 30% should have csPCa. It is checked with reliability diagrams or the Brier score. This matters for any claim that a score could support a decision, which this research project does **not** make.

### 5.5 Which metric for which task?

| Task | Typical Prostate-VLM use | Primary metric(s) | Also report |
|---|---|---|---|
| Binary classification (csPCa yes/no) | Zero-shot or linear-probe evaluation (Tracks A, B) | **AUROC** with 95% CI | AUPRC + prevalence; sensitivity/specificity at a validation-chosen threshold; majority baseline |
| Multi-class classification (e.g. PI-RADS groups, ISUP groups) | Track A probing | **Macro-F1** | Per-class F1, confusion matrix |
| Lesion detection | Localisation in Track A | Lesion-level average precision; sensitivity vs false positives per patient (FROC) | Patient-level AUROC. For reference, the PI-CAI challenge ranked algorithms using a combination of patient-level AUROC and lesion-level AP; see the challenge page. |
| Segmentation / localisation masks | Gland, zone or lesion masks; checking where a model "looks" | **Dice**, IoU | Results stratified by lesion size; handling of empty masks |
| Image-text retrieval | Track B core evaluation; Track A comparison | **Recall@1/5/10**, both directions | N candidates, chance level, handling of duplicate texts |
| Visual question answering (VQA) | Track A generative VLMs (e.g. MedGemma) | Accuracy / exact match on closed questions (yes/no, multiple choice) | Majority-answer baseline; per-question-type accuracy. Free-text answers are hard to score automatically. |
| Report generation | Not a current goal | Word-overlap natural-language-generation (NLG) metrics (BLEU, ROUGE) are **weak**: they reward matching words, not clinical correctness | Only with expert review or clinically focused checks |

The [Metrics Reloaded](https://arxiv.org/abs/2206.01653) framework gives a systematic way to make these choices.

## 6. Real project example

How a Track B evaluation would be reported. The structure is real; the repository's evaluation code is **[Planned]**. The [Implemented] `ExperimentRun` already provides the place to store results:

```python
from prostate_vlm.experiments import ExperimentRun

run = ExperimentRun.create(config, name="b1-clip-linear-probe", runs_root=paths.runs)
# ... train probe on train split, pick threshold on validation, evaluate once on test ...
run.save_results(
    {
        "unit": "patient",
        "n": 300,
        "n_positive": 85,
        "auroc": 0.78, "auroc_ci95": [0.72, 0.83],
        "auprc": 0.58, "prevalence": 0.283,
        "threshold_source": "validation, sensitivity = 0.90",
        "sensitivity": 0.88, "specificity": 0.52,
    },
    name="test_metrics",
)
```

The numbers above are placeholders that show the required **fields**: unit, n, prevalence, CIs and where the threshold came from. They are not project results. `config` and `paths` come from `load_config` and `ProjectPaths.from_config` ([Module 12](MODULE_12_PROJECT_ARCHITECTURE.md)).

## 7. Visual explanation

```mermaid
flowchart TD
    T{"What does the model output?"} -->|"a yes/no or class label per patient"| C{"Classes balanced?"}
    C -->|"no (typical in medicine)"| C1["AUROC + AUPRC with prevalence; sensitivity/specificity; macro-F1 for multi-class"]
    C -->|"yes"| C2["Accuracy acceptable, but still report per-class metrics"]
    T -->|"a mask"| S["Dice / IoU, stratified by structure size"]
    T -->|"a ranking of candidates"| R["Recall@K (both directions) + N + chance level"]
    T -->|"an answer to a question"| V["Accuracy on closed questions + majority baseline"]
```
*Caption: a decision guide from the kind of model output to the metric family. Always add a confidence interval and state the unit of analysis.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "90% accuracy means the model is good." | With 90% negatives, "always negative" gets 90%. Check sensitivity, specificity, AUROC and the majority baseline. |
| "Sensitivity and precision are the same thing." | Sensitivity divides by *actual* positives; precision divides by *predicted* positives. |
| "AUROC 0.85 means 85% of patients are classified correctly." | AUROC is a ranking probability across all thresholds, not an accuracy at any threshold. |
| "An AUPRC of 0.4 is bad." | It depends on prevalence. At 4% prevalence, 0.4 is ten times better than chance. |
| "Dice 0.5 on lesions means the model is half as good as Dice 1.0 on the gland." | Dice depends strongly on object size; small lesions are inherently harder. |
| "Recall@5 = 0.6 is good." | Not without knowing N. Chance is 5/N. |
| "I can tune the threshold to maximise F1 on the test set." | That makes the test score optimistic. Tune on validation. |
| "Slice-level AUROC is the patient-level AUROC." | Different unit, different number, and slice-level CIs are falsely narrow. |

## 9. Hands-on exercise

From [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

- **I6**: compute AUROC and F1 by hand and with scikit-learn on synthetic predictions, and demonstrate the accuracy trap.
- **A4**: evaluate image-text retrieval with Recall@1/5/10 in both directions on a CLIP-style model trained on synthetic pairs, including the duplicate-text issue.

**In-module activity (20 min):** without a computer, recompute every number in Sections 4.3, 4.5, 4.6 and 4.8 from the tables. Then change the shared confusion matrix to TP = 25, FN = 3, FP = 30, TN = 42. Which metrics improve and which get worse? Which model would you rather use for screening, and why?

## 10. Knowledge check

Quick self-check:

1. A model has 95% accuracy on a test set with 5% csPCa prevalence. What is the first thing you should check?
2. Why is the chance level of AUPRC different from that of AUROC?
3. Why does Recall@5 need to be reported together with the number of candidates?

Full set: [Knowledge checks → Module 11](KNOWLEDGE_CHECKS.md#module-11)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [scikit-learn: metrics and scoring](https://scikit-learn.org/stable/modules/model_evaluation.html) | Exact definitions and code for every classification metric here, including averaging options for macro-F1 |
| [Metrics Reloaded (arXiv 2206.01653)](https://arxiv.org/abs/2206.01653) | How to choose metrics that fit the problem, especially for segmentation and detection |
| [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) | Approachable lessons on classification thresholds, ROC and AUC |
| [PI-CAI challenge](https://pi-cai.grand-challenge.org/) | How a real prostate MRI benchmark defines patient- and lesion-level evaluation |
| [CLIP paper (arXiv 2103.00020)](https://arxiv.org/abs/2103.00020) | How zero-shot classification and retrieval were evaluated for CLIP |
| [CLAIM 2024](https://pubs.rsna.org/doi/10.1148/ryai.240300) | What metric details a medical imaging AI paper must report |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Build a confusion matrix and compute accuracy, precision, recall/sensitivity, specificity and F1 by hand.
- [ ] Explain the accuracy trap with a numerical example.
- [ ] Compute macro-F1 for a 3-class example and explain why it differs from accuracy.
- [ ] Explain AUROC as a ranking probability and compute it by pair counting for a small example.
- [ ] Explain why AUPRC's baseline equals prevalence.
- [ ] Compute Dice and IoU for two small masks.
- [ ] Compute Recall@K from a similarity matrix and state its chance level.
- [ ] Choose a metric, unit of analysis and threshold strategy for a given Prostate-VLM task, and justify the choice.
- [ ] Complete exercises I6 and A4.

---

← Previous: [Module 10: Research Methodology](MODULE_10_RESEARCH_METHODOLOGY.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 12: Project Architecture](MODULE_12_PROJECT_ARCHITECTURE.md) →

<!-- Maintainers: when the project's evaluation code adds, changes or removes a metric, update Sections 4, 5.5 and 6. -->
