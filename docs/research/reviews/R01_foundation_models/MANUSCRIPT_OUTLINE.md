# R01 candidate manuscript outline (not a manuscript)

**Status: PROPOSED.**
- This is a skeleton for discussion only. No text has been drafted.
- No results or conclusions are claimed. Section contents are placeholders
  that point to where the evidence would come from.
- It follows the PRISMA-ScR item order (Tricco 2018).

**Working title:** From Cancer Detection to Clinical Understanding:
Foundation Models and Vision-Language Models in Prostate MRI. A Scoping
Review.

## 1. Abstract
Structured abstract (PRISMA-ScR item 2).

## 2. Introduction
- **What a radiologist does in a prostate MRI read.** Anatomy → measurement →
  lesion detection → PI-RADS → report. Source:
  [PROSTATE_MRI_CLINICAL_WORKFLOW.md](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md).
- **The detection era.** PI-CAI and commercial devices, cited from existing
  systematic reviews.
- **What foundation models and VLMs promise**, and why a model labelled
  "multimodal" may not actually read the image.
- **Gap and objectives.** Taken from
  [EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md); worded
  without novelty claims until the conditions in
  [NOVELTY_ASSESSMENT.md](NOVELTY_ASSESSMENT.md) §3 are met.

## 3. Methods
Source: [SEARCH_STRATEGY.md](SEARCH_STRATEGY.md).
- Protocol and OSF registration.
- PCC question; eligibility criteria.
- Databases and full search strings (PRISMA-S).
- Dual screening.
- Charting form, including:
  - input type at inference;
  - capability codes;
  - overlap risk;
  - reporting completeness (descriptive only).
- Synthesis: counts plus a qualitative content analysis.
- Consultation with radiologists.

## 4. Results
1. PRISMA-ScR flow diagram.
2. Characteristics of included studies: year, publication status, model class, data.
3. **What models actually look at:** input-type audit. This is the four kinds of "vision-language" from [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md) §7.
4. **Capability coverage:** the gap map in matrix §6.
5. **Zero-shot general and medical VLMs on prostate MRI** (matrix §4).
6. **Report-only language models**, as a comparison arm (matrix §5).
7. **Evidence strength:** external tests, reader studies, prospective use, released weights and licences.
8. **Pretraining and test overlap** with public prostate datasets (linked to R02).

## 5. Discussion
- Main patterns. These will be written only after the formal synthesis.
- How our findings relate to Tordjman 2026 and Alzate-Grisales 2026.
- Implications for evaluation: input-provenance reporting, blank-image controls
  and grounding benchmarks.
- Limitations.

## 6. Conclusions

## 7. Supplementary material
- Full search strings.
- Charting form.
- Per-study charted data.
- PRISMA-ScR checklist.
