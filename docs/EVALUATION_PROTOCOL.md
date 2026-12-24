# Evaluation protocol (Phase 3)

Status:
- **v1** was implemented on 2026-12-21. Code: `src/prostate_vlm/evaluation/`
  (tests: `tests/test_evaluation.py`).
- **v2** (2026-12-22) replaces single-split model selection with
  cross-validation on development data (§4). It was written and committed
  **before** any v2 comparative experiment was run. Code:
  `src/prostate_vlm/training/cv.py` (tests: `tests/test_cv.py`).

This protocol applies to every Phase 3 experiment: the CNN baselines,
pretrained encoders, CLIP models and the VQA pilot. It is fixed *before* any
external result exists.

## 1. Evaluation units and tasks

| Task | Unit | Applies to | Metrics |
|---|---|---|---|
| Patient-level csPCa classification | patient (one exam per patient in every evaluation cohort) | all models that output one score per exam | §3 |
| Lesion-level detection | lesion candidate (3-D connected region) | **only** models that output lesion candidates or detection maps | §6 |
| Lesion-level characterization | reference lesion | only when lesion-to-label links exist (PI-CAI: not available, see [ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md)) | per-lesion AUROC |
| Frozen-encoder linear probe | patient | pretrained encoders (3C) and CLIP image encoders (3D) | §3; probe fitted and regularization chosen inside the development CV (§4) |
| Zero-shot | patient | CLIP models | §3 + prompt sensitivity (§7) |
| Image–text retrieval | exam ↔ canonical text group | CLIP models, Study 2 | recall@k (multi-positive), always with the chance level |
| VQA | question | Gemma / MedGemma pilot (3E) | §8 |

**Lesion metrics are never applied to patient-only models.**
- `ExamDetections` refuses inputs that are not candidate lists. The error is
  `NotLesionLevelError`.
- A patient score is not turned into fake lesion candidates.

## 2. Cohorts

All cohorts are defined once, in `data/splits/eval_cohorts_v1.json`. That file
contains exam keys, so it is local only and never committed.

**How cohorts are protected.**
- Every cohort has a content hash, and `load_cohorts` verifies it.
- Every result file records the cohort name and hash.
- `check_same_cohort` refuses to compare results computed on different
  cohorts.

| Cohort | Role | Patients | csPCa+ | Prevalence | Hash (16) |
|---|---|---|---|---|---|
| `picai_research_train` | development: training (all exams of training patients) | 883 (895 exams) | 253 exams | 0.283 | `259cec3782a696f4` |
| `picai_research_val` | development: model/threshold/prompt selection | 148 | 42 | 0.284 | `cdbbc709b46ccf9d` |
| `picai_research_test` | development: held-out internal test (**already observed**, see §4.5) | 444 | 126 | 0.284 | `4be8ea72c3ce654d` |
| `picai_dev_pool_all` | v2 CV training side: all exams of research train + val patients | 1,031 (1,046 exams) | 296 exams | 0.283 | `958cf7395adf4a0b` |
| `picai_dev_pool_eval` | v2 CV held-out side: earliest exam per pool patient | 1,031 | 292 | 0.283 | `9f9b726fdaa9cc29` |
| `picai_official_fold{0..4}` | official PI-CAI 5-fold validation folds (earliest exam per patient) | 295 / 295 / 295 / 294 / 296 | 86 / 77 / 87 / 78 / 90 | ≈ 0.29 | in the file |
| `external_primary` | external test, 180-day window | 750 | 382 | 0.509 | `bd4867ba63e89fd1` |
| `external_secondary` | external robustness | 793 | 413 | 0.521 | `0a47297d5611a083` |

**Exclusion before any cohort.** One PI-CAI exam is excluded from all
cohorts. In that exam the AI gland and zonal masks disagree by more than
20 mm, so automated preprocessing failed. The rule is label-independent. See
[PHASE_3_SUMMARY.md](PHASE_3_SUMMARY.md) §1.

