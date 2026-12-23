"""Draw the README picture (light and dark): one leak, 20 readings, the finder's answer.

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

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
SEED = 43
W, H, SIDE, TOP = 1280, 500, 368, 68
LEFT = (44, 456, 868)  # left edge of each panel


def dot(x: float, y: float, r: float, fill: str, opacity: float = 1) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>'


def text(
    x: float, y: float, s: str, fill: str, size: int = 14, font: str = SANS, extra: str = ""
) -> str:
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{s}</text>'


def cross(x: float, y: float, r: float, colour: str, width: float) -> str:
    return f'<path d="M{x - r:.1f} {y:.1f}H{x + r:.1f}M{x:.1f} {y - r:.1f}V{y + r:.1f}" stroke="{colour}" stroke-width="{width}"/>'


def ring(x: float, y: float, colour: str) -> str:
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="none" stroke="{colour}" stroke-width="2"/>'
    )


def svg(th: dict, world, truth, readings, finder, answer, error: float) -> str:
    ink, muted, accent = th["ink"], th["muted"], th["accent"]
    out = []

    def at(panel: int, x: float, y: float) -> tuple[float, float]:
        return LEFT[panel] + x * SIDE, TOP + y * SIDE

    titles = ("Ground truth", "Sensor readings", "Source estimate")
    for x, title in zip(LEFT, titles, strict=True):
        out.append(text(x, 46, title, ink, 18, extra='font-weight="500"'))

    n = truth.shape[-1]
    shade = (truth / truth.max()).clamp(min=0) ** 0.45
    for j in range(n):
        for i in range(n):
            v = shade[j, i].item()
            if v > 0.04:
                out.append(
                    dot(*at(0, (i + 0.5) / n, (j + 0.5) / n), 0.5 + 1.9 * v, ink, 0.2 + 0.8 * v)
                )
    out.append(ring(*at(0, world.leak_x, world.leak_y), accent))

    top = max(r for *_, r in readings if r is not None)
    cw, ch = SIDE / 5, SIDE / 4  # each reading fills its share of the site
    for x, y, r in readings:
        px, py = at(1, x, y)
        # below 1, so weak readings still show; noise can go under zero, drawn as zero
        v = 0 if r is None else 0.92 * (max(r, 0) / top) ** 0.7
        out.append(
            f'<rect x="{px - cw / 2:.1f}" y="{py - ch / 2:.1f}" width="{cw:.1f}" height="{ch:.1f}" '
            f'fill="{ink}" fill-opacity="{v:.2f}" stroke="{th["rule"]}"/>'
        )
        label = "No data" if r is None else f"{round(r, 1) + 0:.1f}"
        colour = muted if r is None else th["bg"] if v > 0.5 else ink
        size = 12 if r is None else 14
        out.append(text(px, py + 5, label, colour, size, extra='text-anchor="middle"'))

    trust = torch.softmax(finder.log_trust.flatten(), 0).reshape(finder.log_trust.shape).sum(1)
    for x, y, v in zip(finder.xs, finder.ys, (trust / trust.max()) ** 0.45, strict=True):
        px, py = at(2, x.item(), y.item())
        out.append(dot(px, py, 0.8 + 3.4 * v.item(), ink, 0.18 + 0.6 * v.item()))
    out.append(cross(*at(2, answer.x, answer.y), 15, ink, 1.4))
    out.append(ring(*at(2, world.leak_x, world.leak_y), accent))

    for x in LEFT:
        out.append(
            f'<rect x="{x}" y="{TOP}" width="{SIDE}" height="{SIDE}" fill="none" stroke="{th["rule"]}"/>'
        )

    y = TOP + SIDE + 34
    failed = sum(r is None for *_, r in readings)
    out += [ring(54, y - 5, accent), text(74, y, "True source, withheld from the estimator", muted)]
    out.append(text(LEFT[1], y, f"{len(readings)} point measurements, {failed} failed", muted))
    out.append(cross(LEFT[2] + 9, y - 5, 9, ink, 1.4))
    out.append(
        text(LEFT[2] + 28, y, f"Estimated source, {error:.1%} of site width from true", muted)
    )
    label = "Three views of one simulated site: the hidden gas map, 20 sensor readings, and the finder's belief about the leak."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    world = make_scenario(SEED)
    sensors = SimSensors(world)
    finder = BayesFinder(sensors.mast_wind())
    readings = [(x, y, sensors.gas(x, y)) for x, y in evenly_spread()]
    for reading in readings:
        finder.update(*reading)
    answer = finder.estimate()
    error = score(world, answer).error
    print(f"seed {SEED}: error {error:.3f}, {sum(r is None for *_, r in readings)} failed readings")
    for name, th in THEMES.items():
        path = OUT / f"finder-{name}.svg"
        path.write_text(svg(th, world, simulate(world).squeeze(), readings, finder, answer, error))
        print("wrote", path)
