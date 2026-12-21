# Module 10: Research Methodology

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 6: Medical AI research | 4 hours | [Module 05](MODULE_05_MACHINE_LEARNING.md), [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md) | A6 (and I7, P1) |

---

## 1. What are we learning?

This module covers how to turn a curious idea ("would CLIP work on prostate MRI?") into an experiment whose result someone else can trust and repeat. Topics:

- Research questions and hypotheses, and the project's **approved research plan** (Study 1 and Study 2, experiments E1–E5)
- Experimental design: baselines, ablations, and independent, dependent and controlled variables
- Confounding variables and **shortcut learning**, including label leakage through annotation-derived text
- Why clinically equivalent texts create **false negatives** in contrastive learning, and what to do about it
- The three **evaluation settings** (patient-level detection, oracle-assisted lesion characterisation, anatomy questions) and why their results cannot be compared
- Statistical significance, confidence intervals and multiple random seeds
- Reproducibility and reporting guidelines (CLAIM, TRIPOD+AI)
- Writing results and limitations honestly

## 2. Why does it matter to Prostate-VLM?

Training a model is the easy part. Knowing **what a result means** is the hard part. Suppose a prostate-specific CLIP scores AUROC 0.80. Is that good? It depends on:
- what a simple baseline scores,
- how uncertain the number is,
- whether the model is reading label words from annotation-derived text instead of looking at the image,
- and whether the result holds at a different hospital.

Without methodology, we cannot tell a discovery from an artefact.

Both studies in the approved plan need this:
- **Study 1 (Track A)** benchmarks existing general-purpose and medical VLMs. That only works with fair, identical evaluation conditions.
- **Study 2 (Track B1)** asks whether annotation-derived text helps a model learn better image representations than image-only or label-only training. That needs baselines, ablations, statistics and careful leakage controls.

## 3. Prerequisite knowledge

- Train/validation/test splits, overfitting ([Module 05](MODULE_05_MACHINE_LEARNING.md))
- What CLIP, embeddings, zero-shot and linear probes are ([Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md))
- Datasets, patient-level splits, and Track B1/B2/B3 ([Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md))
- AUROC and Recall@K at a basic level. These are covered in depth in [Module 11](MODULE_11_EVALUATION_METRICS.md); you may read both modules side by side.

## 4. Conceptual explanation

### 4.1 Research question → hypothesis → experiment

**Intuition:** A research question is like a detective's question ("who took the cake?"). A hypothesis is a specific suspect you can test ("the dog took it, so there will be crumbs by its bed"). The experiment is checking the bed.

**Technical definition:**
- A **research question** asks something specific and answerable with data.
- A **hypothesis** is a falsifiable prediction: one that some possible result would prove wrong.
- An **experiment** is a procedure that could produce that result. It is specified **before** you look at the test data.

**In Prostate-VLM:** "Is CLIP good for prostate MRI?" is too vague. "On a held-out, patient-level PI-CAI test split, does a linear probe on our prostate-specific CLIP's image embeddings reach a higher patient-level csPCa AUROC than the same probe on BiomedCLIP embeddings?" is testable.

### 4.2 The approved research plan

After Phase 1, the project lead approved a two-study plan (decision of 2026-12-21). The full reasoning is in [RESEARCH_QUESTIONS.md](../RESEARCH_QUESTIONS.md) and the proposed design in [EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md). **Nothing in this plan has been run yet**, and no novelty is claimed until the literature review supports it.

**Study 1: benchmark existing vision-language models (RQ1 + RQ2, Track A).** How well do general-purpose and medical VLMs understand prostate MRI, when tested on questions with structured ground truth (sequence, anatomy, lesion presence, zone, csPCa)? Do medical models beat general ones built on the *same backbone*? Controls include chance, the majority class, a **text-only** control (the question without the image) and a **shuffled-image** control (an image from another patient). Phase 1 found the only published zero-shot evidence at or below chance, so a rigorous negative result is a real possibility, and it would be worth reporting.

**Study 2: does annotation-derived text help? (RQ6, with RQ4 and RQ3, Track B1).** Does training an image encoder with annotation-derived clinical text give better image representations than training without text? The comparison uses five experiments:

