"""Conditional closure figures for the stage A proof of concept (reads out/poc_stage_a_<det>/eval_<sample>.npz).

Full simulation ("real", markers with bootstrap errors) against flashsim ("generated", line), per bin of the
generator-level particle. Writes PNG and SVG into the document folder.

usage: python plots_poc.py <det> <sample: test_ttbar | transfer_htt> <out dir>
"""
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.ticker  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

det, sample, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = sys.argv[4] if len(sys.argv) > 4 else f"poc_stage_a_{det}"
E = np.load(os.path.join(HERE, "out", RUN, f"eval_{sample}.npz"))
TAG = sys.argv[5] if len(sys.argv) > 5 else ""
os.makedirs(outdir, exist_ok=True)
REAL, GEN, INK, INK2, GRID, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#e4e3df", "#fcfcfb"
LABEL = {"test_ttbar": "TTbar, test files 9-10", "transfer_htt": "H->tautau (process transfer)"}[sample]
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.facecolor": SURF, "figure.facecolor": SURF, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.titlesize": 9, "legend.frameon": False})
rng = np.random.default_rng(3)
KRINV = 0.011425697


def w68(x):
    return np.quantile(np.abs(x), 0.68) if len(x) > 10 else np.nan


def boot(f, x, n=60):
    if len(x) < 20:
        return np.nan
    return float(np.std([f(x[rng.integers(0, len(x), len(x))]) for _ in range(n)]))


def binned(var, edges, real, gen, f):
    c, r, re, g, ge = [], [], [], [], []
    for lo, hi in zip(edges[:-1], edges[1:]):
        b = (var >= lo) & (var < hi)
        if b.sum() < 30:
            continue
        c.append(np.sqrt(lo * hi) if lo > 0 else hi / 2)
        r.append(f(real[b]))
        re.append(boot(f, real[b]))
        g.append(f(gen[b]))
        ge.append(boot(f, gen[b]))
    return np.array(c), np.array(r), np.array(re), np.array(g), np.array(ge)


def panel(ax, var, edges, real, gen, f, xlabel, ylabel, logx=True, logy=False):
    c, r, re, g, ge = binned(var, edges, real, gen, f)
    ax.errorbar(c, r, yerr=re, fmt="o", ms=4, color=REAL, label="full simulation", zorder=3)
    ax.plot(c, g, "-", lw=2, color=GEN, label="flashsim (generated)", zorder=2)
    ax.fill_between(c, g - ge, g + ge, color=GEN, alpha=0.18, lw=0)
    if logx:
        ax.set_xscale("log")
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    if logy:
        ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)


t_r, t_g = E["t_real"], E["t_gen"]
pt, ae, rp = E["pt"], E["aeta"], E["rprod"]
PT_EDGES = [2, 2.5, 3, 4, 5, 7, 10, 15, 25, 50, 200]
R_EDGES = [0.0005, 0.01, 0.05, 0.2, 0.5, 1, 2, 5, 10, 20, 40]
ETA_EDGES = [0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1, 2.4]


def pt_rel(t):  # pT_track / pT_true - 1 = 1 / (1 + rinv_rel) - 1
    return 1.0 / (1.0 + t[:, 0]) - 1.0


def save(fig, name):
    fig.tight_layout()
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(outdir, f"{name}_{det}_{sample}{TAG}.{ext}"), dpi=130)
    plt.close(fig)


# ---- resolution against pT, |eta| and production radius ----
fig, axs = plt.subplots(3, 5, figsize=(15, 8.4))
quant = [("d0 residual 68 % half-width [um]", lambda t: t[:, 4] * 1e4),
         ("z0 residual 68 % half-width [um]", lambda t: t[:, 3] * 1e4),
         ("pT / pT(true) - 1, 68 % half-width", pt_rel),
         ("tanL residual 68 % half-width (eta)", lambda t: t[:, 2]),
         ("phi0 residual 68 % half-width [mrad]", lambda t: t[:, 1] * 1e3)]
for j, (yl, fx) in enumerate(quant):
    panel(axs[0, j], pt, PT_EDGES, fx(t_r), fx(t_g), w68, "particle pT [GeV]", yl, logy=True)
    panel(axs[1, j], ae, ETA_EDGES, fx(t_r), fx(t_g), w68, "particle |eta|", yl, logx=False, logy=True)
    panel(axs[2, j], rp, R_EDGES, fx(t_r), fx(t_g), w68, "particle production radius [cm]", yl, logy=True)
axs[0, 0].legend(loc="upper right")
fig.suptitle(f"Stage A proof of concept, {det} prompt SmartPixels track: resolution, {LABEL}", color=INK)
save(fig, "closure_resolution")

