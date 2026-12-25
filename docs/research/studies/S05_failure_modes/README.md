# S05. Failure modes: sequence contribution, shortcuts and operating-point instability

**Status:** Partly done; **preliminary research proposal (D-24.35)**. No cases selected; UCLA not re-run.

**Lead decision D-24.35 (2026-12-25):**
- PI-CAI development data (R-dev) is the **proposed initial case-review cohort**.
- **No UCLA patients are reviewed or re-scored at this stage.**
- Any future UCLA failure analysis stays explicitly exploratory.
- UCSF stays a candidate independent validation dataset (unopened). See the
[research portfolio](../../../RESEARCH_PORTFOLIO.md).

## Research question

Do prostate MRI classifiers learn cancer-related features or indirect signals such as gland size, which sequences contribute, and why do thresholds fail to transfer?

## Progress so far

- **Done (analyses within Phase 3):** sequence comparison (HBV selected by a pre-declared rule), gland-volume baseline and within-tertile analyses, threshold-correction nested CV (D-24.24), external score-shift diagnostic (post hoc).
- Proposal: sequence-fusion study ([FUTURE_SEQUENCE_FUSION.md](../../../FUTURE_SEQUENCE_FUSION.md)).

## Proposal package (draft v0.1, 2026-12-25)

| File | Content |
|---|---|
| [LITERATURE_MATRIX.md](LITERATURE_MATRIX.md) | PI-QUAL, domain shift, mimics, transition zone, lesion and gland size, reference standard, ADC and registration, failure-analysis methods |
| [FAILURE_TAXONOMY.md](FAILURE_TAXONOMY.md) | Axes A–F: anatomy, image quality, acquisition, clinical phenotype, reference standard and spectrum, model behaviour |
| [CASE_REVIEW_PROTOCOL.md](CASE_REVIEW_PROTOCOL.md) | Sampling strata, reference standards, two-pass reader instructions; rules only, no case selected |
| [QUANTITATIVE_ANALYSES.md](QUANTITATIVE_ANALYSES.md) | Exploratory hypotheses H1–H6; development-data analyses; restricted UCLA use; rules against tuning |
| [CLINICAL_QUESTIONS.md](CLINICAL_QUESTIONS.md) | Questions for radiologists |
| [LIMITATIONS.md](LIMITATIONS.md) | Known limitations, including the confounded axes at UCLA |

**Key point:** UCLA results only motivate hypotheses. The decline is not
attributed to any mechanism. Confirmation needs untouched data.

## Dependencies

Radiologist review of representative errors.

## Approval required

Lead approval for any new training.
