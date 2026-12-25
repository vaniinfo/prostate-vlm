# R03 — Beyond AUROC: external validation, calibration and clinical reliability of AI for prostate MRI

## Literature findings for scoping (status: draft for team review, not a manuscript)

- **Prepared:** 2026-12-25, by a literature-research agent for the R03 scoping decision.
- **Sources:** PubMed (via the PubMed connector: search, metadata and PMC full text), publisher and arXiv pages (WebFetch), and web search.
- **Verification rule:** every record below was retrieved from PubMed or the publisher/arXiv page in this session. Nothing is cited from memory. DOIs come from PubMed metadata.
- **Status codes:**
  - **PR** = peer-reviewed journal article.
  - **PREPRINT** = not peer-reviewed.
  - **FT** = PMC full text was obtained and keyword-screened, with targeted passages read.
  - **ABS** = only the abstract and metadata were accessible to us. For these studies, items not stated in the abstract are coded **U** (unclear), not N.
- **Scope note:** our own PI-CAI/UCLA findings (Checkpoint 5) motivate R03. They are **not** used as evidence anywhere in this file.

---

## 1. Search log

Date of all searches: 2026-12-25. Database: PubMed (default relevance sort unless stated). Dates are publication-date filters.

| # | Query (PubMed syntax as submitted) | Filter | Hits | Purpose / outcome |
|---|---|---|---|---|
| S1 | `artificial intelligence prostate MRI independent cohorts systematic review` | 2022-2024 | 1 | Must-find 1 → Rouvière 2023 (PMID 36517398) |
| S2 | `Carere[Author] prostate MRI` | none | 1 | Must-find 2 → Carere 2026 (PMID 40936310) |
| S3a | `ESUR artificial intelligence prostate MRI working group` | 2025- | 0 | Query too restrictive (PubMed mapped "working group" to an author field) |
| S3b | `(ESUR OR "European Society of Urogenital Radiology") AND prostate AND (artificial intelligence OR deep learning)` | 2024-, date sort | 7 | Must-find 3 → Cuocolo 2026 (PMID 42760428); the 6 other ESUR documents were screened |
| S4 | `(prostate[Title]) AND (MRI OR "magnetic resonance") AND (artificial intelligence OR deep learning OR machine learning) AND (systematic review[Publication Type] OR meta-analysis[Publication Type])` | 2019-, date sort | 28 | Existing-review inventory |
| S5 | `prostate MRI artificial intelligence (commercial OR "CE-marked" OR FDA OR "medical device") (review OR evidence)` | 2021- | 41 (first 30 screened) | Reviews of commercial products |
| S6 | `prostate MRI artificial intelligence scoping review` | 2021- | 7 | Scoping reviews |
| S7 | `prostate MRI (deep learning OR artificial intelligence) systematic review (radiologists OR external validation OR generalizability)` | 2020- | 36 | Existing reviews (untagged) |
| S8 | `prostate cancer MRI (deep learning OR artificial intelligence) ("external validation" OR "external test" OR "independent test" OR "external cohort") clinically significant` | 2019- | 85 | Original studies, core sampling frame |
| S9 | `(PI-CAI OR "PI CAI") prostate artificial intelligence` | none | 39 | PI-CAI-derived studies |
| S10 | `prostate MRI (deep learning OR artificial intelligence) (calibration OR "decision curve") clinically significant cancer detection` | 2019- | 29 | Calibration reporting |
| S11 | `prostate MRI (deep learning OR artificial intelligence) (multicenter OR multicentre OR "multi-vendor" OR "domain shift" OR generalizability) clinically significant prostate cancer detection biparametric` | 2019- | 46 | Domain shift / multicentre |
| S12 | `prostate MRI artificial intelligence prospective (clinical routine OR real-world OR deployment OR implementation) clinically significant` | 2020- | 32 | Prospective / deployment |
| S13 | `prostate MRI (Quantib OR "Prostate AI" OR "AI-Rad Companion" OR "syngo" OR "commercially available" OR "commercial software" OR "CE-certified") cancer detection` | 2019- | 32 | Commercial-device evaluations |
| S14 | `(Youn[Author] OR Winkel[Author] OR Thimansson[Author] OR Mehralivand[Author] OR Sun Z[Author]) prostate MRI deep learning` | 2019- | 22 | Known-author gap filling |
| S15 | `prostate MRI deep learning clinically significant cancer external validation (PSA density OR "prostate-specific antigen density") comparison` | 2019- | 4 | Clinical comparators |
| S16 | `Rouvière[Author] prostate MRI algorithm grade group 2 diagnosing` | 2022- | 4 | CAD-FIRST and the Lyon group |
| S17 | Citation lookups: Hiremath 2021, Hosseinzadeh 2022, Labus 2023 (matched); Youn/Winkel/Mehralivand/Thimansson/Sun (resolved via S14) | – | – | Gap filling |
| S18 | Methods guidance: PubMed citation lookup plus title search `(PROBAST+AI[Title] OR "TRIPOD+AI"[Title] OR QUADAS-AI[Title] OR QUADAS-C[Title] OR DECIDE-AI[Title] OR STARD-AI[Title])` (50 hits, 20 screened) and `QUADAS-AI ... Sounderajah` (3 hits) | – | – | Verified the tool citations in Section 7 |
| W1 | Web search (arXiv/medRxiv domains): `arXiv prostate MRI cancer detection domain shift external validation calibration multi-center 2025` | – | 10 links | Preprints; 3 abstract pages then fetched from arxiv.org |
| W2 | Rouvière 2023 full text: ScienceDirect (HTTP 403); Europe PMC REST shows isOpenAccess=N, inPMC=N | – | – | **Full text inaccessible.** The included-study list could not be extracted |
| W3 | Cochrane DTA Handbook citation (web search; cochrane.org / Wiley pages) | – | – | Verified the handbook citation |

**Screening (original studies).**
- **Records screened:** S8–S16 gave about 290 records. After manual de-duplication, about 250 unique titles were screened. The de-duplicated count was not formally audited.
- **Abstracts reviewed:** about 100.
- **Studies included:** 67 in the evidence matrix (Section 4).
- **Main exclusion reasons:**
  - non-MRI modality (PSMA PET, micro-US, mpUS, TRUS);
  - task outside csPCa detection or classification (EPE, BCR, lymph nodes, segmentation-only, image quality, active-surveillance progression);
  - no independent cohort (random split from a single centre or pooled multicentre data, e.g. Xu 2026, Umapathy 2026, Schrader 2024, Mehralivand 2022 ×2, Sun 2023 JMRI hold-out);
  - review or narrative article;
  - AI derived from non-image data (Zhang 2023 BMC Med, Kan 2020).

**Inclusion rule (for this scoping count).**
- Original study of AI/ML applied to prostate MRI images.
- Task: detection or classification of csPCa or PCa grade.
- Histopathology or follow-up reference standard. One exception is flagged: Winkel 2021 used a consensus-reading reference.
- Performance reported on at least one cohort independent of model development. Independence follows Rouvière 2023: different institution, different vendor or field strength, different population, or strict temporal split.
- Commercial devices tested on users' own data count as independent by construction (vendor training data are not the test site).

**Sampling-frame caveat.** This is a structured PubMed sample, not an exhaustive systematic search.
- Embase, Web of Science, Scopus, IEEE and Google Scholar were **not** searched.
- Rouvière 2023's 35 included studies (search to Sept 2022) could not be cross-checked because the full text was inaccessible.
- The matrix therefore over-represents 2023–2026 and under-represents 2019–2022.
- A formal review would need a multi-database search with dual screening.

---

## 2. The three must-find items

### 2.1 The 2023 systematic review of independent-cohort performance — IDENTIFIED (high confidence)

