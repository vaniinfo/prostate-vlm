# Prostate MRI Dataset Inventory: Verification Findings

Access date for all sources: 2026-12-25. Method: read-only review of official pages (TCIA, Zenodo, Grand Challenge, GitHub, AWS Open Data, NCITA, fastMRI, project sites) and papers. No dataset or image was downloaded, no account was created, and no terms were accepted.

Baseline: `docs/evidence/datasets.csv` (20 rows) and `docs/evidence/dataset_overlaps.csv` (7 rows). These files were read and not edited.

Status labels:
- **CONFIRMED**: stated on an official or primary source page that was read today.
- **INFERRED**: derived from related primary sources, or from a secondary source or search summary.
- **CONFLICTING**: sources disagree.
- **UNKNOWN**: not found.

Unless a claim names its own source, it is CONFIRMED by the section's primary URL.

---

## Summary table

| # | Parent dataset (group) | Members / aliases | Patients / exams (publisher) | Size | Sequences | Ground truth | Text | Access | Licence | Change vs CSV |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | PI-CAI | public set; hidden sets; Rationale dataset (derived) | 1,476 pts / 1,500 exams (public) | 26.9 GB | T2W, hbv DWI, ADC | biopsy/RP ISUP; PI-RADS (2026) | none; 500 research PI-RADS reports in derived Rationale set (not released) | open (Zenodo) | CC BY-NC 4.0 | confirmed; Rationale dataset added |
| 2 | Prostate-MRI-US-Biopsy (UCLA) | v1, v2 (+DWI); IDC DICOM annotations | 1,151 subj / 2,799 studies | 80.21 GB | 3D T2; ADC+hbv for 837; TRUS | per-core targeted+systematic biopsy Gleason | none | open (TCIA) | CC BY 4.0 | confirmed; new overlap: used by Triad pretraining and arXiv 2611.04155 |
| 3 | UCSF-ProstateMR | (in-depth review by other agent) | 973 exams | not stated | T2, ADC, hbv (registered) | fusion + sextant biopsy ISUP; PI-RADS | none stated | controlled (UCSF portal / AWS) | CC BY 4.0 (AWS); repo LICENSE MIT | licence conflict flagged |
| 4 | PROSTATEx (SPIE-AAPM-NCI) | PROSTATEx-2, PROSTATEx_masks, PROSTATEx-Seg-HiRes, PROSTATEx-Seg-Zones, IDC/BAMF AI annotations | 346 subj / 349 studies | 16.67 GB | T2W, PD, DCE, DWI/ADC, Ktrans | MR-guided biopsy (ClinSig GS>=7); GG for PX-2 | none | open (TCIA) | CC BY 3.0 (derived masks: CC BY 3.0 / CC BY 4.0) | confirmed; grouped |
| 5 | Prostate158 | train (139) + test (19) | 158 / 158 | 2.8 GB (train zip) | T2W, DWI b1000, ADC (resampled) | biopsy/RP, patient-level GGG | none | Zenodo shows Open; DiB says request-only | not stated (CONFLICTING/UNKNOWN) | access conflict persists |
| 6 | PROMIS trial (UK) **[NEW]** | NCITA/ReIMAGINE PROMIS dataset | 576 analysed in trial; 575 MRI DICOM sets | not stated | 1.5T mpMRI (INFERRED) | TPM biopsy (5 mm) + TRUS biopsy, all men | 575 MRI study report forms (PDF), 575 TPM forms | application (ReIMAGINE TMG) | non-commercial, no named licence | added |
| 7 | PROMISE12 | training 50, test 30, live 20 | 100 cases | 638 MB | T2W | gland mask | none | open (Zenodo 8026660) | "Other (Attribution)" LICENSE.TXT | licence resolved (was unknown) |
| 8 | PROSTATE-DIAGNOSIS (TCIA) | source of NCI-ISBI 1.5T cases | 92 / 87 / 54 (inconsistent) | 5.67 GB | T1W, T2W, DCE (1.5T ERC) | path reports in XLS | MRI radiology reports "for most subjects" (XLS) | open | CC BY 3.0 | confirmed |
| 9 | PROSTATE-3T (TCIA) | source of NCI-ISBI 3T cases | 64 / 59 (inconsistent) | 269 MB | T2W | CG/PZ, SV, NVB masks | none | open | CC BY 3.0 | confirmed |
| 10 | NCI-ISBI 2013 | derived from 8 and 9 | 80 (60/10/10) | ~611 MB + 392 KB | T2W | CG/PZ | none | open | CC BY 3.0 | confirmed |
| 11 | PROSTATE-MRI (TCIA, NCI) | | 26 | 3.6 GB | DWI (others unspecified), 3T ERC | RP whole-mount (mold) | none | open | CC BY 3.0 | confirmed |
| 12 | Prostate Fused-MRI-Pathology | | 28 | 81.54 GB | T1W, T2W, DWI, DCE | RP H&E | none | open | CC BY 3.0 | confirmed |
| 13 | QIN-PROSTATE-Repeatability | | 15 / 30 studies | 14.86 GB | T2W, DWI b1400, ADC, DCE | none | DICOM SR measurements | open | CC BY 4.0 | confirmed; Sci Data DOI added |
| 14 | QIN-PROSTATE (TCIA) **[NEW, RETIRED]** | | 22 | n/a | T1, T2, DWI, DCE | UNKNOWN | none | retired 2026-04-13 | CC BY 3.0 (site) | added as retired |
| 15 | MSD Task05_Prostate | | 48 (32+16) | not stated | T2 + ADC (4D) | CG/PZ | none | open (also AWS) | CC BY-SA 4.0 | Nat Commun DOI added |
| 16 | fastMRI Prostate | | 312 exams | not stated | T2W, DWI, raw k-space | PI-RADS v2.1 single reader | none | registration + DSA | NYU fastMRI DSA (internal research/education only) | DSA terms confirmed |
| 17 | BIMCV-Prostate | V1 Zenodo | 8,441 subj / 9,341 sessions | 246.7 GB | T2W, DWI, ADC | csPCa label (source unclear) | none | restricted; **access temporarily suspended** | CC BY 4.0 (Zenodo) | licence and access corrected |
| 18 | ProCAncer-I / ProstateNET **[NEW]** | EU H2020 platform; EUCAIM federated node | >17,000 cases / >14,000 patients (CONFLICTING) | not stated | mpMRI | mixed | UNKNOWN | data-access committee; not public in 2025 | none named | added |
| 19 | μ-RegPro (SmartTarget) **[NEW]** | MICCAI 2023 challenge | 76 pts / 108 MR-TRUS pairs | not stated | T2W + 3D TRUS | landmarks/gland labels (registration) | none | open (Zenodo) | CC BY-NC-SA 4.0 + challenge remit | added |
| 20 | CMB-PCA (TCIA) **[NEW]** | Cancer Moonshot Biobank – Prostate | 76 subj (26 open radiology) | 98.09 GB | CT, PT, NM, MR, DX, RF | clinical/genomic (dbGaP) | none | open + restricted parts | CC BY 4.0 / NIH controlled | added (low relevance) |
| 21 | LUND-PROBE **[NEW]** | radiotherapy MRI | 432 (+35 extended) | not stated | MRI + synthetic CT | RT target/OAR contours, dose | none | AIDA Data Hub (terms UNKNOWN) | not named | added (RT only) |

