"""Synthetic prostate-MRI-like "phantom" data for onboarding exercises.

THIS IS NOT REAL MEDICAL DATA. It is a deliberately simplified toy that mimics
a few *qualitative* properties of biparametric prostate MRI so that students
can practise the full workflow (loading volumes, plotting slices, splitting by
patient, training small models, building image-text pairs) before they have
been granted access to real datasets such as PI-CAI.

What it imitates (qualitatively, not quantitatively):

* A 3D volume stored as (slices, rows, columns) = (D, H, W), with anisotropic
  voxels (thick slices, fine in-plane resolution), like axial T2W prostate MRI.
* An ellipsoidal "gland" with an outer posterior "peripheral zone" (PZ), which
  is bright on T2W, and an inner "transition zone" (TZ), which is darker.
* Optional "lesions" that are dark on T2W *and* dark on the ADC map
  (restricted diffusion), which is the core visual pattern students learn in
  Module 3.
* ADC values in units of 10^-6 mm^2/s, in a plausible order
  (lesion < TZ < PZ < fluid). Exact values are made up.
* Patient-level metadata (age, PSA, volume, PSA density, PI-RADS-like score,
  ISUP-like grade, scanner "center") and a templated, report-like sentence.

What it does NOT imitate: real anatomy, real MRI physics, real noise
(Rician), bias fields, motion, real radiology language, or real disease
prevalence. Never draw medical conclusions from it.

Usage (from the repository root):

    python docs/onboarding/exercises/synthetic_prostate.py --out data/synthetic_onboarding

This writes (all paths are git-ignored by the repository's .gitignore):

    data/synthetic_onboarding/
        metadata.csv            one row per patient
        reports.csv             one templated report per patient
        volumes/SYN-0000.npz    arrays: t2w, adc, gland_mask, lesion_mask, spacing

Only NumPy is required. If NiBabel / SimpleITK are installed, ``--nifti`` and
``--mha`` additionally export T2W volumes in those medical formats so
students can practise loading them.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# Voxel spacing in millimetres, ordered like the array axes: (slice, row, col).
SPACING_MM: tuple[float, float, float] = (3.0, 1.0, 1.0)
SHAPE: tuple[int, int, int] = (16, 64, 64)  # (D, H, W)

# Made-up but correctly *ordered* ADC values (10^-6 mm^2/s).
ADC_BACKGROUND = 1000.0
ADC_FLUID = 2600.0
ADC_PZ = 1600.0
ADC_TZ = 1150.0
ADC_LESION = 750.0

# Made-up T2W signal intensities (arbitrary units, like real MRI).
T2_BACKGROUND = 300.0
T2_FLUID = 900.0
T2_PZ = 700.0
T2_TZ = 400.0
T2_LESION = 220.0

SIDES = ("left", "right")
LEVELS = ("base", "mid-gland", "apex")


@dataclass
class SyntheticCase:
    """One synthetic patient: a biparametric 'study' plus metadata."""

    patient_id: str
    t2w: np.ndarray  # (D, H, W) float32
    adc: np.ndarray  # (D, H, W) float32
    gland_mask: np.ndarray  # (D, H, W) uint8, 1 = gland
    zone_mask: np.ndarray  # (D, H, W) uint8, 0 = outside, 1 = PZ, 2 = TZ
    lesion_mask: np.ndarray  # (D, H, W) uint8, 1 = lesion
    spacing: tuple[float, float, float] = SPACING_MM
    meta: dict[str, object] = field(default_factory=dict)
    report: str = ""


def _grid(shape: tuple[int, int, int]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Physical coordinates (mm) of every voxel centre, centred on the volume."""
    d, h, w = shape
    z = (np.arange(d) - (d - 1) / 2) * SPACING_MM[0]
    y = (np.arange(h) - (h - 1) / 2) * SPACING_MM[1]
    x = (np.arange(w) - (w - 1) / 2) * SPACING_MM[2]
    return np.meshgrid(z, y, x, indexing="ij")


