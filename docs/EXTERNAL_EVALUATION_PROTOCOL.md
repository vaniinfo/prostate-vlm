# External evaluation protocol (Prostate-MRI-US-Biopsy)

**Version:** v0.3 (final), 2026-12-25. It revises v0.2 with the lead's
checkpoint-4 amendments (D-24.25): HBV method C becomes a pre-specified
secondary analysis (§3, §5.4). The primary analysis and the comparisons are
unchanged. v0.2 revised v0.1 with D-24.22.

**Status:** approved (D-24.25). **Locked and executed once on 2026-12-25**,
after the method C fold models passed their checks and the final manifest was
generated from a clean tree (22 write-once locks). Results: registry
"External evaluation v1" and the checkpoint 5 report (D-24.26). Nothing in
this document was computed from, or changed after, external outcomes.

**Gate:**
- Inference happens once, after the write-once lock (§10) exists.
- If a material preparation check fails, or a protocol change becomes
  necessary, the work stops before inference and is reported.
- External results may not change any model, threshold, calibration,
  preprocessing step, cohort, subgroup or analysis defined here.
- No choice between individual models and ensembles, or between methods A
  and C, is made from external performance.
- The UCLA cohort is also kept for separately pre-specified VLM evaluations.
  CNN external results must not influence VLM model selection or VLM protocol
  decisions.

## 1. Questions

**Primary question.** Does the locked HBV CNN discriminate csPCa (ISUP grade
group ≥ 2) at the patient level on an independent cohort? This cohort comes
from another institution, another scanner fleet and another reference standard.

**Secondary questions.**
1. Does it differ from the full-bpMRI comparator?
2. Does it differ from prostate (gland) volume alone?
3. How do the 3-seed ensembles behave?
3a. How does HBV method C (a fold-model ensemble with its own operating
    rule) perform, and what does it trade between sensitivity and specificity
    relative to method A?
4. Does a volume + HBV combination differ from volume alone? This is asked
   only if the feasibility criteria in §4.2 are met.

**Primary metric:** AUROC. Every threshold-dependent metric is secondary and
qualified (§5.4).

## 2. Cohort and eligibility (locked 2026-12-22; unchanged)

Lock file: `configs/locks/external_cohorts_v1.lock.json`. Details are in
[EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md).

| Role | Cohort | Patients | csPCa+ | Prevalence |
|---|---|---|---|---|
| **Primary** | `external_primary` (biopsy ≤ 180 days after MRI) | 750 | 382 | 0.509 |
| Sensitivity | `external_primary_90d` | 711 | 362 | 0.509 |
| Sensitivity | `external_primary_365d` | 771 | 390 | 0.506 |
| Robustness | `external_secondary` | 793 | 413 | 0.521 |

**Eligibility (locked):**
- usable T2W, HBV and ADC by objective QA rules;
- an unambiguous biopsy label;
- the earliest eligible exam per patient;
- the label comes from the earliest biopsy session in the window.

**Negative** means grade group 0 or 1: 168 GG0 and 200 GG1 in the primary
cohort.

**Additional rules:**
- **E1.** The cohort must pass `verify_cohort_definition` against the lock.
- **E2.** Every model and baseline is scored on the same patients. The bootstrap
  resamples are shared (§5.1).
- **E3.** An exam that cannot be preprocessed or scored stays in the
  denominator. In the primary analysis it receives the least favourable score:
  the minimum score if it is positive, the maximum if it is negative. The
  number affected and an "as scored" analysis are reported too. None is
  expected.
- **E4.** No exclusion is made after the outcomes have been inspected.

## 3. Models (locked; no retraining, no tuning)

| Role | Configuration | Seeds | Source |
|---|---|---|---|
| **Primary** | HBV, 3D ResNet-18, final refit on `picai_dev_pool_all` | 42/43/44 | `configs/locks/e1cv_v2_final.lock.json`; `final.pt` of the `e1final-cnn3d-hbv-s*` runs |
| Comparator | T2W + HBV + ADC (full bpMRI), same recipe | 42/43/44 | `e1final-cnn3d-t2w-hbv-adc-s*` |
| Baseline | prostate gland volume (§4) | — | no training |
| Secondary | 3-seed ensembles of the two configurations above (§3.1) | — | no training |
| Secondary | **HBV method C** (§3.2): per seed, the 5 CV fold models, retrained to e* with saved weights (D-24.25) | 42/43/44 | `fold_model.pt` of the `e1fold-cnn3d-hbv-s*-f*` runs |

