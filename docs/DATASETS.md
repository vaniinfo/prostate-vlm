# Prostate MRI datasets

> **Superseded as the dataset inventory (2026-12-25).** The authoritative, up-to-date list is [DATASET_REGISTRY.md](DATASET_REGISTRY.md) ([CSV](DATASET_REGISTRY.csv)). This document is kept unchanged as the Phase 1 dataset survey (historical record); where they disagree, the registry wins.

Status: Phase 1 survey, 2026-12-21. Phase 2 update (same day): PI-CAI public and
the MR part of Prostate-MRI-US-Biopsy were downloaded and inspected; measured
characteristics are in [DATASETS_PHASE2.md](DATASETS_PHASE2.md) and
[EXTERNAL_DATASET_VERIFICATION.md](EXTERNAL_DATASET_VERIFICATION.md). The
survey facts below come from official pages/papers opened during the survey; full records,
source URLs and per-field provenance are in
[`evidence/datasets.json`](evidence/datasets.json) (CSV:
[`evidence/datasets.csv`](evidence/datasets.csv)). Lead-session spot checks are
marked ✔︎.

Units are kept distinct throughout: **patients** ≠ **examinations/studies/cases**
≠ **lesions** ≠ **series/images**. Where official sources disagree, both
numbers are given.

## 1. Summary table

| Dataset | Patients | Exams | Sequences | Lesion annotation | Pathology / labels | Free-text reports | Access | License |
|---|---|---|---|---|---|---|---|---|
| **PI-CAI public** ✔︎ | 1,476 | 1,500 (425 csPCa) | bpMRI: T2W (ax ± sag/cor), high-b DWI, ADC; **no DCE** | Voxel csPCa masks (expert for all since 2025 update) | ISUP per lesion (biopsy/RP), routine PI-RADS per lesion (added 2026-07), PSA, PSAD, volume | **No** | Open (Zenodo + GitHub) | **CC BY-NC 4.0** |
| PI-CAI hidden/private | (9,129 overall) | 7,607 + 100 + 1,000 | bpMRI | Not released | Not released | No | Not downloadable | n/a |
| PROSTATEx | 346 (204 train + 140 test) | 349 | T2W, PD, **DCE + Ktrans**, DWI (b50/400/800), ADC | Lesion **points** only | ClinSig (Gleason ≥ 7) per lesion | No | Open (TCIA) | CC BY 3.0 |
| PROSTATEx-2 | 99 train + 63 test | subset | as PROSTATEx | Lesion points | Grade group, 112 train lesions (test GG not public) | No | Open (TCIA) | CC BY 3.0 |
| PROSTATEx_masks (derived) | 204 exams | 204 | T2W, ADC | 299 lesion masks; gland/PZ/TZ | from PROSTATEx | No | Open (GitHub) | CC BY 4.0 |
| PROSTATEx-Seg-HiRes / -Seg-Zones | 66 / 98 | — | T2W | Gland / 4-zone masks | — | No | Open (TCIA) | CC BY 3.0 |
| Prostate158 | 158 (139 + 19) | 158 | T2W, DWI (b1000), ADC (resampled, cropped) | PI-RADS ≥ 4 lesion masks; zones | Patient GG; **csPCa defined as GGG ≥ 1** | No | Zenodo request; sharing prohibited (terms conflict) | Data license not stated; code MIT |
| Prostate-MRI-US-Biopsy (UCLA) | 1,151 (842 with MR) | 2,799 (1,037 MR + 1,762 US) | T2W (mostly 3D); ADC + high-b for 837; 3D TRUS | Target ROIs (STL; DICOM-SEG on MR via IDC) | Per-core Gleason; **UCLA 1–5 score (not PI-RADS)** | No | Open (TCIA), 80 GB | CC BY 4.0 |
| UCSF-ProstateMR (2026) | n.r. | 973 | T2W, ADC, high-b (registered) | Lesion **bounding boxes** (≤ 4), sextant regions | Fusion + sextant biopsy, PI-RADS | No | **Controlled** (requirements unverified) | CC BY 4.0 (AWS registry) |
| BIMCV-Prostate (2026) | 8,441 (Sci Rep) vs 1,501 (Triad table) | 9,341 sessions | T2W, DWI, ADC | csPCa boxes for 125 sessions | csPCa label, provenance unclear | No (reports "planned") | Restricted (Zenodo request) | Not stated |
| fastMRI Prostate | 312 | 312 | T2W, DWI (raw k-space + DICOM) | None | Single-reader PI-RADS v2.1, **no pathology** | No | Registration + DUA | NYU DUA |
| PROMISE12 | 100 (50 train) | 100 | T2W | Gland masks | None | No | Grand Challenge login | Not found |
| NCI-ISBI 2013 | 80 | 80 | T2W | CG/PZ | None | No | Open (TCIA) | CC BY 3.0 |
| MSD Task05 | — | 48 | T2W + ADC (4D NIfTI) | CG/PZ | None | No | Open | CC BY-SA 4.0 |
| PROSTATE-3T | 64 vs 59 | 59 | T2W | CG/PZ (some) | — | No | Open (TCIA) | CC BY 3.0 |
| QIN-PROSTATE-Repeatability | 15 | 30 (test–retest) | T2W, DWI, ADC, DCE | Gland, PZ, suspected tumour | None | No | Open (TCIA) | CC BY 4.0 |
| **PROSTATE-DIAGNOSIS** ✔︎ | 92 vs 87 with images | 87 | T1W, T2W, DCE; 1.5 T endorectal | Masks for few cases | Pathology reports in XLS | **Partial: "MRI radiology report for most subjects"** (XLS, ~54 subjects with metadata; text not inspected) | Open (TCIA) | CC BY 3.0 |
| PROSTATE-MRI (NCI) | 26 | 26 | DWI (+ n.r.) | — | Whole-mount RP histology images | No | Open (TCIA) | CC BY 3.0 |
| Prostate Fused-MRI-Pathology | 28 | 28 | T1W, T2W, DWI, DCE | Cancer extent mapped from histology | RP whole-mount H&E | No | Open (TCIA) | CC BY 3.0 |

