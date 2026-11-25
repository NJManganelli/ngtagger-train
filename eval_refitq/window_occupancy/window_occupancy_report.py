"""Figures and tables of the window occupancy (window_occupancy.py count -> counts_fNN.npz) for
doc-archive/track-mvas-unattached-clusters/window_occupancy/.

  python -I window_occupancy_report.py
"""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import MaxNLocator  # noqa: E402
import numpy as np  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/window_occupancy"
DOC = os.path.expanduser("~/smartpixels/doc-archive/track-mvas-unattached-clusters/window_occupancy")
FILES = [1, 2, 3, 5, 7, 8, 9, 10]
SIZING, HELD_OUT = (1, 2, 3, 5), (7, 8, 9, 10)
SURF = [1, 2, 3, 4, 11, 12, 13, 14]
NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
WHERE = {1: "barrel r = 2.85 cm", 2: "barrel r = 5.95 cm", 3: "barrel r = 10.33 cm", 4: "barrel r = 14.50 cm",
         11: "disc |z| = 25.65 cm", 12: "disc |z| = 32.65 cm", 13: "disc |z| = 41.57 cm", 14: "disc |z| = 52.97 cm"}
# benchmark |eta| lines: (label, low, high); one-sided at the ends
ETAS = [("0.0", 0.0, 0.1), ("0.4", 0.3, 0.5), ("0.8", 0.7, 0.9), ("1.4", 1.3, 1.5), ("1.8", 1.7, 1.9), ("2.2", 2.1, 2.3),
        ("2.4", 2.3, 9.0)]
ETA_TXT = {"0.0": "|η| < 0.1", "0.4": "0.3-0.5", "0.8": "0.7-0.9", "1.4": "1.3-1.5", "1.8": "1.7-1.9", "2.2": "2.1-2.3",
           "2.4": "|η| ≥ 2.3"}
PTS = [("2-3 GeV", 2, 3), ("3-5 GeV", 3, 5), ("5-10 GeV", 5, 10), ("10+ GeV", 10, 1e9)]
MIN_CROSS = 200
# the reference categorical palette in fixed order (dataviz skill palette.md, light slots 1-7), plus line styles as the
# second encoding (the CVD validator could not be run: no Node.js)
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6"]
STYLES = ["-", "--", "-", "--", "-", "--", "-"]
INK, INK2, GRID, SURFACE = "#0b0b0b", "#52514e", "#e6e5e1", "#fcfcfb"


def load():
    R = [dict(np.load(os.path.join(OUT, f"counts_f{f:02d}.npz"))) for f in FILES]
    return {k: np.concatenate([r[k] for r in R]) for k in R[0]}


def sel_eta(R, lo, hi):
    return (R["abs_eta"] >= lo) & (R["abs_eta"] < hi)


def xmax_for(R, s, tag):
    m = R["surface"] == s
    q = max([np.percentile(R["n" + tag][m & sel_eta(R, lo, hi)], 99.5) for _, lo, hi in ETAS
             if (m & sel_eta(R, lo, hi)).sum() >= MIN_CROSS] + [4])
    return int(np.ceil(q)) + 1


