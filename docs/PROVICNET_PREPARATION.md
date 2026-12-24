# ProViCNet preparation: licence, code review, pinned weights, overlap and a proposed development-only experiment

**Date:** 2026-12-24.

**Scope:** the checks the project lead set before any ProViCNet frozen-encoder
evaluation. This follows the earlier audit,
[PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md) §1, and
does not repeat it.

**What was done**
- Cloned the GitHub repository into a new directory outside the project
  repository (`D:\hari\_workarea_\vani\third_party\ProViCNet`).
- Read the model-definition, loading, data-generator and inference code as text.
- Queried the Hugging Face API anonymously, with no token.
- Downloaded the four MRI weight files at a pinned revision into a second new
  directory (`D:\hari\_workarea_\vani\third_party\ProViCNet_weights`) and
  checked their SHA-256 hashes.
- Ran a **static** scan of the pickle inside each weight file. This uses
  `pickletools.genops`, which lists the pickle's instructions without running
  them. Nothing was unpickled.
- Re-read the arXiv v2 paper (PDF text extracted locally).

**What was not done**
- No weights were loaded: no `torch.load`, no `pickle.load`.
- No ProViCNet or DINOv2 code was run.
- No `torch.hub` call was made.
- No GPU was used.
- No licence or terms were accepted.
- No login was used.
- No project data were sent anywhere.
- Nothing from `third_party/` was copied into this repository.

All Python that touched downloaded files ran with `python -I` (isolated mode),
from a scripts directory that is neither the download directory nor the clone.

---

## 0. Summary

| # | Check | Verdict | One-line reason |
|---|---|---|---|
| 1 | Licence covers code **and** weights | **PASS** | Code: MIT `LICENSE` file. Weights: the Hugging Face model card declares `license: mit` (API tag `license:mit`). The DINOv2 base is Apache-2.0 for code and weights. Caveat: the weights repository has no separate licence text, only the metadata declaration. |
| 2 | Source review and remote-code paths | **PASS, with required mitigations** | All network and pickle paths were found (§2.2). None is needed if we use a vendored DINOv2 at a pinned commit and `weights_only=True`. Nothing malicious was found. Several hygiene problems were found (§2.4), including **one that affects check 5**. |
| 3 | Pinned revisions and checksums | **PASS** | GitHub `1b016ac90e4eb57f34114b33914f21ff079894f9`; Hugging Face `f9702f7cdb95eb43e2edb1b90148f0c0358a7757`; LFS SHA-256 values recorded (§3). |
| 4 | Download and verify | **PASS** | All 4 weight files and the model card match the Hugging Face hashes and sizes. The static pickle scan found only the 4 standard PyTorch tensor-rebuild imports. |
| 5 | Training data and overlap with PI-CAI and UCLA | **BLOCKED (unresolved)** | The paper says the network was trained on Stanford data only. But the released code has an unused helper that combines **Stanford + PI-CAI + UCLA** training splits, and the released checkpoints carry internal names `…_All_…` and `AllDataset…_Fusion_04_…` that match it. PI-CAI and UCLA are therefore **UNKNOWN**, not "excluded", until the authors clarify. |
| 6 | Preprocessing and input requirements vs our data | **PASS, with documented mismatches** | Our preprocessing-v1 grid (0.5 × 0.5 × 3.0 mm, 256 × 256 axial, LPS, T2W reference) matches the authors' own sample case exactly. Our 1 × 1 × 3 mm `v1_ds2` cache is **not** usable. Other differences are listed in §6.4. |
| 7 | Proposed development-only experiment | **PASS (proposal only, not run)** | Embeddings from the frozen per-sequence encoders, pooled within the gland. A linear probe chosen on the same 5 development folds. No research-test or external evaluation. Estimate: ≤ 3 GB GPU memory, about 15–30 min to embed the development pool (§7). |

**Decision needed from the project lead.** Check 5 does not stop us from
technically running the proposed experiment. It does stop us from describing any
ProViCNet result on PI-CAI as "on data the encoder was not trained on". Two
options:

- **(a)** Ask the authors first (recommended; a draft question is in §8), or
- **(b)** Run the development-only experiment now, with every result labelled
  "encoder training overlap with PI-CAI unresolved".

---

## 1. Licence (check 1)

| Component | Licence | Evidence | Status |
|---|---|---|---|
| Source code | **MIT** | `LICENSE` at commit `1b016ac`: "MIT License / Copyright (c) 2025 pimed / Permission is hereby granted, free of charge, to any person obtaining a copy of this software …". README §License: "This project is licensed under the MIT License". GitHub API `license.spdx_id = "MIT"`. Paper (arXiv v2, Code availability): "The source code is released under the MIT license to encourage broad academic and research use." | verified (primary) |
| Model weights (`pimed/ProViCNet`, revision `f9702f7…`) | **MIT (declared in metadata)** | The model card `README.md` has YAML front matter `license: mit` (it appears twice). The Hugging Face API returns `cardData.license = "mit"` and tag `license:mit`. The card says the weights "are provided for research and clinical AI development". The Hugging Face repository has **no `LICENSE` file** and no copyright line. The paper's licence sentence is about the source code. For the weights it says only that they "are accessible through the Hugging Face model repository". | verified (primary) |
| DINOv2 (backbone code and initial weights) | **Apache-2.0** | DINOv2 README at commit `85a2460`: "DINOv2 code and model weights are released under the Apache License 2.0." GitHub API `spdx_id = "Apache-2.0"`. | verified (primary) |

**Assessment.**
- The `license` field on a Hugging Face model card is the platform's standard,
  machine-readable licence declaration for the files in that repository. So the
  weights carry an explicit MIT declaration from the same organisation (`pimed`)
  that publishes the code.
- MIT (ProViCNet) and Apache-2.0 (DINOv2, from which the weights were
  fine-tuned) are compatible permissive licences.