def _ellipsoid(zz, yy, xx, centre, radii) -> np.ndarray:
    cz, cy, cx = centre
    rz, ry, rx = radii
    return ((zz - cz) / rz) ** 2 + ((yy - cy) / ry) ** 2 + ((xx - cx) / rx) ** 2 <= 1.0


def _smooth_noise(rng: np.random.Generator, shape, sigma: float) -> np.ndarray:
    """Cheap spatially correlated noise (box blur of white noise)."""
    noise = rng.normal(0.0, sigma, size=shape)
    for axis in (1, 2):
        noise = (noise + np.roll(noise, 1, axis=axis) + np.roll(noise, -1, axis=axis)) / 3.0
    return noise


def make_case(
    patient_index: int,
    rng: np.random.Generator,
    has_lesion: bool | None = None,
    lesion_prevalence: float = 0.3,
) -> SyntheticCase:
    """Generate one synthetic case.

    Args:
        patient_index: Integer used to build the pseudonymous ID ``SYN-0000``.
        rng: NumPy random generator (pass a seeded one for reproducibility).
        has_lesion: Force a lesion on/off; ``None`` samples with
            ``lesion_prevalence``.
        lesion_prevalence: Probability of a lesion when ``has_lesion`` is None.
            The default (30%) is chosen to make classes imbalanced, as in real
            screening-like cohorts; it is not a real prevalence estimate.
    """
    if has_lesion is None:
        has_lesion = bool(rng.random() < lesion_prevalence)

    zz, yy, xx = _grid(SHAPE)

    # Gland size varies between patients (this drives 'prostate volume').
    scale = rng.uniform(0.8, 1.25)
    radii = (18.0 * scale, 16.0 * scale, 22.0 * scale)  # (z, y, x) in mm
    centre = (0.0, rng.uniform(-2, 2), rng.uniform(-2, 2))
    gland = _ellipsoid(zz, yy, xx, centre, radii)

    # Transition zone: smaller ellipsoid shifted anteriorly (negative y = anterior here).
    tz_radii = (radii[0] * 0.75, radii[1] * 0.55, radii[2] * 0.6)
    tz_centre = (centre[0], centre[1] - radii[1] * 0.25, centre[2])
    tz = _ellipsoid(zz, yy, xx, tz_centre, tz_radii) & gland
    pz = gland & ~tz

    # A small fluid-filled "bladder" above the gland, partly in the top slices.
    bladder = _ellipsoid(zz, yy, xx, (radii[0] + 8.0, centre[1] - 6.0, centre[2]), (12, 14, 18))

    zone = np.zeros(SHAPE, dtype=np.uint8)
    zone[pz] = 1
    zone[tz] = 2

    lesion = np.zeros(SHAPE, dtype=bool)
    lesion_zone: str | None = None
    lesion_side: str | None = None
    lesion_level: str | None = None
    lesion_size_mm = 0.0
    if has_lesion:
        lesion_zone = "PZ" if rng.random() < 0.7 else "TZ"  # most cancers arise in the PZ
        candidates = np.argwhere(pz if lesion_zone == "PZ" else tz)
        cz, cy, cx = candidates[rng.integers(len(candidates))]
        lesion_size_mm = float(rng.uniform(6.0, 16.0))
        r = lesion_size_mm / 2
        lc = (zz[cz, cy, cx], yy[cz, cy, cx], xx[cz, cy, cx])
        lesion = _ellipsoid(zz, yy, xx, lc, (max(r, SPACING_MM[0]), r, r)) & gland
        # Image left/right convention is a simplification here.
        lesion_side = "left" if xx[cz, cy, cx] > 0 else "right"
        third = (cz + 0.5) / SHAPE[0]
        lesion_level = LEVELS[0] if third > 0.66 else LEVELS[2] if third < 0.33 else LEVELS[1]

    # --- T2-weighted image ---
    t2 = np.full(SHAPE, T2_BACKGROUND, dtype=np.float64)
    t2[bladder] = T2_FLUID
    t2[pz] = T2_PZ
    t2[tz] = T2_TZ
    t2[lesion] = T2_LESION
    t2 *= rng.uniform(0.85, 1.15)  # scanner-dependent global intensity, no physical unit
    t2 += _smooth_noise(rng, SHAPE, 40.0)

    # --- ADC map (quantitative, so no random global scaling) ---
    adc = np.full(SHAPE, ADC_BACKGROUND, dtype=np.float64)
    adc[bladder] = ADC_FLUID
    adc[pz] = ADC_PZ
    adc[tz] = ADC_TZ
    adc[lesion] = ADC_LESION
    adc += _smooth_noise(rng, SHAPE, 90.0)

    # --- Metadata (loosely correlated with the lesion, as in real cohorts) ---
    voxel_ml = float(np.prod(SPACING_MM)) / 1000.0
    volume_ml = round(float(gland.sum()) * voxel_ml, 1)
    psa = float(rng.lognormal(mean=np.log(9.0 if has_lesion else 5.5), sigma=0.45))
    if has_lesion:
        pirads = int(rng.choice([3, 4, 5], p=[0.2, 0.45, 0.35]))
        isup = int(rng.choice([1, 2, 3, 4, 5], p=[0.15, 0.4, 0.25, 0.12, 0.08]))
    else:
        pirads = int(rng.choice([1, 2, 3], p=[0.25, 0.6, 0.15]))
        isup = 0  # 0 = no cancer found (in this toy)
    meta: dict[str, object] = {
        "patient_id": f"SYN-{patient_index:04d}",
        "center": str(rng.choice(["A", "B", "C"])),
        "age": int(rng.integers(50, 80)),
        "psa_ng_ml": round(psa, 2),
        "prostate_volume_ml": volume_ml,
        "psa_density": round(psa / max(volume_ml, 1e-6), 3),
        "pirads": pirads,
        "isup": isup,
        "cspca": int(isup >= 2),  # clinically significant = ISUP >= 2 (Module 2)
        "lesion_present": int(has_lesion),
        "lesion_zone": lesion_zone or "",
        "lesion_side": lesion_side or "",
        "lesion_level": lesion_level or "",
        "lesion_size_mm": round(lesion_size_mm, 1),
    }

    case = SyntheticCase(
        patient_id=str(meta["patient_id"]),
        t2w=t2.astype(np.float32),
        adc=adc.astype(np.float32),
        gland_mask=gland.astype(np.uint8),
        zone_mask=zone,
        lesion_mask=lesion.astype(np.uint8),
        meta=meta,
    )
    case.report = make_report(meta, rng)
    return case


