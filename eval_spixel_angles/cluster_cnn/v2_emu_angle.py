"""SmartPixels-output emulator, ANGLE-space arithmetic (user verdict, supersedes the cot-space v2_emu_cot.py):
ONE output convention (cotAlpha, cotBeta in the CMS module-local frame, lmom.x/lmom.z and lmom.y/lmom.z as
SmartPixelsHelixProjector.cc l.225-226), ONE procedure on every surface, arithmetic in the bounded angle atan(cot):
    angle_out = angle_pseudo + bias_deg + 1.5 x (r_deg - bias_deg),   r_deg = atan(pred) - atan(true) of the drawn dump row,
    bias_deg = median r_deg of the 32 nearest dump rows (lookup by (alpha, beta) of the pseudo-truth; discs: alpha_eq =
    atan(cotAlpha + c), c = -0.312, as the LOOKUP KEY ONLY).
Out of (-90, 90) deg -> SATURATE at +-(90 - EPS) with the same sign (never wrap: wrapping is a sign flip). cot = tan(angle)
only at the end. Class C: pseudo angle = CNN angle + donor (truth - CNN) angle residual, saturated the same way.
Also writes, for the transform audit, the pseudo-truth angles and saturation flags.
Output: V2/preds/emu_ang.parquet (same column names as emu_cot.parquet: emuCot*, CpathCot*, trueCot*, cnnCot*),
results/emu_ang_tradeoff.csv, results/emu_ang_leak.json.
"""
import os, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from v2_common import V2, HERE, deg, core_fit
from v2_emulate import load_dump
from v2_emu_classC import load_region, donor_draw, knn_draw, auc

R = os.path.join(HERE, "results")
K = 1.5; C_LOR = -0.312; KNN_D = 32; EPS = 0.01
rng = np.random.default_rng(41)
D = load_dump()
TREE = cKDTree(np.c_[D.tA.values, D.tB.values])
sat = lambda a: np.clip(a, -(90 - EPS), 90 - EPS)
tocot = lambda a: np.tan(np.radians(a))


def respond_ang(aA, aB, disc):
    """aA, aB: pseudo-truth ANGLES [deg]. Returns emitted angles (saturated) and saturation flags."""
    qA = np.where(disc, deg(tocot(aA) + C_LOR), aA)                  # lookup key only
    _, idx = TREE.query(np.c_[qA, aB], k=KNN_D, workers=4)
    pick = idx[np.arange(len(aA)), rng.integers(0, KNN_D, len(aA))]
    out, flags = [], []
    for a, col in ((aA, "rA"), (aB, "rB")):
        r = D[col].values; med = np.median(r[idx], 1)
        raw = a + med + K * (r[pick] - med)
        flags.append(np.abs(raw) >= 90 - EPS); out.append(sat(raw))
    return out[0], out[1], flags[0], flags[1]


def metrics(o, t):
    r = o - t; r = r[np.isfinite(r)]                                     # angles [deg]
    return dict(core=core_fit(r)[0], full=float(np.sqrt(np.mean(r ** 2))), gt10=float(np.mean(np.abs(r) > 10)), n=int(len(r)))


