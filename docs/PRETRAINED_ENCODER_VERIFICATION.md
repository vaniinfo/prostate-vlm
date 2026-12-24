# Pretrained encoder verification: ProViCNet and ProFound (plus Triad overlap check)

**Purpose.** Before we use either model as a baseline or image encoder, check our
Phase 1 claims about ProViCNet and ProFound against primary sources. The claims
are in `docs/MODEL_COMPARISON.md` §4, `docs/evidence/models.json` and
`docs/LITERATURE_REVIEW.md`. Above all, find out whether either model has already
seen our development data (PI-CAI public) or our external test data (TCIA
Prostate-MRI-US-Biopsy, UCLA).

**Date checked:** 2026-12-21.

**What was done:** We read papers, READMEs, config files, source code (read as
text only, never run), Hugging Face API metadata and file listings.

**What was not done:** We did not download any model weights, accept any licence
or terms, log in anywhere, or run any third-party code. One exception, described
in §2.6: we sent HTTP header requests to the ProFound SharePoint links and fetched
one folder page to see whether they require a login. No files were downloaded
from them.

**Evidence labels used in this document**

| Label | Meaning |
|---|---|
| **verified (primary)** | We opened the paper, repository file or model-card/API record ourselves and the statement is there. |
| **secondary** | Taken from a search snippet, third-party page or our own earlier notes. Not re-checked against the primary source. |
| **not found** | We looked in the primary sources listed and the information is not there. |
| **inferred** | Our own reasoning from verified facts. Not stated by the authors. |
| **estimate** | Our own back-of-envelope number, not measured. |

---

## 0. Phase 1 claims vs what we found

| Phase 1 claim (MODEL_COMPARISON §4 / models.json / LITERATURE_REVIEW) | Finding | Status |
|---|---|---|
| ProViCNet: "2D 448, **9 slices as channels**" | **Wrong for MRI.** The paper and the MRI code use **3 consecutive axial slices** as the 3 input channels, resized to 448×448. The "default: 9" in the README is the TRUS (ultrasound) setting. `inference_TRUS.py` defaults `--nChannel` to 9 and uses a `ChannelReducer` (9 → 3). `inference_mpMRI.py` defaults to 3, and the MRI model class (`ProViCNet_contrastive`) uses the standard 3-channel DINOv2 patch embedding. | **Contradicts Phase 1.** verified (primary) [P1][P4][P5][P6] |
| ProViCNet: "separate T2W/ADC/DWI/fusion" | Correct. Four MRI checkpoints are released: `T2_best.pth`, `ADC_best.pth`, `DWI_best.pth` and `mpMRI_Fusion_best.pth`. A `TRUS_best.pth` is also released. | verified (primary) [P3][P5] |
| ProViCNet: "prostate mpMRI, **4,401 patients**" (read as training data) | **Misleading.** 4,401 is the total across all six cohorts, including the **external test** cohorts (PI-CAI 1,473, UCLA 760, UCSD 292). The model was **trained on the Stanford development set only**: 1,404 patients, split 80:20 into train and internal validation, so about 1,123 patients for training (inferred). | **Corrects Phase 1.** verified (primary) [P1][P2] |
| ProViCNet: "peer-reviewed npj Digit Med 2026" | Correct, but the published title is different from the preprint: *Enhancing foundation model transfer for prostate cancer detection with patch-level contrastive learning*, npj Digit Med **9**, 693 (2026). `models.json` still says "preprint; journal in press (unverified)". | verified (primary) [P1] |
| ProViCNet: "MIT" | Correct for the code (GitHub LICENSE, SPDX MIT). The Hugging Face weights carry the `license:mit` tag in the card metadata. The card has no separate licence text. | verified (primary) [P3][P4][P7] |
| ProViCNet: "HF `pimed/ProViCNet`" | Correct. The repository is public and **not gated** (`"gated": false`). | verified (primary) [P3] |
| ProFound: "3D" | Correct. 3D masked autoencoders: ProFound-ViT (ViT-B MAE) and ProFound-Conv (ConvNeXtV2, FCMAE-style). | verified (primary) [F1][F3] |
| ProFound: "~5,000 patients SSL" | Correct: 5,000 patients and 8,893 pre-training triplets. The abstract says "over 22,000 unique 3D MRI volumes". The two counts are not reconciled in the text. | verified (primary) [F1] |
| ProFound: "preprint" | Correct. arXiv 2603.03961 v1 (4 Mar 2026), no journal reference listed. | verified (primary) [F1] |
| ProFound: "Apache-2.0" | **Code only.** The GitHub LICENSE is Apache-2.0. **No licence is stated for the weights** in the README or the paper. | **Qualifies Phase 1.** verified (primary) [F2] |
| ProFound: "ProFound-alpha (SharePoint link)" | Correct. A UCL SharePoint/OneDrive "anyone with the link" folder. It opens as an anonymous guest (HTTP 200, `isAnonymousGuestUser: true`, no login redirect). We could not see filenames or sizes without JavaScript. | verified (primary) for the link; filenames **not found** [F2][F5] |
| ProFound has no record in `docs/evidence/models.json` | It should be added. | observation |
| `EXTERNAL_DATASET_VERIFICATION.md` says ProFound used "PI-CAI, PROSTATEx and private trial data" | **PROSTATEx is not named** in the ProFound paper. The paper names "the PICAI challenge dataset" (1,500 patients) and "the Cancer Imaging Archive (TCIA) dataset" (863 patients, collections **not named**). | **Corrects our notes.** verified (primary) [F1] |
| `EXTERNAL_DATASET_VERIFICATION.md`: ProViCNet used UCLA as "External validation (C4: 1,154 scans / 760 patients), not training" | Confirmed, with one addition. The paper's **PSA + AI logistic-regression model** (not the released network) was fitted and evaluated on C1, C3 (PI-CAI) and C4 (UCLA). See §1.9. | verified (primary) [P1] |

---

## 1. ProViCNet (Stanford PIMed)

### 1.1 Publication