- **Caveat (not a blocker).** The MIT text is written for "the Software". The
  weights repository repeats only the SPDX identifier, not the full text. If we
  ever redistribute the weights (we do not plan to), we should include the MIT
  notice and the DINOv2 Apache-2.0 notice.
- No form, gate or terms acceptance exists (`gated: false`, `private: false`).

**Verdict: PASS.**

---

## 2. Code review and remote-code paths (check 2)

### 2.1 Pinned checkout

| Item | Value |
|---|---|
| Repository | https://github.com/pimed/ProViCNet |
| Local path | `D:\hari\_workarea_\vani\third_party\ProViCNet` (new, empty directory before the clone; outside the project repository) |
| **Pinned commit** | **`1b016ac90e4eb57f34114b33914f21ff079894f9`** (2025-06-17, "Update requirements.txt"). This is the HEAD of `main`. GitHub API `pushed_at` 2025-06-17. |
| History | 21 commits. The first code upload was on 2025-02-10. Later commits change only the README and requirements. |
| Tracked files | 361 |
| Clone warning | Two `.pyc` paths differ only in letter case (`LeViTUnet…` / `LeVitUnet…`). On Windows one of them shows as modified. These files are not used (§2.4). |

**Files read** (as text, not run): `inference_mpMRI.py`, `inference.py`,
`train.py`, `train_fusion.py`, `configs/config_infer_MRI.yaml`,
`configs/config_train_T2.yaml`, `requirements.txt`, `README.md`, `LICENSE`,
`ProViCNet/ModelArchitectures/Models.py`,
`ProViCNet/ModelArchitectures/ProViCNet/ProViCNet.py` (classes
`ProViCNet_contrastive`, `ContrastiveLearning_Head`, `conv_head8`,
`FusionModalities`, `load_partial_weights`), `…/ProViCNet/vit_config.py`,
`…/lora.py` and `…/base_vit.py` (imports only),
`ProViCNet/util_functions/Prostate_DataGenerator.py`,
`ProViCNet/util_functions/inference.py`,
`ProViCNet/util_functions/train_functions.py` and
`ProViCNet/util_functions/read_data.py`.

### 2.2 Every network, remote-code and pickle path on the MRI inference route

| # | Where | What it does | Risk | How to avoid it |
|---|---|---|---|---|
| R1 | `ProViCNet.py` l.3 and l.644 (`ProViCNet_contrastive.__init__`): `from torch.hub import load`; `load('facebookresearch/dinov2', 'dinov2_vits14_reg')` | Downloads the **current `main` branch** of DINOv2 from GitHub (**not pinned**) and **runs** its `hubconf.py`. That code then downloads `dinov2_vits14_reg4_pretrain.pth` from `https://dl.fbaipublicfiles.com/dinov2` (`dinov2/hub/utils.py`) and loads it. | Remote code execution. Not reproducible: DINOv2 `main` is now at `7764ea0…` (2026-06-03), and its `hubconf.py` imports modules that did not exist in Feb 2025 (`cell_dino`, `xray_dino`, `dinotxt`). | Vendor DINOv2 at a pinned commit (§2.3). Build the backbone with **`pretrained=False`**, because every backbone tensor is then overwritten by the ProViCNet checkpoint (`strict=True`, 204 tensors, §3.3). Use `torch.hub.load(<local dir>, 'dinov2_vits14_reg', source='local', pretrained=False)`, or import `dinov2.hub.backbones.dinov2_vits14_reg` directly. |
| R2 | `inference_mpMRI.py` l.23–32 `load_weight_from_url` → `hf_hub_download(repo_id, filename)` | Downloads weights from Hugging Face at the **unpinned** `main` revision, using any stored token. | Supply chain: the files could change. The stored token is used implicitly. | Do not use. Read the local files verified in §3, check the SHA-256 again before every load, and use no token. |
| R3 | `inference_mpMRI.py` l.32; also `inference.py` l.45, `train.py` l.79, `train_fusion.py` l.97/107, `base_vit.py` l.156: `torch.load(path, map_location=…)` | Full unpickling. Under the pinned torch 2.0.0 the default is `weights_only=False`, so the pickle could run arbitrary code. | Arbitrary code execution if a file were malicious. | Use `torch.load(path, map_location="cpu", weights_only=True)`. This is the default in our torch 2.15. The static scan (§3.3) shows the files reference only the 4 globals that `weights_only` allows. |
| R4 | `inference_mpMRI.py` l.180: `yaml.load(f, Loader=yaml.FullLoader)` | Parses the local config. | Low (local file). | Use `yaml.safe_load`, or our own config loader. |
| R5 | `Models.py` l.5 and `ProViCNet.py` l.4–8 import `timm`, `lora` (imports `einops`, `safetensors`, `timm`) and `base_vit` (imports `torch.utils.model_zoo`) | Import-time only: no network at import. `base_vit.load_pretrained_weights` calls `model_zoo.load_url` (GitHub release URLs), but only on the `ProViNet` path, which the MRI models do not use. | Extra dependencies; dead network paths. | Do not import `ProViCNet.py` as a whole. Write a small adapter in our repository (§2.3). |
| R6 | `inference_mpMRI.py` sets `cudnn`/seed and writes PNG/NIfTI into `visualization_ProViCNet/` and `results_ProViCNet/` | Writes outputs whose file names start with the patient ID. | Privacy, if run on our data inside the repository. | Do not use the authors' script on our data. Our adapter writes only to `outputs/` (git-ignored). |

**Not found** anywhere on the MRI path: `trust_remote_code`, `subprocess`,
`os.system`, `eval(`, `exec(`, `urllib`/`requests`, or `pickle.load` outside
`torch.load`. The search covered all `.py` files outside the vendored
third-party architectures (nnUNet, UCTransNet, SwinUNet, LeViT, MISSFormer,
TransUNet, NestedUNet), which the MRI models do not import.

