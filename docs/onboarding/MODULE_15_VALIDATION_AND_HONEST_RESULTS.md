# Module 15: Validation, Uncertainty and Honest Results (Phase 3, checkpoint 2)

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 7: Project-specific training | 5 hours | [Module 11](MODULE_11_EVALUATION_METRICS.md), [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md), [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) | P3 (and P2) |

---

## 1. What are we learning?

Module 14 explained how to compare models fairly. Since then, the project has produced its **first real results**: a supervised 3D CNN (experiment E1), two CLIP models, and several simple reference baselines. This module is about reading those results **honestly**: what they show, how sure we can be, and what they do *not* show.

| # | Idea | One-line version |
|---|---|---|
| 1 | The CNN baseline matters | Every fancier model must beat a plain supervised CNN on the same patients |
| 2 | AUROC with a confidence interval | 0.701 alone is not a result; 0.701 (0.646–0.756) is |
| 3 | Sensitivity, specificity and threshold transfer | A threshold chosen on one group of patients behaves differently on another |
| 4 | Validation scores can be too good | Picking the best of many noisy numbers gives a number that is too high |
| 5 | Cross-validation (protocol v2) | Choose using all 1,031 development patients, never the test set |
| 6 | Two kinds of uncertainty | Training seeds and patient sampling are different sources of wobble |
| 7 | Reproducibility | Same code, data, seed and settings must give the same result, bit for bit |
| 8 | Pretraining overlap | A model may already have seen our "test" data; "independent" must be earned |
| 9 | Label leakage and the reference standard | How a "negative" label was decided changes what a model can learn |
| 10 | Repeated descriptions | Our text has very few distinct sentences, so text-based learning has little to work with |
| 11 | Measurements vs interpretation | A model that scores as well as "gland size" has not shown it sees cancer |
| 12 | Zero-shot CLIP failed | Naming an MRI sequence is not the same as understanding cancer |

All the numbers in this module are **aggregate** project results (counts, AUROCs, intervals). No patient identifiers or images appear anywhere.

## 2. Why does it matter to Prostate-VLM?

Phase 3 has two checkpoints.

- **Checkpoint 1** trained the first baseline, **E1**: a 3D ResNet-18 trained from scratch to predict clinically significant prostate cancer (csPCa) from biparametric MRI. It was trained in four input variants (T2W + HBV + ADC, T2W, ADC, HBV).
- **Checkpoint 2** asked whether those numbers can be trusted, and what they mean.
  - The answers changed the evaluation protocol from **v1** to **v2**.
  - A clean-commit rerun was added to check reproducibility.
  - The CLIP benchmark was run.
  - The text plan for Study 2 was reviewed (the Track B feasibility review).

Several findings were uncomfortable. The validation score was too optimistic. Thresholds did not transfer. Zero-shot CLIP scored at chance. And a single number, the size of the prostate gland, did about as well as every image model. **Reporting these findings honestly is the result.** A research group that hides them produces papers that do not survive the next hospital's data.

Sources: [EVALUATION_PROTOCOL.md](../EVALUATION_PROTOCOL.md), [EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md), [BASELINE_MODELS.md](../BASELINE_MODELS.md), [VLM_BENCHMARK_RESULTS.md](../VLM_BENCHMARK_RESULTS.md), [PRETRAINED_ENCODER_VERIFICATION.md](../PRETRAINED_ENCODER_VERIFICATION.md), [TRACK_B_FEASIBILITY_REVIEW.md](../TRACK_B_FEASIBILITY_REVIEW.md) and [PHASE_3_EXPERIMENT_PLAN.md](../PHASE_3_EXPERIMENT_PLAN.md).

## 3. Prerequisite knowledge

- AUROC, sensitivity, specificity, PPV, bootstrap confidence intervals ([Module 11](MODULE_11_EVALUATION_METRICS.md))
- Train / validation / test, overfitting ([Module 05](MODULE_05_MACHINE_LEARNING.md))
- Seeds, configs, run records, Git commits ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md))
- Baselines, linear probes, zero-shot classification, the external lock, repeated texts ([Module 14](MODULE_14_BASELINES_AND_EVALUATION.md))

## 4. Conceptual explanation

### 4.1 Why the CNN baseline matters

**Intuition.** Before you say a new running shoe makes people faster, you time the same runners in ordinary shoes.

**In the project.** E1 is the "ordinary shoe". It is a standard 3D CNN, trained only with the patient-level label (csPCa yes or no). It uses no text, no pretraining and no lesion masks. Here are its results on the research test cohort (444 patients, 126 with csPCa), under protocol v1:

