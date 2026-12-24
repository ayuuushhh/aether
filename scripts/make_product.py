"""Draw the README system picture (light and dark).

The first two drawings are real output. The third is not built yet, so it is a sketch and
says so. Run: python scripts/make_product.py
"""

import math

import torch
from brand import THEMES, accent, dot, frame, heat, label, page, sampled, save, sight, text
from make_banner import plume
from make_hero import LEFT, SIDE, investigate

H, TOP, ART = 553, 44, 216
# what AETHER can do, what that yields and by which method, and what has been shown so far
CARDS = (
    (
        "Plume prediction",
        (
            "Predicts the gas concentration field for",
            "a given leak and wind by solving the",
            "advection-diffusion equation with a",
            "conservative finite-volume scheme and",
            "van Leer flux limiting.",
        ),
        "Verified against an analytical solution",
    ),
    (
        "Leak localisation",
        (
            "Infers leak position and strength from",
            "sparse, noisy readings by Bayesian",
            "inversion of the transport model, giving",
            "a joint posterior and credible intervals",
            "on position.",
        ),
        "Evaluated on simulated sites",
    ),
    (
        "Guided search",
        (
            "Chooses where to measure next by",
            "sequential Bayesian experimental",
            "design, reducing expected posterior",
            "uncertainty to localise the leak in fewer",
            "readings than an evenly spaced survey.",
        ),
        "Planned: the central research aim",
    ),
)
# the sketched search: readings taken, in order, from the panel's top left corner
STOPS = ((22, 158), (44, 112), (82, 128), (100, 78), (134, 62), (150, 104), (172, 118))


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
    # 25 readings leave a visible spread; at 49 it shrinks to a single dot
    _, _, finder = investigate(seed=60, n=5)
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


def curve(points: list[tuple[float, float]], k: int) -> str:
    """Path from point k to k + 1, bent gently towards the points either side."""
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = points[k - 1 : k + 3]
    bend = 0.1
    return (
        f"C{bx + (cx - ax) * bend:.1f} {by + (cy - ay) * bend:.1f} "
        f"{cx - (dx - bx) * bend:.1f} {cy - (dy - by) * bend:.1f} {cx:.1f} {cy:.1f}"
    )


def route_art(left: float, name: str) -> list[str]:
    th = THEMES[name]
    step, radius = SIDE / 48, 34  # half the spacing of the background dots
    x0, y0 = 33 * step, 12 * step  # centre of the cloud and the sight
    tilt = -0.3
    out = []
    for j in range(1, int(ART / step) + 1):
        for i in range(1, 49):
            x, y = i * step, j * step
            dx, dy = x - x0, y - y0
            along = dx * math.cos(tilt) + dy * math.sin(tilt)
            across = dy * math.cos(tilt) - dx * math.sin(tilt)
            v = 0.95 * math.exp(-((along / 17) ** 2) / 2 - (across / 13) ** 2 / 2)
            r = math.hypot(dx, dy)
            behind_label = abs(dx) < 54 and abs(dy - radius - 27) < 12
            if v > 0.05 and abs(r - radius) >= 5:
                out.append(dot(left + x, TOP + y, 0.7 + 2.5 * v, heat(v, name)))
            elif v <= 0.05 and i % 2 and j % 2 and r >= radius + 14 and not behind_label:
                out.append(dot(left + x, TOP + y, 1.1, th["muted"]))
    stops = [(left + x, TOP + y) for x, y in STOPS]
    (ax, ay), (nx, ny) = stops[-1], (left + x0, TOP + y0)
    reach = 1 - (radius + 13) / math.dist(stops[-1], (nx, ny))  # stops short of the sight
    end = (ax + (nx - ax) * reach, ay + (ny - ay) * reach)
    points = [stops[0], *stops, end, (nx, ny)]
    taken = "".join(curve(points, k) for k in range(1, len(stops)))
    out.append(
        f'<path d="M{stops[0][0]} {stops[0][1]}{taken}" fill="none" stroke="{th["ink"]}" stroke-width="1.5"/>'
    )
    out.append(
        f'<path d="M{ax} {ay}{curve(points, len(stops))}" fill="none" '
        'stroke="url(#accent)" stroke-width="1.6" stroke-dasharray="4 4"/>'
    )
    out += [sampled(x, y, name) for x, y in stops]
    out.append(sight(nx, ny, radius, name))
    out.append(label(nx, ny + radius + 32, "Next reading", name))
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
        y = H - 64
        out.append(f'<rect x="{left}" y="{y}" width="38" height="2" fill="url(#accent)"/>')
        out.append(text(left, y + 28, shown, th["ink"], 18, 'font-weight="500"'))
    summary = " ".join(f"{t}: {' '.join(ls)} {s}." for t, ls, s in CARDS)
    return page(name, H, summary, out, accent(name) + "\n")


if __name__ == "__main__":
    save("system", svg)
