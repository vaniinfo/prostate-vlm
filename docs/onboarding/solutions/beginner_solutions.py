"""INSTRUCTOR-ONLY reference solutions for beginner exercises B1-B5.

Run from the repository root after generating the synthetic data:

    python docs/onboarding/exercises/synthetic_prostate.py \
        --out data/synthetic_onboarding --nifti --mha
    python docs/onboarding/solutions/beginner_solutions.py --data data/synthetic_onboarding

Figures are written to ``--out`` (default ``outputs/onboarding``, git-ignored).
B6 is a written exercise; its model answer is in EXERCISE_SOLUTIONS.md.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files instead of opening windows
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exercises"))
from synthetic_prostate import load_case  # noqa: E402


# --------------------------------------------------------------------------- B1
def b1_load_case(data_dir: Path, patient_id: str = "SYN-0000") -> dict[str, np.ndarray]:
    """Load one .npz case and describe every array in it."""
    case = load_case(data_dir / "volumes" / f"{patient_id}.npz")
    print(f"[B1] {patient_id}: arrays = {sorted(case)}")
    for name, arr in case.items():
        print(
            f"[B1]   {name:12s} shape={arr.shape!s:14s} dtype={arr.dtype!s:8s} "
            f"min={arr.min():9.2f} max={arr.max():9.2f}"
        )
    return case


# --------------------------------------------------------------------------- B2
def b2_read_metadata(data_dir: Path) -> pd.DataFrame:
    """Read metadata.csv and summarise the cohort."""
    df = pd.read_csv(data_dir / "metadata.csv")
    print(f"[B2] {len(df)} patients, {df['patient_id'].nunique()} unique IDs")
    n_pos, frac = df["lesion_present"].sum(), df["lesion_present"].mean()
    print(f"[B2] lesion_present: {n_pos} positive ({frac:.0%})")
    print(f"[B2] csPCa (ISUP>=2): {df['cspca'].sum()} positive ({df['cspca'].mean():.0%})")
    print("[B2] patients per center:", df["center"].value_counts().sort_index().to_dict())
    means = df.groupby("lesion_present")[["psa_ng_ml", "psa_density", "pirads"]].mean().round(2)
    print("[B2] mean values by lesion_present:\n" + means.to_string())
    return df


# --------------------------------------------------------------------------- B3
def b3_display_slices(data_dir: Path, out_dir: Path) -> Path:
    """Show T2W, ADC and a lesion-mask overlay for the slice with the largest lesion."""
    df = pd.read_csv(data_dir / "metadata.csv")
    pid = df.loc[df["lesion_present"] == 1, "patient_id"].iloc[0]
    case = load_case(data_dir / "volumes" / f"{pid}.npz")
    k = int(np.argmax(case["lesion_mask"].sum(axis=(1, 2))))  # slice with most lesion voxels

    fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))
    axes[0].imshow(case["t2w"][k], cmap="gray")
    axes[0].set_title(f"T2W, slice {k}")
    im = axes[1].imshow(case["adc"][k], cmap="gray")
    axes[1].set_title("ADC (10^-6 mm^2/s)")
    fig.colorbar(im, ax=axes[1], fraction=0.046)
    axes[2].imshow(case["t2w"][k], cmap="gray")
    axes[2].contour(case["gland_mask"][k], levels=[0.5], colors="yellow", linewidths=1)
    axes[2].contour(case["lesion_mask"][k], levels=[0.5], colors="red", linewidths=1.5)
    axes[2].set_title("T2W + gland (yellow) + lesion (red)")
    for ax in axes:
        ax.axis("off")
    fig.suptitle(f"{pid} (SYNTHETIC)")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "b3_slices.png"
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print(f"[B3] {pid}: lesion is largest on slice {k}; figure -> {path}")
    return path


# --------------------------------------------------------------------------- B4
def b4_dimensions(data_dir: Path, patient_id: str = "SYN-0000") -> dict[str, float]:
    """Array shape vs physical size, and axis order in NIfTI / MHA files."""
    case = load_case(data_dir / "volumes" / f"{patient_id}.npz")
    shape = case["t2w"].shape
    spacing = tuple(float(s) for s in case["spacing"])  # (z, y, x) mm
    extent = tuple(n * s for n, s in zip(shape, spacing, strict=True))
    voxel_mm3 = float(np.prod(spacing))
    gland_ml = float(case["gland_mask"].sum()) * voxel_mm3 / 1000.0
    print(f"[B4] array shape (D, H, W)       = {shape}")
    print(f"[B4] spacing (z, y, x) in mm     = {spacing}")
    print(f"[B4] physical extent (mm)        = {extent}")
    print(f"[B4] voxel volume                = {voxel_mm3:.1f} mm^3")
    print(f"[B4] gland volume from mask      = {gland_ml:.1f} mL")

    nifti = data_dir / "nifti" / f"{patient_id}_t2w.nii.gz"
    if nifti.is_file():
        import nibabel as nib

        img = nib.load(nifti)
        print(f"[B4] NIfTI shape (x, y, z)       = {img.shape}, zooms = {img.header.get_zooms()}")
    mha = data_dir / "mha" / f"{patient_id}_t2w.mha"
    if mha.is_file():
        import SimpleITK as sitk

        img = sitk.ReadImage(str(mha))
        arr = sitk.GetArrayFromImage(img)
        print(f"[B4] SimpleITK GetSize() (x,y,z) = {img.GetSize()}, spacing = {img.GetSpacing()}")
        print(f"[B4] SimpleITK array (z, y, x)   = {arr.shape}")
    return {"gland_ml": gland_ml, "voxel_mm3": voxel_mm3}


# --------------------------------------------------------------------------- B5
def b5_histograms(data_dir: Path, out_dir: Path) -> dict[str, float]:
    """Intensity histograms: whole volume vs gland (T2W), and ADC per region."""
    df = pd.read_csv(data_dir / "metadata.csv")
    pid = df.loc[df["lesion_present"] == 1, "patient_id"].iloc[0]
    case = load_case(data_dir / "volumes" / f"{pid}.npz")
    t2, adc = case["t2w"], case["adc"]
    gland = case["gland_mask"].astype(bool)
    lesion = case["lesion_mask"].astype(bool)
    pz = (case["zone_mask"] == 1) & ~lesion
    tz = (case["zone_mask"] == 2) & ~lesion

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    axes[0].hist(t2.ravel(), bins=80, alpha=0.6, label="whole volume")
    axes[0].hist(t2[gland], bins=80, alpha=0.6, label="inside gland")
    axes[0].set_xlabel("T2W intensity (arbitrary units)")
    axes[0].set_ylabel("voxel count")
    axes[0].legend()
    means = {}
    for name, region in (("PZ", pz), ("TZ", tz), ("lesion", lesion)):
        axes[1].hist(adc[region], bins=40, alpha=0.6, density=True, label=name)
        means[name] = float(adc[region].mean())
    axes[1].set_xlabel("ADC (10^-6 mm^2/s)")
    axes[1].set_ylabel("density")
    axes[1].legend()
    fig.suptitle(f"{pid} (SYNTHETIC)")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "b5_histograms.png"
    fig.savefig(path, dpi=100, bbox_inches="tight")
    plt.close(fig)
    print(f"[B5] {pid} mean ADC: " + ", ".join(f"{k}={v:.0f}" for k, v in means.items()))
    print(f"[B5] figure -> {path}")
    return means


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data/synthetic_onboarding"))
    parser.add_argument("--out", type=Path, default=Path("outputs/onboarding"))
    args = parser.parse_args()
    b1_load_case(args.data)
    b2_read_metadata(args.data)
    b3_display_slices(args.data, args.out)
    b4_dimensions(args.data)
    b5_histograms(args.data, args.out)


if __name__ == "__main__":
    main()
