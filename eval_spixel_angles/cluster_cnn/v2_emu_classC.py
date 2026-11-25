"""Approved-settings emulator (bias kept + 1.5 x spread; nearest dump rows outside coverage; x/y = CPE as-is) with
 (1) the DISC effective-incidence mapping and (2) tightened class-C pseudo-truth variants, each with its leak-test AUC.

(1) DISCS (PROVISIONAL): the dump is a barrel SmartPixels sensor with a Lorentz drift in CMS alpha; discs have E || B, so no
    drift. The charge geometry along the bending axis depends on the drift-corrected slope s = cotAlpha - c, where
    c = -0.312 (CMS frame) is the PixelAV Lorentz offset measured from the rescaled dump: the coverage ("contained")
    midpoint of cotAlpha = -0.3117, and the symmetry centre of the cot-resolution profile = -0.32 (its maximum = no charge
    sharing = zero projected length). Cross-checks: part.93 width minimum 0.325 (PixelAV frame, sign-swapped convention);
    the old "-0.15/-0.166" of the convention audit x 1.883 (the units fix) = -0.28..-0.31. A disc cluster with cotAlpha_d
    has s = cotAlpha_d, so it is emulated with the dump at cotAlpha_eq = cotAlpha_d + c (beta unchanged); the alpha
    response is applied in COT (the residual is a property of the charge geometry, and alpha_eq != alpha_d), beta in degrees.
(2) CLASS C (non-truth clusters): pseudo-truth = base + lambda * donor, donor = (truth - base) of a class-T cluster of the
    OTHER event half. Variants:
      old     : base = pos-hubsig CNN; donor cell (surface, CNN alpha 5 deg, CNN beta 10 deg) [the current default]
      cells+  : + hubsig sigma_alpha/sigma_beta terciles + sizeY bin (1,2,3,4,5+) (fallbacks to 'old' key, then coarser)
      knn     : one of the 10 nearest class-T donors per surface in standardised (CNN alpha, beta, sigma_alpha, sigma_beta,
                sizeX, sizeY, log charge, global r, |z|, localX, localY)
      ens_knn : knn with base = the mean (in degrees) of the pos-hubsig, pos-huber and pos-gnll CNNs (better pseudo-truth)
      ens_knn_l{0.5,0.75}, ens_nodonor (lambda = 0; REFERENCE only: narrowest but has a tell)
Per variant: class-C closure on class-T clusters (the C route applied to linked truth) -> core / full RMS / >10 deg per
IL2-4, IL1, ID1-4; and the production output (T truth route + C variant) -> leak AUC (strong probe).
Outputs: V2/preds/emu_cc.parquet, results/emu_classC_tradeoff.csv, results/emu_classC_leak.json.
"""
import os, json, numpy as np, pandas as pd
from scipy.spatial import cKDTree
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from v2_common import V2, HERE, D_ALL, deg, core_fit
from v2_emulate import load_dump

A = os.path.join(V2, "arrays"); R = os.path.join(HERE, "results")
K = 1.5; C_LOR = -0.312; KNN_D = 32
rng = np.random.default_rng(21)
wrap = lambda d: (d + 90.0) % 180.0 - 90.0
D = load_dump()
TREE = cKDTree(np.c_[D.tA.values, D.tB.values])


def respond(psA, psB, disc):
    """bias kept + 1.5 x spread response from the 32 nearest dump rows; discs: alpha queried at the barrel-equivalent
    incidence and applied in cot. Returns (outA, outB, queryA) in degrees."""
    cotd = np.tan(np.radians(np.clip(psA, -89.99, 89.99)))
    qA = np.where(disc, deg(cotd + C_LOR), psA)
    _, idx = TREE.query(np.c_[qA, psB], k=KNN_D, workers=4)
    pick = idx[np.arange(len(psA)), rng.integers(0, KNN_D, len(psA))]
    out = {}
    for v, ps in (("B", psB),):
        r = D[f"r{v}"].values; med = np.median(r[idx], 1)
        out[v] = wrap(ps + med + K * (r[pick] - med))
    r = D.rA.values; med = np.median(r[idx], 1)
    barA = wrap(psA + med + K * (r[pick] - med))
    rc = D.rA_cot.values; medc = np.median(rc[idx], 1)
    discA = deg(cotd + medc + K * (rc[pick] - medc))
    out["A"] = np.where(disc, discA, barA)
    return out["A"], out["B"], qA


