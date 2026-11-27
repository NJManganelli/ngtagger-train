"""The cmsRun closure: the BR-GBL tables of a CMSSW nano (the producers in cmsRun on the RegeneratedGS input) against
the port line's per-stage dump, its outputs and the MVA reference, with the tolerances of CMSSW_PORT_PLAN.md 4c-4d.
Pairs by (run, lumi, event) and the OT track index (l1TrackIdx).
  python -B cmsswcmp.py <nano.root> [--json out.json]
Truth (the line's output 'truth' columns) gives the resolution scale of the parameter comparison only.
"""
from __future__ import annotations

import argparse
import json
import os

import awkward as ak
import numpy as np
import uproot

DUMP = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/ttbar_f05_port.npz"
MVA = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/ttbar_f05_mva.npz"
LINE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_port/ttbar_f05.npz")
NAME = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
OUTER, INNER = [2, 3, 6, 7], [0, 1, 4, 5]
PAR = ["d0", "z0", "rInv", "phi0", "tanL"]
TT = {"d0": "d0", "z0": "z0", "rInv": "rInv", "phi0": "phi", "tanL": "tanL"}
TT_COV = {"rInv": "cov_rInv_rInv", "phi0": "cov_phi_phi", "tanL": "cov_tanL_tanL", "z0": "cov_z0_z0", "d0": "cov_d0_d0"}


def core(x):
    x = x[np.isfinite(x)]
    a, b = np.quantile(x, [0.16, 0.84])
    return (b - a) / 2


