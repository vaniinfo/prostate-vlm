# Experiment registry

Status: one entry per finished experiment. Aggregate results only.
E1 (protocol v1) and E1-CV (protocol v2) are both kept; v1 results are not overwritten.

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

## E1-CV protocol v2: development cross-validation and locked configurations (2026-12-24)

**Data.** Only the development pool was used. Training side: `picai_dev_pool_all`
(1,046 exams, sha `958cf7395adf4a0b`). Held-out side: `picai_dev_pool_eval`
(1,031 patients, 292 positive, sha `9f9b726fdaa9cc29`). Folds: `picai_dev_cv5_v1`
(sha `038b0d23825d504b`), the same for every input and seed. **No test or
external data was used for anything in this section.**

**Runs.** 4 inputs × seeds 42/43/44 = 12 CV runs. Every run is deterministic.
- 2 runs finished on 2026-12-21 (commit `7eb6519`).
- 3 runs were interrupted and restarted from the beginning on 2026-12-24
  (commit `66c4bcb`). Their epoch metrics were identical to the interrupted
  attempts, whose folders were kept.
- The 7 remaining runs started later on 2026-12-24 from commit `2874da8`.
  Between `66c4bcb` and `2874da8` the only change under `src/`, `configs/`
  and the training script is one new analysis module
  (`src/prostate_vlm/evaluation/cv_runs.py`), which training does not
  import. Training code, configs and the tensor cache are unchanged. The
  pre-flight check is in `outputs/queue/` (local).

Runtimes are not comparable, because up to 3 runs shared the GPU. Each run
used at most 1.16 GB of GPU memory. In total: 8.7 GPU-hours of wall time,
summed over runs.

**Locked configurations.** These are recorded and committed *before* any test
evaluation (protocol §4.3 item 6). Every final refit uses the run's channels,
seed and recipe. It stops at epoch e* and reuses the threshold and Platt
calibration below unchanged.

| Config | CV run (`outputs/runs/…`) | Commit | Epoch e* | Mean fold AUROC (fold SD) | Pooled OOF AUROC (95% CI) | Pooled OOF AUPRC | Biopsy-verified OOF AUROC | Threshold (logit) | Transferred sens / spec | Platt (a, b) | Cross-fit Brier / ECE |
|---|---|---|---|---|---|---|---|---|---|---|---|
| t2w-hbv-adc-s42 | `20261224-174442_e1cv-cnn3d-t2w-hbv-adc-s42_15779b348bcd` | `66c4bcb` | 27 | 0.706 (0.059) | 0.700 (0.666–0.735) | 0.456 | 0.652 | -2.8281 | 0.897 / 0.284 | 0.3059, -0.7761 | 0.185 / 0.027 |
| t2w-hbv-adc-s43 | `20261224-174523_e1cv-cnn3d-t2w-hbv-adc-s43_2539643bd4f4` | `66c4bcb` | 25 | 0.692 (0.054) | 0.682 (0.644–0.718) | 0.449 | 0.637 | -2.3594 | 0.901 / 0.273 | 0.2963, -0.8861 | 0.189 / 0.030 |
| t2w-hbv-adc-s44 | `20261224-185344_e1cv-cnn3d-t2w-hbv-adc-s44_f07a2cbed94c` | `2874da8` | 25 | 0.710 (0.039) | 0.703 (0.668–0.736) | 0.452 | 0.650 | -2.6250 | 0.901 / 0.281 | 0.2964, -0.7243 | 0.186 / 0.056 |
| adc-s42 | `20261222-051048_e1cv-cnn3d-adc-s42_87c6371e55bd` | `7eb6519` | 25 | 0.667 (0.039) | 0.663 (0.625–0.699) | 0.447 | 0.626 | -3.1094 | 0.904 / 0.249 | 0.2603, -0.7105 | 0.189 / 0.047 |
| adc-s43 | `20261224-181814_e1cv-cnn3d-adc-s43_1106f86e3a5e` | `2874da8` | 24 | 0.673 (0.026) | 0.662 (0.625–0.697) | 0.420 | 0.627 | -3.1875 | 0.887 / 0.250 | 0.2585, -0.7081 | 0.191 / 0.022 |
| adc-s44 | `20261224-192405_e1cv-cnn3d-adc-s44_9fa589137a87` | `2874da8` | 24 | 0.681 (0.049) | 0.668 (0.632–0.706) | 0.450 | 0.639 | -2.7812 | 0.887 / 0.249 | 0.3022, -0.7575 | 0.189 / 0.030 |
| t2w-s42 | `20261222-051048_e1cv-cnn3d-t2w-s42_fdc6fb641d17` | `7eb6519` | 19 | 0.660 (0.050) | 0.651 (0.614–0.686) | 0.396 | 0.621 | -1.8828 | 0.894 / 0.253 | 0.3356, -0.7600 | 0.194 / 0.044 |
| t2w-s43 | `20261224-184304_e1cv-cnn3d-t2w-s43_4c0f58c93e82` | `2874da8` | 18 | 0.644 (0.064) | 0.628 (0.591–0.666) | 0.377 | 0.592 | -1.7422 | 0.901 / 0.206 | 0.3013, -0.8668 | 0.199 / 0.055 |
| t2w-s44 | `20261224-192455_e1cv-cnn3d-t2w-s44_5ed9397ad5d7` | `2874da8` | 23 | 0.669 (0.055) | 0.650 (0.614–0.686) | 0.423 | 0.623 | -3.2500 | 0.890 / 0.194 | 0.2482, -0.7606 | 0.193 / 0.033 |
| hbv-s42 | `20261224-174503_e1cv-cnn3d-hbv-s42_b90c45874d7e` | `66c4bcb` | 22 | 0.736 (0.037) | 0.719 (0.683–0.754) | 0.508 | 0.666 | -1.8906 | 0.890 / 0.267 | 0.4428, -0.8834 | 0.180 / 0.036 |
| hbv-s43 | `20261224-184354_e1cv-cnn3d-hbv-s43_3354af95ec33` | `2874da8` | 27 | 0.729 (0.034) | 0.727 (0.693–0.762) | 0.508 | 0.678 | -4.2188 | 0.904 / 0.300 | 0.2942, -0.5096 | 0.176 / 0.036 |
| hbv-s44 | `20261224-200045_e1cv-cnn3d-hbv-s44_a55051ed375f` | `2874da8` | 22 | 0.718 (0.048) | 0.700 (0.664–0.736) | 0.475 | 0.654 | -2.7188 | 0.880 / 0.279 | 0.3504, -0.7674 | 0.184 / 0.035 |

