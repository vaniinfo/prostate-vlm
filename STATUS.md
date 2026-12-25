# Project status

**Last updated:** 2026-12-25 (CST), by the coding agent.
**Branch:** `phase-3-checkpoint`. Latest commit: see `git log -1`. Pushed with
checkpoint 5 (see `git log origin/phase-3-checkpoint -1`). `main` was
fast-forwarded on 2026-12-25 at the lead's request (D-24.29, D-24.34); it
now lags this branch (D-24.35: do not merge).
**Current phase:** Phase 3, checkpoint 5 (external validation), **stopped for
review**. Checkpoint 4 was approved (D-24.25).

**Also waiting for review (2026-12-25, documentation only):** the dataset
registry and UCSF feasibility investigation (D-24.27), and the clinical
workflow / research portfolio documentation (D-24.28). Report:
[docs/checkpoints/DATASET_FEASIBILITY_REPORT.md](docs/checkpoints/DATASET_FEASIBILITY_REPORT.md).
No dataset was downloaded and no experiment was run.

**Also waiting for review (2026-12-25, documentation only):** reviews R01–R05
initialized (D-24.30). Each folder under
[docs/research/reviews/](docs/research/reviews/) has a scoping-stage package
(exploratory; no manuscripts; no novelty claimed). Recommendations: R03 merge
into R02 (no meta-analysis); R04 not standalone. Registry now 33 records, 23
independent.

**Also waiting for review (2026-12-25, documentation only):** S01 protocol
draft v0.1 (D-24.31) in
[docs/research/studies/S01_cross_institutional_generalization/](docs/research/studies/S01_cross_institutional_generalization/).
Nothing run; UCLA not re-scored; UCSF unopened.

**Also waiting for approval (2026-12-25, documentation only):** S02 benchmark
protocol draft v0.1 (D-24.32) in
[docs/research/studies/S02_visual_understanding/](docs/research/studies/S02_visual_understanding/).
No inference on clinical images.

**Also waiting for review (2026-12-25, documentation only):** S03, S04, S05
and S06 proposals (D-24.33). Nothing implemented, trained, selected or
recruited.

**Lead decisions recorded (2026-12-25, D-24.35):**
- S03–S06 are **preliminary research proposals, not approved protocols**.
- S04 training is not authorized; Phase 4 stays on hold.
- S05 uses PI-CAI development data first; there is no UCLA case review.
- S06 is limited to planning an exploratory clinical consultation.
- Full-text novelty checks for R01–R05 and S01–S06 are in
  [docs/research/NOVELTY_VERIFICATION_MATRIX.md](docs/research/NOVELTY_VERIFICATION_MATRIX.md),
  with recommendations (proposed) to combine overlapping proposals.
- `phase-3-checkpoint` is pushed; **`main` is not updated** and now lags the
  branch.
- Nothing was run.

**External evaluation v1 done, once** (protocol v0.3, 22 write-once locks).
- HBV AUROC **0.579 ± 0.033** [0.542, 0.613], against 0.713 on the PI-CAI
  research test.
- No difference from full bpMRI (Holm p 0.78) or from gland volume (0.613;
  Holm p 0.26).
- Method A: sensitivity 0.92, specificity 0.12. Method C: 0.96 / 0.06. Neither
  operating point is useful externally.
- Nothing was changed after the results (D-24.26). Phase 4 is not authorized.

Report:
[docs/checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md](docs/checkpoints/PHASE_3_CHECKPOINT_5_REPORT.md);
student explainer:
[docs/checkpoints/STUDENT_EXPLAINER_EXTERNAL_RESULTS.md](docs/checkpoints/STUDENT_EXPLAINER_EXTERNAL_RESULTS.md).

Aggregate numbers only. Patient-level files stay local and git-ignored.

## Phases