| Experiment | What supervises the image encoder | Question it answers |
|---|---|---|
| **E1** | Conventional supervised classification (image → csPCa label) | How good is the plain, label-only approach? |
| **E2** | Image-only self-supervised learning (no labels, no text) | How much can images teach on their own? |
| **E3** | Structured clinical labels (the same fields the text is built from, used as labels) | Does the *information* help, without language? |
| **E4** | Image–text contrastive learning with annotation-derived clinical text | Does putting that information into *language* add anything beyond E3? |
| **E5** | Contrastive learning with authentic MRI reports | Only if suitable institutional data ever becomes available (Track B2) |

To make the comparison fair, the experiments use **comparable image encoders, the same training data, the same downstream evaluation and similar compute budgets** wherever possible. The outcomes are downstream csPCa classification, **label efficiency** (performance when only 5–25% of patients have labels) and **external generalisation** (on Prostate-MRI-US-Biopsy). A null result ("text adds nothing over labels") is a legitimate and useful finding.

**How the original seven research questions map onto the plan:**

| RQ | Topic | Status |
|---|---|---|
| RQ1, RQ2 | General vs medical VLMs on prostate MRI | **Study 1** |
| RQ6 | Contrastive pretraining → downstream classification | **Study 2** (E1–E5) |
| RQ4 | Which sequences (T2W, ADC, DWI) to combine | Retained as an ablation inside Study 2 |
| RQ5 | Generalisation across datasets/institutions | Retained as a **required evaluation axis** in both studies |
| RQ3 | Image–text retrieval | Retained, revised: retrieval on annotation-derived text is a **pipeline check**, not evidence of report understanding |
| RQ7 | Pretraining → localisation/segmentation | **Deferred.** Spatial annotations (lesion masks) are kept so it can be studied later |

Three methodological rules come with Study 2. Each is a lesson in research design:

1. **Retrieving a template is not understanding a report.** Many patients get the same, or nearly the same, generated sentence. A model that finds "the sentence with PI-RADS 4 in it" is matching labels. It has not shown that it understands how radiologists write. High retrieval scores on B1 text must never be described as report understanding.
2. **Clinically equivalent texts create false negatives.** Standard contrastive learning (InfoNCE, [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)) treats every other text in the batch as a *wrong* match. If two patients have equivalent descriptions, the loss pushes apart two images that should be close: a **false negative** ([Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) section 6.3). The plan therefore compares plain InfoNCE with **multi-positive** or **supervised contrastive** losses, which treat all equivalent descriptions as correct matches. The project's text generator marks equivalent sentences with a shared key for exactly this purpose.
3. **Leakage control with a target-free text variant.** If the text contains the downstream answer ("ISUP 3"), a good score may only mean the model read the answer. The design therefore includes a **B1-noTarget** text variant that leaves out csPCa, ISUP and PI-RADS, a B1-full variant (as an upper bound that shows the leakage), and a **B1-shuffled** negative control with texts paired to the wrong patients. Pretraining patients are also kept separate from the patients used for the downstream evaluation.

#### Practice questions used in this module

The questions below were written for practice before the plan was approved. They are not completed work. The last column shows where each one fits in the approved plan.

| ID | Track | Practice research question | Main metric | In the approved plan |
|---|---|---|---|---|
| RQ-A1 | A | In zero-shot mode, do general medical VLMs (e.g. BiomedCLIP) separate csPCa from non-csPCa on PI-CAI T2W/ADC slices better than chance? | AUROC (chance = 0.5), with 95% CI | Study 1 (RQ1/RQ2) |
| RQ-A2 | A | Which existing medical VLM's frozen image embeddings give the best patient-level csPCa AUROC with a linear probe? | AUROC with CI; paired comparison | Study 1 (RQ2) |
| RQ-A3 | A | Can a generative medical VLM (e.g. MedGemma) correctly answer simple, verifiable questions about prostate MRI slices (e.g. "which sequence is this?", "is there a focal lesion?")? | Accuracy vs a majority-class baseline | Study 1 (anatomy VQA and detection tasks) |
| RQ-B1 | B1 | Does a prostate-specific CLIP trained on PI-CAI images + **annotation-derived text** improve patient-level csPCa AUROC (linear probe) over BiomedCLIP embeddings? | ΔAUROC with paired CI | Study 2 (E4; the key comparisons are against E1–E3) |
| RQ-B2 | B1 | Does adding ADC to T2W as image input improve image-text retrieval Recall@K? | Recall@1/5/10 | Study 2, RQ4 ablation (retrieval only as a pipeline check) |
| RQ-B3 | B1 | Does the B1 model still perform when label words (PI-RADS, Gleason) are removed from the text, or is it exploiting a text shortcut? | Drop in performance under text ablation | Study 2 leakage control (B1-noTarget) |
| RQ-B4 | B2/B3 | *(Only if B2 data is approved.)* Does B1 pretraining followed by training on authentic de-identified reports (B3) outperform B2 training alone? | AUROC, Recall@K | E5 / Track B2–B3 (future) |

