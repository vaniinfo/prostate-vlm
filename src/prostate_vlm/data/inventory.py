"""Machine-readable file inventory of a raw dataset directory.

Lists every file with format, size and (for volumes) header geometry. Paths
are stored relative to the dataset root so inventories never contain local
absolute paths.
"""

from __future__ import annotations

import csv
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from prostate_vlm.data import io


@dataclass
class InventoryRow:
    path: str
    format: str
    bytes: int
    readable: bool | None = None
    size_xyz: str = ""
    spacing_xyz: str = ""
    orientation: str = ""
    pixel_type: str = ""
    error: str = ""


def _format(p: Path) -> str:
    name = p.name.lower()
    for suffix in (
        ".nii.gz",
        ".mha",
        ".mhd",
        ".nii",
        ".nrrd",
        ".dcm",
        ".csv",
        ".json",
        ".xlsx",
        ".stl",
        ".zip",
        ".md",
    ):
        if name.endswith(suffix):
            return suffix.lstrip(".")
    return p.suffix.lstrip(".").lower() or "none"


def file_inventory(
    root: str | Path, read_headers: bool = True, skip_dirs=(".git",)
) -> list[InventoryRow]:
    root = Path(root)
    rows: list[InventoryRow] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or any(part in skip_dirs for part in p.relative_to(root).parts):
            continue
        row = InventoryRow(p.relative_to(root).as_posix(), _format(p), p.stat().st_size)
        if read_headers and io.is_volume_file(p):
            try:
                g = io.image_geometry(io.read_header(p))
                row.readable = True
                row.size_xyz = "x".join(map(str, g.size))
                row.spacing_xyz = "x".join(f"{s:.4g}" for s in g.spacing)
                row.orientation, row.pixel_type = g.orientation, g.pixel_type
            except Exception as exc:
                row.readable, row.error = False, f"{type(exc).__name__}: {exc}"[:200]
        rows.append(row)
    return rows


def write_inventory(rows: list[InventoryRow], path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(InventoryRow.__dataclass_fields__))
        w.writeheader()
        for r in rows:
            w.writerow(asdict(r))
    return path


def summarize_inventory(rows: list[InventoryRow]) -> dict[str, Any]:
    by_fmt = Counter(r.format for r in rows)
    size_fmt: Counter = Counter()
    for r in rows:
        size_fmt[r.format] += r.bytes
    return {
        "n_files": len(rows),
        "total_gb": round(sum(r.bytes for r in rows) / 1e9, 3),
        "files_by_format": dict(by_fmt),
        "gb_by_format": {k: round(v / 1e9, 3) for k, v in size_fmt.items()},
        "unreadable_volumes": sum(1 for r in rows if r.readable is False),
    }