| Phase | Status |
|---|---|
| 0 Foundation | Done |
| 1 Literature review | Done (corrections applied in Phase 3) |
| 2 Data pipeline | Done. PI-CAI: 1,500 exams, 1 failed exam excluded. External (Prostate-MRI-US-Biopsy) primary cohort: 750 patients, locked. |
| 3A Evaluation framework | Done |
| 3B-1 First CNN baseline (E1, protocol v1) | Done; reproducibility verified bitwise |
| 3B-2 Multi-seed CNN, protocol v2 | **Done**: CV with 12 runs; HBV selected; configurations locked; 12 final refits each evaluated once on test; 6 official-fold runs |
| 3C Frozen pretrained encoders | OpenCLIP and BiomedCLIP done. ProViCNet prepared but **not run** (training overlap with PI-CAI/UCLA unresolved). ProFound deferred. MedSigLIP blocked (access). |
| 3D Gemma / MedGemma pilot | Blocked (Hugging Face access). Spec and 50-patient development sample prepared; full-text overlap review done ("insufficient disclosure") |
| Track B review | Done; Option B (revise) provisionally approved; Phase 4 not authorized |
| External evaluation | **Done once** (v0.3; D-24.25, D-24.26): HBV 0.579 [0.542, 0.613]; volume 0.613; no pre-declared difference. The UCLA cohort is reserved for separately pre-specified VLM evaluations. |
| Phase 4 | Not started; not authorized |

## Experiments

| Experiment | State | Where |
|---|---|---|
| E1 v1: 4 inputs, research test | Done | [docs/EXPERIMENT_REGISTRY.md](docs/EXPERIMENT_REGISTRY.md) |
| E1 reproducibility from a clean commit | Done; identical | registry, "Reproducibility check" |
| CLIP benchmark `clip-bench-v1` | Done | [docs/VLM_BENCHMARK_RESULTS.md](docs/VLM_BENCHMARK_RESULTS.md) |
| E1-CV v2: 4 inputs × 3 seeds (12 runs) | Done 2026-12-24 (queue `e1cv_v2`) | registry, "E1-CV protocol v2" |
| Development aggregation and selection | Done; HBV selected by the tolerance rule | `outputs/reports/e1cv_v2_aggregate.json` (local) |
| Final refits and one test evaluation per configuration | Done 2026-12-24 (queue `e1final_v2`); every lock check passed | registry, "E1-final protocol v2" |
| Official PI-CAI folds (full bpMRI epoch 25, HBV epoch 22) | Done 2026-12-24 (queue `e1off_v2`); separate from the research split | registry, "E1-official protocol v2" |
| Gland-volume development analysis | Done | `outputs/reports/gland_volume_dev_v2.json` (local); summary in the registry |
| Threshold-correction nested CV (queue `e1nest_v1`, 36 jobs) | Done 2026-12-25; integrity 6/6 bitwise identical; HBV → C, full bpMRI → A | [docs/THRESHOLD_CORRECTION_PROTOCOL.md](docs/THRESHOLD_CORRECTION_PROTOCOL.md) §9 |
| Method C fold models (queue `e1fold_v1`, 15 jobs) | Done 2026-12-25; 15/15 bitwise identical to the stored OOF | registry |
| External evaluation v1 | Done 2026-12-25, 1 look | registry "External evaluation v1"; checkpoint 5 report |
| External evaluation preparation (no inference) | Done: mask comparability, development ensemble check, cache built twice, checkpoint reproducibility, dry run, rehearsal with random scores | registry, "External evaluation v1: preparation" |
| ProViCNet frozen encoder | Prepared (licence, code review, pinned revisions, checksums all verified). **Not run:** the overlap check is blocked. | [docs/PROVICNET_PREPARATION.md](docs/PROVICNET_PREPARATION.md) |

**Queues:** `e1cv_v2`, `e1final_v2`, `e1off_v2`, `e1nest_v1` and `e1fold_v1` are all complete. Check one with
`python scripts/run_queue.py status --spec configs/queues/<name>.json`.

## Latest verified aggregate results

**Research test** (`picai_research_test`, n = 444, 126 positive; protocol v1;
**already observed**; patient-bootstrap 95% CI):

