"""Frame check for the emitted cot (EMU=ang: v2_emu_angle.py, default; EMU=cot: v2_emu_cot.py -> *_cotspace): are emitted cotAlpha/cotBeta in exactly the convention of the refit's
projector (SmartPixelsHelixProjector.cc l.225-226: lmom = det.toLocal(globalMom); cotAlpha = lmom.x/lmom.z,
cotBeta = lmom.y/lmom.z)?

Independent projector emulation in python: the TP helix (vertex tpV, momentum tpP, charge, uniform Bz = 3.8112 T) is
propagated in the transverse plane to the point closest to the cluster's global (x, y); the tangent direction there,
with the same pz, is rotated into the module frame with the ntuple's local axes in global (axX, axY, axZ) and turned into
(x/z, y/z). The helix-sense convention is checked on the data itself (q > 0 curves clockwise seen from +z for Bz > 0).
Reported per surface x orientation (barrel zOutward, disc axZz) x side, for class-T (TP-linked, helix within 1 mm of
the hit, pT >= 0.5):
  projected - tpLocalCot (the producer truth the emulator uses)          -> must be ~0 (frame identity)
  innovation = emitted - projected (degrees of atan, and cot)            -> centred (median ~ bias of the response)
  sign agreement emitted vs projected (|projected angle| > 10 deg)
  barrel only: CMSSW payload pCot (as applied by the producer) - projected -> the producer's own convention
Output: results/emu_frame_check.csv, figs/emu_frame_check.pdf (vector; legend outside; table page).
"""
import os, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from v2_common import V2, HERE, D_ALL, deg, smad

TAG = os.environ.get("EMU", "ang"); SFX = "" if TAG == "ang" else "_cotspace"
O = pd.read_parquet(os.path.join(V2, "preds", f"emu_{TAG}.parquet"),
                    columns=["row", "region", "surface", "clsT", "trueCotA", "trueCotB", "emuCotA_T", "emuCotB_T",
                             "zOutward", "sideZ", "axZz"])
M = pd.read_parquet(os.path.join(D_ALL, "meta.parquet"), columns=["row", "tpVx", "tpVy", "tpVz", "tpPx", "tpPy", "tpPz", "tpCharge", "tpPt",
                    "globalX", "globalY", "globalZ", "axXx", "axXy", "axXz", "axYx", "axYy", "axYz", "axZx", "axZy", "axZz", "hxDist",
                    "pCotAlpha", "pCotBeta", "pHasAlpha", "pHasBeta"], filters=[("split", "==", 2)]).set_index("row").loc[O.row.values]
M.index = O.index
BZ = 3.8112
s = O.clsT.values & (M.hxDist.values < 0.1) & (M.tpPt.values >= 0.5)
o, m = O[s], M[s]


def project(m, sense):
    pt = np.hypot(m.tpPx, m.tpPy).values; q = np.sign(m.tpCharge.values)
    Rcm = pt / (0.299792458 * BZ) * 100.0
    ux, uy = m.tpPx.values / pt, m.tpPy.values / pt
    cx = m.tpVx.values + sense * q * Rcm * uy; cy = m.tpVy.values - sense * q * Rcm * ux     # helix centre
    dx, dy = m.globalX.values - cx, m.globalY.values - cy; dn = np.hypot(dx, dy); dx, dy = dx / dn, dy / dn
    vx, vy = sense * q * dy, -sense * q * dx                                                  # tangent at the closest point
    px, py, pz = vx * pt, vy * pt, m.tpPz.values
    lx = px * m.axXx + py * m.axXy + pz * m.axXz; ly = px * m.axYx + py * m.axYy + pz * m.axYz
    lz = px * m.axZx + py * m.axZy + pz * m.axZz
    return (lx / lz).values, (ly / lz).values


# helix sense chosen on data: the one that reproduces the producer truth
best = None
for sense in (1, -1):
    pa, pb = project(m, sense)
    d = np.median(np.abs(deg(pa) - deg(o.trueCotA.values)))
    print("helix sense", sense, "median |projected - truth| alpha deg", round(d, 4))
    if best is None or d < best[1]:
        best = (sense, d, pa, pb)
sense, _, pA, pB = best
rows = []
orient = np.where(o.region.values == "barrel", o.zOutward.values, np.round(o.axZz.values))
cells = pd.DataFrame({"surface": np.where(o.region.values == "barrel", np.where(o.surface.values == "IL1", "IL1", "IL2-4"), "ID1-4"),
                      "orient": orient, "side": o.sideZ.values})