### 2.3 What is needed to run from a reviewed local checkout

1. **Vendor DINOv2 at a pinned commit.**
   - Proposed commit: `85a24602099d397264d5b30461ad7f3bfd726ca1` (2024-10-26).
     It is the last DINOv2 commit before ProViCNet's code and weights were
     released (Feb 2025). Its `hubconf.py` imports only `backbones`,
     `classifiers` and `depthers`. Apache-2.0.
   - Whether this is exactly the commit the authors had in their hub cache is
     **inferred**, not stated. The architecture of ViT-S/14 with registers has
     not changed across these versions, and a strict state-dict load will
     confirm the match (§7.6).
   - Clone it to `third_party/dinov2` (outside the repository) and record the
     SHA. Review `dinov2/hub/backbones.py`, `dinov2/models/vision_transformer.py`
     and `dinov2/layers/*`.
2. **Build the backbone exactly as the hub entry does.**
   - The hub entry `dinov2_vits14_reg` at that commit uses: `arch_name=
     "vit_small"`, `img_size=518`, `patch_size=14`, `init_values=1.0`,
     `ffn_layer="mlp"`, `block_chunks=0`, **`num_register_tokens=4`,
     `interpolate_antialias=True`, `interpolate_offset=0.0`**.
   - `img_size=518` is needed because the checkpoint's `pos_embed` is the
     37 × 37 grid. It is resized to 32 × 32 at run time for 448 inputs.
3. **Write a small adapter** in our repository
   (`src/prostate_vlm/models/provicnet_adapter.py`, MIT attribution in the
   header). It should re-implement only:
   - `prepare_tokens_with_axispos`, which adds two slice-position tokens from
     `nn.Linear(1, 384)` on (slice index, number of slices);
   - `forward_features_pos`;
   - `conv_head8` (3 × [upsample ×2, conv, BN, ReLU] → 4 classes at 256 × 256);
   - `FusionModalities` plus the `load_partial_weights` step (§2.4 item 5).

   The contrastive head `CL_Head` (about 22 M parameters, using the old
   `nn.utils.weight_norm` keys `weight_g`/`weight_v`) is not needed for
   inference. Build it once so that `strict=True` verifies every key, then
   discard it.
4. **Load the weights safely.**
   - Check the SHA-256 against §3.2.
   - Then `torch.load(…, weights_only=True, map_location="cpu")`.
   - Then `load_state_dict(strict=True)`.
5. **Environment.** Our `.venv` (torch 2.15, timm 1.0.32, numpy 2.5, SimpleITK
   2.6) is sufficient for the adapter. `albumentations` is not needed: its
   `Resize` (OpenCV bilinear) can be replaced by
   `F.interpolate(mode="bilinear", align_corners=False)`, which uses the same
   pixel-centre convention. Small numerical differences are possible, and the
   fidelity check in §7.6 covers them. `xformers` is not installed, so DINOv2
   uses its standard attention, which gives the same results.

### 2.4 Things worth noting (hygiene and suspicious items)

1. **Unused training helper that mixes datasets (important for check 5).**
   `ProViCNet/util_functions/read_data.py` and its identical copy
   `util_functions/read_data.py` (both from the initial upload, commit
   `73c4042`) define:

   ```python
   def prep_for_training():
       ... stanford_fold_data[0]['train'] ...
       ... picai_fold_data[0]['inner_train']   # /mnt/local_data/picai/data_split/splits_all.json
       ... ucla_split_data['train']            # /mnt/local_data/ucla/data_split/split_all_names_new.json
       train = stanford_train_ids + picai_train_case_ids + ucla_train_case_ids
   ```

   Nothing in the repository imports it. The released `train.py` uses a single
   `internal_split` JSON instead. See §5.
2. **Checkpoint names point to an "All" training run.**
   - `inference.py` contains commented-out command lines loading
     `MODEL_CS_Contrastive_All/All/SegmentationPosToken_T2_ProViDNet_All_[…].pth`
     and `AllDatasetPosToken_Fusion_{02…20}_[…].pth`.
   - The archive folder names *inside* the released weight files (§3.3) are
     the same family. For example, the fusion file is
     `AllDatasetPosToken_Fusion_04_[1047.677]_[0.942_0.475]_[0.951_0.467]`,
     which is exactly one of the commented lines.
3. **Compiled bytecode is committed.** There are many `__pycache__/*.pyc`
   files (Python 3.8, 3.9 and 3.11) and two stray `.pyc` files outside
   `__pycache__`.
   - Python uses a `__pycache__` file only when it matches the source file's
     timestamp and size, and fresh clone timestamps do not match. So the
     practical risk is low.
   - Still, they cannot be reviewed as source. We will not import from the
     clone, and any vendored copy must have all `.pyc` files deleted.
4. **Hard-coded private paths** (`/mnt/local_data/…`, `/home/<user>/…`) and a
   placeholder BibTeX ("Your Name"). These are cosmetic.
5. **Fusion weights are partly overwritten on purpose.**
   - After loading `mpMRI_Fusion_best.pth`, `inference_mpMRI.py` calls
     `load_partial_weights`. This copies the first 7 tensors of each
     per-sequence head (the first conv 384 → 128 and its BatchNorm) into
     `Stream_T2W/ADC/DWI.UpsampleModule`.
   - The tensor names and shapes match, so this looks intentional: the fusion
     streams reuse the frozen per-sequence head layers.
   - Any re-implementation must copy this step exactly.
6. **Default output channel.**
   - `inference_mpMRI.py` saves softmax channel 2 **after** `merge_cancer`,
     which is indolent + csPCa, unless `--only_csPCa` is passed.
   - Note that `--only_csPCa` is declared `type=bool`, so any non-empty string,
     even "False", sets it to True.
   - For an ISUP ≥ 2 endpoint, use the raw softmax class 3.
