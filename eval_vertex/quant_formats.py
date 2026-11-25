"""Track-word quantisation of the vertexing inputs (exploratory follow-up to the
float-d0 vertexing pilot; nothing here is a firmware proposal).

TTTrack_TrackWord (DataFormats/L1TrackTrigger/interface/TTTrack_TrackWord.h,
CMSSW_20_1_0_pre1), digitizeSignedValue = floor(x / lsb) saturated to the
signed n-bit range, undigitizeSignedValue = (code + 0.5) * lsb (bin centre):

  field   bits  range                 LSB
  d0      13    [-16, 16) cm          1/256 cm = 39.0625 um
  z0      12    [-20.469, 20.469) cm  0.009994 cm ~ 99.9 um
  phi     12    +-pi/4, LOCAL to the phi nonant centre (sector k centre = k 2pi/9)
                                      3.835e-4 rad
  tanL    16    [-8, 8)               1/4096          (eta = asinh(tanL))
  rInv    15    [-0.006, 0.006) 1/cm  3.662e-7 1/cm   (pt = 0.0114257 / |rInv|, measured on the nano)
  MVAQuality 3  tqMVABins lower edges 0, 0.125, ..., 0.875 (trkMVA1)

"word" quantises every model input that lives in the word (d0, z0, phi, pt
via rInv, eta via tanL, trkMVA1 via the 3-bit MVAQuality) for BOTH the base
(L1TTrack) and refit collections. The per-track resolution MVA scores are
refit-stage quantities that are not in the word: they stay float unless the
3-bit (hwMVAOther-style) option is requested. The phi sector is not in the
nano: the nearest nonant centre is used (the quantisation error only depends
on the grid phase, which is common to all sectors).

Alternative d0 encodings, all at the same 13-bit budget and the same +-16 cm
reach unless stated (reconstruction at the bin centre in the coded domain):
  lin        the word (linear, 39 um LSB)
  rB         1 range bit: |d0| < B -> 12-bit signed linear on [-B, B) (LSB 2B/4096);
             |d0| >= B -> sign + 11-bit linear on [B, 16) cm (LSB (16-B)/2048 ~ 78 um)
  mulaw      sign + 12-bit mu-law (mu = 255) of |d0| / 16 cm
  sqrt       sign + 12-bit sqrt code of |d0| / 16 cm
  quantile   sign + 12-bit equal-population LUT of |d0|, fitted on the TRAIN-ONLY
             events (f01/f02, never evaluated); reach = the largest fitted |d0|
"""
from __future__ import annotations

import numpy as np

D0_BITS, D0_LSB, D0_MAX = 13, 1.0 / 256, 16.0
Z0_BITS, Z0_MIN = 12, 20.46912512
Z0_LSB = 2 * Z0_MIN / (1 << Z0_BITS)
PHI_BITS, PHI_MIN = 12, 0.7853981696
PHI_LSB = 2 * PHI_MIN / (1 << PHI_BITS)
SECTOR_W = 2 * np.pi / 9
TANL_BITS, TANL_LSB = 16, 1.0 / (1 << 12)
RINV_BITS, RINV_MIN = 15, 0.006
RINV_LSB = 2 * RINV_MIN / (1 << RINV_BITS)
PT_RINV = 0.0114257          # pt * |rInv|, constant on the nano (both collections)
TQ_BINS = np.array([0.0, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875])
MU = 255.0
NMAG = 1 << 12               # 12-bit magnitude codes (sign bit separate)


def word_signed(x, nbits, lsb):
    """TTTrack_TrackWord digitize + undigitize (floor, saturate, bin centre)."""
    v = np.floor(np.asarray(x, float) / lsb)
    v = np.clip(v, -(1 << (nbits - 1)), (1 << (nbits - 1)) - 1)
    return (v + 0.5) * lsb


def wrap(phi):
    return (phi + np.pi) % (2 * np.pi) - np.pi


def q_phi(phi):
    phi = wrap(phi)
    sec = np.round(phi / SECTOR_W)
    return wrap(word_signed(phi - sec * SECTOR_W, PHI_BITS, PHI_LSB) + sec * SECTOR_W)


def q_tq(mva):
    return TQ_BINS[np.clip(np.searchsorted(TQ_BINS, mva, side="right") - 1, 0, 7)]


# ------------------------------------------------------------------ d0 codecs
def _mag_code(m, fwd, inv):
    """Sign + 12-bit code of a monotone map fwd: [0, 1] -> [0, 1] of |d0| / D0_MAX."""
    c = np.clip(np.floor(fwd(np.clip(m, 0, 1)) * NMAG), 0, NMAG - 1)
    return inv((c + 0.5) / NMAG)


