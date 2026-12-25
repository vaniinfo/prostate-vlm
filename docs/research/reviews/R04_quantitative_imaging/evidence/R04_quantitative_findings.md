# R04 scoping findings: quantitative imaging and AI vs simple measurements for csPCa

**Date:** 2026-12-25 · **Status:** research notes for lead review. This is not a manuscript and makes no novelty claim.
**Central question:** Do increasingly complex AI models (radiomics, deep learning, multimodal fusion) show *incremental* value over simple anatomical and quantitative measurements (gland volume, PSA density, ADC, lesion size) and clinical variables (PSA, age, DRE, PI-RADS)?

## 0. Ground rules used

- Results are reported **as the authors reported them**: AUC/AUROC, CI and p-values come from each article's abstract unless the row says otherwise.
- **Verification level:**
  - **ABS** = PubMed abstract and metadata were read through the PubMed tool.
  - **FT-partial** = parts of the full text were read.
  - No row was taken from memory. Every PMID and DOI below was returned by PubMed during this session.
- **Status:**
  - All primary studies below are indexed in PubMed as journal articles. They are marked **PEER-REVIEWED**.
  - **No preprints were included.** arXiv/medRxiv were not searched systematically (see §7).
- **Not literature:** our own PI-CAI→UCLA result (gland volume alone AUROC 0.613 vs CNN 0.579 externally; docs/EXTERNAL_EVALUATION_PROTOCOL.md §4) is **motivation only**. It is not cited as evidence anywhere below.
- **Thresholds:**
  - Published thresholds are quoted with their source and context only.
  - Nothing here proposes or endorses a threshold.
  - Several primary studies derived "optimal" cut-offs from their own data. These are flagged as **study-derived, not guideline**.
- **Already verified elsewhere:** these facts come from docs/evidence/workflow_2026-12-25/CLINICAL_WORKFLOW_FINDINGS.md (Stage 1 and Stage 4) and are cited, not re-verified:
  - PSA, PSAD, volume and ADC facts;
  - the EAU 2026 PSAD matrix (Schoots 2021);
  - PI-RADS v2.1 measurement planes;
  - the ellipsoid formula;
  - EAU Table 5.4 calculators.

## 1. Search log

