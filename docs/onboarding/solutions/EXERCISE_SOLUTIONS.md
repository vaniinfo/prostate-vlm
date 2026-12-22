# Exercise Solutions & Grading Guide — INSTRUCTOR / MENTOR ONLY

> See [README.md](README.md) in this folder for the visibility warning: the repository is public. Students: please do not read further.

All outputs below were **actually observed** on 2026-12-21 when running the reference scripts. The setup was: Windows, Python 3.12, CPU-only torch 2.16, synthetic data generated with `--seed 0 --n 60`. Small last-decimal differences on other machines are acceptable.

**Rubric levels:** **Meets**: correct output *and* the student can explain it. **Partially meets**: works, but has a conceptual gap or a minor bug. **Not yet**: does not run, or has a methodological error (leakage, wrong split, wrong metric).

---

## Beginner — [`beginner_solutions.py`](beginner_solutions.py)

### B1 — Load a NumPy array
**Approach:** Use `np.load` (or `load_case`), then loop over the arrays printing `shape`, `dtype`, `min` and `max`. Code: `b1_load_case`.
**Observed:** six arrays. `t2w` and `adc` are float32 `(16, 64, 64)`; the masks are uint8; `spacing` is `(3,)`. T2W ranges 271.54–1034.46 and ADC 883.83–2699.54. SYN-0000 has an all-zero `lesion_mask`.
**Rubric:**
- *Meets:* all arrays described; the student notices that SYN-0000 has no lesion and that `zone_mask` holds 3 labels.
- *Partially meets:* only `t2w` is inspected.
- *Not yet:* hard-coded absolute paths.
**Ask:** "Why are the masks uint8 and the images float32?"

### B2 — Patient metadata CSV
**Approach:** `pd.read_csv`, then `value_counts` and `groupby(...).mean()`. Code: `b2_read_metadata`.
**Observed:** 60 patients and 60 unique IDs; 21 with a lesion (35%); 16 csPCa (27%); centers A/B/C = 15/22/23. Mean PSA is 5.72 for no-lesion patients and 10.46 for lesion patients. Mean PI-RADS is 1.79 and 4.29.
**Rubric:**
- *Meets:* the student distinguishes `lesion_present` from `cspca` and can say that 5 lesion patients are ISUP 1 (not csPCa).
- *Partially meets:* the numbers are right but the student cannot explain that distinction.
**Ask:** "Which of these columns would a radiologist produce, and which would a pathologist produce?"

### B3 — Display slices
**Approach:** First lesion patient (SYN-0003). Slice = `argmax(lesion_mask.sum((1, 2)))` = 10. Three panels with `cmap="gray"` and contours. Code: `b3_display_slices`.
**Observed:** `SYN-0003: lesion is largest on slice 10`. The figure shows a bright posterior PZ, a darker anterior TZ, and a lesion that is dark on both T2W and ADC.
**Rubric:**
- *Meets:* gray colour map, correct slice, labelled panels, contour overlay.
- *Partially meets:* overlay done with `imshow(alpha)` (acceptable) but the panels have no titles.
- *Not yet:* wrong axis sliced.

### B4 — Dimensions
**Approach:** extent = shape × spacing; voxel volume = product of the spacing; gland mL = voxel count × 3 mm³ / 1000. Then compare the NiBabel and SimpleITK axis orders. Code: `b4_dimensions`.
**Observed:**
```text
array shape (D, H, W)       = (16, 64, 64)
spacing (z, y, x) in mm     = (3.0, 1.0, 1.0)
physical extent (mm)        = (48.0, 64.0, 64.0)
voxel volume                = 3.0 mm^3
gland volume from mask      = 20.6 mL
NIfTI shape (x, y, z)       = (64, 64, 16), zooms = (1.0, 1.0, 3.0)
SimpleITK GetSize() (x,y,z) = (64, 64, 16), spacing = (1.0, 1.0, 3.0)
SimpleITK array (z, y, x)   = (16, 64, 64)
```
NumPy 2 prints the zooms as `np.float32(1.0)` etc.; that is the same value.
**Rubric:**
- *Meets:* the student explains that SimpleITK reports size and spacing in (x, y, z) but returns arrays in (z, y, x), and that NiBabel arrays are (x, y, z).
- *Not yet:* the student believes the volumes differ.

