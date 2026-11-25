"""SmartPixels-output emulator, ONE convention (user decision): every cluster (barrel, disc, class T, class C) emits cotAlpha,
cotBeta in the CMS module-LOCAL frame (cotAlpha = p_loc.x/p_loc.z, cotBeta = p_loc.y/p_loc.z, as
SmartPixelsHelixProjector.cc l.225-226), and the response is applied by the same rule on every surface, in COT:
    out_cot = pseudo_cot + bias_cot + 1.5 x (r_cot - bias_cot)
r_cot = (pred - true) cot residual of ONE dump row drawn among the 32 nearest dump rows to the pseudo-truth in
(alpha, beta) [deg] (the LOOKUP key only); bias_cot = median r_cot of those 32 rows. Discs: the lookup key uses
alpha_eq = atan(cotAlpha + c), c = -0.312 (PixelAV Lorentz offset; approved), the residual is applied to the disc's own cot.
No degree-space construction, no angle wrapping. Degrees are used only to evaluate against the image target.
Pseudo-truth (cot): class T (TP-linked, charged, helix within 1 cm) = tpLocalCot*; class C = pos-hubsig CNN cot + a donor
(truth - CNN) cot residual pair of a class-T cluster from the OTHER event half. Donor variants: 'old' (cell: surface, CNN
alpha 5 deg, CNN beta 10 deg), 'cells+' (+ sigma terciles + sizeY), 'knn' (10 nearest per surface in 11 standardised
observables; APPROVED), and 'knn' with the donor scaled by lambda 0.75 / 0.5 / 0 (0 = reference only, has a tell).
x/y: CMSSW CPE as-is (not produced here).
Outputs: V2/preds/emu_cot.parquet, results/emu_cot_tradeoff.csv, results/emu_cot_leak.json.
"""
import os, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from v2_common import V2, HERE, deg, core_fit
from v2_emulate import load_dump
from v2_emu_classC import load_region, donor_draw, knn_draw, auc

R = os.path.join(HERE, "results")
K = 1.5; C_LOR = -0.312; KNN_D = 32
rng = np.random.default_rng(31)
D = load_dump()
TREE = cKDTree(np.c_[D.tA.values, D.tB.values])


def respond_cot(pA, pB, disc):
    """pA, pB: pseudo-truth cot. Returns emitted (cotA, cotB)."""
    qA = deg(np.where(disc, pA + C_LOR, pA)); qB = deg(pB)            # lookup key only
    _, idx = TREE.query(np.c_[qA, qB], k=KNN_D, workers=4)
    pick = idx[np.arange(len(pA)), rng.integers(0, KNN_D, len(pA))]
    out = []
    for p, col in ((pA, "rA_cot"), (pB, "rB_cot")):
        r = D[col].values; med = np.median(r[idx], 1)
        out.append(p + med + K * (r[pick] - med))
    return out[0], out[1]


def metrics(o, t):
    r = deg(o) - deg(t); r = r[np.isfinite(r)]                         # evaluation in degrees, unwrapped
    return dict(core=core_fit(r)[0], full=float(np.sqrt(np.mean(r ** 2))), gt10=float(np.mean(np.abs(r) > 10)), n=int(len(r)))