7. **PI-CAI-specific label branch** in `Prostate_DataGenerator.__getitem__`:
   if `'PICAI'` is in the file name, label 1 becomes 2. Labels only matter for
   training and visualisation, so this does not affect inference.
8. **The README is out of date for MRI.** It says "nChannel … default: 9",
   but the MRI default is 3 (already corrected in the earlier audit).

Nothing indicates malicious intent. Items 1–2 are a scientific concern, not a
security one.

**Verdict: PASS, with the mitigations in §2.3 required before any load.**

---

## 3. Pinned revisions and checksums (checks 3 and 4)

### 3.1 Hugging Face repository

| Item | Value |
|---|---|
| Repository | https://huggingface.co/pimed/ProViCNet (`gated: false`, `private: false`) |
| **Pinned revision** | **`f9702f7cdb95eb43e2edb1b90148f0c0358a7757`** (2025-02-10 14:16 UTC, "Update README.md") |
| Commit history | `2a4234b` initial commit (2025-02-01) → **`07d43b1` "Upload 5 files" (2025-02-06), when the weights were added** → `0d6a142`, `f9702f7` README edits (2025-02-10) |
| Query method | `HfApi().model_info("pimed/ProViCNet", files_metadata=True, token=False)` and `list_repo_commits(…, token=False)`, with `HF_HUB_DISABLE_IMPLICIT_TOKEN=1`. Requests were anonymous; no token was read, printed or stored. |

The weights were uploaded 5 days after the arXiv v1 preprint and about 15
months before the journal acceptance (May 2026). Whether they are the exact
weights behind the published numbers is still **not stated** (earlier blocker
B12).

### 3.2 Files, sizes and SHA-256 (download verified 2026-12-24)

| File | Size (bytes) | LFS SHA-256 (Hugging Face API) | Local SHA-256 | Result |
|---|---|---|---|---|
| `T2_best.pth` | 179,832,263 | `8433944d3ed684f90da064625d3fadf7f2501c17c94b9b9376206bff3b1078bb` | same | **MATCH** |
| `ADC_best.pth` | 179,832,469 | `13b99e9e0e3b38d5fec6f1350d670bcc30d9b7d9d6a6b40975b7ac21fddb0059` | same | **MATCH** |
| `DWI_best.pth` | 179,832,469 | `7ba99717cb635b6af2488971756948cc3f9ab9e087c505b1dc15ac178292a75f` | same | **MATCH** |
| `mpMRI_Fusion_best.pth` | 7,119,499 | `7a361e1111f38958788f5e7a58000cdd759d8a7154ff02dd71b65f56d1b981b0` | same | **MATCH** |
| `README.md` (model card) | 1,013 | git blob `b1d783a3f8ac350c82844760ec910633cce3e34a` (not LFS) | same git blob hash | **MATCH** |
| `TRUS_best.pth` | 179,810,165 | `e4b54c558350824ff8cee5f5c279392580420df1676bf0286e4c90b01b8467f4` | not downloaded (ultrasound, not used) | — |

