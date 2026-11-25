"""Window-cluster table for the tagger tier: a window definition from reconstruction-only quantities, its validation,
and the measured size per event.

  python window_table.py fit        -> out/window_reco_widths.json   (TTbar files 1, 2: no truth read)
  python window_table.py validate   -> out/window_reco_validation.json (TTbar 5, 7, 8 + H->tautau 2: truth used ONLY to
                                        measure the own-cluster efficiency; sizes need no truth)

Window (reconstruction only): for an OT track and an IT surface, the projected widths
    sigma_u^2 = s_u^2 * (J_u C J_u^T) + c_u^2,    sigma_v^2 = s_v^2 * (J_v C J_v^T) + c_v^2,
with C the OT track's stored 5 x 5 helix covariance (L1TTrack cov_*), J the numerical Jacobian of the extrapolated
position (u = r dphi, v = dz on the barrel, dr on the discs) at the surface, and (s, c) one scale and one constant per
surface and coordinate, fitted on data WITHOUT truth: the residuals of every cluster in a wide window around each OT
track minus those around the same track rotated by 0.05 rad in phi (background only) give the own-cluster residual
distribution; its 68 % half-width in six bins of the projected sigma fixes (s, c). The table keeps a cluster if it lies within
|u| < 4 sigma_u and |v| < 4 sigma_v of at least one OT track (prompt collection), on any of the 8 surfaces.
"""
from __future__ import annotations

import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import windowing as W  # noqa: E402

PAR = ["rInv", "phi", "tanL", "z0", "d0"]
COV = {(i, j): f"cov_{PAR[min(i, j)]}_{PAR[max(i, j)]}" for i in range(5) for j in range(5)}
COV_COLS = sorted(set(COV.values()))
TR = ["pt", "phi", "z0", "d0", "rInv", "tanL"] + COV_COLS
CL = ["globalR", "globalPhi", "globalZ", "surface"]
STEP = np.array([1e-5, 1e-4, 1e-4, 1e-3, 1e-4])
K = 4.0


def predict(p, s):
    """Extrapolated (u-coordinate, v-coordinate) at the surface reference: barrel (r phi at r_ref, z); disc (r phi, r)."""
    rinv, phi, tanl, z0, d0 = p
    if s < 10:
        r = np.full_like(rinv, W.BARREL_R[s])
        return r * C.phi_at_r(r, phi, d0, rinv), C.z_at_r(r, z0, tanl, rinv)
    zs = np.sign(tanl) * W.DISC_Z[s]
    r = C.r_at_z(zs, z0, tanl, rinv)
    return r * C.phi_at_r(r, phi, d0, rinv), r


def proj_var(tr, s):
    p0 = [tr["rInv"], tr["phi"], tr["tanL"], tr["z0"], tr["d0"]]
    u0, v0 = predict(p0, s)
    J = np.zeros((2, len(u0), 5))
    for k in range(5):
        p = [x.copy() for x in p0]
        p[k] = p[k] + STEP[k]
        u, v = predict(p, s)
        J[0, :, k] = (u - u0) / STEP[k]
        J[1, :, k] = (v - v0) / STEP[k]
    Cm = np.zeros((len(u0), 5, 5))
    for (i, j), c in COV.items():
        Cm[:, i, j] = tr[c]
    vu = np.einsum("ni,nij,nj->n", J[0], Cm, J[0])
    vv = np.einsum("ni,nij,nj->n", J[1], Cm, J[1])
    return np.nan_to_num(vu, nan=0.0), np.nan_to_num(vv, nan=0.0)


def width_fn_factory(tr, params, k_scale=1.0, wide=None):
    def fn(s):
        vu, vv = proj_var(tr, s)
        if wide is not None:                     # wide fitting window: 10 projected sigma + a fixed margin
            return np.sqrt(vu) * 10 + wide[0], np.sqrt(vv) * 10 + wide[1]
        P = params[C.SURF_NAME[s]]
        return (np.sqrt(P["s_u"] ** 2 * vu + P["c_u"] ** 2) * k_scale,
                np.sqrt(P["s_v"] ** 2 * vv + P["c_v"] ** 2) * k_scale)
    return fn


def events(sample, fnum, extra_cl=()):
    t = uproot.open(C.nano_path(sample, "AAAA", fnum))["Events"]
    br = ["L1TTrack_" + c for c in TR] + ["L1TSmartPixelsCluster_" + c for c in CL + list(extra_cl)]
    for A in t.iterate(br, step_size=10):
        for e in range(len(A)):
            tr = {c: ak.to_numpy(A["L1TTrack_" + c][e]).astype(np.float64) for c in TR}
            cl = {c: ak.to_numpy(A["L1TSmartPixelsCluster_" + c][e]) for c in CL + list(extra_cl)}
            yield tr, cl