### 4.3 Variables

| Kind | Meaning | RQ-B2 example |
|---|---|---|
| **Independent variable** | What you deliberately change | Image input: T2W only vs T2W + ADC |
| **Dependent variable** | What you measure | Recall@5 on the test split |
| **Controlled variables** | What you keep identical | Same patients, same split file, same text, same architecture, epochs, learning rate, seeds |
| **Confounding variable** | Something that changes alongside the independent variable and also affects the result | If the T2W+ADC run also got 2× more epochs, any gain could come from training time instead of ADC |

### 4.4 Baselines and ablations

**Intuition:** A baseline is the "would a simple approach have done just as well?" check. An ablation is like removing one ingredient from a recipe to see whether it mattered.

**Technical definition:**
- A **baseline** is a reference method evaluated under identical conditions. Useful baselines range from trivial to strong.
- An **ablation study** removes or changes *one* component of your method at a time and measures the effect. This shows which components are responsible for the result.

**Baselines for Prostate-VLM (from weakest to strongest):**

1. **Chance / majority class** (AUROC 0.5; always predicting "no csPCa").
2. **Clinical-only model:** logistic regression on PSA density and prostate volume (exercise I1). If an image model cannot beat PSA density, that is important to know.
3. **General-domain CLIP embeddings** (e.g. OpenAI CLIP via [Hugging Face](https://huggingface.co/docs/transformers/model_doc/clip)).
4. **General medical VLM embeddings** (e.g. BiomedCLIP).
5. **A supervised CNN** trained directly on the labels: the "no language" comparison (experiment **E1** in Study 2).

For Study 2, the most important baselines are not the weak ones. They are **E2 (image-only self-supervised)** and **E3 (structured-label supervision)**: if E4 (text) cannot beat them under the same encoder, data and compute budget, the text did not add value. Comparing E4 only with random initialisation would make almost any method look good.

**Ablations for a Track B1 model:** T2W only vs T2W + ADC (RQ4); B1-full vs B1-noTarget vs B1-shuffled text; plain InfoNCE vs a multi-positive / supervised contrastive loss; fixed vs learned temperature; random initialisation vs pretrained encoders.

### 4.5 Confounders and shortcut learning

A **confounder** is related both to the input and to the outcome, so the model can succeed for the "wrong" reason. **Shortcut learning** means a model latches onto such an easy cue instead of the intended signal.

| Potential confounder / shortcut | Why it can mislead | How to check |
|---|---|---|
| **Centre / scanner** | Centres differ in image appearance *and* in cancer prevalence, so a model could recognise the hospital rather than the cancer | Report results per centre; leave-one-centre-out evaluation |
| **Prostate volume** | Large glands (often BPH) have lower PSA density and different csPCa rates. The model might just measure size. | Compare against a volume-only baseline; stratify results by volume |
| **PSA** | If PSA appears in the text, text-to-label matching can work without the image | Remove clinical numbers from text in an ablation |
| **Label words in annotation-derived text** | In B1, "PI-RADS 5" in the text is the label. Retrieval can succeed by matching a single word. | RQ-B3: ablate label words; test on images alone (linear probe) |
| **Slice position** | Lesion slices may sit mostly mid-gland, so a model can learn "mid-gland slice = positive" | Compare to a slice-position-only baseline; evaluate at patient level |
| **Templated text sameness** | Many negative cases get identical sentences, so a "wrong" retrieval may be equally correct, and contrastive training pushes equivalent pairs apart (false negatives) | Treat equivalent texts as correct matches when computing Recall@K, and say so; compare InfoNCE with a multi-positive / supervised contrastive loss |
| **Lesion-guided input selection** | Choosing slices or crops *because* the ground-truth mask shows a lesion there hands the model the answer's location | Keep detection inputs lesion-agnostic; report lesion-centred results separately as oracle-assisted (section 4.8) |

### 4.6 Statistical significance, in plain words

**Intuition:** If you flip a fair coin 10 times and get 7 heads, the coin is not necessarily biased. Small samples are noisy. Statistics asks: *how surprising would this result be if there were really no effect?*

**Technical definition:**
- A **p-value** is the probability of seeing a result *at least as extreme* as the observed one **if the null hypothesis were true** (for example, "both models have equal AUROC").
- A small p-value (conventionally below 0.05) suggests the data is hard to explain by chance alone.
- It is **not** the probability that the hypothesis is true, and it says nothing about how *large* or *important* the effect is.

A **95% confidence interval (CI)** is a range constructed so that, if the whole study were repeated many times, about 95% of such intervals would contain the true value. CIs show both effect size and uncertainty, so we **always report CIs** and treat p-values as secondary.

**In Prostate-VLM:**
- **Bootstrap CI:** resample test *patients* with replacement many times, recompute the metric each time, and take the 2.5th and 97.5th percentiles.
- **Comparing two models on the same patients:** use a *paired* method. Either bootstrap the *difference* on the same resampled patients, or use **DeLong's test** for comparing correlated AUROCs. Do not just check whether two CIs overlap.
- **Seeds:** training is random. Report the **mean ± standard deviation over several seeds** (for example 3–5), not your single best run.
- **Multiple comparisons:** if you test 20 ablations, about 1 will look "significant" at p < 0.05 by chance. Pre-specify the main comparison and label the others exploratory.

Runnable bootstrap example (NumPy + scikit-learn):

```python
import numpy as np
from sklearn.metrics import roc_auc_score

def bootstrap_auroc_ci(y_true, y_score, n_boot=2000, alpha=0.05, seed=0):
    """Percentile bootstrap CI for AUROC, resampling *patients* with replacement."""
    rng = np.random.default_rng(seed)
    y_true, y_score = np.asarray(y_true), np.asarray(y_score)
    n = len(y_true)
    stats = []
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        if y_true[idx].min() == y_true[idx].max():   # need both classes
            continue
        stats.append(roc_auc_score(y_true[idx], y_score[idx]))
    lo, hi = np.quantile(stats, [alpha / 2, 1 - alpha / 2])
    return roc_auc_score(y_true, y_score), lo, hi

rng = np.random.default_rng(1)
y = rng.random(100) < 0.28
score = rng.normal(loc=y * 1.0, scale=1.0)   # a moderately good toy model
auc, lo, hi = bootstrap_auroc_ci(y, score)
print(f"AUROC = {auc:.3f} (95% CI {lo:.3f}-{hi:.3f}), n = {len(y)} patients")
```

Output:

```text
AUROC = 0.729 (95% CI 0.610-0.836), n = 100 patients
```

The interval is about ±0.11 wide with 100 patients. A different model scoring 0.76 on the same data would **not** convincingly be better. Small test sets give wide intervals.

### 4.7 Internal vs external validation

- **Internal validation:** test on held-out patients from the *same* dataset and source.
- **External validation:** test on data from a *different* source (another hospital, scanner or dataset). In Prostate-VLM: develop on PI-CAI, test on **Prostate-MRI-US-Biopsy** from UCLA ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md) section 5.4.2).

