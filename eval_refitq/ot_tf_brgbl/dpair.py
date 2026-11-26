"""Phase 3, D2 / D3: two displaced record sets paired on the same events (event bootstrap, 200 draws): the displaced
efficiency (prompt and displaced-seed tracks together, the displaced particles of dchain.displaced_particle), fakes and
duplicates per event, and the core / 95 % widths of 1/R, phi0, d0, tan lambda, z0 of the displaced-seed tracks on the
displaced particles both sets find with one (most stubs per particle).
  python -B dpair.py <group> <record tag A> <record tag B>   (tags as OTF_DREC_TAG, e.g. _p3 _p3dsc)
      -> out/dpair<B>_vs<A>_<group>.json
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G
import dchain as DC
from ddiag import best, resid, PAR, SCALE

NBOOT = 200


def load(group, tag):
    out = []
    off = 0
    for s, f in C.ROLES[group]:
        r = dict(np.load(os.path.join(C.OUT, f"drec{tag}_n50_{s}_f{f:02d}.npz")))
        P = DC.particle_table(s, f)
        nev = len(DC.load_dseeds(s, f)["counts"])
        pm = DC.displaced_particle(P, True)
        pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
        tp_all = np.r_[r["p_tp"], r["d_tp"]].astype(np.int64)
        ev_all = np.r_[r["p_ev"], r["d_ev"]].astype(np.int64)
        ok = tp_all >= 0
        found = np.isin(pk, (ev_all[ok] << 32) | tp_all[ok])
        fake_ev = np.bincount(ev_all[~ok], minlength=nev)
        keys = (ev_all[ok] << 32) | tp_all[ok]
        u, inv, cnt = np.unique(keys, return_inverse=True, return_counts=True)
        dup_ev = np.bincount(ev_all[ok], weights=(cnt[inv] - 1) / cnt[inv], minlength=nev)
        mine = best(r["d_ev"], r["d_tp"], r["d_nst"])
        disp = set(pk[pm].tolist())
        par = {}
        o = np.argsort(pk)
        for k, i in mine.items():
            if k in disp:
                j = o[np.searchsorted(pk[o], k)]
                tru = np.array([P["p_charge"][j] * G.C_B / P["p_pt"][j], P["p_phi0"][j], P["p_d0"][j],
                                np.sinh(P["p_eta"][j]), P["p_z0"][j]])
                par[k + (off << 32)] = (r["d_par"][i].astype(float), tru)
        out.append({"ev_p": P["p_ev"][pm].astype(np.int64) + off, "found": found[pm], "fake_ev": fake_ev,
                    "dup_ev": dup_ev, "par": par})
        off += nev
    return out, off


def widths(r, w=None):
    xs = np.repeat(r, w.astype(np.int64), axis=0) if w is not None else r
    if len(xs) < 20:
        return np.full(5, np.nan), np.full(5, np.nan)
    q = np.quantile(xs, [0.025, 0.16, 0.84, 0.975], axis=0)
    return (q[2] - q[1]) / 2, (q[3] - q[0]) / 2


def main():
    group, ta, tb = sys.argv[1:4]
    A, nev = load(group, ta)
    B, nev2 = load(group, tb)
    assert nev == nev2
    cat = lambda L, k: np.concatenate([x[k] for x in L])
    evp, fa, fb = cat(A, "ev_p"), cat(A, "found"), cat(B, "found")
    fka, fkb, dpa, dpb = cat(A, "fake_ev"), cat(B, "fake_ev"), cat(A, "dup_ev"), cat(B, "dup_ev")
    pa = {k: v for x in A for k, v in x["par"].items()}
    pb = {k: v for x in B for k, v in x["par"].items()}
    both = sorted(set(pa) & set(pb))
    ev_both = np.array([k >> 32 for k in both])
    tru = np.array([pa[k][1] for k in both])
    ra = resid(np.array([pa[k][0] for k in both]), tru)
    rb = resid(np.array([pb[k][0] for k in both]), tru)
    rng = np.random.default_rng(17)

    def stats(w):
        wp = w[evp]
        s = {"eff_A": np.sum(wp * fa) / np.sum(wp), "eff_B": np.sum(wp * fb) / np.sum(wp),
             "fakes_A": np.sum(w * fka) / np.sum(w), "fakes_B": np.sum(w * fkb) / np.sum(w),
             "dups_A": np.sum(w * dpa) / np.sum(w), "dups_B": np.sum(w * dpb) / np.sum(w)}
        wb = w[ev_both]
        s["wA"], s["wB"] = widths(ra, wb), widths(rb, wb)
        return s
    base = stats(np.ones(nev))
    boots = [stats(np.bincount(rng.integers(0, nev, nev), minlength=nev).astype(float)) for _ in range(NBOOT)]
    out = {"A": ta, "B": tb, "group": group, "n_displaced": int(len(evp)), "n_both": len(both), "events": nev}
    for m in ("eff", "fakes", "dups"):
        out[m] = {"A": float(base[f"{m}_A"]), "B": float(base[f"{m}_B"]),
                  "B_minus_A": [float(base[f"{m}_B"] - base[f"{m}_A"]),
                                float(np.std([b[f"{m}_B"] - b[f"{m}_A"] for b in boots]))]}
    for i, p in enumerate(PAR):
        for j, wn in enumerate(("core", "w95")):
            out[f"{p}_{wn}"] = {"A": float(base["wA"][j][i] * SCALE[i]), "B": float(base["wB"][j][i] * SCALE[i]),
                                "B_minus_A": [float((base["wB"][j][i] - base["wA"][j][i]) * SCALE[i]),
                                              float(np.nanstd([(b["wB"][j][i] - b["wA"][j][i]) * SCALE[i] for b in boots]))]}
    json.dump(out, open(os.path.join(C.OUT, f"dpair{tb}_vs{ta}_{group}.json"), "w"), indent=1)
    print(group, tb, "vs", ta, "displaced particles", out["n_displaced"], "both found", out["n_both"])
    for k, v in out.items():
        if isinstance(v, dict):
            print(f"  {k:10s} A {v['A']:.4g}  B {v['B']:.4g}  B-A {v['B_minus_A'][0]:+.4g} ± {v['B_minus_A'][1]:.3g}")


if __name__ == "__main__":
    main()
