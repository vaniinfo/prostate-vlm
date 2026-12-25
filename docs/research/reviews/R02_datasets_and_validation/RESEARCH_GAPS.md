# R02 research gaps (scoping stage, 2026-12-25)

**Status: EXPLORATORY.** Each gap says where it comes from:

| Source label | Meaning |
|---|---|
| **L** | Found in the published literature ([LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md)) |
| **O** | Observed in our own data ([OBSERVED_LIMITATIONS.md](OBSERVED_LIMITATIONS.md)) |
| **A** | An absence: something we looked for and did not find. Every A depends on a search that did not yet include Embase, Scopus or Scholar |

| # | Gap | Source | Why it matters |
|---|---|---|---|
| G1 | No prostate dataset survey since 2022 | A | The landscape has changed (PI-CAI release; foundation models; UCSF; new requirements) |
| G2 | Negative definitions and reference standards have not been compared across public datasets | L (three rules co-exist) + A | "AUROC on dataset X" means different things on different datasets. Johnson 2026: 0.86–0.91 against PI-RADS vs 0.78 against histopathology |
| G3 | No public prostate MRI dataset with genuine clinical report text paired to images (except the small PROSTATE-DIAGNOSIS and the gated PROMIS forms) | L + A | Blocks independent evaluation of VLMs and report generation (R01, R05) |
| G4 | No audit of which public prostate datasets appear in foundation-model pretraining | A (general precedents: Phuntsho 2026; Xu 2026 preprint; Uddin 2026) | An "external test" may not be external for that model |
| G5 | Overlapping collections are counted as independent | L (Dishner 2024 adds PI-CAI and PROSTATEx together) | Inflates the apparent amount of independent evidence |
| G6 | Repeat exams of the same patient are not documented in dataset papers | O (23 PI-CAI patients with repeat exams) + A | Patient-level leakage within one dataset |
| G7 | Field meanings are undocumented | O (UCLA "reported" volume equals the segmentation volume) | Clinical comparators may be circular |
| G8 | Vendor concentration | L (PI-CAI 93.4% one vendor) + O (UCSF GE-only) | Limits conclusions about generalisation |
| G9 | Licence and access instability | L (Copycats; BIMCV suspended; QIN retired) + registry | Studies cannot be reproduced |
| G10 | No agreed checklist for whether a dataset is suitable for evaluating foundation models and VLMs | A. Partial: Turkbey 2025 data labels; Datasheets; Healthsheet | This motivates our [EVALUATION_SUITABILITY_FRAMEWORK.md](EVALUATION_SUITABILITY_FRAMEWORK.md) (E1–E10, **proposed**) |
| G11 | Spectrum and subgroups (race, screening vs referral) are rarely recorded | L (PI-CAI: ethnicity not recorded; ESUR) | Fairness and transfer cannot be assessed |

**Not established.**
- That any specific published model was inflated by pretraining contamination
  on prostate data. Overlap shows only a *risk*.
- Phuntsho 2026 advises reporting unresolved overlap as "provenance
  uncertainty", not as proven contamination.