if __name__ == "__main__":
    rows, leak, outs = [], {}, []
    for reg in ("barrel", "disc"):
        m, L, x, P = load_region(reg)
        n = len(m); ev = np.sort(m.event.unique()); half = m.event.isin(ev[::2]).values
        disc = np.full(n, reg == "disc")
        valid = ((m.linkClass == 2) & (m.tpCharge != 0) & (m.tpLocalCotAlpha > -900)).values
        clsT = valid & (m.hxOk == 1).values & (m.hxDist < 1.0).values
        tA, tB = deg(np.where(valid, m.tpLocalCotAlpha, 0.0)), deg(np.where(valid, m.tpLocalCotBeta, 0.0))
        surf = m[L].values.astype(int)
        grp = np.where(reg == "disc", "ID1-4", np.where(surf == 1, "IL1", "IL2-4"))
        H = P["hubsig"]; hA, hB = deg(H.cotA.values), deg(H.cotB.values); sA, sB = H.sigA_deg.values, H.sigB_deg.values
        kA = np.clip(np.floor((np.clip(hA, -45, 44.9) + 45) / 5), 0, 17).astype(np.int64)
        kB = np.clip(np.floor((np.clip(hB, -90, 89.9) + 90) / 10), 0, 17).astype(np.int64)
        old_keys = [surf * 10000 + kA * 100 + kB, surf * 10000 + 9900 + kB, surf * 10000 + 9999]
        tq = lambda s_: np.digitize(s_, np.nanquantile(s_, [1 / 3, 2 / 3]))
        ky = np.clip(m.sizeY.values, 1, 5).astype(np.int64)
        plus_keys = [old_keys[0] * 1000 + tq(sA) * 100 + tq(sB) * 10 + ky] + old_keys
        Z = np.c_[hA, hB, sA, sB, m.sizeX, m.sizeY, np.log(m.charge.clip(lower=1)), m.globalR, np.abs(m.globalZ), m.localX, m.localY]
        res = np.c_[tA - hA, tB - hB]                                   # donor residual in ANGLE [deg]
        dK = knn_draw(Z, surf, res, clsT, half, n)
        V = {"old": (donor_draw(old_keys, res, clsT, half, n), 1.0), "cells+": (donor_draw(plus_keys, res, clsT, half, n), 1.0),
             "knn": (dK, 1.0), "knn_l0.75": (dK, 0.75), "knn_l0.5": (dK, 0.5), "nodonor": (dK, 0.0)}
        oTA, oTB, fTA, fTB = respond_ang(tA, tB, disc)
        cpeX = x.tx_cpe.values * x.pitchX.values * 1e4; cpeY = x.ty_cpe.values * x.pitchY.values * 1e4
        F1 = np.c_[m.sizeX, m.sizeY, m["size"], m.charge, surf, m.globalR, np.abs(m.globalZ), m.localX, m.localY, m.zOutward]
        probe = np.c_[F1, hA, hB, sA, sB, cpeX, cpeY]
        y = (m.linkClass.values == 1).astype(int)
        leak[reg] = {"strong probe base": auc(probe, y, half)}
        out = pd.DataFrame({"row": m.row.values, "region": reg, "surface": np.where(reg == "barrel", "IL", "ID") + m[L].astype(str).values,
                            "clsT": clsT, "linkClass": m.linkClass.values, "trueCotA": np.where(valid, tocot(tA), np.nan),
                            "trueCotB": np.where(valid, tocot(tB), np.nan), "cnnCotA": tocot(hA), "cnnCotB": tocot(hB),
                            "emuCotA_T": tocot(oTA), "emuCotB_T": tocot(oTB), "satA_T": fTA, "satB_T": fTB,
                            "zOutward": m.zOutward.values, "sideZ": m.sideZ.values, "axZz": m.axZz.values})
        for name, (dr, lam) in V.items():
            pA = sat(hA + lam * np.nan_to_num(dr[:, 0])); pB = sat(hB + lam * np.nan_to_num(dr[:, 1]))
            cA_, cB_, fA, fB = respond_ang(pA, pB, disc)
            prodA, prodB = np.where(clsT, oTA, cA_), np.where(clsT, oTB, cB_)
            out[f"emuCotA_{name}"], out[f"emuCotB_{name}"] = tocot(prodA), tocot(prodB)
            out[f"CpathCotA_{name}"], out[f"CpathCotB_{name}"] = tocot(cA_), tocot(cB_)
            if name == "knn":
                out["pseudoAngA_knn"], out["pseudoAngB_knn"] = pA, pB
                out["satA_knn"], out["satB_knn"] = fA, fB
            for g in np.unique(grp):
                s = clsT & (grp == g)
                for ang, c_, t_ in (("alpha", cA_, tA), ("beta", cB_, tB)):
                    rows.append(dict(region=reg, group=g, variant=name, angle=ang, **metrics(c_[s], t_[s])))
            leak[reg][name] = auc(np.c_[probe, prodA, prodB], y, half)
            print(reg, name, "AUC", round(leak[reg][name], 4), "base", round(leak[reg]["strong probe base"], 4), flush=True)
        for g in np.unique(grp):
            s = clsT & (grp == g)
            for lab, cA_, cB_ in (("class T", oTA, oTB), ("CNN alone (hubsig)", hA, hB)):
                for ang, c_, t_ in (("alpha", cA_, tA), ("beta", cB_, tB)):
                    rows.append(dict(region=reg, group=g, variant=lab, angle=ang, **metrics(c_[s], t_[s])))
        outs.append(out)
    T = pd.DataFrame(rows); T.to_csv(os.path.join(R, "emu_ang_tradeoff.csv"), index=False)
    json.dump(leak, open(os.path.join(R, "emu_ang_leak.json"), "w"), indent=1)
    pd.concat(outs, ignore_index=True).to_parquet(os.path.join(V2, "preds", "emu_ang.parquet"))
    pd.set_option("display.width", 250)
    print(T.pivot_table(index="variant", columns=["group", "angle"], values=["full", "gt10"]).round(3).to_string())
    print(json.dumps(leak, indent=1))
