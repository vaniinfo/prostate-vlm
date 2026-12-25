# S01 comparison with the literature (scoping stage, 2026-12-25)

**Status: EXPLORATORY.**
- Published results below are **author-reported** and come from the R01 and
  R03 scoping searches. See the evidence files:
  - [R01](../../reviews/R01_foundation_models/evidence/);
  - [R03](../../reviews/R03_clinical_reliability/evidence/R03_reliability_findings.md).
- Our own results are listed separately and labelled.
- No novelty is claimed.

## 1. Our own results (motivation; not literature)

| Result | Source |
|---|---|
| HBV CNN AUROC: 0.715 development CV; 0.713 PI-CAI research test; **0.579 UCLA** | D-24.26 |
| Gland volume: 0.688 PI-CAI test; **0.613 UCLA** (the CNN was not better) | D-24.26 |
| Locked operating points at UCLA: specificity 0.06–0.12 | D-24.26 |
| OpenCLIP and BiomedCLIP probes, PI-CAI test: 0.64–0.71. Zero-shot 0.42–0.54. No probe better than volume. Correlation with small glands 0.33–0.71 | VLM_BENCHMARK_RESULTS.md |

## 2. Published evidence most relevant to S01

| Theme | Study (status) | Finding (author-reported) | Relevance to S01 |
|---|---|---|---|
| Internal → external drop | Pooch 2026, *Eur Radiol* (PR) | PI-CAI-trained, **fully supervised** nnU-Net: 0.89 internal, **0.68 PROMIS**, 0.87 Prostate158 (the semi-supervised model scored 0.66 / 0.86). The authors attribute the PROMIS drop to its stricter biopsy reference **and** 1.5 T scans, so the cause is confounded. No volume or PSA-density baseline (full text checked 2026-12-25) | The drop depends on the cohort. A PI-CAI-trained model can fall sharply |
| Local vs external training data | Carere 2026, *Can Assoc Radiol J* (PR, abstract) | Trained on PI-CAI: PI-CAI score 58 locally, vs 66 when trained on local data | Domain shift persists even at PI-CAI scale |
| Reference standard changes apparent accuracy | Johnson 2026, *Eur Radiol* (PR, abstract) | 0.86–0.91 against PI-RADS, but **0.78 against histopathology** | S01 uses histopathology labels. Radiologist scores are context only |
| Threshold transfer | Giganti 2025 (PR); Netzer 2023 (PR) | A pre-set threshold held (96/68 → 95/67) in one study. Operating points drifted widely (74–97% for a 90% target) in another | S01 pre-sets thresholds and reports both sensitivity and specificity |
| Calibration | Song 2026 (PR) | Marked miscalibration across sites (the only multi-site external calibration study found) | S01 reports calibration before any recalibration |
| How rare reliability reporting is | R03 scoping count (67 studies) | Calibration 7%; pre-set threshold 25%; simple clinical comparator 13%; prospective 1.5% | S01 includes all three of the first items |
| Clinical comparator | Roest 2024 (PR); Cassiman 2026 (PR) | Clinical model 0.67 vs multimodal 0.77 externally. No combined strategy beat PI-RADS alone | Simple comparators can be competitive |
| Prostate FM, external | ProViCNet, *npj Digit Med* 2026 (PR) | 0.875–0.966 across cohorts, including PI-CAI and UCLA as external tests | Provenance unresolved for us. Not an independent comparator yet |
| Prostate FM, external | U-Found, *Cancer Imaging* 2026 (PR, abstract) | UCLA public set AUC 0.79 without lesion training | Same external cohort as ours; different design and population definition |
| Prostate FM, multi-task | ProFound (PP) | Linear and fine-tuned tasks; PI-CAI in pretraining | Shows the PI-CAI pretraining overlap problem |
| General FM probe on prostate | EmbeddingProstate Table 2 (PP) | Linear-probe csPCa AUROC (PI-CAI / Site C / PROMIS): DINOv2 0.692 / 0.742 / 0.660; Triad 0.726 / 0.681 / 0.710; ProFound 0.697 / 0.735 / 0.705. **Each probe is trained and tested within the same cohort**, so there is no unchanged transfer. No volume or PSA-density baseline, and no calibration (full text checked 2026-12-25) | DINOv2 is a reasonable general-FM arm. S01's difference is the unchanged PI-CAI → external transfer with pre-set thresholds and a clinical baseline |
| General and medical VLMs zero-shot | R01 matrix §4 (several; mostly PP) | At or near chance on prostate MRI images | S01's zero-shot arm expects about 0.5 |
| Global supervised scale | SCARLET-1, *Radiology* 2026 (PR, abstract) | External AUC 0.84–0.89; trained on 20,471 exams, including UCLA and UCSF data | Upper reference; excluded as a comparator (overlap) |
| Pooled external performance | Chung 2026 (PR, abstract) | Pooled external AUC 0.83 (7 studies) | Context for "typical" external results |

