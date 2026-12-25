# External dataset verification: Prostate-MRI-US-Biopsy (UCLA)

> Dataset roles, licences and overlap for all datasets are now tracked in the central [DATASET_REGISTRY.md](DATASET_REGISTRY.md). This page remains the detailed verification record for Prostate-MRI-US-Biopsy (2026-12-21).

**Purpose.** Check the claims about Prostate-MRI-US-Biopsy in `DATASETS.md` before
we download it. The planned role is an **external test set** for models developed
on PI-CAI public.

**Date checked:** 2026-12-21. **Status:** only metadata was checked. No imaging,
STL or ultrasound data has been downloaded.

**Method.**
- Read the TCIA collection page.
- Downloaded four public metadata spreadsheets and analysed them locally with
  `python -I`. They are stored in the git-ignored
  `data/raw/prostate_mri_us_biopsy/metadata/`.
- Queried the NCI Imaging Data Commons (IDC) metadata index with
  `idc-index` 0.14.0 (IDC data release **v26**). The only download call was a
  size calculation (`dry_run=True`).
- Read the related papers listed under Sources.

**Patient data.** This report contains aggregate counts only. It has no patient
identifiers and no per-patient rows.

**Labels used below.**
- **[S#]** points to a numbered source in the Sources list at the end.
- **[A]** marks counts we computed from the downloaded spreadsheets
  ([S2]–[S5]) or the IDC index ([S6]).
- **UNVERIFIED** marks anything we could not confirm.

## 0. Claims in DATASETS.md vs what we found

| Claim in DATASETS.md | Verdict | Evidence |
|---|---|---|
| 1,151 patients | ✔ | TCIA page [S1]; manifest digest: 1,151 patients [A] |
| 2,799 studies | ✔, but the count mixes modalities | 2,799 = 1,037 MR studies + 1,762 US "studies" [A] |
| T2W mostly 3D | ✔ | 957/1,017 T2 series are 3D (`MRAcquisitionType`) [A, S6] |
| ADC + high-b for 837 | ✔ | 837 patients have DWI-derived series, all from the v2 release (2023) [A] |
| 3D TRUS | ✔ | [S1] |
| Target ROIs as STL | ✔, and also available as DICOM SEG on MR (see §6) | [S1], [S7] |
| Per-core Gleason | ✔ | Biopsy spreadsheet [S2] |
| UCLA 1–5 score, not PI-RADS | ✔ | Scores run from 0 to 5; 0 and 1 may mean "non-malignant or unscorable" [S1] |
| Open on TCIA | ✔ | No account needed [S1, S9] |
| ~80 GB | ✔ (80.21 GB), **but 68 GB of it is ultrasound** | [S1]; [A] |
| CC BY 4.0 | ✔ | [S1], every series in the manifest [A], IDC [S6] |
| "All MRI at 3 T Siemens" (TCIA page text) | ✘ **Not exactly** | 132 MR series (44 T2) are at 1.5 T, and 102 MR series are GE or Philips (imported studies) [A, S6] |

## 1. Access, licence, version

| Item | Finding | Source |
|---|---|---|
| Licence | CC BY 4.0, for the images and for the IDC-derived annotations | [S1], [S6], [S7], [S8] |
| Registration or DUA | None. Data can be downloaded without a TCIA account. Users must follow the TCIA Data Usage Policy: no attempts to re-identify participants, and the dataset DOI must be cited. | [S9] |
| Required citation | Natarajan S, Priester A, Margolis D, Huang J, Marks L. (2020). *Prostate MRI and Ultrasound With Pathology and Coordinates of Tracked Biopsy (Prostate-MRI-US-Biopsy)* (version 2). TCIA. doi:10.7937/TCIA.2020.A61IOC1A | [S1] |
| Additional citations if used | Ciausu, Clunie, Fedorov (2023), doi:10.5281/zenodo.10069910 (DICOM SEG/M3D conversions). Van Oss et al. (2024), doi:10.5281/zenodo.8345959 (BAMF AI prostate segmentations). | [S6], [S7], [S8] |
| Current version | **Version 2, updated 2023-10-20.** It added ADC and high-b DWI for 837 participants. Version 1 was dated 2020-09-17 and contained T2 + US only. | [S1] |
| IDC mirror | Available as `collection_id = prostate_mri_us_biopsy` in IDC v26. Series counts match TCIA (MR 3,057, US 1,762). | [S6] |

## 2. Size by modality

All sizes are in decimal GB, from the TCIA manifest digest [S3]. IDC series sizes
are identical [S6].

| Part | Series | Patients | Size |
|---|---|---|---|
| **US** (3D TRUS, one multi-frame series per biopsy session) | 1,762 | 1,151 | **67.96 GB** |
| **MR** (all) | 3,057 | 842 | **11.65 GB** |
| – T2W | 1,017 | 842 | 9.65 GB |
| – ADC | 1,020 | 837 | 1.00 GB |
| – high-b (calculated b≈1400, or acquired 1350–2000) | 996 | 813 | 0.96 GB |
| – other DWI (multi-b or unclear) | 24 | 24 | 0.05 GB |
| IDC SEG: prostate + lesion masks rasterised on MR (from STL) | 2,328 | 842 | 1.41 GB |
| IDC M3D: original STL wrapped in DICOM (MR only) | 2,328 | 842 | 0.35 GB |
| IDC SEG: BAMF AI prostate masks on T2 | 898 (817 T2 series) | — | 0.26 GB |
| TCIA STL zip (MR and US surfaces), via Aspera | — | — | 274 MB |
| TCIA biopsy overlays zip (3D Slicer scenes), via Aspera | — | — | 333 MB |
| Spreadsheets (biopsy, target, manifest digest) | — | — | about 5.5 MB |

Sequence classes come from matching keywords in `SeriesDescription` [A]. That
classifier is **heuristic**, and the Phase 2 loader must check it (see §7).

### Most common MR `SeriesDescription` values

From IDC v26 [S6] (n = number of series):

| SeriesDescription | n | | SeriesDescription | n |
|---|---|---|---|---|
| t2_spc_rst_axial obl_Prostate | 817 | | ADC (10^-6 mm²/s) | 10 |
| ep2d-advdiff-3Scan-4bval_spair_std_ADC | 684 | | ep2d_diff_b0_100_400_800__ADC_DFC | 10 |
| ep2d-advdiff-3Scan-4bval_spair_std_CALC_BVAL | 603 | | ep2d_diff_b0_100_400_800__CALC_BVAL_DFC | 10 |
| …_std_CALC_BVAL_DFC | 149 | | AX_T2 | 10 |
| …_std_ADC_DFC | 146 | | ep2d_diff_b1400 | 9 |
| …_std_CALC_BVAL_DFC_MIX | 73 | | _CALC_BVAL | 9 |
| …_std_ADC_DFC_MIX | 73 | | AX T2 | 8 |
| t2_spc_rst_axial_Prostate | 67 | | _ADC | 7 |
| ep2d-advdiff-3Scan-1400bval_spair | 31 | | Apparent Diffusion Coefficient (mm2/s) | 7 |
| t2_spc_tra_p2_rst_axial_Prostate | 30 | | ep2d_diff_b0_100_400_800_ADC | 7 |
| ep2d-advdiff-3Scan-b value 1400 | 24 | | AX DIFF EP2D / AX DIFF EP2D_ADC | 5 / 5 |
| t2_spc_rst_axial_p2 | 23 | | AX OBL T2 BLADE SMFOV | 5 |
| ep2d-advdiff-3Scan-1400 bval_spair_std_TRACEW | 15 | | eDWI 3 b-value 50,400,1400 | 5 |
| ep2d_diff_b0_100_400_800_1400_ADC / _CALC_BVAL | 11 / 11 | | t2_spc_tra_p2_rst_axial obl_Prostate | 5 |

There are 136 distinct MR descriptions in total [S3].
- `CALC_BVAL` means a scanner-computed high-b image. The TCIA page says this is
  "most commonly … 1400" [S1].
- The DICOM `DiffusionBValue` tag is **empty for 998 of 1,020 non-ADC DWI
  series** [S6]. The b-value therefore has to be inferred from the series
  description.
- The "DFC" and "MIX" suffixes are Siemens distortion-correction and composed
  variants. Some studies have more than one high-b or ADC variant: 8 studies
  have 2 ADC series [A]. One series per study must be chosen by a documented rule.

## 3. Identifiers and linkage

| Item | Finding | Source |
|---|---|---|
| Patient ID | `Prostate-MRI-US-Biopsy-NNNN` (4-digit anonymised number). The same ID appears in DICOM `PatientID`, the spreadsheets and STL file names. | [S1], [A] |
| MR exam | DICOM StudyInstanceUID. **1,037 MR studies from 842 patients.** MR studies per patient: 1 → 689, 2 → 123, 3 → 22, 4–6 → 8. Every MR study has exactly one T2 series. | [A] |
| Biopsy session | Identified by the **US SeriesInstanceUID**: 1,761 sessions from 1,150 patients. Sessions per patient: 1 → 768, 2 → 226, 3 → 100, 4–6 → 56. The median is 15 cores per session (range 1–25). | [A] |
| MR ↔ biopsy link | Each biopsy core row carries `Series Instance UID (MRI)`, which is the **T2** series UID. It is present for 1,264/1,761 sessions (~72%) and covers 1,017/1,037 MR studies. **308 patients have no MRI-linked biopsy at all** (US-only, or MRI not registered). | [S1], [A] |
| MR ↔ target link | Target sheet: `seriesInstanceUID_MR` (T2) + `Target No.` + `seriesInstanceUID_US`. Rows are repeated for each US session, giving 1,617 rows for **1,313 unique MR targets** from 840 patients. | [A] |
| Dates | Dates are de-identified. MR series dates fall in 2004–2011 and US dates in 2006–2011. These are probably shifted dates (UNVERIFIED). | [A] |
| **Biparametric-complete** (T2 + ADC + high-b in the same study) | **974 studies / 799 patients.** T2 + ADC: 993 studies. | [A] |

## 4. Pathology reference standard

- **Biopsy type** [S1]: MRI–US **fusion biopsy** on the Artemis system (Eigen),
  usually combined with a 12-core systematic template. Patients were
  consecutive men at UCLA who had or planned a standard-of-care biopsy.
- **Prostatectomy:** none is provided in this collection. The TCIA page
  describes only biopsy pathology [S1]. ✘ No whole-mount reference.
- **Biopsy spreadsheet** `TCIA-Biopsy-Data_2020-07-14.xlsx` [S2]: 24,783 rows
  (one row per core) × 25 columns. The columns are:
  - `Patient Number`, `Series Instance UID (US)`, `Series Instance UID (MRI)`
  - `PSA (ng/mL)`, `Prostate Volume (CC)`
  - `Primary Gleason`, `Secondary Gleason` (blank = benign)
  - `Cancer Length (mm)`, `% Cancer in Core`
  - `Core Fragment #1–#3 Tissue Length (mm)`
  - `Bx Tip/Base X/Y/Z (MRI Coord)` (`-1000` = missing)
  - `Bx Tip/Base X/Y/Z (US Coord)`
  - `Core Label`
- **`Core Label` values** [A]:
  - `TARGET OR PRIOR POSITIVE` (9,209 cores)
  - 12 systematic sextant/lateral labels (about 1,200–1,600 each)
  - `EXTRA` (6)
  - ⚠ The targeted label **also includes re-sampling of previously positive
    sites**. It is not purely MRI-targeted.
- **Core-level grade groups**, computed from primary + secondary Gleason [A]:
  benign 19,710; GG1 2,877; GG2 1,471; GG3 357; GG4 206; GG5 162.
- **Target spreadsheet** `Target-Data_2019-12-05-2.xlsx` (the v2 file,
  133.78 KB) [S4]: 1,617 rows × 6 columns.
  - Columns: `UCLA Score (Similar to PIRADS v2)`, `ROI Volume (cc)`,
    `Target No.`, `seriesInstanceUID_US`, `seriesInstanceUID_MR`, `Patient ID`.
  - The older file `Target-Data_2019-12-05.xlsx` [S5] has 4 extra UCLA-0 rows
    (1,621 rows).

## 5. Deriving csPCa (ISUP/GG ≥ 2)

**Exam level (proposed).** For each T2 series:
1. Take all cores whose `Series Instance UID (MRI)` equals that series.
2. Compute the grade group of each core (3+4 → GG2, 4+3 → GG3, 8 → GG4, 9–10 → GG5).
3. Set label = max GG ≥ 2.

Results [A]:
- 549 of 1,017 linked exams are csPCa.
- Among the 799 bp-complete patients: 446 csPCa (patient-level max).
- Of the 549 csPCa exams, 300 were found **only** by `TARGET OR PRIOR POSITIVE`
  cores and 49 **only** by systematic cores. 96 exams have no systematic cores.

**Patient level, any session** (1,150 patients) [A]:
- csPCa 551; GG1 max 285; benign 314.

**⚠ Timing.** One MRI can be linked to up to 4 biopsy sessions.
- MRI → biopsy gap: median 30 days (IQR 11–151); 303 linked sessions are more
  than 180 days later; maximum 1,697 days [A]. These are likely
  active-surveillance re-biopsies (UNVERIFIED).
- **Recommendation:** label each exam from the first linked biopsy session
  within a fixed window (e.g. ≤ 180 days). Report a sensitivity analysis using
  all sessions.

**Lesion (target) level.**
- Each MR target has a UCLA score [S4]. Unique MR targets by score [A]:
  0 → 11, 1 → 95, 2 → 33, 3 → 510, 4 → 404, 5 → 260.
- The spreadsheets have **no column linking a core to a target number**.
- Proposed lesion label: GG of targeted cores whose MRI-space trajectory passes
  through or near the target mask. This needs geometry, and the registration
  error is about 3–4 mm (US ROIs) [S1]. It must be treated as a derived,
  approximate label.
- 1,143 of 18,176 MRI-linked core rows have `-1000` MRI coordinates [A].
- ⚠ **46 MR targets have inconsistent UCLA scores** across their duplicate
  (per-US-session) rows [A]. A resolution rule is needed (e.g. take the maximum
  and flag the case).

**UCLA score meaning.** A Likert-like 1–5 radiologist suspicion score that
"predates but is similar to PI-RADSv2". Scores 0–1 may mean non-malignant
morphology or an unscorable case. "Only scores of 2 or higher should be
considered to correlate with risk" [S1]. **It is not PI-RADS and is not
pathology.**

UCLA score vs exam csPCa (max target score per exam, n = 1,017) [A]:

| Max UCLA | csPCa | not csPCa |
|---|---|---|
| 0–1 | 12 | 19 |
| 2 | 3 | 8 |
| 3 | 136 | 234 |
| 4 | 189 | 156 |
| 5 | 208 | 50 |
| no target | 1 | 1 |

**Negatives differ from PI-CAI.**
- **Every** patient here was biopsied. Only 2 linked exams have no target, and
  only about 31 have a maximum UCLA score ≤ 1 [A].
- No negatives are defined as "MRI-negative, not biopsied". PI-CAI does have
  those: PI-RADS ≤ 2 negatives without histology [S10].
- This is a **biopsy-referral cohort that is enriched for suspicious MRI**.
  Specificity and AUROC will not be directly comparable to PI-CAI.

## 6. Lesion and gland annotations

| Annotation | Space | Form | Count | Source |
|---|---|---|---|---|
| MR target ROIs | **MR (T2)**, traced manually by a radiologist on mpMRI | STL (TCIA zip); also **DICOM SEG voxel masks + M3D** in IDC | 1,311 lesion SEGs on 1,012 T2 series (the IDC description says 1,317 targets) | [S1], [S6], [S7] |
| US target ROIs | US. Derived from the MR ROI by non-rigid registration (~3–4 mm error). The STL has an axis-permutation transform applied. | STL (TCIA zip only) | not counted | [S1] |
| Prostate gland, MR | T2, semi-automatic (Eigen ProFuse) | STL; DICOM SEG in IDC | 1,017 | [S1], [S7] |
| Prostate gland, MR (AI) | T2, nnU-Net (BAMF/AIMI); about 10% reviewed by a radiologist | DICOM SEG | 898 SEG on 817 T2 series | [S8], [S6] |
| Prostate gland, US | US | STL | not counted | [S1] |
| Zonal (PZ/TZ) masks | — | **not available** | — | [S1], [S6] |

**Voxel lesion masks exist only on T2.** There are none on ADC or DWI. To use
them with ADC and high-b, the masks must be resampled to the DWI grid:
T2 is about 0.66 × 0.66 × 1.5 mm, while DWI is about 1.6 × 1.6 × 3.6 mm with
20 slices [S6, S1]. Possible motion between T2 and DWI is not corrected. The
geometric accuracy of the IDC rasterisation has **not been checked by us**
(UNVERIFIED).

## 7. Suitability as an external test set for PI-CAI-trained models

| Factor | Prostate-MRI-US-Biopsy | PI-CAI public | Impact |
|---|---|---|---|
| Institution / country | UCLA, USA [S1] | Dutch centres (RUMC, ZGT, …) [S10] | True geographic external test |
| Vendor / field strength | MR series by vendor: Siemens 2,954, GE 77, Philips 25. Siemens models: Skyra/Skyra_fit 2,231, Prisma_fit 187, Vida 191, Verio 123, Trio 99, Avanto 120. Field strength: 3 T for most; 1.5 T for 132 series (44 T2) [S3, S6]. | 5 Siemens + 2 Philips scanners [S10] | Mostly Siemens on both sides; low vendor shift |
| T2W | **3D T2 SPACE, 0.66 mm in-plane, 1.5 mm slices, about 60 slices** (957 3D vs 57 2D) [S6] | Mostly 2D axial TSE (from our PI-CAI notes; re-check in Phase 2) | **Major domain shift**: through-plane resolution and contrast differ, so resampling is required |
| DWI | b = 0/100/400/800 acquired; calc b≈1400; 1.6 × 1.6 × 3.6 mm; some ADC recomputed offline in MATLAB, with private tags (0019,xxxx)/(0043,xxxx) possibly altered [S1] | HBV + ADC (.mha) | Similar b-values; ADC scaling must be checked (e.g. `ADC (10^-6 mm²/s)` vs `(mm2/s)` descriptions) |
| Coil | Phased array; endorectal coil in a subset (36 MR series belong to studies described "W ENDORECTAL COIL") [S1, A] | No endorectal | Small subgroup; flag it |
| Population | Biopsy cohort, re-biopsies and likely active surveillance; median PSA 6.4; median gland volume 46 cc; median age 66 [A] | Screening/diagnostic, including unbiopsied MRI-negatives | Prevalence and spectrum differ |
| Reference standard | Fusion + systematic biopsy only (no RP) [S1] | Biopsy or RP; ISUP ≥ 2 [S10] | Same threshold, different sampling; biopsy can miss csPCa |
| Lesion labels | Radiologist ROI (whether cancer is present or not) + UCLA score; core-level GG | csPCa lesion masks (ISUP ≥ 2) | **Not equivalent.** UCLA ROIs are suspicious regions, not confirmed csPCa. Lesion-level detection metrics need derived labels. |
| Sequence availability | bp-complete for 799/842 MR patients | bpMRI for all | Use the bp-complete subset for bpMRI models |

**Verdict.** The dataset is suitable for **exam- or patient-level csPCa
classification** external testing on the bp-complete subset, with these
documented caveats:
- 3D T2
- biopsy-only reference standard
- no unbiopsied negatives
- label timing

It is **only conditionally suitable** for lesion-level evaluation, because no
voxel csPCa masks exist.

## 8. Overlap and pretraining leakage

**Patient overlap with PI-CAI.** None is expected. The sources are disjoint
institutions: UCLA [S1] versus Dutch centres [S10]. We found no source
reporting shared patients. Formal overlap cannot be proven because IDs are
anonymised.

Within TCIA/IDC, the collection lists no related collections [S1]. The IDC
derived annotations are conversions of the same data, not new patients
[S7, S8].

**Use in model pretraining or development:**

| Model / study | Use of Prostate-MRI-US-Biopsy | Source |
|---|---|---|
| Triad (3D MRI foundation model) | **Pretraining** corpus. Listed as 1,994 / 837 / 1,184; column meanings not confirmed. 837 matches the DWI subset. *Added 2026-12-21: Table 1 columns are "Series Number", "Subjects", "Studies"; PI-CAI Challenge (5,995 / 1,476 / 5,995) is also in Triad pretraining (see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)).* | [S11] |
| VoxForge (3D foundation model, arXiv 2611.25309) | **Pretraining** corpus: 3,057 volumes / 842 subjects, i.e. all MR | [S12] |
| ProViCNet (Stanford, prostate FM) | **External validation** (C4: 1,154 scans / 760 patients), not training. *Added 2026-12-21: the authors' unreleased PSA+AI logistic model was fitted and evaluated on C1, C3 (PI-CAI) and C4 (UCLA); the released network was not trained on UCLA but has been evaluated on it by its authors (see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)).* | [S13] |
| ProFound (UCL) | ~~PI-CAI, PROSTATEx and private trial data. No evidence of UCLA data, but its full data list was not read (UNVERIFIED).~~ *Corrected 2026-12-21: the paper (arXiv 2603.03961 §2.1) lists PI-CAI challenge (1,500 patients), "TCIA" (863 patients, collections not named; the cited DOI is PROSTATE-MRI, 26 subjects), ReIMAGINE Risk (491) and a private multi-institute set (2,146). PROSTATEx is not named. Overlap with Prostate-MRI-US-Biopsy is **UNKNOWN** (see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)).* | [S14] |
| MedSigLIP / MedGemma | Model card names no prostate MRI and no TCIA collection. It does include an unspecified "de-identified CT and MRI" radiology dataset (UNVERIFIED content). | [S15] |
| BiomedCLIP (PMC figures) | Not checked in detail. Image-level leakage is unlikely (UNVERIFIED). | — |
| Other papers (Frontiers Oncol 2026; Sci Rep 2026) | Used as external validation or training alongside PI-CAI | [S16] |

