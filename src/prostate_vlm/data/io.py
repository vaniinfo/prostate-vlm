"""Reading medical images (MHA, NIfTI, NRRD, DICOM series) with SimpleITK.

Images stay in physical space: every function here keeps spacing, origin and
direction. Arrays obtained with :func:`to_array` are indexed ``[z, y, x]``
(SimpleITK convention), while sizes/spacings reported by :func:`image_geometry`
are in ``(x, y, z)`` order, exactly as stored in the file header.
"""

from __future__ import annotations

import hashlib
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

VOLUME_SUFFIXES = (".mha", ".mhd", ".nii", ".nii.gz", ".nrrd")


def _sitk():
    try:
        import SimpleITK as sitk
    except ImportError as exc:  # pragma: no cover - exercised only without the extra
        raise ImportError(
            "SimpleITK is required for image I/O: pip install -e '.[imaging]'"
        ) from exc
    return sitk


def is_volume_file(path: str | Path) -> bool:
    name = Path(path).name.lower()
    return any(name.endswith(s) for s in VOLUME_SUFFIXES)


def read_image(path: str | Path):
    """Read a single-file volume (MHA/MHD/NIfTI/NRRD) or a DICOM series directory."""
    sitk = _sitk()
    p = Path(path)
    if p.is_dir():
        return read_dicom_series(p)
    if not p.is_file():
        raise FileNotFoundError(p)
    return sitk.ReadImage(str(p))


def read_dicom_series(directory: str | Path, series_uid: str | None = None):
    """Read one DICOM series from ``directory``.

    If the directory contains several series, ``series_uid`` must be given;
    the function never picks one silently.
    """
    sitk = _sitk()
    directory = str(directory)
    uids = sitk.ImageSeriesReader.GetGDCMSeriesIDs(directory) or ()
    if not uids:
        raise ValueError(f"no DICOM series found in {directory}")
    if series_uid is None:
        if len(uids) > 1:
            raise ValueError(f"{len(uids)} series in {directory}; pass series_uid explicitly")
        series_uid = uids[0]
    files = sitk.ImageSeriesReader.GetGDCMSeriesFileNames(directory, series_uid)
    reader = sitk.ImageSeriesReader()
    reader.SetFileNames(files)
    reader.MetaDataDictionaryArrayUpdateOn()
    reader.LoadPrivateTagsOff()
    return reader.Execute()


def read_header(path: str | Path):
    """Read only the header of a single-file volume (fast; no voxel data)."""
    sitk = _sitk()
    reader = sitk.ImageFileReader()
    reader.SetFileName(str(path))
    reader.ReadImageInformation()
    return reader


def orientation_code(direction: tuple[float, ...] | list[float]) -> str:
    """Three-letter orientation code (e.g. ``LPS``) from a 3x3 direction matrix,
    as defined by SimpleITK's ``DICOMOrientImageFilter`` (DICOM convention: the
    direction in which each index axis increases). Oblique axes map to the
    closest letter; see :func:`obliqueness_deg` for how oblique they are.
    """
    sitk = _sitk()
    return sitk.DICOMOrientImageFilter.GetOrientationFromDirectionCosines(
        [float(d) for d in direction]
    )


def obliqueness_deg(direction: tuple[float, ...] | list[float]) -> float:
    """Largest angle (degrees) between an image axis and its nearest world axis."""
    m = np.asarray(direction, dtype=float).reshape(3, 3)
    cos = np.abs(m).max(axis=0).clip(-1.0, 1.0)
    return float(np.degrees(np.arccos(cos)).max())


@dataclass(frozen=True)
class ImageGeometry:
    """Header geometry of a volume. Sizes and spacings are in ``(x, y, z)`` order."""

    size: tuple[int, ...]
    spacing: tuple[float, ...]
    origin: tuple[float, ...]
    direction: tuple[float, ...]
    orientation: str
    oblique_deg: float
    pixel_type: str
    n_components: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @property
    def physical_extent_mm(self) -> tuple[float, ...]:
        return tuple(float(n * s) for n, s in zip(self.size, self.spacing, strict=True))


