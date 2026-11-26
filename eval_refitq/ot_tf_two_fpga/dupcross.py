"""Two-FPGA layout study, item 6 (TWO_FPGA_LAYOUT.md): duplicates across the eta boundary and the output channel.

Inputs: out/pre_p2_price50_ttbar_fNN.npz (every accepted in-sector track of the tag-4 chain at price 50 before
duplicate removal, prechain.py), out/ov_ttbar_fNN.npz (seed parameters and inner stub), the nano stub z.
For each ownership rule: the OT study's duplicate removal (sorted by seed rank, more stubs, lower chi2/ndf; dropped
when sharing >= 3 stubs with a kept track) run (i) jointly per nonant-event, as today, and (ii) per FPGA.
Truth (the track's particle from prechain.py) is used for evaluation only.

  python -B dupcross.py      -> out/dupcross.json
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
SEED_RANK = np.array([1, 5, 2, 7, 4, 3, 8, 6])
RREFS = (25.0, 40.0, 55.0, 70.0, 90.0, 110.0)


def owners(S, idx):
    z0, t, rinv = (S[f"s_{k}"][idx].astype(np.float64) for k in ("z0", "t", "rinv"))
    out = {f"T{int(r)}": np.where(G.z_at_r(r, z0, t, rinv) >= 0, 1, -1) for r in RREFS}
    out["Tinf"] = np.where(t >= 0, 1, -1)
    out["Iz"] = np.where(S["s_z_in"][idx] >= 0, 1, -1)
    out["Inat"] = np.where(S["s_n_in"][idx] >= 0, 1, -1)
    return out


def greedy_dr(group, seed, nstub, chi2, R):
    """Kept flags; group: integer key (nonant-event, or nonant-event x FPGA)."""
    order = np.lexsort((chi2, -nstub, SEED_RANK[seed], group))
    keep = np.zeros(len(group), bool)
    g = group[order]
    starts = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1, len(g)]
    for a, b in zip(starts[:-1], starts[1:]):
        kept = []
        for i in order[a:b]:
            s = set(int(x) for x in R[i] if x >= 0)
            if any(len(s & k) >= 3 for k in kept):
                continue
            kept.append(s)
            keep[i] = True
    return keep


def metrics(ev, tp, keep, pkeys, nev):
    e, p = ev[keep].astype(np.int64), tp[keep]
    found = np.unique((e[p >= 0] << 32) | p[p >= 0])
    keys = (e[p >= 0] << 32) | p[p >= 0]
    _, cnt = np.unique(keys, return_counts=True)
    return {"eff": float(np.isin(pkeys, found).mean()), "fakes": float(np.sum(p < 0) / nev),
            "dups": float(np.sum(cnt - 1) / nev), "tracks": float(keep.sum() / nev)}


def main():
    import uproot
    res = {}
    acc = {}
    for f in FILES:
        P = dict(np.load(os.path.join(OUT, f"pre_p2_price50_ttbar_f{f:02d}.npz"), allow_pickle=True))
        S = np.load(os.path.join(OUT, f"ov_ttbar_f{f:02d}.npz"))
        S = {k: S[k] for k in ("s_z0", "s_t", "s_rinv", "s_z_in", "s_n_in")}
        zz = uproot.open(C.nano_path("ttbar", f))["Events"].arrays(["L1TOTStub_z"], library="np")["L1TOTStub_z"]
        idx = P["idx"].astype(np.int64)
        ev = P["ev"].astype(np.int64)
        ne = ev * 9 + P["sector"].astype(np.int64)
        R = P["R"].astype(np.int64)
        nev = int(P["nev"][0])
        pk = P["prompt_keys"]
        # stub z of every track stub (for the boundary-track count)
        zr = np.full(R.shape, np.nan)
        for e in np.unique(ev):
            m = ev == e
            z_e = np.asarray(zz[e], np.float64)
            rr = R[m]
            zr[m] = np.where(rr >= 0, z_e[np.maximum(rr, 0)], np.nan)
        kj = greedy_dr(ne, P["seed"].astype(np.int64), P["nstub"].astype(np.int64), P["chi2ndf"], R)
        closure = int(kj.sum()), int(P["keep_joint"].sum()), int(P["closure"][1])
        own = owners(S, idx)
        r = {"closure_joint_dr_vs_prechain_vs_OTfinal": closure, "joint": metrics(ev, P["tp"], kj, pk, nev)}
        for rn, o in own.items():
            kf = greedy_dr(ne * 2 + (o > 0), P["seed"].astype(np.int64), P["nstub"].astype(np.int64), P["chi2ndf"], R)
            m = metrics(ev, P["tp"], kf, pk, nev)
            # output channel: fitted tan lambda sign against the owner
            tfit = P["params"][:, 2]
            mis = kf & (np.sign(tfit) != o)
            m["out_channel_mismatch_per_event"] = float(mis.sum() / nev)
            m["out_channel_mismatch_share"] = float(mis.sum() / max(kf.sum(), 1))
            m["out_channel_mismatch_max_abs_eta"] = float(np.max(np.abs(np.arcsinh(tfit[mis])))) if mis.any() else 0.0
            # tracks kept per FPGA whose stubs straddle z = 0 in the barrel (candidates for a cross-FPGA check)
            straddle = np.any((zr * o[:, None]) < 0, axis=1)
            m["kept_tracks_with_a_stub_on_the_other_side_per_event"] = float(np.sum(kf & straddle) / nev)
            # accepted tracks per FPGA per nonant-event (duplicate-removal cells)
            nne = nev * 9
            ap = np.bincount(ne[o > 0], minlength=nne)
            am = np.bincount(ne[o < 0], minlength=nne)
            m["accepted_per_fpga_q999"] = [float(np.quantile(ap, 0.999)), float(np.quantile(am, 0.999))]
            kp = np.bincount(ne[kf & (o > 0)], minlength=nne)
            km = np.bincount(ne[kf & (o < 0)], minlength=nne)
            m["kept_per_fpga_q999"] = [float(np.quantile(kp, 0.999)), float(np.quantile(km, 0.999))]
            r[rn] = m
            acc.setdefault(rn, []).append((ap, am))
        r["accepted_whole_q999"] = float(np.quantile(np.bincount(ne, minlength=nev * 9), 0.999))
        r["kept_whole_q999"] = float(np.quantile(np.bincount(ne[kj], minlength=nev * 9), 0.999))
        res[f] = r
        print(f, json.dumps(r)[:2000], flush=True)
    # combined over the three files
    comb = {}
    keys = ["eff", "fakes", "dups", "tracks", "out_channel_mismatch_per_event", "out_channel_mismatch_share",
            "kept_tracks_with_a_stub_on_the_other_side_per_event"]
    comb["joint"] = {k: float(np.mean([res[f]["joint"][k] for f in FILES])) for k in ("eff", "fakes", "dups", "tracks")}
    for rn in acc:
        comb[rn] = {k: float(np.mean([res[f][rn][k] for f in FILES])) for k in keys}
        comb[rn]["out_channel_mismatch_max_abs_eta"] = max(res[f][rn]["out_channel_mismatch_max_abs_eta"] for f in FILES)
        ap = np.concatenate([x[0] for x in acc[rn]])
        am = np.concatenate([x[1] for x in acc[rn]])
        comb[rn]["accepted_per_fpga_q999"] = [float(np.quantile(ap, 0.999)), float(np.quantile(am, 0.999))]
    res["combined"] = comb
    json.dump(res, open(os.path.join(OUT, "dupcross.json"), "w"), indent=1, default=float)
    for k, v in comb.items():
        print(k, {a: round(b, 4) if isinstance(b, float) else b for a, b in v.items()})


if __name__ == "__main__":
    main()
