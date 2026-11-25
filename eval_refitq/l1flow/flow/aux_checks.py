"""Auxiliary evidence for the flow feasibility report (light; reads tp_tables and a few small nano columns).

1. Correlation between close particles (question 1e): for pairs of in-acceptance particles (pT > 2 GeV,
   |eta| < 2.4) in the same event, per dR bin: the phi coefficient between "particle a has a prompt track" and
   "particle b has a prompt track", and the Spearman correlation of their scaled d0 and z0 residuals (SmartPixels
   refit, AAAA) when both have one. Independent generation gives 0 for both.
2. L1 tracker muons (question 2): match L1gmtTkMuon to in-time muon tracking particles (dR < 0.05 on eta / phi0,
   |pT ratio - 1| < 0.3); efficiency vs pT and the composition of tracker muons.
Output: stats/aux_checks.json.
"""
import json
import os

import numpy as np
import uproot
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(HERE, "tp_tables")
V5 = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
DR_E = [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.4]


def pair_correlations(det="AAAA", files=range(1, 11)):
    acc = {i: {"n11": 0, "n10": 0, "n01": 0, "n00": 0, "d0a": [], "d0b": [], "z0a": [], "z0b": []}
           for i in range(len(DR_E) - 1)}
    for f in files:
        z = np.load(os.path.join(TAB, f"{det}_ttbar_f{f:02d}.npz"))
        sel = (z["tp_pt"] > 2) & (np.abs(z["tp_eta"]) < 2.4) & (np.hypot(z["tp_vx"], z["tp_vy"]) < 20)
        ev = z["ids"][:, 2]
        m = z["trk_idx"] >= 0
        # crude per-track scale: 68 % width of d0 / z0 residual in pT bins (for a scale-free rank correlation the
        # scale only matters through its pT dependence)
        dd0 = z["spx_d0"] - z["tp_d0"]
        dz0 = z["spx_z0"] - z["tp_z0"]
        for e in np.unique(ev[sel]):
            idx = np.nonzero(sel & (ev == e))[0]
            eta, phi = z["tp_eta"][idx], z["tp_phi0"][idx]
            deta = eta[:, None] - eta[None, :]
            dphi = np.angle(np.exp(1j * (phi[:, None] - phi[None, :])))
            dr = np.sqrt(deta ** 2 + dphi ** 2)
            iu, ju = np.triu_indices(len(idx), 1)
            d = dr[iu, ju]
            keep = d < DR_E[-1]
            iu, ju, d = iu[keep], ju[keep], d[keep]
            b = np.searchsorted(DR_E, d, "right") - 1
            for k in range(len(DR_E) - 1):
                s = b == k
                if not s.any():
                    continue
                ma, mb = m[idx[iu[s]]], m[idx[ju[s]]]
                acc[k]["n11"] += int((ma & mb).sum())
                acc[k]["n10"] += int((ma & ~mb).sum())
                acc[k]["n01"] += int((~ma & mb).sum())
                acc[k]["n00"] += int((~ma & ~mb).sum())
                both = ma & mb
                if both.any():
                    ia, ib = idx[iu[s]][both], idx[ju[s]][both]
                    acc[k]["d0a"] += (dd0[ia] * z["tp_pt"][ia]).tolist()
                    acc[k]["d0b"] += (dd0[ib] * z["tp_pt"][ib]).tolist()
                    acc[k]["z0a"] += (dz0[ia] * z["tp_pt"][ia]).tolist()
                    acc[k]["z0b"] += (dz0[ib] * z["tp_pt"][ib]).tolist()
    out = []
    for k in range(len(DR_E) - 1):
        a = acc[k]
        n11, n10, n01, n00 = a["n11"], a["n10"], a["n01"], a["n00"]
        n = n11 + n10 + n01 + n00
        den = np.sqrt(float(n11 + n10) * float(n01 + n00) * float(n11 + n01) * float(n10 + n00))
        phi_c = (float(n11) * n00 - float(n10) * n01) / den if den > 0 else np.nan
        # symmetrize the residual pairs (a, b) and (b, a)
        rd = spearmanr(a["d0a"] + a["d0b"], a["d0b"] + a["d0a"]).statistic if len(a["d0a"]) > 20 else np.nan
        rz = spearmanr(a["z0a"] + a["z0b"], a["z0b"] + a["z0a"]).statistic if len(a["z0a"]) > 20 else np.nan
        pa = (n11 + n10 + n11 + n01) / (2 * n) if n else np.nan
        out.append({"dR": [DR_E[k], DR_E[k + 1]], "pairs": n, "eff_single": pa,
                    "P_both": n11 / n if n else np.nan, "P_both_if_independent": pa * pa,
                    "phi_coefficient": phi_c, "phi_sd": 1 / np.sqrt(n) if n else np.nan,
                    "n_both_matched": n11, "spearman_d0": rd, "spearman_z0": rz,
                    "spearman_sd": 1 / np.sqrt(max(n11, 1))})
    return out


