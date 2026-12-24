# ProViCNet training-data provenance: evidence summary and draft question to the authors

**Date:** 2026-12-24.
**Purpose:** a short evidence package on *which patients the released ProViCNet
weights were trained on*, so that the project lead can decide whether to contact
the authors. It builds on [PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md)
§2.4, §3.3 and §5, and on
[PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md) §1.9–1.10.

**How this was checked.** The paper text was read from the local text extraction
of arXiv 2502.00366 v2. The arXiv abstract page was re-checked on 2026-12-24
(v2, 4 Feb 2025 is the current version). The official repository was read as
text at the pinned commit `1b016ac90e4eb57f34114b33914f21ff079894f9`. The weight
folder was only listed (file names and sizes). No weights were loaded or
unpickled, no third-party code was run, and no GPU was used. Internal checkpoint
names are taken from the earlier static scan (PROVICNET_PREPARATION.md §3.3).

**Labels used below.**
- **CONFIRMED**: read directly in the paper, the repository or the file listing.
- **INFERENCE**: our interpretation (for example, from a file or checkpoint
  name). It may be wrong.

---

## 1. What the paper says (arXiv 2502.00366 v2)

| # | Quote | Section | Label |
|---|---|---|---|
| P1 | "The development dataset (1,404 scans from 1404 patients) was randomly split into training (80%) and internal validation (20%) sets." | Methods, "Study design and datasets" | CONFIRMED |
| P2 | "For external validation, we used two public datasets and one independent institutional cohort. The public datasets included the Prostate Imaging: Cancer AI (PI-CAI) challenge dataset (C3, 1,497 scans from 1,473 patients) and the UCLA prostate cancer dataset (C4, 1,154 scans from 760 patients)." | Methods, "Study design and datasets" | CONFIRMED |
| P3 | "Of these, 1,404 patients were randomly split 80:20 for training and internal validation (Methods), with model performance evaluated on five cohorts (C1–C5). … C3 (n=1497) and C4 (n=1154) are publicly available external datasets" | Results, "Study cohorts" | CONFIRMED |
| P4 | "ProViCNet was trained and validated using 4,401 patients across six institutions" | Abstract | CONFIRMED. The 4,401 includes all test cohorts (C1–C5), so it is not the training-set size (INFERENCE from the cohort table, consistent with P1–P3). |
| P5 | "additional TRUS imaging for the training dataset, C1, and C4" | Results, "Study cohorts" | CONFIRMED. Concerns the ultrasound (TRUS) model, which we do not use. |
| P6 | "The best model was selected based on validation set performance using the average patient-level AUROC from lesion-level evaluation from internal validation dataset." Loss: segmentation and contrastive "at a ratio of 9:1"; "typically requiring 100 epochs". | Methods, "Model training and optimization" | CONFIRMED |
| P7 | "The PI-CAI (C3) and UCLA (C4) datasets used for external validation are publicly available through their respective data portals." "The pre-trained model weights are accessible through the Hugging Face model repository" | Data availability; Code availability | CONFIRMED |

**Summary of the paper's position (CONFIRMED):** the network was trained and
selected on the Stanford development set only. PI-CAI (C3) and UCLA (C4) were
used **only for external validation**. The paper does not say which training run
produced the Hugging Face weights.

## 2. What the official repository says (commit `1b016ac`)

