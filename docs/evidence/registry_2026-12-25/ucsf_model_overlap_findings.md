# UCSF ProstateMR: training-data overlap with foundation and prostate MRI models

Access date for every source: 2026-12-25. Method: I read papers, model cards, READMEs and project pages only. I downloaded no datasets or model weights and did not inspect patient-level data. To read the full text I saved four arXiv PDFs (ProViCNet, EmbeddingProstate, MedGemma 1.5, SCARLET-1 protocol) to a local temp folder and converted them to text.

## 0. Key context about UCSF ProstateMR (from publisher pages)

- 973 bi-parametric MRI exams, January 2016 to March 2019. Patients had MRI/US fusion biopsy within one year at UCSF. The pages give no count of unique patients and say "a small subset of patients have multiple exams".
- **Public release:** about mid/late 2026. The AWS Open Data registry pull request was opened 2026-05-13, with commits through 2026-08-20. UCSF Ci2 announced the release on 2026-08-27. Any model trained before mid-2026 could only have seen these images through in-house or collaboration routes, not through the public release.
- **The data was shared before release.** The Larson Lab project page says the dataset "has already proven to be valuable for research, including algorithm development and testing" and lists collaborative work "including PI-CAI". It also says the dataset "was contributed to PI-CAI as an external validation dataset" and will be "combined with other high-quality prostate MRI datasets in the PI-CAI project".
- **Prior in-house use:**
  - Rajagopal et al., Acad Radiol 2023 (federated learning, two university hospitals: UCSF plus a second site that is probably UCLA, not confirmed).
  - Rajagopal et al., IEEE TMI 2024 (mixed supervision).
  - Velarde et al., Abdom Radiol 2022.
  - A related patent, US20230410301A1.

## 1. Summary table

