"""Fit review, step 7: tables from r04's geometry arrays (test files).
  python -B r07_geometry_report.py
"""
import json
import os

import numpy as np

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
NAMES = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
BR = {1: 2.85, 2: 5.95, 3: 10.33, 4: 14.50}


def binom(k, n):
    p = k / max(n, 1)
    return [round(100 * p, 1), round(100 * np.sqrt(p * (1 - p) / max(n, 1)), 1), int(n)]


def main():
    G = np.load(os.path.join(OUT, "r04_geometry.npz"))
    b, d, pr, cl = G["barrel"], G["disc"], G["pairs"], G["clusters"]
    cb = str(G["cols_bd"]).split()
    cp = str(G["cols_p"]).split()
    B = {c: b[:, i] for i, c in enumerate(cb)}
    Dd = {c: d[:, i] for i, c in enumerate(cb)}
    Pp = {c: pr[:, i] for i, c in enumerate(cp)}
    res = {}
    # ---- barrel: own-cluster presence against the true helix's |z| at the nominal radius
    zb = [0, 15, 17, 18, 19, 19.5, 20.0, 20.25, 20.5, 21, 22]
    tab = {}
    for s in (1, 2, 3, 4):
        k0 = B["surface"] == s
        for elo, ehi in ((0, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 9)):
            k1 = k0 & (B["abs_eta_ot"] >= elo) & (B["abs_eta_ot"] < ehi)
            row = {}
            for zlo, zhi in zip(zb[:-1], zb[1:]):
                k = k1 & (np.abs(B["geo_true"]) >= zlo) & (np.abs(B["geo_true"]) < zhi)
                if k.sum() >= 20:
                    row[f"{zlo}-{zhi}"] = binom((B["n_own"][k] > 0).sum(), k.sum())
            if row:
                tab[f"{NAMES[s]} |eta| {elo}-{ehi}"] = row
    res["barrel: own cluster on the layer (%, err, n) by |z| of the TRUE helix at the nominal radius"] = tab
    # the OT-helix crossing rule as used
    tab = {}
    for s in (1, 2, 3, 4):
        k0 = (B["surface"] == s) & (np.abs(B["geo_ot"]) < 20.5)
        for elo, ehi in ((0, 1.2), (1.2, 1.6), (1.6, 2.0)):
            k = k0 & (B["abs_eta_ot"] >= elo) & (B["abs_eta_ot"] < ehi)
            if k.sum() < 20:
                continue
            zt = np.abs(B["geo_true"][k])
            own = B["n_own"][k] > 0
            tab[f"{NAMES[s]} |eta| {elo}-{ehi}"] = {
                "crossings by the rule (OT helix |z| < 20.5 at the nominal radius)": int(k.sum()),
                "no own cluster (%)": binom((~own).sum(), k.sum()),
                "true helix |z| at the nominal radius above 20.07 (%)": binom((zt > 20.07).sum(), k.sum()),
                "no own cluster among those with true |z| < 19.0 (%)": binom((~own & (zt < 19.0)).sum(), (zt < 19.0).sum()),
                "no own cluster among those with true |z| 19.0-20.07 (%)": binom((~own & (zt >= 19.0) & (zt <= 20.07)).sum(), ((zt >= 19.0) & (zt <= 20.07)).sum()),
                "no own cluster among those with true |z| above 20.07 (%)": binom((~own & (zt > 20.07)).sum(), (zt > 20.07).sum()),
                "median |OT z - true z| at the nominal radius [cm]": float(np.median(np.abs(B["geo_ot"][k] - B["geo_true"][k])))}
    res["barrel: the crossing rule as used"] = tab
    # own clusters: |z| extent and radius spread per layer
    geo = {}
    for s in (1, 2, 3, 4):
        k = cl[:, 0] == s
        r, z = cl[k, 1], np.abs(cl[k, 2])
        split = {1: 3.1, 2: 6.25, 3: 10.6, 4: 14.75}[s]
        geo[NAMES[s]] = {"own clusters (1 in 5 kept)": int(k.sum()), "|z| max": float(z.max()), "|z| 99.9 %": float(np.quantile(z, 0.999)),
                         "r quantiles 0.1/50/99.9 inner ladder group": np.quantile(r[r <= split], [0.001, 0.5, 0.999]).round(3).tolist(),
                         "r quantiles 0.1/50/99.9 outer ladder group": np.quantile(r[r > split], [0.001, 0.5, 0.999]).round(3).tolist(),
                         "r spread (std) inner / outer group [cm]": [float(np.std(r[r <= split])), float(np.std(r[r > split]))]}
        # |z| max of the cluster centre per ladder group
        geo[NAMES[s]]["|z| max inner / outer group"] = [float(z[r <= split].max()), float(z[r > split].max())]
        # size along z (sizeY) for |z| > 15 against |z| < 5
        geo[NAMES[s]]["median sizeY (pixels) |z|<5 / 15-19 / >19"] = [float(np.median(cl[k, 4][z < 5])), float(np.median(cl[k, 4][(z > 15) & (z < 19)])),
                                                                     float(np.median(cl[k, 4][z > 19])) if (z > 19).any() else None]
        geo[NAMES[s]]["median sigY [um] |z|<5 / 15-19"] = [float(np.median(cl[k, 6][z < 5]) * 1e4), float(np.median(cl[k, 6][(z > 15) & (z < 19)]) * 1e4)]
        geo[NAMES[s]]["median sigX [um]"] = float(np.median(cl[k, 5]) * 1e4)
    res["barrel own-cluster geometry"] = geo
    # ---- discs
    tab = {}
    rb = [0, 3.0, 3.2, 3.5, 4, 6, 10, 14, 15, 15.5, 16, 16.5, 20]
    for s in (11, 12, 13, 14):
        k0 = Dd["surface"] == s
        row = {}
        for lo, hi in zip(rb[:-1], rb[1:]):
            k = k0 & (Dd["geo_true"] >= lo) & (Dd["geo_true"] < hi)
            if k.sum() >= 20:
                row[f"{lo}-{hi}"] = binom((Dd["n_own"][k] > 0).sum(), k.sum())
        tab[NAMES[s]] = row
        own = k0 & (Dd["n_own"] > 0)
        zz = np.abs(Dd["z_own"][own])
        vals, cnt = np.unique(np.round(zz, 2), return_counts=True)
        top = np.argsort(-cnt)[:6]
        tab[NAMES[s] + " own-cluster |z| values (cm: share)"] = {f"{vals[i]:.2f}": round(float(cnt[i] / cnt.sum()), 3) for i in sorted(top)}
        tab[NAMES[s] + " own-cluster r min / max"] = [float(np.nanmin(Dd["r_own"][own])), float(np.nanmax(Dd["r_own"][own]))]
    res["discs: own cluster on the disc (%, err, n) by the TRUE helix radius at the nominal disc z"] = tab
    # ---- several own clusters on one surface
    pt = {}
    for s in (1, 2, 3, 4, 11, 12, 13, 14):
        k = Pp["surface"] == s
        if k.sum() < 10:
            continue
        same = Pp["same_det"][k] > 0
        dz, dr, rdp = np.abs(Pp["dz"][k]), np.abs(Pp["dr"][k]), np.abs(Pp["rdphi"][k])
        ua, va, ub, vb = (Pp[c][k] for c in ("ua", "va", "ub", "vb"))
        x = {"pairs": int(k.sum()), "same module (%)": binom(same.sum(), k.sum()),
             "different modules: median |dz| / |dr| / |r dphi| [cm]": [float(np.median(dz[~same])), float(np.median(dr[~same])), float(np.median(rdp[~same]))] if (~same).any() else None,
             "same module: median |dz| / |dr| / |r dphi| [cm]": [float(np.median(dz[same])), float(np.median(dr[same])), float(np.median(rdp[same]))] if same.any() else None,
             "different modules: median |u_a - u_b| / |v_a - v_b| against the true helix [um]": [float(np.median(np.abs(ua - ub)[~same]) * 1e4), float(np.median(np.abs(va - vb)[~same]) * 1e4)] if (~same).any() else None,
             "same module: median |u_a - u_b| / |v_a - v_b| [um]": [float(np.median(np.abs(ua - ub)[same]) * 1e4), float(np.median(np.abs(va - vb)[same]) * 1e4)] if same.any() else None,
             "different modules: median |u|, |v| of each against the true helix [um]": [float(np.median(np.abs(np.r_[ua[~same], ub[~same]])) * 1e4), float(np.median(np.abs(np.r_[va[~same], vb[~same]])) * 1e4)] if (~same).any() else None,
             "same module: median sizes x, y (pixels) a / b": [float(np.median(Pp["sizeXa"][k][same])), float(np.median(Pp["sizeYa"][k][same])), float(np.median(Pp["sizeXb"][k][same])), float(np.median(Pp["sizeYb"][k][same]))] if same.any() else None,
             "same module: median charge fraction of the TP a / b": [float(np.median(Pp["fraca"][k][same])), float(np.median(Pp["fracb"][k][same]))] if same.any() else None,
             "different rings (discs) (%)": binom((Pp["ringa"][k] != Pp["ringb"][k]).sum(), k.sum()) if s > 10 else None,
             "median pT / |eta|": [float(np.median(Pp["pt"][k])), float(np.median(Pp["abs_eta"][k]))]}
        if s > 10 and (~same).any():
            q = np.quantile(dz[~same], [0.1, 0.5, 0.9])
            x["different modules: |dz| 10/50/90 % [cm]"] = q.round(3).tolist()
        pt[NAMES[s]] = x
    res["pairs of own clusters on one surface"] = pt
    # share of (track, surface) with >= 2 own clusters among those with >= 1
    sh = {}
    for s, A in [(s, B) for s in (1, 2, 3, 4)] + [(s, Dd) for s in (11, 12, 13, 14)]:
        k = (A["surface"] == s) & (A["n_own"] > 0)
        sh[NAMES[s]] = binom((A["n_own"][k] >= 2).sum(), k.sum())
    res["share of (matched track, surface) with an own cluster that have two or more (%)"] = sh
    json.dump(res, open(os.path.join(OUT, "r07_geometry.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
