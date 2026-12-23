"""Draw the README banner (light and dark) from a real solver run.

The plume is our solver (`step`) with a constant leak added by hand each step; the solver
itself has no leak term yet. Run: python scripts/make_banner.py
"""

import math
from pathlib import Path

import torch

from aether.solver import safe_dt, step
from aether.style import INK, MUTED, PAPER, RULE, SIGNAL

OUT = Path(__file__).resolve().parents[1] / "docs" / "assets"
W, H = 1280, 400
THEMES = {
    "dark": {"bg": "#0B0D10", "ink": "#E8EAED", "muted": "#7D838C", "rule": "#262A30", "accent": "#FF6A2B", "bar_end": "#FFC23A"},
    "light": {"bg": PAPER, "ink": INK, "muted": MUTED, "rule": RULE, "accent": SIGNAL, "bar_end": "#FFA01F"},
}
SANS = "'Inter','Helvetica Neue',Helvetica,Arial,sans-serif"
# The lambda is a shape, not text, so its width never depends on the reader's fonts
L0, L1 = 63.6, 101.8  # left and right foot; the bar below uses the same two numbers
LAMBDA = f"M{L0} 176L78.95 136H86.4L{L1} 176H94.3L82.7 142.9L70.85 176Z"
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
    x0, y0, px, py = 676, 40, 9.0, 4.6  # dot matrix, right half; cells drawn wider than tall
    sx, sy = x0 + 7 * px, y0 + 27 * py
    label = (x0 - 4, sy - 40, x0 + 120, sy - 18)  # clear area for the SOURCE label

    def clear(x: float, y: float) -> bool:
        return label[0] <= x <= label[2] and label[1] <= y <= label[3]

    dots = []
    for j in range(64):
        for i in range(64):
            v = (field[j, i].item() / cmax) ** 0.45
            if v < 0.04:
                if clear(x0 + i * px, y0 + j * py):
                    continue
                dots.append(f'<circle cx="{x0 + i * px:.1f}" cy="{y0 + j * py:.1f}" r="0.6" fill="{th["rule"]}"/>')
                continue
            dots.append(
                f'<circle cx="{x0 + i * px:.1f}" cy="{y0 + j * py:.1f}" r="{0.8 + 2.2 * v:.2f}" '
                f'fill="{th["ink"]}" fill-opacity="{0.25 + 0.75 * v:.2f}"/>'
            )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="AETHER. A simulated gas plume drawn as a dot matrix.">
<rect width="{W}" height="{H}" fill="{th["bg"]}"/>
{"".join(dots)}
<circle cx="{sx:.1f}" cy="{sy:.1f}" r="7" fill="none" stroke="{th["accent"]}" stroke-width="1.2"/>
<line x1="{sx - 13:.1f}" y1="{sy:.1f}" x2="{sx - 9:.1f}" y2="{sy:.1f}" stroke="{th["accent"]}" stroke-width="1.2"/>
<line x1="{sx:.1f}" y1="{sy + 9:.1f}" x2="{sx:.1f}" y2="{sy + 13:.1f}" stroke="{th["accent"]}" stroke-width="1.2"/>
<text x="{sx - 4:.1f}" y="{sy - 22:.1f}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{th["accent"]}">SOURCE</text>
<defs><linearGradient id="heat" x1="0" x2="1" y1="0" y2="0">
<stop offset="0" stop-color="#E0301E"/><stop offset="0.5" stop-color="#FF6A2B"/><stop offset="1" stop-color="{th["bar_end"]}"/>
</linearGradient></defs>
<path d="{LAMBDA}" fill="{th["ink"]}"/>
<text x="119.35" y="176" font-family="{SANS}" font-size="56" font-weight="500" letter-spacing="18" fill="{th["ink"]}">ETHER</text>
<rect x="{L0}" y="198" width="{L1 - L0:.1f}" height="2" fill="url(#heat)"/>
<text x="62.25" y="234" font-family="{SANS}" font-size="17" fill="{th["muted"]}">Leak source localisation under uncertainty.</text>
<text x="64" y="{H - 30}" font-family="{MONO}" font-size="11" letter-spacing="2" fill="{th["muted"]}">RESEARCH PROTOTYPE  ·  SIMULATION ONLY</text>
<text x="{x0}" y="{H - 30}" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{th["muted"]}">SOLVER OUTPUT · 64 × 64 · t = 2.0</text>
</svg>
'''


if __name__ == "__main__":
    field = plume()
    for name, th in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(svg(field, th))
        print("wrote", OUT / f"banner-{name}.svg")
