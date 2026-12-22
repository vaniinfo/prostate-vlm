# Hands-On Exercises

These exercises turn the ideas in the modules into working code. They go in order of difficulty: **Beginner (B1–B6) → Intermediate (I1–I7) → Advanced (A1–A6)**. By the end, you will have built a small CLIP-style image–text model and evaluated it the way a research paper would.

A separate **project-data exercise, P1**, teaches the data skills of the project's Phase 2 pipeline (loading an MRI exam, sequences, voxel grids, overlays, patient-level splits) using the real `prostate_vlm.data` package. Do it after B4 and I7. See [P1 — Your first prostate MRI exam](#p1--your-first-prostate-mri-exam).

A second project exercise, **P2**, teaches the evaluation skills of Phase 3 (metrics by hand vs the library, prevalence, confidence intervals, linear probes, zero-shot prompts, retrieval with repeated texts, VQA scoring and the external-evaluation lock) using the real `prostate_vlm.evaluation` package on synthetic data. Do it after I6 and [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md). See [P2 — Baselines and fair evaluation](#p2--baselines-and-fair-evaluation).

A third project exercise, **P3**, teaches the validation skills of Phase 3 checkpoint 2: patient-level cross-validation, validation optimism, threshold transfer, confidence intervals and paired tests, simple baselines, seed variability, reproducibility, and the reference standard. It uses the real `prostate_vlm.training.cv` and `prostate_vlm.evaluation.metrics` functions on synthetic data. Do it after P2 and [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md). See [P3 — Validation, cross-validation and simple baselines](#p3--validation-cross-validation-and-simple-baselines).

| Level | Exercises | Approx. total time | Modules you should have read first |
|---|---|---|---|
| Beginner | B1–B6 | ~6 h | [Module 3](MODULE_03_MRI_FUNDAMENTALS.md), [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) |
| Intermediate | I1–I7 | ~12 h | [Module 5](MODULE_05_MACHINE_LEARNING.md), [Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 7](MODULE_07_TRANSFORMERS_AND_VLMS.md), [Module 11](MODULE_11_EVALUATION_METRICS.md) |
| Advanced | A1–A6 | ~20 h | [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md), [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md) |
| Project data | P1 | ~2.5 h | [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md), plus B4 and I7 |
| Project evaluation | P2 | ~3 h | [Module 11](MODULE_11_EVALUATION_METRICS.md), [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md), plus I6 |
| Project validation | P3 | ~3 h | [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md), plus P2 (needs PyTorch) |

Time estimates assume you have read the linked module. Taking twice as long is normal and fine. If you get stuck for more than about 30 minutes, write down what you tried and ask your mentor.

---

## 0. Before you start

### 0.1 About the data: it is synthetic

Every exercise uses **synthetic "phantom" data** made by [`exercises/synthetic_prostate.py`](exercises/synthetic_prostate.py). It is **not medical data**. It copies a few *qualitative* features of biparametric prostate MRI:

- 3D volumes with thick slices: shape `(16, 64, 64)`, spacing `(3.0, 1.0, 1.0)` mm.
- A bright peripheral zone (PZ) and a darker transition zone (TZ) on T2W.
- Optional "lesions" that are dark on **both** T2W and ADC.

It also generates metadata (age, PSA, PI-RADS-like and ISUP-like labels) and one **templated, annotation-derived report-like sentence** per patient. The sentence is generated *from the labels*. It is **not a radiology report**: real reports are written by radiologists and are far more varied. The CSV column holding these sentences is called `report` for convenience only.

Why synthetic? Real datasets (see [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)) need downloads of tens of gigabytes, have licence terms, and must never be committed to Git. The synthetic data lets you practise the *whole workflow* today. **Never draw medical conclusions from it.**

### 0.2 Setup

From the repository root, inside your virtual environment (see [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md) and [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md)):

```bash
# 1. The project package plus test, imaging and plotting tools
pip install -e ".[dev,imaging,viz]"

# 2. PyTorch: use the command that https://pytorch.org/get-started/locally/ gives for
#    your computer. A CPU-only build is enough for every exercise here.

# 3. scikit-learn and pandas. These are part of the heavier "ml" extra; installing only
#    these two keeps setup small.
pip install scikit-learn pandas

# 4. Generate the synthetic dataset (60 patients, about 2 seconds)
python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding --nifti --mha
```

Expected output of step 4:

```text
Wrote 60 synthetic patients (21 with a lesion) to data/synthetic_onboarding
Reminder: this is synthetic toy data, not medical data.
```

This creates `data/synthetic_onboarding/` containing `metadata.csv`, `reports.csv`, `volumes/SYN-0000.npz` … `SYN-0059.npz`, plus `nifti/` and `mha/` copies of the T2W volumes. The `data/` folder is ignored by Git, so these files can never be committed by accident.

### 0.3 How to work

1. Open the starter file for your level:
   - [`exercises/beginner.py`](exercises/beginner.py)
   - [`exercises/intermediate.py`](exercises/intermediate.py)
   - [`exercises/advanced.py`](exercises/advanced.py)
2. Find the function for your exercise. Each one has a docstring with instructions and hints and currently contains `raise NotImplementedError`.
3. Replace that line with your code.
4. Run the whole file. Unfinished exercises print `TODO`; finished ones print results:
   ```bash
   python docs/onboarding/exercises/beginner.py
   ```
5. Compare your output with the **Expected output** below. Numbers marked "≈" may differ slightly if you made different (reasonable) choices. Exact numbers apply when you follow the instructions *and* use the same seed.
6. Figures are saved to `outputs/onboarding/` (also ignored by Git).

Work on a branch (see [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md)). Do **not** open pull requests that put your exercise solutions into the starter files: the starter files must stay unsolved for the next student.

**Solutions** are held by mentors (see `solutions/`). Please try each exercise honestly first; reading a solution before struggling with a problem removes most of what you would learn from it.

---

## Beginner exercises

### B1 — Load a NumPy array

**Objective:** Load one synthetic MRI case from disk and describe what is inside.

**Background:** An MRI volume in Python is a NumPy array: a grid of numbers with a *shape* and a *data type* (`dtype`). See [Module 4](MODULE_04_PYTHON_AND_PYTORCH.md).

**Instructions:**
1. Load `data/synthetic_onboarding/volumes/SYN-0000.npz`. Use `np.load` or the provided `load_case` helper.
2. For every array in the file, print its name, `shape`, `dtype`, minimum and maximum.
3. Return the arrays as a dictionary.

**Starter code:** `b1_load_case()` in [`exercises/beginner.py`](exercises/beginner.py).

**Expected output:**
```text
[B1] SYN-0000: arrays = ['adc', 'gland_mask', 'lesion_mask', 'spacing', 't2w', 'zone_mask']
[B1]   t2w          shape=(16, 64, 64)   dtype=float32  min=   271.54 max=  1034.46
[B1]   adc          shape=(16, 64, 64)   dtype=float32  min=   883.83 max=  2699.54
[B1]   gland_mask   shape=(16, 64, 64)   dtype=uint8    min=     0.00 max=     1.00
[B1]   zone_mask    shape=(16, 64, 64)   dtype=uint8    min=     0.00 max=     2.00
[B1]   lesion_mask  shape=(16, 64, 64)   dtype=uint8    min=     0.00 max=     0.00
[B1]   spacing      shape=(3,)           dtype=float32  min=     1.00 max=     3.00
```
`lesion_mask` has a maximum of 0 because SYN-0000 has no lesion.

**Common mistakes:**
- Using a path relative to the wrong folder. Run scripts from the repository root.
- Treating `zone_mask` as a yes/no mask. It has three values: 0 = outside, 1 = PZ, 2 = TZ.

**Extension challenge:** Loop over all 60 files and count how many have a non-empty `lesion_mask`. It should match the `lesion_present` column in `metadata.csv`.

**Estimated time:** 45 min

---

### B2 — Read a CSV file of patient metadata

**Objective:** Use pandas to summarise the cohort: how many patients, how many with a lesion, and how the groups differ.

**Background:** Real datasets come with tables of clinical information. For example, PI-CAI's `marksheet.csv` has PSA, prostate volume and PSA density ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). Knowing your class balance comes *before* any modelling ([Module 5](MODULE_05_MACHINE_LEARNING.md)).

**Instructions:**
1. Read `metadata.csv` with `pd.read_csv`.
2. Print:
   - the number of patients and the number of unique IDs;
   - the number and percentage with `lesion_present == 1`;
   - the number with `cspca == 1`;
   - the patients per `center`;
   - the mean `psa_ng_ml`, `psa_density` and `pirads` for patients with and without a lesion.

**Starter code:** `b2_read_metadata()` in [`exercises/beginner.py`](exercises/beginner.py).

**Expected output:**
```text
[B2] 60 patients, 60 unique IDs
[B2] lesion_present: 21 positive (35%)
[B2] csPCa (ISUP>=2): 16 positive (27%)
[B2] patients per center: {'A': 15, 'B': 22, 'C': 23}
[B2] mean values by lesion_present:
                psa_ng_ml  psa_density  pirads
lesion_present
0                    5.72         0.21    1.79
1                   10.46         0.39    4.29
```

**Common mistakes:**
- Confusing `lesion_present` (an imaging-like finding) with `cspca` (a pathology-like label, ISUP ≥ 2). In real data these are different things from different sources (see [Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)). Here, 5 lesion patients are not csPCa.
- Calling the mean of a 0/1 column a "mean label" without realising that it *is* the prevalence.

**Extension challenge:** Make a box plot of `psa_density` for each `lesion_present` group. Would PSA density alone separate the groups perfectly? What does that suggest about using it as a feature?

**Estimated time:** 45 min

---

### B3 — Display an MRI slice

**Objective:** Plot one axial slice as T2W and as ADC, with the gland and lesion outlined.

**Background:** Radiologists read MRI slice by slice and compare sequences at the same location ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md)).

