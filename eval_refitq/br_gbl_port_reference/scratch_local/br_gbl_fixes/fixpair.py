"""The disc pair ranker's candidate pairs, labels and inputs, for the fix package's last cumulative line (plan:
FIX_PACKAGE.md, addendum of 17:20 CST, step 7). Copied on 2026-11-25 from the matrix agent's code, unchanged:
- PAIRS, region_of, pair_labels, pair_features from scratch_local/direct_regression_bdt/owpr.py;
- pair_rows_k from scratch_local/direct_regression_bdt/owslots.py.
The candidate dict c is fixchain.fetch_file's (keys trk, sidx, rank, feat, rz, own, t_ot, t_nwin, t_cross).
Truth (c["own"]) enters the labels only.
"""
from __future__ import annotations

import numpy as np

import drb
from partb import OUTER

PAIRS = {"barrel pair": (2, 3), "disc pair": (6, 7)}


def region_of(cross):
    b = cross[:, :4].any(1)
    dsc = cross[:, 4:].any(1)
    return np.where(b & dsc, 2, np.where(dsc, 1, 0))


def pair_rows_k(c, kmap, ptypes):
    """As owpr.pair_rows, with the nearest kmap[si] slots per surface and only the pair types ptypes."""
    nt = len(c["t_ot"])
    cross = c["t_cross"]
    first = np.full(nt, -1)
    for si in (7, 6, 3, 2):
        first = np.where(cross[:, si], si, first)
    ptype = np.where(np.isin(first, (2, 3)), 0, np.where(np.isin(first, (6, 7)), 1, -1))
    slots = {}
    for si in OUTER:
        kk = kmap[si]
        k = np.flatnonzero((c["sidx"] == si) & (c["rank"] < kk))
        lst = np.full((nt, kk), -1, np.int64)
        lst[c["trk"][k], c["rank"][k].astype(int)] = k
        slots[si] = lst
    rows = {"trk": [], "ptype": [], "a": [], "b": []}
    for p, (s1, s2) in enumerate(PAIRS.values()):
        if p not in ptypes:
            continue
        tt = np.flatnonzero(ptype == p)
        if not len(tt):
            continue
        opts = []
        for si in (s1, s2):
            kk = kmap[si]
            o = np.full((len(tt), kk + 1), -9, np.int64)
            cr = cross[tt, si]
            o[:, 0] = np.where(cr, -1, -2)
            o[:, 1:] = np.where(cr[:, None] & (slots[si][tt] >= 0), slots[si][tt], -9)
            opts.append(o)
        for ia in range(opts[0].shape[1]):
            for ib in range(opts[1].shape[1]):
                ca, cb = opts[0][:, ia], opts[1][:, ib]
                ok = (ca != -9) & (cb != -9) & ((ca >= 0) | (cb >= 0))
                rows["trk"].append(tt[ok]), rows["ptype"].append(np.full(ok.sum(), p, np.int8))
                rows["a"].append(ca[ok]), rows["b"].append(cb[ok])
    R = {k: np.concatenate(v) if v else np.zeros(0, np.int64) for k, v in rows.items()}
    od = np.lexsort((R["b"], R["a"], R["trk"]))
    return {k: v[od] for k, v in R.items()}, ptype, slots


def pair_labels(c, R, slots):
    """Member right: own cluster; or none on a crossed surface with no own cluster among the candidate slots; or not
    crossed."""
    nt = len(c["t_ot"])
    own_any = {si: np.zeros(nt, bool) for si in OUTER}
    for si in OUTER:
        lst = slots[si]
        ok = lst >= 0
        own_any[si] = (ok & c["own"][np.maximum(lst, 0)]).any(1)
    ra, rb = np.zeros(len(R["trk"]), bool), np.zeros(len(R["trk"]), bool)
    for p, (s1, s2) in enumerate(PAIRS.values()):
        m = R["ptype"] == p
        for member, si, rr in (("a", s1, ra), ("b", s2, rb)):
            x = R[member][m]
            t_ = R["trk"][m]
            rr[m] = np.where(x >= 0, c["own"][np.maximum(x, 0)], np.where(x == -2, True, ~own_any[si][t_]))
    return ra, rb


def pair_features(c, R):
    """No truth. Per member: u, v, dct, dph, slot index, present / none / not crossed, window count; the OT inputs; pair
    consistency; the pair type; the region."""
    S_ = np.float32(drb.SENTINEL)
    cols = []
    mem = {}
    for member in ("a", "b"):
        x = R[member]
        ok = x >= 0
        j = np.maximum(x, 0)
        f = np.where(ok[:, None], c["feat"][j], S_)
        rz = np.where(ok[:, None], c["rz"][j], np.nan)
        slot = np.where(ok, c["rank"][j], -1).astype(np.float32)
        flag = np.where(ok, 1.0, np.where(x == -2, -1.0, 0.0)).astype(np.float32)
        si = np.where(R["ptype"] == 0, 2, 6) + (1 if member == "b" else 0)
        nw = c["t_nwin"][R["trk"], si].astype(np.float32)
        cols += [f, slot[:, None], flag[:, None], nw[:, None]]
        mem[member] = (ok, f, rz)
    oka, fa, rza = mem["a"]
    okb, fb, rzb = mem["b"]
    both = oka & okb
    du = np.where(both, fb[:, 0] - fa[:, 0], S_)
    dv = np.where(both, fb[:, 1] - fa[:, 1], S_)
    dr = np.where(both, rzb[:, 0] - rza[:, 0], np.nan)
    dz = np.where(both, rzb[:, 1] - rza[:, 1], np.nan)
    drs = np.where(np.abs(dr) > 0.05, dr, np.sign(dr + 1e-12) * 0.05)
    tanl = c["t_ot"][R["trk"], drb.OT_FEAT.index("ot_tanL")]
    slope_rphi = np.where(both, du / drs, S_)                      # the chord against the OT direction in r-phi
    cot_chord = dz / drs
    slope_rz = np.where(both, cot_chord - tanl, S_)                # the chord's cot theta against the OT tan lambda
    ang = []
    for f in (fa, fb):
        ang.append(np.where(both, f[:, 3] - slope_rphi, S_))     # measured phi direction against the chord
        ang.append(np.where(both, (f[:, 2] + tanl) - cot_chord, S_))  # measured cot theta against the chord
    cols += [c["t_ot"][R["trk"]], np.column_stack([du, dv, slope_rphi, slope_rz] + ang).astype(np.float32),
             R["ptype"].astype(np.float32)[:, None], region_of(c["t_cross"])[R["trk"]].astype(np.float32)[:, None]]
    return np.concatenate(cols, axis=1, dtype=np.float32)
