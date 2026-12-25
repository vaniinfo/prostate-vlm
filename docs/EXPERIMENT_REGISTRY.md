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

**Test evaluations of these configurations:** approved 2026-12-24 and done; see the next section.

## E1-final protocol v2: research-test evaluation of the 12 locked configurations (2026-12-24)

**Approval and lock.** The lead approved the locked configurations on
2026-12-24 (D-24.16). Lock record: `configs/locks/e1cv_v2_final.lock.json`.
`scripts/evaluate_final_test.py` was committed (`e5c01b3`) before any v2
test result existed. It verified that every final run matched its lock:
CV run, seed, channels, epochs, threshold, Platt calibration, development
pool, test cohort hash and clean commit. All 12 passed.

**Test cohort.** `picai_research_test`: 444 patients, 126 positive
(prevalence 0.284), sha `4be8ea72c3ce654d`.
- **This is the second look at this cohort.** The first was protocol v1,
  checkpoint 1. It is not an untouched test set.
- Each locked configuration was evaluated **once**. Nothing was changed
  after the results, and the results do not change the HBV selection.

**Method.**
- Each final model was retrained on the whole development pool (1,046
  exams), stopped after the CV-selected epoch.
- It reused its CV threshold and Platt calibration unchanged.
- CIs are patient-bootstrap 95% CIs with 2,000 resamples.

**Counting the looks at the test set:**
- v1: 4 models (E1-a to E1-d);
- CLIP benchmark: 16 scores;
- v2: these 12 final models.

