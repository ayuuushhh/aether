"""Tests for the gas solver, written before the code (test-first)."""

import math

import torch

from aether.seed import set_seed
from aether.solver import diffusion_rate, leak_source, read_at, run, safe_dt, step, wind_rate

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


def test_safe_dt_hand_example():
    """80% of the tightest limit: here mixing, dx^2 / 4D = 0.0153, beats wind, dx / u = 0.0313."""
    dt = safe_dt(ux=0.5, uy=0.0, D=0.004, dx=1 / 64)
    assert abs(dt - 0.8 * (1 / 64) ** 2 / (4 * 0.004)) < 1e-12


def test_safe_dt_wind_sets_it():
    """With no mixing the strongest wind sets the step, whatever its sign."""
    assert abs(safe_dt(ux=0.5, uy=-1.0, D=0.0, dx=1 / 64) - 0.8 / 64) < 1e-12


def test_run_never_makes_negative_gas_in_diagonal_wind():
    """The case that broke one-pass stepping: diagonal wind, no mixing."""
    c = torch.zeros(1, 64, 64)
    c[0, 10:18, 10:18] = 1.0
    c = run(c, ux=0.35, uy=0.35, D=0.0, dx=1 / 64, t_end=1.0)
    assert c.min() >= -1e-12


def test_run_keeps_total_over_many_steps():
    """No leak and gas far from the edges: the total never changes."""
    set_seed()
    c0 = torch.zeros(2, 64, 64)
    c0[:, 24:40, 24:40] = torch.rand(2, 16, 16)
    c = run(c0, ux=0.2, uy=-0.1, D=0.001, dx=1 / 64, t_end=0.2)
    assert torch.allclose(c.sum(dim=(1, 2)), c0.sum(dim=(1, 2)), atol=1e-12)


def _blob(x0: float, y0: float, width_sq: float, amplitude: float) -> torch.Tensor:
    """Round blob of gas on the 64 x 64 unit square, sampled at cell centres, (1, 64, 64)."""
    centres = (torch.arange(64.0) + 0.5) / 64
    y, x = torch.meshgrid(centres, centres, indexing="ij")
    return (amplitude * torch.exp(-((x - x0) ** 2 + (y - y0) ** 2) / (2 * width_sq)))[None]


def _blob_error(ux: float, uy: float) -> float:
    """Run a blob for t = 0.5 and compare with the exact answer: slid by u t, width^2 + 2 D t."""
    D, t, w0 = 0.004, 0.5, 0.05**2
    c0 = _blob(0.3, 0.3, w0, 1.0)
    exact = _blob(0.3 + ux * t, 0.3 + uy * t, w0 + 2 * D * t, w0 / (w0 + 2 * D * t))
    c = run(c0, ux, uy, D, dx=1 / 64, t_end=t)
    return ((c - exact).abs().sum() / exact.abs().sum()).item()


def test_run_matches_exact_blob_wind_right():
    """Wind plus mixing on a round blob matches the exact answer within 2% (0.73% on 22 Dec)."""
    assert _blob_error(ux=0.5, uy=0.0) < 0.02


def test_run_matches_exact_blob_wind_diagonal():
    """Diagonal wind still matches within 2% (0.95% on 22 Dec; upwind alone read 23.5% low)."""
    assert _blob_error(ux=0.35, uy=0.35) < 0.02


def test_run_swaps_which_direction_goes_first():
    """Mirror-image wind on a mirror-image blob: swapping the order keeps it far more even."""
    centres = (torch.arange(64.0) + 0.5) / 64
    ux = (0.2 + 0.3 * centres)[None, :, None].expand(1, 64, 65)  # stronger lower down, (1, 64, 65)
    uy = (0.2 + 0.3 * centres)[None, None, :].expand(1, 65, 64)  # stronger further right, (1, 65, 64)
    D, dx, t_end = 0.004, 1 / 64, 0.5
    c0 = _blob(0.3, 0.3, 0.05**2, 1.0)

    n_steps = math.ceil(t_end / safe_dt(ux, uy, D, dx))
    c_x_first = c0
    for _ in range(n_steps):
        c_x_first = step(c_x_first, ux, uy, D, dx, t_end / n_steps, x_first=True)
    c_swapped = run(c0, ux, uy, D, dx, t_end)

    def lopsided(c: torch.Tensor) -> float:
        return ((c[0] - c[0].T).abs().sum() / c.sum()).item()  # 0 if mirror-symmetric

    assert lopsided(c_swapped) < 0.5 * lopsided(c_x_first)


def test_leak_shares_hand_example():
    # Centre of cell (row 1, col 1) is at (1.5, 1.5). Leak 0.3 across and 0.6 down from it.
    S = leak_source(torch.tensor([1.8]), torch.tensor([2.1]), strength=1.0, shape=(4, 4), dx=1.0)
    expected = torch.zeros(1, 4, 4)
    expected[0, 1, 1], expected[0, 1, 2] = 0.28, 0.12
    expected[0, 2, 1], expected[0, 2, 2] = 0.42, 0.18
    assert torch.allclose(S, expected, atol=1e-12)


def test_leak_shares_add_to_strength_anywhere():
    set_seed()
    dx = 1 / 64
    x, y = torch.rand(8), torch.rand(8)  # anywhere on the site, edges included
    strength = torch.rand(8) + 0.5
    S = leak_source(x, y, strength, shape=(64, 64), dx=dx)
    assert torch.allclose(S.sum(dim=(1, 2)) * dx * dx, strength, atol=1e-12)


def test_leak_strength_1_for_2_seconds_adds_2():
    dx = 1 / 64
    S = leak_source(torch.tensor([0.4]), torch.tensor([0.55]), strength=1.0, shape=(64, 64), dx=dx)
    c = step(torch.zeros(1, 64, 64), 0.0, 0.0, D=0.0, dx=dx, dt=2.0, source=S)
    assert abs(c.sum().item() * dx * dx - 2.0) < 1e-12


def test_run_with_leak_adds_strength_times_time():
    dx = 1 / 64
    S = leak_source(torch.tensor([0.4]), torch.tensor([0.5]), strength=1.0, shape=(64, 64), dx=dx)
    c = run(torch.zeros(1, 64, 64), 0.05, 0.02, D=0.001, dx=dx, t_end=2.0, source=S)
    assert abs(c.sum().item() * dx * dx - 2.0) < 1e-6  # gas stays clear of the edges


def test_reading_has_a_slope_with_leak_position():
    dx = 1 / 64
    x = torch.tensor([0.3], requires_grad=True)
    S = leak_source(x, torch.tensor([0.5]), strength=1.0, shape=(64, 64), dx=dx)
    c = run(torch.zeros(1, 64, 64), 0.3, 0.0, D=0.004, dx=dx, t_end=0.3, source=S)
    c[0, 32, 30].backward()  # a reading a little downwind
    assert torch.isfinite(x.grad).all() and x.grad.abs().item() > 0


def test_read_at_blends_the_4_nearest_cells():
    # Same spot as the leak hand example: 0.3 across, 0.6 down from the centre of (row 1, col 1).
    c = torch.zeros(1, 4, 4)
    c[0, 1, 1], c[0, 1, 2], c[0, 2, 1], c[0, 2, 2] = 10.0, 4.0, 8.0, 2.0
    reading = read_at(c, torch.tensor([1.8]), torch.tensor([2.1]), dx=1.0)
    assert torch.allclose(reading, torch.tensor([7.0]), atol=1e-12)  # 2.8 + 0.48 + 3.36 + 0.36
