"""The cluster-chosen four-surface fit as a board table (doc-archive/br-gbl/CLUSTER_FOUR_SURFACE_FIT.md).

Board(spec, M, T, rmed, zc, zdisc) takes the chain's final table T (training averages where a key has 20 tracks) and
- fills every other key on first use (spec["fill"]): "interp" = K, P and the variances averaged over the nearest filled
  keys of the same pattern and ladder code (steps in |eta| interval + pT bin + z0 class); "point" = the model at a
  point where a helix of both charges crosses every surface of the pattern, in the key's own |eta| interval and z0
  class if one exists, else in the nearest ("point": the middle of the region where it exists; "near": the point of
  that region nearest to the key's own centre, i.e. the centre itself wherever the pattern exists there);
  None = the chain's own recipe (the model at the centre). A key the chosen
  fill cannot make falls through: interp -> point -> centre; each is counted;
- stores numbers at spec["bits"] bits (signed, one power-of-two scale per matrix; K one scale per parameter): the
  wrapper `table` rounds K and P at lookup, and fixchain.LEAVEOUT_INV becomes `leaveout`: the inverse of the ROUNDED
  P's block, rounded, then lowered by a multiple of the unit matrix that covers its rounding error, so that the stored
  block is never above the exact inverse and the chi2 after a leave-out cannot go negative;
- maps every address onto a stored key (spec["map"], the address table made by
  four_surface_review/build_final_fit_address_table.py): map_tracks.

Rounding, as this emulation does it (the board must do the same):
- stored numbers (K_a, P_a, variances) and the scaled difference s: numpy.round, round half to even;
- z = (P_a s + 2^(SZ-1)) >> SZ with an arithmetic shift: round half up (towards plus infinity);
- the chi2 word: floor (the bits below its last fraction bit are cut).
"""
import numpy as np

import fixchain as FX

BC, FC = FX.BC, FX.FC
KB = 0.0114257
PT_REP = [2.4, 3.8, 6.8, 15.0]
ETA = (np.arange(260) + 0.5) * 0.01                      # 10 points per |eta| interval of 0.1
Z0 = np.arange(-20.375, 20.4, 0.25)                      # the track word's z0 range (+-20.47 cm)
EB = (ETA / 0.1).astype(int)
EE, ZZ = np.meshgrid(ETA, Z0, indexing="ij")


def surfs(p):
    return [s for s in range(8) if p >> s & 1]


def quant(A, bits):
    """Signed fixed point, one power-of-two scale per leading index; returns (rounded, the unit of the last place)."""
    A = np.asarray(A, float)
    mx = np.abs(A).reshape(len(A), -1).max(1)
    lsb = 2.0 ** np.ceil(np.log2(np.where(mx > 0, mx, 1.0))) / 2 ** (bits - 1)
    sh = (len(A),) + (1,) * (A.ndim - 1)
    q = np.clip(np.round(A / lsb.reshape(sh)), -(2 ** (bits - 1)), 2 ** (bits - 1) - 1) * lsb.reshape(sh)
    return q, lsb


def leaveout_at(bits):
    def leaveout(Psub):
        B = np.linalg.inv(Psub)
        Bq, lsb = quant(B, bits)
        err = np.sqrt(((Bq - B) ** 2).sum((1, 2)))                       # Frobenius norm >= the largest eigenvalue
        low = (np.ceil(err / lsb) + 1) * lsb
        return Bq - low[:, None, None] * np.eye(B.shape[1])[None]
    return leaveout


COORD_SCALE = [False]     # True: each coordinate in a power-of-two unit near its own 1/sqrt(P_ii) before the rounding