| Input | CV mean fold AUROC | Pooled OOF AUROC | Pooled OOF AUPRC | Biopsy-verified OOF AUROC | Transferred sens | Transferred spec | Fold-threshold SD | Cross-fit Brier | Cross-fit ECE | Epochs (s42/43/44) | GPU-hours (3 seeds) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| t2w-hbv-adc | 0.703 ± 0.009 | 0.695 ± 0.011 | 0.453 ± 0.003 | 0.646 ± 0.008 | 0.900 ± 0.002 | 0.280 ± 0.006 | 0.283 ± 0.161 | 0.187 ± 0.002 | 0.038 ± 0.016 | 27/25/25 | 3.05 |
| adc | 0.674 ± 0.007 | 0.664 ± 0.003 | 0.439 ± 0.016 | 0.631 ± 0.007 | 0.893 ± 0.010 | 0.249 ± 0.001 | 0.311 ± 0.020 | 0.190 ± 0.001 | 0.033 ± 0.013 | 25/24/24 | 1.98 |
| t2w | 0.658 ± 0.012 | 0.643 ± 0.013 | 0.399 ± 0.023 | 0.612 ± 0.017 | 0.895 ± 0.005 | 0.217 ± 0.031 | 0.239 ± 0.060 | 0.195 ± 0.003 | 0.044 ± 0.011 | 19/18/23 | 2.07 |
| hbv | 0.727 ± 0.009 | 0.715 ± 0.014 | 0.497 ± 0.019 | 0.666 ± 0.012 | 0.891 ± 0.012 | 0.282 ± 0.017 | 0.304 ± 0.030 | 0.180 ± 0.004 | 0.036 ± 0.000 | 22/27/22 | 1.6 |

**Seed variability vs patient sampling.** The table above gives mean ± SD over
the 3 seeds. Patient sampling is summarized by two numbers:
- the mean width of the 95% patient-bootstrap CI of one run's pooled OOF AUROC:
  0.070–0.073 for every input;