| # | Model | Classification | Exposure type if overlap | Key evidence (short) |
|---|---|---|---|---|
| 1 | ProViCNet (Stanford) | **NOT INDICATED** | n/a (patient images would be the concern) | Cohorts named: Stanford internal (train/C1/C2), PI-CAI (C3), UCLA Prostate-MRI-US-Biopsy (C4), UCSD (C5). "UCSF" does not appear in the arXiv full text. Backbone is DINOv2 (natural web images). |
| 2 | ProFound / ProFound-alpha (UCL) | **POSSIBLE (low)** | Patient images, through an undisclosed private multi-institute set | Pretraining: PI-CAI 1,500, TCIA 863, ReIMAGINE Risk 491, "Multi-institute dataset" (private) 2,146. Institutions in the private set are not named. Stanford and OHSU are acknowledged only as funding-alliance members (ACED). UCSF is not mentioned. |
| 3 | EmbeddingProstate (UCSF-affiliated authors, arXiv 2611.35785, Nov 2026) | **POSSIBLE (high concern)** | Patient images plus radiology reports | Authors list "University of California, San Francisco" as affiliation 1. Training uses "three clinical cohorts" (Site A-3k, Site A-7k, Site B; 10,681 exam-report pairs), plus an unseen "Site C" (705 exams). The hospitals are anonymised. Co-affiliations are Nanjing Medical University and First Affiliated Hospital of Soochow University. |
| 4 | Prost-LM (npj Digit Med 2026, Shanghai) | **NOT INDICATED** (vision/LLM backbones: see notes) | n/a | All seven clinical centres are Chinese. PI-CAI and Prostate158 are used as public tests. UCSF is not mentioned. Base models are Qwen-VL-7B, ImageNet ViT-B/16 and BioBERT. |
| 5 | MedSigLIP (Google) | **POSSIBLE (weak, figure-level only)**; patient-level images NOT INDICATED | Figures from papers (PMC-OA single-panel images); web images (WebLI) | Base is SigLIP trained on WebLI, plus "PMC (41,853) single-panel images with captions". MRI training data is "MRI-US1" (47,622 2D slices) from an undisclosed source. |
| 6 | MedGemma 1 (4B / 27B multimodal) and 1.5 (4B) | **POSSIBLE (weak, figure-level only)**; patient-level images NOT INDICATED; 27B text-only: text only | Figures (PMC-OA via MedSigLIP and training mix); text | v1.5 "MRI Dataset 1" is described as "multi-parametric MRI studies across body parts (head, abdomen, knee) from a US-based radiology outpatient diagnostic center network". No prostate or UCSF named. |
| 7 | BiomedCLIP (Microsoft) | **POSSIBLE (weak, figure-level only)** | Figures from PMC-OA papers | PMC-15M: about 15M figure-caption pairs from PubMed Central Open Access articles. UCSF prostate-MRI papers with example images may be among them. No patient-level images. |
| 8 | OpenCLIP (LAION-2B, DataComp, etc.) | **POSSIBLE (very weak, figure-level only)** | Web-scraped figures, if any | Common Crawl-derived corpora. Content is not auditable for this purpose. |
| 9a | **PI-CAI-2B (SCARLET-1, Radboudumc et al.)** | **CONFIRMED** (UCSF prostate MRI in training pool). Patient-level match with the 973-exam public set is likely but not confirmed | Patient images | SCARLET-1 protocol: secondary training cohort from "eight independent centers (... University of California, San Francisco Medical Center, San Francisco; University of California, Los Angeles Medical Center ...)". 9,264 of the 10,264 secondary cases go to PI-CAI-2B training. Peder Larson and Kirti Magudia (UCSF) are co-authors. |
| 9b | PI-CAI-1 ensemble / PI-CAI public baselines | **NOT INDICATED** for training (Dutch data only). UCSF is **CONFIRMED as evaluation** data in SCARLET-1/PI-CAI extended validation | Test-time exposure only | PI-CAI-1 was "trained using 9107 cases (8029 patients; three centers in the Netherlands)". PI-CAI public set is NL/NO only. |
| 9c | Park et al., Weill Cornell (arXiv 2611.04155, "Improving PI-RADS prediction...") | **CONFIRMED** | Patient images (public UCSF-ProstateMR) | UCSF-ProstateMR used to train from scratch, fine-tune and test (195-case test split). Any released weights from this work have seen UCSF. |
| 9d | Triad (Emory, TriadMR-131K / Triad-129K) | **VERIFIED ABSENT** (UCSF prostate MRI) | n/a | An exhaustive, public-only table includes prostate sets PROSTATEx, BIMCV-Prostate, PI-CAI, Prostate-MRI-US-Biopsy (UCLA), fastMRI-Prostate, TCIA collections. The paper states "All data in this study are publicly available". It predates the UCSF ProstateMR release. Note: UCSF-PDGM (brain glioma) is included, which means a different UCSF dataset and different patients. |
| 9e | MRI-CORE (Duke) | **NOT INDICATED** (near-absent) | n/a | Single institution: "Duke-110K" from Duke University Medical Center, 2016–2020. |
| 9f | Decipher-MR (GE HealthCare) | **UNKNOWN** | Patient images, if any | Proprietary "22,594 MRI studies and 203,233 MRI series ... encompassing various body regions" incl. "pelvis". Sources and institutions are not disclosed. |
| 9g | OmniMRI (I3Tlab) | **NOT INDICATED** | n/a | "60 publicly available MRI datasets" (arXiv v1, Aug 2025); prostate is 7% of the data. The ISMRM 2026 version lists 80 public datasets. Both predate the UCSF ProstateMR public release, but the dataset list is not itemised in the README or HTML. |
| 9h | BiomedParse (Microsoft) | **NOT INDICATED** | n/a | "45 publicly available biomedical segmentation datasets" (pre-2025). I did not re-check the itemised list. |
| 9i | MedSAM / MedSAM2 | **NOT INDICATED** | n/a | Trained on public segmentation datasets that predate the UCSF ProstateMR release. I did not re-check the itemised lists. |
| 9j | SAM-Med3D (SA-Med3D-140K) | **NOT INDICATED** (public part); private part **UNKNOWN** | Patient images, if any (private part) | "70 public 3D medical image datasets and 24 private datasets" ("8,128 privately licensed annotated cases from 24 hospitals"). The hospitals are not named. |
| 9k | DINOv2 (ProViCNet backbone), ImageNet weights | **NOT INDICATED** | Web images only | Natural-image corpora. Medical patient images are not expected. |