| Config | Final run (`outputs/runs/…`) | Test AUROC (95% CI) | AUPRC (95% CI) | Sens (95% CI) | Spec (95% CI) | PPV / NPV | PPV / NPV at prevalence 0.51 | Brier / ECE | Biopsy-verified AUROC | Δ vs gland volume (DeLong p) | Train time | GPU peak |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| t2w-hbv-adc-s42 | `20261224-204627_e1final-cnn3d-t2w-hbv-adc-s42_481fafe9aba0` | 0.705 (0.651–0.759) | 0.518 (0.428–0.608) | 0.873 (0.812–0.929) | 0.311 (0.262–0.362) | 0.334 / 0.861 | 0.569 / 0.702 | 0.181 / 0.057 | 0.662 | +0.016 (0.62) | 10.2 min | 1.05 GB |
| t2w-hbv-adc-s43 | `20261224-205319_e1final-cnn3d-t2w-hbv-adc-s43_42d0af5f1a2f` | 0.685 (0.628–0.738) | 0.466 (0.385–0.560) | 0.889 (0.833–0.943) | 0.270 (0.223–0.321) | 0.326 / 0.860 | 0.559 / 0.701 | 0.186 / 0.070 | 0.617 | -0.003 (0.92) | 9.6 min | 1.05 GB |
| t2w-hbv-adc-s44 | `20261224-210339_e1final-cnn3d-t2w-hbv-adc-s44_ef896133db4d` | 0.712 (0.658–0.768) | 0.539 (0.455–0.627) | 0.675 (0.595–0.754) | 0.598 (0.545–0.653) | 0.399 / 0.823 | 0.636 / 0.638 | 0.181 / 0.081 | 0.661 | +0.024 (0.46) | 9.8 min | 1.05 GB |
| adc-s42 | `20261224-204648_e1final-cnn3d-adc-s42_d2980acd1185` | 0.720 (0.666–0.772) | 0.496 (0.414–0.590) | 0.936 (0.893–0.977) | 0.217 (0.172–0.263) | 0.322 / 0.896 | 0.554 / 0.766 | 0.179 / 0.058 | 0.678 | +0.031 (0.26) | 5.9 min | 1.01 GB |
| adc-s43 | `20261224-205709_e1final-cnn3d-adc-s43_51be272f4405` | 0.749 (0.699–0.796) | 0.544 (0.464–0.640) | 0.913 (0.863–0.960) | 0.280 (0.232–0.332) | 0.334 / 0.890 | 0.569 / 0.755 | 0.178 / 0.077 | 0.709 | +0.061 (0.01) | 5.6 min | 1.01 GB |
| adc-s44 | `20261224-210400_e1final-cnn3d-adc-s44_d1738cb3d320` | 0.676 (0.624–0.728) | 0.429 (0.354–0.518) | 0.984 (0.961–1.000) | 0.091 (0.062–0.123) | 0.300 / 0.935 | 0.530 / 0.847 | 0.202 / 0.115 | 0.659 | -0.012 (0.69) | 5.8 min | 1.01 GB |
| t2w-s42 | `20261224-204708_e1final-cnn3d-t2w-s42_703f6b1c02ec` | 0.685 (0.635–0.738) | 0.436 (0.359–0.523) | 1.000 (1.000–1.000) | 0.123 (0.087–0.160) | 0.311 / 1.000 | 0.543 / 1.000 | 0.190 / 0.074 | 0.652 | -0.003 (0.94) | 4.9 min | 1.01 GB |
| t2w-s43 | `20261224-205759_e1final-cnn3d-t2w-s43_032072df1e42` | 0.700 (0.644–0.753) | 0.496 (0.411–0.586) | 0.825 (0.754–0.889) | 0.472 (0.415–0.526) | 0.382 / 0.872 | 0.619 / 0.722 | 0.189 / 0.082 | 0.647 | +0.012 (0.66) | 4.6 min | 1.01 GB |
| t2w-s44 | `20261224-210950_e1final-cnn3d-t2w-s44_53e54521f62d` | 0.657 (0.600–0.710) | 0.396 (0.328–0.484) | 0.936 (0.891–0.976) | 0.192 (0.149–0.237) | 0.315 / 0.884 | 0.547 / 0.744 | 0.191 / 0.070 | 0.612 | -0.031 (0.36) | 5.0 min | 1.01 GB |
| hbv-s42 | `20261224-205229_e1final-cnn3d-hbv-s42_fb744cf96142` | 0.678 (0.622–0.733) | 0.441 (0.366–0.535) | 0.849 (0.786–0.908) | 0.362 (0.310–0.414) | 0.345 / 0.858 | 0.581 / 0.697 | 0.190 / 0.055 | 0.599 | -0.010 (0.77) | 4.7 min | 1.01 GB |
| hbv-s43 | `20261224-210319_e1final-cnn3d-hbv-s43_d3482b8b74c0` | 0.735 (0.686–0.784) | 0.505 (0.425–0.595) | 0.952 (0.912–0.985) | 0.308 (0.260–0.359) | 0.353 / 0.942 | 0.589 / 0.862 | 0.177 / 0.047 | 0.656 | +0.047 (0.10) | 6.1 min | 1.01 GB |
| hbv-s44 | `20261224-211040_e1final-cnn3d-hbv-s44_e1cf6964614f` | 0.725 (0.672–0.774) | 0.518 (0.430–0.607) | 0.913 (0.862–0.957) | 0.343 (0.292–0.394) | 0.355 / 0.908 | 0.591 / 0.790 | 0.177 / 0.033 | 0.645 | +0.036 (0.17) | 4.6 min | 1.01 GB |

| Input | Test AUROC | AUPRC | Sensitivity | Specificity | PPV | NPV | Brier | ECE | Biopsy-verified AUROC | Δ vs gland volume | Mean AUROC CI width (patient sampling) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| t2w-hbv-adc | 0.701 ± 0.014 | 0.508 ± 0.037 | 0.812 ± 0.119 | 0.393 ± 0.178 | 0.353 ± 0.040 | 0.848 ± 0.022 | 0.183 ± 0.003 | 0.069 ± 0.012 | 0.647 ± 0.026 | 0.012 ± 0.014 | 0.109 |
| adc | 0.715 ± 0.037 | 0.490 ± 0.057 | 0.944 ± 0.036 | 0.196 ± 0.096 | 0.319 ± 0.017 | 0.907 ± 0.025 | 0.186 ± 0.013 | 0.084 ± 0.029 | 0.682 ± 0.025 | 0.027 ± 0.037 | 0.102 |
| t2w | 0.681 ± 0.022 | 0.443 ± 0.051 | 0.921 ± 0.088 | 0.262 ± 0.185 | 0.336 ± 0.040 | 0.919 ± 0.071 | 0.190 ± 0.001 | 0.075 ± 0.006 | 0.637 ± 0.022 | -0.007 ± 0.022 | 0.108 |
| hbv | 0.713 ± 0.030 | 0.488 ± 0.041 | 0.905 ± 0.052 | 0.338 ± 0.027 | 0.351 ± 0.005 | 0.903 ± 0.042 | 0.181 ± 0.008 | 0.045 ± 0.011 | 0.633 ± 0.030 | 0.024 ± 0.030 | 0.103 |

