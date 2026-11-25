"""SmartPixels-output emulator ("uniform hybrid with an empirical residual library") for every test cluster, barrel + ID1-4.

TARGET: the user's reference "MLP Full" residual histograms (digitised by v2_digitise_target.py) INFLATED x1.5 in the
residual variable (bin edges x1.5). MAPPING: the Conv1D_Full-2bit evaluation dump supplies the angle dependence and the
joint (d_alpha, d_beta, d_x, d_y) structure per cell of the true angles.

!!! Dump units: the dump stores NORMALISED labels; physical = scale_factor x value, with scale_factor = x 123.368 um,
y 30.935 um, cotA 6.5289, cotB 1.88274 (smart-pixels-ml/summary-plots/read-all-models-2s.ipynb rescale()). Verified: only
the rescaled dump reproduces the reference image (e.g. frac|R|>10 deg 0.066 vs 0.069, R_y full RMS 2.44 vs 2.44 um).
Dump residual columns are (true - pred) (verified exactly); here r = pred - true.
Frame: PixelAV -> CMS = pure swap for the angles (cotAlpha_cms = cotB_pix, cotBeta_cms = cotA_pix), positions swap AND
negate (x_cms = -y_pix, y_cms = -x_pix). Image panels map: CMS alpha <- R_beta, CMS beta <- R_alpha, CMS x <- -R_y,
CMS y <- -R_x. Angles are handled in DEGREES of atan(cot); positions in um.

Per cluster:
 1. pseudo-truth, ANGLES. Class T (TP-linked, charged, helix within 1 cm): tpLocalCot*. Class C (everything else:
    unlinked, neutral/invalid TP, helix > 1 cm): the pos-hubsig CNN estimate + a JOINT (alpha, beta) residual (truth - CNN)
    of ONE donor = a class-T cluster from the OTHER event half in the cell (surface, CNN alpha 5-deg bin, CNN beta 10-deg
    bin); fallbacks (surface, beta bin) -> (surface) if < 20 donors.
    pseudo-truth, POSITIONS: the Phase-2 CPE position for EVERY cluster (no usable position truth: the helix crossing is
    good to ~5 um only for hxDist < 10 um, 5% of linked clusters; PSimHits exist only for signal, ~2%). Validation of x/y
    uses the PSimHit (tx_sh/ty_sh) on signal clusters. Positions are in um relative to the cluster bounding-box centre.
 2. SmartPixels response: ONE dump row drawn at random among the 32 nearest dump rows to the pseudo-true (alpha, beta)
    [deg] (continuous conditioning; a 10x12 quantile grid was too coarse: the dump is flat in cot, so |beta| < 49 deg was
    one cell); its (r_alpha, r_beta, r_x, r_y) each mapped by a monotone map Q_v pinned at the target's bin edges
    (F_target^-1 o F_dump at the edges, linear in between, fitted on the integrated dump), then out = pseudo + Q(r).
    Angles are wrapped into (-90, 90] (atan(cot) is 180-periodic for a line).
 Outside the dump coverage (CMS alpha -63.8..54.6 deg, |beta| <= 81.8 deg): nearest dump rows, residual kept in DEGREES
 (policy E1, default); alternative E2 keeps the residual in COT (shrinks in degrees ~1/(1+cot^2)) -> columns *_E2.
 Closure: emu*_Cpath = the class-C route applied to every cluster (validates class C on linked truth).
 Comparisons: 'lin' = plain 1.5 x dump residual (no quantile correction); 'bs' = cell median (x1) + 1.5 x (r - median), no quantile correction;
 'pitch' = x/y residuals additionally scaled by the Phase-2/SP pitch ratio (x 25/12.5, y 100/50 = x2).
Output: V2/preds/emu_<cnn tag>.parquet (row, class flags, pseudo-truth, outputs, variants) + V2/emu_qmaps.npz.
usage: v2_emulate.py [barrel_tag disc_tag]   (default barrel_pos_hubsig disc_pos_hubsig)
"""
import os, sys, numpy as np, pandas as pd
from v2_common import V2, HERE, D_ALL, deg

