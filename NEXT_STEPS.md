# Next steps (prioritized)

**Last updated:** 2026-12-25 (CST). ⛔ = needs the lead's approval first.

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
| 11a | Checkpoint 3 report | 10, 11 | — | done; approved (D-24.20) |
| 11c | External evaluation protocol, threshold-correction protocol, encoder/VLM preparation, limitations | 11a | — | done; approved with decisions (D-24.22) |
| 11b | Run the threshold-correction protocol (development-only nested CV; `docs/THRESHOLD_CORRECTION_PROTOCOL.md`) | approval (D-24.21) | 18 GPU job-hours | **done**: HBV → C, full bpMRI → A (D-24.24) |
| 11d | External preparation: protocol v0.2, mask comparability, engine, cache ×2, checkpoint checks, dry run, draft manifest | D-24.22 | CPU / GPU < 1 h | **done** |
| 11e | Checkpoint 4 report (consolidated) | 11b, 11d | — | done; approved (D-24.25) |
| 11f | Retrain the 15 HBV CV fold models with saved weights (integrity-checked) so method C can be applied externally | D-24.25 | 1.2 GPU job-hours | **done**: 15/15 bitwise identical |
| 12 ⛔ | MedSigLIP development-CV benchmark; MedGemma 1.5 vs Gemma 3 pilot (`docs/ENCODER_VLM_BENCHMARK_PREPARATION.md`) | the lead restores HF access | GPU, about 2–3 h | blocked; prepared |
| 13 ⛔ | Track B Option B → Phase 4; annotation-text strategy unchanged | the lead's discussion with the radiologist, then review | — | on hold (D-24.20) |
| 14 ⛔ | External evaluation, run once, per `docs/EXTERNAL_EVALUATION_PROTOCOL.md` (script → development check → cache → lock → run) | D-24.25 | minutes | **done once** (D-24.26): HBV 0.579; do not re-run |
| 14a | Checkpoint 5 report (external validation, student explainer, physician summary) | 14 | — | **delivered; waiting for review** |
| 14b ⛔ | Domain-shift study (development data only; e.g. normalization or b-value harmonization), with a new pre-registered external look | lead decision | to be estimated | proposal |
| 14c | Dataset registry, UCSF feasibility, comparability, utilization strategy; clinical workflow, figures, research portfolio (documentation only) | lead instructions | — | **delivered; waiting for review** (D-24.27, D-24.28) |
| 14d ⛔ | UCSF ProstateMR: role decision, then a locked protocol **before** any access request or download | lead decision | storage on D: (≥ 3.5 TB transient) | proposal; UCSF unopened |
| 14e ⛔ | Start one review (R01–R05) and one study (S01–S06) from the [research portfolio](docs/RESEARCH_PORTFOLIO.md) | lead choice | — | proposal |
| 14f | Reviews R01–R05 initialized: scoping-stage packages, recommendations (R03 → R02; R04 not standalone) | lead instructions | — | **delivered; waiting for review** (D-24.30) |
| 14g ⛔ | Formal searches (Embase, Scopus, WoS, IEEE, ACL), full texts (Rouvière 2023; Cavallo 2026; Belue & Turkbey and Shafaie now read), dual screening, OSF registration | lead's choice of reviews; institutional access | — | proposal |
| 14h | S01 protocol draft v0.1 (research questions, literature comparison, protocol, matrix, dataset requirements, statistics, compute, outline) | lead instruction | — | **delivered; waiting for protocol review** (D-24.31) |
| 14i ⛔ | S01 gates G1–G7: licence checks, HF access, development-CV runs and locks, research-test looks, UCLA look for new arms, UCSF steps, ProViCNet | G0 approval | ~1–3 GPU-h; UCSF ~2–3.5 TB on D: | proposal |
| 14j | S02 benchmark protocol draft v0.1 (benchmark, reference requirements, samples, matrix, statistics, governance, annotation plan, literature) | lead instruction | — | **delivered; waiting for approval** (D-24.32) |
| 14k ⛔ | S02 gates G1–G6: HF access and provenance, generator on synthetic data, radiologists and permissions, G4 pilot (replaces 3E), freeze, benchmark run | G0 approval | ~12–25 GPU-h (primary pair); ~25 h per reader | proposal |
| 14l | S03–S06 proposals (verification framework; semantic supervision; failure modes; reader study) | lead instructions | — | **delivered; waiting for review** (D-24.33) |
| 14m ⛔ | S03–S06 next steps: clinical questions answered; partner approaches (S04, S06) by the lead only; Phase 4 (S04) | review | — | **preliminary proposals (D-24.35)**: S04 training not authorized; S05 → PI-CAI development first, no UCLA review; S06 consultation planning only |
| 14n | Full-text novelty checks for R01–R05 and S01–S06; central [novelty verification matrix](docs/research/NOVELTY_VERIFICATION_MATRIX.md) | D-24.35 | — | **done** (exploratory) |
| 14o ⛔ | Decide which proposals to combine (matrix recommendations) | lead decision | — | proposal |
| 14p | S03: literature verification and conceptual protocol work (tolerances and severity stay provisional) | CXR framework documentation from the team; radiologist consultation | — | allowed (documentation only) |
| 14q | S04: clinical collaboration requirements for genuine paired MRI + reports | — | — | allowed (documentation only); training not authorized |
| 14r | Blocked full texts (Fujiwara, Cavallo, Rouvière, Gete, Pakpoor, Gaube, Pooch perspective; *Sci Rep* SSL and continual-learning papers); re-verify Dishner 2024; explain CIFM 2026's UCLA result in S01 | library access | — | open |
| 15 | Coordinate `origin/codex-dev` with its student, using [docs/STUDENT_HANDOFF_PROTOCOL_V2.md](docs/STUDENT_HANDOFF_PROTOCOL_V2.md) | — | — | for the lead |
| 16 | Push `phase-3-checkpoint` (authorized after privacy, licence and history checks); merging to `main` is **not** authorized (D-24.35) | — | — | pushed with D-24.35 |

Deferred: ProFound (no weights licence, PI-CAI pretraining overlap).
Hypotheses that need new training (sequence-specific encoders and late fusion:
[docs/FUTURE_SEQUENCE_FUSION.md](docs/FUTURE_SEQUENCE_FUSION.md); DWI-to-T2W
registration; normalization variants) are proposals only.
