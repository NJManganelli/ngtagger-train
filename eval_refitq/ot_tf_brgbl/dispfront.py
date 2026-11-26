"""Phase 2, B3 refined (PLAN.md deviation 16): the hybrid's displaced seeding front end ported from CMSSW_20_1_0_pre1
(read only), then the displaced calculator's cuts as in B3 (dispseeds.py).

Ported, per nonant, on the DTC stub copies (ot_chain.event_copies: the digitized phi / z / r words, phicorr in the
barrel):
- TrackletLUT::initVMRTable / getVMRLookup (non-combined "older" tables, as TrackletProcessorDisplaced and VMRouterCM
  build them for the triplet seeds): the middle stub's inner and innerthird tables (r-z windows into the second and
  third layer, straight lines through |z0| < z0cut = 15 cm), and the VM binning of the second / third stubs (the "me"
  table in the barrel, the "disk" table for D2, VMRouterCM's r binning for D1 in L2L3D1);
- the VM phi bins (VMRouterCM: the AllStubs region bits, then nbitsvmte bits) and the extended wiring
  (data/seedWiring.json, as TrackletConfigBuilder reads it): which second / third VM memories each
  TrackletProcessorDisplaced instance reads for the middle stubs of its AllStubs region;
- VMStubsTEMemory::addVMStub: the binned memories keep at most 15 stubs per bin (maxStubsPerBin), in VM-router order;
- TrackletProcessorDisplaced / TripletEngineUnit: the projection bins (start, next), the fine r-z window
  (rzbinfirst, rzdiffmax), every second x third stub combination passing it; the innerthird lookup failing leaves the
  third window at zero, as in CMSSW.
Not emulated: the processor's step budget (108 + 10000 steps, 10 triplet units): the triplets per instance are
counted against it. Then exact_triplet and the cuts of B3, in float, on the same stub positions as B3.

  python -B dispfront.py <sample> <fnum>    -> out/dseedsP_<sample>_fNN.npz (dseeds format) + step-budget counts
"""
from __future__ import annotations

import json
import math
import os
import re
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "hybrid"))
import otcommon as C  # noqa: E402
import geom as G  # noqa: E402
import ot_chain as OC  # noqa: E402
import ot_dtc as D  # noqa: E402
from own_resid import stub_arrays  # noqa: E402
from dispseeds import SEEDS, exact_triplet, RINVCUT, Z0CUT, D0CUT, RCRIT  # noqa: E402

OC.set_discs(True, True)
WIRING = "/Users/nmangane/smartpixels/cmssw/work/arm/CMSSW_20_1_0_pre1/src/L1Trigger/TrackFindingTracklet/data/seedWiring.json"