### B5 — Histograms
**Approach:** Boolean masks; remove lesion voxels from PZ and TZ; `density=True`. Code: `b5_histograms`.
**Observed:** `SYN-0003 mean ADC: PZ=1600, TZ=1149, lesion=751`.
**Rubric:**
- *Meets:* lesion voxels excluded from the zones; the student notes that the phantom's separation is unrealistically clean.
- *Partially meets:* lesion voxels included in PZ.

### B6 — T2 vs ADC (written) — model answer

> **T2-weighted (T2W)** images mainly reflect how long tissue keeps its transverse magnetisation, which depends on water content and tissue microstructure. Tissue with lots of free water, such as the normal glandular peripheral zone (PZ), appears bright. Dense, cell-packed tissue appears darker. T2W shows anatomy in fine detail: zones, capsule, urethra. Its intensity values have **no physical unit**: the same tissue gives different numbers on different scanners and in different sessions. That is why we z-score T2W per volume.
>
> **ADC (apparent diffusion coefficient)** maps are *calculated* from diffusion-weighted images acquired at two or more b-values. Each voxel holds a physical quantity: how freely water molecules move, in mm²/s (we store it in 10⁻⁶ mm²/s). Because ADC is quantitative, we rescale it by a fixed constant rather than per volume, so that "low ADC" means the same thing in every patient.
>
> Many cancers are densely cellular. Packed cells restrict water movement, so diffusion is restricted and ADC is **low**: the tumour appears dark on the ADC map and bright on high-b-value DWI. Low ADC is not specific to cancer, though. Some benign conditions (e.g. prostatitis, some BPH nodules) also lower ADC. Only histopathology confirms cancer.
>
> In **PI-RADS v2.1**, DWI/ADC is the dominant sequence for the **peripheral zone**, and T2W is dominant for the **transition zone**, where benign BPH nodules make diffusion less specific.
>
> **Limitation of the phantom:** our lesion is unrealistically dark on *both* sequences with sharp edges and Gaussian noise. Real lesions are often subtle on one sequence, have blurry margins, and sit among benign changes; real MRI also has Rician noise, bias fields and motion.

**Rubric:**
- *Meets:* covers all five points, correctly states which sequence is dominant in which zone, and states that low ADC is not equivalent to cancer.
- *Partially meets:* misses the unit / normalisation point.
- *Not yet:* claims ADC or T2W "diagnoses" cancer.

---

## Intermediate — [`intermediate_solutions.py`](intermediate_solutions.py)

Runtime: about 10 s on CPU (about 8 s on the reference machine).

### I7 — Patient-level split (do first)
**Approach:** Shuffle the IDs of each class with `default_rng(seed)` and cut 60/20/20; assert there are no overlaps. Leakage demo: shuffle the (patient, slice) rows and cut 80/20. Code: `i7_patient_split`, `i7_leakage_demo`.
**Observed:**
- train 36 patients (13 with a lesion), val 12 (4), test 12 (4);
- slice-level split: **59 of 59** test patients also have slices in training.
**Rubric:**
- *Meets:* stratified, assertion present, and the student can explain the leakage number. With 16 slices per patient and an 80% training fraction, the chance that *all* of a patient's slices land in test is 0.2¹⁶ ≈ 0.
- *Not yet:* splits the slice table.
- *Extension answer:* leave-one-center-out tests generalisation to an unseen site or scanner (external validation), not just to unseen patients.

### I1 — Logistic regression
**Approach:** `StandardScaler` fitted on training data, then `LogisticRegression(class_weight="balanced")`. Code: `i1_logistic_regression`.
**Observed:** 12 test patients, 3 positive, AUROC = **0.926**. Standardised coefficients: age 0.72, PSA 1.03, volume 0.51, PSA density 0.76.
**Rubric:**
- *Meets:* the scaler is fitted on training data only, **and** the student flags that 3 positives make the AUROC very uncertain, **and** does not interpret the age coefficient as real. The generator samples age independently of disease, so it is noise.
- *Not yet:* the scaler is fitted on all data.
- *Extension:* bootstrap CIs on 12 patients are very wide; expect roughly ±0.15 or more.

