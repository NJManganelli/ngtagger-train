"""The core closure: the C++ core (test/brgblNanoClosure on the nano) against the port line's per-stage dump, with the
tolerances of CMSSW_PORT_PLAN.md 4c. Pairs by (run, lumi, event, track index).
  python -B corecmp.py [--cpp .../closure_core/ttbar_f05_cpp.root] [--json out.json]
Truth (the line's output 'truth' columns) is read for the resolution scale of the parameter comparison only.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import uproot

DUMP = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/ttbar_f05_port.npz"
LINE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_port/ttbar_f05.npz")
CPP = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_core/ttbar_f05_cpp.root"
OUTER, INNER = [2, 3, 6, 7], [0, 1, 4, 5]
NAME = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]
PAR = ["d0", "z0", "1/R", "phi0", "tanL"]
TRUTH_COL = [2, 3, 4, 5, 6]


def core(x):
    x = x[np.isfinite(x)]
    if len(x) < 10:
        return np.nan
    a, b = np.quantile(x, [0.16, 0.84])
    return (b - a) / 2


def slots(trk, sidx, cidx, n):
    d = {}
    for t, s, c in zip(trk.tolist(), sidx.tolist(), cidx.tolist()):
        d.setdefault((t, s), []).append(c)
    return d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpp", default=CPP)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    P = np.load(DUMP)
    L = np.load(LINE)
    C = uproot.open(a.cpp)["tracks"].arrays(library="np")
    n = len(P["run"])
    key_p = list(zip(P["run"].tolist(), P["lumi"].tolist(), P["event"].tolist(), P["track"].tolist()))
    key_c = {k: i for i, k in enumerate(zip(C["run"].tolist(), C["lumi"].tolist(), C["event"].tolist(),
                                            C["track"].tolist()))}
    assert len(key_c) == n and all(k in key_c for k in key_p), "the two sides hold different tracks"
    o = np.array([key_c[k] for k in key_p])
    C = {k: (v[o] if not isinstance(v[0], np.ndarray) or v.dtype != object else v[o]) for k, v in C.items()}
    st = lambda x: np.stack(x) if x.dtype == object else x                  # noqa: E731
    res = {"tracks": n}
    rate = {}

    # stage 1
    cross_c, nwin_c = st(C["cross"]).astype(bool), st(C["nwin"])
    rate["stage 1 cross (outer)"] = float((cross_c[:, OUTER] == P["cross"][:, OUTER]).all(1).mean())
    rate["stage 1 window count (outer)"] = float((nwin_c[:, OUTER] == P["nwin"][:, OUTER]).all(1).mean())
    sp = slots(P["s1_trk"], P["s1_sidx"], P["s1_cidx"], n)
    s1s, s1c = C["s1_surface"], C["s1_cidx"]
    same = np.ones(n, bool)
    for i in range(n):
        sc = slots(np.full(len(s1s[i]), i), s1s[i], s1c[i], n)
        for s in range(8):
            if sp.get((i, s), []) != sc.get((i, s), []):
                same[i] = False
                break
    rate["stage 1 slot lists"] = float(same.mean())
    # stage 2
    oc_p = np.where(P["oS"] >= 0.1, P["oC"], -1)[:, OUTER]
    oc_c = st(C["outer_choice"])[:, OUTER]
    rate["stage 2 outer choices"] = float((oc_p == oc_c).all(1).mean())
    rate["stage 2 pair type"] = float((P["pair_type"] == C["pair_type"]).mean())
    dp = np.abs(np.nan_to_num(P["pair_score"], nan=-999) - C["pair_score"])
    res["pair score |C++ - Python|, 99 % / max"] = [float(np.quantile(dp, 0.99)), float(dp.max())]
    # stages 3-4
    rate["stage 3 outer clusters"] = float((P["st1_nouter"] == C["st1_nouter"]).mean())
    fired_c = (C["status"] & 2) > 0
    rate["stage 4 check firing"] = float((P["st4_fired"] == fired_c).mean())
    rate["stage 4 projection outer clusters"] = float((P["proj_nouter"] == C["proj_nouter"]).mean())
    # stage 5
    rate["stage 5 cross (inner)"] = float((cross_c[:, INNER] == P["cross2"][:, INNER]).all(1).mean())
    rate["stage 5 window count (inner)"] = float((nwin_c[:, INNER] == P["nwin2"][:, INNER]).all(1).mean())
    sp5 = slots(P["s5_trk"], P["s5_sidx"], P["s5_cidx"], n)
    s5s, s5c = C["s5_surface"], C["s5_cidx"]
    same5 = np.ones(n, bool)
    for i in range(n):
        sc = slots(np.full(len(s5s[i]), i), s5s[i], s5c[i], n)
        for s in INNER:
            if sp5.get((i, s), []) != sc.get((i, s), []):
                same5[i] = False
                break
    rate["stage 5 slot lists"] = float(same5.mean())
    # stage 6
    top_p = np.where(np.isfinite(P["s6_top_cidx"]), P["s6_top_cidx"], -1).astype(int)[:, INNER]
    rate["stage 6 top choices"] = float((top_p == st(C["inner_top"])[:, INNER]).all(1).mean())
    sec_p = np.where(np.isfinite(P["s6_second_cidx"]), P["s6_second_cidx"], -1).astype(int)[:, INNER]
    rate["stage 6 second choices"] = float((sec_p == st(C["inner_second"])[:, INNER]).all(1).mean())
    # stage 7
    rate["stage 7 winner"] = float((P["s7_best"] == C["best"]).mean())
    kc = st(C["kept_cidx"])
    per = {NAME[s]: float(((P["kept_cidx"][:, s] == kc[:, s])[(P["kept_cidx"][:, s] >= 0) | (kc[:, s] >= 0)]).mean())
           for s in range(8)}
    res["kept cluster agreement per surface (pairs with a kept cluster on either side)"] = per
    res["stage agreement (fraction of tracks)"] = rate
    # parameters on tracks with the same kept clusters
    same_k = (P["kept_cidx"] == kc).all(1)
    res["tracks with the same kept clusters"] = float(same_k.mean())
    tru = L["truth"]
    assert np.allclose(L["fit"], P["fit"], equal_nan=True)
    m = tru[:, 0] > 0
    hf = m & (tru[:, 8] > 0)
    cls = {"prompt": m & ~hf & (tru[:, 9] <= 0.1), "b/c daughters": hf, "displaced": m & ~hf & (tru[:, 9] > 0.1)}
    fc = st(C["fit"]).astype(np.float64)
    par = {}
    for name, w in cls.items():
        row = {}
        for k in range(5):
            dt = P["fit"][:, k] - tru[:, TRUTH_COL[k]]
            if k == 3:
                dt = (dt + np.pi) % (2 * np.pi) - np.pi
            width = core(dt[w])
            d = np.abs(fc[:, k] - P["fit"][:, k])[w & same_k] / width
            row[PAR[k]] = {"core width": float(width), "68 %": float(np.quantile(d, 0.68)),
                           "99 %": float(np.quantile(d, 0.99)), "tracks": int(len(d))}
        par[name] = row
    res["|C++ - Python| / class core width, same kept clusters"] = par
    dchi = np.abs(C["chi2"] - P["final_chi2"])[same_k & (C["chi2"] > -999)]
    res["final chi2 |C++ - Python|, 68 / 99 %"] = [float(np.quantile(dchi, 0.68)), float(np.quantile(dchi, 0.99))]
    pu, pv = st(C["post_u"]), st(C["post_v"])
    used = np.isfinite(L["post"][:, :, 0]) & same_k[:, None]
    du = np.abs(pu - L["post"][:, :, 0])[used]
    dv = np.abs(pv - L["post"][:, :, 1])[used]
    res["post residual |C++ - Python| um, 99 % (u, v)"] = [float(np.quantile(du, 0.99) * 1e4),
                                                          float(np.quantile(dv, 0.99) * 1e4)]
    rr = st(C["radii"])
    lr = np.where(np.isfinite(L["radii"]), L["radii"], -999)
    res["radii agreement (all six within 1e-3 cm)"] = float((np.abs(rr - lr) < 1e-3).all(1).mean())
    print(json.dumps(res, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
