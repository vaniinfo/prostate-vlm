# Baseline models (Phase 3B: supervised CNN)

Status: first baseline (E1) trained on the research split (2026-12-21).

- **Code:**
  - `src/prostate_vlm/models/cnn3d.py`
  - `src/prostate_vlm/training/`
  - `scripts/build_tensor_cache.py`
  - `scripts/train_cnn_baseline.py`
- **Config:** `configs/baseline_cnn3d.yaml`
- **Tests:** `tests/test_training.py`
- **Results:** [EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md)

## 1. Why a 3D CNN first

- **Hardware.** An RTX 3090 (24 GB) easily fits a volumetric model at the
  chosen resolution. ResNet-18 3D at batch size 8 peaks at about 1.2 GB with
  bf16.
- **Labels.** PI-CAI labels are patient-level (csPCa yes/no). A 3D model sees
  the whole gland at once and learns from exactly that label.
- **No per-slice label noise.** A 2D model would need slice labels.
  - Copying the patient label to every slice would mark most slices of a
    positive exam "positive" even though they show no lesion.
  - Using lesion masks to pick slices would use lesion annotations, which the
    patient-level task must not.
  - The 3D design avoids both problems.
- **Path forward.** This is already the volumetric multisequence model. The
  next steps are deeper backbones or pretrained 3D encoders (3C), not a
  change of paradigm.

## 2. Input

| Step | Setting |
|---|---|
| Preprocessing | Phase 2 `v1` ([PREPROCESSING.md](PREPROCESSING.md)): T2W reference grid, LPS, 0.5 × 0.5 × 3.0 mm, crop 256 × 256 × 24 centred on the **AI-derived anatomical gland mask** (never a lesion mask). T2W and HBV: per-volume 0.5–99.5 percentile → [0, 1]. ADC: fixed 0–3000 → [0, 1]. |
| Tensor cache (`v1_ds2`) | 2 × 2 in-plane mean downsampling → [3, 24, 128, 128] at 1 × 1 × 3 mm (128 × 128 × 72 mm field of view), float16 memmap. PI-CAI: 1,500 exams, 3.54 GB, built in 30 s with 32 processes. |
| Channels compared | T2W + HBV + ADC; T2W only; ADC only; HBV only |
| Label | `case_csPCa` (ISUP ≥ 2), one per exam |
| Excluded exam | 1 PI-CAI exam with failed automated preprocessing (§6) |

**Crop coverage.**
- The coverage check is exact: source voxel centres are mapped into the crop
  index space, with no resampling.
- Among the 1,499 retained PI-CAI exams:
  - every expert csPCa lesion is fully inside the crop (lesion coverage
    1st percentile = 1.0);
  - one csPCa-negative exam with a very large (~149 mL) gland has gland
    coverage 0.82 / 0.91 by the two independent AI gland masks.
- Details are in [PHASE_3_SUMMARY.md](PHASE_3_SUMMARY.md) §1.

## 3. Architecture and initialization

| Item | Setting |
|---|---|
| Backbone | MONAI `ResNet` (BasicBlock, layers 2-2-2-2 = ResNet-18), 3D, `conv1` kernel (3, 7, 7), stride (1, 2, 2), so the thin slice axis is not downsampled at the stem |
| Pooling | stem pool = 2 × 2 × 2 **mean pool by reshape** (`MeanPool2`); head = global mean (`GlobalMean`) |
| Head | 1 logit (csPCa) |
| Parameters | 33.2 M (3 input channels) |
| Initialization | random (Kaiming, MONAI default). No pretrained weights in E1; those belong to 3C. |

**Determinism change.**
- On CUDA, the backward passes of max-pool, average-pool and adaptive-pool
  are nondeterministic. Two identical smoke runs gave validation AUROC 0.631
  and 0.614.
- Replacing them with reshape-and-mean pools, which are deterministic
  elementwise operations, made repeated runs bitwise identical (0.62938
  twice).
- The ResNet otherwise matches MONAI's.

## 4. Training

| Item | Setting |
|---|---|
| Cohorts | train `picai_research_train` (895 exams, 253 positive); select on `picai_research_val` (148, 42 positive); test once on `picai_research_test` (444, 126 positive) |
| Optimizer | AdamW, lr 3e-4, weight decay 0.05 |
| Schedule | 2 warm-up epochs, then cosine to 0; 40 epochs; batch size 8 |
| Precision | bf16 autocast |
| Imbalance | `BCEWithLogitsLoss(pos_weight = negatives / positives)` ≈ 2.54 on the training cohort. Batches are unweighted random. |
| Augmentation | left-right flip (p = 0.5); in-plane shift up to ±8 voxels (8 mm) with zero fill; per-channel intensity scale ±10% and shift ±0.1; Gaussian noise σ = 0.02. No rotation or elastic deformation yet. |
| Model selection | the epoch with the best validation AUROC |
| Calibration | Platt scaling on validation logits |
| Threshold | the smallest threshold with validation sensitivity ≥ 0.90 |
| Seed | 42; deterministic algorithms on |