# ---- the track's own errors and the pulls ----
sig_r, sig_g = np.exp(t_r[:, 5:7]), np.exp(t_g[:, 5:7])
fig, axs = plt.subplots(2, 4, figsize=(13, 6))
for j, (q, k, ri) in enumerate((("z0", 0, 3), ("d0", 1, 4))):
    med = lambda x: float(np.median(x))  # noqa: E731
    panel(axs[j, 0], pt, PT_EDGES, sig_r[:, k] * 1e4, sig_g[:, k] * 1e4, med, "particle pT [GeV]",
          f"median sigma({q}) [um]", logy=True)
    panel(axs[j, 1], ae, ETA_EDGES, sig_r[:, k] * 1e4, sig_g[:, k] * 1e4, med, "particle |eta|",
          f"median sigma({q}) [um]", logx=False, logy=True)
    pr, pg = t_r[:, ri] / sig_r[:, k], t_g[:, ri] / sig_g[:, k]
    panel(axs[j, 2], pt, PT_EDGES, pr, pg, w68, "particle pT [GeV]", f"{q} pull 68 % half-width")
    panel(axs[j, 3], rp, R_EDGES, pr, pg, w68, "particle production radius [cm]", f"{q} pull 68 % half-width",
          logy=True)
axs[0, 0].legend(loc="upper right")
fig.suptitle(f"Stage A proof of concept, {det}: the track's own errors sigma(z0), sigma(d0) and the pulls, {LABEL}",
             color=INK)
save(fig, "closure_errors")

# ---- efficiency ----
er, ep = E["e_real"].astype(float), E["e_p"]
fig, axs = plt.subplots(1, 4, figsize=(14, 3.4))
mean = lambda x: float(np.mean(x))  # noqa: E731
sel2 = E["e_pt"] > 2
panel(axs[0], E["e_pt"], [1.5, 1.7, 1.8, 1.9, 2.0, 2.1, 2.2, 2.5, 3, 4, 6, 10, 30, 200], er, ep, mean,
      "particle pT [GeV]", "share with a prompt track")
panel(axs[1], E["e_aeta"][sel2], ETA_EDGES + [2.5], er[sel2], ep[sel2], mean, "particle |eta| (pT > 2 GeV)",
      "share with a prompt track", logx=False)
panel(axs[2], E["e_r"][sel2], R_EDGES + [100], er[sel2], ep[sel2], mean, "production radius [cm] (pT > 2 GeV)",
      "share with a prompt track")
panel(axs[3], E["e_envdz"][sel2] + 0.5, [0.5, 1.5, 2.5, 4.5, 8.5, 16.5, 32.5, 100], er[sel2], ep[sel2], mean,
      "other particles in dR < 0.3, |dz0| < 1 cm (+0.5)", "share with a prompt track")
axs[0].legend(loc="lower right")
fig.suptitle(f"Stage A proof of concept, {det}: efficiency (flashsim = mean predicted probability), {LABEL}",
             color=INK)
save(fig, "closure_efficiency")

# ---- tracks per pileup interaction ----
sp, nr, ng, pu = E["int_sumpt"], E["int_nreal"], E["int_ngen"], E["int_ispu"].astype(bool)
fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.6))
panel(axs[0], sp[pu] + 1, [1, 3.5, 6, 11, 21, 41, 81, 400], nr[pu], ng[pu], mean,
      "interaction sum pT of charged particles (pT > 2, |eta| < 2.4) + 1 [GeV]\n(interactions with at least one such particle)", "prompt tracks per interaction",
      logy=True)
bins = np.arange(-0.5, 20.5, 1)
axs[1].hist(nr[pu], bins=bins, histtype="step", lw=2, color=REAL, label="full simulation")
axs[1].hist(ng[pu], bins=bins, histtype="step", lw=2, color=GEN, ls="--", label="flashsim (generated)")
axs[1].set_yscale("log")
axs[1].set_xlabel("prompt tracks per pileup interaction")
axs[1].set_ylabel("interactions")
axs[1].legend()
fig.suptitle(f"Pileup interactions as the overlay unit, {det}: per-particle draws summed per interaction, {LABEL}",
             color=INK)
save(fig, "pileup_interactions")

# ---- one-dimensional, all 7 generated quantities, in the flow's scaled variables ----
names = ["1/R relative", "phi0", "tanL", "z0", "d0", "log sigma(z0)", "log sigma(d0)"]
fig, axs = plt.subplots(1, 7, figsize=(17, 3.0))
for k in range(7):
    if k < 5:
        rr, gg = np.arcsinh(t_r[:, k] / w68(t_r[:, k])), np.arcsinh(t_g[:, k] / w68(t_r[:, k]))
        xl = f"asinh({names[k]} residual / 68 % width)"
    else:
        rr, gg = t_r[:, k], t_g[:, k]
        xl = names[k] + " [log cm]"
    lo, hi = np.quantile(rr, [0.0005, 0.9995])
    b = np.linspace(lo, hi, 60)
    axs[k].hist(rr, bins=b, histtype="step", lw=2, color=REAL, label="full simulation")
    axs[k].hist(gg, bins=b, histtype="step", lw=2, color=GEN, ls="--", label="flashsim")
    axs[k].set_yscale("log")
    axs[k].set_xlabel(xl, fontsize=8)
axs[0].legend(fontsize=7)
fig.suptitle(f"Stage A proof of concept, {det}: the seven generated quantities, {LABEL}", color=INK)
save(fig, "closure_1d")
print("written to", outdir)
