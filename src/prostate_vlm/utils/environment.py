"""Hardware/software environment inspection.

Collects what is needed to choose model sizes and to make results
reproducible: OS, Python, PyTorch/CUDA, GPUs (including memory already in use
by other processes), RAM, disk space and key package versions.

Privacy: hostnames, usernames and absolute paths are deliberately *not*
recorded, because the generated report is committed to the repository.
Disk usage is reported per drive/mount anchor only.
"""

from __future__ import annotations

import csv
import importlib.metadata
import io
import logging
import os
import platform
import shutil
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

KEY_PACKAGES: tuple[str, ...] = (
    "numpy",
    "pyyaml",
    "psutil",
    "torch",
    "torchvision",
    "monai",
    "torchio",
    "transformers",
    "huggingface-hub",
    "open_clip_torch",
    "SimpleITK",
    "nibabel",
    "pydicom",
    "pynrrd",
    "scikit-learn",
    "scipy",
    "pandas",
    "tensorboard",
    "mlflow",
    "pytest",
)

_GiB = 1024**3


def package_versions(packages: tuple[str, ...] = KEY_PACKAGES) -> dict[str, str | None]:
    """Installed version of each package, or None if not installed."""
    versions: dict[str, str | None] = {}
    for name in packages:
        try:
            versions[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            versions[name] = None
    return versions


def _torch_info() -> dict[str, Any]:
    try:
        import torch
    except ImportError:
        return {"installed": False}
    info: dict[str, Any] = {
        "installed": True,
        "version": torch.__version__,
        "cuda_build": torch.version.cuda,
        "cuda_available": torch.cuda.is_available(),
        "cudnn": None,
        "mps_available": bool(
            getattr(torch.backends, "mps", None) and torch.backends.mps.is_available()
        ),
    }
    if info["cuda_available"]:
        info["cudnn"] = torch.backends.cudnn.version()
    return info


def _nvidia_smi_gpus() -> list[dict[str, Any]]:
    """Query GPUs through nvidia-smi; works even when PyTorch is CPU-only."""
    exe = shutil.which("nvidia-smi")
    if exe is None:
        return []
    fields = "name,memory.total,memory.used,driver_version,compute_cap"
    try:
        out = subprocess.run(
            [exe, f"--query-gpu={fields}", "--format=csv,noheader,nounits"],
            capture_output=True,
            text=True,
            timeout=20,
            check=True,
        ).stdout
    except (subprocess.SubprocessError, OSError) as exc:
        logger.warning("nvidia-smi failed: %s", exc)
        return []
    gpus = []
    for row in csv.reader(io.StringIO(out)):
        if len(row) < 5:
            continue
        name, total, used, driver, cc = (c.strip() for c in row[:5])
        try:
            total_mib, used_mib = float(total), float(used)
        except ValueError:
            total_mib = used_mib = float("nan")
        gpus.append(
            {
                "name": name,
                "memory_total_gib": round(total_mib / 1024, 2),
                "memory_used_gib": round(used_mib / 1024, 2),
                "memory_free_gib": round((total_mib - used_mib) / 1024, 2),
                "driver_version": driver,
                "compute_capability": cc,
            }
        )
    return gpus


def _memory_info() -> dict[str, float | None]:
    try:
        import psutil
    except ImportError:
        return {"total_gib": None, "available_gib": None}
    vm = psutil.virtual_memory()
    return {"total_gib": round(vm.total / _GiB, 1), "available_gib": round(vm.available / _GiB, 1)}


def _disk_info(paths: dict[str, Path]) -> list[dict[str, Any]]:
    """Disk usage per labelled location, reporting only the drive/mount anchor."""
    rows = []
    for label, path in paths.items():
        target = path
        while not target.exists() and target != target.parent:
            target = target.parent
        try:
            usage = shutil.disk_usage(target)
        except OSError:
            continue
        rows.append(
            {
                "location": label,
                "anchor": target.resolve().anchor or "/",  # follow junctions/symlinks
                "total_gib": round(usage.total / _GiB, 1),
                "free_gib": round(usage.free / _GiB, 1),
            }
        )
    return rows


def _cpu_info() -> dict[str, Any]:
    logical = os.cpu_count()
    physical = None
    try:
        import psutil

        physical = psutil.cpu_count(logical=False)
    except ImportError:
        pass
    return {
        "processor": platform.processor() or platform.machine(),
        "physical_cores": physical,
        "logical_cores": logical,
    }


def collect_environment(locations: dict[str, Path] | None = None) -> dict[str, Any]:
    """Collect a JSON-serialisable description of the current environment.

    Args:
        locations: Labelled paths whose drive free space should be reported
            (e.g. project, data root, Hugging Face cache).
    """
    hf_home = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))
    locations = dict(locations or {})
    locations.setdefault("hf_cache", hf_home)

    return {
        "collected_at_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "os": {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
        },
        "python": {
            "version": platform.python_version(),
            "implementation": platform.python_implementation(),
            "in_virtualenv": sys.prefix != sys.base_prefix,
        },
        "cpu": _cpu_info(),
        "memory": _memory_info(),
        "torch": _torch_info(),
        "gpus": _nvidia_smi_gpus(),
        "disk": _disk_info(locations),
        "hf_home_set": "HF_HOME" in os.environ,
        "packages": package_versions(),
    }