## 2. Per-model notes

### 1. ProViCNet (Lee et al., Stanford; arXiv 2502.00366; npj Digit Med 2026, doi 10.1038/s41746-026-02831-y)

**Evidence (arXiv full text, converted to text and searched for "UCSF" / "San Francisco"):**
- "4,401 patients across six institutions/cohorts".
- Development: 1,404 Stanford patients (IRB-44998), split 80:20.
- Internal tests: C1 (n=352, Stanford biopsy) and C2 (n=120, Stanford radical prostatectomy).
- External tests: "PI-CAI (C3, 1,497 scans)", "UCLA prostate cancer dataset (C4, 1,154 scans from 760 patients)" and "UCSD (C5, 292 scans)".
- Data availability: "internal cohort data from Stanford University and external validation data from UCSD (C5) are not publicly available".
- There are no hits for UCSF.
- The HF model card (pimed/ProViCNet) and the GitHub README name no institutions beyond PI-CAI and TCIA sample cases.

**Residual risk:**
- Patients may cross between Stanford and UCSF in the Bay Area. Such patients cannot be identified and the risk is weak.
- The DINOv2 backbone is not a concern.
- The npj published version returned HTTP 503. I did not check whether its cohort list differs from arXiv.

**Classification:** NOT INDICATED. The documentation is fairly specific, but the Stanford internal data is not auditable.

**To resolve:** check the npj version, its supplementary tables, and the GitHub data-loading code and config. Optionally, ask the authors.

**Important for our project:** ProViCNet *was* evaluated on UCLA Prostate-MRI-US-Biopsy (C4). Its training did not use UCLA.

### 2. ProFound / ProFound-alpha (Wang et al., UCL; arXiv 2603.03961; GitHub pipiwang/ProFound)

**Evidence:**
- Pretraining uses 5,000 patients: "PICAI challenge 1,500; TCIA 863; ReIMAGINE Risk study 491 (private); Multi-institute dataset 2,146 (private)".
- The README says "approximately 5,000 international, cross-institute" studies.
- The acknowledgements name the International Alliance for Cancer Early Detection: Canary Center at Stanford, OHSU Knight, Cambridge, UCL and Manchester. These are funding partners, not data sources.
- UCSF does not appear.
- UCSF has no prostate MRI collection on TCIA as far as I could determine. The TCIA prostate collections are UCLA, PROSTATEx, BWH and others.

**Classification:** POSSIBLE (low). The 2,146-patient private multi-institute set is undisclosed. It is most likely UK trial data (PROMIS/SmartTarget-type), but that is not verified.

**To resolve:** ask the authors to name the institutions in the "multi-institute dataset" and the TCIA collections used.

### 3. EmbeddingProstate (Liu, Gu, Zhang, Bao, Wang, Yang; arXiv 2611.35785, 26 Nov 2026)

**Evidence:**
- Affiliations: "1 University of California, San Francisco; 2 Nanjing Medical University; 3 The First Affiliated Hospital of Soochow University".
- Training uses "three clinical cohorts (Site A-3k, Site A-7k, and Site B)", with "10,681 examination-report pairs", and "Site A-3k and Site A-7k come from the same hospital".
- External tests: "PI-CAI, Site C, and PROMIS". Site C has "705 examinations from one hospital (493 positive)".
- Only "institutional review board (IRB) oversight" is stated. The hospitals are not named.
- Site A-3k has a median T2W volume of 576×576×22 at 0.38×0.38×3.3 mm and 48% csPCa. Its size (2,912 exams) does not match UCSF ProstateMR's 973 exams.