**Rouvière O, Jaouen T, Baseilhac P, Benomar ML, Escande R, Crouzet S, Souchon R.** Artificial intelligence algorithms aimed at characterizing or detecting prostate cancer on MRI: How accurate are they when tested on independent cohorts? – A systematic review. *Diagn Interv Imaging* 2023;104(5):221-234. DOI [10.1016/j.diii.2022.11.005](https://doi.org/10.1016/j.diii.2022.11.005). PMID 36517398. Epub 2022-12-12. **Status: PR; full text INACCESSIBLE (subscription; not in PMC). Extraction is from the PubMed abstract only.**

- **Sources and window:** Medline, Embase and Web of Science, January 2018 to September 2022.
- **Inclusion:** histological reference standard; test cohort of more than 40 patients; at least one of five independence criteria relative to training (different institution, different population type, different MRI vendor, different field strength, strict temporal split).
- **Results (from the abstract):**
  - 35 studies were included, and overall risk of bias was low.
  - **23/35 did not use predefined diagnostic thresholds**, which the authors say "may have optimistically biased the results".
  - Test cohorts met 1–3 of the 5 independence criteria.
  - In the **12 studies with predefined thresholds**, ROI-based radiomics CAD (on radiologist-drawn ROIs) "tended to provide more robust results" than DL-based detection systems that output probability maps.
  - **2 of 6 studies comparing unassisted and assisted reading** showed significant improvement, mostly by reducing false positives.
- **Relevance to R03:** this review already covers the *threshold-transfer* question (12/35 = 34% with predefined thresholds). It is the direct predecessor of R03.
- **Not reported in the abstract:** calibration, clinical comparators (PSAD and risk calculators), subgroup analyses and paired internal/external deltas. We cannot confirm whether the full text covers them.
- **Action:** obtain the full text through institutional access before any novelty claim.

### 2.2 Carere et al. — IDENTIFIED (high confidence)

**Carere SG, Jewell J, Nasute Fauerbach PV, Emerson DB, Finelli A, Ghai S, Haider MA.** Training With Local Data Remains Important for Deep Learning MRI Prostate Cancer Detection. *Can Assoc Radiol J* 2026;77(2):338-347 (Epub 2025-09-11). DOI [10.1177/08465371251367620](https://doi.org/10.1177/08465371251367620). PMID 40936310. **Status: PR; full text not accessible to us (abstract only).**

- **Design:** retrospective, IRB-approved simulation of a multi-institutional consortium using nnU-Net v2 segmentation models. Training sets:
  - PI-CAI-TRAIN, 1241 exams from 3 external institutions;
  - LOCAL-TRAIN, 1400 exams (Sinai Health, Toronto);
  - CENTRAL-TRAIN, the pooled set.
- **Evaluation:** on LOCAL-TEST (308 exams) using the open-source PI-CAI score, with bootstrap significance testing. A PI-CAI-TEST (259) set also exists.
- **Main result:**
  - PI-CAI score [95% CI] was 66 [60-72] for LOCAL-TRAIN, 65 [58-71] for CENTRAL-TRAIN and **58 [51-64] for PI-CAI-TRAIN** (P < .002 vs both).
  - Only 22% (309/1400) of local exams were needed to match the external-data model.
  - The trends held when training size was reduced.
- **Conclusion:** domain shift limits performance even with more than 1000 external training exams, so local data remain paramount.
- **Relevance:** direct evidence that the training-site/test-site mismatch costs performance even at PI-CAI scale. It supports a "local adaptation/recalibration" theme.
- **Limits:**
  - The metric is the PI-CAI composite score, not AUROC alone.
  - Calibration and fixed-threshold transfer are not reported in the abstract.

### 2.3 The 2026 ESUR working-group report — IDENTIFIED (high confidence)

**Cuocolo R, Ponsiglione A, Agrotis G, Barrett T, Brembilla G, Caglic I, Falińska H, Hamm CA, Messina E, Penzkofer T, Renard-Penna R, Rouvière O, Russo L, Sala E, Uhlig J, Padhani AR, de Rooij M; ESUR Prostate MRI Working Group.** Current status and future directions of AI in prostate cancer detection on MRI: a special report from the ESUR prostate MRI working group authors. *Eur Radiol* 2027;37(1):16-28 (Epub 2026-09-18). DOI [10.1007/s00330-026-12836-6](https://doi.org/10.1007/s00330-026-12836-6). PMID 42760428; PMC13886139. **Status: PR (special report / consensus-style narrative, not a systematic review). Full text read via PMC.**

Recommendations relevant to R03, quoted or closely paraphrased from Tables 1–3 and "Research and implementation priorities":

- **Evidence level:**
  - Current prostate-MRI AI evidence is **level 2b**.
  - There is a lack of prospective, within-patient or randomised multicentre, multivendor validation, and of data on deployment.
- **Validation:**
  - Prospective studies across vendors, field strengths and institutions.
  - Key performance metrics (KPMs) should include pathway endpoints: biopsy selectivity (GG≥2/GG1), biopsy efficiency, oncological safety and biopsy-avoidance selectivity.
  - Strategy comparisons: radiologist at PI-RADS 3–5 and 4–5; conditional, AI-only, intersection and union strategies.
  - Decision-curve analysis, including a weighted DCA that separates GG1 overdiagnosis from benign biopsies.
- **Threshold robustness and calibration (named priority #2):** "Predefined diagnostic thresholds require stability testing across cohorts and prevalence regimes." It also notes that calibrated outputs (mapping AI suspicion to familiar categories) may limit automation bias. Software should offer high-sensitivity and high-specificity threshold modes.
- **Data and protocol diversity (priority #3):**
  - Evaluate at 1.5 T and 3 T, across vendors and software versions, and on real-world images with artefacts.
  - Run subgroup analyses (age, race, geography, prevalence).
- **Screening:** algorithms trained in diagnostic settings "should not be redeployed to screening without dedicated retraining and validation".
- **Deployment and monitoring (Table 2, post-market surveillance):**
  - Monitor sensitivity, specificity, NPV and PPV for GG≥2, while acknowledging verification bias.
  - Run equity audits by subgroup.
  - Ground truth for MRI-negative cases should ideally come from at least 3 years of follow-up.
  - Keep a local inventory of tools (vendor, version, install date) and feedback loops to detect drift.
  - Run verification checks after software upgrades.
  - Comply with EU MDR and the AI Act.
- **Human–AI interaction (Table 3):**
  - Five workflow paradigms: decision support, safety-net, targeted review, triage, standalone. Standalone use is discouraged.
  - Performance requirements rise with autonomy.
  - Human oversight is mandatory.
- **Evidence cited inside the report (not independently verified here except where listed in the matrix):**
  - A UK multicentre commercial device: AUROC 0.91 vs 0.95 for MDT radiologists. This matches Giganti 2025, row S33.
  - Two prospective studies with divergent results. One (sensitivity 97% vs 92%) is unverified. The other (higher specificity, lower sensitivity) matches Lee 2025, row S31.

Other 2026 ESUR documents found in S3b: screening (Brembilla 2026/27, DOI 10.1007/s00330-026-12863-3), the quality-improvement roadmap (Dias 2026, DOI 10.1007/s00330-026-12395-w) and active surveillance (Ursprung 2026, DOI 10.1186/s13244-026-02245-0). They mention AI only peripherally. Their overlap with R03 is LOW.

---

## 3. Existing-review inventory and overlap with R03

R03's core questions are paired internal→external performance, calibration, threshold transfer, simple clinical comparators, subgroups and prospective deployment.

Overlap ratings:
- **HIGH:** the review already answers at least 2 R03 core questions systematically.
- **MEDIUM:** answers 1 question, or answers several only narratively.
- **LOW:** tangential.

All entries are PR and were verified on PubMed. "Text" = what we could read.

| Review | Design / window / n | R03-relevant content | Overlap | Text |
|---|---|---|---|---|
| Rouvière 2023 *Diagn Interv Imaging* [10.1016/j.diii.2022.11.005](https://doi.org/10.1016/j.diii.2022.11.005) | SR, 2018–Sep 2022, 35 studies, independent cohorts only | Independence criteria; predefined thresholds (12/35); assisted reading (2/6 improved) | **HIGH** (independent validation + thresholds) | ABS |
| Cuocolo 2026 *Eur Radiol* (ESUR) [10.1007/s00330-026-12836-6](https://doi.org/10.1007/s00330-026-12836-6) | Expert special report | Thresholds/calibration, vendor/field strength, subgroups, PMS, prospective evidence gap | **HIGH** for framing and recommendations (not a systematic evidence count) | FT |
| Pakpoor 2026 *Eur Radiol* [10.1007/s00330-026-13044-y](https://doi.org/10.1007/s00330-026-13044-y) | Scoping review of FDA/CE-marked devices; PubMed to 1 Oct 2026; 21 studies, 7 systems | 81% retrospective, 67% single-centre; incomplete verification; standalone use outside intended use; no cost or outcome data | **MEDIUM-HIGH** for the commercial-device subset (13/67 explicitly commercial studies in our matrix) | ABS |
| Chung 2026 *Abdom Radiol* [10.1007/s00261-026-05639-2](https://doi.org/10.1007/s00261-026-05639-2) | SR+MA of DL classification; external-validation AUCs; 7 studies | Pooled external patient-level AUC 0.83 [0.80–0.86]; 6 retrospective, 1 prospective | **MEDIUM** (external AUC pooled, no internal→external delta, no calibration) | ABS |
| Gete 2026 *Abdom Radiol* 51(12):6507-28 [10.1007/s00261-026-05594-y](https://doi.org/10.1007/s00261-026-05594-y) | SR + HSROC MA (PRISMA-DTA), to June 2025, 36 studies, 9411 pts | Pooled sens 0.91 / spec 0.55; broad prediction region → "limited transportability of pooled specificity"; calls for calibration studies | **MEDIUM** (threshold/specificity transportability addressed only indirectly) | ABS |
| Yan 2025 *Acad Radiol* [10.1016/j.acra.2025.02.044](https://doi.org/10.1016/j.acra.2025.02.044) | SR+MA (PRISMA-DTA), bpMRI AI, 19 studies | Separately pooled internal (AUC 0.91; 4594 pts) vs external (AUC 0.91; 795 pts) | **MEDIUM** (internal vs external pooled, but not as within-study deltas) | ABS |
| Molière 2025 *Eur Urol Oncol* [10.1016/j.euo.2024.11.001](https://doi.org/10.1016/j.euo.2024.11.001) | SR, Jan 2020–Sep 2023, 25 DL studies; QUADAS-2 + CLAIM | "Only one-third performed external validation" | **MEDIUM** | ABS |
| Andrade 2026 *Eur Radiol* [10.1007/s00330-026-12465-z](https://doi.org/10.1007/s00330-026-12465-z) | MA, AI vs radiologists, 10 studies | Pooled sens/spec AI vs radiologists; all retrospective | LOW-MEDIUM | ABS |
| Xie 2026 *Prostate Cancer Prostatic Dis* [10.1038/s41391-025-01053-9](https://doi.org/10.1038/s41391-025-01053-9) | SR+MA, 2017–Oct 2024, 29 studies AI vs human | Assisted vs unassisted pairwise comparisons | LOW-MEDIUM (reader comparison only) | ABS |
| Roest 2022 *Life* [10.3390/life12101490](https://doi.org/10.3390/life12101490) | SR, 8 studies DL vs radiologists | Comparison at matched specificity | LOW | ABS |
| Sushentsev 2022 *Insights Imaging* [10.1186/s13244-022-01199-3](https://doi.org/10.1186/s13244-022-01199-3) | SR 2016–Jul 2021, DL vs traditional ML; CLAIM/RQS/QUADAS-2 | Heterogeneity precluded MA | LOW-MEDIUM (methodological precedent) | ABS |
| Bleker 2022 *Life* [10.3390/life12070946](https://doi.org/10.3390/life12070946) | SR of multicentre radiomics studies; CLAIM/RQS | Quality of multicentre/generalisation designs | MEDIUM (radiomics only) | ABS |
| Syer 2021 *Cancers* [10.3390/cancers13133318](https://doi.org/10.3390/cancers13133318) | SR, 27 CAD vs radiologist studies; narrative synthesis | Recommendations for evaluation studies | LOW-MEDIUM | ABS |
| Cuocolo 2020 *Eur Radiol* [10.1007/s00330-020-07027-w](https://doi.org/10.1007/s00330-020-07027-w) | MA, ML csPCa, to Jul 2019, 12 studies | Pooled AUC 0.86; high heterogeneity | LOW | ABS |
| Michaely 2022 *Diagnostics* [10.3390/diagnostics12040799](https://doi.org/10.3390/diagnostics12040799) | SR bpMRI ML/DL, 29 studies | Narrative | LOW | ABS |
| Singh 2026 *Eur J Radiol* [10.1016/j.ejrad.2026.112930](https://doi.org/10.1016/j.ejrad.2026.112930) | Rapid scoping review (PRISMA-ScR), AI in screening | 2 studies (both ProstateAI); kappa 0.17–0.42; over-detection | LOW (screening transfer only) | ABS |
| Alzate-Grisales 2026 *J Med Internet Res* [10.2196/105912](https://doi.org/10.2196/105912) | Scoping review of multimodal AI 2021–2025 | Maps validation strength and reproducibility | LOW-MEDIUM | ABS |
| Fassia 2024 *Radiol Artif Intell* [10.1148/ryai.230138](https://doi.org/10.1148/ryai.230138) | SR, 48 segmentation studies | Vendor robustness of segmentation | LOW (segmentation) | ABS |
| Zhao 2026 *Prostate Cancer Prostatic Dis* [10.1038/s41391-025-00997-2](https://doi.org/10.1038/s41391-025-00997-2) | MA, ML-MRI, 12 studies | Pooled csPCa AUC 0.86 | LOW | ABS |

**Overall overlap judgement for R03: MEDIUM-HIGH.**
- Independent-cohort performance and predefined thresholds are covered by Rouvière 2023 (to 2022).
- Deployment, thresholds/calibration and PMS **recommendations** are covered by ESUR 2026.
- Commercial-device evidence is covered by Pakpoor 2026.
- Pooled external AUC is covered by Chung 2026, Yan 2025 and Gete 2026.
- **Not found in any review abstract** (possible gap, unverified at full-text level):
  - a systematic count of *probability calibration* reporting;
  - *within-study paired internal→external deltas*;
  - *fixed-threshold transfer* after 2022;
  - *simple clinical comparators* (PSAD, volume, risk calculators) on the same external cohort.

---
## 4. Evidence matrix: original studies with external or independent-cohort evaluation (n = 67)

**Columns (Y = yes, N = no, U = unclear, P = partial):**
- **(a)** Paired internal and external performance with the same metric. Internal means a held-out internal test set or cross-validation; P = only apparent (training) performance.
- **(b)** Any probability-calibration measure: calibration curve, slope/intercept, Hosmer–Lemeshow, Brier score or ECE. *Threshold* "calibration" does not count.
- **(c)** A threshold or category cut-off fixed before external testing and applied to external data, with sensitivity/specificity reported. This includes vendor-fixed output categories, e.g. "AI PI-RADS ≥3".
- **(d1)** Radiologist PI-RADS/Likert comparator on the same cohort.
- **(d2)** Simple non-imaging clinical comparator on the same cohort (PSAD, prostate volume, clinical model or risk calculator).
- **(e)** Any subgroup or stratified performance (site, vendor, field strength, zone, PI-RADS, lesion size, reader experience, image quality).
- **(f)** Formal reader comparison: multi-reader study, or AI-assisted vs unassisted reading.
- **(g)** Prospective AI evaluation. P = pseudo-prospective, simulated deployment, temporal "prospective" set, or secondary analysis of a prospective registry.

**Other columns and caveats:**
- All 67 studies are **peer-reviewed (PR)**. The **Text** column gives the access level we had: FT (PMC full text keyword-screened) or ABS (abstract only, coded conservatively).
- FT coding used regular-expression screening of the full text plus reading of matched passages. **Supplementary appendices were not read.**
- **Level:** P = patient, L = lesion.

| ID | Study | DOI | PMID | Text | Level | Model | Development data | External/independent data | a | b | c | d1 | d2 | e | f | g | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S01 | Saha 2024 Lancet Oncol (PI-CAI) | 10.1016/S1470-2045(24)00220-1 | 38876123 | FT | P+L | DL ensemble (top PI-CAI algorithms) | 9207 exams, 3 NL centres (11 sites) | 1000 exams, 4 centres NL+NO (12 sites); Siemens/Philips 1.5/3T | N | N | N | Y | N | N | Y | N | Operating points matched post hoc to reader sensitivity/specificity; e = main text only (appendix not read) |
| S02 | Carere 2026 Can Assoc Radiol J | 10.1177/08465371251367620 | 40936310 | ABS | L (PICAI score) | nnU-Net v2 | PI-CAI-TRAIN 1241 vs LOCAL-TRAIN 1400 (Toronto) | LOCAL-TEST 308 (Sinai Toronto) | U | U | U | U | U | U | N | N | Local vs external vs pooled training; PICAI-trained model 58 vs local 66 PICAI score |
| S03 | Hosseinzadeh 2022 Eur Radiol | 10.1007/s00330-021-08320-y | 34786615 | FT | P+L | DL-CAD (PI-RADS-trained) | Centre 1 (Radboud) 1952 | Centre 2 (ZGT) 296, Siemens only | Y | N | N | Y | N | N | N | N | Threshold 0.96 chosen post hoc to match specificity |
| S04 | Netzer 2021 Invest Radiol | 10.1097/RLI.0000000000000791 | 34049336 | ABS | P+sextant | U-Net | Heidelberg 2014-17 (806) + PROSTATEx 204 | Temporal test 682 (2018-20) + PROSTATEx test | Y | U | Y | Y | U | U | N | N | Thresholds 'calibrated' in CV to PI-RADS-like sensitivity then applied (threshold calibration, not probability calibration) |
| S05 | Netzer 2023 Eur Radiol | 10.1007/s00330-023-09882-9 | 37507610 | FT | P+L | U-Net (UNETM) | Heidelberg (bi-institutional) | External institution A 250 (same vendor); PROSTATEx subset 140 | Y | N | Y | N | N | N | N | N | Shows operating-point drift when thresholds are transferred between cohorts |
| S06 | Schelb 2021 Eur Radiol | 10.1007/s00330-020-07086-z | 32767102 | FT | P+sextant | U-Net | Heidelberg (prior study) | Temporal consecutive 259 men, single 3T | N | N | Y | Y | N | N | N | P | Simulated deployment; fixed vs dynamic threshold re-adjustment |
| S07 | Hiremath 2021 Lancet Digit Health | 10.1016/S2589-7500(21)00082-0 | 34167765 | FT | P | DL + PI-RADS + clinical nomogram | 3 US cohorts | 2 cohorts (US + PROSTATEx) | Y | N | N | Y | Y | N | N | N | Clinical-variable nomogram comparator |
| S08 | Cai 2024 Radiology | 10.1148/radiol.232635 | 39105640 | ABS | P | CNN (patient-level labels) | Mayo Clinic multi-site 5735 exams | PROSTATEx 204 | Y | U | U | Y | U | U | Y | N | Internal AUC 0.89; external 0.86 |
| S09 | Castillo 2021 Cancers | 10.3390/cancers14010012 | 35008177 | FT | P | DL vs radiomics | Erasmus MC 271 | PROSTATEx 195; 2-hospital 79; second in-house cohort | Y | N | N | N | N | N | N | N | Radiomics external AUCs 0.88/0.91/0.65 - large cohort dependence |
| S10 | Hamm 2023 Radiology | 10.1148/radiol.222276 | 37039688 | ABS | L+P | Explainable DL | Charite 2012-17 (CV) | PROSTATEx | Y | U | U | U | U | U | Y | N | Internal 0.89 vs external 0.87 |
| S11 | Zhao 2023 Eur J Nucl Med Mol Imaging | 10.1007/s00259-022-06036-9 | 36409317 | FT | P | DL (bpMRI) +/- PI-RADS | 3 hospitals 1216 | 4 hospitals 645 (Siemens/Philips 3T) | N | N | N | Y | N | Y | N | N | Per-hospital external results |
| S12 | Sun 2024 Quant Imaging Med Surg | 10.21037/qims-23-791 | 38223104 | FT | L/sextant/P | DL detection | 4 hospitals 2105 | 3 hospitals 557 (1.5/3T, multi-vendor) | N | N | N | N | N | Y | N | N | Accuracy by field strength, vendor, location |
| S13 | Yilmaz 2024 Radiol Imaging Cancer | 10.1148/rycan.240050 | 39400232 | ABS | L | Cascaded DL (NCI) | NCI | Same 201 patients scanned externally and in-house (paired) | Y | U | U | U | U | Y | N | N | Paired in-house vs outside scans: csPCa lesion detection 79% vs 61%; image-quality association |
| S14 | Sushentsev 2026 Eur Radiol | 10.1007/s00330-026-12361-6 | 41718862 | FT | P | AI-DSS (PI-RADS + auto-PSAd + DL) | 770 cases | 252 men, 6 UK centres (31% GG>=2) | N | N | N | Y | Y | N | N | N | Operating point set at pre-specified cancer detection rate within validation cohort |
| S15 | Johnson 2026 Eur Radiol | 10.1007/s00330-025-11865-x | 40753327 | FT | P | Open-source DL (public weights) | Public training data | 151 patients, single external institution | N | N | Y | Y | N | N | Y | N | Predetermined high-sensitivity operating point |
| S16 | Pooch 2026 Eur Radiol | 10.1007/s00330-026-12324-x | 41606246 | FT | P+L | Semi-supervised nnU-Net | PI-CAI 1500 | PROMIS 574 (1.5T); Prostate158 158 | Y | N | N | N | N | N | N | N | Internal AUC 0.89 vs PROMIS 0.68 / Prostate158 0.87 |
| S17 | Wang 2026 Acad Radiol | 10.1016/j.acra.2026.06.029 | 42425805 | ABS | P | 3D V-Net + LLM slice classifier | 3896 patients | 1154 patients, multi-institutional | U | U | U | U | U | U | U | N | DCA, NRI, IDI reported (DCA is not calibration) |
| S18 | Jiang 2023 J Magn Reson Imaging | 10.1002/jmri.28427 | 36222324 | ABS | P | U-Net + TrumpetNet | 1230 single-centre | Public dataset 169 | Y | U | U | Y | U | Y | Y | N | 24 radiologists; accuracy by Gleason, zone, PI-RADS, size |
| S19 | Debs 2025 Eur Radiol | 10.1007/s00330-024-11287-1 | 39699671 | ABS | P+L | 3D nnU-Net | 4381 cases, 3 continents | PROSTATEx 328 | U | U | U | Y | U | Y | U | N | Sensitivity by lesion volume and GGG |
| S20 | Cassiman 2026 Diagn Interv Imaging | 10.1016/j.diii.2026.11.006 | 43228651 | ABS | P+lobe | QP-Prostate (commercial) | Vendor | 206 consecutive, multi-scanner multi-vendor (prospectively acquired) | N | U | Y | Y | Y | Y | U | N | Field strength affected sensitivity; image quality affected specificity |
| S21 | Belue 2025 Acad Radiol | 10.1016/j.acra.2025.03.039 | 40221284 | ABS | P | bpMRI AI (NCI) | NCI | 144 consecutive urology-clinic patients | U | U | U | Y | U | U | N | N |  |
| S22 | Jin 2024 Insights Imaging | 10.1186/s13244-024-01682-z | 38713377 | FT | P | T2WI DL | Single hospital | External centre 48 + public 91 | Y | N | N | N | N | N | N | N | Case-control PCa detection incl. healthy men; GG prediction |
| S23 | Han 2026 JMIR AI | 10.2196/95669 | 43153629 | FT | P | bpMRI DL + nomogram (PSA 4-20) | Centre 1 200 | Centre 2 86 (23 csPCa) | Y | N | Y | Y | Y | N | N | N | Youden threshold from development applied externally; authors state calibration not robustly assessable |
| S24 | Karagoz 2023 Insights Imaging | 10.1186/s13244-023-01439-0 | 37337101 | FT | P | nnU-Net + prostate masks | PI-CAI 1500 | In-house 1036, 9 institutions (1.5/3T) | Y | N | N | N | N | N | N | N | Hidden PI-CAI test 0.889 vs in-house 0.886 |
| S25 | Saha 2026 Radiology (SCARLET-1) | 10.1148/radiol.262081 | 42867371 | ABS | P | AI system (PI-CAI-2B) | 20471 exams, 14 countries | 1974 patients: PRIME, STHLM3-MRI, IP1-PROSTAGRAM | U | U | U | Y | U | Y | N | N | Diagnostic and screening settings |
| S26 | Twilt 2025 JAMA Netw Open | 10.1001/jamanetworkopen.2025.15672 | 40512493 | FT | P | PI-CAI AI (assistance) | PI-CAI | 360 exams (3 NL + 1 NO centre) | N | N | N | Y | N | Y | Y | N | Overlaps PI-CAI test cohort; AI score scale re-set on 420 exams |
| S27 | Song 2026 Eur Urol Open Sci | 10.1016/j.euros.2026.01.014 | 41695400 | FT | P | 3D DenseNet +/- RSI | 7 institutions (leave-one-centre-out) | 876 biopsy-confirmed, 7 sites | N | Y | N | Y | N | Y | N | N | Calibration curves + Brier by site; marked miscalibration across institutions |
| S28 | Bayerl 2026 Cancer Imaging | 10.1186/s40644-026-01126-5 | 42745323 | FT | P | Commercial AI (PI-RADS + LoS score) | Vendor | 122 single-centre | N | Y | Y | N | N | N | N | N | Calibration after in-sample logistic recalibration (slope 0.98) |
| S29 | Fransen 2025 Eur Radiol | 10.1007/s00330-025-11727-6 | 40481873 | FT | P | 15 AI submodels + uncertainty rule-out | 7756 cases | 1612 scans, 3 institutes | N | N | N | Y | N | Y | N | N | Institute-specific UQ thresholds needed; overlaps PI-CAI data |
| S30 | Lin 2024 Radiology | 10.1148/radiol.230750 | 38713024 | ABS | L+P | Cascaded DL (NCI) | NCI + PROSTATEx | NCI prospective registry 2019-22 (temporal) | U | U | U | Y | U | U | N | P | Secondary analysis of prospective registry |
| S31 | Lee 2025 Radiology | 10.1148/radiol.232788 | 40067105 | ABS | L+P | Commercial DLA | Vendor | Prospective bicentre (Korea) | N | U | Y | Y | U | U | N | Y | DLA PI-RADS>=3 triggered biopsy |
| S32 | Guenzel 2026 Eur Radiol | 10.1007/s00330-026-12888-8 | 42800842 | ABS | P+L | DeepHealth Prostate (commercial) | Vendor | Retrospective multicentre multivendor | N | U | Y | Y | U | Y | N | N | PI-RADS 3 subgroup |
| S33 | Giganti 2025 Eur Radiol | 10.1007/s00330-024-11323-0 | 40016318 | FT | P+L | Pi (CE-marked DL CAD) | PROSTATEx + 5 UK hospitals 793 | 252, 6 sites, 2 vendors, 1.5/3T | Y | N | Y | Y | N | Y | N | N | Predetermined threshold 3.5: internal sens 96%/spec 68% vs external 95%/67% |
| S34 | Gelikman 2025 AJR | 10.2214/AJR.24.32399 | 40668633 | ABS | L+P | DL (NCI) assistance | NCI | 180 patients, multicentre (MRMC) | U | U | U | Y | U | U | Y | N |  |
| S35 | Roest 2024 Invest Radiol | 10.1097/RLI.0000000000001102 | 39074400 | ABS | P | Multimodal (DL + PSA, volume, age) | Centre 1 | Centre 2 529 | Y | U | U | Y | Y | U | N | N | Clinical-only baseline AUC 0.67 vs multimodal 0.77 externally |
| S36 | Rodrigues 2025 Radiol Imaging Cancer | 10.1148/rycan.240507 | 40815224 | ABS | P | Radiomics + clinical + PI-RADS model | 12 centres 7157 | Retrospective validation + temporal 'prospective' set 1629 | Y | U | U | Y | U | Y | N | P | Vendor sensitivity and fairness analyses |
| S37 | Bosma 2023 Radiol Artif Intell | 10.1148/ryai.230031 | 37795142 | FT | P+L | Report-guided semi-supervised DL | Radboud 7756 | 300 exams, external centre | N | N | N | N | N | N | N | N |  |
| S38 | Higaki 2026 Eur J Radiol | 10.1016/j.ejrad.2026.112964 | 42258918 | ABS | L | QP-Prostate (commercial) assistance | Vendor | 52 RP patients, single centre | N | U | Y | Y | U | Y | Y | N | csPCa-positive patients only |
| S39 | Oerther 2025 Cancers | 10.3390/cancers17050815 | 40075662 | FT | L+P | Commercial AI (PI-RADS assignment) | Vendor | 91 patients, 3 university hospitals | N | N | Y | Y | N | N | N | N |  |
| S40 | Engel 2025 Radiol Med | 10.1007/s11547-025-02003-0 | 40240642 | FT | L+P | Commercial AI (PI-RADS assignment) | Vendor | 272 single centre | N | N | Y | Y | N | Y | N | N | Zone-stratified AUC |
| S41 | Sun 2023 Insights Imaging | 10.1186/s13244-023-01421-w | 37121983 | FT | L+P | AI-aided software | Prior development | 480 mpMRI, 11 devices, 16 readers | N | N | N | Y | N | N | Y | N |  |
| S42 | Youn 2021 Eur J Radiol | 10.1016/j.ejrad.2021.109894 | 34388625 | ABS | L+P | DLA (developer not stated in abstract) | Prior development | 121 patients | N | U | Y | Y | U | U | Y | N |  |
| S43 | Labus 2023 Eur Radiol | 10.1007/s00330-022-08978-y | 35900376 | ABS | P | Concurrent DL-CAD (developer not stated in abstract) | Prior development | 172 consecutive | N | U | U | Y | U | U | Y | N |  |
| S44 | Winkel 2021 Invest Radiol | 10.1097/RLI.0000000000000780 | 33787537 | ABS | L+P | DL-CAD (developer not stated in abstract) | Prior development | PROSTATEx 100, 7 readers | N | U | U | Y | U | U | Y | N | Reference = expert consensus reading |
| S45 | Arslan 2023 Insights Imaging | 10.1186/s13244-023-01386-w | 36939953 | FT | P | Commercial DL software | Vendor | 153 consecutive, 3T single centre | N | N | N | Y | N | N | Y | N |  |
| S46 | Russo 2025 Radiol Med | 10.1007/s11547-025-02017-8 | 40332649 | ABS | P | Quantib Prostate | Vendor | 110 single centre (NCT06298305) | N | U | U | Y | U | U | Y | U |  |
| S47 | Faiella 2022 Tomography | 10.3390/tomography8040168 | 36006066 | FT | L+P | Quantib Prostate | Vendor | 108 single centre | N | N | N | Y | N | N | Y | N | Some MRI-negative patients without biopsy |
| S48 | Sun 2025 J Magn Reson Imaging | 10.1002/jmri.29660 | 39540567 | ABS | P | AI assistance | Prior development | 900 patients, 2 centres, 16 readers | N | U | U | Y | U | Y | Y | N |  |
| S49 | Li 2026 J Magn Reson Imaging | 10.1002/jmri.70411 | 42309979 | ABS | L+P | uAI (commercial) | Vendor | 646 patients, 4 readers | N | U | U | Y | U | U | Y | N |  |
| S50 | Fu 2026 J Magn Reson Imaging | 10.1002/jmri.70393 | 42302213 | ABS | P | UFormer DL + collaborative strategy | 6 centres 2437 | EVC1 622 (3 centres), EVC2 665 | U | U | U | Y | U | U | Y | N |  |
| S51 | Zhang 2022 Invest Radiol | 10.1097/RLI.0000000000000878 | 35467572 | ABS | P+sextant | CNN (Heidelberg) | Heidelberg | Consecutive 2019-20, pseudoprospective | U | U | Y | Y | U | U | Y | P | Identified need for intermittent recalibration |
| S52 | Thimansson 2024 Acta Oncol | 10.2340/1651-226X.2024.40475 | 39473176 | FT | P | CE-marked DL | Vendor | 57 men, organised testing (screening-like) | N | N | Y | Y | N | N | Y | N | Kappa vs local/expert readers |
| S53 | Deng 2026 J Magn Reson Imaging | 10.1002/jmri.70205 | 41398999 | ABS | P (PI-RADS 3) | Habitat + DL | Centre 1 439 | Centre 2 112 | Y | Y | U | U | U | U | N | N | Calibration curves listed in methods |
| S54 | Yin 2026 Int Urol Nephrol | 10.1007/s11255-026-05396-7 | 42742857 | ABS | P (PI-RADS 3) | Clinical-radiomics-DL | Centre A 297 | Centres B,C 88 | U | U | U | U | U | U | N | N |  |
| S55 | Chen 2026 Front Oncol | 10.3389/fonc.2026.1844810 | 42548646 | FT | P | Foundation-model DL signature + clinical | Training 585 | Two external cohorts 510 and 94 | Y | Y | N | N | Y | N | N | N | Calibration curves in all cohorts |
| S56 | Liu 2026 J Imaging Inform Med | 10.1007/s10278-025-01551-1 | 40879858 | ABS | P | Multi-regional DL radiomics | NR | External test set | Y | U | U | U | U | U | N | N |  |
| S57 | Jin 2025 BMC Cancer | 10.1186/s12885-025-14917-z | 41034759 | FT | P | AutoML (T2WI) | Single hospital | External 45 + public 68 | Y | N | N | N | N | N | N | N | Case-control |
| S58 | Wang 2025 Insights Imaging | 10.1186/s13244-024-01865-8 | 39812752 | FT | P | DL radiomics (aggressiveness) | RP cohort | 3 external hospitals (13 scanners, 5 vendors) | P | N | N | Y | N | Y | N | N | Only training (apparent) vs external; per-hospital AUCs |
| S59 | Dai 2026 Clin Genitourin Cancer | 10.1016/j.clgc.2026.102598 | 42401511 | ABS | P | Radiomics (manual ROI) grading | Multicentre 225 | External validation set | Y | U | U | U | U | U | N | N |  |
| S60 | Jin 2023 BMC Med Imaging | 10.1186/s12880-023-01002-9 | 36991347 | FT | L (PI-RADS 3) | Radiomics ML | 4 institutions | External validation set (2 vendors) | Y | Y | N | N | Y | N | N | N | Hosmer-Lemeshow; PSAD comparator |
| S61 | Zheng 2025 Acad Radiol | 10.1016/j.acra.2024.12.012 | 39753478 | ABS | P | Deep-radiomics (PSA 4-10) | Public + 1 local | External local cohort | Y | U | U | Y | Y | U | N | N | Compared with PSAD, F/T PSA, PI-RADS |
| S62 | Couchoux 2024 Eur Urol Oncol (CAD-FIRST) | 10.1016/j.euo.2024.03.003 | 38493072 | ABS | P+L (ROI) | ROI-based radiomics ML | Lyon (prior) | MRI-FIRST 232, 16 scanners (37% GG>=2) | U | U | Y | Y | Y | U | N | N | Threshold fixed at 90% training sensitivity -> external sens 86%/spec 65% |
| S63 | Yu 2023 Br J Cancer (PI-RADS-AI) | 10.1038/s41416-022-02137-2 | 36599915 | ABS | L+P | UNet-Seg + 3D ResNet | 4 centres 1540 | Independent test set | U | U | U | U | U | U | U | N |  |
| S64 | Hong 2023 Curr Oncol | 10.3390/curroncol30080528 | 37623009 | FT | L/image | ADC-based DLA | 149 single centre | 22 patients, 5 institutions | Y | N | N | N | N | N | N | N |  |
| S65 | Qiao 2023 Zhonghua Yi Xue Za Zhi | 10.3760/cma.j.cn112137-20221018-02174 | 37198106 | ABS | P | ML (bpMRI) | Centres 1-2 | Centre 3 279 | U | U | U | U | U | U | U | N | Chinese-language |
| S66 | Chen 2024 J Int Med Res | 10.1177/03000605241275338 | 39370971 | FT | P | Radiomics ML | Single centre | External validation | Y | N | N | Y | N | N | N | N |  |
| S67 | Maki 2024 Curr Probl Diagn Radiol | 10.1067/j.cpradiol.2024.04.003 | 38702282 | ABS | L+P | ProstatID (FDA-cleared) | Vendor | 150 bpMRI MRMC, 9 readers | N | U | U | Y | U | U | Y | N | Independence of test cases unclear |

**Overlapping cohorts (not independent evidence units):**
- S01, S26 and S29 (and the S25 training data) share PI-CAI/Radboud-consortium data.
- S04, S05, S06 and S51 come from the same Heidelberg system lineage.
- S13, S21, S30 and S34 use the NCI cascaded algorithm.
- S20 and S38 both evaluate QP-Prostate.
- A synthesis would have to cluster by model and cohort.

**Excluded after abstract or full-text check (no independent test cohort):**
- Schrader 2024 *Eur Radiol* (10.1007/s00330-024-10818-0). Single-centre withheld set. Notably it is one of the few with calibration plus risk-calculator comparison, but it is **internal** only.
- Umapathy 2026 *Invest Radiol* (10.1097/RLI.0000000000001218). Single enterprise.
- Xu 2026 *Front Oncol* (10.3389/fonc.2026.1763766). Random split.
- Mehralivand 2022 ×2 (10.1016/j.acra.2021.08.019; 10.1007/s00261-022-03419-2). Pooled split.
- Coelho 2026 *Radiology* (10.1148/radiol.253360). Image-quality framework, internal.
- Mondon 2026 *Diagn Interv Imaging* (10.1016/j.diii.2026.08.004). Independence of the MULTI database from Q-CAD development not established from the abstract.

---

## 5. Counts for items (a)–(g)

**Denominator: 67 included peer-reviewed studies**, of which 32 were FT-coded and 35 ABS-coded.

| Item | Y | P | N | U | **Y / 67 (%)** | Y among FT-coded (n = 32) | Y among academic (non-vendor) models (n = 49) |
|---|---|---|---|---|---|---|---|
| (a) Paired internal + external, same metric | 25 | 1 | 28 | 13 | **37%** | 14/32 (44%) | 25/49 (51%; 13 U) |
| (b) Any probability-calibration measure | 5 | 0 | 28 | 34 | **7%** | 4/32 (12.5%) | 4/49 (8%) |
| (c) Pre-fixed threshold transferred, with sens/spec | 17 | 0 | 23 | 27 | **25%** | 9/32 (28%) | 8/49 (16%) |
| (d1) PI-RADS/radiologist comparator, same cohort | 45 | 0 | 12 | 10 | **67%** | 20/32 (62%) | 28/49 (57%) |
| (d2) Simple clinical comparator (PSAD, volume, clinical model, risk calculator) | 9 | 0 | 27 | 31 | **13%** | 5/32 (16%) | 8/49 (16%) |
| (e) Any subgroup or stratified analysis | 17 | 0 | 24 | 26 | **25%** | 8/32 (25%) | 12/49 (24%) |
| (f) Formal reader comparison | 21 | 0 | 41 | 5 | **31%** | 7/32 (22%) | 9/49 (18%) |
| (g) Prospective AI evaluation | 1 | 4 | 61 | 1 | **1.5%** (7.5% including P) | 0/32 (P: 1) | 0/49 (P: 4) |

How to read the table:

1. **Commercial or externally pre-developed tools (18/67) cannot report (a) by design.** These are 13 explicitly commercial or vendor tools plus 5 tools whose developer is not stated in the abstract. In these studies the internal performance belongs to the manufacturer and is not published. Among academic models, about half report a same-metric internal/external pair (25/49). Thirteen more are unclear from the abstract.

2. **Calibration is almost never reported.** The 5 Y cases differ in kind and quality:
   - S27 Song 2026: calibration curves plus Brier scores by site. Shows *marked miscalibration across institutions*. This is the only multi-site external calibration assessment found.
   - S28 Bayerl 2026: calibration only after in-sample logistic recalibration of a commercial score.
   - S55 Chen 2026: calibration curves in two external cohorts.
   - S60 Jin 2023: Hosmer–Lemeshow test.
   - S53 Deng 2026: calibration curves stated in the abstract methods only.
   - No study reported calibration slope/intercept on external data **before** recalibration together with a recalibration analysis. Several papers use "calibration" to mean *threshold re-adjustment* (S04, S05, S06, S51, S26). This terminology confusion is itself a finding.

3. **Fixed-threshold transfer.** Half of the Y cases (9/17) are commercial or pre-developed tools whose output categories (e.g. AI PI-RADS ≥3) are inherently fixed. Among academic models only 8/49 transferred a pre-specified threshold:
   - S04 and S05 (Netzer), S06 (Schelb), S15 (Johnson), S23 (Han), S33 (Giganti), S51 (Zhang), S62 (CAD-FIRST).
   - The best-documented example is Giganti 2025 (S33): a predetermined threshold of 3.5 gave internal sensitivity/specificity of 96%/68% vs external 95%/67%.
   - The clearest demonstration of *drift* is Netzer 2023 (S05): operating points calibrated in one cohort drift when applied to another; the 90%-sensitivity target ranged from 74% to 97% depending on the calibration cohort.
   - The flagship PI-CAI study (S01) matched AI operating points to reader operating points *post hoc*.
   - This is consistent with Rouvière 2023 (12/35 = 34% predefined thresholds, studies to 2022). The rate has not obviously improved: 25% overall, 16% of academic models.

4. **Clinical comparators.**
   - Radiologist PI-RADS is the near-universal comparator (67%).
   - Simple non-imaging baselines such as PSAD, volume or risk calculators were evaluated on the same external cohort in only **9/67 (13%)**: S07, S14, S20, S23, S35, S55, S60, S61, S62.
   - Where reported, they are informative. In Roest 2024 (S35) the external clinical-only baseline AUC was 0.67 vs 0.77 for the multimodal model. In CAD-FIRST (S62) and Cassiman 2026 (S20), adding PSAD and AI to PI-RADS did not clearly beat PI-RADS alone (Cassiman: "no combined biopsy strategy outperformed PI-RADSv2.1 alone").

5. **Subgroups** are mostly site, vendor or field strength, or reader experience. Demographic subgroups (age, race/ethnicity) were stated only in S36 (fairness analyses) and S25 (subgroups, unspecified in the abstract). This matches the ESUR call for equity audits.

6. **Prospective evaluation is essentially absent.**
   - Only Lee 2025 (S31, bicentre Korea, commercial DLA) was truly prospective.
   - Four are partial: S06 simulated deployment, S30 registry secondary analysis, S36 temporal "prospective" set, S51 pseudoprospective.
   - Several studies used *prospectively acquired data* analysed retrospectively (S03, S20, S62); these are coded N.
   - Prospective AI-guided biopsy trials outside this sampling frame (e.g. the ESUR-cited studies) were not exhaustively searched.

7. **Within-study paired internal→external AUC values that can be read from the abstract or full text** (illustrative, not pooled):

| Study | Internal | External |
|---|---|---|
| Cai 2024 (S08) | 0.89 | 0.86 (PROSTATEx) |
| Hamm 2023 (S10) | 0.89 | 0.87 |
| Karagoz 2023 (S24) | 0.889 | 0.886 |
| Pooch 2026 (S16) | 0.89 | 0.68 (PROMIS) and 0.87 (Prostate158) |
| Castillo 2021 (S09), radiomics | – | 0.88, 0.91 and 0.65 across three test sets |
| Jin 2023 (S60) | 0.709 | 0.692 |
| Liu 2026 (S56) | 0.903 | 0.881 |
| Chen 2026 (S55) | 0.890 (test) | 0.828 and 0.852 |

   The drop ranges from about 0 to about 0.21 AUC and depends heavily on the external cohort. For example, PROMIS is 1.5 T with template-mapping biopsy, while Prostate158 is not.

### Preprints identified (not counted; abstract-level only; verified on arxiv.org)

| Preprint | What the abstract reports |
|---|---|
| Lee JH et al. "Prostate-Specific Foundation Models for Enhanced Detection of Clinically Significant Cancer" (ProViCNet), arXiv:2502.00366 (v2, 4 Feb 2025) | 4401 patients, 6 institutions; MRI AUROC 0.875–0.966 across "internal and external validation cohorts"; reader study 0.907 vs 0.805 |
| Shu Y et al. "A multi-architecture study of specificity refinement and false-positive mechanism analysis in prostate MRI", arXiv:2606.29977 (29 Jun 2026) | External test on Prostate158. A web-search summary said sensitivity saturated and specificity collapsed at the PI-CAI-tuned threshold; **the arxiv abstract page did not confirm threshold details** (needs full-text check) |
| Ma S et al. "A cross-modal generative model for incomplete and degraded prostate MRI with multicentre clinical validation", arXiv:2608.16233 (17 Aug 2026) | "Locked 186-case three-hospital cohort". The search-snippet ECE, slope and Brier values were **not confirmed** on the abstract page |
| PI-CAI-2B study protocol, arXiv:2508.03762 | Protocol for the SCARLET-1 lineage. Not opened in this session; listed from the search result only |

---

## 6. Representative original research on specific R03 themes (beyond the matrix)

| Theme | Studies (from the matrix) |
|---|---|
| **Domain shift / local data** | Carere 2026 (S02) local > external training; Netzer 2023 (S05) threshold drift across same-vendor institutions; Yilmaz 2024 (S13) the same patients scanned externally vs in-house (csPCa lesion detection 61% vs 79%, image quality associated); Pooch 2026 (S16) PROMIS AUC 0.68 vs internal 0.89; Castillo 2021 (S09) AUC 0.65 on one external set |
| **Field strength / image quality** | Cassiman 2026 (S20): field strength affected QP-Prostate sensitivity, image quality affected specificity; Sun 2024 (S12): no significant differences by field or vendor; Giganti 2025 (S33): per-site AUC ≥0.83 |
| **Recalibration / threshold adjustment** | Schelb 2021 (S06) dynamic threshold adjustment; Zhang 2022 (S51) "need for intermittent recalibration"; Fransen 2025 (S29) institute-specific uncertainty thresholds; Song 2026 (S27) site-level miscalibration; Bayerl 2026 (S28) logistic recalibration |
| **Clinical comparators** | Roest 2024 (S35); Hiremath 2021 (S07); CAD-FIRST (S62); Cassiman 2026 (S20); Zheng 2025 (S61); Jin 2023 (S60); Han 2026 (S23); Sushentsev 2026 (S14) |
| **Prospective / deployment** | Lee 2025 (S31, prospective bicentre). Deployment is otherwise simulated (S06, S41 workflow, S29 triage). Wenderott 2024 *Eur J Radiol* (DOI 10.1016/j.ejrad.2023.111252, PMID 38096741) ran a prospective pre-post implementation study of a prostate MRI CAD system in one department (91 observed readings). It found a non-significant change in overall throughput time, a longer reading time for high-suspicion cases (15.7 to 23.1 min, p = .02) and no change in self-reported workload. It is a workflow study, not diagnostic accuracy, so it is not in the matrix |
| **Screening transfer** | SCARLET-1 (S25, STHLM3-MRI and IP1-PROSTAGRAM); Thimansson 2024 (S52, organised testing; AI flagged 51% as positive vs 14–23% by radiologists); Singh 2026 scoping review |

---
## 7. Quality-assessment and reporting tools (all citations verified on PubMed or the publisher page, 2026-12-25)

| Tool | Use in R03 | Verified citation |
|---|---|---|
| **QUADAS-2** | Risk of bias / applicability for diagnostic accuracy (the per-study external evaluation) | Whiting PF et al. *Ann Intern Med* 2011;155(8):529-36. DOI [10.7326/0003-4819-155-8-201110180-00009](https://doi.org/10.7326/0003-4819-155-8-201110180-00009). PMID 22007046 |
| **QUADAS-C** | Comparative accuracy (AI vs PI-RADS, AI vs PSAD on the same patients) | Yang B et al. *Ann Intern Med* 2021;174(11):1592-1599. DOI [10.7326/M21-2234](https://doi.org/10.7326/M21-2234). PMID 34698503 |
| **QUADAS-AI** | AI-specific extension. **Status: a final, peer-reviewed tool was NOT located in PubMed.** Only the announcement letter and a development protocol were found. One 2026 SLE meta-analysis (PMID 42696514) says it used "QUADAS-AI", so a version may exist outside PubMed; verify before use | Sounderajah V et al. *Nat Med* 2021;27(10):1663-1665. DOI [10.1038/s41591-021-01517-0](https://doi.org/10.1038/s41591-021-01517-0). PMID 34635854 (letter). Guni A et al. *JMIR Res Protoc* 2024;13:e58202. DOI [10.2196/58202](https://doi.org/10.2196/58202). PMID 39293047 (protocol; target finalisation "beginning of 2025") |
| **PROBAST** | Prediction-model risk of bias (for risk-score / calibration studies) | Wolff RF et al. *Ann Intern Med* 2019;170(1):51-58. DOI [10.7326/M18-1376](https://doi.org/10.7326/M18-1376). PMID 30596875 |
| **PROBAST+AI** (2025) | **Recommended primary RoB tool** for R03, because R03's core outcomes (calibration, threshold transfer, clinical utility) are prediction-model concepts | Moons KGM et al. *BMJ* 2025;388:e082505. DOI [10.1136/bmj-2024-082505](https://doi.org/10.1136/bmj-2024-082505). PMID 40127903 |
| **TRIPOD+AI** (2024) | Reporting-completeness benchmark (calibration, intended use, thresholds) | Collins GS et al. *BMJ* 2024;385:e078378. DOI [10.1136/bmj-2023-078378](https://doi.org/10.1136/bmj-2023-078378). PMID 38626948. Adherence tool: de Kanter 2026 *J Clin Epidemiol* 191:112118, DOI [10.1016/j.jclinepi.2025.112118](https://doi.org/10.1016/j.jclinepi.2025.112118) |
| **CLAIM 2024** | Imaging-AI reporting checklist | Tejani AS et al. *Radiol Artif Intell* 2024;6(4):e240300. DOI [10.1148/ryai.240300](https://doi.org/10.1148/ryai.240300). PMID 38809149 |
| **STARD-AI** (2025) | Reporting of AI diagnostic-accuracy studies | Sounderajah V et al. *Nat Med* 2025;31(10):3283-3289. DOI [10.1038/s41591-025-03953-8](https://doi.org/10.1038/s41591-025-03953-8). PMID 40954311 |
| **DECIDE-AI** | Early clinical / live evaluation (for the prospective and deployment studies) | Vasey B et al. *BMJ* 2022;377:e070904. DOI [10.1136/bmj-2022-070904](https://doi.org/10.1136/bmj-2022-070904). PMID 35584845 |
| **PRISMA-ScR** | Reporting if R03 is run as a scoping / meta-research review (recommended) | Tricco AC et al. *Ann Intern Med* 2018;169(7):467-473. DOI [10.7326/M18-0850](https://doi.org/10.7326/M18-0850). PMID 30178033 |
| **PRISMA-DTA** | Reporting only if a DTA meta-analysis is attempted | McInnes MDF et al. *JAMA* 2018;319(4):388-396. DOI [10.1001/jama.2017.19163](https://doi.org/10.1001/jama.2017.19163). PMID 29362800 |
| **Cochrane DTA Handbook** | Methods for bivariate / HSROC synthesis and comparative accuracy | Deeks JJ, Bossuyt PM, Leeflang MM, Takwoingi Y (eds). *Cochrane Handbook for Systematic Reviews of Diagnostic Test Accuracy*, Version 2.0 (July 2023), Cochrane; print edition Wiley 2023, DOI 10.1002/9781119756194 (verified on the cochrane.org and Wiley pages via web search; launch editorial PMID 37470764) |
| **Meta-analysis of prediction-model performance** (c-statistic, calibration O:E, slope) | Methods if pooling AUC or calibration across external validations | Debray TPA et al. *BMJ* 2017;356:i6460. DOI [10.1136/bmj.i6460](https://doi.org/10.1136/bmj.i6460). PMID 28057641 |
| **Calibration rationale** | Background on calibration | Van Calster B et al. *BMC Med* 2019;17(1):230. DOI [10.1186/s12916-019-1466-7](https://doi.org/10.1186/s12916-019-1466-7). PMID 31842878 |

**Recommended combination:**
- **Risk of bias:** PROBAST+AI for model/score studies, plus QUADAS-2 or QUADAS-C for the comparative-accuracy elements.
- **Reporting audit:** a purpose-built extraction form derived from TRIPOD+AI and CLAIM 2024 items (calibration, threshold pre-specification, intended use, subgroup reporting).
- **Before final selection:** recheck the QUADAS-AI status.

---

## 8. Feasibility judgement

### 8.1 Is there enough homogeneous evidence for a systematic review with meta-analysis?

**Pooled internal→external AUROC drop: NOT recommended as a primary analysis.** Possible only as an exploratory secondary analysis.

- **Volume.** 25/67 studies (51% of academic models) report a same-metric internal/external pair. That is enough nominally (≥10) for a random-effects meta-analysis of ΔAUC or the external/internal AUC ratio, following Debray 2017. Volume is not the problem.
- **Heterogeneity in what "internal" means.**
  - Cross-validation (S07, S10), held-out internal test (S08, S16), hidden challenge test (S24) and apparent/training performance (S58).
  - The size of the "drop" depends on this choice, so studies are not comparable without restriction.
- **Heterogeneity in task and outcome.**
  - Patient-level vs lesion-level (FROC, sextant, lobe).
  - csPCa defined as GG≥2 or Gleason ≥7 (similar), but some studies target any PCa or GG prediction within cancers (S22, S57, S58, S59, S64).
  - Restricted populations: PI-RADS 3 only (S53, S54, S60), PSA grey zone (S23, S61) and case-control designs including healthy men (S22, S57).
- **Heterogeneity in reference standard.**
  - Targeted+systematic biopsy, template or saturation biopsy (PROMIS), radical prostatectomy (S38, S58), or follow-up/assumed-negative for MRI-negative men (S33, S47).
  - Expert consensus reading in one study (S44).
  - This drives verification bias, which ESUR flags explicitly.
- **Statistical dependence and missing variance.** No study reported the variance of the internal–external difference. Cohorts overlap across studies (PI-CAI lineage, Heidelberg, NCI, PROSTATEx reused as the external set in at least 6 studies).
- **Spectrum confounding.** External cohorts differ in prevalence and spectrum, so an AUC "drop" mixes case-mix and transportability. Without case-mix-corrected benchmarks this cannot be separated.
- **Conclusion.** A pooled ΔAUC would be dominated by heterogeneity and would add little to existing pooled external AUCs (Chung 2026: 0.83; Yan 2025: 0.91).

**Pooled calibration: NOT feasible.**
- Only 5/67 studies reported any calibration measure, and they used different measures (Brier, curves, Hosmer–Lemeshow, slope after recalibration).
- At most 2 report calibration on genuinely external multi-site data.
- Debray-style pooling of O:E ratios or slopes is impossible.

**Fixed-threshold transfer: limited.**
- 17 studies qualify, but 9 are fixed vendor categories with differing semantics: AI PI-RADS, 3-tier risk, Level-of-Suspicion.
- Only 8 are academic models with a pre-specified probability threshold.
- A descriptive table (internal vs external sensitivity/specificity at the locked threshold) is feasible and informative. A bivariate DTA meta-analysis already exists in broader form (Gete 2026; Yan 2025).

**Clinical comparators: too few (9/67) for pooling.** They can be reported narratively.

**Prospective evidence: only 1 truly prospective study**, with 4 partial. Nothing to synthesise quantitatively.

### 8.2 Overlap with existing systematic reviews

| R03 question | Already covered by | Overlap |
|---|---|---|
| Independent-cohort accuracy | Rouvière 2023 (to 2022); Chung 2026; Yan 2025; Gete 2026 | HIGH |
| Pre-specified thresholds | Rouvière 2023 (12/35); ESUR 2026 recommendation | HIGH (to 2022), MEDIUM (2023–26 update) |
| Calibration reporting | None found as a systematic count; ESUR names it as a priority; Gete 2026 calls for it | LOW → **potential gap** |
| Clinical comparators (PSAD, risk calculators) on the same external cohort | None found | LOW → potential gap |
| Subgroups / equity | ESUR (recommendation only) | LOW-MEDIUM |
| Prospective / deployment / PMS | ESUR 2026; Pakpoor 2026 (commercial); Singh 2026 (screening) | MEDIUM-HIGH |
| Reader studies | Xie 2026; Andrade 2026; Roest 2022; Syer 2021 | HIGH |

**Net overlap: MEDIUM-HIGH.**
- The *genuinely uncovered* contribution is narrow: a meta-research audit of reliability reporting (calibration, threshold pre-specification and transfer, clinical-baseline comparators, demographic subgroups) since Rouvière 2023.
- This narrow contribution is **not yet verified as novel**. Three reviews could only be read at abstract level (Rouvière 2023, Gete 2026, Pakpoor 2026), and their full texts could cover some of it.

### 8.3 Go / no-go recommendation

- **Quantitative systematic review / meta-analysis: NO-GO.** The evidence is too heterogeneous and calibration evidence is too sparse. Pooled external AUC and DTA syntheses already exist.
- **Standalone R03 as a scoping / meta-research review (PRISMA-ScR): CONDITIONAL, WEAK GO.** It would be justified only if:
  1. Rouvière 2023, Gete 2026 and Pakpoor 2026 full texts confirm they do not already tabulate calibration, threshold transfer and clinical comparators;
  2. the search is expanded to Embase and Web of Science with dual screening;
  3. the review is framed as a reporting audit against TRIPOD+AI and PROBAST+AI items, not as an accuracy review.
- **Preferred option: MERGE into R02 (datasets and validation).**
  - R02 already covers reference standards, data leakage, overlapping collections and generalisability.
  - The R03 findings fit as a "validation and reliability reporting" chapter. Examples: calibration 7%, pre-specified threshold transfer 25% (16% of academic models), clinical baseline 13%, prospective 1.5%, PROSTATEx reused as the "external" set.
  - Such a chapter is complementary to R02's dataset taxonomy, and it avoids competing with Rouvière 2023 and ESUR 2026.
  - A short subsection could also go into R01 to motivate evaluation standards for foundation and vision-language models. Example: the ProViCNet preprint reports external AUROC without calibration in its abstract.
- **Our PI-CAI/UCLA findings** may motivate the chapter but must stay clearly separated from published evidence, as required.

---

## 9. Unverified, inaccessible and limitation list

1. **Rouvière 2023: full text INACCESSIBLE** (ScienceDirect 403; not open access). The 35 included studies, the per-study threshold data and any calibration content are unknown. **Highest-priority retrieval.**
2. **Carere 2026: full text inaccessible.** Coding is from the abstract only (U for most items).
3. **35/67 matrix studies were coded from abstracts only** (ABS). Their U codes may hide Y or N.
4. **FT coding** used keyword screening plus targeted passage reading, not complete reading. **Supplementary appendices were not read** for any study. The PI-CAI (S01) appendix may contain subgroup or other analyses; it was not checked, so S01 item (e) reflects the main text only.
5. **Existing reviews:** Pakpoor 2026, Gete 2026, Chung 2026, Yan 2025, Molière 2025 and Andrade 2026 were read at abstract level only. Their included-study lists were not cross-checked against our matrix.
6. **QUADAS-AI:** a final published tool was not found in PubMed. Only the 2021 *Nat Med* letter and the 2024 protocol exist there. Status needs confirmation.
7. **Preprints** (arXiv 2502.00366, 2606.29977, 2608.16233, 2508.03762) were verified at abstract-page level only. Specific threshold and calibration numbers from a web-search summary for 2606.29977 and 2608.16233 were **not** confirmed on the abstract pages and must not be cited. medRxiv was not searched systematically.
8. **Sampling frame:** PubMed only. Embase, Web of Science, Scopus, IEEE Xplore and Google Scholar were not searched. Screening was single-reviewer and automated-assisted, and the de-duplicated record count is approximate.
9. **ESUR report:** two prospective studies cited in it (sensitivity 97% vs 92%; and its ref 11) were not independently retrieved except where they match Lee 2025.
10. **Prospective AI-guided biopsy trials, silent trials and post-market monitoring reports** were not exhaustively searched. Real-world monitoring literature (e.g. drift after software updates) was not found in PubMed beyond the ESUR recommendations.
11. **Coding judgement calls:**
    - Vendor categories were counted as "pre-fixed thresholds".
    - Threshold-only "calibration" was not counted as calibration.
    - Commercial tools were treated as independent by construction.
    - A second reviewer should verify all codes before any count is reported externally.

*No novelty is claimed in this document. Counts are provisional scoping estimates and are not publishable results.*
