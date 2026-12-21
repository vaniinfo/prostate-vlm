# Data contract (v1.1)

Status: implemented in Phase 2 (2026-12-21) as
[`prostate_vlm.data.contract`](../src/prostate_vlm/data/contract.py).

**What it is.** Every dataset adapter turns its source files into one
standardized `ExamRecord` per MRI examination. Nothing downstream
(preprocessing, QA, splitting, text generation, Phase 3 evaluation) reads
dataset-specific files directly.

**Where records live.** Records are written as JSON Lines to
`<data_root>/interim/<dataset>/<tag>/exams.jsonl`. They contain patient
identifiers, so they are **git-ignored and never committed**.

## 1. Rules encoded in the contract

1. **No inferred labels.** If the source does not provide a value, the value is
   `None` and a `*_status` field says why. `None` never means "negative".
2. **Radiology ≠ pathology.**
   - PI-RADS is a radiologist's *suspicion* score and lives in its own fields.
   - ISUP grade group and Gleason score come from *histopathology* and live in
     separate fields.
   - Suspicion scores on other scales (for example the UCLA 1–5 score of
     Prostate-MRI-US-Biopsy) go into `other_score` with an explicit
     `other_score_scale`. They are **never** written into `pirads`.
3. **Provenance.** Every exam label records:
   - `label_provenance`;
   - the csPCa definition used (`cspca_definition`).

   Every annotation records its source, whether a human expert or an AI model
   made it, and what its voxel values mean.
4. **No silent links.**
   - The clinical table lists lesions by index (`lesions`).
   - Masks give lesion locations (`mask_lesions`).
   - The sources do not say which table row matches which mask component, so
     the contract keeps the two lists separate.
5. **Paths are relative** to the dataset base directory, so records never
   contain local absolute paths.
   - PI-CAI: relative to `<data_root>/raw/picai`.
   - Prostate-MRI-US-Biopsy: relative to `<data_root>`, because its records
     point into both `raw/` and `interim/`.

`ExamRecord.validate()` checks the vocabularies and the internal consistency:
- `case_cspca` must agree with `case_isup`;
- PI-RADS must be 1–5 and ISUP 0–5;
- histopathology provenance requires a `histopath_type`.

## 2. Fields

### 2.1 `ExamRecord` (one per examination)

| Field | Meaning | PI-CAI source | Prostate-MRI-US-Biopsy source |
|---|---|---|---|
| `dataset`, `patient_id`, `exam_id` | Identity. The key is `dataset:patient:exam`. | folder/file names (`patient_id`, `study_id`) | DICOM `PatientID`; last 12 digits of the MR StudyInstanceUID |
| `center`, `exam_date` | Site; date as given (may be shifted) | marksheet `center`, `mri_date` | — (single site); DICOM `StudyDate` |
| `sequences` | Canonical name → `SequenceRecord` | file suffix convention | DICOM header classifier (§3) |
| `acquisition` | Vendor, model, field strength, 2D/3D, series description per sequence | not in .mha headers (empty) | DICOM headers |
| `missing_sequences` | bpMRI sequences (T2W, HBV, ADC) that are absent | derived | derived |
| `annotations` | `AnnotationRecord` list (lesion, gland, zonal masks) | picai_labels | IDC DICOM-SEG, converted to NIfTI on the T2W grid |
| `age`, `psa`, `psad`, `prostate_volume_ml` + `*_status` | Clinical covariates as stated in the source, never imputed | marksheet | biopsy sheet (PSA, volume). PSAD: `not_available_in_dataset` |
| `lesions` | `ClinicalLesion` list (radiology and pathology per listed lesion) | marksheet lesion columns | target sheet (UCLA score, ROI volume) |
| `max_pirads` | Highest reported PI-RADS (radiology) | derived | `None` (no PI-RADS in the dataset) |
| `histopath_type` | Tissue sampling: `MRBx`, `SysBx`, `SysBx+MRBx`, `RP` (PI-CAI); `SysBx`, `FusionBx`, `SysBx+FusionBx` (UCLA). `None` = no tissue. | marksheet | biopsy sheet `Core Label` |
| `case_isup`, `case_cspca`, `cspca_definition` | Exam-level pathology label and the definition used to derive it | marksheet `case_ISUP`, `case_csPCa` | derived, see §4 |
| `label_provenance` | `histopathology`, `mri_negative_no_histopathology` or `unknown` | derived | `histopathology` or `unknown` |
| `mask_lesions`, `lesion_mask_source` | Connected components of the preferred expert lesion mask | expert masks | target ROI masks (**not** pathology) |
| `qa_flags`, `notes` | Adapter-level problems and explanations | | |

### 2.2 Sub-records

| Record | Fields |
|---|---|
| `SequenceRecord` | `sequence`, `path`, `identified_by`, `size_xyz`, `spacing_xyz`, `origin`, `direction`, `orientation`, `oblique_deg`, `pixel_type`, `file_sha256`, `readable`, `error` |
| `AnnotationRecord` | `kind` (`lesion_mask`, `gland_mask`, `zonal_mask`), `path`, `source`, `origin` (`human_expert` or `ai_model`), `label_semantics`, `reference_sequence`, `size_xyz`, `spacing_xyz`, `matches_reference_grid` |
| `ClinicalLesion` | `index`; `pirads` + `pirads_status`; `gleason` + `gleason_status`; `isup` + `isup_status`; `other_score`, `other_score_scale`, `roi_volume_ml`, `notes` |
| `MaskLesion` | `component`, `label_value`, `label_meaning`, `n_voxels`, `volume_ml`, `centroid_mm` (LPS), `bbox_zyx` |