**Assessment:**
- The anonymised training sites could include UCSF archives (UCSF first-affiliation authors) or Chinese hospitals (co-author affiliations).
- None of the published counts equals 973. The cohort sizes are much larger than the public release, which suggests an archive source, not the public release.

**Classification:** POSSIBLE, with the strongest concern of all candidate encoders, because the paper uses radiology reports and patient images from unnamed hospitals with UCSF-affiliated authors.

**To resolve:** ask the authors which hospitals Sites A, B and C are, and whether any UCSF 2016–2019 exams are included. Do not use EmbeddingProstate on UCSF as "external" until this is answered.

### 4. Prost-LM (npj Digit Med 2026, doi 10.1038/s41746-026-02670-x; PMC13324722; PubMed 42034911)

**Identification:** this is the only model I found with this name. "ProstateLM" and "Prostate-LM" gave no distinct hits.

**Evidence:**
- Training and internal validation sites: Shanghai Ninth People's Hospital, Changhai Hospital, First Affiliated Hospital of Soochow University, and Yancheng First Hospital.
- External sites: FHYL (Yulin), FHZU (Zhengzhou) and AHJU (Jiaxing).
- Public tests: PI-CAI and Prostate-158.
- Total: 3,940 patients (MRI).
- Components: Qwen-7B-VL, ImageNet ViT-B/16 adapted to T2/DWI, and BioBERT. GPT-4 was used to generate Q&A pairs.
- UCSF is not mentioned.

**Note:** First Affiliated Hospital of Soochow University appears in both Prost-LM and EmbeddingProstate (Jie Bao). EmbeddingProstate's anonymised sites may therefore include Chinese hospitals, which does not exclude UCSF.

**Classification:** NOT INDICATED for prostate MRI. The Qwen-VL pretraining corpus is undisclosed web-scale data, so at most there is a weak figure-level exposure.

### 5. MedSigLIP and 6. MedGemma (Google; arXiv 2507.05201; MedGemma 1.5 arXiv 2604.05081)

**Evidence:**
- MedSigLIP keeps WebLI ("its original training data (e.g., WebLI) were retained") and adds medical pairs.
- The Table 1 radiology sources are SLAKE, VQA-RAD, MIMIC-CXR, Digital Knee X-ray, CT-US1 and "MRI-US1 (47,622)". The MRI slices were "curated based on mention of a specific slice associated with abnormal findings in the radiology report".
- "PMC (41,853)": "we only included the single panel medical images from PMC-OA".
- MedGemma 1.5 adds "MRI Dataset 1: ... multi-parametric MRI studies across body parts (head, abdomen, knee) from a US-based radiology outpatient diagnostic center network". This does not describe a UCSF academic hospital and does not mention prostate, but the network is not named.
- There are no prostate or UCSF mentions in training data.

**Classification:** POSSIBLE (weak, figure-level only, via PMC-OA and WebLI). Patient-level image overlap is NOT INDICATED. MRI-US1 is undisclosed, but it is curated from a US source, consistent with the v1.5 description.

**Other notes:**
- MedGemma 27B text-only: text-only exposure. Its pretraining is undisclosed, so it may have seen UCSF publications. This is irrelevant to image leakage but relevant to "knowledge" of published UCSF results.

**To resolve:** Google would need to name the MRI-US1 and MRI Dataset 1 sources. This is unlikely to be possible.

### 7. BiomedCLIP (Zhang et al., Microsoft; arXiv 2303.00915; NEJM AI 2024)

**Evidence:** PMC-15M contains about 15M figure-caption pairs from about 4.4M PMC-OA articles.

**Route:** UCSF prostate MRI studies that were published open-access with example image figures. Example: the Rajagopal federated-learning paper is on arXiv and PMC. Whether its figures fall in the PMC-15M snapshot and OA subset is unverified.

**Classification:** POSSIBLE (weak, figure-level). This exposure is a handful of 2D figure panels, not the dataset. It is a minimal concern for patient-level external validation.

### 8. OpenCLIP (LAION-2B, LAION-400M, DataComp-1B, etc.)

**Evidence:** these are web-crawl image-alt-text corpora. There is no medical curation.

