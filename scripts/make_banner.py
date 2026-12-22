"""Draw the README banner (light and dark) from a real solver run.

The plume is our solver (`step`) with a constant leak added by hand each step; the solver
itself has no leak term yet. Run: python scripts/make_banner.py
"""

import math
from pathlib import Path

import torch

from aether.solver import safe_dt, step

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
W, H = 1280, 400
THEMES = {
    "dark": {"bg": "#0B0D10", "ink": "#E8EAED", "muted": "#7D838C", "rule": "#262A30", "accent": "#FF6A2B"},
    "light": {"bg": "#FAFAF8", "ink": "#111316", "muted": "#6B7078", "rule": "#E1E3E6", "accent": "#E4501A"},
}
SANS = "'Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
MONO = "'SF Mono','JetBrains Mono',Menlo,Consolas,monospace"


def plume(t_end: float = 2.0) -> torch.Tensor:
    """Gas from a constant leak at (0.11, 0.42), wind blowing right and slightly down."""
    ux, uy, D, dx = 0.45, 0.07, 0.003, 1 / 64
    dt = safe_dt(ux, uy, D, dx)
    c = torch.zeros(1, 64, 64, dtype=torch.float64)
    for k in range(math.ceil(t_end / dt)):
        c[0, 27, 7] += dt * 1.0  # leak, added by hand
        c = step(c, ux, uy, D, dx, dt, x_first=k % 2 == 0)
    return c[0]


def svg(field: torch.Tensor, th: dict) -> str:
    cmax = field.max().item()
    x0, y0, px, py = 676, 12, 9.0, 6.0  # dot matrix, right half; cells drawn 1.5x wider than tall
    dots = []
    for j in range(64):
        for i in range(64):
            v = (field[j, i].item() / cmax) ** 0.45
            if v < 0.04:
                dots.append(f'<circle cx="{x0 + i * px:.1f}" cy="{y0 + j * py:.1f}" r="0.6" fill="{th["rule"]}"/>')
                continue
            dots.append(
                f'<circle cx="{x0 + i * px:.1f}" cy="{y0 + j * py:.1f}" r="{0.8 + 2.2 * v:.2f}" '
                f'fill="{th["ink"]}" fill-opacity="{0.25 + 0.75 * v:.2f}"/>'
            )
    sx, sy = x0 + 7 * px, y0 + 27 * py
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="AETHER: a simulated gas plume drawn as a dot matrix">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(dots)}
<circle cx="{sx:.1f}" cy="{sy:.1f}" r="7" fill="none" stroke="{th["accent"]}" stroke-width="1.2"/>
<line x1="{sx - 13:.1f}" y1="{sy:.1f}" x2="{sx - 9:.1f}" y2="{sy:.1f}" stroke="{th["accent"]}" stroke-width="1.2"/>
<line x1="{sx:.1f}" y1="{sy + 9:.1f}" x2="{sx:.1f}" y2="{sy + 13:.1f}" stroke="{th["accent"]}" stroke-width="1.2"/>
<text x="{sx - 4:.1f}" y="{sy - 18:.1f}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{th["accent"]}">SOURCE · HIDDEN</text>
<text x="64" y="150" font-family="{SANS}" font-size="56" font-weight="500" letter-spacing="18" fill="{th["ink"]}">AETHER</text>
<rect x="66" y="176" width="40" height="2" fill="{th["accent"]}"/>
<text x="64" y="214" font-family="{SANS}" font-size="19" fill="{th["ink"]}">Decision-making for physical AI.</text>
<text x="64" y="242" font-family="{SANS}" font-size="15" fill="{th["muted"]}">Infer what is happening. Know how unsure you are. Decide where to look next.</text>
<text x="64" y="340" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{th["muted"]}">RESEARCH PROTOTYPE  ·  SIMULATION ONLY  ·  v0.1</text>
<text x="{W - 40}" y="{H - 18}" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{th["muted"]}">SOLVER OUTPUT · 64×64 · ADVECTION–DIFFUSION · t = 2.0</text>
</svg>
'''


if __name__ == "__main__":
    field = plume()
    for name, th in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(svg(field, th))
        print("wrote", OUT / f"banner-{name}.svg")