| Variant | Inputs | Test AUROC (95% CI) |
|---|---|---|
| E1-a | T2W + HBV + ADC | **0.701** (0.646–0.756) |
| E1-b | T2W | 0.721 (0.668–0.772) |
| E1-c | ADC | 0.725 (0.674–0.775) |
| E1-d | HBV | 0.685 (0.630–0.739) |

Every later model is compared with these numbers on the **same patients**: the CLIP probes, the prostate-specific encoders and any Study 2 model. In Phase 3 so far, the CLIP linear probes reached 0.637–0.709. That is **not better** than this plain CNN. Without E1 we could not have said so.

> **Simplification alert:** E1 is a *weak* CNN on purpose. It uses one seed, simple augmentation, no pretraining and no lesion masks. Lesion-supervised detectors, like the PI-CAI challenge baselines, are a stronger reference that we have not trained ([BASELINE_MODELS.md](../BASELINE_MODELS.md) §8).

### 4.2 AUROC and its confidence interval

**Intuition.** If you survey 30 classmates, you get an estimate of the school's opinion, not the exact answer. Survey another 30 and the number changes.

**Technical.** A **95% confidence interval (CI)** is a range built by a method that, in repeated studies, contains the true value about 95% of the time. The project uses the **patient bootstrap**:

1. Resample the 444 test patients with replacement.
2. Recompute the AUROC.
3. Repeat 2,000 times.
4. Take the middle 95% of the results.

**In the project.** E1-a's test AUROC is **0.701 (0.646–0.756)**. Read it as: "our best guess is 0.70, and values from about 0.65 to 0.76 are consistent with the data." The interval is 0.11 wide because only 126 test patients have csPCa.

- **Overlapping intervals are not a test.** To compare two models on the *same* patients, use a **paired** test such as DeLong's test. It uses the fact that both models scored the same people.
- **E1 example.** The four E1 variants differ by up to 0.04, but no difference from E1-a is significant (DeLong p ≥ 0.38).
- **"Not significant" does not mean "equal".** It means that this test set is too small to tell them apart.

### 4.3 Sensitivity, specificity and threshold transfer

**Intuition.** A smoke alarm can be set to go off at the faintest smoke. It will then catch every fire (high sensitivity), but it will also go off every time you make toast (low specificity).

**In the project.** The pre-declared operating point is **sensitivity ≥ 0.90**, because in a screening-like setting missing csPCa is worse than a false alarm. E1-a's threshold was chosen on the validation split (148 patients, **42 with csPCa**):

- **Validation.** Sensitivity 0.90 means catching at least 38 of the 42 positives. So **one patient moves sensitivity by 2.4 percentage points** (1/42 = 0.024).
- **Test.** The same thresholds gave sensitivities of **0.84–0.92** across the four variants, instead of the 0.90 target.
- **E1-a's test numbers in people:**
  - Sensitivity 0.857 = 108 of 126 cancers found, 18 missed.
  - Specificity 0.318 = only 101 of 318 patients without csPCa correctly cleared.
  - That leaves 217 false alarms, so PPV is 108 / 325 = 0.33.

Two lessons:

1. **AUROC does not pick a threshold.** At AUROC 0.70, demanding 90% sensitivity costs a lot of specificity.
2. **A threshold is a number fitted to data**, just like a model weight. Fitted on 42 positives, it is noisy. Protocol v2 therefore *measures* how well thresholds transfer (section 4.5) instead of assuming they do.

### 4.4 Why a high validation score may not generalize

**Intuition.** Ask 40 students to flip a coin 42 times, and award a prize to whoever gets the most heads. The winner will probably have about 28 heads, not the 21 you expect from a fair coin. That does not mean their coin is special: **you picked the maximum of 40 noisy numbers.** This is sometimes called the *winner's curse*.

**In the project.**

- **What v1 did.** E1-a trained for 40 epochs. The epoch with the best validation AUROC was kept (epoch 24). Its validation AUROC was **0.789**.
- **What happened on test.** On the test cohort the same model scored **0.701**, a drop of 0.088.
- **Why.** The validation split has only 42 positives, so each epoch's validation AUROC is noisy. Taking the maximum of 40 noisy values picks an epoch that was *lucky* on those 42 patients.
- **It can go the other way.** E1-b had validation 0.704 and test 0.721. Noise works in both directions. Selection makes the chosen number too high **on average**, not every time.