| Item | Value | Source | Status |
|---|---|---|---|
| Published title | *Enhancing foundation model transfer for prostate cancer detection with patch-level contrastive learning* | [P1] | verified (primary) |
| Authors | Jeong Hoon Lee, Cynthia Xinran Li, Hassan Jahanandish, Indrani Bhattacharya, Sulaiman Vesal, Yuze Song, Lichun Zhang, Shengtian Sang, Moon Hyung Choi, Simon John Christoph Soerensen, Steve Ran Zhou, Elijah Richard Sommer, Tyler M. Seibert, Richard Fan, Pejman Ghanouni, Geoffrey A. Sonn, Mirabela Rusu | [P1] | verified (primary) |
| Venue | npj Digital Medicine 9, article 693 (2026). Received 4 Jul 2025, accepted 21 May 2026. DOI 10.1038/s41746-026-02831-y. Peer-reviewed. Article licence CC BY-NC-ND 4.0. | [P1] | verified (primary) |
| Preprint | arXiv 2502.00366 v1 (1 Feb 2025) and v2 (4 Feb 2025), titled *Prostate-Specific Foundation Models for Enhanced Detection of Clinically Significant Cancer*. The preprint also covers a TRUS model. The published article does not present a TRUS model. | [P2] | verified (primary) |
| Repo BibTeX | Placeholder ("author={Your Name}", 2024). Do not copy it. Cite the npj article. | [P4] | verified (primary) |

### 1.2 Architecture

| Item | Value | Source | Status |
|---|---|---|---|
| Backbone | DINOv2 ViT-S/14 with registers (`dinov2_vits14_reg`, 384-dimensional tokens). It is loaded with `torch.hub.load('facebookresearch/dinov2', ...)` when the model is built, then overwritten by the ProViCNet checkpoint (`strict=True`). | `ProViCNet.py`, `vit_config.py`, `inference_mpMRI.py` [P5] | verified (primary) |
| Dimensionality | **2.5D.** Each input is 3 consecutive axial slices stacked as 3 channels, at 448×448 → a 32×32 grid of 384-dimensional patch tokens per slice. | Paper Methods [P1][P2]; `GetModel` asserts `img_size == 448` [P5] | verified (primary) |
| Slice-position tokens | Two extra tokens built from (slice index *j*, number of slices *N*) through `nn.Linear(1, 384)`. In the code, *N* is the length of the slice stack fed to the model. | `collate_prostate_position_CS`, `prepare_tokens_with_axispos` [P5] | verified (primary) |
| Sequence handling | **Separate network per sequence** (T2W, ADC, DWI). Each has its own backbone and its own convolutional segmentation head (4 classes: background, normal gland, indolent cancer, csPCa). A separate **fusion module** (`FusionModalities`) combines the three sequences' patch tokens into one map. | [P1][P5] | verified (primary) |
| Extra head in checkpoint | Each sequence checkpoint also includes a DINO-style contrastive projection head (384 → 2048 → 2048 → 256 → 65,536). This explains the ~180 MB file size (inferred: about 44 M parameters in fp32). | `ContrastiveLearning_Head` [P5]; file sizes [P3] | inferred |
| Training | Fine-tuned end to end. Backbone LR is 10% of the base rate (2×10⁻⁴), Adam, batch of 32 three-slice stacks, about 100 epochs. Loss = segmentation + patch-contrastive. The text says 9:1; the published equation says α = 0.05. | [P1][P2] | verified (primary) |

### 1.3 Tasks and released heads

- **Native task:** pixel-wise segmentation and probability maps for csPCa,
  indolent cancer and normal gland, per sequence plus fused. Verified (primary)
  [P1][P5].
- **Released heads:** all four MRI segmentation heads (T2, ADC, DWI, fusion) and a
  TRUS model. Verified (primary) [P3][P5].
- **No released patient-level classifier.** In the published paper, the
  patient-level result uses "lesion-specific maximum predicted values". The
  region score is the 90th percentile of predictions within each sextant. The
  exact patient-level aggregation is not fully specified. Verified (primary)
  [P1][P2].
- `inference_mpMRI.py` saves softmax channel 2 **after** `merge_cancer`, which
  adds indolent and csPCa together, unless `--only_csPCa` is set. For a csPCa
  (ISUP ≥ 2) endpoint we must use the csPCa channel (`only_csPCa=True`, or raw
  softmax index 3). Verified (primary) [P5].

### 1.4 Sequences

T2W, ADC and DWI. The paper says DWI is "the highest-b-value DWI" (b = 800, 1200
and 1400 across cohorts). Each sequence has its own encoder. A multi-sequence
result is only available through the released fusion module. Verified (primary)
[P1][P2][P5].

### 1.5 Required preprocessing (as documented)

| Step | Paper [P1][P2] | Released code [P5] |
|---|---|---|
| Reference grid | "T2-weighted MRI sequences served as the reference for spatial normalization" | Images, gland and lesion masks must already share a grid. The code copies origin and direction from the image onto the masks. |
| Spacing | "resampled to … 3.0 × 0.5 × 0.5 mm" | Not done in code (done offline) |
| Crop | "center-cropped to 256 × 256 pixels in the axial plane" (no z crop mentioned) | Not done in code. Each slice is resized to 448×448 (albumentations `Resize`, default bilinear). |
| Normalisation | "mean and standard deviation calculated from prostate-specific regions" | `image/255`, then z-score using mean and SD **inside the gland mask** (`normalizeImage`). **A prostate mask is required at inference.** |
| Slices | "three consecutive axial slices" | Every slice becomes the centre of a 3-slice stack (edges are shifted inward). Position token = (index, total number of slices). |
| Registration method | Not stated (**not found**) | Not in code |
| Gland mask source | Not stated (**not found**). Training used radiologist annotations. | Supplied by the user |
| Orientation | Not stated (**not found**) | SimpleITK array order (z, y, x). No reorientation. |

**Compatibility with our pipeline (inferred).**

- Our T2W-reference grid at 0.5×0.5×3.0 mm with a 256×256 axial crop matches the
  paper's grid and crop size.
- Our crop is centred on the AI gland mask, not on the image centre. This is a
  small, documentable difference.
- Our 24-slice z crop changes the (index, total) position tokens compared with
  whole-volume input.
- Our `[3,24,128,128]` 1×1×3 mm cache is **not** compatible (wrong in-plane
  resolution).
- Gland z-scoring removes any linear rescaling. Our [0,1] percentile or fixed-range
  scaling differs only where values were clipped. Even so, start from the
  unclipped resampled volumes.

### 1.6 Checkpoint availability

