"""Search-window calibration: residuals of truth-matched (OT track, cluster) pairs to the OT-only extrapolation.

Truth (cluster tpIdx == track tpIdx) is used ONLY to size the windows; no model reads it. Fitted on TTbar files 1-2
(training files of fold 0... every fold trains on part of them; windows are a fixed preprocessing choice, stated in
the README). Output: out/windows.json with, per surface and pT bin, quantiles of |u| (r dphi) and |v| (dz on the
barrel, dr on the discs), and of the direction residuals.
"""
import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

CL = ["globalR", "globalPhi", "globalZ", "surface", "tpIdx", "globalClusterPhi", "globalClusterCotTheta",
      "sigGlobalClusterPhi", "sigGlobalClusterCotTheta"]
TR = ["pt", "phi", "z0", "d0", "rInv", "tanL", "tpIdx"]
PT_EDGES = [2, 3, 5, 10, 20, 1e9]


def pairs_for_file(fn, step=10):
    t = uproot.open(fn)["Events"]
    br = ["L1TSmartPixelsCluster_" + c for c in CL] + ["L1TTrack_" + c for c in TR]
    out = []
    for A in t.iterate(br, step_size=step):
        for e in range(len(A)):
            c = {k: ak.to_numpy(A["L1TSmartPixelsCluster_" + k][e]) for k in CL}
            tr = {k: ak.to_numpy(A["L1TTrack_" + k][e]) for k in TR}
            order = np.argsort(c["tpIdx"], kind="stable")
            ctp = c["tpIdx"][order]
            ok = np.where(tr["tpIdx"] >= 0)[0]
            lo = np.searchsorted(ctp, tr["tpIdx"][ok])
            hi = np.searchsorted(ctp, tr["tpIdx"][ok] + 1)
            n = hi - lo
            ti = np.repeat(ok, n)
            ci = order[np.concatenate([np.arange(a, b) for a, b in zip(lo, hi)])] if n.sum() else np.zeros(0, int)
            if len(ci) == 0:
                continue
            r, ph, z, s = c["globalR"][ci], c["globalPhi"][ci], c["globalZ"][ci], c["surface"][ci]
            pt, phi0, z0, d0, rinv, tanl = (tr[k][ti] for k in ["pt", "phi", "z0", "d0", "rInv", "tanL"])
            barrel = s < 10
            u = r * C.wrap(ph - C.phi_at_r(r, phi0, d0, rinv))
            v = np.where(barrel, z - C.z_at_r(r, z0, tanl, rinv), r - C.r_at_z(z, z0, tanl, rinv))
            dphid = C.wrap(c["globalClusterPhi"][ci] - C.dir_phi_at_r(r, phi0, rinv))
            dcot = c["globalClusterCotTheta"][ci] - tanl
            out.append(np.column_stack([s, pt, u, v, dphid, dcot, c["sigGlobalClusterPhi"][ci],
                                        c["sigGlobalClusterCotTheta"][ci]]))
    return np.concatenate(out)


def main():
    P = np.concatenate([pairs_for_file(C.nano_path("ttbar", "AAAA", f)) for f in (1, 2)])
    res = {"pt_edges": PT_EDGES, "n_pairs": int(len(P)), "surfaces": {}}
    qs = [0.68, 0.95, 0.99, 0.995]
    for s in C.SURFACES:
        m = P[:, 0] == s
        rows = []
        for lo, hi in zip(PT_EDGES[:-1], PT_EDGES[1:]):
            mm = m & (P[:, 1] >= lo) & (P[:, 1] < hi)
            x = P[mm]
            fin = np.isfinite(x[:, 3])
            rows.append({"pt_lo": lo, "pt_hi": hi, "n": int(mm.sum()), "frac_v_finite": float(fin.mean()) if mm.sum() else None,
                         "abs_u_q": np.quantile(np.abs(x[:, 2]), qs).tolist() if mm.sum() > 20 else None,
                         "abs_v_q": np.quantile(np.abs(x[fin, 3]), qs).tolist() if fin.sum() > 20 else None,
                         "abs_dphidir_q": np.quantile(np.abs(x[:, 4]), qs).tolist() if mm.sum() > 20 else None,
                         "abs_dcot_q": np.quantile(np.abs(x[:, 5]), qs).tolist() if mm.sum() > 20 else None,
                         "median_sig_phidir": float(np.median(x[:, 6])) if mm.sum() else None,
                         "median_sig_cot": float(np.median(x[:, 7])) if mm.sum() else None})
        res["surfaces"][C.SURF_NAME[s]] = rows
    os.makedirs(C.OUT, exist_ok=True)
    with open(os.path.join(C.OUT, "windows.json"), "w") as f:
        json.dump(res, f, indent=1)
    for s, rows in res["surfaces"].items():
        for r in rows:
            if r["abs_u_q"] is None:
                continue
            print(s, f"pt {r['pt_lo']}-{r['pt_hi']:.0f} n {r['n']:6d}",
                  "u q68/99 [um] %.0f/%.0f" % (r["abs_u_q"][0] * 1e4, r["abs_u_q"][2] * 1e4),
                  "v q68/99 [um] %.0f/%.0f" % ((r["abs_v_q"] or [np.nan] * 4)[0] * 1e4, (r["abs_v_q"] or [np.nan] * 4)[2] * 1e4),
                  "dphidir q68 %.4f dcot q68 %.3f | sig %.4f %.3f" % (r["abs_dphidir_q"][0], r["abs_dcot_q"][0],
                                                                  r["median_sig_phidir"], r["median_sig_cot"]))


if __name__ == "__main__":
    main()
