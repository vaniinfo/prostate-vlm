"""Starter code for beginner exercises B1-B5 (B6 is a written exercise).

Instructions: docs/onboarding/HANDS_ON_EXERCISES.md

1. Generate the synthetic data once (from the repository root):

       python docs/onboarding/exercises/synthetic_prostate.py \
           --out data/synthetic_onboarding --nifti --mha

2. Replace each ``raise NotImplementedError`` below with your code.
3. Run:  python docs/onboarding/exercises/beginner.py
   Unfinished exercises are reported as TODO; finished ones print their results.

Figures go to ``--out`` (default ``outputs/onboarding``), which Git ignores.
Everything here uses SYNTHETIC toy data, never real patient data.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save figures to files; remove this line to see windows instead
import matplotlib.pyplot as plt  # noqa: E402, F401  (you will need plt)
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402, F401  (you will need pd)
from synthetic_prostate import load_case  # noqa: E402, F401  (helper you may use)


def b1_load_case(data_dir: Path, patient_id: str = "SYN-0000") -> dict[str, np.ndarray]:
    """B1: load ``<data_dir>/volumes/<patient_id>.npz`` and describe every array.

    For each array print: name, shape, dtype, min and max.
    Hint: ``np.load(path)`` returns an object with ``.files``; or use ``load_case``.
    Return the arrays as a dict.
    """
    raise NotImplementedError("B1")


def b2_read_metadata(data_dir: Path) -> pd.DataFrame:
    """B2: read ``metadata.csv`` with pandas and summarise the cohort.

    Print: number of patients; number and percentage with ``lesion_present == 1``;
    number with ``cspca == 1``; patients per ``center``; and the mean ``psa_ng_ml``,
    ``psa_density`` and ``pirads`` for patients with and without a lesion.
    Hint: ``df["col"].value_counts()``, ``df.groupby("col")[[...]].mean()``.
    """
    raise NotImplementedError("B2")


def b3_display_slices(data_dir: Path, out_dir: Path) -> Path:
    """B3: for the first patient with a lesion, plot the slice with the largest lesion.

    Make one figure with three panels: T2W, ADC (with a colorbar) and T2W with the
    gland and lesion outlines (``plt.contour(mask, levels=[0.5])``). Use
    ``cmap="gray"``. Save it as ``out_dir / "b3_slices.png"`` and return the path.
    Hint: lesion voxels per slice = ``lesion_mask.sum(axis=(1, 2))``; then ``np.argmax``.
    """
    raise NotImplementedError("B3")


def b4_dimensions(data_dir: Path, patient_id: str = "SYN-0000") -> dict[str, float]:
    """B4: relate array shape to physical size.

    Print: array shape, voxel spacing (mm), physical extent of the volume in mm,
    the volume of one voxel in mm^3, and the gland volume in mL (1 mL = 1000 mm^3)
    computed from ``gland_mask``. Then, if the files exist, load
    ``nifti/<id>_t2w.nii.gz`` with NiBabel and ``mha/<id>_t2w.mha`` with SimpleITK
    and print their shapes. Explain (in a comment) why the axis order differs.
    Return {"gland_ml": ..., "voxel_mm3": ...}.
    """
    raise NotImplementedError("B4")


def b5_histograms(data_dir: Path, out_dir: Path) -> dict[str, float]:
    """B5: intensity histograms for the first patient with a lesion.

    Panel 1: histogram of ALL T2W voxels and of T2W voxels INSIDE the gland.
    Panel 2: ADC histograms for PZ (zone_mask == 1), TZ (zone_mask == 2) and lesion
    (exclude lesion voxels from PZ/TZ). Save ``out_dir / "b5_histograms.png"``.
    Return the mean ADC of each region, e.g. {"PZ": ..., "TZ": ..., "lesion": ...}.
    Hint: boolean masks select voxels: ``adc[lesion_mask.astype(bool)]``.
    """
    raise NotImplementedError("B5")


def main() -> None:
    parser = argparse.ArgumentParser(description="Beginner exercises B1-B5")
    parser.add_argument("--data", type=Path, default=Path("data/synthetic_onboarding"))
    parser.add_argument("--out", type=Path, default=Path("outputs/onboarding"))
    args = parser.parse_args()
    if not (args.data / "metadata.csv").is_file():
        raise SystemExit(
            f"No data at {args.data}. Run synthetic_prostate.py first (see docstring)."
        )

    steps = [
        ("B1", lambda: b1_load_case(args.data)),
        ("B2", lambda: b2_read_metadata(args.data)),
        ("B3", lambda: b3_display_slices(args.data, args.out)),
        ("B4", lambda: b4_dimensions(args.data)),
        ("B5", lambda: b5_histograms(args.data, args.out)),
    ]
    for name, step in steps:
        try:
            step()
            print(f"[{name}] done")
        except NotImplementedError:
            print(f"[{name}] TODO - not implemented yet")


if __name__ == "__main__":
    main()
