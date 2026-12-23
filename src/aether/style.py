"""The AETHER look: ink on paper with one signal orange. Meanings are in docs/DESIGN.md."""

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

INK = "#111316"
PAPER = "#FAFAF8"
SIGNAL = "#E4501A"  # the leak, the target, or the one thing to look at
MUTED = "#6B7078"  # labels
GREY = "#9AA0A6"  # context
RULE = "#E1E3E6"  # hairlines

# stops at slate, not black, so black reading dots and labels stay visible on top
INK_MAP = LinearSegmentedColormap.from_list("aether_ink", [PAPER, "#C3C8CE", "#59616B"])
SIGNAL_MAP = LinearSegmentedColormap.from_list("aether_signal", [PAPER, "#F6B99D", SIGNAL])


def use_style() -> None:
    """Apply the look to every matplotlib plot made after this call."""
    plt.rcParams.update(
        {
            "figure.dpi": 110,
            "figure.facecolor": PAPER,
            "axes.facecolor": PAPER,
            "savefig.facecolor": PAPER,
            "font.family": "sans-serif",
            "font.sans-serif": ["Inter", "Helvetica Neue", "Helvetica", "Arial", "DejaVu Sans"],
            "text.color": INK,
            "axes.labelcolor": MUTED,
            "axes.titlecolor": INK,
            "axes.titlelocation": "left",
            "axes.titlesize": 11,
            "axes.titleweight": "medium",
            "axes.edgecolor": GREY,
            "axes.linewidth": 0.8,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "lines.linewidth": 2,
        }
    )