**Implication.** A model initialised from Triad or VoxForge has seen these
images during self-supervised pretraining. The test would then not be clean
"external" data for that model. Report this explicitly in Phase 3.

## 9. Disk space

- Full collection: 80.21 GB [S1].
- Recommended subset (below): about **13.1 GB** (IDC dry-run: 13.07 GB).
- Even the full collection fits easily on D: (about 6 TB free, per the caller).
- ⚠ idc-index defaults to a temp directory on C:. Set the download directory
  explicitly on D:.

## 10. Recommended download selection (not executed)

**Selection:**
- **All MR series:** 3,057 series, 11.65 GB. Sequence filtering happens later,
  because ADC and high-b variants must be chosen per study.
- **IDC MR-space DICOM SEG** (`prostate_mri_us_biopsy_dicom_annotations`,
  Modality = SEG): 2,328 series, 1.41 GB.
- **Spreadsheets:** already downloaded (about 5.5 MB).

**Optional:**
- IDC M3D (0.35 GB) and the TCIA STL zip (274 MB, Aspera), for traceability
  back to the original STL.
- BAMF AI prostate SEG (0.26 GB).

**Skip:** all US (68 GB), and the biopsy overlay zip unless 3D Slicer
visualisation of the cores is needed.

**Method:** IDC via `idc-index`. It downloads from public AWS/GCS buckets with
s5cmd and needs no account. Its CLI has no modality filter, so select by series
UID:

