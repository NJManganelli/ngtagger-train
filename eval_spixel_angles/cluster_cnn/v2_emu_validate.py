"""Validate the SmartPixels-output emulator (v2_emulate.py) against the target (1.5 x digitised MLP-Full image).

 (a) marginals, log-y, full range: target (1.5 x image), 1 x image, the emulator applied to the dump's own rows (closure of
     the quantile map on the dump angle distribution), plain 1.5 x dump ('lin'), bias + 1.5 x spread ('bs'), and on
     Phase-2 test clusters: class-T route (emu - truth), class-C route closure (emu_Cpath - truth, linked), pos-hubsig
     CNN alone (cnn - truth). x/y: pseudo-truth = CPE for all clusters, validated against the PSimHit (signal clusters). Conditional: the same in bins of the true angle vs the dump-expected conditional.
 (b) residuals by TP |eta| for IL2-4 and ID1-4 (class-T route, and class-C closure dashed).
 (c) continuous robust-core RMS and FULL RMS vs true angle, per surface: emulator (T route, C closure), CNN alone,
     dump-expected (dump rows through Q, in the same true-angle bins), 1 x dump.
 (d) leak test (unlinked vs linked, HGB, even/odd event halves) with the strong probe.
 (e) class fractions (printed by v2_emulate.py; repeated here).
Outputs: figs/emu_*.png, results/emu_*.csv|json.
"""
import os, sys, json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from v2_common import V2, HERE, D_ALL, core_fit, deg
from v2_emulate import load_dump, target_hist, K

R = os.path.join(HERE, "results"); FG = os.path.join(HERE, "figs")
TAG = sys.argv[1] if len(sys.argv) > 1 else "barrel_pos_hubsig"
O = pd.read_parquet(os.path.join(V2, "preds", f"emu_{TAG}.parquet"))
D = load_dump(); TG = target_hist()
qm = np.load(os.path.join(V2, "emu_qmaps.npz"))
Q = {v: (lambda r, v=v: np.interp(r, qm[f"{v}_dump"], qm[f"{v}_target"])) for v in "ABXY"}
wrap = lambda d: (d + 90.0) % 180.0 - 90.0
UNIT = {"A": "deg", "B": "deg", "X": "um", "Y": "um"}
NAME = {"A": "CMS alpha (bending; image R_beta)", "B": "CMS beta (image R_alpha)", "X": "CMS x (image -R_y)", "Y": "CMS y (image -R_x)"}
LIM = {"A": 95, "B": 95, "X": 60, "Y": 240}
PAL = {"target": "#1b1b1b", "img1": "#9e9e9e", "dumpQ": "#2a78d6", "lin": "#7fb3e6", "bs": "#b04a9c",
       "T": "#e8742c", "C": "#1f9e76", "cnn": "#e34948"}
full_rms = lambda r: float(np.sqrt(np.nanmean(r ** 2)))
res = {}


def resid(v, s, col):
    t = O[f"true{v}"].values[s]; p = O[col].values[s]
    r = p - t
    return wrap(r) if v in "AB" else r


def hist_density(r, e):
    h, _ = np.histogram(np.clip(r[np.isfinite(r)], e[0] + 1e-6, e[-1] - 1e-6), bins=e)
    return h / max(h.sum(), 1) / np.diff(e)


