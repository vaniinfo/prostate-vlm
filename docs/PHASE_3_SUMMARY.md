# Phase 3 summary (checkpoints 1–3)

**Status (2026-12-24, checkpoint 2):**
- **Complete:** 3B-2, the protocol-v2 multi-seed CNN cross-validation. That
  covers 12 runs, the development-only aggregation, the gland-volume analysis
  and the locked configurations; see §6.
- **3C:** the CLIP benchmark is done. ProViCNet is prepared but not run
  (training-data overlap unresolved). ProFound is deferred.
- **Blocked:** MedSigLIP and the 3E pilot, which need Hugging Face access.
- **Not started:** test evaluation of the v2 configurations, official folds,
  external evaluation and Phase 4. Each waits for approval.

Sections 1–5 below are the checkpoint-1 record (2026-12-21) and are kept as
written.

## 1. Phase 2 follow-ups

### 1.1 Failed PI-CAI exam

- **Failure.**
  - The two AI-derived masks used for preprocessing disagree: the centre of
    the gland mask and the centre of the zonal mask are more than 20 mm apart.
  - The crop, centred on the gland mask, missed the prostate. Prostate
    coverage was 0.0 by both independent AI gland masks, and the expert lesion
    fell outside the crop.
- **Decision.**
  - The exam is excluded from all primary experiments by a label-independent
    rule (centre disagreement > 20 mm), written to `data/splits/exclusions_v1.json`
    (local).
  - It was **not** re-centred using lesion information.
  - It is kept locally as a regression case for future preprocessing versions.
- **Cohort sizes.**
  - 1,500 → 1,499 exams (1,476 → 1,475 patients). This patient had one exam.
  - The exam is csPCa-positive and was in research-train (official fold 3).
  - Research-train positives go from 254 to 253. The prevalence change is
    negligible (< 0.1 percentage point).
- **Implications for automated preprocessing.**
  - A single AI gland mask can fail silently.
  - The disagreement check is cheap and catches this case. Two exams exceed
    10 mm, and one exceeds 20 mm.
  - Future preprocessing versions should fall back to the second gland mask
    when the two disagree, instead of excluding the exam. That would be a new
    preprocessing version, chosen on development data only.

### 1.2 Crop coverage (all exams, exact voxel-centre mapping)

| Dataset | Exams | Prostate coverage, min / 1st percentile | Exams with prostate < 0.9 | Exams with lesions | Lesion coverage, min / 1st percentile | Exams with lesions < 0.9 |
|---|---|---|---|---|---|---|
| PI-CAI | 1,500 | 0.0 / 0.986 (Yuan23 mask); 0.0 / 0.997 (HeviAI23) | 2 (Yuan23): the failed exam + one csPCa-negative ~149 mL gland covered 0.82 / 0.91 | 425 | 0.0 / 1.0 | 1 (the failed exam) |
| Prostate-MRI-US-Biopsy | 1,016 | 0.925 / 0.995 | 0 | 1,013 | 0.882 / 1.0 | 2 (minimum 0.882) |

**How coverage was measured.**
- PI-CAI prostate coverage uses two AI gland masks (Yuan23, HeviAI23). Both
  are independent of the mask used to centre the crop (Bosma22b).
- Lesion coverage uses expert masks for evaluation only. It never influences
  crop placement.

An earlier resampling-based estimate overstated lesion losses, because small
lesions lose volume when resampled. It was replaced by the exact method.

### 1.3 Official PI-CAI folds

- **Source.**
  - Loaded from `picai_baseline` commit `2f31d8e`, Apache-2.0.
  - The JSON was parsed; no code from the repository was executed.
- **Fold sizes.**
  - Exams: 300 / 298 / 302 / 304 / 296.
  - Patients: 295 / 295 / 295 / 295 / 296.
  - csPCa exams: 87 / 77 / 88 / 83 / 90.
- **Checks.**
  - 0 exams missing or extra compared with the marksheet.
  - 0 patients spanning folds.
  - Repeated exams of a patient always share a fold, so there are no
    repeated-exam conflicts.
- **Cohorts.** The evaluation cohorts `picai_official_fold{k}` use the
  earliest exam per patient.
- **Reporting.** Results from this protocol are reported separately from the
  research split. Leaderboard equivalence is never claimed.

### 1.4 External cohort

See [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md).

