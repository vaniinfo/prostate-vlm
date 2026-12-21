# Module 09: Medical Image Datasets

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 6: Medical AI research | 4 hours | [Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md), [Module 03](MODULE_03_MRI_FUNDAMENTALS.md), [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md), [Module 05](MODULE_05_MACHINE_LEARNING.md) | B1, B2, B4, I7 |

---

## 1. What are we learning?

This module covers how medical imaging data is **stored**, **labelled**, **identified** and **shared**, and which public prostate MRI datasets matter for Prostate-VLM. It covers:

- File formats: **DICOM**, **NIfTI**, **MHA/MHD** and **NRRD**.
- What an image volume is, and the **metadata** you need to interpret it (spacing, origin, orientation).
- Kinds of annotations: **segmentation masks**, **bounding boxes**, **point coordinates**, **clinical labels** and **text**.
- **Patient identifiers**, pseudonymisation, and why privacy rules exist.
- Five public datasets: **PI-CAI**, **PROSTATEx**, **PROSTATEx-2**, **PROMISE12** and **Prostate158**. For each, what it really contains and what it does not.
- Why we must **split data by patient**, never by slice.

## 2. Why does it matter to Prostate-VLM?

Every experiment in both research tracks starts with a dataset. Many medical AI papers have reported results that were too optimistic. The cause was not a bad model but a data mistake: the same patient appeared in training and testing, a label was misunderstood, or a "report" turned out to be generated from the label itself. See Roberts et al., 2021, in [Further reading](#11-further-reading).

This matters especially for Prostate-VLM. A vision-language model needs **paired images and text**, and **none of the public prostate MRI datasets below include free-text radiology reports.** Understanding what text we actually have, and what we do not, shapes the whole of Track B:

| Track B sub-track | Text source | Status |
|---|---|---|
| **B1** | **Annotation-derived text**: sentences built from structured fields (PI-RADS, ISUP grade, lesion zone, PSA, volume) | Possible with public data |
| **B2** | **Authentic de-identified radiology reports** | Only after formal approval (ethics/IRB review **and** a data-use agreement) |
| **B3** | B1 pretraining, then continued training on B2 | Depends on B2 approval |

> **Vocabulary rule for this project:** never call annotation-derived text "radiology reports" or "real reports". It is generated from labels. Calling it a report overstates what the model has learned.

## 3. Prerequisite knowledge

- Prostate zones (PZ, TZ) and the ISUP Grade Group / PI-RADS scales ([Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)).
- T2W, DWI and ADC sequences; voxels and spacing ([Module 03](MODULE_03_MRI_FUNDAMENTALS.md)).
- NumPy arrays and pandas DataFrames ([Module 04](MODULE_04_PYTHON_AND_PYTORCH.md)).
- Training, validation and test sets ([Module 05](MODULE_05_MACHINE_LEARNING.md)).

## 4. Conceptual explanation

### 4.1 A medical image is a picture *plus* a description of the picture

**Intuition:** An MRI volume is like a stack of photographs. Each photo comes with a sticky note saying who it shows, which camera took it, how far apart the photos were taken, and which way is "up". Without the sticky note you can still look at the pixels, but you cannot measure anything or tell left from right.

**Technical definition:** A medical image file stores (1) a **pixel/voxel array** and (2) **metadata**: acquisition parameters (sequence, echo time, b-value), geometry (voxel spacing, origin, orientation), and identifiers (patient, study, series).

**In Prostate-VLM:** we need geometry metadata to resample T2W and ADC onto the same grid, to measure lesion size in millimetres, and to place an annotation on the correct voxel.

### 4.2 Patients, studies, series, images

Medical data is organised as a hierarchy. This hierarchy is what makes patient-level splitting necessary.

```mermaid
flowchart TD
    P["Patient (one person)"] --> S1["Study 1: MRI visit, 2019"]
    P --> S2["Study 2: follow-up MRI, 2021"]
    S1 --> SE1["Series: axial T2W"]
    S1 --> SE2["Series: DWI (several b-values)"]
    S1 --> SE3["Series: ADC map"]
    SE1 --> I1["Image / slice 1"]
    SE1 --> I2["Image / slice 2"]
    SE1 --> I3["... slice N"]
```
*Caption: one patient can have several studies. Each study has several series (sequences), and each series has many slices. All of these are correlated with each other.*

### 4.3 Kinds of labels

| Label type | What it is | Prostate example | Used for |
|---|---|---|---|
| **Clinical label** | One value per patient, study or lesion | ISUP Grade Group 3; csPCa yes/no | Classification |
| **Radiological score** | A radiologist's suspicion level | PI-RADS 4 | Classification, text building |
| **Segmentation mask** | A voxel-wise map (0 = background, 1 = structure) | Whole gland, PZ/TZ zones, lesion | Segmentation, localisation, Dice |
| **Bounding box** | The smallest box around a structure | Box around a lesion | Detection |
| **Point coordinate** | A single voxel location | PROSTATEx lesion centre (i, j, k) | Detection, patch extraction |
| **Free text** | Written language | Radiology report (B2 only); annotation-derived text (B1) | Vision-language training |

> **Simplification alert:** Labels themselves have uncertainty. Biopsies can miss cancer (sampling error). Different radiologists disagree on PI-RADS scores. Some public labels are produced by an **AI model**, not a human. The "ground truth" in a dataset is always a *reference standard* with known imperfections. Always record which reference standard you used.

### 4.4 Identifiers and privacy

**Intuition:** A dataset is like a class roster with student numbers instead of names. The number lets you group a student's homework together without revealing who they are.

**Technical definition:**
- **Protected health information (PHI)** includes names, dates of birth, medical record numbers, and other data that can identify a person.
- **De-identification** removes or replaces PHI.
- **Pseudonymisation** replaces identifiers with codes (for example `10000`). Records from the same person stay linkable, but the person is not directly identifiable.

**In Prostate-VLM:** public datasets are already de-identified. Even so, we treat all data as sensitive:
- [setup_logging](../../src/prostate_vlm/utils/log.py) states in its docstring: *"Never log patient identifiers. Dataset code must log pseudonymised IDs only."*
- The repository's [.gitignore](../../.gitignore) blocks image and array formats from ever being committed.
- [tests/test_repo_hygiene.py](../../tests/test_repo_hygiene.py) checks that those rules work.

## 5. Technical explanation

### 5.1 File formats

| Format | Extension(s) | Structure | Where you meet it |
|---|---|---|---|
| **DICOM** (Digital Imaging and Communications in Medicine) | `.dcm` or no extension | Usually **one file per slice**. Each file has a header of numbered *tags* plus pixel data. Multi-frame variants exist. | Hospital scanners, TCIA collections (PROSTATEx) |
| **NIfTI** (Neuroimaging Informatics Technology Initiative) | `.nii`, `.nii.gz` | One file per volume. Header with a 4×4 **affine** matrix mapping voxel indices to millimetres. | Research datasets, neuroimaging and medical AI tools |
| **MetaImage** | `.mha` (single file) or `.mhd` + `.raw` (header + data) | Text header (size, spacing, origin, direction) followed by voxel data | ITK/SimpleITK tools; **PI-CAI images are `.mha`** |
| **NRRD** (Nearly Raw Raster Data) | `.nrrd`, `.seg.nrrd` | Text header + data | 3D Slicer segmentations |

All of these extensions, plus `.npy`/`.npz`, are listed in the repository's [.gitignore](../../.gitignore). You cannot accidentally `git add` them.

#### DICOM tags worth recognising

DICOM headers contain hundreds of tags, each identified by a (group, element) pair:

| Tag | Name | Why we care |
|---|---|---|
| (0010,0010) | Patient's Name | **PHI**: must be removed or replaced |
| (0010,0020) | Patient ID | **PHI** in hospital data; a pseudonym in public data |
| (0008,0060) | Modality | `MR` for MRI |
| (0028,0030) | Pixel Spacing | In-plane voxel size (mm) |
| (0018,0050) | Slice Thickness | Through-plane size (mm) |
| (0020,0032) | Image Position (Patient) | Where this slice sits in space |
| (0020,0037) | Image Orientation (Patient) | Which way rows and columns point |
| (0018,0080) / (0018,0081) | Repetition Time / Echo Time | Distinguish T1W from T2W ([Module 03](MODULE_03_MRI_FUNDAMENTALS.md)) |
| (0018,9087) | Diffusion b-value | Identifies DWI b-values (vendors sometimes store this in private tags instead) |

> **Simplification alert:** De-identifying DICOM is harder than deleting a few tags. PHI can hide in private vendor tags, in free-text fields, or **burned into the pixels** as text overlays. That is why we only use data that a data provider has already de-identified, under its stated terms.

### 5.2 Geometry: spacing, origin, orientation

A 3D volume is an array of voxel values plus three pieces of geometry:

- **Spacing**: the size of a voxel in millimetres along each axis. Prostate T2W is typically *anisotropic*, with fine in-plane resolution (around 0.5 mm) and thick slices (around 3 mm). The exact values depend on the protocol.
- **Origin**: the physical position (mm) of the first voxel.
- **Direction (orientation)**: which physical direction each array axis points in.

A common source of bugs is **axis order**. SimpleITK reports size and spacing as **(x, y, z)**, but the NumPy array it returns is indexed **(z, y, x)**. This snippet uses the synthetic phantom; generate it first as shown in [Section 6](#6-real-project-example), using the `--mha` flag:

```python
import SimpleITK as sitk

img = sitk.ReadImage("data/synthetic_onboarding/mha/SYN-0003_t2w.mha")
print("size (x, y, z):     ", img.GetSize())
print("spacing (mm):       ", img.GetSpacing())
print("origin (mm):        ", img.GetOrigin())
print("direction (3x3):    ", img.GetDirection())
arr = sitk.GetArrayFromImage(img)
print("NumPy array (z, y, x):", arr.shape, arr.dtype)
```

Output:

```text
size (x, y, z):      (64, 64, 16)
spacing (mm):        (1.0, 1.0, 3.0)
origin (mm):         (0.0, 0.0, 0.0)
direction (3x3):     (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
NumPy array (z, y, x): (16, 64, 64) float32
```

**Worked example (physical size):** the field of view along each axis is the number of voxels times the spacing: 64 × 1.0 mm = 64 mm (x), 64 × 1.0 = 64 mm (y), 16 × 3.0 = 48 mm (z). One voxel's volume is 1.0 × 1.0 × 3.0 = 3 mm³ = 0.003 mL. Counting 10,000 gland voxels therefore gives a gland volume of 30 mL. This is exactly how `prostate_volume_ml` is computed in [synthetic_prostate.py](exercises/synthetic_prostate.py).

### 5.3 Sequences in one study must be aligned

T2W, ADC and high-b DWI are acquired separately. They can have **different spacing and field of view**, and the patient may move between them. Before stacking them as channels (for example, T2W + ADC as a 2-channel image), you must **resample** them onto a common grid using their geometry metadata. Preprocessing code for this is **[Planned]** (pyproject extra `imaging`, "Phase 2"). It does not exist in the repository yet.

### 5.4 Public prostate MRI datasets

> **Verified on 2026-12-21 against the dataset pages linked below. Re-check before use:** datasets get new versions, new labels and new license terms.

| | **PI-CAI** (public training & development set) | **PROSTATEx** | **PROSTATEx-2** | **PROMISE12** | **Prostate158** |
|---|---|---|---|---|---|
| **Main purpose** | Detection of clinically significant prostate cancer (csPCa) | Classify lesions as clinically significant or not | Predict Gleason Grade Group of lesions | Whole-prostate segmentation | Zonal + lesion segmentation, cancer detection |
| **Size** | 1,500 cases from 1,476 patients; 3 Dutch centres; 2012–2021 | 346 subjects (challenge: 204 train / 140 test) | 112 training findings, 70 test findings | 100 cases from 4 centres (50 training with segmentations; the rest held out for testing) | 158 exams (139 train / 19 test) |
| **Sequences** | Biparametric MRI (bpMRI). Per PI-CAI documentation: axial T2W, ADC, high-b DWI ("hbv"), plus sagittal and coronal T2W. Confirm after download. | T2W, proton-density weighted, DCE, DWI, ADC (b = 50/400/800), Ktrans maps | Same images as PROSTATEx | Axial T2W only | T2W, DWI, ADC at 3 T |
| **Labels** | Case-level csPCa (ISUP ≥ 2): 425 positive, 1,075 benign/indolent. Lesion masks in `picai_labels`: human expert (now all 1,500 cases, including the Pooch et al. 2025 release) and AI-derived (Bosma22a). AI-derived whole-gland masks (Bosma22b). `marksheet.csv`: age, PSA, prostate volume, PSA density, histopathology type, lesion PI-RADS, lesion Gleason score, centre | Findings CSV: lesion coordinates (voxel i, j, k) and `ClinSig` (training set only); separate test reference CSV | Lesion centroids + Gleason Grade Group (training only) | Whole-prostate segmentation | Expert TZ and PZ segmentations; histopathologically confirmed lesion segmentations; two raters for the test set |
| **Format** | `.mha` (files named like `10000_1000000_t2w.mha`: patient ID, study ID, sequence) | DICOM; Ktrans as MHD/ZRAW; lesion info as CSV/DOCX | Excel/CSV + PROSTATEx images | See challenge page | See repository/Zenodo record |
| **Access & license** | Zenodo record 6624726, 5 fold archives (~26.9 GB). **CC BY-NC 4.0: non-commercial only**, attribution required | TCIA: TCIA Data Retriever download; **CC BY 3.0**; follow the TCIA Data Usage Policy and cite the DOI | TCIA, separate downloads | grand-challenge.org registration | Zenodo (train: 10.5281/zenodo.6481141, test: 10.5281/zenodo.6592345); **data license not stated on the pages we checked**, so ask a mentor before use |
| **Free-text reports?** | **No** | **No** | **No** | **No** | **No** |
| **Caveats** | Some patients have more than one study (1,500 cases vs 1,476 patients). Human vs AI-derived labels must not be mixed silently. | **TCIA states PROSTATEx is superseded by PI-CAI and deprecated as a benchmark** | Small; labels are per lesion, not per patient | T2W only; **test submission may no longer be possible**, so later papers split the 50 training cases themselves | Small; check the license |
| **Primary reference** | Saha et al., *Lancet Oncology* 2024 | Use the citation listed on the TCIA collection page | (TCIA collection page) | Litjens et al., *Medical Image Analysis* 2014 | Adams et al., *Computers in Biology and Medicine* 2022 |

#### How each dataset could serve our tracks

| Dataset | Track A (evaluate existing VLMs) | Track B (prostate-specific CLIP) |
|---|---|---|
| PI-CAI | Main benchmark for zero-shot / linear-probe csPCa classification and retrieval | Main source of image + **annotation-derived text** pairs (B1) |
| PROSTATEx / -2 | Secondary/historical comparison; lesion-level tasks; possible external test set (check for overlap with other cohorts) | Extra pairs, built from `ClinSig` / Grade Group |
| PROMISE12 | Localisation sanity checks: does a model's attention fall on the gland? | Gland masks for cropping/preprocessing |
| Prostate158 | External test set from a different institution; zonal localisation | Zonal and lesion masks for building location-aware text ("lesion in left PZ") |

### 5.5 Where text comes from in Track B

Because public datasets have no reports, **B1** builds text from structured fields. For example, from a PI-CAI marksheet row (lesion PI-RADS 4, lesion Gleason score 3+4, PSA density 0.21) you could write:

> "Biparametric prostate MRI. Lesion with PI-RADS 4. Gleason score 3+4. PSA density 0.21."

This is **annotation-derived text**. Two consequences follow:

1. **It contains the label.** A model can score well by matching a few label words ("PI-RADS 4") instead of learning image anatomy. Evaluations must check for this kind of shortcut ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).
2. **It is far less varied than clinical language.** Results on B1 do **not** tell us how a model would do on authentic reports. That question belongs to **B2**, which requires ethics/IRB approval and a data-use agreement before any data is touched.

> The synthetic generator writes its templated sentences to a file called `reports.csv`. Despite the filename, that text is synthetic and annotation-derived. It is not a radiology report.

### 5.6 Rules for handling data in this project

1. **Never download restricted or licensed data to a personal device without mentor approval.** Never upload it to a cloud notebook, chatbot or shared drive that is not approved.
2. Data lives **outside git**, under the directory set by `PROSTATE_VLM_DATA_ROOT` (see [.env.example](../../.env.example) and [configs/base.yaml](../../configs/base.yaml)).
3. Use the canonical layout from [ProjectPaths](../../src/prostate_vlm/utils/paths.py):

   ```text
   <data_root>/
       raw/          original downloads, never modified
       interim/      intermediate outputs (e.g. resampled volumes)
       processed/    model-ready arrays
       annotations/  label files (masks, CSVs)
       splits/       patient-level split files
   ```

4. **Never log, print in notebooks you share, or commit patient or study IDs** beyond the pseudonyms the dataset provides, and never any real-world identifiers.
5. Follow each license: PI-CAI is **non-commercial**; TCIA requires **citation**.
6. If something looks like PHI (a name in a header, text burned into an image), **stop and tell a mentor.**

### 5.7 Patient-level splitting

**Intuition:** If you study for a test using the exact questions that will appear on it, your score says nothing about how well you understand the subject. If slices from the same patient appear in both the training and test sets, the model "has seen the test questions".

**Technical definition:** **Data leakage** occurs when information from the evaluation data influences training. In imaging, adjacent slices of one patient look nearly identical, and two studies of one patient share anatomy. A model can memorise patient-specific appearance, so a test score on a leaky split overestimates performance on *new patients*. A **patient-level split** assigns each patient, with *all* their studies and slices, to exactly one of train, validation or test.

**In Prostate-VLM:** PI-CAI contains **1,500 cases from 1,476 patients**. Some patients therefore have **more than one study**. Splitting by `study_id` (or by case) would still leak. Split by `patient_id`.

#### Worked example of leakage (synthetic data)

The synthetic phantom has 60 patients × 16 slices = 960 slices.

```python
import sys

sys.path.insert(0, "docs/onboarding/exercises")  # run from the repository root

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from synthetic_prostate import make_dataset, slice_table

cases = make_dataset(n_patients=60, seed=0)
slices = pd.DataFrame(slice_table(cases))
print(slices.shape)

# WRONG: random slice-level split
tr, te = train_test_split(slices, test_size=0.2, random_state=0)
shared = set(tr.patient_id) & set(te.patient_id)
print("slice-level split: patients in both train and test =", len(shared))

# RIGHT: patient-level split
gss = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=0)
tr_idx, te_idx = next(gss.split(slices, groups=slices.patient_id))
tr, te = slices.iloc[tr_idx], slices.iloc[te_idx]
print("patient-level split: patients in both =", len(set(tr.patient_id) & set(te.patient_id)))
```

Output:

```text
(960, 4)
slice-level split: patients in both train and test = 57
patient-level split: patients in both = 0
```

With a random slice split, 57 of 60 patients leak into both sets.

#### Beyond "no shared patients"

- **Stratify by label:** make sure each split has roughly the same fraction of csPCa-positive patients. With only 28% positives, a small test set could end up with very few positives by chance. scikit-learn's `StratifiedGroupKFold` does grouping and stratification together.
- **Consider centre/scanner:** PI-CAI comes from three centres. A random split mixes centres. A **leave-one-centre-out** split tests generalisation to a new hospital, which is a harder and more honest test (see [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).
- **Save the split as a file** (under `<data_root>/splits/`) and reuse it. Never re-split randomly per experiment, or results stop being comparable.
- **Watch cross-dataset overlap:** when combining datasets from the same institutions, check whether the same patients might appear in both.

## 6. Real project example

The repository does not yet contain dataset loaders (**[Planned]**). You can still practise the full workflow on the synthetic phantom:

```bash
python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding --mha --nifti
```

The `--mha` and `--nifti` flags need SimpleITK and NiBabel (`pip install -e ".[imaging]"`). This produces:

| File | Mirrors which real-data concept |
|---|---|
| `metadata.csv` (one row per patient) | PI-CAI `marksheet.csv`: `psa_ng_ml` ≈ `psa`, `psa_density` ≈ `psad`, `pirads` ≈ `lesion_PIRADS`, `cspca` = ISUP ≥ 2 |
| `volumes/SYN-0000.npz` with `t2w`, `adc`, `gland_mask`, `zone_mask`, `lesion_mask`, `spacing` | Image volumes + whole-gland, zonal and lesion masks |
| `mha/*.mha`, `nifti/*.nii.gz` | The real file formats you will meet |
| `reports.csv` | **Annotation-derived (templated) text** for Track B1-style practice. Not radiology reports. |

[Implemented] code you should already reuse when handling data:

| Need | Use |
|---|---|
| Where data lives | `ProjectPaths.from_config(load_config("configs/base.yaml"))` in [paths.py](../../src/prostate_vlm/utils/paths.py) |
| Reproducible random splits | `seed_everything(seed)` in [seed.py](../../src/prostate_vlm/utils/seed.py) |
| Logging without PHI | `setup_logging()` in [log.py](../../src/prostate_vlm/utils/log.py) |

## 7. Visual explanation

```mermaid
flowchart LR
    subgraph WRONG["Slice-level split (leaky)"]
        direction TB
        PA["Patient A slices 1-16"] --> TRW["Train: A3, A4, A7, B1 ..."]
        PA --> TEW["Test: A5, A6, B2 ..."]
    end
    subgraph RIGHT["Patient-level split"]
        direction TB
        PA2["Patient A (all studies, all slices)"] --> TRR["Train"]
        PB2["Patient B (all studies, all slices)"] --> TER["Test"]
    end
```
*Caption: in a slice-level split, neighbouring, near-identical slices of the same patient land in both sets. A patient-level split keeps each person in exactly one set.*

```mermaid
flowchart TD
    SRC["Structured labels: PI-RADS, ISUP, zone, PSA"] --> B1["B1: annotation-derived text"]
    REP["Authentic de-identified reports"] -->|"only after ethics/IRB approval and a data-use agreement"| B2["B2: report-based training"]
    B1 --> B3["B3: B1 pretraining, then B2"]
    B2 --> B3
```
*Caption: where the text in Track B comes from, and which sources need approval.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Public datasets come with radiology reports." | None of the five datasets here include free-text reports. Our B1 text is generated from labels. |
| "Splitting by study or case is the same as splitting by patient." | Not when patients have multiple studies. PI-CAI has 1,500 cases from 1,476 patients. |
| "The label is the truth." | Labels are a *reference standard*: biopsies can miss tumours, readers disagree, and some PI-CAI labels are AI-derived. |
| "The NumPy array shape tells me the physical size." | You also need **spacing**, and you must know the axis order: SimpleITK arrays are (z, y, x). |
| "Public data is anonymous, so I can put it anywhere." | Licenses and usage policies still apply (PI-CAI is non-commercial). Store data only where your mentor approves. |
| "More slices means more independent examples." | Slices from one patient are strongly correlated. The effective sample size is closer to the number of *patients*. |

## 9. Hands-on exercise

From [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

- **B1**: load a synthetic `.npz` case and inspect its arrays.
- **B2**: read `metadata.csv` with pandas and compute class balance per centre.
- **B4**: report shape, spacing and physical size, and compare axis order between `.npz`, NIfTI and MHA.
- **I7**: build a patient-level split and measure the leakage of a slice-level split.

**In-module activity (20 min):** using the dataset table above, write a half-page "dataset card" for PI-CAI that answers:
1. What is the unit of a label (patient, study or lesion)?
2. Which labels are human and which are AI-derived?
3. What may and may not be done under CC BY-NC 4.0?
4. What text could be generated for B1, and which words in it would leak the label?

## 10. Knowledge check

Quick self-check:

1. PI-CAI has 1,500 cases but 1,476 patients. What does this imply for how you split the data?
2. Why can't you compute a lesion's size in millimetres from the NumPy array alone?
3. Why is "annotation-derived text" a more accurate name than "report" for our B1 text?

Full set: [Knowledge checks → Module 09](KNOWLEDGE_CHECKS.md#module-09)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [DICOM standard: About](https://www.dicomstandard.org/about) | What DICOM is and why every scanner uses it |
| [NIfTI (NIMH)](https://nifti.nimh.nih.gov/) | Origin and structure of the NIfTI format |
| [pydicom documentation](https://pydicom.github.io/pydicom/stable/) | Reading DICOM headers and pixel data in Python |
| [SimpleITK documentation](https://simpleitk.readthedocs.io/en/master/) and [SimpleITK notebooks](https://simpleitk.org/SimpleITK-Notebooks/) | Image geometry (spacing, origin, direction) and resampling |
| [NiBabel: getting started](https://nipy.org/nibabel/gettingstarted.html) | Loading NIfTI files and their affine |
| [PI-CAI challenge](https://pi-cai.grand-challenge.org/), [PI-CAI data on Zenodo](https://zenodo.org/records/6624726), [picai_labels](https://github.com/DIAGNijmegen/picai_labels) | Official description, download, license and label types for our main dataset |
| [PI-CAI study, Saha et al., Lancet Oncology 2024](https://doi.org/10.1016/S1470-2045(24)00220-1) | How the dataset was used to compare AI with radiologists |
| [PROSTATEx on TCIA](https://www.cancerimagingarchive.net/collection/prostatex/) and [TCIA data usage policies](https://www.cancerimagingarchive.net/data-usage-policies-and-restrictions/) | Contents of PROSTATEx/PROSTATEx-2 and the rules for using TCIA data |
| [PROMISE12 challenge](https://promise12.grand-challenge.org/) and [Litjens et al. 2014](https://doi.org/10.1016/j.media.2013.12.002) | Multi-centre prostate segmentation benchmark |
| [Prostate158 repository](https://github.com/kbressem/prostate158) and [Adams et al. 2022](https://doi.org/10.1016/j.compbiomed.2022.105817) | An expert-annotated zonal + lesion dataset |
| [Roberts et al. 2021, Nature Machine Intelligence](https://www.nature.com/articles/s42256-021-00307-0) | Real examples of how dataset problems invalidated published medical AI results |
| [scikit-learn: cross-validation (group splitters)](https://scikit-learn.org/stable/modules/cross_validation.html) | `GroupKFold`, `StratifiedGroupKFold` and `GroupShuffleSplit` |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain the difference between DICOM, NIfTI and MHA, and say which one PI-CAI uses.
- [ ] Explain spacing, origin and orientation, and compute a physical size and volume from shape + spacing.
- [ ] Name the label types available in PI-CAI and say which are human vs AI-derived.
- [ ] Describe each of the five datasets: contents, access and one key caveat.
- [ ] Explain why no public dataset supports B2, and what B1 text is.
- [ ] Demonstrate leakage from a slice-level split and fix it with a patient-level split (exercise I7).
- [ ] State the project's data-handling rules from Section 5.6 without looking.

---

← Previous: [Module 08: CLIP and Contrastive Learning](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 10: Research Methodology](MODULE_10_RESEARCH_METHODOLOGY.md) →

<!-- Maintainers: when a dataset is added, removed or re-licensed, update Section 5.4 (table + verification date), Section 5.5 and Section 6. -->
