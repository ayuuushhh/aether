"""Draw the README localisation picture (light and dark): truth, 49 readings, reconstruction.

Gas is ink, on one scale in both maps. Orange is kept for the evidence and the answer.
The world and readings are the median case in notebooks/02-finder-stress-test.ipynb, section 9.
Run: python scripts/make_hero.py
"""

import torch
from brand import (
    MAGNIFIED,
    ON_MAP,
    THEMES,
    brackets,
    crosshair,
    dot,
    frame,
    heat,
    label,
    limit,
    page,
    sampled,
    save,
    text,
)

from aether.evaluate import evenly_spread, score
from aether.finder import BayesFinder, Estimate
from aether.scenarios import Scenario, make_scenario, simulate
from aether.sensors import SimSensors
from aether.style import INK

Reading = tuple[float, float, float | None]  # x, y, gas; None is a failed reading

SEED = 44  # the 15th best of 30 sites at 49 readings: a middling case, not a picked one
N = 7  # readings per side
CELL = 36  # smaller than the spacing: a reading holds at its point, not across the whole gap
H, SIDE, TOP = 484, 368, 72
LEFT = (44, 456, 868)  # left edge of each panel
TARGET = 0.05 * SIDE  # an estimate this close to the true source counts as found
GAS_TOP = 60  # gas at or above this is drawn at full strength; only cells beside the leak reach it


def level(gas: float) -> float:
    """Gas amount to 0..1. The power lifts weak gas, which would otherwise vanish."""
    return min(max(gas, 0) / GAS_TOP, 1) ** 0.45


def close_up(name: str, true: tuple[float, float], found: tuple[float, float]) -> list[str]:
    """Magnified view around the true source, in the corner of the last panel furthest from it."""
    th = THEMES[name]
    side, half, gap = 152, 24, 10  # size of the view, and half the width of the map area it shows
    right = true[0] < LEFT[2] + SIDE / 2  # source on the left: view goes on the right
    low = true[1] < TOP + SIDE / 2
    left = LEFT[2] + (SIDE - gap - side if right else gap)
    top = TOP + (SIDE - gap - side if low else gap)
    zoom = side / 2 / half
    cx, cy = left + side / 2, top + side / 2
    fx, fy = cx + (found[0] - true[0]) * zoom, cy + (found[1] - true[1]) * zoom
    # names go on the outer sides of the two markers, and the limit's name opposite the estimate
    above = fy <= cy
    est_y, true_y = (fy - 22, cy + 32) if above else (fy + 32, cy - 22)
    limit_y = top + side - 6 if above else top + 15
    # a background-coloured outline keeps names readable where they cross the dashed circle
    mid = f'text-anchor="middle" stroke="{th["bg"]}" stroke-width="5" paint-order="stroke"'
    near_x, out = (left, 1) if right else (left + side, -1)
    joins = "".join(
        f"M{true[0] + out * half:.1f} {true[1] + b * half:.1f}L{near_x:.1f} {cy + b * side / 2:.1f}"
        for b in (-1, 1)
    )
    return [
        f'<path d="{joins}" stroke="{th["muted"]}" stroke-width="0.8"/>',
        brackets(*true, half, th["ink"]),
        crosshair(*found, name, scale=ON_MAP),
        f'<rect x="{left}" y="{top}" width="{side}" height="{side}" fill="{th["bg"]}" stroke="{th["muted"]}" stroke-width="0.8"/>',
        limit(cx, cy, TARGET * zoom, th["muted"]),
        crosshair(cx, cy, name, "ink", MAGNIFIED),
        crosshair(fx, fy, name, scale=MAGNIFIED),
        text(fx, est_y, "Estimate", th["ink"], 15, mid),
        text(cx, true_y, "True source", th["ink"], 15, mid),
        text(cx, limit_y, "5% of site width", th["ink"], 15, mid),
    ]


