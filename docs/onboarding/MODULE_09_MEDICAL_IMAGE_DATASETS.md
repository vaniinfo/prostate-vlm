# Module 09: Medical Image Datasets

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| Stage 6: Medical AI research | 4 hours (+2.5 h for P1) | [Module 02](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md), [Module 03](MODULE_03_MRI_FUNDAMENTALS.md), [Module 04](MODULE_04_PYTHON_AND_PYTORCH.md), [Module 05](MODULE_05_MACHINE_LEARNING.md) | B1, B2, B4, I7, P1 |

---

## 1. What are we learning?

This module covers how medical imaging data is **stored**, **labelled**, **identified** and **shared**, and which public prostate MRI datasets matter for Prostate-VLM. It covers:

- File formats: **DICOM**, **NIfTI**, **MHA/MHD** and **NRRD**.
- What an image volume is, and the **metadata** you need to interpret it (spacing, origin, orientation).
- Kinds of annotations: **segmentation masks**, **bounding boxes**, **point coordinates**, **clinical labels** and **text**.
- **Patient identifiers**, pseudonymisation, and why privacy rules exist.
- Five public datasets: **PI-CAI**, **PROSTATEx**, **PROSTATEx-2**, **PROMISE12** and **Prostate158**. For each, what it really contains and what it does not.
- The project's **external test set**, **Prostate-MRI-US-Biopsy**, and how it differs from PI-CAI.
- What the project learned in Phase 1 (dataset survey) and Phase 2 (first checks of the real PI-CAI label files), including one surprise in the PI-CAI clinical table.
- Why we must **split data by patient**, never by slice or exam.

## 2. Why does it matter to Prostate-VLM?