| Model | AUROC | Biopsy-verified AUROC (n = 304) |
|---|---|---|
| CNN T2W+HBV+ADC | 0.701 (0.646–0.756) | 0.637 |
| CNN T2W | 0.721 (0.668–0.772) | 0.703 |
| CNN ADC | 0.725 (0.674–0.775) | 0.682 |
| CNN HBV | 0.685 (0.630–0.739) | 0.618 |
| Gland volume only (smaller = higher risk) | 0.688 (0.638–0.743) | 0.639 |
| Radiologist max PI-RADS (context only) | 0.870 | 0.776 |
| CLIP zero-shot (8 variants) | 0.42–0.54 | — |
| CLIP linear probe (8 variants) | 0.64–0.71 | 0.58–0.67 |

No CNN or CLIP probe differs significantly from gland volume (all p ≥ 0.08).

**Development CV, protocol v2, 3 seeds** (n = 1,031 patients, 292 positive;
mean ± SD over seeds):

| Input | CV mean fold AUROC | Pooled OOF AUROC | Biopsy-verified OOF AUROC | Gain over gland volume |
|---|---|---|---|---|
| T2W+HBV+ADC | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.646 | +0.059 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.631 | +0.032 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.612 | +0.020 |
| **HBV (selected)** | **0.727 ± 0.009** | 0.715 ± 0.014 | 0.666 | +0.076 |
| Gland volume only | — | 0.647 | 0.596 | — |

Selection was made from development data only, before any v2 test result.

**Research test, protocol v2, locked final refits** (n = 444; mean ± SD over
3 seeds; the test set was already observed in v1, so it is not untouched):

| Input | AUROC | Sensitivity / specificity at the transferred threshold | Biopsy-verified AUROC | Brier |
|---|---|---|---|---|
| T2W+HBV+ADC | 0.701 ± 0.014 | 0.81 / 0.39 | 0.647 | 0.183 |
| ADC | 0.715 ± 0.037 | 0.94 / 0.20 | 0.682 | 0.186 |
| T2W | 0.681 ± 0.022 | 0.92 / 0.26 | 0.637 | 0.190 |
| **HBV (primary)** | 0.713 ± 0.030 | 0.90 / 0.34 | 0.633 | 0.181 |

- Patient-sampling 95% CI width is about 0.10–0.11 for each run, larger than
  the seed SD.
- Only 1 of the 18 paired input comparisons has p < 0.05.
- HBV vs gland volume: +0.024 ± 0.030, not significant.
- Every CNN is below the radiologist's max PI-RADS on the biopsy-verified
  subset (0.776).
- The transferred threshold is unstable: test sensitivity ranges from 0.68 to
  1.00 across the 12 refits. This is a limitation (D-24.18).

**Official PI-CAI 5 folds** (mean fold AUROC, 3 seeds; not a leaderboard
result; every research-test patient also sits in one validation fold): full
bpMRI 0.725 ± 0.015, HBV 0.731 ± 0.013.

**Primary metric:** AUROC. Threshold-dependent metrics are unreliable
(D-24.18) and always qualified. All limitations:
[docs/RESEARCH_LIMITATIONS.md](docs/RESEARCH_LIMITATIONS.md).

## Blockers

- **Dataset/workflow review:** the lead decides on the registry, UCSF's
  role (kept unopened), and which review + study to start (report §2).

- **Checkpoint 5 review:** the lead decides the next direction (checkpoint 5
  report, "Decisions needed").

- Hugging Face token invalid. MedSigLIP, Gemma 3 4B and MedGemma 1.5 4B need
  the lead to log in and accept the terms personally.
- ProViCNet: released code and checkpoint names conflict with the paper about PI-CAI/UCLA training use. An answer from the authors, or the lead's decision, is needed.
- ProFound: no weights licence, and PI-CAI is in its pretraining (deferred).
- ProViCNet author email drafted
  ([docs/PROVICNET_PROVENANCE_EVIDENCE.md](docs/PROVICNET_PROVENANCE_EVIDENCE.md)),
  **not sent**. The lead decides whether to send it.
- The C: drive is 94% full. Large artifacts go on D: (the repository and
  `outputs/` are on D:).
