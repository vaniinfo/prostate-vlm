# Next steps (prioritized)

**Last updated:** 2026-12-24 (CST). ⛔ = needs the lead's approval first.

| # | Task | Depends on | Compute | State |
|---|---|---|---|---|
| 1 | Finish the 12 protocol-v2 CV runs (queue `e1cv_v2`) | — | GPU, ~3 h wall time | **done** |
| 2 | Aggregate across seeds and folds: pooled OOF AUROC/AUPRC with CIs, seed SD vs patient-sampling uncertainty, threshold transfer, cross-fit calibration, compute; apply the tolerance rule (`scripts/aggregate_cv.py`) | 1 | CPU, minutes | **done**: HBV selected |
| 3 | Gland-volume development analysis: volume vs CNN vs volume + CNN, strata, correlation, biopsy-verified subset, reference-standard split (`scripts/gland_volume_dev_analysis.py`) | 1 | CPU, minutes | **done** |
| 4 | Exploratory late fusion and learning curve (part of 2) | 1 | CPU | **done** (exploratory) |
| 5 | Record the selection and the locked configurations in the registry; commit **before** any test evaluation | 2 | — | **done** (D-24.14) |
| 6 | Update PHASE_3_SUMMARY, BASELINE_MODELS, registry and the onboarding Module 15 `TODO(results)` table | 2, 3, 5 | — | **done** |
| 7 | Checkpoint 2 report | 2–6, 8 | — | done; approved 2026-12-24 (D-24.16) |
| 8 | ProViCNet preparation checks (licence, code review, pinned revision, checksums, overlap, preprocessing) | — | CPU / network | done: check 5 (overlap) blocked |
| 9 ⛔ | ProViCNet as an independent comparator | provenance clarified (author email drafted, **not sent**) | GPU, ≤ 3 GB | not run (approval §6); literature comparator only |
| 10 | Final refits and one research-test evaluation per locked configuration, then reference analyses | 7 approved | 1.31 GPU-h | **done** (D-24.18) |
| 11 | Official PI-CAI folds (full bpMRI at epoch 25; HBV at epoch 22) | 10 | 3.46 GPU-h | **done** (D-24.17, D-24.19) |
| 11a | **Checkpoint 3 report** | 10, 11 | — | **delivered; waiting for review** |
| 11b ⛔ | Threshold-transfer fix (fold-ensemble or rank-based threshold): protocol proposal | the lead's review | — | proposal |
| 12 ⛔ | MedSigLIP benchmark; Gemma 3 vs MedGemma 1.5 pilot (50 patients, with text-only and shuffled-image controls) | the lead restores HF access | GPU | blocked |
| 13 ⛔ | Track B Option B → Phase 4 | the lead's review of `TRACK_B_OPTION_B_SUMMARY.md` | — | proposal only |
| 14 ⛔ | External evaluation of the locked configuration | separate approval | GPU | prohibited for now |
| 15 | Coordinate `origin/codex-dev` with its student, using [docs/STUDENT_HANDOFF_PROTOCOL_V2.md](docs/STUDENT_HANDOFF_PROTOCOL_V2.md) | — | — | for the lead |
| 16 | Push `phase-3-checkpoint` (authorized after privacy, licence and history checks); merging to `main` is **not** authorized | — | — | pushed at checkpoint 3 |

Deferred: ProFound (no weights licence, PI-CAI pretraining overlap).
Hypotheses that need new training (sequence-specific encoders and late fusion:
[docs/FUTURE_SEQUENCE_FUSION.md](docs/FUTURE_SEQUENCE_FUSION.md); DWI-to-T2W
registration; normalization variants) are proposals only.
