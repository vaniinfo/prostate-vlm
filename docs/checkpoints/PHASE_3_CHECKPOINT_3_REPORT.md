# Prostate-VLM: Phase 3 checkpoint 3 report (2026-12-24)

**For:** the project lead and the independent research supervisor.
Aggregate numbers only; no patient-level data.

**State:** stopped for review, as required by §12 of the "Phase 3 Multi-Seed
Checkpoint Approval". The locked CNN research-test evaluation and the
official-fold runs are complete.

**Not started:** external evaluation, Phase 4, ProViCNet runs, Hugging Face
models.

**Labels in this report:**
- **[V]** verified result;
- **[E]** exploratory;
- **[P]** proposal, not done.

## Executive summary

- **[V]** All 12 locked configurations were refitted on the development pool
  (1,046 exams). Each was evaluated **once** on the research test set: 444
  patients, 126 positive. That set was already observed in protocol v1, so it
  is not untouched.
- **[V]** Before training, every refit was checked against the lock record:
  epoch, seed, inputs, threshold, Platt parameters, pool and test hashes, and
  a clean commit. All 12 matched.
- **[V]** Nothing was changed after the test results were seen. HBV remains the
  primary input.
- **[V]** The selected HBV model reached **test AUROC 0.713 ± 0.030** (3 seeds).
  - Full bpMRI: 0.701 ± 0.014.
  - ADC: 0.715 ± 0.037.
  - T2W: 0.681 ± 0.022.
  - No input is reliably better than another.
  - No input is reliably better than gland volume alone (0.688).
  - All are well below the radiologist's PI-RADS on the biopsy-verified subset
    (0.776 vs 0.63–0.68).
- **[V]** The development result that the CNN adds to gland volume was **not
  confirmed** on test. HBV − volume = +0.024 ± 0.030, with p ≥ 0.10 in every
  seed.
- **[V] Unexpected:** the sensitivity-0.90 threshold transferred from CV gives
  test sensitivity of 0.68–1.00 across refits. Recorded as a limitation; not
  re-tuned.
- **[V]** Official PI-CAI 5 folds:
  - Full bpMRI 0.725 ± 0.015; HBV 0.731 ± 0.013 (mean fold AUROC). The two are
    indistinguishable.
  - Every research-test patient is also in one official validation fold, so
    these runs are not an independent check.
  - Not comparable to the PI-CAI leaderboard.
- **[V] Process deviation:** three official runs started with uncommitted
  documentation edits. The code was byte-identical to the commit. The
  deviation is disclosed (D-24.19).

## 1. Completed work

| Item (approval §) | Result | Where |
|---|---|---|
| §1 Lock verification and record | Done. Each configuration's settings were checked against its CV run, the aggregate and the registry at `77a76a0`, and `--check` passed. The cache hashes were recorded, and CV results were preserved. | `configs/locks/e1cv_v2_final.lock.json`, `scripts/lock_final_configs.py` |
| §2 Final refits and one test evaluation each | Done: 12 of 12. The report script was committed (`e1final_v2`, `e5c01b3`) before any v2 result. | registry "E1-final protocol v2" |
| §3 Gland volume | Development analyses preserved; confirmation below | registry; `gland_volume_dev_v2.json` (local) |
| §4 Fusion | Late fusion kept exploratory. Future design written. | `docs/FUTURE_SEQUENCE_FUSION.md` [P] |
| §5 Official folds | Done: 6 of 6 (`e1off_v2`). The report script was committed (`8be2a24`) before the results. | registry "E1-official protocol v2" |
| §6 ProViCNet | Evidence summary (confirmed vs inferred). Author email **drafted, not sent**. Not run. | `docs/PROVICNET_PROVENANCE_EVIDENCE.md` |
| §7 Hugging Face | Blocked: the lead's access is not yet restored | — |
| §8 Track B | Option B summary with §13 Limitations; feasibility review in place | `docs/TRACK_B_OPTION_B_SUMMARY.md`, `docs/TRACK_B_FEASIBILITY_REVIEW.md` |
| §9 Reference standard | Composition and implications documented | `docs/REFERENCE_STANDARD.md` |
| §10 Git | Checks passed; `phase-3-checkpoint` pushed; `main` untouched | below |

## 2. Results

### 2.1 Research test, locked refits [V]

These are the mean ± SD over seeds 42/43/44.
- Sensitivity and specificity are measured at the threshold transferred from
  CV.
- The biopsy-verified subset has n = 304, with prevalence 0.41.

| Input | AUROC | AUPRC | Sens | Spec | PPV | NPV | Brier | ECE | Biopsy-verified AUROC |
|---|---|---|---|---|---|---|---|---|---|
| T2W+HBV+ADC | 0.701 ± 0.014 | 0.508 | 0.81 ± 0.12 | 0.39 ± 0.18 | 0.35 | 0.85 | 0.183 | 0.069 | 0.647 |
| ADC | 0.715 ± 0.037 | 0.490 | 0.94 ± 0.04 | 0.20 ± 0.10 | 0.32 | 0.91 | 0.186 | 0.084 | 0.682 |
| T2W | 0.681 ± 0.022 | 0.443 | 0.92 ± 0.09 | 0.26 ± 0.18 | 0.34 | 0.92 | 0.190 | 0.075 | 0.637 |
| **HBV (primary)** | **0.713 ± 0.030** | 0.488 | 0.90 ± 0.05 | 0.34 ± 0.03 | 0.35 | 0.90 | 0.181 | 0.045 | 0.633 |
| Gland volume alone | 0.688 (0.638–0.743) | — | — | — | — | — | — | — | 0.639 |
| Max PI-RADS (context) | 0.870 | — | — | — | — | — | — | — | 0.776 |

