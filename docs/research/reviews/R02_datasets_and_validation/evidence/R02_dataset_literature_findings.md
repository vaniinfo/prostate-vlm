# R02 literature findings: public prostate MRI datasets, reference standards, leakage, generalizability

**Prepared:** 2026-12-25 (literature side only; for review, not a manuscript).

**Scope boundary.** Dataset facts come from the project registry and were **not re-verified**:
- `docs/DATASET_REGISTRY.md` / `.csv`
- `docs/DATASET_COMPARABILITY.md`
- `docs/UCSF_DATASET_FEASIBILITY.md`
- `docs/evidence/registry_2026-12-25/*`
- `docs/ENCODER_VLM_BENCHMARK_PREPARATION.md` §2
- `docs/PRETRAINED_ENCODER_VERIFICATION.md`

Where the literature disagrees with the registry, see §7.

**What was not done:**
- No datasets or weights were downloaded.
- No patient-level data was opened.
- Every record below was checked against a primary source (PubMed/PMC record, publisher page, arXiv API/HTML, Crossref, or a GitHub README) unless it is marked otherwise.

**Status labels**
- **PEER-REVIEWED**: journal or archival peer-reviewed proceedings.
- **PREPRINT**: arXiv, medRxiv or Research Square with no journal reference.
- **INACCESSIBLE**: full text or page could not be read.
- **GREY**: README, data portal or challenge page.

**Verification levels**
- **V-FT**: full text read, or grepped, from PMC or arXiv HTML.
- **V-AB**: abstract and metadata read from PubMed, arXiv API or Crossref.
- **V-META**: metadata only (Crossref or PubMed).
- **V-REG**: verified earlier in the project registry or R01 inventory; not re-read here.
- **S-ONLY**: seen only in a search-engine summary. **Not verified. Do not cite.**

---

## 1. Search log

All searches were run on 2026-12-25. PubMed searches used the PubMed MCP `search_articles` (relevance sort), plus E-utilities esummary/efetch to read records. arXiv searches used the export API. "Screened" = titles and metadata read; relevant records then read at abstract or full-text level.

| # | Source | Query (exact) | Filters | Hits | Screened |
|---|---|---|---|---|---|
| P1 | PubMed | `Artificial intelligence for prostate MRI: open datasets, available applications, and grand challenges` | – | 1 | 1 |
| P2 | PubMed | `prostate MRI (public OR open) datasets review artificial intelligence` | 2019– | 25 | 25 |
| P3 | PubMed | `prostate MRI deep learning external validation systematic review` | 2019– | 14 | 14 |
| P4 | PubMed | `prostate MRI artificial intelligence reference standard (biopsy OR prostatectomy) verification bias` | 2019– | 0 | – |
| P5 | PubMed | `data leakage deep learning medical imaging patient-level split` | 2019– | 19 | 19 (mostly off-topic) |
| P6 | PubMed | `(data leakage[Title/Abstract]) AND (MRI OR "medical imaging" OR radiology) AND (inflation OR overestimation)` | – | 14 | 14 |
| P7 | PubMed | `PI-CAI prostate` | – | 49 | 40 |
| P8 | PubMed | `prostate MRI clinically significant cancer definition artificial intelligence label noise OR "reference standard"` | 2019– | 16,266 (the OR bound loosely; too broad) | top 30 |
| P9 | PubMed | `(Yagis E[Author] AND leakage) OR (Tampu IE[Author] AND leakage) OR (Kapoor S[Author] AND Narayanan A[Author]) OR (Roberts M[Author] AND "common pitfalls"[Title])` | – | 8 | 8 |
| P10 | PubMed | `(Yu AC[Author] AND Eng J[Author] AND external validation) OR (Kim DW[Author] AND "design characteristics"[Title]) OR (Penzkofer T[Author] AND ESUR ESUI)` | – | 3 | 3 |
| P11 | PubMed | `(CLAIM 2024 update[Title]) OR (TRIPOD+AI[Title]) OR (METRIC framework data quality[Title]) OR ("FAIR Guiding Principles"[Title]) OR ("Cancer Imaging Archive"[Title] AND Clark K[Author]) OR ("Imaging Data Commons"[Title] AND Fedorov A[Author])` | – | 67 | 20 |
| P12 | PubMed | `(METRIC-framework[Title]) OR (STARD-AI[Title]) OR ("Common pitfalls and recommendations"[Title] AND COVID-19) OR ("shortcut learning"[Title] AND radiograph) OR (Oakden-Rayner L[Author] AND "hidden stratification"[Title])` | – | 23 | 20 |
| P13 | PubMed | `(foundation model OR vision-language) AND (contamination OR "pretraining data" OR "training data overlap") AND (medical imaging OR radiology) AND (evaluation OR benchmark)` | 2022– | 167 | 25 (none relevant; PubMed is not the right index) |
| P14 | PubMed | `prostate MRI (vendor OR scanner OR multicenter) domain shift deep learning generalization` | 2019– | 4 | 4 |
| P15 | PubMed | `(prostate[Title]) AND (dataset[Title] OR datasets[Title]) AND (review[Publication Type] OR survey[Title] OR scoping[Title])` | 2019– | 8 | 8 |
| P16 | PubMed | `prostate MRI (PROSTATEx OR "PI-CAI" OR PROMISE12 OR Prostate158) public datasets deep learning review` | 2021– | 3 | 3 |
| P17 | PubMed | `prostate MRI (report generation OR vision-language OR "image-text") deep learning` | 2022– | 95 | 30 |
| P18 | PubMed | `Pooch E[Author] prostate` | – | 6 | 6 |
| P19 | PubMed | `prostate cancer deep learning MRI (b-value OR "endorectal coil" OR "field strength" OR "scanner manufacturer") performance external` | 2020– | 8 | 8 |
| P20 | PubMed | `prostate MRI artificial intelligence (spectrum bias OR "verification bias" OR "partial verification" OR "imperfect reference standard")` | – | 4 | 4 |
| P21 | PubMed | `MRI-negative men without biopsy follow-up clinically significant prostate cancer missed (negative predictive value) long-term` | 2020– | 0 | – |
| A1 | arXiv API | `abs:prostate AND abs:MRI AND abs:"foundation model"` | – | 14 | 14 |
| A2 | arXiv API | `abs:contamination AND abs:"foundation model" AND (abs:medical OR abs:radiology)` | – | 2 | 2 |
| A3 | arXiv API | `abs:prostate AND abs:MRI AND (abs:leakage OR abs:overlap) AND abs:dataset` | – | 1 | 1 |
| A4 | arXiv API | `ti:"Copycats" AND ti:"medical imaging dataset"`; `au:Jimenez-Sanchez AND abs:dataset` | – | 1; 19 | 1; 19 |
| W1 | Web search | `medical imaging foundation model pretraining data overlap downstream benchmark contamination evaluation arXiv` | – | 9 links | 9 |
| W2 | Web search | `review public prostate MRI datasets segmentation detection 2023 2024 survey open-access datasets overlap` | – | 10 | 10 |
| W3 | Web search | `prostate MRI paired radiology reports dataset lack public image-text vision-language` | – | 10 | 10 |
| W4 | Web search | `"prostate" MRI "public datasets" review deep learning 2025 table PROSTATEx PI-CAI Prostate158 "Prostate-MRI-US-Biopsy"` | – | 10 | 10 |
| W5 | Web search | `PI-CAI PROSTATEx overlap duplicate cases training test leakage prostate MRI deep learning studies` | – | 9 | 9 |
| W6 | Web search | `PI-CAI synthetic radiology report template text prostate MRI vision-language model generated reports arXiv` | – | 9 | 9 |
| W7 | Web search | `CHAIMELEON open challenge prostate cancer MRI dataset 2024 clinical data` | – | 10 | 10 |
| W8 | Web search | `new public prostate MRI dataset released 2024 2025 2026 TCIA OR Zenodo biparametric biopsy annotations "Scientific Data"` | – | 9 | 9 |