| Item | Value | Source | Status |
|---|---|---|---|
| Location | https://huggingface.co/pimed/ProViCNet. Code downloads it through `hf_hub_download`. | [P3][P5] | verified (primary) |
| Files (bytes) | `T2_best.pth` 179,832,263; `ADC_best.pth` 179,832,469; `DWI_best.pth` 179,832,469; `mpMRI_Fusion_best.pth` 7,119,499; `TRUS_best.pth` 179,810,165 | HF tree API [P3] | verified (primary) |
| Gated / private | `"gated": false`, `"private": false`. No form or login needed. | HF API [P3] | verified (primary) |
| Commit | sha `f9702f7…`, last modified 2025-02-10. This is before the paper was accepted (May 2026). **Whether these are exactly the published model's weights is not stated** (**not found**). The paper says example data and weights "sufficient to reproduce our main findings" are in the repo. | [P3][P1] | verified (primary) for dates |
| Format | PyTorch pickle `.pth` state dicts, loaded with `torch.load` (default `weights_only=False` in torch 2.0). | [P5] | verified (primary) |
| Loader code | Yes: `inference_mpMRI.py`, `GetModel`, `FusionModalities`, `load_partial_weights`. | [P5] | verified (primary) |
| Extra download at build time | `torch.hub.load('facebookresearch/dinov2', 'dinov2_vits14_reg')` fetches and **executes** DINOv2 code from GitHub and downloads DINOv2 weights. | [P5] | verified (primary) |

### 1.7 Licence

| Component | Licence | Where stated | Status |
|---|---|---|---|
| Code | MIT | `LICENSE` in https://github.com/pimed/ProViCNet (GitHub API SPDX `MIT`); README "License" section; paper Code availability: "released under the MIT license" | verified (primary) [P4][P1] |
| Weights | MIT (metadata tag only) | HF card YAML `license: mit`, tag `license:mit`. No separate weights licence text. | verified (primary) [P3][P7] |
| DINOv2 dependency | Apache-2.0 (upstream) | Not re-checked in this audit | secondary |

### 1.8 Training and evaluation data (patients)

| Cohort | Role | Patients (scans) | Source |
|---|---|---|---|
| D: Stanford development set | **Training (80%) + internal validation (20%)**. Model selection by internal-validation AUROC. | 1,404 (1,404) | [P1][P2] |
| C1: Stanford, biopsy-confirmed | Internal test | 352 (352) | [P1][P2] |
| C2: Stanford, radical prostatectomy | Internal test | 120 (120) | [P1][P2] |
| C3: **PI-CAI** (public) | **External validation only** (for the network) | 1,473 (1,497) | [P1][P2] |
| C4: **UCLA** (TCIA Prostate-MRI-US-Biopsy, ref. 27, DOI 10.7937/TCIA.2020.A61IOC1A) | **External validation only** (for the network) | 760 (1,154) | [P1][P2] |
| C5: UCSD | External validation | 292 (292) | [P1][P2] |
| **Total** | | **4,401** | [P1][P2] |

All rows verified (primary). Upstream initialisation is DINOv2 (natural images).
The DINOv2 pre-training data were not re-checked in this audit.

### 1.9 Overlap with PI-CAI

**Classification: EXCLUDED from network training (author-stated). The model was
previously evaluated on PI-CAI.**

- *"The development dataset (1,404 scans from 1404 patients) was randomly split
  into training (80%) and internal validation (20%) sets."* [P2] (Methods)
- *"For external validation, we used two public datasets … the Prostate Imaging:
  Cancer AI (PI-CAI) challenge dataset (C3, 1,497 scans from 1,473 patients)"* [P2]
- *"The PI-CAI (C3) and UCLA (C4) datasets used for external validation are
  publicly available"* [P1][P2] (Data availability)
- 1,497 scans and 1,473 patients is almost the whole PI-CAI **public training
  set** (1,500 / 1,476). Hidden PI-CAI data: **not found**, and none is implied
  (inferred).
- **Caveats:**
  1. We cannot check the authors' statement independently.
  2. The paper's **PSA + AI stacking model** (a logistic regression, not
     released) was *"trained and evaluated on 2698 patients … from cohorts C1
     (n = 259 …), C3 (n = 1456 …), and C4 (n = 983 …)"* [P1]. This does not
     affect the released network weights, but it means the authors fitted
     something on PI-CAI and UCLA.
  3. The released data generator has a PI-CAI-specific branch (`if 'PICAI' in
     self.imageFileName[idx] … cancer[cancer == 1] = 2`) [P5]. This shows that
     PI-CAI files went through the shared train/eval data generator. It does
     **not** prove training on PI-CAI, because the same generator is used for
     inference. The repository ships one PI-CAI case as a visualization sample
     (folder `visualization_ProViCNet/`) [P5]. *Checked locally 2026-12-22:* that
     case is in our **development** data (research validation, so in the CV
     pool), not in the research test cohort. Being a public sample image, it
     does not change the overlap classification. We do not record case
     identifiers in this repository.

*Update 2026-12-24:* the classification above is downgraded to **UNKNOWN
(conflicting evidence)** for PI-CAI and UCLA. The released code has an unused
`read_data.prep_for_training()` that combines Stanford + PI-CAI + UCLA training
splits, and the released checkpoints carry internal names `…_All_…` /
`AllDatasetPosToken_Fusion_04_…`. See
[PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md) §5. We are waiting for the
authors to clarify.

### 1.10 Overlap with TCIA Prostate-MRI-US-Biopsy (UCLA)

**Classification: EXCLUDED from MRI network training (author-stated). The model
was previously evaluated on UCLA.**

- *"the UCLA prostate cancer dataset (C4, 1,154 scans from 760 patients)"*, cited
  as Natarajan et al., *Prostate-MRI-US-Biopsy*, DOI 10.7937/TCIA.2020.A61IOC1A
  [P1][P2].
- The preprint says TRUS imaging was available for "the training dataset, C1,
  and C4" [P2]. The repo's TRUS sample case is from this TCIA collection [P4].
  This concerns the **TRUS** model only. We will not use it.
- The UCLA cohort they evaluated (760 patients / 1,154 scans) is not the same set
  as our 842 patients / 1,037 exams. How much the two overlap is unknown; very
  likely most of them (inferred).

### 1.11 Other public prostate datasets

PROSTATEx, Prostate158, QIN-Prostate, MSD-Prostate, PROSTATE-MRI,
PROSTATE-DIAGNOSIS and fastMRI-Prostate are **not mentioned** in the paper's
cohort list. Training is described as Stanford D only, so these are **EXCLUDED**
(author-stated) [P1][P2]. PROSTATEx cases are part of PI-CAI public, so they are
covered by §1.9.

