# Prostate-VLM: Phase 3 checkpoint 2, executive summary (2026-12-24)

**For:** the project lead and the independent research supervisor. Neither
needs repository access. Aggregate numbers only; no patient-level data.

**State:** stopped for review, as instructed. Every item in the §12 stop
list of the "Recovery Approval and Phase 3 Continuation" instruction is done.
Nothing was evaluated on the research test set or the external cohort. All
commits are local on `phase-3-checkpoint` and not pushed.

## Task: patient-level csPCa classification from bpMRI

- **Task.** Detect clinically significant prostate cancer (ISUP grade group
  ≥ 2) from biparametric MRI (bpMRI), per patient.
- **Data.** PI-CAI public data, development pool: 1,031 patients, 292
  positive.
- **Model.** 3D ResNet-18, randomly initialized.
- **Design.** 4 input variants × 3 seeds, on the same 5 patient-level folds
  (protocol v2).

## Results (observed, development cross-validation only)

| Input | CV mean fold AUROC (mean ± SD, 3 seeds) | Pooled out-of-fold AUROC | Biopsy-verified subset AUROC (n = 709) | Gain over gland volume alone |
|---|---|---|---|---|
| T2W + HBV + ADC (full bpMRI) | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.646 | +0.059 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.631 | +0.032 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.612 | +0.020 |
| **HBV** | **0.727 ± 0.009** | **0.715 ± 0.014** | **0.666** | **+0.076** |
| AI gland volume alone (smaller = higher risk) | — | 0.647 (0.610–0.683) | 0.596 | — |
| Radiologist max PI-RADS (context; not a model) | — | 0.858 | 0.756 | — |

## Key findings

1. **The pre-declared rule selects HBV.**
   - HBV beats full bpMRI by 0.025. The tolerance (the larger seed SD) is
     0.0095, so the margin exceeds it.
   - All 12 configurations are locked and committed before any test use:
     epoch, threshold, Platt calibration and CV run for each.
2. **The ordering is not the v1 ordering.**
   - In the earlier single-seed v1 test run, HBV was the lowest (0.685).
   - That test result was not used to select. It is the reason test
     confirmation matters.
3. **Uncertainty is dominated by patient sampling, not by seeds.**
   - The seed SD is 0.003–0.014.
   - A single run's 95% CI is about 0.07 wide.
4. **The CNN adds information beyond gland volume.**
   - **Combined model (volume + HBV CNN):** it beats volume alone by +0.076.
     The bootstrap CIs exclude 0 for every seed, also in the biopsy-verified
     subset.
   - **Within gland-volume tertiles:** HBV CNN AUROC is 0.61–0.77, while
     volume alone is about 0.50 in two of the tertiles.
   - **Correlation:** the CNN score correlates with small gland size
     (Spearman about 0.4). By the pre-declared rule, this is not treated as
     proof of a shortcut.
5. **Thresholds behave as designed on development data.**
   - The sensitivity-0.90 threshold transfers between folds at 0.88–0.90
     sensitivity, with specificity about 0.28.
   - The raw threshold value varies across seeds, so each refit uses its own
     seed's threshold.
6. **Exploratory only.**
   - Late fusion (averaging the three single-sequence models) reaches about
     0.73, above early fusion.
   - It was not pre-declared and is not selectable.

## Other §12 items

- **ProViCNet: prepared, not run.**
  - Passed: licence, code review, pinned revisions, checksums and
    preprocessing.
  - Failed: the training-data overlap check. The released code and
    checkpoint names suggest PI-CAI and UCLA data were used in training,
    contrary to the paper.
- **ProFound:** deferred (no weights licence).
- **Gemma, MedGemma and MedSigLIP:** blocked until the lead restores Hugging
  Face access.
- **Track B:** the Option B ("revise") summary, with the
  language-vs-structured-supervision comparison, is ready. Phase 4 is not
  started.
- **Recovery documents:** STATUS, HANDOFF, DECISIONS and NEXT_STEPS are
  current.

## Limitations

- **No test confirmation.** Every number above is development
  cross-validation.
- **One architecture, no tuning.**
- **Reference standard.** 43% of the negatives were never biopsied, so
  their labels depend on the MRI read. That is why biopsy-verified results
  are reported.
- **Test set already observed.** The 444-patient research test set was seen
  once under protocol v1.

## Decisions needed

1. **Approve the locked configurations** (recommended). This lets us run the
   12 final refits plus one research-test evaluation each: about 3 GPU-hours,
   local.
2. **Official PI-CAI folds** at fixed epoch 25: about 1 GPU-hour per seed.
   Recommended after item 1.
3. **ProViCNet.** Either ask the authors about the training data first
   (recommended), or run a development-only experiment with every result
   labelled "overlap unresolved".
4. **Hugging Face access** for the VLM pilot.
5. **Track B Option B proposal**, before any Phase 4 work.
6. **Push `phase-3-checkpoint`.** A privacy scan of the diff found nothing;
   no merge to `main`.

Details: `PHASE_3_CHECKPOINT_2_DETAILED_REPORT.md`. Evidence CSVs:
`phase3_cp2_evidence/`.
