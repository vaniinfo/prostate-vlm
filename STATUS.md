# Project status

**Last updated:** 2026-12-24 (CST), by the coding agent.
**Branch:** `phase-3-checkpoint`. Latest commit: see `git log -1`. GitHub is at
`a58fbd9`; later commits are local until the next approved push. `main` is at
`7b29e62` (not merged, by decision).
**Current phase:** Phase 3, checkpoint 2. All 12 protocol-v2 CV runs, the
development analysis, the gland-volume analysis and the locked configurations
are done. **Stopped for the lead's review.**

Aggregate numbers only. Patient-level files stay local and git-ignored.

## Phases

| Phase | Status |
|---|---|
| 0 Foundation | Done |
| 1 Literature review | Done (corrections applied in Phase 3) |
| 2 Data pipeline | Done. PI-CAI: 1,500 exams, 1 failed exam excluded. External (Prostate-MRI-US-Biopsy) primary cohort: 750 patients, locked. |
| 3A Evaluation framework | Done |
| 3B-1 First CNN baseline (E1, protocol v1) | Done; reproducibility verified bitwise |
| 3B-2 Multi-seed CNN, protocol v2 | **Done (development CV)**: 12 of 12 runs; HBV selected; configurations locked. Refits and test evaluation await approval. |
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
| E1-CV v2: 4 inputs × 3 seeds (12 runs) | Done 2026-12-24 (queue `e1cv_v2`) | registry, "E1-CV protocol v2" |
| Development aggregation and selection | Done; HBV selected by the tolerance rule | `outputs/reports/e1cv_v2_aggregate.json` (local) |
| Final refits and one test evaluation per configuration | Waiting for the locked configurations **and the lead's approval** | — |
| Official PI-CAI folds | Waiting for approval of the CV selection | — |
| Gland-volume development analysis | Done | `outputs/reports/gland_volume_dev_v2.json` (local); summary in the registry |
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

**Development CV, protocol v2, 3 seeds** (n = 1,031 patients, 292 positive;
mean ± SD over seeds):

| Input | CV mean fold AUROC | Pooled OOF AUROC | Biopsy-verified OOF AUROC | Gain over gland volume |
|---|---|---|---|---|
| T2W+HBV+ADC | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.646 | +0.059 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.631 | +0.032 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.612 | +0.020 |
| **HBV (selected)** | **0.727 ± 0.009** | 0.715 ± 0.014 | 0.666 | +0.076 |
| Gland volume only | — | 0.647 | 0.596 | — |

Selection is from development data only; no v2 test results exist yet.

## Blockers

- Hugging Face token invalid. MedSigLIP, Gemma 3 4B and MedGemma 1.5 4B need
  the lead to log in and accept the terms personally.
- ProViCNet: released code and checkpoint names conflict with the paper about PI-CAI/UCLA training use. An answer from the authors, or the lead's decision, is needed.
- ProFound: no weights licence, and PI-CAI is in its pretraining (deferred).
- Refits and test evaluation of the locked configurations need the lead's
  approval (D-24.6, D-24.14).
- The C: drive is 94% full. Large artifacts go on D: (the repository and
  `outputs/` are on D:).