**Instructions:**
1. Find the first patient with `lesion_present == 1`.
2. Find the slice index with the most lesion voxels: `lesion_mask.sum(axis=(1, 2))`, then `np.argmax`.
3. Make a figure with three panels:
   - T2W;
   - ADC, with a colorbar;
   - T2W with contour lines for `gland_mask` (yellow) and `lesion_mask` (red).
   Use `cmap="gray"`.
4. Save the figure to `outputs/onboarding/b3_slices.png`.

**Starter code:** `b3_display_slices()` in [`exercises/beginner.py`](exercises/beginner.py).

**Expected output:** `[B3] SYN-0003: lesion is largest on slice 10; figure -> outputs/onboarding/b3_slices.png`.

In the figure:
- an oval gland, with a bright posterior band (PZ) and a darker anterior/central region (TZ);
- a small round lesion that is **dark on both T2W and ADC**;
- the red contour sits exactly on the lesion.

**Common mistakes:**
- Forgetting `cmap="gray"`. Matplotlib's default colour map makes MRI hard to read.
- Plotting `t2w[:, 10, :]` instead of `t2w[10]`. The first axis is the slice axis.
- Expecting T2W intensity values to mean something by themselves. T2W has no physical unit (ADC does).

**Extension challenge:** Add a fourth panel showing a *sagittal* view, `t2w[:, :, 32]`. Use `aspect=3.0`, because slices are 3 mm thick but pixels are 1 mm wide. What happens if you leave `aspect` out?

**Estimated time:** 1 h

---

### B4 — Identify the dimensions of a medical image

**Objective:** Connect the array shape (voxel counts) to physical size (millimetres and millilitres), and see how different file formats order the axes.

**Background:** A voxel is a 3D pixel. Its spacing tells you how many millimetres it covers along each axis. In prostate MRI, voxels are often anisotropic: thick slices, fine in-plane resolution ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md), [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)).

**Instructions:** For `SYN-0000`:
1. Print the shape and the spacing.
2. Compute the physical extent in mm (`shape × spacing` for each axis).
3. Compute the volume of one voxel in mm³.
4. Compute the gland volume in mL from `gland_mask` (1 mL = 1000 mm³).
5. Load `nifti/SYN-0000_t2w.nii.gz` with NiBabel and `mha/SYN-0000_t2w.mha` with SimpleITK. Print their shapes and spacings.
6. In a comment, explain why the axis orders differ.

**Starter code:** `b4_dimensions()` in [`exercises/beginner.py`](exercises/beginner.py).

**Expected output:**
```text
[B4] array shape (D, H, W)       = (16, 64, 64)
[B4] spacing (z, y, x) in mm     = (3.0, 1.0, 1.0)
[B4] physical extent (mm)        = (48.0, 64.0, 64.0)
[B4] voxel volume                = 3.0 mm^3
[B4] gland volume from mask      = 20.6 mL
[B4] NIfTI shape (x, y, z)       = (64, 64, 16), zooms = (1.0, 1.0, 3.0)
[B4] SimpleITK GetSize() (x,y,z) = (64, 64, 16), spacing = (1.0, 1.0, 3.0)
[B4] SimpleITK array (z, y, x)   = (16, 64, 64)
```
The 20.6 mL from the mask should equal `prostate_volume_ml` for SYN-0000 in `metadata.csv`.

**Common mistakes:**
- Assuming every library uses the same axis order. NiBabel arrays are `(x, y, z)`. `sitk.GetArrayFromImage` returns `(z, y, x)`, while `img.GetSize()` and `img.GetSpacing()` report `(x, y, z)`. Mixing these up is one of the most common real-world bugs in medical imaging code.
- Forgetting the factor 1000 between mm³ and mL.

**Extension challenge:** Real PI-CAI T2W scans have in-plane spacing around 0.5 mm and slices around 3 mm thick (check after download; it varies by scanner). How many voxels would cover the same 64 × 64 mm field of view at 0.5 mm? Why might a project *resample* all scans to a common spacing?

**Estimated time:** 1 h

---

### B5 — Plot a histogram of image intensities

**Objective:** See how intensity values are distributed, and that ADC separates the tissue types.

**Background:** Histograms show what values a model will "see", and they guide normalisation choices ([Module 4](MODULE_04_PYTHON_AND_PYTORCH.md), [Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md)).

**Instructions:** For the first patient with a lesion:
1. Panel 1: histogram of all T2W voxels and of T2W voxels inside the gland.
2. Panel 2: ADC histograms of PZ, TZ and lesion. Use `density=True`, and exclude lesion voxels from PZ and TZ.
3. Save the figure to `outputs/onboarding/b5_histograms.png`.
4. Return and print the mean ADC of each region.

**Starter code:** `b5_histograms()` in [`exercises/beginner.py`](exercises/beginner.py).

**Expected output:** `[B5] SYN-0003 mean ADC: PZ=1600, TZ=1149, lesion=751` (units 10⁻⁶ mm²/s). The three ADC histograms barely overlap. In this toy, the ordering lesion < TZ < PZ matches the qualitative pattern described in [Module 3](MODULE_03_MRI_FUNDAMENTALS.md). Real tissue overlaps much more.

**Common mistakes:**
- Including lesion voxels in the PZ histogram. This pulls the PZ mean down.
- Using `density=False` when regions have very different voxel counts. The lesion histogram then looks invisible.

**Extension challenge:** Repeat across all lesion patients. Is the lesion ADC mean always below 1000? Would a fixed threshold such as "ADC < 1000 means lesion" work on real data? Think about what [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) says about variation between scanners and between benign conditions.

**Estimated time:** 1 h

---

### B6 — Explain the difference between T2 and ADC images (written)

**Objective:** Explain, in your own words, what T2W and ADC images show and why both are used.

**Background:** [Module 3](MODULE_03_MRI_FUNDAMENTALS.md), plus your figures from B3 and B5.

**Instructions:** Write 250–400 words in a Markdown file in your own branch (not inside `docs/onboarding/`), for example `notes/<your-name>/b6_t2_vs_adc.md`. Cover:
1. What physical property each image mainly reflects.
2. Why T2W has no physical unit but ADC does, and why this matters for normalisation in B5 and later exercises.
3. Why tumours tend to look dark on ADC.
4. Which sequence PI-RADS v2.1 treats as dominant in the peripheral zone and in the transition zone.
5. One limitation of the synthetic phantom compared with real MRI.

Include your B3 figure.

**Starter code:** none (written exercise).

**Expected output:** A short, accurate explanation that a mentor can check against Module 3. It should be written for a classmate who has not read the module.

**Common mistakes:**
- Saying "dark on ADC means cancer". Low ADC means *restricted diffusion*, which has several causes, including some benign ones. Only pathology confirms cancer ([Module 2](MODULE_02_PROSTATE_ANATOMY_AND_CANCER.md)).
- Confusing high-b-value DWI (where restricted diffusion looks *bright*) with ADC (where it looks *dark*).

**Extension challenge:** Add a third paragraph on DCE (dynamic contrast-enhanced) MRI. Why might PI-CAI provide biparametric MRI (T2W + DWI/ADC) without DCE?

**Estimated time:** 1 h

---

## Intermediate exercises

All intermediate exercises live in [`exercises/intermediate.py`](exercises/intermediate.py). Some depend on others, and `main()` runs them in this order: **I7 → I1 → I2 → I3, then I4, I5 and I6.** Start with **I7**.

### I7 — Create a patient-level dataset split

*(Numbered last in the list, but do it first: I1 and I2 need it.)*

**Objective:** Split patients into train, validation and test sets, and show how a slice-level split leaks information.

**Background:** Slices of the same patient are highly similar. If some slices of a patient are in training and others in testing, the model is partly tested on things it has effectively seen. This is **data leakage**, and it inflates the scores ([Module 5](MODULE_05_MACHINE_LEARNING.md), [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)).

**Instructions:**
1. `i7_patient_split`: split the **patient IDs** 60/20/20, stratified by `lesion_present`: shuffle each class separately with `np.random.default_rng(seed)`.
2. Assert that no ID appears in two splits.
3. `i7_leakage_demo`: build one row per `(patient_id, slice_index)` (16 slices per patient), shuffle, cut the rows 80/20, and count the test patients that also have slices in training.

**Starter code:** `i7_patient_split()` and `i7_leakage_demo()`.

**Expected output (seed 0):**
```text
[I7] train:  36 patients, 13 with lesion
[I7] val  :  12 patients, 4 with lesion
[I7] test :  12 patients, 4 with lesion
[I7] slice-level random split: 59 of 59 test patients also have slices in train  <-- data leakage
```
With 16 slices per patient, nearly every patient lands on both sides of a slice-level split.

**Common mistakes:**
- Splitting the *rows* of a slice table instead of the patient IDs.
- Not stratifying. With only 21 lesion patients, an unlucky split can leave very few positives in the test set.
- Re-splitting with a different seed for each experiment. Fix the split once and save it; the project's `ProjectPaths.splits` folder (`data/splits/`) is meant for this.

**Extension challenge:** Use `sklearn.model_selection.StratifiedGroupKFold` to make 5 cross-validation folds grouped by patient. Also try grouping by `center`. What question does a "leave-one-center-out" split answer that a random patient split does not?

**Estimated time:** 1.5 h

---

### I1 — Build a simple binary classifier

**Objective:** Predict `cspca` (ISUP ≥ 2) from clinical metadata with logistic regression.

**Background:** Features, labels, train/test, and why the scaler is fit on training data only ([Module 5](MODULE_05_MACHINE_LEARNING.md)).

**Instructions:**
1. Use the features `age`, `psa_ng_ml`, `prostate_volume_ml` and `psa_density`.
2. Fit a `StandardScaler` and a `LogisticRegression(class_weight="balanced")` on **training** patients only.
3. Predict probabilities for **test** patients and print the test AUROC and the coefficients.
4. Return an array with true labels in column 0 and probabilities in column 1. I6 needs this.

**Starter code:** `i1_logistic_regression()`.

