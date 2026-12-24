"""AETHER's drawing kit: every colour, font and mark used in a README picture.

The rules and their reasons are in docs/BRAND.md. Pictures import from here and never write
their own hex codes. Light colours come from aether.style, which the plots use too.
"""

from collections.abc import Callable
from pathlib import Path

from aether.style import INK, MUTED, PAPER, RULE, SIGNAL

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
W = 1280  # every README picture is this wide, so text is the same size in all of them
THEMES = {
    "dark": {
        "bg": "#0B0D10",
        "ink": "#E8EAED",
        "muted": "#7D838C",
        "rule": "#262A30",
        "accent": "#FF6A2B",
        "bar_end": "#FFC23A",
    },
    "light": {
        "bg": PAPER,
        "ink": INK,
        "muted": MUTED,
        "rule": RULE,
        "accent": SIGNAL,
        "bar_end": "#FFA01F",
    },
}
SANS = "'Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
# Background to strongest. Brightness only ever goes one way, so it also reads in greyscale
HEAT = {
    "dark": ("#0B0D10", "#33130E", "#8C2614", "#DB441F", "#FF6A2B"),
    "light": ("#FAFAF8", "#FFE3B8", "#FFB04A", "#F2682A", "#E0401A"),
}
ON_MAP, MAGNIFIED = 0.5, 0.85  # markers on the map are smaller than the same markers magnified