- **Usability.** Objective, label-independent DWI usability rules replaced the
  informal "six" exams: 5 no-signal exams plus 1 exam with implausible ADC
  values.
- **Reconciliation.** 764 → 750 patients: −10 unusable sequences, −5
  ambiguous labels, +1 later exam of the same patient.
- **Windows.** At 90 / 180 / 365 days there are 711 / 750 / 771 patients. The
  prevalence is ≈ 0.51 in every window, and no labels change between windows.
- **What "negative" means.** A negative is no csPCa (grade group 0–1), not
  "no cancer": 200 of the 368 negatives have grade group 1 cancer.
- **Cohorts.** The primary cohort (750) and the secondary cohort (793) are
  defined and hashed. No external evaluation has been run.

### 1.5 Annotation-text analysis (with a correction)

See [ANNOTATION_TEXT_ANALYSIS.md](ANNOTATION_TEXT_ANALYSIS.md).

- **Correction.**
  - Phase 2 reported 7 label-free PI-CAI texts and 101 `radiology_only`
    texts. The correct numbers are **4** and **73**.
  - The old numbers came from a report generated before pathology-derived
    statements were reclassified as target concepts.
  - Three documents were corrected. The stale local report was renamed
    `*.SUPERSEDED_pre_target_fix.json`.
- **Leakage (text-only AUROC on the research test set).**
  - label-free text: 0.554;
  - radiology-only text: 0.825, because PI-RADS acts as a label proxy;
  - full text: 0.953.
- **New finding.** PI-CAI lists at least one PI-RADS entry for every exam,
  including PI-RADS 1–2 entries. So "1 lesion listed" does not mean a
  suspicious lesion. This is flagged for the Phase 4 review; the generator was
  not changed silently.

### 1.6 Git and data retention

- **Phase 2 branch.**
  - `phase-2-data-pipeline` was pushed after a privacy review.
  - `main` is untouched. Repository visibility is unchanged.
- **PI-CAI archives are kept** (`data/raw/picai/zips/`, 26.9 GB). To recover
  and verify the original data:
  1. Download `picai_public_images_fold{0..4}.zip` from Zenodo record
     6624726, version 2.0 (CC BY-NC 4.0).
  2. Verify the MD5 checksums:

     | File | MD5 |
     |---|---|
     | fold0 | `b0cdd8f5fb7733ca585dca3541586a34` |
     | fold1 | `d7c8cd0efc0e7f264df8d5acf860662f` |
     | fold2 | `5ac0caf27cfe94dfc04bb408a971b351` |
     | fold3 | `6602bce3d0882d7b9c2153d880c97e96` |
     | fold4 | `8941720d8a8ee66571691cfb10dbee66` |

     Example: `certutil -hashfile <zip> MD5` (Windows) or `md5sum <zip>`.
  3. Clone `DIAGNijmegen/picai_labels` and check out commit
     `ce4a4723d7c46d882a6cbaacb40ed6c4be86282f`.
  4. Re-run the Phase 2 pipeline
     ([DATASETS_PHASE2.md](DATASETS_PHASE2.md)). The content hashes of the
     cohorts must match [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §2.
- **Deleting archives.** Deleting the extracted copies or the zips is a
  project-lead decision. It is safe only after steps 1–2 have been confirmed
  possible.

## 2. Phase 3A: evaluation framework

- **Docs:** [EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md).
- **Code:** `src/prostate_vlm/evaluation/` (metrics, lesion, cohorts, probes,
  vqa), with 30 tests.
- **Highlights:**
  - **Metrics:** patient-level bootstrap CIs, DeLong and paired bootstrap
    tests, calibration, and PPV/NPV at a reference prevalence.
  - **Cohort and selection guards:** cohort hashes with a same-cohort check; a
    write-once external lock; a development-only guard in training.
  - **Lesion guard:** lesion metrics refuse non-lesion outputs.
  - **VQA:** rule-based VQA scoring.
- **Late change to the VQA scorer.** It was refined before any model output
  existed: the answer is read from the first sentence, an abstain phrase
  counts only before the answer, and more abstain phrases are recognized. A
  student exercise exposed these edge cases.

## 3. Phase 3B-1: first CNN baseline (E1)

See [BASELINE_MODELS.md](BASELINE_MODELS.md) for the design and
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) for the full results.

