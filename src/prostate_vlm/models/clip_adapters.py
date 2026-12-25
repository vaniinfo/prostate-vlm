"""Thin adapters around OpenCLIP-compatible 2D CLIP models (OpenCLIP, BiomedCLIP).

Inputs are preprocessed MRI slices in [0, 1] (shape [n, 3, H, W]); they are
resized to the model's input size and normalized with the model's own mean/std.
Mapping three MRI sequences to the R, G, B channels is an *adaptation*: these
models were never trained on multisequence MRI, so such results must be
labelled "RGB-mapped" (docs/EVALUATION_PROTOCOL.md section 7).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import torch
import torch.nn.functional as F


@dataclass
class ClipModel:
    name: str
    model: Any
    tokenizer: Any
    image_size: int
    mean: torch.Tensor
    std: torch.Tensor
    device: torch.device

    @torch.no_grad()
    def encode_images(self, x: np.ndarray, batch_size: int = 64) -> np.ndarray:
        """x: [n, 3, H, W] in [0, 1] -> L2-normalized embeddings [n, d] (float32)."""
        out = []
        for i in range(0, len(x), batch_size):
            xb = torch.from_numpy(np.asarray(x[i : i + batch_size], np.float32)).to(self.device)
            xb = F.interpolate(
                xb, size=(self.image_size, self.image_size), mode="bilinear", align_corners=False
            )
            xb = (xb.clamp(0, 1) - self.mean) / self.std
            with torch.autocast(
                self.device.type, dtype=torch.float16, enabled=self.device.type == "cuda"
            ):
                e = self.model.encode_image(xb)
            out.append(F.normalize(e.float(), dim=-1).cpu().numpy())
        return np.concatenate(out) if out else np.zeros((0, 1), np.float32)

    @torch.no_grad()
    def encode_texts(self, texts: list[str]) -> np.ndarray:
        tok = self.tokenizer(texts).to(self.device)
        e = self.model.encode_text(tok)
        return F.normalize(e.float(), dim=-1).cpu().numpy()


class _HFSiglip(torch.nn.Module):
    """open_clip-style ``encode_image`` / ``encode_text`` over a transformers SigLIP model."""

    def __init__(self, model: Any) -> None:
        super().__init__()
        self.m = model

    @staticmethod
    def _tensor(out: Any) -> torch.Tensor:
        # transformers >= 5 returns an output object; the projected embedding is
        # its pooler_output (older versions return the tensor directly)
        return out if isinstance(out, torch.Tensor) else out.pooler_output

    def encode_image(self, x: torch.Tensor) -> torch.Tensor:
        return self._tensor(self.m.get_image_features(pixel_values=x))

    def encode_text(self, tok: Any) -> torch.Tensor:
        return self._tensor(self.m.get_text_features(**tok))


class _HFTokenizer:
    """SigLIP was trained with max-length padding; keep that at inference."""

    def __init__(self, tok: Any, max_length: int) -> None:
        self.tok, self.max_length = tok, max_length

    def __call__(self, texts: list[str]) -> Any:
        return self.tok(
            texts,
            padding="max_length",
            truncation=True,
            max_length=self.max_length,
            return_tensors="pt",
        )


def load_hf_siglip(name: str, spec: dict, device: torch.device) -> ClipModel:
    """MedSigLIP and other SigLIP checkpoints via ``transformers`` at a pinned revision.

    ``spec``: ``{model: <repo or local dir>, revision: <commit sha>}``. Size and
    normalization come from the checkpoint's own image processor. Gated models
    need the lead's own Hugging Face login; this function never handles tokens.
    """
    from transformers import AutoModel, AutoProcessor

    kw = {"revision": spec["revision"]} if spec.get("revision") else {}
    model = AutoModel.from_pretrained(spec["model"], **kw).eval().to(device)
    proc = AutoProcessor.from_pretrained(spec["model"], **kw)
    ip = proc.image_processor
    size = ip.size.get("height") or ip.size.get("shortest_edge")
    max_len = int(spec.get("max_text_length", 64))
    as_t = lambda v: torch.tensor(v, device=device).view(1, 3, 1, 1)  # noqa: E731
    return ClipModel(
        name,
        _HFSiglip(model),
        _HFTokenizer(proc.tokenizer, max_len),
        int(size),
        as_t(tuple(ip.image_mean)),
        as_t(tuple(ip.image_std)),
        device,
    )


def load_clip(name: str, spec: dict, device: torch.device) -> ClipModel:
    import open_clip

    if spec["model"].startswith("hf-hub:"):
        model, _, preprocess = open_clip.create_model_and_transforms(spec["model"])
        tokenizer = open_clip.get_tokenizer(spec["model"])
    else:
        model, _, preprocess = open_clip.create_model_and_transforms(
            spec["model"], pretrained=spec["pretrained"]
        )
        tokenizer = open_clip.get_tokenizer(spec["model"])
    model.eval().to(device)
    # read size / normalization from the model's own eval transform
    size, mean, std = 224, (0.48145466, 0.4578275, 0.40821073), (0.26862954, 0.26130258, 0.27577711)
    for t in getattr(preprocess, "transforms", []):
        if t.__class__.__name__ == "Resize":
            s = t.size
            size = int(s if isinstance(s, int) else s[0])
        if t.__class__.__name__ == "Normalize":
            mean, std = tuple(t.mean), tuple(t.std)
    as_t = lambda v: torch.tensor(v, device=device).view(1, 3, 1, 1)  # noqa: E731
    return ClipModel(name, model, tokenizer, size, as_t(mean), as_t(std), device)


def select_slices(gland_area: list[int], min_relative: float) -> list[int]:
    """Slices whose AI gland-mask area is >= ``min_relative`` x the largest."""
    a = np.asarray(gland_area, float)
    if a.max() <= 0:
        return list(range(len(a)))  # no gland mask: use all slices (flagged by caller)
    return [int(i) for i in np.flatnonzero(a >= min_relative * a.max())]
