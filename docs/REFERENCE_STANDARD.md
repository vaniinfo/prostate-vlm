# Reference standard: biopsy-confirmed vs non-biopsy-confirmed labels

Status: 2026-12-24. Aggregate counts only, computed from the cohort files and
the exam records (`label_provenance`). No patient-level information.

## 1. How PI-CAI defines the label

The target is clinically significant prostate cancer (csPCa), meaning ISUP
grade group ≥ 2. A PI-CAI exam gets its label in one of two ways:

| Label source | What it means | Possible labels |
|---|---|---|
| **Histopathology** (biopsy or prostatectomy) | Tissue was examined. Most biopsies were MRI-targeted, some systematic. | positive or negative |
| **MRI-negative, no histopathology** | The radiologist read the MRI as PI-RADS 1–2, and no tissue was taken. The exam is labelled negative **because the MRI looked normal**. There is no follow-up in the public data. | negative only |

**Consequences of this definition:**
- Every positive is biopsy-confirmed.
- Every PI-RADS ≥ 3 exam was biopsied.
- Every non-biopsied exam is negative, with PI-RADS ≤ 2.

## 2. Composition of the cohorts used

| Cohort | Role | Patients | Positive (all biopsy-confirmed) | Biopsy-confirmed negative | Non-biopsied (MRI-negative) negative | Share of negatives not biopsied | Biopsy-confirmed subset (n, positive) |
|---|---|---|---|---|---|---|---|
| `picai_dev_pool_eval` | development CV, held-out side | 1,031 | 292 | 417 | 322 (PI-RADS 2: 296, PI-RADS 1: 26) | 43.6% | 709, 292 |
| `picai_dev_pool_all` | development CV, training side (exams) | 1,046 exams | 296 | 424 | 326 | 43.5% | 720, 296 |
| `picai_research_test` | research test (already observed) | 444 | 126 | 178 | 140 (PI-RADS 2: 124, PI-RADS 1: 16) | 44.0% | 304, 126 |

The development and test cohorts have almost the same composition, because
the research split was stratified. The external cohort (Prostate-MRI-US-Biopsy)
is different: its labels are histopathology for 952 of 1,037 records and
"unknown" for the rest, and it has **no** MRI-only negatives.

## 3. How this can affect evaluation and interpretation

1. **Part of the negative class is defined by the MRI read.** A model that
   learns "what a normal-looking MRI looks like" scores well on the
   non-biopsied negatives without learning cancer-specific features. So:
   - **all-patient AUROC** mixes two tasks: cancer vs biopsied benign, and
     cancer vs normal-looking MRI;
   - the **biopsy-confirmed subset** isolates the harder task.
   - In development CV, every v2 CNN and gland volume is 0.03–0.05 AUROC
     lower there: the CNNs 0.61–0.67 vs 0.64–0.72 on all patients, and gland
     volume 0.596 vs 0.647.
   - On the v1 test the drop ranged from 0.02 to 0.07.
2. **Easy vs hard negatives (development, exploratory).**
   - The HBV CNN separates positives from MRI-negative unbiopsied negatives
     with AUROC 0.76–0.79, and from biopsied negatives with only 0.65–0.68.
   - Gland volume shows the same pattern: 0.710 vs 0.593. Unbiopsied
     negatives have larger glands (median 62.1 mL, vs 49.4 mL for biopsied
     negatives and 42.0 mL for positives).
3. **Possible label noise in the negatives.** Some MRI-negative,
   non-biopsied men may have undetected csPCa. Published series of MRI-negative
   men report a small but non-zero csPCa rate; we have no follow-up to measure
   it here. This would push measured AUROC in either direction, depending on
   whether the model agrees with the radiologist.
4. **PI-RADS is partly circular.** The radiologist's PI-RADS both decides
   who is biopsied and defines the non-biopsied negatives. So:
   - its AUROC is inflated: 0.870 on test, but 0.776 on the biopsy-confirmed
     subset;
   - it is reported as **context**, never as a fair image-only comparator;
   - comparisons with PI-RADS are reported only on the biopsy-confirmed
     subset, and even there with this caveat.
5. **External transfer.** The external cohort has no MRI-only negatives, so
   all-patient PI-CAI numbers are not expected to transfer directly. The
   biopsy-confirmed PI-CAI subset is the closer analogue.

## 4. How the subset analysis is used

- The biopsy-confirmed subset is reported for every model, next to the
  all-patient result. It is never a replacement for it.
- **It is not representative of the whole population.**
  - The men in it were selected for biopsy, mostly because their MRI was
    suspicious.
  - It therefore has a higher prevalence: 0.41, vs 0.28 overall.
  - Its negatives are harder.
  - Its results describe performance among men who would be biopsied. They
    do not describe screening performance.
- Neither analysis is used to select models.