**Two PI-CAI protocols, kept separate.**
1. **Research protocol.**
   - Our patient-level train/val/test split.
   - It is the primary protocol for all comparisons in this project.
2. **Official-fold protocol.**
   - The public PI-CAI 5-fold split from `picai_baseline` (commit `2f31d8e`).
   - Verified properties:
     - 0 exams missing from or extra to the marksheet;
     - 0 patients in more than one fold;
     - repeated exams of a patient always fall in the same fold.
   - It is used only to report results comparable in *form* to the public
     baseline.

Results from the two protocols are never pooled or mixed in one table.

**No leaderboard equivalence claims.**
- The PI-CAI leaderboard uses a hidden test set with its own reference
  standard.
- It ranks with a combined score: patient-level AUROC plus lesion-level
  average precision, divided by 2.
- Leaderboard models are typically trained with lesion annotations.
- Our results are on public data with different evaluation units, reference
  standards and (for patient-only models) metrics.
- We never claim equivalence with leaderboard numbers.

## 3. Patient-level classification metrics

All of these are produced by `classification_report`:

| Metric | Notes |
|---|---|
| **AUROC (primary discrimination metric, D-24.20)**, AUPRC | threshold-free; AUPRC depends on prevalence |
| Sensitivity, specificity, balanced accuracy, precision (= PPV), NPV, F1, confusion matrix | at the threshold chosen on validation (§4) |
| PPV / NPV at a reference prevalence | Bayes' rule from sensitivity and specificity; default reference 0.51 (external primary) |
| Calibration curve (10 quantile bins), ECE, Brier score | on calibrated probabilities (Platt scaling fitted on validation) |
| 95% CIs | patient-level bootstrap, 2,000 resamples (percentile) |

**Threshold-dependent metrics are always qualified** (D-24.20). The CV
threshold did not hold its sensitivity on the full-pool refits (test
sensitivity 0.68–1.00, D-24.18). Every table of sensitivity, specificity, PPV
or NPV must say so. A development-only correction is proposed in
[THRESHOLD_CORRECTION_PROTOCOL.md](THRESHOLD_CORRECTION_PROTOCOL.md). No
threshold is ever re-estimated on a test cohort.

**Paired comparisons** on the same cohort and the same patients:
- `delong_test` gives the AUROC difference with a two-sided p-value.
- `paired_bootstrap_difference` covers any other metric, resampling the same
  patients for both models.
- Multiple comparisons are reported with their number. Primary comparisons
  are pre-declared in [PHASE_3_EXPERIMENT_PLAN.md](PHASE_3_EXPERIMENT_PLAN.md).
  Everything else is exploratory.

## 4. Selection rules: development data only (v2)

### 4.1 Why v1 was replaced

- **What v1 did.** It selected the epoch, calibration and threshold on
  `picai_research_val`, which has 148 patients and 42 positives.
- **What went wrong.** For E1-a, the validation AUROC at the selected epoch was
  0.789 but the test AUROC was 0.701. The threshold for sensitivity ≥ 0.90
  gave a test sensitivity of 0.84–0.92.
- **Why.** Selecting the maximum of a noisy curve on 42 positives is
  optimistic and unstable.
- **What v2 does.** It replaces the single validation split with patient-level
  cross-validation over all development patients that are not in the test
  cohort.

### 4.2 Cross-validation design

| Item | Rule |
|---|---|
| Pool | `picai_dev_pool_all` (training side) and `picai_dev_pool_eval` (held-out side): research train + val patients, 1,031 patients, 292 positive |
| Folds | `picai_dev_cv5_v1`: 5 patient-level folds, stratified by label, fixed seed 20261221, sha `038b0d23825d504b`; 206–207 patients and 58–59 positives per fold. The **same folds are used for every seed, input and model**, so CV comparisons are paired. |
| Why 5 folds, not 3 | Each fold model trains on 834–839 exams, close to the final refit (1,046) and to E1 (895). With 3 folds it would be 695–701, so selection would happen in a smaller-data regime. 58–59 held-out positives per fold is more than the 42 of v1, and all 292 positives are used in the pooled out-of-fold estimate. |
| Never in the pool | `picai_research_test` patients (checked in code) and all external data |
| Training recipe | identical to E1 (config `configs/cv_cnn3d.yaml`, based on `baseline_cnn3d.yaml`) |
| Held-out unit | the earliest exam per patient; all exams of the training-fold patients are used for training |