**Expected output:**
```text
[I1] test patients=12, positives=3, AUROC=0.926
[I1] standardised coefficients: {'age': 0.72, 'psa_ng_ml': 1.03, 'prostate_volume_ml': 0.51, 'psa_density': 0.76}
```
**Interpret this carefully.** With 12 test patients and 3 positives, the AUROC is extremely uncertain ([Module 11](MODULE_11_EVALUATION_METRICS.md)).

The age coefficient is **not** evidence that age predicts csPCa here. The generator draws age independently of disease, so this is noise from a tiny sample. The prostate-volume coefficient is also partly an artefact of the toy, because the generator does not link volume to disease directly. Report what the data can support, nothing more.

**Common mistakes:**
- Fitting the scaler on all patients before splitting. Information from the test set leaks into training.
- Leaving `pirads` in the features without thinking. In real data, PI-RADS is a radiologist's judgement made from the images; whether to use it depends on the research question.

**Extension challenge:** Compute a 95% bootstrap confidence interval for the test AUROC by resampling test patients 1000 times. How wide is it?

**Estimated time:** 1.5 h

---

### I2 — Train a small CNN on a permitted demonstration dataset

**Objective:** Train a convolutional neural network to classify 2D slices as *lesion* or *no lesion*, using T2W and ADC as two input channels.

**Background:** Convolutions, pooling, `BCEWithLogitsLoss`, and class imbalance ([Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md)). The "permitted demonstration dataset" is the synthetic data, which has no licence or privacy restrictions.

**Instructions:**
1. Complete `SmallCNN`:
   - three `Conv2d(3×3, padding=1)` + `ReLU` blocks, with `MaxPool2d(2)` after the first two;
   - a **global pooling** layer and `Flatten`, giving a 32-number embedding;
   - `Linear(32, 1)`.
2. In `i2_train_cnn`:
   - seed with `seed_everything(seed)` from `prostate_vlm.utils.seed`;
   - load slices with the provided `load_slices` helper (it already z-scores T2W and rescales ADC);
   - set `pos_weight = (#negative / #positive)` in the loss;
   - use Adam with lr = 1e-3, batch size 32 and 20 epochs.
3. Print the train loss and validation AUROC every 5 epochs, then the test AUROC and F1 at threshold 0.5.

**Starter code:** `SmallCNN` and `i2_train_cnn()`.

**Expected output (global max pooling, seed 0):**
```text
[I2] slices train/val/test = 576/192/192; positive fraction train = 0.078; x shape = (2, 64, 64)
[I2] epoch  1 train loss 1.280 val AUROC 0.601
...
[I2] epoch 20 train loss 0.043 val AUROC 1.000
[I2] TEST (slice level): AUROC≈0.98 F1@0.5≈0.88
```
Runs in about 5–10 seconds on a laptop CPU.

With global **average** pooling instead, the same network learned far more slowly (test AUROC ≈ 0.70 after 15 epochs in our run). The lesion covers only a few pixels of the 64 × 64 slice. Max pooling asks "is this feature present *anywhere*?", which suits detecting a small spot.

**Common mistakes:**
- Splitting slices instead of patients (see I7).
- Applying `sigmoid` inside the model *and* using `BCEWithLogitsLoss`, which applies sigmoid again.
- Forgetting `model.eval()` and `torch.no_grad()` when predicting.
- Judging the model by accuracy. Only about 8% of slices contain a lesion, so predicting "no lesion" for every slice already scores about 92%.

**Extension challenge:** Real data is not this easy. Make the task harder by regenerating the data so that lesions are less visible: edit `T2_LESION` and `ADC_LESION` in a *copy* of the generator. Then watch the AUROC drop.

**Estimated time:** 3 h

---

### I3 — Extract image embeddings

**Objective:** Use the trained CNN as a feature extractor and inspect the embedding space.

**Background:** The layer before the classifier produces an **embedding**: a vector that summarises the image ([Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)).

**Instructions:**
1. Compute `model.embed(x)` for all test slices inside `torch.no_grad()`.
2. Normalise each embedding to length 1.
3. Compute the mean cosine similarity within the lesion slices, within the normal slices, and between the two groups.
4. Optionally, project to 2D with PCA and plot the points coloured by label.

**Starter code:** `i3_embeddings()`.

**Expected output:**
```text
[I3] embeddings shape = (192, 32)
[I3] mean cosine: lesion-lesion 0.968, normal-normal 0.987, lesion-normal 0.907
```
All similarities are high. ReLU outputs are never negative, so the vectors all point into the same "corner" of the space. Still, *between-group* similarity is the lowest, and the PCA plot shows lesion slices as a separate cluster.

**Common mistakes:**
- Computing embeddings with gradients switched on, which wastes memory.
- Comparing raw dot products of vectors that have not been normalised.

**Extension challenge:** Train a logistic regression on *training-slice* embeddings and evaluate it on test embeddings. This is a "linear probe", and you will use it again in A5.

**Estimated time:** 1.5 h

---

### I4 — Calculate cosine similarity

**Objective:** Implement cosine similarity yourself and check it against PyTorch.

**Background:** cos(**a**, **b**) = (**a**·**b**) / (‖**a**‖ ‖**b**‖). Here **a**·**b** is the dot product (multiply matching entries and add them up) and ‖**a**‖ is the length of **a**. The result runs from −1 (opposite directions) through 0 (perpendicular) to +1 (same direction) ([Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)).

**Instructions:** Implement `cosine_similarity(a, b)` with NumPy only. With **a** = [1, 2, 0], compute its similarity with 2**a**, with a perpendicular vector [0, 0, 3], and with −**a**. Compare each result with `torch.nn.functional.cosine_similarity`.

**Starter code:** `cosine_similarity()` and `i4_cosine_demo()`.

**Expected output:**
```text
[I4] cos(a, b (2a)   ) = +1.000  (torch: +1.000)
[I4] cos(a, c (perp.)) = +0.000  (torch: +0.000)
[I4] cos(a, d (-a)   ) = -1.000  (torch: -1.000)
```

**Common mistakes:**
- Forgetting the denominator, which gives the dot product instead.
- Thinking 2**a** is "less similar" to **a** because it is longer. Cosine ignores length.

**Extension challenge:** For a matrix `A` of N unit vectors, show that `A @ A.T` gives all N × N cosine similarities at once. This is exactly how CLIP computes a whole batch.

**Estimated time:** 45 min

---

### I5 — Compare two text embeddings

**Objective:** Turn the templated report-like sentences into vectors and measure how similar they are.

**Background:** Text must become numbers before a model can use it ([Module 7](MODULE_07_TRANSFORMERS_AND_VLMS.md)). TF-IDF (term frequency–inverse document frequency) is a classic, non-neural text embedding: each dimension is one word, weighted up if it is frequent in this sentence and down if it appears in every sentence.

**Instructions:**
1. Fit `sklearn.feature_extraction.text.TfidfVectorizer` on the `report` column of `reports.csv`.
2. Compute all pairwise cosine similarities. Rows are already L2-normalised, so `X @ X.T` gives them directly.
3. Print:
   - the vocabulary size;
   - the mean similarity lesion–lesion, normal–normal and lesion–normal, excluding each sentence's similarity with itself;
   - the most similar pair.

**Starter code:** `i5_text_embeddings()`.

**Expected output** with `token_pattern=r"(?u)\b\w+\b"`:
```text
[I5] vocabulary size = 86, matrix = (60, 86)
[I5] mean cosine: lesion-lesion 0.518, normal-normal 0.363, lesion-normal 0.217
[I5] report pairs with cosine > 0.999 (near-duplicates): 1
```
The most similar pair is two *identical* sentences from different synthetic patients. Templated text is highly repetitive, and you will meet this problem again in A4.

**Common mistakes:**
- Keeping scikit-learn's default `token_pattern`. It drops one-character tokens such as the "4" in "PI-RADS 4", so PI-RADS 4 and PI-RADS 5 sentences look identical.
- Forgetting that TF-IDF ignores word order and meaning. "No lesion" and "lesion" share the word *lesion*.

