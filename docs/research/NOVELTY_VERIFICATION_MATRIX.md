# Novelty verification matrix: reviews R01–R05 and studies S01–S06

**Status:** exploratory literature check, recorded 2026-12-25 (D-24.35).
**Nothing here is a novelty claim.** It records:
- what the closest published work already does;
- how each of our proposals differs;
- what evidence is still missing.

Every statement is only as good as the access level shown.

## How to read this page

- **Access level**
  - **FT**: we read the full text.
  - **ABS**: we read only the abstract. Anything that rests on an abstract alone is **qualified**: the full text may already cover our idea.
  - **NA**: we could not access the paper.
- **Novelty status** (our wording, applied the same way everywhere)
  - **Distinct contribution (FT-supported):** the full texts we read do not cover it.
  - **Partly overlapping:** close work covers part of the idea; our difference is narrower.
  - **Substantially covered:** published work already does most of it.
  - **Cannot judge:** the decisive papers could not be read.
- **"Not found" is not "does not exist."** We searched PubMed/PMC, arXiv, web search, and some publisher pages. Embase, Scopus, Web of Science, IEEE Xplore and ACL were **not** searched. Some publisher pages were blocked: Springer (HTTP 503) and Elsevier (HTTP 403).
- Preprints are not peer-reviewed. Their numbers may change.

The detailed rows and corrections are in each project's literature file, linked in the first column.

## Matrix