### 4.3 What is selected, and how (pre-declared)

1. **Epoch.** The argmax of the 3-epoch centred moving average of the **mean
   per-fold AUROC**, computed on out-of-fold (OOF) predictions recorded after
   every epoch. A single selected epoch number applies to all folds.
2. **Calibration.** Platt scaling is fitted on the pooled OOF logits at the
   selected epoch.
3. **Threshold.** The primary threshold is the smallest one reaching
   sensitivity ≥ 0.90 on the pooled OOF logits. Specificity ≥ 0.90 and
   Youden's index are secondary operating points.
4. **Honest estimates of threshold and calibration behaviour.**
   - **Threshold transfer.** The threshold is chosen on 4 folds and applied
     to the 5th. We report the pooled transferred sensitivity and specificity,
     and the standard deviation of the per-fold thresholds.
   - **Cross-fitted calibration.** Platt scaling is fitted on 4 folds and
     applied to the 5th. Brier score and ECE are computed from those
     predictions.
5. **Choices between configurations** (input sequences, architecture,
   hyperparameters, prompts, probe regularization). These use the CV mean
   per-fold AUROC at each configuration's own selected epoch, averaged over
   seeds. They never use the test cohort.
   - **Tolerance rule.** If two configurations differ by less than the
     seed-to-seed SD of the CV mean AUROC, the simpler or pre-declared one is
     kept. For input sequences, that is the full bpMRI set (T2W + HBV + ADC).
6. **Recording.** Every selection is written to
   [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) and committed **before**
   any test evaluation of the selected configuration.

### 4.4 Final models

- **How they are built.**
  - Each final model is retrained on the whole development pool with the CV
    recipe and seed.
  - The learning-rate schedule spans the configured 40 epochs, and training
    stops after the selected epoch, exactly as in CV.
  - The model then uses the CV Platt calibration and threshold unchanged.
- **Known limitation.**
  - The final model sees about 25% more data than each fold model, so its
    logit scale can differ.
  - The threshold-transfer analysis (§4.3) estimates how much thresholds move
    between models trained on different data.
  - The test sensitivity is reported against the 0.90 target, not assumed.
- **Test evaluation.** `final.evaluate_test` must be set explicitly. Test
  patients overlapping the development pool raise an error.

### 4.5 Status of the internal test cohort

- **Already observed.** `picai_research_test` (444 patients) was evaluated in
  Phase 3 checkpoint 1, for the four E1 input variants under v1. It can
  therefore **not be described as completely untouched**.
- **No decisions from it.** From v2 onward it is used only to report final
  configurations that were selected by CV, and never to choose between them.
- **Repeated evaluation.** Every test evaluation is listed in the experiment
  registry, so the number of times this cohort has been looked at is visible.

### 4.6 Seeds and the two kinds of uncertainty

These are reported separately:

| Source | How it is measured |
|---|---|
| Training variability (initialization, data order, augmentation) | ≥ 3 training seeds per configuration on the same folds and the same test cohort: mean ± SD across seeds |
| Patient sampling | 95% patient-level bootstrap CI of each single run, plus the per-fold AUROC spread within a CV run |

### 4.7 Other rules (unchanged from v1)

- `run_baseline` and `run_cv` raise an error if a non-development cohort is
  passed for training or selection.
- **External results are never used for any selection.** This covers models,
  prompts, thresholds, preprocessing and cohort definitions.
- The external primary cohort definition (180-day window) is fixed. The 90-
  and 365-day cohorts are kept only for pre-specified sensitivity analyses.
