"""Phase 3, P1 evaluation: resolutions of the chain's table fit, the table recomputed and the per-track ceiling on the
same tracks, beside the emulated 4-parameter hybrid on the same prompt particles; paired event bootstrap; splits by
seed type, |eta| and pT.
  python -B ceil_eval.py <group> <file tag, e.g. ceil_p2c_cap8>   -> out/<file tag>_eval_<group>.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G

PAR = ("rinv", "phi0", "tanl", "z0")
SCALE = (1e5, 1e3, 1e3, 10.0)            # 1e-5 /cm, mrad, 1e-3, mm
NAMES = ["L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1"]
NBOOT = 200


def first_per_particle(ev, tp, nst):
    """Index of one track per (event, particle): most stubs, then the first."""
    ok = np.flatnonzero(tp >= 0)
    key = (ev[ok].astype(np.int64) << 32) | tp[ok]
    o = np.lexsort((-nst[ok], key))
    key, ok = key[o], ok[o]
    first = np.r_[True, key[1:] != key[:-1]]
    return dict(zip(key[first].tolist(), ok[first].tolist()))


def truth(d, keys):
    pk = d["pkey"]
    o = np.argsort(pk)
    j = o[np.searchsorted(pk[o], keys)]
    return np.column_stack([d["p_charge"][j] * G.C_B / d["p_pt"][j], d["p_phi0"][j], np.sinh(d["p_eta"][j]),
                            d["p_z0"][j]]), j


def load(group, tag, variant=None):
    rows = []
    off = 0
    for s, f in C.ROLES[group]:
        d = dict(np.load(os.path.join(C.OUT, f"{tag}_{s}_f{f:02d}.npz")))
        if variant:                        # a screening variant: its table and per-track parameters replace the base's
            v = np.load(os.path.join(C.OUT, f"{variant}_{s}_f{f:02d}.npz"))
            d["par_table"], d["par_track"] = v["par_table"], v["par_track"]
        h = np.load(os.path.join(C.OUT, f"hyb4_{s}_f{f:02d}.npz"))
        mine = first_per_particle(d["ev"], d["tp"], d["nstub"])
        hyb = first_per_particle(h["ev"], h["tp"].astype(np.int64), h["nstub"])
        prompt = set(d["pkey"][d["pm"]].tolist())
        both = sorted(k for k in mine if k in hyb and k in prompt)
        if not both:
            continue
        keys = np.array(both, np.int64)
        tru, j = truth(d, keys)
        im = np.array([mine[k] for k in both])
        ih = np.array([hyb[k] for k in both])
        rec = {"ev": (keys >> 32) + off, "seed": d["seed"][im], "eta": d["p_eta"][j], "pt": d["p_pt"][j],
               "tru": tru, "hyb": h["par"][ih].astype(float)}
        for k in ("par_chain", "par_table", "par_track"):
            rec[k] = d[k][im]
        rows.append(rec)
        off += int(d["nev"][0])
    R = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    return R, off


def residual(par, tru):
    r = par - tru
    # 1/R sign convention: the chain's and the hybrid's against charge (median of the product)
    sg = np.sign(np.median(par[:, 0] * tru[:, 0]))
    r[:, 0] = sg * par[:, 0] - tru[:, 0]
    r[:, 1] = G.wrap(r[:, 1])
    return r


def widths(r, w):
    xs = np.repeat(r, w.astype(np.int64), axis=0) if w is not None else r
    if len(xs) < 40:
        return np.full(4, np.nan), np.full(4, np.nan)
    q = np.quantile(xs, [0.025, 0.16, 0.84, 0.975], axis=0)
    return (q[2] - q[1]) / 2, (q[3] - q[0]) / 2


def table(R, nev, sel, rng):
    out = {}
    res = {k: residual(R[k], R["tru"]) for k in ("par_chain", "par_table", "par_track", "hyb")}
    base = {k: widths(v[sel], None) for k, v in res.items()}
    boots = {k: [] for k in res}
    for _ in range(NBOOT):
        wev = np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float)
        w = wev[R["ev"][sel]]
        for k, v in res.items():
            boots[k].append(widths(v[sel], w))
    for k in res:
        out[k] = {f"{p}_{wn}": float(base[k][j][i] * SCALE[i]) for i, p in enumerate(PAR) for j, wn in enumerate(("core", "w95"))}
    for k, ref in (("par_track", "par_chain"), ("par_table", "par_chain"), ("par_chain", "hyb"), ("par_track", "hyb"),
                   ("par_table", "hyb"), ("par_track", "par_table")):
        dd = {}
        for i, p in enumerate(PAR):
            for j, wn in enumerate(("core", "w95")):
                diffs = [(a[j][i] - b[j][i]) * SCALE[i] for a, b in zip(boots[k], boots[ref])]
                dd[f"{p}_{wn}"] = [float((base[k][j][i] - base[ref][j][i]) * SCALE[i]), float(np.std(diffs))]
        out[f"{k}_minus_{ref}"] = dd
    out["n"] = int(sel.sum())
    return out


def main():
    group, tag = sys.argv[1], sys.argv[2]
    variant = sys.argv[3] if len(sys.argv) > 3 else None
    R, nev = load(group, tag, variant)
    rng = np.random.default_rng(5)
    res = {"all": table(R, nev, np.ones(len(R["ev"]), bool), rng)}
    for k, nm in enumerate(NAMES):
        m = R["seed"] == k
        if m.sum() >= 200:
            res[f"seed {nm}"] = table(R, nev, m, rng)
    ae = np.abs(R["eta"])
    for lo, hi in ((0, 0.8), (0.8, 1.6), (1.6, 2.4)):
        res[f"|eta| {lo}-{hi}"] = table(R, nev, (ae >= lo) & (ae < hi), rng)
    for lo, hi in ((2, 3), (3, 5), (5, 10), (10, 1e9)):
        res[f"pT {lo}-{hi}"] = table(R, nev, (R["pt"] >= lo) & (R["pt"] < hi), rng)
    json.dump(res, open(os.path.join(C.OUT, f"{variant or tag}_eval_{group}.json"), "w"), indent=1)
    a = res["all"]
    print(json.dumps({k: a[k] for k in ("par_chain", "par_track", "hyb", "par_track_minus_par_chain", "par_chain_minus_hyb",
                                        "par_track_minus_hyb", "n")}, indent=1))


if __name__ == "__main__":
    main()