Every experiment in both research tracks starts with a dataset. Many medical AI papers have reported results that were too optimistic. The cause was not a bad model but a data mistake: the same patient appeared in training and testing, a label was misunderstood, or a "report" turned out to be generated from the label itself. See Roberts et al., 2021, in [Further reading](#11-further-reading).

This matters especially for Prostate-VLM. A vision-language model needs **paired images and text**, and **none of the public prostate MRI datasets below include free-text radiology reports.** The Phase 1 survey searched further and found **no public dataset with authentic prostate MRI reports at a useful scale**. The only public source of report text is TCIA PROSTATE-DIAGNOSIS: about 54 subjects, older 1.5 T scans, report content not yet inspected ([PAIRED_DATA_ASSESSMENT.md](../PAIRED_DATA_ASSESSMENT.md)). Every published prostate model trained on MRI–report pairs used hospital data that was not released. Understanding what text we actually have, and what we do not, shapes the whole of Track B:

| Track B sub-track | Text source | Status (Phase 1 decision, 2026-12-21) |
|---|---|---|
| **B1** | **Annotation-derived clinical text**: standardized sentences built from verified structured fields (PI-RADS, ISUP grade, PSA, volume, expert lesion masks) | **Go.** Possible with public data; the basis of Study 2 |
| **B2** | **Authentic de-identified radiology reports** | **Future extension.** Needs an institutional partner (ethics/IRB approval, a data-use agreement, de-identification). Not a dependency of current work |
| **B3** | B1 pretraining, then continued training on B2 | Only if B2 data ever exists |

> **Vocabulary rule for this project:** call B1 text **annotation-derived clinical text**. Never call it "radiology reports" or "real reports". It is generated from labels. Calling it a report overstates what the model has learned.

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

T2W, ADC and high-b DWI are acquired separately. They can have **different spacing and field of view**, and the patient may move between them. Before stacking them as channels (for example, T2W + ADC as a 2-channel image), you must **resample** them onto a common grid using their geometry metadata.

**Intuition:** two maps of the same town drawn at different scales. To overlay them, you line up the street addresses (physical millimetres), not the grid squares (voxel indices).

**Technical definition:** **resampling** computes the image values at the voxel centres of a new grid. Each new voxel centre is converted to a physical point, and the source image is interpolated at that point. **Registration** is a different step: it *estimates a transform* (for example, a 6 mm shift) that makes two images of a moving patient line up.

**In Prostate-VLM:** the Phase 2 data package (in development) provides `resample_to_reference` in [preprocessing.py](../../src/prostate_vlm/data/preprocessing.py). It resamples HBV and ADC onto the T2W grid in physical space. Three rules follow from its design:

- **Resampling is not registration.** Header-based resampling puts together voxels that share a *scanner* coordinate. If the patient moved between T2W and DWI, or the echo-planar DWI image is distorted, the sequences stay misaligned. The pipeline *measures* residual misalignment (`estimate_misalignment`) and reports it, and the QA figures include a T2W/ADC checkerboard to make it visible. It does not silently "fix" it.
- **Images and masks are interpolated differently.** Continuous images use linear interpolation. Label masks use **nearest-neighbour** interpolation, because averaging the labels 0 and 2 at a lesion border would invent a "1", which is a label that does not exist.
- **ADC keeps its units.** ADC is a measured quantity (PI-CAI: 10⁻⁶ mm²/s), so the raw values are kept next to the normalised channel.

Exercise **P1** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md#p1--your-first-prostate-mri-exam) lets you try all three.

### 5.4 Public prostate MRI datasets

> **Current source of truth (2026-12-25):** the project-wide [dataset registry](../DATASET_REGISTRY.md) lists every dataset we know about, with access, licence, overlap and project role. It adds newer entries (e.g. UCSF ProstateMR, kept *unopened* as a candidate) and corrections. Use it when the table below disagrees. See also [why datasets are not directly comparable](../DATASET_COMPARABILITY.md).
>
> **Verified on 2026-12-21** against the dataset pages linked below, the Phase 1 survey ([DATASETS.md](../DATASETS.md)) and, for PI-CAI, the downloaded `picai_labels` files. **Re-check before use:** datasets get new versions, new labels and new license terms.

| | **PI-CAI** (public training & development set) | **PROSTATEx** | **PROSTATEx-2** | **PROMISE12** | **Prostate158** |
|---|---|---|---|---|---|
| **Main purpose** | Detection of clinically significant prostate cancer (csPCa) | Classify lesions as clinically significant or not | Predict Gleason Grade Group of lesions | Whole-prostate segmentation | Zonal + lesion segmentation, cancer detection |
| **Size** | 1,500 cases from 1,476 patients; 3 Dutch centres; 2012–2021 | 346 subjects (challenge: 204 train / 140 test) | 112 training findings, 70 test findings | 100 cases from 4 centres (50 training with segmentations; the rest held out for testing) | 158 exams (139 train / 19 test) |
| **Sequences** | Biparametric MRI (bpMRI): axial T2W (`t2w`), high-b DWI (`hbv`) and ADC (`adc`) for every exam, plus optional sagittal (`sag`) and coronal (`cor`) T2W. **No DCE** (no contrast injection). | T2W, proton-density weighted, DCE, DWI, ADC (b = 50/400/800), Ktrans maps | Same images as PROSTATEx | Axial T2W only | T2W, DWI, ADC at 3 T |
| **Labels** | Case-level csPCa = ISUP ≥ 2: 425 positive, 1,075 negative. **Negatives include PI-RADS ≤ 2 exams that were never biopsied** (no follow-up). Lesion masks in `picai_labels`: **human expert for all 1,500 cases since the 2025 update** (Pooch et al.), plus AI-derived masks (Bosma22a). Whole-gland and zonal (PZ/TZ) masks are **AI-derived only**. `marksheet.csv`: age, PSA, prostate volume, PSA density, histopathology type, lesion PI-RADS, lesion Gleason score, lesion ISUP, centre. Routine-practice PI-RADS for all cases was added in July 2026 | Findings CSV: lesion coordinates (voxel i, j, k) and `ClinSig` (training set only); separate test reference CSV | Lesion centroids + Gleason Grade Group (training only) | Whole-prostate segmentation | Expert TZ and PZ segmentations; histopathologically confirmed lesion segmentations; two raters for the test set. **csPCa defined as GGG ≥ 1** (not ISUP ≥ 2) |
| **Format** | `.mha` (files named `<patient>_<study>_t2w.mha`: patient ID, study ID, sequence) | DICOM; Ktrans as MHD/ZRAW; lesion info as CSV/DOCX | Excel/CSV + PROSTATEx images | See challenge page | See repository/Zenodo record |
| **Access & license** | Zenodo record 6624726, 5 fold archives (~26.9 GB). **CC BY-NC 4.0: non-commercial only**, attribution required | TCIA: TCIA Data Retriever download; **CC BY 3.0**; follow the TCIA Data Usage Policy and cite the DOI | TCIA, separate downloads | grand-challenge.org registration | Zenodo (train: 10.5281/zenodo.6481141, test: 10.5281/zenodo.6592345). **Access by request** (institutional e-mail); **sharing prohibited**; data license not stated. Needs mentor approval |
| **Free-text reports?** | **No** | **No** | **No** | **No** | **No** |
| **Caveats** | Some patients have more than one study (1,500 cases vs 1,476 patients). Human vs AI-derived labels must not be mixed silently. **The organisers say the routine PI-RADS must not be used to benchmark AI.** | **Contained in PI-CAI** (see 5.4.1). TCIA states PROSTATEx is superseded by PI-CAI and deprecated as a benchmark. **Excluded** from Prostate-VLM experiments | Small; labels are per lesion, not per patient | T2W only; **test submission may no longer be possible**, so later papers split the 50 training cases themselves | Small; different csPCa definition; restricted access. **Deferred** (optional external set later) |
| **Primary reference** | Saha et al., *Lancet Oncology* 2024 | Use the citation listed on the TCIA collection page | (TCIA collection page) | Litjens et al., *Medical Image Analysis* 2014 | Adams et al., *Computers in Biology and Medicine* 2022 |

#### How each dataset serves the project (decided after Phase 1)

| Dataset | Role | Why |
|---|---|---|
| PI-CAI public | **Development set** for Study 1 (benchmark of existing VLMs, Track A) and Study 2 (annotation-derived text, Track B1), with patient-level train/validation/test splits | Largest open bpMRI set with histopathology labels and expert lesion masks |
| Prostate-MRI-US-Biopsy | **External test set** (see 5.4.2) | Different country and institution, CC BY 4.0, no patient overlap expected |
| PROSTATEx / -2 | **Not used** | Contained in PI-CAI (see 5.4.1); using it would test a model on patients it trained on |
| PROMISE12 | Not planned | T2W only, no cancer labels; login required and license not found |
| Prostate158 | **Deferred** (possible later external set) | Access by request, sharing prohibited, and a different csPCa definition (GGG ≥ 1) |

Source: [PHASE_1_SUMMARY.md](../PHASE_1_SUMMARY.md) §3 and §8, [DATASETS.md](../DATASETS.md) and [EXPERIMENTAL_DESIGN.md](../EXPERIMENTAL_DESIGN.md) §1.1.

#### 5.4.1 PI-CAI: what we found when we read the files

In Phase 2 the team downloaded the PI-CAI label repository and checked its contents against the documentation. Three findings are worth learning from.

**1. Counts and label sources match the documentation.** `marksheet.csv` has 1,500 rows (exams) from 1,476 patients, and 425 rows are csPCa-positive. 468 exams have an empty `histopath_type`: no tissue was taken, and every one of them is labelled negative with a highest PI-RADS of 1 or 2. Their "negative" label therefore comes from MRI alone, not from a pathologist. This is part of the PI-CAI csPCa definition, and it is a limitation to state in any paper.

**2. A column that does not line up the way you would guess (read the data, don't assume).** Each row lists its lesions in comma-separated columns. For example (made-up values in the real format):

| `lesion_PIRADS` | `lesion_GS` (Gleason) | `lesion_ISUP` |
|---|---|---|
| `4,2,N/A` | `N/A,3+3,4+4` | `1,4` |

There are three lesions but only two ISUP values. The `lesion_ISUP` column **skips lesions whose Gleason score is `N/A`** (lesions that were not sampled). So the ISUP values belong, in order, to the lesions whose Gleason score is *not* `N/A`: lesion 1 has no grade, lesion 2 is ISUP 1, lesion 3 is ISUP 4. If you naively paired the columns position by position, you would give lesion 1 the grade of lesion 2. The project's parser (`parse_lesions` in [picai.py](../../src/prostate_vlm/data/picai.py)) aligns them this way, recomputes ISUP from each Gleason score, and flags any row where they disagree. On the full marksheet (106 rows contain an `N/A` Gleason entry) every row of the 1,500 matched. A `PI-RADS` of `N/A` means something different again: a lesion found by pathology that was **not seen on MRI**. Three columns, three different meanings of "missing".

> **Lesson:** documentation describes a dataset; only the files are the dataset. Before using any column, check how it behaves on real rows, and write an automated test for what you found.

**3. PROSTATEx is inside PI-CAI.** The file `additional_resources/ProstateX-mapping.json` in `picai_labels` links **328 PROSTATEx exams from 327 PROSTATEx subjects** to PI-CAI exams. (The TCIA PROSTATEx page goes further and says *all* PROSTATEx cases are included; the two sources disagree on the exact number.) Training on PI-CAI and testing on PROSTATEx would therefore test the model on patients it has already seen. **Never combine the two, and never use PROSTATEx as an independent test set.** The split code can check known links between datasets (`check_leakage(..., cross_dataset_links=...)` in [splitting.py](../../src/prostate_vlm/data/splitting.py)).

#### 5.4.2 External test set: Prostate-MRI-US-Biopsy

**Intuition:** a student who aces practice tests from their own teacher might struggle with a test written by a different school. External testing checks whether a model's skill travels.

**Technical definition:** an **external test set** comes from a different source (institution, country, scanners, patient population) than the development data, and is used only for final evaluation.

**In Prostate-VLM:** the external test set is **Prostate-MRI-US-Biopsy** from UCLA (TCIA; **CC BY 4.0**; version 2, 2023). Its metadata was checked in detail before downloading; see [EXTERNAL_DATASET_VERIFICATION.md](../EXTERNAL_DATASET_VERIFICATION.md). It has 1,151 patients; 842 have MRI, and 799 of those have a complete T2W + ADC + high-b exam. The differences from PI-CAI matter as much as the similarities:

| | PI-CAI public (development) | Prostate-MRI-US-Biopsy (external) | Why it matters |
|---|---|---|---|
| Where | Dutch centres | UCLA, USA | A genuinely new hospital and population |
| Reference standard | Biopsy or prostatectomy, ISUP ≥ 2 | **Biopsy only** (MRI–ultrasound fusion + systematic cores); csPCa must be derived from per-core Gleason scores | Biopsy can miss cancer; a time window between MRI and biopsy must be fixed |
| Negatives | Include MRI-negative exams that were **never biopsied** | **Every patient was biopsied**; almost all had a suspicious MRI region | A different, more suspicious population, so AUROC and specificity are not directly comparable |
| T2W | Mostly 2D axial (to be re-checked) | Mostly **3D T2 SPACE**, 0.66 mm in-plane, 1.5 mm slices | A large change in image appearance and resolution |
| Radiologist score | PI-RADS (routine practice) | **UCLA score 1–5**, "similar to" but **not** PI-RADS | Do not treat the two scores as the same scale |
| Lesion labels | Expert csPCa masks | Radiologist **suspicion** regions (cancer or not), no csPCa masks | Lesion-level evaluation needs derived, approximate labels |
| Pretraining leakage | — | Used to pretrain the **Triad** and **VoxForge** foundation models | For models initialised from them, this test set is **not clean**; report that explicitly |

The verdict in the verification report: suitable for **exam- or patient-level** csPCa testing on the complete-bpMRI subset, with the caveats above; only conditionally suitable for lesion-level testing.

### 5.5 Where text comes from in Track B

Because public datasets have no reports, **B1** builds text from structured fields. For example, from a PI-CAI marksheet row (lesion PI-RADS 4, lesion Gleason score 3+4, PSA density 0.21) you could write:

> "Biparametric prostate MRI. Lesion with PI-RADS 4. Gleason score 3+4. PSA density 0.21."

This is **annotation-derived clinical text**. Two consequences follow:

1. **It contains the label.** A model can score well by matching a few label words ("PI-RADS 4") instead of learning image anatomy. Evaluations must check for this kind of shortcut ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)).
2. **It is far less varied than clinical language.** Results on B1 do **not** tell us how a model would do on authentic reports. That question belongs to **B2**, which requires an institutional partner, ethics/IRB approval and a data-use agreement before any data is touched.