**Not evaluated externally:**
- ADC-only and T2W-only models;
- late fusion;
- CLIP probes;
- ProViCNet (blocked);
- ProFound and Triad (pretraining overlap).

**Preprocessing:** `picai/v1` + `ds2`, at the locked code commit. The external
`ds2` cache is built with `scripts/build_tensor_cache.py` from images only.
- External crops are centred on the dataset's semi-automatic gland masks
  (§4.1).
- Normalization is per volume, with no fitting.
- External HBV is a calculated b ≈ 1400 image. That difference is part of the
  domain shift and is not corrected.

### 3.1 Aggregation across seeds (lead decision, D-24.22)

- **Primary result:** the mean and SD of the **per-seed AUROCs** of the 3 HBV
  refits.
- **Secondary, pre-specified:** the 3-seed ensemble. Its score is the
  arithmetic mean of the three refits' **raw logits**, taken before Platt
  scaling (locked). It has no threshold, because none was locked for the
  ensemble and none will be derived from external data. Its CV analogue is
  documented before the lock: the mean of the three seeds' OOF logits, each
  at its own e*, on `picai_dev_pool_eval`.
- Results are reported both ways, and neither is chosen over the other.

### 3.2 HBV method C (secondary; D-24.24, D-24.25)

- **What it is.** A **distinct ensemble predictor**, not a recalibrated
  threshold for the final refit.
  - Per seed it uses the 5 CV fold models of the locked HBV CV run. Each was
    trained on 4/5 of the development pool to the locked epoch e*.
  - t_f is each fold model's own sensitivity-0.90 threshold on its held-out
    fold (development data only).
  - Score = mean_f(logit_f − t_f). Flag = score > 0.
  - This is the alignment and aggregation selected by the pre-declared
    threshold-correction rule.
- **Integrity.** Each fold model was retrained with saved weights, and its
  held-out logits must reproduce the stored CV OOF logits at every epoch
  0…e* (bitwise, or max |diff| ≤ 1e-5). Its stored t_f must equal the
  threshold recomputed from the stored OOF. A failure stops the work before
  inference.
- **Method A** (the final refit with its pooled-OOF threshold) stays the
  original comparator. Both are reported; neither is selected.
- The research test is not re-scored with C.

## 4. Prostate-volume baseline and the combined predictor

**Volume baseline score:** −(gland volume in mL), so a smaller gland means
higher risk. The sign was fixed on PI-CAI development data, and nothing is
fitted on external data.
- **Volume source:** `gland_volume_ml` from the dataset's semi-automatic
  prostate segmentation. It is available for all exams with a T2W.
- **Secondary, descriptive:** AUROC of the reported clinical prostate volume.

### 4.1 Mask-source comparability (pre-declared before computing; label-free)

- **The two sources.**
  - PI-CAI volumes come from an AI gland segmentation (Bosma22b).
  - UCLA volumes come from a semi-automatic segmentation (Eigen ProFuse).
- **The anchor.** Neither dataset has both mask types. The only common anchor
  is each dataset's **reported** prostate volume.
- **Data used.** No outcome labels and no cohort files.
  - PI-CAI: `picai_dev_pool_eval` exams.
  - UCLA: all exams with a T2W.

| # | Criterion | Pass if |
|---|---|---|
| C1 | Agreement of mask volume with reported volume, per dataset | Spearman ρ ≥ 0.80 in **both** datasets |
| C2 | Systematic scale: median (mask / reported) in UCLA divided by the same in PI-CAI | between 0.90 and 1.10 |
| C3 | Spread: IQR of log(mask / reported) | UCLA ≤ 1.5 × PI-CAI |
| C4 | Independence of the anchor | If UCLA reported volumes match the mask almost exactly (median \|log ratio\| < 0.02), they were probably derived from the same segmentation. The anchor then cannot show comparability, and C1–C3 count as **not established**. |

- **Comparable:** C1–C3 pass and C4 does not invalidate them.
- **Otherwise:** the combined predictor is **omitted**, and this section
  records why.
- **The volume-alone baseline is reported in either case.** It is rank-based
  within the cohort, so a uniform scale difference between mask sources does
  not change its AUROC.

**Result (2026-12-24, computed after the criteria were committed):**

| | PI-CAI (AI mask) | UCLA (semi-automatic mask) |
|---|---|---|
| Pairs | 1,014 | 952 |
| Spearman (mask vs reported) | 0.888 | 0.999 |
| Median mask / reported | 0.93 | 1.000 |
| IQR of log ratio | 0.31 | 0.002 |
| Within 5% | 15% | 99.4% |

