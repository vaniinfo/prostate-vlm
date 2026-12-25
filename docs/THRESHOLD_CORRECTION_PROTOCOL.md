# Threshold-correction protocol (development only): PROPOSAL

**Status:** **approved** by the lead (2026-12-24), with amendment 1 below
(D-24.21). Amendment 1 was committed before any nested run started.

**Scope:** the operating-point problem recorded in D-24.18. Locked models,
thresholds and results are **not** changed.

**Hard rules (lead instruction, checkpoint 3 approval §3):**
- Development data only (`picai_dev_pool_all` / `picai_dev_pool_eval`,
  folds `picai_dev_cv5_v1`).
- No threshold, calibration or method choice may use `picai_research_test` or
  any external cohort, either to fit or to select.
- The research-test operating points already reported stay as they are. They
  are not recomputed with a corrected method.

## 1. The problem (verified, D-24.18)

| Where | How the threshold was applied | Sensitivity achieved (target 0.90) |
|---|---|---|
| Development CV | chosen on 4 folds, applied to the 5th fold's model | 0.88–0.90 pooled (stable) |
| Research test | chosen on pooled CV OOF, applied to the **full-pool refit** | 0.68–1.00 across the 12 refits |

- Moving the threshold between fold models works.
- Moving it from the fold models to a **new model trained on all the data**
  does not. The refit's logit scale shifts by up to about 2 logits, and the
  direction varies by seed (median test logit vs CV OOF:
  `threshold_transfer_diagnostic.csv`).
- A fixed offset cannot fix a shift whose sign is random. The correction must
  avoid depending on a single refit's arbitrary scale.

## 2. Candidate methods (pre-declared; no others will be added after results)

Each method is applied identically to the HBV (primary) and full-bpMRI
configurations, with seeds 42/43/44.

| ID | Deployed predictor | Threshold rule |
|---|---|---|
| **A** (current) | one refit on all available training data | smallest threshold with sensitivity ≥ 0.90 on the pooled CV OOF logits |
| **B** (fold ensemble) | mean logit of the K CV fold models; no refit | same rule, on the pooled OOF logits of the single fold models |
| **C** (threshold-centred ensemble) | score = mean over k of (logit_k − t_k), where t_k is fold model k's own sensitivity-0.90 threshold on its held-out fold | flag if score > 0 |

**Not considered** (with reasons):
- **Quantile matching on the target cohort.** It uses the unlabelled score
  distribution of the evaluation cohort, and it breaks under prevalence shift
  (0.28 → 0.51 external).
- **Re-estimating the threshold on any test cohort.** Prohibited.

## 3. Development-only evaluation design (nested CV)

The threshold procedure is simulated one level down, so the step "fold models
→ model trained on more data" is reproduced inside the development pool.

For each configuration (HBV, full bpMRI) × seed (42/43/44) × outer fold
k = 0…4 of `picai_dev_cv5_v1`:

1. **Inner CV.** The 4 outer-training folds serve as the inner folds (the
   existing fold boundaries, so no new split is needed). Train 4 inner models,
   each on 3 of those folds (60% of the pool). Use the locked recipe and the
   locked number of epochs (epoch index e* + 1, no re-selection). Record the
   inner OOF logits.
2. **Outer "refit".** This is the existing CV fold model for outer fold k: it
   was trained on all 4 outer-training folds with the same recipe. Its
   held-out logits at e* are already stored (`oof_logits_by_epoch.npy`), so it
   is not retrained.
3. **Apply each method to outer fold k:**
   - A: threshold from the pooled inner OOF, applied to the outer model's
     logits.
   - B: the mean of the 4 inner models' logits on outer fold k, with the
     pooled-inner-OOF threshold.
   - C: the mean of (inner logit_j − t_j) on outer fold k; flag if > 0.
4. **Record** sensitivity, specificity, fraction flagged and AUROC on outer
   fold k.

This gives 15 replicates per configuration (5 outer folds × 3 seeds).

**Integrity check before any comparison.** For each seed, one outer fold model
is retrained with the nested-run code. Its held-out logits must match the
stored CV OOF logits: bitwise (E1 reproducibility was verified bitwise), or
within 1e-5 as a pre-declared fallback. This confirms the nested code
reproduces the locked recipe.

## 4. Pre-declared decision rule

Primary criterion: mean absolute deviation of the achieved sensitivity from
0.90 across the 15 replicates (|Δsens|). Secondary: the SD of the achieved
sensitivity, specificity, and AUROC.

- Method B or C **replaces** A as the recommended operating-point method only
  if **all** of these hold, relative to A:
  1. mean |Δsens| is lower by ≥ 0.03;
  2. the SD of the achieved sensitivity is lower by ≥ 25% (relative);
  3. mean outer-fold AUROC is not lower by more than 0.01.
