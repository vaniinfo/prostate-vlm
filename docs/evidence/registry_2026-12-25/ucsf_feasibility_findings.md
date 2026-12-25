# UCSF ProstateMR (UCSF-ProstateMR) — Documentation-Only Feasibility Findings

Prepared: 2026-12-25 (all sources accessed 2026-12-25).
Scope: public documentation, landing pages, registry metadata, tutorial-notebook source (code and markdown cells only; the committed notebook has zero stored outputs), and published papers. **No image, HDF5, CSV, label or per-patient file was downloaded or opened.** The Zenodo single-case sample (`14218541.hdf5`) and `scanner_info.csv` were NOT downloaded.

Blinding note: The published papers on this cohort contain aggregate outcome tables (ISUP and PI-RADS distributions, cancer rates). These are not patient-level, but they are deliberately **not reproduced here** so that UCSF can stay an unopened candidate validation cohort. Only the fact that such tables exist is noted.

Status labels: **CONFIRMED** = stated explicitly in an official source. **INFERRED** = a reasonable reading that no source states. **CONFLICTING** = sources disagree (both given). **REQUIRES DATA INSPECTION** = cannot be known without the data.

"Official" sources are the dataset README (S1), the AWS registry YAML/page (S2, S3), the Larson-lab release blog (S4), the tutorial notebook (S5), DataCite (S6) and Zenodo (S7). Papers (S8–S12) describe the **source cohort**. That the released files match those papers exactly is likely but not guaranteed, so I mark paper-only facts as "CONFIRMED (paper)" and note this caveat.

---

## 1. Size: examinations, patients, institutions

| Item | Value | Source | Status |
|---|---|---|---|
| Examinations | 973 prostate MRI exams | S1, S2, S3, S4, S8 | CONFIRMED |
| Unique patients | 921 patients | S8 (TMI 2024, Sec. II-A: "973 prostate MRI exams from 921 patients") | CONFIRMED (paper); the dataset docs do not state it |
| Repeat exams | Yes. S4: "Small subset of patients with multiple exams". 973 − 921 = 52 exams beyond the first per patient. S10 also reports 52 patients with multiple exams, but that is a different selection | S4, S8, S10 | CONFIRMED that repeats exist. Exact count per patient REQUIRES DATA INSPECTION (the anonymized patient ID is a per-file attribute, S1) |
| Patient identifier | An "anonymized patient identifier" is provided. Files are named by anonymized accession number. `scanner_info.csv` holds the anonymized MRN and accession | S1, S5 | CONFIRMED. Enables patient-level splitting |
| Institutions | Single institution: UCSF | S1, S2, S8 | CONFIRMED |
| Scanner vendor | GE only. S5 says "four GE scanner models", and `scanner_info.csv` lists the GE scanner model per exam | S5, S9, S10 | CONFIRMED. Model names and counts REQUIRE DATA INSPECTION |

## 2. Inclusion and exclusion criteria, dates, selection