## 3. What has not been found in the scoping searches (not a novelty claim)

- One study comparing, on the **same external patients**:
  - a conventional CNN;
  - a general vision FM;
  - general and medical CLIP models;
  - a prostate FM;
  - **and** gland volume / PSA density.
- A **leakage-safe probe protocol** with explicit pretraining-provenance
  classes per cohort.
  - R01 noted that no study compares MedSigLIP with prostate-specific encoders
    on PI-CAI with patient-level external validation.
- Calibration and transfer of pre-set thresholds for **foundation-model
  probes** on external prostate data.

These absences depend on searches that did not include Embase, Scopus or
Web of Science (see R01 and R03). They must be re-checked before any claim.

## 4. Implications for the design

1. A small advantage over gland volume would be hard to detect with UCLA's
   sample size (STATISTICAL_PLAN §6). The design states this up front.
2. Prostate FMs are hard to evaluate independently on public cohorts:
   - PI-CAI is in ProFound's and Triad's pretraining;
   - UCLA and UCSF are in PI-CAI-2B's and Park's training.

   This is itself a finding to report.
3. Because PI-RADS-referenced evaluation inflates apparent accuracy (Johnson
   2026), S01 keeps histopathology labels as the only reference.

## Full-text check (2026-12-25): new closest studies

| Study | Access | What it already did | What it means for S01 |
|---|---|---|---|
| CIFM/RTLM, Chen et al., *Front Oncol* 2026 (10.3389/fonc.2026.1844810), peer-reviewed | FT | A DINOv2-assisted ResNet18 trained on PI-CAI and **tested externally on a UCLA (Prostate-MRI-US-Biopsy) subset, n = 510**: image AUC 0.815, fusion 0.828, clinical model 0.726–0.758. Calibration curves reported. The prostate region was drawn by radiologists, and PI-RADS was re-read | **Its 0.815 at UCLA contrasts with our locked CNN's 0.579.** S01 must explain the difference: patient subset, region of interest, label definition and inputs. This is not evidence about mechanism. It is also not a frozen probe, and it has no volume-only or PSA-density-only arm |
| VESALIUS, arXiv 2612.04833 (preprint) | FT (prostate sections) | PI-CAI held-out 300: image 0.795; image + PSA density 0.822 vs PSA density alone 0.711. The test set was also used to develop the readouts. No external csPCa test | Internal only. Its pretraining data (547 datasets) may include UCLA, a provenance flag if it is ever considered as an arm |
| *Sci Rep* 2026, continual learning (s41598-026-84401-6) | **NA** (HTTP 503) | A search summary reports a PI-CAI-trained baseline of 0.514 on Prostate-MRI-US-Biopsy | **Unverified.** Read the full text before citing |

**Novelty status (qualified):** partly overlapping. No study read applies a probe fit on PI-CAI **unchanged** to an external cohort, with pre-set thresholds, calibration and a volume/PSA-density baseline, across model classes on the same patients. EmbeddingProstate (multi-cohort probes) and CIFM (UCLA external test with clinical comparators) cover parts of this. Embase and Scopus were not searched.