| Comparison (test, same 444 patients) | Status | s42 ΔAUROC (DeLong p) | s43 | s44 | Seed mean |
|---|---|---|---|---|---|
| t2w-hbv-adc - adc | pre-declared | -0.015 (0.60) | -0.065 (0.02) | +0.036 (0.17) | -0.015 |
| t2w-hbv-adc - t2w | pre-declared | +0.019 (0.57) | -0.015 (0.62) | +0.055 (0.09) | +0.020 |
| t2w-hbv-adc - hbv | pre-declared | +0.027 (0.34) | -0.050 (0.06) | -0.012 (0.64) | -0.012 |
| adc - t2w | descriptive | +0.034 (0.25) | +0.049 (0.07) | +0.019 (0.53) | +0.034 |
| adc - hbv | descriptive | +0.042 (0.21) | +0.014 (0.63) | -0.048 (0.10) | +0.003 |
| t2w - hbv | descriptive | +0.007 (0.83) | -0.035 (0.29) | -0.068 (0.05) | -0.032 |

**Two kinds of uncertainty on test.**
- **Training seed SD of test AUROC:** 0.014 (full bpMRI), 0.037 (ADC),
  0.022 (T2W) and 0.030 (HBV). This is larger than the seed SD of the CV mean
  fold AUROC (about 0.01), because one refit model varies more than the
  average of 5 fold models.
- **Patient sampling:** a single run's 95% CI is 0.10–0.11 wide.

**Primary input (HBV), verified result.**
- Test AUROC 0.713 ± 0.030 over seeds (per seed 0.678 / 0.735 / 0.725).
  The CV estimate was 0.715 (pooled OOF).
- Under v1, HBV's test AUROC was 0.685.

**Paired comparisons.**
- 6 pairs × 3 seeds = 18 tests, of which 3 pairs (9 tests) are
  pre-declared. No multiplicity correction.
- 1 of 18 has p < 0.05: full − ADC, s43, −0.065, p = 0.020. T2W − HBV,
  s44, is borderline: −0.068, p = 0.051.
- Neither is consistent across seeds. **No input is shown to differ from
  any other on test.**

**Gland volume.** Test AUROC 0.688 (0.638–0.743); biopsy-verified 0.639.
- The mean gain of the HBV CNN over volume is +0.024 ± 0.030, with DeLong
  p = 0.77 / 0.10 / 0.17. In the biopsy-verified subset, HBV is 0.633 ±
  0.030 vs volume 0.639.
- No configuration is significantly better than gland volume on test,
  except ADC s43 (+0.061, p = 0.015).
- The CNNs therefore **do not show** better discrimination than gland volume
  on this test set. The development-CV evidence of incremental value
  (+0.076 for HBV) concerned the combined volume + CNN predictor, which is
  not evaluated on test (not approved).

**Radiologist PI-RADS** (context only; compared in the biopsy-verified
subset, where it is less circular).
- PI-RADS AUROC: 0.776 (0.724–0.822).
- Every CNN is lower, by 0.07–0.18. DeLong p < 0.01 for 11 of 12 runs; ADC
  s43 has p = 0.074.

**Threshold transfer** (the sensitivity-0.90 threshold chosen on
development).
- **Test sensitivity is unstable across refits:**
  - per-run range 0.675–1.000;
  - HBV 0.849 / 0.952 / 0.913, mean 0.905;
  - specificity 0.09–0.60 overall, and 0.31–0.36 for HBV.
- **Diagnostic** (`threshold_transfer_diagnostic.csv`). The refit models'
  logit scale moves by up to about 2 logits relative to the CV fold models.
  So the fraction of test patients above the locked threshold is 0.48–0.93,
  against 0.75–0.84 in CV.
- This is the limitation recorded in EVALUATION_PROTOCOL §4.4. It was
  **not** corrected after seeing test results. Any fix (for example using the
  5 CV fold models as the final ensemble, or a rank-based threshold) is a
  future protocol change that needs approval.

