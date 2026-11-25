"""Direct comparison in the IMAGE's own (PixelAV) axes: the digitised MLP-Full image (1x), the SmartPixels Conv1D_Full dump
rescaled to physical units (1x), and the target (1.5 x image). No Q, no Phase-2, no emulator."""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
HERE = os.path.dirname(os.path.abspath(__file__))
SF = {"x": 123.36842467213701, "y": 30.935225317219164, "cotA": 6.528905408493022, "cotB": 1.8827422609846889}
D = pd.read_parquet(os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet"))
for v in SF: D[v] *= SF[v]; D[v + "true"] *= SF[v]
deg = lambda c: np.degrees(np.arctan(c))
RES = {"R_x_um": D.x - D.xtrue, "R_y_um": D.y - D.ytrue,
       "R_alpha_deg": deg(D.cotA) - deg(D.cotAtrue), "R_beta_deg": deg(D.cotB) - deg(D.cotBtrue)}   # pred - true
T = pd.read_csv(os.path.join(HERE, "emu_target/mlp_full_digitised.csv"))
def core_rms(r):
    r = r[np.isfinite(r)]; m = np.median(r); s = 1.4826 * np.median(np.abs(r - m)); k = np.abs(r - m) < 2.5 * s
    for _ in range(20):
        mu, sd = r[k].mean(), r[k].std(); k2 = np.abs(r - mu) < 2.5 * sd
        if (k2 == k).all(): break
        k = k2
    return float(np.sqrt(np.mean(r[k] ** 2)))
def hist_stats(lo, hi, c, k=1.0):
    cen = 0.5 * (lo + hi) * k; w = c / c.sum(); return float(np.sqrt((w * cen ** 2).sum()))
fig, axes = plt.subplots(1, 4, figsize=(22, 5.6), constrained_layout=True)
rows = []
for ax, p in zip(axes, ["R_x_um", "R_y_um", "R_alpha_deg", "R_beta_deg"]):
    t = T[T.panel == p].sort_values("lo"); lo, hi, c = t.lo.values, t.hi.values, t["count"].values
    e = np.r_[lo, hi[-1]]; lim = max(abs(e[0]), abs(e[-1]))
    img1 = c / c.sum() / np.diff(e); ax.stairs(img1, e, color="#d62728", lw=2, label=f"image, MLP Full (1×): full RMS {hist_stats(lo, hi, c):.2f}")
    e15 = e * 1.5; ax.stairs(c / c.sum() / np.diff(e15), e15, color="#1b1b1b", lw=2, ls="--",
                             label=f"TARGET = 1.5 × image: full RMS {hist_stats(lo, hi, c, 1.5):.2f}")
    r = RES[p].values; r = r[np.isfinite(r)]
    eb = np.linspace(-1.5 * lim, 1.5 * lim, 2 * len(e) + 1)
    h, _ = np.histogram(np.clip(r, eb[0] + 1e-9, eb[-1] - 1e-9), bins=eb)
    ax.stairs(h / h.sum() / np.diff(eb), eb, color="#2a78d6", lw=1.6,
              label=f"PixelAV dump, Conv1D_Full 2t 2-bit (1×, rescaled): full RMS {np.sqrt(np.mean(r**2)):.2f}, core {core_rms(r):.2f}")
    rows.append(dict(panel=p, image_full_rms=hist_stats(lo, hi, c), target_full_rms=hist_stats(lo, hi, c, 1.5),
                     dump_full_rms=float(np.sqrt(np.mean(r ** 2))), dump_core_rms=core_rms(r),
                     image_frac_gt10=float(c[np.abs(0.5 * (lo + hi)) > 10].sum() / c.sum()) if "deg" in p else np.nan,
                     dump_frac_gt10=float(np.mean(np.abs(r) > 10)) if "deg" in p else np.nan))
    ax.set_yscale("log"); ax.set_ylim(1e-7, 1); ax.set_xlim(-1.5 * lim, 1.5 * lim)
    unit = "µm" if "um" in p else "deg"; ax.set_xlabel(f"{p.split('_')[0]}_{p.split('_')[1]} = pred − true [{unit}]  (PixelAV axes)")
    ax.set_ylabel("density (unit area)"); ax.grid(True, color="#eeeeee"); ax.legend(fontsize=7, loc="upper right")
fig.suptitle("Direct comparison, PixelAV axes (as in the user's image; CMS α = R_beta, CMS β = R_alpha): digitised MLP-Full image, "
             "the rescaled Conv1D_Full dump, and the 1.5× target. Full RMS in the legend.", fontsize=10)
fig.savefig(os.path.join(HERE, "figs/image_vs_dump_vs_target.pdf"), dpi=120)
print(pd.DataFrame(rows).round(3).to_string(index=False))
