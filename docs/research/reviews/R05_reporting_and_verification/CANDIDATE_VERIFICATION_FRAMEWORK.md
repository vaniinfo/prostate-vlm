# R05 candidate verification framework for prostate MRI report statements

**Status: PROPOSED. Not implemented, not tested, not validated.**

**What this file is.**
- A design sketch for discussion.
- It combines:
  - published methods from other modalities (see
    [EVIDENCE_MATRIX.md](EVIDENCE_MATRIX.md));
  - the draft [ERROR_TAXONOMY.md](ERROR_TAXONOMY.md).

**What it is not.** It is **not** an established or validated method for
prostate MRI. No part of it has been run on prostate MRI data.

**Conceptual inspiration.**
- Some design principles come from the team's separate, ongoing, unpublished
  chest X-ray report-verification project:
  - claim-level verification;
  - claim-blinded independent evidence collection;
  - anatomical grounding;
  - multiple-model evidence assessment;
  - confidence and uncertainty;
  - supports / uncertain / refutes / insufficient-evidence labels;
  - radiologist evaluation.
- That work is **not** cited as evidence, and its results are not reproduced
  here.
- It has **not** been validated for prostate MRI.
- The approved framework documentation will be provided when study S03
  begins. This sketch will then be revised.

## 1. Pipeline (proposed)

```mermaid
flowchart LR
    R["Report (human or AI)"] --> C["1. Split into claims<br/>(one statement = one claim)"]
    C --> A["2. Parse attributes<br/>existence, side, zone, sector,<br/>size, signal, scores, category"]
    A --> T["3a. Text-only checks<br/>PI-RADS rule logic (A8),<br/>completeness (R3), contradiction (R4)"]
    I["MRI (T2W, DWI, ADC)"] --> E["3b. Evidence collection<br/>WITHOUT seeing the claim<br/>(gland/zone masks, lesion candidates,<br/>sector map, measurements)"]
    A --> M["4. Match claim attributes<br/>to collected evidence"]
    E --> M
    M --> L["5. Label per claim:<br/>supports / uncertain /<br/>refutes / insufficient evidence<br/>+ confidence"]
    T --> L
    L --> H["6. Radiologist review<br/>(reference for evaluation)"]
```
*Original diagram, made for this proposal.*

## 2. Steps and their published analogues

| Step | What it does | Closest published analogue (other modality) | Prostate-specific need |
|---|---|---|---|
| 1. Claim splitting | Break a report into single statements | AtomiMed (atomic facts, PP); RadFact (sentence-level, PP) | Prostate reports contain many negative statements (no EPE, no SV invasion). MedGrounder handles "zero regions" (PP) |
| 2. Attribute parsing | Turn a statement into fields | Text-only extractors reach about 93–99% on stated prostate fields (Odisho, Dykstra, Di Palma) | Location is the weakest field (87.7%) and must be checked |
| 3a. Text-only checks | Apply PI-RADS v2.1 rules; check required elements; catch contradictions | Completeness checks (Zhang D 2023; Ventimiglia 2026) | A rule checker for A8 was **not found**; it would need to be built from the PI-RADS v2.1 tables |
| 3b. Claim-blinded evidence | Collect image evidence **before and independently of** the claim, so the claim cannot bias it | EviGround-CT (3D grounding, PP); AutoRG-Brain (MRI, PP); FactCheXcker (measurement modules, CONF) | Gland and zone segmentation (well established); lesion candidates (detection models); a 41-sector map from zonal masks (Walter-Rittel: algorithm 80%, readers 55%) |
| 4. Matching | Compare claim attributes with evidence | RadMatch (10-attribute matching, PP); phrase-grounded fact-checking (CONF) | Tolerance rules for size (measurement variability) and sector (neighbouring sectors) |
| 5. Labelling | Four labels plus confidence | Semantic-entropy abstention (VQA only, PR); ReXTrust (model internals) | **Uncertainty evaluation for reports does not exist in the literature.** "Insufficient evidence" must be allowed: signal descriptors have no automated truth |
| 6. Radiologist evaluation | The reference for whether the verifier is right | GREEN / ReXVal (6 radiologists, 200 pairs); CERA-Bench (489 adjudicated errors) | Prostate radiologists; agreement between readers as a ceiling |

## 3. What can and cannot be checked automatically (from the taxonomy §4)

| Check | Possible with | Not possible without |
|---|---|---|
| Category logic (A8), completeness (R3), contradiction (R4) | Text alone | — |
| Gland volume and PSA density (A10) | Segmentation | A segmentation model validated on the target data |
| Existence, side, zone (A1–A3) | Lesion candidates plus zonal masks | Reliable lesion detection (current csPCa detectors miss some lesions and over-call others) |
| Sector (A4) | Sector map from zonal masks | A consensus sector reference, because experts agree poorly |
| Signal descriptors, per-sequence scores (A6, A7) | Possibly ADC values; otherwise "insufficient evidence" | An independent radiologist re-read |
| Whether a lesion is cancer | — | Histopathology. That is a separate question from whether the report matches the images |

## 4. Proposed evaluation design (for a future S03 protocol; not approved)

1. **Synthetic perturbation set.**
   - Take real reports, or project-written test statements derived from
     **annotations only**.
   - Inject laterality, zone, sector, size, category and negation errors.
   - This follows the ReXErr, Salam and Sun error-injection designs and
     phrase-grounded fact-checking.
2. **Baselines:**
   - an image-blind checker (text and priors only);
   - a "normal template" report. RadMatch found that this beats many CT
     generators.
3. **Radiologist adjudication** of a sample, with inter-reader agreement
   reported.
4. **Separate reference standards** by statement type (see the
   [literature inventory](LITERATURE_INVENTORY.md) §6).

**Data constraint.**
- No public prostate MRI dataset with authentic clinical reports exists. This
  is our observation from the registry and also matches the literature
  (R02).
- Any evaluation set must therefore be built from annotations or obtained
  under an approved data agreement.
- UCLA data are reserved for pre-specified evaluations (AGENTS.md).
- Nothing here authorises use of any dataset.
