"""Phase 4: shared pieces of the _OTBRGBL records: event identity and the matched particle's properties, from the
same per-event reads as the stubs (otcommon.read_events with the L1TTP table; the index the stubs' tpIdxInner /
tpIdxOuter refer to)."""
from __future__ import annotations

import numpy as np

FLOATS = ("pt", "eta", "phi0", "d0", "z0", "vx", "vy", "vz")
INTS = (("charge", np.int8), ("bx", np.int16), ("evt", np.int16), ("pdgId", np.int32))


class Collector:
    """Per-track event identity and particle properties, filled event by event."""

    def __init__(self, n):
        self.ids = {"run": np.zeros(n, np.int32), "lumi": np.zeros(n, np.int32), "event": np.zeros(n, np.int64)}
        self.tp = {f"tp_{c}": np.full(n, np.nan, np.float32) for c in FLOATS}
        self.tp.update({f"tp_{c}": np.zeros(n, dt) for c, dt in INTS})

    def fill(self, ev, i, tp):
        self.ids["run"][i], self.ids["lumi"][i], self.ids["event"][i] = ev["id"]
        if tp >= 0:
            for c in FLOATS:
                self.tp[f"tp_{c}"][i] = ev["tp"][c][tp]
            for c, _ in INTS:
                self.tp[f"tp_{c}"][i] = ev["tp"][c][tp]

    def truth(self):
        out = dict(self.tp)
        out["tp_rprod"] = np.hypot(out["tp_vx"], out["tp_vy"]).astype(np.float32)
        return out


def chi2_terms(x, P, is_v, drop):
    """The fit's chi2 = x' P x of the chosen option split into its r-phi and r-z parts: per coordinate x_i (P x)_i,
    summed over the u and over the v coordinates (an exact additive decomposition). drop: the coordinates a skip
    removes, by the Schur complement of P (as the chain's subtraction). Returns (rphi, rz, total)."""
    keep = np.array([i for i in range(len(x)) if i not in set(drop)], np.int64)
    if len(drop):
        d = np.asarray(drop, np.int64)
        Pr = P[np.ix_(keep, keep)] - P[np.ix_(keep, d)] @ np.linalg.inv(P[np.ix_(d, d)]) @ P[np.ix_(d, keep)]
    else:
        Pr = P
    xr = x[keep]
    t = xr * (Pr @ xr)
    iv = is_v[keep]
    return float(t[~iv].sum()), float(t[iv].sum()), float(t.sum())


def option_terms(u, v, pattern_layout, P, t_neg, skip_surface):
    """chi2_terms for one track's base fit: x (the fit's input residuals u, v per surface, in the eta > 0 frame) in the
    layout of the base pattern, the skipped surface's coordinates dropped."""
    lay, vpos, m = pattern_layout
    x, isv, drop = [], [], []
    for S, hv in lay:
        if S == skip_surface:
            drop.append(len(x))
        x.append(u[S])
        isv.append(False)
        if hv:
            if S == skip_surface:
                drop.append(len(x))
            x.append(v[S])
            isv.append(True)
    x = np.array(x, np.float64)
    if t_neg and len(vpos):
        x[vpos] *= -1
    return chi2_terms(x, P, np.array(isv), drop)
