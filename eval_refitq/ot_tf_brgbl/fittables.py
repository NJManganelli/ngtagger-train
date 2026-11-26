"""Stage 4: coefficient sets for the seeded broken-line fit, built from training tracks (PLAN.md section 5).

  python -B fittables.py build       -> out/fittab.pkl (sums of K, P per key), out/fit_calib.json (pull check)

Key = (seed type, pattern, |eta| bin of 0.1, pT class, z0 class), in the eta > 0 frame (mirror: v coordinates and
the tan lambda, z0 parameters flip sign). Pattern = sum over projection surfaces S of c_S 3^S, c_S = 0 none, 1 u only
(2S), 2 u and v (PS). A set from training tracks needs >= 20 tracks (position-genuine seeds with their nearest own
stub on each surface that has one in the window); other keys get a set computed by the model at the key's centre.
"""
from __future__ import annotations

import json
import os
import pickle
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import fitmodel as FM
from own_resid import stub_arrays, build_rtable

PT_EDGES = np.array([0.0, 3.0, 5.0, 10.0, 1e9])
PT_REP = (2.4, 3.8, 6.8, 15.0)
Z0_EDGES = np.array([-1e9, -5.0, 0.0, 5.0, 1e9])
Z0_REP = (-10.0, -2.5, 2.5, 10.0)
NETA = 24
MIN_TRACKS = 20
SEED_SURF = np.array([[1, 2], [2, 3], [3, 4], [5, 6], [7, 8], [9, 10], [1, 7], [2, 7]])
TAB = os.path.join(C.OUT, f"fittab{C.T}.pkl")


def key_parts(seed, t, rinv, z0, pattern):
    eta = np.arcsinh(t)
    eb = np.minimum((np.abs(eta) / 0.1).astype(np.int64), NETA - 1)
    pb = np.clip(np.searchsorted(PT_EDGES, G.C_B / np.maximum(np.abs(rinv), 1e-9), side="right") - 1, 0, 3)
    zb = np.clip(np.searchsorted(Z0_EDGES, z0 * np.sign(t), side="right") - 1, 0, 3)
    return seed, pattern, eb, pb, zb


