# S03 claim taxonomy (proposed, draft v0.1)

**Status: PROPOSED (2026-12-25).**
- No radiologist has reviewed it.
- It builds on the
  [R05 error taxonomy](../../reviews/R05_reporting_and_verification/ERROR_TAXONOMY.md)
  (v0.2). The error codes in brackets (A1–A11, R1–R5) refer to that file.

**Term:** a **claim** is one checkable statement about the images. For
example, "There is a lesion in the left peripheral zone."

## 1. Claim types (v1 scope)

| Code | Claim type | Example claim | Attributes parsed | R05 error codes |
|---|---|---|---|---|
| **K1** | Lesion presence | "A focal lesion is present." / "No suspicious lesion." | existence (yes/no); count | A1, R1, R2 |
| **K2** | Anatomical location (level) | "…at the mid-gland." | base / mid / apex; anterior / posterior; sector (optional) | A4 |
| **K3** | Laterality and zone | "…in the left peripheral zone." | left / right / bilateral or midline; PZ / TZ / CZ / AFS | A2, A3 |
| **K4** | Lesion dimensions | "…measuring 14 mm on ADC." | maximum diameter (mm); sequence of measurement; plane | A5 |
| **K5** | Gland volume (and PSA density, if stated) | "Prostate volume 48 mL (ellipsoid)." | volume (mL); method; PSAD and the PSA used | A10 |
| **K6** | Diffusion and other imaging characteristics | "Markedly hypointense on ADC, hyperintense on high-b DWI." / "Homogeneous low T2 signal, lenticular." | sequence; signal direction; degree; shape or margin terms | A6 |
| **K7** | Uncertainty and evidence sufficiency | "Possibly…", "cannot exclude…", "definite…" | certainty level stated (hedged / neutral / definite) | A11 |

**Recorded but not verified against images in v1:**

| Code | Claim type | Why not verified |
|---|---|---|
| K8 | PI-RADS category and per-sequence scores | Needs reader consensus (κ about 0.6). Checked only for **internal rule consistency** (text-only, A8) and against readers in the evaluation. |
| K9 | EPE, seminal vesicle or neurovascular bundle involvement | Needs expert reading; no public masks |
| K10 | Cancer present / Gleason grade | A pathology question, not an image-fidelity question (R05 "key distinction") |
| K11 | Comparison with a prior exam | No prior exams in the planned data |

## 2. Verdict labels

| Label | Meaning | When it is allowed |
|---|---|---|
| **SUPPORTS** | Independent evidence agrees with the claim within the stated tolerance | Only when **validated** evidence (tier V, see [REFERENCE_REQUIREMENTS.md](REFERENCE_REQUIREMENTS.md)) covers the claim, and its quality checks pass |
| **REFUTES** | Independent evidence disagrees beyond the tolerance | Same conditions as SUPPORTS |
| **UNCERTAIN** | Evidence exists but is borderline (inside the grey zone between the agreement and disagreement tolerances), conflicting between sources, or only from unvalidated sources | Always allowed |
| **INSUFFICIENT EVIDENCE** | No evidence source covers this claim, or the needed input is missing or failed quality checks (e.g. no ADC, misregistration detected) | Always allowed. It is the correct answer for K6 "shape or margin" terms in v1. |

**Rules:**
- The label states **whether the images support the claim**. It never says
  whether the patient has cancer.
- Each label comes with: the evidence sources used, the measured values, the
  tolerance applied, and any quality flags. "No unexplained verdicts."
- A claim with several attributes (e.g. side + zone + size) is labelled per
  attribute first. The claim label is the **worst** attribute label, in the
  order REFUTES > UNCERTAIN > INSUFFICIENT > SUPPORTS. All attribute labels
  are reported as well.

## 3. Decision rules per claim type (proposed placeholders)

**The tolerance values are placeholders, and they stay provisional until radiologist consultation (D-24.35).** Error-severity definitions are provisional too.

**About the placeholders:**
- They will be set with radiologists from published measurement variability
  ([LITERATURE_EVIDENCE.md](LITERATURE_EVIDENCE.md) §2) before any run.
- They are **verification tolerances, not clinical thresholds**, and they
  are frozen before evaluation.

