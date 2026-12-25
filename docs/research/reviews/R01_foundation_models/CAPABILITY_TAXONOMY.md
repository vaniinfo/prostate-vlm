# R01 capability taxonomy (draft v0.1, for review)

**Status: DRAFT.**
- This is our own proposed framework, not a published standard.
- It will be used to chart (code) every included study.
- It may change after pilot charting and the lead's review.
- Any change is logged at the bottom of this file.

**Why a taxonomy.** Most prostate MRI AI papers report one number: an AUROC
for clinically significant cancer (csPCa). A radiologist does much more than
that (see the
[clinical workflow](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md)). Before
anyone can say a model "understands" prostate MRI, the review needs to ask
*which* of those abilities have actually been tested. That is the meaning of
"from cancer detection to clinical understanding".

## 1. Two separate axes

### Axis 1: what the model actually looks at (input type)

| Code | Meaning | Example |
|---|---|---|
| **IMG** | The model processes MRI pixels or voxels | A CNN or SSL encoder classifying csPCa |
| **TXT** | The model processes only radiologist-written text (reports) and never sees the images | An LLM that assigns PI-RADS from a report |
| **IMG+TXT** | The model processes both, and both are actually used at inference | Image–report retrieval; VQA on MRI slices |
| **IMG→TXT** | The model sees images and outputs text | Report generation |

**Rule:** a "vision-language" or "multimodal" label in a paper title is not
enough. We code the input type from the methods.
- If text is used only as a training signal (e.g. CLIP-style pretraining)
  and inference is image-only, the study is coded **IMG** with the note
  "language-supervised".
- If an LLM reads a report that a radiologist wrote after looking at the
  images, the model is coded **TXT**. It is not interpreting MRI.

### Axis 2: which clinical capability was tested

Capabilities follow the workflow, from basic perception to verification.

| Code | Capability | What counts as evidence | Workflow stage |
|---|---|---|---|
| **ANA** | Anatomy | Gland or zone segmentation; identifying zones, base, mid-gland or apex, seminal vesicles; recognising sequences and image planes | 3 |
| **LOC** | Localization and grounding | Saying *where*: lesion detection maps, sector or zone assignment, phrase-to-region grounding, bounding boxes | 3, 5 |
| **QNT** | Quantitative measurement | Gland volume, PSA density, lesion size, ADC values, measured against a reference | 4 |
| **DET** | Detection and classification | csPCa yes/no (patient or lesion level), Gleason/ISUP prediction | 5 |
| **INT** | Interpretation | PI-RADS category assignment, combining sequences by the PI-RADS rules, integrating clinical data, extraprostatic extension, biopsy recommendation | 6, 8 |
| **LNG** | Language | Reading or generating clinical text: report generation, VQA answers, image–report retrieval, information extraction | 7 |
| **VER** | Evidence verification | Checking whether a statement is supported by the images: factuality or hallucination testing, statement-to-image consistency, refusal when evidence is missing | 7 |

**Coding rules:**
- A study can have several capability codes.
- A capability is coded only if it was **evaluated** against a reference
  standard. Claiming or demonstrating it in a figure is not enough.

## 2. Evidence-strength modifiers (charted for every coded capability)

| Field | Values |
|---|---|
| Validation | internal only / external (different institution) / prospective |
| Reference standard | histopathology / radiologist annotation / report-derived / none |
| Comparator | radiologists (reader study) / other models / none |
| Data overlap risk | training data disclosed and disjoint from the test data / possible overlap / confirmed overlap / undisclosed |
| Status | peer-reviewed / preprint / technical report or model card / inaccessible full text |
| Availability | code, weights, licence |

**Data overlap risk is charted for every study.** It is central to this
review. Many encoders were pretrained on PI-CAI or Prostate-MRI-US-Biopsy,
and those same datasets are often used as "external" tests. See our
[dataset registry](../../../DATASET_REGISTRY.md) and
[UCSF overlap review](../../../UCSF_DATASET_FEASIBILITY.md#4-foundation-model-overlap-ucsf).

## 3. Model classes (charted, not a quality ranking)

| Class | Description |
|---|---|
| C1 Supervised CNN/transformer | Task-specific, trained on labels (e.g. PI-CAI baselines) |
| C2 General vision foundation model | Natural-image SSL or CLIP encoders (DINOv2, CLIP, SAM) used on MRI |
| C3 Medical image–text encoder | CLIP-style medical models (BiomedCLIP, MedSigLIP, …) |
| C4 Medical or radiology foundation encoder | SSL or multi-task encoders trained on medical images (e.g. Triad, MRI-CORE) |
| C5 Prostate-specific foundation encoder | e.g. ProViCNet, ProFound, EmbeddingProstate |
| C6 Generative VLM (general or medical) | Image in, text out (e.g. MedGemma, GPT-4o-class) |
| C7 Prostate-specific multimodal or generative | e.g. Prost-LM, A4-MR |
| C8 Text-only LLM or NLP | Reports in, text or labels out (TXT) |

## 4. The question the taxonomy is meant to answer

**For each capability (ANA → VER), how much evidence exists that a model
interpreting prostate MRI *images* can perform it?**
- Rate it by external validation, comparison with readers, and data-overlap
  risk.
- Report separately how much of the apparent "understanding" comes from
  text-only models.

**Expected output** (to be filled from charting, not assumed): a heat map of
model class × capability, with separate panels for IMG, IMG+TXT and TXT.

## Change log

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-25 | First draft for the lead's review |