def flat(t, prefix, cols):
    A = t.arrays([f"{prefix}_{c}" for c in cols] + ["run", "luminosityBlock", "event"], library="ak")
    n = ak.num(A[f"{prefix}_{cols[0]}"])
    out = {c: ak.to_numpy(ak.flatten(A[f"{prefix}_{c}"])) for c in cols}
    for k, kk in (("run", "run"), ("lumi", "luminosityBlock"), ("event", "event")):
        out[k] = np.repeat(ak.to_numpy(A[kk]), ak.to_numpy(n))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("nano")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    P, L, M = np.load(DUMP), np.load(LINE), np.load(MVA)
    t = uproot.open(a.nano)["Events"]
    trk_cols = (["l1TrackIdx", "status", "nOuterStep1", "nOuterProjection", "chi2", "keptCombination", "pairType",
                 "setNumber"] + [TT[p] for p in PAR] + list(TT_COV.values()) + [f"setVar_{p}" for p in PAR]
                + ["mvaWindow", "mvaClean"] + [f"mvaLogSigma_{p}" for p in ("d0", "z0", "tanL", "rInv", "phi0")]
                + [f"mvaStart_{x}" for x in ("0p01", "0p1", "first")] + [f"mvaCorrection_{p}" for p in PAR])
    T = flat(t, "L1TSmartPixelsBRGBLTrack", trk_cols)
    S = flat(t, "L1TSmartPixelsBRGBLSurface", ["trackIdx", "surface", "flags", "windowCount", "clusterIdx", "scoreTop"])
    n = len(T["l1TrackIdx"])
    res = {"tracks": n}
    key_t = list(zip(T["run"].tolist(), T["lumi"].tolist(), T["event"].tolist(), T["l1TrackIdx"].tolist()))
    pos = {k: i for i, k in enumerate(key_t)}
    key_p = list(zip(P["run"].tolist(), P["lumi"].tolist(), P["event"].tolist(), P["track"].tolist()))
    res["same tracks as the reference"] = len(pos) == len(key_p) and all(k in pos for k in key_p)
    assert res["same tracks as the reference"], "the CMSSW job and the reference hold different tracks"
    o = np.array([pos[k] for k in key_p])
    T = {k: v[o] for k, v in T.items()}
    # surface rows: 8 per track in track order within each event; map to (track row, surface)
    ev_of = {}
    for i, k in enumerate(zip(S["run"].tolist(), S["lumi"].tolist(), S["event"].tolist())):
        ev_of.setdefault(k, i)
    srow = np.array([ev_of[(r, l, e)] + 8 * ti + s for (r, l, e, ti) in key_p for s in range(8)]).reshape(-1, 8)
    assert (S["surface"][srow] == np.arange(8)[None]).all()
    assert (S["trackIdx"][srow] == np.array([k[3] for k in key_p])[:, None]).all()
    flags, nwin, cidx = S["flags"][srow], S["windowCount"][srow], S["clusterIdx"][srow]
    rate = {}
    cross = (flags & 1) > 0
    rate["crossed, outer (stage 1)"] = float((cross[:, OUTER] == P["cross"][:, OUTER]).all(1).mean())
    rate["window count, outer (stage 1)"] = float((nwin[:, OUTER] == P["nwin"][:, OUTER]).all(1).mean())
    rate["pair type"] = float((T["pairType"] == P["pair_type"]).mean())
    rate["outer clusters in step 1"] = float((T["nOuterStep1"] == P["st1_nouter"]).mean())
    rate["outer check firing"] = float((((T["status"] & 2) > 0) == P["st4_fired"]).mean())
    rate["outer clusters in the projection"] = float((T["nOuterProjection"] == P["proj_nouter"]).mean())
    rate["crossed, inner (stage 5)"] = float((cross[:, INNER] == P["cross2"][:, INNER]).all(1).mean())
    rate["window count, inner (stage 5)"] = float((nwin[:, INNER] == P["nwin2"][:, INNER]).all(1).mean())
    top = np.where(np.isfinite(P["s6_top_score"]), P["s6_top_score"], -999)
    rate["inner top scores within 1e-5"] = float((np.abs(S["scoreTop"][srow][:, INNER] - top[:, INNER]) < 1e-5).all(1).mean())
    rate["stage 7 winner"] = float((T["keptCombination"] == P["s7_best"]).mean())
    res["stage agreement (fraction of tracks)"] = rate
    res["kept cluster agreement per surface"] = {
        NAME[s]: float((cidx[:, s] == P["kept_cidx"][:, s])[(cidx[:, s] >= 0) | (P["kept_cidx"][:, s] >= 0)].mean())
        for s in range(8)}
    same_k = (cidx == P["kept_cidx"]).all(1)
    res["tracks with the same kept clusters"] = float(same_k.mean())
    tru = L["truth"]
    m = tru[:, 0] > 0
    hf = m & (tru[:, 8] > 0)
    cls = {"prompt": m & ~hf & (tru[:, 9] <= 0.1), "b/c daughters": hf, "displaced": m & ~hf & (tru[:, 9] > 0.1)}
    tcol = {"d0": 2, "z0": 3, "rInv": 4, "phi0": 5, "tanL": 6}
    par = {}
    for name, w in cls.items():
        row = {}
        for k, p in enumerate(PAR):
            dt = P["fit"][:, k] - tru[:, tcol[p]]
            if p == "phi0":
                dt = (dt + np.pi) % (2 * np.pi) - np.pi
            width = core(dt[w])
            d = np.abs(T[TT[p]].astype(np.float64) - P["fit"][:, k])[w & same_k] / width
            row[p] = {"68 %": float(np.quantile(d, 0.68)), "99 %": float(np.quantile(d, 0.99))}
        par[name] = row
    res["|CMSSW - Python| / class core width, same kept clusters"] = par
    fitted = (T["status"] & 1) > 0
    dchi = np.abs(T["chi2"] - P["final_chi2"])[same_k & fitted]
    res["final chi2 |CMSSW - Python|, 99 %"] = float(np.quantile(dchi, 0.99))
    cons = {}
    cov_ok = np.ones(n, bool)
    for p in PAR:
        tv, sv = T[TT_COV[p]].astype(np.float64), T[f"setVar_{p}"].astype(np.float64)
        cov_ok &= ~fitted | (np.abs(tv - sv) <= 1e-6 * np.abs(sv) + 1e-30)
    cons["TTTrack helix covariance diagonal = the kept set's variances (fitted tracks)"] = float(cov_ok.mean())
    res["TTTrack consistency"] = cons
    km = list(zip(M["run"].tolist(), M["lumi"].tolist(), M["event"].tolist(), M["track"].tolist()))
    pm = {k: i for i, k in enumerate(key_p)}
    oi = np.array([pm[k] for k in km])
    mv = {"clean": ("mvaClean", M["clean_logit"])}
    for k, nme in enumerate(("d0", "z0", "tanL", "rInv", "phi0")):
        mv["logsig_" + nme] = (f"mvaLogSigma_{nme}", M["logsig"][:, k])
    for k, nme in enumerate(("0p01", "0p1", "first")):
        mv["start_" + nme] = (f"mvaStart_{nme}", M["start_logits"][:, k])
    for k, p in enumerate(PAR):
        mv["correction " + p] = (f"mvaCorrection_{p}", M["corrected"][:, k] - M["fit"][:, k])
    mres = {"window agreement": float((T["mvaWindow"][oi] == M["window"]).mean())}
    for nm, (col, ref) in mv.items():
        c = T[col][oi].astype(np.float64)
        if nm.startswith("start"):
            c = np.where(c > -998, c, np.nan)
        ok = np.isfinite(c) & np.isfinite(ref)
        s = core(ref)
        f = np.abs(c - ref)[ok] / s
        mres[nm] = {"within 1 % of the spread": float((f <= 0.01).mean()), "99 %": float(np.quantile(f, 0.99))}
    res["MVA outputs |CMSSW - Python| / spread"] = mres
    print(json.dumps(res, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