n.r. = not reported.

## 2. Label definitions — do not mix them

| Label | Meaning | Where it exists | Caveat |
|---|---|---|---|
| PI-RADS (v1/v2/v2.1) | Radiologist's **suspicion** score from imaging | PI-CAI (routine, per lesion, version varies by date), fastMRI (single reader), UCSF, Prostate158 (≥ 4 segmented) | Not pathology. PI-CAI organisers warn the routine PI-RADS must not be used to benchmark AI. |
| UCLA score 1–5 | Institutional suspicion score | Prostate-MRI-US-Biopsy | Predates PI-RADS v2; not interchangeable. |
| ISUP grade group / Gleason | **Histopathology** | PI-CAI (biopsy or RP), PROSTATEx-2 (GG), Prostate-MRI-US-Biopsy (per core), Prostate158 (patient level) | Biopsy ≠ prostatectomy; sampling error. |
| csPCa | Derived definition | PI-CAI: ISUP ≥ 2 (negatives include PI-RADS ≤ 2 without biopsy); PROSTATEx: Gleason ≥ 7; Prostate158: GGG ≥ 1 and volume ≥ 0.1 mL | Definitions differ — harmonise explicitly per experiment. |

## 3. Overlaps and leakage risks

Full list: [`evidence/dataset_overlaps.json`](evidence/dataset_overlaps.json).

1. **PI-CAI ⊃ PROSTATEx.** The PI-CAI README says 328 PROSTATEx cases are
   included; the TCIA PROSTATEx page says PI-CAI includes *all* PROSTATEx
   training and test cases. **Never** train on one and evaluate on the other;
   treat them as one source.