def make_report(meta: dict[str, object], rng: np.random.Generator) -> str:
    """A templated, report-*like* sentence. Real reports are far more varied."""
    vol = meta["prostate_volume_ml"]
    opener = rng.choice(
        [
            "Biparametric prostate MRI.",
            "MRI of the prostate (T2W and DWI).",
            "Prostate MRI, biparametric protocol.",
        ]
    )
    size = f"Prostate volume {vol} mL."
    if meta["lesion_present"]:
        zone_word = {"PZ": "peripheral zone", "TZ": "transition zone"}[str(meta["lesion_zone"])]
        adc_word = rng.choice(["markedly hypointense on ADC", "with restricted diffusion"])
        t2_word = rng.choice(["hypointense on T2W", "low T2 signal"])
        finding = (
            f"{meta['lesion_size_mm']:.0f} mm focal lesion in the {meta['lesion_side']} "
            f"{meta['lesion_level']} {zone_word}, {t2_word}, {adc_word}."
        )
    else:
        finding = str(
            rng.choice(
                [
                    "No focal lesion with restricted diffusion.",
                    "No suspicious focal abnormality identified.",
                    "Peripheral zone shows homogeneous signal without focal lesion.",
                ]
            )
        )
    return f"{opener} {size} {finding} PI-RADS {meta['pirads']}."