- **HBV per seed.**
  - AUROC: 0.678 / 0.735 / 0.725.
  - Sensitivity: 0.85 / 0.95 / 0.91.
  - Specificity: 0.36 / 0.31 / 0.34.
- **Seed vs patient-sampling uncertainty.**
  - The seed SD of test AUROC is 0.014–0.037. On test it is larger than in CV
    (0.007–0.012), because each refit is a single model rather than an average
    of 5 folds.
  - A single run's patient-bootstrap 95% CI is 0.10–0.11 wide.
  - Both sources of uncertainty are bigger than the CV gap that selected HBV
    (0.025).
- **Paired comparisons** (6 input pairs × 3 seeds; DeLong and paired
  bootstrap).
  - 1 of 18 has p < 0.05: full − ADC, seed 43, −0.065, p = 0.020.
  - T2W − HBV, seed 44, is borderline: p = 0.051, while its bootstrap CI
    just excludes 0.
  - The signs flip across seeds, so there is no consistent ranking.
- **Gland volume.**
  - CNN − volume: HBV +0.024 ± 0.030, full +0.012 ± 0.014, ADC +0.027 ± 0.037,
    T2W −0.007 ± 0.022.
  - Only ADC seed 43 is significant (p = 0.015).
- **PI-RADS** (context only, because PI-RADS is part of the reference standard):
  on the biopsy-verified subset every CNN is lower, with p < 0.01 in 11 of 12
  runs.
- **Calibration.**
  - Platt scaling was transferred from CV.
  - Brier 0.177–0.202; ECE 0.033–0.115.
  - HBV is the best calibrated (ECE 0.045).
- **Compute.**
  - Each refit took 4.6–10.2 min, with peak GPU memory of about 1.0 GB.
  - 1.31 GPU-h in total.

### 2.2 Official PI-CAI 5 folds [V]

These runs are separate from the research split and not comparable to the
leaderboard.

| Input (epoch idx) | Per seed | Mean ± SD | Fold SD | AUPRC | GPU-h |
|---|---|---|---|---|---|
| T2W+HBV+ADC (25) | 0.711 / 0.722 / 0.742 | 0.725 ± 0.015 | 0.019 | 0.532 | 2.29 |
| HBV (22) | 0.725 / 0.722 / 0.745 | 0.731 ± 0.013 | 0.023 | 0.522 | 1.17 |

- **Why these epochs.**
  - Epoch 25 is the pre-declared D-22.5 rule: the median of the full-bpMRI CV
    epochs 27/25/25. It is therefore appropriate for the full-bpMRI
    configuration only.
  - HBV uses the same rule on its own CV epochs 22/27/22, giving 22
    (D-24.17). This was recorded before the runs.
- **Overlap with the research split.**
  - Of the patients in the 5 validation folds, 82/82/91/97/92 are
    research-test patients (444 in total).
  - Each of those patients is on the training side of the other four folds.

## 3. Key findings

1. **[V] HBV generalizes about as well as the other inputs, but not better.**
   - The development CV margin (0.025) is smaller than the test noise.
   - The official folds also show HBV ≈ full bpMRI.
   - HBV stays primary by the pre-declared rule. The results do not support
     saying HBV is superior.
2. **[V] Patient-level CNN discrimination is about 0.70–0.73 everywhere:** CV,
   test and official folds.
3. **[V] Gland volume explains much of what the CNN achieves on test.** The
   development incremental value (cross-fitted volume + CNN, pre-declared)
   does not replicate as a significant CNN − volume AUROC difference on test.
   We cannot claim the CNN adds information beyond volume. We also cannot
   claim it is free of shortcut learning.
4. **[V] On the biopsy-verified subset all models lose 0.03–0.08 AUROC,** and
   they stay far below PI-RADS. The subset is not representative: it is the
   patients who were biopsied (`docs/REFERENCE_STANDARD.md`).

## 4. Confirmation for §3 (gland volume)

- **[V] Compared on development data with cross-fitting:** volume alone, CNN
  alone, and volume + CNN.
  - The method is logistic regression fitted on 4 folds and applied to the 5th
    (`scripts/gland_volume_dev_analysis.py`, `crossfit_lr`).
  - The combined predictor **was pre-specified**: in the 3B-2 plan, D-22.3,
    with operational details fixed before aggregation in D-24.4.
- **[V] The combined predictor was not evaluated on test.** The test script
  compares each CNN with volume (DeLong, within tertiles, Spearman) but does
  not fit volume + CNN. Doing so would need approval.