### I2 — Small CNN
**Approach:** `SmallCNN`: 3 conv blocks, then **AdaptiveMaxPool2d(1)**, giving a 32-d embedding, then a linear layer to 1 logit. `BCEWithLogitsLoss(pos_weight = neg/pos ≈ 11.8)`, Adam with lr = 1e-3, batch size 32, 20 epochs, seed 0.
**Observed:**
```text
slices train/val/test = 576/192/192; positive fraction train = 0.078
epoch  1 train loss 1.280 val AUROC 0.601
epoch  5 train loss 1.249 val AUROC 0.901
epoch 10 train loss 0.963 val AUROC 1.000
epoch 15 train loss 0.190 val AUROC 1.000
epoch 20 train loss 0.043 val AUROC 1.000
TEST (slice level): AUROC=0.979 F1@0.5=0.875
```
With **average** pooling (our first attempt), 15 epochs gave a test AUROC of only 0.699 and a loss that barely moved. That is a good discussion point.
**Rubric:**
- *Meets:* patient split; `pos_weight` or an equivalent; no sigmoid before `BCEWithLogitsLoss`; `eval()` and `no_grad()` used at test time; reports AUROC/F1, not accuracy.
- *Partially meets:* average pooling with acceptable reasoning.
- *Not yet:* slice-level split or accuracy-only reporting.

### I3 — Embeddings
**Observed:** shape `(192, 32)`; mean cosine lesion–lesion 0.968, normal–normal 0.987, lesion–normal 0.907. The PCA plot separates the lesion slices.
**Rubric:**
- *Meets:* the student explains why all cosines are high: ReLU features are non-negative, so the vectors share a common direction. The student also explains that what matters is the *relative* ordering.

### I4 — Cosine similarity
**Observed:** +1.000, +0.000 and −1.000, matching torch.
**Rubric:**
- *Meets:* NumPy only, and the student explains that cosine ignores vector length.

### I5 — Text embeddings
**Approach:** `TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")`.
**Observed:**
- vocabulary 86, matrix `(60, 86)`;
- mean cosine lesion–lesion 0.518, normal–normal 0.363, lesion–normal 0.217;
- 1 pair above 0.999: two **identical** sentences ("Prostate MRI, biparametric protocol. Prostate volume 25.4 mL. Peripheral zone shows homogeneous signal without focal lesion. PI-RADS 2.").

With the default token pattern, PI-RADS digits are dropped, and lesion sentences that differ only in PI-RADS become identical.
**Rubric:**
- *Meets:* the student notices the duplicate and explains why templated text is repetitive. The student uses the phrase "templated report-like text", not "radiology reports".
- *Extension (BiomedCLIP text tower):* only with mentor approval, because it downloads weights.

### I6 — AUROC and F1
**Observed:**
- toy AUROC 0.833 (5 of the 6 positive–negative pairs ranked correctly);
- I1 model: AUROC 0.926, precision 0.60, recall 1.00, F1 0.750, accuracy 0.83;
- "always negative" model: accuracy 0.75, F1 0.
**Rubric:**
- *Meets:* the hand implementation agrees with sklearn, and the student explains why 0.75 accuracy is meaningless here.
- *Extension:* choosing a threshold is a clinical-utility decision. The student should mention the trade-off between sensitivity (missed csPCa) and specificity (unnecessary biopsies).

---

## Advanced — [`advanced_solutions.py`](advanced_solutions.py)

Runtime: about 21–26 s on CPU including the ablation; `--skip-ablation` takes about 5 s. The script generates 300 patients in memory (`--data-seed 1`), split into 180/60/60 pairs. The test set has 15 lesion and 45 no-lesion patients.

### A1 — Dual encoder
**Approach:** The image encoder (3 conv blocks + global max pooling, 32-d) and the text encoder (`EmbeddingBag(mean)` + `Linear` + `ReLU`, 64-d) each get a `Linear` projection to 32 dimensions, followed by `F.normalize`. `log_scale` is initialised to ln(1/0.07).
**Observed:** vocabulary 96; **19,401 parameters**; both encoders output `(N, 32)` vectors of unit norm.
**Rubric:**
- *Meets:* shared dimension, normalisation, and the student can explain why projections are needed: the encoders have different output sizes and meanings.

### A2 — Symmetric InfoNCE
**Observed:**
- per-row losses [0.3705, 0.479, 0.479] and per-column losses [0.3829, 0.4368, 0.5123];
- **by hand = clip_loss = 0.4434**;
- with mismatched pairs, the loss is 1.5768.

Why `torch.eye(3)` and `sim.T` work: `I @ (simᵀ)ᵀ = sim`.

Worked example for row 0, with logits = sim/0.5 = [1.8, 0.2, 0.4]:

loss = −ln( e^1.8 / (e^1.8 + e^0.2 + e^0.4) ) = −ln( 6.050 / (6.050 + 1.221 + 1.492) ) = −ln(0.6904) = **0.3705**.