def subfit(K, P, idx, bits):
    """The stored sub-fit of the coordinates that stay when the coordinates idx are left out: K_a and P_a of the
    remaining ones (from the unrounded entry), rounded; P_a's rounding error is added to its diagonal, so the stored
    P_a is never below the exact one: positive definite, and the chi2 x_a' P_a x_a cannot be negative."""
    m = P.shape[1]
    a = [i for i in range(m) if i not in idx]
    if not a:
        return a, None, None
    if idx:
        B = np.linalg.inv(P[:, idx][:, :, idx])
        Pa = P[:, a][:, :, a] - np.einsum("nim,nmk,nkj->nij", P[:, a][:, :, idx], B, P[:, idx][:, :, a])
        Ka = K[:, :, a] - np.einsum("nim,nmk,nkj->nij", K[:, :, idx], B, P[:, idx][:, :, a])
    else:
        Pa, Ka = P, K
    Pa = (Pa + np.swapaxes(Pa, 1, 2)) / 2
    if COORD_SCALE[0]:                                   # K_a and P_a come back for the differences divided by their units
        u = 2.0 ** np.round(np.log2(1.0 / np.sqrt(np.einsum("nii->ni", P))))[:, a]
        Pa, Ka = Pa * u[:, :, None] * u[:, None, :], Ka * u[:, None, :]
    Pq, lsb = quant(Pa, bits)
    up = (np.ceil(np.sqrt(((Pq - Pa) ** 2).sum((1, 2))) / lsb) + 1) * lsb
    Pq = Pq + up[:, None, None] * np.eye(len(a))[None]
    Kq = np.stack([quant(Ka[:, i], bits)[0] for i in range(5)], axis=1)
    return a, Kq, Pq


def direct_at(bits):
    def direct(K, P, x, idx):
        a, Kq, Pq = subfit(K, P, idx, bits)
        if not a:
            return np.zeros((len(x), 5)), np.zeros(len(x))
        xa = x[:, a]
        if COORD_SCALE[0]:
            xa = xa / 2.0 ** np.round(np.log2(1.0 / np.sqrt(np.einsum("nii->ni", P))))[:, a]
        return np.einsum("nij,nj->ni", Kq, xa), np.einsum("ni,nij,nj->n", xa, Pq, xa)
    return direct


# ------------------------------------------------------------------------------------------ the integer format of stage 7
# scaled difference s: sign + I integer + F fraction bits; z = P_a s keeps 27 bits after a rounding shift by SZ; the chi2
# word has CHI_BITS bits, CHI_FRAC of them after the point. A table's own format = this with its configuration's changes.
INT_FORMAT = {"I": 12, "F": 8, "SZ": 14, "CHI_BITS": 30, "CHI_FRAC": 10}
MAX_COST = ("fits with a clipped difference (maximum cost)", "fits with a saturated z (maximum cost)",
            "fits with an undefined difference (maximum cost)")


def new_counts():
    return {"fits evaluated": 0, **{k: 0 for k in MAX_COST}, "fits at the maximum cost": 0, "chi2 below zero before the clamp": 0,
            "chi2 saturated": 0, "largest |z| after the shift, bits": 0, "largest |chi2 sum|, bits": 0, "largest |K s| sum, bits": 0}


OUT_RANGE = {0: 16.0, 1: 20.47, 2: 0.0072, 4: 8.0}      # output word: |d0| cm, |z0| cm, |1/R| 1/cm, |tan lambda| (OUTPUT_FORMAT.md)


# moving a second candidate's differences from its own radius to the radius of the entry's ladder (one entry per
# track): the words' last places as powers of two, and their widths in bits (signed, except the middle radius)
MOVE_FORMAT = {"radius difference": (-10, 12), "middle radius": (-6, 10), "phi0 correction": (-18, 18),
               "1/R correction": (-24, 18), "tan lambda correction": (-14, 18), "moved amount": (-14, 18)}


