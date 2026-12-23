"""Sensors: the only way any method learns about the world (named Platform until 22 Dec).

A gas sensor that can be sent anywhere on the site, and a wind sensor at one fixed spot (the
mast). SimSensors is the simulated version; recorded data or a drone can replace it later.
"""

import math
import random
from typing import Protocol, runtime_checkable

import torch

from aether.scenarios import GRID, Scenario, simulate
from aether.solver import read_at


@runtime_checkable
class Sensors(Protocol):
    """Anything with these two methods is a set of sensors."""

    def gas(self, x: float, y: float) -> float | None:
        """Gas reading at (x, y) on the 1 x 1 site, or None if the reading failed."""
        ...

    def mast_wind(self) -> tuple[float, float]:
        """Wind at the mast: (speed, direction in radians it blows toward)."""
        ...


class SimSensors:
    """Simulated sensors for one scenario. Holds the hidden truth; hands out only readings."""

    def __init__(
        self,
        scenario: Scenario,
        noise_rel: float = 0.1,
        noise_floor: float = 0.5,  # acts as a detection limit (PROGRESS, 22 Dec)
        fail_rate: float = 0.1,  # an assumption, not a sourced figure; tested at 0, 10, 20%
        wind_noise: bool = True,
    ) -> None:
        self._scenario = scenario
        self._truth = simulate(scenario)[None]  # (1, H, W)
        self._noise_rel, self._noise_floor, self._fail_rate = noise_rel, noise_floor, fail_rate
        self._wind_noise = wind_noise
        self._rng = random.Random(f"{scenario.seed}:sensors")  # own stream, apart from the recipe's

    def gas(self, x: float, y: float) -> float | None:
        if not (0 <= x <= 1 and 0 <= y <= 1):
            raise ValueError(f"({x}, {y}) is off the site")
        if self._rng.random() < self._fail_rate:
            return None
        xy = torch.tensor([[x], [y]], dtype=torch.float64)
        true = read_at(self._truth, xy[0], xy[1], dx=1 / GRID).item()
        return true + self._rng.gauss(0, self._noise_rel * true + self._noise_floor)

    def mast_wind(self) -> tuple[float, float]:
        speed, direction = self._scenario.wind_speed, self._scenario.wind_dir
        # always draw, so switching wind noise off leaves the gas noise unchanged
        speed_noise, dir_noise = self._rng.gauss(0, 0.05), self._rng.gauss(0, math.radians(5))
        if not self._wind_noise:
            return speed, direction
        speed *= 1 + speed_noise
        direction = (direction + dir_noise) % (2 * math.pi)
        return speed, direction
