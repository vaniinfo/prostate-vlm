# S05 literature matrix: failure modes of prostate MRI AI

**Status:** exploratory summary (2026-12-25). It is not a systematic review.

**Sources:**
- PubMed records and arXiv abstract pages read on 2026-12-25;
- records already verified in
  [R03 reliability findings](../../reviews/R03_clinical_reliability/evidence/R03_reliability_findings.md)
  and
  [R04 quantitative findings](../../reviews/R04_quantitative_imaging/evidence/R04_quantitative_findings.md).

**Verification levels:**
- **V2:** PubMed abstract or record;
- **V1:** arXiv abstract page;
- R03/R04: verified in those notes.

**No full texts were read in this pass.** All records are peer-reviewed
unless marked **preprint**. Numbers are author-reported.

## 1. Image quality (PI-QUAL)

| Study | Ver. | Finding | Bearing on S05 |
|---|---|---|---|
| Giganti 2020, *Eur Urol Oncol* (PI-QUAL v1; 10.1016/j.euo.2020.06.007) | V2 | Diagnostic quality: T2W 95%, DWI 79%, DCE 66% of scans | DWI is the weakest sequence |
| de Rooij 2024, *Eur Radiol* (PI-QUAL v2; 10.1007/s00330-024-10795-4) | V2 | A simplified 3-point scale for bpMRI and mpMRI | The candidate quality label |
| Lee 2025, *Eur Radiol* (10.1007/s00330-024-11233-1) | V2 | κ: v1 0.64; v2 0.54–0.57; T2W 0.46–0.49; DWI 0.66–0.70 | Quality labels are only moderately reproducible |
| Fleming 2023, *Eur J Radiol* (10.1016/j.ejrad.2023.111091) | V2 | Gwet AC1 0.67–0.84 when scores are split into 1–3 vs 4–5 | Use a binary quality stratum |
| Karanasios 2022, *BJR* (10.1259/bjr.20211372) | V2 | PI-RADS 3 rate 31.8% at PI-QUAL 3 vs 10.4% at PI-QUAL 5 | Quality affects indeterminate calls |
| Cheng 2025, *Eur Radiol* (10.1007/s00330-025-11667-1) | V2 | Reader AUC did **not** differ across PI-QUAL v2 levels | **Counter-evidence** |
| Brembilla 2023, *Eur J Radiol* (10.1016/j.ejrad.2023.110849) | V2 | PPV 35% vs 48% (p = 0.09) | Weak evidence |
| Nakai 2025, *Insights Imaging* (10.1186/s13244-025-02110-6) | V2 | Gas-related DWI artefact: no lower detection (p = 0.58) | **Counter-evidence:** an artefact is not necessarily a failure |
| Lin 2024, *JMRI* (10.1002/jmri.29031) | V2 | An AI rated 37% of T2W as low quality. PI-RADS 4 targeted-biopsy yield 52% vs 32%; combined biopsy not significant. | The quality effect depends on the reference standard |
| Alis 2023; Belue 2024; Thijssen 2023 (automated quality assessment) | V2 | Agreement with experts: κ 0.42–0.61; accuracy 74–85%; AUC 0.86 | Automated quality is useful but not a sole label |
| **Cassiman 2026, *Diagn Interv Imaging*** (10.1016/j.diii.2026.11.006; R03) | V2 | Commercial AI: image quality affected specificity; field strength affected sensitivity | The only direct **AI × quality** evidence found |
| **Yilmaz 2024, *Radiol Imaging Cancer*** (10.1148/rycan.240050; R03) | V2 | The same 201 patients: outside vs in-house scans detected 61% vs 79% of csPCa lesions | A **within-patient** design isolates acquisition |

## 2. Domain shift and acquisition