```python
# run with: .venv/Scripts/python -I scripts/<this_script>.py   (Phase 2, after approval)
from idc_index import IDCClient
c = IDCClient()
sel = c.sql_query("""
  SELECT SeriesInstanceUID FROM index
  WHERE collection_id = 'prostate_mri_us_biopsy'
    AND (Modality = 'MR'
         OR (Modality = 'SEG' AND analysis_result_id = 'prostate_mri_us_biopsy_dicom_annotations'))
""")
c.download_from_selection(
    downloadDir=r"D:/.../PROSTATE_VLM_DATA_ROOT/raw/prostate_mri_us_biopsy/dicom",
    seriesInstanceUID=list(sel.SeriesInstanceUID),
    dirTemplate="%collection_id/%PatientID/%StudyInstanceUID/%Modality_%SeriesInstanceUID",
    use_s5cmd_sync=True, dry_run=False)   # dry_run=True -> 13.07 GB
```

**Alternative:** TCIA NBIA Data Retriever with the v2 `.tcia` manifest [S1].
That manifest lists all 4,819 series, including US, so it would have to be
edited down to the MR series UIDs. IDC is simpler. Record the IDC version
(**v26**) in the data contract.

## 11. Red flags and open items

1. **US is 85% of the size.** Download MR + SEG only (about 13 GB, not 80 GB).
2. **Negatives are not comparable to PI-CAI.** All patients were biopsied,
   nearly all had a suspicious MRI ROI, and there are no MRI-negative
   unbiopsied controls.
