"""Transform audit of the three emulator constructions (same approved settings, same dump draws scheme):
  deg-wrapped : angle-space arithmetic with WRAPPING into (-90, 90]  (v2_emu_classC.py -> emu_cc.parquet, superseded)
  cot-space   : arithmetic in cot, no wrapping                       (v2_emu_cot.py   -> emu_cot.parquet, superseded)
  angle-sat   : arithmetic in atan(cot), SATURATED at +-(90-eps)     (v2_emu_angle.py -> emu_ang.parquet, current)
(1) Sign flips caused by the transform: for class T (truth route) and class C knn (closure on linked), the fraction of
    clusters whose OUTPUT sign differs from the PSEUDO-truth sign, split by |pseudo| (0-45, 45-70, 70-80, 80-90 deg); in the
    grazing bins a legitimate residual cannot flip the sign, so flips there are transform-made. Angle-sat: plus the number of
    saturated outputs and the sign changes among them (must be 0).
(2) IL1 grazing region: residual (output - truth, deg) vs true beta for |beta| 60-90 deg (1-deg bins, folded +-): median,
    robust core RMS, full RMS, sign-flip fraction, per construction, class T and class C knn; plus the angle-space target
    (dump rows through the same rule; dump coverage ends at 81.8 deg).
Output: figs/emu_transform_audit.pdf (vector, legend outside, table pages), results/emu_transform_audit_*.csv.
"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from v2_common import V2, HERE, deg, core_fit
from v2_emulate import load_dump
from scipy.spatial import cKDTree

P = os.path.join(V2, "preds")
cc = pd.read_parquet(os.path.join(P, "emu_cc.parquet"), columns=["surface", "clsT", "trueA", "trueB", "emuA_T", "emuB_T", "CpathA_knn", "CpathB_knn"])
ct = pd.read_parquet(os.path.join(P, "emu_cot.parquet"), columns=["surface", "clsT", "trueCotA", "trueCotB", "emuCotA_T", "emuCotB_T", "CpathCotA_knn", "CpathCotB_knn"])
an = pd.read_parquet(os.path.join(P, "emu_ang.parquet"), columns=["surface", "clsT", "trueCotA", "trueCotB", "emuCotA_T", "emuCotB_T",
                     "CpathCotA_knn", "CpathCotB_knn", "satA_T", "satB_T", "satA_knn", "satB_knn", "pseudoAngA_knn", "pseudoAngB_knn"])
assert len(cc) == len(ct) == len(an)
C = {"deg-wrapped": {"T": (cc.emuA_T.values, cc.emuB_T.values), "C": (cc.CpathA_knn.values, cc.CpathB_knn.values)},
     "cot-space": {"T": (deg(ct.emuCotA_T.values), deg(ct.emuCotB_T.values)), "C": (deg(ct.CpathCotA_knn.values), deg(ct.CpathCotB_knn.values))},
     "angle-sat": {"T": (deg(an.emuCotA_T.values), deg(an.emuCotB_T.values)), "C": (deg(an.CpathCotA_knn.values), deg(an.CpathCotB_knn.values))}}
truth = (deg(an.trueCotA.values), deg(an.trueCotB.values))
T_ = an.clsT.values; surf = an.surface.values
grp = np.where(np.char.startswith(surf.astype(str), "ID"), "ID1-4", np.where(surf == "IL1", "IL1", "IL2-4"))
# (1) sign flips relative to the PSEUDO-truth. Class T pseudo = truth; class C pseudo known only for angle-sat (stored);
# for the others the class-C pseudo is not stored -> class C flips counted vs truth (reported as such).
rows = []
for cname, d in C.items():
    for route in ("T", "C"):
        for j, ang in enumerate(("alpha", "beta")):
            out = d[route][j]; ref = truth[j] if (route == "T" or cname != "angle-sat") else (an.pseudoAngA_knn.values, an.pseudoAngB_knn.values)[j]
            for g in ("IL2-4", "IL1", "ID1-4"):
                for lo, hi in ((0, 45), (45, 70), (70, 80), (80, 90.01)):
                    s = T_ & (grp == g) & (np.abs(ref) >= lo) & (np.abs(ref) < hi) & np.isfinite(out) & np.isfinite(ref)
                    if s.sum() < 20:
                        continue
                    rows.append(dict(construction=cname, route=f"class {route}", angle=ang, group=g, abs_ref_bin=f"{lo}-{int(hi)}",
                                     reference="pseudo" if (route == "T" or cname == "angle-sat") else "truth", n=int(s.sum()),
                                     frac_sign_flip=float(np.mean(np.sign(out[s]) != np.sign(ref[s])))))
F = pd.DataFrame(rows); F.to_csv(os.path.join(HERE, "results", "emu_transform_audit_flips.csv"), index=False)
sat_rows = []
for route, (fa, fb) in (("class T", (an.satA_T.values, an.satB_T.values)), ("class C knn", (an.satA_knn.values, an.satB_knn.values))):
    for ang, f, out, ref in (("alpha", fa, C["angle-sat"][route[6]][0], truth[0] if route == "class T" else an.pseudoAngA_knn.values),
                             ("beta", fb, C["angle-sat"][route[6]][1], truth[1] if route == "class T" else an.pseudoAngB_knn.values)):
        s = T_ & f
        sat_rows.append(dict(route=route, angle=ang, n_saturated=int(s.sum()), frac_saturated=float(s.sum() / T_.sum()),
                             sign_changes_among_saturated=int(np.sum(np.sign(out[s]) != np.sign(ref[s])))))
S = pd.DataFrame(sat_rows); S.to_csv(os.path.join(HERE, "results", "emu_transform_audit_saturation.csv"), index=False)
pd.set_option("display.width", 250)
print(F.pivot_table(index=["route", "angle", "group", "abs_ref_bin"], columns="construction", values="frac_sign_flip").round(4).to_string())
print(S.to_string(index=False))
# (2) IL1 grazing region, beta
D = load_dump()
_, NB = cKDTree(np.c_[D.tA.values, D.tB.values]).query(np.c_[D.tA.values, D.tB.values], k=32, workers=4)
med = np.median(D.rB.values[NB], 1)
tgt_out = np.clip(D.tB.values + med + 1.5 * (D.rB.values - med), -89.99, 89.99)
e = np.arange(60, 90.01, 1.5); x = 0.5 * (e[1:] + e[:-1])
prof = []
def add(lab, t, r, flip):
    at = np.abs(t)
    for i in range(len(x)):
        s = (at >= e[i]) & (at < e[i + 1]) & np.isfinite(r)
        if s.sum() >= 30:
            rr = r[s] * np.sign(t[s])                                        # fold: + = away from normal incidence
            prof.append(dict(curve=lab, x=x[i], n=int(s.sum()), median=float(np.median(rr)), core=core_fit(rr)[0],
                             full=float(np.sqrt(np.mean(rr ** 2))), sign_flip=float(np.mean(flip[s]))))
tb = truth[1]; s1 = T_ & (surf == "IL1")
for cname, d in C.items():
    for route in ("T", "C"):
        o = d[route][1][s1]; t = tb[s1]
        add(f"{cname}, class {route}", t, o - t, np.sign(o) != np.sign(t))
add("TARGET (dump, angle rule)", D.tB.values, tgt_out - D.tB.values, np.sign(tgt_out) != np.sign(D.tB.values))
PR = pd.DataFrame(prof); PR.to_csv(os.path.join(HERE, "results", "emu_transform_audit_IL1_grazing.csv"), index=False)
STY = {"deg-wrapped": ("#9e9e9e", "--"), "cot-space": ("#e34948", ":"), "angle-sat": ("#2a78d6", "-"), "TARGET": ("#1b1b1b", "-")}
fig, axes = plt.subplots(2, 2, figsize=(14, 9), layout="constrained")
for ax, met, lab in zip(axes.flat, ("median", "core", "full", "sign_flip"),
                        ("median residual, folded (+ = away from normal) [deg]", "robust core RMS [deg]", "full RMS [deg]", "fraction output sign != true sign")):
    for curve, d in PR.groupby("curve", sort=False):
        key = curve.split(",")[0].split(" (")[0]
        col, ls = STY.get(key, ("#1b1b1b", "-"))
        ax.plot(d.x, d[met], color=col, ls=ls, lw=2.0 if "class T" in curve or "TARGET" in curve else 1.0,
                marker="o" if "class C" in curve else None, ms=3, label=curve)
    ax.set_xlabel("|true beta| [deg], IL1 class T clusters"); ax.set_ylabel(lab); ax.grid(True, color="#eeeeee")
    if met in ("core", "full"):
        ax.set_yscale("log")
h_, l_ = axes[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="outside lower center", ncol=4, fontsize=8, frameon=False)
fig.suptitle("IL1 grazing region (CMS beta): superseded constructions (deg-wrapped, cot-space) vs angle-space with saturation", fontsize=10)
with PdfPages(os.path.join(HERE, "figs", "emu_transform_audit.pdf")) as pdf:
    pdf.savefig(fig); plt.close(fig)
    for title, tab in (("Sign flips vs the pseudo-truth by |pseudo| bin", F.pivot_table(index=["route", "angle", "group", "abs_ref_bin", "reference"], columns="construction",
                                                                                      values="frac_sign_flip").round(4).reset_index()),
                       ("Angle-space construction: saturation", S),
                       ("IL1 grazing profile (beta)", PR.round(3))):
        for k in range(0, len(tab), 45):
            t = tab.iloc[k:k + 45]
            f2, a2 = plt.subplots(figsize=(14, 0.3 * len(t) + 1.2)); a2.axis("off")
            tt = a2.table(cellText=t.values, colLabels=[str(c) for c in t.columns], loc="center", cellLoc="left")
            tt.auto_set_font_size(False); tt.set_fontsize(7); a2.set_title(title, fontsize=10)
            pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
print(PR.pivot_table(index="x", columns="curve", values="full").round(1).to_string())