**Setup.** MONAI ResNet-18 3D, random init, patient-level labels, research
split, one seed.

| Inputs | Test AUROC (95% CI), n = 444 | Test AUPRC (chance 0.28) | Sens / spec at the validation threshold |
|---|---|---|---|
| T2W + HBV + ADC | 0.701 (0.646–0.756) | 0.488 | 0.857 / 0.318 |
| T2W | 0.721 (0.668–0.772) | 0.496 | 0.841 / 0.406 |
| ADC | 0.725 (0.674–0.775) | 0.509 | 0.873 / 0.381 |
| HBV | 0.685 (0.630–0.739) | 0.488 | 0.921 / 0.226 |

**Interpretation.**
- All four variants learn a real signal: AUROC around 0.70, well above 0.5.
- No variant is significantly different from the combined model (DeLong
  p ≥ 0.38).
- With one seed, a validation set of 42 positives, random init and 883
  training patients, the model is not yet using the three sequences jointly.
  The validation-test gap for E1-a (0.789 vs 0.701) shows how noisy best-epoch
  selection on this validation set is.
- These numbers are a modest floor, not a strong baseline. The published
  PI-CAI systems were trained with lesion annotations, more data and
  different evaluation, and are not comparable.

**Compute.**
- 1.0–1.2 GB of GPU memory.
- 4.5–9 min per run. Runs became slower when another GPU workload started;
  nothing was stopped.
- 6 ms per exam at inference.
- Runs are bitwise reproducible after the deterministic-pooling change.

## 4. Issues found

1. **Annotation-text count error** in the Phase 2 docs (7 / 101 → 4 / 73).
   Fixed; see §1.5.
2. **CUDA pooling nondeterminism.** Fixed with reshape-mean pools.
3. **Threshold transfer.** The threshold for sensitivity ≥ 0.90 chosen on
   validation gave 0.84–0.92 sensitivity on test and low specificity. This is
   expected with 42 validation positives. It will matter even more on the
   external cohort, which has a different prevalence.
4. **GPU sharing.** Another process (not identifiable without administrator
   rights) currently holds about 20 GB of GPU memory.
   - The training script refuses to start with less than 4 GB free.
   - The 3E pilot (about 10 GB per 4B model) cannot run while that process
     holds the memory.
   - We will not stop it. Please free the GPU, or say when it is free.
5. **Reproducibility record.** E1 runs were launched from a dirty working
   tree, from commit `59ee1fc` plus the Phase 3 code. That code is now
   committed. Re-running E1-a from the clean commit, to confirm an identical
   result, is the first task after the review, once GPU memory is available.
6. **The PI-CAI lesion-listing semantics** (see §1.5) affect how the B1 text
   should be worded.
7. **Onboarding Module 12** still describes evaluation and training as
   "planned". It needs a small update.

## 5. Recommended next experiments (for review)

1. **E1 robustness.**
   - E1-a and E1-c with 3 seeds each.
   - Re-run E1-a from the clean commit to confirm reproducibility.
   - Decide whether to select on a larger validation set. One option is
     5-fold cross-validation within development, to reduce epoch-selection
     noise. This must be decided before any test result is used for decisions.
2. **E1 on the official folds** (5 × about 8 min), reported separately.
3. **3C frozen encoders + linear probe:** ProFound (3D) and ProViCNet (2D),
   after checking their pretraining data for overlap with PI-CAI and the
   external dataset.
4. **3D CLIP models:** OpenCLIP and BiomedCLIP first, since they have no
   gate. MedSigLIP needs licence acceptance.
5. **3E pilot:** MedGemma 1.5 4B vs Gemma 3 4B on 50 validation patients.
   It needs:
   - licence acceptance by the project lead (pages and steps in
     [PHASE_3_EXPERIMENT_PLAN.md](PHASE_3_EXPERIMENT_PLAN.md));
   - free GPU memory.
6. **External evaluation.** Lock E1-a (or the chosen configuration) and its
   threshold, then evaluate once on the external primary and secondary
   cohorts and on the 90/365-day sensitivity cohorts. This should happen only
   when the development choices are final.

**Not started, as instructed:**
- the remaining model benchmarks;
- the external evaluation;
- Phase 4 contrastive training.

## 6. Checkpoint 2 (2026-12-24): protocol-v2 cross-validation