**Direct checks:**
- Europe PMC/NCBI full-text XML: PMC9339427, PMC11587881, PMC12183671, PMC13886139, PMC8589789, PMC10873125, PMC11500357.
- arXiv HTML: 2311.11647, 2603.14271, 2606.10066.
- picai_labels README (raw GitHub).
- Zenodo API record 11401851.
- Crossref for 8 DOIs.
- pi-cai.grand-challenge.org/DATA and chaimeleon.grand-challenge.org returned **HTTP 403** (INACCESSIBLE).

**Not searched:** Embase, Scopus, Web of Science, IEEE Xplore and Google Scholar directly. A formal scoping review must add these (see §8).

---

## 2. Anchor review: extraction

**Citation.** Sunoqrot MRS, Saha A, Hosseinzadeh M, Elschot M, Huisman H. *Artificial intelligence for prostate MRI: open datasets, available applications, and grand challenges.* Eur Radiol Exp. 2022;6(1):35.
- Identifiers: doi:10.1186/s41747-022-00288-8; PMID 35909214; PMC9339427.
- Dates: received 8 Mar 2022, accepted 9 May 2022, published 1 Aug 2022.
- Licence: CC BY 4.0.
- Article type: **narrative review**, part of the thematic series "AI tools for prostate MRI and PET/CT".
- Status: PEER-REVIEWED. Verification: **V-FT** (full text read; Tables 1 and 2 extracted).
- The author list and every detail in the brief were confirmed from the PubMed record and the full text.
- Funding includes EU H2020 ProCAncer-I. H. Huisman declares research support from Siemens Healthineers.

**Method (as reported).** Datasets "were found by the authors through their collaborative role in this research field". The list was "updated with additional internet searches (i.e., The Cancer Imaging Archive, Zenodo, XNAT, GitHub, and grand-challenge.org)". There is **no systematic search strategy**, and licences were **not reported**.

### 2.1 Datasets listed (Table 1, as reported in 2022; 17 datasets)

| # | Dataset (as named) | Source | Sequences | Size (as reported) | Years | Field / coil | Clinical variables | Purpose |
|---|---|---|---|---|---|---|---|---|
| 1 | PROSTATE-MRI | NCI | T2W (3-plane), DWI, T1W, DCE | 26 MRI + 26 pathology images | 2008–10 | 3 T Philips Achieva, endorectal | Gleason (26) | classification |
| 2 | Prostate Fused-MRI-Pathology | CWRU/WRUHC, HUP | T2W, DWI, T1W, DCE | 28 MRI; 16 pathology | 2009–11 | 3 T Siemens Verio, endorectal | not reported | classification |
| 3 | Prostate-3T | RUMC | axial T2W | 64 MRI; 15 SV/NVB segs | 2003–05 | 3 T Siemens Trio, surface | not reported | detection |
| 4 | I2CVB ("ICCVB") | not reported | T2W, DWI, DCE, ADC | 12 | n.r. | 1.5 T GE (7) / 3 T Siemens (5) | not reported | detection |
| 5 | TCGA-PRAD | UPMC, WHSL, LHMC | T2W, DWI, T1W, DCE, ADC (+CT, PET) | 10 MRI | n.r. | 1.5 T GE, endorectal | PSA, Gleason, TNM (14) | classification/detection |
| 6 | PROSTATE-DIAGNOSIS | BMC | T2W, DWI, T1W, DCE | 92 MRI; few segs | 2008–10 | 1.5 T Philips, endorectal | **Full reports: MRI (54), biopsy (43), specimen (25), treatment (52)** | classification/detection |
| 7 | Prostate-MRI-US-Biopsy | UCLA | axial T2W + ultrasound (v1) | 842 MRI; 1,151 US; 1,150 segs | 2004–11 (as printed) | mostly 3 T Siemens; GE/Philips minority | PI-RADS (840), PSA (1,146), Gleason (196), volume (1,150) | classification/detection |
| 8 | QIN PROSTATE | BWH | T2W, DWI, T1W, DCE, ADC | 22 | n.r. | 3 T GE, endorectal | n.r. | |
| 9 | QIN-PROSTATE-Repeatability | BWH | T2W, DWI, DCE, ADC | 15 (+ segs) | 2013–15 | 3 T GE, endorectal | n.r. | repeatability |
| 10 | SPIE-AAPM-NCI PROSTATEx | RUMC | T2W, DWI, DCE, ADC, PDW, Ktrans | 346 | 2012 | 3 T Siemens Trio/Skyra, surface | lesion location (344), sig/insig (204), GGG (99) | classification/detection |
| 11 | NCI-ISBI 2013 | BMC, RUMC | axial T2W | 80 (zonal segs) | 2003–10 | 1.5 T (40) / 3 T (40) | n.r. | zonal segmentation |
| 12 | PROMISE12 | HUH, BIDMC, UCL, RUMC | axial T2W | 80; 50 gland segs | n.r. | 1.5/3 T; GE, Siemens | n.r. | gland segmentation |
| 13 | MSD (Task05) | RUMC | T2W, ADC | 48; 32 zonal segs | n.r. | 3 T | n.r. | zonal segmentation |
| 14 | QUBIQ21 | n.r. | T2W (single slice) | 55 (327 masks) | n.r. | n.r., endorectal | n.r. | segmentation uncertainty |
| 15 | NCIGT-PROSTATE | BWH | T2W | 10 | n.r. | 3 T GE, endorectal | n.r. | gland segmentation |
| 16 | PI-CAI | RUMC, UMCG, ZGT | T2W, DWI, ADC | 1,500 MRI; 1,295 lesion segs | 2012–21 | **1.5 T (82) / 3 T (1,418)**; Siemens 1,221, Philips 279 | age, PSA (1,460), PSAD (1,047), Gleason (1,001), volume (1,473) | classification/detection |
| 17 | Prostate158 | Charité | T2W, DWI, ADC | 139 (train); zonal + 83 lesion segs | n.r. | 3 T | n.r. | zonal seg, detection |

**Aggregate figures (author-reported).**
- 3,369 cases "including some overlapping cases", acquired 2003–2021 in Europe/USA.
- Field strength: 3 T in 3,018 (89.6%), 1.5 T in 296.
- Coil: endorectal in 346 (10.3%).
- Use: 412 for segmentation and 3,096 for detection/classification.
- Annotations: lesion delineations in 2,240 cases; whole-mount histopathology in 56.
- PSA available for 2,620 cases.
- Total size about 253 GB.
- Vendors: Siemens 2,571, Philips 446, GE 110.
- Formats: DICOM 1,547, MHA 1,580, NIfTI 242.

### 2.2 Challenges and platforms covered
- **Anatomy segmentation:** NCI-ISBI 2013, PROMISE12, MSD, QUBIQ21, Prostate158.
- **csPCa detection/diagnosis:** PROSTATEx (launched 2014; more than 1,765 entries; maximum AUC 0.95 on the leaderboard), Prostate158 and PI-CAI.
- PI-CAI as described in 2022:
  - about 9,000 training cases (1,500 public), about 100 tuning and about 1,000 testing;
  - hidden test positives are histopathology GG > 1; negatives are histopathology GG < 2 or follow-up;
  - a reader study of 63 radiologists (42 centres, 18 countries).
- Platforms: NVIDIA Clara, Grand-Challenge Algorithms, FeTS.
- Upcoming data sources: ProCAncer-I (more than 17,000 cases planned), Optima, and federated learning (Flower, FedML, PySyft).

