"""Emulator check. EMU=ang (default; v2_emu_angle.py: response added in ANGLE space, saturated, cot at the end) or EMU=cot
(the superseded cot-space arithmetic, v2_emu_cot.py; figures then go to *_cotspace). Output convention: cot, CMS local frame.
approved settings (bias kept + 1.5 x spread; nearest dump rows outside coverage), vector PDF:
figs/emu_check2.pdf. Page 1: rows CMS alpha / CMS beta; columns IL2-4, IL1 (3D), ID1-4 (PROVISIONAL disc mapping).
Curves (residual = output - truth, degrees, log-y, unit area, ends = overflow):
  SmartPixels dump 1x (PixelAV angle mix) | TARGET = dump, bias (median cot residual of the 32 nearest dump rows) kept +
  1.5 x spread, in cot, evaluated in degrees (PixelAV mix) |
  TARGET reweighted to the group's Phase-2 true-angle distribution (discs: at the barrel-equivalent alpha_eq =
  atan(cotAlpha + c), c = -0.312) | Phase-2 class T | class C (old) closure on linked | class C (tightened) closure.
Shared legend outside the axes; per-panel statistics (robust core RMS, full RMS, frac > 10 deg, dump-cell coverage of the
reweighting) on separate table pages.
Evaluation: atan(emitted cot) - atan(true cot) [deg], unwrapped. An extra table page compares with the superseded
degree-space construction (results/emu_check2_degspace.csv).
usage: [EMU=ang|cot] v2_emu_check2.py <tightened variant name in emu_{EMU}.parquet, default knn>
"""
import os, sys, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from v2_common import V2, HERE, core_fit, deg
from v2_emulate import load_dump
from scipy.spatial import cKDTree

VAR = sys.argv[1] if len(sys.argv) > 1 else "knn"
TAG = os.environ.get("EMU", "ang"); SFX = "" if TAG == "ang" else "_cotspace"
C_LOR = -0.312
D = load_dump()
cellD = (np.floor(D.tA.values / 5).astype(int) * 1000 + np.floor(D.tB.values / 5).astype(int))
rD = {"A": D.rA.values, "B": D.rB.values}                                   # 1x dump, degrees
_, NB = cKDTree(np.c_[D.tA.values, D.tB.values]).query(np.c_[D.tA.values, D.tB.values], k=32, workers=4)
tgt = {}
for v, tc in (("A", D.tA_cot.values), ("B", D.tB_cot.values)):
    if TAG == "cot":
        rc = D[f"r{v}_cot"].values; med = np.median(rc[NB], 1)
        tgt[v] = deg(tc + med + 1.5 * (rc - med)) - deg(tc)                  # target built in cot, shown in degrees
    else:
        rg = D[f"r{v}"].values; med = np.median(rg[NB], 1); t_ = deg(tc)
        tgt[v] = np.clip(t_ + med + 1.5 * (rg - med), -89.99, 89.99) - t_    # target built in angle, saturated
O = pd.read_parquet(os.path.join(V2, "preds", f"emu_{TAG}.parquet"))
res = lambda col, v, T: deg(O[col].values[T]) - deg(O[f"trueCot{v}"].values[T])
GROUPS = [("IL2-4", O.surface.isin(["IL2", "IL3", "IL4"]).values), ("IL1 (3D)", (O.surface == "IL1").values),
          ("ID1-4 (provisional)", (O.region == "disc").values)]
CURVES = [("SmartPixels dump 1x (PixelAV mix)", "#9e9e9e", 1.4, "-"), ("TARGET: bias kept + 1.5x spread (PixelAV mix)", "#1b1b1b", 2.2, "-"),
          ("TARGET reweighted to Phase-2 angles", "#1b1b1b", 1.4, ":"), ("Phase-2 class T", "#e8742c", 1.6, "-"),
          ("Phase-2 class C, old (closure on linked)", "#1f9e76", 1.3, "--"), (f"Phase-2 class C, tightened [{VAR}] (closure)", "#2a78d6", 1.6, "-")]