Performance usually drops on external data: Phase 1 found typical drops of 0.05–0.10 AUROC for supervised prostate models ([PHASE_1_SUMMARY.md](../PHASE_1_SUMMARY.md)). That drop is the honest measure of generalisation. But an external test only means something if you also know **how** the datasets differ:

- **Different reference standard and population.** In Prostate-MRI-US-Biopsy every patient was biopsied, and there are no "MRI-negative, never biopsied" exams as in PI-CAI. A change in AUROC can come from the population, not only from the model.
- **Different labels.** csPCa must be derived from biopsy cores, and the UCLA suspicion score is not PI-RADS. The definitions must be harmonised explicitly.
- **Hidden overlap.** An external set is only external if the model never saw it. PROSTATEx is *inside* PI-CAI, so it can never be an external test. Prostate-MRI-US-Biopsy was used to pretrain some foundation models (Triad, VoxForge), so for models started from those weights the test is "not clean" and must be reported that way ([EXTERNAL_DATASET_VERIFICATION.md](../EXTERNAL_DATASET_VERIFICATION.md) §8).
- **One shot.** The external set is evaluated once, at the end. It is never used to tune anything.

### 4.8 Three evaluation settings: never mix them

**Intuition:** compare "find the mistake in this essay" with "here is a highlighted sentence: is it a mistake?" The second task is far easier, because someone has already told you where to look. A score on the second task says nothing about how good you are at the first.