def pattern_layout(pattern):
    """[(surface, has v)] in surface order, and the v-coordinate positions (for the mirror)."""
    lay, vpos, i = [], [], 0
    for S in range(1, 12):
        c = (pattern // 3 ** S) % 3
        if c == 0:
            continue
        lay.append((S, c == 2))
        i += 1
        if c == 2:
            vpos.append(i)
            i += 1
    return lay, np.array(vpos, np.int64), i


def mirror(K, P, vpos, neg):
    """K, P in the eta > 0 frame (neg: the track has eta < 0)."""
    if not neg:
        return K, P
    sx = np.ones(P.shape[0])
    sx[vpos] = -1
    sp = np.array([1.0, 1.0, -1.0, -1.0])
    return sp[:, None] * K * sx[None, :], sx[:, None] * P * sx[None, :]


class Material1:
    _m = None

    @classmethod
    def get(cls):
        if cls._m is None:
            cls._m = FM.Material(build_rtable())
        return cls._m


def synth_stub(S, ps_flag, p, rt):
    rinv, phi0, t, z0 = p
    if S <= 6:
        r = G.BARREL_RREF[S]
        for _ in range(2):
            z = float(G.z_at_r(r, z0, t, rinv))
            z = float(np.clip(z, -G.ZMAX[S] + 0.5, G.ZMAX[S] - 0.5))
            r = float(rt.r(S, abs(z)))
        z = float(np.clip(G.z_at_r(r, z0, t, rinv), -G.ZMAX[S] + 0.5, G.ZMAX[S] - 0.5))
        tilt = S in FM.FLAT_ZMAX and abs(z) > FM.FLAT_ZMAX[S]
        ps = S <= 3
    else:
        z = float(np.sign(t) * G.DISC_Z[S])
        r = G.r_at_z(z, z0, t, rinv)
        lo, hi = G.DISC_R[S]
        r = float(np.clip(np.nan_to_num(r, nan=(lo + hi) / 2), lo + 0.5, hi - 0.5))
        tilt = False
        ps = bool(ps_flag)
    ph = float(G.phi_at_r(r, phi0, rinv))
    return dict(surf=S, ps=ps, tilt=tilt, r=r, z=z, phi=ph, x=r * np.cos(ph), y=r * np.sin(ph), strip=509.5,
                flip=False)


def stack(stubs, t):
    out = {k: np.array([s[k] for s in stubs]) for k in stubs[0]}
    out["t"] = t
    return out


def model_set(key, rt, alpha_sign):
    """The model's K, P at the key's centre (eta > 0 frame), both charges averaged."""
    seed, pattern, eb, pb, zb = key
    eta = (eb + 0.5) * 0.1
    t = float(np.sinh(eta))
    pt = PT_REP[pb]
    z0 = Z0_REP[zb]
    lay, _, m = pattern_layout(pattern)
    Ks, Ps = [], []
    for q in (1, -1):
        p = np.array([q * G.C_B / pt, 0.0, t, z0])
        ss = [synth_stub(int(S), S <= 3 or (S >= 7), p, rt) for S in SEED_SURF[seed]]
        ps_ = [synth_stub(S, hv, p, rt) for S, hv in lay]
        for st, (S, hv) in zip(ps_, lay):
            st["ps"] = hv
        K, P, _ = FM.model_KP(p, pt, stack(ss, t), stack(ps_, t), Material1.get(), alpha_sign)
        Ks.append(K); Ps.append(P)
    return 0.5 * (Ks[0] + Ks[1]), 0.5 * (Ps[0] + Ps[1])


class Table:
    def __init__(self, path=TAB):
        d = pickle.load(open(path, "rb"))
        self.sums, self.alpha_sign = d["sums"], d["alpha_sign"]
        FM.SCALE.update(d["scale"])
        self.rinv_sign = d["rinv_sign"]
        self.cache = {}
        self.rt = build_rtable()
        self.n_table = self.n_model = 0

    def get(self, key):
        """(K, P) in the eta > 0 frame and whether it came from training tracks."""
        if key in self.cache:
            return self.cache[key]
        s = self.sums.get(key)
        if s is not None and s[2] >= MIN_TRACKS:
            v = (s[0] / s[2], s[1] / s[2], True)
            self.n_table += 1
        else:
            K, P = model_set(key, self.rt, self.alpha_sign)
            v = (K, P, False)
            self.n_model += 1
        self.cache[key] = v
        return v


_PK = {}


def truth_params(sd, e, tp, rinv_sign):
    k = id(sd)
    if k not in _PK:
        pkey = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
        _PK[k] = (pkey, np.argsort(pkey))
    pkey, o = _PK[k]
    key = (np.asarray(e, np.int64) << 32) | np.asarray(tp, np.int64)
    j = np.minimum(np.searchsorted(pkey[o], key), len(o) - 1)
    ok = pkey[o][j] == key
    jj = o[j]
    P = np.column_stack([rinv_sign * sd["p_charge"][jj] * G.C_B / sd["p_pt"][jj], sd["p_phi0"][jj],
                         np.sinh(sd["p_eta"][jj]), sd["p_z0"][jj]])
    P[~ok] = np.nan
    return P, sd["p_pt"][jj], ok


def apply_calibration():
    """Set the per-part scales from calib.json (the chosen grid point), if present."""
    p = os.path.join(C.OUT, "calib.json")
    if os.path.exists(p):
        b = json.load(open(p))["best"]
        FM.SCALE.update(noise=b["noise"], ot=b["ot"], inner=b["inner"])
    return dict(FM.SCALE)


def build():
    scale = apply_calibration()
    print("scales", scale, flush=True)
    alpha_sign = float(np.load(os.path.join(C.OUT, f"windows{C.WIN}.npz"))["alpha_sign"])
    rt = build_rtable()
    mat = FM.Material(rt)
    sums = {}
    calib = {k: [] for k in ("seed", "eta", "pt", "pull0", "pull1", "pull2", "pull3", "chi2", "ndf", "res0", "res1",
                             "res2", "res3", "sres0", "sres1", "sres2", "sres3")}
    rng = np.random.default_rng(3)
    # rinv sign convention from genuine seeds: sign(seed rinv * particle charge)
    sg = []
    for sample, f in C.ROLES["train"][:1]:
        _PK.clear()
        sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
        g = sd["s_tp"] >= 0
        P, pt, ok = truth_params(sd, sd["s_ev"][g], sd["s_tp"][g], 1.0)
        sg.append(np.sign(sd["s_rinv"][g][ok] * P[ok, 0]))
    rinv_sign = float(np.sign(np.median(np.concatenate(sg))))
    print("rinv sign convention", rinv_sign, flush=True)
    t0 = time.time()
    ntrk = 0
    for sample, f in C.ROLES["train"]:
        _PK.clear()
        sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
        cd = dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{f:02d}.npz")))
        own = cd["lab_own"].astype(bool)
        xi = cd["c_x_idx"]
        # nearest own candidate per crossing
        oc = np.flatnonzero(own)
        oc = oc[np.lexsort((cd["c_rank"][oc], xi[oc]))]
        first = np.r_[True, xi[oc][1:] != xi[oc][:-1]]
        oc = oc[first]
        seed_of = cd["x_seed_idx"][xi[oc]]
        order = np.argsort(seed_of, kind="stable")
        oc, seed_of = oc[order], seed_of[order]
        useeds, start = np.unique(seed_of, return_index=True)
        ends = np.r_[start[1:], len(oc)]
        nev = len(sd["ids"])
        evs = None
        for e0 in range(0, nev, 10):
            evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
            for jj, ev in enumerate(evs):
                e = e0 + jj
                a = stub_arrays(ev["stub"])
                ci = a["ci"]
                sel = np.flatnonzero(sd["s_ev"][useeds] == e)
                for q in sel:
                    s = useeds[q]
                    tp = sd["s_tp"][s]
                    inn, out = sd["s_inner"][s], sd["s_outer"][s]
                    if tp < 0 or ci[inn] != tp or ci[out] != tp:
                        continue
                    cands = oc[start[q]:ends[q]]
                    if len(cands) < 2:
                        continue
                    if rng.random() > 0.6:      # subsample for time
                        continue
                    p = np.array([sd["s_rinv"][s], sd["s_phi0"][s], sd["s_t"][s], sd["s_z0"][s]])
                    pt = G.C_B / max(abs(p[0]), 1e-9)
                    surfs = cd["x_surf"][xi[cands]].astype(int)
                    o2 = np.argsort(surfs)
                    cands, surfs = cands[o2], surfs[o2]
                    rows = cd["c_row"][cands]
                    pj = {k: a[k][rows] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
                    pj["surf"] = surfs
                    pj["t"] = p[2]
                    sr = np.array([inn, out])
                    ss = {k: a[k][sr] for k in ("ps", "tilt", "z", "r", "phi")}
                    ss["surf"] = a["surf"][sr]
                    ss["t"] = p[2]
                    try:
                        K, P, pc, V = FM.model_KP(p, pt, ss, pj, mat, alpha_sign, want_v=True)
                    except np.linalg.LinAlgError:
                        continue
                    x, _ = FM.x_of(pj, p, alpha_sign)
                    pattern = int(sum((2 if pj["ps"][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
                    key = tuple(int(v) for v in key_parts(sd["s_seed"][s], p[2], p[0], p[3], pattern))
                    _, vpos, m = pattern_layout(pattern)
                    Km, Pm = mirror(K, P, vpos, p[2] < 0)
                    acc = sums.get(key)
                    if acc is None:
                        sums[key] = [Km.copy(), Pm.copy(), 1]
                    else:
                        acc[0] += Km; acc[1] += Pm; acc[2] += 1
                    ntrk += 1
                    # calibration check: per-track estimate vs truth
                    Ptru, tpt, ok = truth_params(sd, [e], [tp], rinv_sign)
                    if not ok[0]:
                        continue
                    d = K @ x
                    est = p + d
                    res = Ptru[0] - est
                    res[1] = G.wrap(res[1])
                    sres = Ptru[0] - p
                    sres[1] = G.wrap(sres[1])
                    # posterior covariance (no extra pass: V = C_dd - K C_xd); recompute C_dd cheaply via K, P
                    calib["seed"].append(sd["s_seed"][s]); calib["eta"].append(np.arcsinh(p[2])); calib["pt"].append(tpt[0])
                    calib["chi2"].append(float(x @ P @ x)); calib["ndf"].append(len(x))
                    for i in range(4):
                        calib[f"res{i}"].append(res[i]); calib[f"sres{i}"].append(sres[i])
                        calib[f"pull{i}"].append(res[i] / np.sqrt(max(V[i, i], 1e-30)))
            print(f"{sample} f{f:02d}: events {e0 + len(evs)}/{nev}, tracks {ntrk}, keys {len(sums)}, "
                  f"{time.time() - t0:.0f} s", flush=True)
    pickle.dump({"sums": sums, "alpha_sign": alpha_sign, "rinv_sign": rinv_sign, "scale": scale}, open(TAB, "wb"))
    cal = {k: np.asarray(v) for k, v in calib.items()}
    np.savez_compressed(os.path.join(C.OUT, f"fit_calib{C.T}.npz"), **cal)
    n20 = sum(1 for v in sums.values() if v[2] >= MIN_TRACKS)
    print(f"keys {len(sums)}, with >= {MIN_TRACKS} tracks {n20}, tracks in those "
          f"{sum(v[2] for v in sums.values() if v[2] >= MIN_TRACKS)} of {ntrk}", flush=True)
    chi = cal["chi2"] / cal["ndf"]
    print("chi2/ndf median", np.median(chi), "mean", chi.mean(), flush=True)
    for reg, m in (("barrel |eta|<1", np.abs(cal["eta"]) < 1), ("forward |eta|>1.3", np.abs(cal["eta"]) > 1.3)):
        for lo, hi in ((2, 4), (4, 10), (10, 1e9)):
            mm = m & (cal["pt"] >= lo) & (cal["pt"] < hi)
            print(reg, f"pT {lo}-{hi}", int(mm.sum()), "pull cores",
                  [round(C.core(cal[f"pull{i}"][mm]), 3) for i in range(4)],
                  "chi2/ndf median", round(float(np.median(chi[mm])), 3) if mm.any() else None, flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        build()
