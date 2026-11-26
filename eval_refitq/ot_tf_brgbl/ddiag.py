"""Phase 3, D1: the displaced fit's diagnosis per seed type (PLAN.md phase-3 addendum, part 2).

  python -B ddiag.py track <sample> <fnum>   per displaced-seed track of the record set drec_p3: the 5-parameter
                                             per-track ceiling (fitmodel5 at the seed, the same stubs), the stubs
                                             not of the particle -> out/ddiag<REC>_<sample>_fNN.npz
  python -B ddiag.py summary <group>         per seed type: widths of 1/R, phi0, d0, tan lambda, z0 for this chain's
                                             table fit, its ceiling and L1TExtTrack on the same displaced particles;
                                             z0 95 % with and without the tracks holding a wrong stub
                                             -> out/ddiag<REC>_<group>.json (REC = OTF_DREC_TAG, default _p3)
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import fitmodel as FM
import fitmodel5 as F5
import fittables as FT
import dchain as DC
from own_resid import stub_arrays, build_rtable
from dispseeds import SEEDS

REC = os.environ.get("OTF_DREC_TAG", "_p3")
NAMES = {8: "L2L3L4", 9: "L4L5L6", 10: "L2L3D1", 11: "D1D2L2"}
PAR = ("rinv", "phi0", "d0", "tanl", "z0")
SCALE = (1e5, 1e3, 10.0, 1e3, 10.0)        # 1e-5 /cm, mrad, mm, 1e-3, mm
NBOOT = 200


def per_track(a, sd, si, rows, mat):
    p = np.array([sd[f"s_{k}"][si] for k in ("rinv", "phi0", "d0", "t", "z0")], float)
    pt = G.C_B / max(abs(p[0]), 1e-9)
    seed = int(sd["s_seed"][si])
    srow = rows[:3]
    prow = rows[3:]
    surfs = np.flatnonzero(prow >= 0) + 1
    prow = prow[prow >= 0]
    if not len(prow):
        return p
    ss = {k: a[k][srow] for k in ("ps", "tilt", "z", "r", "phi")}
    ss["surf"] = a["surf"][srow]
    ss["t"] = p[3]
    ss["alpha"] = np.where(ss["surf"] >= 7, G.strip_alpha(a["strip"][srow], a["flip"][srow], a["x"][srow],
                                                          a["y"][srow], a["z"][srow]), 0.0)
    pj = {k: a[k][prow] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
    pj["surf"] = surfs
    pj["t"] = p[3]
    try:
        K, P, _ = F5.model_KP5(p, pt, ss, pj, mat, bool(SEEDS[seed][3]))
        x, _ = F5.x_of5(pj, p)
        q = p + K @ x
    except (np.linalg.LinAlgError, ValueError):
        return p
    q[1] = G.wrap(q[1])
    return q


def cmd_track(sample, f):
    r = np.load(os.path.join(C.OUT, f"drec{REC}_n50_{sample}_f{f:02d}.npz"))
    sd = DC.load_dseeds(sample, f)
    mat = FM.Material(build_rtable())
    # the scales the displaced chain's sets were made with: the module defaults (1, 1, 1) unless OTF_D_SCALE=calib
    if os.environ.get("OTF_D_SCALE") == "calib":
        b = json.load(open(os.path.join(C.OUT, "calib.json")))["best"]
        FM.SCALE.update(noise=b["noise"], ot=b["ot"], inner=b["inner"])
    print("scales", FM.SCALE, flush=True)
    si, rows, ev_of, tp = r["d_si"], r["d_rows"].astype(np.int64), r["d_ev"], r["d_tp"]
    ceil = np.zeros((len(si), 5))
    wrong = np.zeros(len(si), np.int8)
    nev = len(sd["counts"])
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            for i in np.flatnonzero(ev_of == e):
                ceil[i] = per_track(a, sd, int(si[i]), rows[i], mat)
                rr = rows[i][rows[i] >= 0]
                if tp[i] >= 0:
                    wrong[i] = int(np.sum((a["ci"][rr] != tp[i]) & (a["co"][rr] != tp[i])))
        print(f"ddiag {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(os.path.join(C.OUT, f"ddiag{REC}_{sample}_f{f:02d}.npz"), par_ceil=ceil, wrong=wrong,
                        seed=sd["s_seed"][si])


def best(ev, tp, nst):
    ok = np.flatnonzero(tp >= 0)
    key = (ev[ok].astype(np.int64) << 32) | tp[ok]
    o = np.lexsort((-nst[ok], key))
    key, ok = key[o], ok[o]
    first = np.r_[True, key[1:] != key[:-1]]
    return dict(zip(key[first].tolist(), ok[first].tolist()))


def resid(par, tru):
    r = np.empty_like(par)
    for k in range(5):
        sg = np.sign(np.median(par[:, k] * tru[:, k])) if k in (0, 2) else 1.0
        r[:, k] = sg * par[:, k] - tru[:, k]
    r[:, 1] = G.wrap(r[:, 1])
    return r


def widths(r, w=None):
    xs = np.repeat(r, w.astype(np.int64), axis=0) if w is not None else r
    if len(xs) < 20:
        return np.full(5, np.nan), np.full(5, np.nan)
    q = np.quantile(xs, [0.025, 0.16, 0.84, 0.975], axis=0)
    return (q[2] - q[1]) / 2, (q[3] - q[0]) / 2


def cmd_summary(group, variant=None):
    rows = []
    off = 0
    for s, f in C.ROLES[group]:
        r = dict(np.load(os.path.join(C.OUT, f"drec{REC}_n50_{s}_f{f:02d}.npz")))
        dg = dict(np.load(os.path.join(C.OUT, f"ddiag{REC}_{s}_f{f:02d}.npz")))
        if variant:                       # a screening variant: its table fit and ceiling replace the baseline's
            v = np.load(os.path.join(C.OUT, f"{variant}_{s}_f{f:02d}.npz"))
            r["d_par"], dg["par_ceil"] = v["par_table"], v["par_ceil"]
        P = DC.particle_table(s, f)
        pm = DC.displaced_particle(P, True)
        pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
        disp = set(pk[pm].tolist())
        mine = best(r["d_ev"], r["d_tp"], r["d_nst"])
        ext = best(r["e_ev"], r["e_tp"].astype(np.int64), np.zeros(len(r["e_ev"])))
        both = sorted(k for k in mine if k in ext and k in disp)
        if not both:
            continue
        o = np.argsort(pk)
        keys = np.array(both, np.int64)
        j = o[np.searchsorted(pk[o], keys)]
        tru = np.column_stack([P["p_charge"][j] * G.C_B / P["p_pt"][j], P["p_phi0"][j], P["p_d0"][j],
                               np.sinh(P["p_eta"][j]), P["p_z0"][j]])
        im = np.array([mine[k] for k in both])
        ie = np.array([ext[k] for k in both])
        rows.append({"ev": (keys >> 32) + off, "seed": dg["seed"][im], "wrong": dg["wrong"][im], "tru": tru,
                     "chain": r["d_par"][im].astype(float), "ceil": dg["par_ceil"][im], "ext": r["e_par"][ie].astype(float),
                     "absd0": np.abs(P["p_d0"][j])})
        off += len(DC.load_dseeds(s, f)["counts"])
    R = {k: np.concatenate([x[k] for x in rows]) for k in rows[0]}
    # deviation 27: the pooled prompt field correction. The per-track ceiling always takes it when OTF_D_FIELD is set;
    # the chain's own fits take it here only post hoc (OTF_D_FIELD_POSTHOC=1, screening): a line's records have it
    fpath = os.environ.get("OTF_D_FIELD")
    if fpath:
        fcorr = np.load(fpath)["fcorr"]
        posthoc = os.environ.get("OTF_D_FIELD_POSTHOC") == "1"
        for k in (("chain", "ceil") if posthoc else ("ceil",)):
            p4 = FT.field_correct(R[k][:, [0, 1, 3, 4]], np.zeros(len(R[k]), np.int64), fcorr)
            R[k][:, 0], R[k][:, 1] = p4[:, 0], p4[:, 1]
        if posthoc:
            variant = (variant or "ddiag" + REC) + "_field"
    res = {k: resid(R[k], R["tru"]) for k in ("chain", "ceil", "ext")}
    rng = np.random.default_rng(9)
    out = {}
    groups = {"all": np.ones(len(R["ev"]), bool)}
    for sd_, nm in NAMES.items():
        groups[nm] = R["seed"] == sd_
    groups["no wrong stub"] = R["wrong"] == 0
    groups["a wrong stub"] = R["wrong"] > 0
    for gname, sel in groups.items():
        if sel.sum() < 20:
            out[gname] = {"n": int(sel.sum())}
            continue
        g = {"n": int(sel.sum()), "share_wrong_stub": float(np.mean(R["wrong"][sel] > 0))}
        base = {k: widths(v[sel]) for k, v in res.items()}
        boots = {k: [] for k in res}
        for _ in range(NBOOT):
            wev = np.bincount(rng.integers(0, off, off), minlength=off).astype(float)
            for k, v in res.items():
                boots[k].append(widths(v[sel], wev[R["ev"][sel]]))
        for k in res:
            g[k] = {f"{p}_{wn}": float(base[k][jw][i] * SCALE[i]) for i, p in enumerate(PAR) for jw, wn in enumerate(("core", "w95"))}
        for k, ref in (("ceil", "chain"), ("chain", "ext"), ("ceil", "ext")):
            g[f"{k}_minus_{ref}"] = {f"{p}_{wn}": [float((base[k][jw][i] - base[ref][jw][i]) * SCALE[i]),
                                                   float(np.std([(a[jw][i] - b[jw][i]) * SCALE[i] for a, b in zip(boots[k], boots[ref])]))]
                                     for i, p in enumerate(PAR) for jw, wn in enumerate(("core", "w95"))}
        out[gname] = g
    json.dump(out, open(os.path.join(C.OUT, f"{variant or 'ddiag' + REC}_{group}.json"), "w"), indent=1)
    for gname, g in out.items():
        if "chain" in g:
            print(gname, g["n"], "wrong", round(g["share_wrong_stub"], 3), "chain", {k: round(v, 2) for k, v in g["chain"].items()})
            print("   ceil-chain", {k: [round(x, 2) for x in v] for k, v in g["ceil_minus_chain"].items()})
            print("   chain-ext ", {k: [round(x, 2) for x in v] for k, v in g["chain_minus_ext"].items()})


if __name__ == "__main__":
    if sys.argv[1] == "track":
        cmd_track(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "summary":
        cmd_summary(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
