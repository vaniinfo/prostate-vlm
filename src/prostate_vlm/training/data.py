"""Cached volumes, channel selection and GPU augmentation for the CNN baselines."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F

from prostate_vlm.evaluation.cohorts import Cohort


class VolumeCache:
    """Memory-mapped ``images.npy`` [N, 3, D, H, W] float16 + ``index.json``."""

    def __init__(self, cache_dir: str | Path, in_memory: bool = True) -> None:
        cache_dir = Path(cache_dir)
        self.index = json.loads((cache_dir / "index.json").read_text(encoding="utf-8"))
        arr = np.load(cache_dir / "images.npy", mmap_mode="r")
        self.images = np.ascontiguousarray(arr) if in_memory else arr
        self.channels: list[str] = self.index["channels"]
        self.row = {k: i for i, k in enumerate(self.index["exam_keys"])}

    def select(self, cohort: Cohort, channels: list[str]) -> tuple[np.ndarray, np.ndarray]:
        missing = [k for k in cohort.exam_keys if k not in self.row]
        if missing:
            raise KeyError(f"{len(missing)} cohort exams not in cache (e.g. {missing[0]})")
        ch = [self.channels.index(c) for c in channels]
        rows = [self.row[k] for k in cohort.exam_keys]
        x = self.images[rows][:, ch]
        return x, np.asarray(cohort.labels, np.float32)


@dataclass
class AugmentConfig:
    flip_lr: bool = True
    max_shift_vox: int = 8  # in-plane, 1 mm voxels
    intensity_scale: float = 0.1
    intensity_shift: float = 0.1
    noise_std: float = 0.02


def augment(x: torch.Tensor, cfg: AugmentConfig, gen: torch.Generator) -> torch.Tensor:
    """Label-preserving augmentation on a batch [B, C, D, H, W] (on device).

    * left-right flip: csPCa labels are not lateralised at patient level;
    * in-plane translation with zero fill (no wrap-around);
    * per-channel intensity scale/shift and Gaussian noise.
    No rotations or elastic deformation in this first baseline.
    """
    b = x.shape[0]
    dev = x.device

    def rand(*shape):
        return torch.rand(*shape, generator=gen, device="cpu").to(dev)

    if cfg.flip_lr:
        flip = rand(b) < 0.5
        x = torch.where(flip.view(b, 1, 1, 1, 1), x.flip(-1), x)
    if cfg.max_shift_vox:
        s = cfg.max_shift_vox
        pad = F.pad(x, (s, s, s, s))
        out = torch.empty_like(x)
        dy = (rand(b) * (2 * s + 1)).long().clamp(max=2 * s)
        dx = (rand(b) * (2 * s + 1)).long().clamp(max=2 * s)
        h, w = x.shape[-2:]
        for i in range(b):
            out[i] = pad[i, :, :, dy[i] : dy[i] + h, dx[i] : dx[i] + w]
        x = out
    c = x.shape[1]
    if cfg.intensity_scale:
        x = x * (1 + (rand(b, c, 1, 1, 1) * 2 - 1) * cfg.intensity_scale)
    if cfg.intensity_shift:
        x = x + (rand(b, c, 1, 1, 1) * 2 - 1) * cfg.intensity_shift
    if cfg.noise_std:
        noise = torch.randn(x.shape, generator=gen, device="cpu").to(dev)
        x = x + noise * cfg.noise_std
    return x