The project's text generator (`prostate_vlm.data.text`, Phase 2, in development) follows strict rules. They are good rules for anyone who turns labels into sentences:

| Rule | Example of what it prevents |
|---|---|
| **Use only verified annotations, and keep a trace** from every sentence back to the field it came from | A sentence nobody can check |
| **Never invent imaging features.** PI-CAI does not annotate T2 signal, diffusion restriction, contrast enhancement or extraprostatic extension, so the text never mentions them | "Lesion is T2-hypointense with restricted diffusion", which might be true but is not in the data |
| **Missing is not negative** | Writing "PSA normal" when the PSA field is empty. The text says "not available" instead |
| **Keep radiology and pathology apart** | Mixing a PI-RADS score (the radiologist's suspicion) with an ISUP grade (the pathologist's result) in one claim |
| **Mark equivalent sentences** | Two paraphrases of the same facts are treated as the same description, not as different ones |

The last rule matters for contrastive training: many patients get clinically equivalent descriptions, and treating them as "different" creates false negatives ([Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md) section 4.2).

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
- **Watch cross-dataset overlap:** when combining datasets from the same institutions, check whether the same patients might appear in both. PROSTATEx inside PI-CAI (section 5.4.1) is the real example in this project.

#### How the project does it (Phase 2)

The data package's [splitting.py](../../src/prostate_vlm/data/splitting.py) puts these rules into code:

- `SplitUnit` describes one exam (dataset, patient ID, exam ID, stratum such as `csPCa=True`).
- `make_development_split` assigns **patients** to 5 folds, stratified by label, with a fixed seed, and turns them into train/val/test. A patient with two exams cannot be split.
- The resulting `SplitManifest` records its parameters and a **SHA-256 hash** of its content, so anyone can check that a split file has not changed.
- `check_leakage` tests a manifest: no patient in more than one split; external test data never in train/val; optionally, no duplicate images across splits, known cross-dataset links in the same split, and preprocessing statistics fitted on training data only.
- Split files contain patient IDs, so they live in `<data_root>/splits/` and are **never committed**.

Exercise P1 has you break and then fix a split with these tools.

## 6. Real project example

### 6.1 The onboarding phantom (exercises B1–A6)

You can practise the full workflow on the synthetic onboarding phantom:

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

### 6.2 The Phase 2 data package (exercise P1)

Phase 2 added a data package, [src/prostate_vlm/data/](../../src/prostate_vlm/data/). It is **in development**: the code exists and has automated tests ([tests/test_data.py](../../tests/test_data.py)), but names and details may still change. Read the source before relying on any detail below.

| Step | Module | What it does |
|---|---|---|
| Read images | `io.py` | Reads MHA/NIfTI/NRRD/DICOM with SimpleITK, keeping spacing, origin and direction; arrays are `[z, y, x]` |
| Identify sequences | `sequences.py` | PI-CAI filename convention first (`_t2w`, `_hbv`, `_adc`, `_sag`, `_cor`); a DICOM-header heuristic otherwise. **Ambiguous series are flagged as `UNKNOWN`, never guessed** |
| Describe each exam | `picai.py`, `contract.py` | Builds one `ExamRecord` per exam (the "data contract"): files, geometry, clinical fields, lesions, mask sources (expert or AI), label provenance and QA flags |
| Preprocess | `preprocessing.py` | Resampling in physical space, alignment checks, intensity normalisation (section 5.3) |
| Split | `splitting.py` | Patient-level manifests and leakage checks (section 5.7) |
| Model inputs | `views.py` | 2D / 2.5D / 3D views, kept separate by evaluation setting ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md) section 4.8) |
| Text | `text.py` | Annotation-derived clinical text with traceable statements (section 5.5) |
| QA figures | `visualization.py` | T2W / HBV / ADC on one grid with mask contours and a T2W/ADC checkerboard |
| Test data | `synthetic.py` | `make_fake_picai`: tiny PI-CAI-shaped phantoms (no patient data) for tests and exercise P1 |