| # | Location | Content | Label |
|---|---|---|---|
| R1 | `ProViCNet/util_functions/read_data.py` l.6–24 (identical copy in `util_functions/read_data.py`; both from the initial commit `73c4042`, 2025-02-09) | `prep_for_training()` reads a Stanford split (`…/stanford/data_split/splits_final.json`, fold 0 `train`/`val`), a PI-CAI split (`…/picai/data_split/splits_all.json`, fold 0 `inner_train`/`inner_val`) and a UCLA split (`…/ucla/data_split/split_all_names_new.json`, `train`/`val`). l.22: `train = stanford_train_ids + picai_train_case_ids + ucla_train_case_ids`. | CONFIRMED |
| R2 | same file, l.26–41 | `prep_for_testing()` builds a test list from a Stanford biopsy test set + PI-CAI test names (`…/2022_PICAI/5Fold_CV/PICAI_test_names.json`) + UCLA `test`. So PI-CAI and UCLA were each split into train / validation / test somewhere in the authors' work. | CONFIRMED (code); meaning is INFERENCE |
| R3 | whole repository | Neither function is called anywhere (no `.py` file imports `read_data`). | CONFIRMED |
| R4 | `train.py` l.24–31; `train_fusion.py` l.31–38; `configs/config_train_{T2,ADC,DWI}.yaml` l.13–15 | The released training scripts use **one** split file: `internal_split: '/path/data_split/splits_final.json'` (fold `FOLD_IDX: 0`, keys `train`/`val`) and `testset: '/path/data_split/Stanford_multimodal_bx_test_data.json'`. This matches the Stanford-only description in the paper. | CONFIRMED; "Stanford-only" is INFERENCE from the file names |
| R5 | `train.py` l.118–121 | Per-sequence checkpoints are saved as `SegmentationPosToken_{Modality}_{ModelName}_[DL…]_[CA…]_{epoch}_[{trn_loss}-{val_loss}].pth`. There is no `_All` token. | CONFIRMED |
| R6 | `train_fusion.py` l.186–188 | Fusion checkpoints are saved as `Fusion_{Modality}_{ModelName}_ep{epoch}_loss[…].pth`. The `AllDatasetPosToken_Fusion_…` pattern is not produced. | CONFIRMED |
| R7 | `inference.py` l.131–144 (commented-out lines) | Commands for a script `infer_all.py` (not in the repository) that load `…/MODEL_CS_Contrastive_All/All/SegmentationPosToken_T2_ProViDNet_All_[…].pth` and `AllDatasetPosToken_Fusion_{02,03,04,11,13,14,15,16,20}_[…].pth`, writing to `Inference_results/selectBest/All/`. The full paths include a private home directory (`/home/<user>/…`). | CONFIRMED |
| R8 | `ProViCNet/util_functions/Prostate_DataGenerator.py` l.178–179 | `if 'PICAI' in self.imageFileName[idx] …: cancer[cancer == 1] = 2`. PI-CAI files pass through the shared data generator. The same generator is used for inference, so this does **not** prove training on PI-CAI. | CONFIRMED (code); not evidence of training |
| R9 | `README.md` l.11, l.151, l.156, l.195–198 | "Pre-trained on mpMRIs and TRUS modalities". The sample cases come from PI-CAI (MRI) and TCIA Prostate-MRI-US-Biopsy (TRUS). Acknowledgments thank PI-CAI "for the mpMRI dataset" and TCIA "for the TRUS dataset". No training-split statement. | CONFIRMED; the acknowledgment is ambiguous (could refer only to the sample cases) |
| R10 | Hugging Face model card (`README.md` in the weights folder, revision `f9702f7`) | Says the weights are "provided for research and clinical AI development" and links the paper. No statement about training data. | CONFIRMED |

## 3. Checkpoint names

| Released file (size, bytes) | Internal archive name (static scan, PROVICNET_PREPARATION.md §3.3) |
|---|---|
| `T2_best.pth` (179,832,263) | `SegmentationPosToken_T2_ProViDNet_All_[DL0.020]_[CA0.010]_15_[0.304]_[0.900_0.364]_[0.944_0.393]` |
| `ADC_best.pth` (179,832,469) | `SegmentationPosToken_ADC_ProViDNet_All_[DL0.020]_[CA0.020]_08_[…]` |
| `DWI_best.pth` (179,832,469) | `SegmentationPosToken_DWI_ProViDNet_All_[DL0.010]_[CA0.050]_32_[…]` |
| `mpMRI_Fusion_best.pth` (7,119,499) | `AllDatasetPosToken_Fusion_04_[1047.677]_[0.942_0.475]_[0.951_0.467]` |

- **CONFIRMED:** all four internal names contain `All` or `AllDataset`. The
  fusion name is identical to one of the commented-out lines in `inference.py`
  l.138, in the `…_All/All/` family.
- **CONFIRMED:** none of these names matches the save patterns of the released
  `train.py` or `train_fusion.py` (R5, R6). The released weights were therefore
  produced by a different (unreleased) version of the training code.