Development data only. Full tables are in
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) ("E1-CV protocol v2").

| Input | CV mean fold AUROC (mean ± SD, 3 seeds) | Pooled OOF AUROC | Biopsy-verified OOF AUROC | Incremental value over gland volume |
|---|---|---|---|---|
| T2W+HBV+ADC | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.646 | +0.059 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.631 | +0.032 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.612 | +0.020 |
| **HBV (selected)** | **0.727 ± 0.009** | 0.715 ± 0.014 | 0.666 | +0.076 |
| Gland volume alone | — | 0.647 (0.610–0.683) | 0.596 | — |

- **Selection.** HBV beats full bpMRI by 0.025 on the CV mean fold AUROC.
  The pre-declared tolerance is 0.0095, so HBV is the selected primary input.
  The v1 test result, where HBV was the lowest at 0.685, was not used.
- **Ordering changed between v1 and v2.**
  - v1, test, one seed: ADC ≈ T2W > full > HBV.
  - v2, development CV, 3 seeds: HBV > full > ADC > T2W.
  - Under v1, selection rested on 42 validation positives and one seed, so
    the v1 ordering was not reliable. Whether the v2 ordering holds on test
    is still unknown.
- **Seed vs patient-sampling uncertainty.** The seed SD is 0.003–0.014. A
  single run's 95% bootstrap CI is about 0.07 wide.
- **Thresholds.** The sensitivity-0.90 threshold transfers between folds:
  pooled transferred sensitivity is 0.88–0.90 and specificity about 0.28 for
  HBV. Raw threshold values differ a lot across seeds (HBV logit −1.9 to
  −4.2), so each refit must use its own seed's threshold.
- **Exploratory late fusion.** The mean of the three single-sequence logits
  reaches a pooled OOF AUROC of about 0.73, above early fusion. It was not
  pre-declared and is not selectable.
- **Gland volume.**
  - Every CNN except T2W adds discrimination over volume: the bootstrap CIs
    exclude 0 for every seed.
  - The CNN also discriminates within volume tertiles.
  - The CNN score correlates with small gland size (Spearman about 0.4). By
    the pre-declared rule, this is not treated as proof of a shortcut.
- **Not done at checkpoint 2:** final refits, test evaluation and official
  folds. They were approved afterwards; see §7.

## 7. Checkpoint 3 (2026-12-24): locked test evaluation and official folds

Approved by the lead (D-24.16). Full tables are in
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md) ("E1-final protocol v2",
"E1-official protocol v2"). The report is in
[checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md](checkpoints/PHASE_3_CHECKPOINT_3_REPORT.md).

**Research test** (444 patients; already observed, not untouched; mean ± SD
over 3 seeds; each refit evaluated once):

| Input | AUROC | Sensitivity / specificity | Biopsy-verified AUROC | Brier |
|---|---|---|---|---|
| T2W+HBV+ADC | 0.701 ± 0.014 | 0.81 / 0.39 | 0.647 | 0.183 |
| ADC | 0.715 ± 0.037 | 0.94 / 0.20 | 0.682 | 0.186 |
| T2W | 0.681 ± 0.022 | 0.92 / 0.26 | 0.637 | 0.190 |
| **HBV (primary)** | 0.713 ± 0.030 | 0.90 / 0.34 | 0.633 | 0.181 |

- **Two kinds of uncertainty.** The seed SD on test is 0.014–0.037. A single
  run's patient-bootstrap CI is 0.10–0.11 wide. Both are larger than the CV
  differences that drove selection, so the test set cannot rank the inputs.
- **Paired comparisons.** 1 of 18 has p < 0.05 (full − ADC, seed 43). The
  pre-declared full-vs-single comparisons show no consistent difference.
- **Gland volume.** HBV − volume = +0.024 ± 0.030, not significant in any seed.
  The CV result that most CNNs add to volume (§6) is **not confirmed** on test.
- **PI-RADS (context, biopsy-verified subset).** 0.776. Every CNN is lower,
  with p < 0.01 in 11 of 12 runs.
- **Thresholds.** Transferred unchanged from CV. Test sensitivity ranges from
  0.68 to 1.00 because the refit logit scale shifts by up to about 2 logits.
  This is recorded as a limitation, with no re-tuning (D-24.18).
- **HBV stays primary.** Test results do not change the selection.

