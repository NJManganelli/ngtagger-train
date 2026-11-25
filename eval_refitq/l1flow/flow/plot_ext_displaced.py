"""Figure: extended collection, displaced particles, real vs generated (second-iteration prototype, AAAA)."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import plots as PL
HERE = os.path.dirname(os.path.abspath(__file__))
fig, axs = plt.subplots(3, 5, figsize=(11, 6.3), constrained_layout=True)
edges = np.linspace(-6, 6, 49)
c = 0.5 * (edges[1:] + edges[:-1])
rows = []
for name, lab in (("test_ttbar", "TTbar test"), ("transfer_htt", "H->tautau")):
    z = np.load(os.path.join(HERE, "proto_AAAA_v2_ext", f"eval_{name}.npz"))
    rows.append((z, lab))
sel = [("production radius 1-10 cm", lambda z: (z["rprod"] > 1) & (z["rprod"] < 10)),
       ("production radius 10-40 cm", lambda z: (z["rprod"] >= 10) & (z["rprod"] < 40)),
       ("muons (all radii)", lambda z: np.abs(z["pdg"]) == 13)]
for i, (bn, f) in enumerate(sel):
    for k in range(5):
        ax = axs[i, k]
        yr = np.concatenate([z["y_real"][f(z), k] for z, _ in rows])
        yg = np.concatenate([z["y_gen"][f(z), k] for z, _ in rows])
        hr, _ = np.histogram(np.clip(yr, -5.99, 5.99), edges)
        hg, _ = np.histogram(np.clip(yg, -5.99, 5.99), edges)
        ax.errorbar(c, hr, yerr=np.sqrt(hr), fmt="o", ms=2.5, color=PL.REAL, lw=0.8, label="real")
        ax.step(edges[:-1], hg, where="post", color=PL.GEN, lw=1.5, label="generated")
        ax.set_yscale("log")
        ax.set_ylim(0.5, max(hr.max(), hg.max()) * 2)
        if i == 2:
            ax.set_xlabel(f"asinh(residual / s), {PL.PARAMS[k]}")
        if k == 0:
            ax.set_ylabel(f"{bn}\n(n = {len(yr):,})")
        if i == 0 and k == 0:
            ax.legend(loc="upper left", fontsize=7)
fig.suptitle("PROTOTYPE (second iteration), AAAA, EXTENDED collection (L1TSmartPixelsExtTrack), full chain: "
             "TTbar test files 4, 6 and H->tautau pooled (none trained on)", fontsize=9)
out = os.path.join(PL.DOC, "closure_residuals_AAAA_ext_displaced.png")
fig.savefig(out, dpi=130)
print(out)