Candidates checked and **not added** as MRI diagnostic datasets:
- **PROSTATE-Anatomical-Edge-Cases** (TCIA, DOI 10.7937/QSTF-ST65) contains only CT and RTSTRUCT data, no MRI.
- **PICTURE** has no public release.
- **ChiPCa** is a Chilean cohort, not a Chinese one, and is available only on request from the authors.
- **RSNA ATLAS multisite bpMRI UDA dataset** (Li et al., Radiol AI 2024) has no public access.
- **Tianjin PCa-HSD** is private.
- **Swedish PCBase Xtend** is a registry, not an image dataset.

---

## 1. PI-CAI group

### 1a. PI-CAI Public Training and Development Dataset
- **Official name:** "The PI-CAI Challenge: Public Training and Development Dataset". Hosts: Radboud UMC / DIAG with the PI-CAI consortium. CONFIRMED.
- **URLs:**
  - https://zenodo.org/records/6624726 (images)
  - https://github.com/DIAGNijmegen/picai_labels (labels)
  - https://pi-cai.grand-challenge.org/
- **Paper:** Saha et al., Lancet Oncol 2024, DOI 10.1016/S1470-2045(24)00220-1. Data DOI 10.5281/zenodo.6624726, v2.0, published 2022-06-10. CONFIRMED.
- **Size:** 1,500 bpMRI scans from 1,476 patients, acquired 2012–2021, 26.9 GB. CONFIRMED (Zenodo).
- **Centres:** Zenodo names RUMC, UMC Groningen and ZGT. The marksheet `center` key uses PCNN for the Groningen site. This difference was already noted in the CSV.
- **Sequences:** T2W, hbv DWI, ADC; optional sagittal and coronal T2W. No DCE. CONFIRMED (per the CSV; GC page not re-read).
- **Annotations:**
  - Human expert lesion masks now cover all 1,500 cases. The Pooch et al. update of 2025-07-01 added expert masks for the 205 positives that previously had AI-only masks. CONFIRMED (picai_labels).
  - AI-derived whole-gland masks (Bosma22b). CONFIRMED.
- **Ground truth:**
  - Positive: ISUP >= 2 on histology.
  - Negative: ISUP <= 1 on histology, or PI-RADS <= 2 on MRI. No follow-up is used.
  - CONFIRMED (picai_labels).
- **PI-RADS:** Routine-practice scores for all 1,500 cases were released on 2026-07-13. The release is flagged as unsuitable for AI benchmarking. CONFIRMED.
- **Clinical variables:** patient_id, study_id, mri_date, patient_age, psa, prostate_volume, psad, histopath_type, lesion_PIRADS, lesion_GS, center. CONFIRMED.
- **Text:** No free-text reports. CONFIRMED.
- **Access:** Open. CONFIRMED.
- **Licence:** CC BY-NC 4.0 for images and labels. CONFIRMED.
- **Overlaps:**
  - Includes 328 PROSTATEx cases (picai_labels). The TCIA PROSTATEx page says all PROSTATEx training and test cases are included. This is **CONFLICTING** (328 vs 204 + 140 = 344).
  - ProCAncer-I deliverable D3.7 (2022) states "a first dataset has been released already to the PI-CAI challenge". This means some PI-CAI data is ProCAncer-I/ProstateNET-contributed, so overlap with ProstateNET is **POSSIBLE** (INFERRED; which cases is UNKNOWN).
  - Used for pretraining by Triad (TriadMR-131K) and BIMCV (per the CSV).
- **Suitability:** Classification, lesion detection and segmentation, gland segmentation. Structured-text VLM work only (no authentic free-text reports).
- **Discrepancies vs CSV:** None. All key fields re-confirmed.

### 1b. PI-CAI hidden sets (private training 7,607; hidden tuning 100; hidden testing 1,000)
- Same parent study as 1a. Not downloadable.
- The hidden test set includes STOH (Norway) and uses a reference standard of histopathology plus at least 3 years of follow-up. CONFIRMED in the CSV from GC/Lancet; not re-read today.
- Whether post-challenge submission to Grand Challenge is still open: UNKNOWN.

