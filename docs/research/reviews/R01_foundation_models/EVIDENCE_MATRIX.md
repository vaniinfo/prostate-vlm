# R01 evidence matrix (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- This is a first pass at coding the records in
  [REFERENCE_INVENTORY.md](REFERENCE_INVENTORY.md) with the draft
  [CAPABILITY_TAXONOMY.md](CAPABILITY_TAXONOMY.md).
- One reviewer did this coding, so it needs dual coding before it can be used.
- All numbers are author-reported results. Sources and table numbers are in
  the evidence files.

## 1. Codes used in this matrix

**Capability codes:**

| Code | Capability |
|---|---|
| ANA | Anatomy (gland or zones) |
| LOC | Localisation or grounding |
| QNT | Quantitative measurement |
| DET | Detection or csPCa classification |
| INT | Interpretation (PI-RADS, grading, risk) |
| LNG | Language (reports, retrieval, question answering) |
| VER | Evidence verification or factuality |

**Cell marks:**

| Mark | Meaning |
|---|---|
| ● | Tested quantitatively |
| ◐ | Tested qualitatively, or only as a training signal |
| (blank) | Not tested |
| ext | Includes an external test |

## 2. Image-reading models (IMG at inference)

| Model (status) | ANA | LOC | QNT | DET | INT | LNG | VER | Text at training? | Main note |
|---|---|---|---|---|---|---|---|---|---|
| PI-CAI ensemble (PR) | | ● | | ● ext | | | | No | Ceiling for supervised detection; reader study |
| ProViCNet (PR) | | ● | | ● ext | | | | No | Supervised; a "foundation model" in name only |
| ProFound (PP) | ● | ● | ● | ● ext | ● | | | No | The only prostate foundation model with a volume task. PI-RADS QWK 0.285 |
| U-Found (PR) | | | | ● ext | ● | | | No | Prognosis |
| PCaSAM (PR) | | ● ext | | ● | | | | No | SAM adaptation |
| MRI-PTPCa (PR) | | | | ● ext | ● | | | Pathology, not text | Full text inaccessible |
| EmbeddingProstate (PP) | ● | ● ext | | ● ext | | ● (retrieval) | | Yes (10,681 reports) | Image→report R@10 ≈ 0.40; released medical CLIPs ≈ 0.02–0.04 |
| Ma 2025 (CONF) | ● | ● (phrase→region) | | ● | ◐ (PI-RADS concepts) | ◐ (retrieved rationales) | ◐ (visual-evidence accuracy) | Yes (study-written reports) | Strongest prostate grounding evidence; 2D |
| PICG (CONF) | | | | | ● ext | | | LLM distilled into a CNN | 5-class PI-RADS accuracy < 40% |
| Park 2026 (PP) | ◐ | | | ● | ● | | | No | PI-RADS QWK 0.511 |
| KAMP-Net (PR) | | ● | | ● ext | ◐ | | | Guideline text | Abstract only |
| Align-then-Refine (CONF) | | ● | | | | | | One fixed prompt | "Text-guided" in name only |
| MFM-Geom (CONF) | | | | ● ext | | | | Templated tabular text | "Report" is synthetic |
| Decipher-MR (PR) | ◐ | | | ● | | | | Yes | Prostate is a minor task |
| A4-MR (PP) | ● | ● (gland box) | ● | ● | ● (PI-RADS ≥4 field) | ● (structured fields) | | Yes (proprietary) | Report test of 60 studies. LLM adds little beyond localisation |
| Hu 2026 (PR) | ● | ● | | ● | ● | ● (rationales) | ◐ (factuality reward) | Yes | Dice 0.90 needs appraisal; no external MRI test |
| Wang K 2026 (PR) | | | ◐ | ● ext | | | | No | MedGemma used as a classifier |
| Khan 2025 (PP) | ● | ◐ | | ● | | | | No | In-silico reader trial |
| Triad / OmniMRI (PP) | ● / ◐ | | | | | ◐ (OmniMRI) | | — | Prostate results are segmentation or qualitative only |

## 3. Image + radiologist text at inference (IMG+TXT)

| Model (status) | DET | INT | LNG | Text input | Main note |
|---|---|---|---|---|---|
| Prost-LM (PR) | ● ext | ● | ◐ (QA and chain-of-thought; no QA metrics) | Free-text reports and clinical data | The report already contains the radiologist's interpretation, so image understanding cannot be separated out |
| Wang Y 2026, QIMS (PR) | ● | ● | | Ablation: image / + history / + description | **Images not associated with correctness (OR 0.89, p=0.52); radiologist description OR 3.64** |

## 4. Zero-shot general or medical VLMs given prostate MRI images

This group answers the user's question: does a general model "read" prostate MRI?

