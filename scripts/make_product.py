"""Draw the README's "what AETHER does" picture (light and dark).

The first two drawings are real output. The third is not built, so it is a plain outline sketch
with no gas colours. Run: python scripts/make_product.py
"""

import torch
from make_banner import THEMES, plume
from make_hero import LEFT, OUT, SIDE, W, dot, frame, heat, investigate, ring, text

H, TOP, ART = 496, 44, 216
CARDS = (
    (
        "It knows how gas moves",
        ("Give it a leak and the wind, and it", "works out where the gas will spread."),
        "Built",
    ),
    (
        "It works backwards to the leak",
        ("It tests 576 spots against the readings", "and shows how sure it is: the bigger", "the dot, the likelier the leak."),
        "First version built",
    ),
    (
        "It will choose where to look next",
        ("The best next reading is the one that", "teaches it most for the least travel."),
        "Planned",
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
                out.append(dot(x, y, 0.9 + 1.9 * v, heat(v, name)))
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
    out.append(
        f'<path d="M{pts[-1][0]} {pts[-1][1]}L{ops[0][0]} {ops[0][1]}" stroke="{ink}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    )
    out += [dot(x, y, 5, ink) for x, y in pts]
    out += [dot(x, y, 3, muted) for x, y in ops[1:]]
    out += [f'<circle cx="{ops[0][0]}" cy="{ops[0][1]}" r="13" fill="{THEMES[name]["bg"]}"/>', ring(*ops[0], ink, 13)]
    out.append(text(ops[0][0] + 22, ops[0][1] + 6, "Next", ink))
    return out


def svg(name: str) -> str:
    th = THEMES[name]
    out = []
    for left, art, (title, lines, status) in zip(
        LEFT, (plume_art, trust_art, route_art), CARDS, strict=True
    ):
        out += art(left, name)
        out.append(frame(left, TOP, SIDE, ART, th["rule"]))
        y = TOP + ART + 44
        out.append(text(left, y, title, th["ink"], 23, 'font-weight="500"'))
        out += [text(left, y + 34 + 27 * k, s, th["ink"], 19) for k, s in enumerate(lines)]
        y = H - 62
        colour = th["muted"] if status == "Planned" else "url(#heat)"
        out.append(f'<rect x="{left}" y="{y}" width="38" height="2" fill="{colour}"/>')
        out.append(text(left, y + 26, status, th["ink"], 17))
    label = " ".join(f"{t}: {' '.join(ls)} {s}." for t, ls, s in CARDS)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<defs><linearGradient id="heat" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="#E0301E"/><stop offset="0.5" stop-color="#FF6A2B"/><stop offset="1" stop-color="{th["bar_end"]}"/>
</linearGradient></defs>
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    for name in THEMES:
        path = OUT / f"product-{name}.svg"
        path.write_text(svg(name))
        print("wrote", path)