3. **3D T2 SPACE** versus PI-CAI's (mostly) 2D TSE is a major acquisition shift.
4. **Exam label timing.** Some MRI ↔ biopsy links span years (303 sessions
   more than 180 days). Fix a window.
5. **`TARGET OR PRIOR POSITIVE`** mixes targeted and prior-positive cores.
6. **No core → target mapping.** Lesion labels would be geometric and
   approximate. 46 targets have conflicting UCLA scores.
7. **Pretraining leakage** for Triad and VoxForge.
8. The TCIA text says 3 T Siemens, but the data include 1.5 T and GE/Philips
   imports. Consider excluding these or reporting them as a subgroup.
9. **ADC unit and scaling** vary (scanner vs MATLAB-recomputed, with different
   description strings), and DWI b-values are not in DICOM tags. Verify ADC
   value ranges per series in Phase 2.
10. The accuracy of the IDC SEG rasterisation, and how well T2 masks align with
    DWI, is **UNVERIFIED**. Check visually on the pilot subset.
11. Two target spreadsheet versions exist. Use the v2 file
    (`Target-Data_2019-12-05-2.xlsx`, 1,617 rows).

## Sources

- [S1] TCIA collection page, Prostate-MRI-US-Biopsy (v2, 2023-10-20): https://www.cancerimagingarchive.net/collection/prostate-mri-us-biopsy/ ; DOI https://doi.org/10.7937/TCIA.2020.A61IOC1A
- [S2] Biopsy spreadsheet: https://www.cancerimagingarchive.net/wp-content/uploads/TCIA-Biopsy-Data_2020-07-14.xlsx
- [S3] v2 manifest digest: https://www.cancerimagingarchive.net/wp-content/uploads/Prostate-MRI-US-Biopsy-NBIA-manifest_v2_20231020-nbia-digest.xlsx (manifest: …/Prostate-MRI-US-Biopsy-NBIA-manifest_v2_20231020.tcia)
- [S4] Target spreadsheet v2: https://www.cancerimagingarchive.net/wp-content/uploads/Target-Data_2019-12-05-2.xlsx
- [S5] Target spreadsheet (earlier): https://www.cancerimagingarchive.net/wp-content/uploads/Target-Data_2019-12-05.xlsx
- [S6] NCI Imaging Data Commons, release v26, via `idc-index` 0.14.0 / `idc-index-data` 26.0.0 (`index`, `mr_index`, `seg_index`, `analysis_results_index`): https://portal.imaging.datacommons.cancer.gov/ ; https://github.com/ImagingDataCommons/idc-index
- [S7] Ciausu C, Clunie D, Fedorov A. DICOM converted annotations for the Prostate-MRI-US-Biopsy collection (2023), Zenodo: https://doi.org/10.5281/zenodo.10069910
- [S8] Van Oss J et al. Image segmentations produced by BAMF under the AIMI Annotations initiative v2.0.2 (2024), Zenodo: https://doi.org/10.5281/zenodo.8345959
- [S9] TCIA Data Usage Policies and Restrictions: https://www.cancerimagingarchive.net/data-usage-policies-and-restrictions/
- [S10] PI-CAI labels README (centres, scanners, csPCa = ISUP ≥ 2, negatives): https://github.com/DIAGNijmegen/picai_labels
- [S11] Triad: Vision Foundation Model for 3D MRI, arXiv 2502.14064: https://arxiv.org/abs/2502.14064 (published version: https://pubmed.ncbi.nlm.nih.gov/41702178/)
- [S12] VoxForge, arXiv 2611.25309, Table S4: https://arxiv.org/html/2611.25309v1
- [S13] ProViCNet, arXiv 2502.00366 (published npj Digit Med 2026, doi:10.1038/s41746-026-02831-y): https://arxiv.org/abs/2502.00366
- [S14] ProFound repository: https://github.com/pipiwang/ProFound (pretraining data described in secondary sources, e.g. https://arxiv.org/abs/2508.11864). *Added 2026-12-21: primary source for pretraining data is the ProFound preprint, https://arxiv.org/abs/2603.03961 (see [PRETRAINED_ENCODER_VERIFICATION.md](PRETRAINED_ENCODER_VERIFICATION.md)).*
- [S15] MedSigLIP model card: https://huggingface.co/google/medsiglip-448
- [S16] Clinical-imaging fusion model, Front Oncol 2026: https://www.frontiersin.org/journals/oncology/articles/10.3389/fonc.2026.1844810/full ; continual-learning framework, Sci Rep 2026: https://www.nature.com/articles/s41598-026-84401-6