| Project | Closest publications (access) | What they already did | How our proposal differs | Unresolved evidence | Novelty status |
|---|---|---|---|---|---|
| [R01](reviews/R01_foundation_models/README.md) Foundation models and VLMs in prostate MRI | Tordjman 2026 *Cell Rep Med* (FT); Alzate-Grisales 2026 *JMIR* (FT); Belue & Turkbey 2022 (FT); MRMS 2026 review (FT); Fujiwara 2026 *Abdom Radiol* (ABS) | Tordjman: a PRISMA review of medical foundation models with only 3 prostate studies; it excludes most new preprints. Belue & Turkbey: a CNN-era task list. Fujiwara's abstract states principles (provenance, leakage-resistant validation) | Prostate-specific depth including 2026 preprints; a text-only comparison arm; an audit of whether models use the image; a pretraining/test-overlap audit | Fujiwara full text (blocked). Whether our image-reading studies are mostly Tordjman's 3 plus preprints | **Partly overlapping** (qualified: Fujiwara ABS) |
| [R02](reviews/R02_datasets_and_validation/README.md) Public datasets and validation | Sunoqrot 2022 *Eur Radiol Exp* (FT); Pooch 2026 *Eur Radiol* perspective (ABS); Dishner 2024 *JMRI* (FT earlier; not re-located 2026-12-25) | Sunoqrot: 17 datasets, not a systematic search, no cross-dataset comparison of reference standards. Pooch's abstract describes six appraisal domains | Systematic dataset search; comparison of negative definitions and reference standards; pretraining-overlap audit; paired-report availability; licence stability | Pooch full text (E1–E10 framework overlap); re-verify the Dishner citation | Dataset core: **distinct contribution (FT-supported vs Sunoqrot)**. E1–E10 framework: **partly overlapping** (qualified: Pooch ABS) |
| [R03](reviews/R03_clinical_reliability/README.md) Clinical reliability | ESUR special report 2026 (FT); Rouvière 2023 (ABS); Gete 2026 (ABS); Pakpoor 2026 (ABS); Chung 2026 (ABS) | ESUR: recommendations, including threshold stability testing, but no study counts. Gete: pooled accuracy over 36 studies; maps reporting signals to STARD-AI/CLAIM/DECIDE-AI | A 2023–2026 tally of calibration, threshold transfer and clinical-baseline comparators | The three decisive full texts are paywalled. Gete's abstract **raises** the overlap risk for a reporting audit | **Cannot judge** |
| [R04](reviews/R04_quantitative_imaging/README.md) Volume, PSA density and segmentation | Shafaie 2026 *Cancers* (FT, 74 publications); Gete 2026 (ABS); Fujiwara 2026 (ABS) | Shafaie already frames "the incremental contribution of AI … against the MRI–clinical baseline", with comparator and reference-standard columns per study | Only a formally appraised tally of three-arm, same-patient studies remains | Fujiwara full text | **Substantially covered** |
| [R05](reviews/R05_reporting_and_verification/README.md) Reporting and verification of AI text | Cavallo 2026 *Abdom Radiol* (ABS); Sacoransky 2024 (ABS); 6 arXiv verification methods (ABS; none prostate) | Cavallo's abstract lists report errors and safeguards, but does not mention checking against images. The arXiv methods verify chest X-ray report sentences against images | Evidence synthesis; image-grounded, claim-level verification for prostate MRI; reference standards by statement type | Cavallo full text (blocked); an unverified hallucination survey | **Partly overlapping** (qualified: all ratings rest on abstracts) |
| [S01](studies/S01_cross_institutional_generalization/README.md) Cross-institutional generalization | EmbeddingProstate arXiv 2611.35785 (FT, preprint); **CIFM, Chen 2026 *Front Oncol* (FT)**; Pooch 2026 *Eur Radiol* (FT); VESALIUS arXiv 2612.04833 (FT, preprint); *Sci Rep* continual-learning paper (NA) | EmbeddingProstate: frozen probes (DINOv2, Triad, ProFound) on 3 cohorts, but each probe is trained within the cohort it is tested on. **CIFM: trained on PI-CAI, external test on a UCLA subset (n = 510), image AUC 0.815, with clinical comparators and calibration.** Pooch: a PI-CAI-trained nnU-Net drops on PROMIS; the cause is confounded | A probe fitted on PI-CAI and applied **unchanged** to an external cohort, with pre-set thresholds, calibration and a volume/PSA-density baseline, across model classes on the same patients | **CIFM's 0.815 vs our locked CNN's 0.579 on UCLA must be explained** (subset, region of interest, labels, inputs). This is not evidence about mechanism. *Sci Rep* paper unread | **Partly overlapping** |
| [S02](studies/S02_visual_understanding/README.md) VLM visual understanding benchmark | Wang 2026 *QIMS* (FT); Cheng 2026 Research Square (FT, preprint); A4-MR (FT, preprint); NeuroQA (FT, preprint); CORAL (FT, preprint); Gurram v4 (FT, preprint); OmniMRExam (FT, preprint) | Prostate VLM studies test detection or PI-RADS only (Wang, Cheng, A4-MR). Counterfactual and shortcut tests exist for other organs (NeuroQA brain; CORAL 2D; Gurram 5 sources) | A prostate MRI VQA and grounding benchmark with anatomy, sequence, zone, counterfactual and abstention tasks, and a lesion-independent whole-exam mode | Supplementary tables not read. Cheng's slice choice depends on the label (our reading). The CORAL abstract and its Table 3 do not match | **Distinct contribution (FT-supported)** for the prostate application. The **methods are prior art** |
| [S03](studies/S03_report_verification/README.md) Verifying report statements against images | RadFact (FT); EviGround-CT (FT); phrase-grounded fact-checking (FT); CheXPoT and 5 other arXiv methods (ABS); Hu 2026 *npj Digit Med* (FT) | Grounded verification of report sentences already exists, mostly for chest X-ray and CT. **Every verifier we found is claim-conditioned:** it looks at the image knowing the claim | Claim-blinded evidence collection; an INSUFFICIENT verdict; separate handling of negative findings and measurements; multi-sequence prostate MRI | The six arXiv methods (ABS); the FactCheXcker numbers are inconsistent | **Partly overlapping.** Grounded verification itself is **not** new |
| [S04](studies/S04_image_text_learning/README.md) Semantic supervision | EmbeddingProstate (FT, preprint); Prost-LM *npj Digit Med* (FT); MFM-Geom ISBI 2026 (FT); Bosma 2023 *Radiol AI* (FT); Santurkar (ABS); *Sci Rep* SSL comparison (NA) | EmbeddingProstate: report-supervised vs label-supervised encoders, but with unmatched data (10.7k reports vs 2.3k labels). Prost-LM and MFM-Geom use text at inference. MFM-Geom's text may leak lesion-region information | Matched image-only vs labels vs template text vs reports, with shuffle and lookup controls | The *Sci Rep* SSL paper is unread. The public-data arms are expected to be null. The genuine-report arm cannot be judged without partner data | **Partly overlapping** |
| [S05](studies/S05_failure_modes/README.md) Failure modes | Saha 2024 *Lancet Oncol* (FT); Shu 2026 arXiv (FT, preprint); Pooch 2026 (FT); Ferreira 2026 *Acta Radiol* (FT) | Saha: a post-hoc review of 14 shared false positives. Ferreira: 14 exams the AI could not process; misses catalogued for radiologists only. **No published failure taxonomy or structured case review for prostate MRI AI was found** | A pre-specified failure taxonomy, a structured radiologist case review on PI-CAI development data, and label-free score-shift analyses | Embase not searched | **Partly overlapping** (small precedents exist) |
| [S06](studies/S06_clinical_reader_study/README.md) Forms of AI assistance | Saha 2024 (FT); Twilt 2025 (FT); Li 2026 *JMRI* (FT); Gaube, Hamm, Dratsch (ABS); trial NCT07875491 (registry) | Prostate reader studies compare AI score + map vs no AI. A registered trial will test a bundle (volume, map, score, preliminary report) but does not compare forms of assistance | Comparing forms of assistance (score, map, measurements, text, verified text), plus controlled incorrect outputs, with usability first | Gaube full text (blocked; its washout is unverified) | **Partly overlapping** |

