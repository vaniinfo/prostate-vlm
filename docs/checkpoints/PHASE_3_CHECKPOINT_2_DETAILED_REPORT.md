# Prostate-VLM: Phase 3 checkpoint 2, detailed scientific report (2026-12-24)

**For:** an independent reviewer without repository access. Aggregate data
only; no patient identifiers, exam keys or per-patient rows.

**Labels used in this report:**
- **Observed** = computed by a script from run artifacts.
- **Conclusion** = follows from observed results.
- **Hypothesis** = not tested.

## 1. Context and approved decisions

- **Project.** Patient-level detection of clinically significant prostate
  cancer (csPCa, ISUP GG ≥ 2) from bpMRI. Track A benchmarks image and
  vision–language models. Track B (contrastive image–text training) is under
  review.
- **Data.** PI-CAI public v2.0 (1,500 exams; 1 exam excluded by a
  label-independent preprocessing check). The research split has
  development = train + validation, and a research test set of 444 patients
  (126 positive).
  - The test set was **already observed once** (protocol v1, checkpoint 1).
  - An external cohort (Prostate-MRI-US-Biopsy, primary n = 750) is locked
    and **not evaluated**.
- **Why protocol v2.** v1 selected the epoch and threshold on 148 validation
  patients (42 positive). That gave optimistic selection: validation 0.789
  vs test 0.701.
- **What protocol v2 does.** All selection happens inside 5-fold
  patient-level CV over the 1,031 development patients (292 positive). The
  rules were declared in advance:
  - **Epoch:** the argmax of the 3-epoch centred moving average of the mean
    fold AUROC.
  - **Calibration and threshold:** Platt scaling, and the smallest threshold
    with sensitivity ≥ 0.90, both on the pooled out-of-fold (OOF) logits.
  - **Honest threshold and calibration estimates:** threshold transfer
    (4 folds → 5th) and cross-fitted calibration.
  - **Tolerance rule for input selection:** keep full bpMRI unless another
    input beats it by at least the seed SD. "Seed SD" = the larger of the two
    configurations' SDs over 3 seeds; this detail was recorded before
    aggregation.