**Calibration** (Platt transferred from CV): Brier 0.177–0.202; ECE
0.033–0.115 (HBV 0.033–0.055).

**Compute.**
- Each refit trained for 4.6–10.2 minutes, with up to 3 in parallel.
- 1.31 GPU-hours of wall time in total.
- Peak GPU memory 1.01–1.05 GB.

Aggregate evidence: `docs/checkpoints/phase3_cp3_evidence/`.

## E1-official protocol v2: official PI-CAI 5-fold runs (2026-12-24)

**Separate from the research split. Not comparable to the PI-CAI leaderboard.**
These are patient-level classification results with research labels, trained on
public data only and scored without lesion-level detection.

**Plan (D-24.17, recorded before running).**
- Queue `e1off_v2`, 6 runs, seeds 42/43/44.
- Each run trains 5 fold models with no early stopping. The epoch is fixed in
  advance, so nothing is tuned on the official folds.
- Full bpMRI uses epoch index 25. This is the pre-declared D-22.5 rule: the
  median of its CV epochs 27/25/25.
- HBV uses epoch index 22, the same median rule applied to its CV epochs
  22/27/22. Epoch 25 suits the full-bpMRI configuration only, so it was not
  applied to HBV.
- Report script `scripts/official_folds_report.py`, committed before the results
  (`8be2a24`). Only threshold-free metrics are reported.

| Input | Epoch idx | Mean fold AUROC per seed (42 / 43 / 44) | Mean ± SD over seeds | Mean within-run fold SD | Mean fold AUPRC | GPU-h |
|---|---|---|---|---|---|---|
| T2W+HBV+ADC | 25 | 0.711 / 0.722 / 0.742 | 0.725 ± 0.015 | 0.019 | 0.532 | 2.29 |
| HBV | 22 | 0.725 / 0.722 / 0.745 | 0.731 ± 0.013 | 0.023 | 0.522 | 1.17 |

- Per-fold AUROCs range from 0.686 to 0.768. Each fold has about 295 patients,
  so the per-fold bootstrap CI is about ±0.06.
- The difference between HBV and full bpMRI is 0.006, which is well inside both
  the seed SD and the fold SD. On the official folds the two inputs are
  **indistinguishable**.
- No significance test was pre-declared, so none is reported.
- The pooled AUROC over the 5 fold models is descriptive only (0.706–0.739).

**Overlap with the research split** (patient counts only):
- The validation folds hold 295/295/295/294/296 patients. Of these, 82/82/91/97/92
  are research-test patients, 444 in total.
- Every research-test patient is in exactly one official validation fold and on
  the training side of the other four.
- The fixed epochs were chosen on the development pool, which also overlaps the
  official validation folds.
- These runs are therefore **not** an independent check of the research-split
  results. They are a second view of the same public data, using the PI-CAI
  partition.

**Deviation (recorded, D-24.19).** Three runs (HBV s43 and s44, full bpMRI s44)
were started while documentation edits were uncommitted. Their metadata shows
`dirty: true` at commit `a4247ff`.
- `git diff a4247ff -- src scripts configs tests pyproject.toml` was empty, and
  there were no untracked code files.
- The resolved configs are identical to the clean seed-42 runs apart from seed
  and name.
- The report script now accepts a dirty flag only after it verifies this, and
  keeps the flag in its output (`git_dirty`).
- The check was added after training and before the results were aggregated.

**Compute.** 3.46 GPU-hours of wall time for 6 runs with up to 3 in parallel
(about 20–51 minutes per run).

Aggregate evidence: `docs/checkpoints/phase3_cp3_evidence/official_folds_*.csv`.

**Lead review (2026-12-24, D-24.20).** Checkpoint 3 was approved. D-24.19 was
accepted. All locked configurations and results are preserved, and ADC is
**not** selected over HBV on research-test results.

## External evaluation v1: preparation (2026-12-24/25; no inference)

Protocol: [EXTERNAL_EVALUATION_PROTOCOL.md](EXTERNAL_EVALUATION_PROTOCOL.md)
v0.2 (lead decisions recorded as D-24.22). **No model has been run on any
external image, and no external outcome has been analysed.**

