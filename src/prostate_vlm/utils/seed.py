"""Deterministic seeding across Python, NumPy and (if installed) PyTorch."""

from __future__ import annotations

import logging
import os
import random

import numpy as np

logger = logging.getLogger(__name__)


def seed_everything(seed: int, deterministic: bool = False) -> None:
    """Seed all random number generators used by the project.

    Args:
        seed: Non-negative integer seed.
        deterministic: If True and PyTorch is installed, request deterministic
            algorithms (slower; some CUDA ops only warn when no deterministic
            implementation exists). Full bitwise reproducibility on GPU is not
            guaranteed across hardware or library versions.

    Note:
        ``PYTHONHASHSEED`` is set for child processes (e.g. DataLoader workers
        on spawn-based platforms such as Windows); it cannot change hashing in
        the already-running interpreter.
    """
    if seed < 0:
        raise ValueError(f"seed must be non-negative, got {seed}")
    random.seed(seed)
    np.random.seed(seed % (2**32))
    os.environ["PYTHONHASHSEED"] = str(seed)

    try:
        import torch
    except ImportError:
        logger.debug("PyTorch not installed; seeded Python and NumPy only")
        return

    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if deterministic:
        # Required by cuBLAS for deterministic matmuls on CUDA >= 10.2.
        os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
        torch.use_deterministic_algorithms(True, warn_only=True)


def seed_worker(worker_id: int) -> None:
    """``worker_init_fn`` for ``torch.utils.data.DataLoader``.

    Derives NumPy/Python seeds from the per-worker torch seed so augmentation
    differs across workers but is reproducible across runs.
    """
    import torch

    worker_seed = torch.initial_seed() % (2**32)
    np.random.seed(worker_seed)
    random.seed(worker_seed)