**Development-only guard.** Training refuses any cohort whose role is not
`development`. External data can never enter training or selection.

**GPU check.** Before each run, the script checks free GPU memory and refuses
to start if less than 4 GB is free. It never stops other services; Ollama was
left running.

## 5. Compute (measured)

| Item | Value |
|---|---|
| GPU | NVIDIA RTX 3090, 24 GB (22.4 GB free at start; other services left running) |
| Peak GPU memory | 1.16 GB (3 channels, bs 8, bf16) |
| Time per epoch | about 12 s (3 channels), about 6 s (1 channel) |
| Training (40 epochs) | about 8 min (3 channels) |
| Inference | about 6 ms per exam |
| CPU RAM | full cache in memory (3.5 GB) |

## 6. Excluded PI-CAI exam

- **What failed.** For one exam, automated preprocessing failed: the AI
  gland and zonal masks disagree by more than 20 mm, and the crop missed the
  gland.
- **Decision.** It is excluded from all primary experiments by a
  label-independent rule (`scripts/make_eval_cohorts.py`). It was **not**
  re-centred with lesion information.
- **Retention.** It is kept locally as a regression case for future
  preprocessing versions.
- **Effect.** The cohort goes from 1,500 to 1,499 exams. The excluded exam is
  csPCa-positive and was in research-train (official fold 3), so
  research-train positives drop from 254 to 253. The prevalence change is
  negligible.

## 7. Results (research test set, 444 patients)

Test AUROC by input:

| Inputs | Test AUROC (95% CI) |
|---|---|
| T2W + HBV + ADC | 0.701 (0.646–0.756) |
| T2W | 0.721 (0.668–0.772) |
| ADC | 0.725 (0.674–0.775) |
| HBV | 0.685 (0.630–0.739) |

No difference from the combined model is significant (DeLong p ≥ 0.38). Full
metrics, calibration, paired tests and run IDs are in
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md).

### 7.1 Protocol v2 (development CV, 3 seeds; 2026-12-24)

| Inputs | CV mean fold AUROC (mean ± SD over seeds) | Pooled OOF AUROC |
|---|---|---|
| T2W + HBV + ADC | 0.703 ± 0.009 | 0.695 ± 0.011 |
| T2W | 0.658 ± 0.012 | 0.643 ± 0.013 |
| ADC | 0.674 ± 0.007 | 0.664 ± 0.003 |
| HBV | **0.727 ± 0.009** (selected) | 0.715 ± 0.014 |

The protocol-v2 ordering differs from the v1 test ordering above. HBV was
selected by the pre-declared tolerance rule on development data only. See
[EXPERIMENT_REGISTRY.md](EXPERIMENT_REGISTRY.md).

### 7.2 Protocol v2: locked final refits on the research test (2026-12-24)

Each of the 12 locked configurations was refitted on the development pool and
evaluated once. The threshold and Platt calibration were transferred from CV.

| Inputs | Test AUROC (mean ± SD, 3 seeds) | Mean per-run 95% CI width | Biopsy-verified AUROC |
|---|---|---|---|
| T2W + HBV + ADC | 0.701 ± 0.014 | 0.109 | 0.647 |
| T2W | 0.681 ± 0.022 | 0.108 | 0.637 |
| ADC | 0.715 ± 0.037 | 0.102 | 0.682 |
| HBV (primary) | 0.713 ± 0.030 | 0.104 | 0.633 |

None of the inputs is reliably better than another, or than gland volume
(0.688). Test sensitivity at the transferred threshold is unstable (0.68–1.00).

### 7.3 Protocol v2: official PI-CAI folds

Mean fold AUROC over 3 seeds: full bpMRI 0.725 ± 0.015 (epoch 25); HBV
0.731 ± 0.013 (epoch 22). Separate from the research split and not comparable
to the leaderboard.

## 8. Limitations of E1

- **Single seed and single split (v1).** CIs come from the patient bootstrap of
  the test set, not from training variance. Protocol v2 adds 3 seeds and 5-fold
  CV.
- **Threshold transfer (v2).** A refit on the full pool produces logits on a
  different scale from the CV fold models, so the CV threshold does not hold
  its sensitivity on test.
- **Small validation set.** With 148 patients and 42 positives, best-epoch
  selection on validation AUROC is noisy, so validation estimates are
  optimistic.
- **Patient-level labels only.** Lesion masks were deliberately not used. A
  lesion-supervised detector, as in the PI-CAI baselines, is a different and
  stronger reference that we have not trained.
- **Simple augmentation and a random-init backbone.**