| Step | Result |
|---|---|
| Mask-source comparability (§4.1, criteria committed in `30c7aca` before computing; label-free) | PI-CAI AI mask vs reported volume: Spearman 0.888, median ratio 0.93, IQR of log ratio 0.31 (n = 1,014). UCLA semi-automatic mask vs reported: Spearman 0.999, median ratio 1.000, 99.4% within 5% (n = 952). **C4 triggered:** the UCLA reported volume is derived from the same segmentation, so comparability is **not established**. The combined predictor is **omitted** (D-24.23). |
| Development-only 3-seed ensemble check (§3.1) | Pooled CV OOF AUROC, HBV: per-seed 0.719 / 0.727 / 0.700 (mean 0.715); ensemble **0.745**. Full bpMRI: per-seed mean 0.695; ensemble **0.720**. Descriptive; the ensemble stays secondary. |
| External `ds2` cache, built twice | 1,016 exams. `images.npy` sha256 `fb0a1ec5784fa82d…`, `index.json` `29f7b61617d9eb5b…`. **Identical** across builds. All exams of the 4 locked cohorts are present. |
| Checkpoint reproducibility | Each of the 6 `final.pt` files reloaded and predicted 64 development exams twice: identical outputs. Channels, threshold and Platt in each checkpoint equal the CV run. The research test set was **not** re-scored. |
| Statistics engine | `src/prostate_vlm/evaluation/external_analysis.py`: 6 unit tests on synthetic data, plus a full dry run on development OOF logits (HBV mean per-seed pooled OOF AUROC 0.715, CI of mean 0.685–0.746). |
| Pipeline rehearsal | Post-inference analysis run end to end on the external cohort structure with **random scores** (no model output; no metric printed or saved). 0 unscored exams. |
| Subgroup sizes (primary cohort, counts only) | S3 1.5 T: 25; S4 non-Siemens: 15; S5 2D T2W: 18; S6 systematic only: 15 (fusion + systematic 649, fusion only 86); S7 91–180 days: 48; S2 volume tertiles 362 / 227 / 161. Several will fall under the ≥ 20-per-class rule (counts only). |
| Threshold correction (nested CV, D-24.21; rule committed in `cbe9eaf`) | 36 jobs, about 18 GPU job-hours. Integrity 6/6 bitwise identical. HBV: mean \|Δsens\| A 0.077 / B 0.045 / C 0.038; SD of sensitivity 0.088 / 0.041 / 0.035 → **C selected**. Full bpMRI: 0.066 / 0.048 / 0.049 → gain < 0.03 → **A kept** (D-24.24). C is not used externally until the lead approves it and the fold models are retrained. See [THRESHOLD_CORRECTION_PROTOCOL.md](THRESHOLD_CORRECTION_PROTOCOL.md) §9. |
| Method C fold models (D-24.25; queue `e1fold_v1`) | 15 HBV CV fold models retrained to e* (22/27/22) with weights saved locally. Held-out logits **bitwise identical** to the stored OOF at every epoch (15/15). Own thresholds t_f match. Reload and repeat checks pass. 1.2 GPU job-hours. |
| Write-once lock | Written after the final manifest (approval D-24.25). See "External evaluations" below. |

## External evaluations

### External evaluation v1 (2026-12-25): 1 look, protocol v0.3, approval D-24.25

- **Cohort:** `external_primary`, 750 patients (382 csPCa; prevalence 0.51),
  locked 2026-12-22. All 750 were scored (E3 not triggered).
- **Locks:** 22 write-once locks: the manifest, 6 refits and 15 method C fold
  models. Manifest `configs/locks/external_eval_v1.manifest.json`, generated
  from a clean tree at `daf0583`.
- **Outputs (local):** report `outputs/reports/external_v1_eval.json`;
  predictions `outputs/reports/external_v1_predictions.csv`.
- **Evidence (aggregate):**
  [checkpoints/phase3_cp5_evidence/](checkpoints/phase3_cp5_evidence/).
- **Nothing was changed after the results.** No model, threshold, calibration
  or preprocessing step was touched.