# ---------------- (a) marginals ----------------
linkT = O.clsT.values
posT = O.shT.values                                            # x/y validated vs PSimHit (signal clusters)
fig, axes = plt.subplots(1, 4, figsize=(24, 6), constrained_layout=True)
rows = []
for j, v in enumerate("ABXY"):
    ax = axes[j]; e_img, c_img = TG[v]
    for k_, lab, col, lw in ((K, "target: 1.5 x MLP-Full image", PAL["target"], 2.4), (1.0, "1 x MLP-Full image", PAL["img1"], 1.5)):
        e = e_img * k_; dens = c_img / c_img.sum() / np.diff(e)
        ax.stairs(dens, e, color=col, lw=lw, label=lab)
    e = np.linspace(-LIM[v], LIM[v], 121)
    sel = linkT if v in "AB" else posT
    curves = {"emulator on dump rows (Q closure)": (Q[v](D[f"r{v}"].values), PAL["dumpQ"], "-"),
              "plain 1.5 x dump (no Q)": (K * D[f"r{v}"].values, PAL["lin"], ":"),
              "Phase-2 class-T route (emu - truth)": (resid(v, sel, f"emu{v}"), PAL["T"], "-"),
              "Phase-2 class-C route closure (linked)": (resid(v, sel, f"emu{v}_Cpath"), PAL["C"], "-"),
              ("pos-hubsig CNN alone" if v in "AB" else "Phase-2 CPE alone (vs PSimHit)"): (resid(v, sel, f"cnn{v}" if v in "AB" else f"cpe{v}"), PAL["cnn"], "--"),
              "bias + 1.5 x spread (Phase-2 T)": (resid(v, sel, f"emu{v}_bs"), PAL["bs"], ":")}
    if v in "XY":
        curves["pitch-ratio x/y (x2 extra, Phase-2)"] = (resid(v, sel, f"emu{v}_pitch"), "#c9a100", "-.")
    for lab, (r, col, ls) in curves.items():
        ax.stairs(hist_density(r, e), e, color=col, lw=1.4, ls=ls, label=lab)
        c = core_fit(r[np.isfinite(r)])
        rows.append(dict(var=v, curve=lab, core_rms=c[0], core_mu=c[1], full_rms=full_rms(r), frac_gt10=float(np.nanmean(np.abs(r) > 10)),
                         frac_gt30=float(np.nanmean(np.abs(r) > 30))))
    # target stats (from the histogram, bin centres)
    for k_, lab in ((K, "target: 1.5 x image"), (1.0, "1 x image")):
        cen = 0.5 * (e_img[1:] + e_img[:-1]) * k_; w = c_img / c_img.sum()
        rows.append(dict(var=v, curve=lab, full_rms=float(np.sqrt((w * cen ** 2).sum())), frac_gt10=float(w[np.abs(cen) > 10].sum()),
                         frac_gt30=float(w[np.abs(cen) > 30].sum())))
    ax.set_yscale("log"); ax.set_ylim(1e-8, 2); ax.set_xlim(-LIM[v], LIM[v])
    ax.set_xlabel(f"{NAME[v]} residual pred - true [{UNIT[v]}]"); ax.set_ylabel("density (unit area)")
    ax.grid(True, color="#eeeeee"); ax.legend(fontsize=7, loc="upper right")
fig.suptitle("SmartPixels-output emulator: integrated residual marginals vs the target (1.5 x digitised MLP-Full). "
             "Phase-2 curves: test events; angles: TP-linked, helix-consistent; x/y: signal clusters vs PSimHit.", fontsize=10)
fig.savefig(os.path.join(FG, "emu_marginals.pdf"), dpi=110); plt.close(fig)
M = pd.DataFrame(rows); M.to_csv(os.path.join(R, "emu_marginals.csv"), index=False)
pd.set_option("display.width", 250)
print(M.pivot_table(index="curve", columns="var", values=["core_rms", "full_rms", "frac_gt10"]).round(3).to_string())

# ---------------- (a') conditional in true-angle bins ----------------
CB = {"A": [-64, -40, -20, -8, 0, 8, 20, 40, 55], "B": [-82, -60, -40, -20, 0, 20, 40, 60, 82]}
fig, axes = plt.subplots(4, 8, figsize=(34, 15), constrained_layout=True)
for i, v in enumerate("ABXY"):
    ang = "A" if v in "AX" else "B"                                           # x conditioned on alpha, y on beta
    edges = CB[ang]
    e = np.linspace(-LIM[v], LIM[v], 81)
    tD = D[f"t{ang}"].values; tP = O[f"true{ang}"].values
    for j in range(8):
        ax = axes[i, j]; lo, hi = edges[j], edges[j + 1]
        sd = (tD >= lo) & (tD < hi); sp = (tP >= lo) & (tP < hi) & (linkT if v in "AB" else posT)
        for lab, r, col, ls in (("dump x Q (expected)", Q[v](D[f"r{v}"].values[sd]), PAL["dumpQ"], "-"),
                                ("1 x dump", D[f"r{v}"].values[sd], PAL["img1"], "-"),
                                ("Phase-2 T route", resid(v, sp, f"emu{v}"), PAL["T"], "-"),
                                ("Phase-2 C closure", resid(v, sp, f"emu{v}_Cpath"), PAL["C"], "-"),
                                ("CNN alone" if v in "AB" else "CPE alone", resid(v, sp, f"cnn{v}" if v in "AB" else f"cpe{v}"), PAL["cnn"], "--")):
            if np.isfinite(r).sum() > 50:
                ax.stairs(hist_density(r, e), e, color=col, lw=1.2, ls=ls, label=lab)
        ax.set_yscale("log"); ax.set_ylim(1e-7, 3); ax.grid(True, color="#eeeeee")
        ax.set_title(f"{v}: true {'alpha' if ang == 'A' else 'beta'} in [{lo},{hi}) deg", fontsize=8)
        if i == 0 and j == 0:
            ax.legend(fontsize=7)