## Recommendations to combine overlapping proposals (proposed; for the lead's decision)

1. **Two review papers instead of five.**
   - **Review A = R01 + R05: language-capable AI in prostate MRI.**
     - Fujiwara and Cavallo (same group, 2026) cover the two ends of this topic separately.
     - Combining them avoids two papers that each have a narrow margin.
   - **Review B = R02 + R03 + the R04 comparator question: datasets, validation and reliability reporting.**
     - R03 cannot stand alone (its decisive papers are paywalled, and Gete may overlap).
     - Broad R04 is substantially covered by Shafaie 2026.
   - R04's measurement taxonomy becomes background for S01 (gland-volume comparator) and S05 (gland-size shortcut).
2. **The verification-methods literature of R05 becomes S03's background.** If R05 stays separate, narrow it to report NLP, metrics and reference standards by statement type.
3. **S01 + S04 E2: one shared linear-probe harness.**
   - Fit on PI-CAI development data, transfer unchanged, and report calibration and thresholds the same way, with one provenance table.
   - A future S04 image-only encoder becomes another S01 model class, not a separate evaluation.
   - S01's zero-shot question overlaps S02's whole-exam mode and could move to S02.
4. **S02 + S03: one radiologist panel and one round of reference answers.**
   - Zone, side, level, sequence and lesion attributes serve both as S02 answers and as S03 claim references.
   - S02's conflicting-text condition and S03's deliberately false claims are the same kind of test. Share the case sets, the (provisional) severity definitions and the agreement statistics.
5. **S05 runs alongside S01's external analyses.** It uses the same PI-CAI development cohort and the same comparators.
6. **Order of the clinical studies: S05 → S03 → S06.** S06 needs S03's verification output and S05's failure examples before any form of assistance can be compared.
7. **One shared leakage checklist** cited by S02 and S04. It should include:
   - label-dependent slice selection (Cheng 2026);
   - text derived from the lesion region (MFM-Geom);
   - pathology-derived or PI-RADS text (our Track B finding).

## Still to do before any novelty claim

- Read the blocked full texts: Fujiwara, Cavallo, Rouvière, Gete, Pakpoor, Gaube and Pooch's perspective. This needs library access.
- Read the *Sci Rep* SSL comparison and the *Sci Rep* continual-learning paper.
- Search Embase, Scopus and IEEE Xplore.
- Re-verify the Dishner 2024 citation.
- Re-check preprint numbers (EmbeddingProstate, VESALIUS, Cheng, Gurram) against their final versions.