- **INFERENCE:** `AllDataset` most naturally reads as "all datasets", which is
  what `prep_for_training()` builds (Stanford + PI-CAI + UCLA). It could also
  mean "all Stanford data" or "all sequences". The names alone cannot decide this.
- **INFERENCE:** the `[DL…]_[CA…]` tokens follow the `train.py` pattern for
  backbone learning rate and contrastive weight (`--contrastive_alpha`). Values
  of 0.010–0.050 differ from the paper's 9:1 loss ratio (≈ 0.1), and the
  selected epochs (15, 8, 32) differ from "typically 100 epochs". This also
  suggests the released weights may not be the exact configuration in the paper.

## 4. Training-configuration references (where datasets are chosen)

| What selects the data | Value at commit `1b016ac` | Label |
|---|---|---|
| `train.py --config` default (l.154) | `configs/config_train_T2.yaml` | CONFIRMED |
| Config `SplitValidation.internal_split` / `testset` (l.14–15 of each MRI config) | `splits_final.json` / `Stanford_multimodal_bx_test_data.json` (placeholder `/path/`) | CONFIRMED |
| `FOLD_IDX` (l.11 of each MRI config) | `0` | CONFIRMED |
| Unused alternative: `read_data.prep_for_training()` | Stanford fold 0 + PI-CAI fold 0 `inner_train` + UCLA `train` | CONFIRMED (unused in released code) |
| PI-CAI split file `splits_all.json` with keys `inner_train`/`inner_val` | Not part of the repository; not a file in the public PI-CAI fold release (`picai_baseline`), as far as we know | file absent: CONFIRMED; "not public": INFERENCE |

## 5. Apparent inconsistencies

| # | Paper says | Repository / artefacts show | Label | Why it matters |
|---|---|---|---|---|
| I1 | Trained on Stanford only (P1, P3) | `prep_for_training()` combines Stanford + PI-CAI `inner_train` + UCLA `train` (R1) | CONFIRMED conflict in available text; which one produced the weights is unknown | Decides whether PI-CAI/UCLA are training data for the released weights |
| I2 | PI-CAI and UCLA used whole as external tests (C3 1,497 scans; C4 1,154 scans) | `prep_for_testing()` uses only PI-CAI / UCLA *test* subsets (R2) | CONFIRMED (code); purpose INFERENCE | Implies an experiment in which part of PI-CAI and UCLA was used for training |
| I3 | Weights "accessible" on Hugging Face (P7) | Released checkpoints are internally named `…_All_…` / `AllDataset…` (§3) | names CONFIRMED; meaning INFERENCE | Released weights may come from an "all datasets" run, not the paper's model |
| I4 | (no statement) | Released training scripts cannot produce the released checkpoint names (R5, R6, §3) | CONFIRMED | The released code is not the exact code behind the released weights |
| I5 | 9:1 loss ratio; ~100 epochs (P6) | Name tokens `CA0.010–0.050`; epochs 8–32 (§3) | INFERENCE (token meaning taken from `train.py`) | Further sign that the weights and the paper's model may differ |

## 6. Potential overlap with our data

| Our dataset | Our use | ProViCNet status | What would be compromised if the released weights were trained on it |
|---|---|---|---|
| PI-CAI public training data (1,500 exams): development pool | 5-fold development CV; official-fold experiments | Paper: external validation only. Code/names: possibly training (`inner_train`). **UNKNOWN** | Any ProViCNet probe in our development CV would be optimistic (the encoder may have seen the images and their lesion labels). Official-fold results would be affected in the same way. |
| PI-CAI public training data: 444-patient research test | Research test (already examined in baselines; not untouched) | Same: **UNKNOWN** | A ProViCNet comparison on the research test would not be "on data the encoder was not trained on". We cannot tell which of our patients are affected, because the authors' `splits_all.json` is not public. |
| TCIA Prostate-MRI-US-Biopsy (UCLA): locked external cohort (750 patients primary) | Future external evaluation (not run) | Paper: external validation C4 only. Code: possibly training (`ucla … ['train']`). **UNKNOWN** | ProViCNet could not be described as externally evaluated on our external cohort; any comparison there would carry a possible-leakage caveat. |
| Repository MRI sample case (from PI-CAI) | It is in our development data, not our research test (earlier audit §1.9) | Public sample, used as an example input | Nothing extra; already documented |