- **Instructions for this step (lead's approval, 2026-12-24):**
  - finish the 12 runs;
  - run the development-only analysis and the gland-volume analysis;
  - lock the configurations;
  - **no test evaluation until the lead approves**;
  - no external evaluation, no Phase 4.

## 2. Experiment 3B-2: multi-seed CNN cross-validation

| Item | Value |
|---|---|
| Hypothesis (pre-declared primary comparison) | Full bpMRI (T2W+HBV+ADC) differs from each single sequence |
| Cohort role | Development only. Training side: 1,046 exams (all exams of the training-fold patients). Held-out side: 1,031 patients (earliest exam each), 292 positive / 739 negative |
| Folds | 5 patient-level folds, label-stratified, fixed seed; 206–207 patients and 58–59 positives per fold; identical for all 12 runs |
| Model | MONAI 3D ResNet-18, random init, 33.2 M parameters, deterministic algorithms |
| Training | 40-epoch schedule, batch 8, AdamW lr 3e-4, wd 0.05, bf16, positive-class weight; identical to E1 (no tuning) |
| Preprocessing | Gland-centred crop (AI gland mask, label-independent) [3 × 24 × 128 × 128] at 1 × 1 × 3 mm |
| Inputs × seeds | {T2W+HBV+ADC, ADC, T2W, HBV} × {42, 43, 44} |
| Controls | Gland volume alone (AI mask; smaller = higher risk); radiologist max PI-RADS as context only (it is partly circular with the label) |
| Hardware | 1 × RTX 3090 24 GB; up to 3 runs in parallel; ≤ 1.16 GB GPU memory per run |

**Execution and deviations:**
- 2 runs finished on 2026-12-21.
- 3 runs were interrupted when a session ended and were restarted from the
  beginning. Kept unchanged: the old folders and logs. Every shared epoch had
  identical loss and AUROC, so the runs are bitwise deterministic.
- 7 runs ran on 2026-12-24.
- Code commit: 5 of the runs ran at a later commit. The only change under
  `src/` was a new analysis module that training does not import. Training
  code, configuration and the tensor cache hash are unchanged, as verified by
  a pre-flight check.
- No failures. No changes to architecture, hyperparameters, preprocessing or
  splits.

### 2.1 Per-configuration results (observed; mean ± SD over 3 seeds)

| Input | CV mean fold AUROC | Pooled OOF AUROC | Pooled OOF AUPRC (chance 0.283) | Biopsy-verified OOF AUROC (n = 709, 292 pos) | Selected epochs (s42/43/44) | Transferred sens / spec at the sens-0.90 threshold | Cross-fit Brier / ECE | GPU-hours (3 seeds) |
|---|---|---|---|---|---|---|---|---|
| T2W+HBV+ADC | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.453 ± 0.003 | 0.646 ± 0.008 | 27/25/25 | 0.900 / 0.280 | 0.187 / 0.038 | 3.05 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.439 ± 0.016 | 0.631 ± 0.007 | 25/24/24 | 0.893 / 0.249 | 0.190 / 0.033 | 1.98 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.399 ± 0.023 | 0.612 ± 0.017 | 19/18/23 | 0.895 / 0.217 | 0.195 / 0.044 | 2.07 |
| HBV | 0.727 ± 0.009 | 0.715 ± 0.014 | 0.497 ± 0.019 | 0.666 ± 0.012 | 22/27/22 | 0.891 / 0.282 | 0.180 / 0.036 | 1.60 |

Per-run values, including 95% CIs, per-fold AUROCs, thresholds and Platt
parameters, are in `phase3_cp2_evidence/cv_runs.csv`. The HBV pooled OOF
AUROC 95% CIs per seed are 0.683–0.754, 0.693–0.762 and 0.664–0.736.

### 2.2 Two kinds of uncertainty (observed)

| Source | Size |
|---|---|
| Training seed (SD of the pooled OOF AUROC over 3 seeds) | 0.003–0.014 |
| Patient sampling (mean width of one run's 95% bootstrap CI) | 0.070–0.073 |
| Fold-to-fold spread within a run (mean SD) | 0.038–0.056 |

**Conclusion.** With n = 1,031 and 292 positives, patient sampling dominates.
Differences of 0.02–0.03 between inputs are within the CI of any single run.

### 2.3 Primary comparison and selection (observed; pre-declared rule)

| Full − single (CV mean fold AUROC) | Mean ± SD over seeds | Folds favouring full (seed mean) |
|---|---|---|
| − ADC | +0.029 ± 0.010 | 4 / 5 |
| − T2W | +0.045 ± 0.003 | 5 / 5 |
| − HBV | −0.025 ± 0.015 | 2 / 5 |

- There are 3 comparisons and no multiplicity correction; they are
  descriptive. No formal significance test is declared for CV differences.
- **Selection:** HBV is best by 0.0246, against a tolerance of 0.0095.
  **HBV is the selected primary input.**
- All 12 configurations are locked in the experiment registry (committed
  `77a76a0`), as required before any test evaluation. The full-bpMRI epoch
  for official folds is 25 (the median of 27/25/25).
- **Historical note (corrected statement).**
  - Under v1 the test AUROCs were ADC 0.725, T2W 0.721, full 0.701 and
    HBV 0.685, on one seed with selection on 42 validation positives.
  - The v2 development ordering is HBV > full > ADC > T2W.
  - The v1 test ordering was not used, and must not be used, to change the
    selection.
  - **Hypothesis:** the v1 ordering mostly reflects selection noise.
    Untested until test evaluation is approved.

### 2.4 Thresholds and calibration (observed)

- **Transfer.** The sensitivity-0.90 threshold chosen on 4 folds and applied
  to the 5th gives pooled sensitivity 0.88–0.90 for every run. Specificity is
  low: 0.19–0.30.
- **Variation across folds and seeds.**
  - The per-fold threshold SD is 0.16–0.47 logits.
  - The raw HBV thresholds differ widely across seeds: −1.89, −4.22 and
    −2.72 logits. Logit scales differ between seeds, so a threshold is
    specific to its model and seed.
- **Calibration.** Cross-fitted Platt calibration gives a Brier score of
  0.176–0.199 and an ECE of 0.022–0.056.
- **Limitation.** Each final refit sees about 25% more data than a fold
  model, so its logit scale may shift. The test sensitivity will be reported
  against the 0.90 target, not assumed.

### 2.5 Learning curves (observed)

- The seed-mean fold AUROC rises until epochs 20–27 and then plateaus or
  slightly declines (`learning_curves_mean_fold_auroc.csv`).
- T2W peaks earliest, at epochs 18–23.

### 2.6 Exploratory: late fusion (not pre-declared as a candidate; not selectable)

| Seed | Late fusion pooled OOF AUROC (95% CI) | Early fusion (full bpMRI) | DeLong p |
|---|---|---|---|
| 42 | 0.734 (0.699–0.767) | 0.700 | 0.043 |
| 43 | 0.736 (0.701–0.769) | 0.682 | 0.0004 |
| 44 | 0.724 (0.689–0.759) | 0.703 | 0.16 |

Late fusion here means averaging the logits of the three single-sequence
models, which uses three times the compute.

**Hypothesis:** single-channel models make better use of each sequence than
the 3-channel stem does. A test of this would need a new pre-declaration.

## 3. Gland-volume analysis (development only)

**Why.** On the research test set, AI gland volume alone reached AUROC 0.688,
no worse than any v1 CNN.

**Method** (pre-declared; operational details recorded before aggregation):
- volume = AI gland mask volume (Bosma22b);
- logistic regression arms: [volume], [CNN OOF logit] and [volume + CNN],
  cross-fitted on the same 5 folds;
- tertile cuts 41.0 / 63.8 mL;
- incremental value = AUROC([volume + CNN]) − AUROC([volume]).

**Exploratory analyses (labelled as such):**
- paired-bootstrap CI of the gain;
- nested likelihood-ratio test;
- Spearman correlation by label class;
- combined AUROC within tertiles;
- reference-standard split;
- log-volume sensitivity.

### 3.1 Volume alone (observed)

| Item | Value |
|---|---|
| AUROC (all, n = 1,031) | 0.647 (0.610–0.683) |
| AUROC (biopsy-verified, n = 709) | 0.596 (0.554–0.639) |
| Within tertiles (small / medium / large) | 0.514 / 0.496 / 0.610 |
| Tertile n (positives) | 344 (141) / 342 (96) / 345 (55) |
| Median volume, mL | positives 42.0; biopsied negatives 49.4; MRI-negative unbiopsied 62.1 |

The volume signal is partly due to the reference standard:
- positives vs biopsied negatives: AUROC 0.593;
- positives vs MRI-negative, unbiopsied negatives: AUROC 0.710.

### 3.2 CNN vs volume vs combined (observed; mean ± SD over seeds)

| Input | CNN | Volume + CNN | Incremental value over volume | Per-seed paired-bootstrap 95% CI | DeLong CNN − volume, p per seed | Biopsy-verified incremental value |
|---|---|---|---|---|---|---|
| T2W+HBV+ADC | 0.695 | 0.703 | +0.059 ± 0.008 | 0.031–0.093; 0.019–0.080; 0.035–0.095 | 0.009; 0.071; 0.005 | +0.055 |
| ADC | 0.664 | 0.676 | +0.032 ± 0.005 | 0.009–0.064; 0.002–0.052; 0.005–0.060 | 0.35; 0.34; 0.24 | +0.039 |
| T2W | 0.643 | 0.665 | +0.020 ± 0.016 | 0.004–0.047; **−0.016–0.020**; 0.007–0.059 | 0.73; 0.40; 0.77 | +0.025 |
| HBV | 0.715 | 0.720 | +0.076 ± 0.015 | 0.039–0.113; 0.054–0.125; 0.028–0.093 | 0.0009; 0.0002; 0.011 | +0.075 |

**HBV detail (per seed, exploratory where noted):**
- CNN AUROC within the small / medium / large volume tertiles:
  0.61–0.64 / 0.71–0.77 / 0.66–0.73.
- Spearman correlation between the CNN score and small gland size:
  0.38–0.40 overall, 0.10–0.21 within positives, 0.37–0.40 within negatives.
- Combined minus CNN: +0.001 to +0.007. Adding volume to the HBV CNN adds
  almost nothing in AUROC.
- Reference-standard split, CNN AUROC:
  - positives vs biopsied negatives: 0.654–0.678;
  - positives vs MRI-negative unbiopsied: 0.760–0.791.
- The log-volume sensitivity analysis gives the same conclusions.

**Conclusions:**
- The HBV and full-bpMRI CNNs add discrimination beyond gland volume, with
  CIs excluding 0 for every seed. This holds in the biopsy-verified subset
  and within volume strata, where volume itself is near chance.
- **Not concluded:**
  - that the CNN ignores volume: its score correlates with volume, especially
    among negatives;
  - that the CNN uses a shortcut: correlation is not proof, per the
    pre-declared interpretation rule.
- Every model, volume included, performs better against MRI-negative
  unbiopsied negatives than against biopsied negatives. This is consistent
  with partial reference-standard circularity.

## 4. Other §12 items (documented; no experiments run)

| Item | State | Document |
|---|---|---|
| ProViCNet (prostate-specific encoder) | Passed: licence (MIT code; weights MIT per model card), code review, pinned revisions, SHA-256 checksums, preprocessing review. **Failed: dataset overlap.** The paper says PI-CAI and UCLA were held out, but the released training code combines PI-CAI and UCLA training splits, and the checkpoint names say "All dataset". The experiment was **not started**. Weights were downloaded outside the repo and never loaded. | `PROVICNET_PREPARATION.md` |
| ProFound | Deferred: no weights licence, and PI-CAI is in its pretraining | `PRETRAINED_ENCODER_VERIFICATION.md` §2.14 |
| MedSigLIP, Gemma 3 4B, MedGemma 1.5 4B | Blocked: the Hugging Face token is invalid; the lead must accept the terms personally | — |
| Track B | The Option B ("revise") summary is complete. It compares text supervision with matched categorical and numeric supervision, plus tabular-only and shuffled-text controls. Key point: PI-CAI annotation-derived text holds no information beyond the structured labels, so even a positive result could not show "language understanding". | `TRACK_B_OPTION_B_SUMMARY.md` |
| Student branch `codex-dev` | Untouched. A technical handoff (protocol v1 → v2, test reuse, no cloud upload of imaging) is written. | `STUDENT_HANDOFF_PROTOCOL_V2.md` |
| Recovery documents | `STATUS.md`, `HANDOFF.md`, `DECISIONS.md` and `NEXT_STEPS.md` are current (decisions D-24.14 and D-24.15 added) | repo root |

## 5. Files changed and checks

**Commits** (local, `phase-3-checkpoint`; GitHub is still at `a58fbd9`):
- `66c4bcb`: queue and pre-flight tools.
- `7996f8e`: analysis scripts and recovery docs.
- `2874da8`: ProViCNet preparation.
- `77a76a0`: registry and locked configurations, plus summary docs.
- This report and its evidence are in the next commit.

**Tests:** 153 passed.

**Privacy:** a scan of the diff found no PI-CAI or external patient
identifiers, tokens or email addresses. Evidence files hold aggregates only.

**Running jobs:** none. The queue finished with 12/12 `done`.

**Unapproved changes:** none. No test, external or official-fold
evaluation, and no refits.

## 6. Limitations

- **No test confirmation of the v2 selection.** The test set was already
  observed once. One more evaluation per locked configuration is planned,
  each listed in the registry.
- **Reference standard.**
  - 43% of development negatives were never biopsied, so their labels
    depend on the MRI read.
  - In the biopsy-verified subset, AUROCs drop by 0.03–0.05.
- **Fixed recipe.** One architecture, one recipe, a random-init backbone and
  no tuning. Results are not comparable to the PI-CAI leaderboard, which
  uses lesion-supervised detectors and different cohorts.
- **Low specificity at sensitivity 0.90** (about 0.28). These are not
  clinically usable operating points.
- **Small seed count.** 3 seeds give a rough SD only.
- **Overlap uncertainty.** ProViCNet's training-data overlap with PI-CAI is
  unresolved.

## 7. Decisions requested

| # | Decision | Recommendation | Effort / GPU | Risk |
|---|---|---|---|---|
| 1 | Approve the locked configurations (HBV primary; 12 refits, each evaluated once on the research test set) | Approve | about 3 GPU-hours, local | Another look at the observed test set; mitigated by logging every evaluation and making no selection from test |
| 2 | Official PI-CAI folds (full bpMRI, epoch 25, threshold-free metrics, reported separately) | After item 1 | about 1 GPU-hour per seed | Low |
| 3 | ProViCNet | Email the authors about the training data first. Otherwise run development-only with every result labelled "overlap unresolved". | 15–30 min GPU | Optimistic results if PI-CAI was in training |
| 4 | Hugging Face access for the VLM pilot | The lead logs in and accepts the terms personally | — | — |
| 5 | Late fusion as a future pre-declared candidate | Pre-declare it for a later round. It cannot replace the current selection. | small | Selection-after-seeing risk; must be a new protocol entry |
| 6 | Track B Option B detailed proposal | Review the summary first | — | — |
| 7 | Push `phase-3-checkpoint` (no merge) | Approve after the lead's own look at the diff | — | Public repository; the privacy scan is clean |

## 8. Evidence package (`phase3_cp2_evidence/`, aggregate only)

| File | Contents |
|---|---|
| `cv_runs.csv` | 12 runs: epoch, per-fold AUROC, pooled AUROC/AUPRC with CIs, biopsy-verified AUROC, threshold, transfer, calibration, Platt, compute |
| `cv_configs_seed_summary.csv` | Per input: seed mean, SD and values for each metric; patient-sampling summaries; GPU-hours |
| `primary_comparison.csv` | Full minus single: per seed and per fold |
| `learning_curves_mean_fold_auroc.csv` | Seed-mean fold AUROC by epoch, per input |
| `late_fusion_exploratory.csv` | Late vs early fusion per seed, DeLong |
| `gland_volume_by_run.csv` | Per run: volume / CNN / combined AUROCs, incremental value with CI, DeLong, tertiles, Spearman, reference-standard split |
| `gland_volume_context.csv` | Cohort counts, tertiles, median volumes, volume-only AUROCs, PI-RADS context |

No figures are included. The results are not image-dependent, and no
patient images are shared.
