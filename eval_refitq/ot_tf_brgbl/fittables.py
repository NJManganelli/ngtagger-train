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
ETAW = 0.1
NETA = 24
MIN_TRACKS = 20
SEED_SURF = np.array([[1, 2], [2, 3], [3, 4], [5, 6], [7, 8], [9, 10], [1, 7], [2, 7]])
# phase 3 (PLAN.md phase-3 addendum P2): table variants by environment, stored in the table and restored on loading:
#   OTF_FIT_TAG   name suffix of the table (fittab<T><tag>.pkl)
#   OTF_FIT_ETAW  |eta| bin width (0.1 today)
#   OTF_FIT_Z0BITS z0 classes: 2 = today's fixed edges (-5, 0, 5 cm); 3 = the octiles of z0 x sign(eta) of the
#                 training tracks, model sets at each class's median
FIT_TAG = os.environ.get("OTF_FIT_TAG", "")
# OTF_FIT_RBITS=1: the key gains the radius bits of the barrel stubs (seed inner, seed outer, then projected L1-L6):
# a stub's bit = its radius above the layer's median radius at its |z| (geom.RTable); 8 bits (phase 3, deviation 20)
RBITS = os.environ.get("OTF_FIT_RBITS", "") == "1"
# OTF_FIT_QBIT=1: the key gains the charge (the sign of the seed's 1/R); the sets are then made per charge instead of
# averaged over both, which cancels the charge-odd coefficients (phase 3, deviation 22)
QBIT = os.environ.get("OTF_FIT_QBIT", "") == "1"
# OTF_FIT_FIELD=1: the build fits the field correction (phase 3, deviation 23): per (seed type, |eta| bin of 0.1)
# 1/R <- 1/R / (1 + b) and phi0 <- phi0 - a * 1/R after the fit
FIELD = os.environ.get("OTF_FIT_FIELD", "") == "1"
F_ETAW, F_NETA, F_MIN = 0.1, 24, 100


def fit_field(cal, method="ls"):
    """(b, a) per (seed type, |eta| bin): least squares through 0 of (fit - truth) against truth 1/R, iteratively
    clipped at the 2 / 98 % points of the residual about the slope ("ls"); or the medians of the ratios
    (fit - truth) / truth 1/R ("median", deviation 28)."""
    seed = cal["seed"].astype(np.int64)
    eb = np.minimum((np.abs(cal["eta"]) / F_ETAW).astype(np.int64), F_NETA - 1)
    t0, e0 = cal["tru0"], cal["est0"]
    d1 = G.wrap(cal["est1"] - cal["tru1"])
    out = np.zeros((8, F_NETA, 2))
    nused = np.zeros((8, F_NETA), np.int64)

    def ls(m):
        if method == "median":
            return [float(np.median(e0[m] / t0[m]) - 1), float(np.median(d1[m] / t0[m]))]
        res = []
        x = t0[m]
        for y in (e0[m] - t0[m], d1[m]):
            beta = 0.0
            for _ in range(4):                  # clipped on the residual about the current slope
                r = y - beta * x
                lo, hi = np.quantile(r, [0.02, 0.98])
                k = (r >= lo) & (r <= hi)
                beta = float(np.sum(y[k] * x[k]) / max(np.sum(x[k] ** 2), 1e-30))
            res.append(beta)
        return res
    for s in range(8):
        for e in range(F_NETA):
            m = (seed == s) & (eb == e)
            if m.sum() < F_MIN:
                m = eb == e
            de = 1
            while m.sum() < F_MIN and de < F_NETA:
                m = np.abs(eb - e) <= de
                de += 1
            out[s, e] = ls(m)
            nused[s, e] = int(m.sum())
    return out, nused