- If both B and C qualify, choose the one with the lower mean |Δsens|. On a
  tie within 0.005, choose B (simpler).
- If neither qualifies, keep A. Threshold-dependent metrics are then always
  reported as "operating point not reliably transferable".
- The outcome is written to `DECISIONS.md` and the registry **before** any
  external lock is written.

## 5. How a selected method would be used

- **Research test.** Not used. Its v2 operating points stay as reported, with
  the D-24.18 limitation. Re-scoring it with B or C would be another look at an
  already observed cohort to rescue an operating point. That is not allowed.
- **External evaluation.** Only if the lead approves the result in §4 before
  the external lock.
  - The corrected operating point is then a **secondary, pre-declared**
    analysis.
  - The primary AUROC analysis still uses the locked final refits
    ([EXTERNAL_EVALUATION_PROTOCOL.md](EXTERNAL_EVALUATION_PROTOCOL.md)).
  - If B or C is selected, the 5 CV fold models per seed are retrained to e*
    with checkpoints saved. CV did not save fold weights. Their held-out logits
    must reproduce the stored OOF logits (integrity check as in §3), so they
    are the same models CV evaluated.

## 6. Compute (estimates, from measured CV runtimes)

| Item | HBV (3 seeds) | Full bpMRI (3 seeds) |
|---|---|---|
| Inner models (60 per configuration, 0.6 × pool, e* + 1 epochs) | about 3 GPU-h | about 6 GPU-h |
| Fold models with saved weights (only if B or C is selected) | about 1 GPU-h | about 2 GPU-h |

Peak memory is about 1 GB per job. Up to 3 jobs run in parallel, and the GPU
is checked first. A queue spec and report script will be committed before
any run.

## 7. Limitations

- The nested simulation uses 60% → 80% of the pool, not 80% → 100%. The scale
  shift at the real refit step may differ in size.
- e* is fixed from the full CV, so its selection already saw the outer
  held-out folds. This affects all three methods equally and is accepted to
  keep compute bounded.
- The prevalence shift to the external cohort (0.28 → 0.51) changes PPV and NPV
  whatever threshold method is used. Sensitivity and specificity are
  prevalence-independent only if the case mix is similar, which it is not
  (see the external protocol §7).

## 8. Needs approval

1. Run this protocol (about 9 GPU-h, development only).
2. Whether a selected method may be added to the external protocol as a
   secondary operating point.

## Amendment 1 (2026-12-24, before any run; D-24.21)

The lead approved the experiment with this condition: "threshold estimation,
model fitting and method selection do not use the corresponding outer
validation fold." The original §3 fixed the epoch at the full-CV e*, which had
been chosen with every fold, including the outer one. To meet the condition:

1. **The epoch is re-selected inside the inner CV.** Inner models train for the
   full 40-epoch schedule and record logits after every epoch. e_in is chosen by
   the locked rule (argmax of the 3-epoch moving average of the mean inner-fold
   AUROC) on the inner OOF only. Method A then uses the stored CV model of the
   outer fold at epoch e_in, taken from `oof_logits_by_epoch.npy`. That model
   was trained only on the outer-training folds, with the same 40-epoch
   schedule.
2. **Leakage guards.**
   - The nested code raises an error if any outer-fold patient is in inner
     training or inner held-out data.
   - Outer labels are not passed to training.
   - The analysis script checks again that no outer rows are in the inner data.
3. **Decision per configuration.** The §4 rule is applied separately to HBV
   and to full bpMRI, because each is a separate locked model in the external
   protocol. If they disagree, both outcomes are reported.
4. **Integrity check.** For each configuration and seed, CV fold 0 is retrained
   (`verify-fold`). Its held-out logits must equal the stored OOF logits at every
   epoch (bitwise, or max |diff| ≤ 1e-5). If any check fails, the method
   comparison for that configuration is withheld.
5. **Secondary: volume + CNN.** This was added for the external-protocol
   decision. In each replicate, a logistic regression on [gland volume, CNN
   logit] is fitted on the inner OOF and applied to the outer fold, using A
   logits and B logits. It is compared with volume alone and with CNN alone.
   - **Development feasibility:** the mean of AUROC(combined, A) − AUROC(volume)
     is > 0, and the difference is positive in ≥ 10 of 15 HBV replicates.
6. **Compute.** Inner models train for 40 epochs instead of e* + 1. The new
   estimate is about 15 GPU-h: 30 nested jobs plus 6 checks, with up to 3 in
   parallel.

**Committed before any run:**
- code: `src/prostate_vlm/training/nested.py`, the `train_cnn_cv.py` stages
  `nested` and `verify-fold`;
- analysis: `scripts/threshold_correction_report.py`;
- queue: `configs/queues/e1nest_v1.json`.

