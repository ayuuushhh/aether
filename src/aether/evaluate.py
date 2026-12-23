"""Scoring side: runs a finder on pretend worlds and compares it with the hidden truth.

Try it: python -m aether.evaluate --scenarios 5
"""

import argparse
import csv
import math
from dataclasses import dataclass

from aether.finder import BayesFinder, Estimate
from aether.scenarios import Scenario, make_scenario
from aether.seed import SEED
from aether.sensors import Sensors, SimSensors

CSV_COLUMNS = ["seed", "wind", "found_x", "found_y", "error", "x_covered", "y_covered"]
TARGET = 0.05  # found = within 5% of the site width


@dataclass(frozen=True)
class Score:
    error: float  # distance to the true leak; the site is 1 wide, so also a share of its width
    x_covered: bool  # is the truth inside the 90% range?
    y_covered: bool


def evenly_spread(nx: int = 5, ny: int = 4) -> list[tuple[float, float]]:
    """Reading spots on an nx x ny grid over the whole site."""
    return [((i + 0.5) / nx, (j + 0.5) / ny) for j in range(ny) for i in range(nx)]


def find_leak(sensors: Sensors, spots: list[tuple[float, float]]) -> Estimate:
    """Read each spot, then answer. Gets only the sensors, never the scenario."""
    finder = BayesFinder(sensors.mast_wind())
    for x, y in spots:
        finder.update(x, y, sensors.gas(x, y))
    return finder.estimate()


def highest_reading(sensors: Sensors, spots: list[tuple[float, float]]) -> tuple[float, float]:
    """The simplest rival: answer with the spot that read the most gas. Ignores the wind."""
    sensors.mast_wind()  # unused, but keeps the sensor noise the same as in find_leak
    readings = [(sensors.gas(x, y), (x, y)) for x, y in spots]
    return max((r, spot) for r, spot in readings if r is not None)[1]


def score(scenario: Scenario, e: Estimate) -> Score:
    return Score(
        error=math.hypot(e.x - scenario.leak_x, e.y - scenario.leak_y),
        x_covered=e.x_range[0] <= scenario.leak_x <= e.x_range[1],
        y_covered=e.y_range[0] <= scenario.leak_y <= e.y_range[1],
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Find leaks from evenly spread readings.")
    parser.add_argument("--scenarios", type=int, default=5)
    parser.add_argument("--first-seed", type=int, default=SEED, help="lets a big run be split up")
    parser.add_argument("--grid", type=int, nargs=2, default=(5, 4), help="readings across, down")
    parser.add_argument("--exact-wind", action="store_true", help="give the finder the true wind")
    parser.add_argument("--csv", help="also save one row per scenario to this file")
    args = parser.parse_args()

    scores, rows = [], []
    print("seed  true leak      found leak     error  90% range holds x, y")
    for seed in range(args.first_seed, args.first_seed + args.scenarios):
        scenario = make_scenario(seed)
        sensors = SimSensors(scenario, wind_noise=not args.exact_wind)
        e = find_leak(sensors, evenly_spread(*args.grid))
        s = score(scenario, e)
        scores.append(s)
        wind = "exact" if args.exact_wind else "mast"
        rows.append([seed, wind, f"{e.x:.3f}", f"{e.y:.3f}", f"{s.error:.3f}"])
        rows[-1] += [int(s.x_covered), int(s.y_covered)]
        print(
            f"{seed:4}  {scenario.leak_x:.3f}, {scenario.leak_y:.3f}   {e.x:.3f}, {e.y:.3f}   "
            f"{s.error:.3f}  {'yes' if s.x_covered else 'no'}, {'yes' if s.y_covered else 'no'}",
            flush=True,
        )

    if args.csv:
        with open(args.csv, "w", newline="") as f:
            csv.writer(f).writerows([CSV_COLUMNS, *rows])

    n = len(scores)
    found = sum(s.error <= TARGET for s in scores)
    covered = sum(s.x_covered + s.y_covered for s in scores)
    print(f"\nfound within {TARGET:.0%} of the site: {found} of {n} ({found / n:.0%})")
    print(f"median error: {sorted(s.error for s in scores)[n // 2]:.3f}")
    print(f"90% ranges that held the truth: {covered} of {2 * n} ({covered / (2 * n):.0%})")


if __name__ == "__main__":
    main()
