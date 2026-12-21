"""3D CNN baselines for patient-level csPCa classification (experiment E1).

The network sees the whole cropped bpMRI volume ``[C, 24, 128, 128]``
(1 x 1 x 3 mm) and outputs one logit per exam, so it is trained directly on
the patient-level label: no slice is given a label it may not have.

``resnet18_3d``: MONAI ResNet-18 with 3D convolutions, randomly initialised.
The first convolution uses a (3, 7, 7) kernel with stride (1, 2, 2) so the
coarse through-plane axis (24 slices, 3 mm) is not downsampled early.

Reproducibility change: CUDA has no deterministic backward for 3D max-,
average- or adaptive pooling, so the stem max-pool (3x3x3, stride 2) is
replaced by a non-overlapping 2x2x2 mean pool and the global pool by a spatial
mean, both written as reshape + mean (deterministic gradients). The project
requires that the same seed gives the same result.
"""

from __future__ import annotations

import torch
from torch import nn

ARCHS = ("resnet18_3d", "resnet10_3d")


class MeanPool2(nn.Module):
    """Non-overlapping 2x2x2 average pooling via reshape (odd sizes are cropped)."""

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        b, c, d, h, w = x.shape
        x = x[:, :, : d - d % 2, : h - h % 2, : w - w % 2]
        return x.reshape(b, c, d // 2, 2, h // 2, 2, w // 2, 2).mean(dim=(3, 5, 7))


class GlobalMean(nn.Module):
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x.mean(dim=(2, 3, 4), keepdim=True)


def build_model(arch: str = "resnet18_3d", in_channels: int = 3, dropout: float = 0.0) -> nn.Module:
    from monai.networks.nets import resnet10, resnet18

    if arch not in ARCHS:
        raise ValueError(f"unknown arch {arch!r}; choose from {ARCHS}")
    fn = resnet18 if arch == "resnet18_3d" else resnet10
    net = fn(
        spatial_dims=3,
        n_input_channels=in_channels,
        num_classes=1,
        conv1_t_size=(3, 7, 7),
        conv1_t_stride=(1, 2, 2),
    )
    net.maxpool = MeanPool2()
    net.avgpool = GlobalMean()
    if dropout > 0:
        net.fc = nn.Sequential(nn.Dropout(dropout), net.fc)
    return net


def n_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


@torch.no_grad()
def embed(model: nn.Module, x: torch.Tensor) -> torch.Tensor:
    """Penultimate (pooled) features, for linear probes of the trained CNN."""
    fc = model.fc
    model.fc = nn.Identity()
    try:
        return model(x)
    finally:
        model.fc = fc