def d0_range_bit(d0, B):
    d0 = np.asarray(d0, float)
    a = np.abs(d0)
    small = word_signed(d0, 12, 2 * B / NMAG)
    L = (D0_MAX - B) / (NMAG // 2)
    c = np.clip(np.floor((a - B) / L), 0, NMAG // 2 - 1)
    large = np.sign(d0) * (B + (c + 0.5) * L)
    return np.where(a < B, small, large)


def d0_mulaw(d0):
    fwd = lambda m: np.log1p(MU * m) / np.log1p(MU)
    inv = lambda u: np.expm1(u * np.log1p(MU)) / MU
    return np.sign(d0) * D0_MAX * _mag_code(np.abs(d0) / D0_MAX, fwd, inv)


def d0_sqrt(d0):
    return np.sign(d0) * D0_MAX * _mag_code(np.abs(d0) / D0_MAX, np.sqrt, np.square)


class QuantileLUT:
    """Sign + 12-bit equal-population code of |d0| (edges from a fit sample)."""

    def __init__(self, d0_fit):
        a = np.sort(np.abs(np.asarray(d0_fit, float)))
        self.edges = np.quantile(a, np.arange(1, NMAG) / NMAG)            # 4095 interior edges
        lo = np.concatenate([[0.0], self.edges]); hi = np.concatenate([self.edges, [a[-1]]])
        self.recon = 0.5 * (lo + hi)
        # outermost bin: the median of the fit values it holds (its upper edge is open)
        self.recon[-1] = np.median(a[a >= self.edges[-1]])
        self.reach = float(a[-1])

    def __call__(self, d0):
        c = np.searchsorted(self.edges, np.abs(d0), side="right")
        return np.sign(d0) * self.recon[c]


def d0_codec(name, lut=None):
    if name == "float":
        return lambda d: np.asarray(d, float)
    if name == "lin":
        return lambda d: word_signed(d, D0_BITS, D0_LSB)
    if name.startswith("r"):                      # r0.1 = boundary 0.1 cm = 1 mm
        B = float(name[1:])
        return lambda d: d0_range_bit(d, B)
    if name == "mulaw":
        return d0_mulaw
    if name == "sqrt":
        return d0_sqrt
    if name == "quantile":
        return lut
    raise ValueError(name)


def codec_properties(f, prompt_d0):
    """Local LSB (width of the code bin containing |d0| = x, measured on a fine
    grid), the reach (largest reconstructable |d0|), and the rms / max
    reconstruction error on a sample of prompt-region d0."""
    out = {}
    for x_um in (0, 100, 1000, 10000):
        x = max(x_um * 1e-4, 1e-7)   # just above 0: sign(0) = 0 is its own code
        for half in (0.05, 0.5, 5.0):                      # widen until two edges bracket x
            g = np.linspace(x - half, x + half, 2_000_001)
            q = f(g)
            e = g[1:][np.diff(q) != 0]
            lo, hi = e[e <= x], e[e > x]
            if len(hi) and (len(lo) or x == 0):
                out[f"lsb_at_{x_um}um_um"] = float((hi[0] - (lo[-1] if len(lo) else 0.0)) * 1e4)
                break
        else:
            out[f"lsb_at_{x_um}um_um"] = float("nan")
    out["reach_cm"] = float(np.max(np.abs(f(np.array([0.0, 16.0, 100.0])))))
    e = (f(prompt_d0) - prompt_d0) * 1e4
    out["rms_err_prompt_um"] = float(np.sqrt(np.mean(e ** 2)))
    out["max_abs_err_prompt_um"] = float(np.max(np.abs(e)))
    return out


# --------------------------------------------------------------- application
def quantise_tracks(T, d0_name, lut=None, word=True):
    """Copy of the track table with the word fields quantised (both collections)."""
    Q = dict(T)
    f = d0_codec(d0_name, lut)
    for p in ("b_", "r_"):
        Q[p + "d0"] = f(T[p + "d0"])
        if word:
            Q[p + "z0"] = word_signed(T[p + "z0"], Z0_BITS, Z0_LSB)
            Q[p + "phi"] = q_phi(T[p + "phi"])
            Q[p + "tanL"] = word_signed(T[p + "tanL"], TANL_BITS, TANL_LSB)
            Q[p + "eta"] = np.arcsinh(Q[p + "tanL"])
            Q[p + "rInv"] = word_signed(T[p + "rInv"], RINV_BITS, RINV_LSB)
            Q[p + "pt"] = PT_RINV / np.maximum(np.abs(Q[p + "rInv"]), 1e-12)
    if word:
        Q["b_trkMVA1"] = q_tq(T["b_trkMVA1"])
    return Q


def scheme_tracks(T, E, scheme, coll, folds):
    """scheme = 'float' | 'word_d0float' | 'word_<d0 codec>' [+ '_tqfloat']."""
    if scheme == "float":
        return dict(T), None
    assert scheme.startswith("word_"), scheme
    name = scheme[5:]
    tq_float = name.endswith("_tqfloat")          # attribution: keep trkMVA1 float
    name = name.removesuffix("_tqfloat")
    lut = None
    if name == "quantile":
        p = "r_" if coll == "refit" else "b_"
        lut = QuantileLUT(T[p + "d0"][folds[T["evt"]] < 0])
    Q = quantise_tracks(T, "float" if name == "d0float" else name, lut)
    if tq_float:
        Q["b_trkMVA1"] = T["b_trkMVA1"]
    return Q, lut


# ------------------------------------------------------------ 3-bit MVA scores
def scores_2feat(S, T, folds, q3=False):
    """Keep P(clean) (col 0) and log sigma_hat(d0) (col 3); zero the other columns
    (a constant column standardises to 0 = no input). q3: 3 bits each, the
    6-bit hwMVAOther budget: P(clean) uniform on [0, 1] (bin centres); log
    sigma_hat equal-population on the train-only tracks of the same outer fold
    (reconstructed at the bin median)."""
    S = np.array(S, dtype=np.float64, copy=True)
    to = folds[T["evt"]] < 0
    for k in range(S.shape[0]):
        for j in (1, 2, 4):
            S[k, :, j] = 0.0
        if q3:
            S[k, :, 0] = (np.clip(np.floor(S[k, :, 0] * 8), 0, 7) + 0.5) / 8
            ls = S[k, :, 3]
            e = np.quantile(ls[to], np.arange(1, 8) / 8)
            c = np.searchsorted(e, ls, side="right")
            rec = np.array([np.median(ls[to][np.searchsorted(e, ls[to], side="right") == b]) for b in range(8)])
            S[k, :, 3] = rec[c]
    return S