**Technical definition:** an **oracle** is information from the ground truth that a real user would not have at prediction time. An **oracle-assisted** evaluation gives the model some of that information, for example the location of the lesion.

**In Prostate-VLM:** the data package ([views.py](../../src/prostate_vlm/data/views.py)) separates three settings by construction:

| Setting | Question | How inputs are chosen | Oracle? |
|---|---|---|---|
| **Patient-level detection** | Does this exam contain csPCa? | Without lesion location: all slices, a fixed central slab, or slices covering the *anatomical* gland mask | No |
| **Lesion characterisation** | What is this known lesion (e.g. csPCa or not)? | Centred on a **ground-truth lesion** from the expert mask | **Yes: oracle-assisted** |
| **Anatomy questions (VQA)** | Which sequence is this? Which zone? Which plane? | Without lesion masks | No |

The code refuses to break these rules: asking for lesion-based slice selection in the detection setting raises a `LeakageError`.

**Why oracle results cannot be compared with detection results:** in lesion characterisation, the hardest part of the clinical task, *finding* the lesion, has already been done by the expert who drew the mask. A model can score highly there and still be useless at detection. Reporting the two numbers side by side as if they measured the same thing would overstate what the model can do. Oracle-assisted results are always labelled as such and reported separately. The same applies to choosing a "nice" lesion slice to show a VLM in Study 1: the main analysis uses lesion-agnostic slices, and lesion-centred slices form a separate, explicitly optimistic analysis ([EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md) §2.2).

## 5. Technical explanation

### 5.1 A pre-registration-style experiment plan

Before running anything beyond quick debugging, write a short plan (a markdown file in your pull request is fine):

```text
Title:          T2W vs T2W+ADC image input for B1 CLIP retrieval (RQ-B2)
Hypothesis:     Adding ADC increases text->image Recall@5 on the test split.
Data:           PI-CAI public set, split file <data_root>/splits/<name>.json (patient-level,
                stratified by csPCa). Unit of analysis: patient.
Independent:    image channels {T2W} vs {T2W, ADC}
Dependent:      Recall@1/5/10 (primary: Recall@5), both retrieval directions
Controlled:     architecture, text, epochs, optimiser, LR, batch size, seeds {0,1,2}
Baselines:      random-init encoder; BiomedCLIP zero-shot
Statistics:     mean +/- SD over seeds; paired bootstrap CI of the Recall@5 difference
Decision rule:  "ADC helps" only if the paired 95% CI of the difference excludes 0
Threats:        identical templated texts (count duplicates); centre imbalance
```

### 5.2 Reproducibility in this repository

Reproducibility means that someone else, or you in six months, can re-run the experiment and get the same numbers. The repository already provides **[Implemented]** tools for this. [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) covers them in detail:

| Requirement | Tool in the repo |
|---|---|
| Every setting written down | YAML configs with `_base_` inheritance, via `load_config` in [config.py](../../src/prostate_vlm/utils/config.py) |
| Same randomness | `seed_everything` in [seed.py](../../src/prostate_vlm/utils/seed.py) |
| Record of exactly what ran | `ExperimentRun.create` in [run.py](../../src/prostate_vlm/experiments/run.py) saves the resolved config, seed, config hash, git commit and *dirty* flag, Python and package versions |
| Results with context | `ExperimentRun.save_results`, whose docstring requires including the evaluation population and unit of analysis (e.g. `{"unit": "patient", "n": 120, ...}`) |

If a run warns that it was created from a **dirty working tree** (uncommitted changes), the recorded git commit does not fully describe the code. Commit first.

### 5.3 Reporting guidelines

Medical AI papers are expected to follow reporting checklists. Use them as a to-do list while designing, not only while writing:

- **CLAIM 2024** (Checklist for Artificial Intelligence in Medical Imaging): data sources, ground-truth definition, data partitions, model details, evaluation, limitations.
- **TRIPOD+AI**: transparent reporting of prediction models that use regression or machine learning.

### 5.4 Writing results and limitations

A good results paragraph has four parts:
- **what** was compared,
- **the number with uncertainty**,
- **the comparison to the baseline**,
- **the population** it applies to.