### 2.3 Applications (Table 2: 11 vendors, as reported)
- Quibim (QP-Prostate; FDA class II / CE IIa)
- Quantib (Quantib-Prostate; II / IIb)
- JLK (JPC-01K; CE I)
- Siemens Healthineers (Prostate MR syngo.via / AI-Rad Companion; II / IIb)
- Lucida (Prostate Intelligence; CE I)
- Cortechs.ai (OnQ Prostate; FDA II)
- Elekta (ABAS)
- Mirada (DLCExpert)
- MIM (Maestro)
- Philips (MRCAT Prostate + Auto-Contouring)
- GE (PROView DL)

Only one vendor (Siemens) had a prototype shown to improve accuracy and reduce reader variability. "Peer-reviewed evidence of effectiveness is mostly lacking".

### 2.4 Stated issues, conclusions and gaps (author statements)
- **Reference standard quality "is disputable".** Datasets mix fusion biopsy, in-bore biopsy and prostatectomy, or the standard is unclear. Anatomy labels rely on one or a few readers. Annotations and data characteristics "are often ill-defined"; users should contact providers about "patient distribution, follow-up status".
- **Overlap.** "NCI-ISBI 2013 combined 40 cases from Prostate-3T and 40 from PROSTATE-DIAGNOSIS". "The entire PROSTATEx and Prostate-3T datasets are included in the PI-CAI dataset" (see §7, conflict C2). Combining datasets may "lead to false assumptions of data size".
- **Ethics and anonymisation.** IRB status was not found for I2CVB, Prostate158 and QUBIQ21. There is a trade-off between DICOM anonymisation and scientific metadata.
- **Inclusion criteria** were "ambiguous for most datasets", which raises bias questions.
- **Conclusions.**
  - Public datasets are "relatively small and vary in quality of the reference standard".
  - More challenges are needed for independent validation, plus large multi-institutional well-curated public datasets.
  - AI should be explored beyond detection: follow-up, prognosis, interventions and focal therapy.
  - The review admits it "will become outdated in a relatively short period of time".
- **Not covered (gap relevant to R02):**
  - radiology report text;
  - foundation-model pretraining overlap;
  - negative-case definitions;
  - repeated examinations;
  - licences and access terms;
  - patient-level split leakage;
  - a systematic search method.

---

## 3. Other surveys, catalogues and dataset papers (2019–2026)

The columns are the R02 dimensions: **RefStd** = discusses reference standards; **Neg** = negative-case definition; **Ovl** = overlap/duplication; **PT** = pretraining contamination; **Rep** = radiology report availability. Y = yes, P = partial, N = no.

| Record | DOI / ID | Status | Ver. | Datasets covered | RefStd | Neg | Ovl | PT | Rep |
|---|---|---|---|---|---|---|---|---|---|
| Hulsen T. An overview of publicly available patient-centered prostate cancer datasets. Transl Androl Urol 2019 | 10.21037/tau.2019.03.01 (PMID 31143673) | PEER-REVIEWED | V-AB | Clinical, genomic and imaging PCa datasets (pre-PI-CAI) | N (abstract) | N | N | N | N |
| Sunoqrot et al. 2022 (anchor) | 10.1186/s41747-022-00288-8 | PEER-REVIEWED | V-FT | 17 MRI sets (§2) | Y | P (PI-CAI only) | Y | N | P (PROSTATE-DIAGNOSIS reports listed) |
| Dishner KA et al. A Survey of Publicly Available MRI Datasets for Potential Use in AI Research. J Magn Reson Imaging 2024 | 10.1002/jmri.29101 (PMID 37888298; PMC10873125) | PEER-REVIEWED | V-FT (prostate table) | 110 MRI datasets; **Table 8: 13 prostate datasets, "3,787 subjects"**. This total adds PI-CAI (1,500) and PROSTATEx (346) separately even though one contains the other | N | N | P (overlap noted only for brain sets, not prostate) | N | P (PROSTATE-DIAGNOSIS "detailed pathology report") |
| Adams LC et al. Prostate158. Comput Biol Med 2022; and Data in Brief 2022 | 10.1016/j.compbiomed.2022.105817; 10.1016/j.dib.2022.108739 (PMID 36426089) | PEER-REVIEWED | V-REG; DiB V-META | Prostate158 dataset paper | Y (biopsy/surgery) | P | N | N | N |
| Saha A et al. PI-CAI. Lancet Oncol 2024;25(7) | 10.1016/S1470-2045(24)00220-1 (PMID 38876123; PMC11587881) | PEER-REVIEWED | V-FT | PI-CAI 10,207 exams / 9,129 patients; 4 centres (NL, NO) | Y | Y | P (public set contents) | N | N |
| picai_labels README (DIAGNijmegen) | github.com/DIAGNijmegen/picai_labels | GREY | V-FT (README) | PI-CAI public labels | Y | Y | **Y**: "includes 328 cases from the ProstateX challenge … we strongly recommend using this dataset exclusively, and not in addition to the ProstateX dataset" | N | N |
| Murugesan GK et al. AI-Generated Annotations Dataset for Diverse Cancer Radiology Collections in NCI IDC. Sci Data 2024 | 10.1038/s41597-024-03977-8 (PMID 39443503; PMC11500357; arXiv 2310.14897) | PEER-REVIEWED | V-FT | 11 IDC collections incl. ProstateX, PI-CAI, Prostate158, ISBI-2013, QIN, PROMISE12, MSD | N | N | **Y**: "All ProstateX scans including the same patient were removed from the PI-CAI dataset (N = 1500) to ensure no data leakage", leaving **1,172** PI-CAI cases | N | N |
| Antonelli M et al. Medical Segmentation Decathlon. Nat Commun 2022 | 10.1038/s41467-022-30695-9 | PEER-REVIEWED | V-REG | MSD Task05 | N | N | N | N | N |
| Armato SG et al. PROSTATEx challenges. J Med Imaging 2018 | 10.1117/1.JMI.5.4.044501 | PEER-REVIEWED | V-REG | PROSTATEx | Y (MR-guided biopsy) | P | N | N | N |
| Tibrewala R et al. fastMRI Prostate. Sci Data 2024 | 10.1038/s41597-024-03252-w | PEER-REVIEWED | V-REG | fastMRI prostate | P (PI-RADS only) | N | N | N | N |
| Rogowski V et al. LUND-PROBE. Sci Data 2025 | 10.1038/s41597-025-04954-5 (PMID 40216786; arXiv 2502.04493) | PEER-REVIEWED | V-AB | RT dataset, 432 (+35) | N | N | N | N | N |
| Gunraj H, Tai CA, Wong A. Cancer-Net PCa-Data. arXiv 2311.11647 (2023) | arXiv 2311.11647 | PREPRINT | V-FT (HTML methods) | 200 synthetic CDI volumes **derived from PROSTATEx** (Radboudumc), masks from PROSTATEx_masks; hosted on Kaggle | P | N | N (overlap not discussed) | N | N |
| Olawuyi, Viriri. Deep Learning Techniques for Prostate Cancer Analysis and Detection: Survey of the State of the Art. J Imaging 2025;11(8):254 | 10.3390/jimaging11080254 | PEER-REVIEWED | V-META (content S-ONLY) | dataset table (search summary) | ? | ? | ? | ? | ? |
| Sumathi, Pradeepa. Recent advances in multimodal DL and ML fusion for prostate cancer classification. Front Artif Intell 2026 | 10.3389/frai.2026.1964445 | PEER-REVIEWED | V-META (content S-ONLY) | dataset table; the search summary says it lists Prostate-MRI-US-Biopsy as "76 patients", which would be an error. **Unverified** | ? | ? | ? | ? | ? |
| Alzate-Grisales JA et al. Multimodal AI for Prostate Cancer Diagnosis and Risk Stratification: Scoping Review. J Med Internet Res 2026 | 10.2196/105912 (PMID 43109398; PMC13814363) | PEER-REVIEWED | V-AB | 26 multimodal studies 2021–2025; charts validation and reproducibility | ? | ? | ? | N (abstract) | ? |
| Fassia MK et al. DL Prostate MRI Segmentation Accuracy and Robustness: A Systematic Review. Radiol AI 2024 | 10.1148/ryai.230138 (PMID 38568094) | PEER-REVIEWED | V-AB | 48 segmentation studies; vendor sub-analysis | N | N | N | N | N |
| Belue MJ et al. Low Rate of Adherence to CLAIM among prostate MRI AI algorithms. JACR 2023 | 10.1016/j.jacr.2022.05.022 (PMID 35922018) | PEER-REVIEWED | V-AB | 53 studies; extracted "public data set utilization" and "definition of gold standard" | Y | N | N | N | N |
| Dataset papers in the registry (TCIA collections, UCSF ProstateMR, BIMCV-Prostate Sci Rep 2026 doi:10.1038/s41598-026-42214-7, MedRationale ICML 2025, SCARLET-1 Radiology 2026) | see registry | mixed | V-REG | – | – | – | – | – | – |

