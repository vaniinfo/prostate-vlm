# VLM and pretrained-encoder benchmark results (Phase 3C–3E)

Status (2026-12-22):
- **3D CLIP benchmark (OpenCLIP, BiomedCLIP):** done on PI-CAI development
  and research-test data.
- **MedSigLIP:** waiting for licence acceptance.
- **ProViCNet and ProFound (3C):** verified but not run. Approval is needed;
  see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md).
- **Gemma/MedGemma pilot (3E):** not run; waiting for licence acceptance.
- **External data:** not used.

## 1. CLIP benchmark design (frozen before any output was computed)

**Pre-registration.** The config is `configs/clip_benchmark.yaml`
(`clip-bench-v1`), committed in `3663695` before embeddings were computed.

**Code.**
- `src/prostate_vlm/models/clip_adapters.py`
- `scripts/run_clip_benchmark.py`
- `scripts/build_gland_slice_index.py`
- `scripts/reference_analyses.py`

**Data.**

| Role | Cohort | Patients | Positive | Hash (16) |
|---|---|---|---|---|
| Selection | `picai_dev_pool_eval` | 1,031 | 292 | `9f9b726fdaa9cc29` |
| Test, scored once | `picai_research_test` | 444 | 126 | `4be8ea72c3ce654d` |

The test cohort had already been observed in checkpoint 1.

**Models.** Both are public and not gated.

| Model | Source | Embedding size | Embedding time (8 strategies) | Peak GPU |
|---|---|---|---|---|
| OpenCLIP ViT-B/16 | `laion2b_s34b_b88k` | 512 | 329 s | 1.09 GB |
| BiomedCLIP ViT-B/16 | `microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224` | 512 | 322 s | 0.84 GB |

Embedding times were measured while three CNN CV jobs shared the GPU.

**Input preparation.**
- **Volumes:** the preprocessing-v1 crop, 2× downsampled: [3, 24, 128, 128]
  at 1 × 1 × 3 mm with a 128 mm field of view, intensities in [0, 1].
- **Slice selection:** slices whose AI gland-mask area (Bosma22b) is at least
  10% of the exam's largest gland slice. No lesion mask is used. Per exam:
  median 15 slices (range 8–24); every exam had a gland mask.
- **Resizing:** bilinear, 128 → 224, then each model's own normalization.
- **Input strategies.** RGB mapping is an adaptation, not native multisequence
  input.
  - Single sequence, replicated to 3 channels: T2W, ADC or HBV.
  - RGB-mapped: R = T2W, G = HBV, B = ADC.

**Zero-shot.**
- Each exam is scored with 5 fixed positive/negative prompt pairs; the exact
  text is in the config.
- Pair score = cos(image, positive) − cos(image, negative).
- The ensemble is the mean over pairs; no pair is selected.
- Slice-to-exam aggregation: mean or max, chosen on the development pool.
  Mean was chosen in all 8 cases.
- Threshold (sensitivity ≥ 0.90) and Platt calibration come from the
  development pool.

**Linear probe.**
- Exam embedding = the mean of the slice embeddings.
- Model: standardized L2 logistic regression with balanced class weights.
- The regularization strength C (grid 0.001–10) is chosen by mean per-fold
  AUROC over the **same 5 development CV folds as the CNN**.
- The probe is refitted on the whole development pool. The threshold and
  Platt calibration come from the out-of-fold scores.
- The research test cohort is scored once.

## 2. Results on the research test cohort (444 patients, 126 positive)

95% CIs from a 2,000-sample patient bootstrap.

| Model | Input | Zero-shot AUROC | Probe: dev CV mean fold AUROC | Probe: test AUROC | Probe: test AUROC, biopsy-verified (n = 304) | Probe: sens / spec at dev threshold | Probe: Brier / ECE |
|---|---|---|---|---|---|---|---|
| OpenCLIP | T2W | 0.447 (0.388–0.507) | 0.646 | **0.708** (0.656–0.762) | 0.662 (0.599–0.720) | 0.944 / 0.270 | 0.182 / 0.076 |
| OpenCLIP | ADC | 0.541 (0.483–0.598) | 0.655 | 0.637 (0.579–0.695) | 0.576 (0.510–0.639) | 0.865 / 0.236 | 0.192 / 0.041 |
| OpenCLIP | HBV | 0.489 (0.429–0.551) | 0.674 | 0.693 (0.642–0.743) | 0.647 (0.584–0.707) | 0.913 / 0.305 | 0.183 / 0.050 |
| OpenCLIP | RGB-mapped | 0.474 (0.415–0.534) | 0.664 | 0.683 (0.629–0.738) | 0.649 (0.588–0.710) | 0.937 / 0.198 | 0.184 / 0.041 |
| BiomedCLIP | T2W | 0.423 (0.367–0.479) | 0.667 | **0.709** (0.653–0.766) | 0.668 (0.603–0.727) | 0.921 / 0.239 | 0.181 / 0.061 |
| BiomedCLIP | ADC | 0.482 (0.419–0.544) | 0.661 | 0.671 (0.614–0.724) | 0.631 (0.566–0.694) | 0.889 / 0.277 | 0.189 / 0.034 |
| BiomedCLIP | HBV | 0.507 (0.444–0.566) | 0.664 | 0.680 (0.623–0.734) | 0.634 (0.571–0.696) | 0.905 / 0.248 | 0.186 / 0.026 |
| BiomedCLIP | RGB-mapped | 0.517 (0.461–0.574) | 0.676 | 0.652 (0.596–0.708) | 0.612 (0.548–0.675) | 0.873 / 0.211 | 0.193 / 0.036 |

**Reference baselines** (same 444 patients; `scripts/reference_analyses.py`):