Independently of training, ProViCNet's authors **have already evaluated** on
PI-CAI and UCLA (CONFIRMED, P2), so these cohorts are not new to the model's
authors in any case.

## 7. Current project status

- ProViCNet has **not** been run as a comparator. No weights were loaded.
- ProViCNet is **retained as a literature comparator only** (paper-reported
  numbers, clearly labelled as from a different cohort and protocol) until the
  authors clarify the training data.
- The overlap classification for PI-CAI and UCLA stays **UNKNOWN (conflicting
  evidence)**, as in PROVICNET_PREPARATION.md §5.3.
- ProFound remains **deferred** (no weights licence; PI-CAI is in its
  pretraining).
- No message has been sent to the authors. Sending is the project lead's
  decision.

---

## 8. Draft email to the authors

> **DRAFT — NOT SENT. The project lead decides whether to send it, and to whom.**
> Fill in the placeholders before use. Do not attach any patient data or
> identifiers.

**To:** [Author name] (corresponding author, ProViCNet)
**Subject:** Question about the training data of the released ProViCNet weights

Dear [Author name],

We are a student research team at [School/affiliation] working on prostate MRI
classification with public data (the PI-CAI public training set and the TCIA
Prostate-MRI-US-Biopsy collection). Thank you for releasing ProViCNet's code and
weights under the MIT licence. We would like to use the released MRI weights as
a frozen comparator, and first need to understand their training data so that we
do not report results on images the model may have been trained on.

Your paper (arXiv 2502.00366) describes training on the Stanford development
set only, with PI-CAI (C3) and UCLA (C4) used for external validation. In the
GitHub repository (commit 1b016ac) we noticed that
`util_functions/read_data.py` contains `prep_for_training()`, which combines the
Stanford split with PI-CAI `inner_train` and UCLA `train` lists. The Hugging Face
checkpoints (revision f9702f7) also carry internal names such as
`SegmentationPosToken_T2_ProViDNet_All_…` and `AllDatasetPosToken_Fusion_04_…`.
We may simply be misreading these names, so we would be grateful for
clarification on the following:

1. Which datasets and splits were used to train and select each released
   checkpoint (`T2_best.pth`, `ADC_best.pth`, `DWI_best.pth`,
   `mpMRI_Fusion_best.pth`)?
2. Were any PI-CAI public cases used for training or model selection of these
   checkpoints? If so, which cases (for example, which folds or a list of case
   IDs)?
3. Were any UCLA / TCIA Prostate-MRI-US-Biopsy cases used for training or model
   selection of these checkpoints? If so, which ones?
4. Could you share the per-checkpoint patient or split files (for example, the
   PI-CAI `splits_all.json` and the UCLA split file), or the list of public case
   IDs that were used for training?
5. Do the "All" / "AllDataset" checkpoints differ from the models evaluated in
   the paper? If so, are the paper's Stanford-only weights available?

We will cite your work and describe your answer accurately in our documentation.
Thank you very much for your time.

Kind regards,
[Your name]
[School/affiliation]

---

## 9. Sources

- [A1] arXiv 2502.00366 v2 (4 Feb 2025), local text extraction; abstract page
  https://arxiv.org/abs/2502.00366 re-checked 2026-12-24.
- [G1] https://github.com/pimed/ProViCNet at
  `1b016ac90e4eb57f34114b33914f21ff079894f9` (local read-only clone): files and
  line numbers as cited in §2 and §4.
- [H1] https://huggingface.co/pimed/ProViCNet at
  `f9702f7cdb95eb43e2edb1b90148f0c0358a7757`: file listing and model card.
- [L1] [PROVICNET_PREPARATION.md](PROVICNET_PREPARATION.md) §3.3 (static pickle
  scan, internal names) and §5.
- [L2] [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)
  §1.9–1.10.
- [L3] [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md) (locked
  external cohort sizes).