**Extension challenge (needs mentor approval):** Encode the same sentences with a pretrained biomedical text encoder from Hugging Face, for example the text tower of [BiomedCLIP](https://huggingface.co/microsoft/BiomedCLIP-PubMedBERT_256-vit_base_patch16_224). This downloads model weights (hundreds of MB), so set `HF_HOME` to a large drive first (see `.env.example`). Does the neural encoder put "no focal lesion" further from "focal lesion" than TF-IDF does?

**Estimated time:** 1.5 h

---

### I6 — Calculate AUROC and F1

**Objective:** Compute AUROC and F1 by hand, check them against scikit-learn, and see why accuracy alone misleads.

**Background:** Confusion matrix, precision, recall, F1, and AUROC as a ranking probability ([Module 11](MODULE_11_EVALUATION_METRICS.md)).

**Instructions:**
1. Implement `auroc_by_hand` as the fraction of (positive, negative) pairs where the positive scores higher, counting ties as ½.
2. Implement `f1_by_hand` from TP, FP and FN.
3. Check both on the toy case y = [1, 1, 0, 0, 0], scores = [0.9, 0.4, 0.6, 0.2, 0.1].
4. Then check them on I1's predictions, and compare with a model that always predicts "negative".

**Starter code:** `auroc_by_hand()`, `f1_by_hand()` and `i6_metrics()`.

**Expected output:**
```text
[I6] toy AUROC by hand = 0.833 (sklearn 0.833)
[I6] I1 model: AUROC by hand 0.926 (sklearn 0.926); precision 0.60 recall 1.00 F1 0.750 (sklearn 0.750); accuracy 0.83
[I6] 'always negative' baseline accuracy = 0.75, F1 = 0.00
```
The useless "always negative" model reaches 75% accuracy, while its F1 is 0.

**Common mistakes:**
- Passing hard 0/1 predictions to `roc_auc_score`. AUROC needs *scores* or probabilities.
- Dividing by zero in precision when the model predicts no positives. Handle it explicitly.

**Extension challenge:** Compute sensitivity and specificity at thresholds 0.3, 0.5 and 0.7, and plot the ROC curve. Which threshold would you choose if missing a csPCa case were much worse than an unnecessary biopsy? (In real clinical use, that choice is a clinical decision, not a modelling one.)

**Estimated time:** 1.5 h

---

## Advanced exercises

All advanced exercises live in [`exercises/advanced.py`](exercises/advanced.py). A small CLIP-style pipeline is built in pieces:

- **Pairs:** each synthetic patient gives one **(image, text)** pair. The image is a 2-channel (T2W, ADC) slice: the slice with the largest lesion, or a random gland slice if there is no lesion. The text is that patient's templated, annotation-derived report-like sentence.
- **Dataset:** by default 300 synthetic patients are generated in memory, giving 180 training, 60 validation and 60 test pairs. Contrastive learning needs more pairs than the 60 saved on disk. `--data` uses a saved dataset instead.
- **Provided for you:** `build_pairs`, `patient_split` and `Vocab` (a word vocabulary built from training text only).

> **Why this is a toy:** our "text" is generated *from the labels*, so it cannot teach the model anything beyond those labels. Real radiology reports contain information that is not in any label, and they are also harder: messy, inconsistent, and full of hedging. Public prostate MRI datasets do not include free-text reports ([Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md)). This is one of the central research challenges of Prostate-VLM Track B.

### A1 — Implement a basic dual-encoder model

**Objective:** Build a CLIP-style model with an image encoder, a text encoder, two projection heads, and a shared, L2-normalised embedding space.

**Background:** [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md): why two encoders, what a projection layer does, and why both outputs are normalised.

**Instructions:** Complete `DualEncoder`:
- **Image encoder:** a small CNN like I2's (global max pooling) that outputs a 32-dimensional feature.
- **Text encoder:** `nn.EmbeddingBag(vocab_size, 64, mode="mean")` followed by `Linear(64, 64)` + `ReLU`. This is a bag-of-words encoder: it ignores word order.
- **Projections:** `Linear` layers mapping each encoder's output to `embed_dim = 32`.
- **Encode methods:** `encode_image` and `encode_text` return `F.normalize(..., dim=-1)`.
- **Temperature:** keep the provided learnable `log_scale` (CLIP's parameterisation, initial temperature 0.07).

**Starter code:** `DualEncoder` in [`exercises/advanced.py`](exercises/advanced.py).

**Expected output:** With a batch of 4 images `(4, 2, 64, 64)` and 4 sentences, both encode methods return shape `(4, 32)`, and every row has length 1.0. The reference model has 19,401 parameters with a 96-word vocabulary.

**Common mistakes:**
- Projecting image and text into *different* sizes. They must share `embed_dim`, otherwise you cannot take dot products.
- Forgetting normalisation. Dot products then depend on vector length, and training becomes unstable.

**Extension challenge:** Replace the bag-of-words text encoder with a tiny Transformer encoder (`nn.TransformerEncoder`, two layers). Does word order matter for these templated sentences? Why or why not?

**Estimated time:** 3 h

---

### A2 — Implement a contrastive loss

**Objective:** Implement the symmetric InfoNCE loss used by CLIP, and verify it against a hand calculation.

**Background:** [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md). For a batch of N pairs, the logits are similarity / temperature. Row *i* should "choose" column *i* (image→text), and column *i* should choose row *i* (text→image). Each direction is a cross-entropy, and the loss is their average.

**Instructions:**
1. Implement `clip_loss(image_emb, text_emb, temperature)`.
2. In `a2_check_loss`, take the similarity matrix

   |  | text 0 | text 1 | text 2 |
   |---|---|---|---|
   | image 0 | **0.9** | 0.1 | 0.2 |
   | image 1 | 0.3 | **0.8** | 0.1 |
   | image 2 | 0.0 | 0.2 | **0.7** |

   with temperature 0.5. Compute the loss by hand with `math.exp` and `math.log`.
3. Confirm that `clip_loss(torch.eye(3), torch.tensor(sim).T, 0.5)` gives the same number, and explain why these inputs reproduce `sim`.

**Starter code:** `clip_loss()` and `a2_check_loss()`.

**Expected output:**
```text
per-row (image->text) losses: [0.3705, 0.479, 0.479]
per-col (text->image) losses: [0.3829, 0.4368, 0.5123]
by hand = 0.4434, clip_loss = 0.4434
same matrix with mismatched pairs -> loss 1.5768 (higher)
```

**Common mistakes:**
- Implementing only the image→text direction.
- Multiplying by the temperature instead of dividing.
- Using `softmax` followed by `log` yourself. `F.cross_entropy` does this in a numerically stable way.

**Extension challenge:** Recompute the loss with temperature 0.05 and with temperature 5. How does each change the loss on the correct matrix and on the mismatched one? What does this suggest the temperature controls?

**Estimated time:** 2.5 h

---

### A3 — Train a CLIP-style model on synthetic paired data

**Objective:** Train your dual encoder with your contrastive loss, and plot the loss curve.

**Background:** Mini-batch training, seeds, and what a "good" contrastive loss value looks like ([Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)).

**Instructions:** Complete `a3_train`:
1. Call `seed_everything(seed)`.
2. Build a `Vocab` from **training** texts only.
3. Use Adam with lr = 1e-3, batch size 32 and 40 epochs.
4. For each batch: encode images and texts, then compute `loss = clip_loss(img, txt, exp(-log_scale))`.
5. Clamp `log_scale` to [0, ln 100], so the temperature stays between 0.01 and 1.
6. Record the mean loss per epoch.
7. Plot the loss curve with a dashed line at ln(32) ≈ 3.47. This is the loss of random guessing among 32 candidates.

**Starter code:** `a3_train()`.

**Expected output (seed 0):**
```text
[A3] epoch  1 loss 3.489 temperature 0.070
[A3] epoch 10 loss 2.632 temperature 0.069
[A3] epoch 20 loss 0.924 temperature 0.065
[A3] epoch 30 loss 0.336 temperature 0.060
[A3] epoch 40 loss 0.099 temperature 0.057
```
The loss starts near ln(32) and falls steadily. Runs in about 3 seconds on CPU.

**Common mistakes:**
- Building the vocabulary from all texts, including test texts. This is a small leak.
- A last batch of size 1. With no negatives, the loss is trivially 0; skip it.
- Thinking a training loss of 0.1 means the model "understands" the images. A4 checks this.

**Extension challenge:** Track the *validation* loss as well. Does it fall as far as the training loss? Add early stopping on validation loss.

**Estimated time:** 3.5 h

---

### A4 — Evaluate image–text retrieval

**Objective:** Measure Recall@K in both directions, and learn why exact-match retrieval is a misleading metric on templated text.

**Background:** Recall@K: for each query, is the correct match among the top K results? ([Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md), [Module 11](MODULE_11_EVALUATION_METRICS.md)).

**Instructions:** On the 60 test pairs:
1. Build `sim[i, j] = image_i · text_j`.
2. Implement `recall_at_k` and report:
   - image→text (rows) and text→image (columns) Recall@1, @5 and @10;
   - the chance levels K/N;
   - a **label-aware** score: how often the top-1 retrieved text belongs to a patient with the same `lesion_present`, the same `pirads`, and the same `lesion_zone`.

**Starter code:** `recall_at_k()` and `a4_retrieval()`.

**Expected output (seed 0):**
```text
[A4] test pairs = 60; chance R@1/5/10 = 0.017/0.083/0.167
[A4] i2t_R@1=0.033, t2i_R@1=0.033, i2t_R@5=0.133, t2i_R@5=0.150, i2t_R@10=0.217, t2i_R@10=0.217,
     i2t_top1_same_lesion_present=0.850, i2t_top1_same_pirads=0.417, i2t_top1_same_lesion_zone=0.817
```

**How to read this:**
- Exact-match Recall@K is barely above chance, even though the training loss reached 0.1.
- This is largely *not* a failure. Many test sentences are interchangeable: 45 of the 60 test patients have no lesion, and their sentences differ only in opener and volume number. No model could pick the "right" one from an image.
- Meanwhile the label-aware score shows the model *does* match images to texts with the right finding 85% of the time.
- Two other observations:
  - Matching on `pirads` is much weaker. The synthetic PI-RADS-like score is only loosely tied to what the image shows, much like real inter-reader variability.
  - The near-zero training loss next to near-chance test exact-match points to **memorisation**. The model can use volume numbers and sentence openers to tell *training* pairs apart.

This is why medical VLM papers report both exact retrieval and label-based or clinically meaningful retrieval ([Module 11](MODULE_11_EVALUATION_METRICS.md)).

**Common mistakes:**
- Mixing up directions. Rows are image queries; the transpose gives text queries.
- Evaluating on training pairs, where Recall@1 is near 1.0. That only shows memorisation.
- Reporting Recall@K without the chance level and the number of candidates. Recall@5 among 60 candidates is not comparable to Recall@5 among 6,000.

**Extension challenge:** Remove the volume sentence from all texts (edit the strings before building the vocabulary) and retrain. What happens to the training loss, exact Recall@K and the label-aware score? Explain what this says about shortcut learning.

**Estimated time:** 3 h

---

### A5 — Compare pretrained and fine-tuned embeddings

**Objective:** Find out whether contrastive training produced *more useful* image features than a randomly initialised encoder with the same architecture.

**Background:** A **linear probe** freezes an encoder and fits only a linear classifier on its features. It is a standard way to measure representation quality ([Module 6](MODULE_06_DEEP_LEARNING_AND_CNN.md), [Module 8](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md)).

In this toy, "pretrained" means *contrastively trained on our synthetic pairs* (A3), and the comparison is a random initialisation. In the real project, the comparison would be, for example, a general-domain or biomedical pretrained encoder versus the same encoder after prostate-specific contrastive fine-tuning.

**Instructions:**
1. Extract image-encoder features (before the projection) for training and test images, from (a) a fresh, untrained `DualEncoder` and (b) your trained model.
2. Fit `LogisticRegression` to predict `lesion_present` on training features.
3. Report the test AUROC for both.

**Starter code:** `a5_probe()`.

**Expected output (seed 0):**
```text
[A5] linear-probe AUROC (lesion_present): random init 0.876 vs contrastively trained 0.936
```
The random encoder is already fairly good. A dark blob passed through random convolutions and max pooling still leaves a detectable signal. Contrastive training improves on it, but with 60 test patients a difference of about 0.06 is within run-to-run variation (see A6). Do not claim it is a real effect from one run.

**Common mistakes:**
- Fine-tuning the encoder during the probe. Only the logistic regression should be trained.
- Using a slice-level split. Here there is one pair per patient, so a pair split *is* a patient split. Make sure that remains true if you add more slices per patient.

**Extension challenge:** Repeat with 3 seeds for both encoders and report mean ± standard deviation. Is the improvement consistent?

**Estimated time:** 3 h

---

### A6 — Perform an ablation study

**Objective:** Test one design choice systematically, *T2W only* versus *T2W + ADC* input, with several seeds, and report the result honestly.

**Background:** Ablations, controlling variables, and variance between seeds ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md)); recording experiments ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)).