| Reference | Test AUROC | Biopsy-verified AUROC (n = 304) |
|---|---|---|
| AI gland volume alone (smaller = higher risk; direction fixed on development data) | 0.688 (0.638–0.743) | 0.639 (0.573–0.702) |
| Highest radiologist PI-RADS (**not** image-only; needs a radiologist read) | 0.870 (0.838–0.900) | 0.776 (0.724–0.822) |
| E1 3D CNN, protocol v1, single seed (range of 4 inputs) | 0.685–0.725 | 0.618–0.703 |

**Probe vs gland volume (DeLong).**
- No probe differs significantly from gland volume alone: ΔAUROC −0.051 to
  +0.020, all p ≥ 0.08.
- Probe scores correlate with small gland size (Spearman 0.33–0.71). The
  strongest correlations are for the T2W probes (0.68 and 0.71).

## 3. Prompt sensitivity

Per-pair AUROC on the development pool (mean aggregation):

| Model / input | Pair 1 | Pair 2 | Pair 3 | Pair 4 | Pair 5 |
|---|---|---|---|---|---|
| OpenCLIP T2W | 0.593 | 0.567 | 0.472 | 0.504 | 0.443 |
| OpenCLIP ADC | 0.495 | 0.481 | 0.518 | 0.491 | 0.478 |
| OpenCLIP HBV | 0.453 | 0.481 | 0.495 | 0.481 | 0.520 |
| OpenCLIP RGB | 0.531 | 0.532 | 0.533 | 0.504 | 0.474 |
| BiomedCLIP T2W | 0.426 | 0.422 | 0.431 | 0.479 | 0.472 |
| BiomedCLIP ADC | 0.462 | 0.479 | 0.483 | 0.505 | 0.526 |
| BiomedCLIP HBV | 0.505 | 0.548 | 0.519 | 0.548 | 0.590 |
| BiomedCLIP RGB | 0.502 | 0.518 | 0.532 | 0.552 | 0.556 |

**What the pairs are.**
1. "clinically significant prostate cancer" / "without …"
2. "suspicious lesion" / "no suspicious lesion"
3. "prostate cancer on MRI" / "normal prostate on MRI"
4. "axial slice … with a tumor" / "… healthy prostate"
5. "malignant lesion" / "benign prostate gland"

**How to read it.**
- Individual pairs range from 0.42 to 0.59 on development data. No pair and
  no ensemble is reliably above chance.
- BiomedCLIP T2W zero-shot is **below** chance on test: 0.423, with a 95% CI
  of 0.367–0.479.
- So its "cancer" prompts point slightly toward *non*-csPCa images. One
  possibility, not tested: they align with features of large glands.

## 4. Sequence-concept alignment (descriptive)

**Measure.** For each exam (development pool plus test), the share whose
image embedding is most similar to each sequence prompt:

| Model | Input T2W → "T2W" | Input ADC → "ADC" | Input HBV → "DWI" (correct) / "ADC" |
|---|---|---|---|
| OpenCLIP | 0.28 (0.72 picked "DWI") | 0.00 (1.00 picked "DWI") | 1.00 / 0.00 |
| BiomedCLIP | **0.998** | **0.997** | 0.10 / 0.90 |

**How to read it.**
- BiomedCLIP distinguishes T2W from diffusion images and recognizes ADC maps,
  but calls high-b DWI "ADC" 90% of the time.
- OpenCLIP's "DWI" answer for every HBV input is uninformative, because it
  also gives that answer for ADC and most T2W inputs.
- **Recognizing a sequence is not evidence of understanding prostate
  pathology.**

## 5. Interpretation

**Observed.**
1. Zero-shot csPCa classification with general-domain and biomedical 2D CLIP
   models is at chance level on PI-CAI, for every input strategy and every
   prompt pair.
2. Linear probes on frozen 2D CLIP embeddings reach test AUROC 0.64–0.71.
   That is similar to a supervised 3D CNN trained from scratch (0.69–0.73 in
   v1) and to AI gland volume alone (0.69).
3. The probe scores correlate with gland size. All models lose 0.02–0.07
   AUROC on the biopsy-verified subset.

**Supported conclusions.**
- These CLIP models carry no usable zero-shot csPCa knowledge in this setting.
- Their frozen features support a linear classifier, but at this level of
  performance a large part of the signal can be explained by coarse anatomy
  (gland size) and possibly by the MRI-based negative labels.
- **They should not be described as "understanding prostate MRI".**

**Not established.**
- Whether better slice aggregation, higher-resolution input (0.5 mm instead
  of 1 mm) or lesion-level localization would change this. Those choices were
  frozen and not tuned.
- Whether results transfer to the external cohort. It has not been
  evaluated.

**Limitations.**
- 2D slices from a 1 mm cache: T2W downsampled from 0.5 mm, DWI upsampled from
  2 mm native resolution.
- Mean pooling over slices dilutes small lesions.
- The test cohort had been observed before (checkpoint 1).
- For T2W, the probe C sat at the edge of the grid (0.001).
- One probe seed; probes are convex, so seed variation is small.

## 6. Prostate-specific encoders (3C): status

| Model | Overlap with our data | Status | What is needed |
|---|---|---|---|
| ProViCNet (MIT, public HF weights) | not trained on PI-CAI or UCLA; the authors previously evaluated it on both | not run | approval to run the authors' code, including a `torch.hub` DINOv2 download that executes remote code, and to load pickle weights (`weights_only=True` first) |
| ProFound (code Apache-2.0; **weights: no licence stated**) | **PI-CAI confirmed in pretraining**; UCLA unknown | not run | licence clarification from the authors; even if run, its PI-CAI results cannot be called held-out |
| Triad | PI-CAI and UCLA both confirmed in pretraining | excluded from independent comparisons | none (not planned) |