**Rubric:**
- *Meets:* both directions, division by the temperature, and the hand value agrees with the code to 4 decimals.
- *Extension:* a lower temperature makes the softmax sharper. The loss on the correct matrix decreases, and the penalty for mismatches grows.

### A3 — Training
**Observed (seed 0):** loss 3.489 at epoch 1 (ln 32 = 3.466), 2.632 at epoch 10, 0.924 at 20, 0.336 at 30 and 0.099 at 40. The temperature went 0.070 → 0.057.
**Rubric:**
- *Meets:* vocabulary built from training texts only; seeded; loss curve with the ln(batch) reference line; last batch of size 1 skipped.
- *Partially meets:* no reference line, or the student cannot explain why the loss starts near ln(32).

### A4 — Retrieval
**Observed:**

| metric | value | chance |
|---|---|---|
| i2t R@1 / R@5 / R@10 | 0.033 / 0.133 / 0.217 | 0.017 / 0.083 / 0.167 |
| t2i R@1 / R@5 / R@10 | 0.033 / 0.150 / 0.217 | same |
| top-1 same `lesion_present` | **0.850** | ≈ 0.63 if guessing by class frequencies (0.75² + 0.25²) |
| top-1 same `pirads` | 0.417 | — |
| top-1 same `lesion_zone` | 0.817 | — |

**Key teaching points the student should reach:**
1. Exact-match recall is near chance because many test texts are interchangeable: 45 no-lesion texts differ only in opener and volume number.
2. The label-aware score is the meaningful one for this toy.
3. Training loss 0.1 alongside near-chance test exact-match shows **memorisation and shortcuts**: volume numbers and openers identify individual *training* pairs.
4. PI-RADS matching is weak because the synthetic PI-RADS-like score is only loosely tied to the image.

**Rubric:**
- *Meets:* both directions, chance levels and n are stated; the label-aware metric is implemented; at least points 1 and 3 are explained.
- *Not yet:* evaluates on training pairs, or reports exact Recall@K as "the model does not work" without analysis.
- *Extension (remove the volume sentence):* expect the training loss to stay higher, because pairs become indistinguishable. Label-aware retrieval should remain similar.

### A5 — Linear probe
**Observed:** random-init probe AUROC **0.876**; contrastively trained **0.936**.
**Rubric:**
- *Meets:* the encoder is frozen; only the logistic regression is fitted, on training features; the student refuses to call a 0.06 difference from one seed "significant", citing the A6 variance.
- The student should also explain why a random CNN with max pooling already detects a dark blob reasonably well.

### A6 — Ablation (T2W vs T2W + ADC, seeds 0–2, same split)
**Observed:**

| channels | seed | i2t R@5 | top-1 same lesion | probe AUROC |
|---|---|---|---|---|
| T2W | 0 | 0.250 | 0.967 | 0.996 |
| T2W | 1 | 0.217 | 0.883 | 0.951 |
| T2W | 2 | 0.117 | 0.850 | 0.969 |
| T2W + ADC | 0 | 0.133 | 0.850 | 0.936 |
| T2W + ADC | 1 | 0.117 | 0.733 | 0.831 |
| T2W + ADC | 2 | 0.133 | 0.933 | 0.991 |
| **T2W mean ± std** |  | 0.194 ± 0.069 | 0.900 ± 0.060 | 0.972 ± 0.022 |
| **T2W + ADC mean ± std** |  | 0.128 ± 0.010 | 0.839 ± 0.100 | 0.920 ± 0.081 |

Six `ExperimentRun` directories are written under `outputs/onboarding/runs/`. Each contains `config.yaml`, `metadata.json` and `results/results.json`. A "dirty working tree" warning is expected while uncommitted changes exist.

**Expected conclusion:** no reliable difference. The standard deviations overlap, with n = 60 and 3 seeds. Mechanistically, ADC adds nothing *in this phantom*, because the lesion is equally visible on T2W. The student must not generalise this to real MRI, where DWI/ADC is dominant for the PZ under PI-RADS v2.1.

**Rubric:**
- *Meets:* same split for every condition; ≥ 3 seeds; mean ± std reported; the conclusion is appropriately hedged; one confounder or limitation is named.
- *Partially meets:* correct runs, but the conclusion is overclaimed.
- *Not yet:* a different split per condition, or a single seed.
- *Extension (subtle T2 lesion):* expect T2W + ADC to win clearly. A good write-up states the hypothesis *before* running.

---

