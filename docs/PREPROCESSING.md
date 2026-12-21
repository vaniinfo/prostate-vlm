# MRI preprocessing

Status: implemented and tested in Phase 2 (2026-12-21). Code:
[`preprocessing.py`](../src/prostate_vlm/data/preprocessing.py),
[`views.py`](../src/prostate_vlm/data/views.py),
[`scripts/preprocess.py`](../scripts/preprocess.py).

Every output stores the full configuration, the reference geometry, the
alignment estimates and the SimpleITK version in a `.json` sidecar. Re-running
with the same configuration gives byte-identical arrays: this was checked for 3
PI-CAI exams, and `test_preprocess_is_reproducible` checks it in every test run.

## 1. Pipeline (`preprocess_exam`)

```mermaid
flowchart LR
    A[Raw volumes<br/>T2W, HBV, ADC<br/>+ masks] --> B[Reorient reference<br/>to LPS<br/>no interpolation]
    B --> C[Output grid<br/>T2W direction,<br/>target spacing]
    C --> D[Optional crop<br/>centred on the<br/>anatomical gland mask]
    D --> E[Resample every sequence<br/>in physical space<br/>linear / nearest]
    E --> F[Normalize<br/>per sequence]
    E --> G[Keep ADC raw<br/>in original units]
    E --> H[Alignment screen<br/>T2W vs HBV/ADC]
    F --> I[.npz + .json sidecar]
    G --> I
    H --> I
```

**Default configuration (`v1`):**

| Parameter | Default | Why |
|---|---|---|
| Reference sequence | T2W | Highest in-plane resolution; expert masks are on its grid (PI-CAI `resampled`, UCLA SEG) |
| Orientation | LPS (`DICOMOrient`, axis permutation and flips only) | One index convention for all datasets; no interpolation |
| Target spacing (x, y, z) | 0.5 × 0.5 × 3.0 mm | Close to PI-CAI's native T2W (0.3–0.6 mm in-plane, 3–3.6 mm slices). UCLA's 3D T2 (0.66 × 0.66 × 1.5 mm) is resampled to the same grid. |
| Crop (x, y, z) | 256 × 256 × 24 voxels = 128 × 128 × 72 mm | Covers the gland plus margin |
| Crop centre | Centre of the **anatomical** gland mask; image centre if there is none | Never a lesion mask (see §5) |
| Image interpolation | linear | Continuous intensities |
| Mask interpolation | nearest neighbour | Keeps labels valid integers. Linear interpolation would create label values nobody assigned (e.g. "ISUP 1" at the border of an "ISUP 2" lesion). |
| Normalization | T2W, HBV: per-volume 0.5–99.5 percentile → [0, 1]. ADC: fixed 0–3000 × 10⁻⁶ mm²/s → [0, 1]. | Per-volume scaling needs no fitting. ADC is quantitative, so it gets a fixed physical range. |
| `adc_raw` | Stored separately, in original units | The normalized channel is for models; the raw ADC is for quantitative analysis |
| Missing sequence | Zero channel + `available[c] = False` | Explicit mask, never silently imputed |
| Output dtype | float32 | About 16 MB per exam at the default crop. Use float16 if storage matters. |

**Output** (`<data_root>/processed/<dataset>/<version>/<patient>_<exam>.npz`):
- `image` `[C, z, y, x]`
- `available` `[C]`
- `adc_raw` `[z, y, x]`
- `lesion_mask`, `gland_mask` `[z, y, x]`

The sidecar `.json` holds `channels`, `spacing_xyz`, `origin`, `direction` and
`provenance`.

## 2. Resampling is not registration

Resampling ADC/HBV onto the T2W grid in *physical space* puts together voxels
that share a scanner coordinate. It does **not** correct:
- patient motion between the T2W and the DWI acquisition (several minutes
  apart);
- geometric distortion of echo-planar DWI;
- rectal filling changes.

Two checks address this:

1. **Visual QA** (primary). For each exam, `qa_figure` shows the same T2W slice
   with HBV, ADC and a T2W/ADC checkerboard. Misalignment shows up as broken
   edges at tile borders. The lesion outline (red) and the gland outline
   (yellow) are drawn on every panel.