In exercise P3.2 you simulate this with a model whose true AUROC is 0.70 at *every* epoch. The selected validation score still comes out near 0.74. A gap larger than 0.08, like E1-a's, happens in about a quarter of simulated studies. So E1-a's gap needs no special explanation: it is what small-validation selection does.

> **Rule.** The score used to *choose* something (an epoch, a threshold, a prompt, a model) is biased. Report a score from data that played no part in the choice.

### 4.5 Cross-validation: protocol v2

Protocol v2 replaces the single 148-patient validation split with **5-fold cross-validation** over all **1,031 development patients (292 with csPCa)**. The test cohort is never part of it. The design is in [EVALUATION_PROTOCOL.md §4](../EVALUATION_PROTOCOL.md#4-selection-rules-development-data-only-v2), and the code is [`src/prostate_vlm/training/cv.py`](../../src/prostate_vlm/training/cv.py).

```text
1,031 development patients, split once into 5 folds (206-207 patients, 58-59 csPCa each)

  run 1:  [ held out ] [  train   ] [  train   ] [  train   ] [  train   ]
  run 2:  [  train   ] [ held out ] [  train   ] [  train   ] [  train   ]
  run 3:  [  train   ] [  train   ] [ held out ] [  train   ] [  train   ]
  run 4:  [  train   ] [  train   ] [  train   ] [ held out ] [  train   ]
  run 5:  [  train   ] [  train   ] [  train   ] [  train   ] [ held out ]

Every patient is held out exactly once -> all 292 positives help the choice.
```

| Rule | What it means | Why |
|---|---|---|
| **Patient-level folds** | All exams of a patient go to the same fold | Otherwise the model could recognise a patient it trained on |
| **Stratified** | Each fold has about the same share of csPCa (58–59 positives) | Folds are comparable |
| **Fixed folds for everyone** | One fold file (`picai_dev_cv5_v1`, seed 20261221, hash `038b0d23825d504b`) is used by every model, input and seed | Comparisons are *paired*: differences come from the models, not from different splits |
| **Epoch choice** | Average the 5 per-fold AUROCs at every epoch. Smooth that curve with a 3-epoch moving average. Take the epoch where the smoothed curve is highest | Averaging and smoothing make the curve much less noisy than one 42-positive validation curve |
| **Threshold check** | Choose the sensitivity-0.90 threshold on 4 folds, apply it to the 5th, and repeat for every fold | This *measures* how much sensitivity a transferred threshold really gets |
| **Configuration choices** | Inputs, prompts and probe settings are chosen by the CV score, never by test | The test set stays a report, not a referee |
| **Pre-declared and recorded** | Every choice is written to the experiment registry and committed **before** the test evaluation | Nobody can quietly change the rules after seeing the answer |

**Why 5 folds and not 3?** Each fold model trains on 834–839 exams. That is close to the final model (1,046 exams), so the choice is made in a similar data regime. With 3 folds it would be about 700 exams.

**An honest admission.** The 444-patient test cohort was already looked at in checkpoint 1. The protocol therefore says it **cannot be called untouched**. From v2 on it is only used to *report* final configurations, never to choose between them, and every look at it is listed in the registry ([EVALUATION_PROTOCOL.md §4.5](../EVALUATION_PROTOCOL.md#45-status-of-the-internal-test-cohort)).

### 4.6 Training-seed variability vs patient-sampling uncertainty

Two different things make a result wobble.

| Source | What changes | How the project measures it |
|---|---|---|
| **Training variability** | Random starting weights, the order of training examples, random augmentation | Train ≥ 3 seeds on the *same* folds and test patients; report mean ± SD across seeds |
| **Patient sampling** | *Which* patients happened to be in the test set | 95% patient bootstrap CI of each run, plus the spread of per-fold AUROCs within CV |

They answer different questions:

- **Seeds** ask: "If I trained again, would I get the same model?"
- **The bootstrap** asks: "If I had tested on different patients from the same population, would I get the same AUROC?"

A single-seed result with a narrow bootstrap CI can still be fragile if another seed gives a quite different number. E1 under v1 used **one seed**, so its CIs cover patient sampling only ([EVALUATION_PROTOCOL.md §4.6](../EVALUATION_PROTOCOL.md#46-seeds-and-the-two-kinds-of-uncertainty)).

In exercise P3.6, five seeds give a seed SD of about 0.014. The bootstrap CI half-width is about 0.05. For a test set of this size, patient sampling is usually the bigger source, but both must be reported.

**Protocol v2 multi-seed results**, copied from [EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md) on 2026-12-24. Each locked configuration was retrained once and evaluated once on the 444-patient research test set. This was the set's second look, so it is not untouched.

| Configuration | CV mean fold AUROC, mean ± SD over seeds | Selected epoch per seed (42/43/44) | Test AUROC per seed (95% CI) | Seed SD of test AUROC |
|---|---|---|---|---|
| E1 v2, T2W + HBV + ADC | 0.703 ± 0.009 | 27 / 25 / 25 | 0.705 (0.651–0.759) / 0.685 (0.628–0.738) / 0.712 (0.658–0.768) | 0.014 |
| E1 v2, ADC | 0.674 ± 0.007 | 25 / 24 / 24 | 0.720 (0.666–0.772) / 0.749 (0.699–0.796) / 0.676 (0.624–0.728) | 0.037 |
| E1 v2, T2W | 0.658 ± 0.012 | 19 / 18 / 23 | 0.685 (0.635–0.738) / 0.700 (0.644–0.753) / 0.657 (0.600–0.710) | 0.022 |
| E1 v2, HBV (**selected** by the pre-declared tolerance rule) | 0.727 ± 0.009 | 22 / 27 / 22 | 0.678 (0.622–0.733) / 0.735 (0.686–0.784) / 0.725 (0.672–0.774) | 0.030 |

Notice the two kinds of uncertainty here.
- **Seed SD** of the CV AUROC is about 0.01.
- **Patient sampling** is much larger: the 95% CI of a single run's pooled out-of-fold AUROC is about 0.07 wide.

Things to notice:

- **HBV under v1 vs v2.** HBV had the *lowest* test AUROC under v1 (0.685). The v2 selection did not look at that number. On test, HBV scored 0.713 ± 0.030, close to its CV estimate.
- **What test shows about the four inputs.** On test the four inputs are not distinguishable: every confidence interval overlaps.
- **Gland volume.** No input is clearly better than gland volume alone (0.688).
- **Seed SD is bigger on test.** It is about 0.03, bigger than in CV, because one retrained model varies more than an average of five fold models.
- **The threshold did not transfer reliably.** The sensitivity-0.90 threshold from CV gave test sensitivities from 0.68 to 1.00, because each retrained model's scores shifted.

Honest reporting means writing all of this down. Do not quietly re-tune the threshold on test.

> **Do not** fill this table from memory or from unfinished runs. Copy it from [EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md) once the runs are recorded there.

### 4.7 Reproducibility: the same result, bit for bit

**Technical.** A result is *reproducible* if the same code, data, configuration, seed and software produce the same output.

**In the project.** E1-a was rerun from the clean commit `7b29e62` (`git.dirty = false`), with the same config and seed 42 ([EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md), "Reproducibility check"):

| Checked | Result |
|---|---|
| Dataset and cohort hashes | identical |
| Package versions, driver, GPU | identical |
| Best-epoch weights | **bitwise identical** (every number equal) |
| Training curves, all 40 epochs | identical |
| Prediction files | **byte-identical** |
| Test AUROC | 0.7010 (0.646–0.756) in both |
| Training time | 475 s → 453 s (the only difference) |

Why it matters:

- **The original run is trustworthy.** It was made with uncommitted code ("dirty"). The rerun from committed code shows that the recorded numbers really come from that code.
- **Later differences mean something.** If a later experiment differs, the difference comes from the change that was made, not from hidden randomness.
- **Wall-clock time is not reproducible.** It depends on what else the GPU is doing, so it is reported but never compared strictly.

In exercise P3.7 you train a tiny model twice with the same seed and `deterministic=True`, and get the same weights and the same prediction hash. A different seed gives a different hash.

### 4.8 Pretraining overlap: "independent" must be earned

**Intuition.** If a student saw the exam questions last week, a perfect score does not show they learned the subject.

**In the project.** Several prostate MRI foundation models were pretrained on public datasets, including the very datasets we use. [PRETRAINED_ENCODER_VERIFICATION.md](../PRETRAINED_ENCODER_VERIFICATION.md) §4 checked the primary papers:

| Encoder | PI-CAI (our development and test data) | UCLA Prostate-MRI-US-Biopsy (our external cohort) |
|---|---|---|
| ProFound | **Pretrained on it** (confirmed) | **Unknown** (a TCIA collection is not named; high risk) |
| Triad | **Pretrained on it** (confirmed) | **Pretrained on it** (confirmed) |
| ProViCNet | Not trained on it, but **evaluated on it by its authors** | Not trained on it, but **evaluated on it by its authors** |

Consequences:

- A good ProFound or Triad result on PI-CAI is not evidence of generalisation, because the encoder has seen those images.
- Even ProViCNet's results are only "**not trained on, but previously evaluated on by the model's authors**". Once authors have seen results on a cohort, their design choices may have been influenced by it.
- The word "**independent**" or "**external**" must be *earned* by checking what each model saw, not assumed.
- The same rule applies to us. Our own test cohort has been looked at (section 4.5), so it is not untouched either.

### 4.9 Label leakage and the reference standard

**Technical.** The **reference standard** is how the "true" label was decided. In PI-CAI, a csPCa-positive label comes from a biopsy or surgery. A negative label can come from a negative biopsy, **or** from an MRI read of PI-RADS ≤ 2 with no biopsy at all.

**In the project** ([TRACK_B_FEASIBILITY_REVIEW.md](../TRACK_B_FEASIBILITY_REVIEW.md)):

- **468 of the 1,075 csPCa-negative exams (43.5%) were never biopsied.** All of them were read as PI-RADS 1 or 2.
  - For these patients, the radiologist's MRI read *is* the label. Nobody looked for cancer with a needle.
- **The highest radiologist PI-RADS score predicts the label with AUROC 0.870.** That sounds excellent, but part of it is circular: low PI-RADS was used to *define* many of the negatives.
- **On biopsy-verified patients only** (n = 304, 126 positive), the same PI-RADS AUROC drops to **0.776**.
- **Expert lesion masks exist only for positive cases** (425 of 425 positives, 0 of 1,075 negatives). Any text built from the masks therefore tells you the label just by existing. The mask-derived ("full") text reaches a text-only AUROC of **0.953**. That is **label leakage**: the input contains the answer.

**What the project does about it:**

- Models are also reported on the **biopsy-verified subset**. Every CLIP probe and CNN lost 0.02–0.07 AUROC there.
- Training on mask-derived text is treated as what it is: training on the outcome, not on a label-free description.
- The PI-RADS AUROC is reported as a *context reference*, not as a competitor, because it needs a radiologist's read.

In exercise P3.8 you build a toy cohort with the same rules and watch PI-RADS look better against the label than against the (toy-only) truth.

### 4.10 Repeated descriptions: very little text to learn from

Module 14 (section 4.8) showed that CLIP-style training needs many *different* image–text pairs. The checkpoint-2 review measured how different our texts really are:

- **Label-free text has only 4 distinct sentences.** They cover 1,095, 330, 67 and 8 exams. Two random exams share the same sentence with probability **0.583**. In a batch of 32, about 18 of the 31 "negatives" are actually the same text. On its own, the text predicts csPCa only weakly (AUROC 0.554).
- **Radiology-only text has 73 distinct versions, but most of the variety is just numbers.** Here is what happens when information is removed step by step:

| What is kept | Distinct texts (PI-CAI) | Distinct texts (external) |
|---|---|---|
| Full text | 73 | 68 |
| Ignoring lesion order | 49 | 56 |
| Lesion count + highest PI-RADS | 17 | 34 |
| **Highest PI-RADS only** | **5** | 17 |
| Which concepts appear, no values | **1** | 8 |

So the 73 PI-CAI texts are essentially **5 PI-RADS values** wearing different clothes. A text encoder trained on them is mostly learning a 5-level score, and that score is partly the label itself (section 4.9).

### 4.11 Measurements vs interpretation: always compare with simple baselines

**Intuition.** A thermometer that reads 38 °C is a measurement. "The patient has the flu" is an interpretation. Many other things also cause 38 °C.

**In the project.** The AI-measured **prostate gland volume alone** gave a test AUROC of **0.688 (0.638–0.743)**. (Smaller gland = higher risk, with the direction fixed on development data.) That is just one number per patient, with no training at all. Compare:

| Method | Test AUROC |
|---|---|
| Gland volume alone | 0.688 (0.638–0.743) |
| E1 CNNs (v1, 4 inputs) | 0.685–0.725 |
| CLIP linear probes (8 model/input combinations) | 0.637–0.709 |

- **No significant difference.** No CLIP probe differs significantly from gland volume (all DeLong p ≥ 0.08).
- **The probes track gland size.** Their scores correlate with small gland size (Spearman 0.33–0.71).
- **Inside a size group, the CNN still ranks above chance.** It reaches AUROC of about 0.59–0.75 *within* gland-volume tertiles (thirds), across its 4 input variants; E1-a gets 0.62, 0.67 and 0.65. So the CNN uses more than size alone, but how much more is still unknown. (Source: the local aggregate report `outputs/reports/reference_analyses_e1_v1.json`.)

**Why would gland size predict csPCa?** In PI-CAI, smaller glands had a higher csPCa rate. One likely explanation (not tested here): large glands are often enlarged by benign growth (BPH), and biopsy needles sample a smaller share of a large gland. Either way, it is a real pattern in the data, but it is not "seeing the tumour".

**The lesson.** "The model scored 0.70" is a *measurement*. "The model recognises cancer on MRI" is an *interpretation*. It needs evidence that the model does better than simple quantities such as size, age or PI-RADS. The project now **pre-declares** a gland-volume comparison for every v2 model ([PHASE_3_EXPERIMENT_PLAN.md](../PHASE_3_EXPERIMENT_PLAN.md)):

1. A DeLong test against volume alone.
2. AUROC within volume tertiles.
3. The incremental value of [volume + model] over [volume].

You will do all three in exercise P3.5.

### 4.12 Zero-shot CLIP failed, and why that is useful to know

**What was tested** ([VLM_BENCHMARK_RESULTS.md](../VLM_BENCHMARK_RESULTS.md)). Two CLIP models were used *zero-shot*: no training, just comparing image slices with prompts such as "clinically significant prostate cancer" vs "without …". The models were general-domain **OpenCLIP** and biomedical **BiomedCLIP**.

- **Zero-shot test AUROC: 0.42–0.54** for every model, every input and every prompt pair. That is chance level.
- **BiomedCLIP on T2W scored 0.423 (0.367–0.479)**, which is *below* chance. Its "cancer" prompts pointed slightly toward the *non*-csPCa images.

**But BiomedCLIP does recognise MRI sequences:**

| Input sequence | Picked the right sequence name |
|---|---|
| T2W | **99.8%** |
| ADC | **99.7%** |
| HBV (high-b-value diffusion) | 10%: it called it "ADC" **90%** of the time |

**The lesson.** Matching a picture to the name of its MRI sequence is a *visual style* task: T2W and ADC look very different. Detecting csPCa needs fine detail within the gland. **Recognising a sequence name is not evidence of understanding prostate pathology.** And when the same frozen features are given to a trained linear probe (0.637–0.709), they do no better than gland size.

## 5. Technical explanation

### 5.1 The cross-validation tools in `prostate_vlm.training.cv`

| Function | What it does | Used in P3 part |
|---|---|---|
| `make_folds(eval_cohort, k, seed)` | Assigns each **patient** to one of `k` folds, stratified by label, deterministic for a given seed | 1, 2, 3 |
| `folds_hash(folds)` | A short fingerprint of a fold assignment, so two people can check they use the same folds | 1 |
| `select_epoch(per_fold_auroc, window=3)` | From a `[folds, epochs]` AUROC table: mean over folds, centred moving average, argmax. Returns `(epoch, smoothed_curve)` | 2 |
| `threshold_transfer(y, s, fold, rule, target)` | Chooses a threshold on `k-1` folds and applies it to the held-out fold, for every fold. Reports per-fold and pooled sensitivity and specificity, and the threshold SD | 3 |
| `crossfit_calibration`, `run_cv`, `run_final`, `run_official` | Calibration, full CV training, the final refit and the official-fold stage (need the real data and a GPU; read only) | — |

`prostate_vlm.training.cv` imports PyTorch, so exercise P3 needs the `ml` extra installed.

### 5.2 How a protocol v2 experiment runs

1. **Make the folds once** (`scripts/make_cv_folds.py`), record their hash, and commit.
2. **Train 5 fold models per seed** with the E1 recipe (`configs/cv_cnn3d.yaml`), recording held-out AUROC after every epoch.
3. **Select** the epoch (`select_epoch`), fit Platt calibration and the sensitivity-0.90 threshold on pooled out-of-fold scores, and measure threshold transfer.
4. **Write the selection** to [EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md) and commit it.
5. **Refit** one final model on all development patients, stopping at the selected epoch.
6. **Evaluate on test once**. Report against the 0.90 target, against gland volume, and on the biopsy-verified subset.

### 5.3 A checklist for reading any result in this project

- [ ] Which cohort, how many patients, how many positives?
- [ ] Which protocol (v1 or v2), and was the number used for any choice?
- [ ] Is there a CI? Is a comparison paired (DeLong) on the same patients?
- [ ] How many seeds?
- [ ] What did the model see during pretraining?
- [ ] How was the label decided (biopsy or MRI read)? Is there a biopsy-verified result?
- [ ] Does it beat the simple baselines (gland volume, E1)?
- [ ] Which statements are *observed*, and which are *interpretation*?

## 6. Real project example: the E1-a story, in order

| Step | What happened | What it taught |
|---|---|---|
| 1 | E1-a trained under v1: validation AUROC 0.789 at epoch 24, test 0.701 (0.646–0.756) | Validation optimism (4.4) |
| 2 | Test sensitivity was 0.84–0.92 across variants, not 0.90; specificity was low (E1-a 0.318) | Thresholds do not transfer exactly (4.3) |
| 3 | The four input variants did not differ significantly (DeLong p ≥ 0.38) | Paired tests and "not significant ≠ equal" (4.2) |
| 4 | Protocol v2 (5-fold CV, pre-declared) replaced v1 *before* any new test evaluation | Choose on development data only (4.5) |
| 5 | E1-a rerun from clean commit `7b29e62`: bitwise-identical weights | Reproducibility (4.7) |
| 6 | CLIP benchmark: zero-shot 0.42–0.54; probes 0.637–0.709 | Zero-shot failed; probes no better than E1 (4.12) |
| 7 | Gland volume alone: 0.688; probes no different | Measurement vs interpretation (4.11) |
| 8 | Gland-volume comparison **pre-declared** for every v2 model | Decide the rules before seeing the answer |
| 9 | Track B review: 43.5% of negatives unbiopsied; PI-RADS 0.870 → 0.776; 73 texts ≈ 5 values | Reference standard and repeated text (4.9, 4.10) |

Notice step 8: after a surprising finding, the team did not quietly add a new analysis to the final results. They **wrote down the rule first**, in a committed document, and only then applied it to new models.

## 7. Visual explanation

```mermaid
flowchart LR
    DEV["Development pool<br/>1,031 patients, 292 csPCa"] --> FOLDS["5 fixed patient-level folds<br/>(same for every model)"]
    FOLDS --> CV["Train 5 fold models per seed<br/>held-out AUROC every epoch"]
    CV --> SEL["Select: epoch (smoothed mean),<br/>calibration, threshold;<br/>measure threshold transfer"]
    SEL --> REG["Write choices to the registry<br/>and commit"]
    REG --> FINAL["Refit on all development data"]
    FINAL --> TEST["Test cohort: 444 patients<br/>report once; never choose"]
    TEST --> CMP["Compare: E1, gland volume,<br/>biopsy-verified subset"]
    EXT["External cohort<br/>(locked)"] -.->|"only after a lock"| CMP
```

*Caption: protocol v2. Everything that is chosen is chosen on the left side, on development data. The test cohort only reports. The external cohort can be evaluated only after its lock (Module 14, section 4.6).*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Validation AUROC 0.789, so the model is about 0.79." | That number was used to pick the epoch, so it is biased upward. The test AUROC was 0.701. |
| "We set sensitivity to 0.90, so it is 0.90." | It was 0.90 on 42 validation positives. On test it was 0.84–0.92. A threshold must be checked on data it was not fitted on. |
| "The CIs overlap, so the models are the same." | Use a paired test on the same patients. And "not significant" means "cannot tell apart with this data", not "equal". |
| "One seed is enough if the CI is narrow." | The bootstrap CI covers patient sampling only. Training-seed variability needs several seeds. |
| "Same seed, so of course it reproduces." | Only with the same code, data, software, hardware settings and deterministic algorithms. The project checked this with a clean-commit rerun. |
| "A foundation model pretrained on 5,000 patients will generalise to our data." | Check whether those 5,000 include our test data. For ProFound and Triad they include PI-CAI. |
| "PI-RADS gives AUROC 0.870, so radiologists are almost perfect here." | Many negatives were *defined* by low PI-RADS. On biopsy-verified patients it is 0.776. |
| "73 distinct texts is plenty of variety." | They reduce to 5 highest-PI-RADS values. |
| "AUROC 0.70 shows the model sees cancer." | Gland volume alone gets 0.688. Compare with simple baselines before interpreting. |
| "BiomedCLIP knows prostate MRI: it names the sequences 99.8% correctly." | Its zero-shot csPCa AUROC is at or below chance. Naming a sequence is not detecting cancer. |

## 9. Hands-on exercise

**Exercise P3 — Validation, cross-validation and simple baselines** ([HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md#p3--validation-cross-validation-and-simple-baselines)). Using the project's real `training.cv` and `evaluation.metrics` functions on synthetic data, you will:

1. Make patient-level folds.
2. Simulate validation optimism under v1 vs v2.
3. Measure threshold transfer.
4. Compute AUROC CIs and a DeLong test.
5. Beat (or fail to beat) a gland-volume baseline.
6. Separate seed variability from sampling uncertainty.
7. Reproduce a training run bit for bit.
8. See a reference-standard effect.

Starter: [`exercises/phase3_validation.py`](exercises/phase3_validation.py). Needs PyTorch. About 3 hours.

## 10. Knowledge check

Quick self-check:

1. Why was E1-a's validation AUROC (0.789) higher than its test AUROC (0.701)?
2. In protocol v2, what is the only thing the test cohort is used for?
3. Gland volume alone scores 0.688. What does that tell you about a model that scores 0.70?

Full set: [Knowledge checks → Module 15](KNOWLEDGE_CHECKS.md#module-15)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [EVALUATION_PROTOCOL.md §4](../EVALUATION_PROTOCOL.md#4-selection-rules-development-data-only-v2) | The exact v2 rules, including why v1 was replaced |
| [EXPERIMENT_REGISTRY.md](../EXPERIMENT_REGISTRY.md) | Every run, its settings and results; the reproducibility check |
| [BASELINE_MODELS.md](../BASELINE_MODELS.md) | The E1 CNN: input, architecture, training, limitations |
| [VLM_BENCHMARK_RESULTS.md](../VLM_BENCHMARK_RESULTS.md) | CLIP zero-shot, probes, prompt sensitivity, sequence alignment, gland-volume reference |
| [PRETRAINED_ENCODER_VERIFICATION.md](../PRETRAINED_ENCODER_VERIFICATION.md) §4 | Which encoder saw which dataset, with quoted evidence |
| [TRACK_B_FEASIBILITY_REVIEW.md](../TRACK_B_FEASIBILITY_REVIEW.md) | Reference standard, label leakage and text diversity, measured |
| [`src/prostate_vlm/training/cv.py`](../../src/prostate_vlm/training/cv.py) | The fold, epoch-selection and threshold-transfer code (read the docstrings) |
| [Varma & Simon, 2006 (*BMC Bioinformatics*)](https://doi.org/10.1186/1471-2105-7-91) | Why choosing settings on the same data you report on gives optimistic results |
| [Roberts et al., 2021 (*Nature Machine Intelligence*)](https://www.nature.com/articles/s42256-021-00307-0) | How weak baselines and leakage mislead medical AI studies |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain why E1 is the comparator for every later model, and read its AUROC with the CI.
- [ ] Convert sensitivity and specificity into numbers of patients for the 444-patient test cohort.
- [ ] Explain, with the coin-flip example, why the best of 40 validation scores is optimistic.
- [ ] Describe the five protocol-v2 rules (patient-level folds, fixed folds, smoothed epoch choice, threshold transfer, pre-declaration).
- [ ] Say which kind of uncertainty seeds measure and which the bootstrap measures.
- [ ] List what the clean-commit rerun checked.
- [ ] State the pretraining overlap of ProFound, Triad and ProViCNet with PI-CAI and UCLA.
- [ ] Explain why PI-RADS falls from 0.870 to 0.776 on biopsy-verified patients.
- [ ] Explain why gland volume is a necessary baseline, and why zero-shot sequence naming is not evidence of cancer detection.
- [ ] Complete exercise P3.

---

← Previous: [Module 14 — Baselines and Fair Evaluation](MODULE_14_BASELINES_AND_EVALUATION.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Contribution Guide](CONTRIBUTION_GUIDE.md) →

<!-- Maintainers: aggregate numbers from EXPERIMENT_REGISTRY.md, EVALUATION_PROTOCOL.md §4, VLM_BENCHMARK_RESULTS.md, PRETRAINED_ENCODER_VERIFICATION.md §4, TRACK_B_FEASIBILITY_REVIEW.md and outputs/reports/reference_analyses_e1_v1.json (within-tertile AUROCs), checked 2026-12-21 at commit 9db496e. Fill the TODO(results) table in 4.6 only from the registry once v2 multi-seed runs are final. -->