**Classification:** POSSIBLE (very weak, figure-level). The exposure would be web-hosted figures. It is effectively irrelevant to patient-level leakage, but it cannot be verified as absent.

### 9. Other models and challenges

**PI-CAI-2B (SCARLET-1).** This is the single **CONFIRMED** case.
- Source: SCARLET-1 protocol, arXiv 2508.03762; results in PubMed 42867371 (Radiology 2026).
- The secondary cohort comprises "10,264 MRI examinations (10,149 patients) ... November 29, 2012 to October 31, 2024 ... eight independent centers (... University of California, San Francisco Medical Center, San Francisco; University of California, Los Angeles Medical Center, Los Angeles; ... Northwestern University, Evanston)".
- "2435 examinations from University of California, San Francisco Medical Center and Northwestern University" have ethnicity data.
- "A subset of 9264 cases from this secondary cohort ... will be used to train the PI-CAI-2B system."
- The Larson Lab page confirms the UCSF dataset was contributed to PI-CAI.
- Whether the specific 973 ProstateMR exams are in the training subset or in the 1,000-case held-out set is not stated.
- The same cohort also includes UCLA Medical Center data. This is relevant to our UCLA (Prostate-MRI-US-Biopsy) evaluations if PI-CAI-2B is ever used.

**Park et al. (Weill Cornell, arXiv 2611.04155).** CONFIRMED.
- The public UCSF-ProstateMR was used for training, fine-tuning and testing.
- The paper also used ProFound-Conv.

**Triad.** VERIFIED ABSENT for UCSF prostate MRI. It has an exhaustive public dataset table and states "All data in this study are publicly available", and it predates the UCSF release. Caveat: UCSF-PDGM brain data is present, but those are different patients and a different organ.

**MRI-CORE.** NOT INDICATED. It uses Duke-only data, "Duke-110K", 2016–2020.

**Decipher-MR.** UNKNOWN. Its training data is proprietary and undisclosed and includes "pelvis".

**OmniMRI.** NOT INDICATED. It uses 60–80 public datasets that predate the release. The itemised list is unverified.

**BiomedParse, MedSAM, MedSAM2.** NOT INDICATED. They use public segmentation datasets that predate the release.

**SAM-Med3D.** NOT INDICATED for the public part. The 24 unnamed private hospitals are UNKNOWN.

**Challenges.**
- PI-CAI public training set: Radboudumc, UMCG, ZGT (Netherlands) and Norway. No UCSF.
- PROSTATEx (Radboudumc), Prostate158 (Charité Berlin), PROMISE12 and MSD-Prostate (Radboudumc), and fastMRI-Prostate (NYU) are all non-UCSF.
- UCSF data entered the PI-CAI ecosystem through the SCARLET-1 extended validation and training work, as described above.

## 3. Overlap of UCSF ProstateMR with other public prostate datasets

- **PI-CAI public (1,500):** no overlap. It is a different institution and country (NL/NO).
- **PROSTATEx, Prostate158, PROMISE12, MSD-Prostate, fastMRI-Prostate:** no overlap expected. They come from different institutions.
- **Prostate-MRI-US-Biopsy (UCLA, TCIA):** different institution, so there is no dataset-level overlap. Some individual patients may have been imaged at both UCSF and UCLA. This is unlikely and cannot be identified, because there is no shared identifier.
- **TCIA:** I found no UCSF prostate MRI collection. UCSF's TCIA and public collections are brain (UCSF-PDGM, UCSF-BMSR) or other organs.
- **PI-CAI / SCARLET-1 non-public pooled data:** this is **confirmed** to include UCSF prostate MRI. It most likely overlaps with ProstateMR (same institution, same lab, 2016–2019 lies within 2012–2024), but exam-level overlap is not confirmed.
- **The dataset's own prior uses:** the federated-learning (2023) and mixed-supervision (2024) papers by the same lab are almost certainly earlier versions of the same exams. No public weights from these papers were identified.

## 4. Implications for our project (brief)

