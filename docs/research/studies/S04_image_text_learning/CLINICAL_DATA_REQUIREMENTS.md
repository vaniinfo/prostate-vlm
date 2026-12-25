# S04 clinical data requirements: legitimate paired MRI–report data

**Status: PROPOSED (2026-12-25).**
- No institution has been approached.
- No data have been requested.
- Nothing here authorises contact.

## 1. What is needed

| Item | Requirement |
|---|---|
| Images | bpMRI (T2W axial, high-b DWI, ADC), DICOM, ≥ 2,000–3,000 exams (planning estimate) |
| Reports | The **original** radiology report for each exam. It is never reconstructed, summarised or rewritten by AI. |
| Outcomes (evaluation subset only) | Biopsy or prostatectomy histopathology (ISUP), and the biopsy type, for ≥ 300 held-out exams |
| Metadata | Scanner vendor and model, field strength, b-values, report date relative to the MRI |
| Exclusions | Exams also present in PI-CAI, UCLA (Prostate-MRI-US-Biopsy) or UCSF ProstateMR, to avoid overlap with this project's cohorts. These are checked with the partner. |

## 2. Legal and ethical requirements

1. **Ethics approval** (IRB or equivalent) at the partner, covering secondary
   use of images and reports for AI research, or a documented waiver.
2. **A data-use agreement** specifying:
   - the purpose;
   - the permitted analyses;
   - no redistribution;
   - storage location and security;
   - retention and destruction;
   - publication of aggregate results only;
   - no re-identification;
   - ownership of the models trained on the data.
3. **De-identification at the partner site, before anything leaves it:**
   - DICOM header de-identification by the partner's standard tools;
   - **report de-identification** with a validated method (e.g. a
     transformer with surrogate replacement; published F1 about 0.97–0.99),
     **run on premises**;
   - **no reports sent to external or cloud APIs** for de-identification or
     any other step.
4. **A data-protection assessment** where required (e.g. GDPR for EU
   partners).

## 3. Preferred collaboration models (in order)

| Model | How it works | Why |
|---|---|---|
| **A. Compute at the partner (hidden test set)** | Training and evaluation code goes to the partner. Only aggregate metrics come back (as in the PI-CAI hidden test). | Reports never leave the institution. This is the easiest to approve. |
| **B. Federated learning** | Several sites train locally, and only model updates are shared (e.g. Flower; Moradi 2025) | Multi-site; more complex; model updates may still need review |
| **C. Data transfer under a DUA** | De-identified data are moved to project storage (local, encrypted, on D:; no cloud) | Simplest technically; hardest to approve; the public repository must never contain any of it |

## 4. Project-side safeguards

- Nothing from partner data is committed to the public repository:
  - no images;
  - no report text, including examples;
  - no per-patient outputs;
  - no weights trained on partner data, unless the DUA allows it and the
    lead approves.
- The report-cleaning rules (methodology §4) are applied, and the residual
  leakage test is run, **before** any training.
- Partner data are registered in the
  [dataset registry](../../../DATASET_REGISTRY.md) with their role and
  restrictions, in the same change that first refers to them.

## 5. Questions to settle with a partner

1. Does their consent or waiver cover AI training on report text?
2. Can reports be de-identified on premises with a validated tool?
3. Which collaboration model (A, B or C) can their governance approve?
4. Do any of their exams appear in public datasets (PI-CAI, Prostate158,
   UCLA, UCSF)?
5. Authorship, acknowledgement and the conditions for releasing code and
   models.
