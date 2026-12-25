# S03 illustrative examples (fictional; no patient data)

**Status: ILLUSTRATIVE ONLY.**
- Every exam, claim, number and verdict below is **invented** to show how
  the proposed rules would work.
- None comes from a patient, a dataset, a model output or a run.
- No images are shown.
- The tolerances used are the **placeholders** from
  [CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md) §3, written as symbols or as clearly
  invented numbers.

## Example 1: a correct claim

**Claim:** "A 12 mm lesion in the right peripheral zone at the mid-gland,
markedly hypointense on the ADC map."

| Attribute | Evidence (fictional) | Verdict |
|---|---|---|
| Presence (K1) | A tier V candidate region at the claimed site | SUPPORTS |
| Side (K3) | Centroid 9 mm right of the midline (beyond X mm) | SUPPORTS |
| Zone (K3) | 92% of the region in the PZ mask (≥ Y%) | SUPPORTS |
| Level (K2) | Centroid in the middle third of the gland extent | SUPPORTS |
| Size (K4) | 11 mm measured on ADC (PZ → ADC is the correct sequence), within ±T1 | SUPPORTS |
| ADC (K6) | Region median well below the same-zone reference tissue, beyond the reproducibility margin | SUPPORTS |
| **Claim** | | **SUPPORTS** (evidence trail listed) |

## Example 2: a laterality error

**Claim:** "Lesion in the **left** peripheral zone…" The evidence is as in
Example 1.

| Attribute | Evidence | Verdict |
|---|---|---|
| Side | Centroid 9 mm right of the midline | **REFUTES** |
| Others | As in Example 1 | SUPPORTS |
| **Claim** | Worst attribute | **REFUTES**, with "laterality" as the failed attribute |

## Example 3: a size claim on the wrong sequence

**Claim:** "A 15 mm lesion in the right peripheral zone, measured on T2W."

| Attribute | Evidence | Verdict |
|---|---|---|
| Size | PI-RADS v2.1 measures PZ lesions on ADC. The claim names T2W. | **INSUFFICIENT EVIDENCE**, flag `sequence_mismatch` |
| (secondary) | The ADC diameter is 11 mm, shown for information only | — |
| **Claim** | | INSUFFICIENT EVIDENCE, flagged for review |

*Why not REFUTES:* the lesion may really measure 15 mm on T2W. The error is
the choice of sequence, and that is reported as such.

## Example 4: a border-zone lesion

**Claim:** "Lesion in the transition zone."

| Attribute | Evidence | Verdict |
|---|---|---|
| Zone | 55% of the region in the TZ mask and 45% in the PZ mask (below Y% for either) | **UNCERTAIN** |
| **Claim** | | UNCERTAIN (reason: border region) |

## Example 5: misregistration

**Claim:** "Lesion in the right PZ, markedly hypointense on ADC."
- The input check finds that the ADC gland outline is shifted 7 mm from the
  T2W gland outline (beyond the tolerance).

| Attribute | Evidence | Verdict |
|---|---|---|
| Zone, side | Assigned on T2W masks, but the ADC region does not overlap | **UNCERTAIN**, flag `misregistration` |
| ADC | Measured in a region that may be displaced | **UNCERTAIN** |

## Example 6: a hallucinated sequence

**Claim:** "Early focal enhancement on DCE."
- The exam has no DCE series (metadata, E6).

| Attribute | Verdict |
|---|---|
| Sequence exists | **REFUTES** (the only metadata-only refutation) |

## Example 7: a "no lesion" claim without a validated detector

**Claim:** "No suspicious focal lesion."
- No lesion detector meets the tier V bar.

| Attribute | Verdict |
|---|---|
| Presence | **INSUFFICIENT EVIDENCE**: absence cannot be confirmed without validated detection |

## Example 8: overconfident wording

**Claim:** "Definite tumour in the left TZ."
- Zone: UNCERTAIN (border).
- Presence: UNCERTAIN (only tier U evidence).

| Attribute | Verdict |
|---|---|
| Certainty (K7) | Flag **overconfident**: definite wording, but no attribute is SUPPORTED |

## Example 9: a circular "check" (what the design forbids)

A report generator writes "lesion in the right PZ". It is then asked "Is
there a lesion in the right PZ?" and answers "yes".

**This is not verification.**
- The generator is excluded as an evidence source (rule I1 in
  [PROPOSED_ARCHITECTURE.md](PROPOSED_ARCHITECTURE.md) §5).
- Its answer is not recorded as evidence at all.