## Project data — [`phase2_mri_data_solutions.py`](phase2_mri_data_solutions.py)

### P1 — Your first prostate MRI exam

**Setup used:** synthetic phantoms from `prostate_vlm.data.synthetic.make_fake_picai` (default; no download), the project venv (Python 3.12, SimpleITK, matplotlib, SciPy), CPU. Observed on 2026-12-21. A full run took **1.7–6.6 s** of wall time across runs; the rigid registration in part 1.4b accounts for most of the variation. The starter runs in about 1 s and prints `TODO` for every part.

```bash
python docs/onboarding/solutions/phase2_mri_data_solutions.py
```

**Approach and observed output, by part:**

| Part | Approach | Observed (synthetic) |
|---|---|---|
| 1.1 Load | `img.GetSize/GetSpacing/GetOrigin/GetDirection`, `io.to_array`, `TransformIndexToPhysicalPoint` | size (128, 128, 16), spacing (0.5, 0.5, 3.0), origin (−32, −32, −24), identity direction (LPS), array (16, 128, 128) float32; voxel (0, 0, 0) at the origin |
| 1.2 Sequences | `parse_picai_filename` per file; `identify_from_dicom` on the six example strings | 3 files → ADC/HBV/T2W, bpMRI complete. `localizer` → UNKNOWN (excluded type); `t2 dwi combined` → UNKNOWN (two families matched). The other four strings are classified as T2W, ADC, HBV (b = 1400) and DWI (b = 50). |
| 1.3 Grids | `io.image_geometry(...).physical_extent_mm`, product of the spacing | T2W 0.75 mm³ vs HBV/ADC 12 mm³ voxels, same 64 × 64 × 48 mm extent; one ADC voxel = 16 T2W voxels |
| 1.4 Slices | index → mm → index; `resample_to_reference(adc, t2w)`; `qa_figure` | T2W (64, 64, 8) = (0, 0, 0) mm = ADC (16, 16, 8); resampled ADC on the T2W grid (`same_grid` True); figure `p4_corresponding_slices.png` |
| 1.4b Motion | `make_fake_picai(..., shift_adc_mm=6.0)`, checkerboard, `estimate_misalignment` | broken gland edges in the checkerboard; estimated rigid shift 6.78–6.80 mm (true shift 6 mm) |
| 1.5 Overlay | mask values; nearest vs linear resampling to the ADC grid; contour at the largest-lesion slice | values [0, 2]; nearest → [0, 2]; linear → [0, 1, 2]; lesion largest on slice 8 |
| 1.6 Split | exam-level 60/20/20 shuffle vs `make_development_split(n_folds=5)`; `check_leakage`; repeat for the hash | 115 exams / 100 patients. Exam-level: **FAIL**, 7 patients in > 1 split. Patient-level: **PASS**, test 20 / val 20 / train 60 patients (22 / 24 / 69 exams). Same seed → same hash. Patient 10003's two exams → train, train. |

**Points the student must be able to explain:**
- **Axis order:** the header lists (x, y, z); the NumPy array is `[z, y, x]` (C order, slowest axis first).
- **Why diffusion voxels are bigger:** echo-planar DWI has low signal-to-noise and is prone to distortion, so protocols use larger voxels. The student should say that real spacings vary by protocol and must be read from the header, not assumed.
- **Resampling vs registration:** `resample_to_reference` uses the scanner coordinates in the headers (identity transform). It cannot undo motion between acquisitions. The project reports estimated shifts and does not apply them silently.
- **Nearest-neighbour for masks:** linear interpolation of a label image invents values. Here it creates `1`, which in a PI-CAI resampled mask would read as an ISUP grade that was never reported.
- **Patient-level splitting:** an exam-level split places some multi-exam patients in two splits. `make_development_split` assigns *patients* to folds, so every exam of a patient follows the patient.

**Real-data mode (`--picai-root`):** the code path was tested on a folder with the PI-CAI layout (built by `make_fake_picai`), not on real PI-CAI images. On 2026-12-21 the PI-CAI image archives were still downloading. Real spacings, fields of view and direction matrices have not yet been checked by us, so have the student report them rather than compare against fixed numbers. Expect non-empty expert lesion masks only for csPCa-positive exams. `pick_exam` skips exams without all of T2W, HBV and ADC. Part 1.4b is skipped on real data (motion cannot be simulated there).

