"""The chain's cluster columns in one (angle scenario, quantization scenario), per event of a canon_v5 AAAA file.
Plan: doc-archive/br-gbl/ANGLE_QUANT_PLAN.md, section 1. The scenario comes from the environment:
  DRB_QUANT = notruncfloat | truncfloat | trunc4744 | trunc4444
  DRB_ANGLE = both-angles | bending-only | non-bending-only | neither
The reference (both-angles, notruncfloat) returns the nano's columns unchanged.

Per event, the six columns the chain reads (globalR, globalPhi, globalZ, surface, globalClusterPhi,
globalClusterCotTheta) are replaced:
  positions   trunc4744 / trunc4444: the nano position + the quantization shift of the local x / y along the module's
              x / y axes; notruncfloat / truncfloat: the nano's;
  angles      local cot alpha (bending plane) and cot beta (non-bending), CMS frame: today's (notruncfloat), network
              float (truncfloat), 4-bit network (trunc4744, trunc4444); an absent angle (by the angle scenario, or a
              cluster without it) is replaced by the straight line from the origin through the cluster; the global
              direction d = cot a x + cot b y + n, oriented as the nano's, gives the azimuth and cot theta;
  removed     bending-only: cot theta -> NaN (the dct input); non-bending-only: the direction azimuth -> NaN (dph);
              neither: both NaN;
  cap         truncated scenarios: a cluster not sent gets surface -1 (in no window, not an own cluster); the cap is
              pT-ranked with the bending angle, random (cluster hash) without it.
"""
from __future__ import annotations

import os

import numpy as np

CL_DIR = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/clusters"
QUANTS = ("notruncfloat", "truncfloat", "trunc4744", "trunc4444")
ANGLES = ("both-angles", "bending-only", "non-bending-only", "neither")
LOCAL_BR = ("localCotAlpha", "localCotBeta", "hasAlpha", "hasBeta")
PART = 20
MAX_COT = 12.0


def scenario():
    q, a = os.environ.get("DRB_QUANT", "notruncfloat"), os.environ.get("DRB_ANGLE", "both-angles")
    assert q in QUANTS and a in ANGLES, (q, a)
    return q, a


def is_reference():
    return scenario() == ("notruncfloat", "both-angles")


def cap_kind(q=None, a=None):
    q0, a0 = scenario()
    q, a = q or q0, a or a0
    if q == "notruncfloat":
        return "none"
    return "pt" if a in ("both-angles", "bending-only") else "random"


def extra_branches():
    """Nano cluster columns the hook needs besides the chain's own."""
    return [] if is_reference() else list(LOCAL_BR)


class Hook:
    def __init__(self, sample, fnum):
        self.q, self.a = scenario()
        self.ref = is_reference()
        self.sample, self.fnum = sample, fnum
        self.part, self.P, self.off = -1, None, None
        if not self.ref:
            G = np.load(os.path.join(CL_DIR, "geometry.npz"))
            self.ex, self.ey, self.ez = G["ex"], G["ey"], G["ez"]

    def _load(self, part):
        P = dict(np.load(os.path.join(CL_DIR, f"{self.sample}_f{self.fnum:02d}_p{part}.npz")))
        self.P = P
        self.off = np.r_[0, np.cumsum(P["n_per_event"])]
        self.e0 = int(P["entry_start"])
        self.part = part

    def apply(self, cl, entry):
        """cl: the event's nano cluster columns (the chain's six, tpIdx and, outside the reference, LOCAL_BR)."""
        if self.ref:
            return cl
        part = entry // PART
        if part != self.part:
            self._load(part)
        j = entry - self.e0
        sl = slice(self.off[j], self.off[j + 1])
        n = len(cl["surface"])
        P = {k: v[sl] for k, v in self.P.items() if k not in ("entry_start", "entry_stop", "n_per_event")}
        assert len(P["mi"]) == n, ("cluster count differs from the emulation", self.sample, self.fnum, entry)
        out = dict(cl)
        mi = P["mi"].astype(np.int64)
        ex, ey, ez = self.ex[mi], self.ey[mi], self.ez[mi]
        R, ph, Z = (cl[c].astype(np.float64) for c in ("globalR", "globalPhi", "globalZ"))
        p = np.stack([R * np.cos(ph), R * np.sin(ph), Z], 1)
        if self.q in ("trunc4744", "trunc4444"):
            dlx = P["dlx_4744" if self.q == "trunc4744" else "dlx_4444"].astype(np.float64)
            p = p + dlx[:, None] * ex + P["dly_q"].astype(np.float64)[:, None] * ey
            out["globalR"], out["globalPhi"], out["globalZ"] = (np.hypot(p[:, 0], p[:, 1]).astype(np.float32),
                                                                np.arctan2(p[:, 1], p[:, 0]).astype(np.float32), p[:, 2].astype(np.float32))
        if self.q == "notruncfloat":
            ca, cb = cl["localCotAlpha"].astype(np.float64), cl["localCotBeta"].astype(np.float64)
            ha = (cl["hasAlpha"] > 0) & (np.abs(ca) <= MAX_COT)
            hb = (cl["hasBeta"] > 0) & (np.abs(cb) <= MAX_COT)
        elif self.q == "truncfloat":
            ca, cb, ha, hb = P["a_net"].astype(np.float64), P["b_net"].astype(np.float64), P["ha_net"], P["hb_net"]
        else:
            ca, cb, ha, hb = P["a_q4"].astype(np.float64), P["b_q4"].astype(np.float64), P["ha_q4"], P["hb_q4"]
        pn = np.einsum("ij,ij->i", p, ez)
        pn = np.where(np.abs(pn) > 1e-9, pn, 1e-9)
        ga, gb = np.einsum("ij,ij->i", p, ex) / pn, np.einsum("ij,ij->i", p, ey) / pn        # the straight line
        use_a = ha & (self.a in ("both-angles", "bending-only"))
        use_b = hb & (self.a in ("both-angles", "non-bending-only"))
        ca, cb = np.where(use_a, ca, ga), np.where(use_b, cb, gb)
        d = (ca[:, None] * ex + cb[:, None] * ey + ez) * P["sgn"].astype(np.float64)[:, None]
        phid = np.arctan2(d[:, 1], d[:, 0])
        cot = d[:, 2] / np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-12)
        if self.a in ("non-bending-only", "neither"):
            phid = np.full(n, np.nan)
        if self.a in ("bending-only", "neither"):
            cot = np.full(n, np.nan)
        out["globalClusterPhi"], out["globalClusterCotTheta"] = phid.astype(np.float32), cot.astype(np.float32)
        kind = cap_kind()
        if kind != "none":
            sent = P["sent_pt"] if kind == "pt" else P["sent_random"]
            out["surface"] = np.where(sent, cl["surface"], -1).astype(cl["surface"].dtype)
        return out
