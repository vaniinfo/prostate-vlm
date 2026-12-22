# Experiment registry

Status: one entry per finished experiment. Aggregate results only.

**Local-only files.** Run directories (`outputs/runs/<run_id>/`) and per-exam
predictions stay local. Each run directory contains:
- `config.yaml`;
- `metadata.json` (git commit, seed, package versions);
- `environment.json` (hardware);
- `metrics.jsonl`;
- `results/results.json`;
- `checkpoints/best.pt`.

**Cohorts.** Cohort definitions and hashes are in
[EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §2. **Comparisons** use the
identical cohort, checked by hash and exam keys
(`scripts/summarize_runs.py`).

## Common settings for E1 (2026-12-21)

| Field | Value |
|---|---|
| Code | launched from commit `59ee1fc` with the uncommitted Phase 3 code (`git.dirty = true` in `metadata.json`). That code is committed as `f083bfa` on branch `phase-3-checkpoint` (no further code changes after the runs except the VQA scorer, which E1 does not use). |
| Dataset version | PI-CAI public v2.0 (Zenodo 6624726) + `picai_labels` `ce4a472` |
| Preprocessing version | `picai/v1 + ds2` (cache [3, 24, 128, 128] at 1 × 1 × 3 mm, float16) |
| Split | research split `picai_dev_v1` → cohorts `eval_cohorts_v1` |
| Train cohort | `picai_research_train`, sha `259cec3782a696f4`, 895 exams, 253 positive |
| Selection cohort | `picai_research_val`, sha `cdbbc709b46ccf9d`, 148 patients, 42 positive |
| Test cohort | `picai_research_test`, sha `4be8ea72c3ce654d`, 444 patients, 126 positive (prevalence 0.284) |
| Model | MONAI ResNet-18 3D, random init, 33.2 M parameters (3-channel), deterministic mean pools |
| Config | `configs/baseline_cnn3d.yaml` (40 epochs, bs 8, AdamW 3e-4, wd 0.05, bf16, pos_weight auto) |
| Seed | 42, deterministic algorithms on |
| Hardware | RTX 3090 24 GB, driver 610.88, CUDA 13.2, torch 2.15.0; AMD 16-core / 32 threads; 126 GB RAM; Windows 11 |
| Threshold | validation sensitivity ≥ 0.90, then fixed |
| CIs | patient bootstrap, 2,000 resamples |

## E1 results on `picai_research_test` (protocol v1: selection on the 148-patient validation split)

| ID | Run | Inputs | Config hash | Best epoch | Val AUROC* | Test AUROC (95% CI) | Test AUPRC (95% CI) | Sens | Spec | Bal. acc | PPV / NPV | PPV / NPV at prevalence 0.51 | Brier | ECE | Train time | GPU peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| E1-a | `20261221-224934_e1-cnn3d-t2w-hbv-adc` | T2W+HBV+ADC | `cb70a03ebff1` | 24 | 0.789 | **0.701** (0.646–0.756) | 0.488 (0.401–0.583) | 0.857 | 0.318 | 0.587 | 0.332 / 0.849 | 0.567 / 0.681 | 0.187 | 0.070 | 475 s | 1.16 GB |
| E1-b | `20261221-225747_e1-cnn3d-t2w` | T2W | `b04b13f5a7e2` | 24 | 0.704 | **0.721** (0.668–0.772) | 0.496 (0.412–0.590) | 0.841 | 0.406 | 0.623 | 0.359 / 0.866 | 0.596 / 0.711 | 0.178 | 0.047 | 270 s | 1.01 GB |
| E1-c | `20261221-230233_e1-cnn3d-adc` | ADC | `5c77fee02152` | 28 | 0.765 | **0.725** (0.674–0.775) | 0.509 (0.428–0.596) | 0.873 | 0.381 | 0.627 | 0.358 / 0.883 | 0.595 / 0.742 | 0.182 | 0.066 | 521 s | 1.01 GB |
| E1-d | `20261221-231128_e1-cnn3d-hbv` | HBV | `58538ab5c6c8` | 20 | 0.713 | **0.685** (0.630–0.739) | 0.488 (0.406–0.574) | 0.921 | 0.226 | 0.574 | 0.320 / 0.878 | 0.553 / 0.733 | 0.185 | 0.045 | 538 s | 1.01 GB |

\* Validation AUROC is the selection criterion (best epoch), so it is
optimistically biased. Report test AUROC.

**Notes on the table.**
- AUPRC chance level = prevalence = 0.284.
- Inference takes about 6 ms per exam.
- **Training times are not comparable between runs.** Another GPU process,
  not started by this project and not stopped, began during the
  single-sequence runs. Epoch time for one-channel models rose from about 6 s
  to about 13 s.

**Pre-declared paired comparisons** (E1-a minus the other model, same 444
patients):

| Comparison | ΔAUROC | DeLong p | ΔAUPRC (95% CI) | Bootstrap p |
|---|---|---|---|---|
| E1-a vs E1-b (T2W) | −0.020 | 0.49 | −0.008 (−0.099 to 0.076) | 0.81 |
| E1-a vs E1-c (ADC) | −0.024 | 0.38 | −0.021 (−0.101 to 0.060) | 0.60 |
| E1-a vs E1-d (HBV) | +0.016 | 0.53 | −0.000 (−0.069 to 0.071) | 1.00 |

There are 3 comparisons and no multiplicity correction; they are
descriptive. **None of the differences is statistically significant.**

**Limitations.**
- One seed per variant.
- A small validation set (42 positives) drives epoch selection and the
  threshold.
- The threshold chosen on validation gave lower sensitivity on test (0.84–0.92
  instead of the 0.90 target) and low specificity.
- Results are not comparable to the PI-CAI leaderboard
  ([EVALUATION_PROTOCOL.md](EVALUATION_PROTOCOL.md) §2).

## Reproducibility check: E1-a from clean committed code (2026-12-22)

**What was done.** E1-a (T2W + HBV + ADC) was re-run from clean commit
`7b29e62` (`git.dirty = false`), with the same config apart from the
experiment name and the same seed (42). The original run was not modified.

- Original run: `20261221-224934_e1-cnn3d-t2w-hbv-adc_cb70a03ebff1` (commit `59ee1fc` + uncommitted code).
- Reproduction: `20261222-050249_e1-cnn3d-t2w-hbv-adc-repro_d8a1cc5e0614`.

| Item checked | Result |
|---|---|
| Configuration | identical except `experiment.name` (so the config hash differs: `cb70a03ebff1` vs `d8a1cc5e0614`) |
| Random seed | 42 in both |
| Dataset and cohort hashes | train `259cec37…`, val `cdbbc709…`, test `4be8ea72…`: identical |
| Package versions, driver, GPU | identical (torch 2.15.0+cu132, MONAI 1.6.2, driver 610.88, RTX 3090) |
| Model initialization and weights | best-epoch weights **bitwise identical** (all tensors equal) |
| Training metrics | all 40 epochs' train loss and validation AUROC identical |
| Best epoch / threshold | 24 / −1.765625 in both |
| Predictions (val, test) | prediction CSV files **byte-identical** |
| Evaluation metrics (val, test, incl. bootstrap CIs) | identical: test AUROC 0.7010 (0.646–0.756) |
| Training time | 475 s → 453 s (GPU less loaded) |
| Peak GPU memory | 1.16 GB in both |
| Parameters | 33,167,681 in both |

**Conclusion.** The run reproduces exactly. The only difference is
wall-clock time.

## External evaluations

None. No external lock has been written yet.
