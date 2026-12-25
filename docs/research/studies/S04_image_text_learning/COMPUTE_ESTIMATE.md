# S04 compute estimate (planning only)

**Status: estimate (2026-12-25). Nothing is run.**

## Anchors from this project

- E1 supervised 3D CNN runs took **4.5–9 minutes** and used ≤ 1.2 GB GPU
  each on the RTX 3090 (observed; `outputs/reports/e1_summary.json`).
- `clip-bench-v1` embeddings and probes took under 1 GPU-hour.
- Self-supervised pretraining needs many more steps than supervised
  training.
  - Estimate: **0.5–2 GPU-hours per run** at E1 resolution.
  - This is to be measured in a 1-fold pilot if Phase 4 is authorized.

## Public-data control study (E2, E3, E4-MP and controls)

| Item | Runs | GPU-hours (estimate) |
|---|---|---|
| E2, E3, E4-MP: 3 seeds × 5 folds | 45 | 23–90 |
| E4-shuffle, E4-InfoNCE, E4-wordorder: 1 seed × 5 folds | 15 | 8–30 |
| Small hyperparameter grid (inner validation, 1 fold, 3 values per arm) | ≈ 18 | 9–36 |
| Linear probes (5 label fractions), L1/L3/L5 evaluations | — | CPU, plus < 2 GPU-h |
| **Total** | ≈ 80 runs | **≈ 40–160 GPU-hours** (about 2–7 days of the RTX 3090) |

**Other resources:**
- **Disk:** checkpoints ≈ 80 × 50–200 MB ≈ 4–16 GB on D:. Never committed.
- **A reduced option** (1 seed, 5 folds, E2/E3/E4-MP/E4-shuffle only):
  about 10–40 GPU-hours.

## Genuine-report study (future, partner data)

- It depends on the partner's size and the collaboration model.
- At about 3,000 exams with a 3D encoder: about 2–5 GPU-hours per
  pretraining run × 4 arms × 3 seeds ≈ 25–60 GPU-hours.
- Under model A (compute at the partner), the partner's hardware applies.

## Constraints

- No paid cloud and no Colab.
- The GPU is checked before each job. Ollama and processes the project did
  not start are not stopped.
- Large files go on D:.
- Queued jobs: no repository edits while a queue is launching jobs
  (D-24.19).
