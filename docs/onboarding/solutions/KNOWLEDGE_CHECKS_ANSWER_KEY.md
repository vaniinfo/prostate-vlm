# Knowledge Checks — Answer Key (Instructor-Only)

> **For mentors.** Students should attempt [the questions](../KNOWLEDGE_CHECKS.md) before seeing these answers. The GitHub repository is public, so this file is readable by anyone if committed. See [solutions/README.md](README.md).

**Grading guidance**

- **Multiple choice:** the correct option plus a short explanation. Use wrong answers as conversation starters: ask the student *why* they chose the distractor.
- **Short answer:** model answers list the key points to look for. Accept different wording. A good answer contains the main idea and is not wrong. A complete answer also includes the supporting reasoning.
- **Application:** rubrics list what a strong answer covers. Several approaches can be valid if they are well reasoned and avoid the listed pitfalls.


| [01](#module-01) | [02](#module-02) | [03](#module-03) | [04](#module-04) | [05](#module-05) | [06](#module-06) | [07](#module-07) | [08](#module-08) | [09](#module-09) | [10](#module-10) | [11](#module-11) | [12](#module-12) | [13](#module-13) | [14](#module-14) | [15](#module-15) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Module 01

**Medical imaging** — [MODULE_01_MEDICAL_IMAGING.md](../MODULE_01_MEDICAL_IMAGING.md)

### Multiple choice

**01.MC1 — C (MRI).** MRI gives excellent soft-tissue contrast with no ionizing radiation. CT and X-ray use X-rays (ionizing, weaker soft-tissue contrast), and PET/CT involves a radioactive tracer plus CT.

**01.MC2 — B.** A radiograph projects the whole 3D path of each X-ray onto one 2D point, so structures at different depths overlap. A and C are false: X-rays pass through soft tissue (otherwise nothing would be visible), and detectors record all transmitted X-rays.

**01.MC3 — B.** CT's Hounsfield scale is standardized (water = 0 HU, air ≈ −1000 HU). Most MRI intensities, including T2W, are in arbitrary units. mSv measures radiation dose, not intensity, and ultrasound is non-ionizing.

**01.MC4 — A.** TRUS provides real-time imaging for needle guidance. MRI-TRUS fusion overlays a pre-acquired MRI lesion onto the live ultrasound. PSMA PET is mainly for staging and recurrence; CT and X-ray are not standard for this.

**01.MC5 — B.** The module emphasizes dimensionality, contrast mechanism, and intensity-scale differences. A is false (in-plane MRI resolution is often fine); C misses the point; D is false because MRI is non-ionizing.

### Short answer

**01.SA1 — Model answer.** The contrast mechanism is the physical property that determines how bright each tissue appears, and therefore which tissues can be told apart. CT: brightness reflects how strongly tissue attenuates (absorbs/scatters) X-rays, related to density and composition. MRI: brightness reflects how hydrogen nuclei (mainly in water and fat) relax after RF excitation, plus other properties such as diffusion, depending on the sequence.
*Look for:* a definition linking a physical property to brightness; correct property for each modality.

**01.SA2 — Model answer.** Advantages: superior soft-tissue contrast inside the prostate; no ionizing radiation; several complementary contrasts (T2W, DWI/ADC) in one session. Disadvantages: longer exam (roughly 15–45 min); higher cost and lower availability; contraindications (some implants), claustrophobia; non-standardized intensities.
*Look for:* any two valid items on each side, at least one advantage related to soft tissue.

**01.SA3 — Model answer.** Imaging shows how tissue *looks*, and many benign conditions (BPH nodules, inflammation, haemorrhage) can look like cancer. A radiologist can only express a level of suspicion (for prostate MRI, a PI-RADS score). Diagnosis requires tissue: a pathologist examines biopsy or surgical samples and assigns a Gleason score and ISUP Grade Group.
*Look for:* suspicion vs confirmation; the role of pathology/biopsy; at least one cancer mimic or reason imaging is uncertain.

### Application

**01.AP1 — Rubric (10 points).**

- (2) Notes that chest X-ray is a 2D projection, while prostate MRI is 3D volumes with anisotropic voxels.
- (2) Notes the different contrast mechanism (X-ray attenuation vs MRI relaxation/diffusion), so visual features may not transfer.
- (1) Notes different anatomy and pathology (lungs vs pelvis) and multiple MRI sequences vs a single image.
- (1) Notes different intensity semantics/units.
- (1) Acknowledges that some low-level features (edges, textures) *might* transfer, so the answer is not obvious.
- (3) Proposes a controlled experiment. Example: train/evaluate the same encoder with and without chest X-ray pre-training on the same patient-level split, report the same metrics with multiple seeds, and compare against a baseline (e.g. ImageNet or random initialization). Full marks require a baseline and identical evaluation.

[↑ Back to top](#)

---

## Module 02

**Prostate anatomy and cancer** — [MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md](../MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

### Multiple choice

**02.MC1 — C (Peripheral zone).** The PZ occupies the posterior and lateral outer gland, adjacent to the rectum. The TZ surrounds the urethra centrally/anteriorly, the AFMS is anterior, and the CZ is at the posterior base, not the apex.

**02.MC2 — B.** 3+4 = Grade Group 2 and 4+3 = Grade Group 3. The primary (most common) pattern matters. Both satisfy ISUP ≥ 2. A ignores pattern order; C and D are wrong because Grade Group 2 is already csPCa under the PI-CAI definition.

**02.MC3 — B.** PSAD = 7/70 = 0.10 and 7/28 = 0.25. A larger gland (often BPH) produces more PSA, so the same PSA is more concerning in a smaller gland. D is wrong: PSAD is a risk factor, not a confirmation.

**02.MC4 — B.** PI-RADS expresses imaging suspicion. The reference standard for cancer and grade is histopathology. D is wrong because PI-RADS is assigned by radiologists (AI may *predict* it, but that is not what the column means).

**02.MC5 — B.** BPH nodules make the TZ heterogeneous and can mimic cancer; BPH also confounds PSA. A, C, and D are false: the TZ is glandular, visible on MRI, and the source of roughly 20–25% of cancers.

### Short answer

**02.SA1 — Model answer.** csPCa means cancer likely to affect a patient's health and therefore worth detecting and possibly treating, as opposed to indolent low-grade cancer. PI-CAI defines it as ISUP Grade Group ≥ 2 (Gleason ≥ 3+4). Other studies use different definitions (e.g. ISUP ≥ 3, or adding tumour-volume criteria). The same model can show different sensitivity/specificity under different definitions, so results are only comparable if the definitions match.
*Look for:* clinical meaning, the exact ISUP ≥ 2 threshold, and the comparability argument.

**02.SA2 — Model answer.** (1) Sampling error: needles missed the tumour. (2) The imaging finding was a benign mimic (inflammation, BPH nodule, haemorrhage), i.e. a radiological false positive. Also acceptable: (3) the cancer found was ISUP 1, so negative for *csPCa*. Implication: "negative" labels carry uncertainty. Document how negatives were established (biopsy, prostatectomy, follow-up), and consider analysing subgroups or treating label noise explicitly.
*Look for:* two distinct explanations and a concrete data-handling implication.

**02.SA3 — Model answer.** Laboratory → PSA → risk factor. Radiologist → PI-RADS → imaging suspicion. Pathologist → Gleason/ISUP Grade Group → pathological diagnosis (the reference standard, still subject to sampling error).
*Look for:* all three roles correct and classified correctly.

### Application

**02.AP1 — Rubric (10 points).**

- (2) Computes the Grade Group from primary/secondary patterns using the ISUP mapping (3+4 → 2, 4+3 → 3, 8 → 4, 9–10 → 5, ≤6 → 1), then `cspca = (GG >= 2)`.
- (2) Handles patients with biopsy but no cancer → `cspca = 0`, and documents that this is biopsy-negative (sampling error possible).
- (2) Recognises that unbiopsied PI-RADS ≤ 2 patients have **no pathology**. Labelling them 0 is an assumption based on low imaging suspicion. Options: exclude them, label them separately (e.g. `label_source = "imaging_only"`), or include them only if follow-up data exist. Must not silently set them to 0.
- (1) Does not use `pirads` to *define* `cspca` for biopsied patients (that would make the label partly an imaging label).
- (1) Checks for missing or inconsistent values (e.g. Gleason present but `biopsy_done = no`).
- (2) Escalates at least one decision to the mentor, e.g. how to treat unbiopsied negatives, or which csPCa definition the project uses, and documents the assumptions in writing.

[↑ Back to top](#)

---

## Module 03

**MRI fundamentals** — [MODULE_03_MRI_FUNDAMENTALS.md](../MODULE_03_MRI_FUNDAMENTALS.md)

### Multiple choice

**03.MC1 — B.** Bright on high-b DWI *and* dark on ADC is the classic restricted-diffusion pattern. T2 shine-through (A) is bright on DWI but *not* dark on ADC. Fluid (C) has high ADC. Haemorrhage (D) is a known mimic on T2W and is characterized on T1W; it is not "always bright on DWI".

**03.MC2 — B.** ln(1000/368) = ln(2.717) ≈ 1.0, and 1.0 / 1000 s/mm² = 1.0 × 10⁻³ mm²/s. A confuses the signal ratio with ADC; C uses the ratio itself; D uses 1 − 0.368.

**03.MC3 — C.** In the TZ, BPH nodules frequently show restricted diffusion, so morphology on T2W (e.g. lenticular shape, obscured margins) is more discriminating. DWI can upgrade some TZ scores, but it is not dominant there. DCE does not change TZ scores, and T1W does not show cancer.

**03.MC4 — B.** Extent = shape × spacing: 24 × 3.0 = 72 mm, 384 × 0.5 = 192 mm. A ignores spacing; C divides instead of multiplying; D is the size of one voxel.

**03.MC5 — B.** T2W intensities are arbitrary and scanner-dependent, so per-image normalization is sensible. ADC has physical units, so its absolute values carry meaning, and one bright outlier (e.g. fluid) would change the scaling of everything. C reverses the facts; D is false because scaling does not change array shape.

### Short answer

**03.SA1 — Model answer.** ADC quantifies how freely water diffuses in each voxel, computed from DWI at ≥ 2 b-values. Unit: mm²/s (often reported × 10⁻⁶ mm²/s). Densely cellular tissue such as many csPCa restricts diffusion, so it appears dark (low ADC). Advantage over DWI alone: ADC removes the T2 contribution to DWI signal, so it avoids T2 shine-through. It is also quantitative and so more comparable across scans than arbitrary-unit images. ADC/DWI is the dominant PI-RADS sequence for the PZ.
*Look for:* what it measures, unit, appearance of cancer, at least one advantage (T2 shine-through or quantitative).

**03.SA2 — Model answer.** mpMRI = T2W + DWI/ADC + DCE (contrast injection). bpMRI = T2W + DWI/ADC without contrast. PI-CAI is bpMRI, so it has no DCE. Models trained on it can't use perfusion information, and the PZ "DCE upgrade" rule of PI-RADS cannot be reproduced from the images.
*Look for:* correct sequence lists, contrast injection as the key difference, PI-CAI = bpMRI, DCE missing.

**03.SA3 — Model answer.** Possible reasons: T2W shows anatomy and zones at high resolution; DWI/ADC captures cell density through water mobility; ADC corrects T2 shine-through in DWI; DCE (mpMRI) adds perfusion; each sequence has different benign mimics, so agreement across sequences increases confidence. Consequence: sequences have different grids (spacing, shape, field of view), so they must be resampled (and sometimes registered) onto a common grid before stacking. Each may also need different intensity normalization.
*Look for:* three distinct reasons and one valid data consequence (resampling/registration/normalization).

### Application

**03.AP1 — Rubric (10 points).**

- (a, 2) It crashes when arrays have different shapes: T2W is high-resolution, while DWI/ADC have lower in-plane resolution and possibly different slice counts.
- (b, 3) Even with equal shapes, the voxel grids may differ in spacing, origin, or direction (orientation), so voxel [k, i, j] in each channel may correspond to different physical locations. Patient motion between sequences can also misalign them. The model would then learn from misaligned channels without any error message.
- (c, 3) Read the images with their spatial metadata (e.g. SimpleITK), resample DWI/ADC onto the T2W grid (or all onto a common reference grid) using physical coordinates, with appropriate interpolation (linear for images, nearest-neighbour for masks); optionally crop around the prostate; apply sequence-appropriate intensity normalization; record all choices in the config.
- (d, 2) Overlay the channels (e.g. ADC as a semi-transparent colour layer over T2W, or a checkerboard), and check that the prostate outline and anatomical landmarks coincide on several slices and several cases. Also confirm that a lesion mask lines up with the dark ADC region.

[↑ Back to top](#)

---

## Module 04

**Python and PyTorch** — [MODULE_04_PYTHON_AND_PYTORCH.md](../MODULE_04_PYTHON_AND_PYTORCH.md)

### Multiple choice

**04.MC1 — B.** SimpleITK reports size and spacing in (x, y, z) order, but `GetArrayFromImage` returns (z, y, x). So the array is `(19, 384, 384)`, and the z spacing (the slice thickness) is the *last* spacing value, 3.0 mm. Options A and C mix up the two conventions.

**04.MC2 — C.** Voxel volume = 3.0 × 0.5 × 0.5 = 0.75 mm³, and 120 × 0.75 = 90 mm³ = 0.09 mL (1 mL = 1,000 mm³). A ignores the spacing. B uses 3.0 mm³ per voxel (it multiplies by the slice thickness only). D forgets the mm³ → mL conversion.

**04.MC3 — C.** `nn.Conv2d` expects `(N, C, H, W)`: a batch axis and a channel axis, both of size 1 here. B is missing the batch axis; D puts the axes in the wrong order.

**04.MC4 — B.** A few extreme voxels stretch the display range, so most tissue maps to similar greys. A percentile window fixes this. Rainbow colour maps can create false visual boundaries in MRI, `int8` would overflow, and transposing doesn't change contrast.

**04.MC5 — B.** `torch.from_numpy` shares memory and keeps the NumPy dtype (e.g., float32 stays float32). Use `.clone()` for an independent copy and `.to(device)` to move it to a GPU.

### Short answer

**04.SA1** Key points:
- Shape counts voxels, while spacing converts them to millimetres. Both are needed to interpret size, and to know which axis is the slice axis.
- Errors it catches: axis-order mix-ups (NiBabel (x, y, z) vs SimpleITK arrays (z, y, x)), so you "slice" along the wrong axis; inconsistent spacing between patients (e.g., 0.5 mm vs 0.7 mm pixels), so a "10-pixel lesion" means different physical sizes; T2W and ADC volumes with different shapes that cannot be stacked as channels without resampling.
- A strong answer names a specific failure, e.g., "volume computed in voxels instead of mL".

**04.SA2** Key points:
- Build a boolean mask: `(zone_mask == 1) & (lesion_mask == 0)`.
- Index the ADC array with it and take the mean: `adc[mask].mean()`.
- A good answer mentions that the masks must have the same shape as `adc`, and checks that the mask is not empty (mean of an empty selection is NaN).

**04.SA3** Key points:
- A virtual environment is an isolated Python installation with its own packages, so project dependencies don't conflict with other projects or the system Python.
- PyTorch builds are specific to the platform and GPU/CUDA version. Installing it via the official selector ensures the correct build; letting `pip` resolve `torch` from the `ml` extra could install a CPU-only or mismatched build. The project's `pyproject.toml` comment says so explicitly.

### Application

**04.AP1** Rubric (look for at least two, with diagnosis checks):

1. **Axis order:** NiBabel returns (x, y, z), so `vol[10]` is a *sagittal-like* plane (fixed x), not the 10th axial slice. A model trained on axial slices sees an unfamiliar view. *Check:* print `vol.shape` and `nii.header.get_zooms()`; plot `vol[10]` and `vol[:, :, 10]`; compare with the `.mha` pipeline, which uses (z, y, x).
2. **Orientation/flips:** even after transposing to (z, y, x), the left-right or up-down direction may differ from PI-CAI files, depending on the affine. *Check:* print the affine; visually compare slices with a PI-CAI case.
3. **dtype:** `get_fdata()` returns float64, but the model expects float32. This may raise a dtype error or silently differ. *Check:* print `x.dtype`; convert with `.float()`.
4. **Missing preprocessing:** no intensity normalisation and possibly different spacing/resolution from the training data (no resampling). *Check:* print intensity percentiles and spacing for both files.

Strong answers propose a fix (transpose with `np.transpose(vol, (2, 1, 0))`, reorient consistently, normalise, resample), and recommend writing a small test or assertion so the bug can't silently return.

[↑ Back to top](#)

---

## Module 05

**Machine learning** — [MODULE_05_MACHINE_LEARNING.md](../MODULE_05_MACHINE_LEARNING.md)

### Multiple choice

**05.MC1 — C.** 1,075 of 1,500 cases are negative: 1,075 / 1,500 ≈ 71.7%. This is why accuracy alone is misleading on imbalanced data. Note that the model has 0% sensitivity. D confuses "no false positives" with "always correct".

**05.MC2 — B.** z = 4 × 0.5 − 2 = 0, and σ(0) = 1 / (1 + e⁰) = 0.5. C would be σ(2). D confuses z with p; probabilities can never exceed 1.

**05.MC3 — B.** w ← w − η · ∂L/∂w = w − 0.1 × (−3.0) = w + 0.3. A negative slope means the loss decreases as w increases, so we move w up. The loss itself is never negative for cross-entropy or squared error.

**05.MC4 — B.** A widening gap between falling training loss and rising validation loss is the signature of overfitting. Remedies include early stopping (keep the checkpoint from around epoch 12), regularization, augmentation, or more data.

**05.MC5 — B.** The image-text correspondence acts as the label. Nobody hand-labels each image with a class, but text *is* data, so A and D are wrong.

### Short answer

**05.SA1** Key points:
- Training set: used to fit the model's parameters.
- Validation set: used to make choices (hyperparameters, architecture, when to stop).
- Test set: used once, at the end, for an unbiased estimate of performance on new data.
- If you tune on test results, the test set effectively becomes a validation set; the reported performance is optimistically biased and no longer an honest estimate of generalization.

**05.SA2** Key points:
- p = 0.5: L = −ln(0.5) ≈ 0.693. p = 0.99: L = −ln(0.99) ≈ 0.010.
- The loss rewards confident *correct* predictions (it gets close to 0). By the same formula it heavily punishes confident *wrong* ones (e.g., p = 0.01 gives L ≈ 4.6).
- Bonus: 0.693 = ln 2 is the loss of a "coin-flip" model, a useful sanity check at the start of training.

**05.SA3** Key points:
- Slices from the same patient (and the same study) are highly similar: neighbouring anatomy, the same scanner, the same lesion.
- A slice-level random split puts near-duplicates in both training and test. The model is then partly tested on what it has already seen: **leakage**. This inflates the scores, which won't hold for new patients.
- The unit of independence is the patient (with multiple studies per patient, all of them stay on the same side). PI-CAI has 1,500 cases from 1,476 patients, so some patients have more than one study.

### Application

**05.AP1** Rubric. A strong review is constructive and covers:

1. **Slice-level split, causing leakage:** slices of the same patient (and lesion) appear in both train and test, which inflates performance. Fix: split by patient (keeping all studies of a patient together), ideally stratified by csPCa.
2. **Accuracy on imbalanced data:** most slices (even in positive patients) contain no lesion, so a model that predicts "negative" often achieves high accuracy. Fix: report sensitivity, specificity, AUROC and AUPRC ([Module 11](../MODULE_11_EVALUATION_METRICS.md)), with confidence intervals.
3. **Unit of analysis:** per-slice metrics don't answer the patient-level clinical question. Fix: aggregate to patient level (e.g., max slice score) and report `"unit": "patient"` with `n`.
4. **Label definition:** "csPCa on a slice" needs a clear definition (e.g., the slice intersects an ISUP ≥ 2 lesion annotation; which annotation set was used).
5. **No validation set or baseline:** hyperparameters may have been tuned on the test split. Fix: train/validation/test; compare against a PSA-density logistic regression baseline and a trivial majority-class baseline.

Full marks: at least two problems, each with a mechanism of inflation and a fix, plus a named baseline, in a respectful tone.

[↑ Back to top](#)

---

## Module 06

**Deep learning and CNNs** — [MODULE_06_DEEP_LEARNING_AND_CNN.md](../MODULE_06_DEEP_LEARNING_AND_CNN.md)

### Multiple choice

**06.MC1 — B.** z = 0.5 × 2 + 1.5 × (−1) + 0.25 = 1.0 − 1.5 + 0.25 = −0.25, and ReLU(−0.25) = max(0, −0.25) = 0. A is the pre-activation value z; C and D come from sign or arithmetic slips.

**06.MC2 — B.** Output size = (128 + 2×1 − 3)/2 + 1 = 127/2 + 1 = 63 + 1 = 64 (the division rounds down). There are 16 output channels because there are 16 filters. A ignores the stride; C confuses input and output channels; D forgets the padding.

**06.MC3 — B.** Weight sharing and local connectivity let a small filter detect a pattern (an edge, or a dark blob) anywhere in the image with very few parameters. Convolutions work with any number of channels and must be trained.

**06.MC4 — C.** The pooled output of the last feature block is a compact, reusable summary of the image. Raw pixels and early feature maps are too low-level and too large. The final probability is task-specific and one-dimensional.

**06.MC5 — B.** Freezing the encoder and fitting a simple classifier on its embeddings is a linear probe. It measures how much task-relevant information the embeddings already contain.

### Short answer

**06.SA1** Key points:
- The filter computes (left column) − (right column) of each 3 × 3 window, summed over 3 rows.
- In the first window (columns 0–2), all values are 7, so 7 − 7 = 0 per row and 0 in total: no intensity change.
- Windows covering the 7→4 transition give 7 − 4 = 3 per row × 3 rows = 9: an edge.
- A uniform patch gives 0 everywhere: the filter responds to *change*, not brightness.

**06.SA2** Key points:
- Domain shift: a difference between the training data distribution and the data the model is applied to, which can degrade performance.
- Differences: colour natural photos vs single-channel grayscale MRI; everyday objects vs anatomy; MRI intensities have no fixed scale (and vary by scanner); different noise and artifacts; thick-slice 3D volumes vs single 2D photos; different resolution and field of view.
- A good answer adds that low-level features (edges, textures) can still transfer, which is why the question is empirical.

**06.SA3** Key points:
- 2D: fast, can reuse 2D pretrained models, but ignores inter-slice context, and slice predictions must be aggregated into a patient-level answer.
- 3D: uses full volumetric context and matches patient-level labels, but needs more memory and compute, has fewer pretrained models, overfits small datasets more easily, and anisotropic voxels (e.g., 3 mm × 0.5 mm × 0.5 mm) complicate kernels (often requiring resampling).
- 2.5D: stack neighbouring slices (k−1, k, k+1) as channels. This gives limited 3D context at 2D cost and conveniently fills the 3 channels expected by ImageNet-style models.

### Application

**06.AP1** Rubric. A strong design includes:

1. **Input construction (identical for all encoders):** a documented slice-selection rule (e.g., the slice with the largest annotated lesion area for positives, and a comparable mid-gland slice for negatives, or all prostate-containing slices with patient-level aggregation). A channel strategy: replicate T2W ×3, *or* T2W/ADC/high-b DWI as 3 channels (after registration/resampling), *or* 2.5D neighbouring slices. Crop to the prostate region, resize to 224 × 224, and apply the normalisation each encoder expects.
2. **Training and evaluation:** freeze all encoders; extract embeddings; train the same classifier (e.g., logistic regression) on training patients; tune regularization on a validation split; evaluate once on a held-out, patient-level test split. Report AUROC (and AUPRC, sensitivity/specificity) with bootstrap confidence intervals, at the patient level.
3. **Held constant:** the patients and splits (a saved split file), the slice rule, preprocessing, classifier type and tuning budget, the random seeds (multiple seeds for the random-init encoder), and the metric code.
4. **Evidence that biomedical pretraining helps:** the biomedical encoder's AUROC is clearly above the ImageNet and random baselines, with non-overlapping or statistically tested confidence intervals (e.g., a paired bootstrap on the same test patients), consistent across seeds or folds. Ideally it also beats the PSA-density clinical baseline, or adds to it.
5. **Bonus:** external validation on a different dataset or center; check for shortcuts (e.g., center identity predictable from embeddings).

[↑ Back to top](#)

---

## Module 07

**Transformers and VLMs** — [MODULE_07_TRANSFORMERS_AND_VLMS.md](../MODULE_07_TRANSFORMERS_AND_VLMS.md)

### Multiple choice

**07.MC1 → B.** Subword vocabularies are learned from word-fragment frequencies in the training text. Biomedical corpora contain "hypo-", "-intense", and similar pieces often, so they become vocabulary entries. A is wrong: BiomedCLIP's PubMedBERT tokenizer is a subword (WordPiece) tokenizer. C and D are false: subword tokenizers represent any word by splitting it.

**07.MC2 → C.** Each of the 10 tokens has one weight for every one of the 10 tokens (including itself): 10 × 10. 10 × *d* is the shape of Q, K, V, or the output, not the weights.

**07.MC3 → B.** (128/16)² = 8² = 64 patches. Each patch has 16 × 16 = 256 values per channel × 2 channels = 512.

**07.MC4 → C.** A dual encoder embeds each study once and the query once. Ranking is then a cheap similarity computation, which is exactly what retrieval needs. A and B would require running a large generative model 5,000 times and parsing text. D never looks at the images.

**07.MC5 → B.** The model produced a confident, specific statement not supported by the ground truth. D is wrong as an evaluation stance: we score against the reference annotation. If the annotation itself is doubted, that is a separate label-quality question to raise with a mentor, not a reason to count the answer as correct.

### Short answer

**07.SA1 — model answer.** Self-attention compares every token with every other token, but the computation is the same whatever order the tokens are in, so without extra information the model cannot tell order. Positional embeddings add position information to each token vector. Example: "no lesion, suspicious enlargement" vs "lesion, no suspicious enlargement" contain the same words but negate different things.

*Look for:* the claim that attention alone is order-blind; the role of positional embeddings; a valid clinical example (negation scope is ideal).

**07.SA2 — model answer.** (1) Pick a single axial slice per study (e.g., the slice with the largest annotated lesion, or the mid-gland slice for negatives). Bias: choosing the lesion's largest slice for positives but a mid-gland slice for negatives makes the task easier than in practice, and the slice choice itself leaks the label. (2) Run the model on every slice (or every slice within the gland) and aggregate scores, e.g. the maximum. Bias: max-aggregation over many slices increases false positives for studies with many slices, and results depend on the aggregation rule. Channel handling (repeating T2W into RGB vs packing T2W/ADC/DWI into channels) is another valid axis.

*Look for:* two concrete strategies, plus a real bias for each. Award credit for spotting label leakage via slice selection.

**07.SA3 — model answer.** A dual encoder outputs embedding vectors and similarity scores, so continuous scores are available directly for AUROC and ranking metrics like Recall@K. A generative VLM outputs free text, which must be parsed into a label (risking parsing errors), may contain hallucinations, and does not directly give a continuous score. Track A therefore needs answer-parsing rules, prompt control, and possibly token probabilities or repeated sampling to get scores.

*Look for:* scores vs text; parsing; hallucination; the consequence for which metrics can be computed.

### Application

**07.AP1 — rubric (10 points).**

| Criterion | Points | What a strong answer includes |
|---|---|---|
| Input handling | 2 | Same slice-selection rule for both models, defined *without* using the label (e.g., all gland slices or a fixed mid-gland slice); a stated channel strategy (e.g., T2W repeated into 3 channels); the same preprocessing for both |
| Scores | 2 | BiomedCLIP: difference in similarity between a "lesion" and a "no lesion" prompt. MedGemma: a parsed yes/no answer plus a score from token probabilities of "yes" vs "no", or the fraction of "yes" over repeated samples, with acknowledged limitations |
| Fairness | 2 | E.g., prompt wording tuned for one model only (fix: try several prompts for both, chosen on a validation set and frozen before the test set); different input resolutions; one model having seen this public dataset during training (contamination); patient-level evaluation for both |
| Reproducibility | 2 | Model names and exact versions, prompts, slice rule, channel strategy, preprocessing, seed, dataset version/split file, all saved via a YAML config and `ExperimentRun` (config hash + git commit) |
| Access/licensing | 1 | Accept MedGemma's terms on Hugging Face and use a personal access token set in the environment, never committed (see `.env.example`); check the model license |
| Framing | 1 | States results are research findings on a public dataset, not diagnostic performance |

Mentor note: plans that pick the "best slice" using the lesion mask for positives only should be discussed as label leakage.

[↑ Back to top](#)

---

## Module 08

**CLIP and contrastive learning** — [MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md](../MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

### Multiple choice

**08.MC1 → B.** Dot product = 3×0 + 0×5 + 4×0 = 0, so the cosine is 0 (perpendicular, i.e. unrelated directions). Lengths (5 and 5) don't matter when the dot product is 0. C (0.6) is a distractor from 3/5.

**08.MC2 → A.** Each image's own text is the positive (the diagonal entry *i, i*). The other 31 texts in the batch are negatives. "Negative" here means "another study's text", not "no cancer".

**08.MC3 → C.** Dividing similarities by a smaller τ makes the softmax sharper and changes the loss even for identical embeddings (Module 08 §5.1: the same batch gives 0.809 at τ = 1 and 0.102 at τ = 0.1). Model quality must be judged with metrics such as Recall@K on held-out data.

**08.MC4 → B.** For example, 512-dimensional image features and 768-dimensional text features are both mapped to 256 dimensions so that dot products and cosine similarities are defined. A is wrong: nothing is converted between modalities. D is wrong: the temperature is a separate learned scalar.

**08.MC5 → B.** B1 uses annotation-derived text. A describes B2 (authentic de-identified reports, only with approval). C would be model-generated text, not ground truth. D would be identifying information that must never be used.

### Short answer

**08.SA1 — model answer.** Because images and texts are mapped into the same space, any image can be compared with any text using one similarity score, with no task-specific retraining. Tasks: (1) retrieval, i.e. find studies matching a text description, or texts matching a study (Recall@K); (2) zero-shot classification, i.e. compare an image with prompts like "prostate MRI with a suspicious focal lesion" vs "without focal lesion" and pick the closer one. Image-image similarity search is also acceptable.

*Look for:* the "one space, comparable vectors" idea; two distinct tasks; no claim that similarity is a clinical probability.

**08.SA2 — model answer.** The standard loss assumes only the diagonal pairs match. It treats (image 4, text 9) and (image 9, text 4) as negatives and pushes them apart, even though the texts are identical, so the true match is ambiguous. These are false negatives. They give contradictory training signals, and they are common with templated text and many negative studies. Mitigations: avoid placing identical texts in the same batch (deduplicated or stratified sampling); use soft targets that spread the target probability over all identical texts; or use a supervised-contrastive objective that treats same-label pairs as positives.

*Look for:* the term or concept "false negative"; why it happens; at least one valid mitigation.

**08.SA3 — model answer.** (1) Label leakage / circularity: PI-RADS was in the training text, so the model was explicitly trained to place images near text containing their PI-RADS score. Zero-shot PI-RADS classification partly tests memorized training supervision, not independent understanding. A fairer test uses labels kept *out* of the text (e.g., ISUP from histopathology if not templated). (2) PI-RADS is a radiologist's *imaging suspicion score*, not a pathology-confirmed diagnosis, so matching it is not "learning cancer". Also valid: synthetic or templated phrasing does not generalize to real reports; results must come from a patient-level held-out test set; there was no comparison with a supervised baseline.

*Look for:* at least two valid concerns, including leakage.

### Application

**08.AP1 — rubric (12 points).**

| Criterion | Points | Strong answer |
|---|---|---|
| Pairing level | 2 | A justified choice. E.g., start at slice level (2D encoders, more pairs) with study-level text, while acknowledging noisy pairs; or lesion-level crops for precise alignment, with a plan for negatives. Must note correlated slices. |
| Template fields | 3 | In: e.g., zone, side, size from masks, and PI-RADS. Out: a held-out target such as ISUP/csPCa (`lesion_GS`), so evaluation is not circular. Explains the leakage reasoning. Uses "annotation-derived text". |
| Split | 2 | Patient-level split (all studies of one patient in one split; PI-CAI has 1,500 studies from 1,476 patients, so some patients have >1 study). Stratify by label and possibly center. Split file saved and versioned. |
| Duplicates | 1 | Soft targets, deduplicated batches, or supervised-contrastive loss |
| Evaluation & baseline | 3 | E.g., image→text / text→image Recall@1/5/10 at patient level; zero-shot or linear-probe AUROC for csPCa with confidence intervals. Baseline: supervised CNN on the same split, a random-init encoder, or BiomedCLIP. |
| Methods sentence | 1 | E.g., "Each MRI study was paired with annotation-derived, report-like templated text generated from structured lesion annotations (zone, size, PI-RADS); no radiology reports were used." It must not say "radiology reports" for B1. |

Mentor note: also check that the student mentions recording configs and seeds with `ExperimentRun`, and that the PI-CAI CC BY-NC 4.0 license allows only non-commercial research use.

[↑ Back to top](#)

---

## Module 09

**Medical image datasets** — [MODULE_09_MEDICAL_IMAGE_DATASETS.md](../MODULE_09_MEDICAL_IMAGE_DATASETS.md)

### Multiple choice

**09.MC1: B.** SimpleITK uses (x, y, z) order for size and spacing, while `GetArrayFromImage` returns a (z, y, x) NumPy array. Option A is wrong: the data is fine. Option C is wrong: NumPy does not sort dimensions. Option D is wrong: one file holds one volume.

**09.MC2: B.** 1,500 cases from 1,476 patients means some patients contribute more than one study. A split by `study_id` can put one patient in both sets, which is leakage. Split by `patient_id`. Option A is the exact misconception being tested.

**09.MC3: C.** None of the five datasets include free-text reports. PROSTATEx's DOCX/CSV files contain lesion information, not reports (B is wrong). Track B1 therefore uses annotation-derived text. Authentic reports belong to Track B2 and require ethics/IRB approval and a data-use agreement.

**09.MC4: B.** Voxel volume = 3.0 × 0.5 × 0.5 = 0.75 mm³. Gland volume = 80,000 × 0.75 = 60,000 mm³ = 60 mL (1 mL = 1,000 mm³). Option C (80 mL) would result from assuming 1 mm³ voxels.

**09.MC5: B.** CC BY-NC 4.0 allows non-commercial use with attribution. A is commercial; C and D violate the attribution requirement.

**09.MC6: C.** `additional_resources/ProstateX-mapping.json` in `picai_labels` maps 328 PROSTATEx exams (327 subjects) to PI-CAI exams, and the TCIA PROSTATEx page says PI-CAI includes all PROSTATEx training *and* test cases, so B is wrong too. A is the misconception being tested. D confuses image geometry with patient identity. The project excludes PROSTATEx and uses Prostate-MRI-US-Biopsy (UCLA) as the external test set.

### Short answer

**09.SA1: key points.**
- **De-identification** removes or alters information that can identify a person (name, birth date, medical record number, etc.).
- **Pseudonymisation** replaces identifiers with codes (e.g. `10000`) that are not directly identifying but stay consistent.
- Pseudonymised IDs are still needed to group all studies, series and slices belonging to the same person. That grouping is what makes patient-level splitting, aggregation of slice predictions per patient, and linking images to labels possible.
- Bonus: mentions that logs must contain pseudonymised IDs only, as stated in the `setup_logging` docstring.

**09.SA2: any three, each with a matching task.**
- Case-level clinical label (csPCa / ISUP Grade Group, PI-CAI) → classification.
- PI-RADS score → classification or text construction.
- Whole-gland segmentation (PROMISE12, PI-CAI AI-derived) → segmentation, cropping.
- Zonal masks (Prostate158) → zonal segmentation, location-aware text.
- Lesion masks (PI-CAI, Prostate158) → lesion segmentation / detection, Dice.
- Lesion point coordinates (PROSTATEx findings, voxel i, j, k) → detection, patch extraction.
- Gleason Grade Group per lesion (PROSTATEx-2) → grading.

**09.SA3: key points.**
- The text is generated from structured labels (PI-RADS, ISUP, zone, PSA), not written by a radiologist describing the images.
- Calling it a "report" would overstate what we have.
- Limitations:
  - (a) it can contain the label itself, enabling shortcut learning;
  - (b) its language is far less varied than clinical language, so B1 results do not show how a model would handle authentic reports.
- That question needs Track B2, with approved, de-identified reports.

**09.SA4: key points.**
- `lesion_ISUP` skips lesions whose Gleason score is `N/A`. The ISUP values belong, in order, to the lesions with a real Gleason score. So the single ISUP value (3) belongs to **lesion 2** (Gleason 4+3, which is ISUP 3, consistent).
- Lesion 1 (PI-RADS 5) has Gleason `N/A`: it was **not sampled**. This is *missing* information, **not** a negative result. It must not be treated as "benign".
- Pairing the columns by position would wrongly give lesion 1 the ISUP 3 grade.
- Habit: documentation describes a dataset, but only the files are the dataset. Check how each column behaves on real rows, recompute derived values where possible (ISUP from Gleason), flag mismatches, and write a test for the rule. The project's parser did this and found the rule held for all 1,500 rows.
- Bonus: in `lesion_PIRADS`, `N/A` has yet another meaning (a lesion found by pathology but not seen on MRI).

### Application

**09.AP1: rubric (look for these points).**

1. **Slice-level leakage (essential):** a random split over slices puts neighbouring, near-identical slices of the same patient into both train and test. The model can recognise patients instead of cancer, so test AUROC is inflated.
2. **Studies per patient (strong answer):** PI-CAI has 1,500 cases from 1,476 patients, so even a case-level split is insufficient. Group by `patient_id`.
3. **Text leakage (essential for the retrieval part):** text containing PI-RADS/Gleason contains the label. Retrieval or zero-shot classification can succeed by word matching. Suggest an ablation that removes label words.
4. **Unit of analysis (strong answer):** evaluate at the patient level by aggregating slice scores (e.g. max), not per slice.
5. **Concrete fix:**
   - `StratifiedGroupKFold` or `GroupShuffleSplit` grouped by `patient_id`, stratified by csPCa label;
   - optionally consider centre (report per centre or leave-one-centre-out);
   - save the split file under `<data_root>/splits/` and reuse it for every experiment.

Full credit: points 1, 3 and 5. Excellent: all five.

[↑ Back to top](#)

---

## Module 10

**Research methodology** — [MODULE_10_RESEARCH_METHODOLOGY.md](../MODULE_10_RESEARCH_METHODOLOGY.md)

### Multiple choice

**10.MC1: C.** It names the data, split, method, baseline and metric, so a result could prove it wrong. A, B and D are too vague to falsify.

**10.MC2: C.** Batch size and epochs changed alongside the variable of interest (ADC input) and can affect retrieval on their own. That is a confounder. They *should* have been controlled variables (B), but in this experiment they were not.

**10.MC3: B.** This is the correct definition of a p-value. A is the most common misinterpretation: a p-value is not the probability that a hypothesis is true. C confuses the p-value with the effect size. D: statistical significance says nothing about clinical importance.

**10.MC4: C.** Removing label words tests whether retrieval depends on them, and a linear probe on image embeddings alone tests whether the images carry the signal. A, B and D do not separate image learning from word matching.

**10.MC5: B.** Mean = (0.74 + 0.77 + 0.72 + 0.79 + 0.75) / 5 = 0.754. Sample SD ≈ 0.027. Picking the best (A) is cherry-picking. Hiding the other seeds (D) is selective reporting. Reporting only the worst (C) misrepresents typical performance.

**10.MC6: C.** Lesion characterisation with expert-centred crops is **oracle-assisted**: the hardest step, finding the lesion, was done by the expert. The two numbers answer different questions. D is tempting, but the same patients do not make the tasks the same. Oracle results are reported separately and labelled as such (Module 10, section 4.8).

### Short answer

**10.SA1: key points.**
- A **baseline** is a *different, reference method* evaluated under identical conditions to show whether the new method adds value. Examples: majority class; logistic regression on PSA density; BiomedCLIP embeddings with the same linear probe.
- An **ablation** removes or changes *one component of your own method* to measure that component's contribution. Examples: T2W only vs T2W+ADC; text with vs without label words; fixed vs learned temperature.

**10.SA2: any two.**
- **Centre/scanner:** check with per-centre results or leave-one-centre-out.
- **Prostate volume:** compare to a volume-only baseline; stratify by volume.
- **PSA / PSA density in the text:** ablate the clinical numbers.
- **Slice position:** compare to a position-only baseline; evaluate at patient level.
- **Label words in annotation-derived text:** ablate them.

Each answer must say *why* the variable relates to both the input and the outcome.

**10.SA3: key points.**
- **Internal validation** uses held-out patients from the same source/dataset.
- **External validation** uses data from a different source (another hospital, scanner, protocol or dataset; in this project, develop on PI-CAI and test on Prostate-MRI-US-Biopsy).
- Performance drops because of distribution shift: different scanners, protocols, populations, prevalence and annotation practices. The model may also have learned source-specific cues.
- Strong answer: notes that a drop is hard to interpret when the datasets also differ in reference standard and population (e.g. every Prostate-MRI-US-Biopsy patient was biopsied; PI-CAI negatives include unbiopsied MRI-negatives), and that an external set must not overlap with training or pretraining data.

**10.SA4: key points.**
- InfoNCE treats the matching text as the only positive and **every other text in the batch as a negative**. For the 12 patients with equivalent descriptions, it pushes each image *away* from 11 texts that describe it equally well: these are **false negatives**.
- Problem: the loss punishes the model for a correct association, gives noisy gradients, and can distort the embedding space (images with the same findings are pushed apart). Retrieval metrics also count an equally correct text as a "miss".
- What Study 2 does (any two):
  - compare plain InfoNCE with a **multi-positive** or **supervised contrastive** loss that treats all equivalent descriptions as positives (equivalent sentences share a canonical key in the project's text generator);
  - score retrieval with equivalent texts counted as correct, and report per description class;
  - patient-aware batching (at most one sample per patient per batch);
  - paraphrase variation, while noting that paraphrases of the same facts are still equivalent.
- Bonus: explains that retrieving repeated templates is not evidence of report understanding.

### Application

**10.AP1: rubric.**

| Element | What to look for |
|---|---|
| Hypothesis | Directional and falsifiable, e.g. "T2W+ADC increases text→image Recall@5 on the test split" |
| Independent variable | Image input channels {T2W} vs {T2W, ADC} |
| Dependent variable | Recall@1/5/10 (primary metric named), both directions, N stated |
| Controlled variables | Same patient-level split file, same text, architecture, epochs, optimiser, learning rate, batch size, seeds |
| Baselines (≥ 2) | E.g. random-initialised encoder; BiomedCLIP zero-shot; chance K/N |
| Statistics | ≥ 3 seeds, mean ± SD; paired bootstrap CI of the difference on the same test patients |
| Confounder / shortcut | E.g. identical templated texts; label words in text; centre imbalance |
| Decision rule | E.g. "conclude ADC helps only if the paired 95% CI of the Recall@5 difference excludes 0" |
| Results template | Includes the number, CI, baseline comparison and population, e.g. "On n = … test patients, T2W+ADC achieved Recall@5 of … (95% CI …) vs … for T2W only (paired difference …)." |

Full credit requires the variables, a decision rule stated **before** seeing results, and seeds/CI.

[↑ Back to top](#)

---

## Module 11

**Evaluation metrics** — [MODULE_11_EVALUATION_METRICS.md](../MODULE_11_EVALUATION_METRICS.md)

### Multiple choice

**11.MC1: B.** Accuracy = 180 / 200 = 0.90 (all negatives correct). Sensitivity = 0 / 20 = 0 (every cancer missed). This is the accuracy trap.

**11.MC2: A.** Precision = TP / (TP + FP) = 30 / 50 = 0.60.
- B (0.75) is recall = 30 / 40.
- C (0.875) is specificity = 140 / 160.
- D (0.85) is accuracy = 170 / 200.

**11.MC3: B.** This is the ranking interpretation of AUROC.
- A confuses AUROC with accuracy.
- C is wrong: AUROC depends only on the *order* of scores.
- D describes AUPRC's chance level. AUROC's chance level is 0.5.

**11.MC4: A.** Dice = 2 × 5 / (10 + 10) = 0.50. Union = 10 + 10 − 5 = 15, so IoU = 5 / 15 = 0.33. Check: 2 × 0.33 / 1.33 ≈ 0.50.

**11.MC5: B.** Chance Recall@K = K/N: with 10 candidates, 0.50 is chance level; with 1,000 candidates it is far above chance (0.005). For our templated text, the number of *distinct* texts also matters.

### Short answer

**11.SA1: key points.** Any correct example works. For instance: 1,000 patients with 3% csPCa; "always negative" gives accuracy 0.97 with sensitivity 0. Accuracy is dominated by the majority class, so it can look excellent while the clinically important class is ignored. Better choices: sensitivity/specificity, AUROC, AUPRC, macro-F1, and comparison to the majority baseline.

**11.SA2: key points.**
- With a random ranking, positives are spread evenly through the list, so precision at any recall level is about the fraction of positives in the list, i.e. the prevalence.
- Therefore the same AUPRC value means very different things at different prevalences. For example, 0.30 is poor at 28% prevalence but ten times better than chance at 3% prevalence.
- Hence AUPRC must always be reported with prevalence.

**11.SA3: key points.**
- The test set must estimate performance on *new* patients.
- If the threshold is tuned to maximise a metric on the test set, the test data has influenced the model. The reported number is then optimistically biased and will not hold on new data.
- Choose the threshold on validation (e.g. the threshold giving 90% sensitivity), then apply it unchanged to the test set.

### Application

**11.AP1: rubric.**

**(a) Classification.**
- Primary metric: AUROC with 95% bootstrap CI.
- Unit of analysis: **patient**, with slice scores aggregated (e.g. max). Slice-level is acceptable only if justified and labelled.
- Also report: AUPRC + prevalence; sensitivity/specificity at a validation-chosen threshold; n and n_positive; a majority/clinical baseline.
- Pitfall: slice-level leakage; patients with multiple studies; a centre confounder; AI-derived vs human labels.

**(b) Retrieval.**
- Primary metric: Recall@1/5/10 in both directions.
- Also report: N candidates, chance level K/N, the number of distinct texts.
- Pitfall: identical templated texts make "wrong" retrievals ambiguous; label words in annotation-derived text allow shortcut matching.

**`save_results` dict:** must include `"unit"` and `"n"` (required by the `ExperimentRun.save_results` docstring). Strong answers also include `n_positive`/`prevalence`, the CI and `threshold_source`. For example:

```python
{"unit": "patient", "n": 300, "n_positive": 85, "prevalence": 0.283,
 "auroc": 0.70, "auroc_ci95": [0.64, 0.76], "auprc": 0.50,
 "threshold_source": "validation, sensitivity=0.90", "sensitivity": 0.86, "specificity": 0.41}
```

Full credit: correct primary metrics, patient-level unit for (a), N/chance for (b), and `unit` + `n` in the dict.

[↑ Back to top](#)

---

## Module 12

**Project architecture** — [MODULE_12_PROJECT_ARCHITECTURE.md](../MODULE_12_PROJECT_ARCHITECTURE.md)

### Multiple choice

**12.MC1 — B.** At commit `9db496e` (Phase 3, checkpoint 2) the repository has the foundation plus `data/`, `evaluation/`, `models/` (`cnn3d.py`, `clip_adapters.py`) and `training/` (the E1 CNN baseline and cross-validation). There is still **no model registry and no contrastive (InfoNCE) training loop**: those are Phase 4, which needs the project lead's review before it starts. A fails with an import error (`prostate_vlm.models.registry` does not exist, and `prostate_vlm.training` only trains the supervised CNN). C creates misleading placeholders, which the project rule forbids. D is wrong because ARCHITECTURE.md describes plans, not guarantees.

**12.MC2 — C.** `${env:NAME,default}` falls back to the default `data`. `ProjectPaths.from_config` then resolves the relative path against the project root. A would only happen if there were *no* default. B is wrong because interpolation runs inside `load_config`. D is wrong because relative paths are resolved against the project root, not the working directory.

**12.MC3 — B.** The ID is `<UTC timestamp>_<slug>_<config hash>`. Because `seed` is part of the config, the hashes differ, and the timestamps differ too unless both runs are created in the same second. D would only occur if the entire ID, including timestamp and hash, were identical.

**12.MC4 — B.** `ExperimentRun` only defines the `log_file` path. The file is created when logging is configured to write there. A is wrong because this is documented behaviour, not a bug. C is wrong because git-ignoring does not delete files. D is wrong because `save_results` writes `results/<name>.json`, not a log.

**12.MC5 — B.** The hygiene test checks that sample paths for sensitive formats are ignored, and CI runs it on every PR. No ignore list catches every possible file, though. C is wrong because pushed branches on a public repository are world-visible and persist in history. D is false because the repository is public.

### Short answer

**12.SA1 — Key points:** The top-level `data/` is the *data root*: the place on disk where datasets are stored (raw, interim, processed, annotations, splits). It is configurable via `PROSTATE_VLM_DATA_ROOT`. `src/prostate_vlm/data/` is *code* (loaders, preprocessing, QA, patient-level splitting, annotation-derived text), added in Phase 2. It reads from the data root but contains no data. `data/` is git-ignored because its contents are patient data or derived from it, may be restricted by licenses, and are large. Only `README.md` is tracked, to document the rules. Full credit requires distinguishing data from code **and** giving the privacy/licensing reason.

**12.SA2 — Key points:** `commit: null` means no commit hash could be recorded, e.g. the repository had no commits yet (true before the Phase 0 commit) or Git was unavailable. `dirty: true` means the working tree had uncommitted changes, so the code that ran is not exactly any recorded commit. For reported results, the code version must be recoverable. Therefore commit first, then run from a clean tree, so `metadata.json` points to the exact code. `dirty: true` happens whenever files are modified or untracked (e.g. new docs not yet committed). Mentor should look for: both meanings, a plausible cause for each, and the reproducibility consequence.

**12.SA3 — Key points:** Components should appear only with real functionality and tests (ARCHITECTURE.md). Harms include:
- Readers or students believe a feature exists and build on it.
- Import statements "work" but do nothing, which hides errors.
- Documentation drifts from reality.
- Reviewers cannot tell finished from unfinished code.

Any one well-explained harm earns credit.

### Application

**12.AP1 — Rubric (10 points):**

- (a) **2 pts.**
  - **Check first:** Recall@K already exists as `retrieval_recall_at_k` in `src/prostate_vlm/evaluation/probes.py` (Phase 3). It handles several correct texts per image and reports the chance level. The right answer is to **reuse it**, not to write a second version.
  - If something is genuinely missing (e.g. text→image recall), propose an addition to `evaluation/` *with tests, after mentor agreement*. That is how new code lands in `src/`. Do not create a parallel package or copy the function into a script.
  - Exercise-only code belongs in the onboarding exercise/solution area.
  - (Before Phase 3 the evaluation package did not exist; answers written for that state, "put it in the onboarding area and propose a package", get 1 of 2 points.)
- (b) **2 pts.** Load the config with `load_config("configs/base.yaml", ...)`, build `ProjectPaths.from_config(cfg)`, and use `paths.runs` (or `paths.output_root`). No absolute paths; machine-specific values come from environment variables or `configs/local*.yaml`.
- (c) **2 pts.** Commit the code first (clean tree), call `seed_everything(cfg["seed"])`, and create `ExperimentRun.create(cfg, name=..., runs_root=paths.runs)`. Optionally use `setup_logging(log_file=run.log_file)` and `log_metrics`. Mention the experiment ID in the PR.
- (d) **2 pts.** `save_results` with the metric values (e.g. `recall@1`, `recall@5`), the direction (image→text / text→image), `unit` (patient or sample), `n`, the split and the data description (synthetic onboarding data, seed). Credit is lost if `unit`/`n` are missing.
- (e) **2 pts.** `pytest -q`, `ruff check .`, `ruff format .`, inspect `git status`/`git diff`, and confirm no data or arrays are added. A test for the metric on a hand-computed toy example is a strong bonus.

[↑ Back to top](#)

---

## Module 13

**Reproducible experiments** — [MODULE_13_REPRODUCIBLE_EXPERIMENTS.md](../MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

### Multiple choice

**13.MC1 — C.** The repository is public and Git history keeps every pushed commit, so the token must be considered leaked and revoked. The mentor must be told at once. A is wrong because deletion only affects later snapshots. B is forbidden on `main`, does not remove copies others may already have, and would not fix the leaked secret anyway. D hides nothing.

**13.MC2 — B.** PyYAML follows YAML 1.1, in which `1e-4` without a decimal point is not recognised as a float. The project's `_ConfigLoader` adds a resolver so it becomes a float, and `test_scientific_notation_parsed_as_float` checks this. A is only true for the project loader. No error is raised (C), and it does not become an integer (D).

**13.MC3 — C.** The base is merged first. The child's nested `training` section is merged key by key, so `lr` becomes 0.001 while `epochs: 5` is inherited. The override then sets `epochs` to 10. B is wrong because nested mappings are merged, not replaced (only lists and scalars are replaced).

**13.MC4 — B.** This matches the docstring: some CUDA operations only warn when no deterministic implementation exists, and full bitwise reproducibility is not guaranteed across hardware or library versions. Deterministic mode is usually *slower*, so D is wrong.

**13.MC5 — C.** Small, focused, tested and described PRs are the project standard. A mixes unrelated changes and includes data, which is forbidden. B bypasses review and CI. D gives the reviewer nothing to check against.

### Short answer

**13.SA1 — Key points (all five needed for full credit):**

| Ingredient | What records or controls it |
|---|---|
| Code | Git commit + dirty flag in `metadata.json` |
| Environment | Virtual environment, `requirements.txt` lock, package versions in `metadata.json`, `docs/ENVIRONMENT.md` |
| Configuration | YAML config, resolved `config.yaml` in the run directory, config hash |
| Randomness | Seed via `seed_everything`, recorded in config/metadata |
| Data | Dataset version and patient-level split files (Phase 2, planned; `data/splits/`) |

**13.SA2 — Key points:**

Why one run is weak evidence:
- A single seed is one sample, and 0.02 may be within seed-to-seed variation.
- The comparison may be confounded if anything else differed.
- The synthetic data is small.

What to ask for:
- Several seeds (e.g. 3–5) per setting, reporting mean ± SD (or a confidence interval).
- The same patient-level split for both settings.
- Clean commits and experiment IDs.
- `config.yaml` diffs showing that only the temperature setting differs.
- Results saved with `unit` and `n`.
- Ideally, evaluation on a held-out test set that was not used for selecting settings.

**13.SA3 — Key points:**
- Machine-specific values (data location, batch size that fits a laptop) differ per person.
- `configs/local*.yaml` is git-ignored, and environment variables live outside the repository.
- Each person can therefore adapt settings without changing shared files.
- Editing `base.yaml` would change everyone's experiments and their config hashes.
- Hardcoded paths break on other machines and can leak usernames into a public repository.
- Missing variables without defaults raise `ConfigError`, so nothing is silently guessed.

### Application

**13.AP1 — Rubric (10 points):**

- **Branch and commits (1 pt).** Use `git switch -c exp/t2-vs-t2adc-ablation` from an up-to-date `main`, and commit the configs and code *before* running.
- **Configs (2 pts).**
  - A shared child config inheriting `base.yaml` (or two configs differing only in the input-channel setting).
  - The variant is selected by a dotted override, e.g. `"model.inputs=[t2w]"` vs `"model.inputs=[t2w,adc]"`; any clearly named key is acceptable.
  - Machine-specific values go in `configs/local*.yaml` or environment variables.
- **Seeds (2 pts).** The same set of ≥3 seeds for both variants, set via `seed_everything`.
- **Recording (2 pts).**
  - One `ExperimentRun` per variant × seed, created from a clean tree.
  - `log_metrics` for train/val.
  - `save_results` including the metrics (e.g. Recall@1/5 in both directions), `unit`, `n`, the split and the data description.
- **Experiment record (2 pts).** The PR includes the Module 13 template: question, experiment IDs, commit, dataset/split, configuration, mean ± SD per variant, comparison and limitations (synthetic data, small n, templated text).
- **Held constant (1 pt).** Any of the following, with a reason:
  - the same patient-level split, so differences are not due to different test patients;
  - the same training budget (epochs) and hyperparameters, so only one independent variable changes (otherwise a confound, Module 10);
  - the same seeds;
  - the same evaluation protocol.

[↑ Back to top](#)

---

## Module 14

**Baselines and fair evaluation** — [MODULE_14_BASELINES_AND_EVALUATION.md](../MODULE_14_BASELINES_AND_EVALUATION.md)

### Multiple choice

**14.MC1: B.** A baseline result is read as a *difference*. On the same patients, the frozen VLM features plus a probe do worse than a CNN trained directly on the labels.
- A ignores the baseline: being above chance is not enough.
- C has no evidence behind it: the CNN's score is on held-out test patients.
- D is wrong: both are scored on the same patients and the same metric, which is exactly what makes them comparable (same cohort hash; compare with `delong_test` or a paired bootstrap).

**14.MC2: B.** The encoder is frozen; only the logistic regression is fitted (on train). `C` is chosen on validation (`LinearProbe.fit(x_train, y_train, x_val, y_val)`). C makes the test score optimistic. D describes zero-shot classification.

**14.MC3: C.** With two classes, P(csPCa) = sigmoid(scale × (cos_csPCa − cos_no)). A positive scale does not change the *order* of patients, so AUROC is unchanged. The probabilities become less extreme, which shows they are not calibrated risks.

**14.MC4: B.** Of 1,000 people, 100 have csPCa → 90 TP; 900 do not → 810 TN and 90 FP. PPV = 90 / (90 + 90) = 0.50. (Library: `ppv_npv_at_prevalence(0.9, 0.9, 0.1)` gives 0.500.) A confuses PPV with sensitivity; D is roughly the NPV (810 / 820 = 0.988).

**14.MC5: A.** All questions: 10 / 20 = 0.50 (abstain and invalid count as not correct). Answered: 10 / (10 + 4) = 0.714. Both must be reported, plus the abstain rate (5 / 20 = 0.25) and invalid rate (1 / 20 = 0.05).

**14.MC6: C.** Every image retrieves a copy of the most common text, which is "correct" for every exam that has that text: 1,095 / 1,500 = 0.73. A is the chance level with unique texts; B would be a random choice among 4 distinct texts. This is why recall on these texts must be reported with the number of distinct texts and a chance level.

### Short answer

**14.SA1: key points.**
- The lock fixes the **model** (name/checkpoint), the **decision threshold** (chosen on development data), the **preprocessing version**, and the **external cohort** (name and content hash).
- Each of these, if chosen after seeing external results, would let the external data influence the model. The external estimate would then be optimistic and no longer an honest test of generalisation. Changing the cohort (dropping or relabelling exams) could also make results look better.
- `require_external_lock` raises `ProtocolError` if there is no lock, or if any fixed item differs (e.g. a re-tuned threshold). Locks are write-once: `lock_external_protocol` raises `ProtocolError` if a lock already exists.
- Strong answers add: evaluate once, and report a performance drop rather than "fixing" it.

**14.SA2: key points.**
- AUPRC's chance level equals the prevalence: about 0.28 on PI-CAI and 0.51 externally.
- 0.55 is about 0.27 above chance on PI-CAI; 0.60 is only about 0.09 above chance externally. The external number may actually reflect *weaker* discrimination.
- Compare **AUROC** (with CIs), which does not depend on prevalence. If PPV/NPV are needed, compare them at the same reference prevalence (`threshold_metrics(..., reference_prevalence=...)`).
- Full credit also notes that the populations differ in more than prevalence (all external patients were biopsied; different scanners), so even AUROC differences reflect case mix as well as the model.

**14.SA3: key points.**
- InfoNCE treats every other text in the batch as a negative. Label-free text without numbers collapses to 4 distinct texts for 1,500 exams, and 73% share one text. In a batch of 32, an exam with that text has about 23 batch-mates with an identical text, each wrongly treated as a negative: a **false negative**. Identical texts have identical embeddings, so the training target cannot even be met.
- Alternatives: **multi-positive contrastive loss** (all items with the same text key are positives), **supervised contrastive learning / SupCon** (all items with the same label are positives), and **structured-label supervision** (use the fields as labels directly; experiment E3).
- What is known: **none has yet been shown to work on this project's data**. Contrastive training is Phase 4, which needs the project lead's review before it starts. An answer claiming one of them "solves" the problem is incorrect.
- Bonus: even "label-free" text carries a weak label signal (csPCa rates of 25–49% across the 4 texts).

**14.SA4: key points.**
- Advantages of rules (any one): reproducible (the same answer always gets the same score), auditable (you can see why), they do not drift with a judge model's version, and they cannot be fooled by persuasive wording.
- Weakness of rules shown in P2.7: the unsupported-finding check matches words, not meaning, so "Yes. There is no extraprostatic extension." is flagged as an unsupported finding even though it *denies* extraprostatic extension. Also accept the general point that any fixed rule set misses some phrasings, which is why the rules are refined and a sample is checked by hand. (Older versions of the scorer also mis-read "Yes - unclear margins." as an abstention; the current rules read the first sentence first and count an abstain phrase only before the answer.)
- Mitigation: rules and answer sets are fixed before seeing outputs, and a person checks a sample of scored answers.

### Application

**14.AP1: rubric (10 points).**

- **Baselines (2 pts).** Chance and majority class; optionally a clinical-only model; **E1, the supervised 3D CNN, on the same cohorts**, because a VLM is only interesting if it beats a plain supervised model trained on the same patients (Module 14, section 4.2). If available, a general-domain model with the same backbone (Module 10, section 4.2).
- **Zero-shot and probe (2 pts).** Prompts, or a prompt ensemble, chosen on development data; all prompt variants reported with `prompt_sensitivity`. Probe: fitted on the training cohort, `C` chosen on validation, applied once to test. The encoder stays frozen.
- **Input selection (1 pt).** A fixed, label-independent rule: whole volume, a fixed central slab, or slices covering the anatomical gland. **No** lesion masks for detection (Module 10, section 4.8).
- **Threshold and lock (1 pt).** Threshold chosen on validation (e.g. sensitivity ≥ 0.9). Before external evaluation: `lock_external_protocol` with model, threshold, preprocessing version and cohort hash. External evaluated once.
- **Metrics and prevalence (2 pts).** Patient-level AUROC with bootstrap 95% CI (primary); AUPRC with prevalence stated (chance 0.28 vs 0.51); sensitivity, specificity, PPV and NPV at the locked threshold, with PPV/NPV also at a common reference prevalence; n and n positive.
- **Comparison with E1 (1 pt).** Same cohort (checked with `check_same_cohort`); `delong_test` or `paired_bootstrap_difference` on the same patients; no claim from overlapping or non-overlapping single CIs alone.
- **Not clean (1 pt).** Any of: the model may have seen PI-CAI or Prostate-MRI-US-Biopsy during pretraining (pretraining overlap); preprocessing differs from what the model was trained on; the external reference standard and population differ.

Deduct for: tuning anything on the test or external cohort; lesion-guided slice selection in detection; comparing PPV/AUPRC across cohorts as model quality.

[↑ Back to top](#)

---

## Module 15

**Validation, uncertainty and honest results** — [MODULE_15_VALIDATION_AND_HONEST_RESULTS.md](../MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

### Multiple choice

**15.MC1: B.** Selection bias, the "winner's curse" (Module 15, section 4.4). Each epoch's validation AUROC on 42 positives is noisy, and the maximum of 40 noisy values is biased upward. In exercise P3.2, a model whose true AUROC is 0.70 at every epoch still gets a selected validation score of about 0.74, and a gap above 0.08 in about a quarter of simulated studies.
- A is possible in principle, but nothing points to it, and it is not needed to explain the gap.
- C is impossible: the test set was not used for training or selection.
- D: the same code computes both numbers.

**15.MC2: C.** The mean per-fold AUROC, smoothed with a 3-epoch moving average, over 5 fixed patient-level folds of the development pool (EVALUATION_PROTOCOL.md §4.3).
- A and B are never used for selection.
- D is protocol v1, which was replaced.

**15.MC3: B.** 1/42 = 0.024, so sensitivity falls from 38/42 = 0.905 to 37/42 = 0.881. This is why a threshold fitted on 42 positives is noisy, and why E1's test sensitivities were 0.84–0.92 instead of 0.90.

**15.MC4: B.** They are different sources of uncertainty (EVALUATION_PROTOCOL.md §4.6).
- A is wrong: the bootstrap resamples patients for one fixed model, so it says nothing about retraining.
- C: "small" can only be known by running several seeds, and the protocol requires at least 3.
- D mixes two different quantities.

**15.MC5: B.** 468 of 1,075 negatives (43.5%) were never biopsied, and all of them had PI-RADS ≤ 2. For them, the MRI read *is* the label, so PI-RADS partly predicts itself.
- On biopsy-verified patients (n = 304, 126 positive), the label is independent of the read, and the AUROC is 0.776.
- D is false: AUROC does not systematically fall with sample size; only its CI widens.

**15.MC6: B.** Sequence naming is about overall image appearance (T2W and ADC look very different). csPCa needs small details inside the gland. Note also that BiomedCLIP called HBV "ADC" 90% of the time.
- A is not supported: all 5 prompt pairs and their ensemble were near chance.
- C: the HBV zero-shot AUROC was also near chance (0.489 and 0.507).
- D: no fine-tuning result exists; frozen-feature probes reached only 0.637–0.709, no better than gland volume.

### Short answer

**15.SA1: key points.** Any three of these, each with the problem it fixes:
- **Patient-level folds.** All exams of a patient are in one fold, so a model is never tested on a patient it trained on (leakage).
- **Stratified folds with 58–59 positives each, and all 292 positives held out once.** Selection uses far more positives than v1's 42, so it is less noisy.
- **Fixed folds shared by all models and seeds** (hash `038b0d23825d504b`). Comparisons are paired: differences come from the models, not from different splits.
- **Epoch = argmax of the 3-epoch moving average of the mean fold AUROC.** Averaging and smoothing reduce the "best of 40 noisy numbers" optimism.
- **Threshold transfer** (choose on 4 folds, apply to the 5th). This *measures* how a threshold behaves on new patients, instead of assuming it keeps 0.90 sensitivity.
- **Pre-declared and committed before test.** The rules cannot be changed after seeing the answer. The test cohort only reports and never chooses.

Strong answers mention that the test cohort was already observed in checkpoint 1, so it is no longer called "untouched".

**15.SA2: key points** (PRETRAINED_ENCODER_VERIFICATION.md §4):
- **ProFound.**
  - PI-CAI: **confirmed** in its self-supervised pretraining.
  - UCLA: **unknown, high risk** (a TCIA collection is not named).
  - Description: a PI-CAI result is not evidence of generalisation, and a UCLA result must state the unresolved overlap.
- **Triad.**
  - Pretrained on **both** PI-CAI and UCLA (confirmed).
  - Description: neither cohort is independent for Triad.
- **ProViCNet.**
  - **Not trained** on either; trained on Stanford data only.
  - Its **authors evaluated it on both**.
  - Description: "not trained on, but previously evaluated on by the model's authors". That is weaker than a never-seen cohort, because design choices may have been influenced by those results.
- Key idea: "independent" or "external" must be earned by checking, not assumed.

**15.SA3: key points.**
- **What it shows.** One number with no training does about as well as every image model. The probes do not differ significantly from volume (all DeLong p ≥ 0.08), and their scores correlate with small gland size (Spearman 0.33–0.71). So an AUROC near 0.70 is not evidence that a model "sees cancer". Much of the signal could be coarse anatomy.
- **What it does not show.** That the models use *only* size. The CNN still reaches about 0.59–0.75 within volume tertiles, so it uses some other information. It also does not show *why* small glands carry higher risk in PI-CAI.
- **The three pre-declared analyses:**
  1. DeLong test against volume alone, on the same patients;
  2. AUROC within volume tertiles, with cut points from development data;
  3. incremental value of [volume + model score] over [volume], from development CV.
- Bonus: the direction (smaller = higher risk) was fixed on development data; volume is a legitimate label-independent feature, not leakage.

**15.SA4: key points.**
- **Compared (any four):** dataset and cohort hashes; package versions, driver and GPU; best-epoch weights (bitwise); all 40 epochs' loss and validation AUROC; best epoch and threshold; prediction files (byte-identical); evaluation metrics including bootstrap CIs (test AUROC 0.7010 in both).
- **Why it was needed.** The original run was made from code with uncommitted changes (`dirty`). So the recorded commit alone could not prove which code produced it. The rerun used clean commit `7b29e62` (`git.dirty = false`).
- **Not identical:** the training time (475 s vs 453 s). Wall-clock time depends on other GPU load, so it is reported but is not part of the result.

### Application

**15.AP1: rubric (10 points).**

- **Choice of `C` (2 pts).** Choosing `C` by test AUROC uses the test set for selection, so 0.73 is optimistically biased, like E1-a's 0.789 validation score. Under v2, `C` is chosen by the mean per-fold AUROC over the same 5 development CV folds. The probe is then refitted on the development pool, the choice is recorded in the registry, and test is scored once. The test cohort has also already been observed, so it cannot be called untouched.
- **Missing comparisons (3 pts, 1 per item, maximum 3):**
  - E1 (the CNN baseline) with DeLong or a paired bootstrap on the same 444 patients;
  - gland volume alone (DeLong, within-tertile AUROC, incremental value);
  - the highest PI-RADS as a context reference, not a competitor;
  - the CLIP probes.

  "The CIs overlap" is not a comparison.
- **Pretraining (1 pt).** Check whether the encoder's pretraining data included PI-CAI or the UCLA cohort. If it did, a PI-CAI result does not show generalisation.
- **Biopsy-verified subset (1 pt).** 43.5% of negatives were labelled from a low PI-RADS read without biopsy. Report the AUROC on the biopsy-verified patients (n = 304) to check that the model is not just learning the MRI-read labelling rule.
- **Generalisation (1 pt).**
  - At least 3 training seeds (mean ± SD), separate from the bootstrap CI.
  - Then a single evaluation of the external cohort, after an external lock.
- **Rewritten claim (2 pts).** The rewrite should give the measurement with its conditions and the missing checks, and contain no "understands" and no "generalises". For example: "On 444 PI-CAI test patients (one seed), the probe reached AUROC 0.73 (0.68–0.78). Comparisons with the CNN baseline and gland volume, multiple seeds and external validation are pending."

Deduct for: tuning anything else on test; claiming equality or superiority from overlapping CIs; describing an overlapping cohort as external.

[↑ Back to top](#)

---
