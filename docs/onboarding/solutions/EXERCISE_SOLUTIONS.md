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

## Common feedback snippets

- "Report the unit of analysis: patients or slices?"
- "What is the chance level for this metric with this many candidates?"
- "Which split was this scaler / vocabulary fitted on?"
- "Would this conclusion survive a different seed?"
- "This is templated annotation-derived text, not a radiology report. Please reword."