2. **Quantitative screen** (secondary), `estimate_misalignment`. It finds a
   translation-only registration that maximizes Mattes mutual information
   inside the gland mask dilated by 10 mm, using 3 resolution levels. The
   shift is **reported, not applied**. An estimate is marked
   `reliable = False` when the metric got worse or the shift is above 15 mm.
   Such values mean the optimizer failed, not that the patient moved 15 mm.

### 2.1 Measured noise floor of the quantitative screen

**How we measured it.** HBV and ADC are computed from the same diffusion
acquisition, so they are aligned *by construction*. Any shift the estimator
reports between them is estimator error. We ran it on the first 30 exams of
each pilot subset (the noise-floor run of Phase 2, aggregate only):

| Dataset | T2W vs ADC: reliable n, median / p90 / max (mm) | HBV vs ADC (true shift = 0): reliable n, median / p90 / max (mm) | Unreliable (T2W–ADC / HBV–ADC) |
|---|---|---|---|
| PI-CAI | 25, 2.7 / 6.9 / 12.1 | 9, 3.1 / 5.1 / 5.2 | 5 / 21 |
| Prostate-MRI-US-Biopsy | 23, 3.0 / 6.4 / 13.6 | 3, 2.1 / 3.6 / 4.0 | 7 / 27 |

**Conclusions:**
- The estimator's error is about 2–3 mm (median), with a tail to about 5 mm.
  T2W↔ADC estimates of that size **cannot be distinguished from noise**.
- The screen detects *gross* misregistration only. Exams above 5 mm (about
  20–25% of the pilot exams) and exams marked unreliable get visual review.
- HBV against anything is mostly "unreliable". Calculated high-b images have
  low signal outside lesions, so mutual information has little to work with.
- We **do not** apply automatic correction in v1. `apply_rigid_correction`
  exists for later, explicitly opt-in, experiments.
- Better tools (deformable registration, or a learned check) are a Phase 3+
  topic, if lesion-level analyses need them.

## 3. Intensities and units

| Sequence | Units | Observed (pilot) | Handling |
|---|---|---|---|
| T2W | Arbitrary scanner units (16-bit unsigned in PI-CAI) | Vendor- and protocol-dependent | Per-volume percentile scaling |
| HBV | Arbitrary; PI-CAI b ≥ 1000 (acquired or calculated); UCLA "CALC_BVAL", most commonly b = 1400 per TCIA | | Per-volume percentile scaling |
| ADC | 10⁻⁶ mm²/s (PI-CAI; UCLA series description "ADC (10^-6 mm²/s)" for most) | PI-CAI gland median ≈ 1,100–1,450. About 20–25% of ADC voxels are zero-filled background. | Fixed range 0–3000; QA warns if the gland median is outside 400–2500 or > 5% of gland voxels are 0 |

A few UCLA series are described as "Apparent Diffusion Coefficient (mm2/s)".
QA checks the per-exam ADC gland median, so a unit mismatch (×10⁶) would be
flagged, not silently normalized.

Found on the full external dataset (see [DATASETS_PHASE2.md](DATASETS_PHASE2.md) §6):

- **Negative ADC background (17 GE exams).** The background is filled with −1
  or −256, while the tissue values are normal. ADC cannot be negative, so
  `PreprocessConfig.adc_negative_to_zero` (default on) sets negative values to
  0 **before** resampling. Otherwise linear interpolation would blend −256
  into tissue at the field-of-view edge. This also applies to `adc_raw`.
- **Unit mismatch (2 Philips "dADC" exams).** Values ≈ 1, probably
  10⁻³ mm²/s. They are **not rescaled**, because the unit is not stated in
  the header; they stay flagged by QA.
- **Non-diagnostic DWI (6 Siemens 1.5 T exams).** No usable signal in the
  gland. This is not fixable by preprocessing; flagged.

## 4. Statistics that need fitting

Per-volume normalization needs no fitting. Any statistic computed *across
patients* must use the training split only:
- dataset-wide intensity means and SDs;
- histogram-matching templates;
- PCA, and similar.