def gas_panel(gas: torch.Tensor, left: float, name: str) -> list[str]:
    n = gas.shape[-1]
    step = SIDE / n
    out = []
    for j in range(n):
        for i in range(n):
            v = level(gas[j, i].item())
            if v > 0.06:
                x, y = left + (i + 0.5) * step, TOP + (j + 0.5) * step
                out.append(dot(x, y, 0.5 + 2.2 * v, THEMES[name]["ink"], 0.2 + 0.8 * v))
    return out


def svg(
    name: str,
    world: Scenario,
    truth: torch.Tensor,
    readings: list[Reading],
    rebuilt: torch.Tensor,
    answer: Estimate,
) -> str:
    th = THEMES[name]
    ink = th["ink"]

    def at(panel: int, x: float, y: float) -> tuple[float, float]:
        return LEFT[panel] + x * SIDE, TOP + y * SIDE

    out = []
    titles = ("Ground truth, withheld", "Sensor readings", "Reconstruction")
    for x, title in zip(LEFT, titles, strict=True):
        out.append(text(x, 46, title, ink, 20, 'font-weight="500"'))

    out += gas_panel(truth, LEFT[0], name)
    out += gas_panel(rebuilt, LEFT[2], name)

    out += [sampled(*at(0, x, y), name) for x, y, _ in readings]

    strongest = max(r for *_, r in readings if r is not None)
    for x, y, r in readings:
        px, py = at(1, x, y)
        # close to linear, so readings that are mostly noise stay near the background
        v = 0 if r is None else (max(r, 0) / strongest) ** 0.8
        out.append(
            f'<rect x="{px - CELL / 2:.1f}" y="{py - CELL / 2:.1f}" width="{CELL}" height="{CELL}" '
            f'fill="{heat(v, name)}" stroke="{th["rule"]}"/>'
        )
        value = "–" if r is None else f"{round(r, 1) + 0:.1f}".replace("-", "−")
        colour = th["muted"] if r is None else INK if v > 0.5 else ink  # dark on bright
        out.append(text(px, py + 6, value, colour, 15, 'text-anchor="middle"'))

    leak, found = at(0, world.leak_x, world.leak_y), at(2, answer.x, answer.y)
    out += [
        crosshair(*leak, name, "ink", ON_MAP),
        label(leak[0], leak[1] - 26, "True source", name),
    ]
    out += close_up(name, at(2, world.leak_x, world.leak_y), found)
    out += [frame(x, TOP, SIDE, SIDE, th["rule"]) for x in LEFT]

    description = (
        "One simulated site: the true gas field and source with 49 measuring points marked, the sensor readings, "
        "and the gas field and source reconstructed from those readings."
    )
    return page(name, H, description, out)


def investigate(seed: int = SEED, n: int = N) -> tuple[Scenario, list[Reading], BayesFinder]:
    """The investigation shown: world, readings and the finder after every reading."""
    world = make_scenario(seed)
    sensors = SimSensors(world)
    finder = BayesFinder(sensors.mast_wind())
    readings = [(x, y, sensors.gas(x, y)) for x, y in evenly_spread(n, n)]
    for reading in readings:
        finder.update(*reading)
    return world, readings, finder


def rebuilt_gas(finder: BayesFinder) -> torch.Tensor:
    """The finder's gas map: every guess's map, averaged by how much it is trusted. (64, 64)"""
    trust = torch.softmax(finder.log_trust.flatten(), 0).reshape(finder.log_trust.shape)
    return torch.einsum("s,shw->hw", trust @ finder.strengths, finder._unit_maps)


if __name__ == "__main__":
    world, readings, finder = investigate()
    answer = finder.estimate()
    failed = sum(r is None for *_, r in readings)
    print(f"seed {SEED}: error {score(world, answer).error:.3f}, {failed} failed readings")
    truth, rebuilt = simulate(world), rebuilt_gas(finder)
    save("localisation", lambda name: svg(name, world, truth, readings, rebuilt, answer))
