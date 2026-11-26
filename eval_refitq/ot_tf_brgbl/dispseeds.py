"""Phase 2, B3: the hybrid's four displaced (triplet) seed types, emulated in float from the CMSSW source (no LUT dump
exists for the triplet tables), per nonant on the stub copies the DTCs deliver, with no truncation (the extended chain
runs without truncation in CMSSW: maxstepoffset_extended_ = 10000).

Seed types (Settings.h seedlayers_, TrackletProcessorDisplaced / TrackletCalculatorDisplaced, CMSSW_20_1):
  8 L2L3L4: pair (L3, L4) + third L2;  9 L4L5L6: pair (L5, L6) + third L4;
 10 L2L3D1: pair (L2, L3) + third D1 -> here inner L2, middle L3, outer D1;  11 D1D2L2: pair (D1, D2) + third L2.
Triplet candidates (TripletEngineUnit: every outer x inner stub in the r/z bins and phi VM memories the middle stub's
LUT points to; no bend cut, no VM-router cuts) are approximated by geometric windows that contain the calculator's
acceptance: phi difference within the bound of |1/R| < the 1.91 GeV cut and |d0| < 10 cm, and the straight-line z0
within 27 cm plus the stubs' z uncertainty. The calculator (exacttracklet, three-point circle; r-z from points 1-2, or
1-3 when take3) then applies |1/R| < rinvcut, |z0| < 27 cm, |d0| < 10 cm and the in-sector window at r = 55 cm with the
d0 term (phicrit = phi0 - asin(0.5 rcrit rinv + d0 / rcrit)).

  python -B dispseeds.py <sample> <fnum>    -> out/dseeds_<sample>_fNN.npz
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
from own_resid import stub_arrays

CHUNK = 10
SEEDS = {8: (2, 3, 4, 0), 9: (4, 5, 6, 1), 10: (2, 3, 7, 1), 11: (2, 7, 8, 1)}   # inner, middle, outer, take3
RINVCUT = 0.01 * 0.299792458 * 3.8112 / 1.91
Z0CUT, D0CUT, RCRIT = 27.0, 10.0, 55.0
SIG_Z2S = 2.6                                     # half strip length + margin [cm]


def exact_triplet(r1, z1, p1, r2, z2, p2, r3, z3, p3, take3):
    x1, x2, x3 = r1 * np.cos(p1), r2 * np.cos(p2), r3 * np.cos(p3)
    y1, y2, y3 = r1 * np.sin(p1), r2 * np.sin(p2), r3 * np.sin(p3)
    dy21 = np.where(y2 - y1 == 0, 1e-9, y2 - y1)
    dy32 = np.where(y3 - y2 == 0, 1e-9, y3 - y2)
    k1 = -(x2 - x1) / dy21
    k2 = -(x3 - x2) / dy32
    b1 = 0.5 * (y2 + y1) - 0.5 * (x1 + x2) * k1
    b2 = 0.5 * (y3 + y2) - 0.5 * (x2 + x3) * k2
    with np.errstate(divide="ignore", invalid="ignore"):
        y0 = (b1 * k2 - b2 * k1) / (k2 - k1)
        x0 = (b1 - b2) / (k2 - k1)
    R = np.sqrt((x1 - x0) ** 2 + (y1 - y0) ** 2)
    rinv = 1.0 / R
    phi0 = 0.5 * np.pi + np.arctan2(y0, x0)
    d0 = -R + np.sqrt(x0 * x0 + y0 * y0)
    dphi = G.wrap(p3 - np.arctan2(y0, x0))
    neg = dphi < 0
    rinv = np.where(neg, -rinv, rinv)
    d0 = np.where(neg, -d0, d0)
    phi0 = G.wrap(np.where(neg, phi0 + np.pi, phi0))
    a0 = np.arctan2(-y0, -x0)
    b1_ = G.wrap(np.arctan2(y1 - y0, x1 - x0) - a0)
    b2_ = G.wrap(np.arctan2(y2 - y0, x2 - x0) - a0)
    b3_ = G.wrap(np.arctan2(y3 - y0, x3 - x0) - a0)
    with np.errstate(divide="ignore", invalid="ignore"):
        t12 = (z2 - z1) / np.abs(b2_ - b1_) / R
        z12 = (z1 * b2_ - z2 * b1_) / (b2_ - b1_)
        t13 = (z3 - z1) / np.abs(b3_ - b1_) / R
        z13 = (z1 * b3_ - z3 * b1_) / (b3_ - b1_)
    t = np.where(take3, t13, t12)
    z0 = np.where(take3, z13, z12)
    return rinv, phi0, d0, t, z0


def pairs(phiA, phiB, rA, rB, zA, zB, sz_A, sz_B, dphi_max):
    """Index pairs (a, b) with |phi_b - phi_a| < dphi_max (phi sorted search) and the straight-line z0 of the pair
    within Z0CUT plus the propagated z uncertainty."""
    ob = np.argsort(phiB)
    pb = phiB[ob]
    lo = np.searchsorted(pb, phiA - dphi_max)
    hi = np.searchsorted(pb, phiA + dphi_max)
    cnt = hi - lo
    if cnt.sum() == 0:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    ia = np.repeat(np.arange(len(phiA)), cnt)
    off = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
    ib = ob[np.repeat(lo, cnt) + off]
    dr = rB[ib] - rA[ia]
    with np.errstate(divide="ignore", invalid="ignore"):
        z0 = zA[ia] - rA[ia] * (zB[ib] - zA[ia]) / dr
        tol = 3.0 + (sz_A[ia] * rB[ib] + sz_B[ib] * rA[ia]) / np.abs(dr)
    ok = np.isfinite(z0) & (np.abs(z0) < Z0CUT + tol) & (np.abs(dr) > 1.0)
    return ia[ok], ib[ok]


def main():
    sample, fnum = sys.argv[1], int(sys.argv[2])
    nev = C.num_entries(sample, fnum)
    S = {k: [] for k in ("ev", "sector", "seed", "si", "sm", "so", "rinv", "phi0", "d0", "t", "z0", "tp")}
    H = {k: [] for k in ("ev", "seed", "sector", "reproduced", "tp")}
    cnt_all = []
    t0 = time.time()
    for start in range(0, nev, CHUNK):
        evs = C.read_events(sample, fnum, start, min(start + CHUNK, nev), tp_table=False, ext=True)
        for j, ev in enumerate(evs):
            e = start + j
            a = stub_arrays(ev["stub"])
            ci, co = a["ci"], a["co"]
            reg = np.asarray(ev["dtc"]["region"], np.int64)
            row = np.asarray(ev["dtc"]["otStubIdx"], np.int64)
            cnt = np.zeros((9, 4), np.int32)
            have = {}
            sz = np.where(a["ps"], 0.3, SIG_Z2S)
            sz = np.where(a["surf"] >= 7, np.where(a["ps"], 0.1, 0.3), sz)      # disc z is the plane
            for sec in range(9):
                rows_sec = np.unique(row[reg == sec])
                for sd, (li, lm, lo_, take3) in SEEDS.items():
                    I = rows_sec[a["surf"][rows_sec] == li]
                    M = rows_sec[a["surf"][rows_sec] == lm]
                    O = rows_sec[a["surf"][rows_sec] == lo_]
                    if not (len(I) and len(M) and len(O)):
                        continue
                    phiR = lambda rr: G.wrap(a["phi"][rr] - 2 * np.pi * sec / 9)
                    pI, pM, pO = phiR(I), phiR(M), phiR(O)
                    rI, rM, rO = a["r"][I], a["r"][M], a["r"][O]
                    bound = lambda r1, r2: 0.5 * RINVCUT * abs(r2 - r1) + D0CUT * abs(1 / r1 - 1 / r2) + 0.02
                    dMO = bound(np.median(rM), np.median(rO)) * 1.3
                    dIM = bound(np.median(rI), np.median(rM)) * 1.3
                    am, ao = pairs(pM, pO, rM, rO, a["z"][M], a["z"][O], sz[M], sz[O], dMO)
                    bi, bm = pairs(pI, pM, rI, rM, a["z"][I], a["z"][M], sz[I], sz[M], dIM)
                    if not (len(am) and len(bi)):
                        continue
                    if lo_ >= 7:      # discs on the side of the middle / inner stubs
                        keep = np.sign(a["z"][O[ao]]) == np.sign(a["z"][M[am]])
                        am, ao = am[keep], ao[keep]
                    # join on the middle stub
                    om = np.argsort(bm, kind="stable")
                    bi, bm = bi[om], bm[om]
                    lo = np.searchsorted(bm, am, "left")
                    hi = np.searchsorted(bm, am, "right")
                    n = hi - lo
                    if n.sum() == 0:
                        continue
                    k = np.repeat(np.arange(len(am)), n)
                    off = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
                    jj = np.repeat(lo, n) + off
                    iI, iM, iO = I[bi[jj]], M[am[k]], O[ao[k]]
                    if lm >= 7 or lo_ >= 7:
                        keep = (np.sign(a["z"][iI]) == np.sign(a["z"][iM])) | (lm < 7)
                        iI, iM, iO = iI[keep], iM[keep], iO[keep]
                    if not len(iI):
                        continue
                    g = lambda rr: (a["r"][rr], a["z"][rr], a["phi"][rr])
                    rinv, phi0, d0, t, z0 = exact_triplet(*g(iI), *g(iM), *g(iO), bool(take3))
                    phicrit = phi0 - np.arcsin(np.clip(0.5 * RCRIT * rinv + d0 / RCRIT, -1, 1))
                    ok = (np.abs(rinv) < RINVCUT) & (np.abs(z0) < Z0CUT) & (np.abs(d0) < D0CUT) & np.isfinite(t)
                    ok &= np.abs(G.wrap(phicrit - 2 * np.pi * sec / 9)) < np.pi / 9 + 0.005
                    m = np.flatnonzero(ok)
                    cnt[sec, sd - 8] = len(m)
                    if not len(m):
                        continue
                    iI, iM, iO = iI[m], iM[m], iO[m]
                    # truth: one particle credited on all three stubs (either cluster)
                    tp = np.full(len(m), -1, np.int64)
                    for cand in (ci[iM], co[iM]):
                        ok3 = (cand >= 0) & ((ci[iI] == cand) | (co[iI] == cand)) & ((ci[iO] == cand) | (co[iO] == cand))
                        tp = np.where((tp < 0) & ok3, cand, tp)
                    for kk, v in (("si", iI), ("sm", iM), ("so", iO), ("rinv", rinv[m]), ("phi0", phi0[m]),
                                  ("d0", d0[m]), ("t", t[m]), ("z0", z0[m]), ("tp", tp)):
                        S[kk].append(v)
                    S["ev"].append(np.full(len(m), e, np.int32)); S["sector"].append(np.full(len(m), sec, np.int8))
                    S["seed"].append(np.full(len(m), sd, np.int8))
                    have[(sd, sec)] = set(zip(iI.tolist(), iM.tolist(), iO.tolist()))
            cnt_all.append(cnt)
            # the hybrid's extended tracks of the triplet types: their seed-layer stubs reproduced?
            ext = ev.get("ext")
            if ext is not None:
                ti, so = ext["stub"]
                lay = a["surf"]
                for kx in range(len(ext["seedType"])):
                    sd = int(ext["seedType"][kx])
                    if sd < 8:
                        continue
                    li, lm, lo_, _ = SEEDS[sd]
                    rows = so[ti == kx]
                    ri, rm, ro = rows[lay[rows] == li], rows[lay[rows] == lm], rows[lay[rows] == lo_]
                    hv = have.get((sd, int(ext["phiSector"][kx])), set())
                    rep = any((int(x), int(y), int(z)) in hv for x in ri for y in rm for z in ro)
                    H["ev"].append(e); H["seed"].append(sd); H["sector"].append(int(ext["phiSector"][kx]))
                    H["reproduced"].append(rep); H["tp"].append(C.track_tp(ci, co, rows))
        print(f"{sample} f{fnum:02d}: {start + len(evs)}/{nev}, seeds {sum(len(x) for x in S['si'])}, "
              f"{time.time() - t0:.0f} s", flush=True)
    res = {f"s_{k}": (np.concatenate(v) if len(v) and isinstance(v[0], np.ndarray) else np.asarray(v))
           for k, v in S.items()}
    res.update({f"h_{k}": np.asarray(v) for k, v in H.items()})
    res["counts"] = np.asarray(cnt_all)
    out = os.path.join(C.OUT, f"dseeds_{sample}_f{fnum:02d}.npz")
    np.savez_compressed(out, **res)
    print("wrote", out, os.path.getsize(out) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    main()