- C1–C3 pass numerically.
- **C4 is triggered.** UCLA's "reported" volume is the segmentation volume
  itself, so it is not an independent anchor. Comparability of the two mask
  sources is therefore **not established**.
- **The combined predictor is omitted (D-24.23).**
- **Implication for the volume-alone baseline.** It is scored rank-wise within
  the UCLA cohort, so it is unaffected by a uniform scale difference. However,
  "volume" means a different measurement in each dataset. This is reported as
  a limitation.

### 4.2 Combined volume + HBV predictor (secondary; included only if feasible) — **OMITTED (D-24.23)**

**Feasible only if both hold:**
- (a) the comparability criteria in §4.1 pass;
- (b) the development feasibility criterion of the nested threshold-correction
  experiment passes. The mean AUROC(combined) − AUROC(volume) is > 0 on the
  outer folds, and the difference is positive in ≥ 10 of 15 HBV replicates.
  The coefficients come from inner OOF and are applied to a different (outer)
  model, as they would be externally.

**Locked definition, if included:**
- For each seed, a logistic regression on [gland volume, HBV logit]: features
  standardized, C = 1e6 (the D-24.4 recipe).
- It is fitted on that seed's pooled CV OOF logits at e* on
  `picai_dev_pool_eval`, and applied unchanged to that seed's external refit
  logits.
- The coefficients and scaler are stored in the lock.

**Pre-specified comparison with volume alone.**
- Statistic: the mean over seeds of [AUROC(combined) − AUROC(volume)].
- Inference: a paired bootstrap CI and a two-sided bootstrap p-value, using
  the shared resamples (§5.1). Per-seed DeLong tests are supportive.
- It is reported as secondary, outside the Holm family.
- No claim of incremental value is made unless the CI excludes 0.

## 5. Statistics

### 5.1 Bootstrap (shared resamples)

- 2,000 patient-level resamples of `external_primary`, generated once with
  seed 20261224. The index matrix is saved locally, and its hash is recorded.
- In every replicate, **all** models are scored on the same resampled
  patients: HBV and full bpMRI for each seed, the ensembles, volume and the
  combined predictor.
- The CI is the 95% percentile interval.
- A replicate in which a class is absent is redrawn by the same rule, and the
  count is reported. With 382 positives this is not expected.

### 5.2 Primary analysis

| Item | Specification |
|---|---|
| Estimate | the mean of the 3 per-seed HBV AUROCs, and their SD (training-seed variability) |
| CI | the percentile interval of the mean per-seed AUROC over the shared resamples (patient-sampling uncertainty) |
| Interpretation | discrimination is "above chance" if the lower CI bound is > 0.50. The change from the internal estimates (test 0.713 ± 0.030; CV 0.727) is described, not tested (§7). |

### 5.3 Pre-declared comparisons (2; Holm-adjusted)

1. Mean per-seed AUROC: HBV − full bpMRI.
2. Mean per-seed HBV AUROC − volume AUROC.

- **Statistics for each:**
  - the difference of means;
  - a paired bootstrap CI from the shared resamples;
  - a two-sided bootstrap p-value, 2 × min(P(Δ* ≤ 0), P(Δ* ≥ 0)), with a floor
    of 1/2000;
  - Holm adjustment across the two.
- **Supportive:** per-seed DeLong tests.
- **Claim rule:** "different" only if the Holm-adjusted p < 0.05 **and** the CI
  excludes 0.
- Every other comparison is exploratory.

### 5.4 Secondary metrics

- **Ensembles:** AUROC with CI. HBV ensemble vs volume and HBV ensemble vs
  full-bpMRI ensemble, each with a paired CI. Descriptive.
- **AUPRC** (per seed: mean ± SD and CI), with the chance level (prevalence
  0.51). It is not compared with PI-CAI.
- **Threshold-dependent metrics** (per seed, locked threshold; mean ± SD and
  CI): sensitivity, specificity, PPV and NPV at the observed prevalence.
  - **Scenario-based PPV and NPV** at reference prevalences of **0.28** (the
    PI-CAI development prevalence) and **0.51** (this cohort). These are
    **illustrative scenarios** computed with Bayes' rule from sensitivity and
    specificity. They are **not** estimates for any clinical population, whose
    prevalence depends on the referral setting.
  - **Printed with every such table:** "The locked threshold did not hold its
    target sensitivity on the internal test (0.68–1.00, D-24.18). These numbers
    describe this operating point only."
