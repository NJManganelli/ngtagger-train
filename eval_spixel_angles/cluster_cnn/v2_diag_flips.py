"""Study 1: diagnose the barrel cotBeta mirror and the disc collapse with the EXISTING base/disc CNNs.

Test events, helix-consistent labels. Tabulates sign accuracy vs zOutward x sign(z) x |cot| x surface, the truth-sign
vs module orientation (prompt geometry), the geometric prompt prior as a no-ML baseline, a hedged (expected-value)
read-out of the magnitude+sign heads, and disc magnitude/sign/label checks. Writes results/v2_diag_*.csv.
"""
import os, numpy as np, pandas as pd
from v2_common import load, good, deg, smad, metrics, surfaces, V2, HERE

R = os.path.join(HERE, "results")
m = load([("split", "==", 2)])
P = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds/predictions_test_all.parquet")
assert (P.row.values == m.row.values).all()
m["pred_cotA"] = np.where(m.subdet == 1, P.base_cotA, P.disc_cotA); m["pred_cotB"] = np.where(m.subdet == 1, P.base_cotB, P.disc_cotB)
m["pA"] = np.where(m.subdet == 1, P.base_pA, P.disc_pA); m["pB"] = np.where(m.subdet == 1, P.base_pB, P.disc_pB)
G = good(m)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
out = []
# ---- 1. orientation of truth: is sign(true cotBeta) fixed by module orientation for prompt tracks?
t = m[G].copy()
t["sT"] = np.sign(t.tpLocalCotBeta); t["sP"] = np.sign(t.pred_cotB); t["sG"] = np.sign(t.cotB_geo)
t["sTA"] = np.sign(t.tpLocalCotAlpha); t["sPA"] = np.sign(t.pred_cotA); t["sGA"] = np.sign(t.cotA_geo)
t["big"] = np.abs(deg(t.tpLocalCotBeta)) > 10; t["bigA"] = np.abs(deg(t.tpLocalCotAlpha)) > 10
t["surf"] = np.where(t.subdet == 1, "IL" + t.layer.astype(str), "ID" + t.disk.astype(str))
t = t[(t.subdet == 1) | (t.disk <= 4)]
print("== truth sign(cotBeta) vs geometric prompt sign, |true|>10:")
g = t[t.big].groupby("surf").apply(lambda x: pd.Series(dict(n=len(x), truth_eq_geo=(x.sT == x.sG).mean(),
       cnn_eq_truth=(x.sP == x.sT).mean(), cnn_eq_geo=(x.sP == x.sG).mean(), frac_truth_pos=(x.sT > 0).mean(),
       frac_pred_pos=(x.sP > 0).mean())))
print(g.round(3).to_string()); g.to_csv(os.path.join(R, "v2_diag_truthsign_vs_geo_beta.csv"))
print("== sign acc cotBeta (|true|>10) by surface x orientation(axZr/axZz) x side:")
t["orient"] = np.where(t.subdet == 1, t.axZr.round(), t.axZz.round())
g = t[t.big].groupby(["surf", "orient", "sideZ"]).apply(lambda x: pd.Series(dict(
    n=len(x), cnn_sign_acc=(x.sP == x.sT).mean(), frac_truth_pos=(x.sT > 0).mean(), frac_pred_pos=(x.sP > 0).mean(),
    truth_eq_geo=(x.sT == x.sG).mean())))
print(g.round(3).to_string()); g.to_csv(os.path.join(R, "v2_diag_signacc_beta_orient_side.csv"))
print("== same for cotAlpha (|true|>10):")
g = t[t.bigA].groupby(["surf", "orient"]).apply(lambda x: pd.Series(dict(
    n=len(x), cnn_sign_acc=(x.sPA == x.sTA).mean(), frac_truth_pos=(x.sTA > 0).mean(), frac_pred_pos=(x.sPA > 0).mean(),
    truth_eq_geo=(x.sTA == x.sGA).mean())))
print(g.round(3).to_string()); g.to_csv(os.path.join(R, "v2_diag_signacc_alpha_orient.csv"))
print("== sign acc cotBeta vs |true| bin, by surface:")
t["bb"] = pd.cut(np.abs(deg(t.tpLocalCotBeta)), [0, 5, 10, 20, 30, 45, 60, 75, 90])
g = t.groupby(["surf", "bb"], observed=True).apply(lambda x: pd.Series(dict(n=len(x), cnn_sign_acc=(x.sP == x.sT).mean(),
       geo_sign_acc=(x.sG == x.sT).mean(), sign_conf=np.mean(np.abs(x.pB - 0.5)) * 2,
       cnn_mag_bias_deg=np.median(np.abs(deg(x.pred_cotB)) - np.abs(deg(x.tpLocalCotBeta))),
       cnn_mag_smad_deg=smad(np.abs(deg(x.pred_cotB)) - np.abs(deg(x.tpLocalCotBeta)))))).unstack(0)
print(g.round(3).to_string()); g.to_csv(os.path.join(R, "v2_diag_signacc_beta_vs_absangle.csv"))
print("== sign acc cotBeta (|true|>10) by pT bin and prompt/non-prompt (production vertex r):")
t["vr"] = np.hypot(t.tpVx, t.tpVy); t["ptb"] = pd.cut(t.tpPt, [0.25, 0.5, 1, 2, 1e9])
g = t[t.big].groupby(["surf", t.vr > 1.0, "ptb"], observed=True).apply(lambda x: pd.Series(dict(n=len(x),
       cnn=(x.sP == x.sT).mean(), geo=(x.sG == x.sT).mean())))
