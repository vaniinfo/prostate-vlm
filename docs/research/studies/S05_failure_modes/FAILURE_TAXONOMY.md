# S05 failure taxonomy (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**
- No radiologist has reviewed it.
- The categories are hypotheses about **where** models may fail. They are
  not explanations of **why** our model failed at UCLA.

**Terms:**
- **Failure:** a patient-level error. That is a false positive (FP: a high
  score, no csPCa) or a false negative (FN: a low score, csPCa present), at a
  stated operating point, or a poor ranking within a stratum (AUROC).
- **Axis:** a property of the patient, image or reference standard along
  which failures may concentrate.

## Axes and categories

| Axis | Code | Category | How it is measured | Evidence that it matters (see [LITERATURE_MATRIX.md](LITERATURE_MATRIX.md)) | Needs a radiologist? |
|---|---|---|---|---|---|
| **A. Anatomy** | A1 | Gland size (tertiles; > 80 mL) | Gland mask volume (method stated per cohort; D-24.23) | Segmentation worse in large glands; systematic biopsy under-samples them; volume alone ranks csPCa | No |
| | A2 | Zone of the index lesion (PZ / TZ / anterior / multifocal) | AI zonal masks + lesion masks (PI-CAI); target ROI location (UCLA, if available) | TZ harder for readers and AI; MRI-invisible tumours are often anterior or in the TZ | Verify a sample |
| | A3 | Lesion size (index lesion volume; < 0.5 mL) | Expert mask or target ROI volume | Small lesions are missed | No |
| **B. Image quality** | B1 | PI-QUAL v2 (binary: adequate vs inadequate), per sequence | Two readers | Mixed evidence (effects in some studies, none in others) | **Yes** |
| | B2 | DWI quality: distortion, low SNR, gas artefact | Reader rating + automated descriptors (e.g. gland-mask overlap T2W vs ADC; background noise) | DWI is the weakest sequence; gas artefact does not always matter | Yes (rating) |
| | B3 | Motion / blurring on T2W | Reader rating | — | Yes |
| **C. Acquisition** | C1 | Vendor, field strength, coil | DICOM headers | Mixed: one study found no device effect; another found quality and field-strength effects | No |
| | C2 | High-b type: acquired vs **calculated**; b-value | DICOM headers / dataset documentation | Calculated and acquired high-b images differ | No |
| | C3 | T2W type: 2D vs 3D; slice thickness | DICOM headers | — | No |
| | C4 | **Misregistration** between T2W and ADC/high-b | Automated: gland-mask overlap or centroid shift across sequences; reader confirmation on a sample | Distortion of 1–9 mm documented; its effect on AI is not measured (gap) | Confirm a sample |
| **D. Clinical phenotype** | D1 | **Benign disease / mimic** in FPs: BPH nodule, prostatitis, haemorrhage, atrophy, central zone, AFMS | Reader categorization (+ pathology where available) | BPH and mimics are known FP sources | **Yes** |
| | D2 | **Low-grade cancer (GG1)** among negatives | Pathology field | Detectors flag GG1; UCLA negatives are GG1-rich (observed) | No |
| | D3 | csPCa grade among positives (GG2 vs ≥ GG3) | Pathology field | Low-volume GG2 is often missed | No |
| | D4 | PSA / PSA density stratum | Clinical fields | — | No |
| **E. Reference standard and spectrum** | E1 | Verification type: MRI-negative without biopsy / systematic / targeted / both / prostatectomy | Dataset fields | The reference drives apparent accuracy (PROMIS) | No |
| | E2 | Time from MRI to biopsy | Dataset fields | — | No |
| | E3 | Cohort prevalence and selection (screening vs biopsy-referred) | Cohort documentation | Prevalence differences change the operating points | No |
| **F. Model behaviour** | F1 | Model disagreement: HBV vs full bpMRI vs volume; CNN vs PI-RADS | Stored predictions | — | No |
| | F2 | Overconfident errors (extreme scores on wrong cases) | Stored predictions | — | No |
| | F4 | **Processing failure** (exam could not be scored: segmentation or crop failure, missing sequence) | Pipeline logs | Ferreira 2026: 14 unprocessable exams | No |
| | F3 | Score shift across cohorts (label-free) | Score distributions (already done post hoc at UCLA) | — | No |

## Rules for using the taxonomy

1. **Categories are not causes.** Finding that failures concentrate in a
   category is an **association** in exploratory data.
2. **Axes are entangled.** At UCLA, acquisition (C), reference standard (E)
   and phenotype (D2) change **together**. No single-cohort analysis can
   separate them (checkpoint 5 report, limitations). Every S05 result states
   which other axes differ at the same time.
3. **Counter-evidence is reported** alongside supporting evidence for each
   category.
4. A category becomes a **confirmatory hypothesis** only if:
   - it is pre-specified;
   - it is tested on untouched data;
   - it has an interaction test;
   - it is graded with credibility criteria (ICEMAN).