**Rubric:**
- *Meets:* all parts run; the mask is resampled with nearest-neighbour; the leaky split fails and the patient split passes; the student explains "resampling ≠ registration" and the axis-order difference in their own words.
- *Partially meets:* the code works, but the student cannot say why the linear-interpolated mask is wrong, or calls the resampled images "registered".
- *Not yet:* the split is made by exam; the array is indexed with header-order coordinates; real-data figures are saved inside the repository.

**Ask:** "If a QA figure shows the lesion contour on T2W sitting next to, rather than on, the dark spot in ADC, what are two possible explanations?" (Patient motion or DWI distortion between sequences; a mask drawn on a different grid or resampled wrongly.)

---

## Project evaluation — [`phase3_evaluation_solutions.py`](phase3_evaluation_solutions.py)

### P2 — Baselines and fair evaluation

**Setup used:** project venv (Python 3.12, NumPy 2.5, scikit-learn 1.10, SciPy, matplotlib; torch 2.15 + MONAI 1.6.2 for part 9), CPU, all data synthetic and generated in memory. Observed on 2026-12-21. Wall time: 4.5 s with `--skip-cnn`, 10.9 s with part 9 (mostly the PyTorch/MONAI import). Two runs gave identical output. The starter runs in about 2 s and prints `TODO` for all nine parts.

```bash
python docs/onboarding/solutions/phase3_evaluation_solutions.py
```

**Approach and observed output, by part:**

| Part | Approach | Observed (synthetic) |
|---|---|---|
| 2.1 By hand | boolean masks for TP/FP/TN/FN; pair counting for AUROC (ties = ½); mean precision at each positive's rank for AP | TP 3, FP 2, TN 4, FN 1; sens 0.750, spec 0.667, PPV 0.600, NPV 0.800, AUROC 0.833, AUPRC 0.830; all equal to the library |
| 2.2 Prevalence | `ppv_npv_at_prevalence(0.8, 0.8, p)`; `simulate_scores(2000, …)` at 28% and 51%; `threshold_metrics(…, 0.6)`; line plot | PPV 0.174 / 0.308 / 0.609 / 0.800 / 0.806 / 0.973 at 5 / 10 / 28 / 50 / 51 / 90%. Cohorts: AUROC 0.809 vs 0.785, AUPRC 0.609 vs 0.786, PPV 0.52 vs 0.71, NPV 0.87 vs 0.70; Bayes-predicted PPV at 51% = 0.74 |
| 2.3 Bootstrap | `M.bootstrap(M.auroc, y, s, n_boot=1000, seed=0)` | n = 60: 0.863 [0.758, 0.947], width 0.189; n = 600: 0.789 [0.747, 0.826], width 0.079; same seed → identical |
| 2.4 Probe | `LinearProbe(seed=0).fit(train, val)`; rows 0–359 / 360–479 / 480–599 | informative: val AUROC 0.717 at C = 0.001 (chosen), test 0.722 [0.614, 0.818]; uninformative: val ≈ 0.50 for every C, test 0.560 [0.441, 0.667] |
| 2.5 Zero-shot | `zero_shot_scores(img, [neg, pos])[:, 1]` per wording; ensemble via `np.stack`; `prompt_sensitivity` | A 0.805, B 0.909, C 0.682, ensemble 0.902; range 0.227 |
| 2.6 Retrieval | `retrieval_recall_at_k`; constant model via `np.tile` of the most common text's embedding; `unique_texts=True`; text-only score = group csPCa rate | 4 distinct texts; random embeddings R@1 0.240; approx. chance R@1 0.597 / R@5 0.896 / R@10 0.947; constant model R@1 0.742 (= 371/500); unique texts 0.002; text-only AUROC 0.563 |
| 2.7 VQA | `score_response` per case, `summarize` | correct 6, incorrect 2, abstain 1, invalid 3; 3 responses with unsupported findings; accuracy 0.500 (all) vs 0.750 (answered) |
| 2.8 Lock | `threshold_for_sensitivity` on dev; `require_external_lock` / `lock_external_protocol` in a temp folder; `dataclasses.replace` to flip a label | dev threshold −0.085; five steps: refused, evaluated (AUROC 0.733, sens 0.85, spec 0.43), refused, refused, refused (hash 61fd4585 → 678d3e8c) |
| 2.9 CNN | `build_model("resnet18_3d", 3)`, `torch.randn(2, 3, 24, 128, 128)`, `embed` | logits (2, 1), embedding (2, 512), 33,167,681 parameters |

