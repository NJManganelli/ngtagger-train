"""OT covariance bits pre-study: shared helpers. Plan: doc-archive/br-gbl/OT_COVARIANCE_BITS.md.

Per-track arrays come from the chain's per-track tables (direct_regression_bdt/tables/<sample>_fNN.npz: OT track word,
truth, ids). Truth is used for e = OT - truth (fits on training files, evaluation on held-out files) and nothing else.
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("DRB_SPLIT", "mixed")
SRC = os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt")
sys.path.insert(0, SRC)

import numpy as np  # noqa: E402
from scipy.optimize import minimize  # noqa: E402
from scipy.special import gammaln  # noqa: E402

import drb  # noqa: E402
import fitc  # noqa: E402
import fu2  # noqa: E402
from drb import FC  # noqa: E402

assert os.environ.get("DRB_SPLIT") == "mixed", "file roles must be the mixed split"
OUT = "/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits"
EV = os.path.join(drb.OUT, "eval")
TPKL = os.path.join(EV, "cmb_AAAA_OT_BRGBL_tables.pkl")
CAL = os.path.join(OUT, "calib.pkl")
ROLES = {"train": drb.SPLIT["train"] + drb.SPLIT["train_htt"], "val": drb.SPLIT["val"], "val_htt": drb.SPLIT["val_htt"],
         "test": drb.SPLIT["test"], "test_htt": drb.SPLIT["test_htt"]}
SETS = {"val": ["val", "val_htt"], "test": ["test", "test_htt"]}
FORBIDDEN = {("ttbar", 4), ("ttbar", 6), ("htt", 7), ("htt", 8)}
for _r, _fs in ROLES.items():
    assert not (set(_fs) & FORBIDDEN), f"role {_r} lists a file that must never be read"
PT4 = np.array([2.0, 3.0, 5.0, 10.0])
N_ETA = 26
NTB = N_ETA * 4
PN = ["d0", "z0", "1/R", "phi0", "tanL"]
NU_GRID = [1.5, 2.0, 3.0, 4.0, 6.0, 10.0, 30.0]
NMIN_CODE = 50          # training tracks per (table bin, code) group
NMIN_SMOOTH = 300       # training tracks per group of the smooth "predicted spread" model
CHI2_COLS = [drb.OT_FEAT.index(c) for c in ("ot_chi2XYRed", "ot_chi2ZRed", "ot_chi2BendRed")]


def wd_guard():
    st = os.statvfs("/Volumes/WDMac")
    gb = st.f_bavail * st.f_frsize / 1e9
    if gb < 5.0:
        raise SystemExit(f"WDMac free {gb:.1f} GB < 5 GB: not starting")
    os.makedirs(OUT, exist_ok=True)
    return gb


# ------------------------------------------------------------------------------------------------ per-track arrays
def load_tracks(files, AB):
    parts = []
    for sample, f in files:
        assert (sample, f) not in FORBIDDEN
        d = np.load(drb.table_path(sample, f))
        parts.append({"ot": d["ot"].astype(np.float64), "truth": d["truth"].astype(np.float64),
                      "ids": d["ids"].astype(np.float64), "sample": np.full(len(d["ot"]), 0 if sample == "ttbar" else 1, np.int8)})
    T = {k: np.concatenate([p_[k] for p_ in parts]) for k in parts[0]}
    return derive(T, AB)


def derive(T, AB):
    """Adds: matched, e [n, 5] (OT - truth, order d0 z0 1/R phi0 tanL), table bin, bin sigma (A + B / pT^2), own sigma
    (NaN where the covariance is not provided), t = e / bin sigma, hit pattern (int), number of stubs, chi2 terms."""
    ot, tru, ids = T["ot"], T["truth"], T["ids"]
    T["matched"] = tru[:, 0] > 0
    e = ot[:, fitc.OT_COL] - tru[:, fitc.TR_COL]
    e[:, 3] = FC.wrap(e[:, 3])
    T["e"] = e
    pt, eta = ids[:, 3], ids[:, 4]
    eb = np.minimum((np.abs(eta) / 0.1).astype(int), N_ETA - 1)
    pb = np.clip(np.searchsorted(PT4, pt, side="right") - 1, 0, 3)
    T["eb"], T["pb"], T["tb"] = eb, pb, eb * 4 + pb
    A, B = AB
    C = A[eb] + B[eb] / pt[:, None, None] ** 2
    T["sbin"] = np.sqrt(np.einsum("nii->ni", C))
    cov = ot[:, fu2.OT_DIAG]
    T["cov"] = cov
    T["has_cov"] = (cov > 0).all(1) & np.isfinite(cov).all(1)
    T["sown"] = np.sqrt(np.where(cov > 0, cov, np.nan))
    T["t"] = e / T["sbin"]
    T["hitpat"] = sum(ot[:, drb.OT_FEAT.index(f"ot_hitPattern_bit{b}")].astype(np.int64) << b for b in range(7))
    T["nstub"] = ot[:, drb.OT_FEAT.index("ot_nStubs")].astype(np.int64)
    T["chi2"] = ot[:, CHI2_COLS]
    return T


# ------------------------------------------------------------------------------------------------ Student-t
def tconst(nu):
    return gammaln(nu / 2) - gammaln((nu + 1) / 2) + 0.5 * np.log(nu * np.pi)


def nll(t, s, nu):
    """Negative log-likelihood (nats) of t under scale s, Student-t with nu degrees of freedom."""
    return np.log(s) + 0.5 * (nu + 1) * np.log1p(t ** 2 / (nu * s ** 2)) + tconst(nu)


def fit_scale(t, nu, it=60):
    t = t[np.isfinite(t)]
    if len(t) == 0:
        return np.nan
    s2 = max((1.4826 * np.median(np.abs(t))) ** 2, 1e-30)
    t2 = t ** 2
    for _ in range(it):
        w = (nu + 1) / (nu + t2 / s2)
        s2 = max(float(np.mean(w * t2)), 1e-30)
    return float(np.sqrt(s2))


def group_scales(g, t, nu, ng):
    """ML scale per group index g in 0 .. ng-1 (NaN where a group has no track) and the track counts."""
    s = np.full(ng, np.nan)
    n = np.bincount(g, minlength=ng)
    order = np.argsort(g, kind="stable")
    gs = g[order]
    starts = np.searchsorted(gs, np.arange(ng))
    ends = np.searchsorted(gs, np.arange(ng), side="right")
    for k in np.flatnonzero(n):
        s[k] = fit_scale(t[order[starts[k]:ends[k]]], nu)
    return s, n


# ------------------------------------------------------------------------------------------------ base scales per table bin
def pooled_groups(eb, pb, nmin, mask):
    """Group of each table bin: the bin itself if it has nmin tracks (of mask), else its |eta| interval (all pT), else
    the |eta| interval widened by neighbours until nmin. -> group id per table bin [NTB] (ids are lists of table bins
    encoded as the smallest table bin of the group's members) and the member lists."""
    tb = eb * 4 + pb
    n_tb = np.bincount(tb[mask], minlength=NTB)
    n_eb = np.bincount(eb[mask], minlength=N_ETA)
    gid = np.full(NTB, -1)
    members = {}
    for b in range(NTB):
        e = b // 4
        if n_tb[b] >= nmin:
            key = ("tb", b)
        elif n_eb[e] >= nmin:
            key = ("eb", e, e)
        else:
            lo = hi = e
            while n_eb[lo:hi + 1].sum() < nmin and (lo > 0 or hi < N_ETA - 1):
                lo, hi = max(lo - 1, 0), min(hi + 1, N_ETA - 1)
            key = ("eb", lo, hi)
        members.setdefault(key, []).append(b)
    keys = sorted(members)
    for i, k in enumerate(keys):
        for b in members[k]:
            gid[b] = i
    return gid, keys


def track_group(gid, keys, eb, pb):
    """Group index per track from the table-bin map."""
    return gid[eb * 4 + pb]


def key_mask(key, eb, tb):
    """Tracks that a group's fit uses: its table bin, or every table bin of its |eta| range (all pT)."""
    if key[0] == "tb":
        return tb == key[1]
    return (eb >= key[1]) & (eb <= key[2])


def scales_by_keys(keys, eb, tb, t, nu, mask):
    return np.array([fit_scale(t[mask & key_mask(k, eb, tb)], nu) for k in keys])


# ------------------------------------------------------------------------------------------------ the smooth model
def fit_smooth(t, X, nu, s0):
    """log s = a + X @ b (X: [n, p] already centred); maximum likelihood, Student-t. -> coefficients [1 + p]."""
    p = X.shape[1]
    A = np.column_stack([np.ones(len(t)), X])
    t2 = t ** 2

    def f(th):
        ls = A @ th
        u = t2 * np.exp(-2 * ls)
        val = np.sum(ls + 0.5 * (nu + 1) * np.log1p(u / nu))
        gr = A.T @ (1 - (nu + 1) * u / (nu + u))
        return val, gr
    th0 = np.r_[np.log(s0), np.zeros(p)]
    r = minimize(f, th0, jac=True, method="L-BFGS-B")
    return r.x


def smooth_design(x, which, j, med, lo, hi):
    """Design matrix of the smooth model for parameter j. x: [n, 5] log own sigma. which: 'own' (own term, linear and
    quadratic) or 'all' (all five linear, own quadratic). Clipped to the training range [lo, hi] per term."""
    xc = np.clip(x, lo, hi) - med
    if which == "own":
        return np.column_stack([xc[:, j], xc[:, j] ** 2])
    return np.column_stack([xc, xc[:, j] ** 2])


class Calib:
    """Everything fitted on training files: nu per parameter, base scale per table bin (pooled), the smooth
    "predicted spread" models per group and parameter, the global log ranges of the own sigma."""

    def fit(self, T):
        m = T["matched"] & np.isfinite(T["t"]).all(1)
        eb, pb, tb = T["eb"], T["pb"], T["tb"]
        self.gid, self.keys = pooled_groups(eb, pb, NMIN_CODE, m)
        g = track_group(self.gid, self.keys, eb, pb)
        self.nu = np.zeros(5)
        self.nll_nu = {}
        for j in range(5):
            best = None
            for nu in NU_GRID:
                s = scales_by_keys(self.keys, eb, tb, T["t"][:, j], nu, m)
                v = float(np.sum(nll(T["t"][m, j], s[g[m]], nu)))
                self.nll_nu[(j, nu)] = v
                if best is None or v < best[0]:
                    best = (v, nu)
            self.nu[j] = best[1]
        self.base = np.column_stack([scales_by_keys(self.keys, eb, tb, T["t"][:, j], self.nu[j], m) for j in range(5)])
        # global log ranges of the own sigma over all OT tracks of the training files (no truth needed)
        lx = np.log(T["sown"])
        ok = T["has_cov"]
        self.lo = np.quantile(lx[ok], 0.001, axis=0)
        self.hi = np.quantile(lx[ok], 0.999, axis=0)
        # smooth models on groups of at least NMIN_SMOOTH matched tracks with a covariance
        ms = m & T["has_cov"]
        self.sgid, self.skeys = pooled_groups(eb, pb, NMIN_SMOOTH, ms)
        self.smooth = {}
        for k, key in enumerate(self.skeys):
            kk = ms & key_mask(key, eb, tb)
            if kk.sum() < 50:
                continue
            xk = lx[kk]
            med = np.median(xk, axis=0)
            lo, hi = np.quantile(xk, 0.005, axis=0), np.quantile(xk, 0.995, axis=0)
            for j in range(5):
                s0 = fit_scale(T["t"][kk, j], self.nu[j])
                for which in ("own", "all"):
                    th = fit_smooth(T["t"][kk, j], smooth_design(xk, which, j, med, lo, hi), self.nu[j], s0)
                    self.smooth[(k, j, which)] = (th, med, lo, hi, s0)
        return self

    def base_scale(self, T):
        g = track_group(self.gid, self.keys, T["eb"], T["pb"])
        return self.base[g]

    def smooth_scale(self, T, which):
        """Per track and parameter: (scale of the smooth model, scale of the same group without own sigma); NaN where the
        track has no covariance or its group has no model."""
        n = len(T["eb"])
        sg = track_group(self.sgid, self.skeys, T["eb"], T["pb"])
        lx = np.log(T["sown"])
        s, s0 = np.full((n, 5), np.nan), np.full((n, 5), np.nan)
        for k in np.unique(sg):
            kk = np.flatnonzero((sg == k) & T["has_cov"])
            for j in range(5):
                mdl = self.smooth.get((k, j, which))
                if mdl is None or not len(kk):
                    continue
                th, med, lo, hi, base0 = mdl
                X = smooth_design(lx[kk], which, j, med, lo, hi)
                s[kk, j] = np.exp(np.column_stack([np.ones(len(kk)), X]) @ th)
                s0[kk, j] = base0
        return s, s0

    def predicted_factor(self, T, which="own"):
        """The "predicted spread" prior factor f = s(own sigma) / s(group), 1 where not available."""
        s, s0 = self.smooth_scale(T, which)
        f = s / s0
        return np.where(np.isfinite(f) & (f > 0), f, 1.0)


# ------------------------------------------------------------------------------------------------ codes and their scales
def scales_grouped(lab, t, nu, nl, it=100):
    """Vectorized Student-t ML scale per label 0 .. nl-1 (EM); labels without tracks get the global scale."""
    t2 = t * t
    n = np.bincount(lab, minlength=nl).astype(np.float64)
    s2g = max((1.4826 * np.median(np.abs(t))) ** 2, 1e-30)
    s2 = np.full(nl, s2g)
    for _ in range(it):
        w = (nu + 1) / (nu + t2 / s2[lab])
        s2 = np.where(n > 0, np.bincount(lab, w * t2, minlength=nl) / np.maximum(n, 1), s2g)
        s2 = np.maximum(s2, 1e-30)
    return np.sqrt(s2), n


def merge_ordered(g, c, ng, nc, nmin=NMIN_CODE):
    """Labels for (group, ordered code): neighbouring codes of one group merge until each label has nmin training
    tracks; an incomplete last label joins the previous one. -> lab [ng, nc], number of labels."""
    cnt = np.zeros((ng, nc), np.int64)
    np.add.at(cnt, (g, c), 1)
    lab = np.zeros((ng, nc), np.int64)
    nl = 0
    for gi in range(ng):
        first, acc = nl, 0
        for ci in range(nc):
            lab[gi, ci] = nl
            acc += cnt[gi, ci]
            if acc >= nmin:
                nl += 1
                acc = 0
        tail = lab[gi] == nl
        if tail.any():
            if nl > first:
                lab[gi, tail] = nl - 1
            else:
                nl += 1
    return lab, nl


class OrderedCode:
    """Scale ratio s(label) / s(group) per (group, ordered code), fitted on training tracks of one parameter."""

    def fit(self, g, c, t, nu, ng, nc, nmin=NMIN_CODE):
        self.lab, nl = merge_ordered(g, c, ng, nc, nmin)
        s_lab, _ = scales_grouped(self.lab[g, c], t, nu, nl)
        s_grp, _ = scales_grouped(g, t, nu, ng)
        self.ratio = s_lab[self.lab] / s_grp[:, None]
        self.nl = nl
        return self

    def __call__(self, g, c):
        return self.ratio[g, c]


class HierCode:
    """Scale ratio s(finest level with nmin training tracks) / s(group) for nested unordered keys; level 0 is the group."""

    def fit(self, levels, t, nu, nmin=NMIN_CODE):
        self.tabs = []
        for k in levels:
            u, inv, cnt = np.unique(k, return_inverse=True, return_counts=True)
            s, _ = scales_grouped(inv, t, nu, len(u))
            self.tabs.append((u, s, cnt))
        return self

    def __call__(self, levels):
        u0, s0, _ = self.tabs[0]
        i0 = np.clip(np.searchsorted(u0, levels[0]), 0, len(u0) - 1)
        ok0 = u0[i0] == levels[0]
        base = np.where(ok0, s0[i0], np.nan)
        cur = base.copy()
        for (u, s, cnt), k in zip(self.tabs[1:], levels[1:]):
            i = np.clip(np.searchsorted(u, k), 0, len(u) - 1)
            ok = (u[i] == k) & (cnt[i] >= NMIN_CODE)
            cur = np.where(ok, s[i], cur)
        r = cur / base
        return np.where(np.isfinite(r), r, 1.0)


def global_code(x, lo, hi, k):
    """k-bit code of x on the global range [lo, hi] (log own sigma), clipped."""
    if k == 0:
        return np.zeros(len(x), np.int64)
    q = np.floor((2 ** k) * (x - lo) / (hi - lo))
    return np.clip(np.nan_to_num(q, nan=0), 0, 2 ** k - 1).astype(np.int64)


def relative_edges(g, x, ng, k):
    """Per group, the 2^k equal-population edges of x on training tracks -> [ng, 2^k - 1] (NaN where a group is empty)."""
    E = np.full((ng, max(2 ** k - 1, 0)), np.nan)
    if k == 0:
        return E
    qs = np.arange(1, 2 ** k) / 2 ** k
    for gi in np.unique(g):
        xs = x[g == gi]
        xs = xs[np.isfinite(xs)]
        if len(xs):
            E[gi] = np.quantile(xs, qs)
    return E


def relative_code(g, x, E):
    """The number of the group's edges below x (0 for NaN x or an empty group), per group (memory: no [n, 2^k] array)."""
    out = np.zeros(len(x), np.int64)
    if E.shape[1] == 0:
        return out
    xx = np.nan_to_num(x, nan=-np.inf)
    for gi in np.unique(g):
        e = E[gi]
        if not np.isfinite(e).all():
            continue
        k = np.flatnonzero(g == gi)
        out[k] = np.searchsorted(e, xx[k], side="left")
    return out


def nearest_centre(z, cen, chunk=20000):
    """Index of the nearest centre per point, in chunks (memory)."""
    out = np.empty(len(z), np.int64)
    for i in range(0, len(z), chunk):
        zz = z[i:i + chunk]
        out[i:i + chunk] = np.argmin(((zz[:, None, :] - cen[None]) ** 2).sum(2), axis=1)
    return out