### 1c. Derived: "Prostate MRI Rationale dataset" (MedRationale; Ma et al., ICML 2025) **[NEW, derived from PI-CAI]**
- **Paper:** "'Why Is There a Tumor?': Tell Me the Reason, Show Me the Evidence", PMLR v267 (ICML 2025), https://proceedings.mlr.press/v267/ma25k.html. Also on PubMed (42079391) and PMC (PMC13131034, not readable today because of a bot check).
- **Institutions:** University of Virginia with MSKCC. INFERRED from the project page.
- **Source images:** The 1,500 PI-CAI cases. CONFIRMED (search summary of PMC text and the GitHub README, which prepares the data with the PI-CAI baseline pipeline).
- **Text:**
  - 500 PI-RADS reports were written by MSK radiologists for research purposes. They are not clinical-care reports. The PMC summary says reports were made for 408 tumour-positive cases; 408 vs 500 is CONFLICTING.
  - 180K image-mask-rationale triples were generated with GPT-4 and a PI-RADS decision tree.
  - CONFIRMED (project page https://deep-real.github.io/prostateai.html).
- **Release:** GitHub https://github.com/deep-real/MedRationale provides preprocessing code only. No data download, report files or licence were found. Status: UNKNOWN / not released.
- **Overlap:** This is a derivative of PI-CAI, not an independent dataset. Its zero-shot evaluation used Prostate158 and MSD-Prostate.
- **Relevance:** This is the closest published prostate MRI image–report pairing. The reports are research reads, not authentic clinical reports, and they are not publicly available.

## 2. Prostate-MRI-US-Biopsy (TCIA; UCLA). Our project's external test cohort
- **Official title:** "Prostate MRI and Ultrasound With Pathology and Coordinates of Tracked Biopsy" (collection Prostate-MRI-US-Biopsy).
- **Host and DOI:** UCLA Clark Urology Center. DOI 10.7937/TCIA.2020.A61IOC1A. Version 2 dated 2023-10-20 (added DWI); v1 dated 2020-09-17. CONFIRMED.
- **Counts:** 1,151 subjects; 2,799 studies; 4,819 series; 102,397 images; 80.21 GB (download package 79.61 GB). CONFIRMED.
- **MRI:** Siemens 3T Trio/Verio/Skyra. Mostly 3D T2 SPACE. ADC and high-b DWI (most commonly calculated b=1400) for 837 participants. Endorectal coil in a subset. CONFIRMED.
- **Ultrasound:** 3D TRUS on Hitachi or Noblus. CONFIRMED.
- **Annotations:**
  - Gland surfaces (STL; Profuse/Artemis).
  - Radiologist MRI target ROIs (STL).
  - Biopsy core vectors (MRML).
  - Third-party DICOM-converted annotations on Zenodo (IDC).
  - CONFIRMED.
- **Ground truth:**
  - Per-core targeted and systematic biopsy with primary/secondary Gleason, cancer length, coordinates. Biopsy table lists 1,150 subjects. Target Data has 840 rows with UCLA score and ROI volume.
  - The UCLA score is a Likert-like 1–5 scale similar to PI-RADS v2. Scores 0–1 may mean unassigned. It is not PI-RADS.
  - CONFIRMED.
- **Clinical variables:** PSA and MRI-measured prostate volume at biopsy. Age not listed. CONFIRMED.
- **Text:** None.
- **Access:** Open. TCIA Data Retriever; Aspera for STL/MRML.
- **Licence:** CC BY 4.0 plus the TCIA Data Usage Policy citation requirement. CONFIRMED.
- **Overlaps and prior model use:**
  - Triad pretraining (1,994 series / 837 subjects, per the CSV).
  - ProAI external test (secondary).
  - **New:** arXiv 2611.04155 (Weill Cornell/Cornell Tech, Nov 2026) fine-tuned and tested on it: 636 PI-RADS cases, 668 csPCa cases. It describes the PI-RADS labels as "pseudo PI-RADS". CONFIRMED (arXiv HTML).
  - No patient overlap with other datasets is documented.
- **Suitability:** csPCa classification and external validation; lesion localization from ROIs; MR-US registration; gland segmentation.
- **Discrepancies vs CSV:** None. Added the v1 counts (2,779 studies / 61,119 images), the 0–1 score caveat and the new external-use paper.

## 3. UCSF-ProstateMR (minimal record; in-depth review by another agent)
- **Official name:** "UCSF-ProstateMR: The University of California - San Francisco (UCSF) Prostate MRI (UCSF-ProstateMR) Dataset". AWS lists it as "UCSF Prostate MRI Dataset". CONFIRMED.
- **URLs:**
  - https://github.com/LarsonLab/UCSF-ProstateMR
  - https://registry.opendata.aws/ucsf-prostatemr/
  - https://imagingdatasets.ucsf.edu/dataset/5
  - Zenodo structure sample, record 21911166 (per GitHub)
- **DOI:** 10.58078/C2MW2X (2026). CONFIRMED.
- **Stated size:** 973 exams (Jan 2016–Mar 2019) with fusion biopsy within 1 year. Patient count and storage size are not stated.
- **Licence:** **CONFLICTING.** AWS registry says CC BY 4.0 with "Controlled Access" (S3 `ucsf-dmi/UCSF-ProstateMR.zip`). The GitHub repository's LICENSE is MIT, which likely covers the repo or code only.
- **Prior use:**
  - The GitHub page lists Velarde 2022 (Abdom Radiol), Rajagopal 2023 (Acad Radiol) and Rajagopal 2024 (IEEE TMI). These indicate the images were used before the 2026 public release.
  - arXiv 2611.04155 fine-tuned and tested on 973 csPCa cases and 971 PI-RADS cases.
  - CONFIRMED.

## 4. PROSTATEx group (parent: SPIE-AAPM-NCI PROSTATEx Challenges, TCIA collection "PROSTATEx")

### 4a. PROSTATEx (parent)
- **URL and DOI:** https://www.cancerimagingarchive.net/collection/prostatex/. Data DOI 10.7937/K9TCIA.2017.MURS5CL. Paper: Armato et al., J Med Imaging 2018, 10.1117/1.JMI.5.4.044501. Version 2 dated 2022-07-05. CONFIRMED.
- **Counts:** 346 subjects (the page also has a "344" row); 349 studies; 18,321 series; 309,251 images. Size 16.67 GB (header) vs 16.18 GB (v1 package). CONFIRMED.
- **Challenge split:** 204 training, 140 test patients.
- **Site and scanners:** Radboud UMC. Siemens 3T Trio/Skyra, no endorectal coil.
- **Sequences:** T2W TSE, PD-W, DCE, DWI b50/400/800 with scanner ADC, Ktrans (mhd).
- **Annotations:** Lesion point coordinates only. CONFIRMED.
- **ClinSig:** Biopsy Gleason >= 7. PI-RADS 2 findings were not biopsied and are treated as non-significant. CONFIRMED.
- **Text:** None. **Clinical variables:** UNKNOWN / not listed.
- **Access:** Open. **Licence:** CC BY 3.0.
- **Status:** The page says PROSTATEx is deprecated as a benchmark and superseded by PI-CAI, and that its training and test cases "have been included" in the PI-CAI public dataset. CONFIRMED.
- **Discrepancies vs CSV:** None.

### 4b. PROSTATEx-2 (alias / subset; not an independent dataset)
- Gleason Grade Group challenge on a subset of PROSTATEx.
- TCIA lists 112 training and 70 test findings. Armato reports 99 / 63 patients.
- The challenge window on the page is inconsistent: May 15 to Aug 3, 2017 vs an end date of June 23, 2017. CONFLICTING (minor).
- The definition conflict noted in the CSV (only clinically significant lesions vs GG 1–5 labels) remains unresolved.

### 4c. Derived annotation sets on PROSTATEx images (not independent)
- **PROSTATEx_masks** (Cuocolo, Univ. Naples): https://github.com/rcuocolo/PROSTATEx_masks.
  - 204 training exams; 299 lesion masks; gland, PZ and TZ masks.
  - CC BY 4.0 (repo).
  - Per the CSV; not re-read today.
- **PROSTATEx-Seg-HiRes:** DOI 10.7937/tcia.2019.deg7zg1u. 66 subjects; whole-gland masks; CC BY 3.0. Per the CSV; not re-read.
- **PROSTATEx-Seg-Zones:**
  - DOI 10.7937/TCIA.NBB4-4655. 98 cases. Four zonal classes: PZ, TZ, AFS, distal urethra.
  - 149.44 MB of segmentations. v1 dated 2020-11-25. CC BY 3.0.
  - Paper: Meyer et al., ISBI 2019, 10.1109/isbi.2019.8759572.
  - CONFIRMED today. New in this pass: the paper DOI and the date.
- **IDC / BAMF AI-generated annotations:**
  - Referenced on the TCIA PROSTATEx page ("BAMF, AIMI Annotations" on Zenodo).
  - Paper: arXiv 2310.14897.
  - INFERRED (paper not opened).
- **Overlap:** All of these sets also overlap PI-CAI, because PROSTATEx is included in PI-CAI.

## 5. Prostate158
- **Host and URLs:** Charité Berlin. https://github.com/kbressem/prostate158. Train set Zenodo 10.5281/zenodo.6481141; test set 10.5281/zenodo.6592345.
- **Papers:**
  - Adams et al., Comput Biol Med 2022, 10.1016/j.compbiomed.2022.105817.
  - Data in Brief, 10.1016/j.dib.2022.108739.
- **Counts:** 139 train + 19 test = 158. CONFIRMED (GitHub).
- **Size:** Train zip 2.8 GB. CONFIRMED (Zenodo).
- **Sequences:** T2W, DWI, ADC, resampled. CONFIRMED.
- **Annotations:** Zones, plus lesion masks for PI-RADS >= 4. Reference standard is biopsy or surgery. Per the CSV / DiB.
- **Access:** **CONFLICTING.**
  - Zenodo record 6481141 shows "Open" with no request requirement and no description.
  - The GitHub README says the training data is "freely available".
  - The Data in Brief article (per the CSV) says access must be requested with an institutional email and that sharing is prohibited.
- **Licence:** Zenodo states none. GitHub shows only MIT for the code. Dataset licence: UNKNOWN.
- **Overlaps:** None documented. Used for Triad downstream evaluation and as a MedRationale zero-shot test set.
- **Discrepancies vs CSV:** None new. The conflict persists and was re-confirmed on 2026-12-25.

## 6. PROMIS (UK Prostate MR Imaging Study) **[NEW ENTRY]** (not PROMISE12)
- **What it is:** The PROMIS trial (UCL / MRC CTU, 2012–2015) was a paired-cohort validating study.
  - Ahmed et al., Lancet 2017, DOI 10.1016/S0140-6736(16)32401-1. Citation INFERRED; the NCITA page cites Lancet, January 2017.
  - Protocol: Bosaily et al., Contemp Clin Trials 2015, 10.1016/j.cct.2015.02.008 (INFERRED from search).
- **Imaging dataset:** Yes, a controlled (application-based) imaging dataset exists. It is hosted by NCITA (UK National Cancer Imaging Translational Accelerator) and curated by the ReIMAGINE consortium at UCL.
  - https://ncita.org.uk/promis-study-dataset-open-access-requests-now-available/
  - https://ncita.org.uk/news-release-unique-clinical-imaging-dataset-released-for-artificial-intelligence-research-to-accelerate-diagnosis-of-prostate-cancer/
- **Contents (CONFIRMED, NCITA):**
  - 575 participant mpMRI sets (DICOM).
  - 575 MRI study report forms (PDF).
  - 575 TPM (template prostate mapping) biopsy study report forms (PDF).
  - 22 study-database spreadsheets (xlsx).
- **Population:** 576 men in the trial analysis. 11 NHS trusts.
- **Reference standard:** Every man had both 5 mm transperineal TPM biopsy and TRUS biopsy, regardless of the MRI result. This makes the MRI-negative cases biopsy-verified, which is rare. CONFIRMED.
- **MRI:** mpMRI. 1.5T is stated in secondary sources (INFERRED). Sequences are not given on the NCITA page (UNKNOWN). Reporting used a 5-point Likert scale, not PI-RADS. CONFIRMED.
- **Text:** MRI study report forms (PDF) for each participant. These are trial case-report forms with a structured Likert reporting proforma, not free-text clinical reports. Content type is INFERRED and needs inspection after approval.
- **Clinical variables:** In 22 spreadsheets; exact fields UNKNOWN. PSA is likely (INFERRED).
- **Access:** Online application reviewed by the ReIMAGINE Risk Trial Management Group, with NCITA. Free of charge for "non-commercial, non-profit use". No named licence. Size UNKNOWN. Release date UNKNOWN (page footer © 2019; news cites 2021).
- **Overlaps:**
  - None with public datasets is documented.
  - A 2025 Phys Med Biol paper (IOPscience 10.1088/1361-6560/adc182) used a UCL multi-trial dataset (637 patients across five UCL trials) of which "part" is PROMIS. INFERRED.
  - PICTURE and SmartTarget (μ-RegPro) are also UCL trials. Patient overlap between UCL trials is UNKNOWN.
- **Suitability:** High-value external validation with a template-biopsy reference standard (low verification bias); classification. Possibly structured-report VLM evaluation if the forms are usable. Requires an application.
- **Not to confuse:** PROMISE12 (§7) is an unrelated 2012 segmentation challenge.

## 7. PROMISE12
- **Official name:** "PROMISE12: Data from the MICCAI Grand Challenge: Prostate MR Image Segmentation 2012".
- **Hosting:** Zenodo 10.5281/zenodo.8026660, published 2023-06-07. Status: Open. CONFIRMED. The GC site (promise12.grand-challenge.org) returned HTTP 403 today.
- **Paper:** Litjens et al., Med Image Anal 2014, 10.1016/j.media.2013.12.002.
- **Cohort:** 100 cases (50 training, 30 test, 20 live) from 4 centres: HK, BIDMC, UCL, RUNMC. Per the CSV / paper.
- **Files:** 638 MB total: training 323.7 MB, test 194.7 MB, live 119.7 MB. CONFIRMED.
- **Licence:** Zenodo lists "Other (Attribution)" with a 129-byte LICENSE.TXT. A Hugging Face mirror reports the text as research use with citation of the MIA paper. **This changes the CSV**, which said licence unknown and download required a GC login.
  - Exact LICENSE.TXT wording: INFERRED (mirror). Opening the file counts as a download, so it was not done.
- **Test labels:** It is UNKNOWN whether test masks are now included. One search summary says all training and test data with segmentation masks are on Zenodo 8026660; Zenodo itself does not say.
- **Annotations and data:** Gland masks only; T2W only; no pathology.
- **Overlaps:** RUNMC cases could overlap other Radboud sets (POSSIBLE, undocumented). UCL cases could overlap UCL trial cohorts (POSSIBLE).

## 8. PROSTATE-DIAGNOSIS (TCIA)
- **URL:** https://www.cancerimagingarchive.net/collection/prostate-diagnosis/
- **DOI and versions:** 10.7937/K9/TCIA.2015.FOQEUJVT. Version 2 dated 2021-08-09 (fixed a series mismatch for ProstateDx-01-0035); v1 2013. CONFIRMED.
- **Counts:** **CONFLICTING:** 92 subjects (header), 87 (images table), 54 (clinical XLS). 87 studies, 348 series, 30,903 images, 5.67 GB.
- **Scanner and sequences:** 1.5T Philips Achieva. T1W, T2W, DCE (Gd-DTPA). Endorectal coil per the CSV/NCI-ISBI.
- **Institution:** Not stated on the page. The NCI-ISBI page identifies the 1.5T cases as Boston Medical Center (INFERRED link).
- **Annotations:** 11-component NRRD (5 cases); CG/PZ for 30 (NCI-ISBI); SV/NVB.
- **Text:** "The XLS file contains pathology biopsy and excised gland tissue reports and the MRI radiology report for most subjects." CONFIRMED (quote). Content not inspected.
- **Access and licence:** Open; CC BY 3.0.
- **Overlap:** Source of the NCI-ISBI 2013 1.5T cases.
- **Discrepancies vs CSV:** None.

## 9. PROSTATE-3T (TCIA)
- **DOI and version:** 10.7937/K9/TCIA.2015.QJTV5IL5. v1 dated 2013-05-31.
- **Counts:** **CONFLICTING:** 64 vs 59 subjects. 59 studies, 1,161 images, 269.34 MB.
- **Scanner and sequence:** Siemens TrioTim 3T, phased-array coil, T2W.
- **Annotations:** CG/PZ (NRRD) and SV/NVB (MHA).
- **Access and licence:** Open; CC BY 3.0. CONFIRMED.
- **Institution:** Not named on the page. Radboud via NCI-ISBI (INFERRED).
- **Overlap:** Source of the NCI-ISBI 3T cases. POSSIBLE overlap with other Radboud sets.

## 10. NCI-ISBI 2013 Challenge (derived; TCIA analysis result ISBI-MR-Prostate-2013)
- **DOI:** 10.7937/K9/TCIA.2015.zF0vlOPv.
- **Split:** 80 subjects (60 training, 10 leaderboard, 10 test).
- **Sources:** Boston Medical Center (1.5T Philips, endorectal coil) and RUNMC (3T Siemens TIM, surface coil). Images come from PROSTATE-DIAGNOSIS and Prostate-3T.
- **Annotations:** CG/PZ (NRRD).
- **Licence:** CC BY 3.0. CONFIRMED.
- **Status:** Not independent. Group it under PROSTATE-DIAGNOSIS + PROSTATE-3T.

## 11. PROSTATE-MRI (TCIA)
- **DOI:** 10.7937/K9/TCIA.2016.6046GUDv. Data dated 2008–2010.
- **Version:** v1 dated 2011-06-30. Embargo lifted May 2018. **Minor correction:** the CSV listed "2016" as the year; that is the DOI/citation year.
- **Counts:** 26 subjects, 182 series, 22,036 images, 3.6 GB.
- **Site and scanner:** NCI Bethesda. Philips 3T with endorectal coil.
- **Sequences:** DWI b0–750; others unspecified.
- **Reference standard:** Every patient had a radical prostatectomy with an MRI-based mold. Annotated whole-mount JPGs.
- **Licence:** CC BY 3.0. CONFIRMED.

## 12. Prostate Fused-MRI-Pathology (TCIA)
- **DOI:** 10.7937/k9/TCIA.2016.tlpmr1am. v2 dated 2023-04-10.
- **Counts:** 28 subjects, 324 series, 32,508 images, 81.54 GB (MR about 4.74 GB).
- **Institutions:** CWRU and Penn.
- **Sequences:** 3T T1W, T2W, DWI, DCE.
- **Pathology:** RP H&E pseudo-whole-mounts.
- **Licence:** CC BY 3.0.
- **2026 note on the page:** "The original registration transforms, landmarks, and annotation records are not available." CONFIRMED.

## 13. QIN-PROSTATE-Repeatability (TCIA)
- **DOI:** 10.7937/K9/TCIA.2018.MR1CKGND. v3 dated 2020-11-09.
- **Counts:** 15 subjects, 30 studies, 330 series, 38,500 images, 14.86 GB.
- **Site and scanners:** BWH. GE 3T (Signa HDxt / MR750w).
- **Sequences:** T2W, DWI b0/1400, ADC, DCE.
- **Annotations:** Gland, PZ, tumour and normal regions as SEG, plus SR measurements.
- **Pathology:** None. Planned additions: Gleason, PSA, PI-RADS.
- **Licence:** CC BY 4.0. CONFIRMED.
- **Paper (new for the CSV):** Fedorov et al., "An annotated test-retest collection of prostate multiparametric MRI", Sci Data 5:180281 (2018), DOI 10.1038/sdata.2018.281. Also Invest Radiol 2017, 10.1097/RLI.0000000000000382.
- **Minor inconsistency:** The page says 6 patients on HDxt and 7 on MR750w, which totals 13, vs 15 subjects.

## 14. QIN-PROSTATE (TCIA) **[NEW, RETIRED]**
- **Status:** "This dataset has been retired as of 2026-04-13." Reason not stated. CONFIRMED.
- **Data:** 22 subjects. BWH (PI Fennessy). T1, T2, DWI, DCE mpMRI. DOI 10.7937/K9/TCIA.2016.fADs26kG.
- **Overlap:** POSSIBLE overlap with QIN-PROSTATE-Repeatability (same institution and program). Undocumented.
- **Use:** None, since it is retired. Record it so that copies of it in derived or aggregated datasets can be recognised.

## 15. Medical Segmentation Decathlon Task05_Prostate
- **URLs:** http://medicaldecathlon.com/ (TLS certificate error today; content taken from search summaries) and AWS https://registry.opendata.aws/msd/ (bucket `msd-for-monai`, no-sign-request).
- **Data:** 48 4D volumes (32 training, 16 testing). T2 + ADC. CG/PZ labels. Source: Radboud UMC.
- **Licence:** CC BY-SA 4.0, confirmed by the Nat Commun paper.
  - The AWS YAML link points to the CC BY 4.0 page while its text says CC BY-SA. This is a minor registry error.
- **Papers:** Simpson et al., arXiv 1902.09063. **New for the CSV:** Antonelli et al., Nat Commun 2022;13:4128, DOI 10.1038/s41467-022-30695-9.
- **Test labels:** Not released.
- **Overlap:** POSSIBLE overlap with other Radboud sets (from "a previous segmentation study"). Used as a zero-shot test set in MedRationale.

## 16. fastMRI Prostate
- **Sources:** https://fastmri.med.nyu.edu/. Paper: Tibrewala et al., Sci Data 2024;11:404, DOI 10.1038/s41597-024-03252-w.
- **Data:** 312 exams at 3T. Axial T2W + DWI, including raw k-space.
- **Labels:** PI-RADS v2.1 labels from a single reader. No pathology. Per the CSV / paper.
- **Access (CONFIRMED today):**
  - Application plus acceptance of the fastMRI Dataset Sharing Agreement, stating institution and proposed use.
  - Licence is non-exclusive, for internal research or education only.
  - No redistribution, no monetisation, no attempt to link to other datasets.
  - Personal download link; copies must be destroyed when the work is complete.
- **Size:** UNKNOWN.
- **Discrepancies vs CSV:** The CSV said "DUA text not opened". The terms are now confirmed. The "no linking to other datasets" clause matters for any cross-dataset deduplication work.

## 17. BIMCV-Prostate
- **Zenodo:** "BIMCV-Prostate-Dataset V1", 10.5281/zenodo.13254318, published 2024-08-07, modified 2026-03-31.
- **Paper:** Sci Rep 2026, 10.1038/s41598-026-42214-7 (per the CSV).
- **Counts:** 9,341 sessions, 8,441 subjects, 16 centres (Valencia), 246.7 GB.
- **Scanners:** GE 66.7%, Philips 25.1%, Siemens 8.13%. **1.5T in 63% of sessions**, 3T in 36.5%.
- **V1 sample:** 1,730 sessions with T2W, DWI and ADC → 4,663 training samples. The label totals are internally inconsistent: 4,871 positive / 3,514 negative vs 2,594 / 2,069. CONFLICTING.
- **Licence:** **CC BY 4.0 on Zenodo.** This corrects the CSV's "not stated".
- **Access:** Restricted. Survey plus a Zenodo request. **"Access to the data is temporarily suspended"** pending regulatory review by Valencian authorities. This is new and changes the CSV.
- **Overlap:** Triad lists BIMCV-Prostate with 1,501 subjects / 1,531 studies, which does not match these counts (subset or release mismatch; CONFLICTING). Used in Triad pretraining.

## 18. ProCAncer-I / ProstateNET **[NEW]**
- **Sources:** https://www.procancer-i.eu/. EU H2020 grant 952159, Oct 2020 to Mar 2025 (closed).
- **Platform:** The ProstateNET federated platform.
- **Size:** **CONFLICTING:**
  - ">17,000 cases" (search summary of project pages).
  - "over 14,000 patients and more than 9 million MRI images" (project article, 2025-08-12, CONFIRMED).
  - 13 centres, 3 vendors, 27 scanner models (search summary, INFERRED).
- **Access:**
  - Deliverable D3.7 (2022) says data will be available "after submitting a justified application, which will be evaluated by a data access committee". CONFIRMED (PDF text).
  - A 2025 MDPI paper said the data could not yet be shared (INFERRED).
  - The 2025 article says the data were integrated through a federated node into the European Cancer Imaging Initiative (EUCAIM). CONFIRMED.
  - Current public access route: UNKNOWN. No licence named.
- **Overlap:** D3.7 says "a first dataset has been released already to the PI-CAI (Prostate Imaging: Cancer AI) challenge". POSSIBLE overlap with PI-CAI (CONFIRMED statement; which cases is UNKNOWN).
- **Suitability:** Potentially large multi-vendor cohort; collaboration route only.

## 19. μ-RegPro (MR to Ultrasound Registration for Prostate Challenge; SmartTarget trial) **[NEW]**
- **Zenodo:** 10.5281/zenodo.7870105 (v1.0.0, 2023-04-27) and 10.5281/zenodo.8004388 (newer version). Challenge site https://muregpro.github.io/.
- **Data:** 108 paired T2W MR / 3D TRUS volumes from 76 patients (SmartTarget, UCLH 2014–2016). Split 65 training, 8 validation, 35 test pairs.
- **Licence:** CC BY-NC-SA 4.0. The data may be used only within the challenge's research remit and in related publications, and not commercially. CONFIRMED via search summary of the Zenodo records (INFERRED; records not opened directly).
- **Labels:** Registration labels only. No pathology released.
- **Overlap:** POSSIBLE overlap with other UCL trial cohorts.
- **Suitability:** Registration only.

## 20. CMB-PCA (Cancer Moonshot Biobank – Prostate Cancer, TCIA) **[NEW, low relevance]**
- **DOI and version:** 10.7937/25T7-6Y12. v12 dated 2026-07-02 (ongoing).
- **Counts:** 76 subjects. 26 subjects in the open radiology set (CT, PT, NM, MR, DX, RF) and 7 in a restricted head-image set.
- **Size:** 98.09 GB.
- **Licence:** Open parts CC BY 4.0. Restricted parts under the NIH Controlled Data Access Policy. Clinical and genomic data in dbGaP phs002192 (controlled).
- **MRI content:** The number and type of MR series is UNKNOWN. Most patients have advanced or metastatic disease (INFERRED). Not a diagnostic biopsy cohort.

## 21. LUND-PROBE **[NEW, radiotherapy]**
- **Paper:** arXiv 2502.04493.
- **Data:** 432 patients on MRI-only radiotherapy, plus an extended set of 35. MRI, synthetic CT, target and OAR contours, dose.
- **Hosting:** AIDA Data Hub. Terms and licence UNKNOWN.
- **Suitability:** Gland and organ segmentation only. No diagnostic labels.

---

## Overlaps and aliases

| Group / relation | Evidence | Status |
|---|---|---|
| PI-CAI public ⊇ PROSTATEx (328 cases per picai_labels; TCIA says all 204+140) | picai_labels README; TCIA PROSTATEx page | CONFIRMED overlap; count CONFLICTING |
| PROSTATEx-2, PROSTATEx_masks, PROSTATEx-Seg-HiRes (66), PROSTATEx-Seg-Zones (98), IDC/BAMF AI annotations = derived from PROSTATEx | TCIA pages; GitHub | CONFIRMED (aliases/derivatives, not independent) |
| MedRationale "Rationale dataset" = derived from PI-CAI (1,500 cases + 500 research PI-RADS reports) | project page; PMLR; GitHub | CONFIRMED derivative |
| PI-CAI public ↔ PI-CAI hidden: same centres, different cases (STOH external) | GC page (per CSV) | CONFIRMED |
| PI-CAI ↔ ProCAncer-I/ProstateNET: "first dataset released to PI-CAI" | ProCAncer-I D3.7 PDF | POSSIBLE (which cases UNKNOWN) |
| NCI-ISBI 2013 = PROSTATE-DIAGNOSIS (1.5T BMC) + PROSTATE-3T (3T RUNMC) | TCIA ISBI page; PROSTATE-3T page | CONFIRMED |
| MSD Task05, PROMISE12 (RUNMC subset), PROSTATE-3T, PROSTATEx, PI-CAI: all Radboud | MSD/PROMISE12 papers | POSSIBLE, undocumented |
| PROMISE12 UCL subset ↔ PROMIS / PICTURE / SmartTarget (μ-RegPro): all UCL | trial descriptions | POSSIBLE, undocumented |
| QIN-PROSTATE (retired) ↔ QIN-PROSTATE-Repeatability (both BWH QIN) | TCIA pages | POSSIBLE |
| UCSF-ProstateMR images used before 2026 release (Velarde 2022; Rajagopal 2023, 2024) and in arXiv 2611.04155 | UCSF GitHub; arXiv HTML | CONFIRMED prior use |
| Prostate-MRI-US-Biopsy used by Triad (pretraining), ProAI (external test), arXiv 2611.04155 (fine-tune/test) | arXiv 2502.14064 (per CSV); arXiv 2611.04155 | CONFIRMED (Triad, 2611.04155); ProAI secondary |
| Triad TriadMR-131K pretraining includes PI-CAI, PROSTATEx, BIMCV, PMUB, fastMRI, PROSTATE-DIAGNOSIS, PROSTATE-3T, Fused, PROSTATE-MRI | arXiv 2502.14064 Table 1 (per CSV) | CONFIRMED in CSV (not re-read) |
| PROMIS ≠ PROMISE12 (name confusion only) | NCITA; Zenodo | CONFIRMED distinct |
| ChiPCa is Chilean (not Chinese); not public | Sci Rep 2026 s41598-026-50355-y (search summary) | INFERRED |
| arXiv 2611.10144 ("Dataset Collections", 1,034 datasets, about 118k duplicate pairs) may document prostate cross-dataset duplicates in its Fig. 3 | arXiv abstract | UNKNOWN for prostate specifics; worth reading |

## Changes vs existing datasets.csv (summary)

1. **bimcv_prostate:** Licence changed to CC BY 4.0. Access is now "temporarily suspended". Size 246.7 GB. 63% of sessions are 1.5T. Label counts conflict internally.
2. **promise12:** Now openly hosted on Zenodo 8026660 (638 MB) with an "Other (Attribution)" licence. The CSV's "GC login required / licence unknown" is outdated.
3. **fastmri_prostate:** DSA terms confirmed: internal research/education, no redistribution, no linking to other datasets, destroy copies after use.
4. **ucsf_prostatemr:** Licence CONFLICTING (AWS CC BY 4.0 vs repo MIT). Prior use is documented (3 UCSF papers plus arXiv 2611.04155). Zenodo structure-sample record 21911166.
5. **prostate_mri_us_biopsy:** Added v1 counts, the UCLA score 0–1 caveat, and arXiv 2611.04155 use.
6. **qin_prostate_repeatability:** Added Sci Data DOI 10.1038/sdata.2018.281 and the 13 vs 15 scanner-count inconsistency.
7. **msd_task05:** Added Nat Commun DOI 10.1038/s41467-022-30695-9 and the AWS mirror.
8. **prostatex_seg_zones:** Added paper DOI 10.1109/isbi.2019.8759572 and the v1 date.
9. **prostate_mri_tcia:** "2016" is the citation year; v1 date 2011-06-30, embargo lifted 2018.
10. **New rows:** PROMIS (NCITA), ProCAncer-I/ProstateNET, μ-RegPro, QIN-PROSTATE (retired), CMB-PCA, LUND-PROBE, and the MedRationale derivative (under PI-CAI).
11. **Grouping:** PROSTATEx-2, PROSTATEx_masks, Seg-HiRes and Seg-Zones should be child rows of PROSTATEx. NCI-ISBI should be a child of PROSTATE-DIAGNOSIS + PROSTATE-3T.

## Unresolved questions

- PI-CAI ⊇ PROSTATEx count: 328 vs 344. No public case-ID mapping was found.
- Prostate158 access and licence: Zenodo shows "Open" with no licence, while Data in Brief says request-only and no sharing.
- UCSF licence (CC BY 4.0 vs MIT), patient count and storage size. Deferred to the UCSF agent.
- PROMIS: sequences and field strength, size, the exact content of the "MRI study report forms" (free text vs proforma), and whether NCITA access is open to non-UK or student applicants.
- ProCAncer-I: current access route after the project closed (EUCAIM?), and which PI-CAI cases it contributed.
- MedRationale: whether the 500 research PI-RADS reports are released, and under what licence (none found).
- BIMCV: when the access suspension will end, and the reason for the Triad count mismatch.
- PROSTATE-DIAGNOSIS: 92/87/54 subject counts; whether the report text is free text.
- PROMISE12: exact LICENSE.TXT wording and whether test masks are included.
- arXiv 2611.10144 Fig. 3: possible hash-level duplicates among prostate datasets.

## Sources (accessed 2026-12-25)

- PI-CAI images: https://zenodo.org/records/6624726
- PI-CAI labels: https://github.com/DIAGNijmegen/picai_labels
- PI-CAI GC: https://pi-cai.grand-challenge.org/ (per CSV, not re-read)
- PROSTATEx: https://www.cancerimagingarchive.net/collection/prostatex/
- PROSTATEx-Seg-Zones: https://www.cancerimagingarchive.net/analysis-result/prostatex-seg-zones/
- PROSTATEx-Seg-HiRes: https://www.cancerimagingarchive.net/analysis-result/prostatex-seg-hires/ (per CSV)
- PROSTATEx_masks: https://github.com/rcuocolo/PROSTATEx_masks (per CSV)
- Prostate-MRI-US-Biopsy: https://www.cancerimagingarchive.net/collection/prostate-mri-us-biopsy/
- UCSF GitHub: https://github.com/LarsonLab/UCSF-ProstateMR
- UCSF AWS: https://registry.opendata.aws/ucsf-prostatemr/
- arXiv 2611.04155: https://arxiv.org/abs/2611.04155 ; https://arxiv.org/html/2611.04155v1
- Prostate158 train: https://zenodo.org/records/6481141
- Prostate158 GitHub: https://github.com/kbressem/prostate158
- Prostate158 DiB: https://pmc.ncbi.nlm.nih.gov/articles/PMC9679750/ (per CSV)
- PROMIS NCITA: https://ncita.org.uk/promis-study-dataset-open-access-requests-now-available/
- PROMIS NCITA news: https://ncita.org.uk/news-release-unique-clinical-imaging-dataset-released-for-artificial-intelligence-research-to-accelerate-diagnosis-of-prostate-cancer/
- PROMIS UCL Discovery: http://discovery.ucl.ac.uk/1465136/ (search result)
- PROMIS use: https://iopscience.iop.org/article/10.1088/1361-6560/adc182 (search result)
- PROMISE12 Zenodo: https://zenodo.org/records/8026660
- PROMISE12 GC: https://promise12.grand-challenge.org/ (HTTP 403)
- PROMISE12 HF mirror: https://huggingface.co/datasets/MedOtter/PROMISE12 (search result)
- PROSTATE-DIAGNOSIS: https://www.cancerimagingarchive.net/collection/prostate-diagnosis/
- PROSTATE-3T: https://www.cancerimagingarchive.net/collection/prostate-3t/
- NCI-ISBI 2013: https://www.cancerimagingarchive.net/analysis-result/isbi-mr-prostate-2013/
- PROSTATE-MRI: https://www.cancerimagingarchive.net/collection/prostate-mri/
- Fused-MRI-Pathology: https://www.cancerimagingarchive.net/collection/prostate-fused-mri-pathology/
- QIN-PROSTATE-Repeatability: https://www.cancerimagingarchive.net/collection/qin-prostate-repeatability/
- QIN-PROSTATE: https://www.cancerimagingarchive.net/collection/qin-prostate/
- PROSTATE-Anatomical-Edge-Cases: https://www.cancerimagingarchive.net/collection/prostate-anatomical-edge-cases/
- CMB-PCA: https://www.cancerimagingarchive.net/collection/cmb-pca/
- MSD: http://medicaldecathlon.com/ (TLS error; via search) ; https://registry.opendata.aws/msd/ ; https://www.nature.com/articles/s41467-022-30695-9
- fastMRI: https://fastmri.med.nyu.edu/
- BIMCV: https://zenodo.org/records/13254318
- ProCAncer-I site: https://www.procancer-i.eu/news/an-ai-platform-integrating-imaging-data-and-models-supporting-precision-care-through-prostate-cancers-continuum/ ; https://www.procancer-i.eu/news/procancer-i-project-vision-and-results/
- ProCAncer-I D3.7: https://www.procancer-i.eu/wp-content/uploads/2022/12/ProCAncer_Del_D3.7_vf.pdf
- ProCAncer-I MDPI paper: https://www.mdpi.com/2313-433X/11/4/98 (search result)
- μ-RegPro: https://zenodo.org/records/7870105 ; https://zenodo.org/records/8004388 ; https://muregpro.github.io/ (search result)
- MedRationale: https://deep-real.github.io/prostateai.html ; https://github.com/deep-real/MedRationale ; https://proceedings.mlr.press/v267/ma25k.html ; https://pmc.ncbi.nlm.nih.gov/articles/PMC13131034/ (bot check)
- LUND-PROBE: https://arxiv.org/abs/2502.04493
- RSNA ATLAS UDA card: https://atlas.rsna.org/cards/698259d9-7186-4436-ba3f-c72f0a71684d
- ChiPCa: https://www.nature.com/articles/s41598-026-50355-y (search result)
- Dataset Collections: https://arxiv.org/abs/2611.10144 (search result)
- Triad: https://arxiv.org/html/2502.14064 (per CSV, not re-read)