- **Method C (HBV, secondary; §3.2).** Reported in its own table, separately
  from method A:
  - AUROC: mean ± SD over seeds, with the CI of the mean from the shared
    resamples;
  - per seed: sensitivity, specificity, PPV, NPV (CIs) and the scenario
    PPV/NPV;
  - mean over seeds of sensitivity and specificity for C and for A, each with
    the CI of the mean;
  - C − A differences in AUROC, sensitivity and specificity, with CIs.
    These are **descriptive only**: no test, no selection.
  - **Interpretation rule:** a higher sensitivity is never reported as an
    overall improvement without the corresponding specificity change.
  - The same threshold note is printed.
  - The development result was: HBV, C selected (D-24.24).
- **Full bpMRI threshold warning (kept).** Every full-bpMRI threshold table
  carries "operating point not reliably transferable" (development
  sensitivity 0.67–1.00; method A kept, D-24.24).
- **Calibration** (per seed, locked Platt): Brier score, ECE (10 quantile
  bins), calibration intercept and slope, and a reliability table. No
  recalibration is done. Calibration-in-the-large is expected to be off
  because the prevalence is 0.51 vs 0.28.

## 6. Subgroups and sensitivity analyses (locked definitions; all exploratory)

**Reporting rules:**
- AUROC with a bootstrap CI, from the shared resamples restricted to the
  subgroup, only for subgroups with **≥ 20 positives and ≥ 20 negatives**.
  Otherwise counts only.
- No interaction tests, and no subgroup claims.

| # | Subgroup | Definition (fields in `data/interim/prostate_mri_us_biopsy/full/exams.jsonl`) |
|---|---|---|
| S1 | Negative type | csPCa+ vs GG0 negatives; csPCa+ vs GG1 negatives (grade group of the label-defining session) |
| S2 | Gland volume | tertiles at the PI-CAI development cut points of 41.0 and 63.8 mL (`gland_volume_ml`) |
| S3 | Field strength | 1.5 T if any `acquisition:{T2W,HBV,ADC}:1.5T` flag is present, otherwise 3 T |
| S4 | Vendor | non-Siemens if any `acquisition:{T2W,HBV,ADC}:vendor=...` flag is present, otherwise Siemens |
| S5 | T2W acquisition | 2D if `acquisition:T2W:2D` is present, otherwise 3D (relevant to full bpMRI) |
| S6 | Biopsy sampling | systematic + fusion / fusion only / systematic only (the label-defining session) |
| S7 | MRI → biopsy gap | ≤ 90 days vs 91–180 days |

**Context (not a model, not PI-RADS):** AUROC of the maximum UCLA suspicion
score (1–5) for patients with ≥ 1 scored target, with the count reported. It
is never pooled with PI-RADS.

**Sensitivity analyses** (same models):
1. The 90-day cohort.
2. The 365-day cohort.
3. Crop coverage: exclude exams with gland coverage < 0.95 or target coverage
   < 0.9.
4. HBV model on `external_secondary` exams with usable HBV.
5. Excluding exams flagged in S3–S5.

## 7. Interpretation constraints

- **Spectrum.** Every external patient was biopsied. Over half the negatives
  are GG1, and the prevalence is 0.51 vs 0.28. A change from PI-CAI is
  therefore not purely domain shift. S1 shows how much of it comes from GG1
  negatives.
- **Reference standard.** Biopsy only. Biopsy can miss csPCa.
- **Shortcut learning.** If HBV does not beat volume (comparison 2), the CNN is
  not described as image evidence beyond gland size.
- **Not claimed:** clinical validity or utility; comparability with the PI-CAI
  leaderboard or published UCLA results; "generalizes" without qualification.

## 8. Outputs

- **Aggregate JSON:** `outputs/reports/external_v1_eval.json` (local). Its
  `analysis_levels` field names the primary, secondary and exploratory
  sections.
- **Predictions:** `outputs/reports/external_v1_predictions.csv` (local only,
  git-ignored): per-seed logits of both configurations and per-seed method C
  scores.
- **Aggregate CSVs:** in a checkpoint evidence folder.
- **Per-patient predictions and the bootstrap index matrix:** local only.
- **Registry:** "External evaluation v1", 1 look.

## 9. Compute

- Inference: 6 models × 750 exams, minutes on the GPU.
- Cache: about 20 minutes on the CPU.
- Bootstrap (2,000 × about 10 scores): CPU, minutes.