def move_differences(r_own, r_entry, step1):
    """(du, dv, saturated words): what is added to the differences u (bend direction) and v (along z) of a barrel
    cluster at radius r_own, to make them the differences at radius r_entry. First order in the radius difference,
    along a track given by its corrections to the OT track (step1 columns: d0, z0, 1/R, phi0, tan lambda; the fit
    of the top candidates in the configuration to freeze, the step-1 fit in a development one): with
    dr = r_entry - r_own and r_mid = (r_entry + r_own) / 2,
        du = dr x (dphi0 - r_mid x d(1/R))        (the difference of the two tracks' directions at the layer)
        dv = dr x dtan lambda
    in integers: every word rounded half to even and saturated to its width; products shifted with round half up."""
    def word(x, name, signed=True):
        e, bits = MOVE_FORMAT[name]
        lim = 2 ** (bits - 1) - 1 if signed else 2 ** bits - 1
        w = np.round(np.nan_to_num(x) / 2.0 ** e)
        return np.clip(w, -lim if signed else 0, lim).astype(np.int64), int(((w > lim) | (w < (-lim if signed else 0))).sum())
    dr, n1 = word(r_entry - r_own, "radius difference")
    rm, n2 = word((r_entry + r_own) / 2, "middle radius", signed=False)
    dph, n3 = word(step1[:, 3], "phi0 correction")
    drh, n4 = word(step1[:, 2], "1/R correction")
    dtl, n5 = word(step1[:, 4], "tan lambda correction")
    a = dph - ((rm * drh + (1 << 11)) >> 12)               # 2^-6 x 2^-24 -> 2^-18
    lim = 2 ** 17 - 1
    du = (dr * a + (1 << 13)) >> 14                        # 2^-10 x 2^-18 -> 2^-14 cm
    dv = (dr * dtl + (1 << 9)) >> 10                       # 2^-10 x 2^-14 -> 2^-14 cm
    n6 = int(((np.abs(du) > lim) | (np.abs(dv) > lim)).sum())
    return np.clip(du, -lim, lim) / 2.0 ** 14, np.clip(dv, -lim, lim) / 2.0 ** 14, n1 + n2 + n3 + n4 + n5 + n6


def subfit_int(K, P, idx, bits):
    """subfit as integers: the mantissas of K_a (one scale per parameter) and of P_a (its diagonal raised by its
    rounding error), their power-of-two units, and the coordinates' power-of-two units. Symmetric clip, so the mirror
    for eta < 0 cannot change a stored number; a raised diagonal beyond the word is an error."""
    m = P.shape[1]
    a = [i for i in range(m) if i not in idx]
    if not a:
        return a, None
    if idx:
        B = np.linalg.inv(P[:, idx][:, :, idx])
        Pa = P[:, a][:, :, a] - np.einsum("nim,nmk,nkj->nij", P[:, a][:, :, idx], B, P[:, idx][:, :, a])
        Ka = K[:, :, a] - np.einsum("nim,nmk,nkj->nij", K[:, :, idx], B, P[:, idx][:, :, a])
    else:
        Pa, Ka = P, K
    Pa = (Pa + np.swapaxes(Pa, 1, 2)) / 2
    u = 2.0 ** np.round(np.log2(1.0 / np.sqrt(np.einsum("nii->ni", P))))[:, a]
    Pa, Ka = Pa * u[:, :, None] * u[:, None, :], Ka * u[:, None, :]
    lim = 2 ** (bits - 1) - 1

    def mant(A):
        mx = np.abs(A).reshape(len(A), -1).max(1)
        lsb = 2.0 ** np.ceil(np.log2(np.where(mx > 0, mx, 1.0))) / 2 ** (bits - 1)
        sh = (len(A),) + (1,) * (A.ndim - 1)
        return np.clip(np.round(A / lsb.reshape(sh)), -lim, lim).astype(np.int64), lsb
    Pm, eP = mant(Pa)
    up = (np.ceil(np.sqrt(((Pm * eP[:, None, None] - Pa) ** 2).sum((1, 2))) / eP) + 1).astype(np.int64)
    Pm = Pm + up[:, None, None] * np.eye(len(a), dtype=np.int64)[None]
    if Pm.max() > lim:
        raise ValueError("a raised diagonal of P_a leaves the stored word")
    km = [mant(Ka[:, i]) for i in range(5)]
    return a, (np.stack([k[0] for k in km], axis=1), np.stack([k[1] for k in km], axis=1), Pm, eP, u)