pl = {"A": np.where(m.pHasAlpha.values == 1, m.pCotAlpha.values, np.nan), "B": np.where(m.pHasBeta.values == 1, m.pCotBeta.values, np.nan)}
for key, g in cells.groupby(["surface", "orient", "side"]).groups.items():
    ii = cells.index.get_indexer(g)
    for ang, pr, tr, em in (("alpha", pA, o.trueCotA.values, o.emuCotA_T.values), ("beta", pB, o.trueCotB.values, o.emuCotB_T.values)):
        p, t, e_ = pr[ii], tr[ii], em[ii]
        big = np.abs(deg(p)) > 10
        inn = deg(e_) - deg(p); innc = e_ - p
        plv = pl["A" if ang == "alpha" else "B"][ii]
        rows.append(dict(surface=key[0], orient=int(key[1]), side=int(key[2]), angle=ang, n=len(ii),
                         proj_minus_truth_median_deg=float(np.median(deg(p) - deg(t))), proj_minus_truth_smad_deg=smad(deg(p) - deg(t)),
                         innovation_median_deg=float(np.median(inn)), innovation_smad_deg=smad(inn), innovation_median_cot=float(np.median(innc)),
                         innovation_smad_cot=smad(innc), sign_agree_emitted_vs_projected=float(np.mean(np.sign(e_[big]) == np.sign(p[big]))) if big.any() else np.nan,
                         frac_projected_pos=float(np.mean(p > 0)),
                         cmssw_payload_minus_projected_median_deg=float(np.nanmedian(deg(plv) - deg(p))) if np.isfinite(plv).any() else np.nan,
                         cmssw_payload_minus_projected_smad_deg=smad((deg(plv) - deg(p))[np.isfinite(plv)]) if np.isfinite(plv).sum() > 10 else np.nan))
T = pd.DataFrame(rows); T.to_csv(os.path.join(HERE, "results", f"emu_frame_check{SFX}.csv"), index=False)
pd.set_option("display.width", 300); print("helix sense used:", sense); print(T.round(4).to_string(index=False))
# figure: innovation distributions per surface, split by orientation x side
fig, axes = plt.subplots(2, 3, figsize=(15, 8.5), layout="constrained")
e = np.linspace(-40, 40, 161); PAL = ["#2a78d6", "#e8742c", "#1f9e76", "#b04a9c"]
for i, (ang, pr, em) in enumerate((("alpha", pA, o.emuCotA_T.values), ("beta", pB, o.emuCotB_T.values))):
    for j, sname in enumerate(["IL2-4", "IL1", "ID1-4"]):
        ax = axes[i, j]
        for k, ((orv, sd), g) in enumerate(cells[cells.surface == sname].groupby(["orient", "side"]).groups.items()):
            ii = cells.index.get_indexer(g); r = deg(em[ii]) - deg(pr[ii])
            h, _ = np.histogram(np.clip(r, e[0] + 1e-6, e[-1] - 1e-6), bins=e)
            ax.stairs(h / h.sum() / np.diff(e), e, color=PAL[k % 4], lw=1.3, label=f"orientation {int(orv):+d}, side {int(sd):+d}")
        ax.set_yscale("log"); ax.set_ylim(1e-6, 1); ax.grid(True, color="#eeeeee")
        ax.set_title(f"{sname} cot{'Alpha' if ang == 'alpha' else 'Beta'}: innovation = emitted (class T) − projected", fontsize=9)
        ax.set_xlabel("atan(emitted cot) − atan(projected cot) [deg]")
h_, l_ = axes[0, 0].get_legend_handles_labels()
fig.legend(h_, l_, loc="outside lower center", ncol=4, fontsize=9, frameon=False)
fig.suptitle("Frame check: emitted local cot vs an independent helix projection (projector convention lmom.x/lmom.z, lmom.y/lmom.z)", fontsize=10)
with PdfPages(os.path.join(HERE, "figs", f"emu_frame_check{SFX}.pdf")) as pdf:
    pdf.savefig(fig); plt.close(fig)
    t = T.round(4)
    for ang in ("alpha", "beta"):
        tt = t[t.angle == ang].drop(columns="angle")
        f2, a2 = plt.subplots(figsize=(22, 0.34 * len(tt) + 1.4)); a2.axis("off")
        tb = a2.table(cellText=tt.values, colLabels=[c.replace("_", " ") for c in tt.columns], loc="center", cellLoc="left")
        tb.auto_set_font_size(False); tb.set_fontsize(7); a2.set_title(f"Frame check statistics — cot{ang}", fontsize=10)
        pdf.savefig(f2, bbox_inches="tight"); plt.close(f2)
