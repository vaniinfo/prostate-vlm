# Project status

**Last updated:** 2026-12-24 (CST), by the coding agent.
**Branch:** `phase-3-checkpoint`. Latest commit: see `git log -1`. GitHub is at
`a58fbd9`; later commits are local until the next approved push. `main` is at
`7b29e62` (not merged, by decision).
**Current phase:** Phase 3 (baseline benchmarking, Track A), step 3B-2: the
protocol-v2 multi-seed CNN cross-validation.

Aggregate numbers only. Patient-level files stay local and git-ignored.

## Phases

| Phase | Status |
|---|---|
| 0 Foundation | Done |
| 1 Literature review | Done (corrections applied in Phase 3) |
| 2 Data pipeline | Done. PI-CAI: 1,500 exams, 1 failed exam excluded. External (Prostate-MRI-US-Biopsy) primary cohort: 750 patients, locked. |
| 3A Evaluation framework | Done |
| 3B-1 First CNN baseline (E1, protocol v1) | Done; reproducibility verified bitwise |
| **3B-2 Multi-seed CNN, protocol v2** | **Running**: 2 of 12 runs done, 3 running, 7 queued |
| 3C Frozen pretrained encoders | OpenCLIP and BiomedCLIP done. ProViCNet prepared but **not run** (training overlap with PI-CAI/UCLA unresolved). ProFound deferred. MedSigLIP blocked (access). |
| 3D Gemma / MedGemma pilot | Blocked (Hugging Face access) |
| Track B review | Done; Option B (revise) provisionally approved; Phase 4 not authorized |
| External evaluation | Not started; prohibited until approved |
| Phase 4 | Not started; not authorized |

## Experiments

| Experiment | State | Where |
|---|---|---|
| E1 v1: 4 inputs, research test | Done | [docs/EXPERIMENT_REGISTRY.md](docs/EXPERIMENT_REGISTRY.md) |
| E1 reproducibility from a clean commit | Done; identical | registry, "Reproducibility check" |
| CLIP benchmark `clip-bench-v1` | Done | [docs/VLM_BENCHMARK_RESULTS.md](docs/VLM_BENCHMARK_RESULTS.md) |
| E1-CV v2: ADC s42, T2W s42 | Done (2026-12-21) | `outputs/runs/20261222-051048_e1cv-*` |
| E1-CV v2: T2W+HBV+ADC s42 and s43, HBV s42 | Running. Restarted 2026-12-24; epoch metrics identical to the interrupted attempts. | queue `e1cv_v2` |
| E1-CV v2: 7 others (ADC/T2W/HBV s43, all four inputs s44 …) | Queued | queue `e1cv_v2` |
| Final refits and one test evaluation per configuration | Waiting for the locked configurations **and the lead's approval** | — |
| Official PI-CAI folds | Waiting for approval of the CV selection | — |
| Gland-volume development analysis | Script ready, dry-run checked; runs after the queue finishes | `scripts/gland_volume_dev_analysis.py` |
| ProViCNet frozen encoder | Prepared (licence, code review, pinned revisions, checksums all verified). **Not run:** the overlap check is blocked. | [docs/PROVICNET_PREPARATION.md](docs/PROVICNET_PREPARATION.md) |

**Live queue state:** `python scripts/run_queue.py status --spec configs/queues/e1cv_v2.json`
(machine-readable: `outputs/queue/e1cv_v2.status.json`).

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

**Development CV, protocol v2, seed 42 only** (n = 1,031 patients, 292 positive):

| Input | Selected epoch | Mean fold AUROC (fold SD) | Pooled OOF AUROC (95% CI) |
|---|---|---|---|
| ADC | 25 | 0.667 (0.039) | 0.663 (0.625–0.699) |
| T2W | 19 | 0.660 (0.050) | 0.651 (0.614–0.686) |

These are single-seed numbers; no selection is made from them.

## Blockers

- Hugging Face token invalid. MedSigLIP, Gemma 3 4B and MedGemma 1.5 4B need
  the lead to log in and accept the terms personally.
- ProViCNet: released code and checkpoint names conflict with the paper about PI-CAI/UCLA training use. An answer from the authors, or the lead's decision, is needed.
- ProFound: no weights licence, and PI-CAI is in its pretraining (deferred).
- The CV code cannot resume a run; the queue restarts interrupted runs from
  the beginning, which is deterministic.
- The C: drive is 94% full. Large artifacts go on D: (the repository and
  `outputs/` are on D:).