ROT = 0.05          # rad: the rotated (background-only) copy of every track
NB = 6              # bins of projected sigma per surface


def core68(h, centers):
    """Half-width of the central interval holding 68 % of a (background-subtracted, symmetrised) histogram."""
    h = np.clip(h, 0, None)
    a = np.abs(centers)
    o = np.argsort(a)
    cum = np.cumsum(h[o])
    if cum[-1] <= 0:
        return np.nan
    return float(a[o][np.searchsorted(cum, 0.68 * cum[-1])])


def fit(files=(("ttbar", 1),), max_events=None):
    """Widths from data without truth: residuals of every cluster in a wide window around each OT track, minus the
    same for the track rotated by ROT in phi (no own cluster there: the combinatorial background), give the own-cluster
    residual distribution; its 68 % half-width in bins of the projected sigma fixes (s, c) per surface and coordinate."""
    wide = (0.15, 0.6)
    acc = {s: {"nom": [], "rot": []} for s in C.SURFACES}
    n = 0
    for sample, fnum in files:
        for tr, cl in events(sample, fnum):
            n += 1
            if max_events and n > max_events:
                break
            for kind, dphi in (("nom", 0.0), ("rot", ROT)):
                t2 = dict(tr)
                t2["phi"] = C.wrap(tr["phi"] + dphi)
                cand, _ = W.candidates(t2, cl, C.SURFACES, 1.0, 1.0, width_fn_factory(t2, None, wide=wide))
                for s in C.SURFACES:
                    m = cand["surf"] == s
                    vu, vv = proj_var({k: v[cand["ti"][m]] for k, v in t2.items()}, s)
                    acc[s][kind].append(np.column_stack([cand["u"][m], cand["v"][m], vu, vv]).astype(np.float32))
    P = {}
    for s in C.SURFACES:
        Rn, Rr = np.concatenate(acc[s]["nom"]), np.concatenate(acc[s]["rot"])
        Rn, Rr = Rn[np.isfinite(Rn).all(1)], Rr[np.isfinite(Rr).all(1)]
        res = {}
        for ci, (col, vcol, other, ovcol) in enumerate(((0, 2, 1, 3), (1, 3, 0, 2))):
            # coordinate of interest; the other coordinate cut loosely, at 5 projected sigma (enriches the own cluster)
            sel_n = np.abs(Rn[:, other]) < 5 * np.sqrt(Rn[:, ovcol])
            sel_r = np.abs(Rr[:, other]) < 5 * np.sqrt(Rr[:, ovcol])
            sig = np.sqrt(Rn[sel_n, vcol])
            edges = np.quantile(sig, np.linspace(0, 1, NB + 1))
            pts = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                bn = sel_n & (np.sqrt(Rn[:, vcol]) >= lo) & (np.sqrt(Rn[:, vcol]) < hi)
                br = sel_r & (np.sqrt(Rr[:, vcol]) >= lo) & (np.sqrt(Rr[:, vcol]) < hi)
                xmax = np.quantile(np.abs(Rn[bn, col]), 0.95)
                be = np.linspace(-xmax, xmax, 481)
                hn, _ = np.histogram(Rn[bn, col], be)
                hr, _ = np.histogram(Rr[br, col], be)
                w = core68(hn - hr, 0.5 * (be[1:] + be[:-1]))
                sig_yield = (hn.sum() - hr.sum()) / np.sqrt(hn.sum() + hr.sum())   # significance of the own peak
                pts.append((0.5 * (lo + hi), w, int(hn.sum() - hr.sum()), float(sig_yield)))
            pts = np.array(pts)
            # bins where the own peak is not significant above the rotated background (> 20 sigma) are not used
            ok = np.isfinite(pts[:, 1]) & (pts[:, 3] > 20)
            if ok.sum() < 2:                                   # too few significant bins (small samples): use all
                ok = np.isfinite(pts[:, 1]) & (pts[:, 3] > 0)
            # w^2 = s^2 sigma^2 + c^2: non-negative least squares on (sigma^2, 1), rows weighted by the significance
            from scipy.optimize import nnls
            wt = pts[ok, 3] / pts[ok, 3].max()
            A = np.column_stack([pts[ok, 0] ** 2, np.ones(ok.sum())]) * wt[:, None]
            coef, _ = nnls(A, pts[ok, 1] ** 2 * wt)
            key = "u" if ci == 0 else "v"
            res[f"s_{key}"], res[f"c_{key}"] = float(np.sqrt(coef[0])), float(np.sqrt(coef[1]))
            res[f"points_{key}"] = pts.tolist()
        res["pairs_nominal"], res["pairs_rotated"] = int(len(Rn)), int(len(Rr))
        P[C.SURF_NAME[s]] = res
        print(C.SURF_NAME[s], "s_u %.2f c_u %.0f um | s_v %.2f c_v %.0f um" % (res["s_u"], res["c_u"] * 1e4, res["s_v"],
                                                                             res["c_v"] * 1e4),
              "| u (sigma_proj, w, signif):", [(round(a * 1e4), round(b * 1e4), round(z)) for a, b, _, z in res["points_u"]],
              "| v:", [(round(a * 1e4), round(b * 1e4), round(z)) for a, b, _, z in res["points_v"]])
    json.dump({"files": files, "k": K, "rotation_rad": ROT, "wide_margin_cm": wide, "surfaces": P},
              open(os.path.join(C.OUT, "window_reco_widths.json"), "w"), indent=1)