**Points the student must be able to explain:**
- **PPV vs prevalence:** the 1,000-person table at 10% (80 TP vs 180 FP). Sensitivity, specificity and AUROC are computed *within* each class, so they do not depend on the mix. PPV, NPV and AUPRC do.
- **Why the probe's C was chosen on validation**, and that the encoder itself was never changed ("frozen").
- **Why zero-shot is "zero-shot":** `y` is used only to compute AUROC, never to build the scores. Prompt choice is a hyperparameter, so it belongs to development data.
- **The three retrieval reference points** (constant model 0.74, random-ranking chance 0.60, random embeddings 0.24) and why each is high: only 4 distinct texts, one of which covers about 73% of items.
- **How the rules read an answer:** first sentence first (so 'Yes. There is no extraprostatic extension.' is correct), and an abstain phrase counts only before the first answer word (so 'Yes - unclear margins.' is correct). **The remaining blind spot:** that same answer is still flagged as an unsupported finding, because the check matches words and ignores negation. The student should also say why the project still prefers fixed rules to an LLM judge.
- **What the lock fixes** (model, threshold, preprocessing version, cohort hash) and that the external sensitivity drop (0.85 vs 0.9 targeted) is a result to report, not a problem to tune away.

**Rubric:**
- *Meets:* all parts run; the 2.1 numbers match the library; the student explains prevalence dependence with the 1,000-person table and names at least two retrieval reference points; in 2.8 the threshold comes from the development cohort.
- *Partially meets:* code works, but the student compares PPV or AUPRC across the two cohorts as model quality, or reports only the best prompt.
- *Not yet:* the threshold, `C` or prompt is chosen on test/external scores; part 2.1 is copied from the library instead of computed; lock files are written into the repository.

**Ask:** "A classmate reports Recall@1 = 0.80 for image→text retrieval on label-free annotation text. What two numbers do you ask for before being impressed?" (The number of distinct texts and the share of the largest text group, i.e. what a model ignoring the image would get; also the chance level.)

**Activity answers for Module 14, section 9, item 3** (checked with `score_response`, reference `adc`): "ADC." → correct; "apparent diffusion coefficient map" → correct (synonym "apparent diffusion"); "Not sure." → abstain ("not sure" is an abstain phrase); "T2W and DWI" → invalid (two different allowed answers); "Unclear, possibly ADC." → abstain (the abstain phrase comes before the answer); "ADC. It is unclear whether there is a lesion." → correct (the answer comes first).

---

## Project validation — [`phase3_validation_solutions.py`](phase3_validation_solutions.py)

### P3 — Validation, cross-validation and simple baselines

**Setup used:**
- Project venv: Python 3.12, NumPy, SciPy, scikit-learn, torch 2.15 (needed because `prostate_vlm.training.cv` imports it). No MONAI and no GPU needed.
- CPU only; all data synthetic and generated in memory.
- Observed on 2026-12-21 at commit `9db496e`.
- Wall time about 26 s, of which part 2 takes most. Two runs gave identical output.
- The starter runs in under a second and prints `TODO` for all eight parts.

```bash
python docs/onboarding/solutions/phase3_validation_solutions.py
```

**Approach and observed output, by part:**

