# R02 comparison with existing reviews (scoping stage, 2026-12-25)

**Status: EXPLORATORY. This file makes no novelty claim.** Sources are in
[LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md) and the
[evidence file](evidence/R02_dataset_literature_findings.md).

## 1. What changed since the 2022 anchor review (Sunoqrot et al.)

| Change | When | In the 2022 review? |
|---|---|---|
| PI-CAI public release (1,500 exams), challenge results and reader study | 2022–2024 (*Lancet Oncol*) | Announced only |
| PI-CAI: all 1,500 cases now human-annotated (205 new expert annotations) | July 2025 | No |
| PI-CAI-2B / SCARLET-1, trained on four continents, including UCSF and UCLA data | 2026 | No |
| UCLA Prostate-MRI-US-Biopsy v2 adds DWI/ADC; now used in foundation-model pretraining | 2023– | v1 only |
| UCSF ProstateMR public release (gated) | 2026 | No |
| fastMRI Prostate (raw k-space) | 2024 | No |
| BIMCV-Prostate (access suspended); LUND-PROBE (*Sci Data* 2025); CHAIMELEON prostate; Cancer-Net PCa-Data (derived from PROSTATEx) | 2023–2026 | No |
| QIN-PROSTATE retired by TCIA | April 2026 | Listed as available |
| PI-RADS Steering Committee AI data requirements | 2025 | No |
| ESUR working-group report (verification bias; ≥ 3-year negatives) | 2026/27 | No |
| **Prostate foundation models pretrained on public test sets** (Triad, ProFound, VoxForge) and VLM/embedding models trained on private reports | 2025–2026 | No: **a new kind of leakage** |

## 2. Element-by-element comparison

| R02 element | Sunoqrot 2022 | Dishner 2024 | Others | Covered? |
|---|---|---|---|---|
| Inventory of prostate datasets | Yes (17) | Yes (13; overlapping sets added together) | — | Covered, but out of date |
| Systematic search for datasets | No | Partly | — | Weak |
| Reference standards compared | Discussed in general terms | No | Turkbey 2025 sets the requirements but does not compare datasets | **Not compared across datasets** |
| Negative-case definitions | PI-CAI only | No | Steering Committee; ESUR | **Not compared across datasets** |
| Patient overlap between datasets | Partly (NCI-ISBI; PI-CAI) | Not for prostate | Murugesan 2024 (one pair) | Partly |
| Repeat exams | No | No | — | Not covered |
| Pretraining overlap of foundation models | No | No | Phuntsho 2026 (general); Xu 2026 preprint (VQA) | **Not covered for prostate** |
| Availability of genuine reports | Partly (PROSTATE-DIAGNOSIS) | Partly | — | **Not systematically covered** |
| Licences and access stability | No | Access only | Jiménez-Sánchez 2024 (general) | Not covered for prostate |
| Framework for independent evaluation | No | No | Steering Committee checklist (data labels) | Partly |

## 3. Assessment

- Within the databases we searched, no prostate dataset review since 2022 has
  been found. The topic has clearly changed since then.
- The most distinctive possible contributions are:
  - comparing negative definitions and reference standards across datasets;
  - a pretraining-overlap audit;
  - documenting that no public paired image–report data exist.
- Embase, Scopus and Google Scholar must be searched before any statement
  about novelty.
- **Our own observations are not literature.** The project's own findings are
  listed in [OBSERVED_LIMITATIONS.md](OBSERVED_LIMITATIONS.md). Examples:
  - 468 PI-CAI cases with no histology;
  - repeat exams;
  - the UCLA volume field equals the segmentation volume.

  These could be reported as a separate audit section. They must be labelled
  as the project's own measurements.