Template (the numbers below are made up for illustration):

> *On the held-out PI-CAI test split (n = 300 patients, 85 with csPCa), the linear probe on B1-CLIP image embeddings achieved a patient-level AUROC of 0.78 (95% CI 0.72–0.83), compared with 0.74 (0.68–0.80) for BiomedCLIP embeddings (paired difference 0.04, 95% CI −0.01 to 0.09). The improvement was therefore not statistically supported.*

Honest **limitations** for this project will usually include:
- the text is annotation-derived, not authentic reports (B1);
- data from a limited number of centres and countries;
- labels partly AI-derived, and biopsy reference standards are imperfect; PI-CAI negatives include MRI-negative exams that were never biopsied;
- differences between the development and external datasets (population, reference standard, T2W technique) that limit how a performance drop can be interpreted;
- 2D slices instead of full 3D volumes;
- no clinical validation, so nothing here is suitable for patient care.

## 6. Real project example

A planned Study 2 comparison (E4 against the E1–E3 baselines and existing VLM encoders), mapped onto the methodology:

| Step | What we would do | Methodology concept |
|---|---|---|
| 1 | Freeze one patient-level split of PI-CAI, stratified by csPCa and centre, saved as a manifest with a content hash; run `check_leakage` on it | Controlled variable; leakage prevention |
| 2 | Extract embeddings from BiomedCLIP and our B1 model on the same slices | Identical conditions for baseline and method |
| 3 | Train a logistic-regression linear probe on train embeddings, choose its settings on validation | No test-set tuning |
| 4 | Aggregate slice predictions to the patient (e.g. max score) and compute AUROC once on test | Unit of analysis = patient |
| 5 | Paired bootstrap of the AUROC difference; 3 training seeds for the B1 model | Uncertainty, seed variation |
| 6 | Ablation: B1-noTarget and B1-shuffled text; InfoNCE vs multi-positive loss | Shortcut check (RQ-B3); false negatives |
| 7 | Evaluate the frozen models once on Prostate-MRI-US-Biopsy; flag any encoder pretrained on it | External validation (RQ5) |
| 8 | Save everything through `ExperimentRun`; write the results paragraph + limitations | Reproducibility, reporting |

## 7. Visual explanation

```mermaid
flowchart TD
    Q["Research question + hypothesis"] --> D["Data: choose dataset, check license, define labels and unit of analysis"]
    D --> S["Split: patient-level, stratified, saved to file"]
    S --> B["Baselines: chance, clinical-only, existing VLMs"]
    S --> M["Method: train or adapt model; tune on validation only"]
    B --> E["Evaluation on the test split, run once"]
    M --> E
    E --> ST["Statistics: CIs, paired tests, seeds"]
    ST --> W["Write-up: results, limitations, reporting checklist"]
    W -->|"new questions"| Q
```
*Caption: the research pipeline. Baselines and the method share the same split and the same evaluation. The test set is touched only at the evaluation step.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "p < 0.05 means my hypothesis is true." | It means the data would be surprising if there were *no* effect. It says nothing about effect size or practical importance. |
| "My best seed is my result." | Report the mean ± SD across seeds. Choosing the best seed is a form of cherry-picking. |
| "If two CIs overlap, the models are the same." | Overlap is not a valid test for paired data. Compute a CI or test on the *difference*. |
| "Tuning on the test set a little is fine." | Any decision informed by test results makes the test score optimistic. Tune on validation. |
| "A higher number than the paper I read means I'm better." | Only if dataset, split, preprocessing and metric are identical. Usually they are not. |
| "Good results on annotation-derived text show the model understands radiology reports." | B1 text contains the labels. Claims about authentic reports require B2 data. |
| "High image→text retrieval on B1 text proves the alignment works clinically." | Retrieving one of a few repeated templates is close to label matching. It validates the pipeline, nothing more. |
| "Every other text in the batch is a wrong match." | Not when two patients have clinically equivalent descriptions. Treating them as negatives creates false negatives; multi-positive or supervised contrastive losses address this. |
| "My lesion-centred model is better than the detection model, look at the AUROC." | Lesion-centred inputs are oracle-assisted: the expert already found the lesion. The two settings answer different questions and must be reported separately. |
| "An external dataset is automatically a fair external test." | Check for patient overlap (PROSTATEx is inside PI-CAI), pretraining leakage, and differences in labels and population. |