if __name__ == "__main__":
    rows, leak, outs = [], {}, []
    for reg in ("barrel", "disc"):
        m, L, x, P = load_region(reg)
        n = len(m); ev = np.sort(m.event.unique()); half = m.event.isin(ev[::2]).values
        disc = np.full(n, reg == "disc")
        valid = ((m.linkClass == 2) & (m.tpCharge != 0) & (m.tpLocalCotAlpha > -900)).values
        clsT = valid & (m.hxOk == 1).values & (m.hxDist < 1.0).values
        tA, tB = np.where(valid, m.tpLocalCotAlpha, 0.0), np.where(valid, m.tpLocalCotBeta, 0.0)
        surf = m[L].values.astype(int)
        grp = np.where(reg == "disc", "ID1-4", np.where(surf == 1, "IL1", "IL2-4"))
        H = P["hubsig"]; hA, hB = H.cotA.values, H.cotB.values; sA, sB = H.sigA_deg.values, H.sigB_deg.values
        dA, dB = deg(hA), deg(hB)
        kA = np.clip(np.floor((np.clip(dA, -45, 44.9) + 45) / 5), 0, 17).astype(np.int64)
        kB = np.clip(np.floor((np.clip(dB, -90, 89.9) + 90) / 10), 0, 17).astype(np.int64)
        old_keys = [surf * 10000 + kA * 100 + kB, surf * 10000 + 9900 + kB, surf * 10000 + 9999]
        tq = lambda s_: np.digitize(s_, np.nanquantile(s_, [1 / 3, 2 / 3]))
        ky = np.clip(m.sizeY.values, 1, 5).astype(np.int64)
        plus_keys = [old_keys[0] * 1000 + tq(sA) * 100 + tq(sB) * 10 + ky] + old_keys
        Z = np.c_[dA, dB, sA, sB, m.sizeX, m.sizeY, np.log(m.charge.clip(lower=1)), m.globalR, np.abs(m.globalZ), m.localX, m.localY]
        res = np.c_[tA - hA, tB - hB]                                   # donor residual in COT
        dK = knn_draw(Z, surf, res, clsT, half, n)
        V = {"old": (donor_draw(old_keys, res, clsT, half, n), 1.0), "cells+": (donor_draw(plus_keys, res, clsT, half, n), 1.0),
             "knn": (dK, 1.0), "knn_l0.75": (dK, 0.75), "knn_l0.5": (dK, 0.5), "nodonor": (dK, 0.0)}
        oTA, oTB = respond_cot(tA, tB, disc)
        cpeX = x.tx_cpe.values * x.pitchX.values * 1e4; cpeY = x.ty_cpe.values * x.pitchY.values * 1e4
        F1 = np.c_[m.sizeX, m.sizeY, m["size"], m.charge, surf, m.globalR, np.abs(m.globalZ), m.localX, m.localY, m.zOutward]
        probe = np.c_[F1, hA, hB, sA, sB, cpeX, cpeY]
        y = (m.linkClass.values == 1).astype(int)
        leak[reg] = {"strong probe base": auc(probe, y, half)}
        out = pd.DataFrame({"row": m.row.values, "region": reg, "surface": np.where(reg == "barrel", "IL", "ID") + m[L].astype(str).values,
                            "clsT": clsT, "linkClass": m.linkClass.values, "trueCotA": np.where(valid, tA, np.nan),
                            "trueCotB": np.where(valid, tB, np.nan), "cnnCotA": hA, "cnnCotB": hB, "emuCotA_T": oTA, "emuCotB_T": oTB,
                            "zOutward": m.zOutward.values, "sideZ": m.sideZ.values, "axZz": m.axZz.values})
        for name, (dr, lam) in V.items():
            pA = hA + lam * np.nan_to_num(dr[:, 0]); pB = hB + lam * np.nan_to_num(dr[:, 1])
            cA_, cB_ = respond_cot(pA, pB, disc)                        # class-C route for every cluster (closure on class T)
            prodA, prodB = np.where(clsT, oTA, cA_), np.where(clsT, oTB, cB_)
            out[f"emuCotA_{name}"], out[f"emuCotB_{name}"] = prodA, prodB
            out[f"CpathCotA_{name}"], out[f"CpathCotB_{name}"] = cA_, cB_
            for g in np.unique(grp):
                s = clsT & (grp == g)
                for ang, c_, t_ in (("alpha", cA_, tA), ("beta", cB_, tB)):
                    rows.append(dict(region=reg, group=g, variant=name, angle=ang, **metrics(c_[s], t_[s])))
            # probe sees atan of the emitted cot (bounded; information-equivalent)
            leak[reg][name] = auc(np.c_[probe, deg(prodA), deg(prodB)], y, half)
            print(reg, name, "AUC", round(leak[reg][name], 4), "base", round(leak[reg]["strong probe base"], 4), flush=True)
        for g in np.unique(grp):
            s = clsT & (grp == g)
            for lab, cA_, cB_ in (("class T", oTA, oTB), ("CNN alone (hubsig)", hA, hB)):
                for ang, c_, t_ in (("alpha", cA_, tA), ("beta", cB_, tB)):
                    rows.append(dict(region=reg, group=g, variant=lab, angle=ang, **metrics(c_[s], t_[s])))
        outs.append(out)
    T = pd.DataFrame(rows); T.to_csv(os.path.join(R, "emu_cot_tradeoff.csv"), index=False)
    json.dump(leak, open(os.path.join(R, "emu_cot_leak.json"), "w"), indent=1)
    pd.concat(outs, ignore_index=True).to_parquet(os.path.join(V2, "preds", "emu_cot.parquet"))
    pd.set_option("display.width", 250)
    print(T.pivot_table(index="variant", columns=["group", "angle"], values=["full", "gt10"]).round(3).to_string())
    print(T.pivot_table(index="variant", columns=["group", "angle"], values="core").round(2).to_string())
    print(json.dumps(leak, indent=1))
