# Evaluation protocol (Phase 3A)

Status: implemented (2026-12-21). Code: `src/prostate_vlm/evaluation/`
(tests: `tests/test_evaluation.py`).

This protocol applies to every Phase 3 experiment: the CNN baselines,
pretrained encoders, CLIP models and the VQA pilot. It is fixed *before* any
external result exists.

## 1. Evaluation units and tasks

| Task | Unit | Applies to | Metrics |
|---|---|---|---|
| Patient-level csPCa classification | patient (one exam per patient in every evaluation cohort) | all models that output one score per exam | §3 |
| Lesion-level detection | lesion candidate (3-D connected region) | **only** models that output lesion candidates or detection maps | §5 |
| Lesion-level characterization | reference lesion | only when lesion-to-label links exist (PI-CAI: not available, see [ANNOTATION_TEXT_SCHEMA.md](ANNOTATION_TEXT_SCHEMA.md)) | per-lesion AUROC |
| Frozen-encoder linear probe | patient | pretrained encoders (3C) and CLIP image encoders (3D) | §3; probe fitted on train, regularization chosen on val |
| Zero-shot | patient | CLIP models | §3 + prompt sensitivity (§6) |
| Image–text retrieval | exam ↔ canonical text group | CLIP models, Study 2 | recall@k (multi-positive), always with the chance level |
| VQA | question | Gemma / MedGemma pilot (3E) | §7 |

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
| `picai_research_test` | development: held-out internal test | 444 | 126 | 0.284 | `4be8ea72c3ce654d` |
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
| AUROC, AUPRC | threshold-free; AUPRC depends on prevalence |
| Sensitivity, specificity, balanced accuracy, precision (= PPV), NPV, F1, confusion matrix | at the threshold chosen on validation (§4) |
| PPV / NPV at a reference prevalence | Bayes' rule from sensitivity and specificity; default reference 0.51 (external primary) |
| Calibration curve (10 quantile bins), ECE, Brier score | on calibrated probabilities (Platt scaling fitted on validation) |
| 95% CIs | patient-level bootstrap, 2,000 resamples (percentile) |

**Paired comparisons** on the same cohort and the same patients:
- `delong_test` gives the AUROC difference with a two-sided p-value.
- `paired_bootstrap_difference` covers any other metric, resampling the same
  patients for both models.
- Multiple comparisons are reported with their number. Primary comparisons
  are pre-declared in [PHASE_3_EXPERIMENT_PLAN.md](PHASE_3_EXPERIMENT_PLAN.md).
  Everything else is exploratory.

## 4. Selection rules: development data only

1. **Training and selection.**
   - Model selection (best epoch, hyperparameters, regularization strength,
     prompts and prompt ensembles, preprocessing variants) uses
     `picai_research_val` only.
   - `run_baseline` raises an error if a non-development cohort is passed for
     training or selection.
2. **Threshold.**
   - The primary operating point is the smallest threshold reaching
     sensitivity ≥ 0.90 on validation.
   - Specificity ≥ 0.90 and Youden's index are secondary operating points.
   - The threshold is then applied *unchanged* to test and external data.
3. **Calibration.** Platt scaling is fitted on validation logits and applied
   unchanged elsewhere.
4. **The internal test** (`picai_research_test`) is evaluated once per final
   configuration. It is not used for selection.
5. **External results are never used for any selection.** This covers
   models, prompts, thresholds and preprocessing.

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
yet.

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