The Phase 2 plan is to check a small representative subset before processing the full dataset: images load, sequences are identified, annotations match the images, alignment is acceptable, splits pass the leakage checks and preprocessing is reproducible.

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
    SRC["Verified structured labels: PI-RADS, ISUP, PSA, expert masks"] --> B1["B1: annotation-derived clinical text"]
    REP["Authentic de-identified reports (institutional partner)"] -->|"only after ethics/IRB approval and a data-use agreement"| B2["B2: report-based training (future)"]
    B1 --> B3["B3: B1 pretraining, then B2"]
    B2 --> B3
```
*Caption: where the text in Track B comes from, and which sources need approval.*

```mermaid
flowchart LR
    PICAI["PI-CAI public<br/>1,500 exams / 1,476 patients"] --> SPLIT["Patient-level split<br/>train / val / test"]
    PX["PROSTATEx<br/>(328 exams already inside PI-CAI)"] -. "excluded" .-> SPLIT
    SPLIT --> DEV["Development and internal test"]
    UCLA["Prostate-MRI-US-Biopsy (UCLA)"] --> EXT["External test only<br/>never used for training or tuning"]
    P158["Prostate158"] -. "deferred" .-> EXT
```
*Caption: dataset roles after Phase 1. Dotted arrows are not used now.*

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "Public datasets come with radiology reports." | None of the five datasets here include free-text reports. Our B1 text is generated from labels. |
| "Splitting by study or case is the same as splitting by patient." | Not when patients have multiple studies. PI-CAI has 1,500 cases from 1,476 patients. |
| "The label is the truth." | Labels are a *reference standard*: biopsies can miss tumours, readers disagree, and some PI-CAI labels are AI-derived. |
| "The NumPy array shape tells me the physical size." | You also need **spacing**, and you must know the axis order: SimpleITK arrays are (z, y, x). |
| "Public data is anonymous, so I can put it anywhere." | Licenses and usage policies still apply (PI-CAI is non-commercial). Store data only where your mentor approves. |
| "More slices means more independent examples." | Slices from one patient are strongly correlated. The effective sample size is closer to the number of *patients*. |
| "PROSTATEx is a separate dataset, so it is a good external test for a PI-CAI model." | PROSTATEx exams are inside PI-CAI (328 mapped exams). Testing on them means testing on training patients. |
| "csPCa means the same thing in every dataset." | PI-CAI: ISUP ≥ 2, with unbiopsied MRI-negatives counted as negative. Prostate158: GGG ≥ 1. Prostate-MRI-US-Biopsy: must be derived from biopsy cores. Harmonise the definition explicitly in every experiment. |
| "If the documentation says a column holds one value per lesion, I can zip the columns together." | PI-CAI's `lesion_ISUP` skips unsampled lesions. Check real rows before trusting any column. |
| "Resampling ADC onto the T2W grid aligns them." | Resampling uses scanner coordinates. If the patient moved between acquisitions, the images remain misaligned. Check QA figures. |

## 9. Hands-on exercise

From [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md):

- **B1**: load a synthetic `.npz` case and inspect its arrays.
- **B2**: read `metadata.csv` with pandas and compute class balance per centre.
- **B4**: report shape, spacing and physical size, and compare axis order between `.npz`, NIfTI and MHA.
- **I7**: build a patient-level split and measure the leakage of a slice-level split.
- **P1** (~2.5 h, after B4 and I7): [your first prostate MRI exam](HANDS_ON_EXERCISES.md#p1--your-first-prostate-mri-exam). Load an exam with the project's data package, identify T2W/HBV/ADC, compare voxel grids, view corresponding slices, overlay the lesion mask, and make a patient-level split that passes the leakage checks.

**In-module activity (20 min):** using the dataset table above, write a half-page "dataset card" for PI-CAI that answers:
1. What is the unit of a label (patient, study or lesion)?
2. Which labels are human and which are AI-derived?
3. What may and may not be done under CC BY-NC 4.0?
4. What text could be generated for B1, and which words in it would leak the label?
5. Which concepts can the text *not* mention, because PI-CAI does not annotate them?
6. Two ways PI-CAI differs from Prostate-MRI-US-Biopsy that could change a model's AUROC on external testing.

## 10. Knowledge check

Quick self-check:

1. PI-CAI has 1,500 cases but 1,476 patients. What does this imply for how you split the data?
2. Why can't you compute a lesion's size in millimetres from the NumPy array alone?
3. Why is "annotation-derived text" a more accurate name than "report" for our B1 text?
4. Why must PROSTATEx never be used as a test set for a model developed on PI-CAI?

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
| [Prostate-MRI-US-Biopsy on TCIA](https://www.cancerimagingarchive.net/collection/prostate-mri-us-biopsy/) | Our external test set: contents, license and citation |
| Project docs: [DATASETS.md](../DATASETS.md), [EXTERNAL_DATASET_VERIFICATION.md](../EXTERNAL_DATASET_VERIFICATION.md), [PAIRED_DATA_ASSESSMENT.md](../PAIRED_DATA_ASSESSMENT.md) | The full Phase 1 dataset survey (20 datasets), the external-test-set check, and the search for public MRI–report pairs |
| [scikit-learn: cross-validation (group splitters)](https://scikit-learn.org/stable/modules/cross_validation.html) | `GroupKFold`, `StratifiedGroupKFold` and `GroupShuffleSplit` |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Explain the difference between DICOM, NIfTI and MHA, and say which one PI-CAI uses.
- [ ] Explain spacing, origin and orientation, and compute a physical size and volume from shape + spacing.
- [ ] Name the label types available in PI-CAI and say which are human vs AI-derived.
- [ ] Describe each of the five datasets: contents, access and one key caveat.
- [ ] Explain the role of each dataset in the project (development, external test, excluded, deferred), and why PROSTATEx is excluded.
- [ ] Name three differences between PI-CAI and Prostate-MRI-US-Biopsy that affect external validation.
- [ ] Explain the `lesion_ISUP` alignment rule in PI-CAI's marksheet, and what it teaches about reading data.
- [ ] Explain why no public dataset supports B2, what B1 annotation-derived clinical text is, and two rules it must follow.
- [ ] Complete exercise P1: resample with the right interpolation and explain why resampling is not registration.
- [ ] Demonstrate leakage from a slice-level split and fix it with a patient-level split (exercise I7).
- [ ] State the project's data-handling rules from Section 5.6 without looking.

---

← Previous: [Module 08: CLIP and Contrastive Learning](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 10: Research Methodology](MODULE_10_RESEARCH_METHODOLOGY.md) →

<!-- Maintainers: when a dataset is added, removed or re-licensed, update Section 5.4 (table + verification date, 5.4.1, 5.4.2), Section 5.5 and Section 6. When src/prostate_vlm/data changes, re-check Section 6.2 and re-run exercise P1. -->