| Study (status) | Models | Task | Result | Chance level |
|---|---|---|---|---|
| Ma 2025 (CONF) | OpenAI o1 | Tumour / location / PI-RADS | 0.45 / 0.22 / 0.22 | 0.50 / 0.50 / 0.25 |
| A4-MR (PP) | Qwen2.5-VL-3B / 32B, MedGemma-1.5-4B | PI-RADS ≥4 | Balanced accuracy 43.8–50.0 | 50.0 |
| Khoramfar 2026 (PP) | Qwen3.5-9B, InternVL3.5-8B | csPCa, PI-CAI fold 0 | Balanced accuracy 46.6–57.2 | 50 |
| LSDT (PP) | GPT-5.x, Gemini 3.x, Claude Sonnet 4.5, Qwen | 4-class histopathology | Accuracy 0.30–0.38 | 0.25 |
| Wang Y 2026 (PR) | ChatGPT-5.2 Thinking | csPCa, image only | AUC 0.568 | 0.5 |
| EmbeddingProstate (PP) | BiomedCLIP, MedSigLIP, RadCLIP, UniMed-CLIP | Image→report retrieval | R@10 0.016–0.043 | ≈ chance |
| Cheng 2026 (PP; abstract only) | 9 VLMs | csPCa | Mean AUROC 0.57 (one sequence) → 0.62 (three sequences) → 0.68 (+ PSA and volume) | 0.5 |

**What this group shows (exploratory):**
- No study found a general or medical VLM reading prostate MRI reliably without
  task-specific training.
- Performance rises when radiologist text or clinical numbers are added.
- Caveats:
  - Most of these tests are small.
  - Inputs were 2D slices, often chosen by humans.
  - Four of the seven studies are preprints.

## 5. Report-only models (TXT): never see the image

| Task | Records | Typical result | Note |
|---|---|---|---|
| PI-RADS copied or inferred from the report | Firoozeh, Kadirli, Lee KL, Akdal Dolek, Wen, Zhang S | Strong when the category is written in the report (κ ≈ 0.9). Weaker when it must be inferred (Kadirli κ 0.54; transition zone κ 0.08) | Partly circular: the radiologist already interpreted the image |
| ISUP grade or csPCa from report text | Niu, Qiu, Zhang S | Accuracy 33–50% (Niu); AUC about 0.83–0.85 (Qiu) | — |
| Field extraction | Odisho, Dykstra, Di Palma, Aksglæde | Median field accuracy about 98%. Location is the weakest field (87.7% at the base) | — |
| Biopsy decision | Shi 2025 | — | The title suggests images, but none were used |
| Hallucination examples | Lee KL ("PI-RADS 6") | — | Text-only |

## 6. Gap map by capability

| Capability | Image-reading evidence | Report-only evidence | Gap (exploratory) |
|---|---|---|---|
| ANA | Strong (segmentation Dice 0.89–0.95) | — | No test of a VLM *naming* zones in words |
| LOC | Lesion maps are common. Phrase-to-region grounding: Ma 2025 only | Location extraction from reports: weakest field | **No grounding benchmark for sector or laterality** |
| QNT | ProFound volume; A4-MR volume (zero-shot VLMs unusable) | Extracting stated measurements works | **No VLM test of lesion size, ADC or PSA density measured from pixels** |
| DET | Saturated (CNNs, foundation models, prospective deployments) | — | Zero-shot VLMs near chance |
| INT | Image-based PI-RADS weak (QWK 0.29–0.51; accuracy < 40%) | Strong but circular | **Only one study (QIMS) separates the contribution of the image from that of the text** |
| LNG | One retrieval model; one 60-study structured-report test | Many studies | **No prostate VQA benchmark; no public paired image–report dataset; no free-text report-generation evaluation** |
| VER | Ma 2025 visual-evidence accuracy; Hu 2026 audit (7.5% unsupported assertions) | Hallucination anecdotes; error taxonomies (Kadirli) | **No claim-level check of whether generated statements are supported by the images** (passed to R05) |

## 7. Cross-cutting observations (exploratory)

**1. "Vision-language" labels cover four different things.** Prostate papers
use the label for:
- a fixed prompt (Align-then-Refine);
- synthetic text built from tables (MFM-Geom);
- text used only during training (EmbeddingProstate, PICG, SCALE, Ma 2025);
- real radiologist text given at inference (Prost-LM, QIMS).

Only the last two involve real report language. In the last group, the
radiologist's interpretation enters the model's input.

**2. A data bottleneck.** We found no public prostate MRI dataset with paired
clinical reports. This links to R02.

**3. Readers and prospective use.** Reader studies and prospective studies
exist only for detection systems.

**4. Pretraining overlap.** Several foundation models pretrain on PI-CAI or
TCIA collections that are also used as "external" test sets:
- ProFound pretrains on PI-CAI (1,500 cases) and TCIA data;
- Triad's prostate pretraining includes PI-CAI, PROSTATEx and
  Prostate-MRI-US-Biopsy.

This needs a per-model audit; see R02's framework (E3, pretraining
independence).