- **Location:** `D:\hari\_workarea_\vani\third_party\ProViCNet_weights\`. This
  was a new, empty directory before the download. It also contains the
  `huggingface_hub` `.cache/` metadata folder.
- **Download:** `hf_hub_download(…, revision="f9702f7…", local_dir=…,
  token=False)`. Total about 0.55 GB.

### 3.3 Static pickle scan (no unpickling)

Each `.pth` file is a PyTorch zip archive. We read `data.pkl` from the zip and
listed its instructions with `pickletools.genops`. This prints what the pickle
*would* import. It does not import or run anything.

| File | Zip members | Tensor storages | Globals referenced | Internal archive name |
|---|---|---|---|---|
| `T2_best.pth` | 206 | 204 | `collections.OrderedDict`, `torch._utils._rebuild_tensor_v2`, `torch.FloatStorage`, `torch.LongStorage` | `SegmentationPosToken_T2_ProViDNet_All_[DL0.020]_[CA0.010]_15_[0.304]_[0.900_0.364]_[0.944_0.393]` |
| `ADC_best.pth` | 206 | 204 | same 4 | `SegmentationPosToken_ADC_ProViDNet_All_[DL0.020]_[CA0.020]_08_[…]` |
| `DWI_best.pth` | 206 | 204 | same 4 | `SegmentationPosToken_DWI_ProViDNet_All_[DL0.010]_[CA0.050]_32_[…]` |
| `mpMRI_Fusion_best.pth` | 32 | 30 | same 4 | `AllDatasetPosToken_Fusion_04_[1047.677]_[0.942_0.475]_[0.951_0.467]` |

- **Safe-loading check.** All four globals are on PyTorch's `weights_only`
  allow-list. So `torch.load(…, weights_only=True)` should load these files
  without falling back to full unpickling. This is inferred and will be
  confirmed at load time.
- **What the T2 checkpoint contains** (key names read as strings):
  - `backbone.{cls_token, pos_embed, register_tokens, mask_token,
    patch_embed.proj, blocks.0–11, norm}`: a 12-block ViT-S/14 with registers;
  - `axis_pos`, `axis_max`: the two slice-position layers;
  - `head.segmentation_conv.{1,2,5,6,9}`: `conv_head8`;
  - `CL_Head.mlp.{0,2,4}` and `CL_Head.last_layer.{weight_g, weight_v}`.

  This is consistent with `ProViCNet_contrastive`.

**Verdicts: check 3 PASS; check 4 PASS.**

---

## 4. Corrections to the earlier audit

The earlier audit's architecture, file-size and licence facts were all confirmed
again. Two corrections:

- The earlier audit cites the paper as saying DWI is "the highest-b-value DWI"
  (b = 800, 1200 and 1400 across cohorts). This sentence is **not in the arXiv
  v2 text**. It may come from the published npj version, which could not be
  re-opened today (PMC returned a browser check, Nature returned HTTP 503).
  Status: **secondary until re-checked**.
- The earlier §1.9/§1.10 classification "EXCLUDED (author-stated)" is
  **downgraded to UNKNOWN** by §5 below.

---

## 5. Training data and overlap (check 5)

### 5.1 What the paper says (arXiv 2502.00366 v2, text extracted locally)

- Methods: *"The development dataset (1,404 scans from 1404 patients) was
  randomly split into training (80%) and internal validation (20%) sets."*
- Methods: *"For external validation, we used two public datasets and one
  independent institutional cohort. The public datasets included the Prostate
  Imaging: Cancer AI (PI-CAI) challenge dataset (C3, 1,497 scans from 1,473
  patients) and the UCLA prostate cancer dataset (C4, 1,154 scans from 760
  patients)."*
- Results: *"Of these, 1,404 patients were randomly split 80:20 for training
  and internal validation (Methods), with model performance evaluated on five
  cohorts (C1–C5)."*
- Abstract (wording that could be misread): *"ProViCNet was trained and
  validated using 4,401 patients across six institutions"*. The 4,401 includes
  all test cohorts.
- Model training: *"The ViT backbone, initialized with DINOv2 pre-trained
  weights, was fine-tuned …"*. Model selection used *"average patient-level
  AUROC from lesion-level evaluation from internal validation dataset"*.
- Data availability: *"The PI-CAI (C3) and UCLA (C4) datasets used for external
  validation are publicly available …"*

### 5.2 What the released artefacts suggest

- `read_data.prep_for_training()` (§2.4 item 1) builds a training list from
  **Stanford + PI-CAI `inner_train` + UCLA `train`**, and a validation list from
  the matching validation splits. It is in the first code upload. It is not
  called by the released `train.py`.
- The internal names of all four released checkpoints contain `All` or
  `AllDataset` (§3.3). The fusion checkpoint name matches a commented-out
  command in `inference.py` that loads from `MODEL_CS_Contrastive_All/All/`.
- **Why this matters.** "All" may mean "all Stanford sequences" or "all
  Stanford patients". It may also mean "all datasets", which is how
  `prep_for_training` combines them. The released files do not let us tell
  which.
- **Added 2026-12-24.** Points this section did not record before; details
  are in [PROVICNET_PROVENANCE_EVIDENCE.md](PROVICNET_PROVENANCE_EVIDENCE.md).
  - The same file also defines `prep_for_testing()`
    (`util_functions/read_data.py` l.26–41). It builds test lists from
    Stanford, a PI-CAI test-name list and UCLA `test`. So the authors split
    PI-CAI and UCLA into train / validation / test for some experiment.
  - The save patterns in the released `train.py` and `train_fusion.py`
    cannot produce the released checkpoint names. The weights therefore
    came from training code that was not released.

### 5.3 Overlap table

| Dataset | Role in ProViCNet | Classification | Evidence |
|---|---|---|---|
| Stanford development set (D, 1,404 patients) | Network fine-tuning (80%) and model selection (20%) | **CONFIRMED** | Paper Methods (quoted above) |
| Stanford C1 / C2, UCSD C5 | Internal or external test | **EXCLUDED** (author-stated) | Paper Methods |
| DINOv2 LVD-142M (natural images) | Backbone initialisation (self-supervised) | **CONFIRMED** (not medical; no overlap with our data) | Paper; DINOv2 README |
| **PI-CAI public** (our development and research-test data) | Paper: external validation C3 | **UNKNOWN: conflicting evidence.** The paper says evaluation only. Released code and checkpoint names suggest a training configuration that includes PI-CAI `inner_train`. | Quotes in §5.1; `read_data.py` l.12–22; checkpoint internal names §3.3; `inference.py` l.131–144 |
| **TCIA Prostate-MRI-US-Biopsy (UCLA)** (our external cohort) | Paper: external validation C4 (MRI). TRUS images from C4 were also available. | **UNKNOWN: conflicting evidence** (same reasons; `read_data.py` l.17–22 includes UCLA `train`) | as above. The preprint says TRUS imaging was available for "the training dataset, C1, and C4". |
| PI-CAI hidden / private | — | **EXCLUDED / not indicated** | Not mentioned anywhere |
| PROSTATEx | Part of PI-CAI public | Same as PI-CAI (**UNKNOWN**) | — |
| Prostate158, QIN, MSD, PROSTATE-MRI, fastMRI-Prostate | — | **EXCLUDED / not mentioned** | Paper cohort list; not in code |
| Repository sample case (`dataset_MRI/`, from PI-CAI) | Example input | It is in our **development** data, not in our research test (local check 2026-12-22; no identifier recorded) | Earlier audit §1.9 |

### 5.4 Consequences

- If PI-CAI `inner_train` was used for the released weights, then:
  - our development-CV probe results would be **optimistic**, because the
    encoder may have seen some of the images and labels;
  - our research-test results would also be affected;
  - PI-CAI could no longer be called "previously evaluated, not trained on".
- The same applies to UCLA as an external cohort. ProViCNet must **not** be
  described as externally validated on UCLA until this is resolved.
- `splits_all.json` with `inner_train`/`inner_val` is not one of the public
  PI-CAI 5-fold files. So even if PI-CAI was used, we could not work out which
  of our patients were affected.

**Verdict: BLOCKED (unresolved).** This needs an answer from the authors
(§8). It does not block a clearly labelled development-only experiment if the
lead approves one.

---

## 6. Preprocessing and input requirements vs our data (check 6)

### 6.1 What the model expects (paper and code)

| Item | Requirement | Source |
|---|---|---|
| Sequences | T2W, ADC, DWI. Each has its **own** encoder and head; the fusion module combines their patch tokens. | Paper; `inference_mpMRI.py` |
| Reference grid | T2W; all sequences resampled to it | Paper ("T2-weighted MRI sequences served as the reference") |
| Spacing | 0.5 × 0.5 mm in-plane, 3.0 mm slices | Paper. The authors' PI-CAI sample case is 256 × 256 × 20 at (0.5, 0.5, 3.0) mm, LPS, uint16 (header read with SimpleITK). |
| Crop | 256 × 256 axial ("center-cropped"); whole z-range | Paper; sample case |
| Orientation | SimpleITK array order (z, y, x), no reorientation in code. The sample case is **LPS** with an oblique T2 direction. | Code; sample header |
| Intensity | `image / 255`, then **z-score using the mean and SD of voxels where `gland == 1`**, over the whole 3D volume, applied **before** resizing. The mask must be binary with value exactly 1 (sample mask values {0, 1}). | `Prostate_DataGenerator.normalizeImage`, `__getitem__` |
| Resize | Each axial slice 256 → **448 × 448** (albumentations `Resize`, bilinear). Labels are not resized: the output is 256 × 256. | `imageTransform`; `GetModel` asserts 448 |
| Slices | **3 consecutive axial slices = 3 channels** (order k−1, k, k+1). Every slice is the centre of one stack; edge slices are shifted inward. | `getNChannel` |
| Position tokens | Per stack, raw (not normalised) values (j, N): j = slice index, N = number of slices in the volume | `collate_prostate_position_CS` |
| Output | Logits `[stacks, 4, 256, 256]`. Softmax classes: 0 background, 1 normal gland, 2 indolent cancer, **3 csPCa**. | README; `conv_head8` |
| Embedding layer | `forward_features_pos(...)["x_norm_patchtokens"]`: **1,024 × 384** per stack (a 32 × 32 grid; each token covers 14 × 14 px at 448, which is 8 × 8 px = 4 × 4 mm at 256). These are the features the segmentation head and fusion module use. CLS and register tokens are also returned, but neither training loss (segmentation or patch-contrastive) uses them directly. | `ProViCNet.py`; `train_functions.py` |
| DWI b-value | "highest b-value" DWI (secondary, §4) | earlier audit |

### 6.2 What we have

- **Preprocessing `v1`** (`data/processed/picai/v1/`, local):
  - `[3, 24, 256, 256]` = T2W, HBV, ADC at **0.5 × 0.5 × 3.0 mm**;
  - LPS, on the T2W grid, cropped 256 × 256 × 24 around the AI gland mask
    (Bosma22b);
  - stored separately: the raw ADC (`adc_raw`, in 10⁻⁶ mm²/s) and the binary
    AI `gland_mask`;
  - normalisation: T2W and HBV are scaled to the 0.5–99.5 percentiles → [0, 1]
    (and clipped); ADC is scaled to a fixed 0–3000 range → [0, 1] (and
    clipped).
- **Preprocessing `v1_ds2`** (the CNN and CLIP cache): `[3, 24, 128, 128]` at
  1 × 1 × 3 mm.
- Slice selection used for CLIP: `select_slices` keeps slices whose gland area
  is at least 10% of the largest gland slice (`clip_adapters.py`).

### 6.3 Fit

| Requirement | Our data | Fit |
|---|---|---|
| 0.5 × 0.5 × 3 mm, T2W reference, LPS, 256 × 256 | `v1` exactly | **Match** (same geometry as the authors' sample case) |
| 3 consecutive slices + (j, N) tokens | 24 slices per exam, 3 mm apart | **Match in form**. N = 24 (our crop), not the full number of slices in the scan (the authors' sample has 20). |
| Gland mask, binary, for the z-score | AI gland mask in `v1` | **Available** (AI mask, not radiologist; see below) |
| T2W | T2W | Match |
| ADC | `adc_raw` (unclipped) | **Use `adc_raw`**, not the clipped [0, 1] channel |
| DWI (highest b) | HBV (PI-CAI: b ≥ 1000, acquired or calculated) | **Approximate match** (see below) |
| Unclipped T2W | `v1` T2W is percentile-scaled and clipped | **Small mismatch** (see below) |
| `v1_ds2` 128² cache | 1 mm in-plane | **Not usable** |

### 6.4 Mismatches to document (none blocks the experiment)

1. **Percentile clipping before the z-score (T2W, HBV).**
   - A linear rescale has no effect after a gland z-score. Clipping does
     change values at the extremes, inside the 0.5% and 99.5% tails.
   - Either accept this and document it, or add a `v1` variant that stores
     unclipped resampled T2W and HBV. The variant needs re-preprocessing on CPU
     (about 4 s per exam).
   - Proposed: accept it for the first experiment and record it as a
     deviation.
2. **Our z-crop is 24 slices (72 mm), not the whole volume.** This changes N
   in the position tokens and the slices at the edges. Inside the gland it is
   unlikely to matter, because the training volumes had a similar number of
   slices (the sample has 20). This is inferred.
3. **Crop centre.** Ours is centred on the gland; the paper says "center-cropped"
   (probably the image centre). The gland is inside both crops. A small
   difference in position.
4. **Gland mask source.** We use an AI mask (Bosma22b). The authors trained
   with radiologist gland labels; the mask source at their inference is not
   stated. Errors in the mask change the z-score statistics and the pooling
   region. The dependence on the mask model must be documented.
5. **HBV vs DWI b-value.** Our PI-CAI HBV is acquired or calculated at
   b ≥ 1000, varying by scanner. The z-score removes scale but not contrast
   differences between b-values.
6. **Slices outside the gland.** The authors feed all slices. We will too, for
   the forward pass, but pool only over gland patches (§7.2).
7. **Resize implementation.** `F.interpolate` bilinear vs OpenCV
   `INTER_LINEAR`: the same convention, with tiny numerical differences
   possible.
8. **Gland z-score is per exam.** It needs no fitting across patients, so no
   leakage rule applies (PREPROCESSING.md §4).

**Verdict: PASS, with documented mismatches.**

---

## 7. Proposed development-only frozen-encoder experiment (check 7; NOT run)

### 7.1 Principles (from EVALUATION_PROTOCOL.md v2 and the CLIP benchmark design)

- **Data.** Development data only:
  - training side `picai_dev_pool_all` (1,031 patients, 1,046 exams);
  - held-out side `picai_dev_pool_eval` (earliest exam per patient, 292
    positive);
  - folds `picai_dev_cv5_v1` (sha `038b0d23825d504b`), the **same 5 folds as
    the CNN and CLIP runs**.
- **Never embedded or scored:** `picai_research_test` and all external data.
  The script must refuse non-development cohorts, as `_cohorts()` does in
  `run_clip_benchmark.py`.
- **Pre-registration.** A config file `configs/provicnet_probe.yaml`
  (`version: provicnet-probe-v1`) with every choice below is committed
  **before** any embedding is computed. Changes after looking at results need
  a new version.
- **Encoder state.** All encoder weights are frozen. Only the linear probe is
  fitted, inside the folds.
- **Labelling.** Every result is labelled "ProViCNet encoder; training overlap
  with PI-CAI unresolved (§5)" until the authors answer.

### 7.2 Embedding stage (GPU, once)

For each exam in `picai_dev_pool_all` ∪ `picai_dev_pool_eval`:

1. **Load the volumes.** Load the `v1` volume:
   - T2W → T2 encoder;
   - `adc_raw` → ADC encoder;
   - HBV → DWI encoder;
   - plus the binary AI gland mask.
2. **Normalise.** Gland z-score per sequence over the 3D crop. If the gland
   mask is empty, fall back to a whole-crop z-score and flag the exam
   (expected 0 exams; the CLIP run found none without a mask).
3. **Build the stacks.** Resize slices to 448. Build 24 three-slice stacks with
   position tokens (j, 24).
4. **Forward pass.** Run each encoder (fp16 autocast, batch of 24 stacks) and
   take `x_norm_patchtokens` → `[24, 32, 32, 384]`.
5. **Pick gland patches.** A patch counts as a gland patch if at least 50% of
   its 8 × 8 pixels at 256² are inside the gland mask. This is computed by
   average-pooling the mask to 32 × 32. No lesion mask is used.
6. **Pool to per-exam features**, per sequence:
   - **F1 (primary):** mean of gland-patch tokens over all slices (384-d);
   - **F2:** mean and max of gland-patch tokens, concatenated (768-d);
   - **F3:** mean CLS token over slices that contain gland (384-d). Secondary,
     because the CLS token was not directly trained by either loss.
7. **Native head output (no training).** Softmax **class 3 (csPCa)** of each
   sequence head and of the fusion module:
   - primary score: maximum within the gland mask, dilated by 2 voxels
     in-plane;
   - variant: 90th percentile (the paper's region statistic).
8. **Gland-segmentation sanity output.** Dice between the model's predicted
   gland region (classes 1–3) and the AI gland mask. This is label-free and is
   used only for the fidelity check in §7.6.
9. **Where outputs go.**
   - Per-exam outputs go to `outputs/embeddings/provicnet-probe-v1/`
     (git-ignored; they contain exam keys).
   - Run metadata records: the GitHub and Hugging Face SHAs, the weight
     SHA-256 values, the DINOv2 commit, torch version, GPU peak memory and
     seconds.

### 7.3 Evaluation stage (CPU)

1. **Inputs compared.** These mirror the 4 CNN input configurations:
   - **T2W**, **ADC**, **HBV** (F1 per sequence);
   - **all three concatenated** (F1, 1,152-d).

   F2 and F3 are pre-declared variants. The fusion module has no embedding of
   its own, so it appears only in the native-score arm.
2. **Linear probe.** Reuse `_probe_cv` from `scripts/run_clip_benchmark.py`:
   - `StandardScaler` + L2 logistic regression, `class_weight="balanced"`;
   - C chosen from the same grid as `clip_benchmark.yaml`, by **mean per-fold
     AUROC** over the 5 development folds;
   - training side: all exams of the training-fold patients; held-out side:
     the earliest exam per patient.
   - **No refit-and-test step** (that part of the CLIP script is not used).
3. **Choosing between variants** (input, F1/F2/F3) uses the CV mean per-fold
   AUROC with the v2 tolerance rule. If the difference is below the spread
   across folds, keep the pre-declared choice: F1 with all three sequences.
4. **Reported (development only)**, using the protocol v2 §4.3 tools:
   - pooled out-of-fold (OOF) AUROC and AUPRC, with 2,000-sample patient
     bootstrap CIs;
   - per-fold AUROC spread;
   - threshold for sensitivity ≥ 0.90, with the 4-fold → 5th-fold transfer
     analysis;
   - cross-fitted Platt calibration (Brier, ECE).
   - The native-score arm uses the same metrics; it needs no fitting except
     the threshold and calibration.
5. **Gland-volume analysis** (as in the CNN gland-volume work package, all
   cross-fitted):
   - AI gland volume alone, probe alone, and volume + probe score (a logistic
     model fitted inside each training fold);
   - Spearman correlation between probe OOF scores and gland volume;
   - AUROC within gland-volume tertiles (cut points from the development pool);
   - the biopsy-verified subset of the development pool.
   - Association with gland volume is reported as association. It is **not**
     treated as proof of a shortcut.
6. **Paired comparisons.** DeLong tests on the same OOF patients against:
   - the protocol-v2 CNN (once its 12 runs finish);
   - the CLIP probes, which must be **recomputed as OOF**, because the earlier
     report used test numbers;
   - gland volume.

   The number of comparisons is reported. All are exploratory.
7. **Seeds.** The probe is convex and deterministic, so only patient-sampling
   uncertainty is reported. The frozen encoder has no training seed.

### 7.4 Resources (estimates)

| Item | Estimate | Basis |
|---|---|---|
| GPU memory | **≤ 3 GB peak** (about 0.4 GB weights for 3 encoders without `CL_Head` in fp32, plus activations for 24 × 1,031 tokens with fused attention) | ViT-S/14 ≈ 22 M parameters per encoder; earlier audit 2–4 GB |
| Compute | About 65 GFLOP per stack → about 4.7 TFLOP per exam (72 stacks) | 2 × params × tokens + attention |
| Runtime, embedding | **About 15–30 min** for about 1,046 exams, while sharing the RTX 3090 with the CNN queue. Mostly reading the `.npz` files (about 16 MB per exam) and resizing. | CLIP embedding took 322–329 s for 8 strategies on the smaller cache |
| Runtime, evaluation | A few minutes on CPU | as for the CLIP probe |
| Disk | Under 50 MB of pooled features and scores (local) | — |
| Scheduling | Start only if at least 4 GB of GPU memory is free (same guard as `run_clip_benchmark.py`). Never stop other processes. Preferably run as a job in the existing queue. | — |

### 7.5 Explicitly out of scope

- Fine-tuning.
- The TRUS model.
- Research-test scoring.
- External evaluation.
- Any use of the authors' 0.4 threshold.
- Running the authors' `inference_mpMRI.py` on our data.

### 7.6 Fidelity checks before the probe (pre-declared, label-free)

1. `strict=True` load of every checkpoint into the vendored DINOv2 build and
   the adapter (proves the architecture matches).
2. Run the adapter on the repository's own sample case. Compare it visually
   with the shipped `visualization_ProViCNet/*_mpMRI_visualization.png`.
   Report only that the check was done and whether the maps look the same;
   do not copy the case name.
3. Median gland Dice (model vs AI mask) on the development pool, reported as
   one aggregate number. If it is below about 0.7, stop and look for a
   preprocessing error (for example orientation or normalisation) before any
   label is used. Only labels are blinded here; the Dice uses no csPCa
   information.

---

## 8. Open risks and next steps

| # | Risk | Severity | Action |
|---|---|---|---|
| K1 | **Training data overlap with PI-CAI and UCLA is unresolved** (§5) | **High** (scientific validity) | Ask the authors through a GitHub issue or email (draft: [PROVICNET_PROVENANCE_EVIDENCE.md](PROVICNET_PROVENANCE_EVIDENCE.md), not sent). Suggested question: "Were the released Hugging Face weights (revision f9702f7, files named `…_All_…` / `AllDatasetPosToken_Fusion_04`) trained on the Stanford development set only, or on the combined Stanford + PI-CAI + UCLA lists built by `read_data.prep_for_training()`?" Until they answer, label every result accordingly. |
| K2 | Weights may not be exactly the published model (uploaded 2025-02-06; accepted May 2026) | Medium | Include in the same question; document as a limitation |
| K3 | DINOv2 commit choice is inferred | Low | The strict load (§7.6) confirms the architecture. Numerical identity of position-embedding resizing depends on `interpolate_antialias=True` / `offset=0.0`; copy these exactly. |
| K4 | Old `weight_norm` keys in `CL_Head` | Low | Build it with `torch.nn.utils.weight_norm` (deprecated but present) for the strict check, then drop it |
| K5 | Committed `.pyc` files; unpinned `torch.hub` / `hf_hub_download` in upstream scripts | Low (mitigated) | Never import from the clone. Vendored copies get no `.pyc` files. Use only local, hash-checked files. |
| K6 | AI gland mask errors affect normalisation and pooling | Medium | Report the gland Dice (§7.6). Flag exams with an empty or tiny mask. |
| K7 | HBV is not the same as the authors' DWI b-value; percentile clipping; 24-slice z-crop | Low–medium | Documented deviations (§6.4). An unclipped `v1` variant is possible if results look unstable. |
| K8 | Earlier audit's b-value quote not found in arXiv v2 | Low | Re-check the npj article when PMC or Nature is reachable |
| K9 | `docs/PHASE_3_EXPERIMENT_PLAN.md` §3C still says "9 slices as channels" for ProViCNet | Low (documentation) | Correct it when §3C is next edited |

**Next steps (each needs lead approval):**
1. Send the K1 question to the authors.
2. Vendor DINOv2 at `85a2460` into `third_party/dinov2` and review it.
3. Write the adapter and the pre-registered `configs/provicnet_probe.yaml`;
   commit both before any embedding.
4. Run the fidelity checks (§7.6), then the development-only experiment (§7).

---

## 9. Sources

- [G1] https://github.com/pimed/ProViCNet at `1b016ac90e4eb57f34114b33914f21ff079894f9`. Files listed in §2.1. GitHub API https://api.github.com/repos/pimed/ProViCNet (`spdx_id` MIT, `pushed_at` 2025-06-17).
- [H1] https://huggingface.co/pimed/ProViCNet at `f9702f7cdb95eb43e2edb1b90148f0c0358a7757`. API `model_info(files_metadata=True)` and `list_repo_commits`, queried anonymously on 2026-12-24.
- [A1] arXiv 2502.00366 v2 (4 Feb 2025), PDF https://arxiv.org/pdf/2502.00366v2. Text extracted locally: Results "Study cohorts"; Methods cohorts, "Image acquisition and preprocessing", "Model training and optimization", Code and Data availability.
- [A2] npj Digit Med 9, 693 (2026), https://www.nature.com/articles/s41746-026-02831-y. Not reachable on 2026-12-24 (HTTP 503; PMC browser check). Facts from it are as given in the earlier audit.
- [D1] https://github.com/facebookresearch/dinov2: `LICENSE`, `README.md` (licence statement), `hubconf.py`, `dinov2/hub/backbones.py`, `dinov2/hub/utils.py` at `85a24602099d397264d5b30461ad7f3bfd726ca1`. Current `main` HEAD is `7764ea0f912e53c92e82eb78a2a1631e92725fc8` (2026-06-03), read only for comparison.