## 10. Procedure

| Step | Status | Detail |
|---|---|---|
| 1. Evaluation script, tested on development and synthetic data only | §11 | `scripts/evaluate_external.py` |
| 2. Development-only ensemble check (§3.1) | §11 | registry |
| 3. External `ds2` cache, built twice, identical hashes | §11 | images only |
| 4. Checkpoint reproducibility: re-load each `final.pt` and predict a fixed development subset twice, with identical outputs; thresholds and Platt equal to the CV runs | §11 | no research-test re-scoring |
| 4a. Method C: 15 fold models retrained (`train_cnn_cv.py fold-model`, queue `e1fold_v1`); held-out logits reproduce the stored OOF; t_f matches; each `fold_model.pt` reloads and repeats identically | §11 | D-24.25 |
| 4b. Rehearsal: `evaluate_external.py rehearse` (random scores through every path, metrics withheld) | §11 | — |
| 5. Lock manifest (committed, from a clean tree): final and fold-model checkpoint SHA-256s, thresholds (refit and t_f), Platt, ensemble and method C aggregation rules, statistical procedures, preprocessing and cache hashes, cohort hashes, subgroups, bootstrap seed, script, engine and protocol hashes | §11 | `configs/locks/external_eval_v1.manifest.json` |
| 6. `evaluate_external.py lock --approval D-24.25` (write-once: manifest + 6 refits + 15 fold models), then `run` once (it re-verifies every lock, the script and cache hashes) | approved (D-24.25); runs after 4a, 4b and 5 pass | — |
| 7. Report and stop for review | — | — |

## 11. Preparation status

Status on 2026-12-25 (before the lock). Everything here was computed without running any model
on an external image, and without external labels except the cohort counts
already locked on 2026-12-22.

| Step | Status | Evidence |
|---|---|---|
| 1. Script and engine | done | `tests/test_external_analysis.py` (6 tests). An end-to-end rehearsal of `analyse_scores` with **random** scores on the external cohort structure completed with 0 unscored exams. No metric from it was printed or saved. |
| 2. Development ensemble check | done | Pooled OOF. HBV: per-seed 0.719 / 0.727 / 0.700 (mean 0.715); 3-seed ensemble 0.745. Full bpMRI: per-seed mean 0.695; ensemble 0.720. The ensemble stays secondary (§3.1). |
| 3. External cache | done | Built twice with identical hashes: `images.npy` `fb0a1ec5…`, `index.json` `29f7b616…`. 1,016 exams. All 4 cohorts are fully covered. |
| 4. Checkpoint reproducibility | done | All 6 `final.pt` give identical repeat predictions on 64 development exams. Channels, threshold and Platt equal the CV runs. Epochs 22/27/22 (HBV) and 27/25/25 (full bpMRI). The research test was not re-scored. |
| 5. Draft manifest | done | `configs/locks/external_eval_v1.manifest.json`, generated from a clean tree. It records the protocol and code hashes, `combined_volume_cnn: omitted`, and `threshold_correction_selected: {hbv: C, t2w-hbv-adc: A}`. |
| Dry run on development data | done | HBV per-seed mean 0.7152, SD 0.0139, CI of the mean 0.6845–0.7455 (pooled OOF, development only). |
| Mask comparability (§4.1) | done | C1–C3 pass. C4 triggered, so the combined predictor is omitted (D-24.23). |
| Threshold correction | done | HBV → C, full bpMRI → A (D-24.24). The integrity checks pass for all 6 models (bitwise identical). |
| Subgroup sizes (counts only) | done | S3 1.5 T: 25, S4 non-Siemens: 15, S5 2D: 18, S6 SysBx-only: 15, S7 91–180 d: 48. Groups below 20 per class report counts only. |
| 4a. Method C fold models (D-24.25) | done | Queue `e1fold_v1`, 15/15 jobs. Held-out logits at every epoch 0…e* are **bitwise identical** to the stored OOF (max \|diff\| 0.0). t_f equals the stored-OOF threshold in 15/15. Epochs 22/27/22. Each `fold_model.pt` reloads and repeats identically on 64 development exams. 1.2 GPU job-hours. |
| 4b. Rehearsal (v0.3 code) | done | `evaluate_external.py rehearse`: random scores through every section, including method C and all 5 sensitivity analyses; 0 unscored; metrics withheld. |
| 6. Write-once lock and inference | approved (D-24.25); executed after the final manifest | see the registry "External evaluation v1" |