- If UCSF is used as an external test, the encoders we evaluate are low-risk at patient level: MedSigLIP, MedGemma, BiomedCLIP, OpenCLIP and DINOv2. Their exposure is figure-level at most, which is negligible.
- ProViCNet: NOT INDICATED. ProFound: POSSIBLE (low).
- EmbeddingProstate needs author clarification before any UCSF "external" claim.
- PI-CAI-2B and the Park et al. models must be treated as having seen UCSF.
- Record this in the registry as "overlap: confirmed for PI-CAI-2B/SCARLET-1 pool and the Cornell 2611.04155 work; possible for EmbeddingProstate and ProFound; figure-level possible for CLIP-family/MedSigLIP".

## 5. Sources (all accessed 2026-12-25)

- UCSF ProstateMR GitHub: https://github.com/LarsonLab/UCSF-ProstateMR
- UCSF ProstateMR project page: https://larsonlab.github.io/UCSF-ProstateMR/
- AWS registry: https://registry.opendata.aws/ucsf-prostatemr/ ; registry PR: https://github.com/awslabs/open-data-registry/pull/3144
- Rajagopal et al. 2023 (federated learning): https://arxiv.org/abs/2206.05617 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC10869141/
- Rajagopal et al. 2024 TMI (mixed supervision): https://pmc.ncbi.nlm.nih.gov/articles/PMC11361281/
- ProViCNet arXiv: https://arxiv.org/pdf/2502.00366 ; npj: https://www.nature.com/articles/s41746-026-02831-y (HTTP 503 at access) ; HF: https://huggingface.co/pimed/ProViCNet ; GitHub: https://github.com/pimed/ProViCNet
- ProFound arXiv: https://arxiv.org/html/2603.03961 ; GitHub: https://github.com/pipiwang/ProFound
- EmbeddingProstate: https://arxiv.org/pdf/2611.35785
- Prost-LM: https://www.nature.com/articles/s41746-026-02670-x ; https://pmc.ncbi.nlm.nih.gov/articles/PMC13324722/
- MedGemma technical report: https://arxiv.org/html/2507.05201v4 ; MedGemma 1.5: https://arxiv.org/pdf/2604.05081v2
- BiomedCLIP: https://arxiv.org/abs/2303.00915
- OpenCLIP / LAION: https://github.com/mlfoundations/open_clip ; https://laion.ai/blog/laion-5b/
- SCARLET-1 protocol: https://arxiv.org/pdf/2508.03762 ; SCARLET-1 results: https://pubmed.ncbi.nlm.nih.gov/42867371/
- Park et al. (Cornell): https://arxiv.org/html/2611.04155
- Triad: https://arxiv.org/html/2502.14064 ; https://pmc.ncbi.nlm.nih.gov/articles/PMC11952655/
- MRI-CORE: https://arxiv.org/abs/2506.12186
- Decipher-MR: https://arxiv.org/html/2509.21249 ; https://www.nature.com/articles/s41746-026-02596-4
- OmniMRI: https://arxiv.org/html/2508.17524 ; https://github.com/I3Tlab/OmniMRI ; https://www.auntminnie.com/resources/conference/ismrm/2026/article/15825114/ismrm-researchers-highlight-advancements-mri-foundation-models
- SAM-Med3D: https://arxiv.org/abs/2310.15161 ; https://huggingface.co/datasets/blueyo0/SA-Med3D-140K
- BiomedParse: https://arxiv.org/html/2405.12971v1
- MedSAM: https://arxiv.org/abs/2304.12306 ; MedSAM2: https://arxiv.org/abs/2504.03600 (itemised lists not re-checked)

## 6. Limitations of this review

- I did not re-read the itemised dataset tables for MedSAM, MedSAM2, BiomedParse and OmniMRI.
- The npj version of ProViCNet was unreachable (HTTP 503).
- EmbeddingProstate's sites are anonymised.
- Exam-level overlap between the SCARLET-1 UCSF subset and the 973 public exams cannot be checked without the data providers' help.