def page(name: str, height: int, label: str, body: list[str], defs: str = "") -> str:
    """A finished picture: background, body, and a description for screen readers."""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{height}" viewBox="0 0 {W} {height}" role="img" aria-label="{label}">
{defs}<rect width="{W}" height="{height}" fill="{THEMES[name]["bg"]}"/>
{"".join(body)}
</svg>
'''


def themed(draw: Callable[[str], str]) -> str:
    """One file holding the light and the dark drawing; the page it sits on picks which shows.

    A browser tells an SVG image the colour scheme of the page around it. GitHub's <picture>
    markup can follow the computer's setting instead, so it goes wrong when the two differ.
    """
    groups, openings = [], set()
    for name in ("light", "dark"):
        opening, _, body = draw(name).strip().partition("\n")
        body = body.removesuffix("</svg>").replace('id="', f'id="{name}-')
        body = body.replace("url(#", f"url(#{name}-")  # ids must differ between the two
        openings.add(opening)
        groups.append(f'<g class="{name}">{body}</g>')
    assert len(openings) == 1, "light and dark must share a size and a description"
    style = (
        "<style>.dark{display:none}@media (prefers-color-scheme:dark)"
        "{.light{display:none}.dark{display:inline}}</style>"
    )
    return "\n".join([*openings, style, *groups, "</svg>\n"])


def save(key: str, draw: Callable[[str], str]) -> None:
    path = OUT / f"{key}.svg"
    path.write_text(themed(draw))
    print("wrote", path)


def heat(v: float, name: str) -> str:
    """Accent colour for v in 0 to 1."""
    stops = [[int(c[i : i + 2], 16) for i in (1, 3, 5)] for c in HEAT[name]]
    t = min(max(v, 0), 1) * (len(stops) - 1)
    k = min(int(t), len(stops) - 2)
    a, b = stops[k], stops[k + 1]
    return "#" + "".join(f"{round(p + (q - p) * (t - k)):02X}" for p, q in zip(a, b, strict=True))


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


def sampled(x: float, y: float, name: str) -> str:
    """Where one reading was taken: a small open orange circle, so the gas behind stays visible."""
    th = THEMES[name]
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{th["bg"]}" '
        f'stroke="{th["accent"]}" stroke-width="1.4"/>'
    )


def limit(x: float, y: float, r: float, colour: str) -> str:
    """The 5% limit: dashed and thin, because it is a distance and not a point."""
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="none" stroke="{colour}" '
        'stroke-width="1" stroke-dasharray="4 5"/>'
    )


def crosshair(x: float, y: float, name: str, colour: str = "accent", scale: float = 1) -> str:
    """One located point: "ink" for the true source, "accent" for what AETHER estimates or picks.

    The banner's source marker, a little larger: thin ring, open centre, four short ticks.
    """
    r, near, far = (
        9 * scale,
        12 * scale,
        19 * scale,
    )  # ring radius, then where each tick starts and ends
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


def sight(x: float, y: float, r: float, name: str) -> str:
    """The crosshair opened up to frame a cloud of likely sources, leaving the cloud uncovered."""
    colour = THEMES[name]["accent"]
    ticks = "".join(
        f"M{x + a * (r - 7):.1f} {y + b * (r - 7):.1f}L{x + a * (r + 9):.1f} {y + b * (r + 9):.1f}"
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))
    )
    return (
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{colour}" stroke-width="1.8"/>'
        f'<path d="{ticks}" stroke="{colour}" stroke-width="1.8"/>'
    )


def brackets(x: float, y: float, half: float, colour: str) -> str:
    """Four open corners of a square around (x, y)."""
    arm = 8
    path = "".join(
        f"M{x + a * half:.1f} {y + b * (half - arm):.1f}V{y + b * half:.1f}H{x + a * (half - arm):.1f}"
        for a in (-1, 1)
        for b in (-1, 1)
    )
    return f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.6"/>'


def frame(x: float, y: float, w: float, h: float, colour: str) -> str:
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="none" stroke="{colour}"/>'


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


def box(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    lines: tuple[str, ...],
    name: str,
    built: bool = True,
    colour: str = "ink",
    kind: str = "",
) -> str:
    """One component: a title and what it holds or does. Dashed if it is only planned.

    kind: the C4 element type, shown in square brackets under the title.
    """
    th = THEMES[name]
    first = 80 if kind else 60
    outline = (
        f'stroke="{th[colour]}"' if built else f'stroke="{th["muted"]}" stroke-dasharray="5 5"'
    )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{th["bg"]}" stroke-width="1.5" {outline}/>'
        + text(x + 16, y + 32, title, th["ink"], 19, 'font-weight="500"')
        + (text(x + 16, y + 54, f"[{kind}]", th["ink"], 15) if kind else "")
        + "".join(text(x + 16, y + first + 23 * k, s, th["ink"], 16) for k, s in enumerate(lines))
    )


def zone(x: float, y: float, w: float, h: float, title: str, name: str) -> str:
    """A boundary around components: a faint tint, a thin solid frame and its name."""
    th = THEMES[name]
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{th["rule"]}" fill-opacity="0.35" stroke="{th["rule"]}"/>'
        + text(x + 16, y + 30, title, th["ink"], 17)
    )


def label(
    x: float, y: float, s: str, name: str, anchor: str = "middle", colour: str = "ink"
) -> str:
    """Text on or beside a line, with a background-coloured halo so the line never strikes it."""
    th = THEMES[name]
    halo = f'text-anchor="{anchor}" stroke="{th["bg"]}" stroke-width="5" paint-order="stroke"'
    return text(x, y, s, th[colour], 16, halo)


def sub(symbol: str, index: str) -> str:
    """A symbol with a subscript, for use inside text()."""
    return f'{symbol}<tspan dy="5" font-size="15">{index}</tspan>'


def crow(x: float, y: float, dx: int, dy: int, count: str, colour: str) -> str:
    """Crow's foot mark where a line meets a table at (x, y); (dx, dy) points away from the table.

    count: "one" (exactly one), "one+" (one or more) or "0/1" (zero or one).
    """

    def tick(d: float) -> str:
        return f"M{x + d * dx - 7 * dy} {y + d * dy - 7 * dx}L{x + d * dx + 7 * dy} {y + d * dy + 7 * dx}"

    path = {"one": tick(9) + tick(15), "one+": tick(19), "0/1": tick(9)}[count]
    if count == "one+":
        tip = f"{x + 13 * dx} {y + 13 * dy}"
        path += f"M{tip}L{x - 7 * dy} {y - 7 * dx}M{tip}L{x + 7 * dy} {y + 7 * dx}"
    out = f'<path d="{path}" fill="none" stroke="{colour}" stroke-width="1.5"/>'
    if count == "0/1":
        out += f'<circle cx="{x + 20 * dx}" cy="{y + 20 * dy}" r="5" fill="none" stroke="{colour}" stroke-width="1.5"/>'
    return out


def relation(points: list[tuple[float, float]], start: str, end: str, colour: str) -> str:
    """A line between two tables with a crow's foot mark at each end."""
    line = "L".join(f"{x} {y}" for x, y in points)
    out = f'<path d="M{line}" fill="none" stroke="{colour}" stroke-width="1.5"/>'
    for (x, y), (x1, y1), count in ((points[0], points[1], start), (points[-1], points[-2], end)):
        out += crow(x, y, (x1 > x) - (x1 < x), (y1 > y) - (y1 < y), count, colour)
    return out


CROW = {"one": "Exactly one", "one+": "One or more", "0/1": "Zero or one"}


def diagram(
    name: str,
    bottom: float,
    description: str,
    body: list[str],
    arrows: str = "",
    returns: bool = False,
    crows: tuple[str, ...] = (),
) -> str:
    """A finished diagram with its key. Dashed and orange are listed only if the drawing uses them.

    bottom: lowest point of the drawing. arrows: what a plain arrow means here.
    """
    th = THEMES[name]
    drawn, y = "".join(body), bottom + 44

    def outline(x: float, dash: str = "") -> str:
        return f'<rect x="{x}" y="{y - 9}" width="34" height="18" fill="none" stroke="{th["muted" if dash else "ink"]}" stroke-width="1.5" {dash}/>'

    def line(x: float, colour: str) -> str:
        return arrow([(x, y), (x + 34, y)], th[colour], True)

    entries = [(outline, "Built")]
    if "stroke-dasharray" in drawn:
        entries.append((lambda x: outline(x, 'stroke-dasharray="5 5"'), "Planned"))
    if arrows:
        entries.append((lambda x: line(x, "ink"), arrows))
    if returns:
        entries.append((lambda x: line(x, "muted"), "Return"))
    if th["accent"] in drawn:
        entries.append((lambda x: line(x, "accent"), "What AETHER concludes"))
    for count in crows:
        # the table edge, then its mark
        entries.append(
            (
                lambda x, count=count: (
                    f'<path d="M{x} {y - 9}v18M{x} {y}h34" stroke="{th["ink"]}" stroke-width="1.5"/>'
                    + crow(x, y, 1, 0, count, th["ink"])
                ),
                CROW[count],
            )
        )
    x, items = 44, []
    for draw, meaning in entries:
        items.append(draw(x) + text(x + 46, y + 6, meaning, th["ink"], 16))
        x += 46 + 8 * len(meaning) + 36
    return page(name, bottom + 76, description, [*body, f'<g id="key">{"".join(items)}</g>'])
