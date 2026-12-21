# data/

Everything in this directory except this README is **git-ignored**. Never commit
images, annotations, reports, splits, or anything derived from patient data.

The data root can live elsewhere: set `PROSTATE_VLM_DATA_ROOT` (see `.env.example`).
Expected layout under the data root (directories are created by the pipeline):

| Directory | Contents |
|---|---|
| `raw/<dataset>/` | Data exactly as obtained from the source, never modified |
| `interim/<dataset>/` | Intermediate conversions (e.g. DICOM → NIfTI) |
| `processed/<dataset>/<version>/` | Model-ready, versioned preprocessing outputs |
| `annotations/<dataset>/` | Lesion masks, gland masks, label tables |
| `splits/` | Patient-level split files (versioned, with generation config) |

Phase 2 layout in practice:

| Path | Contents |
|---|---|
| `raw/picai/zips/` | The five Zenodo fold zips (md5-checked) plus README/LICENSE |
| `raw/picai/images/<patient>/` | Extracted `.mha` volumes |
| `raw/picai/labels/repo/` | Clone of `DIAGNijmegen/picai_labels` |
| `raw/prostate_mri_us_biopsy/series/<NNNN>/<MOD>_<uid suffix>/` | IDC DICOM series (MR + SEG), moved to short paths (Windows 260-char limit); `series_index.csv` maps folders to UIDs |
| `raw/prostate_mri_us_biopsy/metadata/` | TCIA biopsy/target spreadsheets, cached IDC US-session dates |
| `interim/<dataset>/<tag>/` | `exams.jsonl` (data contract), QA issues/metrics, inventory, annotation-derived text |
| `interim/prostate_mri_us_biopsy/masks/` | DICOM-SEG masks converted to NIfTI on the T2W grid |
| `processed/<dataset>/<version>/` | Preprocessed `.npz` + `.json` sidecars |

Rules:

1. Obtain each dataset through its official channel and accept its license/DUA
   yourself. Access conditions are documented in `docs/DATASETS.md`.
2. Do not place restricted or identifiable data on shared/synced drives without
   checking the dataset's terms.
3. Pipeline code refers to patients by dataset-provided pseudonymous IDs only.
