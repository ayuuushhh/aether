"""Draw the README architecture picture (light and dark): the parts and what flows between them.

Solid outline = built, dashed = planned. When a part gets built, change its flag in PARTS.
Run: python scripts/make_architecture.py
"""

from make_banner import THEMES
from make_hero import OUT, W, text

H, BOX_W, BOX_H = 480, 244, 128
COLS = (44, 360, 676, 992)
ROWS = (92, 308)
# column, row, title, what it holds or gives, built yet?
PARTS = (
    (0, 0, "Simulator", ("Wind, gas and true source,", "withheld from inference"), True),
    (1, 0, "Sensors", ("Noisy gas readings and", "one wind measurement"), True),
    (2, 0, "Source inference", ("Source position, strength", "and uncertainty"), True),
    (3, 0, "Measurement planning", ("Position of the next", "measurement"), False),
    (1, 1, "Operator interface", ("Language model limited", "to typed tools"), False),
    (2, 1, "Investigation record", ("Readings, estimates and", "the links between them"), True),
    (3, 1, "Forecast", ("Gas over the next minutes",), False),
)


def arrow(points: list[tuple[float, float]], colour: str, built: bool, both: bool = False) -> str:
    """A right-angled line with a small open head at its end, or at both ends."""
    dash = "" if built else 'stroke-dasharray="5 5"'
    line = "L".join(f"{x} {y}" for x, y in points)
    out = f'<path d="M{line}" fill="none" stroke="{colour}" stroke-width="1.5" {dash}/>'
    ends = [(points[-2], points[-1])] + ([(points[1], points[0])] if both else [])
    for (x0, y0), (x, y) in ends:
        dx, dy = (x > x0) - (x < x0), (y > y0) - (y < y0)
        a, b = (
            (x - 8 * dx - 5 * dy, y - 8 * dy - 5 * dx),
            (x - 8 * dx + 5 * dy, y - 8 * dy + 5 * dx),
        )
        out += f'<path d="M{a[0]} {a[1]}L{x} {y}L{b[0]} {b[1]}" fill="none" stroke="{colour}" stroke-width="1.5"/>'
    return out


def svg(name: str) -> str:
    th = THEMES[name]
    ink, muted = th["ink"], th["muted"]
    out = []
    for col, row, title, lines, built in PARTS:
        x, y = COLS[col], ROWS[row]
        outline = f'stroke="{ink}"' if built else f'stroke="{muted}" stroke-dasharray="5 5"'
        out.append(
            f'<rect x="{x}" y="{y}" width="{BOX_W}" height="{BOX_H}" fill="none" stroke-width="1.5" {outline}/>'
        )
        out.append(text(x + 16, y + 38, title, ink, 20, 'font-weight="500"'))
        out += [text(x + 16, y + 72 + 25 * k, s, ink, 17) for k, s in enumerate(lines)]

    gap, mid = 8, ROWS[0] + BOX_H / 2
    for col, built in ((0, True), (1, True), (2, False)):
        out.append(arrow([(COLS[col] + BOX_W + gap, mid), (COLS[col + 1] - gap, mid)], ink, built))
    top, under, low = ROWS[0] - gap, ROWS[0] + BOX_H + gap, ROWS[1] - gap
    plan, sense = COLS[3] + BOX_W / 2, COLS[1] + BOX_W / 2
    out.append(arrow([(plan, top), (plan, 44), (sense, 44), (sense, top)], th["accent"], False))
    out.append(arrow([(COLS[2] + 80, under), (COLS[2] + 80, low)], ink, True))
    turn = (under + low) / 2
    out.append(
        arrow(
            [(COLS[2] + 180, under), (COLS[2] + 180, turn), (plan, turn), (plan, low)], ink, False
        )
    )
    side = ROWS[1] + BOX_H / 2
    out.append(arrow([(COLS[1] + BOX_W + gap, side), (COLS[2] - gap, side)], ink, False, both=True))

    label = "System architecture. " + " ".join(
        f"{t} ({'built' if b else 'planned'}): {' '.join(ls)}." for _, _, t, ls, b in PARTS
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    for name in THEMES:
        path = OUT / f"architecture-{name}.svg"
        path.write_text(svg(name))
        print("wrote", path)