| Part | Approach | Observed (synthetic) |
|---|---|---|
| 3.1 Folds | `toy_cohort` → `make_folds(cohort, 5, FOLD_SEED)`; count per fold; `folds_hash` with the same seed and with `FOLD_SEED + 1` | 207/206/206/206/206 patients, 59/59/58/58/58 csPCa; same seed → same hash; other seed → different |
| 3.2 Optimism | 50 repeats: v1 = argmax of 40 validation AUROCs (148/42), test at that epoch; v2 = `[5, 40]` per-fold AUROC table → `select_epoch(…, window=3)` | v1: selected 0.743 vs test 0.701 (+0.042); v2: 0.712 vs 0.701 (+0.011); v1 gap > 0.08 in 24% |
| 3.3 Thresholds | v1: `threshold_for_sensitivity(yv, sv, 0.90)` then `threshold_metrics` on test, 300 repeats; v2: `threshold_transfer(y, s, fold, "sensitivity", 0.90)` | v1 test sensitivity 5th/50th/95th pct 0.79 / 0.89 / 0.96; 1/42 = 0.024; v2 per-fold 0.88 0.93 0.86 0.90 0.95, pooled 0.904, specificity 0.302, threshold SD 0.064 |
| 3.4 CIs | `bootstrap(auroc, …, n_boot=2000, seed=0)` for A and B; `delong_test(y, b, a)`; random half | A 0.689 (0.633–0.746); B 0.705 (0.649–0.756); +0.016, p = 0.46; half-cohort width 0.169 vs 0.113 |
| 3.5 Baseline | direction of volume from development AUROC; bootstrap + DeLong on test; tertile cuts from development volumes; `LinearProbe` on [log V] vs [log V, CNN] (dev rows < 800 = train) | volume 0.681 (0.626–0.735) vs toy CNN 0.676 (0.623–0.729), p = 0.87; within tertiles 0.626 / 0.582 / 0.689; incremental 0.681 → 0.709 |
| 3.6 Seeds | five noise draws `default_rng(100 + s)` on fixed patients; SD with `ddof=1`; bootstrap of seed 0 | 0.704 0.685 0.708 0.675 0.697; SD 0.014, range 0.033; bootstrap half-width 0.053 |
| 3.7 Repro | `seed_everything(seed, deterministic=True)`, `nn.Linear(8, 1)`, SGD 100 steps; `torch.equal` on parameters; SHA-256 of predictions | seed 42 twice: identical (`ac7216b17bd2`); seed 43: different (`d452a36915f8`). Hashes may differ on other torch versions; equality must hold |
| 3.8 Reference | `toy_pirads_cohort()`; AUROC of PI-RADS vs label (all / biopsied) and vs truth | 521 of 1,090 negatives unbiopsied (47.8%); 20 hidden csPCa; 0.870 / 0.758 / 0.842 |

**Points the student must be able to explain:**
- **Why v1's selected score is too high**, even though no epoch is truly better (maximum of noisy values), and why v2 is less biased (292 positives, averaging over folds, smoothing). They should link 24% to E1-a's real 0.088 gap.
- **Why one validation positive is worth 2.4 points of sensitivity**, and what the threshold-transfer numbers mean. The pooled transferred sensitivity is the honest estimate, not the 0.90 target.
- **That "p = 0.46" means "cannot tell apart", not "equal"**, and why halving the patients widens the CI by about √2.
- **The three gland-volume analyses, and why the direction and tertile cut points come from development data.** Also: the toy CNN equals volume overall, ranks above chance within tertiles, and adds information in combination.
- **The difference between the seed SD and the bootstrap CI**, and why the project needs both (EVALUATION_PROTOCOL.md §4.6).
- **Why PI-RADS looks better against the label than against the truth.** Low PI-RADS made many of the negative labels. The biopsied-only analysis is the real-data substitute for the truth, which we never know.

**Rubric:**
- *Meets:* all parts run with the given helpers and match the expected output to the last digit (or differ only in the P3.7 hashes). The student explains parts 2, 3 and 5 in their own words, with the project's real numbers alongside (0.789 vs 0.701; 0.84–0.92; 0.688).
- *Partially meets:* code works, but the student treats the toy numbers as findings about a real model, or confuses seed variability with the bootstrap CI.
- *Not yet:* folds are made per exam instead of per patient; the epoch, threshold, volume direction or tertile cuts are chosen on test data; the helpers were edited to make the numbers "nicer".

**Ask:** "Our v2 CNN will be compared with gland volume on the same 444 patients. If the DeLong p-value is 0.3, what can and can't we write?" (We can write that there is no evidence of a difference in AUROC on this cohort. We cannot write that the CNN "adds nothing" or that it "is better"; report within-tertile AUROC and incremental value as well.)

**Extension answers:**
1. With a 444/126 validation set, v1's optimism shrinks to about half (in a 60-repeat check: +0.049 → +0.026) but does not vanish: the maximum of 40 values is still biased.
2. The specificity threshold is estimated from about 3.5 times more patients (negatives vs positives), so it moves less between folds (in our check: threshold SD 0.034 vs 0.057; pooled specificity 0.896 vs pooled sensitivity 0.897 against the 0.90 targets). Per-fold values still vary, because each held-out fold is small.
3. Choosing the subset by the model's own output builds in a selection effect: the subset depends on the predictions being evaluated. The biopsy-verified subset is defined by how the label was obtained, independently of any model.
4. At the edges the moving average uses only the epochs that exist (read the code; the window is truncated, not padded with zeros).

---

## Common feedback snippets

- "Report the unit of analysis: patients or slices?"
- "What is the chance level for this metric with this many candidates?"
- "Which split was this scaler / vocabulary fitted on?"
- "Would this conclusion survive a different seed?"
- "This is templated annotation-derived text, not a radiology report. Please reword."
