"""Shared matplotlib style: light surface, recessive grid, the reference categorical order (blue, orange, aqua, yellow),
plain colours in the SVG (no CSS variables), every figure saved as PNG and SVG in the document's figures/ folder."""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import common as C  # noqa: E402

C1, C2, C3, C4 = "#2a78d6", "#eb6834", "#1baf7a", "#eda100"
GREY = "#8a8985"
SURF = "#fcfcfb"
INK = "#0b0b0b"
INK2 = "#52514e"


def setup():
    plt.rcParams.update({
        "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF,
        "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.grid": True, "grid.color": "#e4e3df", "grid.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False, "font.size": 10, "axes.titlesize": 10.5,
        "legend.fontsize": 9, "svg.fonttype": "none", "lines.linewidth": 2,
    })


def finish(fig, ax, name):
    os.makedirs(C.FIG, exist_ok=True)
    ax.set_axisbelow(True)
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(C.FIG, f"{name}.{ext}"), dpi=150)
    plt.close(fig)