def field_correct(params, seed, fcorr):
    """The field correction applied to fitted (1/R, phi0, tan lambda, z0) [n, 4] of seed types seed [n]."""
    if fcorr is None:
        return params
    eb = np.minimum((np.abs(np.arcsinh(params[:, 2])) / F_ETAW).astype(np.int64), F_NETA - 1)
    b, a = fcorr[seed, eb, 0], fcorr[seed, eb, 1]
    out = params.copy()
    out[:, 0] = params[:, 0] / (1 + b)
    out[:, 1] = G.wrap(params[:, 1] - a * out[:, 0])
    return out
TAB = os.path.join(C.OUT, f"fittab{C.T}{FIT_TAG}.pkl")
_ETAW_BUILD = float(os.environ.get("OTF_FIT_ETAW", "0.1"))
_Z0BITS_BUILD = int(os.environ.get("OTF_FIT_Z0BITS", "2"))


def set_binning(etaw, z0_edges, z0_rep):
    global ETAW, NETA, Z0_EDGES, Z0_REP
    ETAW = float(etaw)
    NETA = int(round(2.4 / ETAW))
    Z0_EDGES = np.asarray(z0_edges, float)
    Z0_REP = tuple(float(x) for x in z0_rep)


def key_parts(seed, t, rinv, z0, pattern):
    eta = np.arcsinh(t)
    eb = np.minimum((np.abs(eta) / ETAW).astype(np.int64), NETA - 1)
    pb = np.clip(np.searchsorted(PT_EDGES, G.C_B / np.maximum(np.abs(rinv), 1e-9), side="right") - 1, 0, 3)
    zb = np.clip(np.searchsorted(Z0_EDGES, z0 * np.sign(t), side="right") - 1, 0, len(Z0_REP) - 1)
    return seed, pattern, eb, pb, zb


def radius_bits(seed_surf, seed_r, seed_z, proj_surf, proj_r, proj_z, rt):
    """The 8 radius bits of a track (seed inner, seed outer, projected L1-L6); 0 for disc stubs and absent layers."""
    bits = 0
    for k in range(2):
        S = int(seed_surf[k])
        if S <= 6 and seed_r[k] > rt.r(S, abs(seed_z[k])):
            bits |= 1 << k
    for S, r, z in zip(proj_surf, proj_r, proj_z):
        S = int(S)
        if S <= 6 and r > rt.r(S, abs(z)):
            bits |= 1 << (1 + S)
    return bits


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


def model_set(key, rt, alpha_sign, charges=None):
    """The model's K, P at the key's centre (eta > 0 frame), both charges averaged (with the charge bit: the key's
    charge, unless `charges` says otherwise)."""
    seed, pattern, eb, pb, zb = key[:5]
    qs = charges or ((1, -1) if not QBIT else ((1,) if key[-1] == 1 else (-1,)))
    eta = (eb + 0.5) * ETAW
    t = float(np.sinh(eta))
    pt = PT_REP[pb]
    z0 = Z0_REP[zb]
    lay, _, m = pattern_layout(pattern)
    Ks, Ps = [], []
    for q in qs:
        p = np.array([q * G.C_B / pt, 0.0, t, z0])
        ss = [synth_stub(int(S), S <= 3 or (S >= 7), p, rt) for S in SEED_SURF[seed]]
        for st in ss:                        # the strip angle of a model set's disc seed stub: its rms (phase 3, M1)
            st["alpha"] = FM.ALPHA_RMS_CM / st["r"] if st["surf"] >= 7 else 0.0
        ps_ = [synth_stub(S, hv, p, rt) for S, hv in lay]
        for st, (S, hv) in zip(ps_, lay):
            st["ps"] = hv
        sst = stack(ss, t)
        sst["seed"] = int(seed)
        K, P, _ = FM.model_KP(p, pt, sst, stack(ps_, t), Material1.get(), alpha_sign)
        Ks.append(K); Ps.append(P)
    return np.mean(Ks, 0), np.mean(Ps, 0)


