"""Stage 2, pass 1: residuals of the own stubs of genuine seeds on their projection surfaces (window sizing and the
bend table), per file. Truth selects the own stubs only.

  python -B own_resid.py <sample> <fnum>      -> out/own_<sample>_fNN.npz

Own stub for window sizing: a stub on the projection surface, in the seed's nonant, whose INNER cluster (the one
that carries the stub's position) is the seed particle's. Seeds used: both seed stubs' inner clusters from that
particle (position-genuine seeds).
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G

CHUNK = 10


def stub_arrays(st):
    lay = np.asarray(st["layer"], np.int64)
    a = {
        "surf": G.surface_of_layer(lay), "ps": np.asarray(st["isPS"], bool), "tilt": np.asarray(st["isTilted"], bool),
        "x": np.asarray(st["x"], np.float64), "y": np.asarray(st["y"], np.float64),
        "z": np.asarray(st["z"], np.float64), "r": np.asarray(st["r"], np.float64),
        "phi": np.asarray(st["phi"], np.float64), "bend": np.asarray(st["bend"], np.float64),
        "strip": np.asarray(st["innerStrip"], np.float64), "flip": np.asarray(st["isFlipped"], bool),
    }
    if "tpIdxInner" in st:
        a["ci"] = np.asarray(st["tpIdxInner"], np.int64)
        a["co"] = np.asarray(st["tpIdxOuter"], np.int64)
    return a


def build_rtable(sample="ttbar", fnum=1, nev=5):
    """The barrel module-radius table from the stub positions of a few events of a training file."""
    evs = C.read_events(sample, fnum, 0, nev, truth=False)
    lay = np.concatenate([np.asarray(e["stub"]["layer"], np.int64) for e in evs])
    r = np.concatenate([np.asarray(e["stub"]["r"]) for e in evs])
    z = np.concatenate([np.asarray(e["stub"]["z"]) for e in evs])
    return G.RTable(lay, r, z)


def main():
    sample, fnum = sys.argv[1], int(sys.argv[2])
    sd = dict(np.load(os.environ.get("OTF_SEEDS_FILE") or os.path.join(C.OUT, f"seeds_{sample}_f{fnum:02d}.npz")))
    rt = build_rtable()
    nev = len(sd["ids"])
    # particle table (pt > 1.5, charged) for the bend calibration
    pkey = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
    porder = np.argsort(pkey)
    R = {k: [] for k in ("seed", "surf", "eta", "pt", "z0", "rinv", "u", "v", "w", "u_plain", "u_minus", "ps", "tilt",
                         "tp_pt", "tp_d0", "tp_z0", "tp_bx", "tp_eta", "nown", "r", "absz", "posgen", "seed_idx")}
    MISS = {k: [] for k in ("seed", "surf", "eta", "pt")}
    B = {k: [] for k in ("surf", "ps", "tilt", "r", "absz", "bend", "rinv_true")}
    t0 = time.time()
    s_ev = sd["s_ev"]
    for start in range(0, nev, CHUNK):
        evs = C.read_events(sample, fnum, start, min(start + CHUNK, nev))
        for j, ev in enumerate(evs):
            e = start + j
            a = stub_arrays(ev["stub"])
            ci = a["ci"]
            reg = np.asarray(ev["dtc"]["region"], np.int64)
            row = np.asarray(ev["dtc"]["otStubIdx"], np.int64)
            nst = len(ci)
            in_sec = np.zeros((9, nst), bool)
            in_sec[reg, row] = True
            m = np.flatnonzero(s_ev == e)
            tp = sd["s_tp"][m]
            inn, out = sd["s_inner"][m], sd["s_outer"][m]
            posg = (tp >= 0) & (ci[inn] == tp) & (ci[out] == tp)
            # phase 2: all genuine seeds (either cluster, CMSSW's rule) with a position-genuine flag
            g = (tp >= 0) if C.OWN_ALL else posg
            m, tp, posg = m[g], tp[g], posg[g]
            if not len(m):
                continue
            rinv, phi0, t, z0 = (sd[f"s_{k}"][m] for k in ("rinv", "phi0", "t", "z0"))
            seed, sec = sd["s_seed"][m], sd["s_sector"][m]
            cr, _, _, _ = G.crossings(rt, rinv, phi0, t, z0)
            # own stubs by inner owner
            o = np.argsort(ci, kind="stable")
            cis = ci[o]
            lo = np.searchsorted(cis, tp, "left")
            hi = np.searchsorted(cis, tp, "right")
            eta = np.arcsinh(t)
            pt = G.C_B / np.maximum(np.abs(rinv), 1e-9)
            # particle pT and charge for the bend table
            key = (np.int64(e) << 32) | tp.astype(np.int64)
            pp = np.searchsorted(pkey[porder], key)
            pp = np.minimum(pp, len(porder) - 1)
            okp = pkey[porder][pp] == key
            tpt = np.where(okp, sd["p_pt"][porder][pp], np.nan)
            td0 = np.where(okp, sd["p_d0"][porder][pp], np.nan)
            tz0 = np.where(okp, sd["p_z0"][porder][pp], np.nan)
            tbx = np.where(okp, sd["p_bx"][porder][pp], -99)
            teta = np.where(okp, sd["p_eta"][porder][pp], np.nan)
            tq = np.where(okp, sd["p_charge"][porder][pp], 0)
            seedsurf = np.array([[1, 2], [2, 3], [3, 4], [5, 6], [7, 8], [9, 10], [1, 7], [2, 7]])[seed]
            for k in range(len(m)):
                rows = o[lo[k]:hi[k]]
                rows = rows[in_sec[sec[k], rows]]
                for S in range(1, 12):
                    if not cr[k, S] or S in seedsurf[k]:
                        continue
                    rr = rows[(a["surf"][rows] == S) & (np.sign(a["z"][rows]) == np.sign(t[k]) if S >= 7 else
                                                        (a["surf"][rows] == S))]
                    if not len(rr):
                        MISS["seed"].append(seed[k]); MISS["surf"].append(S)
                        MISS["eta"].append(eta[k]); MISS["pt"].append(pt[k])
                        continue
                    n = len(rr)
                    args = (np.full(n, S), a["ps"][rr], a["x"][rr], a["y"][rr], a["z"][rr], a["r"][rr], a["phi"][rr],
                            a["strip"][rr], a["flip"][rr], np.full(n, rinv[k]), np.full(n, phi0[k]),
                            np.full(n, t[k]), np.full(n, z0[k]))
                    u, v, w = G.residuals(*args, alpha_sign=1.0)
                    um, _, _ = G.residuals(*args, alpha_sign=-1.0)
                    up = a["r"][rr] * G.wrap(a["phi"][rr] - G.phi_at_r(a["r"][rr], phi0[k], rinv[k]))
                    b = int(np.argmin(np.abs(u)))
                    for name, val in (("u", u[b]), ("v", v[b]), ("w", w[b]), ("u_plain", up[b]), ("u_minus", um[b])):
                        R[name].append(val)
                    R["seed"].append(seed[k]); R["surf"].append(S); R["eta"].append(eta[k]); R["pt"].append(pt[k])
                    R["z0"].append(z0[k]); R["rinv"].append(rinv[k]); R["ps"].append(a["ps"][rr[b]])
                    R["tilt"].append(a["tilt"][rr[b]]); R["tp_pt"].append(tpt[k]); R["nown"].append(n)
                    R["tp_d0"].append(td0[k]); R["tp_z0"].append(tz0[k]); R["tp_bx"].append(tbx[k])
                    R["tp_eta"].append(teta[k]); R["posgen"].append(posg[k]); R["seed_idx"].append(m[k])
                    R["r"].append(a["r"][rr[b]]); R["absz"].append(abs(a["z"][rr[b]]))
                # bend table entries: every inner-credited stub of the particle in the nonant (incl. seed stubs)
                if okp[k] and tpt[k] > 3.0:
                    for rr in rows:
                        B["surf"].append(a["surf"][rr]); B["ps"].append(a["ps"][rr]); B["tilt"].append(a["tilt"][rr])
                        B["r"].append(a["r"][rr]); B["absz"].append(abs(a["z"][rr])); B["bend"].append(a["bend"][rr])
                        B["rinv_true"].append(tq[k] * G.C_B / tpt[k])
        print(f"{sample} f{fnum:02d}: {start + len(evs)}/{nev}, own {len(R['u'])}, {time.time() - t0:.0f} s", flush=True)
    res = {f"o_{k}": np.asarray(v) for k, v in R.items()}
    res.update({f"m_{k}": np.asarray(v) for k, v in MISS.items()})
    res.update({f"b_{k}": np.asarray(v) for k, v in B.items()})
    out = os.path.join(C.OUT, f"{C.OWN}_{sample}_f{fnum:02d}{os.environ.get('OTF_SUFFIX', '')}.npz")
    np.savez_compressed(out, **res)
    print("wrote", out, os.path.getsize(out) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    main()