def make_dataset(
    n_patients: int = 60, seed: int = 0, prevalence: float = 0.3
) -> list[SyntheticCase]:
    """Generate ``n_patients`` cases reproducibly from ``seed``."""
    rng = np.random.default_rng(seed)
    return [make_case(i, rng, lesion_prevalence=prevalence) for i in range(n_patients)]


def slice_table(cases: list[SyntheticCase]) -> list[dict[str, object]]:
    """One row per axial slice. Note that slices of one patient are *not* independent."""
    rows = []
    for case in cases:
        for k in range(case.t2w.shape[0]):
            rows.append(
                {
                    "patient_id": case.patient_id,
                    "slice_index": k,
                    "slice_has_lesion": int(case.lesion_mask[k].any()),
                    "slice_has_gland": int(case.gland_mask[k].any()),
                }
            )
    return rows


def save_dataset(
    cases: list[SyntheticCase], out_dir: str | Path, nifti: bool = False, mha: bool = False
) -> Path:
    """Write metadata.csv, reports.csv and one .npz per patient (optionally NIfTI/MHA)."""
    out = Path(out_dir)
    (out / "volumes").mkdir(parents=True, exist_ok=True)

    with (out / "metadata.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(cases[0].meta))
        writer.writeheader()
        for case in cases:
            writer.writerow(case.meta)

    with (out / "reports.csv").open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(["patient_id", "report"])
        for case in cases:
            writer.writerow([case.patient_id, case.report])

    for case in cases:
        np.savez_compressed(
            out / "volumes" / f"{case.patient_id}.npz",
            t2w=case.t2w,
            adc=case.adc,
            gland_mask=case.gland_mask,
            zone_mask=case.zone_mask,
            lesion_mask=case.lesion_mask,
            spacing=np.asarray(case.spacing, dtype=np.float32),
        )

    if nifti:
        import nibabel as nib

        (out / "nifti").mkdir(exist_ok=True)
        for case in cases:
            # NIfTI convention is (x, y, z); our arrays are (z, y, x), so transpose.
            data = np.transpose(case.t2w, (2, 1, 0))
            affine = np.diag([case.spacing[2], case.spacing[1], case.spacing[0], 1.0])
            nib.save(nib.Nifti1Image(data, affine), out / "nifti" / f"{case.patient_id}_t2w.nii.gz")

    if mha:
        import SimpleITK as sitk

        (out / "mha").mkdir(exist_ok=True)
        for case in cases:
            # SimpleITK takes a (z, y, x) array and stores spacing as (x, y, z).
            img = sitk.GetImageFromArray(case.t2w)
            img.SetSpacing((case.spacing[2], case.spacing[1], case.spacing[0]))
            sitk.WriteImage(img, str(out / "mha" / f"{case.patient_id}_t2w.mha"))
    return out


def load_case(path: str | Path) -> dict[str, np.ndarray]:
    """Load one saved ``.npz`` case into a plain dict of arrays."""
    with np.load(path) as data:
        return {k: data[k] for k in data.files}


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate synthetic onboarding data.")
    parser.add_argument("--out", type=Path, default=Path("data/synthetic_onboarding"))
    parser.add_argument("--n", type=int, default=60, help="number of synthetic patients")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--prevalence", type=float, default=0.3)
    parser.add_argument("--nifti", action="store_true", help="also write NIfTI (needs nibabel)")
    parser.add_argument("--mha", action="store_true", help="also write MHA (needs SimpleITK)")
    args = parser.parse_args()

    cases = make_dataset(args.n, args.seed, args.prevalence)
    out = save_dataset(cases, args.out, nifti=args.nifti, mha=args.mha)
    n_pos = sum(int(c.meta["lesion_present"]) for c in cases)
    print(f"Wrote {len(cases)} synthetic patients ({n_pos} with a lesion) to {out}")
    print("Reminder: this is synthetic toy data, not medical data.")


if __name__ == "__main__":
    main()
