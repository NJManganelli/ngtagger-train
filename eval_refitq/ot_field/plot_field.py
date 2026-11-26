"""Figure for the field note: the field over the OT module layout (r-z quarter view) and the predicted against the
measured 1/R scale and phi0 shift per |eta|. Reads out/field_grid.npz, out/stubs_layout.npz, out/field_numbers.json
(from field_layout.py) and the measured numbers of RESULTS.md P1b (typed below, validation TTbar 8).

  python plot_field.py <output.svg>
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
B_L1 = 3.8112

# tokens (reference palette, light mode)
SURF, INK, INK2, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#8a8984", "#e4e3df"
S1, S2, S3 = "#2a78d6", "#eb6834", "#1baf7a"          # categorical slots 1-3, fixed order
DIV = LinearSegmentedColormap.from_list(
    "bluegrayred", ["#0d366b", "#1c5cab", "#3987e5", "#86b6ef", "#cde2fb", "#f0efec", "#f6c8c2", "#e34948"])

# measured, RESULTS.md P1b (validation TTbar 8, prompt particles both chains find)
BINS = [(0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)]
SCALE_CHAIN = [0.55, 0.40, -0.01, -0.88, -2.21, -2.17]
SCALE_HYB = [0.41, 0.34, 0.04, -0.43, -1.13, -1.83]
PHI_BINS = [(0, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4)]
PHI_CHAIN_QP = [0.16, 0.06, -0.32, -0.76, -0.80]       # mrad, q+ ; q- is the mirror within 0.1


def module_segments(st):
    """One segment per module (detId): the stubs' extent along their principal direction in (|z|, r)."""
    z, r, det = np.abs(st["z"]), st["r"], st["detId"].astype(np.int64)
    order = np.argsort(det, kind="stable")
    det, z, r, ps = det[order], z[order], r[order], st["isPS"][order]
    cuts = np.flatnonzero(np.diff(det)) + 1
    segs = []
    for zz, rr, pp in zip(np.split(z, cuts), np.split(r, cuts), np.split(ps, cuts)):
        if len(zz) < 2:
            continue
        pts = np.stack([zz, rr], 1)
        c = pts.mean(0)
        u, s, vt = np.linalg.svd(pts - c, full_matrices=False)
        d = vt[0]
        t = (pts - c) @ d
        if t.max() - t.min() > 15:          # not one module (a module is at most ~10 cm long)
            continue
        segs.append((c + t.min() * d, c + t.max() * d, pp.mean() > 0.5))
    return segs


def draw_layout(ax, segs):
    from matplotlib.collections import LineCollection
    ps = [[a, b] for a, b, isps in segs if isps]
    ss = [[a, b] for a, b, isps in segs if not isps]
    ax.add_collection(LineCollection(ps, colors=INK, linewidths=1.6, capstyle="butt", zorder=4, rasterized=True))
    ax.add_collection(LineCollection(ss, colors=INK2, linewidths=2.2, capstyle="butt", zorder=4, rasterized=True))
    ax.add_collection(LineCollection(ss, colors="#ffffff", linewidths=0.9, capstyle="butt", zorder=5, rasterized=True))


def eta_lines(ax, zmax=280, rmax=115):
    for eta in (0.4, 0.8, 1.2, 1.6, 2.0, 2.4):
        th = 2 * np.arctan(np.exp(-eta))
        zr = 1 / np.tan(th)
        z_end, r_end = (rmax * zr, rmax) if rmax * zr <= zmax else (zmax, zmax / zr)
        ax.plot([0, z_end], [0, r_end], color=MUTED, lw=0.8, ls=(0, (4, 3)), zorder=3)
        if r_end >= rmax - 1e-6:
            ax.text(z_end, rmax + 2, f"η {eta}", ha="center", va="bottom", fontsize=8, color=INK2)
        else:
            ax.text(zmax + 2, r_end, f"η {eta}", ha="left", va="center", fontsize=8, color=INK2)