### 1.12 Supported uses and recommended evaluation interface

| Use | Supported by released code/weights? | Notes |
|---|---|---|
| Native per-sequence csPCa maps (T2 / ADC / DWI) | **Yes** | Softmax class 3 (csPCa) |
| Native multi-sequence (fusion) map | **Yes** | Needs all three sequences on the T2 grid plus a gland mask |
| Frozen embeddings | **Yes** | `getPatchTokens` → 1,024 × 384 patch tokens per slice; CLS and register tokens via `forward_features_pos` |
| Linear probing | **Possible (our code)** | Not provided by the authors |
| Patient-level native score | **No released aggregator** | Must be specified by us, in advance |

**Recommended interface: native zero-training evaluation first.**

1. Re-derive inputs from the resampled 0.5×0.5×3.0 mm T2-grid volumes, not from
   the 128² cache.
   - Crop 256×256 axially.
   - Z-score each sequence within our AI gland mask.
   - Resize each slice to 448.
   - Use 3-slice stacks with (index, N) position tokens.
   - Use HBV as "DWI".
2. Take the csPCa probability (class 3). Prespecify the patient score as the
   **maximum** csPCa probability within the dilated gland mask. Use the 90th
   percentile as a prespecified sensitivity variant.
   - Report T2, ADC, DWI and fusion separately.
   - Choose any threshold only inside our development cross-validation.
3. As a secondary analysis: freeze the encoder, take the patch tokens, pool them
   within the gland (mean and max), and fit a logistic-regression probe inside
   our development cross-validation folds.

Do **not** feed the 128² cache. Do not treat ProViCNet as a 9-channel or
whole-volume 3D model.

Because PI-CAI and UCLA were the authors' **published external test cohorts**,
ProViCNet results on our data are a re-evaluation on data its authors have
already reported on. They are not a fully independent test. Our data are not
leakage into the weights.

### 1.13 RTX 3090 (24 GB) feasibility

- **Not reported.** The paper only says training used "eight NVIDIA A100 GPUs,
  each with 48 GB of memory", quoted as written [P2]. A100s ship with 40 or
  80 GB, so this may be a typo.
- **Estimate:** each sequence model is about 44 M parameters (≈ 180 MB fp32).
  Three models plus fusion is about 0.55 GB of weights. Inference with
  `small_batchsize = 16` stacks of 3×448×448 (1,031 tokens) should need about
  **2–4 GB** of GPU memory.
- Frozen-feature extraction on 24 GB is comfortable. Full fine-tuning of one
  ViT-S at batch 32 should also fit (estimate).

---

## 2. ProFound (UCL, Hu lab)

### 2.1 Publication

| Item | Value | Source | Status |
|---|---|---|---|
| Title | *ProFound: A moderate-sized vision foundation model for multi-task prostate imaging* | [F1] | verified (primary) |
| Authors | Yipei Wang, Yinsong Xu, Weixi Yi, Shaheer Ullah Saeed, Natasha Thorley, Alexander Ng, Yukun Zhou, Wen Yan, Dean Barratt, Shonit Punwani, Veeru Kasivisvanathan, Mark Emberton, Daniel C. Alexander, Yipeng Hu | [F1] | verified (primary) |
| Venue | arXiv 2603.03961 (cs.CV), v1 4 Mar 2026. **Preprint** (no journal reference). | [F1] | verified (primary) |

### 2.2 Architecture

| Item | Value | Source | Status |
|---|---|---|---|
| Variants | **ProFound-ViT:** ViT-B 3D MAE, mask ratio 0.75. **ProFound-Conv:** "a fully convolutional 3D MAE based on ConvNeXtV2", sparse convolutions, mask ratio 0.6. | [F1] | verified (primary) |
| Released encoder in code | `convnextv2_tiny(in_chans=3)`: 3D ConvNeXtV2-Tiny, depths [3,3,9,3], dims [96,192,384,768], stem `Conv3d(k=4, s=4)`. Global average pooling + LayerNorm gives a **768-dimensional** embedding. | `models/build_classification.py`, `models/convnextv2.py` (demo branch) [F3] | verified (primary) |
| Which variant is "ProFound-alpha" | **not found.** The README does not say. The demo code only builds the Conv variant (`profound_conv`), so alpha is probably ProFound-Conv (inferred). | [F2][F3] | not found / inferred |
| Dimensionality | 3D. Demo input/crop `(64,224,224)` (D,H,W). The parser default is `(64,256,256)`. | demo scripts [F3] | verified (primary) |
| Sequence handling | **One shared encoder.** T2W, high-b DWI and ADC are stacked as **3 channels**, in the order `[t2w, dwi/highb, adc]` in code. For anatomy segmentation the other two channels are zeroed. | [F1][F3] | verified (primary) |
| Parameters | Paper Table 2 lists "updated parameters" of 29.5 M (Conv, classification) and 123.0 M (ViT, classification). ConvNeXtV2-T has about 28 M (secondary). | [F1] | verified (primary) for table |

### 2.3 Tasks and released heads

- **Intended:** an SSL encoder, fine-tuned for 11 downstream tasks: cancer
  detection, Gleason grading, lesion localisation, gland volume, and zonal and
  structure segmentation. Verified (primary) [F1].
- **Released (demo branch):** three fine-tuned demo checkpoints in a second
  SharePoint folder: `checkpoint/classification.pth.tar`,
  `lesion_segmentation.pth.tar` and `anatomy_segmentation.pth.tar`, as
  referenced by the run scripts [F3]. Folder contents were not seen.
- The **classification demo** is a **4-class PI-RADS (2–5) "risk" classifier**:
  `label = pirads − 2`, `num_classes = 4`, dataset `RiskSet`, which per the paper
  is presumably ReIMAGINE Risk (inferred). **It is not a csPCa/ISUP classifier.**
  Verified (primary) [F3].

### 2.4 Sequences

T2W, high-b DWI and ADC, all required as a 3-channel stack. There are no separate
per-sequence encoders. Single-sequence use is possible only by zeroing channels,
which the authors do for anatomy segmentation [F1]. For a single-sequence csPCa
evaluation this would be out of distribution (inferred).

### 2.5 Required preprocessing

