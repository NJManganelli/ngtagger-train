"""Copied 2026-11-26 from scratch_local/track_mva_shared_network/encoders.py; the name lists below are this study's
(common list_OT): kinds by name, validity bits = the surface's "<S>_present" input.

Hardware-plain input encoding of the common list for a network (the trees need none: they are invariant under any
monotone transform of one input; a network is not).

Per input, fixed from the training tracks of the scenario:
  enc    "lin"     y = x
         "log"     y = log2m(x)                    (x > 0: the OT fit errors, the final variances)
         "log1p"   y = log2m(1 + x / eps)           (x >= 0, heavy tails: chi2s, counts with long tails, refit shifts)
         "slog1p"  y = sign(x) log2m(1 + |x| / eps) (signed, heavy tails: the per-surface signed chi2, the 1/pT shift)
         "log1m"   y = -log2m(1 - x + 2^-14)          (an upstream MVA in [0, 1] crowded near 1: the OT trkMVA1)
         log2m is Mitchell's piecewise-linear log2 (exponent from a leading-zero count, mantissa bits as the fraction):
         exactly what a priority encoder and a shifter give, no lookup table. eps is a power of two (a shift).
  centre c (a constant: in hardware folded into the first layer's bias) and a power-of-two scale 2^k such that the
         median of |y - c| lands in (0.5, 1]; then saturation at the input's integer range (I bits, sign included,
         from the 99.9 % point).
  Missing values: the only sentinel inputs of the final list are the per-surface signed chi2 (-1e9 where the surface
  has no attached cluster); their validity bit is the surface's "attached" input, already in the list, and the value
  is zeroed (after centring: the network input is exactly 0). No other input carries a sentinel.
The d0 pair of the start-radius MVA (|d0|, |d0| / sigma(d0)) is encoded the same way ("log1p").
"""
from __future__ import annotations

import numpy as np

SURF = ("L1", "L2", "L3", "L4", "L5", "L6", "D1", "D2", "D3", "D4", "D5")
LOG = ()
LOG1P = ("chi2rphi", "chi2rz", "chi2bend", "abs_d0")
SLOG1P = ()
LOG1M = ()
PER_SURFACE_SLOG = ("_u", "_v", "_dbend")
PER_SURFACE_VALID = ("_u", "_v", "_bend", "_dbend", "_ps", "_score")   # _score: the _OTBRGBL study


EXACT_LOG = False      # True: an exact log2 (a lookup table on the leading bits) instead of Mitchell's approximation


def log2m(v):
    """Mitchell's log2 for v > 0: e + (v / 2^e - 1), e = floor(log2 v) (or the exact log2 if EXACT_LOG)."""
    if EXACT_LOG:
        return np.log2(np.asarray(v, np.float64))
    m, p = np.frexp(np.asarray(v, np.float64))          # v = m 2^p, m in [0.5, 1)
    return (p - 1) + (2 * m - 1)


def kind_of(name):
    n = str(name)
    if n[:2] in SURF and n[2:] in PER_SURFACE_SLOG:
        return "slog1p"
    if n[:2] in SURF and n[2:] == "_score":           # a ranking score in [0, 1], crowded near 1
        return "log1m"
    if n in LOG:
        return "log"
    if n in LOG1P:
        return "log1p"
    if n in SLOG1P:
        return "slog1p"
    if n in LOG1M:
        return "log1m"
    return "lin"


def validity_of(names):
    """{input index: index of its validity bit} (a per-surface stub quantity -> that surface's present bit)."""
    names = [str(x) for x in names]
    out = {}
    for j, n in enumerate(names):
        if n[:2] in SURF and n[2:] in PER_SURFACE_VALID:
            out[j] = names.index(f"{n[:2]}_present")
    return out


def _raw(kind, x, eps):
    if kind == "lin":
        return x
    if kind == "log":
        return log2m(np.maximum(x, 1e-300))
    if kind == "log1p":
        return log2m(1.0 + np.maximum(x, 0.0) / eps)
    if kind == "log1m":
        return -log2m(np.maximum(1.0 - x, 0.0) + 2.0 ** -14)
    return np.sign(x) * log2m(1.0 + np.abs(x) / eps)


def fit(X, names, train):
    """Encoder parameters from the training tracks. X may hold SENTINEL (-1e9) only in the inputs with a validity bit."""
    names = [str(x) for x in names]
    val = validity_of(names)
    P = {"names": names, "kind": [], "eps": [], "c": [], "k": [], "I": [], "binary": [], "valid": val}
    for j, n in enumerate(names):
        x = X[train, j].astype(np.float64)
        ok = x > -1e8
        assert ok.all() or j in val, f"input {n} has sentinels but no validity bit"
        if j in val:                    # this study: the statistics of a stub quantity on stubs that exist only
            ok &= X[train, val[j]] > 0.5
        x = x[ok]
        kind = kind_of(n)
        if not len(x) or np.all(x == x[0]):     # an input of an inactive surface (always missing or constant): input 0
            P["kind"].append(kind), P["eps"].append(1.0), P["c"].append(float(_raw(kind, x[:1], 1.0)[0]) if len(x) else 0.0), P["k"].append(0)
            P["I"].append(2), P["binary"].append(True)
            continue
        binary = bool(np.isin(np.unique(x), (0.0, 1.0)).all())
        eps = 1.0
        if kind in ("log1p", "slog1p"):
            med = np.median(np.abs(x[x != 0])) if (x != 0).any() else 1.0
            eps = float(2.0 ** np.floor(np.log2(med)))
        y = _raw(kind, x, eps)
        c = 0.0 if (binary or kind == "slog1p" or j in val) else float(np.round(np.median(y) * 8) / 8)
        a = np.abs(y - c)
        ref = np.median(a) if np.median(a) > 0 else np.quantile(a, 0.999)
        k = 0 if (binary or ref <= 0) else int(-np.ceil(np.log2(ref)))
        q = np.quantile(a, 0.999) * 2.0 ** k
        I = 2 if binary else int(max(1, np.ceil(np.log2(max(q, 1e-30))))) + 1
        P["kind"].append(kind), P["eps"].append(eps), P["c"].append(c), P["k"].append(k), P["I"].append(I)
        P["binary"].append(binary)
    return P


def apply(X, P):
    """Encoded float32 inputs (unquantized; saturated at each input's range)."""
    out = np.empty(X.shape, np.float32)
    for j in range(X.shape[1]):
        x = X[:, j].astype(np.float64)
        bad = x <= -1e8
        xs = np.where(bad, 0.0, x)
        y = (_raw(P["kind"][j], xs, P["eps"][j]) - P["c"][j]) * 2.0 ** P["k"][j]
        lim = 2.0 ** (P["I"][j] - 1)
        y = np.clip(y, -lim, lim)
        out[:, j] = np.where(bad, 0.0, y)
    for j, v in P["valid"].items():
        out[X[:, v] == 0, j] = 0.0       # absent: exactly 0 (for every _OT input this was already so, by assertion)
    return out