**Instructions:**
1. For channels `("t2w",)` and `("t2w", "adc")`, and seeds 0, 1 and 2, train the A3 model on the **same patient split** and record:
   - image→text Recall@5;
   - the label-aware top-1 `lesion_present` score;
   - the linear-probe AUROC.
2. Report the mean and standard deviation for each condition.
3. Optional but recommended: record each run with the project's experiment tracker:
   ```python
   from prostate_vlm.experiments import ExperimentRun
   run = ExperimentRun.create(config, "a6-t2w-s0", "outputs/onboarding/runs")
   run.save_results({"unit": "patient (one slice-text pair each)", "n": 60, **metrics})
   ```
   This writes `config.yaml`, `metadata.json` (including the git commit) and `results/results.json` under `outputs/` (ignored by Git). See [Module 12](MODULE_12_PROJECT_ARCHITECTURE.md).
4. Write 150–300 words of conclusions.

**Starter code:** `a6_ablation()`.

**Expected output (our run, about 15 s on CPU):**

| channels | i2t R@5 (mean ± std) | top-1 same lesion (mean ± std) | probe AUROC (mean ± std) |
|---|---|---|---|
| T2W | 0.194 ± 0.069 | 0.900 ± 0.060 | 0.972 ± 0.022 |
| T2W + ADC | 0.128 ± 0.010 | 0.839 ± 0.100 | 0.920 ± 0.081 |

**How to read this:** T2W-only looks slightly better, but the standard deviations overlap heavily (3 seeds, 60 test pairs). The honest conclusion is **"no detectable difference in this setup"**.

That is also what we should *expect*: in the phantom, the lesion is equally obvious on T2W, so ADC adds no new information. In real MRI the situation is different. PI-RADS treats DWI/ADC as the dominant sequence in the peripheral zone ([Module 3](MODULE_03_MRI_FUNDAMENTALS.md)). An ablation result says something about *the data it was run on*.

> **Small test sets can flip conclusions.** If you run A6 on the 60-patient dataset saved on disk (`--data data/synthetic_onboarding`), the test split has only 12 patients. In our run, the result then *reversed*: T2W + ADC reached i2t R@5 0.56 ± 0.13 vs 0.31 ± 0.05 for T2W only. Same code, same seeds, different and smaller data. Before believing any ablation, ask how many test cases it rests on. This is why Module 10 insists on confidence intervals.

**Common mistakes:**
- Using a different patient split for each condition. Then you are comparing splits, not channels.
- Running a single seed and declaring a winner.
- Changing two things at once, such as channels *and* epochs.

**Extension challenge:** Make ADC genuinely informative: in a copy of the generator, set `T2_LESION` close to `T2_PZ`, so lesions are subtle on T2W but still dark on ADC. Re-run the ablation. Does T2W + ADC now clearly win? Write up the result as a short "methods + results + limitations" note following [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md).

**Estimated time:** 4 h

---

## Project-data exercise

### P1 — Your first prostate MRI exam

**Objective:** Work with one biparametric prostate MRI exam the way the project's Phase 2 data pipeline does. You will load it in physical space, identify T2W, HBV (high-b-value DWI) and ADC, compare their voxel grids, show the same anatomical slice in all three, overlay the expert lesion outline, and make a patient-level split that passes the leakage checks.

**Background:** [Module 9](MODULE_09_MEDICAL_IMAGE_DATASETS.md) sections 5.2–5.3 and 5.7 (geometry, aligning sequences, patient-level splitting) and [Module 3](MODULE_03_MRI_FUNDAMENTALS.md) (what T2W, DWI and ADC show). This exercise uses the project's own data package, `prostate_vlm.data`, instead of the onboarding phantom from B1–B5:

| Module | What you use from it |
|---|---|
| `prostate_vlm.data.io` | `read_image`, `to_array` (`[z, y, x]`), `image_geometry`, `same_grid` |
| `prostate_vlm.data.sequences` | `parse_picai_filename`, `identify_from_dicom`, `BPMRI` |
| `prostate_vlm.data.preprocessing` | `resample_to_reference`, `estimate_misalignment` |
| `prostate_vlm.data.visualization` | `qa_figure`, `checkerboard` |
| `prostate_vlm.data.splitting` | `SplitUnit`, `make_development_split`, `check_leakage`, `SplitManifest` |
| `prostate_vlm.data.synthetic` | `make_fake_picai`: the default data source |

> **About the data.** By default the script builds **synthetic geometric phantoms** with `make_fake_picai` in a temporary folder and deletes them afterwards. The phantoms copy the PI-CAI file names and folder layout, and the voxel spacing of real bpMRI (T2W 0.5 × 0.5 × 3 mm; HBV/ADC 2 × 2 × 3 mm). Inside, they are ellipsoids and spheres, **not MRI**. Five exams from four patients are made; patient `99003` has two exams on purpose.
>
> If your mentor has approved it and PI-CAI is downloaded (Module 9, section 5.6), you can add `--picai-root <data_root>/raw/picai --n-cases 2`. The script then reads images from `<root>/images` and labels from `<root>/labels/repo`. Real-data figures contain patient images. They are saved under `outputs/`, which Git ignores; never commit, upload or share them.

**Instructions:** Work through the parts in [`exercises/phase2_mri_data.py`](exercises/phase2_mri_data.py). The exercise has six parts, 1.1–1.6. Each part is a function (`part1_describe_image`, …, `part6_patient_split`) that currently raises `NotImplementedError`.

1. **Part 1.1 — Load an exam.** Print the T2W header geometry: size, spacing, origin and direction. Also print the NumPy array shape and the physical position of voxel (0, 0, 0). Write one sentence explaining why `GetSize()` is `(x, y, z)` while the array is `[z, y, x]`.
2. **Part 1.2 — Identify the sequences.** Use `parse_picai_filename` to label each file as T2W, HBV or ADC, and check that all of `BPMRI` are present. Then run `identify_from_dicom` on the example header strings provided. Note which strings come back as `UNKNOWN`. When a series is ambiguous, the project flags it for a human instead of guessing.
3. **Part 1.3 — Compare the grids.** For each sequence, print the size, spacing, physical extent (size × spacing) and the volume of one voxel. How many T2W voxels fit into one ADC voxel?
4. **Part 1.4 — Corresponding slices.** Map the T2W centre voxel to millimetres and then to an ADC voxel index. Resample ADC onto the T2W grid with `resample_to_reference` and save `qa_figure` (T2W | HBV | ADC | checkerboard). **Part 1.4b:** repeat with phantoms whose ADC is shifted by 6 mm (`shift_adc_mm=6.0`) and save a checkerboard. Can resampling fix the shift?
5. **Part 1.5 — Overlay the lesion.** Print the lesion mask's values. Resample the mask onto the ADC grid with nearest-neighbour and with linear interpolation, and compare the values each produces. Draw the lesion contour on T2W and on ADC at the slice where the lesion is largest.
6. **Part 1.6 — Patient-level split.** Implement a deliberately leaky *exam-level* 60/20/20 split and the correct patient-level split (`make_development_split`) of a simulated 100-patient cohort. Run `check_leakage` on both. Check that the same seed gives the same split hash, and that patient `99003`'s two exams land in the same split.

Run it from the repository root (each part prints `TODO` until you implement it):

```bash
python docs/onboarding/exercises/phase2_mri_data.py
```

**Starter code:** [`exercises/phase2_mri_data.py`](exercises/phase2_mri_data.py). Helper functions that load the data are already written; read them to see how `picai.build_records` and `load_exam` work.

**Expected output (synthetic phantoms, about 2 s on CPU; the `reason` texts may be worded slightly differently):**

```text
[P1.1] T2W: size (x, y, z)        = (128, 128, 16)
[P1.1] T2W: spacing (x, y, z) mm  = (0.5, 0.5, 3.0)
[P1.1] T2W: origin (mm)           = (-32.0, -32.0, -24.0)
[P1.1] T2W: NumPy array [z, y, x] = (16, 128, 128) float32
[P1.2] 99000_9900000_t2w.mha        -> patient 99000, study 9900000, T2W  (PI-CAI suffix '_t2w')
[P1.2] bpMRI complete: True  (missing: [])
[P1.2]   'localizer'           b=None  -> UNKNOWN  FLAGGED for a human: excluded series type ...
[P1.2]   't2 dwi combined'     b=None  -> UNKNOWN  FLAGGED for a human: several families matched ['DWI', 'T2W'] ...
[P1.3] T2W  (128, 128, 16)   (0.5, 0.5, 3.0)      (64.0, 64.0, 48.0)     0.750
[P1.3] ADC  (32, 32, 16)     (2.0, 2.0, 3.0)      (64.0, 64.0, 48.0)     12.000
[P1.3] one ADC voxel covers the volume of 16 T2W voxels
[P1.4] T2W voxel (64, 64, 8) = (0.0, 0.0, 0.0) mm = ADC voxel (16, 16, 8)
[P1.4] moved phantom: estimated rigid shift ≈ 6.8 mm (expected about 6)
[P1.5] mask -> ADC grid, nearest neighbour: values [0, 2]
[P1.5] mask -> ADC grid, linear           : values [0, 1, 2]  <-- invented labels
[P1.6] exam-level (leaky): FAIL
[P1.6]     [FAIL] patient_in_single_split: 7 patients in >1 split
[P1.6] patient-level: PASS
[P1.6] patient 99003 has 2 exams -> splits ['train', 'train']
```

