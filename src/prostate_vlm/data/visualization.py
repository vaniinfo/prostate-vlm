"""Visual QA figures: corresponding slices of T2W / HBV / ADC with annotations.

All sequences are resampled onto the T2W grid (physical space), so a row of
panels shows the *same* anatomical slice in each sequence -- if the patient did
not move between acquisitions. The checkerboard panel interleaves T2W and ADC
tiles so misalignment shows up as broken edges.

Figures contain patient images: save them under the git-ignored output root,
never in the repository.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from prostate_vlm.data import io
from prostate_vlm.data import preprocessing as pp


def _window(arr: np.ndarray, low: float = 1, high: float = 99) -> np.ndarray:
    lo, hi = np.percentile(arr, [low, high])
    return np.clip((arr - lo) / max(hi - lo, 1e-6), 0, 1)


def checkerboard(a: np.ndarray, b: np.ndarray, tiles: int = 8) -> np.ndarray:
    """Interleave two equally shaped 2D images in a checkerboard pattern."""
    h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]
    mask = ((yy * tiles // h) + (xx * tiles // w)) % 2 == 0
    return np.where(mask, a, b)


def choose_slice(lesion: np.ndarray | None, gland: np.ndarray | None, n: int) -> tuple[int, str]:
    """For *QA display only*: slice with most lesion voxels, else gland centre, else middle."""
    if lesion is not None and lesion.any():
        return int(lesion.reshape(n, -1).sum(1).argmax()), "max lesion area"
    if gland is not None and gland.any():
        zs = np.flatnonzero(gland.reshape(n, -1).any(1))
        return int(zs[len(zs) // 2]), "gland centre"
    return n // 2, "volume centre"


def qa_figure(
    images: dict,
    lesion_mask=None,
    gland_mask=None,
    title: str = "",
    out_path: str | Path | None = None,
    z: int | None = None,
    crop_to_gland_mm: float | None = 40.0,
):
    """Draw one QA row: T2W, HBV, ADC (same slice, T2W grid) + checkerboard T2W/ADC.

    Lesion mask contours are red, gland contours yellow. Returns the matplotlib
    figure (closed after saving if ``out_path`` is given).
    """
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ref = images["T2W"]
    arrays = {}
    for name in ("T2W", "HBV", "ADC"):
        if name in images:
            img = images[name] if name == "T2W" else pp.resample_to_reference(images[name], ref)
            arrays[name] = io.to_array(img).astype(np.float32)
    les = (
        io.to_array(pp.resample_to_reference(lesion_mask, ref, "nearest", 0))
        if lesion_mask is not None
        else None
    )
    gl = (
        io.to_array(pp.resample_to_reference(gland_mask, ref, "nearest", 0))
        if gland_mask is not None
        else None
    )
    n = arrays["T2W"].shape[0]
    how = "given"
    if z is None:
        z, how = choose_slice(les, gl, n)

    # crop around the gland for readability
    ys, xs = slice(None), slice(None)
    if crop_to_gland_mm and gl is not None and gl[z].any():
        sy, sx = ref.GetSpacing()[1], ref.GetSpacing()[0]
        yy, xx = np.nonzero(gl[z])
        cy, cx = int(yy.mean()), int(xx.mean())
        hy, hx = int(crop_to_gland_mm / sy), int(crop_to_gland_mm / sx)
        ys = slice(max(0, cy - hy), cy + hy)
        xs = slice(max(0, cx - hx), cx + hx)

    panels = [(k, _window(v[z][ys, xs])) for k, v in arrays.items()]
    if "ADC" in arrays:
        panels.append(
            (
                "checker T2W/ADC",
                checkerboard(_window(arrays["T2W"][z][ys, xs]), _window(arrays["ADC"][z][ys, xs])),
            )
        )
    fig, axes = plt.subplots(1, len(panels), figsize=(3.2 * len(panels), 3.6))
    axes = np.atleast_1d(axes)
    for ax, (name, img) in zip(axes, panels, strict=True):
        ax.imshow(img, cmap="gray", interpolation="nearest")
        if gl is not None and gl[z][ys, xs].any():
            ax.contour(gl[z][ys, xs] > 0, levels=[0.5], colors="yellow", linewidths=0.8)
        if les is not None and les[z][ys, xs].any():
            ax.contour(les[z][ys, xs] > 0, levels=[0.5], colors="red", linewidths=1.0)
        ax.set_title(name, fontsize=9)
        ax.axis("off")
    fig.suptitle(f"{title}  (slice {z}/{n - 1}, {how})", fontsize=9)
    fig.tight_layout()
    if out_path is not None:
        out_path = Path(out_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(out_path, dpi=110)
        plt.close(fig)
    return fig