| Item | Value | Source | Status |
|---|---|---|---|
| Date range | MRI exams January 2016 to March 2019 | S1, S2, S8, S10 (methods) | CONFIRMED. Minor CONFLICT: the S10 abstract says Jan 2015 to Nov 2019 while the S10 methods say Jan 2016 to Mar 2019. The S11 arXiv v1 preprint says "2015-2018". The final TMI paper and the dataset docs say 2016–2019 |
| Inclusion (dataset docs) | "all patients that underwent subsequent MRI/ultrasound fusion biopsy within one year at UCSF" | S1 (README), S2 | CONFIRMED |
| Inclusion (paper) | 1022 men who had prostate MRI followed by biopsy that included **both** systematic and targeted MRI/US fusion biopsy at UCSF, Jan 2016 to Mar 2019 | S8 | CONFIRMED (paper) |
| Exclusion | "prior treatment, imaging artifacts, incomplete MRI series, incomplete biopsy data or identified lesion on MRI" (S8 wording) | S8 | CONFIRMED (paper). The last clause is probably meant as "**no** identified lesion on MRI", meaning every exam has at least one MRI target (see Sec. 6). That reading is INFERRED |
| Cohort flow | 1022 identified, giving 973 exams (921 patients) | S8 (Fig. 2) | CONFIRMED (paper) |
| Consecutive? | S10 (related but differently filtered cohort, 1083 → 918) says "consecutive". S8 does not say | S10 | INFERRED for the released set |
| Population | Clinical (diagnostic) population of men referred for MRI-targeted biopsy, including men with **prior PCa history** (S4 lists "prior history of prostate cancer" as a variable; S10 includes a "known PCa" subgroup) | S4, S10 | CONFIRMED that prior-PCa men are included in the source cohort. Whether active-surveillance patients are flagged REQUIRES DATA INSPECTION |
| Biopsy-naive vs prior-biopsy | Not documented | — | REQUIRES DATA INSPECTION (may not be available) |
| MRI-negative (no-target) patients | Appear to be excluded (see exclusion criterion above). Every exam has at least one targeted biopsy result (S8) | S8 | INFERRED. This matters a lot for comparability: no PI-RADS 1–2-only, biopsy-avoided cases |

## 3. MRI sequences, protocol, scanner, coil

| Item | Value | Source | Status |
|---|---|---|---|
| Sequences released | Axial T2W, ADC, high-b-value DWI (biparametric). **No DCE** in the documented file keys | S1, S4, S5 | CONFIRMED (bpMRI). Absence of DCE CONFIRMED by the key list, which S5 calls "illustrative". Any extra keys REQUIRE DATA INSPECTION |
| Field strength | 3 T | S9 ("All MRI data was acquired on 3T MRI scanners", GE), S10 ("multiple 3-Tesla Scanners (GE Healthcare)") | CONFIRMED (paper) |
| Vendor/models | GE Healthcare, four models | S5, S9, S10 | CONFIRMED. Model names REQUIRE DATA INSPECTION (`scanner_info.csv`) |
| Endorectal coil | Mixed. Exams with and without an endorectal coil. Per-exam flag `Coil_Anno` / "presence of endorectal coil" | S1, S4, S5, S8 | CONFIRMED. S9 says UCSF scans used "primarily" an endorectal coil. Exact proportion REQUIRES DATA INSPECTION |
| Typical T2 protocol | 2D FSE, TE 102 ms, TR 6 s, about 0.35 × 0.35 × 3 mm | S9 | CONFIRMED (paper; "typical") |
| Typical DWI protocol | Either b = 600 s/mm², about 1.6 × 1.6 × 3 mm, or b = 1350 s/mm², about 2 × 2 × 3 mm. "All cases ... utilized high b-value DWI" | S9 | CONFIRMED (paper; "typical"). Whether the released `DWI_regis` b-value varies by exam (600 vs 1350) REQUIRES DATA INSPECTION, and this is important for harmonization |
| ADC b-values used | Not documented | — | REQUIRES DATA INSPECTION |
| Acquisition parameters per exam | Not documented beyond the scanner model CSV. DICOM headers are not released (HDF5 only) | S5 | REQUIRES DATA INSPECTION (may be unavailable) |

## 4. Raw vs preprocessed, formats, resolution, normalization