Figures in `outputs/onboarding/phase2/`: `p4_corresponding_slices.png`, `p4_misaligned_checkerboard.png` and `p5_lesion_overlay.png`.

**How to read this:**
- **Same place, different index.** The T2W voxel `(64, 64, 8)` and the ADC voxel `(16, 16, 8)` are the same point in the scanner, `(0, 0, 0)` mm. Comparing sequences by array index is wrong. Comparing them by physical position (millimetres) is right.
- **HBV and ADC are coarser.** Diffusion images are acquired with a fast technique (echo-planar imaging) that has a lower signal-to-noise ratio, so scanners use bigger voxels to collect enough signal. Here one ADC voxel covers 16 T2W voxels. A real exam's numbers depend on the scanner protocol, so check them rather than assuming.
- **Resampling is not registration.** `resample_to_reference` places voxels that share a scanner coordinate together. If the patient moved between the T2W and the DWI acquisition, the images stay misaligned. Part 1.4b shows this as broken edges in the checkerboard. The project *measures* such shifts (`estimate_misalignment`) and reports them; it does not silently correct them.
- **Masks need nearest-neighbour interpolation.** A mask value is a category (here 2 = ISUP grade group 2), not a brightness. Linear interpolation averages neighbours and creates `1` at the lesion border, an ISUP grade that no pathologist reported. Nearest-neighbour only copies existing values.
- **Split by patient.** With an exam-level split, 7 of the 15 two-exam patients land in more than one split. The same person is then in training and test. A patient-level split cannot do this, by construction.

**Common mistakes:**
- Indexing the array with `(x, y, z)` from the header, e.g. `arr[x, y, z]`. The array is `[z, y, x]`.
- Resampling the mask with the default `"linear"` interpolation.
- Calling the checkerboard "registered" because it looks fine on the phantom. Real patients move; look at every QA figure.
- Choosing which slice to show a *model* by looking at the lesion mask. `qa_figure` picks the largest-lesion slice for **human QA only**. In a detection experiment, choosing inputs from the lesion mask leaks the answer (see [Module 10](MODULE_10_RESEARCH_METHODOLOGY.md), section 4.8).
- Saving real-data figures or split files with patient IDs inside the repository folder (`docs/`, `src/`, ...). Use `outputs/` or the data root.

**Extension challenge:**
1. Open `prostate_vlm/data/views.py`. Call `select_slices(16, EvaluationSetting.PATIENT_DETECTION, "lesion", lesion_mask=...)`. What happens, and why is that a safety feature?
2. Use `make_cv_split` for 5 cross-validation folds of the simulated cohort, and confirm each patient appears in exactly one fold.
3. With mentor approval and real PI-CAI data, run with `--n-cases 5`. Compare the real T2W and ADC spacings with the phantom's. Is the real ADC volume's field of view the same as T2W's?

**Estimated time:** 2.5 h

---

### P2 — Baselines and fair evaluation

**Objective:** Use the project's Phase 3 evaluation package the way the real experiments do. You will check metrics by hand against the library, see PPV change with prevalence, put a confidence interval on an AUROC, fit a linear probe on frozen "embeddings", score zero-shot prompts, measure retrieval when many items share one text, score free-text VQA answers, and try (and fail) to evaluate an external cohort without a lock.

**Background:** [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) (all of section 4), with [Module 11](MODULE_11_EVALUATION_METRICS.md) sections 4.6–4.7 and 4.9. The exercise uses the project's own evaluation package:

| Module | What you use from it |
|---|---|
| `prostate_vlm.evaluation.metrics` | `auroc`, `auprc`, `threshold_metrics`, `ppv_npv_at_prevalence`, `threshold_for_sensitivity`, `bootstrap` |
| `prostate_vlm.evaluation.probes` | `LinearProbe`, `zero_shot_scores`, `prompt_sensitivity`, `retrieval_recall_at_k` |
| `prostate_vlm.evaluation.vqa` | `Question`, `score_response`, `summarize` |
| `prostate_vlm.evaluation.cohorts` | `Cohort`, `lock_external_protocol`, `require_external_lock`, `ProtocolError` |
| `prostate_vlm.models.cnn3d` | `build_model`, `embed`, `n_parameters` (part 9 only; needs PyTorch and MONAI) |

> **About the data.** Everything is **synthetic**: made-up scores, "embeddings", texts and model answers, with fixed seeds. There are no images and no patients. The only real numbers are aggregate project facts used to shape the toy data: prevalence 28% (PI-CAI) and 51% (external cohort), and the four label-free text groups of 1,095 / 330 / 67 / 8 exams (Module 14, section 4.8). Numbers you get from the toy data say nothing about how any real model performs.

**Setup:** parts 1–8 need `scikit-learn`, `scipy` and `matplotlib` (setup steps 1 and 3 above). Part 9 also needs PyTorch and MONAI (the `ml` extra). Without them, add `--skip-cnn`.

**Instructions:** Work through the parts in [`exercises/phase3_evaluation.py`](exercises/phase3_evaluation.py). Each part is a function (`part1_by_hand_vs_library`, …, `part9_cnn_shapes`) that raises `NotImplementedError`. **Before running each part, write down what you expect it to print.**

1. **Part 2.1 — By hand vs library.** On the 10 patients of Module 11 section 4.6, count TP/FP/TN/FN at threshold 0.5, and compute sensitivity, specificity, PPV, NPV, AUROC (pair counting) and AUPRC (average precision) yourself. Compare with `threshold_metrics`, `auroc` and `auprc`.
2. **Part 2.2 — Prevalence.** Print PPV and NPV for sensitivity = specificity = 0.8 at six prevalences. Then evaluate the *same* made-up model on a 28% and a 51% cohort, and see which metrics move. Save the PPV/NPV-vs-prevalence figure.
3. **Part 2.3 — Bootstrap CI.** AUROC with a 95% CI for 60 and for 600 patients. Check that the same seed gives the same CI.
4. **Part 2.4 — Linear probe.** Fit `LinearProbe` on embeddings from an "informative" and an "uninformative" frozen encoder. Print the validation AUROC for each `C`, the chosen `C` and the test AUROC with CI.
5. **Part 2.5 — Zero-shot and prompt sensitivity.** Score three prompt wordings and a prompt ensemble with `zero_shot_scores`, and summarise with `prompt_sensitivity`.
6. **Part 2.6 — Retrieval with 4 shared texts.** `retrieval_recall_at_k` for random image embeddings, for a "model" that ignores the image, and for the same model with unique texts. Finish with the text-only AUROC.
7. **Part 2.7 — VQA scoring.** Predict the outcome of each of the 12 made-up answers on paper, then score them with `score_response` and `summarize`.
8. **Part 2.8 — The external lock.** Choose a threshold on development data, try to evaluate the external cohort without a lock, lock, evaluate once, then try to re-tune the threshold, overwrite the lock, and change a label.
9. **Part 2.9 — Inside the E1 CNN.** Build the baseline 3D ResNet-18 and pass two *random* tensors through it. Explain every shape. Do not train it.

Run it from the repository root (each part prints `TODO` until you implement it):

```bash
python docs/onboarding/exercises/phase3_evaluation.py
```

**Starter code:** [`exercises/phase3_evaluation.py`](exercises/phase3_evaluation.py). The helper functions that make the toy data are already written. Read them: they explain what each toy dataset pretends to be.

**Expected output (synthetic data; about 5 s on CPU, about 11 s with part 9, most of it importing PyTorch and MONAI; some lines shortened):**

