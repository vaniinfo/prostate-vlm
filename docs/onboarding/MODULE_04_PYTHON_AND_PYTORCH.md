# Module 04 — Python and PyTorch for Medical Images

| Roadmap stage | Estimated time | Prerequisites | Related exercises |
|---|---|---|---|
| [Stage 2: Programming foundations](LEARNING_ROADMAP.md) | ~8 hours (varies a lot with prior Python experience) | [Module 03](MODULE_03_MRI_FUNDAMENTALS.md); basic Python helpful but not required | B1, B2, B3, B4, B5 in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md) |

---

## 1. What are we learning?

This module covers the programming toolkit that every Prostate-VLM task uses:

- **Python**: the language. Variables, data types, functions, classes, type hints, and file paths.
- **NumPy**: numerical arrays. An MRI volume is just a 3D NumPy array.
- **pandas**: tables, such as patient metadata (age, PSA, PI-RADS).
- **Matplotlib**: plotting MRI slices and histograms.
- **SimpleITK** and **NiBabel**: reading medical image files (`.mha`, `.nii.gz`) together with their physical geometry.
- **PyTorch**: tensors, devices (CPU/GPU) and neural-network modules, which are the building blocks of every model in [Modules 06](MODULE_06_DEEP_LEARNING_AND_CNN.md)–[08](MODULE_08_CLIP_AND_CONTRASTIVE_LEARNING.md).

By the end you will be able to: load an image volume, inspect its dimensions and voxel spacing, display slices, convert arrays to tensors with the right shape, and run a model forward pass.

## 2. Why does it matter to Prostate-VLM?

All the research questions in this project end up as code that does one of these things:

1. Reads MRI volumes and patient tables from disk.
2. Turns them into arrays and tensors of a known shape.
3. Feeds tensors into a model.
4. Saves and plots the results.

Most bugs in medical imaging AI are not exotic model bugs. They are **axis-order mistakes, wrong dtypes, wrong spacing, and silent shape mismatches**. A student who can check `.shape`, `.dtype` and the spacing confidently is already useful to the project. Exploratory data analysis, preprocessing scripts and figures (all [student roles](CONTRIBUTION_GUIDE.md)) depend directly on this module.

## 3. Prerequisite knowledge

