"""Draw the README results chart (light and dark) from notebook 02, section 8.

Five independent runs of 60 sites. The line is all 300 sites; the faint dots are single runs.
Run: python scripts/make_results.py
"""

import csv

from brand import OUT, THEMES, dot, page, text

from aether.evaluate import TARGET

RESULTS = OUT.parents[1] / "notebooks" / "results" / "02-300-sites.csv"
GRIDS = (9, 16, 25, 36, 49)  # square grids only, so nothing but the spacing changes
H, TOP, PLOT_W, PLOT_H = 540, 92, 484, 340
LEFT = (128, 752)  # left end of each plot; its numbers and axis name sit to the left of that
MOST = 52  # right end of the readings axis
# Labels sit beside the points, clear of the line and of the runs' dots.
BELOW_RIGHT = {n: (32, 22) for n in GRIDS}
ABOVE_RIGHT = {n: (32, -10) for n in GRIDS} | {9: (-32, 6)}  # 9 would touch the ideal line


def load() -> dict[int, dict[str, list[float]]]:
    """readings -> share located and share of ranges holding the truth, one value per run."""
    with open(RESULTS) as f:
        rows = list(csv.DictReader(f))
    runs = sorted({r["run"] for r in rows})
    out = {}
    for n in GRIDS:
        by_run = [[r for r in rows if int(r["readings"]) == n and r["run"] == k] for k in runs]
        assert all(len(b) == 60 for b in by_run)
        out[n] = {
            "located": [sum(float(r["error"]) <= TARGET for r in b) / 60 for b in by_run],
            "held": [
                sum(int(r["x_covered"]) + int(r["y_covered"]) for r in b) / 120 for b in by_run
            ],
        }
    return out


def mean(values: list[float]) -> float:
    return sum(values) / len(values)  # runs are the same size, so this is also the pooled share


def panel(
    left: float,
    name: str,
    title: str,
    axis: str,
    data: dict[int, list[float]],
    goal: float,
    goal_label: str,
    label_at: dict,
) -> list[str]:
    th = THEMES[name]
    ink = th["ink"]

    def at(n: float, share: float) -> tuple[float, float]:
        return left + PLOT_W * n / MOST, TOP + PLOT_H * (1 - share)

    edge = left - 84
    out = [text(edge, 44, title, ink, 23, 'font-weight="500"')]
    for percent in range(0, 101, 20):
        y = at(0, percent / 100)[1]
        out.append(f'<path d="M{left} {y:.1f}H{left + PLOT_W}" stroke="{th["rule"]}"/>')
        out.append(text(left - 12, y + 6, str(percent), ink, 17, 'text-anchor="end"'))
    middle = TOP + PLOT_H / 2
    turn = f'text-anchor="middle" transform="rotate(-90 {edge + 14} {middle})"'
    out.append(text(edge + 14, middle, axis, ink, 17, turn))
    y = at(0, goal)[1]
    out.append(
        f'<path d="M{left} {y:.1f}H{left + PLOT_W}" stroke="{th["accent"]}" stroke-width="1.5" stroke-dasharray="5 5"/>'
    )
    out.append(text(left + 6, y - 9, goal_label, ink, 17))
    out += [dot(*at(n, v), 3.5, th["muted"], 0.7) for n, values in data.items() for v in values]
    points = [at(n, mean(values)) for n, values in data.items()]
    line = "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    out.append(f'<path d="M{line}" fill="none" stroke="{ink}" stroke-width="2"/>')
    halo = f'text-anchor="middle" stroke="{th["bg"]}" stroke-width="5" paint-order="stroke"'
    for (n, values), (x, y) in zip(data.items(), points, strict=True):
        right, down = label_at[n]
        out.append(dot(x, y, 7, th["bg"]) + dot(x, y, 5, ink))
        out.append(text(x + right, y + down, f"{mean(values):.0%}", ink, 17, halo))
        out.append(text(x, TOP + PLOT_H + 30, str(n), ink, 17, 'text-anchor="middle"'))
    out.append(
        text(left + PLOT_W / 2, H - 28, "Number of readings", ink, 17, 'text-anchor="middle"')
    )
    return out


def svg(name: str, runs: dict[int, dict[str, list[float]]]) -> str:
    located = {n: r["located"] for n, r in runs.items()}
    held = {n: r["held"] for n, r in runs.items()}  # two ranges a site: across and down
    out = panel(
        LEFT[0],
        name,
        "Baseline: evenly spaced readings",
        "Sources located (%)",
        located,
        0.8,
        "Goal, 80%",
        BELOW_RIGHT,
    )
    out += panel(
        LEFT[1],
        name,
        "How often the 90% range is right",
        "90% ranges containing the source (%)",
        held,
        0.9,
        "Ideal, 90%",
        ABOVE_RIGHT,
    )
    label = "; ".join(
        f"{n} readings: {mean(located[n]):.0%} of sources located, {mean(held[n]):.0%} of 90% ranges contain the source"
        for n in runs
    )
    return page(name, H, label, out)


if __name__ == "__main__":
    runs = load()
    for name in THEMES:
        path = OUT / f"results-{name}.svg"
        path.write_text(svg(name, runs))
        print("wrote", path)