## 5. Methodological changes and deviations

- **None to the locked configurations, thresholds, calibration or preprocessing.**
- **D-24.19.** The official-fold report now accepts a `dirty` git flag only
  when the code and configs are byte-identical to the recorded commit, and it
  records the flag. This check was added after training and before the results
  were aggregated. Rule from now on: no repository edits while a queue is
  launching jobs.

## 6. Unexpected results

- **Threshold instability (D-24.18).**
  - In CV, 75–84% of patients were flagged positive. On test the refits flag
    48–93%.
  - Cause: the refit on the full pool has a different logit scale from the CV
    fold models (shifts of up to about 2 logits).
  - Effect: AUROC is unaffected, but operating-point metrics are unreliable.
- **Seed variance roughly doubled on test**, compared with CV.

## 7. Limitations and blockers

- The test set had already been observed. There is only one public dataset.
  The labels mix biopsy and MRI follow-up, with 44% of negatives not biopsied.
- The official folds overlap the research split.
- Blockers:
  - Hugging Face access (the lead's account).
  - ProViCNet provenance: the email is the lead's to send.
  - ProFound licence (deferred).

## 8. Decisions needed

1. **Threshold transfer.** Accept it as a reported limitation, or approve a
   future protocol proposal **[P]**: the CV 5-fold ensemble as the final model,
   or a rank/quantile-based threshold. Either fix would need data not yet
   observed, such as the external cohort, to evaluate it fairly.
2. **Deviation D-24.19.** Accept it, or request a re-run of 3 runs (about
   2 GPU-h).
3. **ProViCNet.** Send the drafted email or not.
4. **Hugging Face access** for MedSigLIP / Gemma 3 / MedGemma.
5. **Track B Option B,** before any Phase 4 work.
6. **External evaluation** of the locked HBV configuration (separate approval).

## 9. Recommended next experiments [P]

1. External evaluation of the locked HBV model, with the full-bpMRI model as
   secondary. This is the only remaining independent test.
2. Pre-declare a threshold-transfer fix before the external run, so it can be
   assessed cleanly.
3. Sequence-fusion study, development-only (`docs/FUTURE_SEQUENCE_FUSION.md`).
4. A MedSigLIP frozen probe once access is restored, on the same 5 folds.

## 10. Evidence package

All files are in `docs/checkpoints/phase3_cp3_evidence/` and contain aggregates
only.
- `test_per_run.csv`, `test_per_input_seed_summary.csv`,
  `test_paired_comparisons.csv`, `test_calibration_bins.csv`,
  `test_baselines.csv`, `threshold_transfer_diagnostic.csv`.
- `official_folds_per_run.csv`, `official_folds_summary.csv`,
  `official_folds_overlap.csv`.

Local JSON reports (git-ignored): `outputs/reports/e1final_v2_test.json`,
`outputs/reports/e1off_v2_official_folds.json`.

Lock: `configs/locks/e1cv_v2_final.lock.json`. Decisions: D-24.16 to D-24.19 in
`DECISIONS.md`.

## 12. Lead review (2026-12-24, D-24.20)

The lead **approved** checkpoint 3.

| Instruction | Response |
|---|---|
| Preserve the locked configurations and results; do not select ADC over HBV | Done. Nothing changed. HBV stays primary. |
| Accept D-24.19 and keep the audit trail | Accepted. The verification evidence stays in the registry, `DECISIONS.md`, and the `git_dirty` field of `e1off_v2_official_folds.json`. |
| Document threshold instability; prepare a development-only correction | [THRESHOLD_CORRECTION_PROTOCOL.md](../THRESHOLD_CORRECTION_PROTOCOL.md) (proposal: nested CV, methods A/B/C, pre-declared rule; about 9 GPU-h; not run) |
| External evaluation protocol for review | [EXTERNAL_EVALUATION_PROTOCOL.md](../EXTERNAL_EVALUATION_PROTOCOL.md) (draft v0.1; 4 decisions listed in its §11) |
| AUROC primary; qualify threshold metrics | `EVALUATION_PROTOCOL.md` §3 updated |
| ProViCNet blocked; keep the draft email | Unchanged. The draft stays in `PROVICNET_PROVENANCE_EVIDENCE.md` and is not sent. |
| Prepare the remaining encoder/VLM tasks | [ENCODER_VLM_BENCHMARK_PREPARATION.md](../ENCODER_VLM_BENCHMARK_PREPARATION.md) |
| No Phase 4; no change to the annotation-text strategy | Unchanged; waiting for the radiologist discussion |
| Update the limitations, registry and recovery documents | [RESEARCH_LIMITATIONS.md](../RESEARCH_LIMITATIONS.md); registry; STATUS / HANDOFF / NEXT_STEPS |

**Stopped** for approval of the external evaluation protocol. No external image
has been passed through any model.

## 11. Git and tests

- **Branch:** `phase-3-checkpoint`, pushed after privacy, licence and history
  checks.
- **`main`:** unchanged at `7b29e62`; no merge.
- **`origin/codex-dev`:** untouched.
- **Commit and test status:** see the final message of this checkpoint
  (`git log -1`).
