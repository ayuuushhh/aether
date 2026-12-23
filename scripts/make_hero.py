"""Draw the README picture (light and dark): one leak, 20 readings, the finder's answer.

Same world and readings as section 1 of notebooks/01-leak-finder.ipynb (seed 43).
Run: python scripts/make_hero.py
"""

from pathlib import Path

import torch
from make_banner import MONO, SANS, THEMES

from aether.evaluate import evenly_spread, score
from aether.finder import BayesFinder
from aether.scenarios import make_scenario, simulate
from aether.sensors import SimSensors

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
SEED = 43
W, H, SIDE, TOP = 1280, 540, 368, 96
LEFT = (44, 456, 868)  # left edge of each panel


def dot(x: float, y: float, r: float, fill: str, opacity: float = 1) -> str:
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.2f}" fill="{fill}" fill-opacity="{opacity:.2f}"/>'


def text(
    x: float, y: float, s: str, fill: str, size: int = 11, font: str = MONO, extra: str = ""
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

    titles = ("Where the gas really is", "What the sensors read", "Where the finder thinks it is")
    notes = (
        "01 · HIDDEN TRUTH · EVALUATION ONLY",
        "02 · 20 READINGS",
        "03 · BELIEF OVER 576 SPOTS",
    )
    for x, title, note in zip(LEFT, titles, notes, strict=True):
        out.append(text(x, 42, note, muted, 10, extra='letter-spacing="1.5"'))
        out.append(text(x, 72, title, ink, 19, SANS, 'font-weight="500"'))
        out.append(
            f'<rect x="{x}" y="{TOP}" width="{SIDE}" height="{SIDE}" fill="none" stroke="{th["rule"]}"/>'
        )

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

    for x, y, r in readings:
        px, py = at(1, x, y)
        if r is None:
            out.append(text(px, py + 4, "failed", muted, 11, extra='text-anchor="middle"'))
        else:
            out.append(cross(px, py - 7, 4, ink, 1.4))
            out.append(
                text(px, py + 14, f"{round(r, 1) + 0:.1f}", ink, 12, extra='text-anchor="middle"')
            )

    trust = torch.softmax(finder.log_trust.flatten(), 0).reshape(finder.log_trust.shape).sum(1)
    for x, y, v in zip(finder.xs, finder.ys, (trust / trust.max()) ** 0.45, strict=True):
        px, py = at(2, x.item(), y.item())
        out.append(dot(px, py, 0.8 + 3.4 * v.item(), ink, 0.18 + 0.6 * v.item()))
    out.append(cross(*at(2, answer.x, answer.y), 15, ink, 1.4))
    out.append(ring(*at(2, world.leak_x, world.leak_y), accent))

    y = TOP + SIDE + 34
    out += [ring(54, y - 4, accent), text(72, y, "true leak, never shown to the finder", muted)]
    out += [
        cross(LEFT[1] + 5, y - 4, 4, ink, 1.4),
        text(LEFT[1] + 18, y, "one stop, gas measured with noise", muted),
    ]
    out += [
        cross(LEFT[2] + 9, y - 4, 9, ink, 1.4),
        text(LEFT[2] + 28, y, f"answer, off by {error:.1%} of the site width", muted),
    ]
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
