"""Draw the README system picture (light and dark).

The first two drawings are real output. The third is not built yet, so it is a sketch and
says so. Run: python scripts/make_product.py
"""

import math

import torch
from make_banner import THEMES, plume
from make_hero import LEFT, OUT, SIDE, W, accent, crosshair, dot, frame, heat, investigate, text

H, TOP, ART = 496, 44, 216
# title, description, and what has been shown so far
CARDS = (
    (
        "Transport model",
        ("Predicts how gas disperses from a source", "under wind and mixing. Every estimate", "rests on it."),
        "Within 1% of an exact solution",
    ),
    (
        "Source inference",
        ("Determines the source location from the", "readings and quantifies the remaining", "uncertainty."),
        "Evaluated on 30 simulated sites",
    ),
    (
        "Measurement planning",
        ("Will select the next measurement by", "weighing expected information against", "distance travelled."),
        "Not yet implemented",
    ),
)


def plume_art(left: float, name: str) -> list[str]:
    gas = plume()
    n = gas.shape[-1]
    step = SIDE / n
    rows = int(ART / step)
    first = 30 - rows // 2  # keeps the plume in the middle of the strip
    out = []
    for j in range(rows):
        for i in range(n):
            v = (gas[first + j, i].clamp(min=0) / gas.max()).item() ** 0.45
            if v > 0.06:
                x, y = left + (i + 0.5) * step, TOP + (j + 0.5) * step
                out.append(dot(x, y, 0.5 + 2.2 * v, THEMES[name]["ink"], 0.2 + 0.8 * v))
    return out


def trust_art(left: float, name: str) -> list[str]:
    _, _, finder = investigate()
    trust = torch.softmax(finder.log_trust.flatten(), 0).reshape(finder.log_trust.shape).sum(1)
    square = (trust / trust.max()).reshape(24, 24) ** 0.45  # (y, x)
    step = SIDE / 24
    rows = int(ART / step)
    first = min(max(int(square.argmax()) // 24 - rows // 2, 0), 24 - rows)
    out = []
    for j in range(rows):
        for i in range(24):
            v = square[first + j, i].item()
            x, y = left + (i + 0.5) * step, TOP + (j + 0.5) * step
            fill = heat(v, name) if v > 0.06 else THEMES[name]["muted"]
            out.append(dot(x, y, 1.3 + 6 * v, fill))
    return out


def route_art(left: float, name: str) -> list[str]:
    ink, muted = THEMES[name]["ink"], THEMES[name]["muted"]
    stops = [(54, 160), (118, 92), (186, 132)]
    options = [(262, 60), (306, 168), (228, 186)]
    pts = [(left + x, TOP + y) for x, y in stops]
    ops = [(left + x, TOP + y) for x, y in options]
    out = [f'<path d="M{" L".join(f"{x} {y}" for x, y in pts)}" fill="none" stroke="{ink}" stroke-width="1.5"/>']
    (x0, y0), (x1, y1) = pts[-1], ops[0]
    stop = 1 - 14 / math.dist(pts[-1], ops[0])  # ends at the crosshair's ring, not its centre
    out.append(
        f'<path d="M{x0} {y0}L{x0 + (x1 - x0) * stop:.1f} {y0 + (y1 - y0) * stop:.1f}" '
        'stroke="url(#accent)" stroke-width="1.6" stroke-dasharray="5 5"/>'
    )
    out += [dot(x, y, 5, ink) for x, y in pts]
    out += [dot(x, y, 3, muted) for x, y in ops[1:]]
    out.append(crosshair(*ops[0], name))
    out.append(text(ops[0][0] + 28, ops[0][1] + 6, "Next", ink))
    return out


def svg(name: str) -> str:
    th = THEMES[name]
    out = []
    for left, art, (title, lines, shown) in zip(
        LEFT, (plume_art, trust_art, route_art), CARDS, strict=True
    ):
        out += art(left, name)
        out.append(frame(left, TOP, SIDE, ART, th["rule"]))
        y = TOP + ART + 44
        out.append(text(left, y, title, th["ink"], 23, 'font-weight="500"'))
        out += [text(left, y + 34 + 27 * k, s, th["ink"], 19) for k, s in enumerate(lines)]
        y = H - 62
        out.append(f'<rect x="{left}" y="{y}" width="38" height="2" fill="url(#accent)"/>')
        out.append(text(left, y + 26, shown, th["ink"], 17))
    label = " ".join(f"{t}: {' '.join(ls)} {s}." for t, ls, s in CARDS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
{accent(name)}
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    for name in THEMES:
        path = OUT / f"system-{name}.svg"
        path.write_text(svg(name))
        print("wrote", path)