A = os.path.join(V2, "arrays"); ET = os.path.join(HERE, "emu_target")
SPDUMP = os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet")
SF = {"x": 123.36842467213701, "y": 30.935225317219164, "cotA": 6.528905408493022, "cotB": 1.8827422609846889}
K = 1.5
BTAG, DTAG = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("barrel_pos_hubsig", "disc_pos_hubsig")
rng = np.random.default_rng(11)
wrap = lambda d: (d + 90.0) % 180.0 - 90.0


def load_dump():
    d = pd.read_parquet(SPDUMP)
    tA = SF["cotB"] * d.cotBtrue.values; pA = SF["cotB"] * d.cotB.values
    tB = SF["cotA"] * d.cotAtrue.values; pB = SF["cotA"] * d.cotA.values
    D = pd.DataFrame({"tA": deg(tA), "tB": deg(tB), "tA_cot": tA, "tB_cot": tB,
                      "rA": deg(pA) - deg(tA), "rB": deg(pB) - deg(tB), "rA_cot": pA - tA, "rB_cot": pB - tB,
                      "rX": -SF["y"] * (d.y.values - d.ytrue.values), "rY": -SF["x"] * (d.x.values - d.xtrue.values)})
    return D


def target_hist():
    T = pd.read_csv(os.path.join(ET, "mlp_full_digitised.csv"))
    out = {}
    for v, panel, sgn in (("A", "R_beta_deg", 1), ("B", "R_alpha_deg", 1), ("X", "R_y_um", -1), ("Y", "R_x_um", -1)):
        t = T[T.panel == panel]
        e = np.r_[t.lo.values, t.hi.values[-1]]; c = t["count"].fillna(0).clip(lower=0).values
        if sgn < 0:
            e, c = -e[::-1], c[::-1]
        out[v] = (e, c)
    return out


def qmap(r, e, c, k=K):
    """monotone piecewise-linear map pinned ONLY at the target bin edges: knot j maps the dump quantile at the target's
    cumulative fraction P_j onto the edge k * e_j. Between knots the dump's own shape is kept (the image does not resolve
    structure finer than its bins); outermost knots = the dump extremes -> the target range ends."""
    cdf = np.r_[0, np.cumsum(c)] / c.sum()
    keep = np.r_[True, np.diff(cdf) > 0]                                   # drop empty-bin duplicate knots
    P, E = cdf[keep], (e * k)[keep]
    qd = np.quantile(r, np.clip(P, 0, 1))
    qd[0], qd[-1] = r.min(), r.max()
    return qd, E


