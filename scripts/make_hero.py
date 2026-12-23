"""Draw the README picture (light and dark): the real gas, 20 readings, the gas AETHER works out.

All three panels share one colour scale, so the same colour is the same amount of gas.
Same world and readings as section 1 of notebooks/01-leak-finder.ipynb (seed 43).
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
SEED = 43
W, H, SIDE, TOP = 1280, 484, 368, 72
LEFT = (44, 456, 868)  # left edge of each panel
TARGET = 0.05 * SIDE  # ring radius: an estimate inside it counts as found
GAS_TOP = 20  # gas at or above this gets the last colour; only cells beside the leak reach it
# Background to strongest gas. Brightness only ever goes one way, so it also reads in greyscale
HEAT = {
    "dark": ("#0B0D10", "#4A1710", "#B32A17", "#FF6A2B", "#FFC23A"),
    "light": ("#FAFAF8", "#FFE3B8", "#FFB04A", "#F2682A", "#B3200F"),
}


def heat(v: float, name: str) -> str:
    """Colour for v in 0 to 1 along the theme's gas scale. Dots and cells both use it as is."""
    v = 0.2 + 0.8 * v if v > 0.06 else 0  # start above the background, so weak gas still shows
    stops = [[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in HEAT[name]]
    t = min(max(v, 0), 1) * (len(stops) - 1)
    k = min(int(t), len(stops) - 2)
    a, b = stops[k], stops[k + 1]
    return "#" + "".join(f"{round(p + (q - p) * (t - k)):02X}" for p, q in zip(a, b, strict=True))


def level(gas: float) -> float:
    """Gas amount to 0..1. The power lifts weak gas, which would otherwise vanish."""
    return min(max(gas, 0) / GAS_TOP, 1) ** 0.45


def dot(x: float, y: float, r: float, fill: str) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}"/>'


def text(x: float, y: float, s: str, fill: str, size: int = 18, extra: str = "") -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{SANS}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'


def ring(x: float, y: float, colour: str, r: float) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{colour}" stroke-width="2.5"/>'


def callout(x: float, y: float, dy: float, s: str, colour: str, gap: float) -> str:
    """A name beside a marker, joined by a thin line."""
    x0, x1 = x + gap, x + 62
    return (
        f'<path d="M{x0:.1f} {y:.1f}L{x1 - 14:.1f} {y + dy:.1f}H{x1:.1f}" fill="none" stroke="{colour}"/>'
        + text(x1 + 8, y + dy + 6, s, colour)
    )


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
                out.append(dot(x, y, 0.9 + 1.9 * v, heat(v, name)))
    return out


def svg(name: str, world, truth, readings, rebuilt, answer) -> str:
    th = THEMES[name]
    ink = th["ink"]

    def at(panel: int, x: float, y: float) -> tuple[float, float]:
        return LEFT[panel] + x * SIDE, TOP + y * SIDE

    out = []
    titles = ("The real leak, hidden from AETHER", "What the sensor reads", "What AETHER works out")
    for x, title in zip(LEFT, titles, strict=True):
        out.append(text(x, 46, title, ink, 20, 'font-weight="500"'))

    out += gas_panel(truth, LEFT[0], name)
    out += gas_panel(rebuilt, LEFT[2], name)

    cw, ch = SIDE / 5, SIDE / 4  # each reading fills its share of the site
    for x, y, r in readings:
        px, py = at(1, x, y)
        v = 0 if r is None else level(r)
        out.append(
            f'<rect x="{px - cw / 2:.1f}" y="{py - ch / 2:.1f}" width="{cw:.1f}" height="{ch:.1f}" '
            f'fill="{heat(v, name)}" stroke="{th["rule"]}"/>'
        )
        label = "failed" if r is None else f"{round(r, 1) + 0:.1f}".replace("-", "−")
        colour = th["muted"] if r is None else INK if v > 0.6 else ink  # dark on bright
        out.append(text(px, py + 6, label, colour, 16, 'text-anchor="middle"'))

    leak, found = at(0, world.leak_x, world.leak_y), at(2, answer.x, answer.y)
    out += [ring(*leak, ink, TARGET), callout(*leak, 0, "Real leak", ink, TARGET)]
    leak3 = at(2, world.leak_x, world.leak_y)
    out += [ring(*leak3, ink, TARGET), callout(*leak3, 34, "Real leak", ink, TARGET)]
    out += [dot(*found, 7.5, th["bg"]), dot(*found, 5, ink)]  # dark halo lifts it off the gas
    out.append(callout(*found, -34, "AETHER's estimate", ink, 8))
    out += [frame(x, TOP, SIDE, SIDE, th["rule"]) for x in LEFT]

    label = (
        "Three views of one simulated site: the real gas and leak, 20 sensor readings, "
        "and the gas and leak AETHER works out from those readings."
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


def investigate():
    """The seed-43 investigation: world, readings and the finder after all 20."""
    world = make_scenario(SEED)
    sensors = SimSensors(world)
    finder = BayesFinder(sensors.mast_wind())
    readings = [(x, y, sensors.gas(x, y)) for x, y in evenly_spread()]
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
        path = OUT / f"finder-{name}.svg"
        path.write_text(svg(name, world, truth, readings, rebuilt, answer))
        print("wrote", path)