`IntensityStats.fit(...)` records the exam keys it was fitted on (`fitted_on`).
`splitting.check_leakage(..., fitted_on=...)` fails if any of them is not in
the training split. External test data are never used for fitting,
thresholds, prompt tuning or hyperparameters.

## 5. Model-input views and evaluation settings

[`views.py`](../src/prostate_vlm/data/views.py) provides:
- **2D slices:** `[C, y, x]`, sequences as channels.
- **2.5D:** `[C·(2k+1), y, x]`, k neighbouring slices on each side, with the
  edge slice repeated at the volume boundary.
- **3D volumes.**
- **Lesion-centred crops** around a ground-truth bounding box.

Three evaluation settings are kept apart by construction:

| Setting | Inputs chosen from | Ground-truth lesion location used? | Guard |
|---|---|---|---|
| `PATIENT_DETECTION` (is there csPCa?) | All slices, a central slab, or slices intersecting the **anatomical** gland mask | **No** | Passing a lesion mask, or asking for `lesion` slice selection, raises `LeakageError` |
| `LESION_CHARACTERIZATION` (what is this known lesion?) | Crops centred on a ground-truth lesion | **Yes: oracle-assisted** | Every view carries `oracle = True`. Results are reported as oracle-assisted and never compared with detection results as if they were the same task. |
| `ANATOMY_VQA` (sequence, plane, zone, gland questions) | Same as detection | No | Same as detection |

**What the crop centre is based on.**
- PI-CAI: the gland mask used for cropping is **AI-derived** (Bosma22b). It is
  anatomical, not a lesion annotation, so cropping on it does not leak lesion
  location.
- If the AI gland mask is wrong (the picai_labels README names one
  such case), the crop can miss part of the gland. QA flags lesions
  falling largely outside the gland mask, and `gland_in_crop` is logged per
  exam.
- In the pilot, lesion volume was preserved through crop and resampling: ratio
  after/before median 1.00, range 0.83–1.07 (21 positive exams).

## 6. Pilot results (PI-CAI, 42 exams / 40 patients)

| Check | Result |
|---|---|
| Exams processed | 42/42 (0 warnings, 0 errors), output `[3, 24, 256, 256]` |
| Reproducibility | 3/3 exams byte-identical on re-run |
| Runtime | About 4.4 s per exam (CPU, including the alignment screen) |
| Disk | About 16 MB per exam (float32, compressed npz) |

Full-dataset statistics are in [DATASETS_PHASE2.md](DATASETS_PHASE2.md).

**External pilot** (Prostate-MRI-US-Biopsy, 36 exams / 30 patients):
- 36/36 exams processed;
- 2/2 reproducible;
- about 2.8 s per exam.

Lesion (target ROI) volume ratio after/before: 0.78–1.35. The spread is wider
than for PI-CAI because the 1.5 mm 3D T2 slices are resampled to 3 mm with
nearest-neighbour interpolation, and many target ROIs are tiny (median
0.29 mL).

## 7. Known limitations

- Annotation grids are compared by corner displacement with a tolerance of
  **half a voxel** (`io.grids_match`). The first tolerance (0.1 voxel)
  flagged 11 of 598 PI-CAI exams whose headers differ only by rounding
  (0.04–0.18 mm). Two PI-CAI expert masks have the same size and origin as
  the T2W but a direction rotated by about 2.5° (up to 9 mm at the corners).
  Both masks are empty (csPCa-negative exams), so no lesion moves; they stay
  flagged. A non-empty mask with this problem would need a decision between
  physical and index alignment.

- Single rigid physical-space mapping. No correction of DWI distortion or of
  motion (§2).
- One fixed crop size: very large glands (> about 120 mm) would be cut.
- The UCLA 3D T2 (1.5 mm slices) is downsampled to 3 mm slices to match
  PI-CAI. This throws away through-plane detail but harmonises the domain.
  Whether a native-resolution 3D pipeline is better for the external test is
  an open question for Phase 3.
- Per-volume percentile normalization is sensitive to field-of-view content
  (for example a large bladder). Alternatives (gland-masked z-score) are
  implemented (`zscore(..., mask=...)`) but not the default.