**Finding.** Only one prostate-specific dataset survey was found: the anchor (2022). Dishner 2024 is MRI-wide and adds up overlapping prostate sets. None of these records addresses:
- negative-case definitions across datasets;
- repeated examinations;
- foundation-model pretraining exposure;
- the near-absence of genuine reports.

Within the databases searched, this is the gap R02 would fill. The novelty claim should still wait for Embase, Scopus and Scholar searches.

---

## 4. Theme findings (author-reported; verified sources only)

### 3a. Reference standards, verification bias and negative definitions

| Record | Status / Ver. | Key author-reported points |
|---|---|---|
| Turkbey B et al. *Requirements for AI Development and Reporting for MRI Prostate Cancer Detection in Biopsy-Naive Men: PI-RADS Steering Committee, Version 1.0.* Radiology 2025;315(1):e240140. doi:10.1148/radiol.240140 (PMID 40232134; PMC12183671) | PEER-REVIEWED, V-FT | See the four points below this table |
| Saha A et al. PI-CAI, Lancet Oncol 2024 (above) | PEER-REVIEWED, V-FT | See the PI-CAI points below this table |
| picai_labels README | GREY, V-FT | Training cases use "the same reference standard as used for the ProstateX challenge": histologically confirmed ISUP ≥ 2 positives, and histological (ISUP ≤ 1) or MRI (PI-RADS ≤ 2) negatives |
| Cuocolo R et al. (ESUR Prostate MRI WG). *Current status and future directions of AI in prostate cancer detection on MRI.* Eur Radiol 2027 (online 2026). doi:10.1007/s00330-026-12836-6 (PMID 42760428; PMC13886139) | PEER-REVIEWED, V-FT (grepped) | "Modern clinical practice will be subject to verification bias." Ground truth for MRI-positive is MR-targeted biopsy, with prostatectomy for up- or downgrading. For MRI-negative, "ideally … at least 3 years" follow-up by imaging and/or population statistics. Calls for "transparency regarding the ground truth used to train the AI model" |
| Penzkofer T et al. *ESUR/ESUI position paper.* Eur Radiol 2021. doi:10.1007/s00330-021-08021-6 (PMID 33991226; PMC8589789) | PEER-REVIEWED, V-FT (grepped) | High-quality datasets combine imaging, clinical and histopathology data "and ideally follow-up". Lesion-outline "truth" lacks standard procedures. AI is "tuned" to the training prevalence (about 30–50% ISUP 2–5). "Currently available MRI dataset developments exclude multiple patient groups" |
| Pooch EHP et al. *Critical appraisal of AI studies for prostate cancer detection on MRI.* Eur Radiol 2026. doi:10.1007/s00330-026-12915-8 (PMID 42844397) | PEER-REVIEWED, **V-AB only** (full text not accessed) | Six appraisal domains, including reference-standard quality and cohort design (spectrum and pathway bias). "Apparent near-perfect diagnostic accuracy can arise from identifiable study design choices, including spectrum bias, pathway bias, imperfect reference standards, and confounded comparisons." Aligned to the PI-RADS Steering Committee requirements |
| Langkilde F et al. *Evaluation of AI for prostate cancer detection in biparametric-MRI screening population data.* Eur Radiol 2026. doi:10.1007/s00330-025-12198-5 (PMID 41359160) | PEER-REVIEWED, V-AB | A screening (G2 trial) dataset. "To better verify negative cases, 288 men were subject to systematic biopsies regardless of MRI findings, and all men had at least 3 years of follow-up". AUROC 0.83, with lower specificity than radiologists at matched sensitivity. This is a design example of reduced partial verification |
| Giganti F et al. *AI-powered prostate cancer detection: a multi-centre, multi-scanner validation study.* Eur Radiol 2025. doi:10.1007/s00330-024-11323-0 (PMID 40016318) | PEER-REVIEWED, V-AB | CE-marked device trained on **PROSTATEx + 5 UK hospitals**. In validation, "patients with a negative MRI who did not undergo biopsy were assumed to be negative (90.4% had PSAD < 0.15)". This is an example of the MRI-negative-as-negative convention, and of a public dataset inside a commercial product's training data |
| Belue MJ et al. JACR 2023 (above) | PEER-REVIEWED, V-AB | CLAIM item 15 (rationale for the reference standard) was unmet in 47% of 53 prostate AI studies. The authors propose new items: "disclosure of public dataset usage" and "ground truth definition in comparison to other referenced works" |
| Chung C et al. *DL classification of significant prostate cancer on MRI: SR and meta-analysis.* Abdom Radiol 2026. doi:10.1007/s00261-026-05639-2 (PMID 42364040) | PEER-REVIEWED, V-AB | Defines csPCa as GG ≥ 2 and extracts reference standards. 7 externally validated studies; pooled patient-level AUC 0.83 [0.80–0.86]. Calls for "shared, large, and diverse datasets" |
| Castillo T JM et al. *Automated classification of significant PCa on MRI: SR.* Cancers 2020. doi:10.3390/cancers12061606 (PMID 32560558) | PEER-REVIEWED, V-AB | 27 studies. "No significant effect of number of included patients, image sequences, or reference standard on the reported performance" |

**Turkbey 2025 (PI-RADS Steering Committee), key points:**
- A negative case requires either a negative systematic biopsy (with the number of cores) or a follow-up MRI with PI-RADS ≤ 2 at **≥ 2 years**, with the interval reported.
- The number of exams excluded for lacking follow-up or pathology must be reported for each PI-RADS category.
- The required data labels include the tissue-sampling method (targeted only, systematic + targeted, systematic, or prostatectomy), scanner manufacturer and field strength, and an expert PI-RADS read (more than 300 cases).
- The committee encourages sharing "a meaningful subset of data publicly, without restrictions on use". It calls the PI-CAI dataset "an excellent model". Source data must be described by number of centres and cases per centre, and data-bias sources must be stated.

**Saha 2024 (PI-CAI), key points:**
- csPCa = GG 2–5. When two biopsy methods disagree, the higher grade wins. Whole-mount pathology overrides biopsy.
- Hidden-test negatives were confirmed by **≥ 3 years follow-up** (median 5 years) through health records and national registries.
- The public and sequestered training sets have **no follow-up confirmation**. Their negatives are "negative MRI (PI-RADS ≤ 2) or negative histopathology (GG ≤ 1)".
- Limitations stated by the authors:
  - "differential verification bias";
  - biopsy guided by the original reads;
  - consecutive and convenience samples mixed;
  - ethnicity not recorded;
  - 93.4% of examinations from one MRI manufacturer.