- v1 results (E1, checkpoint 1) stay in the registry, labelled "protocol v1".
  They are not overwritten.

## 5. Prevalence

- PI-CAI development cohorts have prevalence of about 0.28. The external
  primary cohort has 0.51.
- AUROC is prevalence-independent. PPV, NPV, AUPRC, accuracy and F1 are not.
- So every report includes:
  - the observed prevalence;
  - PPV and NPV recomputed at a common reference prevalence (0.51);
  - and, for AUPRC, the chance level (= prevalence).
- Comparisons of AUPRC across cohorts with different prevalence are not made.

## 6. Lesion-level detection (only for lesion outputs)

- **Hit criterion:** a candidate hits a reference lesion when IoU > 0.1 (the
  PI-CAI convention).
- **Matching:** each reference lesion is matched at most once. Unmatched
  candidates are false positives.
- **Metrics:** lesion sensitivity, false positives per exam, and the FROC
  curve.
- **Reference lesions:** expert csPCa masks (PI-CAI) or biopsy-confirmed
  target masks (external, where available).

## 7. Zero-shot, prompts and retrieval

- **Zero-shot score:** the cosine similarity of the image embedding to the
  positive prompt minus that to the negative prompt. Prompt ensembles are
  averaged.
- **Prompt sensitivity:** the AUROC of each prompt is reported, together with
  its spread (min, max, SD). The prompt ensemble is chosen on validation only.
- **RGB inputs:** CLIP models that take RGB receive the three sequences mapped
  to RGB channels. This is **not** native multisequence input, and results
  are labelled "RGB-mapped".
- **Retrieval** is scored on canonical text groups, with multi-positive
  recall@k and the analytic chance level. With label-free PI-CAI text the
  chance recall@1 is about 0.58 (see
  [ANNOTATION_TEXT_ANALYSIS.md](ANNOTATION_TEXT_ANALYSIS.md)).

## 8. VQA scoring (pilot)

**Pre-declared for each question:**
- the question text;
- the allowed answers;
- the answer format;
- the reference.

**Each response is scored by rules** (`vqa.score_response`) as one of:
- `correct`, `incorrect`, `abstain` (explicit uncertainty), or `invalid` (no
  parseable answer);
- plus a flag `unsupported_findings` for findings the annotations cannot
  support, such as enhancement or extraprostatic extension.

**Prompt sensitivity** is measured as the share of questions whose answer
changes across paraphrased prompts.

**Three settings, never mixed:**
1. whole-volume or automatically selected slices (detection);
2. slices selected with the gland mask (still no lesion information);
3. lesion-centred slices chosen with ground truth (characterization only,
   reported separately and never as detection).

**LLM judges.** An LLM judge may be used only as a secondary check, and only
against rule-based scores.

**Not clinical validation.** The pilot is not clinical validation.

## 9. External protocol lock

Before any external evaluation, `lock_external_protocol` writes a write-once
file under `outputs/locks/` (local). It contains:
- the experiment ID;
- the model checkpoint reference;
- the threshold;
- the preprocessing version;
- the cohort name and hash.

`require_external_lock` refuses to evaluate if the lock is missing or if any
of these fields differ. A lock cannot be overwritten.

**Status.** No external evaluation has been run, and no lock has been written
yet. The analysis plan is in
[EXTERNAL_EVALUATION_PROTOCOL.md](EXTERNAL_EVALUATION_PROTOCOL.md) (draft v0.1,
awaiting the lead's approval).

## 10. Reporting

**Per experiment.** Every run directory (`outputs/runs/<id>/`, local)
contains:
- `config.yaml`, `environment.json` and `metadata.json` (git commit, seed,
  hardware);
- `metrics.jsonl` (per epoch);
- `results/results.json`;
- per-exam predictions.

Per-exam predictions contain exam keys, so they stay local.

**Shared results.** Only aggregate numbers are copied into
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) and the results documents.
