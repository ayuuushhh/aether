"""Scenario recipes: one seed picks one pretend world (level 1: one steady leak, steady wind).

A Scenario is the hidden truth. Only the simulated sensors and the scorer are handed it; the leak
finder never is (decided 2026-12-22).
"""

import math
import random
from dataclasses import dataclass

import torch

from aether.solver import leak_source, run

GRID = 64  # cells per side; the site is 1 x 1
D = 0.004  # mixing, fixed and known to every method at level 1
T_END = 5.0  # every plume in these ranges has settled by then (PROGRESS, 22 Dec)
LEAK_RANGE = (0.2, 0.8)  # keeps leaks clear of the edges
STRENGTH_RANGE = (0.5, 2.0)
WIND_SPEED_RANGE = (0.3, 0.6)


@dataclass(frozen=True)
class Scenario:
    """The full recipe for one world. Frozen, so the truth can't change mid-run."""

    seed: int
    leak_x: float
    leak_y: float
    strength: float
    wind_speed: float
    wind_dir: float  # radians the wind blows toward: 0 = right, pi/2 = down (y grows downward)


def make_scenario(seed: int) -> Scenario:
    """Draw one recipe. Instant: no solver run.

    Uses its own generator, so the same seed gives the same world whatever ran before.
    """
    rng = random.Random(seed)
    return Scenario(
        seed=seed,
        leak_x=rng.uniform(*LEAK_RANGE),
        leak_y=rng.uniform(*LEAK_RANGE),
        strength=rng.uniform(*STRENGTH_RANGE),
        wind_speed=rng.uniform(*WIND_SPEED_RANGE),
        wind_dir=rng.uniform(0, 2 * math.pi),
    )


def simulate(scenario: Scenario) -> torch.Tensor:
    """Run one scenario to T_END: the true, settled gas map. Hidden truth.

    Returns:
        Gas in each cell, shape (GRID, GRID), double precision.
    """
    dx = 1 / GRID
    ux = scenario.wind_speed * math.cos(scenario.wind_dir)  # + = right
    uy = scenario.wind_speed * math.sin(scenario.wind_dir)  # + = down
    source = leak_source(
        torch.tensor([scenario.leak_x], dtype=torch.float64),
        torch.tensor([scenario.leak_y], dtype=torch.float64),
        scenario.strength,
        (GRID, GRID),
        dx,
    )
    c = torch.zeros(1, GRID, GRID, dtype=torch.float64)
    return run(c, ux, uy, D, dx, T_END, source=source)[0]
