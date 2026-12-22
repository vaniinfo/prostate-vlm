# Knowledge Checks

These questions help you and your mentor find gaps in your understanding. Most of them test *understanding*: applying an idea to a new situation, explaining why, or spotting a mistake. Few of them test memorization.

**How to use them**

- Attempt a module's questions **after** finishing the module, without notes first. Then check the module for anything you were unsure about.
- Write short answers in your own words. Two to five sentences is usually enough.
- Application questions describe realistic Prostate-VLM situations. There is often more than one good answer. What matters is your reasoning.
- Bring your answers to your mentor check-in. The answer key is held by mentors (in `solutions/`). Please don't look at it before you've tried. You learn far more from discussing a wrong answer than from reading a right one.
- A rough guide to being ready to move on: at least 4/5 multiple-choice questions correct, and short answers that a mentor judges to contain the key ideas.

Question IDs look like `08.MC3` (Module 08, multiple choice 3), `08.SA1` (short answer 1), and `08.AP1` (application).


| [01](#module-01) | [02](#module-02) | [03](#module-03) | [04](#module-04) | [05](#module-05) | [06](#module-06) | [07](#module-07) | [08](#module-08) | [09](#module-09) | [10](#module-10) | [11](#module-11) | [12](#module-12) | [13](#module-13) | [14](#module-14) | [15](#module-15) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

## Module 01

**Medical imaging** — [MODULE_01_MEDICAL_IMAGING.md](MODULE_01_MEDICAL_IMAGING.md)

### Multiple choice

**01.MC1** A research team wants to image soft-tissue differences *inside* the prostate without exposing patients to ionizing radiation. Which modality best fits both requirements?

- A. CT
- B. X-ray radiography
- C. MRI
- D. PET/CT

**01.MC2** Why does a plain X-ray image make it hard to judge the depth of structures?

- A. X-rays cannot pass through soft tissue.
- B. It is a 2D projection, so everything along each X-ray path overlaps in one pixel.
- C. X-ray detectors only record bone.
- D. X-ray images are always low resolution.

**01.MC3** Which statement about image intensity units is correct?

- A. MRI T2W intensities are standardized across scanners, like Hounsfield units.
- B. CT uses Hounsfield units, where water is defined as 0.
- C. Ultrasound intensities are in mSv.
- D. All modalities produce intensities in the same physical unit.

**01.MC4** A clinician wants to guide a biopsy needle into the prostate in real time. Which modality is typically used for the live guidance?

- A. Transrectal ultrasound (TRUS), possibly fused with a previously acquired MRI
- B. CT
- C. PSMA PET
- D. Plain X-ray

**01.MC5** A general-purpose image model trained on internet photos performs poorly on prostate MRI. Which explanation is *most* consistent with this module?

- A. MRI images are always lower resolution than photos.
- B. Medical images are 3D, grayscale, use modality-specific contrast mechanisms, and often lack standardized intensity units, so they differ systematically from photos.
- C. The model needs more colour channels.
- D. MRI uses ionizing radiation, which corrupts pixel values.

### Short answer

**01.SA1** Explain the term "contrast mechanism" and give the contrast mechanism of CT and of MRI in one sentence each.

**01.SA2** List two advantages and two disadvantages of MRI compared with CT for prostate imaging.

**01.SA3** Explain why an imaging finding is not the same as a diagnosis. Use prostate cancer as the example.

### Application

**01.AP1** A new team member proposes adding a public chest X-ray dataset to pre-train the Prostate-VLM image encoder "because more medical images always help". Write a short response (5–8 sentences) explaining the differences between chest X-ray and prostate MRI data that could limit how much this helps. Then suggest one way the team could test the idea experimentally instead of assuming the answer.

[↑ Back to top](#)

---

## Module 02

**Prostate anatomy and cancer** — [MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)

### Multiple choice

**02.MC1** A lesion is described as being in the "posterolateral outer gland, near the rectum, at the mid-gland level". Which zone is it most likely in?

- A. Transition zone
- B. Anterior fibromuscular stroma
- C. Peripheral zone
- D. Central zone at the apex

**02.MC2** Patient X has a biopsy result of Gleason 3+4; patient Y has Gleason 4+3. Which statement is correct?

- A. Both are ISUP Grade Group 2 because both scores equal 7.
- B. X is Grade Group 2 and Y is Grade Group 3; both count as csPCa under the ISUP ≥ 2 definition.
- C. X is not csPCa, but Y is.
- D. Neither is cancer because 7 is below the threshold of 8.

**02.MC3** Two patients both have PSA = 7 ng/mL. Patient P has a 70 mL prostate, and patient Q has a 28 mL prostate. Which is true?

- A. Both have the same cancer risk because PSA is identical.
- B. P has PSA density 0.10 and Q has 0.25. Q's PSA is less explained by gland size, which raises suspicion, but neither value is a diagnosis.
- C. P has the higher PSA density because the gland is larger.
- D. PSA density confirms cancer when it exceeds 0.15.

**02.MC4** A dataset column is named `pirads`. A teammate wants to call it "the cancer ground truth". What is the best response?

- A. Agree: PI-RADS is the reference standard.
- B. Disagree: PI-RADS is a radiologist's imaging-based suspicion score. Cancer status and grade come from histopathology (or, for some negatives, follow-up).
- C. Agree, as long as PI-RADS ≥ 3.
- D. Disagree, because PI-RADS is computed by AI.

**02.MC5** Why is the transition zone generally harder to assess for cancer than the peripheral zone?

- A. The TZ contains no glandular tissue.
- B. Benign prostatic hyperplasia (BPH) in the TZ creates heterogeneous nodules that can resemble cancer, and BPH also raises PSA.
- C. MRI cannot image the TZ.
- D. Cancer never occurs in the TZ.

### Short answer

**02.SA1** Explain what "clinically significant prostate cancer" means, give the PI-CAI definition, and explain why comparing results across papers requires checking this definition.

**02.SA2** A biopsy of a PI-RADS 4 lesion is negative (no cancer found). Give two possible explanations and what this implies for how we treat "negative" labels in a dataset.

**02.SA3** Fill in a "who says what" chain for one patient: name the role that produces each of PSA, PI-RADS, and ISUP Grade Group, and classify each as risk factor, imaging suspicion, or pathological diagnosis.

### Application

**02.AP1** You are asked to create the binary label `cspca` for a new dataset whose spreadsheet has columns `gleason_primary`, `gleason_secondary`, `pirads`, and `biopsy_done` (yes/no). Some patients with `pirads` ≤ 2 were never biopsied. Describe step by step how you would build the label, which patients you would include or flag, and what assumptions you would document for the research team. Include at least one decision you would escalate to your mentor instead of making yourself.

[↑ Back to top](#)

---

## Module 03

**MRI fundamentals** — [MODULE_03_MRI_FUNDAMENTALS.md](MODULE_03_MRI_FUNDAMENTALS.md)

### Multiple choice

**03.MC1** A focal area in the peripheral zone is bright on the high-b-value DWI image and dark on the ADC map. What does this pattern most directly indicate?

- A. T2 shine-through
- B. Restricted water diffusion, a typical feature of densely cellular tissue such as many cancers
- C. Fluid collection
- D. Haemorrhage, which is always bright on DWI

**03.MC2** A voxel has signal S₀ = 1000 at b = 0 and S = 368 at b = 1000 s/mm². Using ADC = ln(S₀/S_b)/b, what is its ADC approximately?

- A. 0.368 mm²/s
- B. 1.0 × 10⁻³ mm²/s (≈ 1000 × 10⁻⁶ mm²/s)
- C. 2.7 mm²/s
- D. 632 × 10⁻⁶ mm²/s

**03.MC3** According to PI-RADS v2.1, which sequence is *dominant* for scoring transition zone lesions, and why?

- A. DWI, because the TZ never shows restricted diffusion
- B. DCE, because the TZ enhances early
- C. T2W, because BPH nodules commonly restrict diffusion too, so shape and margins on T2W discriminate better
- D. T1W, because cancer is bright on T1W

**03.MC4** A T2W volume (NumPy order z, y, x) has shape (24, 384, 384) and spacing (3.0, 0.5, 0.5) mm. What physical region does it cover?

- A. 24 mm × 384 mm × 384 mm
- B. 72 mm × 192 mm × 192 mm
- C. 8 mm × 768 mm × 768 mm
- D. 3.0 mm × 0.5 mm × 0.5 mm

**03.MC5** A student normalizes T2W and ADC volumes the same way, dividing each volume by its own maximum. Which concern is most valid?

- A. None. Normalization is always identical across sequences.
- B. ADC is quantitative (physical units), so per-image max-scaling may discard meaningful absolute differences, whereas T2W intensities are arbitrary and usually *need* per-image normalization.
- C. T2W is quantitative and ADC is arbitrary, so the student has it backwards.
- D. Dividing by the maximum changes the image shape.

### Short answer

**03.SA1** Explain why ADC maps are useful in prostate MRI. Include what ADC measures, its unit, how cancers typically appear, and one advantage over looking at DWI alone.

**03.SA2** Explain the difference between mpMRI and bpMRI, and state which one the PI-CAI dataset uses and what is therefore missing from it.

**03.SA3** Give three reasons why different MRI sequences of the same patient provide complementary information, and one practical data-processing consequence of combining them in a model.

### Application

**03.AP1** Your team wants to feed T2W, ADC, and high-b DWI from PI-CAI to a CNN as three input channels of one 3D array. A teammate simply stacks the three arrays with `np.stack([t2w, adc, hbv])`, but the code crashes on some cases and "works" on others. Explain (a) why it might crash, (b) why it can be *wrong* even when it doesn't crash, (c) what preprocessing steps are needed (in words, not code), and (d) how you would check visually that the channels are aligned.

[↑ Back to top](#)

---

## Module 04

**Python and PyTorch** — [MODULE_04_PYTHON_AND_PYTORCH.md](MODULE_04_PYTHON_AND_PYTORCH.md)

### Multiple choice

**04.MC1** You load a PI-CAI-style `.mha` file with SimpleITK. `img.GetSize()` returns `(384, 384, 19)` and `img.GetSpacing()` returns `(0.5, 0.5, 3.0)`. What is `sitk.GetArrayFromImage(img).shape`, and how thick is each slice?

- A. `(384, 384, 19)`; 0.5 mm
- B. `(19, 384, 384)`; 3.0 mm
- C. `(19, 384, 384)`; 0.5 mm
- D. `(384, 19, 384)`; 3.0 mm

**04.MC2** A lesion mask contains 120 voxels. The voxel spacing is (3.0, 0.5, 0.5) mm. What is the lesion volume?

- A. 120 mm³
- B. 0.36 mL
- C. 0.09 mL
- D. 90 mL

**04.MC3** You want to pass one T2W slice of shape `(256, 256)` into `nn.Conv2d(in_channels=1, ...)`. Which shape must the input tensor have?

- A. `(256, 256)`
- B. `(1, 256, 256)`
- C. `(1, 1, 256, 256)`
- D. `(256, 256, 1, 1)`

**04.MC4** A student's slice display looks almost uniformly grey, apart from a few bright dots. What is the most likely fix?

- A. Switch to a rainbow colour map so differences stand out.
- B. Set `vmin`/`vmax` to robust percentiles (e.g., 1st and 99th) of the slice.
- C. Convert the array to `int8`.
- D. Transpose the array.

**04.MC5** Which statement about `x = torch.from_numpy(arr)` is correct?

- A. `x` is an independent copy; changing `arr` never affects `x`.
- B. `x` shares memory with `arr`; modifying one in place modifies the other.
- C. `x` is automatically moved to the GPU.
- D. `x` always has dtype `float64`.

### Short answer

**04.SA1** Explain why every Prostate-VLM script should print (or log) both the array shape *and* the voxel spacing when it loads an image. Give a concrete error that this habit would catch.

**04.SA2** Write (in words or pseudo-code) how you would compute the mean ADC inside the peripheral zone *excluding* the lesion, given `adc`, `zone_mask` (1 = PZ, 2 = TZ) and `lesion_mask`.

**04.SA3** What is a virtual environment, and why does the project install PyTorch from the official selector *before* installing the `ml` extra?

### Application

**04.AP1** A teammate shares a NIfTI file and says, "The model performs terribly on this patient's scan, but fine on PI-CAI `.mha` files." Their loading code is:

```python
vol = nib.load(path).get_fdata()          # NIfTI
slice_ = vol[10]                          # "the 10th axial slice"
x = torch.from_numpy(slice_)[None, None]
```

Identify at least two problems with this code, explain how each could produce poor performance, and describe the checks (prints or plots) you would add to confirm your diagnosis.

[↑ Back to top](#)

---

## Module 05

**Machine learning** — [MODULE_05_MACHINE_LEARNING.md](MODULE_05_MACHINE_LEARNING.md)

### Multiple choice

**05.MC1** A dataset has 1,500 MRI studies, 425 of which are csPCa-positive. A model that predicts "negative" for every patient achieves what accuracy?

- A. 28.3%
- B. 50.0%
- C. 71.7%
- D. 100%, because it makes no false positives

**05.MC2** In logistic regression, z = w · x + b and p = σ(z). For w = 4, b = −2 and x = 0.5, what is p?

- A. 0.0
- B. 0.5
- C. 0.88
- D. 2.0

**05.MC3** During gradient descent the slope ∂L/∂w at the current weight is −3.0 and the learning rate is η = 0.1. What happens to w?

- A. It decreases by 0.3.
- B. It increases by 0.3.
- C. It is set to −0.3.
- D. It does not change, because the loss is negative.

**05.MC4** Training loss keeps falling, but validation loss started rising after epoch 12. What is the best interpretation?

- A. Underfitting; train a smaller model.
- B. Overfitting; e.g., stop at around epoch 12 or add regularization/augmentation.
- C. The learning rate is too small.
- D. The validation set is too easy.

**05.MC5** Why is learning from paired images and text (as in CLIP) often called *self-supervised* or *naturally supervised*?

- A. Because no data is needed.
- B. Because the pairing between an image and its text provides the training signal, without per-image class labels.
- C. Because the model labels the test set itself.
- D. Because it uses only unlabeled images and no text.

### Short answer

**05.SA1** Explain the roles of the training, validation and test sets in one sentence each. Then explain what goes wrong if you repeatedly adjust your model after looking at test-set results.

**05.SA2** For a single example with true label y = 1, compute the binary cross-entropy loss when the model predicts p = 0.5 and when it predicts p = 0.99. What does the comparison tell you about what the loss rewards?

**05.SA3** Why must Prostate-VLM split data by patient rather than by slice? Use the word "leakage" in your answer.

### Application

**05.AP1** A classmate reports: "My CNN detects csPCa on PI-CAI slices with 94% accuracy!" Their method: all slices from all 1,500 cases were pooled, shuffled, and split 80/20 into train/test. Accuracy is computed per slice. Write a short, constructive review (5–8 sentences) that: (a) identifies at least two methodological problems, (b) explains how each could inflate the result, and (c) proposes a corrected protocol, including a baseline the CNN should be compared against.

[↑ Back to top](#)

---

## Module 06

**Deep learning and CNNs** — [MODULE_06_DEEP_LEARNING_AND_CNN.md](MODULE_06_DEEP_LEARNING_AND_CNN.md)

### Multiple choice

**06.MC1** A neuron has inputs x = (2, −1), weights w = (0.5, 1.5) and bias b = 0.25. What is its output after a ReLU activation?

- A. −0.25
- B. 0
- C. 0.25
- D. 1.75

**06.MC2** A `(1, 1, 128, 128)` input passes through `nn.Conv2d(1, 16, kernel_size=3, stride=2, padding=1)`. What is the output shape?

- A. `(1, 16, 128, 128)`
- B. `(1, 16, 64, 64)`
- C. `(1, 1, 64, 64)`
- D. `(1, 16, 63, 63)`

**06.MC3** What is the main reason convolutional layers suit images better than fully connected layers?

- A. They can only process grayscale images.
- B. They share a small set of weights across all positions, detecting local patterns wherever they occur with far fewer parameters.
- C. They do not need training.
- D. They always produce larger outputs than their inputs.

**06.MC4** In a CNN image classifier, the *image embedding* is usually taken from:

- A. the raw input pixels.
- B. the first convolution's feature maps.
- C. the output of the last feature block after global pooling, just before the classification layer.
- D. the final probability after the sigmoid.

**06.MC5** A team freezes a pretrained encoder, computes embeddings for all prostate MRI slices, and trains only a logistic regression on top. This is called:

- A. full fine-tuning
- B. a linear probe (feature extraction)
- C. training from scratch
- D. data augmentation

### Short answer

**06.SA1** Using the 5 × 5 "bright-left, dark-right" patch and the vertical-edge filter from the module, explain in your own words why the output is 0 in the first column and 9 in the other two. What would the output be if the patch were uniformly 7?

**06.SA2** Explain what "domain shift" means for an ImageNet-pretrained CNN applied to prostate T2W MRI. Name two specific differences between the domains.

**06.SA3** Explain the trade-off between 2D and 3D CNNs for prostate MRI, and describe one way "2.5D" input tries to get the best of both.

### Application

**06.AP1** Track A needs to compare three image encoders as feature extractors for csPCa classification on prostate MRI: (1) a randomly initialised ResNet, (2) an ImageNet-pretrained ResNet, (3) the image encoder of a biomedical VLM such as BiomedCLIP. All three accept only 2D, 3-channel, 224 × 224 inputs. Design the experiment: how you will turn each MRI study into encoder inputs (slice choice, channels, resizing), how you will train and evaluate the classifier, what you will hold constant across encoders, and which result would convince you that biomedical pretraining helps.

[↑ Back to top](#)

---

## Module 07

**Transformers and VLMs** — [MODULE_07_TRANSFORMERS_AND_VLMS.md](MODULE_07_TRANSFORMERS_AND_VLMS.md)

### Multiple choice

**07.MC1** A general-domain tokenizer splits "hypointense" into several pieces, while a biomedical tokenizer keeps more of it together. What is the most likely reason?

- A. The biomedical tokenizer uses word-level tokens only.
- B. The biomedical tokenizer's vocabulary was learned from biomedical text, where this word and its fragments are frequent.
- C. General tokenizers cannot represent words longer than 8 letters.
- D. Biomedical tokenizers ignore unknown words.

**07.MC2** In self-attention, the attention-weight matrix for a sentence of 10 tokens has shape:

- A. 10 × *d*
- B. *d* × *d*
- C. 10 × 10
- D. 1 × 10

**07.MC3** A Vision Transformer receives a 2-channel (T2W + ADC) 128 × 128 slice and uses 16 × 16 patches. How many patch tokens are there, and how many raw values does each patch contain before projection?

- A. 64 patches; 256 values each
- B. 64 patches; 512 values each
- C. 8 patches; 512 values each
- D. 128 patches; 256 values each

**07.MC4** Your goal is to rank 5,000 MRI studies by how well each matches the query "transition zone lesion, PI-RADS 4". Which model family fits this task most directly?

- A. Encoder-decoder model that generates a report for each study
- B. Generative VLM asked "Does this match the query?" for each study
- C. Dual-encoder VLM that embeds the query once and all studies once, then ranks by cosine similarity
- D. Encoder-only text model applied to the query alone

**07.MC5** A generative VLM answers "There is a 12 mm lesion in the right peripheral zone" for a study whose annotation shows no lesion. This is best described as:

- A. Tokenization error
- B. Hallucination: fluent output not supported by the input
- C. Overfitting of the positional embeddings
- D. A correct answer, because radiologists sometimes miss lesions

### Short answer

**07.SA1** Explain in 2–4 sentences why a transformer needs positional embeddings. Give an example from clinical text where word order changes the meaning.

**07.SA2** Most medical VLMs accept 2D images, but prostate MRI is a multi-sequence 3D volume. Describe two different ways to feed a study to such a model, and one way each choice could bias an evaluation.

**07.SA3** Compare what a dual-encoder VLM outputs with what a generative VLM outputs. Why does this difference change how Track A must measure performance?

### Application

**07.AP1** Your mentor asks you to plan a small Track A comparison of BiomedCLIP (dual encoder) and MedGemma (generative VLM) on the task "does this prostate MRI study contain a lesion?" using a public dataset. Write a one-page plan covering:

1. How each model receives the input (slice selection, channels).
2. How you get a prediction *score* from each model (needed for AUROC).
3. Two sources of unfairness between the models, and how you would reduce them.
4. Which settings must be recorded in the experiment configuration so the result can be reproduced.
5. One access or licensing step you must complete before running MedGemma.

[↑ Back to top](#)

---

## Module 08

**CLIP and contrastive learning** — [MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)

### Multiple choice

**08.MC1** An image embedding is **a** = (3, 0, 4) and a text embedding is **b** = (0, 5, 0). Their cosine similarity is:

- A. 1.0
- B. 0.0
- C. 0.6
- D. −1.0

**08.MC2** In a CLIP training batch of 32 image-text pairs, how many negative texts does each image have, and where are the positive pairs in the similarity matrix?

- A. 31 negatives; on the diagonal
- B. 32 negatives; in the first row
- C. 31 negatives; in the first column
- D. 1 negative; on the diagonal

**08.MC3** Two runs use identical embeddings, but run X uses τ = 0.07 and run Y uses τ = 0.5. Run X reports a lower contrastive loss. What can you conclude?

- A. Run X's model is better at retrieval.
- B. Run Y's model is better at retrieval.
- C. Nothing about model quality; loss values at different temperatures are not comparable, so compare retrieval metrics on a held-out set.
- D. Run X overfit the training data.

**08.MC4** Why does CLIP use projection layers after the image and text encoders?

- A. To convert images into text
- B. To map both encoders' outputs, which may have different sizes, into vectors of the same length in a shared space
- C. To reduce the number of patients needed
- D. To compute the temperature

**08.MC5** In Prostate-VLM Track B1, the text paired with each MRI is:

- A. The authentic radiology report from the hospital
- B. Annotation-derived, report-like templated text generated from structured labels such as zone, size, PI-RADS, and ISUP grade
- C. Text generated by MedGemma from the image
- D. The patient's name and study date

### Short answer

**08.SA1** Explain why a shared embedding space is useful. Name two different tasks it enables for prostate MRI, without retraining the model.

**08.SA2** In a batch, studies 4 and 9 both have the text "No focal lesion. PI-RADS 2." Explain what goes wrong in the standard CLIP loss, and describe one way to reduce the problem.

**08.SA3** Using templated B1 text that includes the PI-RADS score, a student trains a CLIP-style model. They then report that zero-shot "PI-RADS ≥ 4" classification is excellent and conclude the image encoder "learned radiology". Give two reasons to be cautious about this conclusion.

### Application

**08.AP1** You are asked to design the first Track B1 experiment on PI-CAI-style data (bpMRI: T2W, ADC, high-b DWI; lesion masks; marksheet fields such as `lesion_PIRADS`, `lesion_GS`, `psa`, `prostate_volume`). Describe:

1. The pairing level (study, slice, or lesion) you would start with and why.
2. The text template: which fields go in, and which fields you deliberately keep **out** so they can be used for evaluation.
3. How you would split the data, and why.
4. How you would handle duplicate texts in a batch.
5. Two evaluations you would run (with metrics), and one baseline to compare against.
6. One sentence describing your text that could appear in a paper's Methods section, using the correct terminology.

[↑ Back to top](#)

---

## Module 09

**Medical image datasets** — [MODULE_09_MEDICAL_IMAGE_DATASETS.md](MODULE_09_MEDICAL_IMAGE_DATASETS.md)

### Multiple choice

**09.MC1** You load a prostate T2W `.mha` file with SimpleITK. `img.GetSize()` returns `(384, 384, 24)` and `sitk.GetArrayFromImage(img).shape` returns `(24, 384, 384)`. What is the most likely explanation?

- A. The file is corrupted and the slices were reordered.
- B. SimpleITK reports size as (x, y, z), but the NumPy array is indexed (z, y, x).
- C. NumPy always sorts dimensions from smallest to largest.
- D. The array contains 24 different patients.

**09.MC2** PI-CAI's public set has 1,500 cases from 1,476 patients. You split the data into train and test by `study_id`. What is the main risk?

- A. None: every study is independent.
- B. Some patients have more than one study, so the same person could appear in both train and test.
- C. The test set will contain no csPCa cases.
- D. Studies cannot be loaded without DICOM.

**09.MC3** Which statement about text in public prostate MRI datasets (PI-CAI, PROSTATEx, PROSTATEx-2, PROMISE12, Prostate158) is correct?

- A. PI-CAI includes full free-text radiology reports for all cases.
- B. PROSTATEx includes radiology reports in DOCX files for every patient.
- C. None of them include free-text radiology reports, so Track B1 must build annotation-derived text from structured fields.
- D. Prostate158 includes reports, but only for the test set.

**09.MC4** A T2W volume has shape (z, y, x) = (20, 256, 256) and spacing (z, y, x) = (3.0, 0.5, 0.5) mm. A gland mask contains 80,000 voxels. What is the gland volume?

- A. 20 mL
- B. 60 mL
- C. 80 mL
- D. 240 mL

**09.MC5** Which of these is a *legitimate* use of the PI-CAI public dataset under its CC BY-NC 4.0 license?

- A. Training a model inside a commercial product sold to hospitals.
- B. A non-commercial research experiment that credits the dataset creators.
- C. Re-uploading the images to a public website without attribution.
- D. Removing the license file and redistributing the data as your own.

**09.MC6** A teammate wants to test a model developed on PI-CAI on PROSTATEx, "because it is a separate TCIA collection, so it is an independent external test". What is the best response?

- A. Good idea: different collections never share patients.
- B. Fine, as long as only the PROSTATEx *test* cases are used.
- C. Not valid: PROSTATEx exams are included in PI-CAI (the `picai_labels` mapping links 328 of them), so the model may have trained on the same patients. Use the planned external set, Prostate-MRI-US-Biopsy, instead.
- D. Fine, as long as all images are resampled to the same spacing first.

### Short answer

**09.SA1** Explain the difference between de-identification and pseudonymisation, and why pseudonymised IDs are still needed in a dataset.

**09.SA2** Name three different kinds of labels available for prostate MRI (across the datasets in this module). For each, say what task it supports.

**09.SA3** Why is the text we build for Track B1 called "annotation-derived text" rather than "radiology reports", and what limitation does this create for our conclusions?

**09.SA4** A PI-CAI marksheet row has `lesion_PIRADS = 5,3`, `lesion_GS = N/A,4+3` and `lesion_ISUP = 3`. Which lesion has ISUP grade group 3, and what does `N/A` tell you about the other lesion? What general habit does this example teach?

### Application

**09.AP1** A teammate reports that their slice-level csPCa classifier on PI-CAI reaches 0.97 AUROC. Their notebook loads all T2W slices from all cases into one table, shuffles it, and uses `train_test_split(test_size=0.2)`. Their text for retrieval experiments also includes the lesion's PI-RADS and Gleason score. Write a short review (5–8 sentences) explaining at least two methodological problems, how each could inflate the result, and exactly how you would fix the split (which grouping column, what stratification, and where to save the split).

[↑ Back to top](#)

---

## Module 10

**Research methodology** — [MODULE_10_RESEARCH_METHODOLOGY.md](MODULE_10_RESEARCH_METHODOLOGY.md)

### Multiple choice

**10.MC1** Which of these is a *testable* research question?

- A. "Is AI useful for prostate cancer?"
- B. "Can CLIP understand MRI?"
- C. "On a patient-level held-out PI-CAI test split, does a linear probe on our B1-CLIP image embeddings achieve higher csPCa AUROC than the same probe on BiomedCLIP embeddings?"
- D. "Are vision-language models the future of radiology?"

**10.MC2** You compare T2W-only vs T2W+ADC input for retrieval. The T2W+ADC run also used a larger batch size and twice as many epochs. What is the batch size / epoch difference in this experiment?

- A. The dependent variable
- B. A controlled variable
- C. A confounding variable that makes the comparison unfair
- D. The baseline

**10.MC3** A two-model comparison gives p = 0.03 for the difference in AUROC. Which interpretation is correct?

- A. There is a 97% probability that the new model is better.
- B. If the two models truly had equal AUROC, a difference at least this large would occur in about 3% of repeated experiments like this one.
- C. The new model's AUROC is 3% higher.
- D. The result is clinically important.

**10.MC4** A Track B1 model achieves near-perfect text→image retrieval. The text template includes "PI-RADS 5" or "PI-RADS 2". Which experiment best tests whether the model relies on a text shortcut?

- A. Train for more epochs.
- B. Report Recall@1 instead of Recall@5.
- C. Retrain and evaluate with PI-RADS/Gleason words removed from the text, and evaluate the image encoder alone with a linear probe.
- D. Use a larger image encoder.

**10.MC5** You trained your model with 5 random seeds and got test AUROCs of 0.74, 0.77, 0.72, 0.79 and 0.75. What should you report?

- A. 0.79, the best seed
- B. The mean and standard deviation across seeds (about 0.754 ± 0.027)
- C. 0.72, the worst seed, to be conservative
- D. Only the seed whose validation loss was lowest, without mentioning the others

**10.MC6** Model X reaches AUROC 0.92 when classifying crops centred on expert-drawn lesions as csPCa or not. Model Y reaches AUROC 0.80 for patient-level csPCa detection using all slices of each exam. Which conclusion is correct?

- A. Model X is better, because 0.92 > 0.80.
- B. Model Y is better, because it uses more slices.
- C. The numbers cannot be compared: X was evaluated in an oracle-assisted setting where the lesion had already been found by an expert, while Y had to find it.
- D. They can be compared if both use the same test patients.

### Short answer

**10.SA1** Explain the difference between a baseline and an ablation, with one Prostate-VLM example of each.

**10.SA2** Give two possible confounders in a PI-CAI csPCa classification experiment and describe how you would check each.

**10.SA3** What is the difference between internal and external validation, and why do we expect performance to drop on external data?

**10.SA4** In a contrastive training batch of 32 annotation-derived texts, 12 patients have clinically equivalent descriptions (for example, the same "highest PI-RADS 2, no histopathology available" facts). Explain what standard InfoNCE does with these 12 pairs, why that is a problem, and name two things Study 2 does about it.

### Application

**10.AP1** Choose practice question RQ-B2 ("Does adding ADC to T2W improve retrieval Recall@K?"). Write a short experiment plan that includes: the hypothesis; the independent, dependent and controlled variables; at least two baselines; the statistical approach (including seeds); one possible confounder or shortcut; and a decision rule for concluding "ADC helps". Then write a one-sentence results template you would fill in afterwards.

[↑ Back to top](#)

---

## Module 11

**Evaluation metrics** — [MODULE_11_EVALUATION_METRICS.md](MODULE_11_EVALUATION_METRICS.md)

### Multiple choice

**11.MC1** A test set has 200 patients, 20 with csPCa. A model predicts "no csPCa" for everyone. What are its accuracy and sensitivity?

- A. Accuracy 0.90, sensitivity 0.90
- B. Accuracy 0.90, sensitivity 0.00
- C. Accuracy 0.10, sensitivity 1.00
- D. Accuracy 0.50, sensitivity 0.50

**11.MC2** A model's confusion matrix is TP = 30, FN = 10, FP = 20, TN = 140. What is its precision?

- A. 0.60
- B. 0.75
- C. 0.875
- D. 0.85

**11.MC3** Which statement about AUROC is correct?

- A. AUROC = 0.80 means 80% of patients were classified correctly at threshold 0.5.
- B. AUROC is the probability that a randomly chosen positive patient receives a higher score than a randomly chosen negative patient.
- C. AUROC changes if you multiply all scores by 2.
- D. AUROC's chance level equals the prevalence.

**11.MC4** A predicted lesion mask and the true mask each contain 10 voxels and overlap in 5 voxels. What are Dice and IoU?

- A. Dice 0.50, IoU 0.33
- B. Dice 0.33, IoU 0.50
- C. Dice 0.50, IoU 0.50
- D. Dice 0.25, IoU 0.33

**11.MC5** A retrieval model reaches Recall@5 = 0.50. Which additional fact do you need most to judge whether that is good?

- A. The learning rate
- B. The number of candidate texts N (chance = 5/N)
- C. The image resolution
- D. The number of training epochs

### Short answer

**11.SA1** Explain why accuracy is misleading on imbalanced medical datasets, using a numerical example of your own.

**11.SA2** Explain why the chance level of AUPRC is the prevalence, and why that means AUPRC must always be reported together with prevalence.

**11.SA3** Why must a classification threshold be chosen on the validation split and not on the test split? What goes wrong otherwise?

### Application

**11.AP1** Your Track A experiment evaluates BiomedCLIP embeddings with a linear probe on PI-CAI slices. You must report results for (a) csPCa vs non-csPCa classification and (b) image→text retrieval against annotation-derived text. For each task, specify: the primary metric, the unit of analysis, what else you would report (at least two items), and one pitfall specific to Prostate-VLM data. Finish by writing the dictionary you would pass to `ExperimentRun.save_results` for task (a), using placeholder numbers.

[↑ Back to top](#)

---

## Module 12

**Project architecture** — [MODULE_12_PROJECT_ARCHITECTURE.md](MODULE_12_PROJECT_ARCHITECTURE.md)

### Multiple choice

**12.MC1** A student wants to start training a CLIP-style model using the project's model registry and training loop. According to the repository state described in Module 12, what should they do?

- A. Import `prostate_vlm.models.registry` and call a CLIP training loop in `prostate_vlm.training`.
- B. Recognise that a model registry and a contrastive (CLIP-style) training loop are still planned (Phase 4) but not yet implemented, and use the onboarding exercises or discuss a contribution with their mentor.
- C. Create empty `models/` and `training/` folders so the imports work.
- D. Copy the planned folder names from `docs/ARCHITECTURE.md` into their own script, since the plan guarantees they exist.

**12.MC2** A config contains `data_root: ${env:PROSTATE_VLM_DATA_ROOT,data}`. The environment variable is **not** set. What does `ProjectPaths.from_config(load_config(...)).data_root` give?

- A. An error, because the variable is missing.
- B. The literal string `${env:PROSTATE_VLM_DATA_ROOT,data}`.
- C. The `data` folder resolved against the project root (an absolute path ending in `data`).
- D. The current working directory, whatever it is.

**12.MC3** Two runs were created from configs that are identical except for `seed: 1` versus `seed: 2`. What is true of their experiment IDs?

- A. They are identical, because seeds are not part of the ID.
- B. They differ in the timestamp and in the config hash, because `seed` is a key of the config.
- C. They differ only in the name slug.
- D. The second `ExperimentRun.create` call fails with `FileExistsError`.

**12.MC4** After creating a run and logging metrics, a student finds no `run.log` file in the run directory. What is the most likely reason?

- A. Logging is broken and should be reported as a bug.
- B. `run.log` is only written if `setup_logging(log_file=run.log_file)` was called.
- C. `run.log` is git-ignored, so it is deleted automatically.
- D. `run.log` only appears after `save_results` is called.

**12.MC5** Which statement about the repository's protection against committing patient data is correct?

- A. It is fully guaranteed by `.gitignore`, so students need not check `git status`.
- B. `tests/test_repo_hygiene.py` checks that typical medical image, array, weight and secret paths are git-ignored, and CI runs the tests, but students remain responsible for what they add.
- C. Patient data may be committed to a branch as long as it is never merged into `main`.
- D. The repository is private, so it does not matter.

### Short answer

**12.SA1** Explain the difference between the top-level `data/` folder and the `src/prostate_vlm/data/` package. Why does the project keep `data/` git-ignored except for its README?

**12.SA2** `metadata.json` for a run shows `"git": {"commit": null, "dirty": true}`. Explain what each value means, one situation in which each can happen, and why it matters for results you intend to report.

**12.SA3** Why does the project refuse to create empty placeholder modules (e.g. an empty model registry) for planned components? Give one concrete harm such placeholders could cause.

### Application

**12.AP1** You are asked to add a small utility that computes Recall@K for retrieval (exercise A4) so the team can reuse it later. Using what exists in the repository today, describe: (a) what you would check before writing any code, and where new code would and would not go, and why; (b) how your script would obtain its output folder without hardcoding a path; (c) how you would record a demonstration run so a mentor can reproduce it; (d) what you would include in the saved results JSON; and (e) which checks you would run before opening the PR.

[↑ Back to top](#)

---

## Module 13

**Reproducible experiments** — [MODULE_13_REPRODUCIBLE_EXPERIMENTS.md](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)

### Multiple choice

**13.MC1** A student accidentally commits a file containing their Hugging Face token, pushes the branch, and then deletes the file in a new commit. What is the correct next step?

- A. Nothing; the token is gone because the file was deleted.
- B. Force-push `main` to remove the commit.
- C. Tell the mentor immediately and revoke (invalidate) the token, because it remains in the public history.
- D. Rename the branch so nobody finds it.

**13.MC2** A config file contains `lr: 1e-4`. A student loads it with plain `yaml.safe_load` instead of the project's `load_config`. What happens?

- A. `lr` is the float 0.0001 in both cases.
- B. `lr` becomes the string `"1e-4"` with plain PyYAML (YAML 1.1 rules), which can break or silently corrupt training; the project loader parses it as a float.
- C. PyYAML raises a syntax error.
- D. `lr` becomes the integer 1.

**13.MC3** `child.yaml` contains `_base_: base.yaml` and `training: {lr: 0.001}`. `base.yaml` contains `seed: 42` and `training: {lr: 0.1, epochs: 5}`. The child is loaded with the override `"training.epochs=10"`. What is `cfg["training"]`?

- A. `{"lr": 0.1, "epochs": 5}`
- B. `{"lr": 0.001}`
- C. `{"lr": 0.001, "epochs": 10}`
- D. `{"lr": 0.1, "epochs": 10}`

**13.MC4** Which statement about `seed_everything(seed, deterministic=True)` is correct?

- A. It guarantees bit-identical results on any GPU and library version.
- B. It seeds Python, NumPy and PyTorch and requests deterministic algorithms; results become much more repeatable, but bitwise GPU reproducibility across hardware or versions is not guaranteed.
- C. It only seeds NumPy.
- D. It makes training faster.

**13.MC5** Which pull request is most appropriate for this project?

- A. A single PR containing a new metric, a reformatting of every file, two experiments and a dataset CSV.
- B. A PR pushed directly to `main` to save the reviewer time.
- C. A focused PR adding one metric function with tests, a description of what/why/how it was checked, and passing CI.
- D. A PR whose description says only "updates".

### Short answer

**13.SA1** List the five ingredients that determine an experiment's result (Module 13 §4.1). For each, name what in the project records or controls it.

**13.SA2** A classmate shows a single training run in which a learned temperature beats a fixed temperature by 0.02 Recall@5. Explain why this is not yet convincing evidence and what additional runs and records you would ask for.

**13.SA3** Explain the purpose of `configs/local*.yaml` and environment variables such as `PROSTATE_VLM_DATA_ROOT`. Why are these better than editing `configs/base.yaml` or hardcoding a path for your own computer?

### Application

**13.AP1** You will compare two image-encoder variants (T2W only vs T2W + ADC) for the toy CLIP model on the synthetic data (exercise A6). Write a step-by-step plan covering:
- the Git branch and commits;
- the config files and overrides;
- seeds;
- how each run is recorded;
- what goes in the results JSON;
- the experiment record in your PR.

Also state one thing that must stay identical between the two variants, and why.

[↑ Back to top](#)

---

## Module 14

**Baselines and fair evaluation** — [MODULE_14_BASELINES_AND_EVALUATION.md](MODULE_14_BASELINES_AND_EVALUATION.md)

### Multiple choice

**14.MC1** On the same 444 PI-CAI test patients, a frozen VLM encoder with a linear probe reaches AUROC 0.74, and the supervised 3D CNN baseline reaches 0.80. Which conclusion is best supported?

- A. The VLM is useful, because 0.74 is well above chance.
- B. For this task, the VLM's frozen features are currently less useful than a plain supervised CNN trained on the same patients, so this result does not show that language helps.
- C. The CNN must be overfitting, because it scores higher.
- D. The two numbers cannot be compared, because the models have different architectures.

**14.MC2** Which statement about a linear probe is correct?

- A. It fine-tunes every weight of the encoder on the csPCa labels.
- B. It fits a logistic regression on the frozen encoder's embeddings, with its regularisation strength chosen on the validation split.
- C. Its regularisation strength should be chosen on the test split, to get the most accurate estimate.
- D. It needs text prompts for each class.

**14.MC3** In two-class zero-shot classification, you change the similarity scale (inverse temperature) from 100 to 10. What happens?

- A. AUROC goes up, because the probabilities become less extreme.
- B. AUROC goes down.
- C. AUROC stays the same; the predicted probabilities change.
- D. Both AUROC and the probabilities stay the same.

**14.MC4** A test has sensitivity 0.9 and specificity 0.9. It is used in a group where 10% have csPCa. What is its PPV?

- A. 0.90
- B. 0.50
- C. 0.10
- D. 0.99

**14.MC5** A VLM answers 20 questions: 10 correct, 4 incorrect, 5 abstain, 1 invalid. What are its accuracy over all questions and its accuracy over answered questions?

- A. 0.50 and 0.71
- B. 0.67 and 0.71
- C. 0.50 and 0.50
- D. 0.71 and 0.50

**14.MC6** Label-free annotation text for the 1,500 PI-CAI exams has 4 distinct texts, and the most common one is shared by 1,095 exams. A retrieval "model" gives every image the same embedding, equal to that most common text's embedding. About what image→text Recall@1 does it get, counting identical texts as correct?

- A. 1 / 1,500 ≈ 0.001
- B. 1 / 4 = 0.25
- C. 1,095 / 1,500 ≈ 0.73
- D. 1.00

### Short answer

**14.SA1** List what the project's external lock fixes before any external result exists. Explain why each item must be fixed in advance, and what the code does if someone tries to evaluate with a different threshold.

**14.SA2** A model has AUPRC 0.55 on the PI-CAI test cohort and AUPRC 0.60 on the external cohort. A classmate says it "works better externally". Explain why this comparison is misleading, using the two cohorts' prevalences, and say which metric you would compare instead.

**14.SA3** Explain, using the "4 distinct texts" finding, why plain CLIP-style (InfoNCE) training on label-free annotation text produces false negatives. Name the three alternatives the project is investigating, and say what is known so far about whether they work.

**14.SA4** Why does the project score VQA answers with fixed rules instead of an LLM judge? Give one advantage of rules and one weakness of rules that exercise P2.7 revealed.

### Application

**14.AP1** You are asked to evaluate a new medical CLIP-style model in Study 1 for patient-level csPCa detection, on the PI-CAI research test cohort and on the external primary cohort. Write a plan that covers:

- which baselines you report, and why the supervised CNN (E1) must be one of them;
- how you use the model zero-shot (prompts, prompt sensitivity) and with a linear probe (which split is used for what);
- how image slices or volumes are chosen without using lesion locations;
- the threshold and the external lock;
- which metrics you report on each cohort, and how you handle the different prevalences (28% vs 51%);
- how you compare the new model with E1 on the same patients;
- one reason the external result might not be "clean" for this model.

[↑ Back to top](#)

---

## Module 15

**Validation, uncertainty and honest results** — [MODULE_15_VALIDATION_AND_HONEST_RESULTS.md](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md)

### Multiple choice

**15.MC1** Under protocol v1, E1-a kept the epoch (out of 40) with the best validation AUROC on 148 patients (42 with csPCa). Its validation AUROC was 0.789; its test AUROC was 0.701. What is the most likely main reason for the gap?

- A. The test patients were harder than the validation patients.
- B. Choosing the maximum of 40 noisy validation scores picks an epoch that was lucky on those 42 positives, so the chosen score is biased upward.
- C. The model overfitted the test set.
- D. There must be a bug in the AUROC code.

**15.MC2** In protocol v2, which data are used to choose the training epoch?

- A. The 444-patient research test cohort.
- B. The external cohort, because it is the most independent.
- C. Out-of-fold predictions from 5 fixed, patient-level folds of the 1,031 development patients.
- D. The 148-patient validation split, as before.

**15.MC3** A threshold is chosen so that 38 of the 42 validation positives are above it (sensitivity 0.905). If one more positive patient fell below it, by how much would sensitivity change?

- A. 0.24
- B. 0.024
- C. 0.0024
- D. 0.10

**15.MC4** Five training seeds of the same model, tested on the same 444 patients, give AUROCs with a standard deviation of 0.014. The bootstrap 95% CI of one of those runs is 0.650–0.756. Which statement is correct?

- A. The bootstrap CI already includes the seed-to-seed variation.
- B. The seed SD measures training variability, and the bootstrap CI measures patient-sampling uncertainty; both should be reported.
- C. The seed SD is small, so one seed is always enough.
- D. Average the SD and the CI half-width to get one uncertainty number.

**15.MC5** The highest radiologist PI-RADS score has AUROC 0.870 for csPCa on all PI-CAI test patients, but 0.776 on biopsy-verified patients only. What is the best explanation?

- A. Radiologists happened to be less accurate on the biopsied patients.
- B. Many negative labels were assigned *because* PI-RADS was low (no biopsy was done), so on all patients PI-RADS partly predicts its own label.
- C. Biopsy results are less reliable than MRI reads.
- D. A smaller group always has a lower AUROC.

**15.MC6** BiomedCLIP picks the right sequence name for 99.8% of T2W and 99.7% of ADC inputs, but its zero-shot csPCa test AUROC is 0.42–0.52. Which conclusion is supported?

- A. It understands prostate MRI, and only the cancer prompts are badly worded.
- B. Recognising which sequence an image is (a visual style) is not evidence of detecting csPCa; here its zero-shot csPCa ability is at chance.
- C. It would work well if only HBV images were used.
- D. The 99.8% proves it will reach a high AUROC after fine-tuning.

### Short answer

**15.SA1** Describe three rules of protocol v2 (cross-validation). For each, say which problem of protocol v1, or of comparisons between models, it fixes.

**15.SA2** ProFound, Triad and ProViCNet are prostate MRI encoders. For each one, state what is known about its contact with PI-CAI and with the UCLA external cohort. Then say how a good result for each should be described.

**15.SA3** Gland volume alone reaches a test AUROC of 0.688 (0.638–0.743). The CLIP linear probes reach 0.637–0.709, and the E1 CNNs reach 0.685–0.725. What does this comparison tell you, and what does it *not* tell you? Name the three gland-volume analyses that are now pre-declared for every v2 model.

**15.SA4** The E1-a rerun from commit `7b29e62` was "bitwise identical". List four things that were compared, explain why the original run needed this check (hint: `git.dirty`), and say which measured quantity was *not* identical, and why that is acceptable.

### Application

**15.AP1** A classmate trained a new image encoder with a linear probe. On the 444-patient research test cohort it reaches AUROC 0.73 (0.68–0.78), from one training seed. The probe's `C` was chosen by looking at test AUROC for each value. They want to write: "Our encoder understands prostate cancer and generalises to new patients." Write a short review (as a mentor would) that:

- names what is wrong with how `C` was chosen, and how protocol v2 would choose it;
- lists the comparisons that are missing (at least three) and how to do each one on the same patients;
- says what to check about the encoder's pretraining data;
- explains what the biopsy-verified subset is for;
- says what else is needed before "generalises" can be claimed;
- rewrites the sentence so that it states only what the measurement shows.

[↑ Back to top](#)

---
