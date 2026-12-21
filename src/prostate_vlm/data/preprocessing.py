"""MRI preprocessing: orientation, resampling, alignment checks, normalization.

Design (docs/PREPROCESSING.md):

* All spatial operations happen in **physical space** (SimpleITK resampling
  with identity transform). Resampling ADC/HBV onto the T2W grid puts voxels
  that share a *scanner coordinate* together; it does **not** correct patient
  motion between sequences or distortion of echo-planar DWI. That is what
  :func:`estimate_misalignment` measures.
* Continuous images use linear (or B-spline) interpolation; label masks use
  nearest neighbour (or label-Gaussian) so labels stay valid integers.
* ADC is kept twice: ``adc_raw`` in original quantitative units (PI-CAI:
  1e-6 mm^2/s) and a normalized channel for the model. Negative ADC values
  (vendor background fill, e.g. GE -1/-256) are set to 0 before resampling.
* Per-volume normalization (z-score / percentile) needs no fitting. Anything
  fitted across patients must be fitted on the **training split only**
  (:class:`IntensityStats`).
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field
from typing import Any

import numpy as np

from prostate_vlm.data.io import _sitk, from_array, to_array

logger = logging.getLogger(__name__)

CANONICAL_ORIENTATION = "LPS"


def reorient(image, orientation: str = CANONICAL_ORIENTATION):
    """Permute/flip axes so the index axes follow ``orientation`` (no interpolation)."""
    sitk = _sitk()
    return sitk.DICOMOrient(image, orientation)


def _interpolator(name: str):
    sitk = _sitk()
    return {
        "linear": sitk.sitkLinear,
        "bspline": sitk.sitkBSpline,
        "nearest": sitk.sitkNearestNeighbor,
        "label_gaussian": sitk.sitkLabelGaussian,
    }[name]


def resample_to_reference(image, reference, interpolation: str = "linear", default: float = 0.0):
    """Resample ``image`` onto the voxel grid of ``reference`` (physical-space
    identity transform). Voxels outside the source field of view get ``default``."""
    sitk = _sitk()
    return sitk.Resample(
        image,
        reference,
        sitk.Transform(),
        _interpolator(interpolation),
        default,
        image.GetPixelID(),
    )


def make_reference_grid(image, spacing_xyz: Iterable[float], size_xyz: Iterable[int] | None = None):
    """Grid with ``image``'s direction, new spacing, and either the same physical
    extent (``size_xyz=None``) or a fixed size centred on the image centre."""
    sitk = _sitk()
    spacing = np.asarray(list(spacing_xyz), float)
    old_size = np.asarray(image.GetSize(), float)
    old_spacing = np.asarray(image.GetSpacing(), float)
    if size_xyz is None:
        size = np.maximum(1, np.round(old_size * old_spacing / spacing)).astype(int)
    else:
        size = np.asarray(list(size_xyz), int)
    centre_idx = (old_size - 1) / 2.0
    centre = np.asarray(image.TransformContinuousIndexToPhysicalPoint(centre_idx.tolist()))
    direction = np.asarray(image.GetDirection(), float).reshape(3, 3)
    origin = centre - direction @ (spacing * (size - 1) / 2.0)
    ref = sitk.Image([int(s) for s in size], sitk.sitkUInt8)
    ref.SetSpacing(spacing.tolist())
    ref.SetDirection(direction.ravel().tolist())
    ref.SetOrigin(origin.tolist())
    return ref


def crop_grid_around(reference, centre_mm, size_xyz):
    """Grid of ``size_xyz`` voxels (reference spacing/direction) centred on a
    physical point, e.g. a lesion centroid or gland centre."""
    sitk = _sitk()
    spacing = np.asarray(reference.GetSpacing(), float)
    size = np.asarray(list(size_xyz), int)
    direction = np.asarray(reference.GetDirection(), float).reshape(3, 3)
    origin = np.asarray(centre_mm, float) - direction @ (spacing * (size - 1) / 2.0)
    ref = sitk.Image([int(s) for s in size], sitk.sitkUInt8)
    ref.SetSpacing(spacing.tolist())
    ref.SetDirection(direction.ravel().tolist())
    ref.SetOrigin(origin.tolist())
    return ref


def mask_centre_mm(mask_image) -> list[float] | None:
    """Physical centre of the non-zero voxels of a mask (``None`` if empty)."""
    arr = to_array(mask_image)
    idx = np.argwhere(arr > 0)
    if idx.size == 0:
        return None
    c = idx.mean(axis=0)
    return list(mask_image.TransformContinuousIndexToPhysicalPoint([c[2], c[1], c[0]]))


# --------------------------------------------------------------------------- normalization


def zscore(arr: np.ndarray, mask: np.ndarray | None = None, eps: float = 1e-6) -> np.ndarray:
    """Per-volume z-score (statistics from ``mask`` voxels if given)."""
    vals = arr[mask > 0] if mask is not None and mask.any() else arr
    return ((arr - vals.mean()) / (vals.std() + eps)).astype(np.float32)


def percentile_scale(
    arr: np.ndarray, low: float = 0.5, high: float = 99.5, mask: np.ndarray | None = None
) -> np.ndarray:
    """Per-volume robust scaling to [0, 1] between two percentiles."""
    vals = arr[mask > 0] if mask is not None and mask.any() else arr
    lo, hi = np.percentile(vals, [low, high])
    return np.clip((arr - lo) / max(hi - lo, 1e-6), 0.0, 1.0).astype(np.float32)


def fixed_range_scale(arr: np.ndarray, vmin: float, vmax: float) -> np.ndarray:
    """Scale a quantitative map with fixed physical limits (no data fitting)."""
    return np.clip((arr - vmin) / (vmax - vmin), 0.0, 1.0).astype(np.float32)


@dataclass
class NormalizationConfig:
    """Per-sequence normalization. ``method``: zscore | percentile | fixed_range | none."""

    T2W: dict[str, Any] = field(
        default_factory=lambda: {"method": "percentile", "low": 0.5, "high": 99.5}
    )
    HBV: dict[str, Any] = field(
        default_factory=lambda: {"method": "percentile", "low": 0.5, "high": 99.5}
    )
    # PI-CAI ADC values are in 1e-6 mm^2/s; 0-3000 covers tissue to free water.
    ADC: dict[str, Any] = field(
        default_factory=lambda: {"method": "fixed_range", "vmin": 0.0, "vmax": 3000.0}
    )

    def for_sequence(self, seq: str) -> dict[str, Any]:
        return getattr(self, seq, {"method": "zscore"})


def normalize(arr: np.ndarray, spec: dict[str, Any]) -> np.ndarray:
    method = spec.get("method", "zscore")
    if method == "zscore":
        return zscore(arr)
    if method == "percentile":
        return percentile_scale(arr, spec.get("low", 0.5), spec.get("high", 99.5))
    if method == "fixed_range":
        return fixed_range_scale(arr, spec["vmin"], spec["vmax"])
    if method == "none":
        return arr.astype(np.float32)
    raise ValueError(f"unknown normalization method {method!r}")


@dataclass
class IntensityStats:
    """Dataset-level intensity statistics. Must be fitted on training exams only;
    ``fitted_on`` records which exam keys were used so leakage checks can verify it."""

    mean: dict[str, float]
    std: dict[str, float]
    fitted_on: list[str]

    @classmethod
    def fit(cls, volumes: dict[str, list[np.ndarray]], exam_keys: list[str]) -> IntensityStats:
        mean, std = {}, {}
        for seq, arrays in volumes.items():
            vals = np.concatenate([a.ravel() for a in arrays])
            mean[seq], std[seq] = float(vals.mean()), float(vals.std())
        return cls(mean, std, sorted(exam_keys))

    def apply(self, seq: str, arr: np.ndarray) -> np.ndarray:
        return ((arr - self.mean[seq]) / (self.std[seq] + 1e-6)).astype(np.float32)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


# --------------------------------------------------------------------------- alignment


@dataclass
class AlignmentResult:
    moving: str
    fixed: str
    fov_overlap: float  # fraction of fixed-grid voxels covered by the moving image
    translation_mm: list[float] | None = None  # rigid registration estimate
    rotation_deg: float | None = None
    shift_mm: float | None = None  # |translation|
    metric_before: float | None = None
    metric_after: float | None = None
    reliable: bool | None = None  # False: estimate should not be trusted
    note: str = ""


def fov_overlap(moving, fixed) -> float:
    """Fraction of ``fixed`` voxels whose physical position lies inside ``moving``'s
    field of view (header geometry only)."""
    sitk = _sitk()
    ones = sitk.Image(moving.GetSize(), sitk.sitkUInt8) + 1
    ones.CopyInformation(moving)
    covered = resample_to_reference(ones, fixed, "nearest", 0)
    return float(to_array(covered).mean())


def estimate_misalignment(
    fixed,
    moving,
    region_mask=None,
    fixed_name: str = "T2W",
    moving_name: str = "ADC",
    max_iterations: int = 200,
    seed: int = 0,
    max_plausible_mm: float = 15.0,
    min_relative_gain: float = 0.01,
) -> AlignmentResult:
    """Quantify residual misalignment after header-based (physical-space) mapping.

    Estimates a **translation** (no rotation: sequences of one session rarely
    rotate, and rotation made the estimate unstable on low-SNR high-b images)
    by maximising Mattes mutual information inside ``region_mask`` (e.g. a
    dilated gland mask on the fixed grid). The shift is a *diagnostic*; it is
    reported, not applied.

    ``reliable`` is False when the metric got worse by more than
    ``min_relative_gain`` (relative) or the shift exceeds ``max_plausible_mm``:
    such values mean the optimiser failed, not that the patient moved that far.

    Measured noise floor (Phase 2, docs/PREPROCESSING.md): on HBV vs ADC, which
    share one acquisition and are aligned by construction, the estimate has a
    median of ~1-2 mm and a tail to ~5-10 mm. Use it to screen for gross
    misregistration, not to measure small motion.
    """
    sitk = _sitk()
    f = sitk.Cast(fixed, sitk.sitkFloat32)
    m = sitk.Cast(moving, sitk.sitkFloat32)
    result = AlignmentResult(moving_name, fixed_name, fov_overlap(moving, fixed))

    reg = sitk.ImageRegistrationMethod()
    reg.SetMetricAsMattesMutualInformation(numberOfHistogramBins=32)
    reg.SetMetricSamplingStrategy(reg.RANDOM)
    reg.SetMetricSamplingPercentage(0.5, seed)
    if region_mask is not None:
        reg.SetMetricFixedMask(sitk.Cast(region_mask > 0, sitk.sitkUInt8))
    reg.SetInterpolator(sitk.sitkLinear)
    reg.SetOptimizerAsRegularStepGradientDescent(
        learningRate=2.0,
        minStep=0.01,
        numberOfIterations=max_iterations,
        relaxationFactor=0.5,
    )
    reg.SetOptimizerScalesFromPhysicalShift()
    reg.SetShrinkFactorsPerLevel([4, 2, 1])
    reg.SetSmoothingSigmasPerLevel([2.0, 1.0, 0.0])
    reg.SmoothingSigmasAreSpecifiedInPhysicalUnitsOn()
    reg.SetInitialTransform(sitk.TranslationTransform(3), inPlace=False)
    try:
        result.metric_before = float(reg.MetricEvaluate(f, m))
        out = reg.Execute(f, m)
        tr = out.GetNthTransform(0) if hasattr(out, "GetNthTransform") else out
        t = np.asarray(tr.GetParameters(), float)
        reg2 = sitk.ImageRegistrationMethod()  # metric at the solution, full resolution
        reg2.SetMetricAsMattesMutualInformation(numberOfHistogramBins=32)
        reg2.SetMetricSamplingStrategy(reg2.RANDOM)
        reg2.SetMetricSamplingPercentage(0.5, seed)
        if region_mask is not None:
            reg2.SetMetricFixedMask(sitk.Cast(region_mask > 0, sitk.sitkUInt8))
        reg2.SetInterpolator(sitk.sitkLinear)
        reg2.SetInitialTransform(sitk.TranslationTransform(3, t.tolist()))
        result.metric_after = float(reg2.MetricEvaluate(f, m))
        result.translation_mm = [round(float(x), 3) for x in t]
        result.rotation_deg = 0.0
        result.shift_mm = round(float(np.linalg.norm(t)), 3)
        gain = (result.metric_before - result.metric_after) / max(abs(result.metric_before), 1e-9)
        # Unreliable = the optimiser made the match worse, or moved implausibly far.
        # (No gain with a small shift means "already aligned", which is reliable.)
        result.reliable = bool(gain >= -min_relative_gain and result.shift_mm <= max_plausible_mm)
        result.note = (
            f"relative MI gain {gain:.3f}; " + reg.GetOptimizerStopConditionDescription()
        )[:160]
    except RuntimeError as exc:  # registration can fail on degenerate inputs
        result.reliable = False
        result.note = f"registration failed: {exc}"[:200]
    return result


def apply_rigid_correction(moving, fixed, translation_mm: list[float], interpolation="linear"):
    """Resample ``moving`` onto ``fixed`` after a translation (opt-in correction)."""
    sitk = _sitk()
    t = sitk.TranslationTransform(3, [float(x) for x in translation_mm])
    return sitk.Resample(moving, fixed, t, _interpolator(interpolation), 0.0, moving.GetPixelID())


# --------------------------------------------------------------------------- exam pipeline


@dataclass
class PreprocessConfig:
    """Parameters of :func:`preprocess_exam`; saved alongside every output."""

    reference_sequence: str = "T2W"
    sequences: tuple[str, ...] = ("T2W", "HBV", "ADC")
    orientation: str = CANONICAL_ORIENTATION
    target_spacing_xyz: tuple[float, float, float] | None = (0.5, 0.5, 3.0)
    crop_size_xyz: tuple[int, int, int] | None = None  # e.g. (256, 256, 24) around gland
    crop_centre: str = "gland"  # "gland" | "image_centre"
    image_interpolation: str = "linear"
    mask_interpolation: str = "nearest"
    normalization: NormalizationConfig = field(default_factory=NormalizationConfig)
    estimate_alignment: bool = True
    alignment_region_dilation_mm: float = 10.0
    keep_adc_raw: bool = True
    # ADC cannot be negative. Some vendors (GE in Prostate-MRI-US-Biopsy) fill the
    # background with -1 or -256; set it to 0 *before* interpolation so the
    # sentinel does not bleed into tissue at the edges.
    adc_negative_to_zero: bool = True
    output_dtype: str = "float32"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PreprocessedExam:
    """Model-ready arrays of one exam, all on one grid, indexed [C, z, y, x] / [z, y, x]."""

    image: np.ndarray  # [C, z, y, x] normalized channels
    channels: list[str]
    available: np.ndarray  # [C] bool; False = sequence missing (channel is zeros)
    adc_raw: np.ndarray | None  # original ADC units on the same grid
    lesion_mask: np.ndarray | None
    gland_mask: np.ndarray | None
    spacing_xyz: list[float]
    origin: list[float]
    direction: list[float]
    provenance: dict[str, Any]

    def save(self, path) -> None:
        import json
        from pathlib import Path

        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        arrays = {"image": self.image, "available": self.available}
        for name in ("adc_raw", "lesion_mask", "gland_mask"):
            val = getattr(self, name)
            if val is not None:
                arrays[name] = val
        np.savez_compressed(path, **arrays)
        meta = {
            "channels": self.channels,
            "spacing_xyz": self.spacing_xyz,
            "origin": self.origin,
            "direction": self.direction,
            "provenance": self.provenance,
        }
        path.with_suffix(".json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path) -> PreprocessedExam:
        import json
        from pathlib import Path

        path = Path(path)
        meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
        with np.load(path) as z:
            return cls(
                image=z["image"],
                channels=meta["channels"],
                available=z["available"],
                adc_raw=z["adc_raw"] if "adc_raw" in z else None,
                lesion_mask=z["lesion_mask"] if "lesion_mask" in z else None,
                gland_mask=z["gland_mask"] if "gland_mask" in z else None,
                spacing_xyz=meta["spacing_xyz"],
                origin=meta["origin"],
                direction=meta["direction"],
                provenance=meta["provenance"],
            )


def preprocess_exam(
    images: dict[str, Any],
    cfg: PreprocessConfig,
    lesion_mask=None,
    gland_mask=None,
    exam_key: str = "",
) -> PreprocessedExam:
    """Reorient, resample every sequence and mask onto one grid, normalize.

    ``images`` maps canonical sequence names to SimpleITK images. The output grid
    is the reference sequence's grid (after reorientation), resampled to
    ``target_spacing_xyz`` and optionally cropped around the gland mask centre.
    The gland mask used for cropping is anatomical (AI-derived in PI-CAI), never
    a lesion annotation, so crops do not leak lesion location.
    """
    sitk = _sitk()
    if cfg.reference_sequence not in images:
        raise ValueError(f"reference sequence {cfg.reference_sequence} missing for {exam_key}")
    ref_img = reorient(images[cfg.reference_sequence], cfg.orientation)
    grid = (
        make_reference_grid(ref_img, cfg.target_spacing_xyz)
        if cfg.target_spacing_xyz is not None
        else ref_img
    )
    gland_on_grid = None
    if gland_mask is not None:
        gland_on_grid = resample_to_reference(gland_mask, grid, cfg.mask_interpolation, 0)
    if cfg.crop_size_xyz is not None:
        centre = (
            mask_centre_mm(gland_on_grid)
            if cfg.crop_centre == "gland" and (gland_on_grid is not None)
            else None
        )
        if centre is None:
            size = np.asarray(grid.GetSize(), float)
            centre = list(grid.TransformContinuousIndexToPhysicalPoint(((size - 1) / 2).tolist()))
        grid = crop_grid_around(grid, centre, cfg.crop_size_xyz)
        if gland_mask is not None:
            gland_on_grid = resample_to_reference(gland_mask, grid, cfg.mask_interpolation, 0)

    channels, available, arrays = [], [], []
    adc_raw = None
    alignment: list[dict[str, Any]] = []
    region = None
    if cfg.estimate_alignment and gland_mask is not None:
        g_ref = resample_to_reference(gland_mask, ref_img, "nearest", 0)
        if to_array(g_ref).any():
            radius = [
                max(1, int(round(cfg.alignment_region_dilation_mm / s)))
                for s in ref_img.GetSpacing()
            ]
            region = sitk.BinaryDilate(sitk.Cast(g_ref > 0, sitk.sitkUInt8), radius)

    for seq in cfg.sequences:
        channels.append(seq)
        if seq not in images:
            available.append(False)
            arrays.append(np.zeros(grid.GetSize()[::-1], np.float32))
            continue
        img = sitk.Cast(images[seq], sitk.sitkFloat32)
        if seq == "ADC" and cfg.adc_negative_to_zero:
            img = sitk.Threshold(img, lower=0.0, upper=float("inf"), outsideValue=0.0)
        on_grid = resample_to_reference(img, grid, cfg.image_interpolation, 0.0)
        arr = to_array(on_grid)
        if seq == "ADC" and cfg.keep_adc_raw:
            adc_raw = arr.astype(np.float32)
        arrays.append(normalize(arr, cfg.normalization.for_sequence(seq)))
        available.append(True)
        if cfg.estimate_alignment and seq != cfg.reference_sequence:
            res = estimate_misalignment(
                sitk.Cast(ref_img, sitk.sitkFloat32), img, region, cfg.reference_sequence, seq
            )
            alignment.append(asdict(res))

    lesion_arr = None
    if lesion_mask is not None:
        lesion_arr = to_array(
            resample_to_reference(lesion_mask, grid, cfg.mask_interpolation, 0)
        ).astype(np.uint8)
    gland_arr = to_array(gland_on_grid).astype(np.uint8) if gland_on_grid is not None else None

    return PreprocessedExam(
        image=np.stack(arrays).astype(cfg.output_dtype),
        channels=channels,
        available=np.asarray(available, bool),
        adc_raw=adc_raw,
        lesion_mask=lesion_arr,
        gland_mask=gland_arr,
        spacing_xyz=list(grid.GetSpacing()),
        origin=list(grid.GetOrigin()),
        direction=list(grid.GetDirection()),
        provenance={
            "exam": exam_key,
            "config": cfg.to_dict(),
            "reference_geometry": {
                "size_xyz": list(ref_img.GetSize()),
                "spacing_xyz": list(ref_img.GetSpacing()),
            },
            "output_size_xyz": list(grid.GetSize()),
            "alignment": alignment,
            "simpleitk_version": sitk.Version.VersionString(),
        },
    )


def to_sitk(arr: np.ndarray, pre: PreprocessedExam):
    """Wrap a [z, y, x] array from ``pre`` back into a SimpleITK image with its geometry."""
    img = from_array(arr)
    img.SetSpacing(pre.spacing_xyz)
    img.SetOrigin(pre.origin)
    img.SetDirection(pre.direction)
    return img
