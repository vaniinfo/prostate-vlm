# R02 candidate manuscript outline (not a manuscript)

**Status: PROPOSED.** A skeleton for discussion only. No results or
conclusions are claimed.

**Working title:** Public Prostate MRI Datasets in the Foundation Model Era:
Reference Standards, Data Leakage and Generalizability.

**Proposed design:** a scoping review of datasets and of the dataset
literature (JBI / PRISMA-ScR).
- Add a separate, clearly labelled **"project audit" section** for our own
  measured observations.
- Alternative: a "special report" format, if the journal allows mixed
  review and audit content.

## 1. Introduction
- How AI evaluation in prostate MRI depends on public data.
- The 2022 anchor review, and what has changed since then
  ([EXISTING_REVIEW_COMPARISON.md](EXISTING_REVIEW_COMPARISON.md) §1).
- Why foundation models add a new kind of leakage: pretraining exposure.

## 2. Methods
- Dataset identification: the registry process
  ([DATASET_REGISTRY.md](../../../DATASET_REGISTRY.md)) plus literature
  searches.
- Charting fields: the registry CSV columns.
- Rule: overlapping collections are not counted as independent.
- Definition of the suitability framework (E1–E10).

## 3. Results
1. Dataset inventory and family tree (F1).
2. Reference standards and negative definitions (F2) and the three rules.
3. Clinical variables, sequences and vendors (F3).
4. Text and report availability.
5. Overlap: patient overlap, repeat exams, and model pretraining exposure (F4).
6. Access, licences and stability.
7. Applying the suitability framework (F6).

## 4. Project audit (our own observations; labelled separately)
Source: [OBSERVED_LIMITATIONS.md](OBSERVED_LIMITATIONS.md), O1–O13.
Possible inclusion requires the lead's approval and must contain no
patient-level data.

## 5. Discussion
- Implications for "external validation" claims, linked to R03.
- Recommendations for dataset providers.
- Limitations.

## 6. Supplement
- Full registry table.
- Search strings.
- PRISMA-ScR checklist.

**Overlap with other projects.** R04's measurement-method material (volume
method, PSA-density availability) is recommended to fold in here (see the R04
recommendation). The R03 decision may also add a reliability section (see
[R03](../R03_clinical_reliability/README.md)).
