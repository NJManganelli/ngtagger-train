"""Two-FPGA layout study, item 7 (TWO_FPGA_LAYOUT.md): the eta-split overlap for the displaced (triplet) seeds of
the OT study (out/dseedsP_*: the hybrid's ported triplet front end, |z0| < 27 cm, |d0| < 10 cm), all seeds and the
seeds kept by the OT study's seed filter (out/dfilt_score_dseedsP_*, 50 x 3, threshold 0.024 = its declared rule,
RESULTS.md B3b). Needed stubs: the three seed stubs and, on every crossed barrel layer, the crossing z +- the largest
prompt tag-5 window half-width in z of that layer (a stand-in: no displaced window table exists yet).
Truth (s_tp) is used only to split genuine triplets from the rest, as a proxy for seeds that survive a filter.

  python -B dispov.py       -> out/dispov.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

OT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl"
sys.path.insert(0, OT)
import otcommon as C  # noqa: E402
import geom as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FILES = (8, 9, 10)
RREFS = (25.0, 40.0, 55.0, 70.0, 90.0, 110.0)
DSEEDS = "dseedsP"
FILT_THR = 0.024
CHUNK = 200_000


def main():
    import uproot
    ana = json.load(open(os.path.join(OUT, "widths.json")))
    wvmax = np.zeros(16)
    for L, w in ana["window_halfwidth_max_tag5"].items():
        wvmax[int(L)] = w
    # rt from TTbar 8 geometry (5 events), as in overlap.py
    tr8 = uproot.open(C.nano_path("ttbar", 8))["Events"].arrays(["L1TOTStub_layer", "L1TOTStub_r", "L1TOTStub_z"],
                                                               entry_stop=5, library="np")
    rt = G.RTable(np.concatenate([np.asarray(x, np.int64) for x in tr8["L1TOTStub_layer"]]),
                  np.concatenate([np.asarray(x) for x in tr8["L1TOTStub_r"]]),
                  np.concatenate([np.asarray(x) for x in tr8["L1TOTStub_z"]]))
    names = [f"T{int(r)}" for r in RREFS] + ["Tinf", "Iz"]
    REACH = {n: [] for n in names}
    GEN = []
    FILT = []
    CNT = {n: [] for n in names}
    ALL = []
    for f in FILES:
        a = uproot.open(C.nano_path("ttbar", f))["Events"].arrays(["L1TOTStub_layer", "L1TOTStub_z"], library="np")
        lay = [np.asarray(x, np.int64) for x in a["L1TOTStub_layer"]]
        zz = [np.asarray(x, np.float64) for x in a["L1TOTStub_z"]]
        offs = np.r_[0, np.cumsum([len(x) for x in lay])]
        allL, allZ = np.concatenate(lay), np.concatenate(zz)
        z = np.load(os.path.join(OT, "out", f"{DSEEDS}_ttbar_f{f:02d}.npz"))
        sc = np.load(os.path.join(OT, "out", f"dfilt_score_{DSEEDS}_ttbar_f{f:02d}.npz"))["n50"]
        ev = z["s_ev"].astype(np.int64)
        sec = z["s_sector"].astype(np.int64)
        n = len(ev)
        rinv, t, z0, d0 = (z[f"s_{k}"].astype(np.float64) for k in ("rinv", "t", "z0", "d0"))
        phi0 = z["s_phi0"].astype(np.float64)
        rows = [offs[ev] + z[k].astype(np.int64) for k in ("s_si", "s_sm", "s_so")]
        GEN.append(z["s_tp"] >= 0)
        FILT.append(sc >= FILT_THR)
        filt = sc >= FILT_THR
        ne = ev * 9 + sec
        ALL.append((np.bincount(ne, minlength=len(lay) * 9), np.bincount(ne[filt], minlength=len(lay) * 9)))
        # owners
        own = {}
        for rr in RREFS:
            own[f"T{int(rr)}"] = np.where(G.z_at_r_d0(rr, z0, t, rinv, d0) >= 0, 1, -1)
        own["Tinf"] = np.where(t >= 0, 1, -1)
        zin = allZ[rows[0]]
        own["Iz"] = np.where(zin >= 0, 1, -1)
        for nm in names:
            CNT[nm].append((np.bincount(ne[own[nm] > 0], minlength=len(lay) * 9),
                            np.bincount(ne[own[nm] < 0], minlength=len(lay) * 9),
                            np.bincount(ne[(own[nm] > 0) & filt], minlength=len(lay) * 9),
                            np.bincount(ne[(own[nm] < 0) & filt], minlength=len(lay) * 9)))
        R = {nm: np.full((n, 7), -np.inf, np.float32) for nm in names}
        # seed stubs
        for rw in rows:
            L = allL[rw]
            zs = allZ[rw]
            b = L <= 6
            for nm in names:
                reach = np.where(own[nm] > 0, -zs, zs)
                np.maximum.at(R[nm], (np.flatnonzero(b), L[b]), reach[b])
        # crossings, in chunks
        for s0 in range(0, n, CHUNK):
            sl = slice(s0, min(n, s0 + CHUNK))
            cr, Rc, Zc, Pc = G.crossings_d0(rt, rinv[sl], phi0[sl], t[sl], z0[sl], d0[sl])
            for L in range(1, 7):
                m = cr[:, L]
                lo = Zc[:, L] - wvmax[L]
                hi = Zc[:, L] + wvmax[L]
                idx = np.flatnonzero(m)
                for nm in names:
                    o = own[nm][sl]
                    reach = np.where(o > 0, -lo, hi)
                    R[nm][s0 + idx, L] = np.maximum(R[nm][s0 + idx, L], reach[idx])
            del cr, Rc, Zc, Pc
        for nm in names:
            REACH[nm].append((R[nm], own[nm].astype(np.int8)))
        print(f"f{f:02d}: {n} displaced seeds", flush=True)
    gen = np.concatenate(GEN)
    filt = np.concatenate(FILT)
    out = {"window_stand_in_cm": wvmax[1:7].tolist(), "rules": {}}
    allc = np.concatenate([x[0] for x in ALL])
    allf = np.concatenate([x[1] for x in ALL])
    for nm in names:
        Rm = np.concatenate([x[0] for x in REACH[nm]])
        O = np.concatenate([x[1] for x in REACH[nm]])
        res = {}
        for lab, sel in (("all", np.ones(len(O), bool)), ("genuine", gen), ("filtered", filt)):
            wl = {}
            for e in (0.0, 1e-4, 1e-3):
                ws = []
                for L in range(1, 7):
                    w = 0.0
                    for sg in (1, -1):
                        r = np.sort(Rm[sel & (O == sg), L])
                        k = int(np.floor(e * len(r)))
                        if len(r) > k:
                            w = max(w, float(r[len(r) - 1 - k]))
                    ws.append(w)
                wl[f"{e:g}"] = ws
            res[lab] = wl
        cp, cm, fp, fm = (np.concatenate([x[i] for x in CNT[nm]]) for i in range(4))
        qq = lambda x: [float(x.mean()), float(np.quantile(x, 0.999)), float(x.max())]
        res["seeds_per_nonant_event"] = {"all": qq(allc), "plus": qq(cp), "minus": qq(cm),
                                         "filtered_all": qq(allf), "filtered_plus": qq(fp), "filtered_minus": qq(fm)}
        out["rules"][nm] = res
        print(nm, json.dumps(res), flush=True)
    json.dump(out, open(os.path.join(OUT, "dispov.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