| Study | Ver. | Finding | Bearing |
|---|---|---|---|
| Saha 2024, *Lancet Oncol* (PI-CAI; 10.1016/S1470-2045(24)00220-1) | V2 | AI 0.91 vs readers 0.86; 4-centre test | Per-centre results are in the appendix (not read) |
| Pooch 2026, *Eur Radiol* (10.1007/s00330-026-12324-x; PMC13212706) | FT (2026-12-25) | A **semi-supervised learning paper, not a failure analysis.** AUC 0.89 (PI-CAI hidden test) → PROMIS 0.68 → Prostate158 0.87. The authors attribute the PROMIS drop to **both** a stricter reference (template biopsy) and older 1.5 T scans, so **the cause is confounded** | Drops occur in some external cohorts and not others |
| Karagoz 2023, *Insights Imaging* (R03) | R03 | Hidden test 0.889 vs 9-institution in-house 0.886 | **Counter-example:** no drop |
| **Jiang 2023, *JMRI*** (10.1002/jmri.28427) | V2 | Gleason, zone, PI-RADS and lesion size affected AI accuracy; **data source, device and parameters did not** | Phenotype may matter more than scanner |
| Sun 2024, *QIMS* (10.21037/qims-23-791) | V2 | Correctly classified cases had larger tumours and lower ADC | Size and ADC |
| Fassia 2024, *Radiol AI* (10.1148/ryai.230138) | V2 | Segmentation Dice: gland 0.90, TZ 0.87, PZ 0.79; per-vendor 0.91–0.92 | Segmentation is fairly vendor-robust; the PZ is the weakest zone |
| **Johnson 2024, *Abdom Radiol*** (10.1007/s00261-024-04242-7) | V2 | All 3 segmentation models were worse with **larger glands** and poor signal (p < 0.01) | Gland size interacts with the mask source |
| **Hu 2021, *Radiol AI*** (10.1148/ryai.2021200237); Bittencourt 2014 | V2 | Calculated vs acquired high-b images differ in quality and AUC | UCLA's calculated b ≈ 1400 is a distinct image type (hypothesis only) |
| Zhang 2020, *IEEE TMI* (BigAug); Karani 2021 | V2 | Unseen-domain segmentation loss of 11–39%; test-time adaptation helps | Shift is measurable; these are mitigation methods |
| Zech 2018, *PLoS Med* (10.1371/journal.pmed.1002683) | V2 | A CNN identified the hospital in > 99.9% of images; prevalence differences inflated the AUC | Site and prevalence confounding |

## 3. Benign mimics and false positives

| Study | Ver. | Finding |
|---|---|---|
| Lin 2024, *Radiology* (10.1148/radiol.230750) | V2 | AI flagged 84% of GG1 patients; lesion PPV 57% |
| Mehralivand 2022, *Acad Radiol* | V2 (BPH detail V3) | Early false positives were BPH nodules, so a BPH classifier was added |
| Shu 2026, arXiv 2606.29977 (**preprint**) | FT (2026-12-25) | A post-hoc specificity refinement on PI-CAI. A contrast ordering in which false positives resembled cancer repeated in **35/35 backbone × fold × seed runs**; this is not 35 false-positive cases (paired Wilcoxon p = 0.063, n = 5). "Mimic" here means contrast similarity only. **Corrected:** an earlier version of this row misread 35/35. |
| Żurowska 2023, *Cancers*; Chatterjee 2020, *Abdom Radiol* | V2 | Pitfall lists: anterior fibromuscular stroma, central zone, venous plexus, BPH, haemorrhage, prostatitis, atrophy; technical pitfalls |

**Added after the full-text check (2026-12-25):**

| Study | Ver. | Finding |
|---|---|---|
| Saha 2024, *Lancet Oncol* (PMC11587881) | FT | Post-hoc expert review of 14 of 400 patients that were false positives for the AI and all readers in a block. They were attributed to indolent cancer and benign mimics (e.g. granulomatous prostatitis). **The existing, small precedent for S05's case review.** |
| Ferreira 2026, *Acta Radiol* (10.1177/02841851261470455; PMC13530345) | FT | Commercial AI, 959 patients. Prostatectomy-subgroup false negatives: AI 8.4% vs radiologists 4.1%. **14 exams could not be processed by the AI** because of segmentation errors. Causes of misses were catalogued for radiologists only. |

## 4. Transition zone