def image_geometry(image_or_reader) -> ImageGeometry:
    """Geometry of a SimpleITK ``Image`` or a header-only ``ImageFileReader``."""
    sitk = _sitk()
    obj = image_or_reader
    direction = tuple(float(d) for d in obj.GetDirection())
    if isinstance(obj, sitk.Image):
        pixel_type = obj.GetPixelIDTypeAsString()
        ncomp = obj.GetNumberOfComponentsPerPixel()
    else:
        pixel_type = sitk.GetPixelIDValueAsString(obj.GetPixelID())
        ncomp = obj.GetNumberOfComponents()
    return ImageGeometry(
        size=tuple(int(s) for s in obj.GetSize()),
        spacing=tuple(round(float(s), 6) for s in obj.GetSpacing()),
        origin=tuple(round(float(o), 4) for o in obj.GetOrigin()),
        direction=tuple(round(d, 6) for d in direction),
        orientation=orientation_code(direction) if len(direction) == 9 else "",
        oblique_deg=round(obliqueness_deg(direction), 3) if len(direction) == 9 else 0.0,
        pixel_type=pixel_type,
        n_components=int(ncomp),
    )


def same_grid(a, b, tol: float = 1e-3) -> bool:
    """True if two images share size, spacing, origin and direction (within ``tol``)."""
    if tuple(a.GetSize()) != tuple(b.GetSize()):
        return False
    for x, y in (
        (a.GetSpacing(), b.GetSpacing()),
        (a.GetOrigin(), b.GetOrigin()),
        (a.GetDirection(), b.GetDirection()),
    ):
        if not np.allclose(x, y, atol=tol):
            return False
    return True


def _corner_points(obj) -> np.ndarray:
    """Physical positions (mm) of the corner voxel centres of an image or header
    reader: p = origin + D @ (index * spacing)."""
    size = np.asarray(obj.GetSize(), float)
    spacing = np.asarray(obj.GetSpacing(), float)
    d = np.asarray(obj.GetDirection(), float).reshape(len(size), len(size))
    corners = np.array(list(np.ndindex(*(2,) * len(size))), float) * (size - 1)
    return np.asarray(obj.GetOrigin(), float) + (corners * spacing) @ d.T


def grid_displacement_mm(a, b) -> float:
    """Largest distance (mm) between corresponding corner voxels of two equally
    sized grids (``inf`` if sizes differ). Robust to header float-precision noise
    (e.g. NIfTI quaternion rounding), unlike comparing direction cosines directly.
    Accepts SimpleITK images or header-only ``ImageFileReader`` objects."""
    if tuple(a.GetSize()) != tuple(b.GetSize()):
        return float("inf")
    return float(np.linalg.norm(_corner_points(a) - _corner_points(b), axis=1).max())


def grids_match(a, b, rel_tol: float = 0.5) -> bool:
    """Same size and corner displacement at most ``rel_tol`` x smallest spacing.

    The default (half a voxel) is the point at which a voxel could map to a
    different index. 0.1 was too strict: on fine grids (0.3 mm, ~300 mm FOV)
    header rounding alone moves corners by 0.05-0.2 mm (13/598 PI-CAI exams).
    """
    return grid_displacement_mm(a, b) <= rel_tol * min(min(a.GetSpacing()), min(b.GetSpacing()))


def to_array(image) -> np.ndarray:
    """Voxel array indexed ``[z, y, x]`` (a copy; the image is not modified)."""
    sitk = _sitk()
    return sitk.GetArrayFromImage(image)


def from_array(array: np.ndarray, reference=None):
    """Build a SimpleITK image from a ``[z, y, x]`` array, copying geometry from
    ``reference`` if given."""
    sitk = _sitk()
    img = sitk.GetImageFromArray(array)
    if reference is not None:
        img.CopyInformation(reference)
    return img


def file_sha256(path: str | Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def array_sha256(array: np.ndarray) -> str:
    """Content hash of voxel values (shape and dtype included), independent of
    file format or header. Used for duplicate-image detection."""
    a = np.ascontiguousarray(array)
    h = hashlib.sha256()
    h.update(str(a.shape).encode())
    h.update(str(a.dtype).encode())
    h.update(a.tobytes())
    return h.hexdigest()
