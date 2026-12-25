# R05 clinical questions for radiologists and urologists

**Status: PROPOSED.**
- These are questions we would like clinical co-authors to answer before any
  verification work is designed.
- They are not survey items, and no answers are assumed.

## A. Which errors matter

1. Which statement errors would change patient management? For example:
   - wrong side;
   - wrong sector;
   - wrong zone;
   - size across the 1.5 cm boundary;
   - wrong category;
   - missed EPE.

   How would you rank them by harm?
2. Is a wrong sector a clinically important error if the lesion is right but
   the sector is one away? How much tolerance is acceptable for targeting?
3. How much size difference counts as an error rather than measurement
   variability? Should it differ by sequence: ADC for the peripheral zone,
   T2W for the transition zone?
4. Should an omitted negative statement (for example, "no seminal vesicle
   invasion") count as an error?

## B. Reference standards

5. For checking a **PI-RADS category**, is one independent expert re-read
   enough, or is a consensus of two or more readers required?
6. For checking **location**, would you accept a sector map derived
   automatically from zonal segmentation? Published data suggest experts and
   algorithms disagree often (Walter-Rittel 2025: experts named the correct
   sector in 55% of reads).
7. How should we treat a statement that matches the images but is wrong about
   cancer on biopsy, or the reverse?

## C. Uncertainty and language

8. Which hedging phrases do you use ("cannot exclude", "equivocal",
   "probable")? Should a verifier treat them as claims or as uncertainty?
9. When the evidence is insufficient (for example, signal descriptors), is
   "insufficient evidence" an acceptable output for a verification tool?

## D. Workflow

10. Where would claim-level checking help most?
    - Before sign-off (quality assurance)?
    - On AI drafts?
    - In structured-report fields only?
11. Which report elements are most often missing in your practice? Volume,
    PSA density, a numeric PI-RADS in the impression?
12. Would you prefer verification of structured fields only, or of free text?

## E. Prostate-specific comparison

13. For surveillance (PRECISE), how should claims about change from a prior
    exam be checked?
14. Are there statement types that are typical of prostate MRI reports and
    absent from chest X-ray report taxonomies? We would add them to
    [ERROR_TAXONOMY.md](ERROR_TAXONOMY.md).