def _fmt(value: Any) -> str:
    return "—" if value is None else str(value)


def environment_to_markdown(info: dict[str, Any]) -> str:
    """Render the output of :func:`collect_environment` as Markdown."""
    lines = [
        "# Environment",
        "",
        "Generated by `scripts/inspect_environment.py` "
        f"on {info['collected_at_utc']}. Re-run it after changing the environment.",
        "",
        "## System",
        "",
        "| Item | Value |",
        "|---|---|",
        f"| OS | {info['os']['system']} {info['os']['release']} ({info['os']['version']}) |",
        f"| Architecture | {info['os']['machine']} |",
        f"| CPU | {info['cpu']['processor']} |",
        f"| Cores (physical / logical) | {_fmt(info['cpu']['physical_cores'])} / "
        f"{_fmt(info['cpu']['logical_cores'])} |",
        f"| RAM total / available (GiB) | {_fmt(info['memory']['total_gib'])} / "
        f"{_fmt(info['memory']['available_gib'])} |",
        f"| Python | {info['python']['version']} ({info['python']['implementation']}), "
        f"virtualenv: {info['python']['in_virtualenv']} |",
        "",
        "## PyTorch",
        "",
    ]
    t = info["torch"]
    if not t["installed"]:
        lines.append("PyTorch is **not installed** in this environment.")
    else:
        lines += [
            "| Item | Value |",
            "|---|---|",
            f"| Version | {t['version']} |",
            f"| CUDA build | {_fmt(t['cuda_build'])} |",
            f"| CUDA available | {t['cuda_available']} |",
            f"| cuDNN | {_fmt(t['cudnn'])} |",
            f"| MPS available | {t['mps_available']} |",
        ]
    lines += ["", "## GPUs (nvidia-smi)", ""]
    if not info["gpus"]:
        lines.append("No NVIDIA GPU detected (or nvidia-smi unavailable).")
    else:
        lines += [
            "| GPU | Total GiB | Used GiB (at inspection) | Free GiB | Driver | Compute cap. |",
            "|---|---|---|---|---|---|",
        ]
        for g in info["gpus"]:
            lines.append(
                f"| {g['name']} | {g['memory_total_gib']} | {g['memory_used_gib']} | "
                f"{g['memory_free_gib']} | {g['driver_version']} | {g['compute_capability']} |"
            )
        lines += [
            "",
            "GPU memory in use is a snapshot; other processes (e.g. local LLM servers) "
            "may hold VRAM. Check free memory before training.",
        ]
    lines += ["", "## Disk", "", "| Location | Drive | Total GiB | Free GiB |", "|---|---|---|---|"]
    for d in info["disk"]:
        lines.append(f"| {d['location']} | {d['anchor']} | {d['total_gib']} | {d['free_gib']} |")
    lines += [
        "",
        f"`HF_HOME` set: {info['hf_home_set']}",
        "",
        "## Key packages",
        "",
        "| Package | Version |",
        "|---|---|",
    ]
    for name, version in info["packages"].items():
        lines.append(f"| {name} | {version or 'not installed'} |")
    lines.append("")
    return "\n".join(lines)