Sizes and spacings are in `(x, y, z)` order, as stored in the file header.
Arrays are indexed `[z, y, x]`.

### 2.3 Status vocabulary (closed)

| Status | Meaning |
|---|---|
| `reported` | The source gives a value |
| `not_reported` | The source has the field, but it is empty for this exam |
| `not_identified_on_mri` | Lesion found on histopathology only (PI-CAI PI-RADS `N/A`) |
| `not_sampled` | Lesion seen on MRI but not biopsied or graded (PI-CAI Gleason `N/A`) |
| `not_available_in_dataset` | The dataset never provides this field |

## 3. Sequence identification

[`sequences.py`](../src/prostate_vlm/data/sequences.py) uses evidence in this
order. Series that remain ambiguous are recorded as `UNKNOWN` and flagged;
they are never guessed.

1. **Dataset convention.** PI-CAI suffixes map to sequences: `t2w`→T2W,
   `hbv`→HBV, `adc`→ADC, `sag`→T2W_SAG, `cor`→T2W_COR.
2. **DICOM `ImageType`.**
   - `ADC` → ADC.
   - `CALC_BVALUE` → HBV (scanner-computed high b-value).
3. **Description text.** Series and protocol names are normalized (lower case;
   `_` and `-` become spaces) and matched against T2, DWI, ADC and DCE
   patterns. If more than one family matches, the series is flagged.
4. **b-value.** Taken from the `DiffusionBValue` tag. If the tag is empty, a
   single b-value written in the description is used. ≥ 800 s/mm² means HBV.
   If the description lists several b-values, the series is classified as
   `DWI` and is not used as HBV.

**Choosing one series per sequence** (Prostate-MRI-US-Biopsy: 8+ studies
have several ADC or high-b variants). The rule is a documented choice, not a
quality judgement:
- prefer descriptions without `MIX` (composed variants);
- then descriptions with `DFC` (scanner distortion correction);
- then more slices;
- then the lowest series number.

The alternatives are listed in the record's `notes`.

## 4. Label definitions per dataset

| | PI-CAI public | Prostate-MRI-US-Biopsy |
|---|---|---|
| csPCa | ISUP ≥ 2. Negatives are ISUP ≤ 1 on histopathology, **or PI-RADS ≤ 2 without histopathology** (468 exams, no follow-up). | Max ISUP grade group ≥ 2 over all cores of the **earliest biopsy session 0–180 days after the MRI**. Every patient was biopsied; there are no unbiopsied negatives. |
| Exam ISUP | marksheet `case_ISUP` (= max lesion ISUP, verified for all 1,500 rows) | max core grade group of that session; blank Gleason = benign core |
| Lesion masks | Expert csPCa delineations: `human_expert/resampled` (on the T2W grid, 1,295 exams) and `Pooch25` (205 positive exams) | Radiologist **target ROIs** (suspicious regions, cancer or not), IDC DICOM-SEG of the original STL |
| Suspicion score | PI-RADS v1/v2/v2.1 (routine practice; organisers: not for benchmarking AI) | UCLA 1–5 (predates PI-RADS v2; **not PI-RADS**) |
| Gland mask | AI only (Bosma22b, Guerbet23); zonal masks AI only (HeviAI23, Yuan23) | Semi-automatic (Eigen ProFuse), T2W only |

**Facts checked against the PI-CAI marksheet itself** (all 1,500 rows):
- `lesion_ISUP` **omits lesions whose Gleason score is `N/A`**. ISUP values
  therefore line up, in order, with the non-`N/A` Gleason entries (106 rows
  contain an `N/A`).
- Every ISUP value equals the standard Gleason→ISUP mapping.
- Every exam without histopathology has a maximum PI-RADS ≤ 2.

The parser re-checks all three per row and flags any mismatch.

**Prostate-MRI-US-Biopsy choices** (sensitivity analyses are planned):
- The maximum ISUP over **all** linked sessions is kept in `notes`. Exams where
  it differs from the windowed label are flagged
  `label_differs_across_biopsy_sessions`.
- The fusion-targeted cores are labelled `TARGET OR PRIOR POSITIVE` in the
  source, so "FusionBx" also includes re-sampling of previously positive sites.
- The cause of every choice is documented in
  [EXTERNAL_DATASET_VERIFICATION.md](EXTERNAL_DATASET_VERIFICATION.md).

## 5. Changing the contract

1. Add fields with defaults, so older JSONL files still load.
2. Bump `CONTRACT_VERSION`.
3. Update this document and `tests/test_data.py`.

Version history:
- 1.0: initial.
- 1.1: added `acquisition` and the `other_score*`/`roi_volume_ml`/`notes`
  fields of `ClinicalLesion`, for the UCLA score.