def load_region(reg):
    m = pd.read_parquet(os.path.join(A, f"{reg}_test_meta.parquet"))
    L = "layer" if reg == "barrel" else "disk"
    x = pd.read_parquet(os.path.join(D_ALL, "meta.parquet"), columns=["row", "tx_cpe", "ty_cpe", "pitchX", "pitchY"],
                        filters=[("split", "==", 2)]).set_index("row").loc[m.row.values]
    P = {t: pd.read_parquet(os.path.join(V2, "preds", f"{reg}_pos_{t}.parquet")).set_index("row").reindex(m.row.values)
         for t in ("hubsig", "huber", "gnll")}
    return m, L, x, P


def donor_draw(keys_list, base_res, clsT, half, n):
    """hierarchical cell draw (first key with >= 20 donors of the other half)"""
    draw = np.full((n, 2), np.nan)
    for hf in (True, False):
        don = clsT & (half != hf) & np.isfinite(base_res).all(1); left = np.where(half == hf)[0]
        for key in keys_list:
            if not len(left):
                break
            grp = pd.Series(np.where(don)[0]).groupby(key[don]).apply(np.asarray).to_dict()
            kk = key[left]; still = []
            for k in np.unique(kk):
                ii = left[kk == k]; pool = grp.get(k)
                if pool is None or len(pool) < 20:
                    still.append(ii); continue
                draw[ii] = base_res[rng.choice(pool, len(ii))]
            left = np.concatenate(still) if still else np.array([], int)
    return draw


def knn_draw(Z, surf, base_res, clsT, half, n, k=10):
    draw = np.full((n, 2), np.nan)
    for s in np.unique(surf):
        for hf in (True, False):
            don = np.where(clsT & (half != hf) & (surf == s) & np.isfinite(base_res).all(1))[0]
            tg = np.where((half == hf) & (surf == s))[0]
            if len(don) < k or not len(tg):
                continue
            mu, sd = Z[don].mean(0), Z[don].std(0); sd[sd == 0] = 1
            _, idx = cKDTree((Z[don] - mu) / sd).query((Z[tg] - mu) / sd, k=k, workers=4)
            draw[tg] = base_res[don[idx[np.arange(len(tg)), rng.integers(0, k, len(tg))]]]
    return draw


def metrics(r):
    r = r[np.isfinite(r)]
    return dict(core=core_fit(r)[0], full=float(np.sqrt(np.mean(r ** 2))), gt10=float(np.mean(np.abs(r) > 10)), n=int(len(r)))


