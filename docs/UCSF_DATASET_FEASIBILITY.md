# UCSF ProstateMR: feasibility investigation (documentation only)

**Status: candidate external validation cohort. UNOPENED.**
- Its role and an evaluation protocol have **not** been approved.
- Nothing has been downloaded, including the one-case Zenodo sample and
  `scanner_info.csv`.
- No patient-level information has been looked at.
- Published papers contain aggregate outcome tables for this cohort (ISUP and
  PI-RADS distributions, cancer rates). We deliberately **do not reproduce
  them here**. Future thresholds and analysis choices must not be shaped by
  them.

| | |
|---|---|
| Registry entry | [DATASET_REGISTRY.md → `ucsf_prostatemr`](DATASET_REGISTRY.md#ucsf_prostatemr) |
| Full evidence (per-claim sources) | [ucsf_feasibility_findings.md](evidence/registry_2026-12-25/ucsf_feasibility_findings.md), [ucsf_model_overlap_findings.md](evidence/registry_2026-12-25/ucsf_model_overlap_findings.md) |
| Verified on | 2026-12-25 (all sources) |
| Comparison with PI-CAI and UCLA | [DATASET_COMPARABILITY.md](DATASET_COMPARABILITY.md) |
| Recommended role | [DATASET_UTILIZATION_STRATEGY.md](DATASET_UTILIZATION_STRATEGY.md) |

**Status labels:**
- **CONFIRMED**: an official source states it.
- **CONFIRMED (paper)**: stated in a paper about the source cohort. The
  released files probably match, but this is not guaranteed.
- **INFERRED**: a reasonable reading that no source states.
- **CONFLICTING**: sources disagree.
- **NEEDS DATA**: cannot be known without inspecting the data.

## 1. What the dataset is (plain language)

UCSF ProstateMR is a set of **973 prostate MRI exams** from one hospital
(University of California, San Francisco), taken from 2016 to 2019.
- Every man in it had an MRI that showed something suspicious. Within a year,
  he then had a **fusion biopsy**: needles aimed at the MRI target plus
  systematic needles around the gland.
- The images come with:
  - a gland outline;
  - boxes around the suspicious areas;
  - the biopsy grades;
  - a few clinical numbers.
- It was released publicly in **August 2026**. The lab's group had used it in
  research before that.

## 2. Confirmed facts and open questions

| Topic | What is documented | Status | Still needs data inspection |
|---|---|---|---|
| Exams / patients | 973 exams / 921 patients; a small subset have repeat exams | Exams CONFIRMED; 921 CONFIRMED (paper, TMI 2024) | Per-patient exam counts (the anonymized patient ID allows patient-level splits) |
| Institutions | Single site (UCSF) | CONFIRMED | — |
| Dates | MRI Jan 2016 – Mar 2019 | CONFIRMED (one paper abstract says 2015–2019) | — |
| Inclusion | MRI followed by MRI/US fusion biopsy at UCSF within 1 year. The paper adds that both targeted and systematic biopsy were required | CONFIRMED | — |
| Exclusion | Prior treatment, artefacts, incomplete series or biopsy data, and (as we read it) **no MRI lesion** | CONFIRMED (paper); our reading of the lesion clause is INFERRED | Whether any MRI-negative exams exist |
| Population | Diagnostic referrals for targeted biopsy. Includes men with **prior prostate cancer** | CONFIRMED (paper / blog) | The prior-PCa flag name; biopsy-naive vs prior-biopsy is not documented |
| Sequences | Biparametric: axial T2W, ADC, high-b DWI. **No DCE** | CONFIRMED | Any extra keys |
| Scanners | GE, 3 T, four GE models | CONFIRMED | Model names and counts (`scanner_info.csv`) |
| Endorectal coil | Mixed; per-exam flag `Coil_Anno` | CONFIRMED | Proportion with a coil |
| Typical DWI | b = 600 **or** b = 1350 s/mm² | CONFIRMED (paper, "typical") | b-value per exam. **This is a key harmonisation risk.** |
| Format | HDF5 only (no DICOM). One file per exam (0.8–9.2 GB) in one zip of about **1.6 TB** | CONFIRMED | — |
| Arrays | Native `T2`; `ADC_regis`/`DWI_regis` (registered to T2); isotropic 3-channel `T2_ADC_DWI_resample`; histogram-equalised `T2_ADC_DWI_equ` | CONFIRMED | Voxel spacing; which arrays are raw vs normalised; whether T2 keeps the full field of view (GitHub issue #6, open) |
| Matrix | Varies (documented as 512×512×D; sample is 256×256×22) | CONFLICTING / variable | Physical spacing (may be absent) |
| Gland mask | Whole gland, **predicted by a neural network then edited by a radiologist** (`SSeg_predicted_wg_proc`) | CONFIRMED | Whether `_proc` is dilated (issue #6) |
| Zonal masks | None documented; only a per-lesion zone attribute | CONFIRMED (absence in docs) | Absence in all files |
| Lesion annotation | Up to 4 lesions, as **per-slice bounding boxes**, drawn on T2 by radiology fellows **who knew the biopsy results** | CONFIRMED (paper) | — |
| Sextants | Geometric approximation (ellipse fit, thirds, left/right) | CONFIRMED | — |
| Biopsy grade | ISUP grade group per lesion (targeted), per sextant (systematic), and exam-level max `MRI1_ISUP`; **0 = benign** | CONFIRMED | Exact attribute names for sextant and target grades; raw Gleason patterns |
| Pathologist | One GU pathologist | CONFIRMED (paper) | — |
| csPCa (curators) | ISUP ≥ 2 | CONFIRMED | — |
| Prostatectomy / follow-up | None | CONFIRMED (absence) | — |
| MRI-to-biopsy time | Within 1 year (inclusion rule) | CONFIRMED | Actual interval per exam (may be unavailable) |
| PI-RADS | Per lesion (`Lesion_PIRADS`), routine clinical reads; v2 per one paper | CONFIRMED; version partly | v2 vs v2.1 per exam; exam-level score must be derived |
| Prostate volume | `Prostate_Vol_cc` per exam; method not stated | Variable CONFIRMED; **likely report-derived** (INFERRED) | Method; a segmentation-based volume needs voxel spacing |
| PSA | **Raw PSA not listed.** Only PSA density `PSA_density_ng/ml2` | CONFIRMED (as documented) | Whether PSA exists as an undocumented attribute |
| Other clinical | Age, race, coil, prior-PCa history | CONFIRMED | DRE, family history and prior biopsy are not documented |
| Radiology reports | **None released**. Structured fields only | CONFIRMED | — |
| Official split | None | CONFIRMED | — |
| Access | Request-gated through the UCSF Ci2 portal (time-limited link). The AWS S3 copy is controlled through the same portal | CONFIRMED | Portal DUA text (JavaScript page, not readable without an account) |
| Licence | CC BY 4.0 on the AWS registry and the Zenodo sample. Portal terms unverified. GitHub MIT covers **code only** | CONFIRMED / UNVERIFIED | The portal DUA may add conditions |

## 3. Prior published use of the same cohort

**"Released in 2026" does not mean "unused before 2026".**

| Work | Year | How UCSF data were used |
|---|---|---|
| Velarde et al., Abdom Radiol | 2022 | Clinical statistics on the source cohort; no imaging AI |
| Rajagopal et al., Acad Radiol | 2023 | Federated learning with a second site (UCLA in-house data, not necessarily the TCIA collection) |
| Rajagopal et al., IEEE TMI (descriptor paper) | 2024 | Training and testing on 973 exams / 921 patients (private split) |
| US patent application US20230410301A1 | 2023 | Presumed same data |
| **PI-CAI-2B / SCARLET-1** (Radiology 2026; protocol arXiv 2508.03762) | 2026 | **UCSF Medical Center data are in the secondary *training and internal-testing* cohort**, together with **UCLA Medical Center** data. The UCSF lab blog says the data were contributed "as an external validation dataset" (**CONFLICTING**). |
| Park et al., arXiv 2611.04155 | 2026 | The public release used for training, fine-tuning and testing. Weights are public. |

## 4. Foundation-model overlap (UCSF)

| Class | Meaning |
|---|---|
| CONFIRMED | The model's documentation says UCSF prostate MRI was used. |
| POSSIBLE | There is a plausible but unproven route. |
| NOT INDICATED | The documentation names its sources and UCSF is not among them, but the data cannot be fully audited. |
| UNKNOWN | The training data are not disclosed. |
| VERIFIED ABSENT | An exhaustive, public source list shows UCSF prostate MRI is absent. |

| Model | Class | Route / note |
|---|---|---|
| PI-CAI-2B (SCARLET-1) | **CONFIRMED** | UCSF in the training pool. Exam-level match with the 973 is likely, not proven. |
| Park et al. (Cornell) | **CONFIRMED** | Trained and fine-tuned on the public release |
| EmbeddingProstate | **POSSIBLE (highest concern)** | UCSF-affiliated authors; anonymised training hospitals (images **and** reports) |
| ProFound | POSSIBLE (low) | Undisclosed private multi-institute set (2,146 patients) |
| MedSigLIP / MedGemma | POSSIBLE (figure-level only) | PMC-OA figures, WebLI. Patient-level images NOT INDICATED. |
| BiomedCLIP | POSSIBLE (figure-level only) | PMC-15M figure–caption pairs |
| OpenCLIP | POSSIBLE (very weak, figure-level) | Web crawl |
| ProViCNet | NOT INDICATED | Stanford, PI-CAI, UCLA (evaluation), UCSD. UCSF is not named. |
| Prost-LM | NOT INDICATED | Chinese centres; PI-CAI and Prostate158 as tests |
| MRI-CORE | NOT INDICATED | Duke only |
| OmniMRI, BiomedParse, MedSAM/MedSAM2 | NOT INDICATED | Public sets that predate the release. Itemised lists not re-checked. |
| SAM-Med3D | NOT INDICATED (public part) / UNKNOWN (24 private hospitals) | — |
| Decipher-MR | UNKNOWN | Proprietary pelvis data |
| Triad | **VERIFIED ABSENT** | Exhaustive public-only list that predates the release (UCSF *brain* data only) |
| PI-CAI-1 / PI-CAI public baselines | NOT INDICATED for training | Dutch data only. UCSF was used as *evaluation* data in SCARLET-1. |

**Figure-level exposure** (a few published 2D example images in papers) is
not the same as having seen the dataset. It matters little for patient-level
validation, but we record it.

## 5. Feasibility for our project

| Question | Answer |
|---|---|
| Could UCSF be an **independent external test** for our locked PI-CAI CNNs? | **Technically yes.** It has a different country, vendor (GE vs Siemens/Philips), coil practice and DWI b-values, and our models never saw it. It is *not* comparable in population (see [DATASET_COMPARABILITY.md](DATASET_COMPARABILITY.md)). |
| ...for models with confirmed or possible exposure? | No for PI-CAI-2B and Park et al. Not without author clarification for EmbeddingProstate. |
| Does it suit **report-based VLM** work? | **No.** It has no reports, so any text would be templated from structured fields. |
| Does it suit **anatomy/segmentation** evaluation? | Only partly: whole gland (model-assisted), no zonal masks, lesion boxes only. |
| Does it suit **lesion localisation**? | Weakly. The boxes were drawn with biopsy knowledge, which biases localisation evaluation. |
| Can we compare **PSA density and volume** with PI-CAI and UCLA? | Only in a limited way. UCSF has PSAD but no raw PSA; PI-CAI has both; UCLA has PSA and volume but no PSAD. The volume methods all differ. |
| Hardware and storage | About 1.6 TB, plus up to about 3.2 TB during extraction. The data drive (D:) had 6.0 TB free on 2026-12-25 (measured), so it fits but must be planned. C: is nearly full and must not be used. We would not use cloud processing (project rule). |
| Access | A human must request it on the UCSF portal and read the DUA. **Do not request access until the role is approved.** |

## 6. Conditions before UCSF can be opened

1. The lead approves its role (e.g. "second external test for locked models").
2. A written protocol is locked *before* download. It must state:
   - endpoints;
   - the exam-to-patient rule;
   - the handling of b600 vs b1350;
   - coil subgroups;
   - the volume source;
   - models allowed (no CONFIRMED-overlap models);
   - a single look.
3. A human reads and accepts the portal DUA, and the registry is updated with
   its terms.
4. Storage is planned on D: (≥ 3.5 TB transient), with no cloud upload.
5. Registry, DECISIONS and NEXT_STEPS are updated **before** any download.
