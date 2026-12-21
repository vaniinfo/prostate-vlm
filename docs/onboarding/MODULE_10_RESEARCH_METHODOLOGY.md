# Module 10: Research Methodology

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 6: Medical AI research | 4 hours | [Module 05](MODULE_05_MACHINE_LEARNING.md), [Module 08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md) | A6 (and I7) |

---

## 1. What are we learning?

This module covers how to turn a curious idea ("would CLIP work on prostate MRI?") into an experiment whose result someone else can trust and repeat. Topics:

- Research questions and hypotheses
- Experimental design: baselines, ablations, and independent, dependent and controlled variables
- Confounding variables and **shortcut learning**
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

Both research tracks need this:
- **Track A** compares existing medical VLMs. That only works with fair, identical evaluation conditions.
- **Track B** claims a prostate-specific model is better. That needs baselines, ablations and statistics.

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

### 4.2 Candidate Prostate-VLM research questions

These are **candidate questions** for the project. They are not completed work or established results.

| ID | Track | Candidate research question | Main metric |
|---|---|---|---|
| RQ-A1 | A | In zero-shot mode, do general medical VLMs (e.g. BiomedCLIP) separate csPCa from non-csPCa on PI-CAI T2W/ADC slices better than chance? | AUROC (chance = 0.5), with 95% CI |
| RQ-A2 | A | Which existing medical VLM's frozen image embeddings give the best patient-level csPCa AUROC with a linear probe? | AUROC with CI; paired comparison |
| RQ-A3 | A | Can a generative medical VLM (e.g. MedGemma) correctly answer simple, verifiable questions about prostate MRI slices (e.g. "which sequence is this?", "is there a focal lesion?")? | Accuracy vs a majority-class baseline |
| RQ-B1 | B1 | Does a prostate-specific CLIP trained on PI-CAI images + **annotation-derived text** improve patient-level csPCa AUROC (linear probe) over BiomedCLIP embeddings? | ΔAUROC with paired CI |
| RQ-B2 | B1 | Does adding ADC to T2W as image input improve image-text retrieval Recall@K? | Recall@1/5/10 |
| RQ-B3 | B1 | Does the B1 model still perform when label words (PI-RADS, Gleason) are removed from the text, or is it exploiting a text shortcut? | Drop in performance under text ablation |
| RQ-B4 | B2/B3 | *(Only if B2 data is approved.)* Does B1 pretraining followed by training on authentic de-identified reports (B3) outperform B2 training alone? | AUROC, Recall@K |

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
5. **A supervised CNN** trained directly on the labels: the "no language" comparison.

**Ablations for a Track B1 model:** T2W only vs T2W + ADC; with vs without label words in the text; fixed vs learned temperature; random initialisation vs pretrained encoders.

### 4.5 Confounders and shortcut learning

A **confounder** is related both to the input and to the outcome, so the model can succeed for the "wrong" reason. **Shortcut learning** means a model latches onto such an easy cue instead of the intended signal.

| Potential confounder / shortcut | Why it can mislead | How to check |
|---|---|---|
| **Centre / scanner** | Centres differ in image appearance *and* in cancer prevalence, so a model could recognise the hospital rather than the cancer | Report results per centre; leave-one-centre-out evaluation |
| **Prostate volume** | Large glands (often BPH) have lower PSA density and different csPCa rates. The model might just measure size. | Compare against a volume-only baseline; stratify results by volume |
| **PSA** | If PSA appears in the text, text-to-label matching can work without the image | Remove clinical numbers from text in an ablation |
| **Label words in annotation-derived text** | In B1, "PI-RADS 5" in the text is the label. Retrieval can succeed by matching a single word. | RQ-B3: ablate label words; test on images alone (linear probe) |
| **Slice position** | Lesion slices may sit mostly mid-gland, so a model can learn "mid-gland slice = positive" | Compare to a slice-position-only baseline; evaluate at patient level |
| **Templated text sameness** | Many negative cases get identical sentences, so a "wrong" retrieval may be equally correct | Treat identical texts as equivalent when computing Recall@K, and say so |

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
- **External validation:** test on data from a *different* source (another hospital, scanner or dataset, e.g. train on PI-CAI and test on Prostate158).

Performance usually drops on external data. That drop is the honest measure of generalisation.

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
- labels partly AI-derived, and biopsy reference standards are imperfect;
- 2D slices instead of full 3D volumes;
- no clinical validation, so nothing here is suitable for patient care.

## 6. Real project example

A planned Track A versus Track B comparison, mapped onto the methodology:

| Step | What we would do | Methodology concept |
|---|---|---|
| 1 | Freeze one patient-level, centre-aware split of PI-CAI | Controlled variable; leakage prevention |
| 2 | Extract embeddings from BiomedCLIP and our B1 model on the same slices | Identical conditions for baseline and method |
| 3 | Train a logistic-regression linear probe on train embeddings, choose its settings on validation | No test-set tuning |
| 4 | Aggregate slice predictions to the patient (e.g. max score) and compute AUROC once on test | Unit of analysis = patient |
| 5 | Paired bootstrap of the AUROC difference; 3 training seeds for the B1 model | Uncertainty, seed variation |
| 6 | Ablation: remove PI-RADS/Gleason words from the text and retrain | Shortcut check (RQ-B3) |
| 7 | Save everything through `ExperimentRun`; write the results paragraph + limitations | Reproducibility, reporting |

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

## 9. Hands-on exercise

From [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

- **A6**: ablation study. Compare T2W only vs T2W + ADC on the synthetic data, with several seeds, and report mean ± SD.
- **I7** (revisit): show how a leaky split inflates a metric.

**In-module activity (30 min):** pick one candidate question from Section 4.2 and write a one-page experiment plan using the template in Section 5.1. List at least two confounders and how you would check them. Bring it to your mentor review.

## 10. Knowledge check

Quick self-check:

1. In RQ-B2, what are the independent, dependent and controlled variables?
2. Why could a B1 CLIP model score highly on retrieval without learning anything about the images?
3. Why is a 95% CI more informative than "p < 0.05"?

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

## 12. Completion criteria

You have completed this module when you can:

- [ ] Turn a vague idea into a testable research question and falsifiable hypothesis.
- [ ] Identify independent, dependent, controlled and confounding variables in a Prostate-VLM experiment.
- [ ] Name at least three baselines and two ablations for a Track B1 model.
- [ ] Explain shortcut learning with annotation-derived text, and how to test for it.
- [ ] Explain a p-value and a 95% CI in plain words, and compute a bootstrap CI.
- [ ] Write a one-page experiment plan (Section 5.1 template) reviewed by a mentor.
- [ ] Write a results paragraph with uncertainty, a baseline comparison and limitations.

---

← Previous: [Module 09: Medical Image Datasets](MODULE_09_MEDICAL_IMAGE_DATASETS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 11: Evaluation Metrics](MODULE_11_EVALUATION_METRICS.md) →