**Synthesis for R02.** Three negative-definition regimes now coexist in the literature:
1. **MRI-negative without biopsy accepted as negative**: PI-CAI public training labels, PROSTATEx (PI-RADS 2 findings not biopsied, per registry), Giganti 2025.
2. **MRI-negative accepted only with ≥ 2–3 years of follow-up or a systematic biopsy**: the PI-RADS Steering Committee (2 years), the ESUR WG (≥ 3 years ideally), the PI-CAI hidden test (≥ 3 years) and Langkilde 2026.
3. **Biopsied-only cohorts**, where negatives are MRI-positive, biopsy-negative or GG1: UCLA Prostate-MRI-US-Biopsy and UCSF ProstateMR (registry and comparability documents).

None of the dataset surveys compares these regimes across public datasets. The project's comparability document is the first to do this (our own work, §6 in the registry docs).

### 3b. Data leakage, overlap and pretraining contamination

**Patient- and slice-level split leakage (general medical imaging):**

| Record | Status / Ver. | Key finding (author-reported) |
|---|---|---|
| Yagis E et al. *Effect of data leakage in brain MRI classification using 2D CNNs.* Sci Rep 2021. doi:10.1038/s41598-021-01681-w (PMID 34799630) | PEER-REVIEWED, V-AB | Slice-level CV inflated test accuracy by 29–55%. On randomly labelled data it produced about 96% accuracy with a slice-level split, versus 50% with a subject-level split |
| Tampu IE et al. *Inflation of test accuracy due to data leakage … OCT.* Sci Data 2022. doi:10.1038/s41597-022-01618-6 (PMID 36138025) | PEER-REVIEWED, V-AB | Improper splitting inflated MCC by 0.07–0.43 (accuracy by 5–30%) on 3 public datasets |
| Kapoor S, Narayanan A. *Leakage and the reproducibility crisis in ML-based science.* Patterns 2023. doi:10.1016/j.patter.2023.100804 (PMID 37720327) | PEER-REVIEWED, V-META | Cross-domain leakage taxonomy. Companion: REFORMS recommendations, Sci Adv 2024, doi:10.1126/sciadv.adk3452 (PMID 38691601; V-META) |
| Uddin AMN et al. *Data Leakage and Unverified Provenance in Public Brain Tumor MRI Datasets: A Systematic Audit.* J Imaging Inform Med 2026. doi:10.1007/s10278-026-02489-8 (PMID 42977830) | PEER-REVIEWED, V-AB | Audited 7 public datasets (34,525 images). Train–test duplicate leakage was found in 3 of 4 datasets with predefined splits, "including … one documented as overlap-free". For 14 of 16 dataset pairs, 15.6–99.1% of the smaller dataset matched the other. This is the closest methodological analogue for a prostate overlap audit |
| Huang Y et al. *Near-duplicate contamination inflates brain MRI benchmark performance.* Front Med 2026. doi:10.3389/fmed.2026.1955863 (PMID 42923803) | PEER-REVIEWED, V-AB | Controlled contamination raised accuracy by about 0.026 and Dice by about 0.03 across 5 seeds |
| Uçar G et al. *Measuring Data Leakage in the Absence of Patient Identifiers: A Public Kidney CT Benchmark.* J Imaging Inform Med 2026. doi:10.1007/s10278-026-02430-z (PMID 42955168) | PEER-REVIEWED, V-AB | Perceptual-hash grouping recovered acquisition groups. Unseen-group accuracy was 8–12 points lower. This is a method for datasets without patient IDs |
| Jiménez-Sánchez A et al. *Copycats: the many lives of a publicly available medical imaging dataset.* NeurIPS 2024 Datasets & Benchmarks. arXiv 2402.06353 | PEER-REVIEWED (per arXiv comment), V-AB | Datasets re-hosted on Kaggle or Hugging Face show "vague licenses, lack of persistent identifiers and storage, duplicates, and missing metadata". Prostate is relevant: Cancer-Net PCa-Data is on Kaggle, and a PROSTATEx-Seg-Zones mirror exists on Hugging Face (S-ONLY) |

**Prostate-specific overlap evidence:**
- **PI-CAI ⊇ PROSTATEx.** The picai_labels README says 328 cases and recommends not combining the two. Murugesan 2024 corroborates this: removing all PROSTATEx patients left 1,172 of 1,500, which implies 328.
- **The anchor review** states that NCI-ISBI 2013 is 40 Prostate-3T + 40 PROSTATE-DIAGNOSIS cases. It also claims "entire PROSTATEx and Prostate-3T" are inside PI-CAI (Prostate-3T is disputed, §7 C2).
- **PROSTATEx derivatives** carry the same overlap: PROSTATEx-2, PROSTATEx_masks, Seg-HiRes, Seg-Zones, IDC/BAMF annotations, and Cancer-Net PCa-Data (new, §5).
- **Inside a commercial product:** Giganti 2025 trained a CE-marked product on PROSTATEx. Any PI-CAI-based evaluation of that product therefore overlaps its training data.
- **No published audit** was found that counts how many prostate AI studies trained on PI-CAI and "externally" tested on PROSTATEx, or the reverse (searches W5, A3). This is a gap.

**Pretraining contamination of foundation models (general):**

| Record | Status / Ver. | Key finding |
|---|---|---|
| Xu BC, Wu L, Ryu A. *Measuring Pretraining Contamination in Public Medical Vision-Language Benchmarks.* arXiv 2606.10066 v2 (Oct 2026) | PREPRINT, V-FT (HTML grepped) | Tested SLAKE-En, PathVQA, VQA-RAD and OmniMedVQA. 19.8% of SLAKE-En images have an unusually close PMC-OA neighbour under SigLIP-B/16; manual checks show "same modality and view from different patients", i.e. source overlap, not memorisation. Two membership-inference detectors failed a BLIP-2 negative control and are "unreliable" as standalone evidence. Recommends VQA-RAD as the comparatively safer benchmark |
| Phuntsho K et al. *Adaptation of Foundation Models in Medical Image Analysis.* Artif Intell Rev 2026. doi:10.1007/s10462-026-11733-0 (arXiv 2603.14271) | PEER-REVIEWED, V-FT (§6.3 grepped) | §6.3 separates four leakage paths: same patient in development and test; "evaluation content may have entered the FM pretraining corpus"; target-domain data used in adaptation; adaptive overfitting to public benchmarks. "Unresolved overlap should therefore be reported as provenance uncertainty rather than automatically labeled proven contamination." Only 173 of 705 FM-adaptation studies (24.5%) had confirmed independent external validation |