**Tool:** PubMed MCP (`search_articles`, which uses PubMed's automatic term mapping). Searches were run on 2026-12-25 with no date limit unless stated. Hits are PubMed `total_count` at search time.

**Note on search behaviour:** the tool ANDs every term. Many natural-language strings returned 0 hits, so short strings were used. One OR-heavy string (S6) was mis-parsed by PubMed (2.88 million hits) and was discarded.

| # | Query string (as sent) | Hits | Used |
|---|---|---|---|
| S1 | `prostate MRI (deep learning OR artificial intelligence) "PSA density" clinically significant comparison` | 5 | yes |
| S2 | `prostate radiomics "PSA density" clinically significant cancer combined model` | 6 | yes |
| S3 | `radiomic machine learning prostate lesions comparison to ADC values Bonekamp` | 2 | yes |
| S4 | `(deep learning[Title] OR artificial intelligence[Title]) AND prostate[Title] AND MRI AND (PSA density OR PSAD) AND clinically significant` | 16 | yes |
| S5 | `radiomics[Title] AND prostate AND (PI-RADS) AND (PSA density) AND clinically significant` | 9 | yes |
| S6 | `prostate MRI deep learning "PSA density" outperform OR "did not" OR "no added value" OR "comparable"` | 2,880,178 (mis-parsed) | discarded |
| S7 | `prostate MRI radiomics "added value" OR "incremental value" clinical model PI-RADS` | 17 | yes |
| S8 | `"PI-RADS 3" AND (deep learning OR artificial intelligence OR radiomics) AND "PSA density"` | 22 | yes |
| S9 | `Roest C[Author] AND prostate AND (clinical OR multimodal)` | 14 | yes |
| S10 | `(systematic review[Publication Type] OR meta-analysis[Publication Type]) AND prostate AND MRI AND (risk calculator OR nomogram OR risk model)` | 80 (first 30 screened) | yes |
| S11 | `prostate MRI risk calculator external validation comparison (Rotterdam OR van Leeuwen OR Radtke OR Mehralivand)` | 9 | yes |
| S12 | `prostate apparent diffusion coefficient repeatability test-retest` | 9 | yes |
| S13 | `prostate MRI radiomics systematic review radiomics quality score` | 21 | yes |
| S14 | `prostate volume ellipsoid formula MRI segmentation comparison` | 7 | yes |
| S15 | `PSA density meta-analysis clinically significant prostate cancer MRI` | 3 | yes (low yield) |
| S16 | `systematic review artificial intelligence prostate MRI clinical variables OR "PSA density" comparison baseline` | 13 | yes |
| S17 | `deep learning prostate MRI PSA density external` (from 2022) | 8 | yes |
| S18 | `prostate ADC multicenter vendor variability` | 2 | yes |
| S19 | `PSA density review prostate cancer MRI era` | 5 | yes |
| S20 | `prostate volume ultrasound MRI comparison PSA density` | 37 (first 15 screened) | yes |
| S21 | `prostate MRI lesion size measurement interreader agreement` | 4 | yes |
| S22 | `"PSA density"[Title] AND (artificial intelligence[Title] OR deep learning[Title] OR radiomics[Title])` | 5 | yes |
| S23 | `prostate segmentation deep learning external validation volume` (from 2021) | 13 | yes |
| S24 | Targeted: Hiremath nomogram; Schelb DL vs PI-RADS; Stanzione volume/PSAD; Netzer transferability; biopsy-sparing narrative review; AI rapid scoping review | 1 each | yes |
| S25 | Citation lookup (PubMed `lookup_article_by_citation`): IBSI, RQS (Lambin), METRICS, QIN test-retest (Fedorov), Pagniez, Sanford, van Leeuwen, Alberts, Mehralivand | 9/10 matched (Kinnaird: no match) | yes |
| W1 | Web search (general): "prostate MRI deep learning AI PSA density baseline comparison … 2025" | ~9 links | discovery only. Two reviews were confirmed via PubMed; others were not used |

**Zero-hit strings** (recorded for reproducibility):
- `Saha Bosma PI-CAI clinical variables PSA density artificial intelligence`
- `deep learning prostate MRI clinical variables combined model … decision curve external` (1 irrelevant hit)
- `prostate volume MRI ellipsoid planimetry segmentation agreement intraclass`
- `biparametric MRI deep learning PSA density external validation clinically significant prostate cancer` (2022+)
- `prostate ADC threshold multicenter vendor variability clinically significant cancer`
- `"PSA density"[Title] AND review[Publication Type] AND prostate MRI`
- `prostate zonal segmentation deep learning multicenter external generalizability`

**Screening:** about 230 PubMed records were screened by title and abstract. About 75 were retained in the tables below. Records outside the scope were excluded: PET-only, CT-only, prognosis after treatment (except where they inform "incremental value"), and pathology AI.

## 2. Measurement inventory: established vs experimental

### 2.1 Established clinical measurements (in guidelines or PI-RADS)

| Measure | Guideline status (from workflow doc) | Reproducibility evidence found (author-reported) | Source |
|---|---|---|---|
| **Gland volume, ellipsoid (AP×T×CC×0.52)** | PI-RADS: "should always be reported"; v2.1 planes (workflow 4.1–4.3) | Inter-reader ICC 0.985 (v2.0) and 0.990 (v2.1) for the ellipsoid. Median difference vs reference +2.6 mL with v2.1 planes; overestimates with an enlarged TZ | Ghafoor 2021, Acad Radiol, PMID 32814644, doi:10.1016/j.acra.2020.07.027 (ABS) |
| | | Intra-/inter-reader ICC 0.99/0.98. Ellipsoid volume not different from manual segmentation (p=1.00); bullet formula differs. PSAD AUC 0.757–0.760 for all methods. Authors say the bullet formula needs a different PSAD cut-off (study-derived) | Stanzione 2021, Acad Radiol 28:e219, PMID 32553281, doi:10.1016/j.acra.2020.05.014 (ABS) |
| | | Ellipsoid overestimates vs segmentation (mean 55.4 vs 51.0 mL). PSAD AUC for GG≥2: 0.63 vs 0.64 (n.s.). ICC: ellipsoid 0.93, segmentation 0.98 | Colvin 2021, Clin Imaging, PMID 34562834, doi:10.1016/j.clinimag.2021.09.003 (ABS) |
| | | ICC vs reference 3D segmentation: MRI-ellipsoid 0.90; TRUS 0.71; DRE 0.33; bullet 0.72 | Bezinque 2018, Acad Radiol, PMID 29609953, doi:10.1016/j.acra.2018.03.014 (ABS) |
| | | Ellipsoid overestimates when the median lobe is enlarged | Salvaggio 2022 (workflow doc [21]), PMID 34315623 (ABS) |
| **Gland volume, segmentation (manual or AI)** | PI-RADS allows manual or automated segmentation | 3D CNN vs averaged manual: no difference (p=0.689); ellipsoid differed (p<0.001); ICC 0.887–0.995 | Lee 2020, AJR, PMID 32208009, doi:10.2214/AJR.19.22254 (ABS) |
| | | Automated vs manual vs specimen: r 0.88–0.91; no difference between automated and manual | Turkbey 2013, AJR, PMID 24147502, doi:10.2214/AJR.12.9712 (ABS) |
| | | Formula overestimated by about 4.4 mL vs mask. PSAD from mask AUC 0.762 vs formula 0.719 (p=0.01); auto-seg PSAD AUC 0.754 | Han 2026, Front Digit Health, PMID 42910260, doi:10.3389/fdgth.2026.1897681 (ABS; single-centre, PSA grey zone) |
| | | AutoProstate (trained on PROSTATEx, externally tested on PICTURE): significant improvement vs a radiologist in volume and PSAD estimation | Mehta 2021, Cancers, PMID 34885246, doi:10.3390/cancers13236138 (ABS) |
| **TRUS vs MRI volume** | EAU: TRUS about 8% smaller than MRI; MRI correlates better with the specimen (workflow 4.6) | Transabdominal/transperineal US volumes: "good" ICC vs MRI; PSAD biopsy decisions concordant in 86–95% | Pantelidou 2022, PLoS One, PMID 36084119, doi:10.1371/journal.pone.0274014 (ABS; n=64) |
| **PSA density (whole gland)** | EAU 2026 risk matrix (<0.10 / 0.10–0.15 / 0.15–0.20 / >0.20) from Schoots 2021; AUA cites >0.15 (workflow 4.5) | Meta-analysis (8 studies, 1,015 pts): adding PSAD <0.15 to negative MRI raised NPV from 84.4% to 90.4% in biopsy-naive men | Pagniez 2020, J Urol 204:24, PMID 31967522, doi:10.1097/JU.0000000000000757 (ABS) |
| | | 5-ARI exposure: PSAD >0.15 avoided biopsy in 37.0% of exposed vs 30.3% of unexposed men, with more missed csPCa. PZ lesion ADC higher in exposed men | Harrison 2026, BJUI Compass, PMID 42966989, doi:10.1002/bco2.70294 (ABS; systematic review) |
| **TZ-PSAD** (PSA ÷ TZ volume) | Not in EAU/AUA matrices → *experimental use of an established input* | AI zonal segmentation (Dice TZ 0.87; PZ 0.74 ≈ inter-radiologist). TZ-PSAD AUC 0.76 vs PSAD 0.74 in external PI-CAI (n=1,460), p<0.001 — a small absolute gain | Kuanar 2024, Abdom Radiol, PMID 38896250, doi:10.1007/s00261-024-04301-z (ABS) |
| | | MRI-negative men (n=606): AI-derived TZ-PSAD AUC 0.718 vs PSAD 0.686 (p=0.019). Authors' 0.35 cut-off is **study-derived** | Shang 2026, Insights Imaging, PMID 41665841, doi:10.1186/s13244-026-02221-8 (ABS) |
| | | TZ-PSAD correlated more strongly with grade than PSAD (rho 0.44 vs 0.39) | Schneider 2019, Eur J Radiol, PMID 31546123, doi:10.1016/j.ejrad.2019.108660 (ABS) |
| **Lesion size** | PI-RADS v2.1 axial rule; PZ on ADC, TZ on T2W; PRECISE v2: no consensus (workflow 4.7, 4.9) | Inter-reader ICC for ADC 0.84 (intra 0.90). Size agreement with histology fair (0.49; range 0.32–0.66) | Diaz de Leon 2018, AJR, PMID 30160988, doi:10.2214/AJR.17.19172 (ABS) |
| | | AI assistance improved inter-reader agreement for lesion size (coverage probability 0.397 vs 0.367, p<.001) without improving patient-level AUC | Gelikman 2025, AJR 225:e2432399, PMID 40668633, doi:10.2214/AJR.24.32399 (ABS) |
| **PI-RADS category** (as comparator) | Standard; category uses MRI only, not PSA (workflow 4.4) | Inter-reader variability is documented in workflow refs [29, 33, 34]. Not re-searched here | workflow doc |

### 2.2 Experimental imaging biomarkers

| Biomarker | Key reproducibility or standardisation evidence (author-reported) | Source |
|---|---|---|
| **Quantitative ADC (mean, min, normalised)** | **Clinical status:** PI-RADS v2 mentions about 750–900 µm²/s in the PZ but states visual assessment is primary. EAU says thresholds are hard to use across scanners (workflow 4.8) | workflow doc |
| | ACRIN 6701: whole-prostate median ADC test-retest and multi-day wCV 0.033. Focal lesion wCV 0.074–0.148 by reader. Inter-reader ICC 0.76–0.94. "Met the QIBA claim" | Boss 2022, JMRI, PMID 35143059, doi:10.1002/jmri.28093 (ABS) |
| | Cross-vendor phantom: ADC differences of −8.3% to +8.1% from phantom truth; significant between-vendor differences in most sequences | Møller 2023, Eur J Radiol, PMID 37364483, doi:10.1016/j.ejrad.2023.110942 (ABS) |
| | VERDICT test-retest: b0–b1500 ADC had the lowest wSD; b-value choice changes repeatability | Rogers 2023, Eur J Radiol, PMID 37004362, doi:10.1016/j.ejrad.2023.110782 (ABS) |
| | QIN-PROSTATE-Repeatability public test-retest dataset (15 subjects) | Fedorov 2018, Sci Data 5:180281, PMID 30512014, doi:10.1038/sdata.2018.281 (ABS) |
| | Repeatability of mean ADC of csPCa lesions ICC 0.86–0.98; CNN detection repeatability ICC 0.80–0.83 | Hiremath 2021, Eur Radiol, PMID 32700021, doi:10.1007/s00330-020-07065-4 (ABS) |
| | %RC of ADC differs by zone and tissue type | Wang 2025, MAGMA, PMID 39985650, doi:10.1007/s10334-025-01231-9 (ABS) |
| **Radiomics (handcrafted)** | IBSI: 169 features standardised; reference values reached consensus | Zwanenburg 2020, Radiology 295:328, PMID 32154773, doi:10.1148/radiol.2020191145 (ABS) |
| | RQS framework introduced | Lambin 2017, Nat Rev Clin Oncol 14:749, PMID 28975929, doi:10.1038/nrclinonc.2017.141 (ABS) |
| | METRICS tool (EuSoMII, Delphi) | Kocak 2024, Insights Imaging, PMID 38228979, doi:10.1186/s13244-023-01572-w (ABS) |
| | In vivo test-retest with repositioning: only 64/321 (~20%) features stable (CCC ≥0.75); no DWI shape feature stable | Zhang 2025, Sci Rep, PMID 40804076, doi:10.1038/s41598-025-09989-7 (ABS) |
| | Phantom at 1.5 T: voxel size is the most critical source of variability | Bologna 2023, Med Phys, PMID 36310346, doi:10.1002/mp.16054 (ABS) |
| | Multicentre: resampling choice changed AUC from 0.64/0.67 (baseline) to 0.77/0.79 | Bleker 2024, JMRI, PMID 37572098, doi:10.1002/jmri.28935 (ABS) |
| | Only 19 T2w and 2 ADC features reproducible in radiologist-drawn ROIs | Lu 2020, Front Oncol, PMID 32457827, doi:10.3389/fonc.2020.00551 (ABS) |
| **Deep-learning-derived features / AI lesion volume** | AI lesion volumes underestimated histological tumour volume (pathology median 2.3 mL; AI 0.7–1.2 mL) | Yilmaz 2025, as cited in Shafaie 2026 (FT-partial). **The primary paper was not retrieved → unverified** |
| | Adding DL lesion volumes to a multimodal model did not improve performance | Roest 2024 (§3) |
| **Zonal volumes** | Inputs to TZ-PSAD (see §2.1); PZ volume used in some nomograms (Lu 2025) | — |
| **Other experimental sequences** (DBSI, RSI, APTw, quantitative DCE) | Single-centre studies only (e.g. Kim 2025 DBSI, §3; Feng 2026 APTw, PMID 41939483) | (ABS) |

**Inventory takeaways:**
- **Reproducibility.** Volume (ellipsoid or segmentation) and whole-prostate ADC have published reproducibility with ICC ≥0.9 or wCV about 3%. Lesion-level ADC is noisier, and radiomic texture features are the least reproducible.
- **Cross-vendor ADC bias** (up to about ±8% in a phantom) is the documented reason ADC thresholds are not transportable.

## 3. CORE: head-to-head comparisons (imaging AI/radiomics vs clinical/simple vs combined, same patients)

**Abbreviations:**
- Ext = external validation (different institution).
- Int = internal split or cross-validation only.
- Δtest = was the incremental value formally tested (DeLong, NRI/IDI, LR test)?
- Cal = calibration reported. DCA = decision-curve / net-benefit analysis.
- Ref = reference standard.

### 3a. Studies in which AI or radiomics did NOT clearly beat simple measures or PI-RADS (lead with these)

| Study | Design / n / Ref | Arms and results (author-reported) | Δtest | Cal / DCA | Ext |
|---|---|---|---|---|---|
| **Bonekamp 2018**, Radiology, PMID 30063191, doi:10.1148/radiol.2018173064 | Single centre; train 183 / test 133; MRI-TRUS fusion biopsy | Mean ADC AUC 0.84 vs radiomic ML 0.88 (p=0.176); zone-specific ≤0.87 vs ≤0.89 (p≥0.493). **"RML comparable but not better than mean ADC."** Mean ADC (study-derived cut-off 732) cut false positives vs the radiologist | yes (ROC, McNemar) | n/r | Int (temporal split) |
| **Krauss 2024**, Acta Radiol, PMID 38115809, doi:10.1177/02841851231216555 | Prospective multisite, multivendor; 350 pts / 456 lesions (PI-RADS 3–5); fusion biopsy | PZ: clinical+PI-RADS AUC 0.82 vs +radiomics 0.82 (p=0.366). TZ: 0.80 vs 0.82 (p=0.171). PSAD and PI-RADS were the key predictors. **"Radiomics do not add significant information"** | yes (ROC) | n/r | multisite pooled |
| **Du 2026**, Int Urol Nephrol, PMID 42675219, doi:10.1007/s11255-026-05366-z | PI-RADS 3–5 lesions; internal + external | Radiomics AUC 0.712/0.679 (int/ext). Clinical 0.775/0.777. Combined 0.829/0.808. Combined vs clinical not significant (Holm p=0.123/0.392) | yes | n/r in abstract | **Ext** |
| **Cassiman 2026**, Diagn Interv Imaging, PMID 43228651, doi:10.1016/j.diii.2026.11.006 | Prospectively acquired, multi-scanner, multi-vendor; 206 pts; biopsy | Commercial DL (QP-Prostate) vs PI-RADS v2.1: sensitivity 94.4% vs 95.5%, specificity 27.4% vs 32.5% (n.s.). **"No combined biopsy strategy [PI-RADS/AI/PSAD] outperformed PI-RADS alone."** Image quality and field strength affected the AI | yes (11 predefined strategies) | n/r | **Ext** (unselected) |
| **Schelb 2019**, Radiology, PMID 31592731, doi:10.1148/radiol.2019190938 | Single centre; 312 (test 62); fusion + systematic biopsy | U-Net vs PI-RADS: sensitivity and specificity not different (all p>.99). U-Net agreement with PI-RADS ≥4 raised PPV | yes | thresholds calibrated to PI-RADS | Int |
| **Gunashekar 2024**, Radiat Oncol, PMID 39080735, doi:10.1186/s13014-024-02471-0 | 118 pts; 22 whole-mount test | Adding PSA, PSAD, volume and GTV to the CNN: no significant difference vs MRI-only (p=0.26–0.85) | yes | n/r | Int; tiny |
| **García-Hidalgo 2026**, Abdom Radiol, PMID 43049891, doi:10.1007/s00261-026-05884-5 | Multi-cohort | ADC habitats did not exceed whole-lesion radiomics **or the ADC value itself** (AUC 0.69 vs 0.69, external cohort) | CV | n/r | Ext (cross-validated) |
| **Grabke 2025**, Abdom Radiol, PMID 40445307, doi:10.1007/s00261-025-05019-2 | Triage simulation | U-Net+clinical reduced workload by 12.5%. **PSAD alone 8.4% (difference n.s., p=0.071)**; U-Net alone 11.6% (n.s.). Risk calculators 1.3–3.2% | yes | n/r | n/r |
| **Roest 2025** (progression), Radiol Imaging Cancer, PMID 39792014, doi:10.1148/rycan.240078 | 1,143 men csPCa-negative at baseline; DL+clinical (age, PSA, PSAD, volume) | C-index 0.68 internal → **0.56 external** (0.51–0.61). Beat ERSPC/PCPT internally only | yes | KM | **Ext** (large drop) |
| **Gelikman 2025**, AJR, PMID 40668633 | Multireader; 180 pts | AI assistance: patient-level AUC 0.822 vs 0.832 (p=.61). Lesion PPV up, sensitivity down | yes | — | multicentre readers |
| **Ponsiglione 2026**, Eur Radiol Exp, PMID 41910833, doi:10.1186/s41747-026-00695-1 | 100 pts; readers ± AI | AUC 0.87 vs 0.86 (p=0.734); inter-reader agreement not improved | yes | — | n/r |

### 3b. Studies reporting incremental value of AI or radiomics over clinical/PSAD/PI-RADS

| Study | Design / n / Ref | Arms and results (author-reported) | Δtest | Cal / DCA | Ext |
|---|---|---|---|---|---|
| **Roest 2024**, Invest Radiol, PMID 39074400, doi:10.1097/RLI.0000000000001102 | 932 bpMRI, 2 institutions; ISUP ≥2 | External (n=529): **clinical (PSA, volume, age) AUC 0.67; DL suspicion alone 0.70; multimodal early fusion 0.77** (p<0.001 vs clinical, p=0.006 vs DL). Radiologist PI-RADS 0.75 (n.s. vs multimodal). DL lesion volume added nothing | yes (ROC) | n/r | **Ext** |
| **Hiremath 2021**, Lancet Digit Health, PMID 34167765, doi:10.1016/S2589-7500(21)00082-0 | 592 pts / 823 lesions, 5 sites. **All patients had PCa** (csPCa vs non-cs among cancers); train 3 sites incl. PROSTATEx, test 2 sites | Validation: ClaD (DL+PI-RADS+clinical: PSA, prostate volume, lesion volume) AUC 0.81 (0.76–0.85) vs DIN (DL+clinical) 0.74 (p=0.0005) vs PIN (PI-RADS+clinical) 0.76 (p<0.0001) | yes (DeLong) | n/r in abstract | **Ext** |
| **Schrader 2024**, Eur Radiol, PMID 38955845, doi:10.1007/s00330-024-10818-0 | Single centre; 1,627 exams, 517 test; systematic + fusion biopsy | Replacing PI-RADS with DL Likert kept RC performance. DL "complementary" to PI-RADS. New RC (clinical+PI-RADS+DL) spared 49% vs 37% of biopsies at NPV 94% (p<0.001). Arm AUCs not in abstract | yes | **Cal + DCA** | Int (held-out) |
| **Deniffel 2020**, Eur Radiol, PMID 32591889, doi:10.1007/s00330-020-07030-1 | 499 PI-RADS ≥3; test n=50 | Calibrated CNN C=0.85; DCA net benefit > PI-RADS ≥4 and > PI-RADS 3+PSAD ≥0.15 strategy. **Uncalibrated CNN caused net harm** | DCA | **Cal + DCA** | Int; small test |
| **Umapathy 2026**, Invest Radiol, PMID 40586610, doi:10.1097/RLI.0000000000001218 | Representation learning; PI-RADS-3-only and all-PI-RADS test cohorts | RL model AUC 0.73 / 0.88 vs clinical model 0.69 / 0.78; radiologists 0.79 (all-PI-RADS). RL avoided 41% of benign biopsies vs 26% for the clinical model (PI-RADS 3) | yes | biopsy-yield analysis | n/r in abstract |
| **Belue 2025**, Acad Radiol, PMID 40221284, doi:10.1016/j.acra.2025.03.039 | 144 consecutive; external to AI developer | AI sensitivity vs radiologists: 88.4% vs 89.5% (p=0.80). AI+PI-RADS+PSAD best (AUC 0.76). Simulated PI-RADS 3 upgrade: +5.8% sensitivity | partial | — | **Ext** |
| **Esengur 2025**, Clin Imaging, PMID 39579754, doi:10.1016/j.clinimag.2024.110363 | 248 pts, 312 PI-RADS 3 lesions | AI NPV 89.2%. PSAD OR 5.8. AI OR PSAD ≥0.15 rule: sensitivity 77.8%, NPV 93.1% | descriptive | — | n/r |
| **Kim 2025** (DBSI), J Urol, PMID 39869819, doi:10.1097/JU.0000000000004456 | 241 pts; biopsy | DBSI-AI alone AUC 0.863 vs **PSAD+PI-RADS 0.859 (p=.89)**; DBSI-AI+PI-RADS 0.894 | yes | — | Int |
| **Hectors 2021**, JMRI, PMID 33970516, doi:10.1002/jmri.27692 | PI-RADS 3 lesions (n=240 per web summary; *n not confirmed in the abstract excerpt*) | T2 radiomics test AUC 0.76 vs PSAD 0.61 (n.s.) and volume 0.62 (n.s.) | AUC only | — | Int |
| **Woźnicki 2020**, Cancers, PMID 32630787, doi:10.3390/cancers12071767 | Single centre + independent test | Ensemble (radiomics+PI-RADS+PSAD+DRE) AUC 0.844 vs PI-RADS 0.688 for csPCa (p=0.209, n.s.); vs mean ADC 0.571 (p=0.022) | yes | — | Int (test cohort) |
| **Corsi 2022**, J Clin Med, PMID 36362530, doi:10.3390/jcm11216304 | 80 PI-RADS 3 pts; 5-fold CV ×100 | PSAD alone sensitivity 66% / specificity 71%; PSAD + 2 radiomic features 80% / 76%. Re-implemented literature models reproduced poorly | descriptive | — | Int |
| **Zheng 2025**, Acad Radiol, PMID 39753478, doi:10.1016/j.acra.2024.12.012 | Multicentre; PSA 4–10 | Deep-radiomics "surpassed PSAD, F/T PSA and PI-RADS" externally (csPCa AUC 0.80 ext). Arm AUCs not in abstract | ? | DCA | **Ext** |
| **Chen 2026**, Front Oncol, PMID 42548646, doi:10.3389/fonc.2026.1844810 | Foundation-model-transfer DL signature + clinical (age, PSA, PSAD, volume, PI-RADS) | Fusion AUC 0.828 / 0.852 in 2 external cohorts; IDI/NRI significant vs clinical model (clinical AUC not in abstract) | yes (IDI/NRI) | DCA | **Ext** |
| **Lu 2025**, Sci Rep, PMID 39753878, doi:10.1038/s41598-024-84908-w | BPH vs PCa nodules (**not csPCa**); 2 hospitals | Clinical (f/t PSA, PSAD, PZ volume, PI-RADS) AUC 0.791 external vs clinical-radiomic 0.872 | not stated | Cal + DCA | **Ext** |
| **Qi 2020**, JMRI, PMID 31808980, doi:10.1002/jmri.27008 | PSA 4–10; 199 pts (**any PCa**) | Combined AUC 0.933 (validation) > clinical-radiological model | yes | — | Int |
| **Lu 2022**, Front Oncol, PMID 36582803, doi:10.3389/fonc.2022.1020317 | PSA 4–10 | TZ-PSAD AUC 0.592; radiomic nomogram 0.872 | yes | Cal + DCA | Int |
| **Wu 2026**, Magn Reson Imaging, PMID 41389905, doi:10.1016/j.mri.2025.110593 | PSAD fused with mpMRI via attention | AUC 0.89 (grey zone), 0.83 (PI-RADS 3); > PI-RADS alone (DeLong p<0.01). No PSAD-alone arm in abstract | yes | — | n/r |
| **Bacchetti 2025**, Cancers, PMID 40647554, doi:10.3390/cancers17132257 | 538 men; 5-fold CV; neural network on **tabular** variables only (no image AI) | Clinical 0.716; PI-RADS 0.778; clinical+PI-RADS+lesion size/volume 0.822 | descriptive | DCA (M2 best ≤20%, M3 >20%) | Int |

### 3c. Simple-measure-only comparisons (useful baselines for R04)

These are not AI, but they show how much the "simple" arm achieves:
- **PSAD + PI-RADS:**
  - Kayali 2026, J Clin Lab Anal, PMID 41934174, doi:10.1002/jcla.70218: PI-RADS 0.746, PSAD 0.760, combined 0.798. NRI 0.39, IDI 0.053.
  - Fu 2026, J Imaging Inform Med, PMID 43113973, doi:10.1007/s10278-026-02536-4: PI-RADS 0.817/0.832 → +TPSAD 0.860/0.860 → +ADC 0.873/0.926 (mp/bp cohorts).
- **Quantitative MRI ratios:** Niessen 2026, Quant Imaging Med Surg, PMID 42997770, doi:10.21037/qims-2026-1006. PZ: PI-RADS 0.723 → +PSAD+ratios 0.901 (optimism-corrected 0.879). **TZ: no incremental value.**
- **PSAD vs lesion volume in PI-RADS 3:** Kortenbach 2023, Abdom Radiol, PMID 36318331, doi:10.1007/s00261-022-03720-0. PSAD <0.15 rule missed 7% sPCa vs lesion volume <0.5 mL 16% (p<0.0001).
- **Volume as an independent predictor:** Gan 2022, AJR, PMID 34817189, doi:10.2214/AJR.21.26569. After negative MRI, smaller prostate volume (OR 0.27) and higher PSAD were independent predictors; PSAD AUC 0.71.
- **Volume measurement method changes PSAD performance:** Han 2026 (see §2.1).

### 3d. Pattern across the core table (descriptive, not a synthesis)

1. **Evidence quality.** Where the baseline was strong (PSAD + PI-RADS ± clinical) **and** the test was external or multisite, gains from radiomics were small or not significant: Krauss, Du, Cassiman. Gains from deep learning were moderate in a few large studies: Roest 2024 +0.07 AUC over DL-alone and +0.10 over clinical; Hiremath +0.05–0.07. Large gains (AUC >0.9) appear mainly in single-centre, internally validated radiomics studies, often with "any PCa" or BPH endpoints.
2. **Baselines.** Many studies compare AI to PI-RADS alone or to PSA alone, not to **PSAD + PI-RADS** or to a validated MRI risk calculator. Schrader 2024 and Cassiman 2026 are exceptions.
3. **Calibration and DCA** were reported in a minority. Deniffel 2020 shows that an uncalibrated CNN can produce **net harm** in DCA.
4. **Gland volume alone as an explicit comparator arm** is rare. Hectors 2021 (volume AUC 0.62) and Gan 2022 are among the few.
5. **External drop.** Roest 2025 (C-index 0.68 → 0.56) and the calculator validations (§4) show transport loss for both AI and clinical models.

## 4. Multimodal / MRI-based clinical risk models (non-AI comparators)

| Model | Development | External validation (author-reported) | Source |
|---|---|---|---|
| **Van Leeuwen** (St Vincent's, Sydney; mpMRI PI-RADS + clinical) | Variable model AUC 0.80 → with mpMRI 0.88 (p<0.001); 28% biopsies avoided, 2.6% sPCa missed | Patel 2024: AUC 0.90 (EU), 0.83 (NA), **poorly calibrated in all 3 cohorts**. Doan 2021 (transperineal): AUC 0.81. Lee 2021: greatest net benefit | van Leeuwen 2017, BJU Int 120:774, PMID 28207981, doi:10.1111/bju.13814 (ABS) |
| **Rotterdam MRI-ERSPC-RC3/4 (RPCRC-MRI)** | AUC for high-grade disease 0.84 (RC3) and 0.85 (RC4) vs 0.76/0.74 without MRI; 36% biopsies saved at ≥10% | Patel 2024: 0.90 EU / 0.83 NA, better calibration. Püllen 2020: AUC 0.82, best intercept. Palsdottir 2023 (Swedish screening, *non-MRI RPCRC*): underestimated risk, negative net benefit | Alberts 2019, Eur Urol 75:310, PMID 30082150, doi:10.1016/j.eururo.2018.07.031 (ABS) |
| **Mehralivand (NCI)** | External AUC 64% → 84% vs baseline model | Taborek 2026 (4,168 men, Canada): MRI-based calculators AUROC 0.78–0.80 vs 0.80–0.89 originally; PBCG (no MRI) 0.67. Lee 2021: good calibration | Mehralivand 2018, JAMA Oncol 4:678, PMID 29470570, doi:10.1001/jamaoncol.2017.5667 (ABS) |
| **Radtke (Heidelberg RM)** | AUC 0.86 in Heidelberg and UCLH. Overestimated risk at UCLH and needed prevalence adjustment | Grießner 2026: Radtke overpredicted (O:E 0.727) and Alberts underpredicted (O:E 1.944); discrimination not different | Radtke 2019, PLoS One, PMID 31450235, doi:10.1371/journal.pone.0221350; Grießner 2026, J Clin Med, PMID 42941658, doi:10.3390/jcm15208146 (ABS) |
| **PLUM, UCLA-Cornell** | — | Patel 2024: PLUM AUC 0.90 / 0.85 / 0.82; UCLA-Cornell 0.90 / 0.83 / 0.83. All models underestimated risk in the PHI cohort | Patel 2024, JAMA Netw Open, PMID 38451522, doi:10.1001/jamanetworkopen.2024.1516 (ABS) |
| **Kinnaird (UCLA), Patel, Wang (Stanford), Peters** | (Development papers not retrieved; Kinnaird citation lookup failed) | Taborek 2026: Kinnaird, Patel and Peters had the best calibration and net benefit; performance consistent across transrectal and transperineal biopsy | Taborek 2026, Eur Urol Focus, PMID 42763233, doi:10.1016/j.euf.2026.06.027 (ABS) |
| **Multi-model comparisons** | — | Lee 2021, Urol Oncol, PMID 33775528, doi:10.1016/j.urolonc.2021.03.003: AUC 0.75–0.86; most beat PI-RADS alone; all models recalibrated | (ABS) |
| | — | Doan 2021, BJU Int, PMID 34374190, doi:10.1111/bju.15554: ERSPC-RC3/4 0.79, van Leeuwen 0.81, PBCG 0.68, **PSA alone 0.58** | (ABS) |
| | — | Püllen 2020, BJU Int, PMID 31758738, doi:10.1111/bju.14958 | (ABS) |
| **AI-augmented RCs** | — | Schrader 2024 (§3b): DL added to or substituted for PI-RADS in published RCs | (ABS) |
| **Systematic review of RCs** | 96 unique RCs; 45 externally validated; 19 combine clinical + MRI; median external AUC 0.63–0.93 | — | Denijs 2024, Prostate Cancer Prostatic Dis, PMID 38830997, doi:10.1038/s41391-024-00852-w (ABS) |
| **EAU Table 5.4** | Post-MRI calculators AUC about 0.82–0.86; miscalibration across prevalence | — | workflow doc [10] |

**Implication for R04:** externally validated MRI-based calculators already reach about 0.78–0.90 AUROC. That is the realistic bar an AI model must clear for incremental value, and few AI studies use them as the comparator. Calibration, not discrimination, is the main failure mode of these calculators across populations.

## 5. Existing reviews and overlap with our central question

**Overlap ratings:**
- **HIGH** = directly addresses AI vs simple/clinical baselines.
- **MEDIUM** = covers one arm (radiomics, calculators, PSAD) with some comparison.
- **LOW** = adjacent.

| Review | Type | Scope relevant to R04 | Overlap |
|---|---|---|---|
| **Shafaie & Movahedi Rad 2026**, *Cancers* 18(23):3728, PMID 43173779, PMC13858152, doi:10.3390/cancers18233728 | Critical narrative review (74 publications; PubMed/Scopus/IEEE/CENTRAL) | Explicitly organised around anatomical measurement/PSAD (25), AI cancer assessment (33) and biopsy pathways (16). States its aim as making "the incremental contribution of AI assessable against the MRI–clinical baseline"; says integrated models "provide the clearest test of whether AI adds to an established MRI–clinical assessment" | **HIGH.** The closest existing work. FT-partial (keyword passages read, not the whole text). Narrative, 2 authors from engineering departments, no formal quality appraisal seen |
| Singh et al. (PRAISE-U) 2026, *Eur J Radiol* 202:112930, PMID 42142521, doi:10.1016/j.ejrad.2026.112930 | Rapid scoping review | AI in screening populations; only 2 studies included; AI over-detection | LOW–MEDIUM (setting, not baselines) |
| Al-Khanaty 2025, *Cancers* 18:28, PMID 41514540, doi:10.3390/cancers18010028 | Narrative review | AI for PI-RADS 3; says integration with PSAD "further improve[s] discrimination" | MEDIUM |
| Shrestha 2026, *Abdom Radiol*, PMID 43084072, doi:10.1007/s00261-026-05871-w | Narrative review | PI-RADS 3 management; PSAD as a continuum is "the most validated modifier" | MEDIUM (clinical side) |
| Zhang 2025, *Acad Radiol*, PMID 40541547, doi:10.1016/j.acra.2025.05.062 | SR/MA (12 studies) | Radiomics in PI-RADS 3: pooled csPCa AUC 0.77 (95% CI 0.49–0.92) | MEDIUM |
| Serrano 2025, *Abdom Radiol*, PMID 40172658, doi:10.1007/s00261-025-04914-y | Systematic review (14 studies) | PI-RADS 3 radiomics methods; 9/14 used clinical variables | MEDIUM |
| Antolin 2024, *Cancers*, PMID 39272809, doi:10.3390/cancers16172951 | SR (14 studies) | Radiomics vs PI-RADS: "without significant differences compared to radiologists (PI-RADS) in the few studies" | MEDIUM |
| Zhong 2026, *World J Radiol*, PMID 41937989, doi:10.4329/wjr.v18.i3.116826 | MA (49 studies) | Head-to-head radiomics 0.85 vs PI-RADS 0.71 (**P = 0.07, n.s.**) although the conclusion says "superior". Mean RQS 50.6% | MEDIUM |
| Stanzione 2020, *Eur J Radiol*, PMID 32531722, doi:10.1016/j.ejrad.2020.109095 | SR + RQS (73 studies) | Mean RQS 23%; lacks robustness testing and external validation | MEDIUM (quality) |
| Cavallo 2025 (EuSoMII), *Eur Radiol*, PMID 39739041, doi:10.1007/s00330-024-11299-x | METRICS audit (185 studies) | Mean METRICS 52%; external testing 15.1%; code 4.3%; models 1.6% | MEDIUM (quality) |
| Bleker 2022, *Life*, PMID 35888036, doi:10.3390/life12070946 | SR (multicentre radiomics) | CLAIM + RQS quality | MEDIUM |
| Sushentsev 2022, *Insights Imaging*, PMID 35347462, doi:10.1186/s13244-022-01199-3 | SR (DL vs traditional ML) | Comparable AUC ranges; mean RQS 11/36 | LOW–MEDIUM |
| Castillo T 2020, *Cancers*, PMID 32560558, doi:10.3390/cancers12061606 | SR (27 studies) | Median AUC 0.79; 3 external validations | LOW–MEDIUM |
| Roest 2022, *Life*, PMID 36294928, doi:10.3390/life12101490 | SR (8 studies) | DL vs radiologists | LOW (comparator is the reader, not simple measures) |
| Denijs 2024, *PCAN*, PMID 38830997 | SR (140 articles, 96 RCs) | Risk calculators incl. MRI-based | MEDIUM (clinical arm) |
| Pagniez 2020, *J Urol*, PMID 31967522 | SR/MA | PSAD after negative MRI | MEDIUM (simple arm) |
| Harrison 2026, *BJUI Compass*, PMID 42966989 | SR | 5-ARI effect on MRI and PSAD | LOW |
| Kyle 2026, *Eur J Radiol*, PMID 42858633, doi:10.1016/j.ejrad.2026.113291 | SR (AS radiomics) | No external validation or calibration for progression; median METRICS 32.3% | LOW–MEDIUM |
| Lomer 2025, *Acad Radiol*, PMID 39743477 | SR/MA radiomics for grade group | Pooled AUC 0.84–0.93; heterogeneous | LOW |
| Ponsiglione 2026, *Cancer Imaging*, PMID 42152154 | Narrative (PI-RADS paradigm) | AI and quantitative context | LOW |
| Fujiwara 2026, *Abdom Radiol*, PMID 42400610 | Narrative (AS, PRECISE v2) | PSAD kinetics, radiomic instability, calibration | LOW |
| Bozgo 2024, *Eur Radiol*, PMID 38937295 | Review (AI in AS) | "lacking appropriate benchmarks" | LOW–MEDIUM |

**Bottom line:**
- No **systematic** or **scoping** review was found whose primary question is *incremental value of imaging AI over PSAD/volume/PI-RADS/MRI-calculator baselines, with external validation and calibration*.
- The **Shafaie 2026 critical narrative review** covers much of this conceptual ground. Any R04 would need to differentiate from it, for example by:
  - using systematic methods;
  - requiring a same-patient baseline arm;
  - extracting calibration and DCA;
  - including volume-measurement method as an effect modifier.
- Its full text should be read completely before any decision.

## 6. Gaps (from the evidence above; author-reported findings, our framing)

1. **Weak comparators.** Many AI and radiomics papers benchmark against PI-RADS alone or PSA alone, not against **PSAD + PI-RADS** or an **externally validated MRI-based risk calculator**.
2. **Gland volume alone** is rarely a reported arm, although volume is a strong independent predictor (Gan 2022) and is free once segmentation exists.
3. **Measurement method is an unreported effect modifier.** Volume method (ellipsoid / bullet / segmentation / AI) changes PSAD and its AUC (Han 2026, Colvin 2021, Stanzione 2021). Few AI-vs-PSAD papers state how volume was measured.
4. **Calibration and DCA** are rarely reported for AI arms. Uncalibrated DL can cause net harm (Deniffel 2020). Calculators lose calibration across populations (Patel 2024, Grießner 2026, Taborek 2026).
5. **Transportability.** Large external drops have been shown (Roest 2025: C-index 0.68 → 0.56). Cross-vendor ADC bias (Møller 2023) and radiomic instability (Zhang 2025) limit the quantitative arms.
6. **Endpoint heterogeneity.** Many endpoints are used: any PCa vs csPCa (ISUP ≥2), BPH vs PCa, lesion-level vs patient-level, and PI-RADS-3-only subgroups. Hiremath 2021 included only patients with cancer. This blocks pooling.
7. **Reference standard.** The reference standard is mostly biopsy, and MRI-negative men are often not biopsied (verification bias). Prospective evidence comes mainly from reader studies, not decision-impact trials.
8. **TZ-PSAD and other derived measures** show statistically significant but small AUC gains (+0.02–0.03) in large cohorts (Kuanar 2024). Their clinical relevance is untested prospectively.
9. **Quality.** Radiomics reporting quality is low: RQS mean 23% (2020), METRICS 52% with external testing 15% (2025). Code and model availability is very low.

## 7. Unverified, inaccessible or not-done list

| Item | Status | Reason / next step |
|---|---|---|
| Full texts of all §3 studies | Abstract-level only (ABS) | Table numbers (arm AUCs missing from abstracts, e.g. Schrader, Zheng, Chen; calibration details) need full-text extraction |
| Shafaie 2026 full text | **FT (read in full, 2026-12-25)**. 74 publications (25 measurement/PSAD, 33 AI assessment, 16 biopsy pathways); per-study comparator and reference-standard columns; no formal risk-of-bias grading or pooling | Reuse its Table 2/Table 4 study lists rather than duplicating them. Broad R04 is **substantially covered**; only a formally appraised three-arm, same-patient tally remains |
| Yilmaz 2025 (AI tumour volume underestimation) | Seen only as cited in Shafaie 2026 | Retrieve the primary paper |
| Hectors 2021 sample size (n=240) | From a web-search summary; abstract excerpt did not show n | Confirm in the abstract or full text |
| Kinnaird (UCLA) RC, Wang (Stanford) RC, PBCG-MRI development papers | Not retrieved (citation lookup failed) | Look up by DOI |
| "SPCG" in the brief | Not a real model: a labelling error in the brief written by the coding agent. Resolved; no action needed | — |
| PI-CAI analyses of clinical variables / PSAD vs AI | None found in PubMed (zero hits) | Check the PI-CAI papers or grand-challenge reports directly |
| Schoots 2021 primary meta-analysis, EAU/AUA text | Taken from the workflow doc (already verified there) | — |
| arXiv / medRxiv / Google Scholar | **Not systematically searched** (PubMed MCP only + 1 general web search) | Needed before any "no prior review" claim. Scholar-style search for "incremental value" AND "PSA density" AND "deep learning" |
| Embase / Scopus / Web of Science | Not available | Required for a formal systematic or scoping review |
| Lesion-size inter-reader reproducibility beyond 2 studies | Thin | Targeted search |
| Gan 2022 PSAD AUC CI | Abstract excerpt truncated | Full text |
| Web-search-only items (Twilt 2025 reader study; "AI in prostate MRI: task-based review" PMC12710269; MDPI *Life* "Beyond PSA") | Not verified | Do not cite until verified |

## 8. Honest opinion: standalone review or a section?

**Recommendation: do not run R04 as a standalone broad review. Run it as either (a) a focused, systematic "incremental value" section or sub-study inside R03 (clinical reliability), or (b) a narrowly scoped standalone systematic review only if the lead accepts a strict design.**

Reasons:

1. **The broad topic is crowded.** Volume methods, PSAD, ADC repeatability, radiomics quality (RQS/METRICS), PI-RADS 3 radiomics, MRI risk calculators and AI-vs-radiologist each already have systematic reviews (§5). A broad "beyond PI-RADS quantitative imaging" review would mostly re-summarise them.
2. **The narrow question is under-served but already partly claimed.** "Does AI add value over PSAD/volume/PI-RADS/calculators on the same patients, externally, with calibration?" has no systematic review that we found. However, the Shafaie 2026 narrative review explicitly frames AI's incremental contribution against the MRI–clinical baseline, so the differentiation would have to be methodological (systematic search, comparator-arm extraction, calibration and DCA, volume-method effect modification).
3. **The eligible evidence base is small.** Same-patient, three-arm (AI / simple / combined), externally validated studies with a formal Δ-test number roughly 5–8 in this search: Roest 2024, Hiremath 2021, Du 2026, Cassiman 2026, Krauss 2024 (multisite), Chen 2026, Zheng 2025, Belue 2025. Endpoints and comparators are heterogeneous, so meta-analysis is unlikely to be feasible. A scoping or evidence-map format fits better.
4. **It is conceptually part of reliability.** The core issues are comparator choice, calibration, net benefit and transport loss. These are R03 themes. The measurement-method and reproducibility material (volume method, ADC vendor bias, radiomic instability) fits naturally as an R03 subsection on "quantitative inputs and their reliability". Dataset-specific issues (how volume and PSA are recorded in PI-CAI and other public sets, missing PSAD, mask provenance) belong in R02.
5. **Our own motivation fits R03.** Our PI-CAI→UCLA observation (volume alone ≥ CNN externally) is a reliability and baseline finding. It motivates R03's "simple comparator" requirement; it is not literature evidence.

If the lead still wants a standalone R04, the minimum defensible design would be:
- a registered scoping review restricted to studies reporting all three arms on the same patients;
- extraction of the baseline type (PSAD, volume, PI-RADS, calculator), volume method, external validation, calibration, DCA and Δ-test;
- a full read of Shafaie 2026 first, to confirm the differentiation;
- additional databases (Embase/Scopus) plus preprint servers.