| Study | Ver. | Finding |
|---|---|---|
| Park 2020, *J Urol* (meta-analysis) | V2 | Reader κ: PZ 0.64 vs TZ 0.49 |
| Agrotis 2025, *Eur Radiol* (meta-analysis) | V2 | TZ csPCa detection: PI-RADS 3 19%, 4 49%, 5 73% |
| van Houdt 2020, *JMRI* | V2 | MRI-invisible tumour regions are small, anterior, ISUP 1–2, often in the TZ |
| Kumar 2025 (systematic review) | V2 | TZ detection is the least explored area for deep learning |

## 5. Lesion size, gland size, GG1 and reference standard

| Study | Ver. | Finding |
|---|---|---|
| Debs 2025, *Eur Radiol*; Arif 2020, *Eur Radiol*; Matsuoka 2023 | V2 | Sensitivity > 0.90 only for lesions > 650 mm³; AUC 0.65–0.89 by size threshold; false negatives are small and GG ≤ 2 |
| **Rezaee 2025, *Prostate Cancer Prostatic Dis*** (10.1038/s41391-023-00780-1) | V2 | Simulation: systematic biopsy samples csPCa much less often in glands ≥ 60 cm³ |
| Engelage 2026, *World J Urol* | V2 | PSA density AUC falls in glands > 80 cm³ |
| Ahmed 2017, *Lancet* (PROMIS) | V2 | MRI sensitivity 93% / specificity 41% against template mapping biopsy; TRUS biopsy sensitivity 48% |
| Kuhlmann 2021, *Prostate Cancer Prostatic Dis* | V2 | MRI-invisible GG ≥ 2 in 13% |
| Whiting 2011 (QUADAS-2) | V2 | Risk-of-bias domains for the reference standard and patient flow |

**What this means:** some apparent "model failures" (for example in large
glands, or GG1-rich negatives) may come partly from the **reference
standard**: which patients were biopsied, and how.

## 6. Quantitative imaging and registration

| Study | Ver. | Finding |
|---|---|---|
| Boss 2022, *JMRI* (ACRIN 6701; R04) | R04 | Whole-prostate ADC wCV 0.033; lesion 0.074–0.148 |
| Møller 2023, *Eur J Radiol* (R04) | R04 | Cross-vendor phantom ADC −8.3% to +8.1% |
| Nketiah 2018, *MRM*; Donato 2014, *Acad Radiol*; Tong 2019, *JMRI* | V2 | DWI distortion averages about 1.4–1.8 mm (up to 5–9 mm); it changes tumour ADC and is worse with rectal gas |
| Robertson 2023, *Eur J Radiol* | V2 | The phase-encoding direction changes distortion (21.6% → 11.5%) |
| Kanakis 2026, arXiv 2607.11385 (**preprint**) | V1 | Distortion correction changed ADC and the AI PI-RADS AUROC (values not in the abstract) |

**No peer-reviewed study was found** that measures how T2W–ADC
misregistration affects csPCa detection AI.

## 7. Failure-analysis methods

| Study | Ver. | Use |
|---|---|---|
| Oakden-Rayner 2020, ACM CHIL (hidden stratification) | V2 | Performance gaps > 20% on subtle or rare subsets |
| Seah 2021, *BMJ Open* | V2 | Hidden stratification is not inevitable, so it must be tested |
| Liu 2022, *Lancet Digit Health* (medical algorithmic audit) | V2 | Template: exploratory error analysis → subgroup testing → adversarial testing |
| Eyuboglu 2022, ICLR (Domino; arXiv 2203.14960) | V1 | Automated slice discovery recovered only 36% of planted slices, so it generates hypotheses only |
| Wang 2007, *NEJM*; Schandelmaier 2020, *CMAJ* (ICEMAN) | V2 | Pre-specification and a credibility grading for subgroup claims |
| Cuocolo 2026, *Eur Radiol* (ESUR; R03) | R03 | Recommends subgroup testing by vendor, field strength and quality |

## Not verified or not done

- The PI-CAI per-centre and per-vendor appendix tables were not read.
- No full texts were read.
- There was no dedicated search on stratified sampling designs for case
  review.
- No pooled data on AI false positives by mimic type were found.