```text
[P2.1] confusion at threshold 0.5: TP=3 FP=2 TN=4 FN=1
[P2.1] sensitivity     0.750    0.750  ok
[P2.1] specificity     0.667    0.667  ok
[P2.1] ppv             0.600    0.600  ok
[P2.1] npv             0.800    0.800  ok
[P2.1] auroc           0.833    0.833  ok
[P2.1] auprc           0.830    0.830  ok
[P2.2]   prevalence  10%: PPV 0.308  NPV 0.973
[P2.2]   prevalence  28%: PPV 0.609  NPV 0.911
[P2.2]   prevalence  51%: PPV 0.806  NPV 0.794
[P2.2]   PI-CAI-like   prev 0.28  AUROC 0.809  AUPRC 0.609  sens 0.73  spec 0.74  PPV 0.52  NPV 0.87
[P2.2]   external-like prev 0.51  AUROC 0.785  AUPRC 0.786  sens 0.71  spec 0.70  PPV 0.71  NPV 0.70
[P2.2]   PPV predicted for 51% from the PI-CAI-like cohort: 0.74 (observed 0.71)
[P2.3] n= 60 patients (17 csPCa): AUROC 0.863 95% CI [0.758, 0.947]  width 0.189
[P2.3] n=600 patients (168 csPCa): AUROC 0.789 95% CI [0.747, 0.826]  width 0.079
[P2.4] informative encoder: chosen C = 0.001; test AUROC 0.722 [0.614, 0.818]  (trainable numbers: 33)
[P2.4] uninformative encoder: chosen C = 0.1; test AUROC 0.560 [0.441, 0.667]  (trainable numbers: 33)
[P2.5] zero-shot AUROC, wording A      : 0.805
[P2.5] zero-shot AUROC, wording B      : 0.909
[P2.5] zero-shot AUROC, wording C      : 0.682
[P2.5] zero-shot AUROC, ensemble A+B+C : 0.902
[P2.5] prompt sensitivity: min 0.682  max 0.909  range 0.227  (no training labels were used to score)
[P2.6] 500 items, 4 distinct texts
[P2.6] random image embeddings      : R@1 0.240
[P2.6] approx. chance (random ranking): R@1 0.597  R@5 0.896  R@10 0.947
[P2.6] constant model (ignores image) : R@1 0.742 = share of the largest group 371/500 = 0.742
[P2.6] same constant model, 500 unique texts: R@1 0.002 (chance 0.002)
[P2.6] text-only AUROC (label-free text, no image): 0.563
[P2.7] seq1 ref=t2w  'It could be T2W or ADC.'                        -> invalid
[P2.7] det1 ref=yes  'Yes, with extraprostatic extension.'            -> correct  unsupported: [...]
[P2.7] det1 ref=yes  'Yes. There is no extraprostatic extension.'     -> correct  unsupported: [...]
[P2.7] det1 ref=yes  'Yes - unclear margins.'                         -> correct
[P2.7] n=12: correct 6, incorrect 2, abstain 1, invalid 3; responses with unsupported findings 3
[P2.7] accuracy (all questions) 0.500   accuracy (answered only) 0.750
[P2.8] 1) evaluate before locking   -> ProtocolError: no external lock for toy-e1: lock the protocol before external evaluation
[P2.8] 2) lock, then evaluate      -> external n=200, prevalence 0.51: AUROC 0.733, sensitivity 0.85, specificity 0.43
[P2.8] 3) re-tune threshold on external (-0.451) -> ProtocolError
[P2.8] 4) overwrite the lock        -> ProtocolError (locks are write-once)
[P2.8] 5) change one label          -> hash 61fd4585 != 678d3e8c -> ProtocolError
[P2.9] input  (2, 3, 24, 128, 128)  = [batch, channels, slices, height, width]
[P2.9] output (2, 1)  = one csPCa logit per exam (untrained)
[P2.9] embed  (2, 512)  = features a linear probe would use
[P2.9] parameters: 33,167,681
```

Figure in `outputs/onboarding/phase3/`: `p2_ppv_npv_vs_prevalence.png`.

**How to read this:**
- **The library is not magic.** Every number in 2.1 can be done with a pencil. If yours and the library's disagree, one of you has a bug, and finding out which is the exercise.
- **Prevalence moves PPV, NPV and AUPRC, not AUROC.** The same model has PPV 0.52 at 28% and 0.71 at 51%. AUROC stays near 0.8 in both, and AUPRC rises mostly because its chance level (the prevalence) rises. Bayes' rule predicts the external PPV from the development cohort's sensitivity and specificity (0.74 vs 0.71 observed; the gap is sampling noise in these toy cohorts).
- **Small test sets are uncertain.** With 60 patients the CI is about 0.19 wide; with 600 it is about 0.08. Ten times more patients gives an interval roughly √10 ≈ 3 times narrower. The 60-patient estimate (0.86) is also further from the "true" toy value (about 0.8): small samples can be lucky.
- **A probe reads what is already there.** The probe learns only 33 numbers. On the uninformative encoder it scores near chance, and its CI includes 0.5. A probe cannot create information that the frozen encoder did not keep.
- **Prompts matter.** Three wordings of the same idea give AUROCs from 0.68 to 0.91. Reporting only wording B would be cherry-picking. The ensemble is not the best single prompt here, but it protects against picking a bad one, and it can be chosen *before* looking at any result.
- **Repeated texts inflate retrieval.** With 4 distinct texts, a model that never looks at the image gets R@1 = 0.74, simply by always returning the most common text. With unique texts the same trick gets 0.002. The library's `approx_chance` (0.60) assumes a random ranking of all 500 text copies. The random-embedding model (0.24) is near 1/4, because identical texts have identical embeddings, so each image effectively picks one of only 4 texts. All three reference points tell you the raw recall is meaningless on its own. And the text-only AUROC of 0.56 shows that "label-free" text still carries a weak label signal.
- **How the rules read an answer.** The answer is taken from the **first sentence**; only if that sentence contains no allowed answer is the whole response searched. So "Yes. There is no extraprostatic extension." is `correct`: the "no" in the second sentence does not count. An abstain phrase counts only if it comes **before** the first answer word (or if there is no answer at all): "Yes - unclear margins." is `correct`, but "Unclear, possibly ADC." would be `abstain`. "It could be T2W or ADC." gives two different answers in one sentence, so it is `invalid`.
- **Scoring rules still have a blind spot.** "Yes. There is no extraprostatic extension." is still flagged as an **unsupported finding**, although it *denies* extraprostatic extension. The unsupported-finding rules look for the words and do not understand negation. (One could argue the flag is still useful, because our data cannot confirm the absence of extraprostatic extension either.) The project accepts such blind spots because rules are fixed, reproducible and auditable, and it checks a sample of scored answers by hand. Notice too that 0.75 (answered only) looks better than 0.50 (all questions).
- **The lock makes cheating loud.** Choosing the threshold on the external cohort, overwriting a lock or editing a label all raise `ProtocolError`. External sensitivity (0.85) is below the 0.9 that was targeted on development data. That drop is the honest external result, and it must not be "fixed" by re-tuning.
- **Shapes tell the story.** `[2, 3, 24, 128, 128]` is 2 exams × 3 sequences (T2W, HBV, ADC) × 24 slices × 128 × 128 voxels. The model outputs one number per exam (a patient-level score), and its 512-number penultimate features are what a linear probe of E1 would use. The output is meaningless here: the model is untrained and the input is noise.

**Common mistakes:**
- Choosing the probe's `C`, the prompt, or the threshold by looking at test (or external) results.
- Comparing AUPRC or PPV between the 28% and 51% cohorts as if they measured model quality.
- Reporting retrieval recall without the number of distinct texts and a chance level.
- Treating the zero-shot "probability" as a risk of cancer.
- Calling `abstain` and `invalid` "not counted". They are counted in `accuracy_all` and in their own rates.
- Writing lock files or any per-patient output into `docs/` or `src/`. Here the locks go to a temporary folder.

**Extension challenge:**
1. Use `M.delong_test(y, s_a, s_b)` and `M.paired_bootstrap_difference(M.auroc, y, s_a, s_b)` to compare two made-up models on the same patients (for example `simulate_scores` with `separation` 1.2 and 1.0 and the same seed). Is the difference significant with 100 patients? With 1,000?
2. Run `M.classification_report(y, s, threshold, reference_prevalence=0.51, n_boot=200)` on a toy cohort and find every field described in Module 14, section 5.4.
3. Write a multi-positive version of the Module 8 soft-target example (section 6.3) for a batch of 8 with the 4 text keys. How many targets does each row have?
4. Add two more phrasings of the detection question to part 7 and score a made-up answer to each. How would you report prompt sensitivity for VQA?

**Estimated time:** 3 h

---

### P3 — Validation, cross-validation and simple baselines

**Objective:** Use the project's protocol-v2 tools the way the real experiments do, and see *why* the protocol changed. You will:

- make patient-level folds;
- watch a "best epoch" validation score come out too high;
- measure how far a sensitivity threshold drifts;
- put CIs on AUROCs and compare two models properly;
- test a "model" against a one-number gland-volume baseline;
- separate training-seed wobble from patient-sampling uncertainty;
- reproduce a training run bit for bit;
- see how the reference standard changes an AUROC.