def panel_lines(ax, R, s, tag, groups, xmax, cumulative):
    for i, (lab, m) in enumerate(groups):
        n = R["n" + tag][m]
        if len(n) < MIN_CROSS:
            continue
        c = np.minimum(n, xmax)
        h = np.bincount(c, minlength=xmax + 1)[:xmax + 1] / len(c)
        y = np.cumsum(h) if cumulative else h
        x = np.arange(xmax + 1)
        if cumulative:
            ax.step(x, y, where="post", color=COLORS[i], ls=STYLES[i], lw=1.4, label=lab)
        else:
            yy = np.where(y > 0, y, np.nan)
            ax.step(x, yy, where="mid", color=COLORS[i], ls=STYLES[i], lw=1.2 if xmax > 120 else 1.5, label=lab)
    if xmax > 15:              # linear up to 10, logarithmic beyond: small counts (slots) stay readable next to long tails
        ax.set_xscale("symlog", linthresh=10, linscale=1.0)
        ax.set_xlim(0, xmax + 0.5)
        ticks = [t for t in (0, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if t < xmax * 0.55]
    else:
        ax.set_xlim(-0.5, xmax + 0.5)
        ticks = [int(t) for t in MaxNLocator(nbins=5, integer=True).tick_values(0, xmax) if 0 <= t < xmax * 0.88]
    ticks.append(xmax)
    ax.set_xticks(ticks)
    ax.set_xticks([], minor=True)
    ax.set_xticklabels([str(t) for t in ticks[:-1]] + [f"≥{xmax}"])
    if cumulative:
        ax.set_ylim(0, 1.02)
    else:
        ax.set_yscale("log")
        ax.set_ylim(1e-4, 1.2)


def style(ax, s, i_row, i_col, cumulative, total):
    ax.set_facecolor(SURFACE)
    ax.set_title(f"{NAME[s]} ({WHERE[s]})", fontsize=10, color=INK)
    ax.grid(True, color=GRID, lw=0.6, zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#a8a7a1")
    ax.tick_params(labelsize=8.5, colors=INK2)
    if i_row == 1:
        ax.set_xlabel("clusters in the window (own included)", fontsize=9, color=INK2)
    if i_col == 0:
        ax.set_ylabel("fraction of crossings with ≤ N clusters" if cumulative else "fraction of crossings", fontsize=9,
                      color=INK2)


def figure(R, tag, kind, groups_of, title, fname, legend_title):
    fig, axes = plt.subplots(2, 4, figsize=(15, 7.2), facecolor=SURFACE)
    cumulative = kind == "cumulative"
    for k, s in enumerate(SURF):
        ax = axes[k // 4, k % 4]
        m = R["surface"] == s
        groups = groups_of(m)
        xmax = xmax_for(R, s, tag)
        panel_lines(ax, R, s, tag, groups, xmax, cumulative)
        style(ax, s, k // 4, k % 4, cumulative, f"last bin: ≥ {xmax}" if True else "")
        if not any(len(R["n" + tag][g]) >= MIN_CROSS for _, g in groups):
            ax.text(0.5, 0.5, "no crossings in these bins", transform=ax.transAxes, ha="center", va="center", color=INK2,
                    fontsize=9)
    hnd = [plt.Line2D([], [], color=COLORS[i], ls=STYLES[i], lw=1.8) for i in range(len(groups))]
    fig.legend(hnd, [g[0] for g in groups], loc="upper center", ncol=len(groups), fontsize=9.5, frameon=False,
               title=legend_title, title_fontsize=9.5, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle(title + "\nx: linear up to 10 clusters, logarithmic above (panels reaching beyond 15); last bin = overflow",
                 fontsize=11, color=INK, y=0.997, va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(DOC, f"{fname}.{ext}"), dpi=140, facecolor=SURFACE)
    plt.close(fig)


def q(n, p):
    return float(np.percentile(n, p)) if len(n) else float("nan")


def tables(R, W):
    out = []
    held = np.isin(R["fnum"], HELD_OUT)
    for tag in ("98", "99"):
        out += [f"### Window {tag} %: clusters in the window per crossing (all 8 files), window and containment", "",
                "Count: every SmartPixels cluster of that surface inside the window, the track's own cluster included. "
                "Half-widths: the median over the line's crossings of W_u (r-φ) and W_v (z on the barrel, r on the discs), "
                "in µm. Containment: the share of crossings whose track has its own (TRUTH-ONLY) cluster on the surface "
                "with that cluster inside the window, on the held-out files 7-10 (and on the sizing files 1, 2, 3, 5).", "",
                "| surface | \\|η\\| | crossings | mean | median | 90 % | 99 % | 99.9 % | max | W_u median [µm] | W_v median [µm] | containment, held out (crossings with own cluster) | containment, sizing files |",
                "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for s in SURF:
            for lab, lo, hi in ETAS:
                m = (R["surface"] == s) & sel_eta(R, lo, hi)
                if m.sum() < MIN_CROSS:
                    continue
                n = R["n" + tag][m]
                ho = m & held & R["has_own"]
                si = m & ~held & R["has_own"]
                out.append(f"| {NAME[s]} | {ETA_TXT[lab]} | {m.sum():,} | {n.mean():.2f} | {q(n, 50):.0f} | {q(n, 90):.0f} | "
                           f"{q(n, 99):.0f} | {q(n, 99.9):.0f} | {n.max()} | {np.median(R['Wu' + tag][m]) * 1e4:.0f} | "
                           f"{np.median(R['Wv' + tag][m]) * 1e4:.0f} | {R['own_in' + tag][ho].mean():.4f} ({ho.sum():,}) | "
                           f"{R['own_in' + tag][si].mean():.4f} |")
        out.append("")
        out += [f"### Window {tag} %: containment on the held-out files per pT bin (all |η| of the crossing surface)", "",
                "| surface | " + " | ".join(p[0] for p in PTS) + " | all |", "|---|" + "---|" * (len(PTS) + 1)]
        for s in SURF:
            cells = []
            for _, lo, hi in PTS:
                m = (R["surface"] == s) & held & R["has_own"] & (R["pt"] >= lo) & (R["pt"] < hi)
                cells.append(f"{R['own_in' + tag][m].mean():.4f} ({m.sum():,})")
            m = (R["surface"] == s) & held & R["has_own"]
            out.append(f"| {NAME[s]} | " + " | ".join(cells) + f" | {R['own_in' + tag][m].mean():.4f} |")
        out.append("")
    out += ["### The window parametrization (sized on TTbar files 1, 2, 3, 5)", "",
            "Per surface, |η| cell of 0.1 and target T: the shape s(pT) = sqrt(A² + (B/pT)²) per direction, fitted with "
            "the pT bins weighted equally to the (1 − (1 − T)/2) quantile of |u| (r-φ) and |v| (z on the barrel, r on the "
            "discs) of the own-cluster residuals; then W = k × s(pT), with (k_u, k_v) the smallest-area pair holding "
            "T + 0.25 % + one binomial error of the own clusters, per pT class (< 5, 5-10, ≥ 10 GeV). Cells and classes "
            "with fewer than 300 pairs are pooled with neighbouring |η| cells. Shown at the benchmark |η| cells for "
            "the < 5 GeV class; everything in `windows.json`.", "",
            "| surface | \\|η\\| cell | pairs (cells pooled) | 98 %: A_u, B_u [µm, µm·GeV] | 98 %: A_v, B_v | 98 %: k_u, k_v | 99 %: A_u, B_u | 99 %: A_v, B_v | 99 %: k_u, k_v |",
            "|---|---|---|---|---|---|---|---|---|"]
    for s in SURF:
        rows = W["surfaces"][NAME[s]]
        for lab, lo, hi in ETAS:
            c = min(int(round(float(lab) / 0.1)), 25)
            r = rows[c]
            if r is None:
                continue
            cells = []
            for t in ("0.98", "0.99"):
                sh, f = r["shape"][t], r["f"][t][0]
                cells += [f"{sh['u'][0] * 1e4:.0f}, {sh['u'][1] * 1e4:.0f}", f"{sh['v'][0] * 1e4:.0f}, {sh['v'][1] * 1e4:.0f}",
                          f"{f[0]:.2f}, {f[1]:.2f}" if f else "—"]
            out.append(f"| {NAME[s]} | {c / 10:.1f}-{(c + 1) / 10:.1f} | {r['n_pairs']:,} ({r['cells_pooled'][0] / 10:.1f}-"
                       f"{(r['cells_pooled'][1] + 1) / 10:.1f}) | " + " | ".join(cells) + " |")
    return out


def main():
    os.makedirs(DOC, exist_ok=True)
    R = load()
    W = json.load(open(os.path.join(OUT, "windows.json")))
    eta_groups = lambda m: [(f"|η| {lab} ({ETA_TXT[lab]})" if lab not in ("0.0", "2.4") else f"{ETA_TXT[lab]}",  # noqa: E731
                             m & sel_eta(R, lo, hi)) for lab, lo, hi in ETAS]
    for tag in ("98", "99"):
        for kind in ("distribution", "cumulative"):
            figure(R, tag, kind, eta_groups,
                   f"Clusters in the naive outer-tracker window ({tag} % own-cluster containment), per surface and |η|, "
                   f"TTbar 200 pileup, {'cumulative' if kind == 'cumulative' else 'distribution'}",
                   f"occupancy_w{tag}_{kind}", "benchmark |η| (bin)")
        for eta_lab in ("0.4", "1.8"):
            lo, hi = next((a, b) for l_, a, b in ETAS if l_ == eta_lab)
            pt_groups = lambda m, lo=lo, hi=hi: [(lab, m & sel_eta(R, lo, hi) & (R["pt"] >= a) & (R["pt"] < b))  # noqa: E731
                                                 for lab, a, b in PTS]
            figure(R, tag, "distribution", pt_groups,
                   f"Clusters in the naive outer-tracker window ({tag} % containment) by track pT, at |η| {ETA_TXT[eta_lab]}",
                   f"occupancy_w{tag}_pt_eta{eta_lab.replace('.', 'p')}", "OT track pT")
    open(os.path.join(DOC, "tables.md"), "w").write("\n".join(tables(R, W)) + "\n")
    print("crossings", len(R["pt"]), "tracks crossing at least one surface",
          len(np.unique(np.column_stack([R["fnum"], R["event"], R["track"]]), axis=0)))


if __name__ == "__main__":
    main()
