# S03 clinical questions for radiologists (proposed)

**Status: PROPOSED.**
- These are questions for clinical co-authors before any S03 code is written.
- They extend the
  [R05 clinical questions](../../reviews/R05_reporting_and_verification/CLINICAL_QUESTIONS.md)
  (A1–E14), which still apply.
- No answers are assumed.

## A. Tolerances (decide [CLAIM_TAXONOMY.md](CLAIM_TAXONOMY.md) §3)

1. **Side:** how far from the midline must a lesion be before "left" or
   "right" is clearly right or wrong? What do you call a lesion that crosses
   the midline?
2. **Zone:** for a lesion at the PZ/TZ border, when would you accept either
   zone? Should the verifier ever refute a zone claim at the border?
3. **Level:** is base vs mid-gland a meaningful error, or only base vs apex?
4. **Size:** what difference between a reported and a re-measured diameter
   is measurement variation, and what is an error?
   - Does the 15 mm boundary between PI-RADS categories 4 and 5 call for a
     tighter tolerance near it?
5. **Volume:** what percentage difference between a reported volume and a
   segmentation-based volume is acceptable? Does the answer depend on the
   method (ellipsoid vs segmentation)?
6. **ADC:** would a relative ADC (lesion vs normal tissue in the same zone)
   be acceptable evidence for "markedly hypointense"? If not, should such
   claims always be "insufficient evidence"?

## B. Labels and wording

7. Are the four labels (supports / uncertain / refutes / insufficient
   evidence) understandable for radiologists? Would you rename any?
8. When the evidence is borderline, would you prefer "uncertain" or
   "insufficient evidence"? Is the difference useful?
9. Which certainty words in prostate MRI reports should count as hedged
   ("cannot exclude", "equivocal", "probable", "suspicious for")? Which count
   as definite?

## C. Error mechanisms

10. Sequence mix-ups: have you seen reports that describe a finding on the
    wrong sequence? How serious is it?
11. Misregistration between T2W and DWI/ADC: how often does it change your
    zone or side assignment in practice?
12. When an AI candidate lesion is not mentioned in a report, should the
    verifier flag a possible omission? At what point would such flags become
    a nuisance?
13. Is an over-confident statement ("definite tumour") about an equivocal
    finding an error, a style problem, or both?

## D. Evidence sources

14. Would you trust an AI gland or zone segmentation as evidence after you
    have reviewed it on a sample? How large a sample would convince you?
15. Should lesion-candidate evidence come only from a detector that has been
    validated against readers on the same kind of data?

## E. Harm and use

16. Rank these errors by harm: wrong side; wrong zone; wrong level; size
    across a category boundary; wrong volume or PSA density; a hallucinated
    sequence; a missed lesion; overconfident wording.
17. Where could claim-level verification help most in research (not
    clinical use): checking AI drafts, auditing datasets, or teaching?