**Prostate foundation models trained on public prostate data.** These are from project verification documents (V-REG), with arXiv abstracts re-read here (V-AB):
- **Triad** (arXiv 2502.14064; PREPRINT): pretraining Table 1 includes PI-CAI (1,476 patients), Prostate-MRI-US-Biopsy (837) and PROSTATEx (346).
- **ProFound** (arXiv 2603.03961; PREPRINT): PI-CAI (1,500) plus "TCIA" (863 patients; collection not named) in SSL pretraining.
- **VoxForge** (arXiv 2611.25309; PREPRINT): pretraining includes Prostate-MRI-US-Biopsy MR. The registry's EXTERNAL_DATASET_VERIFICATION records 3,057 volumes / 842 subjects.
- **ProViCNet** (npj Digit Med 2026, doi:10.1038/s41746-026-02831-y; PEER-REVIEWED): the paper says PI-CAI and UCLA were used for external validation only. The code and checkpoints are ambiguous (registry).
- **PI-CAI-2B / SCARLET-1** (Radiology 2026, doi:10.1148/radiol.262081; PEER-REVIEWED): the training pool includes UCSF and UCLA Medical Center data.
- **Park et al.** (arXiv 2611.04155; PREPRINT): trained on the public UCSF-ProstateMR.
- **EmbeddingProstate** (arXiv 2611.35785; PREPRINT): evaluated on PI-CAI and PROMIS. Its training sites are anonymised (possible UCSF exposure; registry).
- **Khan D et al.** anatomy-guided UMedPT pipeline (arXiv 2505.17971; PREPRINT; V-AB): "developed using 1,500 PI-CAI cases for segmentation and 617 biparametric MRIs … from the CHAIMELEON challenge".

**Finding.** No prostate-specific paper was found that quantifies FM pretraining contamination. The only quantitative medical-VLM audit (2606.10066) is a preprint about VQA benchmarks. Generalist medical VLMs (MedGemma, MedSigLIP) disclose training data only partly (registry §2). R02 can state this as a documented gap, but not as an established finding.

### 3c. Generalizability and external validation

| Record | Status / Ver. | Key finding (author-reported) |
|---|---|---|
| Kim DW et al. Korean J Radiol 2019. doi:10.3348/kjr.2019.0025 (PMID 30799571) | PEER-REVIEWED, V-AB | Of 516 medical-imaging AI studies, only 6% performed external validation, and none combined a diagnostic cohort with multi-institution and prospective design |
| Yu AC, Mohajer B, Eng J. *External Validation of DL Algorithms for Radiologic Diagnosis: SR.* Radiol AI 2022. doi:10.1148/ryai.210064 (PMID 35652114) | PEER-REVIEWED, V-AB | 81% of 86 algorithms dropped on external data; 49% dropped by ≥ 0.05 and 24% by ≥ 0.10. No study characteristic predicted the drop |
| Molière S et al. Eur Urol Oncol 2025. doi:10.1016/j.euo.2024.11.001 (PMID 39547898) | PEER-REVIEWED, V-AB | 25 prostate csPCa DL studies (2020–2023). "Only one-third of studies performed external validation." Heterogeneous datasets |
| Roest C et al. Life (Basel) 2022. doi:10.3390/life12101490 (PMID 36294928) | PEER-REVIEWED, V-AB | 8 studies (7,337 patients). DL sensitivity was lower than radiologists' at PI-RADS ≥ 4. Calls for external validation |
| Chung C et al. 2026 (above) | PEER-REVIEWED, V-AB | Pooled external AUC 0.83 (7 studies) |
| Netzer N et al. Eur Radiol 2023. doi:10.1007/s00330-023-09882-9 (PMID 37507610) | PEER-REVIEWED, V-AB | Same-vendor transfer. AUC 0.80 external vs 0.87 internal (not significant). Cohort C is a subset of public challenge data |
| Johnson PM et al. *External evaluation of an open-source DL model … bpMRI.* Eur Radiol 2026. doi:10.1007/s00330-025-11865-x (PMID 40753327) | PEER-REVIEWED, V-AB | Open-source model on 151 external patients. AUC 0.86 / 0.91 against PI-RADS ≥ 3 / ≥ 4, but **0.78 against histopathology csPCa**. The reference-standard choice changes the apparent performance |
| Giganti F et al. 2025 (above) | PEER-REVIEWED, V-AB | 252-patient validation on 6 machines from 2 vendors; non-inferior to radiologists at a 10% margin |
| Cassiman L et al. Diagn Interv Imaging 2026. doi:10.1016/j.diii.2026.11.006 (PMID 43228651) | PEER-REVIEWED, V-AB | Commercial QP-Prostate on an unselected multi-scanner, multi-vendor cohort (n = 206). Image quality affected specificity; field strength also had a reported effect (abstract truncated) |
| Shea SM et al. Med Phys 2026. doi:10.1002/mp.70614 (PMID 42545169) | PEER-REVIEWED, V-AB | Authors state that of "30+ studies published since the PROSTATEx challenge, no studies tested … true external image data sets … while validating against MR-US fusion biopsy or whole-mount prostatectomy" |
| Alqarni M et al. Phys Med 2025. doi:10.1016/j.ejmp.2025.105188 (PMID 41240504) | PEER-REVIEWED, V-AB | nnU-Net trained on 5 public T2W datasets. Vendor/field-strength shift (ΔDSC 0.33) and acquisition/annotation-protocol shift (ΔDSC 0.20) outweighed shift between datasets |
| Fassia MK et al. Radiol AI 2024 (above) | PEER-REVIEWED, V-AB | Whole-gland DSC is at expert level in 93% of studies. Vendor-specific results come from few studies |
| Saha 2024 PI-CAI limitations (above) | PEER-REVIEWED, V-FT | 93.4% of exams from one vendor; reproducibility elsewhere "not known" |
| Pooch EHP et al. *Semi-supervised learning in prostate MRI tumor detection … external validation.* Eur Radiol 2026. doi:10.1007/s00330-026-12324-x (PMID 41606246; medRxiv 2025.05.13.25327456) | PEER-REVIEWED, V-AB | A fully supervised nnU-Net trained on PI-CAI reached AUC 0.89 internally, **0.68 on PROMIS** (n = 574, newly annotated) and 0.87 on Prostate158. This is a large drop on a template-biopsy-referenced cohort. It is also the source of the 205 new PI-CAI expert annotations (picai_labels, 1 Jul 2025) |
| Bosma JS et al. *SCALE.* Comput Biol Med 2025. doi:10.1016/j.compbiomed.2025.111321 (PMID 41274111) | PEER-REVIEWED, V-AB | 17,896 cases from 24 hospitals in 10 countries annotated automatically from report, biopsy-coordinate or sector priors. Evaluated on 1,561 cases from 19 hospitals (AUROC 0.856) |
| Penzkofer 2021; Cuocolo/ESUR 2027; Turkbey 2025 | PEER-REVIEWED, V-FT | All three call for multi-vendor, multi-centre, prospective validation. ESUR adds local validation and post-market surveillance |

### 3d. Radiology reports in public prostate datasets

**Datasets with genuine report text or report forms.** These are from the project registry (V-REG) and the anchor review:
- **PROSTATE-DIAGNOSIS (TCIA):** MRI report for most subjects, plus biopsy and specimen reports, in XLS. The anchor counts MRI 54, biopsy 43, specimen 25 and treatment 52.
- **PROMIS (NCITA/ReIMAGINE):** 575 MRI report forms (PDF; Likert, not PI-RADS) and TPM forms. Access is by application.
- **QIN-PROSTATE-Repeatability:** structured DICOM SR measurements only (not narrative).

**Datasets with no free-text reports:**
- PI-CAI public, Prostate-MRI-US-Biopsy, UCSF ProstateMR, Prostate158 and PROSTATEx.
- **MedRationale** holds 500 research PI-RADS reports written for that study. They have **not been released** (registry).