# ---- trklet::Settings (Settings.h, CMSSW_20_1_0_pre1) -----------------------------------------------------------
N_LAYER = 6
ZLENGTH, RMAXDISK = 120.0, 120.0
DRMAX, DZMAX = RMAXDISK / 32.0, ZLENGTH / 32.0
RMEAN = [i * RMAXDISK / 4096 for i in (851, 1269, 1784, 2347, 2936, 3697)]
ZMEAN = [i * ZLENGTH / 2048 for i in (2239, 2645, 3163, 3782, 4523)]
RMINDISKVM, RMAXDISKVM, RMINDISKL2OVERLAPVM, RMAXDISKL1OVERLAPVM = 22.5, 67.0, 40.0, 45.0
NLONGVMBINS = 8
Z0CUT_VM = 15.0                       # settings_.z0cut(), the prompt value, in getVMRLookup
RDSS_INNER = (68.9391, 78.7750, 85.4550, 96.3150, 102.3160)
RDSS_OUTER = (66.4903, 76.7750, 84.4562, 94.9920, 102.3160)
HALFSTRIP = 2.5
VMRZBITS = (7, 7, 7, 7, 7, 7, 3, 3, 3, 3, 3)
VMRRBITS = (4, 4, 4, 4, 4, 4, 8, 8, 8, 8, 8)
NZBITS, NRBITS, NPHIBITS = D.NZBITS_L, D.NRBITS_L, D.NPHIBITS_L
NBITSALLSTUBS = (3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2)
NBITSVMTE = {1: {8: 3, 9: 3, 10: 2, 11: 2}, 2: {10: 2, 11: 1}}      # nbitsvmtecm_[inner][iSeed]
MAXSTUBSPERBIN = 15
SEED_L2L3, SEED_L1D1, SEED_L2D1, SEED_L2L3D1, SEED_D1D2L2 = 1, 6, 7, 10, 11
L1, L2, L3, L4, L5, L6, D1, D2 = range(8)
MAXSTEP_TPD = 108 + 10000
# CMSSW names: TPD_<first><second><third>; first = the looped (middle) stub, second / third = VM memories
TPD_LAYERS = {8: (L3, L4, L2), 9: (L5, L6, L4), 10: (L2, L3, D1), 11: (D1, D2, L2)}
WIRE_NAME = {8: "L3L4L2", 9: "L5L6L4", 10: "L2L3D1", 11: "D1D2L2"}
# position of first / second / third in this study's (inner, middle, outer) order of SEEDS
TO_IMO = {8: (1, 2, 0), 9: (1, 2, 0), 10: (0, 1, 2), 11: (1, 2, 0)}
REGION_OF_LETTER = {c: i for i, c in enumerate("ABCD")} | {c: i for i, c in enumerate("abcd")} | \
    {c: i for i, c in enumerate("xyzw")}