| Claim | Evidence used | SUPPORTS | REFUTES | Otherwise |
|---|---|---|---|---|
| K1 presence: "lesion present" | Lesion candidates from a validated detector (if one meets the tier V bar), plus K3 location | A candidate overlaps the claimed location | No candidate anywhere **and** the detector's documented sensitivity is high enough to make absence informative | UNCERTAIN; INSUFFICIENT if no tier V detector exists |
| K1 presence: "no lesion" | Same | No candidate | A high-confidence candidate exists | UNCERTAIN |
| K2 level | Gland mask (slice extent in thirds) + the lesion's or candidate's centroid | Same third | Two thirds away (base vs apex) | UNCERTAIN (neighbouring third, or within 1 slice of a boundary) |
| K3 side | Gland midline + centroid, in patient coordinates | Same side, ≥ X mm from the midline | Opposite side, ≥ X mm from the midline | UNCERTAIN near the midline |
| K3 zone | Zonal masks (majority of the region) | Same zone with ≥ Y% of the region | Other zone with ≥ Y% | UNCERTAIN for mixed or border regions |
| K4 size | Diameter measured on the claimed sequence within the candidate or expert-defined region | Within ±T1 mm or ±P1% | Beyond ±T2 mm or ±P2% | UNCERTAIN in between. INSUFFICIENT if the claimed sequence is not the PI-RADS sequence for the zone (flagged as a sequence error) |
| K5 volume | Segmentation volume and an automated ellipsoid from the mask | Within ±P3% of the method-matched value | Beyond ±P4% | UNCERTAIN in between, or when methods differ |
| K5 PSAD | Arithmetic: PSA ÷ the stated volume | Arithmetic correct | Arithmetic wrong (a text-only check) | — |
| K6 ADC direction | Median ADC in the region vs the reference tissue in the same zone (contralateral, same level) | Direction matches and the difference exceeds the reproducibility margin (wCV-based) | The opposite direction beyond the margin | UNCERTAIN inside the margin |
| K6 high-b, T2 direction | Relative signal in the region vs the reference tissue (same sequence, same slice) | As for ADC, with a margin set by readers | — | UNCERTAIN in v1 unless readers set a margin |
| K6 shape and margin terms | None automatic | — | — | INSUFFICIENT EVIDENCE |
| K7 certainty | The certainty stated in the claim vs the verdicts of its other attributes | — | "Definite" wording when the attribute verdicts are UNCERTAIN or INSUFFICIENT → flag **overconfident** | Hedged wording with SUPPORTS → flag **under-confident** (reported, not an error) |

## 3a. Absence of evidence is not evidence of absence (D-24.35)

A detector that finds **no candidate** has produced *no evidence*. It has
**not** shown that there is no lesion.
- **A "no candidate" result never SUPPORTS a "no lesion" claim** on its own.
  Such a claim gets INSUFFICIENT EVIDENCE (or at most UNCERTAIN).
- The only exception would be a detector whose sensitivity has been
  validated locally, for the relevant lesion type and size, at a pre-set
  level, with that sensitivity stated in the verdict. No such detector
  exists in this project.
- Likewise, a lesion claim with no detector candidate is **not** REFUTED for
  that reason alone. Detectors miss lesions.
- **Missing evidence and negative evidence are recorded in different
  fields**, so reports can show how often a verdict rested on absence.

The K1 rows in §3 are read with this rule. The REFUTES condition for "lesion
present" requires a validated, documented high sensitivity, and **none
qualifies at present**.

## 4. Error mechanisms the verifier must expose (not hide)

| Mechanism | How it shows up | Verifier behaviour |
|---|---|---|
| **Mismatched sequence** (the claim says ADC; the evidence was computed on T2W, or the input was labelled with the wrong sequence) | Inconsistent K6 directions; the K4 size sequence does not match the zone rule | A metadata check (E6) is run first. A mismatch makes that attribute INSUFFICIENT and adds the flag `sequence_mismatch`. It is never silently corrected. |
| **Spatial misalignment** (T2W vs ADC/DWI) | Zone or side assignment differs between sequences | A registration check (E7). Above the tolerance: zone and side verdicts become UNCERTAIN, with the flag `misregistration`. |
| **Missed lesion** (omission) | Not visible at claim level | A report-level check: tier V candidates not mentioned by any claim → `possible_omission` (UNCERTAIN, not REFUTES, because detectors over-call) |
| **Unsupported measurement** | A number with no region or sequence, or one beyond the tolerance | K4/K5 rules; numbers with no checkable region → INSUFFICIENT + `unanchored_measurement` |
| **Overconfident statement** | Definite wording without supporting evidence | K7 flag |
| **Hallucinated input** (e.g. the claim describes DCE when none was acquired) | A claim about a sequence that is absent | REFUTES at the metadata level (the sequence is absent). This is the only metadata-only REFUTES. |