| Step | Paper [F1] | Released code [F3] |
|---|---|---|
| Spacing | "resampled to an isotropic spatial resolution of 1mm×1mm×1mm" | Done offline. `RiskSet` stores `self.spacing = (0.5, 0.5, 1.0)`, but this is never applied (inconsistent with the paper). |
| Alignment | "spatially aligned across modalities" (method **not found**) | Done offline |
| Orientation | **not found** | NIfTI array transposed `[2,1,0]` to D,H,W. No `Orientationd`. |
| Crop | **not found** in paper | `CenterSpatialCropd(64,224,224)` + `SpatialPadd` at evaluation. Training uses a (80,300,300) centre crop, then random crops. |
| Intensity | "intensity-normalised to a consistent range" (range **not found**) | `NormalizeIntensityd(nonzero=True, channel_wise=True)`: per-channel z-score over non-zero voxels |
| b-value | **not found** | — |

**Compatibility with our pipeline (inferred).**

- Our 3 mm-slice, 0.5 mm in-plane, gland-centred 128 mm field of view does not
  match ProFound's 1 mm isotropic, 224 mm field of view.
- We would need to resample to 1 mm isotropic (this upsamples z from 3 mm) and
  crop 64×224×224 around the gland.
- Our percentile [0,1] scaling must be replaced by a non-zero per-channel
  z-score.

### 2.6 Checkpoint availability

| Item | Value | Source | Status |
|---|---|---|---|
| Pre-trained encoder (ProFound-alpha) | UCL SharePoint folder `…/ProFound/public_shared/repo_linked/pretrained/alpha` (README link "Download pre-trained weights") | [F2][F5] | verified (primary) |
| Demo fine-tuned weights + example images | UCL SharePoint folder `…/Open-source/ProFound` | [F2][F5] | verified (primary) |
| Access | Header check: 302 → `onedrive.aspx … &ga=1`, then HTTP 200, page reports `"isAnonymousGuestUser":true`. **No login was requested.** We did not open any file and did not accept any terms. | [F5] | verified (primary), header-level only |
| Filenames / sizes | **not found** (folder listing needs JavaScript) | — | not found |
| Hugging Face | Only a Gradio Space (`wxyi088/ProFound`, not gated, no licence field). **No HF model repository.** | [F4] | verified (primary) |
| Loader code | Yes, for the Conv variant: `build_model` with `--pretrain <path>`, `remap_checkpoint_keys`. Training modes are `freeze`, `fintune` (sic) and `scratch`. | [F3] | verified (primary) |
| Persistence risk | A personal OneDrive link can be changed or revoked at any time. There is no version hash. | inferred | — |

### 2.7 Licence

| Component | Licence | Where stated | Status |
|---|---|---|---|
| Code | Apache-2.0 | `LICENSE` (both branches), GitHub API SPDX `Apache-2.0`, README badge | verified (primary) [F2] |
| Weights | **Not stated** | Not in the README, the paper or the SharePoint link text. "All model weights … are publicly available" [F1] is an availability statement, not a licence. | **not found** |

### 2.8 Pre-training and fine-tuning data

| Dataset | Role | Patients | Source |
|---|---|---|---|
| "PICAI challenge dataset" (public) | Pre-training (SSL) | 1,500 | [F1] §2.1 |
| "the Cancer Imaging Archive (TCIA) dataset" (public) | Pre-training (SSL) | 863 | [F1] §2.1 |
| ReIMAGINE Risk (private) | Pre-training | 491 | [F1] |
| Multi-institute dataset (private) | Pre-training | 2,146 | [F1] |
| **Total** | Pre-training | **5,000** patients / 8,893 triplets | [F1] |
| ReIMAGINE Risk | Downstream | 1,028 | [F1] |
| ReIMAGINE Screen | Downstream | 304 | [F1] |
| PROMIS | Downstream | 566 | [F1] |
| UCLH | Downstream | 695 | [F1] |
| Multi-centre pelvis MR | Downstream | 589 | [F1] |

Downstream splits are 7:1:2. Whether downstream test patients were excluded from
pre-training is **not found**. ReIMAGINE Risk appears in both lists [F1].

### 2.9 Overlap with PI-CAI

**Classification: CONFIRMED (self-supervised pre-training, image-level, no
labels).**

- The paper lists "two public datasets: the PICAI challenge dataset … and the
  Cancer Imaging Archive (TCIA) dataset", "comprising 1,500 and 863 patients
  respectively" [F1]. The HTML has a rendering artefact that duplicates the
  numbers ("1,5001,500").
- 1,500 matches the number of **public training-set exams** (1,500 exams /
  1,476 patients). The paper calls these datasets public. Use of hidden data:
  **not found** and not implied (inferred).
- **Consequence:** every PI-CAI image in our development **and** internal
  held-out test split was very probably seen by ProFound during pre-training.
  This does not leak labels. It does mean that ProFound results on our PI-CAI
  test split are not on images unseen by the encoder.

### 2.10 Overlap with TCIA Prostate-MRI-US-Biopsy (UCLA)

**Classification: UNKNOWN. Treat it as a material risk.**

- The paper says "the Cancer Imaging Archive (TCIA) dataset", 863 patients, and
  **names no collection** [F1].
- The citation it gives is reference [2]: "P. Choyke, B. Turkbey, M. Merino, and
  B. Wood (2025) The Cancer Imaging Archive. http://doi.org/10.7937/K9/TCIA.2016.6046GUDv".
  That DOI resolves to the TCIA **PROSTATE-MRI** collection, which has only
  **26 subjects** [F6]. So the citation cannot account for 863 patients, and the
  actual TCIA collections are undocumented.
- **Unverified hypothesis (ours):** 863 = 837 + 26. Here 837 is the number of
  Prostate-MRI-US-Biopsy subjects with DWI listed by Triad [T1], and 26 is
  PROSTATE-MRI. The other TCIA prostate collections with T2W + DWI + ADC are
  small (PROSTATEx 346 is also part of PI-CAI). Prostate-MRI-US-Biopsy is the
  only large TCIA bpMRI collection that would make 863 plausible.
- This is arithmetic, not evidence. The authors should be asked. Until they
  answer, ProFound **must not** be described as externally validated on our UCLA
  cohort.

### 2.11 Other public datasets

- **PROSTATE-MRI:** CONFIRMED by citation [F1][F6].
- **PROSTATEx:** CONFIRMED indirectly, because PROSTATEx cases are part of PI-CAI
  public. It is not named separately (inferred).