def auc(X, y, half):
    tr = np.where(half)[0]; tr = rng.choice(tr, min(len(tr), 1_000_000), replace=False)
    clf = HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=31, learning_rate=0.1, random_state=1).fit(X[tr], y[tr])
    return float(roc_auc_score(y[~half], clf.predict_proba(X[~half])[:, 1]))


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
        eA = np.mean([deg(P[t].cotA.values) for t in P], 0); eB = np.mean([deg(P[t].cotB.values) for t in P], 0)
        # donors
        kA = np.clip(np.floor((np.clip(hA, -45, 44.9) + 45) / 5), 0, 17).astype(np.int64)
        kB = np.clip(np.floor((np.clip(hB, -90, 89.9) + 90) / 10), 0, 17).astype(np.int64)
        old_keys = [surf * 10000 + kA * 100 + kB, surf * 10000 + 9900 + kB, surf * 10000 + 9999]
        tq = lambda s_: np.digitize(s_, np.nanquantile(s_, [1 / 3, 2 / 3]))
        ky = np.clip(m.sizeY.values, 1, 5).astype(np.int64)
        plus_keys = [old_keys[0] * 1000 + tq(sA) * 100 + tq(sB) * 10 + ky] + old_keys
        Z = np.c_[hA, hB, sA, sB, m.sizeX, m.sizeY, np.log(m.charge.clip(lower=1)), m.globalR, np.abs(m.globalZ), m.localX, m.localY]
        resH = np.c_[tA - hA, tB - hB]; resE = np.c_[tA - eA, tB - eB]
        V = {"old": (hA, hB, donor_draw(old_keys, resH, clsT, half, n), 1.0),
             "cells+": (hA, hB, donor_draw(plus_keys, resH, clsT, half, n), 1.0),
             "knn": (hA, hB, knn_draw(Z, surf, resH, clsT, half, n), 1.0)}
        dE = knn_draw(np.c_[eA, eB, Z[:, 2:]], surf, resE, clsT, half, n)
        V["ens_knn"] = (eA, eB, dE, 1.0); V["ens_knn_l0.75"] = (eA, eB, dE, 0.75); V["ens_knn_l0.5"] = (eA, eB, dE, 0.5)
        V["ens_nodonor"] = (eA, eB, dE, 0.0)
        # class T truth route (common to all variants)
        oTA, oTB, qT = respond(tA, tB, disc)
        # leak probe base
        cpeX = x.tx_cpe.values * x.pitchX.values * 1e4; cpeY = x.ty_cpe.values * x.pitchY.values * 1e4
        F1 = np.c_[m.sizeX, m.sizeY, m["size"], m.charge, surf, m.globalR, np.abs(m.globalZ), m.localX, m.localY, m.zOutward]
        probe = np.c_[F1, hA, hB, sA, sB, cpeX, cpeY]
        y = (m.linkClass.values == 1).astype(int)
        leak[reg] = {"strong probe base": auc(probe, y, half)}
        out = pd.DataFrame({"row": m.row.values, "region": reg, "surface": np.where(reg == "barrel", "IL", "ID") + m[L].astype(str).values,
                            "clsT": clsT, "linkClass": m.linkClass.values, "trueA": np.where(valid, tA, np.nan),
                            "trueB": np.where(valid, tB, np.nan), "queryA_T": qT, "emuA_T": oTA, "emuB_T": oTB})
        for name, (bA, bB, dr, lam) in V.items():
            pA = wrap(bA + lam * np.nan_to_num(dr[:, 0])); pB = wrap(bB + lam * np.nan_to_num(dr[:, 1]))
            cA_, cB_, _ = respond(pA, pB, disc)                          # C route for EVERY cluster (closure on class T)
            prodA, prodB = np.where(clsT, oTA, cA_), np.where(clsT, oTB, cB_)
            out[f"emuA_{name}"], out[f"emuB_{name}"] = prodA, prodB
            out[f"CpathA_{name}"], out[f"CpathB_{name}"] = cA_, cB_
            for g in np.unique(grp):
                s = clsT & (grp == g)
                for ang, c_, t_ in (("alpha", cA_, tA), ("beta", cB_, tB)):
                    rows.append(dict(region=reg, group=g, variant=name, angle=ang, **metrics(wrap(c_[s] - t_[s]))))
            leak[reg][name] = auc(np.c_[probe, prodA, prodB], y, half)
            print(reg, name, "AUC", round(leak[reg][name], 4), "vs base", round(leak[reg]["strong probe base"], 4), flush=True)
        # class T reference rows
        for g in np.unique(grp):
            s = clsT & (grp == g)
            for ang, c_, t_ in (("alpha", oTA, tA), ("beta", oTB, tB)):
                rows.append(dict(region=reg, group=g, variant="class T", angle=ang, **metrics(wrap(c_[s] - t_[s]))))
            for ang, c_, t_ in (("alpha", hA, tA), ("beta", hB, tB)):
                rows.append(dict(region=reg, group=g, variant="CNN alone (hubsig)", angle=ang, **metrics(wrap(c_[s] - t_[s]))))
            for ang, c_, t_ in (("alpha", eA, tA), ("beta", eB, tB)):
                rows.append(dict(region=reg, group=g, variant="CNN ensemble alone", angle=ang, **metrics(wrap(c_[s] - t_[s]))))
        # disc mapping effect: class T without the mapping (for comparison)
        if reg == "disc":
            nA, nB, _ = respond(tA, tB, np.zeros(n, bool))
            out["emuA_T_nomap"], out["emuB_T_nomap"] = nA, nB
            s = clsT
            for ang, c_, t_ in (("alpha", nA, tA), ("beta", nB, tB)):
                rows.append(dict(region=reg, group="ID1-4", variant="class T, NO disc mapping", angle=ang, **metrics(wrap(c_[s] - t_[s]))))
        outs.append(out)
    T = pd.DataFrame(rows); T.to_csv(os.path.join(R, "emu_classC_tradeoff.csv"), index=False)
    json.dump(leak, open(os.path.join(R, "emu_classC_leak.json"), "w"), indent=1)
    pd.concat(outs, ignore_index=True).to_parquet(os.path.join(V2, "preds", "emu_cc.parquet"))
    pd.set_option("display.width", 250)
    print(T.pivot_table(index=["variant"], columns=["group", "angle"], values=["full", "gt10"]).round(3).to_string())
    print(T.pivot_table(index=["variant"], columns=["group", "angle"], values="core").round(2).to_string())
    print(json.dumps(leak, indent=1))