- the mean within-run fold SD: 0.038–0.056.

Seed SD (0.003–0.014) is therefore **5–20 times smaller** than the
patient-sampling uncertainty.

**Primary comparison** (pre-declared): full bpMRI minus each single sequence,
using the CV mean fold AUROC.

| Comparison | Difference (seed mean ± SD) | Per-fold differences (seed mean) | Folds favouring full |
|---|---|---|---|
| T2W+HBV+ADC − ADC | +0.029 ± 0.010 | +0.006, +0.072, −0.020, +0.044, +0.044 | 4 of 5 |
| T2W+HBV+ADC − T2W | +0.045 ± 0.003 | +0.007, +0.043, +0.066, +0.046, +0.064 | 5 of 5 |
| T2W+HBV+ADC − HBV | −0.025 ± 0.015 | −0.033, +0.003, −0.052, −0.059, +0.017 | 2 of 5 |

**Selection under the pre-declared tolerance rule (D-24.3):**
- The best input is **HBV**: CV mean fold AUROC 0.727 vs 0.703 for full bpMRI.
- The margin is 0.025. The tolerance is the larger of the two seed SDs,
  0.0095. The margin exceeds the tolerance.
- **Selected primary input: HBV alone.** The other three inputs keep their
  locked configurations as secondary comparators (D-22.2).
- This selection used development CV only. In the protocol-v1 test run
  (already observed), E1-d HBV had the lowest test AUROC (0.685). That result
  was **not** used here, and per protocol §4.5 it cannot change the
  selection.

**Official PI-CAI folds** (not run): the fixed epoch is 25, the median of the
full-bpMRI CV epochs 27/25/25 (D-22.5).

**Exploratory, not used for selection: late fusion.** This is the mean of the
three single-sequence OOF logits from the same seed.
- Pooled OOF AUROC: 0.734 / 0.736 / 0.724 for seeds 42/43/44.
- Early fusion (the full bpMRI model): 0.700 / 0.682 / 0.703.
- DeLong p for the difference: 0.043 / 0.0004 / 0.16.
- Late fusion was not a pre-declared candidate, so it is **not** selectable
  from this analysis. Promoting it would need a new pre-declaration.

**Gland volume** (development OOF, cross-fitted logistic regression; the full
report is `outputs/reports/gland_volume_dev_v2.json`, kept local):

| Input | CNN AUROC | Volume AUROC | Volume + CNN AUROC | Incremental value over volume (per-seed bootstrap 95% CI) | Biopsy-verified incremental value |
|---|---|---|---|---|---|
| T2W+HBV+ADC | 0.695 ± 0.011 | 0.647 | 0.703 ± 0.008 | +0.059 (CIs 0.019–0.095, all > 0) | +0.055 |
| ADC | 0.664 ± 0.003 | 0.647 | 0.676 ± 0.005 | +0.032 (CIs 0.002–0.064, all > 0) | +0.039 |
| T2W | 0.643 ± 0.013 | 0.647 | 0.665 ± 0.016 | +0.020 (one seed's CI includes 0) | +0.025 |
| HBV | 0.715 ± 0.014 | 0.647 | 0.720 ± 0.015 | +0.076 (CIs 0.028–0.125, all > 0) | +0.075 |

Notes on the gland-volume table:
- **Volume alone:** AUROC 0.647 (0.610–0.683). In the biopsy-verified subset
  (n = 709, 292 positive) it is 0.596.
- **HBV vs volume:** DeLong p = 0.0009 / 0.0002 / 0.011 per seed.
- **Within volume tertiles:**
  - HBV CNN AUROC is 0.61–0.64 (small), 0.71–0.77 (medium) and 0.66–0.73
    (large);
  - volume alone is about 0.50 in the small and medium tertiles.
- **Spearman correlation** between the HBV CNN score and small gland size:
  0.38–0.40 overall, 0.10–0.21 within positives, 0.37–0.40 within negatives.
- **Interpretation rule (pre-declared).** Association with gland volume is
  not proof that the CNN relies on a shortcut. The CNN adds discrimination
  beyond volume, and does so within volume strata.

**Test evaluations of these configurations:** none. They wait for the lead's
approval of the locked configurations (instruction §4).

## External evaluations

None. No external lock has been written yet.
