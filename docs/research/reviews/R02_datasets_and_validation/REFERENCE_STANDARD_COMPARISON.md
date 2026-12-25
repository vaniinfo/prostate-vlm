# R02 reference-standard comparison (draft v0.1)

**Sources:**
- The [dataset registry](../../../DATASET_REGISTRY.md) (P = publisher-reported).
- Our own measurements (M), for PI-CAI and UCLA only.
- No UCSF data were opened. Its entries come from documentation only, and
  its outcome distributions are deliberately not shown.
- How published studies treat reference standards is summarised separately
  in [LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md).

## 1. Diagnostic collections side by side

| | PI-CAI public | Prostate-MRI-US-Biopsy (UCLA) | UCSF ProstateMR | PROSTATEx | Prostate158 | PROMIS |
|---|---|---|---|---|---|---|
| Who was included | Men scanned for suspected cancer, incl. MRI-negatives (P) | Men having MRI/US fusion biopsy, incl. repeat biopsy (P) | MRI target **and** fusion + systematic biopsy within 1 year; MRI-negatives probably excluded (P, inferred) | Men with MR-guided biopsy findings (P) | 158 patients (P) | Biopsy-naive men in a diagnostic trial (P) |
| Positive | ISUP ≥ 2 on biopsy or RP (P) | GG ≥ 2 on any core (our rule, M) | ISUP ≥ 2 (P) | Gleason ≥ 7 (P) | **GG ≥ 1** per the authors (P) | Trial definitions (Gleason ≥ 4+3 or core ≥ 6 mm, or a secondary definition) (P) |
| Negative | ISUP ≤ 1 on histopathology **or PI-RADS ≤ 2 without biopsy** (P). 468 of 1,500 had no histology (M) | Biopsied, no csPCa. **More than half are GG1** in our primary cohort (M) | Biopsied, MRI-positive, benign or GG1 (inferred) | Biopsied, not significant. PI-RADS 2 findings were not biopsied (P) | Unclear (P) | **Template-mapping biopsy in every man** (P) |
| Sampling | Systematic and/or targeted; some RP (P) | Targeted + systematic (P) | Targeted + systematic (P) | MR-guided targeted (P) | Biopsy or surgery (P) | 5 mm transperineal template + TRUS (P) |
| Follow-up | None in the public set. The hidden set has ≥ 3 years (P) | None (P) | None (P) | None (P) | None (P) | Trial follow-up (not released) |
| MRI-to-biopsy interval | Not released (P) | Measured: median about 20 days in our cohort (M) | ≤ 1 year (P); per-exam interval unknown | Not stated | Not stated | Same trial pathway (P) |
| Suspicion score | PI-RADS (routine, released 2026-07; not for benchmarking) (P) | **UCLA score** 1–5, not PI-RADS (P). 46 targets with conflicting scores (M) | PI-RADS v2 per lesion (P) | Not in the registry record (to verify) | Lesion masks for PI-RADS ≥ 4 (P) | Likert proforma (P) |
| Lesion annotation | Expert csPCa masks (P) | Radiologist target ROIs, cancer or not (P) | Boxes drawn **with biopsy knowledge** (P) | Point coordinates (P) | Masks (P) | Not described (P) |

## 2. Why this matters for evaluation (our analysis; exploratory)

1. **Spectrum.**
   - PI-CAI's imaging-only negatives (N1) are mostly "easy" normal scans.
   - UCLA and UCSF negatives were all suspicious enough to biopsy (N2).
   - The same model can therefore show very different AUROCs on the two
     kinds of dataset, with no change in its ability.
2. **Verification bias.** Collections that only include biopsied men, or
   only biopsy MRI-positive men, test a different question from collections
   that verify every man (PROMIS).
3. **Label definition.** Prostate158's GG ≥ 1 and PROMIS's definitions
   differ from the ISUP ≥ 2 used elsewhere. Results using different
   definitions are not comparable.
4. **Annotations made with outcome knowledge** (UCSF boxes) bias any
   lesion-localization evaluation.
5. **Suspicion scores are not interchangeable.** The UCLA score is not
   PI-RADS, so "PI-RADS as a comparator" is not available for UCLA.

## 3. Open questions to resolve from the literature

- How many published AI studies state the negative definition at all?
- How many evaluate on N1-type negatives and then claim screening-like
  performance?
- Has anyone quantified verification bias in prostate MRI AI?

The literature agent's findings will be added to
[LITERATURE_INVENTORY.md](LITERATURE_INVENTORY.md).