| Level | Result |
|---|---|
| **Primary** | HBV mean per-seed AUROC **0.579 ± 0.033** (seeds 0.543 / 0.585 / 0.609), 95% CI of the mean **0.542–0.613**. Above chance, but far below PI-CAI (research test 0.713 ± 0.030). |
| Pre-declared comparison 1 | HBV − full bpMRI: +0.005 [−0.028, 0.036], Holm p 0.78. **No difference shown.** |
| Pre-declared comparison 2 | HBV − gland volume: −0.034 [−0.082, 0.009], Holm p 0.26. **No difference shown;** the point estimate favours volume (0.613 [0.572, 0.651]). |
| Secondary: full bpMRI | 0.574 ± 0.019 [0.539, 0.606] |
| Secondary: ensembles | HBV 0.591 [0.551, 0.629]; full bpMRI 0.584 [0.541, 0.623] |
| Secondary: AUPRC | HBV 0.573; full bpMRI 0.581; chance 0.509 |
| Secondary: method A, HBV | Sensitivity 0.921 ± 0.038, specificity **0.122** ± 0.033; flags 86–93% of patients. Full bpMRI: sensitivity 0.79–0.97, specificity 0.05–0.26 (not reliably transferable). |
| Secondary: **method C, HBV** | AUROC 0.595 ± 0.010 [0.555, 0.633]. Sensitivity 0.963 [0.946, 0.978], specificity **0.058** [0.038, 0.079]; flags about 95%. C − A (descriptive): AUROC +0.016 [−0.002, 0.033]; sensitivity +0.043; specificity −0.064. |
| Secondary: calibration | Calibration-in-the-large +0.55 to +0.91 (expected: prevalence 0.51 vs 0.28); slope 0.18–0.73 (predictions too extreme for their weak separation). |
| Exploratory: subgroups | csPCa vs GG0 negatives: HBV 0.603, volume 0.697. csPCa vs GG1 negatives: HBV 0.559, volume 0.543. 3T, Siemens, 3D T2W, fusion + systematic biopsy and ≤ 90 d all lie at 0.58–0.59. Groups < 20 per class: counts only. |
| Exploratory: sensitivity analyses | 90 d 0.586; 365 d 0.579; coverage exclusion 0.580; acquisition flags excluded 0.592; secondary cohort with usable HBV 0.578. None changes the conclusions. |
| Context (exploratory) | UCLA lesion score (max per exam; n = 748): AUROC 0.696 [0.660, 0.731]. Not a model comparison: the reference standard partly depends on it. |
| Post-hoc diagnostic (label-free) | Median external logits are 1–2.5 logits above the research-test medians of the same refits. So the locked thresholds flag far more patients externally. |

## Proposed experiments: not run, not authorized (recorded 2026-12-25, D-24.35)

**Nothing in this section is a result.**
- These are planned experiments from the study proposals, listed so that
  every future run can be traced back to its proposal and approval.
- An entry moves to the sections above only after it has been approved and
  run.

| ID (proposed) | Study | What | Status (D-24.35) |
|---|---|---|---|
| S01-P | [S01](research/studies/S01_cross_institutional_generalization/README.md) | Frozen-encoder probes (DINOv2, OpenCLIP, BiomedCLIP, MedSigLIP) vs gland volume; development CV → locked → external | Protocol draft v0.1; awaiting gate G0. No run. |
| S02-G4 | [S02](research/studies/S02_visual_understanding/README.md) | VLM grounding pilot (MedGemma 1.5 4B vs Gemma 3 4B), 50 development patients | Protocol draft v0.1; awaiting G0, HF access and data-permission review. No inference. |
| S03-EV | [S03](research/studies/S03_report_verification/README.md) | Claim-verification benchmark (synthetic true and false claims; S02 VLM claims) | Preliminary proposal; conceptual development only |
| S04-CTRL | [S04](research/studies/S04_image_text_learning/README.md) | Public-data matched control study (E2, E3, E4 and controls), about 40–160 GPU-h | **Training not authorized.** Preserved for possible future consideration. Phase 4 on hold. |
| S05-RDEV | [S05](research/studies/S05_failure_modes/README.md) | Radiologist case review of development OOF errors; exploratory stratified analyses | Preliminary proposal. PI-CAI development data is the proposed initial cohort. No cases selected. No UCLA review or re-scoring. |
| S06-S0 | [S06](research/studies/S06_clinical_reader_study/README.md) | Exploratory clinical consultation (planning only) | Planning approved. No recruitment, case selection or image distribution. |