class Table:
    def __init__(self, path=TAB):
        d = pickle.load(open(path, "rb"))
        self.sums, self.alpha_sign = d["sums"], d["alpha_sign"]
        FM.SCALE.update(d["scale"])
        b = d.get("binning", {"etaw": 0.1, "z0_edges": [-1e9, -5.0, 0.0, 5.0, 1e9], "z0_rep": [-10.0, -2.5, 2.5, 10.0]})
        set_binning(b["etaw"], b["z0_edges"], b["z0_rep"])
        FM.SEED_ALPHA = bool(d.get("seed_alpha", False))
        FM.PRIOR = d.get("prior", "model")
        FM.DISC_RC = bool(d.get("disc_rc", False))
        global RBITS, QBIT
        RBITS = bool(d.get("rbits", False))
        QBIT = bool(d.get("qbit", False))
        FM.ALPHA_SIGN = self.alpha_sign
        self.config = {"binning": b, "seed_alpha": FM.SEED_ALPHA, "prior": FM.PRIOR, "rbits": RBITS, "disc_rc": FM.DISC_RC,
                       "qbit": QBIT}
        self.rinv_sign = d["rinv_sign"]
        self.fcorr = d.get("fcorr")
        self.config["field"] = self.fcorr is not None
        # with the charge bit: a key whose own charge has under MIN_TRACKS training tracks takes the two charges'
        # training set together (the charge-averaged set of the key without the bit) before a model set (deviation 25)
        self.qfall = bool(d.get("qfall", False)) and QBIT
        self.config["qfall"] = self.qfall
        # with the charge bit: seed types whose sets always average the two charges (deviation 29)
        self.qavg = set(int(x) for x in d.get("qavg_seeds", ())) if QBIT else set()
        self.config["qavg_seeds"] = sorted(self.qavg)
        self.cache = {}
        self.rt = build_rtable()
        self.n_table = self.n_model = 0

    def get(self, key):
        """(K, P) in the eta > 0 frame and whether it came from training tracks."""
        if key in self.cache:
            return self.cache[key]
        s = self.sums.get(key)
        avg = bool(self.qavg) and int(key[0]) in self.qavg
        o = self.sums.get(key[:-1] + (-key[-1],)) if (self.qfall or avg) else None
        n2 = (s[2] if s is not None else 0) + (o[2] if o is not None else 0)
        if avg:
            both = [x for x in (s, o) if x is not None]
            if n2 >= MIN_TRACKS:
                v = (sum(x[0] for x in both) / n2, sum(x[1] for x in both) / n2, True)
                self.n_table += 1
            else:
                K, P = model_set(key, self.rt, self.alpha_sign, charges=(1, -1))
                v = (K, P, False)
                self.n_model += 1
        elif s is not None and s[2] >= MIN_TRACKS:
            v = (s[0] / s[2], s[1] / s[2], True)
            self.n_table += 1
        elif self.qfall and n2 >= MIN_TRACKS:
            both = [x for x in (s, o) if x is not None]
            v = (sum(x[0] for x in both) / n2, sum(x[1] for x in both) / n2, True)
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


def z0_octiles():
    """Phase 3, P2.1: 8 classes of z0 x sign(eta), the octiles of the position-genuine prompt seeds of the training
    files; each class's median as its representative."""
    w = []
    for sample, f in C.ROLES["train"]:
        sd = np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz"))
        g = sd["s_tp"] >= 0
        w.append((sd["s_z0"] * np.sign(sd["s_t"]))[g])
    w = np.concatenate(w)
    q = np.quantile(w, np.linspace(0, 1, 9))
    edges = np.r_[-1e9, q[1:-1], 1e9]
    rep = [float(np.median(w[(w >= lo) & (w < hi)])) for lo, hi in zip(edges[:-1], edges[1:])]
    return edges, rep