| Record | Status / Ver. | Relevance |
|---|---|---|
| Bosma JS et al. *Semisupervised Learning with Report-guided Pseudo Labels …* Radiol AI 2023;5(5). doi:10.1148/ryai.230031 (PMID 37795142) | PEER-REVIEWED, V-AB | Uses institutional diagnostic reports (7,756 exams). Reports are not released. The search summary says the preprint (arXiv 2112.05151) notes most reports "were generated from a template" (**S-ONLY**) |
| Bosma 2025 SCALE (above) | PEER-REVIEWED, V-AB | Location priors "automatically extracted from medical reports"; reports are private |
| Prost-LM. npj Digit Med 2026. doi:10.1038/s41746-026-02670-x | PEER-REVIEWED, V-REG (R01) | Private free-text reports from 7 hospitals; QA built with GPT-4 plus radiologist templates; evaluated on PI-CAI and Prostate158 |
| EmbeddingProstate. arXiv 2611.35785 | PREPRINT, V-REG | Private images and reports; image–report retrieval on private sites |
| MFM-Geom (Olmos JA et al.). ISBI 2026. arXiv 2602.00214 | PEER-REVIEWED (ISBI), V-AB | "bp-MRI and clinical reports". Whether the "clinical reports" are genuine free text or templated clinical variables is **not stated in the abstract**; check the full text |
| CONTEXT-PCa protocol. arXiv 2611.19082 | PREPRINT, V-REG (R01) | LLM extraction from reports paired with the PI-CAI-2B image model |
| Text-only LLM studies on prostate MRI reports (Firoozeh 2026; Kadirli 2026; Lee BJR 2025; Akdal Dolek 2026; Wen 2026; Zhang 2026) | PEER-REVIEWED, V-REG (R01) | These process **radiologist-written reports only**, with no images. All use private institutional reports |

**Statements on the image–text data gap:**
- No prostate-specific peer-reviewed statement was verified. Search W3 found general 3D-MRI statements (arXiv 2607.14581, 2506.18378), but these are **S-ONLY**.
- **Finding:** within the searched literature, every prostate MRI image–report model (Bosma, Prost-LM, EmbeddingProstate, SCALE, CONTEXT-PCa) relies on **private** reports. Public-data VLM work on prostate uses **structured metadata or templated text** (registry: "annotation-derived text in this project"; MedRationale generated rationales).
- A Research Square preprint (rs-11731416) evaluating 9 VLMs on 1,439 PI-CAI cases with PSA and volume was seen only in a search summary (**S-ONLY**).

### 3e. Dataset documentation and reporting standards

| Record | Status / Ver. | R02 relevance |
|---|---|---|
| Gebru T et al. *Datasheets for datasets.* Commun ACM 2021;64(12). doi:10.1145/3458723 | PEER-REVIEWED, V-META | Questions on motivation, composition, collection, uses and maintenance |
| Pushkarna M et al. *Data Cards.* FAccT 2022. doi:10.1145/3531146.3533231 | PEER-REVIEWED, V-META | Structured dataset summaries |
| Rostamzadeh N et al. *Healthsheet.* FAccT 2022. doi:10.1145/3531146.3533239 | PEER-REVIEWED, V-META | Health-specific datasheet |
| Wilkinson MD et al. *FAIR Guiding Principles.* Sci Data 2016. doi:10.1038/sdata.2016.18 (PMID 26978244) | PEER-REVIEWED, V-META | Findable, accessible, interoperable, reusable; persistent identifiers |
| Schwabe D et al. *METRIC-framework …* npj Digit Med 2024. doi:10.1038/s41746-024-01196-4 (PMID 39097662) | PEER-REVIEWED, V-AB | 15 data-quality "awareness dimensions" for medical training data, from 120 records |
| Tejani AS et al. *CLAIM 2024 Update.* Radiol AI 2024. doi:10.1148/ryai.240300 (PMID 38809149) | PEER-REVIEWED, V-META | Imaging-AI reporting checklist (data sources, reference standard, partitions) |
| Collins GS et al. *TRIPOD+AI.* BMJ 2024. doi:10.1136/bmj-2023-078378 (PMID 38626948) | PEER-REVIEWED, V-META | Prediction-model reporting, including data items |
| Sounderajah V et al. *STARD-AI.* Nat Med 2025. doi:10.1038/s41591-025-03953-8 (PMID 40954311; author correction PMID 42443516) | PEER-REVIEWED, V-META | Diagnostic-accuracy reporting for AI: reference standard and verification |
| Clark K et al. *TCIA.* J Digit Imaging 2013. doi:10.1007/s10278-013-9622-7 (PMID 23884657); Prior F et al. *Public cancer radiology collections of TCIA.* Sci Data 2017. doi:10.1038/sdata.2017.124 (PMID 28925987) | PEER-REVIEWED, V-META | Repository practices: DOIs, versioning, licences |
| Fedorov A et al. *NCI Imaging Data Commons.* Cancer Res 2021. doi:10.1158/0008-5472.CAN-21-0950 (PMID 34185678); Radiographics 2023. doi:10.1148/rg.230180 (PMID 37999984) | PEER-REVIEWED, V-META | DICOM-native cloud hosting; derived annotations as separate collections |
| Turkbey 2025 PI-RADS SC requirements (above) | PEER-REVIEWED, V-FT | **Prostate-specific** required data labels (Table 1) and a checklist. This is the best candidate backbone for an R02 "dataset suitability" framework |
| Belue 2023 (above) | PEER-REVIEWED, V-AB | Proposes adding "disclosure of public dataset usage" to CLAIM |
| Jiménez-Sánchez 2024 *Copycats* (above) | PEER-REVIEWED (NeurIPS D&B), V-AB | Documentation failures on community platforms |
| Oakden-Rayner L et al. *Hidden Stratification.* Proc ACM CHIL 2020. doi:10.1145/3368555.3384468 (PMID 33196064) | PEER-REVIEWED, V-META | Subgroup failure; supports per-dataset and per-subgroup reporting |

---

## 5. Changes since 2022

**Basis:** the registry (V-REG) plus the literature verified here.

| Change | Date | Evidence | In anchor? | Note |
|---|---|---|---|---|
| PI-CAI public release (1,500 exams) and challenge results | 2022 release; Lancet Oncol 2024 | Saha 2024 (V-FT) | Yes, announced | Hidden test now with ≥ 3-year follow-up; 62-reader study |
| PI-CAI 205 new expert annotations (all 1,500 human-annotated) | 1 Jul 2025 | picai_labels README; Pooch 2026 Eur Radiol | No | Changes "AI-derived labels" caveats |
| PI-CAI routine lesion PI-RADS released | Jul 2026 | registry | No | Not for AI benchmarking (registry) |
| PI-CAI-2B / SCARLET-1 (multi-continent training incl. UCSF, UCLA) | Radiology 2026 | registry | No | Creates model-exposure overlap with US public datasets |
| Prostate-MRI-US-Biopsy v2 (adds DWI/ADC) | 2023 | registry | v1 only (842 MRI, T2W) | Now used in FM pretraining (Triad, VoxForge) |
| UCSF ProstateMR public release (973 exams; GE only; HDF5) | 2026 | registry | No | Request-gated; already in PI-CAI-2B and Park et al. training |
| fastMRI Prostate (312 exams; raw k-space; PI-RADS only) | Sci Data 2024 | registry | No | DSA forbids linking to other datasets |
| BIMCV-Prostate (8,441 subjects; access suspended) | Zenodo 2024; Sci Rep 2026 | registry | No | |
| PROMIS imaging data access (NCITA/ReIMAGINE; 575 MRI + report forms + TPM) | about 2021 (access route) | registry; used by Pooch 2026 (n = 574) and EmbeddingProstate | No | Template-mapping reference standard; includes report forms |
| ProCAncer-I / ProstateNET | ongoing | registry; anchor (planned > 17,000) | Yes, planned | No public route; possible partial PI-CAI overlap |
| μ-RegPro (MR–TRUS registration) | MICCAI 2023 | registry | No | |
| LUND-PROBE (RT, 432 + 35) | arXiv 2025 → **Sci Data 2025** | V-AB (this report) | No | Update registry publication field (§7 C4) |
| CMB-PCA (advanced disease) | ongoing | registry | No | |
| MedRationale (PI-CAI derived; research reports unreleased) | ICML 2025 | registry | No | |
| IDC AI-generated prostate annotations (PROSTATEx, PI-CAI subset) | Sci Data 2024 | V-FT | No | Explicitly removed PROSTATEx patients from PI-CAI |
| **CHAIMELEON open challenge, prostate (T2W harmonised + PSA; low vs high risk)** | 2023–Feb 2024; Zenodo record "Prostate Cancer (April 2024)", CC BY 4.0, 31 May 2024 | Zenodo API (V-META); challenge site 403; S-ONLY details | No | **Not in registry**; used by Khan 2025 (617 bpMRI) |
| **Cancer-Net PCa-Data (200 synthetic CDI volumes from PROSTATEx)** | arXiv 2023; Kaggle | V-FT (HTML methods) | No | **Not in registry**; a PROSTATEx derivative, so it overlaps PI-CAI |
| QIN-PROSTATE retired by TCIA | 13 Apr 2026 | registry | Listed as available | |
| Prostate-specific foundation models pretrained on public data (Triad, ProFound, VoxForge) and VLM/embedding models (EmbeddingProstate, Prost-LM, MedRationale) | 2025–2026 | registry; arXiv | No | New leakage axis: pretraining exposure (§3b) |
| PI-RADS Steering Committee AI data requirements v1.0 | 2025 | V-FT | No | First prostate-specific data-label standard |
| ESUR WG special report (verification bias, ≥ 3-year negative follow-up) | 2026/2027 | V-FT | No | |

