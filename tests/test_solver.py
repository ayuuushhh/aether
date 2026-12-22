"""Tests for the gas solver, written before the code (test-first)."""

import torch

from aether.seed import set_seed
from aether.solver import diffusion_rate, wind_rate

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


def test_wind_right_hand_example():
    """At C = 1 the correction vanishes: plain upwind, wind blowing right."""
    c = torch.tensor([[[10.0, 4.0, 2.0]]])
    expected = torch.tensor([[[-5.0, 3.0, 1.0]]])  # fluxes 0, 5, 2, 1: in - out per cell
    assert torch.allclose(wind_rate(c, ux=0.5, uy=0.0, dx=1.0, dt=2.0), expected)  # C = 0.5*2/1


def test_wind_left_hand_example():
    """At C = 1, wind blowing left takes gas from the right-hand cell at each border."""
    c = torch.tensor([[[10.0, 4.0, 2.0]]])
    expected = torch.tensor([[[-3.0, -1.0, -1.0]]])  # fluxes -5, -2, -1, 0
    assert torch.allclose(wind_rate(c, ux=-0.5, uy=0.0, dx=1.0, dt=2.0), expected)


def test_wind_down_hand_example():
    """At C = 1, wind blowing down works the same way along a column."""
    c = torch.tensor([[[10.0], [4.0], [2.0]]])
    expected = torch.tensor([[[-5.0], [3.0], [1.0]]])
    assert torch.allclose(wind_rate(c, ux=0.0, uy=0.5, dx=1.0, dt=2.0), expected)


def test_wind_keeps_total_with_varying_wind():
    """Wind that changes across the site still only moves gas between cells."""
    set_seed()
    c = torch.zeros(2, 64, 64)
    c[:, 20:44, 20:44] = torch.rand(2, 24, 24)  # edge cells stay empty
    ux = torch.randn(2, 64, 65)  # one value per left-right border or edge
    uy = torch.randn(2, 65, 64)
    dx = 1 / 64
    dt = 0.5 * dx / max(ux.abs().max(), uy.abs().max()).item()
    total_change = wind_rate(c, ux, uy, dx, dt).sum(dim=(1, 2)) * dx * dx  # (B,)
    assert torch.allclose(total_change, torch.zeros(2), atol=1e-12)


def test_wind_limited_hand_example():
    """Gas falling 12, 10, 4: the border after the 10 uses 9.1, not 10."""
    c = torch.tensor([[[12.0, 10.0, 4.0]]])
    # C = 0.4. Border values 0, 12 (12 is a peak: no correction), 9.1, 2.56; fluxes are 0.5 x those
    expected = torch.tensor([[[-6.0, 1.45, 3.27]]])
    assert torch.allclose(wind_rate(c, ux=0.5, uy=0.0, dx=1.0, dt=0.8), expected)


def _carry(c0: torch.Tensor, steps: int, dt: float) -> torch.Tensor:
    """Forward Euler with wind only (ux = 1, dx = 1): moves gas steps * dt cells right."""
    c = c0.clone()
    for _ in range(steps):
        c = c + dt * wind_rate(c, ux=1.0, uy=0.0, dx=1.0, dt=dt)
    return c


def test_wind_keeps_smooth_bump_shape():
    """A smooth bump carried 40 cells keeps its shape (plain upwind: 64% off)."""
    x = torch.arange(120.0)
    c0 = torch.exp(-(((x - 20) / 4) ** 2)).reshape(1, 1, 120)
    exact = torch.exp(-(((x - 60) / 4) ** 2)).reshape(1, 1, 120)
    c = _carry(c0, steps=100, dt=0.4)  # C = 0.4, 100 steps = 40 cells
    shape_error = (c - exact).abs().sum() / exact.sum()
    assert shape_error < 0.2  # 13.5% in the 1D check of 22 Dec


def test_wind_never_makes_negative_gas():
    """A sharp block carried by wind never dips below zero (central would)."""
    c0 = torch.zeros(1, 1, 120)
    c0[0, 0, 17:23] = 1.0
    c = _carry(c0, steps=100, dt=0.4)
    assert c.min() >= -1e-12
