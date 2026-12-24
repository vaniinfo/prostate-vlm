# External evaluation protocol (Prostate-MRI-US-Biopsy): DRAFT for review

**Version:** v0.1, 2026-12-24.
**Status:** **not approved. No model has been run on any external image.**
Nothing in this document has been computed on external outcomes.

**Gate:** the lead instructed (checkpoint 3 approval): "Stop for approval of
the external evaluation protocol before accessing the external cohort for model
evaluation."

- After approval, the steps in §10 run **once**.
- External results may not change any model, threshold, calibration,
  preprocessing step, cohort definition or analysis in this document
  ([EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §4.7).

## 1. Question

**Primary question.** Does the locked HBV CNN discriminate csPCa (ISUP grade
group ≥ 2) at the patient level, on an independent cohort from another
institution, scanner fleet and reference standard?

**Secondary questions.**
- Does the HBV model differ from the pre-declared full-bpMRI comparator?
- Does it differ from prostate (gland) volume alone?

**Primary metric:** AUROC (approval §5). Every threshold-dependent metric is
secondary and qualified (§5.3).

## 2. Cohort and eligibility (already locked; not changed here)

Lock file: `configs/locks/external_cohorts_v1.lock.json` (2026-12-22, before
any model evaluation). Details: [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md).

| Role | Cohort | Patients | csPCa+ | Prevalence |
|---|---|---|---|---|
| **Primary** | `external_primary` (biopsy ≤ 180 days after MRI) | 750 | 382 | 0.509 |
| Sensitivity | `external_primary_90d` | 711 | 362 | 0.509 |
| Sensitivity | `external_primary_365d` | 771 | 390 | 0.506 |
| Robustness | `external_secondary` (T2W + unambiguous label; other sequences may be missing) | 793 | 413 | 0.521 |

**Eligibility rules** (locked):
- usable T2W + HBV + ADC by objective QA rules;
- an unambiguous biopsy label (7 ambiguous negatives excluded);
- the earliest eligible exam per patient;
- the label from the earliest biopsy session in the window.

**Negative** means grade group 0 or 1: 168 GG0 and 200 GG1 in the primary
cohort. It does not mean "no cancer".

**Additional rules for this evaluation:**
- **E1.** Before inference, the cohort file must pass
  `verify_cohort_definition` against the lock (hash and counts).
- **E2.** Both models and the volume baseline are scored on the **same**
  patients (paired analysis).
- **E3.** If any primary-cohort exam cannot be preprocessed or scored, it stays
  in the denominator. The primary analysis assigns it the least favourable
  score: the minimum score if it is positive, the maximum if it is negative.
  The number affected and an "as scored" analysis are reported alongside. None
  is expected, because all 750 passed preprocessing in Phase 2.
- **E4.** No patient is excluded after the external outcomes have been
  inspected.

## 3. Models (locked; no retraining, no tuning)

| Role | Configuration | Seeds | Source |
|---|---|---|---|
| **Primary** | HBV, 3D ResNet-18, final refit on `picai_dev_pool_all`, epoch per lock | 42/43/44 | `configs/locks/e1cv_v2_final.lock.json`; `checkpoints/final.pt` of each `e1final-cnn3d-hbv-s*` run |
| Pre-declared comparator | T2W + HBV + ADC (full bpMRI), same recipe | 42/43/44 | same lock; `e1final-cnn3d-t2w-hbv-adc-s*` |
| Baseline | prostate gland volume (§4) | — | no training |

- **Not evaluated externally:**
  - ADC-only and T2W-only models (not pre-declared for external);
  - late fusion (exploratory, D-24.15);
  - CLIP probes;
  - ProViCNet (blocked, approval §6);
  - ProFound and Triad (pretraining overlap).
- **Preprocessing.** `picai/v1` + `ds2`, at the same code commit as the lock.
  The external `ds2` cache is built from images only. The labels are not
  loaded by the cache builder.
  - External crops are centred on the dataset's semi-automatic (Eigen ProFuse)
    gland masks. PI-CAI used AI masks. This is a known difference and stays
    unchanged.
  - Per-volume normalization needs no fitting.
  - External HBV is a calculated b ≈ 1400, while PI-CAI HBV is b ≥ 1000. That
    is part of the domain shift being tested and is not corrected.

### 3.1 Model aggregation across seeds (decision needed: recommendation first)

- **Recommended primary predictor:** the **3-seed ensemble**, i.e. the mean of
  the three seeds' raw logits for each configuration.
  - This gives one pre-specified predictor and one AUROC with one CI, without
    picking a seed.
  - Averaging logits from the same architecture and recipe is a standard way
    to reduce seed variance.
  - On test, the seed SD was 0.030 for HBV.
- **Secondary:** each seed separately, as mean ± SD over seeds. This shows
  training variability (D-22.2 style).
- **Before the lock (development only):** compute the ensemble's CV analogue,
  the mean of the 3 seeds' OOF logits at each seed's e*, on
  `picai_dev_pool_eval`. Record it in the registry so that the ensemble's
  expected behaviour is documented before external data is seen.
- **Alternative** (if the lead prefers): primary = the mean over seeds of the
  per-seed AUROCs, with the SD over seeds and a per-seed bootstrap CI.

Threshold-dependent metrics are always **per seed**, using that seed's locked
threshold and Platt parameters. No locked threshold exists for the ensemble,
and none will be created from external data.

## 4. Prostate-volume baseline

- **Score:** −(gland volume in mL), so a smaller gland means higher risk.
  - The sign was fixed on PI-CAI development data (`reference_analyses.py`).
  - Nothing is fitted on external data, so the AUROC is rank-based and
    parameter-free.
- **Volume source (primary):** `gland_volume_ml` from the dataset's
  semi-automatic prostate segmentation. It is available for every exam with a
  T2W, so for all 750.
  - PI-CAI used AI masks (Bosma22b). The difference is reported as a
    limitation.
- **Secondary, descriptive:** the clinically reported prostate volume from the
  biopsy spreadsheet. It is reported for 952 of 1,037 exams; coverage in the
  primary cohort will be stated.
- **Optional (decision needed; default = not included):** a volume + CNN
  logistic combination.
  - Coefficients would be fitted on the PI-CAI development OOF (D-24.4 recipe)
    and applied to external data unchanged.
  - Because the volume sources differ between datasets, its interpretation is
    weak.

## 5. Metrics and statistics

### 5.1 Primary analysis

| Item | Specification |
|---|---|
| Endpoint | AUROC of the HBV 3-seed ensemble on `external_primary` |
| CI | patient bootstrap, 2,000 resamples, percentile 95%, seed 42 (same as internal) |
| Interpretation | discrimination is "above chance" if the lower CI bound is > 0.50. The change from internal (test 0.713 ± 0.030; CV 0.727) is described, not tested, because the cohorts differ in spectrum (§7). |

### 5.2 Pre-declared comparisons (2, Holm-adjusted)

1. HBV ensemble vs full-bpMRI ensemble: ΔAUROC, DeLong p, paired-bootstrap CI.
2. HBV ensemble vs gland volume: the same statistics.

- No superiority claim is made unless the Holm-adjusted p < 0.05 **and** the
  paired-bootstrap CI excludes 0.
- Every other comparison is labelled exploratory: per-seed comparisons, full
  bpMRI vs volume, and subgroups.

### 5.3 Secondary metrics (all reported with CIs)

- **AUPRC**, together with its chance level (= prevalence 0.51). It is not
  compared with PI-CAI AUPRC.
- **Threshold-dependent metrics** (per seed, locked threshold): sensitivity,
  specificity, PPV and NPV at the observed prevalence; PPV and NPV at the
  reference prevalence 0.51 and at the PI-CAI prevalence 0.28.
  - **Qualification, printed with every table:** the locked threshold did not
    hold its target sensitivity on the internal test (0.68–1.00, D-24.18).
    These numbers describe this operating point only and are not a reliable
    estimate of clinical performance.
- **Operating-point method from the threshold-correction protocol.** Included
  as a further secondary analysis **only if** that protocol is approved, run on
  development data and decided before this protocol is locked.
- **Calibration** (per seed, locked Platt):
  - Brier score, ECE (10 quantile bins), calibration intercept and slope, and a
    reliability table.
  - Calibration-in-the-large is expected to be off, because the prevalence is
    0.51 vs 0.28.
  - No recalibration on external data.
- **Score distributions** by label (descriptive).

### 5.4 Uncertainty reporting

Two kinds of uncertainty are reported separately, as internally:
- seed variability (SD over seeds);
- patient sampling (bootstrap CI).

## 6. Subgroup and sensitivity analyses (pre-declared, descriptive)

**Reporting rules:**
- AUROC with a bootstrap CI only when a subgroup has **≥ 20 positives and
  ≥ 20 negatives**. Otherwise counts only.
- No interaction tests, and no subgroup claims. A subgroup result never
  changes the primary conclusion.

| # | Subgroup | Definition |
|---|---|---|
| S1 | Negative type | csPCa+ vs GG0 negatives; csPCa+ vs GG1 negatives |
| S2 | Gland volume | tertiles, using the PI-CAI development cut points (41.0 / 63.8 mL) |
| S3 | Field strength | 3 T vs 1.5 T (any model-input sequence flagged 1.5 T) |
| S4 | Vendor | Siemens vs non-Siemens (GE / Philips), from the acquisition flags |
| S5 | T2W acquisition | 3D vs 2D (relevant to full bpMRI only) |
| S6 | Biopsy sampling | systematic + fusion / fusion only / systematic only |
| S7 | MRI → biopsy gap | ≤ 90 days vs 91–180 days |

**Expected size.** Over all 1,037 exams, about 44 are at 1.5 T, about 34 are
non-Siemens and 56 have 2D T2W. These counts come from metadata, without
labels. Several subgroups will probably fall under the size rule.

**Context (not a model, not PI-RADS):**
- AUROC of the maximum UCLA suspicion score (1–5) per patient, for patients
  with ≥ 1 scored target; the count is reported.
- The biopsy targets were chosen from this score, so the comparison is
  context only. It is never pooled with or converted to PI-RADS.

**Sensitivity analyses** (same models, no changes):
1. The 90-day cohort.
2. The 365-day cohort.
3. Crop coverage: exclude exams with gland coverage < 0.95 or target coverage
   < 0.9 (descriptive; [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md) §6).
4. HBV model on `external_secondary` exams with usable HBV (robustness).
5. Excluding every acquisition-flagged exam (S3–S5).

## 7. Interpretation constraints (pre-declared)

- **Spectrum differences.**
  - Every external patient was biopsied, while PI-CAI includes MRI-only
    negatives.
  - Over half of the external negatives have GG1 cancer.
  - Prevalence is 0.51 vs 0.28.
  - So a change in AUROC from PI-CAI is not purely a "domain shift" effect.
  - S1 shows how much comes from GG1 negatives.
- **Reference standard.** Biopsy only, with no prostatectomy. Biopsy can miss
  csPCa, and the label window is a project choice.
- **Shortcut learning.** If the CNN does not beat volume (comparison 2), the
  CNN result is not described as image-based evidence beyond gland size.
- **What may not be claimed:**
  - clinical validity or utility;
  - comparability with the PI-CAI leaderboard or with published UCLA results;
  - "generalizes" without qualification.
- **ProViCNet's prior evaluation on UCLA** is irrelevant here, because
  ProViCNet is not evaluated.

## 8. Outputs

- **Aggregate JSON:** `outputs/reports/external_v1_eval.json` (local).
- **Aggregate CSVs** in `docs/checkpoints/<checkpoint>_evidence/`.
- **Per-patient predictions** stay local and git-ignored, because they contain
  dataset patient IDs.
- **Registry entry:** "External evaluation v1", recording the number of looks
  (1).

## 9. Compute

- Inference: 6 models × 750 exams, about 5–10 minutes on the GPU, under 2 GB.
- `ds2` cache build for the external exams: CPU, about 20 minutes (estimate
  from the v1 run).
- Bootstrap: CPU, minutes.

## 10. Procedure after approval (each step committed or recorded before the next)

1. **Script.** Write `scripts/evaluate_external.py`, implementing exactly
   §3–§6.
   - Test it end to end on PI-CAI development cohorts only, plus synthetic
     data. It does not read external labels in testing.
   - Commit it.
2. **Development-only ensemble check** (§3.1). Record it in the registry and
   commit.
3. **External cache.** Build the `ds2` cache for the 1,037 external exams from
   `picai/v1` outputs. Images only. Record the hashes.
4. **Lock.** Run `lock_external_protocol`, a write-once local lock containing:
   - the 6 checkpoint SHA-256s;
   - the thresholds and Platt parameters;
   - the preprocessing version and cache hash;
   - the cohort name and hash;
   - the script commit;
   - this protocol's commit.

   `require_external_lock` must pass.
5. **Run once.** If a crash happens, only bugs that do not depend on the
   results may be fixed, and every fix is recorded in the registry.
6. **Report and stop** for review.

## 11. Decisions needed before approval

1. Seed aggregation: the 3-seed ensemble (recommended) or the per-seed mean
   (§3.1).
2. Whether to include the volume + CNN combination (§4). The default is no.
3. Whether the threshold-correction protocol runs first, so that its outcome
   can be included as a secondary operating point (§5.3).
4. Confirm the reference prevalences for PPV/NPV (0.51 and 0.28).