def field_map(ax, Z, R, val, title, levels):
    norm = BoundaryNorm(levels, DIV.N, extend="both")
    cf = ax.contourf(Z * 100, R * 100, val, levels=levels, cmap=DIV, norm=norm, extend="both", zorder=1)
    cf.set_rasterized(True)
    cs = ax.contour(Z * 100, R * 100, val, levels=[lv for lv in levels if lv in (-6, -4, -3, -2, -1, -0.5, 0)],
                    colors=INK2, linewidths=0.6, zorder=2)
    ax.clabel(cs, fmt=lambda v: f"{v:g} %", fontsize=7, colors=INK2, inline=True)
    ax.set_xlim(0, 280)
    ax.set_ylim(0, 115)
    ax.set_aspect("equal")
    ax.set_xlabel("|z| [cm]", color=INK2)
    ax.set_ylabel("r [cm]", color=INK2)
    ax.set_title(title, loc="left", fontsize=10, color=INK, pad=16)
    return cf


def style(ax):
    ax.set_facecolor(SURF)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)


def main():
    svg = sys.argv[1]
    g = np.load(os.path.join(OUT, "field_grid.npz"))
    st = np.load(os.path.join(OUT, "stubs_layout.npz"))
    num = json.load(open(os.path.join(OUT, "field_numbers.json")))
    Z, R = np.meshgrid(g["z"], g["r"])
    bz, br = g["bz"], g["br"]
    with np.errstate(divide="ignore", invalid="ignore"):
        beff = np.where(R > 0.005, bz - br * Z / np.maximum(R, 1e-9), bz)   # bending field for a track from (0,0)
    dev_bz = (bz / B_L1 - 1) * 100
    dev_beff = (beff / B_L1 - 1) * 100
    segs = module_segments(st)

    plt.rcParams.update({"font.family": "DejaVu Sans", "svg.fonttype": "none"})
    fig = plt.figure(figsize=(11, 13.2), facecolor=SURF)
    gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 0.85], hspace=0.42, wspace=0.25)
    levels = [-8, -6, -5, -4, -3, -2.5, -2, -1.5, -1, -0.5, -0.25, 0, 0.25, 0.5]

    ax1 = fig.add_subplot(gs[0, :])
    style(ax1)
    cf = field_map(ax1, Z, R, dev_bz, "A. Axial field B_z against the 3.8112 T the L1 fit assumes "
                                      "(CMSSW tracker-volume field model)", levels)
    draw_layout(ax1, segs)
    eta_lines(ax1)

    ax2 = fig.add_subplot(gs[1, :])
    style(ax2)
    field_map(ax2, Z, R, dev_beff, "B. Field that bends a track from the origin through each point: "
                                   "B_z − B_r · (z / r), against 3.8112 T", levels)
    draw_layout(ax2, segs)
    eta_lines(ax2)

    cb = fig.colorbar(cf, ax=[ax1, ax2], orientation="vertical", ticks=levels, fraction=0.025, pad=0.08,
                      aspect=40)
    cb.ax.tick_params(labelsize=7, colors=INK2)
    cb.set_label("field − 3.8112 T, in % of 3.8112 T   (blue: weaker than the fit assumes)", fontsize=8,
                  color=INK2)
    cb.outline.set_visible(False)

    # legend for the modules
    from matplotlib.lines import Line2D
    h = [Line2D([], [], color=INK, lw=1.8, label="PS modules"),
         Line2D([], [], color=INK2, lw=2.4, label="2S modules (outlined)"),
         Line2D([], [], color=MUTED, lw=0.8, ls=(0, (4, 3)), label="straight line from the origin at |η|")]
    ax1.legend(handles=h, loc="lower right", fontsize=8, frameon=True, facecolor=SURF, edgecolor=GRID,
               framealpha=1).set_zorder(10)

    # C. 1/R scale
    pred = num["predicted_pt10"]
    eta = np.array([p["eta"] for p in pred])
    sc = np.array([p["scale_q+1"] for p in pred]) * 100
    dph = np.array([p["dphi0_mrad_q+1"] for p in pred])
    ax3 = fig.add_subplot(gs[2, 0])
    style(ax3)
    ax3.axhline(0, color=GRID, lw=1, zorder=0)
    ax3.plot(eta, sc, color=S1, lw=2, label="field model prediction", zorder=3)
    xm = np.array([(a + b) / 2 for a, b in BINS])
    xe = np.array([(b - a) / 2 for a, b in BINS])
    ax3.errorbar(xm - 0.02, SCALE_CHAIN, xerr=xe, fmt="o", ms=6, color=S2, mec=SURF, mew=1.5, elinewidth=1.2,
                 capsize=0, label="ranking + broken-line chain, measured", zorder=4)
    ax3.errorbar(xm + 0.02, SCALE_HYB, xerr=xe, fmt="s", ms=6, color=S3, mec=SURF, mew=1.5, elinewidth=1.2,
                 capsize=0, label="4-parameter hybrid (emulated), measured", zorder=4)
    ax3.set_xlim(0, 2.45)
    ax3.set_xlabel("|η|", color=INK2)
    ax3.set_ylabel("fitted 1/R ÷ true 1/R − 1  [%]", color=INK2)
    ax3.set_title("C. 1/R scale of a uniform-field fit", loc="left", fontsize=10, color=INK)
    ax3.legend(fontsize=7.5, frameon=False, loc="lower left")
    ax3.grid(axis="y", color=GRID, lw=0.6)

    # D. phi0 shift, positive charge
    ax4 = fig.add_subplot(gs[2, 1])
    style(ax4)
    ax4.axhline(0, color=GRID, lw=1, zorder=0)
    ax4.plot(eta, dph, color=S1, lw=2, label="field model prediction", zorder=3)
    xm2 = np.array([(a + b) / 2 for a, b in PHI_BINS])
    xe2 = np.array([(b - a) / 2 for a, b in PHI_BINS])
    ax4.errorbar(xm2, PHI_CHAIN_QP, xerr=xe2, fmt="o", ms=6, color=S2, mec=SURF, mew=1.5, elinewidth=1.2,
                 capsize=0, label="ranking + broken-line chain, measured", zorder=4)
    ax4.set_xlim(0, 2.45)
    ax4.set_xlabel("|η|", color=INK2)
    ax4.set_ylabel("median φ0 shift, positive charge [mrad]", color=INK2)
    ax4.set_title("D. φ0 shift (negative charge: mirror image)", loc="left", fontsize=10, color=INK)
    ax4.legend(fontsize=7.5, frameon=False, loc="lower left")
    ax4.grid(axis="y", color=GRID, lw=0.6)

    fig.text(0.125, 0.035, "Field: CMSSW MagneticField/ParametrizedEngine (TOSCA 1103l, tuned on the 2006 MTCC field "
             "measurement; valid r < 115 cm, |z| < 280 cm). Modules: OT stubs of TTbar training file 1 (20 events), "
             "folded to |z|.\nPrediction: tracks of pT 10 GeV from the origin propagated through the field; their "
             "layer and disc crossings fitted with a uniform-field circle and converted with 3.8112 T\n(steps where "
             "a track gains or loses a layer). Measured: validation TTbar 8 (RESULTS.md, P1b).", fontsize=7, color=INK2, va="bottom")
    fig.savefig(svg, facecolor=SURF, bbox_inches="tight", dpi=200)
    fig.savefig(svg.replace(".svg", ".png"), facecolor=SURF, bbox_inches="tight", dpi=110)
    print("modules drawn:", len(segs), "PS", sum(s[2] for s in segs))


if __name__ == "__main__":
    main()
