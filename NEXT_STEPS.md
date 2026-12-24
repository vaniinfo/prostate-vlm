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
| 7 | **Checkpoint report for review** (exec summary, detailed report, evidence package) | 2–6, 8 | — | **delivered; waiting for review** |
| 8 | ProViCNet preparation checks (licence, code review, pinned revision, checksums, overlap, preprocessing) | — | CPU / network | done: check 5 (overlap) blocked |
| 9 ⛔ | ProViCNet development-only frozen-encoder probe (same 5 folds; no test, no external; every result labelled "training overlap unresolved") | the lead decides: ask the authors first, or run labelled | GPU, ≤ 3 GB, ~15–30 min embedding (estimate) | waiting for decision |
| 10 ⛔ | Final refits and one research-test evaluation per locked configuration, then reference analyses | 7 approved | GPU, ~12 × 8–15 min | next after approval |
| 11 ⛔ | Official PI-CAI folds (combined input, fixed epoch 25 = median full-bpMRI CV epoch) | 7 approved | GPU, ~1 h per seed | — |
| 12 ⛔ | MedSigLIP benchmark; Gemma 3 vs MedGemma 1.5 pilot (50 patients, with text-only and shuffled-image controls) | the lead restores HF access | GPU | blocked |
| 13 ⛔ | Track B Option B detailed proposal → Phase 4 | the lead's review | — | proposal only |
| 14 ⛔ | External evaluation of the locked configuration | separate approval | GPU | prohibited for now |
| 15 | Coordinate `origin/codex-dev` with its student, using [docs/STUDENT_HANDOFF_PROTOCOL_V2.md](docs/STUDENT_HANDOFF_PROTOCOL_V2.md) | — | — | for the lead |
| 16 ⛔ | Push `phase-3-checkpoint` (after a privacy and licence check); merge to `main` later | approval | — | — |

Deferred: ProFound (no weights licence, PI-CAI pretraining overlap).
Hypotheses that need new training (sequence-specific stems, DWI-to-T2W
registration, normalization variants) are proposals only.
