"""One base seed for the whole project: 42 (decided 2026-12-22).

Anything that needs many seeds (scenarios, repeat training runs) derives them
from SEED, for example 42, 43, 44, and never picks its own.
"""

import random

import numpy as np
import torch

SEED = 42


def set_seed(seed: int = SEED) -> None:
    """Seed Python, NumPy and PyTorch so a run repeats exactly."""
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