def validate(files=(("ttbar", 5), ("ttbar", 7), ("ttbar", 8), ("htt", 2))):
    P = json.load(open(os.path.join(C.OUT, "window_reco_widths.json")))["surfaces"]
    S = {"reco": {}, "truthsized": {}}
    for key in S:
        S[key] = {"n_ev": 0, "union": 0, "pairs": 0, "own_den": np.zeros(8), "own_num": np.zeros(8),
                  "pairs_s": np.zeros(8), "cross_s": np.zeros(8), "union_s": np.zeros(8), "n_trk": 0}
    for sample, fnum in files:
        t = uproot.open(C.nano_path(sample, "AAAA", fnum))["Events"]
        A = t.arrays(["L1TTrack_tpIdx", "L1TSmartPixelsCluster_tpIdx"])          # TRUTH: own-cluster check only
        for e, (tr, cl) in enumerate(events(sample, fnum)):
            ttp = ak.to_numpy(A.L1TTrack_tpIdx[e])
            ctp = ak.to_numpy(A.L1TSmartPixelsCluster_tpIdx[e])
            for key, fn in (("reco", width_fn_factory(tr, P)), ("truthsized", None)):
                cand, crosses = W.candidates(tr, cl, C.SURFACES, K, K, fn)
                X = S[key]
                X["n_ev"] += 1
                X["n_trk"] += len(tr["pt"])
                X["pairs"] += len(cand["ti"])
                u = np.zeros(len(cl["surface"]), bool)
                u[cand["ci"]] = True
                X["union"] += int(u.sum())
                for si, s in enumerate(C.SURFACES):
                    m = cand["surf"] == s
                    X["pairs_s"][si] += m.sum()
                    X["cross_s"][si] += crosses[:, si].sum()
                    X["union_s"][si] += (u & (cl["surface"] == s)).sum()
                    has = (ttp >= 0) & np.isin(ttp, ctp[(cl["surface"] == s) & (ctp >= 0)])
                    own = np.zeros(len(ttp), bool)
                    hit = m & (ctp[cand["ci"]] == ttp[cand["ti"]]) & (ttp[cand["ti"]] >= 0)
                    own[cand["ti"][hit]] = True
                    X["own_den"][si] += (has & crosses[:, si]).sum()
                    X["own_num"][si] += (own & has & crosses[:, si]).sum()
    out = {}
    for key, X in S.items():
        out[key] = {"events": X["n_ev"], "union_clusters_per_event": X["union"] / X["n_ev"],
                    "pairs_per_event": X["pairs"] / X["n_ev"], "tracks_per_event": X["n_trk"] / X["n_ev"],
                    "per_surface": {C.SURF_NAME[s]: {"clusters_per_window": X["pairs_s"][i] / max(X["cross_s"][i], 1),
                                                     "union_per_event": X["union_s"][i] / X["n_ev"],
                                                     "own_cluster_efficiency": X["own_num"][i] / max(X["own_den"][i], 1)}
                                    for i, s in enumerate(C.SURFACES)}}
    json.dump(out, open(os.path.join(C.OUT, "window_reco_validation.json"), "w"), indent=1)
    for key, o in out.items():
        print(key, "union/event %.0f pairs/event %.0f" % (o["union_clusters_per_event"], o["pairs_per_event"]))
        for n, v in o["per_surface"].items():
            print("   %s per window %.2f union %.0f own eff %.4f" % (n, v["clusters_per_window"], v["union_per_event"],
                                                                   v["own_cluster_efficiency"]))


if __name__ == "__main__":
    {"fit": fit, "validate": validate}[sys.argv[1]]()