- **Prostate158, QIN-Prostate, MSD-Prostate, Prostate-Diagnosis:** UNKNOWN, since
  the TCIA collections are unnamed. Prostate158 and MSD are not on TCIA, so they
  are probably not included (inferred).

### 2.12 Supported uses and recommended evaluation interface

| Use | Supported? | Notes |
|---|---|---|
| Frozen embeddings | **Yes** | `forward_features` → 768-dimensional GAP embedding |
| Linear / MLP probe | **Yes** | `--train freeze` trains only the `Classifier` head (Linear-BN-ReLU-Linear) |
| Fine-tuning | **Yes** | `fintune` mode with layer-wise LR decay |
| Native csPCa prediction | **No** | No csPCa head is released. The demo head predicts PI-RADS 2–5, trained on private UK data. |
| Single-sequence | Only by zeroing channels | Out of distribution for classification |
| Multi-sequence | **Yes (native)** | 3-channel `[T2W, HBV, ADC]` |

**Recommended interface: frozen-encoder probe.**

1. Build a new input at 1 mm isotropic on the T2W grid: channels
   `[T2W, HBV, ADC]`, crop 64×224×224 (D,H,W) centred on the gland, then
   per-channel non-zero z-score.
2. Extract the 768-dimensional embedding. Fit an L2-regularised logistic
   regression (or the authors' MLP head with the encoder frozen) **inside our
   development cross-validation folds only**.
3. Do not use the PI-RADS demo head as a csPCa classifier. If it is shown at
   all, label it as an exploratory PI-RADS ≥ 4 proxy, and report it separately
   from ISUP ≥ 2 results.
4. Report ProFound results with the PI-CAI pre-training caveat. Do not report
   UCLA results as "external" until §2.10 is resolved.

### 2.13 RTX 3090 (24 GB) feasibility

- **Not reported.** The paper only says Conv was pre-trained on "4 A6000 GPUs for
  14 days" and ViT on "4 RTX8000 GPUs for 10 days" [F1]. The demo uses
  `batch_size 2`.
- **Estimate:**
  - ConvNeXtV2-T 3D has about 28–30 M parameters (≈ 0.12 GB fp32).
  - Frozen inference on 3×64×224×224 should need **under 4 GB** at batch 1–4
    with fp16/bf16 autocast.
  - Full fine-tuning at batch 2 is probably 10–20 GB (estimate). Feasible on
    24 GB with AMP and, if needed, gradient checkpointing.
  - ProFound-ViT (ViT-B 3D) would be heavier, but its weights do not appear to
    be released.

### 2.14 Status decision (2026-12-24): ProFound DEFERRED

**What we decided.** ProFound is **deferred**. It will not be prepared or
evaluated in Phase 3.

**Why.**
1. **No licence for the weights.** The code is Apache-2.0, but no licence is
   stated for the weights (§2.7, blocker B7).
2. **It was pre-trained on our data.** PI-CAI public is confirmed in its
   self-supervised pre-training (§2.9). That includes our development data and
   our research-test data. Overlap with UCLA is unknown (§2.10).

**Rules while it is deferred.**
- Do **not** download, load or run its weights. This covers the SharePoint
  folders in §2.6.
- ProFound stays in the literature review and the model comparison as a
  literature comparator only. We quote its published results with the
  pre-training caveat.
- If the authors clarify the weights licence (and ideally the TCIA-863
  collections), a **separate, overlap-aware evaluation** may be proposed for
  approval. Its PI-CAI results could never be called held-out from the
  encoder.

The prostate-specific encoder we are preparing instead is ProViCNet. See
[PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md) for its licence, code
review, pinned and verified weights, overlap re-assessment and the proposed
development-only experiment.

---

## 3. Triad (brief): pre-training overlap

Triad (*Triad: Vision Foundation Model for 3D Magnetic Resonance Imaging*, Wang,
Safari, Li, Chang, Qiu, Roper, Yu, Yang; arXiv 2502.14064 [T1]) lists the
following prostate datasets in its TriadMR-131K **pre-training** Table 1
(verified, primary). Columns are series / subjects / studies:

| Dataset | Series | Subjects | Studies |
|---|---|---|---|
| PI-CAI Challenge | 5,995 | 1,476 | 5,995 |
| Prostate-MRI-US-Biopsy | 1,994 | 837 | 1,184 |
| PROSTATEx | 17,313 | 346 | 351 |

PROSTATE-MRI, PROSTATE-DIAGNOSIS, fastMRI-Prostate and BIMCV-Prostate are also
listed. The paper states: *"We tried to avoid any overlap between the datasets
used in pre-training and all downstream evaluation sets."* This concerns their own
downstream sets (for example Prostate158 and MSD-Prostate), not ours.

**Both our development/test data (PI-CAI public) and our external cohort (UCLA)
are CONFIRMED in Triad's self-supervised pre-training.** Triad-initialised models
must not be described as externally validated on either.

The published Medical Image Analysis version (2026) was not re-opened in this
audit (secondary, from our Phase 1 notes).

---

## 4. Overlap classification

"Training" means the released weights were fitted on these images.
"Prior evaluation" means the authors reported results on them.

| Model | Dataset | Classification | Evidence (quoted) | URL |
|---|---|---|---|---|
| ProViCNet | PI-CAI public (our dev + internal test) | **EXCLUDED** from training (author-stated); **prior evaluation: yes** (C3) | "The development dataset (1,404 scans from 1404 patients) was randomly split into training (80%) and internal validation (20%)"; "external validation … (PI-CAI) challenge dataset (C3, 1,497 scans from 1,473 patients)"; the PSA-AI stacking model was fitted on "C3 (n = 1456 …)" | https://pmc.ncbi.nlm.nih.gov/articles/PMC13562539/ ; https://arxiv.org/abs/2502.00366 |
| ProViCNet | PI-CAI hidden / private | **EXCLUDED** (no mention; C3 described as public) | "The PI-CAI (C3) and UCLA (C4) datasets used for external validation are publicly available" | https://pmc.ncbi.nlm.nih.gov/articles/PMC13562539/ |
| ProViCNet | TCIA Prostate-MRI-US-Biopsy (UCLA) | **EXCLUDED** from MRI training (author-stated); **prior evaluation: yes** (C4). TRUS model: TRUS images from C4 were available; role unclear (not used by us). | "the UCLA prostate cancer dataset (C4, 1,154 scans from 760 patients)", ref. 27 = Prostate-MRI-US-Biopsy, DOI 10.7937/TCIA.2020.A61IOC1A | https://pmc.ncbi.nlm.nih.gov/articles/PMC13562539/ ; https://github.com/pimed/ProViCNet |
| ProViCNet | PROSTATEx / Prostate158 / QIN / MSD | **EXCLUDED** (not in cohort list; training = Stanford D only). PROSTATEx is inside PI-CAI (see above). | Cohort list D, C1–C5 only | https://arxiv.org/abs/2502.00366 |
| ProFound | PI-CAI public | **CONFIRMED** (SSL pre-training, image-level) | "two public datasets: the PICAI challenge dataset … comprising 1,500 and 863 patients respectively" | https://arxiv.org/html/2603.03961 |
| ProFound | PI-CAI hidden / private | **EXCLUDED / not indicated** (described as public) | same as above | https://arxiv.org/html/2603.03961 |
| ProFound | TCIA Prostate-MRI-US-Biopsy (UCLA) | **UNKNOWN (high risk)** | "the Cancer Imaging Archive (TCIA) dataset", 863 patients, collection not named; cited DOI = PROSTATE-MRI (26 subjects) | https://arxiv.org/html/2603.03961 ; https://www.cancerimagingarchive.net/collection/prostate-mri/ |
| ProFound | PROSTATE-MRI (TCIA) | **CONFIRMED** (by citation) | ref. [2] DOI 10.7937/K9/TCIA.2016.6046GUDv | https://arxiv.org/html/2603.03961 |
| ProFound | Prostate158 / QIN / MSD / Prostate-Diagnosis | **UNKNOWN** | TCIA collections not named | https://arxiv.org/html/2603.03961 |
| Triad | PI-CAI public | **CONFIRMED** (SSL pre-training) | Table 1: "PI-CAI Challenge 5,995 / 1,476 / 5,995" | https://arxiv.org/html/2502.14064 |
| Triad | TCIA Prostate-MRI-US-Biopsy (UCLA) | **CONFIRMED** (SSL pre-training) | Table 1: "Prostate-MRI-US-Biopsy 1,994 / 837 / 1,184" | https://arxiv.org/html/2502.14064 |
| Triad | PROSTATEx | **CONFIRMED** | Table 1: "PROSTATEx 17,313 / 346 / 351" | https://arxiv.org/html/2502.14064 |

### 4.1 What "prior evaluation" means for us

The ProViCNet authors trained the network on Stanford data only. They have
already reported its results on PI-CAI (C3) and UCLA (C4) [P1]. "Previously
evaluated" is therefore not the same as "fully independent".

- **Choices may have been made with these cohorts in view.** Once results on a
  cohort are seen, design choices may be influenced by them. That covers
  architecture, preprocessing, the 0.4 default threshold, which checkpoint was
  released, and how the patient-level score is reported. Nothing in the paper
  says this happened: model selection is described as internal-validation only.
  We cannot rule it out either.
- **Their PSA + AI model was fitted on these cohorts.** The authors' unreleased
  PSA + AI logistic model was fitted on C3 and C4. This does not affect the
  released network weights.
- **How we should describe the results.** ProViCNet results on our PI-CAI and
  UCLA cohorts should be called **"not trained on, but previously evaluated on
  by the model's authors"**. That is weaker evidence of generalisation than a
  cohort the authors never saw. It is still stronger than the pretraining
  overlap of ProFound (PI-CAI) and Triad (PI-CAI and UCLA).
- **Comparing with the published numbers.** Our numbers can differ from theirs
  because cohort selection, labels and patient-level aggregation differ. Report
  agreement or disagreement descriptively. Do not treat it as a replication.
- **The same problem applies to us.** Our own E1 test-set results have already
  been observed, so our 444-patient PI-CAI test split is also no longer
  untouched (Phase 3 instructions).

---

## 5. Recommended evaluation interface (summary)

| Model | Primary interface | Secondary | Do not |
|---|---|---|---|
| **ProViCNet** | **Native zero-training inference.** Per-sequence (T2, ADC, HBV-as-DWI) and fusion csPCa probability maps (class 3). Prespecified patient score = max csPCa probability within the gland. Input: 0.5×0.5×3 mm T2 grid, 256² crop, gland z-score, 448 resize, 3-slice stacks + position tokens. | Frozen patch tokens pooled within the gland → logistic probe trained only in our dev CV | Feed the 128² cache; treat as 9-channel; use the merged "any cancer" channel for an ISUP ≥ 2 endpoint; call PI-CAI/UCLA results "unseen" without the prior-evaluation caveat |
| **ProFound** | **Frozen encoder → 768-dimensional embedding → logistic / MLP probe**, trained only in our dev CV. Input: `[T2W, HBV, ADC]`, 1 mm isotropic, 64×224×224 gland-centred, non-zero per-channel z-score. | Fine-tuning (`fintune` mode) only if approved, as a separate experiment | Present the PI-RADS demo head as a csPCa classifier; call PI-CAI test results pre-training-clean; call UCLA results "external" until §2.10 is resolved |

---

## 6. Blockers

| # | Blocker | Model | Severity | What is needed |
|---|---|---|---|---|
| B1 | Weight download needs approval (project governance). About 0.73 GB for ProViCNet MRI + fusion. | ProViCNet | Process | Lead approval to download from HF (not gated, no form) |
| B2 | Building the model runs `torch.hub.load('facebookresearch/dinov2', …)`, which **downloads and executes** remote code and weights | ProViCNet | Process / security | Approval, or vendor DINOv2 (Apache-2.0) at a pinned commit and build the ViT locally before loading the state dict |
| B3 | `.pth` pickles loaded with `torch.load` (arbitrary-code risk) | Both | Security | Try `torch.load(..., weights_only=True)` in an isolated environment. Inspect keys before use. |
| B4 | Pinned old stack (torch 2.0.0+cu117, timm 1.0.3, numpy 1.24, albumentations 1.4.7) | ProViCNet | Engineering | A separate venv, or port the inference path to our stack |
| B5 | Gland mask required for normalisation and for the patient score | ProViCNet | Method | Use our existing AI gland mask. Document the mask-model dependency. |
| B6 | Weights on a personal UCL OneDrive "anyone with link" folder. Filenames, sizes and hashes not visible. May change or disappear. | ProFound | Availability / reproducibility | Approval to download. Record SHA-256 at download. Ask the authors for a versioned release. |
| B7 | **No weights licence stated** | ProFound | Licensing | Ask the authors, or treat the weights as "all rights reserved / research use only" until clarified. Do not redistribute. |
| B8 | Which architecture "ProFound-alpha" is (Conv vs ViT) is undocumented | ProFound | Engineering | Inspect checkpoint keys after an approved download, or ask the authors |
| B9 | TCIA pre-training collections undocumented (UCLA overlap UNKNOWN) | ProFound | Scientific validity of the external test | Email the authors / open a GitHub issue asking which TCIA collections make up the 863 patients |
| B10 | No csPCa head released. The patient-level aggregation is unspecified even in the ProViCNet paper. | Both | Method | Prespecify the aggregation and probe in `docs/EVALUATION_PROTOCOL.md` before running |
| B11 | Re-preprocessing needed (neither model can use our 128² cache). ProFound needs 1 mm isotropic. | Both | Compute / engineering | New derived caches (local, git-ignored) |
| B12 | Whether the HF ProViCNet weights (Feb 2025) equal the published model is not stated | ProViCNet | Reproducibility | Ask the authors, or document it as a limitation |

No access form, login or licence acceptance was found to be required for either
model's weights. Downloading still requires project approval.

---

## 7. Sources

**ProViCNet**

- [P1] Lee J.H. et al. *Enhancing foundation model transfer for prostate cancer detection with patch-level contrastive learning.* npj Digit Med 9, 693 (2026). https://www.nature.com/articles/s41746-026-02831-y ; full text https://pmc.ncbi.nlm.nih.gov/articles/PMC13562539/ (opened)
- [P2] arXiv 2502.00366 v2. https://arxiv.org/abs/2502.00366 ; PDF https://arxiv.org/pdf/2502.00366 (text extracted locally and read: Methods, Code/Data availability)
- [P3] Hugging Face model repo and API: https://huggingface.co/pimed/ProViCNet ; https://huggingface.co/api/models/pimed/ProViCNet ; https://huggingface.co/api/models/pimed/ProViCNet/tree/main
- [P4] GitHub README and LICENSE: https://github.com/pimed/ProViCNet (API: https://api.github.com/repos/pimed/ProViCNet, licence MIT, last push 2025-06-17)
- [P5] Source files read as text: `inference_mpMRI.py`, `inference_TRUS.py`, `configs/config_infer_MRI.yaml`, `configs/config_train_*.yaml`, `requirements.txt`, `ProViCNet/ModelArchitectures/Models.py`, `ProViCNet/ModelArchitectures/ProViCNet/ProViCNet.py`, `ProViCNet/ModelArchitectures/ProViCNet/vit_config.py`, `ProViCNet/util_functions/Prostate_DataGenerator.py`, `ProViCNet/util_functions/inference.py`, `ProViCNet/util_functions/train_functions.py`. Paths under https://github.com/pimed/ProViCNet/tree/main
- [P6] `inference_TRUS.py` `--nChannel` default 9: https://github.com/pimed/ProViCNet/blob/main/inference_TRUS.py
- [P7] HF card YAML `license: mit`: https://huggingface.co/pimed/ProViCNet/blob/main/README.md

**ProFound**

- [F1] Wang Y. et al. *ProFound: A moderate-sized vision foundation model for multi-task prostate imaging.* arXiv 2603.03961 v1 (2026). https://arxiv.org/abs/2603.03961 ; HTML https://arxiv.org/html/2603.03961 (§2.1 data, Table 2, hardware, availability)
- [F2] GitHub README and LICENSE: https://github.com/pipiwang/ProFound (API: licence Apache-2.0; branches `main`, `demo`)
- [F3] Demo-branch source read as text: `demo_run_classification.sh`, `demo_run_lesion_segmentation.sh`, `demo_pretrain.sh`, `demo_classfication.py`, `models/build_classification.py`, `models/classifier.py`, `models/convnextv2.py`, `dataset/dataset.py`, `dataset/dataset_cls.py`, `requirements.txt`. https://github.com/pipiwang/ProFound/tree/demo
- [F4] HF Space API: https://huggingface.co/api/spaces/wxyi088/ProFound
- [F5] SharePoint links from the README (header and anonymous page check only, no files opened): https://liveuclac-my.sharepoint.com/:f:/g/personal/rmapyhu_ucl_ac_uk/Et-apmeR2JRMsWRPV0VbQ40BZETdEUmWeq40ulwucYoW-A?e=T6y7F0 and https://liveuclac-my.sharepoint.com/:f:/g/personal/rmapyw0_ucl_ac_uk/ElyR-Bc7QqVAjhShIptm9K8BJsSb6QKKqJn0XolSEj0vgQ?e=MsrMCf
- [F6] TCIA PROSTATE-MRI collection (target of ProFound ref. [2] DOI): https://www.cancerimagingarchive.net/collection/prostate-mri/

**Triad**

- [T1] Wang S. et al. *Triad: Vision Foundation Model for 3D Magnetic Resonance Imaging.* arXiv 2502.14064, Table 1. https://arxiv.org/html/2502.14064

---

## 8. Follow-up edits

*Update 2026-12-21:* the first four items below have now been applied as dated
inline corrections:

- `MODEL_COMPARISON.md`, `LITERATURE_REVIEW.md` and
  `EXTERNAL_DATASET_VERIFICATION.md`: corrected in place.
- `docs/evidence/models.json`: ProViCNet and Triad updated, ProFound record
  added.
- `docs/evidence/models.csv`: regenerated with `scripts/build_evidence_tables.py`.

The local split check (last item) is still open.

Original suggestions:

- `docs/MODEL_COMPARISON.md` §4 ProViCNet row: change "9 slices as channels" to
  "3 consecutive slices as channels". Change "4,401 patients" to "trained on
  1,404 Stanford patients (80/20 train/val); 4,401 total incl. external tests".
- `docs/MODEL_COMPARISON.md` §4 ProFound row: change the licence to "code
  Apache-2.0; weights licence not stated". Add "pre-trained on PI-CAI public
  (1,500) + TCIA 863 (collections unnamed)".
- `docs/evidence/models.json`: update the ProViCNet peer-review status and title.
  Add a ProFound record.
- `docs/EXTERNAL_DATASET_VERIFICATION.md` §8 table: remove "PROSTATEx" from the
  ProFound row and add the UNKNOWN TCIA-863 note.
- Local check of the ProViCNet repository's sample PI-CAI case: done
  2026-12-22. It is in our development data, not in the research test cohort.