- [Module 03](MODULE_03_MRI_FUNDAMENTALS.md): what a slice, a voxel and voxel spacing are, and what T2W and ADC images show.
- Comfort typing commands into a terminal (PowerShell, Terminal, or Git Bash).
- **No prior Python is strictly required**, but if you have never programmed, first spend 2–3 hours on sections 3–5 of the official [Python tutorial](https://docs.python.org/3/tutorial/).

### Setting up your environment

The repository is a Python package called `prostate_vlm`, described in [pyproject.toml](../../pyproject.toml). Its dependencies are split into **extras**, so you only install what you need:

| Extra | Installs | Needed for |
|---|---|---|
| *(core)* | numpy, pyyaml, psutil | Configs, seeding, experiment tracking |
| `dev` | pytest, ruff | Running tests and the linter |
| `imaging` | SimpleITK, nibabel, pydicom, pynrrd | Reading medical image files |
| `viz` | matplotlib | Plots |
| `ml` | torch, monai, torchio, transformers, open_clip_torch, scikit-learn, scipy, pandas, … | Machine learning |
| `tracking` | tensorboard, mlflow | Optional experiment dashboards |

From the repository root (the folder containing `pyproject.toml`):

```bash
# 1. Create and activate a virtual environment (an isolated Python installation for this project)
python -m venv .venv
# Windows (PowerShell):   .venv\Scripts\Activate.ps1
# Windows (Git Bash):     source .venv/Scripts/activate
# macOS / Linux:          source .venv/bin/activate

# 2. Install the package in "editable" mode with the extras for this module
pip install -e ".[dev,imaging,viz]"

# 3. Install PyTorch FIRST, using the command from https://pytorch.org/get-started/locally/
#    (choose your OS and, if you have an NVIDIA GPU, the matching CUDA version; otherwise "CPU").
#    Then install the ML extra:
pip install -e ".[ml]"
```

`uv` is a fast replacement for `pip`/`venv` and is what the maintainers use ([uv docs](https://docs.astral.sh/uv/)). `uv venv` and `uv pip install -e ".[dev,imaging,viz]"` work the same way. Why install PyTorch first? `pyproject.toml` says so explicitly: a plain `pip install torch` may pull a build that doesn't match your GPU driver, so you choose the right build yourself.

Finally, generate the synthetic practice data (60 toy patients, all git-ignored):

```bash
python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding --nifti --mha
```

> **Simplification alert:** this module uses **synthetic phantom data** made by [synthetic_prostate.py](exercises/synthetic_prostate.py). It imitates a few qualitative properties of prostate MRI (bright peripheral zone on T2W, dark lesions on ADC, thick slices) but it is *not* medical data. Real PI-CAI volumes have different sizes, spacings and file names, and need preprocessing such as resampling. The programming skills transfer directly; the numbers do not.

## 4. Conceptual explanation

### 4.1 An MRI volume is a grid of numbers

**Intuition:** Picture a stack of 16 transparent sheets of graph paper, each 64 × 64 squares, with a number written in every square. Bigger numbers mean brighter pixels. The stack is the MRI volume, each sheet is a slice, and each little cube is a voxel.

**Technical definition:** A 3D image volume is an array `V` of shape `(D, H, W)`, meaning depth (slices) × height (rows) × width (columns). `V[k, i, j]` is the signal intensity of the voxel in slice `k`, row `i`, column `j`. A separate **spacing** tuple gives each voxel's physical size in millimetres.

**In Prostate-VLM:** The synthetic T2W volume has shape `(16, 64, 64)` with spacing `(3.0, 1.0, 1.0)` mm. The slices are 3 mm thick, but each pixel is only 1 mm wide. This **anisotropy** (different sizes along different axes) is typical of axial prostate T2W MRI.

### 4.2 Tables of patients

**Intuition:** A spreadsheet with one row per patient and one column per fact (age, PSA, PI-RADS).

**Technical definition:** A pandas `DataFrame` is a 2D labelled table. Its columns can have different types (text, integers, decimals).

**In Prostate-VLM:** PI-CAI ships a `marksheet.csv` with columns such as `patient_id`, `psa`, `prostate_volume`, `psad` and `lesion_PIRADS`. Our synthetic `metadata.csv` imitates this format with columns such as `patient_id`, `psa_ng_ml`, `psa_density`, `pirads` and `cspca`.

### 4.3 Tensors

**Intuition:** A tensor is a NumPy array that has been given two superpowers: it can live on a GPU, and it remembers how it was computed, so PyTorch can work out how to improve a model (Module 05).

**Technical definition:** A `torch.Tensor` is a multi-dimensional array with a `dtype`, a `device` and, optionally, gradient tracking. Neural networks expect specific layouts:

| Data | Layout | Meaning |
|---|---|---|
| Batch of 2D images | `(N, C, H, W)` | N images, C channels, H rows, W columns |
| Batch of 3D volumes | `(N, C, D, H, W)` | adds D slices |

**In Prostate-VLM:** A "channel" can be a different MRI sequence. Stacking T2W and ADC gives `C = 2`, much as a colour photo has `C = 3` (red, green, blue).

## 5. Technical explanation

All code in this section was run on the synthetic dataset. Run it from the repository root, after generating the data.

### 5.1 Python refresher

```python
from dataclasses import dataclass
from pathlib import Path

patient_id = "SYN-0003"   # str  (text)
age = 68                  # int  (whole number)
psa = 9.41                # float (decimal number), ng/mL
has_lesion = True         # bool (True / False)

sequences = ["t2w", "adc"]                                 # list: ordered collection
case = {"patient_id": "SYN-0003", "psa": 9.41, "pirads": 3}  # dict: key -> value
print(sequences[0], case["pirads"])                         # t2w 3


def psa_density(psa_ng_ml: float, volume_ml: float) -> float:
    """PSA density = PSA divided by prostate volume (ng/mL per mL)."""
    if volume_ml <= 0:
        raise ValueError("volume must be positive")
    return psa_ng_ml / volume_ml


print(round(psa_density(9.41, 23.3), 3))  # 0.404
```

The `: float` and `-> float` parts are **type hints**. Python does not enforce them at run time, but they document intent and let tools catch mistakes. The project's code uses them everywhere (see [Contribution guide](CONTRIBUTION_GUIDE.md)).

**Classes** bundle data with behaviour. The repository's own `ProjectPaths` in [paths.py](../../src/prostate_vlm/utils/paths.py) is a *frozen dataclass* whose properties derive sub-folders from a root. Here is a miniature version of the same idea:

```python
@dataclass(frozen=True)
class DataPaths:
    data_root: Path

    @property
    def volumes(self) -> Path:
        return self.data_root / "volumes"

    @property
    def metadata_csv(self) -> Path:
        return self.data_root / "metadata.csv"


paths = DataPaths(Path("data/synthetic_onboarding"))
print(paths.volumes / "SYN-0003.npz")   # data/synthetic_onboarding/volumes/SYN-0003.npz
print(paths.metadata_csv.is_file())     # True (after you generated the data)
```

Use **`pathlib.Path`** and the `/` operator to build paths, never string concatenation or `os.path`. The project's linter enforces this (rule set `PTH` in `pyproject.toml`), and `Path` handles Windows `\` and macOS/Linux `/` automatically.

### 5.2 NumPy: loading and slicing a volume (exercises B1, B4)

```python
import numpy as np

with np.load("data/synthetic_onboarding/volumes/SYN-0003.npz") as data:
    print(data.files)   # ['t2w', 'adc', 'gland_mask', 'zone_mask', 'lesion_mask', 'spacing']
    t2w = data["t2w"]
    adc = data["adc"]
    lesion_mask = data["lesion_mask"]
    spacing = data["spacing"]

print(t2w.shape, t2w.dtype)   # (16, 64, 64) float32
print(spacing)                # [3. 1. 1.]   mm per voxel along (D, H, W)

slice_10 = t2w[10]            # one axial slice        -> shape (64, 64)
row = t2w[10, 32, :]          # one row of pixels      -> shape (64,)
crop = t2w[10, 16:48, 16:48]  # a 32 x 32 crop         -> shape (32, 32)
```

Indexing reads left to right along the axes: `t2w[slice, row, column]`. A colon `:` means "everything along this axis", and `16:48` means "indices 16 up to *but not including* 48".

**Reductions** collapse one or more axes:

```python
print(t2w.min(), t2w.max(), t2w.mean())   # e.g. 198.9 907.0 341.6 (arbitrary units)
per_slice_mean = t2w.mean(axis=(1, 2))   # average over rows and columns
print(per_slice_mean.shape)              # (16,) -> one number per slice
```

**Boolean masks** select voxels that satisfy a condition. This is how you measure a region:

```python
inside = lesion_mask.astype(bool)                         # True inside the lesion
print("lesion voxels:", inside.sum())                     # 55
print("mean ADC in lesion:", adc[inside].mean())          # ~751
print("mean ADC outside lesion:", adc[~inside].mean())    # ~1098   (~ means NOT)
lesion_slices = np.flatnonzero(lesion_mask.any(axis=(1, 2)))
print("slices containing lesion:", lesion_slices)         # [ 9 10 11]
```

The lesion's ADC (~750 × 10⁻⁶ mm²/s) is much lower than its surroundings. This is the "restricted diffusion" pattern from [Module 03](MODULE_03_MRI_FUNDAMENTALS.md), measured with two lines of code. (In the phantom we built it in on purpose; in real data it is a statistical tendency, not a rule.)

**Physical size** comes from shape × spacing: 16 slices × 3.0 mm = 48 mm head-to-foot, and 64 × 1.0 mm = 64 mm across. The volume of one voxel is 3.0 × 1.0 × 1.0 = 3 mm³, so the lesion above occupies 55 × 3 = 165 mm³ = 0.165 mL.

### 5.3 pandas: patient metadata (exercise B2)

```python
import pandas as pd

meta = pd.read_csv("data/synthetic_onboarding/metadata.csv")
print(meta.shape)                       # (60, 14): 60 patients, 14 columns
print(meta["cspca"].value_counts())     # 0: 44, 1: 16  -> imbalanced classes
print(meta.groupby("center")["cspca"].mean().round(2))          # positive rate per center
print(meta.groupby("cspca")[["psa_ng_ml", "psa_density"]].median())
positives = meta[meta["lesion_present"] == 1]                    # filter rows
print(len(positives), positives["lesion_zone"].value_counts().to_dict())
```

`groupby` answers questions like "is the positive rate different between centers?" Differences between centers matter because a model can learn to recognise a *scanner* instead of a *disease* ([Module 10](MODULE_10_RESEARCH_METHODOLOGY.md), confounders).

### 5.4 Matplotlib: displaying slices (exercises B3, B5)

```python
import matplotlib.pyplot as plt
import numpy as np

with np.load("data/synthetic_onboarding/volumes/SYN-0003.npz") as data:
    t2w, adc, lesion = data["t2w"], data["adc"], data["lesion_mask"]

k = int(np.argmax(lesion.sum(axis=(1, 2))))   # slice with the most lesion voxels
lo, hi = np.percentile(t2w[k], [1, 99])       # robust display window

fig, axes = plt.subplots(1, 3, figsize=(12, 4))
axes[0].imshow(t2w[k], cmap="gray", vmin=lo, vmax=hi)
axes[0].set_title(f"T2W, slice {k}")
axes[1].imshow(adc[k], cmap="gray")
axes[1].set_title("ADC")
axes[2].imshow(t2w[k], cmap="gray", vmin=lo, vmax=hi)
masked = np.ma.masked_where(lesion[k] == 0, lesion[k])   # hide background of the mask
axes[2].imshow(masked, cmap="autumn", alpha=0.6)
axes[2].set_title("T2W + lesion mask")
for ax in axes:
    ax.axis("off")
plt.tight_layout()
plt.show()   # or plt.savefig("outputs/figures/slice.png", dpi=150)
```

**Window/level:** MRI intensities have no fixed scale, and a few very bright voxels can make everything else look grey. Setting `vmin`/`vmax` to the 1st and 99th percentiles is a simple, robust display window. Radiologists adjust the window interactively for the same reason. Always use `cmap="gray"` for MRI; colour maps can create edges that are not there.

### 5.5 SimpleITK and NiBabel: the axis-order trap (exercise B4)

Medical image files store **geometry** (spacing, origin, orientation) together with the pixels, and different libraries order the axes differently. This trap catches almost every newcomer, so read this table twice:

| Library / call | Order | Our T2W example |
|---|---|---|
| SimpleITK `img.GetSize()`, `img.GetSpacing()` | (x, y, z) | `(64, 64, 16)`, `(1.0, 1.0, 3.0)` |
| SimpleITK `sitk.GetArrayFromImage(img)` | **(z, y, x)** | `(16, 64, 64)` |
| NiBabel `nii.get_fdata()` | **(x, y, z)** | `(64, 64, 16)` |
| NiBabel `nii.header.get_zooms()` | (x, y, z) | `(1.0, 1.0, 3.0)` |

```python
import nibabel as nib
import numpy as np
import SimpleITK as sitk

img = sitk.ReadImage("data/synthetic_onboarding/mha/SYN-0003_t2w.mha")
print("size    (x, y, z):", img.GetSize())       # (64, 64, 16)
print("spacing (x, y, z):", img.GetSpacing())    # (1.0, 1.0, 3.0)
arr = sitk.GetArrayFromImage(img)
print("array shape (z, y, x):", arr.shape)       # (16, 64, 64)  <- reversed!

nii = nib.load("data/synthetic_onboarding/nifti/SYN-0003_t2w.nii.gz")
vol = nii.get_fdata()
print("NIfTI array shape (x, y, z):", vol.shape)       # (64, 64, 16)
print("voxel size (mm):", nii.header.get_zooms())      # (1.0, 1.0, 3.0)
print(nii.affine)    # 4x4 matrix mapping voxel indices -> millimetres in scanner space

print(np.allclose(np.transpose(vol, (2, 1, 0)), arr))  # True: same data, axes reversed
```

The **affine** is a 4 × 4 matrix. It converts a voxel index `(i, j, k)` into a physical position in millimetres. Ours is a simple diagonal (spacing only), but real scans also encode rotation and position. PI-CAI images are `.mha` files (read them with SimpleITK). Many research datasets use NIfTI (`.nii.gz`). Hospital scanners produce **DICOM** (`.dcm`), one file per slice with rich metadata; it is read with [pydicom](https://pydicom.github.io/pydicom/stable/) or SimpleITK's series reader. File formats are covered in [Module 09](MODULE_09_MEDICAL_IMAGE_DATASETS.md).

> **Rule of thumb:** every time you load a volume, print `shape` *and* spacing, and write in a comment which order they are in.

### 5.6 PyTorch: tensors, devices and a forward pass

```python
import numpy as np
import torch
from torch import nn

with np.load("data/synthetic_onboarding/volumes/SYN-0003.npz") as data:
    t2w = data["t2w"]

x = torch.from_numpy(t2w)          # shares memory with the NumPy array
print(x.shape, x.dtype)            # torch.Size([16, 64, 64]) torch.float32

x2d = x[10].unsqueeze(0).unsqueeze(0)   # (1, 1, 64, 64)     = (N, C, H, W)
x3d = x[None, None]                     # (1, 1, 16, 64, 64) = (N, C, D, H, W)
batch = torch.stack([x[9], x[10], x[11]]).unsqueeze(1)   # (3, 1, 64, 64)
```

`unsqueeze(0)` and `[None]` both insert a new axis of size 1. Models always expect a **batch** axis, even when the batch holds a single image. Models also expect `float32`: if you load an integer mask or a `float64` array, convert it with `.float()`.

**Device selection.** [configs/base.yaml](../../configs/base.yaml) contains `device: auto`, documented as "CUDA if available, else MPS, else CPU". The repository **does not yet implement** a helper that reads this setting [Planned]. Here is how such a helper could look, as student practice code:

```python
def pick_device(requested: str = "auto") -> torch.device:
    if requested != "auto":
        return torch.device(requested)
    if torch.cuda.is_available():                       # NVIDIA GPU
        return torch.device("cuda")
    if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
        return torch.device("mps")                      # Apple Silicon GPU
    return torch.device("cpu")


device = pick_device()
```

**Modules and the forward pass.** A PyTorch model is a class that inherits from `nn.Module`. You create its layers in `__init__` and describe how data flows through them in `forward`:

```python
class TinyNet(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.conv = nn.Conv2d(in_channels=1, out_channels=4, kernel_size=3, padding=1)
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.fc = nn.Linear(4, 1)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = torch.relu(self.conv(x))   # (N, 4, 64, 64)
        x = self.pool(x).flatten(1)    # (N, 4)
        return self.fc(x)              # (N, 1): one score ("logit") per image


torch.manual_seed(0)                   # same random starting weights every run
model = TinyNet().to(device)
x_norm = (batch - batch.mean()) / batch.std()   # z-score normalisation
with torch.no_grad():                  # inference only: no gradient bookkeeping
    logits = model(x_norm.to(device))
print(logits.shape)                    # torch.Size([3, 1])
print(sum(p.numel() for p in model.parameters()))   # 45 learnable numbers
```

The model is untrained, so its outputs are meaningless for now. The point is that **shapes flow correctly**. [Module 05](MODULE_05_MACHINE_LEARNING.md) teaches how training changes those 45 numbers, and [Module 06](MODULE_06_DEEP_LEARNING_AND_CNN.md) explains what `Conv2d` and pooling do.

> **Simplification alert:** we normalised with the batch mean and standard deviation. Real pipelines choose normalisation carefully (per volume, per sequence, within the prostate mask). ADC is quantitative and is sometimes scaled by fixed constants instead, because its absolute values carry meaning. These preprocessing choices are research decisions, and they get documented in the experiment config.

## 6. Real project example

The repository's experiment tooling already uses the ideas from this module:

- [paths.py](../../src/prostate_vlm/utils/paths.py): `ProjectPaths` is a frozen dataclass built from `pathlib.Path`. `resolve_path` turns relative paths into absolute ones under the project root, so no absolute path is ever hardcoded.
- [seed.py](../../src/prostate_vlm/utils/seed.py): `seed_everything(seed)` seeds Python's `random`, NumPy, and PyTorch (when installed), which makes runs repeatable ([Module 13](MODULE_13_REPRODUCIBLE_EXPERIMENTS.md)).
- [run.py](../../src/prostate_vlm/experiments/run.py): `_to_jsonable` converts NumPy and PyTorch scalars (which have an `.item()` method) into plain Python numbers before writing JSON. This is why you can log `np.float32(0.5)` as a metric without errors.

Try it: after installing the package, run this in Python from the repo root:

```python
from prostate_vlm.utils.config import load_config
from prostate_vlm.utils.paths import ProjectPaths

paths = ProjectPaths.from_config(load_config("configs/base.yaml"))
print(paths.data_root, paths.raw, paths.splits, paths.runs)
```

Data loaders that read PI-CAI `.mha` files into tensors are **[Planned]** for "Phase 2: medical image I/O and preprocessing" (see the comments in `pyproject.toml`). The SimpleITK code in §5.5 is the kind of building block they will use.

## 7. Visual explanation

```mermaid
flowchart LR
    F["File on disk<br/>.mha / .nii.gz / .npz"] -->|"SimpleITK / NiBabel / np.load"| A["NumPy array<br/>(D, H, W) + spacing"]
    A -->|"normalise, select slice,<br/>stack sequences"| B["NumPy array<br/>(C, H, W)"]
    B -->|"torch.from_numpy<br/>+ unsqueeze(0)"| T["Tensor<br/>(N, C, H, W) float32"]
    T -->|".to(device)"| M["nn.Module<br/>forward pass"]
    M --> O["Output tensor<br/>(N, 1) logits"]
```

*Caption: the data path from a file to a model output. Each arrow is a place where shape, dtype or axis order can go wrong, so print and check at every step.*

The axis-order trap, drawn for our T2W volume:

```text
 SimpleITK image   GetSize()  -> (x=64, y=64, z=16)
        │
        ▼ sitk.GetArrayFromImage
 NumPy array       .shape     -> (z=16, y=64, x=64)   <- what our code indexes as (D, H, W)
        ▲
        │ np.transpose(vol, (2, 1, 0))
 NiBabel array     .shape     -> (x=64, y=64, z=16)
```

## 8. Common misconceptions

| Misconception | Reality |
|---|---|
| "`shape` tells me the image size in mm." | `shape` counts voxels. Physical size = shape × spacing, so always check the spacing. |
| "All libraries order axes the same way." | SimpleITK arrays are (z, y, x); NiBabel arrays are (x, y, z). Mixing them up rotates or transposes your images silently. |
| "MRI intensity 500 means the same thing in every scan." | T2W intensities are in arbitrary units and vary by scanner and patient. ADC values are quantitative (physical units), which is why they are compared across patients. |
| "If the code runs without errors, it is correct." | Shape bugs often *broadcast* silently. Print shapes and look at pictures. |
| "A GPU is required." | Everything in this module runs on a CPU. GPUs speed up training of larger models. |
| "`torch.from_numpy` copies the data." | It shares memory with the array: changing one changes the other. Use `.clone()` when you need an independent copy. |

## 9. Hands-on exercise

Complete **B1–B5** in [HANDS_ON_EXERCISES.md](HANDS_ON_EXERCISES.md): load a NumPy case, read the metadata CSV, display slices, identify dimensions in all three libraries, and plot intensity histograms.

**In-module activity (20 minutes):** For three synthetic patients with a lesion, print:
(a) the slice indices that contain the lesion,
(b) the lesion volume in mL (voxel count × voxel volume),
(c) the mean ADC inside the lesion versus inside the rest of the gland (`gland_mask` and not `lesion_mask`).
Compare the lesion volume with the `lesion_size_mm` column in `metadata.csv`. Are they consistent with a roughly spherical lesion of that diameter? Why might they differ? (Hint: 3 mm thick slices.)

## 10. Knowledge check

1. A SimpleITK image reports `GetSize() == (384, 384, 24)`. What will `GetArrayFromImage(img).shape` be, and which axis indexes slices?
2. Why does a single 2D slice need *two* `unsqueeze(0)` calls before going into `nn.Conv2d`?
3. Why do we pick a display window from percentiles instead of the min and max?

Full set: [Knowledge checks → Module 04](KNOWLEDGE_CHECKS.md#module-04)

## 11. Further reading

| Resource | What to learn from it |
|---|---|
| [Python tutorial (official)](https://docs.python.org/3/tutorial/) | Sections 3–5 and 9: data types, control flow, functions, classes. |
| [venv documentation](https://docs.python.org/3/library/venv.html) and [uv docs](https://docs.astral.sh/uv/) | What a virtual environment is and how to create one. |
| [NumPy: the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html) | Arrays, shape, indexing, axis reductions, boolean masks. |
| [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html) | Reading CSVs, selecting, filtering, `groupby`. |
| [Matplotlib quick start](https://matplotlib.org/stable/users/explain/quick_start.html) | Figures, axes, `imshow`, saving figures. |
| [SimpleITK Notebooks](https://simpleitk.org/SimpleITK-Notebooks/) and [SimpleITK docs](https://simpleitk.readthedocs.io/en/master/) | Medical image geometry: spacing, origin, direction, resampling. |
| [NiBabel getting started](https://nipy.org/nibabel/gettingstarted.html) | Loading NIfTI files, the affine, header zooms. |
| [pydicom documentation](https://pydicom.github.io/pydicom/stable/) | Reading DICOM files and their metadata tags (needed later). |
| [PyTorch: Learn the Basics](https://docs.pytorch.org/tutorials/beginner/basics/intro.html), especially [Tensors](https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html) and [Build the Neural Network](https://docs.pytorch.org/tutorials/beginner/basics/buildmodel_tutorial.html) | Tensors, devices, `nn.Module`, the forward pass. |
| [PyTorch install selector](https://pytorch.org/get-started/locally/) | The correct install command for your OS and GPU. |

## 12. Completion criteria

You have completed this module when you can:

- [ ] Create a virtual environment, install the package with extras, and run `pytest` successfully.
- [ ] Generate the synthetic dataset and load a case with NumPy, SimpleITK and NiBabel.
- [ ] State the axis order returned by each library, and convert between them.
- [ ] Compute a region's mean intensity with a boolean mask, and a region's volume in mL from voxel counts and spacing.
- [ ] Display a slice with a sensible window and a mask overlay.
- [ ] Convert a slice and a volume to tensors of shape `(N, C, H, W)` and `(N, C, D, H, W)`.
- [ ] Run a forward pass through a small `nn.Module` and explain the output shape.
- [ ] Complete exercises B1–B5 and answer the Module 04 knowledge checks.

---

← Previous: [Module 03 — MRI Fundamentals](MODULE_03_MRI_FUNDAMENTALS.md) | [Roadmap](LEARNING_ROADMAP.md) | Next: [Module 05 — Machine Learning](MODULE_05_MACHINE_LEARNING.md) →