e = np.linspace(-60, 60, 121)
ST = []
fig, axes = plt.subplots(2, 3, figsize=(16, 10), layout="constrained")
for i, v in enumerate("AB"):
    for j, (gname, gm) in enumerate(GROUPS):
        ax = axes[i, j]; T = gm & O.clsT.values
        isd = gname.startswith("ID")
        qA = deg(O.trueCotA.values[T] + (C_LOR if isd else 0.0))
        pc = np.floor(qA / 5).astype(int) * 1000 + np.floor(deg(O.trueCotB.values[T]) / 5).astype(int)
        wP = pd.Series(pc).value_counts(normalize=True); wD = pd.Series(cellD).value_counts(normalize=True)
        wrow = (pd.Series(cellD).map(wP).fillna(0) / pd.Series(cellD).map(wD)).values
        covfrac = float(wP[wP.index.isin(wD.index)].sum())
        data = [(rD[v], None), (tgt[v], None), (tgt[v], wrow),
                (res(f"emuCot{v}_T", v, T), None), (res(f"CpathCot{v}_old", v, T), None), (res(f"CpathCot{v}_{VAR}", v, T), None)]
        for (lab, col, lw, ls), (r, w) in zip(CURVES, data):
            ok = np.isfinite(r); r = r[ok]; w = None if w is None else w[ok]
            h, _ = np.histogram(np.clip(r, e[0] + 1e-6, e[-1] - 1e-6), bins=e, weights=w)
            ax.stairs(h / h.sum() / np.diff(e), e, color=col, lw=lw, ls=ls, label=lab)
            if w is not None:
                rr = r[np.random.default_rng(0).choice(len(r), 300000, p=w / w.sum())]
            else:
                rr = r
            ST.append(dict(group=gname, angle="CMS alpha" if v == "A" else "CMS beta", curve=lab, core_rms_deg=round(core_fit(rr)[0], 2),
                           full_rms_deg=round(float(np.sqrt(np.mean(rr ** 2))), 2), frac_gt10=f"{100 * np.mean(np.abs(rr) > 10):.1f}%",
                           note=(f"{100 * covfrac:.0f}% of Phase-2 mass in dump cells" if w is not None else "")))
        ax.set_yscale("log"); ax.set_ylim(1e-6, 1); ax.grid(True, color="#eeeeee")
        ax.set_title(f"CMS {'α (bending)' if v == 'A' else 'β'} — {gname}", fontsize=10)
        ax.set_xlabel("output − truth [deg] (ends = overflow)"); ax.set_ylabel("density (unit area)")
fig.suptitle(f"Emulator check ({'angle-space arithmetic, saturated' if TAG == 'ang' else 'SUPERSEDED cot-space arithmetic'}; output cot, CMS local; "
             "bias kept + 1.5x spread; discs: alpha_eq lookup key, PROVISIONAL). "
             "Statistics on the following pages.", fontsize=10)
h_, l_ = axes[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="outside lower center", ncol=3, fontsize=9, frameon=False)
TT = pd.DataFrame(ST); TT.to_csv(os.path.join(HERE, "results", f"emu_check2{SFX}.csv"), index=False)
with PdfPages(os.path.join(HERE, "figs", f"emu_check2{SFX}.pdf")) as pdf:
    pdf.savefig(fig); plt.close(fig)
    for ang in ("CMS alpha", "CMS beta"):
        t = TT[TT.angle == ang].drop(columns="angle")
        f2, a2 = plt.subplots(figsize=(16, 0.32 * len(t) + 1.2)); a2.axis("off")
        tb = a2.table(cellText=t.values, colLabels=t.columns, loc="center", cellLoc="left", colLoc="left")
        tb.auto_set_font_size(False); tb.set_fontsize(9); tb.auto_set_column_width(list(range(t.shape[1])))
        a2.set_title(f"Statistics per panel — {ang}", fontsize=11)
        pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
    # comparison with the superseded constructions (degree-space wrapped; cot-space)
    mp = {"Phase-2 class C, old (closure on linked)": "class C old", f"Phase-2 class C, tightened [{VAR}] (closure)": "class C knn",
          "Phase-2 class T": "class T", "TARGET reweighted to Phase-2 angles": "target reweighted"}
    frames = [TT.assign(src="this")]
    for nm, f in (("cot-space", "emu_check2_cotspace.csv"), ("deg-space wrapped", "emu_check2_degspace.csv")):
        if SFX and nm == "cot-space":
            continue
        frames.append(pd.read_csv(os.path.join(HERE, "results", f)).assign(src=nm))
    A_ = pd.concat(frames); A_ = A_[A_.curve.isin(mp) | A_.curve.str.startswith("Phase-2 class C, tightened")]
    A_["curve"] = A_.curve.map(lambda c: "class C knn/ens" if c.startswith("Phase-2 class C, tightened") else mp[c])
    cmpT = A_.pivot_table(index=["group", "angle", "curve"], columns="src", values=["full_rms_deg", "core_rms_deg"], aggfunc="first").round(2)
    cmpT.columns = [f"{a} [{b}]" for a, b in cmpT.columns]; cmpT = cmpT.reset_index()
    cmpT.to_csv(os.path.join(HERE, "results", f"emu_check2_constructions{SFX}.csv"), index=False)
    f3, a3 = plt.subplots(figsize=(18, 0.32 * len(cmpT) + 1.2)); a3.axis("off")
    tb = a3.table(cellText=cmpT.values, colLabels=cmpT.columns, loc="center", cellLoc="left"); tb.auto_set_font_size(False); tb.set_fontsize(8)
    tb.auto_set_column_width(list(range(cmpT.shape[1]))); a3.set_title("This construction vs the superseded ones (cot-space; degree-space with wrapping)", fontsize=11)
    pdf.savefig(f3, bbox_inches="tight"); plt.close(f3)
pd.set_option("display.width", 250); print(TT.to_string(index=False)); print(cmpT.to_string(index=False))
