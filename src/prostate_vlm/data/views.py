"""Model-input views (2D, 2.5D, 3D, lesion-centred) and evaluation settings.

Three evaluation settings are kept apart by construction:

1. ``PATIENT_DETECTION`` -- is there csPCa in this exam? Inputs are chosen
   **without** ground-truth lesion location (all slices, a fixed slab, or
   slices covering the *anatomical* gland mask). Passing a lesion mask raises.
2. ``LESION_CHARACTERIZATION`` -- what is this known lesion? Inputs are centred
   on a ground-truth lesion: an **oracle-assisted** setting, reported as such
   and never compared with detection results as if equivalent.
3. ``ANATOMY_VQA`` -- questions about anatomy/imaging (sequence, zone, plane).
   Inputs chosen without lesion masks.

Arrays follow :class:`~prostate_vlm.data.preprocessing.PreprocessedExam`:
image ``[C, z, y, x]``, masks ``[z, y, x]``.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

import numpy as np


class EvaluationSetting(StrEnum):
    PATIENT_DETECTION = "patient_detection"
    LESION_CHARACTERIZATION = "lesion_characterization"
    ANATOMY_VQA = "anatomy_vqa"

    @property
    def oracle(self) -> bool:
        """True if inputs depend on ground-truth lesion location."""
        return self is EvaluationSetting.LESION_CHARACTERIZATION


class LeakageError(ValueError):
    """Raised when a view would use ground truth that the setting forbids."""


@dataclass
class View:
    """An extracted model input with a record of how it was chosen."""

    array: np.ndarray
    kind: str  # "2d" | "2.5d" | "3d" | "lesion_2d" | "lesion_3d"
    setting: EvaluationSetting
    slice_indices: list[int]
    oracle: bool
    selection: str  # how the slices/region were selected
    extra: dict[str, Any] = field(default_factory=dict)


def _check(setting: EvaluationSetting, lesion_mask: np.ndarray | None) -> None:
    if lesion_mask is not None and not setting.oracle:
        raise LeakageError(f"{setting.value}: lesion annotations must not be used to select inputs")


def select_slices(
    n_slices: int,
    setting: EvaluationSetting,
    strategy: str = "all",
    gland_mask: np.ndarray | None = None,
    lesion_mask: np.ndarray | None = None,
    slab: int = 0,
) -> tuple[list[int], str]:
    """Choose axial slice indices. Strategies:

    * ``all`` -- every slice.
    * ``central`` -- ``slab`` slices around the volume centre (``slab=0``: 1).
    * ``gland`` -- slices where the anatomical gland mask is non-zero.
    * ``lesion`` -- slices containing lesion voxels (oracle; only for
      ``LESION_CHARACTERIZATION``).
    """
    if strategy == "lesion":
        if not setting.oracle:
            raise LeakageError(f"{setting.value}: 'lesion' slice selection is oracle-only")
        if lesion_mask is None:
            raise ValueError("lesion strategy needs lesion_mask")
        idx = np.flatnonzero(lesion_mask.reshape(lesion_mask.shape[0], -1).any(axis=1))
        return idx.tolist(), "slices containing ground-truth lesion voxels (oracle)"
    _check(setting, lesion_mask)
    if strategy == "all":
        return list(range(n_slices)), "all slices"
    if strategy == "central":
        half = max(slab, 1) // 2
        c = n_slices // 2
        lo, hi = max(0, c - half), min(n_slices, c - half + max(slab, 1))
        return list(range(lo, hi)), f"central {hi - lo} slice(s)"
    if strategy == "gland":
        if gland_mask is None:
            raise ValueError("gland strategy needs gland_mask")
        idx = np.flatnonzero(gland_mask.reshape(gland_mask.shape[0], -1).any(axis=1))
        return idx.tolist(), "slices intersecting the anatomical gland mask"
    raise ValueError(f"unknown strategy {strategy!r}")


def slice_2d(image: np.ndarray, z: int) -> np.ndarray:
    """``[C, y, x]`` single slice (sequences as channels)."""
    return image[:, z]


def slice_25d(image: np.ndarray, z: int, context: int = 1) -> np.ndarray:
    """``[C * (2*context+1), y, x]``: slice ``z`` with ``context`` neighbours on each
    side, edge slices repeated at the volume boundary."""
    n = image.shape[1]
    zs = [min(max(z + d, 0), n - 1) for d in range(-context, context + 1)]
    stack = image[:, zs]  # [C, K, y, x]
    return stack.reshape(-1, *image.shape[2:])


def views_for_exam(
    image: np.ndarray,
    setting: EvaluationSetting,
    kind: str = "2d",
    strategy: str = "all",
    gland_mask: np.ndarray | None = None,
    lesion_mask: np.ndarray | None = None,
    context: int = 1,
    slab: int = 0,
) -> list[View]:
    """Extract non-oracle 2D / 2.5D / 3D views for one exam."""
    if kind == "3d":
        _check(setting, lesion_mask)
        return [View(image, "3d", setting, list(range(image.shape[1])), False, "whole volume")]
    zs, how = select_slices(image.shape[1], setting, strategy, gland_mask, lesion_mask, slab)
    out = []
    for z in zs:
        arr = slice_2d(image, z) if kind == "2d" else slice_25d(image, z, context)
        out.append(View(arr, kind, setting, [z], setting.oracle, how, {"context": context}))
    return out


def lesion_centred_view(
    image: np.ndarray,
    bbox_zyx: list[int],
    size_yx: tuple[int, int] = (64, 64),
    depth: int = 1,
    setting: EvaluationSetting = EvaluationSetting.LESION_CHARACTERIZATION,
) -> View:
    """Crop centred on a ground-truth lesion bounding box (oracle-assisted).

    ``bbox_zyx`` is ``[z0, y0, x0, z1, y1, x1]`` on the image grid. Returns
    ``[C, depth, h, w]`` (zero-padded at borders).
    """
    if not setting.oracle:
        raise LeakageError(f"{setting.value}: lesion-centred crops are oracle-only")
    z0, y0, x0, z1, y1, x1 = bbox_zyx
    cz, cy, cx = (z0 + z1 - 1) // 2, (y0 + y1 - 1) // 2, (x0 + x1 - 1) // 2
    c, nz, ny, nx = image.shape
    h, w = size_yx
    out = np.zeros((c, depth, h, w), dtype=image.dtype)
    zs = range(cz - depth // 2, cz - depth // 2 + depth)
    ys = range(cy - h // 2, cy - h // 2 + h)
    xs = range(cx - w // 2, cx - w // 2 + w)

    def _span(r, n):
        lo, hi = max(r.start, 0), min(r.stop, n)
        return slice(lo, hi), slice(lo - r.start, hi - r.start)

    (sz, dz), (sy, dy), (sx, dx) = _span(zs, nz), _span(ys, ny), _span(xs, nx)
    out[:, dz, dy, dx] = image[:, sz, sy, sx]
    kind = "lesion_2d" if depth == 1 else "lesion_3d"
    return View(
        out,
        kind,
        setting,
        list(range(sz.start, sz.stop)),
        True,
        "centred on ground-truth lesion bounding box (oracle)",
        {"centre_zyx": [cz, cy, cx], "bbox_zyx": list(bbox_zyx)},
    )