if __name__ == "__main__":
    D = load_dump(); TG = target_hist()
    QM = {v: qmap(D[f"r{v}"].values, *TG[v]) for v in "ABXY"}
    Qf = {v: (lambda r, v=v: np.interp(r, QM[v][0], QM[v][1])) for v in "ABXY"}
    np.savez(os.path.join(V2, "emu_qmaps_bsrun.npz"), **{f"{v}_{k}": QM[v][i] for v in "ABXY" for i, k in enumerate(("dump", "target"))})
    # conditional draw: one of the KNN nearest dump rows in (true alpha, true beta) [deg] of the pseudo-truth
    from scipy.spatial import cKDTree
    tree = cKDTree(np.c_[D.tA.values, D.tB.values]); KNN = 32
    def dump_rows(a_, b_):
        dist, idx = tree.query(np.c_[a_, b_], k=KNN, workers=4)
        return idx[np.arange(len(a_)), rng.integers(0, KNN, len(a_))], idx, dist
    COV = (D.tA.min(), D.tA.max(), D.tB.min(), D.tB.max())
    print("dump coverage CMS deg: alpha [%.1f, %.1f], beta [%.1f, %.1f]" % COV, "KNN", KNN)
    extra = pd.read_parquet(os.path.join(D_ALL, "meta.parquet"), columns=["row", "tpEta", "pitchX", "pitchY", "tx_cpe", "ty_cpe", "tx_sh", "ty_sh"],
                            filters=[("split", "==", 2)]).set_index("row")
    outs = []
    for reg, tag in (("barrel", BTAG), ("disc", DTAG)):
        m = pd.read_parquet(os.path.join(A, f"{reg}_test_meta.parquet"))
        m = m.join(extra, on="row")
        P = pd.read_parquet(os.path.join(V2, "preds", f"{tag}.parquet")).set_index("row").reindex(m.row.values)
        L = "layer" if reg == "barrel" else "disk"
        n = len(m); ev = np.sort(m.event.unique()); half = m.event.isin(ev[::2]).values
        valid = ((m.linkClass == 2) & (m.tpCharge != 0) & (m.tpLocalCotAlpha > -900)).values
        clsT = valid & (m.hxOk == 1).values & (m.hxDist < 1.0).values
        shT = ((m.shN > 0) & (m.domSimHasTp == 1)).values & np.isfinite(m.tx_sh.values) & (np.abs(m.tx_sh.values) < 100)
        um = lambda t, p: t * p * 1e4                                # pixel units -> um
        cA, cB = deg(P.cotA.values), deg(P.cotB.values)
        cX, cY = um(m.tx_cpe.values, m.pitchX.values), um(m.ty_cpe.values, m.pitchY.values)      # CPE = position pseudo-truth
        tA, tB = deg(np.where(valid, m.tpLocalCotAlpha, 0.0)), deg(np.where(valid, m.tpLocalCotBeta, 0.0))
        tX, tY = um(m.tx_sh.values, m.pitchX.values), um(m.ty_sh.values, m.pitchY.values)          # PSimHit (validation only)
        # ---- class-C pseudo-truth (angles): joint donor residual
        dres = np.c_[tA - cA, tB - cB]
        kA = np.clip(np.floor((np.clip(cA, -45, 44.9) + 45) / 5), 0, 17).astype(int)
        kB = np.clip(np.floor((np.clip(cB, -90, 89.9) + 90) / 10), 0, 17).astype(int)
        sfc = m[L].values.astype(int)
        keys = [sfc * 10000 + kA * 100 + kB, sfc * 10000 + 9900 + kB, sfc * 10000 + 9999]
        ok_d = clsT & np.isfinite(dres).all(1)
        draw = np.full((n, 2), np.nan); level = np.full(n, -1)
        for hf in (True, False):
            tgt = np.where(half == hf)[0]
            don = ok_d & (half != hf)
            left = tgt
            for li, key in enumerate(keys):
                if not len(left):
                    break
                grp = pd.Series(np.where(don)[0]).groupby(key[don]).apply(np.asarray).to_dict()
                kk = key[left]; still = []
                for k in np.unique(kk):
                    ii = left[kk == k]; pool = grp.get(k)
                    if pool is None or len(pool) < 20:
                        still.append(ii); continue
                    draw[ii] = dres[rng.choice(pool, len(ii))]; level[ii] = li
                left = np.concatenate(still) if still else np.array([], int)
        psA = np.where(clsT, tA, wrap(cA + draw[:, 0])); psB = np.where(clsT, tB, wrap(cB + draw[:, 1]))
        psX, psY = cX, cY
        # ---- SmartPixels response from the dump cell of the pseudo-truth
        inA = (psA >= COV[0]) & (psA <= COV[1]); inB = (psB >= COV[2]) & (psB <= COV[3])
        rowD, nbr, ndist = dump_rows(psA, psB)
        R = {v: D[f"r{v}"].values[rowD] for v in "ABXY"}
        out = pd.DataFrame({"row": m.row.values, "region": reg, "surface": np.where(reg == "barrel", "IL", "ID") + m[L].astype(str).values,
                            "clsT": clsT, "shT": shT, "linkClass": m.linkClass.values, "donor_level": level,
                            "inCovA": inA, "inCovB": inB, "dumpRow": rowD, "knnMaxDistDeg": ndist[:, -1],
                            "trueA": np.where(valid, tA, np.nan), "trueB": np.where(valid, tB, np.nan),
                            "trueX": np.where(shT, tX, np.nan), "trueY": np.where(shT, tY, np.nan),
                            "cnnA": cA, "cnnB": cB, "cpeX": cX, "cpeY": cY, "pseudoA": psA, "pseudoB": psB, "pseudoX": psX, "pseudoY": psY,
                            "tpEta": m.tpEta.values, "tpPt": m.tpPt.values, "event": m.event.values, "half": half})
        for v, ps in (("A", psA), ("B", psB), ("X", psX), ("Y", psY)):
            q = Qf[v](R[v])
            f = wrap if v in "AB" else (lambda z: z)
            out[f"emu{v}"] = f(ps + q)                                           # default: quantile-mapped, E1
            out[f"emu{v}_lin"] = f(ps + K * R[v])                                # plain 1.5 x dump
            med = np.median(D[f"r{v}"].values[nbr], axis=1)
            out[f"emu{v}_bs"] = f(ps + med + K * (R[v] - med))                   # cell bias (x1) + 1.5 x spread, no Q
            if v in "XY":
                out[f"emu{v}_pitch"] = ps + 2.0 * q                             # pitch-ratio mapping (x2 on top of the target)
        # CLOSURE: the class-C route for EVERY cluster (donor residuals from the other event half, so a linked cluster never
        # draws itself) -> validates class C against truth on linked clusters
        pcA, pcB = wrap(cA + draw[:, 0]), wrap(cB + draw[:, 1]); pcX, pcY = cX, cY
        rowC, nbrC, _ = dump_rows(pcA, pcB)
        for v, ps in (("A", pcA), ("B", pcB), ("X", pcX), ("Y", pcY)):
            q = Qf[v](D[f"r{v}"].values[rowC])
            out[f"emu{v}_Cpath"] = wrap(ps + q) if v in "AB" else ps + q
            rC = D[f"r{v}"].values[rowC]; medC = np.median(D[f"r{v}"].values[nbrC], axis=1)
            zC = ps + medC + K * (rC - medC)                                   # USER CHOICE: bias kept + 1.5 x spread
            out[f"emu{v}_Cpath_bs"] = wrap(zC) if v in "AB" else zC
        # E2: out-of-coverage residuals kept in COT instead of degrees (angles only)
        for v, ps, cov in (("A", psA, inA), ("B", psB, inB)):
            tcot = np.tan(np.radians(np.clip(ps, -89.99, 89.99)))
            e2 = deg(tcot + K * D[f"r{v}_cot"].values[rowD])                     # E2: 1.5 x the dump COT residual
            out[f"emu{v}_E2"] = np.where(cov, out[f"emu{v}"], e2)
        outs.append(out)
        print(reg, "classes: T(angles) %.3f, PSimHit (signal, x/y validation) %.3f, C %.3f | unlinked %.3f | donor level frac %s | out-of-coverage A %.3f B %.3f"
              % (clsT.mean(), shT.mean(), 1 - clsT.mean(), (m.linkClass == 1).mean(),
                 np.round(np.bincount(level[~clsT] + 1, minlength=4)[1:] / max((~clsT).sum(), 1), 4), 1 - inA.mean(), 1 - inB.mean()), flush=True)
    O = pd.concat(outs, ignore_index=True)
    O.to_parquet(os.path.join(V2, "preds", f"emu_bs_{BTAG}.parquet"))
    print("wrote", len(O))