def tkmuon_check(det="AAAA", files=range(1, 11)):
    pt_e = [2, 3, 3.5, 4, 5, 7, 10, 20, 1e9]
    num = np.zeros(len(pt_e) - 1)
    den = np.zeros(len(pt_e) - 1)
    n_tkmu = 0
    n_tkmu_matched_mu = 0
    n_tkmu_matched_other = 0
    hard_mu_num = np.zeros(len(pt_e) - 1)
    hard_mu_den = np.zeros(len(pt_e) - 1)
    for f in files:
        z = np.load(os.path.join(TAB, f"{det}_ttbar_f{f:02d}.npz"))
        t = uproot.open(f"{V5}/spstudy_{det}_f{f:02d}_100ev.root")["Events"]
        a = t.arrays(["event", "L1gmtTkMuon_pt", "L1gmtTkMuon_eta", "L1gmtTkMuon_phi"], library="np")
        evmap = {int(e): i for i, e in enumerate(a["event"])}
        ev = z["ids"][:, 2]
        accm = (z["tp_pt"] > 2) & (np.abs(z["tp_eta"]) < 2.4)
        for e in np.unique(ev):
            i = evmap.get(int(e))
            if i is None:
                continue
            mpt, meta, mphi = a["L1gmtTkMuon_pt"][i], a["L1gmtTkMuon_eta"][i], a["L1gmtTkMuon_phi"][i]
            n_tkmu += len(mpt)
            cand = np.nonzero((ev == e) & accm)[0]
            ceta, cphi, cpt = z["tp_eta"][cand], z["tp_phi0"][cand], z["tp_pt"][cand]
            if len(cand) and len(mpt):
                dr = np.sqrt((meta[:, None] - ceta[None, :]) ** 2 +
                             np.angle(np.exp(1j * (mphi[:, None] - cphi[None, :]))) ** 2)
                okpt = np.abs(mpt[:, None] / cpt[None, :] - 1) < 0.3
                dr = np.where(okpt, dr, 9)
                best = dr.argmin(1)
                good = dr[np.arange(len(mpt)), best] < 0.05
            else:
                best = np.zeros(len(mpt), int)
                good = np.zeros(len(mpt), bool)
            ismu = np.abs(z["tp_pdgId"][cand]) == 13
            for j in range(len(mpt)):
                if good[j]:
                    if ismu[best[j]]:
                        n_tkmu_matched_mu += 1
                    else:
                        n_tkmu_matched_other += 1
            got = np.zeros(len(cand), bool)
            got[best[good]] = True
            for sel_h, nn, dd in ((np.ones(len(cand), bool), num, den), (z["tp_evt"][cand] == 0, hard_mu_num,
                                                                         hard_mu_den)):
                s = ismu & sel_h
                b = np.searchsorted(pt_e, cpt[s], "right") - 1
                np.add.at(dd, b, 1)
                np.add.at(nn, b, got[s].astype(float))
    return {"pt_edges": pt_e, "muon_tp": den.tolist(), "with_tkmuon": num.tolist(),
            "hard_muon_tp": hard_mu_den.tolist(), "hard_with_tkmuon": hard_mu_num.tolist(),
            "tkmuons": n_tkmu, "tkmuon_matched_to_muon_tp": n_tkmu_matched_mu,
            "tkmuon_matched_to_other_tp": n_tkmu_matched_other}


if __name__ == "__main__":
    res = {"pairs": pair_correlations(), "tkmuon": tkmuon_check()}
    with open(os.path.join(HERE, "stats", "aux_checks.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    for r in res["pairs"]:
        print(r["dR"], r["pairs"], round(r["P_both"], 4), round(r["P_both_if_independent"], 4),
              round(r["phi_coefficient"], 4), r["n_both_matched"], round(r["spearman_d0"], 3),
              round(r["spearman_z0"], 3))
    print(json.dumps(res["tkmuon"], indent=1))