def build():
    scale = apply_calibration()
    print("scales", scale, flush=True)
    alpha_sign = float(np.load(os.path.join(C.OUT, f"windows{C.WIN}.npz"))["alpha_sign"])
    FM.ALPHA_SIGN = alpha_sign
    if _Z0BITS_BUILD == 3:
        edges, rep = z0_octiles()
    else:
        edges, rep = [-1e9, -5.0, 0.0, 5.0, 1e9], [-10.0, -2.5, 2.5, 10.0]
    set_binning(_ETAW_BUILD, edges, rep)
    binning = {"etaw": ETAW, "z0_edges": [float(x) for x in Z0_EDGES], "z0_rep": list(Z0_REP)}
    print("binning", binning, "seed alpha", FM.SEED_ALPHA, flush=True)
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
                    ss["alpha"] = np.where(ss["surf"] >= 7, G.strip_alpha(a["strip"][sr], a["flip"][sr], a["x"][sr],
                                                                          a["y"][sr], a["z"][sr]), 0.0)
                    ss["seed"] = int(sd["s_seed"][s])
                    try:
                        K, P, pc, V = FM.model_KP(p, pt, ss, pj, mat, alpha_sign, want_v=True)
                    except np.linalg.LinAlgError:
                        continue
                    x, _ = FM.x_of(pj, p, alpha_sign)
                    pattern = int(sum((2 if pj["ps"][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
                    key = tuple(int(v) for v in key_parts(sd["s_seed"][s], p[2], p[0], p[3], pattern))
                    if RBITS:
                        key = key + (radius_bits(ss["surf"], ss["r"], ss["z"], surfs, pj["r"], pj["z"], rt),)
                    if QBIT:
                        key = key + (1 if p[0] > 0 else -1,)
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
                    if FIELD:                   # the field fit's inputs (phase 3, M3)
                        for k, v in (("tru0", Ptru[0][0]), ("est0", est[0]), ("tru1", Ptru[0][1]), ("est1", est[1])):
                            calib.setdefault(k, []).append(v)
                    for i in range(4):
                        calib[f"res{i}"].append(res[i]); calib[f"sres{i}"].append(sres[i])
                        calib[f"pull{i}"].append(res[i] / np.sqrt(max(V[i, i], 1e-30)))
            print(f"{sample} f{f:02d}: events {e0 + len(evs)}/{nev}, tracks {ntrk}, keys {len(sums)}, "
                  f"{time.time() - t0:.0f} s", flush=True)
    cal = {k: np.asarray(v) for k, v in calib.items()}
    fcorr = None
    if FIELD:
        fcorr, fn = fit_field(cal)
        print("field correction b [%] of L1L2 by |eta| bin:", np.round(fcorr[0, :, 0] * 100, 2), flush=True)
        print("field correction a [cm] of L1L2 by |eta| bin:", np.round(fcorr[0, :, 1], 3), flush=True)
        print("tracks per bin (min, median)", int(fn.min()), int(np.median(fn)), flush=True)
    pickle.dump({"sums": sums, "alpha_sign": alpha_sign, "rinv_sign": rinv_sign, "scale": scale, "binning": binning,
                 "seed_alpha": FM.SEED_ALPHA, "prior": FM.PRIOR, "rbits": RBITS, "disc_rc": FM.DISC_RC, "qbit": QBIT,
                 "fcorr": fcorr}, open(TAB, "wb"))
    if FIELD:                            # the pulls below after the correction (res and pull of 1/R and phi0)
        pc = field_correct(np.column_stack([cal["est0"], cal["est1"], np.sinh(cal["eta"]), np.zeros(len(cal["eta"]))]),
                           cal["seed"].astype(np.int64), fcorr)
        for i, new in ((0, cal["tru0"] - pc[:, 0]), (1, G.wrap(cal["tru1"] - pc[:, 1]))):
            old = cal[f"res{i}"]                        # pull = res / sigma: rescaled by the new residual
            cal[f"pull{i}"] = cal[f"pull{i}"] * np.where(old != 0, new / np.where(old == 0, 1, old), 1)
            cal[f"res{i}"] = new
    # phase-3 tables keep their calibration apart: fit_calib_p3<tag>.npz (fit_calib<T>.npz is the phase-2 chain's)
    np.savez_compressed(os.path.join(C.OUT, f"fit_calib_p3{FIT_TAG}.npz" if FIT_TAG else f"fit_calib{C.T}.npz"), **cal)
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
