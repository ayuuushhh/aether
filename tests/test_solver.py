"""Tests for the gas solver, written before the code (test-first)."""

import torch

from aether.seed import set_seed
from aether.solver import diffusion_rate

torch.set_default_dtype(torch.float64)  # exact-answer checks need double precision


def test_diffusion_hand_example():
    """One unit of gas in the centre of a 3x3 grid spreads to its four side neighbours. Analytical verified."""
    c = torch.zeros(1, 3, 3)
    c[0, 1, 1] = 1.0
    expected = torch.tensor(
        [
            [
                [0.0, 0.1, 0.0],  # sides: 0.1 x 1; corners touch the centre only at a point
                [0.1, -0.4, 0.1],  # centre: 0.1 x (0 - 4 x 1)
                [0.0, 0.1, 0.0],
            ]
        ]
    )
    assert torch.allclose(diffusion_rate(c, D=0.1, dx=1.0), expected)


def test_diffusion_keeps_total_away_from_edges():
    """Gas far from the edges only moves between cells, so the total change is zero."""
    set_seed()
    c = torch.zeros(2, 64, 64)
    c[:, 20:44, 20:44] = torch.rand(2, 24, 24)  # edge cells stay empty
    dx = 1 / 64
    total_change = diffusion_rate(c, D=0.004, dx=dx).sum(dim=(1, 2)) * dx * dx  # (B,)
    assert torch.allclose(total_change, torch.zeros(2), atol=1e-12)


def test_diffusion_loses_gas_at_the_edge():
    """Gas in a corner leaks into the clean air outside through its two edges."""
    c = torch.zeros(1, 4, 4)
    c[0, 0, 0] = 1.0
    total_change = diffusion_rate(c, D=0.1, dx=1.0).sum()
    assert torch.isclose(total_change, torch.tensor(-0.2))  # 2 edges x 0.1 x (1 - 0)
