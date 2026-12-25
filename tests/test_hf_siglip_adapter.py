"""HF SigLIP adapter on a tiny random model (no download, no gated weights)."""

import numpy as np
import pytest
import torch

transformers = pytest.importorskip("transformers")

from prostate_vlm.models.clip_adapters import ClipModel, _HFSiglip, _HFTokenizer  # noqa: E402


class _FakeTok:
    def __call__(self, texts, padding, truncation, max_length, return_tensors):
        assert padding == "max_length" and max_length == 16 and return_tensors == "pt"
        ids = torch.tensor([[(hash(t) + i) % 90 + 1 for i in range(max_length)] for t in texts])
        return transformers.BatchEncoding({"input_ids": ids})


def test_siglip_wrapper_shapes_and_normalization():
    cfg = transformers.SiglipConfig(
        text_config={
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 2,
            "vocab_size": 100,
            "max_position_embeddings": 16,
        },
        vision_config={
            "hidden_size": 32,
            "intermediate_size": 64,
            "num_hidden_layers": 1,
            "num_attention_heads": 2,
            "image_size": 32,
            "patch_size": 8,
        },
    )
    model = transformers.SiglipModel(cfg).eval()
    dev = torch.device("cpu")
    t = lambda v: torch.tensor(v).view(1, 3, 1, 1)  # noqa: E731
    cm = ClipModel(
        "tiny",
        _HFSiglip(model),
        _HFTokenizer(_FakeTok(), 16),
        32,
        t((0.5, 0.5, 0.5)),
        t((0.5, 0.5, 0.5)),
        dev,
    )
    img = cm.encode_images(np.random.default_rng(0).random((5, 3, 64, 64)).astype(np.float32))
    txt = cm.encode_texts(["a", "b", "c"])
    assert img.shape == (5, 32) and txt.shape == (3, 32)
    assert np.allclose(np.linalg.norm(img, axis=1), 1, atol=1e-4)
    assert np.allclose(np.linalg.norm(txt, axis=1), 1, atol=1e-4)