2. **Derived PROSTATEx annotations** (PROSTATEx_masks, Seg-HiRes, Seg-Zones)
   therefore also overlap PI-CAI.
3. **NCI-ISBI 2013** is built from PROSTATE-DIAGNOSIS and PROSTATE-3T.
4. **Radboud-origin datasets** (PI-CAI, PROSTATEx, PROMISE12 RUNMC subset,
   PROSTATE-3T, MSD Task05): patient-level overlap is neither confirmed nor
   excluded by any source read — treat as *possible* overlap.
5. **Within PI-CAI** some patients have several examinations (1,500 exams /
   1,476 patients): split by patient ID, not case ID.
6. **Pretraining leakage.** The Triad 3D MRI foundation model was pretrained
   (self-supervised, unlabelled) on PI-CAI, PROSTATEx, BIMCV-Prostate,
   Prostate-MRI-US-Biopsy, fastMRI Prostate, PROSTATE-DIAGNOSIS, PROSTATE-3T,
   Fused-MRI-Pathology and PROSTATE-MRI. Evaluating Triad-initialised models on
   these is not a clean external test. Other foundation models (ProFound,
   EmbeddingProstate, ProViCNet) also report public prostate data in training —
   check each model's data list before calling a test "external".

## 4. Access and licensing implications

- **Student-accessible without institutional agreements:** PI-CAI public
  (non-commercial), all CC-BY TCIA collections, PROSTATEx_masks, MSD Task05
  (share-alike), NCI-ISBI. These suffice for Track A and Track B1.
- **Need an account, request or DUA** (requires mentor approval before applying):
  Prostate158 (request with institutional e-mail; redistribution prohibited),
  fastMRI Prostate (DUA), PROMISE12 (login; license unknown), UCSF-ProstateMR
  (controlled), BIMCV-Prostate (restricted).
- **Non-commercial:** anything trained on PI-CAI inherits CC BY-NC (see
  [LICENSING.md](LICENSING.md) §5). ~328 PROSTATEx cases are CC BY 3.0 on TCIA
  but CC BY-NC inside PI-CAI — use the stricter term.
- **Never commit** images, masks, per-patient derived files or split files with
  patient IDs to this public repository.

## 5. Download instructions (for when Phase 2 is approved)

Downloads are **not** started in Phase 1. When approved:

| Dataset | Route | Size |
|---|---|---|
| PI-CAI public | Images: Zenodo record 6624726 (5 fold zips); labels: `github.com/DIAGNijmegen/picai_labels` | 26.9 GB |
| PROSTATEx | TCIA NBIA Data Retriever / NCI Imaging Data Commons | ~16.7 GB |
| Prostate-MRI-US-Biopsy | NCI IDC (`scripts/download_prostate_mri_us_biopsy.py`: MR + DICOM-SEG only, 13.1 GB measured) or TCIA NBIA Data Retriever | 80 GB total, of which ~68 GB ultrasound |
| PROSTATE-DIAGNOSIS | TCIA (images + XLS clinical/report file) | ~5.7 GB |
| Prostate158 | Zenodo access request (institutional e-mail) | 2.8 GB |

Each user accepts the dataset terms personally; data goes under
`PROSTATE_VLM_DATA_ROOT` (git-ignored).

## 6. Not verified / open items

- PROSTATE-DIAGNOSIS report **content** (quality, language, completeness) —
  needs inspection of the XLS after download.
- PROMISE12 license; UCSF-ProstateMR and BIMCV access requirements.
- PI-CAI "11 sites" statement vs three named centres.
- PROSTATEx-2 label definition conflict (Armato: only clinically significant
  lesions vs PROSTATEx_masks mapping GG 1–5).
- ProstateNet/ProCAncer-I (EU, controlled) and CHIMERA challenge details —
  search snippets only (see [PAIRED_DATA_ASSESSMENT.md](PAIRED_DATA_ASSESSMENT.md)).
- Whether PROMIS trial imaging (used by EmbeddingProstate) is obtainable.
