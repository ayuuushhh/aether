"""Bayesian leak finder: keep a trust for every guessed leak, update it after each reading.

The finder never sees a Scenario. It gets the mast wind and gas readings, nothing else.
"""

import math
from copy import copy
from dataclasses import dataclass

import torch

from aether.scenarios import GRID, LEAK_RANGE, STRENGTH_RANGE, T_END, D
from aether.solver import leak_source, read_at, run


@dataclass(frozen=True)
class Estimate:
    """The finder's answer, and how sure it is."""

    x: float
    y: float
    strength: float
    spread_x: float  # standard deviation of the trust
    spread_y: float
    x_range: tuple[float, float]  # holds the middle 90% of the trust
    y_range: tuple[float, float]


def update_log_trust(
    log_trust: torch.Tensor,
    pred: torch.Tensor,
    reading: float,
    noise_rel: float = 0.1,
    noise_floor: float = 0.5,
) -> torch.Tensor:
    """One Bayes update: new trust = old trust x how well each guess fits the reading.

    Args:
        log_trust: log of the trust in each guess so far, shape (spots, strengths).
        pred: gas each guess says the sensor should read, same shape.
        reading: what the sensor actually read.
        noise_rel, noise_floor: noise width is noise_rel * pred + noise_floor.

    Returns:
        New log trust, same shape. Not normalised.
    """
    sigma = noise_rel * pred + noise_floor
    # -log(sigma) must stay: sigma differs per guess, so it does not cancel
    return log_trust - 0.5 * ((reading - pred) / sigma) ** 2 - torch.log(sigma)


class BayesFinder:
    """Tests n_side x n_side leak spots, each at n_strengths strengths, against the readings."""

    def __init__(
        self,
        wind: tuple[float, float],  # (speed, direction in radians), taken as exact for now
        n_side: int = 24,
        n_strengths: int = 16,
        noise_rel: float = 0.1,  # the finder's belief about the sensor, not read from it
        noise_floor: float = 0.5,
        device: str | None = None,
    ) -> None:
        device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
        self.noise_rel, self.noise_floor = noise_rel, noise_floor

        lo, hi = LEAK_RANGE
        self._cell = (hi - lo) / n_side
        axis = lo + (torch.arange(n_side, dtype=torch.float64) + 0.5) * self._cell
        ys, xs = torch.meshgrid(axis, axis, indexing="ij")
        self.xs, self.ys = xs.flatten(), ys.flatten()  # (spots,)
        self.strengths = torch.linspace(*STRENGTH_RANGE, n_strengths, dtype=torch.float64)

        speed, direction = wind
        dx = 1 / GRID
        dtype = torch.float32 if device == "mps" else torch.float64  # the Mac GPU has no double
        source = leak_source(self.xs, self.ys, 1.0, (GRID, GRID), dx).to(device, dtype)
        maps = run(
            torch.zeros_like(source),
            speed * math.cos(direction),
            speed * math.sin(direction),
            D,
            dx,
            T_END,
            source=source,
        )
        self._unit_maps = maps.cpu().double()  # gas for a strength-1 leak, (spots, GRID, GRID)
        self.log_trust = torch.zeros(len(self.xs), n_strengths, dtype=torch.float64)

    def fresh(self) -> "BayesFinder":
        """Same gas maps, no readings yet. Skips the slow solve when the wind is the same."""
        new = copy(self)
        new.log_trust = torch.zeros_like(self.log_trust)
        return new

    def predict(self, x: float, y: float) -> torch.Tensor:
        """Gas every guess says a sensor at (x, y) should read, shape (spots, strengths)."""
        n = len(self.xs)
        at_x, at_y = torch.full((n,), x).double(), torch.full((n,), y).double()
        unit = read_at(self._unit_maps, at_x, at_y, dx=1 / GRID)  # (spots,)
        return unit[:, None] * self.strengths  # doubling the leak doubles the gas

    def update(self, x: float, y: float, reading: float | None) -> None:
        """Take in one reading at (x, y). A failed reading (None) teaches nothing."""
        if reading is None:
            return
        self.log_trust = update_log_trust(
            self.log_trust, self.predict(x, y), reading, self.noise_rel, self.noise_floor
        )

    def estimate(self) -> Estimate:
        """Trust-weighted mean leak, with its spread."""
        trust = torch.softmax(self.log_trust.flatten(), dim=0).reshape(self.log_trust.shape)
        per_spot = trust.sum(dim=1)
        x, y = (per_spot @ self.xs).item(), (per_spot @ self.ys).item()
        n_side = math.isqrt(len(self.xs))
        square = per_spot.reshape(n_side, n_side)  # (y, x)
        return Estimate(
            x=x,
            y=y,
            strength=(trust.sum(dim=0) @ self.strengths).item(),
            spread_x=(per_spot @ (self.xs - x) ** 2).sqrt().item(),
            spread_y=(per_spot @ (self.ys - y) ** 2).sqrt().item(),
            x_range=self._middle_90(square.sum(dim=0)),
            y_range=self._middle_90(square.sum(dim=1)),
        )

    def _middle_90(self, trust: torch.Tensor) -> tuple[float, float]:
        """Range holding the middle 90% of the trust along one axis, shape (n_side,).

        Each spot stands for its whole cell, so the range can end part-way through one.
        """
        below = torch.cat([torch.zeros(1, dtype=trust.dtype), trust.cumsum(0)])

        def point(share: float) -> float:
            i = int((below < share).sum()) - 1  # the cell where the running total passes share
            inside = (share - below[i]) / trust[i]
            return LEAK_RANGE[0] + (i + inside.item()) * self._cell

        return point(0.05), point(0.95)