| Item | Value | Source | Status |
|---|---|---|---|
| Delivery | One zip `UCSF-ProstateMR.zip`, about **1.6 TB**. It contains 973 HDF5 files (0.8–9.2 GB each, about 1.8 GB average), named by anonymized accession number, plus `scanner_info.csv`. No subdirectories | S5 | CONFIRMED |
| DICOM | Not provided. HDF5 only | S5 | CONFIRMED (by format description) |
| Image arrays per file | `T2` (native T2), `ADC_regis` and `DWI_regis` (registered to T2), `T2_ADC_DWI_resample` (3 channels, "resampled to isotropic voxels"), `T2_ADC_DWI_equ` (histogram-equalized version) | S5 | CONFIRMED |
| Raw vs preprocessed | Both a native-grid T2 with ADC/DWI registered to T2 (pre-processed: registered) **and** resampled plus histogram-equalized stacks. No unregistered original ADC/DWI | S5 | CONFIRMED. Whether `T2` keeps the full acquired FOV and all slices is **open**: GitHub issue #6 asks exactly this and was unanswered at access time |
| Registration | ADC/DWI registered to T2. The source paper used Advanced Normalization Tools (ANTs) | S1, S5, S8 | CONFIRMED (that registration was done). Released-data method INFERRED from S8 |
| Matrix / voxel size | S5's key table lists `T2` as 512×512×D. The sample case loads as 256×256×22 (PR #5 corrected a stale "512×512×24" comment). Matrix therefore varies by exam. Physical voxel spacing is not documented | S5, PR #5 | CONFLICTING/variable. Spacing REQUIRES DATA INSPECTION (and spacing metadata may be absent) |
| Isotropic resample size | "isotropic voxels", size not stated. The S8 model used 1.0 × 1.0 × 2.24 mm (not isotropic) and S9 used 0.66 × 0.66 × 2.24 mm | S5, S8, S9 | REQUIRES DATA INSPECTION |
| Intensity normalization | S4: images "registered and normalized based on pixel intensity values within the prostate gland". S5: `_equ` is histogram-equalized. S8/S9: within-gland 1–99th percentile (IQR) normalization followed by z-scoring | S4, S5, S8, S9 | CONFIRMED that normalization exists. Which arrays are normalized and which are raw intensity REQUIRES DATA INSPECTION (also issue #6, open) |

## 5. Segmentations

| Item | Value | Source | Status |
|---|---|---|---|
| Whole gland | "contoured whole gland segmentation" (README). Key `SSeg_predicted_wg_proc`. S8 says the gland is "defined by a previously developed neural network segmentation model with subsequent editing by a radiologist" | S1, S5, S8 | CONFIRMED: available, and **model-predicted then radiologist-edited**. Whether `_proc` is final or dilated is **open** (issue #6) |
| Zonal (PZ/TZ) | **No zonal masks** in the documented keys. Only a per-lesion zone attribute `Lesion1_Zone` | S5 | CONFIRMED that none are listed. Absence in all files REQUIRES DATA INSPECTION |
| Lesion | README: "up to 4 lesion segmentations in the form of bounding boxes". S5 key `Lesion1_mask` ("PI-RADS lesion segmentation mask"). S8: a 2D bounding box per slice, "as small as possible while still containing the entirety of the identifiable lesion", drawn on T2WI by one of two abdominal-imaging radiology fellows **with access to biopsy results** (retrospective) | S1, S5, S8 | CONFIRMED: lesion masks are **stacked per-slice bounding boxes, not voxel-accurate contours**. Labels are **not blinded to pathology** |
| Sextant | `sextant_masks` (6 × H × W × D), "approximated". The geometric method fits an ellipse to a sagittal MIP of the gland, divides the long axis into thirds (apex, mid, base), and splits left/right at the averaged lateral boundaries | S1, S5, S8 | CONFIRMED |

## 6. Biopsy, Gleason, ISUP

| Item | Value | Source | Status |
|---|---|---|---|
| Targeted biopsy | MRI/US fusion (UroNav, Philips, per S10). Results per MRI lesion | S1, S8, S10 | CONFIRMED |
| Systematic biopsy | Non-targeted, all 6 sextants. S10 reports 12 or 14 cores with optional anterior cores | S1, S8, S10 | CONFIRMED |
| Granularity | Per-lesion (targeted), per-sextant (systematic), and an exam-level max (`MRI1_ISUP`). S8 counts 1440 lesions and 5838 sextants across 973 exams | S5, S8 | CONFIRMED |
| Grading | Gleason score converted to ISUP grade group 1–5, with **0 = benign** | S1, S8 | CONFIRMED |
| Pathologist | A single GU pathologist with more than 20 years of experience graded all specimens | S8 | CONFIRMED (paper) |
| csPCa definition used by curators | ISUP GG ≥ 2 | S5, S8, S9, S10 | CONFIRMED |
| Raw Gleason primary/secondary patterns | Not documented. Only GG appears to be released | S1 | REQUIRES DATA INSPECTION |
| Prostatectomy / follow-up | None documented. Reference standard is biopsy only | S1, S8 | CONFIRMED (absence in docs) |
| Exact attribute names for sextant and targeted grades | Only `MRI1_ISUP`, `Lesion_PIRADS` and `Lesion1_Zone` are documented. S5 says files "may include a few additional ... attributes" | S5 | REQUIRES DATA INSPECTION |

## 7. MRI-to-biopsy timing

Biopsy "within one year" of MRI is the inclusion window (S1, S2): **CONFIRMED**. The actual interval per exam is not documented as a released variable, and S10 does not report it: **REQUIRES DATA INSPECTION** (it may be unavailable).

## 8. PI-RADS

| Item | Value | Source | Status |
|---|---|---|---|
| Availability | PI-RADS for each MRI lesion (`Lesion_PIRADS`, an array) | S1, S4, S5 | CONFIRMED (per lesion) |
| Version | PI-RADS v2 | S10 ("classified according to PI-RADS V2"). S9 refers to v2.0 generally | CONFIRMED (paper). The dataset docs do not state a version. Some exams may be v2.1 (released March 2019), so this is unverified for the full date range |
| Readers | Routine clinical reads by fellowship-trained abdominal radiologists (S8). S10 says one of 16 subspecialty radiologists. Not a research re-read | S8, S10 | CONFIRMED (paper) |
| Exam-level PI-RADS | Not documented. Would need to be derived (for example, the max of the lesion scores) | S5 | INFERRED |
| Score range | Likely mostly 3–5 because exams without MRI lesions were excluded. Third-party S12 excluded PI-RADS 1–2 for "small sample sizes", and S12 used 971 of 973 exams for the PI-RADS task | S8, S12 | INFERRED. Exact distribution REQUIRES DATA INSPECTION (deliberately not taken from papers) |

## 9. Prostate volume

Per-exam `Prostate_Vol_cc` is released (S1, S5): **CONFIRMED**. Measurement method: the README does not state it. S10 says gland volume, PSA density and PI-RADS were **parsed from radiology reports** ("Radiology reports were extracted ... and parsed for PSA density, gland volume, and PIRADS scores"). This is **INFERRED** for the released variable: it is likely the radiologist-reported volume, typically ellipsoid, but the method is not stated. It is **not** stated to be derived from the released segmentation. A segmentation-derived volume could be computed from `SSeg_predicted_wg_proc` (needs voxel spacing): **REQUIRES DATA INSPECTION**.

## 10. Clinical variables (names only)

Documented attribute names (S5): `Age`, `PSA_density_ng/ml2`, `Prostate_Vol_cc`, `MRI1_ISUP`, `Lesion_PIRADS`, `Lesion1_Zone`, `Patient_Race`, `Coil_Anno`. The README (S1) also lists the anonymized patient ID. S4 also lists "prior history of prostate cancer" and "demographic data". S10 used ultrasound-visibility of lesions, but that is not listed as released.

- **Raw PSA (ng/mL)**: **not listed** anywhere. Only PSA density is listed. Whether PSA can be back-calculated as PSAD × volume, or is present as an undocumented attribute, REQUIRES DATA INSPECTION. If volume and PSAD both come from the report, PSA ≈ PSAD × volume, with rounding error.
- Prior-PCa flag attribute name: REQUIRES DATA INSPECTION.
- Prior biopsy, DRE, family history, medications: not documented.

## 11. Radiology reports

**No free-text radiology reports are released.** Only structured annotations exist (per-lesion PI-RADS, zone, boxes, grades, clinical scalars). CONFIRMED by the absence of any report field in S1/S5. In the source studies, reports were parsed internally (S10), but they are not distributed. The dataset is therefore **not suitable for authentic report-generation or image–report VLM training**. Any text would have to be templated from structured fields.

## 12. Size, access, licence, hosting

| Item | Value | Source | Status |
|---|---|---|---|
| Size | About 1.6 TB zip. 973 HDF5 files of 0.8–9.2 GB, about 1.8 GB average. "Plan for roughly 1.6 TB of local disk space if you extract" (extraction plus zip can need about 3.2 TB transiently) | S5 | CONFIRMED (1.6 TB). Transient figure INFERRED |
| Primary access | UCSF Ci2 "Datasets for Medical Imaging" portal, https://imagingdatasets.ucsf.edu/dataset/5 (DOI 10.58078/C2MW2X resolves here, HTTP 302). Access is "granted per-request through a time-limited download link". The portal is a JavaScript app and its terms text could not be read | S5, S6 | CONFIRMED: **request-gated / controlled access**. Exact registration steps and DUA text are UNKNOWN (portal not machine-readable; no account created). Other Ci2 datasets (e.g. dataset/2) require agreeing to a data-use agreement for non-commercial use (secondary source), so a DUA is likely but INFERRED |
| AWS | S3 object `arn:aws:s3:::ucsf-dmi/UCSF-ProstateMR.zip`, us-west-1, **ControlledAccess: https://imagingdatasets.ucsf.edu/dataset/5**. SNS topic `arn:aws:sns:us-west-1:905542596225:ucsf-dmi-object_created`. Not publicly listable. Registry PR #3144 was merged 2026-09-17 | S2, S3 | CONFIRMED |
| README "direct download" | The README says "can be downloaded directly by clicking" the portal URL. A commented-out block refers to an anonymous S3 bucket for a *different* dataset (`ucsf-rmac-dataset`), a template leftover | S1 | CONFIRMED. The "direct download" wording conflicts with the controlled/per-request description in S2/S5. See below |
| Licence (data) | **CC BY 4.0** per the AWS registry YAML/page. The Zenodo single-case sample is also CC BY 4.0 | S2, S3, S7 | CONFIRMED for the AWS listing. The **Ci2 portal's own terms/DUA are unverified** and may add conditions (e.g. no re-identification, non-commercial). Treat as CONFLICTING/UNVERIFIED until the portal terms are read |
| Licence (code repo) | MIT (copyright 2026 UCSF Peder Larson Research Group). This covers the repository code and tutorial, **not** the data | S1 LICENSE | CONFIRMED |
| DataCite metadata | Publisher "UCSF Ci2 Datasets for Medical Imaging", 2026, registered 2026-07-09. The rightsList is **empty** (no licence in the DOI metadata) | S6 | CONFIRMED |
| Citation requirement | README gives the dataset citation (Larson PEZ, Rajagopal A, Abtahi M, Velarde N, Simko JP, Nguyen HG, Westphalen AC, Magudia K. *UCSF ProstateMR: UCSF Prostate MRI Dataset.* UCSF Ci2, doi:10.58078/C2MW2X, 2026). CC BY requires attribution. Note that the DataCite creator list differs (it includes Hope TA, not Abtahi) | S1, S6 | CONFIRMED (minor author-list CONFLICT) |
| Zenodo sample | Record 21911166, "UCSF-ProstateMR: Single Example Case", v1, published 2026-08-13, one file `14218541.hdf5` (927.1 MB), CC BY 4.0. **Not downloaded** (it is patient-level) | S7 | CONFIRMED |
| Release/announcement | Blog dated 31 Aug 2026 | S4 | CONFIRMED |
| Contact | peder.larson@ucsf.edu | S2 | CONFIRMED |

## 13. Published research using this dataset or the same cohort

**All prior UCSF in-house work on 2016–2019 UCSF fusion-biopsy MRI should be presumed to overlap the released data.** The "public in 2026" release does not mean "unused before 2026".

| # | Publication | Year | Use of UCSF data | Overlap |
|---|---|---|---|---|
| P1 | Velarde N et al. *US lesion visibility predicts clinically significant upgrade of prostate cancer by systematic biopsy.* Abdom Radiol 47(3):1133–41. doi:10.1007/s00261-021-03389-x (PMC8863714) | 2022 (online 2021) | Clinical statistics on 918 patients (first exam per patient; 1083 identified, Jan 2016–Mar 2019). No imaging AI | Same source cohort (listed by the dataset authors) |
| P2 | Rajagopal A et al. *Federated learning with research prototypes ... diverse histopathology.* Acad Radiol 30(4):644–57. doi:10.1016/j.acra.2023.02.012 (PMC10869141) | 2023 | Training/validation/test for UCNet with **UCLA in-house data** (Siemens, mostly no endorectal coil) via federated learning. "1400+" exams from two sites | Same cohort. Also note UCLA in-house data, not necessarily the TCIA Prostate-MRI-US-Biopsy collection (unverified) |
| P3 | Rajagopal A et al. *Mixed supervision of histopathology improves prostate cancer classification from MRI.* IEEE TMI 43(7):2610–22. doi:10.1109/TMI.2024.3382909 (PMC11361281). Preprint arXiv:2212.06336 (2022) | 2024 | Primary cohort paper: **973 exams / 921 patients**. Patient-level split 679/96/198 (train/val/test). Code at gitlab.com/abhe/PCa-Mixed-2023 | Identical exam count. Effectively the descriptor paper |
| P4 | Rajagopal A, Magudia K, Larson PEZ. US Patent Application US20230410301A1 | 2023 | ML for tumour identification/grading | Presumed same data |
| P5 | Saha A et al. (PI-CAI consortium incl. Magudia K, Larson PEZ, Rajagopal A, Nguyen H, Velarde N as collaborators). *SCARLET-1.* Radiology 2026;321(1):e262081. doi:10.1148/radiol.262081 (PMID 42867371). Protocol arXiv:2508.03762 | 2026 | **UCSF data are in the "Secondary Training and Internal Testing Cohort"** of PI-CAI-2B. The protocol names "University of California, San Francisco Medical Center" among the centres and says ethnicity was recorded for "the 2435 examinations from University of California, San Francisco Medical Center and Northwestern University". 9264 secondary-cohort cases plus 9107 PI-CAI cases = 18,371 training. External testing was **only** PRIME, STHLM3-MRI and IP1-PROSTAGRAM | **CONFLICTING:** the Larson blog (S4) says PI-CAI approached them "to contribute our dataset as an external validation dataset", but the SCARLET-1 protocol and abstract place UCSF in training/internal testing (26 training/internal cities vs 20 external cities from three trials). Whether the UCSF cases used match the released 973, and whether any were in the 1000-case held-out internal test rather than training, is UNKNOWN. **Treat UCSF as possibly in PI-CAI-2B training.** The same protocol lists **UCLA Medical Center** in the same secondary training cohort |
| P6 | Park S, ..., Margolis D, Sabuncu MR, Kim H. *Improving PI-RADS Prediction and Prostate Cancer Detection from Multiparametric MRI with Anatomical Guidance.* arXiv:2611.04155 (Weill Cornell / Cornell Tech) | 2026 (Nov 3) | Uses UCSF-ProstateMR as an external dataset for **fine-tuning** and test. Splits 678/98/195 (971) for PI-RADS and 680/98/195 (973) for csPCa. Also used Prostate-MRI-US-Biopsy (UCLA/TCIA). Weights on HuggingFace (spark-25/prostate-anatomy-guidance-ai) | **Confirmed fine-tuning use** of the released dataset by a public model |

Tutorial S5 also states: "This dataset has also been used in the PI-CAI project."

Not found: any use in ProViCNet, ProFound, MedSigLIP, MedGemma, BiomedCLIP or OpenCLIP documentation. That search was not exhaustive in this pass, so treat these as "not indicated", **not** "verified absent". Since the data had no public release before Aug 2026 and was request-gated after that, web-scraped training (OpenCLIP/BiomedCLIP) is unlikely. Collaborative (non-public) sharing, as with PI-CAI, did occur.

## 14. Recommended splits, challenges, known issues

- **No official split** is published with the dataset. P3 used a patient-level 679/96/198 split, which is not released as a file per the docs. P6 used its own 678/98/195-type split. Status: CONFIRMED no official split. P3's split assignment is UNKNOWN.
- **Suggested challenge (S5):** csPCa prediction with mixed supervision. Input `T2_ADC_DWI_equ` cropped to the gland mask. Labels `MRI1_ISUP` (case) and `Lesion1_mask`. Metric AUC for ISUP ≥ 2.
- **Known challenges stated (S5):** heterogeneity across four GE scanner models, class imbalance, multi-site generalization.
- **Known issues/errata:**
  - Issue #6 (open) asks whether `_proc` masks are final or dilated, and whether T2 keeps the full FOV and slices or was normalized using the mask.
  - PR #5 corrected the shape comments (512×512×24 → 256×256×22).
  - The README's commented-out S3 command references another dataset's bucket.
  - The README says "direct download" while the registry says controlled access.
  - The README key table says 512×512×D while the sample is 256×256.
  - The repository was generated from the UCSF-RMaC template (S1).
- S8 says lesion boxes were drawn **with knowledge of biopsy results**. This is a label-leakage caveat for any localization evaluation.

---

## Discrepancy check against Phase-1 notes

| Phase-1 claim | Verdict |
|---|---|
| 973 exams (01/2016–03/2019) | CONFIRMED (S1, S2, S8). Minor date conflict in the P1 abstract and the P3 preprint only |
| all with MRI/US fusion biopsy within 1 year | CONFIRMED (S1, S2). P3 adds that all had **both** targeted and systematic biopsy |
| registered T2, ADC, high-b DWI | CONFIRMED (S1, S5). Add: also isotropic-resampled and histogram-equalized 3-channel stacks; HDF5 only, no DICOM |
| whole-gland contour | CONFIRMED. Add: NN-predicted then radiologist-edited (S8) |
| lesion bounding boxes (≤4) | CONFIRMED (S1). Add: per-slice boxes drawn with biopsy knowledge (S8) |
| approximate sextant segmentations | CONFIRMED (geometric ellipse method, S8) |
| PI-RADS provided | CONFIRMED, per lesion. Version v2 per S10 (unverified for all) |
| targeted + systematic sextant biopsy results | CONFIRMED |
| ISUP/Gleason grade (0 = benign) | CONFIRMED. Raw Gleason patterns not documented |
| PSA density, endorectal coil, prostate volume, age, anonymized patient ID, race | CONFIRMED (S1, S5). **Add:** raw PSA is **not** listed; prior-PCa history (S4); 921 unique patients (S8). Volume method not stated (likely report-derived, S10) |
| controlled access on AWS registry vs direct download via UCSF portal | PARTLY WRONG. The AWS S3 object is controlled **via** the UCSF portal (`ControlledAccess` → imagingdatasets.ucsf.edu/dataset/5). Access is per-request with a time-limited link (S5). The README's "direct download" wording is misleading. The portal is the gate in both routes |
| CC BY 4.0 on AWS registry | CONFIRMED on AWS (and the Zenodo sample). DataCite has no rights statement. Portal DUA terms unverified. GitHub MIT applies to code only |

## Main open questions (cannot be resolved without the portal terms or the data)

1. Exact portal access terms/DUA (non-commercial? no redistribution? no re-identification?). These need to be read on the portal by a human; requires login or acceptance.
2. Voxel spacing, b-value per exam, the resampled grid size, and which arrays are raw vs normalized (issue #6).
3. Whether `_proc` masks are dilated (issue #6).
4. Raw PSA availability, the attribute names for sextant and targeted grades, and the prior-PCa flag.
5. Exam-level negative definition: MRI-negative men appear excluded, so the negatives are benign or GG1 **biopsied, MRI-positive** cases.
6. Whether the released 973 exams overlap the UCSF cases used to train PI-CAI-2B (SCARLET-1), and the P3 split membership.
7. PI-RADS version per exam (v2 vs v2.1).

## Sources (all accessed 2026-12-25)

- S1. GitHub LarsonLab/UCSF-ProstateMR: README, LICENSE, file tree, issues #1–#6 / PRs. https://github.com/LarsonLab/UCSF-ProstateMR ; raw README https://raw.githubusercontent.com/LarsonLab/UCSF-ProstateMR/main/README.md ; issue #6 https://github.com/LarsonLab/UCSF-ProstateMR/issues/6 ; PR #5 https://github.com/LarsonLab/UCSF-ProstateMR/pull/5
- S2. AWS Open Data Registry YAML. https://raw.githubusercontent.com/awslabs/open-data-registry/main/datasets/ucsf-prostatemr.yaml ; PR #3144 https://github.com/awslabs/open-data-registry/pull/3144
- S3. AWS registry page. https://registry.opendata.aws/ucsf-prostatemr/
- S4. Larson lab blog "Sharing Our Prostate MRI Dataset" (K. Magudia, 31 Aug 2026). https://larsonlab.github.io/UCSF-ProstateMR/
- S5. Tutorial notebook (source cells only; no stored outputs). https://github.com/LarsonLab/UCSF-ProstateMR/blob/main/tutorials/get-to-know-a-dataset_UCSF-ProstateMR.ipynb
- S6. DOI 10.58078/C2MW2X → https://imagingdatasets.ucsf.edu/dataset/5 (JavaScript portal, content not readable). DataCite metadata https://api.datacite.org/dois/10.58078/C2MW2X
- S7. Zenodo single-case sample landing page (file not downloaded). https://zenodo.org/records/21911166
- S8. Rajagopal A et al., IEEE TMI 2024, doi:10.1109/TMI.2024.3382909. https://pmc.ncbi.nlm.nih.gov/articles/PMC11361281/ ; preprint https://arxiv.org/abs/2212.06336
- S9. Rajagopal A et al., Acad Radiol 2023, doi:10.1016/j.acra.2023.02.012. https://pmc.ncbi.nlm.nih.gov/articles/PMC10869141/ (full text via Europe PMC REST)
- S10. Velarde N et al., Abdom Radiol 2022, doi:10.1007/s00261-021-03389-x. https://pmc.ncbi.nlm.nih.gov/articles/PMC8863714/
- S11. SCARLET-1: Saha A et al., Radiology 2026;321(1):e262081, doi:10.1148/radiol.262081, PMID 42867371 (abstract via NCBI E-utilities). Protocol arXiv:2508.03762 https://arxiv.org/abs/2508.03762 (PDF pp. 1–3, Patient Cohorts). Code https://github.com/DIAGNijmegen/scarlet_ai
- S12. Park S et al., arXiv:2611.04155 (2026). https://arxiv.org/abs/2611.04155 , https://arxiv.org/html/2611.04155
- Secondary (Ci2 DUA practice for another dataset): https://pmc.ncbi.nlm.nih.gov/articles/PMC11294954/ (UCSF-ALPTDG, imagingdatasets.ucsf.edu/dataset/2)
