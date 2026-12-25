# R05 error taxonomy for prostate MRI report statements (draft v0.1, for review)

**Status: our proposal. Not validated.**
- The categories come from the report elements required or recommended by
  PI-RADS v2/v2.1. Those were verified for the
  [clinical workflow](../../../PROSTATE_MRI_CLINICAL_WORKFLOW.md) (Stage 7;
  [R2, R3, R5]).
- Published error taxonomies from other modalities will be mapped onto it
  from the literature inventory (see [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md)).
- No radiologist has reviewed it yet.

**Not a validated framework.** This repository contains no validated report
verification framework for prostate MRI.

**Conceptual inspiration.** A separate, ongoing, unpublished chest X-ray
project by the team uses these principles:
- claim-level verification;
- claim-blinded, independent evidence collection;
- anatomical grounding;
- assessment by multiple models;
- confidence and uncertainty;
- the labels *supports / uncertain / refutes / insufficient evidence*;
- radiologist evaluation.

These are used here only as **conceptual inspiration** for a possible
future prostate MRI framework (study S03). That work is not cited as
evidence, its results are not reproduced here, and it has **not** been
tested on prostate MRI.

The approved framework documentation will be provided when S03 begins.
Published approaches are reviewed independently in the evidence matrix.
Prostate MRI also differs greatly from chest X-ray:
- 3D, multi-sequence images;
- zone-dependent scoring;
- a 41-sector map.

## 1. Unit of analysis

A **statement**: one claim in a report. For example: "12 mm
lesion in the left peripheral zone, mid-gland, posterolateral; markedly
hypointense on ADC; PI-RADS 4."

Each statement is split into **attributes**. Errors are coded per attribute.

## 2. Attribute errors (what can be wrong *within* a statement)

| Code | Attribute | Example error | Why it matters clinically |
|---|---|---|---|
| A1 | **Existence** | A lesion reported where none is visible | Unnecessary biopsy |
| A2 | **Laterality** | Left ↔ right swap | Wrong-side biopsy targeting |
| A3 | **Zone** | PZ ↔ TZ | Changes the dominant sequence and therefore the scoring rule [R3] |
| A4 | **Level and sector** | Base ↔ apex; wrong sector of the 41 | Targeting; surgical planning |
| A5 | **Size** | 8 mm reported as 18 mm; measured on the wrong sequence (PZ should be on ADC, TZ on T2W) | Crosses the 1.5 cm boundary between scores 4 and 5 [R3] |
| A6 | **Signal characteristics** | "Hyperintense on T2" for a suspicious lesion; ADC and DWI directions inverted | Changes the per-sequence score |
| A7 | **Per-sequence score** | DWI 3 recorded as DWI 4 | Changes the category |
| A8 | **Category logic** | The overall PI-RADS does not follow the v2.1 rules for the given sequence scores (e.g. TZ T2W 3 + DWI 4 → 3, not 4) | Internal inconsistency; detectable from text alone |
| A9 | **Extraprostatic extension, seminal vesicle, neurovascular bundle** | Missed or invented extension | Staging, surgery |
| A10 | **Volume / PSA density** | Wrong volume or arithmetic | Biopsy decisions use PSAD [R10] |
| A11 | **Uncertainty** | Hedged finding stated as certain, or the reverse | Misleads decision-making |

## 3. Report-level errors

| Code | Error | Example |
|---|---|---|
| R1 | **Unsupported finding** (hallucination) | A statement with no image evidence |
| R2 | **Missing finding** (omission) | An index lesion not reported |
| R3 | **Missing required element** | No volume, no overall category, no index lesion [R2, R5] |
| R4 | **Internal contradiction** | "No lesion" in findings but PI-RADS 4 in the impression |
| R5 | **Comparison error** | A wrong statement about change from a prior exam (PRECISE context) [R23] |

## 4. What each error needs for checking

This decides what "verification" can mean.

| Needs | Error codes | Possible reference |
|---|---|---|
| **Text only** (internal logic) | A8, R3, R4, part of A10 (arithmetic) | PI-RADS rules; no images needed |
| **Structured labels** | A1–A4 (if lesion annotations exist), A7 (if per-sequence scores are annotated) | Dataset annotations. Beware: labels are often produced by the same readers. |
| **Independent imaging evidence** | A1, A2, A3, A5, A6, A9, R1, R2 | Image measurements; independent radiologist re-reads; automated segmentation |
| **Histopathology** | Whether a lesion is truly csPCa (not a report error as such) | Targeted biopsy; prostatectomy |

**Key distinction.** A report can be **faithful to the images** and still be
wrong about the **cancer**, because MRI misses some cancers. A report can
also be correct about the cancer while describing the images wrongly.
Verification against images and validation against pathology answer
different questions.

## Change log

| Version | Date | Change |
|---|---|---|
| 0.1 | 2026-12-25 | First draft (our proposal) |
| 0.2 | 2026-12-25 | Published methods mapped onto these codes in [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md). Literature confirms laterality, negation, numerical, omission/insertion and comparison errors as categories in other modalities (Sun 2025; Salam 2025; GREEN). No published category for per-sequence signal (A6/A7) or for uncertainty language (A11) was found. Taxonomy unchanged pending radiologist review |