## 9. Hands-on exercise

From [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

- **A6**: ablation study. Compare T2W only vs T2W + ADC on the synthetic data, with several seeds, and report mean ± SD.
- **I7** (revisit): show how a leaky split inflates a metric.
- **P1** (revisit Part 1.6): see a leaky exam-level split fail `check_leakage`. Extension 1 shows the oracle guard in `views.py`.

**In-module activity (30 min):** pick one question from Section 4.2 (one of the practice questions, or one comparison from E1–E4) and write a one-page experiment plan using the template in Section 5.1. State which evaluation setting (Section 4.8) it uses. List at least two confounders and how you would check them. Bring it to your mentor review.

## 10. Knowledge check

Quick self-check:

1. In RQ-B2, what are the independent, dependent and controlled variables?
2. Why could a B1 CLIP model score highly on retrieval without learning anything about the images?
3. Why is a 95% CI more informative than "p < 0.05"?
4. In Study 2, why must E4 (text) be compared with E3 (structured labels), not only with E1?
5. Why can a lesion-characterisation AUROC not be compared with a patient-level detection AUROC?

Full set: [Knowledge checks → Module 10](KNOWLEDGE_CHECKS.md#module-10)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [Roberts et al. 2021, Nature Machine Intelligence](https://www.nature.com/articles/s42256-021-00307-0) | How methodological pitfalls (leakage, biased datasets, weak baselines) undermined hundreds of medical AI studies |
| [CLAIM 2024 update (Radiology: AI)](https://pubs.rsna.org/doi/10.1148/ryai.240300) | The reporting checklist for AI in medical imaging |
| [TRIPOD+AI (BMJ 2024)](https://www.bmj.com/content/385/bmj-2023-078378) | Reporting guideline for prediction models using machine learning |
| [Metrics Reloaded (arXiv 2206.01653)](https://arxiv.org/abs/2206.01653) | How to choose validation metrics that match the research question |
| [PI-CAI study, Lancet Oncology 2024](https://doi.org/10.1016/S1470-2045(24)00220-1) | A large, pre-specified comparison study in our exact domain |
| [scikit-learn: cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html) | Grouped and stratified splitting tools |
| [CLIP paper (arXiv 2103.00020)](https://arxiv.org/abs/2103.00020) | How zero-shot and linear-probe evaluations were designed for CLIP |
| [Supervised Contrastive Learning (Khosla et al., arXiv 2004.11362)](https://arxiv.org/abs/2004.11362) and [MedCLIP (arXiv 2210.10163)](https://arxiv.org/abs/2210.10163) | Two ways of treating several samples as correct matches, instead of one, in contrastive learning |
| Project docs: [RESEARCH_QUESTIONS.md](../RESEARCH_QUESTIONS.md), [EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md), [DATASETS.md](../DATASETS.md), [EXTERNAL_DATASET_VERIFICATION.md](../EXTERNAL_DATASET_VERIFICATION.md) | The seven research questions and their assessment, the proposed design of Studies 1 and 2, the dataset survey, and the external-test-set check |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Turn a vague idea into a testable research question and falsifiable hypothesis.
- [ ] Identify independent, dependent, controlled and confounding variables in a Prostate-VLM experiment.
- [ ] Name at least three baselines and two ablations for a Track B1 model.
- [ ] Describe Study 1 and Study 2, and say what E1–E5 each test and why E2 and E3 are the critical baselines for E4.
- [ ] Explain why B1 retrieval is not evidence of report understanding, and how equivalent texts cause false negatives in InfoNCE.
- [ ] Explain the three evaluation settings and why oracle-assisted results are reported separately.
- [ ] Name two reasons a PI-CAI → Prostate-MRI-US-Biopsy performance drop is hard to interpret.
- [ ] Explain shortcut learning with annotation-derived text, and how to test for it.
- [ ] Explain a p-value and a 95% CI in plain words, and compute a bootstrap CI.
- [ ] Write a one-page experiment plan (Section 5.1 template) reviewed by a mentor.
- [ ] Write a results paragraph with uncertainty, a baseline comparison and limitations.

---

← Previous: [Module 09: Medical Image Datasets](MODULE_09_MEDICAL_IMAGE_DATASETS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 11: Evaluation Metrics](MODULE_11_EVALUATION_METRICS.md) →