fig.suptitle("Conditional residuals in bins of the true angle (x on alpha, y on beta): emulator vs dump-expected", fontsize=11)
fig.savefig(os.path.join(FG, "emu_conditionals.pdf"), dpi=90); plt.close(fig)

# ---------------- (b) residuals by |eta| ----------------
ETA = [(0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0), (2.0, 3.0)]
SC = {"IL2": "#e8742c", "IL3": "#1f9e76", "IL4": "#b04a9c", "ID1": "#2a78d6", "ID2": "#7fb3e6", "ID3": "#c9a100", "ID4": "#4a3aa7"}
ae = np.abs(O.tpEta.values); erows = []
fig, axes = plt.subplots(4, len(ETA), figsize=(4.4 * len(ETA), 16), constrained_layout=True, sharey="row")
for i, v in enumerate("ABXY"):
    e = np.linspace(-LIM[v], LIM[v], 121)
    for j, (lo, hi) in enumerate(ETA):
        ax = axes[i, j]
        et, ct = TG[v]; ax.stairs(ct / ct.sum() / np.diff(et * K), et * K, color="#1b1b1b", lw=1.8, label="target (integrated)")
        for s, col in SC.items():
            sel = (O.surface.values == s) & (ae >= lo) & (ae < hi) & (linkT if v in "AB" else posT)
            if sel.sum() < 300:
                continue
            r = resid(v, sel, f"emu{v}"); rc = resid(v, sel, f"emu{v}_Cpath")
            ax.stairs(hist_density(r, e), e, color=col, lw=1.2, label=f"{s} T")
            ax.stairs(hist_density(rc, e), e, color=col, lw=0.8, ls="--")
            c = core_fit(r); erows.append(dict(var=v, eta=f"{lo}-{hi}", surface=s, n=int(sel.sum()), core_rms_T=c[0], full_rms_T=full_rms(r),
                                               core_rms_C=core_fit(rc)[0], full_rms_C=full_rms(rc)))
        ax.set_yscale("log"); ax.set_ylim(1e-7, 3); ax.grid(True, color="#eeeeee")
        ax.set_title(f"{NAME[v]}, |eta| {lo}-{hi}", fontsize=8); ax.set_xlabel(f"pred - true [{UNIT[v]}]", fontsize=8)
    axes[i, -1].legend(fontsize=6)
fig.suptitle("Emulated residuals by TP |eta| (solid: class-T route; dashed: class-C closure), IL2-4 and ID1-4", fontsize=11)
fig.savefig(os.path.join(FG, "emu_residuals_by_eta.pdf"), dpi=90); plt.close(fig)
pd.DataFrame(erows).to_csv(os.path.join(R, "emu_residuals_by_eta.csv"), index=False)

# ---------------- (c) core + full RMS vs true angle ----------------
EB = {"A": np.arange(-64, 56, 4.0), "B": np.arange(-84, 85, 4.0)}
SURF = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
prow = []
def prof(t, r, e, minN=100):
    out = []
    for i in range(len(e) - 1):
        m = (t >= e[i]) & (t < e[i + 1]) & np.isfinite(r)
        if m.sum() >= minN:
            out.append((0.5 * (e[i] + e[i + 1]), core_fit(r[m])[0], full_rms(r[m]), int(m.sum())))
    return pd.DataFrame(out, columns=["x", "core", "full", "n"])
for v in "AB":
    e = EB[v]
    for lab, t, r in (("dump x Q (expected)", D[f"t{v}"].values, Q[v](D[f"r{v}"].values)), ("1 x dump", D[f"t{v}"].values, D[f"r{v}"].values)):
        for row in prof(t, r, e).itertuples(index=False):
            prow.append(dict(angle=v, surface="PixelAV", curve=lab, **row._asdict()))
    for s in SURF:
        sel = (O.surface.values == s) & linkT
        t = O[f"true{v}"].values[sel]
        for lab, col in (("emulator T", f"emu{v}"), ("emulator C closure", f"emu{v}_Cpath"), ("emulator T, E2 extrapolation", f"emu{v}_E2"),
                         ("CNN alone", f"cnn{v}")):
            for row in prof(t, resid(v, sel, col), e).itertuples(index=False):
                prow.append(dict(angle=v, surface=s, curve=lab, **row._asdict()))
PR = pd.DataFrame(prow); PR.to_csv(os.path.join(R, "emu_rms_vs_angle.csv"), index=False)
fig, axes = plt.subplots(4, 4, figsize=(22, 17), constrained_layout=True)
CC = {"dump x Q (expected)": ("#1b1b1b", "-"), "1 x dump": ("#9e9e9e", "-"), "emulator T": ("#e8742c", "-"),
      "emulator C closure": ("#1f9e76", "-"), "emulator T, E2 extrapolation": ("#b04a9c", ":"), "CNN alone": ("#e34948", "--")}
