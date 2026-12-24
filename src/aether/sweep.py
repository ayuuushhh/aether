"""Stress test for the leak finder: more or fewer readings, more failures, a wrong noise belief.

Try it: python -m aether.sweep --scenarios 2 --csv sweep.csv
"""

import argparse
import csv
import random
from dataclasses import astuple, dataclass

import torch

from aether.evaluate import evenly_spread, score
from aether.finder import BayesFinder
from aether.scenarios import Scenario, make_scenario
from aether.seed import SEED
from aether.sensors import SimSensors

# readings: (nx, ny)
GRIDS = {6: (3, 2), 12: (4, 3), 20: (5, 4), 25: (5, 5), 30: (6, 5), 42: (7, 6)}
GRIDS |= {n * n: (n, n) for n in (3, 4, 6, 7)}  # square grids, so only the spacing changes
Reading = tuple[float, float, float | None]


@dataclass(frozen=True)
class Setting:
    readings: int = 20
    fail_rate: float = 0.1
    belief: float = 1.0  # noise the finder assumes, as a multiple of the true noise


# one thing changes at a time, from the default
SETTINGS = [Setting(readings=n) for n in GRIDS]
SETTINGS += [Setting(fail_rate=0.0), Setting(fail_rate=0.2)]
SETTINGS += [Setting(belief=0.5), Setting(belief=2.0)]

COLUMNS = ["seed", "wind", "readings", "fail_rate", "belief", "error"]
COLUMNS += ["x_covered", "y_covered", "x_width", "y_width"]


def drop_some(readings: list[Reading], fail_rate: float, seed: int) -> list[Reading]:
    """Fail some readings and leave the rest untouched.

    Whatever fails at a low rate also fails at a higher one, so rates differ in nothing else.
    """
    rng = random.Random(f"{seed}:failures")
    return [(x, y, None if rng.random() < fail_rate else r) for x, y, r in readings]


def sweep_one(scenario: Scenario, exact_wind: bool = False) -> list[list]:
    """One row per setting. The gas maps are solved once and reused."""
    finder, taken = None, {}
    for n, grid in GRIDS.items():
        sensors = SimSensors(scenario, fail_rate=0.0, wind_noise=not exact_wind)
        wind = sensors.mast_wind()  # the same every time: each SimSensors restarts its stream
        finder = finder or BayesFinder(wind)
        taken[n] = [(x, y, sensors.gas(x, y)) for x, y in evenly_spread(*grid)]

    rows = []
    for s in SETTINGS:
        finder.log_trust = torch.zeros_like(finder.log_trust)
        finder.noise_rel, finder.noise_floor = 0.1 * s.belief, 0.5 * s.belief
        for x, y, r in drop_some(taken[s.readings], s.fail_rate, scenario.seed):
            finder.update(x, y, r)
        e = finder.estimate()
        result = score(scenario, e)
        widths = [f"{hi - lo:.4f}" for lo, hi in (e.x_range, e.y_range)]
        covered = [int(result.x_covered), int(result.y_covered)]
        wind_name = "exact" if exact_wind else "mast"
        rows.append([scenario.seed, wind_name, *astuple(s), f"{result.error:.4f}"])
        rows[-1] += [*covered, *widths]
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Stress test the leak finder.")
    parser.add_argument("--scenarios", type=int, default=2)
    parser.add_argument("--first-seed", type=int, default=SEED, help="lets a big run be split up")
    parser.add_argument("--exact-wind", action="store_true", help="give the finder the true wind")
    parser.add_argument("--csv", required=True)
    args = parser.parse_args()
    with open(args.csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(COLUMNS)
        for seed in range(args.first_seed, args.first_seed + args.scenarios):
            writer.writerows(sweep_one(make_scenario(seed), args.exact_wind))
            f.flush()
            print(f"seed {seed} done", flush=True)


if __name__ == "__main__":
    main()
