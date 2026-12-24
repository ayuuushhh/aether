"""Draw the README results chart (light and dark) from the saved runs of notebook 02.

One line, one set of sensor noise: the 25-reading point uses the "notebook 02" noise draw.
Run: python scripts/make_results.py
"""

import csv

from make_banner import THEMES
from make_hero import OUT, W, dot, text

from aether.evaluate import TARGET

RESULTS = OUT.parents[1] / "notebooks" / "results"
H, TOP, PLOT_W, PLOT_H = 500, 84, 512, 320
LEFT = (100, 724)
MOST = 45  # right end of the readings axis
BELOW = (0, 28)
# number labels that would sit on a line go somewhere else: (right, down)
LOCATED_LABELS = {20: (30, 14), 25: (0, -16), 42: (0, -16)}


def load() -> dict[int, tuple[int, int, int]]:
    """readings -> (sites, sources located, ranges holding the truth)."""
    runs: dict[int, list[dict]] = {}
    with open(RESULTS / "02-finder-stress-test.csv") as f:
        for r in csv.DictReader(f):
            if (r["wind"], float(r["fail_rate"]), float(r["belief"])) == ("mast", 0.1, 1.0):
                runs.setdefault(int(r["readings"]), []).append(r)
    with open(RESULTS / "02-25-readings.csv") as f:
        runs[25] = [r for r in csv.DictReader(f) if r["noise_draw"] == "notebook 02"]
    assert all(len(rows) == 30 for rows in runs.values())
    return {
        n: (
            len(rows),
            sum(float(r["error"]) <= TARGET for r in rows),
            sum(int(r["x_covered"]) + int(r["y_covered"]) for r in rows),
        )
        for n, rows in sorted(runs.items())
    }


def panel(
    left: float,
    name: str,
    title: str,
    shares: dict[int, float],
    goal: float,
    goal_label: str,
    labels: dict,
) -> list[str]:
    th = THEMES[name]
    ink = th["ink"]

    def at(n: float, share: float) -> tuple[float, float]:
        return left + PLOT_W * n / MOST, TOP + PLOT_H * (1 - share)

    out = [text(left - 56, 42, title, ink, 23, 'font-weight="500"')]
    for share in (0, 0.5, 1):
        y = at(0, share)[1]
        out.append(f'<path d="M{left} {y}H{left + PLOT_W}" stroke="{th["rule"]}"/>')
        out.append(text(left - 12, y + 6, f"{share:.0%}", ink, 17, 'text-anchor="end"'))
    y = at(0, goal)[1]
    out.append(
        f'<path d="M{left} {y}H{left + PLOT_W}" stroke="{th["accent"]}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    )
    out.append(text(left + 4, y - 10, goal_label, ink, 17))
    points = [at(n, share) for n, share in shares.items()]
    line = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    out.append(f'<path d="M{line}" fill="none" stroke="{ink}" stroke-width="2"/>')
    for n, (x, y) in zip(shares, points, strict=True):
        out.append(dot(x, y, 7, th["bg"]) + dot(x, y, 5, ink))
        right, down = labels.get(n, BELOW)
        out.append(text(x + right, y + down, f"{shares[n]:.0%}", ink, 17, 'text-anchor="middle"'))
        out.append(text(x, TOP + PLOT_H + 28, str(n), ink, 17, 'text-anchor="middle"'))
    out.append(
        text(left + PLOT_W / 2, H - 30, "Number of readings", ink, 17, 'text-anchor="middle"')
    )
    return out


def svg(name: str, runs: dict[int, tuple[int, int, int]]) -> str:
    located = {n: found / sites for n, (sites, found, _) in runs.items()}
    held = {n: h / (2 * sites) for n, (sites, _, h) in runs.items()}  # two ranges a site: x and y
    out = panel(
        LEFT[0],
        name,
        "Sources located within 5% of site width",
        located,
        0.8,
        "Goal, 80%",
        LOCATED_LABELS,
    )
    out += panel(
        LEFT[1], name, "90% ranges that contain the true source", held, 0.9, "Expected, 90%", {}
    )
    label = "; ".join(
        f"{n} readings: {located[n]:.0%} of sources located, {held[n]:.0%} of ranges contain the truth"
        for n in runs
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{label}">
<rect width="{W}" height="{H}" fill="{THEMES[name]["bg"]}"/>
{"".join(out)}
</svg>
'''


if __name__ == "__main__":
    runs = load()
    print(runs)
    for name in THEMES:
        path = OUT / f"results-{name}.svg"
        path.write_text(svg(name, runs))
        print("wrote", path)