for a_i, v in enumerate("AB"):
    for s_i, s in enumerate(SURF):
        ax = axes[a_i * 2 + s_i // 4, s_i % 4]
        for lab, (col, ls) in CC.items():
            d = PR[(PR.angle == v) & (PR.curve == lab) & (PR.surface.isin([s, "PixelAV"]))]
            if len(d):
                ax.plot(d.x, d.core, color=col, ls=ls, lw=1.6, label=f"{lab} core")
                ax.plot(d.x, d.full, color=col, ls=ls, lw=0.9, alpha=0.6, marker=".", ms=3, label=f"{lab} full")
        ax.set_yscale("log"); ax.set_ylim(0.05, 60); ax.grid(True, which="both", color="#eeeeee")
        ax.set_title(f"{s} cot{'Alpha' if v == 'A' else 'Beta'}: core RMS (thick) and FULL RMS (thin, dots) [deg]", fontsize=8)
        ax.set_xlabel("true angle [deg]", fontsize=8)
        if s_i == 0:
            ax.legend(fontsize=6)
fig.suptitle("Continuous resolution vs true angle: emulator vs the dump-expected target (dump x Q). Black = what the target implies at that angle.", fontsize=10)
fig.savefig(os.path.join(FG, "emu_rms_vs_angle.pdf"), dpi=90); plt.close(fig)

# ---------------- (d) leak test ----------------
extra = pd.read_parquet(os.path.join(D_ALL, "meta.parquet"), columns=["row", "sizeX", "sizeY", "size", "charge", "layer", "disk", "globalR",
                        "globalZ", "localX", "localY", "zOutward", "tx_cpe", "ty_cpe", "pitchX", "pitchY"],
                        filters=[("split", "==", 2)]).set_index("row").loc[O.row.values]
leak = {}
rng = np.random.default_rng(3)
for reg, tag in (("barrel", TAG), ("disc", TAG.replace("barrel", "disc"))):
    s = (O.region == reg).values; o = O[s]; x = extra[s]
    P = pd.read_parquet(os.path.join(V2, "preds", f"{tag}.parquet")).set_index("row").loc[o.row.values]
    y = (o.linkClass.values == 1).astype(int); half = o.half.values
    L = x.layer.values if reg == "barrel" else x.disk.values
    F1 = np.c_[x.sizeX, x.sizeY, x["size"], x.charge, L, x.globalR, np.abs(x.globalZ), x.localX, x.localY, x.zOutward]
    cpeX = x.tx_cpe.values * x.pitchX.values * 1e4; cpeY = x.ty_cpe.values * x.pitchY.values * 1e4
    probe = np.c_[F1, o.cnnA, o.cnnB, P.sigA_deg.values, P.sigB_deg.values, cpeX, cpeY]
    def auc(X):
        tr = np.where(half)[0]; tr = rng.choice(tr, min(len(tr), 1_000_000), replace=False)
        clf = HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=31, learning_rate=0.1, random_state=1).fit(X[tr], y[tr])
        return float(roc_auc_score(y[~half], clf.predict_proba(X[~half])[:, 1]))
    emu = lambda sfx="": np.c_[o[f"emuA{sfx}"], o[f"emuB{sfx}"], o[f"emuX{sfx}"], o[f"emuY{sfx}"]]
    leak[reg] = {"F1 shape+position": auc(F1), "strong probe base (F1 + CNN mean, sigma, CPE x/y)": auc(probe),
                 "strong probe + emulated angles": auc(np.c_[probe, o.emuA, o.emuB]),
                 "strong probe + emulated angles + positions": auc(np.c_[probe, emu()]),
                 "strong probe + emulated (angles, positions) - CPE position": auc(np.c_[probe, emu(), o.emuX - cpeX, o.emuY - cpeY]),
                 "F1 + emulated angles + positions (weak probe)": auc(np.c_[F1, emu()]),
                 "class fractions": {"T(angles)": float(o.clsT.mean()), "PSimHit available (x/y validation only)": float(o.shT.mean()), "C": float(1 - o.clsT.mean()),
                                     "unlinked": float(y.mean()), "out-of-coverage alpha": float(1 - o.inCovA.mean()),
                                     "out-of-coverage beta": float(1 - o.inCovB.mean())}}
    print(reg, json.dumps(leak[reg], indent=1), flush=True)
json.dump({"marginals": rows, "leak": leak}, open(os.path.join(R, "emu_validation.json"), "w"), indent=1, default=float)
