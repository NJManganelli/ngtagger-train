"""Stage 4 calibration (PLAN.md 5): one scale per part (inner material, OT material, measurement noise), chosen on
training tracks so that the fit's pulls and chi2 are honest. Truth: the seed's particle (own stubs: inner cluster
credited; prompt |d0| < 50 um) only.

  python -B calib.py       -> out/calib.json (grid and the chosen scales)
Criterion: minimise the sum of squared logs of (pull core of tan lambda, pull core of z0, pull core of phi0, and
median chi2/ndf over its expectation), separately in pT 2-4 GeV (material) and >= 10 GeV (noise) where each part
dominates; 1/R pulls are reported but not used (the particle's 1/R from pT carries the field-map scale).
"""
from __future__ import annotations

import itertools
import json
import os

import numpy as np
from scipy import stats

import otcommon as C
import geom as G
import fitmodel as FM
from own_resid import stub_arrays, build_rtable

NTRK = 3000


def sample_tracks(alpha_sign):
    rng = np.random.default_rng(5)
    rt = build_rtable()
    tracks = []
    for sample, f in C.ROLES["train"][:2]:
        sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
        pkey = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        po = np.argsort(pkey)
        pks = pkey[po]
        nev = len(sd["ids"])
        for e0 in range(0, nev, 10):
            evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
            for jj, ev in enumerate(evs):
                e = e0 + jj
                a = stub_arrays(ev["stub"])
                ci = a["ci"]
                reg = np.asarray(ev["dtc"]["region"], np.int64)
                row = np.asarray(ev["dtc"]["otStubIdx"], np.int64)
                m = np.flatnonzero((sd["s_ev"] == e) & (sd["s_tp"] >= 0))
                m = m[(ci[sd["s_inner"][m]] == sd["s_tp"][m]) & (ci[sd["s_outer"][m]] == sd["s_tp"][m])]
                m = m[rng.random(len(m)) < 0.15]
                for s in m:
                    tp = sd["s_tp"][s]
                    key = (np.int64(e) << 32) | np.int64(tp)
                    j = np.searchsorted(pks, key)
                    if j >= len(pks) or pks[j] != key:
                        continue
                    q = po[j]
                    if abs(sd["p_d0"][q]) > 0.005 or sd["p_pt"][q] < 2:
                        continue
                    p = np.array([sd["s_rinv"][s], sd["s_phi0"][s], sd["s_t"][s], sd["s_z0"][s]])
                    rows = np.flatnonzero(ci == tp)
                    rows = rows[np.isin(rows, row[reg == sd["s_sector"][s]])]
                    cr, _, _, _ = G.crossings(rt, p[:1], p[1:2], p[2:3], p[3:4])
                    seeds_s = {int(a["surf"][sd["s_inner"][s]]), int(a["surf"][sd["s_outer"][s]])}
                    keep = []
                    for S in range(1, 12):
                        if not cr[0, S] or S in seeds_s:
                            continue
                        rr = rows[(a["surf"][rows] == S) & ((S <= 6) | (np.sign(a["z"][rows]) == np.sign(p[2])))]
                        if not len(rr):
                            continue
                        n = len(rr)
                        u, _, _ = G.residuals(np.full(n, S), a["ps"][rr], a["x"][rr], a["y"][rr], a["z"][rr], a["r"][rr],
                                              a["phi"][rr], a["strip"][rr], a["flip"][rr], np.full(n, p[0]),
                                              np.full(n, p[1]), np.full(n, p[2]), np.full(n, p[3]),
                                              alpha_sign=alpha_sign)
                        keep.append(rr[np.argmin(np.abs(u))])
                    if len(keep) < 2:
                        continue
                    keep = np.array(keep)
                    pj = {k: a[k][keep] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
                    pj["surf"] = a["surf"][keep]
                    pj["t"] = p[2]
                    sr = np.array([sd["s_inner"][s], sd["s_outer"][s]])
                    ss = {k: a[k][sr] for k in ("ps", "tilt", "z", "r", "phi")}
                    ss["surf"] = a["surf"][sr]
                    ss["t"] = p[2]
                    truth = np.array([sd["p_charge"][q] * G.C_B / sd["p_pt"][q], sd["p_phi0"][q],
                                      np.sinh(sd["p_eta"][q]), sd["p_z0"][q]])
                    tracks.append((p, ss, pj, truth, float(sd["p_pt"][q]), float(sd["p_eta"][q])))
                if len(tracks) >= NTRK:
                    return tracks, rt
    return tracks, rt


def evaluate(tracks, mat, alpha_sign):
    out = []
    for p, ss, pj, truth, pt, eta in tracks:
        try:
            K, P, pc, V = FM.model_KP(p, G.C_B / abs(p[0]), ss, pj, mat, alpha_sign, want_v=True)
        except np.linalg.LinAlgError:
            continue
        x, _ = FM.x_of(pj, p, alpha_sign)
        res = truth - (p + K @ x)
        res[1] = G.wrap(res[1])
        pull = res / np.sqrt(np.maximum(np.diag(V), 1e-30))
        out.append(np.r_[pull, float(x @ P @ x), len(x), pt, eta])
    return np.array(out)


def summary(o):
    r = {}
    for name, lo, hi in (("pt2-4", 2, 4), ("pt4-10", 4, 10), ("pt10+", 10, 1e9)):
        m = (o[:, 6] >= lo) & (o[:, 6] < hi)
        if m.sum() < 30:
            continue
        exp = np.median(stats.chi2.ppf(0.5, o[m, 5]) / o[m, 5])
        r[name] = {"n": int(m.sum()), "pull_rinv": C.core(o[m, 0]), "pull_phi0": C.core(o[m, 1]),
                   "pull_t": C.core(o[m, 2]), "pull_z0": C.core(o[m, 3]),
                   "chi2ndf_over_exp": float(np.median(o[m, 4] / o[m, 5]) / exp)}
    return r


def loss(s, part):
    v = s.get(part)
    if v is None:
        return 1e9
    return sum(np.log(v[k]) ** 2 for k in ("pull_phi0", "pull_t", "pull_z0", "chi2ndf_over_exp"))


def main():
    alpha_sign = float(np.load(os.path.join(C.OUT, f"windows{C.WIN}.npz"))["alpha_sign"])
    tracks, rt = sample_tracks(alpha_sign)
    print("tracks", len(tracks), flush=True)
    mat = FM.Material(rt)
    grid = []
    for noise, ot, inner in itertools.product((1.0, 1.25, 1.5, 2.0), (1.0, 1.5, 2.0, 3.0, 4.0), (1.0, 2.0)):
        FM.SCALE.update(noise=noise, ot=ot, inner=inner)
        s = summary(evaluate(tracks, mat, alpha_sign))
        L = loss(s, "pt2-4") + loss(s, "pt10+")
        grid.append({"noise": noise, "ot": ot, "inner": inner, "loss": L, "summary": s})
        print(f"noise {noise} ot {ot} inner {inner}: loss {L:.3f} ",
              {k: {kk: round(vv, 2) for kk, vv in v.items()} for k, v in s.items()}, flush=True)
    best = min(grid, key=lambda g: g["loss"])
    nominal = grid[0]
    json.dump({"grid": grid, "best": best, "nominal": nominal}, open(os.path.join(C.OUT, "calib.json"), "w"), indent=1)
    print("BEST", best["noise"], best["ot"], best["inner"], best["loss"], flush=True)


if __name__ == "__main__":
    main()
