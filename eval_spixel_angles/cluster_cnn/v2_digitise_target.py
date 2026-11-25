"""Digitise the red "MLP Full" step histograms from the user's reference image (emu_target/mlp_full_reference.png, a copy
of the user's screenshot) -> emu_target/mlp_full_digitised.csv + emu_target/digitisation_overlay.png.

Method: axes from the frame lines and the tick marks (y: log10, majors 1e6..1e0 on the panel-1 left spine, shared by all
panels; x: labelled majors per panel), linear least-squares pixel->value fits. Bin edges: vertical risers of ALL coloured
curves (the curves share one binning), fitted to a uniform grid. Bin height: the row of the red (214,39,40) horizontal
segment in the bin interior (median of the red-pixel rows, centre of the 2-3 px line). Where red is HIDDEN under a later-
drawn curve (orange/green/blue/purple), the height is taken from the red vertical risers at the bin's edges (their far end),
else from the covering curve's segment closest to the neighbour interpolation; such bins are flagged. Bins whose red line
lies at/below the frame bottom are recorded as count < 10^-0.3 (i.e. 0 or 1-count uncertainty).
The grid's overshoot bin at each end (only an outer riser) is dropped.
Panel variables are in the PixelAV frame of the image: R_x, R_y [um], R_alpha, R_beta [deg]; the CMS swap is applied later.
"""
import os, numpy as np, pandas as pd
from PIL import Image
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "emu_target")
a = np.asarray(Image.open(os.path.join(D, "mlp_full_reference.png")).convert("RGB")).astype(int)
TOP, BOT = 241, 774
PANELS = {"R_x_um": (133, 570, [(219, -100), (351.5, 0), (484.5, 100)]),
          "R_y_um": (620, 1057, [(627, -40), (733, -20), (839, 0), (945, 20), (1051, 40)]),
          "R_alpha_deg": (1090, 1527, [(1143, -50), (1308.5, 0), (1474.5, 50)]),
          "R_beta_deg": (1591, 2028, [(1644, -50), (1809.5, 0), (1975.5, 50)])}