def direct_int_at(bits, fmt, counts):
    """Stage 7 in integers, in the format fmt (INT_FORMAT's fields), counting into counts (new_counts). s = the
    differences in their coordinate units, rounded half to even to F fraction bits and clipped to I integer bits;
    z = (P_a s + 2^(SZ-1)) >> SZ (round half up), saturated at 27 bits; chi2 = sum s z (clamped at 0, saturated, cut by
    floor to the chi2 word); d = K_a s. A fit with a clipped difference, a saturated z or an undefined difference gets
    the largest chi2 (the maximum cost)."""
    def direct(K, P, x, idx):
        a, pk = subfit_int(K, P, idx, bits)
        if not a:
            return np.zeros((len(x), 5)), np.zeros(len(x))
        Km, eK, Pm, eP, u = pk
        F, SZ, lim = fmt["F"], fmt["SZ"], 2 ** (fmt["I"] + fmt["F"]) - 1
        xa = x[:, a]
        undef = ~np.isfinite(xa).all(1)                    # an undefined difference of a fitted cluster
        s = np.round(np.nan_to_num(xa) / u * 2 ** F)       # round half to even
        clipped = (np.abs(s) > lim).any(1)
        s = np.clip(s, -lim, lim).astype(np.int64)
        z = (np.einsum("nij,nj->ni", Pm, s) + (1 << (SZ - 1))) >> SZ       # arithmetic shift: round half up
        zsat = (np.abs(z) > 2 ** 26 - 1).any(1)           # z beyond its 27-bit word: saturate, and the fit gets the maximum cost
        z = np.clip(z, -(2 ** 26 - 1), 2 ** 26 - 1)
        at_max = clipped | zsat | undef
        ci = (s * z).sum(1)
        ks = np.einsum("nij,nj->ni", Km, s)
        cf = 2.0 ** fmt["CHI_FRAC"]
        top = 2.0 ** (fmt["CHI_BITS"] - fmt["CHI_FRAC"]) - 1 / cf
        chi = np.floor(ci * eP * 2.0 ** SZ / 4.0 ** F * cf) / cf           # floor: the bits below the word are cut
        counts["fits evaluated"] += len(x)
        for nm, w in zip(MAX_COST, (clipped, zsat, undef)):
            counts[nm] += int(w.sum())
        counts["fits at the maximum cost"] += int(at_max.sum())
        counts["chi2 below zero before the clamp"] += int((chi < 0).sum())
        counts["chi2 saturated"] += int((chi > top).sum())
        for nm, v in (("largest |z| after the shift, bits", z), ("largest |chi2 sum|, bits", ci), ("largest |K s| sum, bits", ks)):
            counts[nm] = max(counts[nm], int(np.abs(v).max()).bit_length())
        chi = np.clip(chi, 0.0, top)
        chi[at_max] = top
        return ks * eK / 2 ** F, chi
    return direct


class Quant:
    """The table with K and P rounded as stored; everything else passes through to the table."""

    def __init__(self, T, bits):
        object.__setattr__(self, "_T", T)
        object.__setattr__(self, "_bits", bits)

    def __getattr__(self, k):
        return getattr(object.__getattribute__(self, "_T"), k)

    def __setattr__(self, k, v):
        setattr(self._T, k, v)

    def __call__(self, ids, pat, S, K, Pinv):
        Kt, Pt = self._T(ids, pat, S, K, Pinv)
        Kq = np.stack([quant(Kt[:, i], self._bits)[0] for i in range(5)], axis=1)
        return Kq, quant(Pt, self._bits)[0]