print(g.unstack(0).round(3).to_string())

# ---- 2. does a HEDGED read-out (expected value of the sign) remove the mirror? (no retraining)
rows = []
for name, s in surfaces(m):
    for ang, tc, mag, p in [("B", "tpLocalCotBeta", np.abs(m.pred_cotB), m.pB), ("A", "tpLocalCotAlpha", None, m.pA)]:
        sel = G & s
        tcv = m[tc].values[sel]
        if ang == "B":
            thr = m.pred_cotB.values[sel]
            hed = (2 * p.values[sel] - 1) * np.abs(thr)  # E[cot] under the sign posterior
        else:
            thr = m.pred_cotA.values[sel]
            c = 0.0 if name == "IL1" or name.startswith("ID") else 0.202
            f = np.abs(thr + c); hed = (2 * p.values[sel] - 1) * f - c
        for ro, v in [("threshold", thr), ("hedged", hed), ("geo_prior", m[f"cot{ang}_geo"].values[sel]),
                      ("magnitude_x_geo_sign", np.sign(m[f"cot{ang}_geo"].values[sel]) * np.abs(thr))]:
            r = metrics(v, tcv); r.update(surface=name, angle=ang, readout=ro); rows.append(r)
H = pd.DataFrame(rows); H.to_csv(os.path.join(R, "v2_diag_readouts.csv"), index=False)
print(H.pivot_table(index=["angle", "readout"], columns="surface", values="smad_deg").round(2).to_string())
print(H.pivot_table(index=["angle", "readout"], columns="surface", values="tail10").round(3).to_string())
print(H.pivot_table(index=["angle", "readout"], columns="surface", values="opp_sign_true_gt10").round(3).to_string())

# ---- 3. disc collapse: magnitude vs truth, sign head behaviour, label consistency (PSimHit), frame check
dsc = G & (m.subdet == 2).values & (m.disk <= 4).values
d = m[dsc]
print("== disc: truth cotBeta quantiles by disk/side/axZz, and prediction quantiles")
d2 = d.assign(tb=deg(d.tpLocalCotBeta), pb=deg(d.pred_cotB), ta=deg(d.tpLocalCotAlpha), pa=deg(d.pred_cotA))
q = d2.groupby(["disk", "side", d2.axZz.round()]).agg(n=("tb", "size"), tb_q10=("tb", lambda x: x.quantile(.1)),
    tb_med=("tb", "median"), tb_q90=("tb", lambda x: x.quantile(.9)), pb_q10=("pb", lambda x: x.quantile(.1)),
    pb_med=("pb", "median"), pb_q90=("pb", lambda x: x.quantile(.9)), frac_pb_pos=("pb", lambda x: (x > 0).mean()),
    frac_tb_pos=("tb", lambda x: (x > 0).mean()))
print(q.round(2).to_string()); q.to_csv(os.path.join(R, "v2_diag_disc_beta_by_facing.csv"))
print("disc |beta| magnitude metrics by |true| bin:")
d2["bb"] = pd.cut(np.abs(d2.tb), [0, 10, 20, 30, 45, 60, 75, 90])
print(d2.groupby("bb", observed=True).apply(lambda x: pd.Series(dict(n=len(x), mag_med_pred=np.median(np.abs(x.pb)),
      mag_med_true=np.median(np.abs(x.tb)), mag_smad=smad(np.abs(x.pb) - np.abs(x.tb)), sign_acc=np.mean(np.sign(x.pb) == np.sign(x.tb)),
      mean_pB=x.pB.mean(), std_pB=x.pB.std()))).round(3).to_string())
sh = d[(d.shN > 0) & (d.shCotBeta > -900) & (d.domSimHasTp == 1)]
print("disc helix vs PSimHit: sign agree beta", np.mean(np.sign(sh.tpLocalCotBeta) == np.sign(sh.shCotBeta)),
      "alpha", np.mean(np.sign(sh.tpLocalCotAlpha) == np.sign(sh.shCotAlpha)),
      "smad deg B", smad(deg(sh.tpLocalCotBeta) - deg(sh.shCotBeta)))
print("disc truth sign(cotBeta) == geo prompt sign:", np.mean(np.sign(d.tpLocalCotBeta) == np.sign(d.cotB_geo)),
      " |true|>10:", np.mean((np.sign(d.tpLocalCotBeta) == np.sign(d.cotB_geo))[np.abs(deg(d.tpLocalCotBeta)) > 10]))
print("disc payload pCotBeta vs truth sign:", np.mean(np.sign(d.pCotBeta[d.pHasBeta == 1]) == np.sign(d.tpLocalCotBeta[d.pHasBeta == 1])))
bb = G & (m.subdet == 1).values
print("barrel payload pCotBeta vs truth sign:", np.mean(np.sign(m.pCotBeta[bb & (m.pHasBeta == 1).values]) == np.sign(m.tpLocalCotBeta[bb & (m.pHasBeta == 1).values])))