def rdss(layerdisk, ibin):
    tab = RDSS_INNER if layerdisk < N_LAYER + 2 else RDSS_OUTER
    return tab[ibin // 2] + HALFSTRIP * (-1 if ibin % 2 == 0 else 1)


def trunc(x):
    return int(math.trunc(x))


def get_vmr_lookup(layerdisk, z, r, dz, dr, iseed=-1):
    """TrackletLUT::getVMRLookup."""
    z0cut = Z0CUT_VM
    if layerdisk < N_LAYER:
        if iseed == SEED_L2L3 and abs(z) < 52.0:
            return -1
        rmean = RMEAN[layerdisk]
        rr1, rr2 = rmean / (r + 0.5 * dr), rmean / (r - 0.5 * dr)
        zs = [(z - 0.5 * dz) * rr1 + z0cut * (rr1 - 1.0), (z + 0.5 * dz) * rr1 + z0cut * (rr1 - 1.0),
              (z - 0.5 * dz) * rr2 + z0cut * (rr2 - 1.0), (z + 0.5 * dz) * rr2 + z0cut * (rr2 - 1.0),
              (z - 0.5 * dz) * rr1 - z0cut * (rr1 - 1.0), (z + 0.5 * dz) * rr1 - z0cut * (rr1 - 1.0),
              (z - 0.5 * dz) * rr2 - z0cut * (rr2 - 1.0), (z + 0.5 * dz) * rr2 - z0cut * (rr2 - 1.0)]
        zmin, zmax = min(zs), max(zs)
        nb = NLONGVMBINS * NLONGVMBINS
        zb1 = trunc(nb * (zmin + ZLENGTH) / (2 * ZLENGTH))
        zb2 = trunc(nb * (zmax + ZLENGTH) / (2 * ZLENGTH))
        if zb1 >= nb or zb2 < 0:
            return -1
        zb2 = min(zb2, nb - 1)
        zb1 = max(zb1, 0)
        value = zb1 // 8
        value *= 2
        if zb2 // 8 - zb1 // 8 > 0:
            value += 1
        value *= 8
        value += zb1 & 7
        value += min(zb2 - zb1, 7) << 7
        return value
    if abs(z) < 2.0 * z0cut:
        return -1
    zmean = ZMEAN[layerdisk - N_LAYER]
    if z < 0:
        zmean = -zmean
    rs = [(r + 0.5 * dr) * (zmean + z0cut) / (z + 0.5 * dz + z0cut), (r - 0.5 * dr) * (zmean - z0cut) / (z + 0.5 * dz - z0cut),
          (r + 0.5 * dr) * (zmean + z0cut) / (z - 0.5 * dz + z0cut), (r - 0.5 * dr) * (zmean - z0cut) / (z - 0.5 * dz - z0cut),
          (r + 0.5 * dr) * (zmean - z0cut) / (z + 0.5 * dz - z0cut), (r - 0.5 * dr) * (zmean + z0cut) / (z + 0.5 * dz + z0cut),
          (r + 0.5 * dr) * (zmean - z0cut) / (z - 0.5 * dz - z0cut), (r - 0.5 * dr) * (zmean + z0cut) / (z - 0.5 * dz + z0cut)]
    rmin, rmax = min(rs), max(rs)
    nb = NLONGVMBINS * NLONGVMBINS // 2
    rmindisk, rmaxdisk = RMINDISKVM, RMAXDISKVM
    if iseed == SEED_L1D1:
        rmaxdisk = RMAXDISKL1OVERLAPVM
    if iseed == SEED_L2D1:
        rmindisk = RMINDISKL2OVERLAPVM
    if iseed == SEED_L2L3D1:
        rmaxdisk = RMAXDISK
    if rmin > rmaxdisk:
        return -1
    rmax = min(rmax, rmaxdisk)
    if rmax < rmindisk:
        return -1
    rmin = max(rmin, rmindisk)
    rb1 = trunc(nb * (rmin - RMINDISKVM) / (RMAXDISKVM - RMINDISKVM))
    rb2 = trunc(nb * (rmax - RMINDISKVM) / (RMAXDISKVM - RMINDISKVM))
    if iseed == SEED_L2L3D1:
        rb1 = trunc(nb * (rmin - 40.0) / (RMAXDISK - 40.0))
        rb2 = trunc(nb * (rmax - 40.0) / (RMAXDISK - 40.0))
    rb2 = min(rb2, nb - 1)
    rb1 = max(rb1, 0)
    overlap = iseed in (SEED_L1D1, SEED_L2D1, SEED_L2L3D1)
    value = rb1 // 8
    if overlap and z < 0:
        value += 4
    value *= 2
    if rb2 // 8 - rb1 // 8 > 0:
        value += 1
    value *= 8
    value += rb1 & 7
    deltar = min(rb2 - rb1, 7)
    value += deltar << (7 if overlap else 6)
    return value


def vmr_table(layerdisk, kind):
    """TrackletLUT::initVMRTable(layerdisk, kind, region, combined=false): the value per (iz << rbits) + ir."""
    zbits, rbits = VMRZBITS[layerdisk], VMRRBITS[layerdisk]
    if layerdisk < N_LAYER:
        zmin, zmax = -ZLENGTH, ZLENGTH
        rmin, rmax = RMEAN[layerdisk] - DRMAX, RMEAN[layerdisk] + DRMAX
    else:
        rmin, rmax = 0.0, RMAXDISK
        zmin, zmax = ZMEAN[layerdisk - N_LAYER] - DZMAX, ZMEAN[layerdisk - N_LAYER] + DZMAX
    dr, dz = (rmax - rmin) / (1 << rbits), (zmax - zmin) / (1 << zbits)
    nb = NLONGVMBINS * NLONGVMBINS
    out = []
    for iz in range(1 << zbits):
        for ir in range(1 << rbits):
            r = rmin + (ir + 0.5) * dr
            z = zmin + (iz + 0.5) * dz
            if layerdisk >= N_LAYER and ir < 10:
                r = rdss(layerdisk, ir)
            if layerdisk < N_LAYER:
                b = trunc(nb * (z * RMEAN[layerdisk] / r + ZLENGTH) / (2 * ZLENGTH))
            else:
                b = trunc(nb * (r * ZMEAN[layerdisk - N_LAYER] / z - RMINDISKVM) / (RMAXDISK - RMINDISKVM))
            b = min(max(b, 0), nb - 1)
            if kind == "me":
                out.append(b)
            elif kind == "disk":
                b = trunc(0.5 * nb * (r * ZMEAN[layerdisk - N_LAYER] / z - RMINDISKVM) / (RMAXDISKVM - RMINDISKVM))
                out.append(0 if (b < 0 or b >= nb // 2) else b)
            elif kind == "inner":
                if layerdisk in (L1, L3, L5, D1, D1 + 2):
                    out.append(get_vmr_lookup(layerdisk + 1, z, r, dz, dr))
                elif layerdisk == L2:
                    out.append(get_vmr_lookup(L3, z, r, dz, dr, SEED_L2L3))
            elif kind == "inneroverlap":                   # (validation only: the dumped L1D1 / L2D1 tables)
                if layerdisk in (L1, L2):
                    out.append(get_vmr_lookup(N_LAYER, z, r, dz, dr, layerdisk + 6))
            elif kind == "innerthird":
                if layerdisk == L2:
                    out.append(get_vmr_lookup(D1, z, r, dz, dr, SEED_L2L3D1))
                elif layerdisk == L5:
                    out.append(get_vmr_lookup(L4, z, r, dz, dr))
                elif layerdisk == L3:
                    out.append(get_vmr_lookup(L2, z, r, dz, dr))
                elif layerdisk == D1:
                    out.append(get_vmr_lookup(L2, z, r, dz, dr))
    return np.array(out, np.int64)


_TABLES = {}


def table(layerdisk, kind):
    if (layerdisk, kind) not in _TABLES:
        _TABLES[(layerdisk, kind)] = vmr_table(layerdisk, kind)
    return _TABLES[(layerdisk, kind)]


def load_wiring():
    s = re.sub(r"//[^\n]*", "", open(WIRING).read())
    s = re.sub(r",(\s*[\]}])", r"\1", s)
    return json.loads(s)


def cell_index(cp, idx, layerdisk):
    """(indexz << rbits) + indexr as TrackletProcessorDisplaced / VMRouterCM (the "Old" indices) compute them."""
    zbits, rbits = VMRZBITS[layerdisk], VMRRBITS[layerdisk]
    nz, nr = NZBITS[layerdisk], NRBITS[layerdisk]
    iz = cp.iz[idx].astype(np.int64)
    ir = cp.ir[idx].astype(np.int64)
    izc = ((1 << (nz - 1)) + iz) >> (nz - zbits)
    if layerdisk < N_LAYER:
        irc = ((1 << (nr - 1)) + ir) >> (nr - rbits)
    else:
        izc = np.where(cp.neg[idx], (1 << zbits) - izc, izc)
        irc = np.where(cp.ps[idx], ir >> (nr + 1 - rbits), ir)
    izc = np.clip(izc, 0, (1 << zbits) - 1)
    irc = np.clip(irc, 0, (1 << rbits) - 1)
    return (izc << rbits) + irc


def phi_word(cp, idx):
    return np.where(cp.layer[idx] <= 6, cp.phicorr[idx], cp.iphi[idx]).astype(np.int64)


def vm_entries(cp, idx, layerdisk, iseed, position, rphys):
    """VMRouterCM for the triplet seed iseed: (region, ivmte, large bin, fine bin, keep) of the copies idx on
    layerdisk as the second (position 1) or third (position 2) stub; keep False where the router skips the stub."""
    inner = 2 if (iseed == SEED_L2L3D1 and position == 2) or (iseed == SEED_D1D2L2 and position == 2) else 1
    nvm = NBITSVMTE[inner][iseed]
    nas = NBITSALLSTUBS[layerdisk]
    nphi = NPHIBITS[layerdisk]
    ph = phi_word(cp, idx)
    region = ph >> (nphi - nas)
    ivm = (ph >> (nphi - nas - nvm)) & ((1 << nvm) - 1)
    keep = np.ones(len(idx), bool)
    if layerdisk < N_LAYER:
        v = table(layerdisk, "me")[cell_index(cp, idx, layerdisk)]
        large, fine = v >> 3, v & 7
    elif iseed == SEED_L2L3D1 and position == 2:          # D1 as the third stub of L2L3D1: VMRouterCM's r binning
        two_s = ~cp.ps[idx]
        rr = np.maximum(rphys, RMINDISKVM)
        use = two_s | (rphys > RMINDISKL2OVERLAPVM)
        nb = NLONGVMBINS * NLONGVMBINS // 2
        rb = np.clip(np.trunc(nb * (rr - RMINDISKL2OVERLAPVM) / (RMAXDISK - RMINDISKL2OVERLAPVM)).astype(np.int64), 0, nb - 1)
        large, fine = rb >> 3, rb & 7
        keep &= use
        large = large + np.where(cp.neg[idx], 4, 0)
    else:                                                  # D2 as the second stub of D1D2L2: the "disk" table
        v = table(layerdisk, "disk")[cell_index(cp, idx, layerdisk)]
        keep &= v != 0
        large, fine = v >> 3, v & 7
        large = large + np.where(cp.neg[idx], 4, 0)
    return region, ivm, large, fine, keep


def decode_middle(lut1, lut2, iseed, neg):
    """TrackletProcessorDisplaced: the projection fields of the middle stub's lookups (lut1 = inner, lut2 = innerthird;
    the third fields are zero when lut2 is -1, as in CMSSW)."""
    nbout = 3 - (1 if iseed == SEED_D1D2L2 else 0)
    lutshift = 10
    has2 = lut2 != -1
    lv = np.where(has2, lut1 + (np.maximum(lut2, 0) << lutshift), lut1)
    bits = lambda v, lo, n: (v >> lo) & ((1 << n) - 1)
    rzf_out = bits(lv, 0, 3)
    next_out = bits(lv, 3, 1)
    start_out = bits(lv, 4, nbout)
    rzd_out = bits(lv, 4 + nbout, 3)
    if iseed == SEED_D1D2L2:
        start_out = start_out + np.where(neg, 1 << nbout, 0)
    rzf_in = bits(lv, lutshift, 3)
    next_in = bits(lv, lutshift + 3, 1)
    start_in = bits(lv, lutshift + 4, 3)
    rzd_in = bits(lv, lutshift + 7, 3)
    if iseed == SEED_D1D2L2:
        nl = NLONGVMBINS
        m = neg
        s_new = nl - 1 - start_in - next_in
        f_new = np.where(next_in == 1, nl - (rzf_in + rzd_in - nl), nl - 1 - rzf_in - rzd_in)
        start_in = np.where(m, s_new, start_in)
        rzf_in = np.where(m, np.maximum(f_new, 0), rzf_in)
    return rzf_out, next_out, start_out, rzd_out, rzf_in, next_in, start_in, rzd_in


def accept_matrix(start, nxt, rzf, rzd, large, fine):
    """[middle, stub] acceptance of TripletEngineUnit: the stub's large bin in {start, start + next}, its fine bin
    (+ 8 in the next bin) within [rzf, rzf + rzd]."""
    lb = large[None, :]
    in_first = lb == start[:, None]
    in_next = (nxt[:, None] == 1) & (lb == start[:, None] + 1)
    rz = fine[None, :] + np.where(in_next, 8, 0)
    ok = (in_first | in_next) & (rz >= rzf[:, None]) & (rz - rzf[:, None] <= rzd[:, None])
    return ok


def truncate_memories(region, ivm, large, order, keep):
    """At most 15 stubs per (memory, large bin), in VM-router order."""
    idx = np.flatnonzero(keep)
    o = idx[np.lexsort((order[idx], large[idx], ivm[idx], region[idx]))]
    key = (region[o] * 64 + ivm[o]) * 64 + large[o]
    first = np.r_[True, key[1:] != key[:-1]] if len(o) else np.zeros(0, bool)
    start = np.maximum.accumulate(np.where(first, np.arange(len(o)), 0)) if len(o) else np.zeros(0, np.int64)
    rank = np.arange(len(o)) - start
    out = np.zeros(len(keep), bool)
    out[o[rank < MAXSTUBSPERBIN]] = True
    return out


def main():
    sample, fnum = sys.argv[1], int(sys.argv[2])
    wiring = load_wiring()
    nev = C.num_entries(sample, fnum)
    S = {k: [] for k in ("ev", "sector", "seed", "si", "sm", "so", "rinv", "phi0", "d0", "t", "z0", "tp")}
    H = {k: [] for k in ("ev", "seed", "sector", "reproduced", "tp")}
    cnt_all, budget = [], []
    t0 = time.time()
    for start in range(0, nev, 10):
        evs = C.read_events(sample, fnum, start, min(start + 10, nev), tp_table=False, ext=True)
        for j, ev in enumerate(evs):
            e = start + j
            a = stub_arrays(ev["stub"])
            ci, co = a["ci"], a["co"]
            cp = OC.event_copies(ev["stub"], ev["dtc"])
            ld_all = cp.layer.astype(np.int64) - 1
            cnt = np.zeros((9, 4), np.int32)
            have = {}
            for sec in range(9):
                insec = cp.region == sec
                for sd, (ld1, ld2, ld3) in TPD_LAYERS.items():
                    i1 = np.flatnonzero(insec & (ld_all == ld1))
                    i2 = np.flatnonzero(insec & (ld_all == ld2))
                    i3 = np.flatnonzero(insec & (ld_all == ld3))
                    if not (len(i1) and len(i2) and len(i3)):
                        continue
                    # second / third VM memories (one entry per copy; the 15-per-bin cap per memory and bin)
                    reg2, ivm2, lg2, fn2, k2 = vm_entries(cp, i2, ld2, sd, 1, a["r"][cp.row[i2]])
                    reg3, ivm3, lg3, fn3, k3 = vm_entries(cp, i3, ld3, sd, 2, a["r"][cp.row[i3]])
                    k2 = truncate_memories(reg2, ivm2, lg2, cp.order[i2], k2)
                    k3 = truncate_memories(reg3, ivm3, lg3, cp.order[i3], k3)
                    # middle stubs: AllStubs region, lookups
                    nas = NBITSALLSTUBS[ld1]
                    reg1 = phi_word(cp, i1) >> (NPHIBITS[ld1] - nas)
                    cidx = cell_index(cp, i1, ld1)
                    lut1 = table(ld1, "inner")[cidx]
                    lut2 = table(ld1, "innerthird")[cidx]
                    okm = lut1 != -1
                    dec = decode_middle(lut1, lut2, sd, cp.neg[i1])
                    nnv = NBITSVMTE[1][sd]
                    nnv3 = NBITSVMTE[2 if sd in (SEED_L2L3D1, SEED_D1D2L2) else 1][sd]
                    trip = []
                    for reg_letter, w in wiring[WIRE_NAME[sd]].items():
                        mid_regions = [REGION_OF_LETTER[x[0]] for x in w["middlestub"]]
                        outs = {(REGION_OF_LETTER[x[0]], (int(x[1:]) - 1) & ((1 << nnv) - 1)) for x in w["outerstub"]}
                        ins = {(REGION_OF_LETTER[x[0]], (int(x[1:]) - 1) & ((1 << nnv3) - 1)) for x in w["innerstub"]}
                        mm = np.flatnonzero(okm & np.isin(reg1, mid_regions))
                        al2 = np.zeros(4 * 64, bool)
                        al2[[r * 64 + v for r, v in outs]] = True
                        al3 = np.zeros(4 * 64, bool)
                        al3[[r * 64 + v for r, v in ins]] = True
                        o2 = np.flatnonzero(k2 & al2[np.clip(reg2, 0, 3) * 64 + ivm2] & (reg2 < 4))
                        o3 = np.flatnonzero(k3 & al3[np.clip(reg3, 0, 3) * 64 + ivm3] & (reg3 < 4))
                        if not (len(mm) and len(o2) and len(o3)):
                            budget.append(0)
                            continue
                        rzf_o, nx_o, st_o, rzd_o, rzf_i, nx_i, st_i, rzd_i = (x[mm] for x in dec)
                        A2 = accept_matrix(st_o, nx_o, rzf_o, rzd_o, lg2[o2], fn2[o2])
                        A3 = accept_matrix(st_i, nx_i, rzf_i, rzd_i, lg3[o3], fn3[o3])
                        n2, n3 = A2.sum(1), A3.sum(1)
                        ntr = n2 * n3
                        budget.append(int(ntr.sum()))
                        if not ntr.sum():
                            continue
                        _, c2 = np.nonzero(A2)                        # row-major: grouped by middle stub
                        _, c3 = np.nonzero(A3)
                        s2 = np.cumsum(n2) - n2
                        s3 = np.cumsum(n3) - n3
                        mrep = np.repeat(np.arange(len(mm)), ntr)
                        k = np.arange(ntr.sum()) - np.repeat(np.cumsum(ntr) - ntr, ntr)
                        sec2 = c2[s2[mrep] + k // n3[mrep]]
                        thi3 = c3[s3[mrep] + k % n3[mrep]]
                        trip.append(np.column_stack([mm[mrep], o2[sec2], o3[thi3]]))
                    if not trip:
                        continue
                    T = np.unique(np.concatenate(trip), axis=0)          # (first, second, third) local indices
                    first, second, third = cp.row[i1[T[:, 0]]], cp.row[i2[T[:, 1]]], cp.row[i3[T[:, 2]]]
                    pos = TO_IMO[sd]
                    imo = [None, None, None]
                    imo[pos[0]], imo[pos[1]], imo[pos[2]] = first, second, third
                    iI, iM, iO = (np.asarray(x, np.int64) for x in imo)
                    take3 = bool(SEEDS[sd][3])
                    g = lambda rr: (a["r"][rr], a["z"][rr], a["phi"][rr])
                    rinv, phi0, d0, t, z0 = exact_triplet(*g(iI), *g(iM), *g(iO), take3)
                    phicrit = phi0 - np.arcsin(np.clip(0.5 * RCRIT * rinv + d0 / RCRIT, -1, 1))
                    ok = (np.abs(rinv) < RINVCUT) & (np.abs(z0) < Z0CUT) & (np.abs(d0) < D0CUT) & np.isfinite(t)
                    ok &= np.abs(G.wrap(phicrit - 2 * np.pi * sec / 9)) < np.pi / 9 + 0.005
                    m = np.flatnonzero(ok)
                    cnt[sec, sd - 8] = len(m)
                    if not len(m):
                        continue
                    iI, iM, iO = iI[m], iM[m], iO[m]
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
    res["tpd_triplets_per_instance"] = np.asarray(budget, np.int64)
    out = os.path.join(C.OUT, f"dseedsP_{sample}_f{fnum:02d}.npz")
    np.savez_compressed(out, **res)
    b = np.asarray(budget)
    print("wrote", out, os.path.getsize(out) / 1e6, "MB; instances over the step budget:", int((b > MAXSTEP_TPD).sum()),
          "of", len(b), flush=True)


if __name__ == "__main__":
    main()
