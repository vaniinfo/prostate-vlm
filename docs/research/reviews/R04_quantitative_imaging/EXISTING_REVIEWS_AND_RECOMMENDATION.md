# R04: comparison with existing reviews, gaps, clinical questions and recommendation

**Status:** for the lead's review. No novelty is claimed. The full review
inventory (21 reviews with overlap ratings) is in
[evidence/R04_quantitative_findings.md §5](evidence/R04_quantitative_findings.md).

## 1. Closest existing reviews

| Review | Type | Overlap with R04's question | Note |
|---|---|---|---|
| **Shafaie & Movahedi Rad 2026**, *Cancers* 18(23):3728 ([doi](https://doi.org/10.3390/cancers18233728)) | Critical narrative review (74 publications) | **HIGH** | Explicitly frames AI's incremental contribution against the MRI–clinical baseline and biopsy-sparing pathways. Narrative, with no formal appraisal seen. Only partly read. |
| Denijs 2024 (risk calculators) | Systematic review | MEDIUM (clinical arm) | 96 risk calculators; 45 externally validated |
| Zhang 2025; Serrano 2025; Antolin 2024; Zhong 2026 | Systematic reviews / meta-analyses of radiomics, mainly for PI-RADS 3 | MEDIUM | Zhong 2026: radiomics 0.85 vs PI-RADS 0.71, **p = 0.07**, although its conclusion says "superior" |
| Stanzione 2020; Cavallo 2025 (METRICS) | Radiomics quality audits | MEDIUM (quality) | Low quality and rare external testing |
| Pagniez 2020 | Meta-analysis | MEDIUM (simple arm) | PSAD after a negative MRI |

**Not found** (PubMed only): a systematic or scoping review whose main
question is the incremental value of imaging AI over PSAD, volume, PI-RADS
or MRI risk calculators **on the same patients**, with external validation
and calibration. This is **not** a novelty claim: Embase, Scopus and the
preprint servers were not searched, and Shafaie 2026 covers much of the
conceptual ground.

## 2. Candidate research gaps (from the evidence; our framing)

1. **Weak comparators.** AI is often compared with PI-RADS alone or PSA
   alone. It is rarely compared with PSAD + PI-RADS or an externally
   validated MRI risk calculator.
2. **Gland volume alone is rarely reported as a comparator**, although it
   is free once a segmentation exists.
3. **The volume measurement method is an unreported effect modifier** for
   PSAD (ellipsoid vs segmentation vs AI).
4. **Calibration and decision-curve analysis** are rarely reported for AI
   arms, and uncalibrated AI can cause net harm.
5. **Transport loss** affects both AI and clinical models (C-index
   0.68 → 0.56; calculator miscalibration).
6. **Heterogeneous endpoints** (any cancer vs csPCa; BPH vs cancer;
   PI-RADS 3 only) block pooling.
7. **No prospective decision-impact evidence** for AI versus simple
   measures.

## 3. Clinical discussion questions (for the radiologist and urologist)

1. Which baseline should AI have to beat in practice: PI-RADS alone,
   PSAD + PI-RADS, or a named MRI risk calculator used locally?
2. Which volume method do your reports use (ellipsoid with v2.1 planes,
   segmentation, or a vendor tool)? Would an AI-derived volume change
   PSAD-based decisions?
3. Is quantitative ADC ever used in your decisions, or only visual
   assessment?
4. For PI-RADS 3 lesions, what added information would actually change the
   biopsy decision?
5. How much miscalibration is tolerable if discrimination is good, and who
   would recalibrate a model locally?
6. What does "clinical utility" mean to you: biopsies avoided at a fixed
   number of missed csPCa, or something else?

(These questions do not ask for, and this review does not propose, new
thresholds.)

## 4. Recommendation: standalone or merged?

**Recommendation (for the lead's decision): do not run R04 as a standalone
broad review.**

- **Merge the "incremental value over simple comparators" question into R03**
  (clinical reliability) as a pre-specified section. Its core issues are
  comparator choice, calibration, net benefit and transport loss, which are
  R03 themes.
- **Move the measurement-method material into R02** (datasets): how volume
  and PSA are recorded in public datasets, mask provenance, missing PSAD.
- **Keep the measurement taxonomy** ([MEASUREMENT_TAXONOMY.md](MEASUREMENT_TAXONOMY.md))
  as a shared resource for R02 and R03.

**Update (2026-12-25, after the R03 literature search):**
- The R03 search separately recommends merging R03 into R02 (see
  [R03 GO_NO_GO.md](../R03_clinical_reliability/GO_NO_GO.md)).
- If the lead accepts both recommendations, the incremental-value question
  becomes a section of R02's "validation and reliability" chapter.
- The R03 search found the same gap from the other direction: only 9 of 67
  externally validated studies (13%) compared the AI against a simple
  clinical baseline (PSA density, volume or a risk calculator) on the same
  external cohort.

**Reasons:**
1. The broad topic is crowded. Volume, PSAD, ADC, radiomics quality, PI-RADS 3
   radiomics and risk calculators each already have systematic reviews.
2. The narrow question is under-served, but the Shafaie 2026 narrative review
   already frames it.
3. The eligible evidence base is small (about 5–8 three-arm, external
   studies) and heterogeneous.

**If a standalone R04 is still wanted,** the minimum defensible design is:
- a registered scoping review restricted to studies with all three arms
  (AI, simple measure, combined) on the same patients;
- extraction of comparator type, volume method, external validation,
  calibration, DCA and the test of difference;
- reading Shafaie 2026 in full first;
- searching Embase, Scopus and the preprint servers.