**Official PI-CAI folds** (separate; not comparable to the leaderboard):
- Full bpMRI (epoch index 25): 0.725 ± 0.015.
- HBV (epoch index 22): 0.731 ± 0.013.
- The two are indistinguishable.
- Every research-test patient is in one official validation fold, so these
  runs are not an independent check.
- Three runs had a docs-only dirty tree (D-24.19).

**Compute.** Refits 1.31 GPU-h; official folds 3.46 GPU-h. Peak GPU memory
about 1 GB.

## 8. After checkpoint 3 (2026-12-24): lead review and preparation

The lead approved checkpoint 3 (D-24.20).

**Prepared for review (nothing run):**
- [THRESHOLD_CORRECTION_PROTOCOL.md](THRESHOLD_CORRECTION_PROTOCOL.md):
  development-only nested CV comparing the refit threshold (A), a fold-model
  ensemble (B) and a threshold-centred ensemble (C), with a pre-declared
  decision rule.
- [EXTERNAL_EVALUATION_PROTOCOL.md](EXTERNAL_EVALUATION_PROTOCOL.md):
  - locked HBV (primary), full bpMRI and gland volume on the locked 750-patient
    UCLA cohort;
  - AUROC primary, from the 3-seed ensemble (recommended);
  - 2 Holm-adjusted comparisons;
  - subgroups S1–S7 and 5 sensitivity analyses.
- [ENCODER_VLM_BENCHMARK_PREPARATION.md](ENCODER_VLM_BENCHMARK_PREPARATION.md):
  MedSigLIP, MedGemma 1.5 and Gemma 3 overlap ("not indicated"), and access
  steps.
- [RESEARCH_LIMITATIONS.md](RESEARCH_LIMITATIONS.md): consolidated limitations.

**Stop point:** waiting for approval of the external protocol.


## 9. Checkpoint 4 (2026-12-25): threshold correction and external preparation

The lead's preparation decisions are D-24.22. Report:
[checkpoints/PHASE_3_CHECKPOINT_4_REPORT.md](checkpoints/PHASE_3_CHECKPOINT_4_REPORT.md).

- **Threshold-correction nested CV** (36 jobs, development only; integrity 6/6
  bitwise identical):
  - HBV → **method C** (threshold-centred fold ensemble). Mean |Δsens| 0.038
    vs 0.077; sensitivity range 0.86–0.98 vs 0.71–1.00.
  - Full bpMRI → **A kept**: the |Δsens| gain of 0.018 is below the 0.03 rule.
  - D-24.24. C is not applied anywhere until approved.
- **Combined volume + CNN predictor omitted.** Development feasibility was
  met, but measurement comparability between the mask sources could not be
  established (D-24.23).
- **External protocol v0.2 complete.** Primary: mean ± SD of the per-seed HBV
  AUROCs, with a CI from shared resamples. The ensemble is secondary. 2
  Holm-adjusted comparisons. Scenario PPV/NPV at 0.28 and 0.51. All
  preparation checks passed (§11). Draft manifest committed. **No external
  inference; the lock is not written.**
- **Encoder/VLM:** full-text review gives "insufficient disclosure", not
  "confirmed absent", for all four Google models. MedSigLIP and the 3E pilot
  are prepared; both wait for HF access.

**Stop point:** waiting for checkpoint 4 approval before external inference.

## 10. Checkpoint 5 (2026-12-25): external validation

Approval D-24.25; result D-24.26. Report:
[checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md](checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md).

- Method C fold models retrained; 15/15 bitwise identical to the stored OOF.
  Protocol v0.3 locked (22 locks); one run on 750 UCLA patients.
- **Primary:** HBV AUROC 0.579 ± 0.033 [0.542, 0.613] (PI-CAI research test
  0.713).
- **Comparisons:** HBV − full bpMRI +0.005 (Holm p 0.78); HBV − volume −0.034
  (Holm p 0.26). Volume 0.613.
- **Operating points:** A sensitivity 0.92 / specificity 0.12; C 0.96 / 0.06.
  Calibration is poor.
- Results are stable across the sensitivity analyses.
- **Conclusion:** the CNN does not generalize to this institution and is not
  shown to add to gland size. Domain and spectrum shift are confounded.
  Nothing was changed after the results.

**Stop point:** waiting for review of checkpoint 5.
