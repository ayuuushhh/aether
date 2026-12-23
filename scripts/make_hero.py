"""Draw the README localisation picture (light and dark): truth, 25 readings, reconstruction.

Gas is ink, on one scale in both maps. Orange is kept for the evidence and the answer.
The world and readings are the median case in notebooks/02-finder-stress-test.ipynb, section 7.
Run: python scripts/make_hero.py
"""

from pathlib import Path

import torch
from make_banner import SANS, THEMES

from aether.evaluate import evenly_spread, score
from aether.finder import BayesFinder
from aether.scenarios import make_scenario, simulate
from aether.sensors import SimSensors
from aether.style import INK

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
SEED = 60  # the 15th best of 30 sites at 25 readings: a middling case, not a picked one
N = 5  # readings per side: equal both ways, so each stands for a square patch of the site
W, H, SIDE, TOP = 1280, 484, 368, 72
LEFT = (44, 456, 868)  # left edge of each panel
TARGET = 0.05 * SIDE  # an estimate this close to the true source counts as found
ON_MAP, MAGNIFIED = 0.5, 0.85  # markers on the map are smaller than the same markers magnified
GAS_TOP = 20  # gas at or above this is drawn at full strength; only cells beside the leak reach it
# Background to strongest. Brightness only ever goes one way, so it also reads in greyscale
HEAT = {
    "dark": ("#0B0D10", "#33130E", "#8C2614", "#DB441F", "#FF6A2B"),
    "light": ("#FAFAF8", "#FFE3B8", "#FFB04A", "#F2682A", "#E0401A"),
}


def heat(v: float, name: str) -> str:
    """Accent colour for v in 0 to 1."""
    stops = [[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in HEAT[name]]
    t = min(max(v, 0), 1) * (len(stops) - 1)
    k = min(int(t), len(stops) - 2)
    a, b = stops[k], stops[k + 1]
    return "#" + "".join(f"{round(p + (q - p) * (t - k)):02X}" for p, q in zip(a, b, strict=True))


def level(gas: float) -> float:
    """Gas amount to 0..1. The power lifts weak gas, which would otherwise vanish."""
    return min(max(gas, 0) / GAS_TOP, 1) ** 0.45


def dot(x: float, y: float, r: float, fill: str, opacity: float = 1) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>'


def accent(name: str) -> str:
    """The gradient from the banner bar, for use as url(#accent)."""
    return (
        '<defs><linearGradient id="accent" x1="0" x2="1" y1="0" y2="0">'
        '<stop offset="0" stop-color="#E0301E"/><stop offset="0.5" stop-color="#FF6A2B"/>'
        f'<stop offset="1" stop-color="{THEMES[name]["bar_end"]}"/></linearGradient></defs>'
    )


def text(x: float, y: float, s: str, fill: str, size: int = 18, extra: str = "") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SANS}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'


def limit(x: float, y: float, r: float, colour: str) -> str:
    """The 5% limit: dashed and thin, because it is a distance and not a point."""
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="{colour}" '
        'stroke-width="1" stroke-dasharray="4 5"/>'
    )


def crosshair(
    x: float, y: float, name: str, colour: str = "accent", scale: float = 1
) -> str:
    """One located point: "ink" for the true source, "accent" for what AETHER estimates or picks.

    The banner's source marker, a little larger: thin ring, open centre, four short ticks.
    """
    r, near, far = 9 * scale, 12 * scale, 19 * scale  # ring radius, then where each tick starts and ends
    ticks = "".join(
        f"M{x + a * near:.1f} {y + b * near:.1f}L{x + a * far:.1f} {y + b * far:.1f}"
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
    )
    th = THEMES[name]
    circle = f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none"'
    halo, line = (
        f'{circle} stroke="{c}" stroke-width="{w}"/><path d="{ticks}" stroke="{c}" stroke-width="{w}"/>'
        for c, w in ((th["bg"], 4.5), (th[colour], 1.3 if scale == ON_MAP else 1.6))
    )
    # the background-coloured halo keeps the thin lines readable on top of gas
    return dot(x, y, r, th["bg"], 0.8) + halo + line + dot(x, y, 1.6 * scale, th[colour])


def brackets(x: float, y: float, half: float, colour: str) -> str:
    """Four open corners of a square around (x, y)."""
    arm = 8
    path = "".join(
        f"M{x + a * half:.1f} {y + b * (half - arm):.1f}V{y + b * half:.1f}H{x + a * (half - arm):.1f}"
        for a in (-1, 1)
        for b in (-1, 1)
    )
    return f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.6"/>'


def close_up(name: str, true: tuple[float, float], found: tuple[float, float]) -> list[str]:
    """Magnified view around the true source, in the corner of the last panel furthest from it."""
    th = THEMES[name]
    side, half, gap = 168, 24, 10  # size of the view, and half the width of the map area it shows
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


def callout(x: float, y: float, s: str, colour: str, side: int) -> str:
    """A name beside a map marker, joined by a thin line. side: 1 = to the right, -1 = left."""
    line = f'<path d="M{x + side * 15:.1f} {y:.1f}H{x + side * 62:.1f}" stroke="{colour}"/>'
    anchor = "start" if side == 1 else "end"
    return line + text(x + side * 70, y + 6, s, colour, extra=f'text-anchor="{anchor}"')


def frame(x: float, y: float, w: float, h: float, colour: str) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{colour}"/>'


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


def svg(name: str, world, truth, readings, rebuilt, answer) -> str:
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

    strongest = max(r for *_, r in readings if r is not None)
    cell = SIDE / N
    for x, y, r in readings:
        px, py = at(1, x, y)
        # close to linear, so readings that are mostly noise stay near the background
        v = 0 if r is None else (max(r, 0) / strongest) ** 0.8
        out.append(
            f'<rect x="{px - cell / 2:.1f}" y="{py - cell / 2:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
            f'fill="{heat(v, name)}" stroke="{th["rule"]}"/>'
        )
        label = "No data" if r is None else f"{round(r, 1) + 0:.1f}".replace("-", "−")
        colour = th["muted"] if r is None else INK if v > 0.5 else ink  # dark on bright
        out.append(text(px, py + 6, label, colour, 16, 'text-anchor="middle"'))

    leak, found = at(0, world.leak_x, world.leak_y), at(2, answer.x, answer.y)
    out += [crosshair(*leak, name, "ink", ON_MAP), callout(*leak, "True source", ink, 1 if world.leak_x < 0.5 else -1)]
    out += close_up(name, at(2, world.leak_x, world.leak_y), found)
    out += [frame(x, TOP, SIDE, SIDE, th["rule"]) for x in LEFT]

    label = (
        "One simulated site: the true gas field and source, 25 sensor readings, "
        "and the gas field and source reconstructed from those readings."
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


def investigate():
    """The investigation shown: world, readings and the finder after every reading."""
    world = make_scenario(SEED)
    sensors = SimSensors(world)
    finder = BayesFinder(sensors.mast_wind())
    readings = [(x, y, sensors.gas(x, y)) for x, y in evenly_spread(N, N)]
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
    for name in THEMES:
        path = OUT / f"localisation-{name}.svg"
        path.write_text(svg(name, world, truth, readings, rebuilt, answer))
        print("wrote", path)