class Step1Fill:
    """The step-1 table (outer clusters only) made total: a key without 20 training tracks takes the model at the
    key's centre, or at the nearest point where its pattern exists (Board.near). A pattern that exists at no |eta|
    and z0 gets no entry (an entry marked invalid): the chain then uses the first of its two surfaces alone."""

    def __init__(self, T1, board):
        self.T1, self.b = T1, board
        for k in [k for k, v in T1.sum.items() if len(v) > 3]:
            del T1.sum[k]
        self.counts = {"centre": 0, "nearest point": 0, "pattern exists nowhere": 0}
        T1.make = self.make

    def make(self, e, p_, pat):
        code = e // 100
        pt = self.b.near(e % 100, p_, code // 16, pat, code % 16)
        m = 2 * len(surfs(pat))
        if pt is None:
            self.counts["pattern exists nowhere"] += 1
            return [1000, np.zeros((5, m)), -1000 * np.eye(m)]
        self.counts["centre" if pt[2] == 0 and abs(pt[0] - (e % 100 + 0.5) * 0.1) < 1e-9 else "nearest point"] += 1
        K, P, _ = self.b.model(pat, pt[0], pt[1], PT_REP[p_], code)
        return [1000, 1000 * K, 1000 * P]


class Board:
    def __init__(self, spec, M, T, rmed, zc, zdisc):
        self.spec, self.M, self.T, self.rmed, self.zc = spec, M, T, np.asarray(rmed), zc
        self.zdisc = {int(k): float(v) for k, v in zdisc.items()}
        for k in [k for k, v in T.sum.items() if len(v) > 3]:            # entries made earlier by another recipe
            del T.sum[k]
            T.fix.pop(k, None)
        self.don = {}
        for (e, p_, pat), v in T.sum.items():
            if p_ >= 0 and v[0] >= 20:
                code = e // 100
                self.don.setdefault((pat, code % 16), []).append((e % 100, p_, code // 16, e))
        self.don = {k: np.array(v) for k, v in self.don.items()}
        self.counts = {"interp": 0, "point, own cell": 0, "point, another cell": 0, "centre": 0}
        self.reach = {"interp": {}, "point": {}}
        self._centre = T.make
        self._pts, self._ex, self._ok = {}, {}, {}
        if spec.get("fill"):
            T.make = self.make
        bits = spec.get("bits")
        direct = bool(bits and spec.get("direct"))
        self.int_format = dict(INT_FORMAT, **spec.get("int", {}))     # this table's own format (the shift of z)
        self.int_counts = new_counts()
        FX.STATE["undef_max"] = spec.get("undefined") == "max"
        FX.STATE["integer_chi2"] = bool(direct and spec.get("integer"))
        f_ = self.int_format                               # the largest chi2 word (the maximum cost); no such value without the integer format
        FX.STATE["chi2_max"] = 2.0 ** (f_["CHI_BITS"] - f_["CHI_FRAC"]) - 2.0 ** -f_["CHI_FRAC"] if FX.STATE["integer_chi2"] else np.inf
        self.table = Quant(T, bits) if bits and not direct else T
        FX.LEAVEOUT_INV[0] = leaveout_at(bits) if bits and not direct else np.linalg.inv
        FX.DIRECT[0] = (direct_int_at(bits, self.int_format, self.int_counts) if spec.get("integer") else direct_at(bits)) if direct else None
        # the five variances: one fixed scale per parameter for the whole table, from the largest prior variance
        gi = np.array([[0, 0, 0, 1.9, (e + 0.5) * 0.1, 0] for e in range(26)], float)
        vmax = np.einsum("nii->ni", FX.fu2.prior({"ids": gi}, M.AB)).max(0)
        self.var_lsb = 2.0 ** np.ceil(np.log2(vmax)) / 2 ** 24
        COORD_SCALE[0] = spec.get("scale") == "coord"
        self.map = None
        if spec.get("map"):
            z = np.load(spec["map"])
            self.map = {k: z[k] for k in ("pat", "e", "c", "rule", "p") if k in z.files}

    def report(self):
        return {"keys made by each fill": self.counts, "reach (steps): keys": {k: dict(sorted(v.items())) for k, v in self.reach.items()},
                "bits": self.spec.get("bits"), "map": self.spec.get("map"),
                "integer format": dict(self.int_format, **self.int_counts) if self.spec.get("integer") else None}

    # ---------------------------------------------------------------- fills
    def make(self, e, p_, pat):
        code = e // 100
        if self.spec["fill"] == "interp":
            d_ = self.don.get((pat, code % 16))
            if d_ is not None:
                dist = np.abs(d_[:, :3] - np.array([e % 100, p_, code // 16])).sum(1)
                w = d_[dist == dist.min()]
                K = np.mean([self.T.sum[(int(k), int(q), pat)][1] / self.T.sum[(int(k), int(q), pat)][0] for _, q, _, k in w], axis=0)
                P = np.mean([self.T.sum[(int(k), int(q), pat)][2] / self.T.sum[(int(k), int(q), pat)][0] for _, q, _, k in w], axis=0)
                C = np.mean([self.T.fix[(int(k), int(q), pat)][1] / self.T.fix[(int(k), int(q), pat)][0] for _, q, _, k in w], axis=0)
                self.T.fix[(e, p_, pat)] = [1, C]
                self.counts["interp"] += 1
                self.reach["interp"][int(dist.min())] = self.reach["interp"].get(int(dist.min()), 0) + 1
                return [1000, 1000 * K, 1000 * P]
        pt = (self.near if self.spec["fill"] == "near" else self.point)(e % 100, p_, code // 16, pat, code % 16)
        if pt is None:
            self.counts["centre"] += 1
            return self._centre(e, p_, pat)
        eta, z0, reach = pt
        K, P, C = self.model(pat, eta, z0, PT_REP[p_], code)
        self.T.fix[(e, p_, pat)] = [1, C]
        self.counts["point, own cell" if reach == 0 else "point, another cell"] += 1
        self.reach["point"][reach] = self.reach["point"].get(reach, 0) + 1
        self.T.n_synth += 1
        return [1000, 1000 * K, 1000 * P]

    def model(self, pat, eta, z0, pt, code):
        """K, P and the estimate's covariance of the model at (eta, z0, pt), both charges averaged (as
        fixchain.ZFull.make and brgbl_chain.CovTable.make, with the point given)."""
        S = surfs(pat)
        tl, lad = np.sinh(eta), int(code) % 16
        got = []
        for q in (1.0, -1.0):
            P = np.array([[0.0, z0, q * KB / pt, 0.0, tl]])
            U, R, Z = np.full((1, 8), np.nan), np.full((1, 8), np.nan), np.full((1, 8), np.nan)
            for s in S:
                if s < 4:
                    R[0, s] = self.rmed[s, lad >> s & 1]
                    Z[0, s] = FC.z_at_r(R[0, s], z0, tl, P[0, 2])
                else:
                    Z[0, s] = self.zdisc[s]
                    r = FC.r_at_z(Z[0, s], z0, tl, P[0, 2])
                    R[0, s] = r if np.isfinite(r) else 8.0
                U[0, s] = 0.0
            D = {"ot": P, "ids": np.array([[0, 0, 0, pt, eta, code]])}
            box = []
            self.M._estimate(D, U, U.copy(), R, Z, None, None, False, (0, 1), cb=lambda ids, S_, K, Pinv: box.append((ids, K, Pinv)))
            got.append(box[0])
        K = (got[0][1] + got[1][1]) / 2
        Pm = (got[0][2] + got[1][2]) / 2
        C = sum(BC.fix_cov(*BC.post_cov(ids, Kq, Pq, self.M.AB), K)[0] for ids, Kq, Pq in got) / 2
        return K[0], Pm[0], C

    def exist(self, p_):
        """{(surface, ladder bit)}: [eta, z0] bool, a helix of either charge crosses the surface's active area."""
        if p_ not in self._ex:
            G = {}
            for s in range(8):
                for lb in ((0, 1) if s < 4 else (0,)):
                    ok = np.ones(EE.shape, bool)
                    for q in (1.0, -1.0):
                        ri = np.full(EE.shape, q * KB / PT_REP[p_])
                        if s < 4:
                            ok &= np.abs(FC.z_at_r(np.full(EE.shape, self.rmed[s, lb]), ZZ, np.sinh(EE), ri)) < FX.HALF_Z[s + 1]
                        else:
                            r = FC.r_at_z(np.full(EE.shape, self.zdisc[s]), ZZ, np.sinh(EE), ri)
                            ok &= np.isfinite(r) & (r > 3.0) & (r < 16.5)
                    G[(s, lb)] = ok
            self._ex[p_] = G
        return self._ex[p_]

    def point(self, eb, p_, cls, pat, lad):
        """(eta, z0, reach) of the key's model point, or None when the pattern exists at no |eta| and z0."""
        key = (p_, pat, lad)
        has_cls = bool(pat >> 4)
        if key not in self._pts:
            G = self.exist(p_)
            ok = np.ones(EE.shape, bool)
            for s in surfs(pat):
                ok &= G[(s, lad >> s & 1 if s < 4 else 0)]
            zcl = np.searchsorted(self.zc.edges, Z0, side="right")
            pts = {}
            for e in range(26):
                for c in range(8 if has_cls else 1):
                    w = ok & (EB[:, None] == e) & ((zcl[None, :] == c) if has_cls else True)
                    if w.any():
                        me, mz = EE[w].mean(), ZZ[w].mean()
                        j = np.argmin((EE[w] - me) ** 2 / 0.01 + (ZZ[w] - mz) ** 2)
                        pts[(e, c)] = (float(EE[w][j]), float(ZZ[w][j]))
            self._pts[key] = pts
        pts = self._pts[key]
        c = cls - 1 if has_cls else 0
        if (eb, c) in pts:
            return pts[(eb, c)] + (0,)
        if not pts:
            return None
        d = {k: abs(k[0] - eb) + abs(k[1] - c) for k in pts}
        kb = min(d, key=lambda k: (d[k], k))
        return pts[kb] + (d[kb],)

    def near(self, eb, p_, cls, pat, lad):
        """(eta, z0, reach): the point where the pattern exists that is nearest to the key's centre (the middle of the
        |eta| interval; the z0 class's median z0, or the median of all tracks for a pattern without a disc)."""
        key = (p_, pat, lad)
        if key not in self._ok:
            G = self.exist(p_)
            ok = np.ones(EE.shape, bool)
            for s in surfs(pat):
                ok &= G[(s, lad >> s & 1 if s < 4 else 0)]
            self._ok[key] = ok
        ok = self._ok[key]
        if not ok.any():
            return None
        has_cls = bool(pat >> 4)
        ec, zc_ = (eb + 0.5) * 0.1, (self.zc.rep[cls - 1] if has_cls else self.zc.rep_none)
        d2 = np.where(ok, ((EE - ec) / 0.05) ** 2 + (ZZ - zc_) ** 2, np.inf)
        i, j = np.unravel_index(np.argmin(d2), d2.shape)
        if d2[i, j] <= 1.0 + 0.25 ** 2:                      # within half an |eta| interval and 1 cm: the centre itself
            if abs(ETA[i] - ec) <= 0.006 and abs(Z0[j] - zc_) <= 0.13:
                return float(ec), float(zc_), 0
        zcl = np.searchsorted(self.zc.edges, Z0, side="right")
        reach = abs(int(EB[i]) - eb) + (abs(int(zcl[j]) - (cls - 1)) if has_cls else 0)
        return float(ETA[i]), float(Z0[j]), reach

    # ---------------------------------------------------------------- the pattern map
    def map_tracks(self, D, pat):
        """Per track: the stored pattern its chosen pattern is sent to, the address to read (a copy of D's ids and OT
        parameters with |eta| and z0 moved into the target key's interval and class where they differ), and the map
        rule used (0 itself, 1 a containing pattern of its own cell, 2 a containing pattern elsewhere, 3 the pattern
        sharing the most surfaces)."""
        ids = D["ids"]
        e = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
        p_ = np.clip(np.searchsorted(FX.PT4, ids[:, 3], side="right") - 1, 0, 3)
        c = self.zc(D)
        pat = pat.astype(int)
        p2 = self.map["pat"][e, p_, c, pat].astype(np.int64)
        e2, c2 = self.map["e"][e, p_, c, pat].astype(int), self.map["c"][e, p_, c, pat].astype(int)
        rule = np.where(pat > 0, self.map["rule"][e, p_, c, pat], 0).astype(np.int8)
        sg = np.where(ids[:, 4] < 0, -1.0, 1.0)
        idk, otk = ids.copy(), D["ot"].copy()
        me = (e2 != e) & (pat > 0)
        idk[me, 4] = sg[me] * (e2[me] + 0.5) * 0.1
        mc = (c2 != c) & (c2 >= 0) & (pat > 0)
        otk[mc, 1] = self.zc.rep[c2[mc]] * sg[mc]
        if "p" in self.map:                                # the address table may send a track to another pT bin
            q2 = self.map["p"][e, p_, c, pat].astype(int)
            mq = (q2 != p_) & (pat > 0)
            idk[mq, 3] = np.asarray(PT_REP)[q2[mq]]
        return np.where(pat > 0, p2, 0), {"ids": idk, "ot": otk}, rule

    def round_var(self, var):
        """The five variances as stored: 24 bits unsigned, one fixed scale per parameter, never below one unit."""
        return np.clip(np.round(var / self.var_lsb), 1, 2 ** 24 - 1) * self.var_lsb