YT = np.array([(266.5, 6), (347, 5), (428, 4), (508.5, 3), (589, 2), (669.5, 1), (750, 0)])
by, ay = np.polyfit(YT[:, 0], YT[:, 1], 1)
row2log = lambda r: by * r + ay
r, g, b = a[..., 0], a[..., 1], a[..., 2]
RED = (r > 150) & (g < 120) & (b < 120) & (r - g > 90) & (np.abs(g - b) < 40)
COL = ((np.max(a, 2) - np.min(a, 2)) > 60)                       # any coloured (non-grey) pixel
rows_out, fits = [], {}
for name, (L, R, xt) in PANELS.items():
    xt = np.array(xt, float); bx, ax_ = np.polyfit(xt[:, 0], xt[:, 1], 1)
    col2x = lambda c: bx * c + ax_
    # risers: columns with a long vertical coloured run inside the frame
    colcount = COL[TOP + 2:BOT - 1, L + 2:R - 1].sum(0)
    ris = np.where(colcount > 8)[0] + L + 2
    groups = np.split(ris, np.where(np.diff(ris) > 2)[0] + 1)
    xs = np.array([gp.mean() for gp in groups if len(gp)])
    gap = np.median(np.diff(xs)); gap = np.median(np.diff(xs)[np.abs(np.diff(xs) / gap - 1) < 0.3])
    k = np.round((xs - xs[0]) / gap); p = np.polyfit(k, xs, 1)       # uniform grid through the risers
    kk = np.arange(np.floor((L - p[1]) / p[0]) + 1, np.ceil((R - p[1]) / p[0]))
    edges_px = p[0] * kk + p[1]; edges_px = edges_px[(edges_px > L - 2) & (edges_px < R + 2)]
    fits[name] = dict(px_per_unit=1 / bx, bin_width=p[0] * bx, n_edges=len(edges_px))
    prev = None
    for i in range(len(edges_px) - 1):
        c0, c1 = int(np.ceil(edges_px[i] + 3)), int(np.floor(edges_px[i + 1] - 3))
        lo, hi = col2x(edges_px[i]), col2x(edges_px[i + 1])
        seg = RED[TOP + 1:BOT + 3, c0:c1 + 1]
        rr = np.where(seg.any(1))[0] + TOP + 1
        flag = "red"
        if len(rr):
            # the horizontal segment = rows present in most interior columns
            frac = seg.mean(1); rows_h = np.where(frac > 0.5)[0] + TOP + 1
            row = rows_h.mean() if len(rows_h) else np.median(rr)
        else:
            # hidden: red riser pixels at the two edges
            cand = []
            for ec in (int(round(edges_px[i])), int(round(edges_px[i + 1]))):
                rv = np.where(RED[TOP + 1:BOT + 3, max(ec - 2, 0):ec + 3].any(1))[0] + TOP + 1
                if len(rv):
                    cand += [rv.min(), rv.max()]
            cov = np.where(COL[TOP + 1:BOT + 3, c0:c1 + 1].mean(1) > 0.5)[0] + TOP + 1
            covrows = [np.mean(g_) for g_ in np.split(cov, np.where(np.diff(cov) > 1)[0] + 1) if len(g_)]
            ref = prev if prev is not None else (np.mean(cand) if cand else BOT)
            pool = covrows if covrows else cand
            row = min(pool, key=lambda v: min([abs(v - c) for c in cand]) if cand else abs(v - ref)) if pool else np.nan
            flag = "hidden(covered)" if covrows else "hidden(riser)"
        if row >= BOT - 1:
            val, flag = 0.0, flag + ",at_or_below_axis"
        else:
            val = 10 ** row2log(row)
        # digitisation uncertainty: +-1 px in row -> +-(by) decades
        rows_out.append(dict(panel=name, lo=lo, hi=hi, count=val, log10_count=np.log10(val) if val > 0 else np.nan,
                             row_px=row, flag=flag, rel_unc_1px=10 ** abs(by) - 1))
        prev = row
T = pd.DataFrame(rows_out)
# the uniform grid overshoots the histogram range by one bin at each end: those end bins are only the outer risers
# (flag hidden(riser)) -> dropped
keep = []
for name, t in T.groupby("panel", sort=False):
    t = t.copy()
    while len(t) and t.iloc[0].flag.startswith("hidden(riser)"):
        t = t.iloc[1:]
    while len(t) and t.iloc[-1].flag.startswith("hidden(riser)"):
        t = t.iloc[:-1]
    keep.append(t)
T = pd.concat(keep, ignore_index=True)
T.to_csv(os.path.join(D, "mlp_full_digitised.csv"), index=False)
print(pd.DataFrame(fits).T); print("decades per px:", abs(by), "-> +-1 px =", f"{100*(10**abs(by)-1):.1f}% in count")
print(T.groupby("panel").flag.value_counts())
# overlay proof: image with the digitised steps redrawn in black dashes
fig, ax = plt.subplots(figsize=(21.6, 9.14), dpi=100)
ax.imshow(a.astype(np.uint8)); ax.set_axis_off()
for name, (L, R, xt) in PANELS.items():
    xt = np.array(xt, float); bx, ax_ = np.polyfit(xt[:, 0], xt[:, 1], 1)
    t = T[T.panel == name]
    for rw in t.itertuples():
        y = (np.log10(max(rw.count, 10 ** -0.3)) - ay) / by
        x0, x1 = (rw.lo - ax_) / bx, (rw.hi - ax_) / bx
        ax.plot([x0, x1], [y, y], color="#000000" if rw.flag == "red" else "#00a0ff", lw=1.2, ls="--")
fig.savefig(os.path.join(D, "digitisation_overlay.pdf"), bbox_inches="tight", dpi=100)
print(T.to_string())