**Background:** [Module 15](MODULE_15_VALIDATION_AND_HONEST_RESULTS.md) (all of section 4), with [Module 14](MODULE_14_BASELINES_AND_EVALUATION.md) and [EVALUATION_PROTOCOL.md §4](../EVALUATION_PROTOCOL.md#4-selection-rules-development-data-only-v2). The exercise uses:

| Module | What you use from it |
|---|---|
| `prostate_vlm.training.cv` | `make_folds`, `folds_hash`, `select_epoch`, `threshold_transfer` |
| `prostate_vlm.evaluation.metrics` | `auroc`, `bootstrap`, `delong_test`, `threshold_for_sensitivity`, `threshold_metrics` |
| `prostate_vlm.evaluation.cohorts` | `Cohort` (to hold the toy patients) |
| `prostate_vlm.evaluation.probes` | `LinearProbe` (part 5, incremental value) |
| `prostate_vlm.utils.seed` | `seed_everything` (part 7) |

> **About the data.** Everything is **synthetic**: made-up patients, scores, gland volumes, PI-RADS reads and training runs, with fixed seeds. There are no images and no patients. The only real numbers are aggregate cohort sizes used to give the toy data the right shape:
>
> - 1,031 development patients, 292 of them csPCa;
> - the validation split, 148 / 42;
> - the test cohort, 444 / 126.
>
> Toy results say nothing about any real model. Where they *resemble* a real number (for example a test AUROC near 0.70), that is by design, so you can compare the toy with the story in Module 15.

**Setup:** needs PyTorch, because `prostate_vlm.training.cv` imports it (the `ml` extra). It also needs `scikit-learn` and `scipy`. It does not need MONAI or a GPU.

**Instructions:** Work through the parts in [`exercises/phase3_validation.py`](exercises/phase3_validation.py). Each part is a function (`part1_folds`, …, `part8_reference_standard`) that raises `NotImplementedError`, and its docstring says exactly what to compute. **Before running each part, write down what you expect it to print.**

1. **Part 3.1 — Folds.** Split 1,031 toy patients (292 csPCa) into 5 folds with `make_folds`. Count patients and positives per fold, and use `folds_hash` to show that the folds depend only on the seed.
2. **Part 3.2 — Validation optimism.** In toy data, the true AUROC is 0.70 at *every* epoch. Simulate 50 studies:
   - **v1:** pick the best of 40 epochs on 148 validation patients (42 positive), then score that epoch on test;
   - **v2:** pick the epoch with `select_epoch` on 5 folds.

   Compare the selection score with the test score for each.
3. **Part 3.3 — Threshold transfer.**
   - **v1:** choose the sensitivity-0.90 threshold on 42 positives and record the test sensitivity, 300 times.
   - **v2:** run `threshold_transfer` on 5 folds.
4. **Part 3.4 — CI and paired comparison.** Compute bootstrap CIs for two toy models on 444 patients and run a DeLong test between them. Then compute the CI width on half the patients.
5. **Part 3.5 — Simple baseline.**
   - Fix the direction of gland volume on development data.
   - Compare volume alone with a toy CNN on test (CIs and DeLong).
   - Compute the CNN's AUROC within volume tertiles.
   - Compare [volume] with [volume + CNN] using `LinearProbe`.
6. **Part 3.6 — Seeds vs sampling.** Make five toy "training seeds" on the same patients. Compare their SD with the bootstrap CI half-width of one seed.
7. **Part 3.7 — Reproducibility.** Train a tiny `torch.nn.Linear` with `seed_everything(seed, deterministic=True)`: twice with seed 42, once with seed 43. Compare the weights with `torch.equal`, and the predictions with a SHA-256 hash.
8. **Part 3.8 — Reference standard.** Make a toy PI-CAI-like cohort in which low-PI-RADS exams are often not biopsied and are labelled negative. Compute the PI-RADS AUROC on all exams, on biopsied exams only, and against the true status (known only because the data are made up).

Run it from the repository root (each part prints `TODO` until you implement it):

```bash
python docs/onboarding/exercises/phase3_validation.py
```

**Starter code:** [`exercises/phase3_validation.py`](exercises/phase3_validation.py). The helper functions that make the toy data are already written: `labels`, `separation_for_auc`, `toy_cohort`, `training_curve`, `toy_gland_volumes` and `toy_pirads_cohort`. Read them first: they explain what each toy dataset pretends to be. Do not change them, so your numbers match the expected output.

**Expected output (synthetic data; about 25 s on CPU, most of it in part 3.2; some lines shortened):**

```text
[data] all data below are synthetic; no patient data, no real model outputs
[P3.1] 1031 patients, 292 csPCa -> 5 patient-level folds
[P3.1]   fold 0: 207 patients, 59 csPCa
[P3.1]   fold 1: 206 patients, 59 csPCa
[P3.1]   fold 2: 206 patients, 58 csPCa
[P3.1]   fold 3: 206 patients, 58 csPCa
[P3.1]   fold 4: 206 patients, 58 csPCa
[P3.1] every patient in exactly one fold: True
[P3.1] same seed -> same folds: True; different seed -> same folds: False
[P3.2] true AUROC at EVERY epoch = 0.70; 40 epochs; 50 simulated studies
[P3.2] v1 (best of 40 on 42 positives): validation 0.743  test 0.701  optimism +0.042
[P3.2] v2 (5-fold CV, 292 positives, smoothed): selection 0.712  test 0.701  optimism +0.011
[P3.2] v1 validation-test gap > 0.08 in 24% of simulated studies
[P3.3] v1: threshold for sensitivity 0.90 on 42 positives -> test sens. 5th/50th/95th pct 0.79 / 0.89 / 0.96
[P3.3]     one validation positive = 0.024 of sensitivity
[P3.3] v2 transfer (choose on 4 folds, apply to the 5th): per-fold sensitivity 0.88 0.93 0.86 0.90 0.95
[P3.3]     pooled transferred sensitivity 0.904, specificity 0.302, threshold SD 0.064
[P3.4] model A: AUROC 0.689 (95% CI 0.633-0.746), width 0.113
[P3.4] model B: AUROC 0.705 (95% CI 0.649-0.756), width 0.108
[P3.4] B - A = +0.016, DeLong p = 0.46 (same 444 patients)
[P3.4] model A on half the patients: CI width 0.169
[P3.5] development: AUROC of raw volume 0.322 -> use smaller gland = higher risk
[P3.5] test: gland volume alone AUROC 0.681 (0.626-0.735)
[P3.5] test: toy CNN            AUROC 0.676 (0.623-0.729);  DeLong p = 0.87
[P3.5]   small  glands: n=153, csPCa 0.43, toy CNN AUROC 0.626, volume AUROC 0.593
[P3.5]   middle glands: n=130, csPCa 0.28, toy CNN AUROC 0.582, volume AUROC 0.539
[P3.5]   large  glands: n=161, csPCa 0.14, toy CNN AUROC 0.689, volume AUROC 0.528
[P3.5] logistic regression: volume only 0.681 -> volume + CNN 0.709
[P3.6] same patients, 5 training seeds: AUROC 0.704 0.685 0.708 0.675 0.697
[P3.6] training-seed variability: mean 0.694, SD 0.014, range 0.033
[P3.6] patient-sampling uncertainty (seed 0, bootstrap): 95% CI 0.650-0.756, half-width 0.053
[P3.7] seed 42 twice: weights bitwise identical True; prediction hashes ac7216b17bd2 ac7216b17bd2
[P3.7] seed 43      : weights identical to seed 42 False; prediction hash d452a36915f8
[P3.8] 1500 exams, 410 labelled csPCa; 521 of 1090 negatives never biopsied (47.8%)
[P3.8] csPCa hidden among the unbiopsied (known only in toy data): 20
[P3.8] PI-RADS AUROC vs label, all exams      : 0.870
[P3.8] PI-RADS AUROC vs label, biopsied only  : 0.758
[P3.8] PI-RADS AUROC vs TRUE status (toy only): 0.842
```

Small differences in the last digit are possible on other platforms or library versions. The `[P3.7]` hashes can differ between PyTorch versions, but the two seed-42 hashes must always be equal to each other.

**How to read this:**
- **Folds are balanced and fixed.** Every fold has 58–59 positives, more than the 42 of the old validation split. The same seed always gives the same folds, so every model can be compared on identical splits. This is why the real fold file has a recorded hash.
- **Selection makes scores optimistic.** No epoch is truly better than another, yet v1's "best" validation AUROC averages 0.74, against 0.70 on test. In about a quarter of simulated studies the gap is larger than 0.08, like E1-a's real 0.789 vs 0.701. v2's smoothed 5-fold selection is much less optimistic (+0.01), because it averages 292 positives instead of maximising over 42.
- **Thresholds drift.** A threshold set for 90% sensitivity on 42 positives gives anywhere from about 0.79 to 0.96 on test (5th to 95th percentile). One validation patient is worth 2.4 points of sensitivity. The v2 transfer check reports this drift honestly: per-fold 0.86–0.95, pooled 0.904, with specificity only 0.30.
- **CIs are wide, and paired tests matter.** On 444 patients a CI is about 0.11 wide. Model B is 0.016 better than A, but DeLong p = 0.46: this test set cannot tell them apart. Halving the patients widens the CI by about √2 (0.113 → 0.169).
- **A one-number baseline can match a "model".** Gland volume alone scores 0.681; the toy CNN scores 0.676, with DeLong p = 0.87. That is the same situation as the real E1 and CLIP results against gland volume (Module 15, section 4.11). Inside each volume tertile the CNN still ranks above chance (0.58–0.69), so it uses more than size. Combining them (0.709) shows that the CNN adds *some* information beyond volume. Notice that the direction (smaller = higher risk) and the tertile cut points were fixed on development data, not test.
- **Seeds and sampling are different.** Five seeds differ by an SD of 0.014. The bootstrap half-width of one seed is 0.053. Both are real. Reporting one seed with its CI hides the first; reporting seeds without a CI hides the second.
- **Reproducible means bitwise.** Same seed and deterministic algorithms give identical weights and identical prediction hashes. A different seed gives a different model. The project checked the same thing on the real E1-a run (commit `7b29e62`).
- **The label can flatter the reader.** In the toy cohort, PI-RADS scores 0.870 against the label, 0.758 on biopsied exams only, and 0.842 against the true status. The first number is inflated because low PI-RADS was used to *make* many of the negative labels. The real PI-CAI numbers show the same pattern: 0.870 overall and 0.776 biopsy-verified. Only toy data lets you see the "true status". With real data, the biopsy-verified subset is the closest we can get.

**Common mistakes:**
- Splitting by exam instead of by patient. `make_folds` takes one evaluation exam per patient and raises an error if a patient appears twice; all other exams of a patient follow that patient's fold.
- Picking the epoch or the threshold by looking at test scores.
- Fixing the gland-volume direction, or the tertile cut points, on the test set.
- Calling "DeLong p = 0.46" evidence that two models are *equal*.
- Reporting one training seed as if its CI covered training variability.
- Forgetting `deterministic=True` and then wondering why reruns differ in the last digits.
- Treating the toy "true status" in part 8 as something we could know for real patients.

**Extension challenge:**
1. In part 2, change `n_repeats` to 200, and the validation set to 444 patients with 126 positives. How much of v1's optimism is due to the small validation set?
2. In part 3, change the target to specificity 0.90 (`rule="specificity"`). Is the transferred specificity closer to its target than the sensitivity was? Why might it be? (Hint: count negatives vs positives.)
3. Someone suggests reporting the toy CNN in part 5 only on patients whose CNN score is above the median, "where the model is confident". Why is that subset **not** valid, while the biopsy-verified subset of Module 15 is? (Hint: how is each subset chosen?)
4. Read `select_epoch` in [`src/prostate_vlm/training/cv.py`](../../src/prostate_vlm/training/cv.py). What happens at the first and last epoch, where a 3-epoch window does not fit?

**Estimated time:** 3 h

---

## After the exercises

- Tick off each exercise in your [FIRST_30_DAYS.md](FIRST_30_DAYS.md) plan and show your outputs to your mentor.
- Test your understanding with the [Knowledge checks](KNOWLEDGE_CHECKS.md).
- When you can do A3–A6 on your own, you are ready for supervised contributions to the real pipeline: see [CONTRIBUTION_GUIDE.md](CONTRIBUTION_GUIDE.md).

← [Roadmap](LEARNING_ROADMAP.md) | [Onboarding home](README.md)
