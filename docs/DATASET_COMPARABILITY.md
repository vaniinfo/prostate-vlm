# Dataset comparability: PI-CAI, UCLA (Prostate-MRI-US-Biopsy), UCSF ProstateMR

**Bottom line.** These three datasets are **not directly comparable**.
- Each uses a different patient population, a different meaning of
  "negative", a different scanner vendor and protocol, and a different way of
  measuring prostate volume.
- An AUROC from one dataset can't be read as "better" or "worse" than an AUROC
  from another without these caveats.

**Where the numbers come from:**
- **PI-CAI and UCLA:** our own measurements on downloaded data. See
  [DATASETS_PHASE2.md](DATASETS_PHASE2.md),
  [EXTERNAL_COHORT_VALIDATION.md](EXTERNAL_COHORT_VALIDATION.md) and
  [EXTERNAL_DATASET_VERIFICATION.md](EXTERNAL_DATASET_VERIFICATION.md).
- **UCSF:** documentation only, as reported by the publisher and in papers.
  It has **not been opened**, and its outcome distributions are deliberately
  not shown ([UCSF_DATASET_FEASIBILITY.md](UCSF_DATASET_FEASIBILITY.md)).

Registry entries: [`picai_public`](DATASET_REGISTRY.md#picai_public),
[`prostate_mri_us_biopsy`](DATASET_REGISTRY.md#prostate_mri_us_biopsy),
[`ucsf_prostatemr`](DATASET_REGISTRY.md#ucsf_prostatemr).

## 1. Who is in the dataset (selection)

| | PI-CAI public (development) | UCLA (external test, used once) | UCSF (candidate, unopened) |
|---|---|---|---|
| Country / sites | Netherlands, 3 centres (RUMC, ZGT, PCNN) | USA, UCLA (some imported studies) | USA, UCSF only |
| Who was included | Men having prostate MRI for suspected cancer, **including MRI-negative men who were not biopsied** | Men who had MRI/US fusion biopsy. Includes repeat biopsies and probably active surveillance | Men whose MRI showed a target **and** who had fusion + systematic biopsy within 1 year. MRI-negative men are probably excluded (INFERRED) |
| Prior cancer | Not a selection criterion | Likely some (active surveillance) | **Included** (documented variable) |
| Unit we evaluate | Exam (1,500 exams / 1,476 patients) | Patient (first eligible exam; locked cohort) | 973 exams / 921 patients. A patient rule must be fixed in a protocol |

## 2. What "positive" and "negative" mean

| | PI-CAI | UCLA | UCSF |
|---|---|---|---|
| csPCa | ISUP ≥ 2 | Grade group ≥ 2 on any core of the deciding session | ISUP ≥ 2 (curators' definition) |
| Reference standard | Biopsy (systematic and/or MR-targeted), prostatectomy (25), **or MRI-negative without histology (468 of 1,500)** | Fusion + systematic biopsy only. Earliest session 0–180 days after MRI (our locked rule) | Fusion + systematic biopsy within 1 year. One GU pathologist |
| What a "negative" is | Mix of biopsy-negative, low-grade cancer, and **MRI-negative men never biopsied** | **Biopsied**, no csPCa. In our primary cohort more than half of negatives had grade group 1 cancer | **Biopsied, MRI-positive**, no csPCa: benign or grade group 1 (expected; NEEDS DATA) |
| Consequence | An easier spectrum: many clear negatives | A harder spectrum: negatives look suspicious on MRI | Probably the hardest spectrum: every exam had a suspicious lesion |

Because UCSF negatives were all suspicious enough to biopsy, **specificity
and AUROC on UCSF will mean something different** from PI-CAI. A model that
separates "obviously normal" from "suspicious" gets no credit there.

## 3. Images

| | PI-CAI | UCLA | UCSF |
|---|---|---|---|
| Vendor / field | Siemens + Philips; mostly 3 T, with some 1.5 T (82 of 1,500 per Sunoqrot et al. 2022; corrected 2026-12-25) | Mostly Siemens 3 T; 1.5 T and GE/Philips subgroups | **GE only**, 3 T, 4 models |
| Endorectal coil | Not documented in the release (not verified by us) | Small subset | **Mixed** (per-exam flag) |
| T2W | 2D axial TSE, 3–3.6 mm slices | Mostly 3D SPACE, 1.5 mm slices | 2D FSE, about 0.35 × 0.35 × 3 mm ("typical") |
| High-b DWI | Acquired, b ≥ 1000 | **Calculated** b ≈ 1400 | **b = 600 or b = 1350** (varies by exam) |
| DCE | Not in the public release | Not used by us | **Not released** |
| Format | `.mha` | DICOM (we converted) | **HDF5 only**, already registered, resampled and partly normalised |
| Gland mask | AI-derived (several) | Semi-automatic (Eigen ProFuse) | Neural network + radiologist edit |
| Zonal masks | AI-derived | None | None |
| Lesion annotation | Expert csPCa lesion masks | Radiologist target ROIs (suspicious, cancer or not) | Per-slice **bounding boxes**, drawn knowing the biopsy result |
| Suspicion score | PI-RADS v1/v2/v2.1 (routine) | **UCLA score** 1–5 (not PI-RADS) | PI-RADS v2 per lesion (some may be v2.1) |

**Preprocessing risk.**
- UCSF ADC/DWI arrive *already registered* to T2, and some arrays are
  normalised by the curators.
- Our pipeline starts from unprocessed volumes, so it would need a new,
  documented adapter.
- The b600 vs b1350 mix means "high-b" is not one image type in UCSF.

## 4. Clinical variables, PSA density and volume

| | PI-CAI | UCLA | UCSF |
|---|---|---|---|
| PSA | Yes (40 missing) | Yes (89 missing) | **Not listed** (only PSA density) |
| PSA density | Yes (451 missing) | **Not provided**; could be computed from PSA ÷ volume | Yes |
| Prostate volume | Reported, plus AI-mask volume (we measured them: Spearman 0.89) | "Reported" volume **equals the segmentation volume** (Spearman 0.999), so it is not independent | Per-exam volume, method not stated. **Probably from the radiology report** (INFERRED) |
| Age | Yes | **No** | Yes |
| Other | Centre | Biopsy details (cores, targets) | Race, coil, prior-cancer flag |

**Can PSA density or volume be compared across datasets?**
- Only with stated caveats:
  - "Volume" is three different measurements: an ellipsoid-type reported
    value, a semi-automatic segmentation, and an unknown method.
  - UCSF has no raw PSA, so PSA alone cannot be a baseline there.
  - UCLA has no PSA density unless we compute it.
- **Rank-based baselines within one dataset** (e.g. volume-alone AUROC) are
  still meaningful. Comparing **absolute cut-offs** across datasets (e.g.
  PSAD 0.15) is not, unless the measurement methods match.
- Our check (EXTERNAL_EVALUATION_PROTOCOL.md §4.1) already showed that
  PI-CAI and UCLA volumes cannot be shown to be comparable (criterion C4,
  D-24.23).

## 5. Duplication and leakage risks

| Risk | PI-CAI | UCLA | UCSF |
|---|---|---|---|
| Patients in other public sets | Contains PROSTATEx (328 vs 344 cases, conflicting counts). Possible ProCAncer-I contribution | Separate institution | Separate institution |
| Patients across these three | None expected between datasets (different institutions; no shared IDs) | — | A rare UCSF/UCLA cross-referral cannot be checked |
| Repeat exams of one patient | 23 patients with 2–3 exams (split by patient) | Handled by the locked patient rule | Present. Needs a patient-level rule |
| Model exposure | Many foundation models pretrained on PI-CAI | ProViCNet evaluated on it; Triad/VoxForge pretrained; **PI-CAI-2B trained on UCLA Medical Center data** | **PI-CAI-2B** and Park et al. trained on it; EmbeddingProstate possible |
| Label bias | — | — | Lesion boxes drawn knowing biopsy results |

## 6. Suitability for independent external validation

| Use | UCLA | UCSF |
|---|---|---|
| External test of our locked PI-CAI CNNs | **Done once** (D-24.26). Must not be re-run. | Possible as a **second, independent** external test: different vendor and population. Needs an approved protocol first. |
| External test of foundation models | Reserved for pre-specified VLM evaluations (D-24.25). Excluded for encoders that used it in pretraining. | Possible only for models without CONFIRMED/POSSIBLE-high exposure |
| Lesion-level detection | Weak (ROIs are not csPCa masks) | Weak (boxes, biased by biopsy knowledge) |
| Report/text tasks | No reports | No reports |

**Rule:** never pool these datasets into one "external" number. Report each
dataset separately, with its own population description.