---

## 6. Literature statements vs our own observations

All statements in §2–§4 are **author-reported literature**. Project observations are a separate category and must stay labelled as such in R02:
- PI-CAI 468 of 1,500 MRI-negative without histology;
- 23 PI-CAI patients with repeat exams;
- UCLA "reported" volume = segmentation volume (Spearman 0.999);
- UCLA calculated b1400;
- more than half of UCLA negatives are GG1.

Sources for these: `DATASETS_PHASE2.md`, `EXTERNAL_COHORT_VALIDATION.md` and `DATASET_COMPARABILITY.md`. Several of these observations are **not reported in any verified paper** found here. For example, no paper was found reporting that the UCLA volume field equals the segmentation volume, or quantifying PI-CAI MRI-negative non-biopsied cases.

---

## 7. Conflicts with the registry or project documents (for lead review)

| ID | Item | Project document says | Literature says | Assessment |
|---|---|---|---|---|
| **C1** | PI-CAI public field strength | `DATASET_COMPARABILITY.md` §3: PI-CAI "Siemens + Philips (5 + 2 scanners), 3 T"; `DATASETS_PHASE2.md`: 5 Siemens + 2 Philips (README) | Lancet Oncol 2024 Table: public set RUMC and PCNN include **1.5 and 3 T**; models Avanto, Prisma, Skyra, TrioTim (RUMC) and Achieva, Aera, Avanto, Ingenia, Prisma, Skyra (PCNN). Anchor Table 1: **1.5 T n = 82**, 3 T n = 1,418; 6 Siemens + 3 Philips models | **Conflict.** The "3 T" label in the comparability document appears wrong. The scanner count also differs. Recommend correcting to "1.5 T and 3 T (about 5% 1.5 T per anchor)" |
| **C2** | Prostate-3T inside PI-CAI | Registry: Radboud overlap "Possible, undocumented" | Anchor: "the entire PROSTATEx and Prostate-3T datasets are included in the PI-CAI dataset" | **Unresolved / doubtful.** The anchor's own Table 1 gives Prostate-3T acquisition years as 2003–2005 and PI-CAI as 2012–2021. picai_labels mentions only ProstateX. Keep "possible", and record that the anchor claims inclusion. Ask the PI-CAI organisers |
| **C3** | PROSTATEx count inside PI-CAI | Registry: 328 (picai_labels) vs 344 (TCIA), "conflicting" | picai_labels README: 328. Murugesan 2024: removing all PROSTATEx patients left 1,172 of 1,500 (= 328 removed) | **Supports 328** as the number of PI-CAI cases from PROSTATEx. The 344/346 TCIA total implies about 16–18 PROSTATEx patients are **not** in PI-CAI. Not a true conflict; propose updating the registry note |
| **C4** | LUND-PROBE publication | Registry: "arXiv 2502.04493" | Rogowski V et al. Sci Data 2025, doi:10.1038/s41597-025-04954-5 (PMID 40216786) | **Update** the publication field (peer-reviewed now) |
| **C5** | Missing datasets | Registry has 27 records | Anchor lists I2CVB (12), TCGA-PRAD MRI (10), QUBIQ21 (55, single slice), NCIGT-PROSTATE (10). Literature adds CHAIMELEON prostate and Cancer-Net PCa-Data | **Gap**, not a conflict. Add as records (most are small, excluded or derived). Cancer-Net must be marked "derived from PROSTATEx (overlaps PI-CAI)" |
| **C6** | PI-CAI public size | Registry: 26.9 GB | Anchor: 32.5 GB (2022) | Probably version or packaging (Zenodo vs 2022 release). Minor; note the version |
| C7 | Prostate158 access | Registry: CONFLICTING (Zenodo open vs DiB request) | Dishner 2024 lists Prostate158 as "Restricted access" | Adds a third-party source on the restricted side; still unresolved |

No conflict was found for:
- UCLA (anchor v1 = 842 MRI T2W only; consistent with v2 adding DWI in 2023);
- PI-CAI csPCa definition;
- PROMISE12 or MSD composition.

---

## 8. Unverified, inaccessible and to-do items

| Item | Reason |
|---|---|
| pi-cai.grand-challenge.org/DATA; chaimeleon.grand-challenge.org | HTTP 403: **INACCESSIBLE** |
| Haider MA. *PI-CAI: a landmark AI study …* Eur Radiol 2025 (editorial; doi:10.1007/s00330-025-11454-y); Cooperberg MR (doi:10.1016/j.eururo.2024.11.007) and Chen DC (doi:10.1016/j.eururo.2024.08.007), Eur Urol "Re:" comments on PI-CAI | No abstract; full text not accessed: **INACCESSIBLE** (possible methodological critiques of PI-CAI; read before claiming "no critique") |
| Pooch 2026 *Critical appraisal* (full text) | Abstract only (paywalled) |
| Olawuyi & Viriri 2025 (J Imaging); Sumathi & Pradeepa 2026 (Front AI) | Metadata only; table contents S-ONLY (incl. "PMUB 76 patients") |
| Fouladi et al. MEDES 2024 preprint (aggregates 9 public datasets; notes ProstateX ⊂ PI-CAI) | S-ONLY |
| Hugging Face PROSTATEx-Seg-Zones mirror card (MedOtter) | S-ONLY |
| Research Square rs-11731416 (9 VLMs on 1,439 PI-CAI cases) | S-ONLY |
| arXiv 2608.16233 (supplement on public-dataset overlap) | Not read |
| arXiv 2112.05151 "reports generated from a template" quote | S-ONLY |
| PI-CAI study protocol (Zenodo, 2022) | Not retrieved |
| Molière 2025, Roest 2022, Chung 2026, Alzate-Grisales 2026, Johnson 2026 JMRI review (doi:10.1002/jmri.70189), Giganti 2025, Cassiman 2026, Shea 2026 | Abstract-level only (V-AB) |
| Embase, Scopus, WoS, IEEE Xplore, Google Scholar | Not searched; required before any novelty claim |
| MFM-Geom (2602.00214): nature of the "clinical reports" | Needs full text |
| Prostate-specific FM contamination audit | None found (A1–A3, W1); state as a gap, pending a full search |
