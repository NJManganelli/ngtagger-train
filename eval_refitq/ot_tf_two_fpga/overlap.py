"""Pass 1 of the two-FPGA layout study (TWO_FPGA_LAYOUT.md, items 1-5): per file, the compact inputs for the
eta-split overlap measurement.

  python -B overlap.py <fnum>          (TTbar 8, 9 or 10 only)  -> out/ov_ttbar_fNN.npz

Read only: the canon_v5 AAAA nano (stubs, DTC copies), the OT study's seeds (out/seeds_*), candidate files
(out/cands5_* = tag-5 windows, out/cands4_* = tag-4 windows) from ~/smartpixels/scratch_local/ot_tf_brgbl/.
Stored:
- per stub copy histogram near z = 0, per nonant-event, barrel layer, native DTC side, signed z bin of 0.5 cm in
  [-80, 80) cm; totals per nonant-event by native side (barrel, discs);
- per seed: event, sector, type, rows / z / r / layer / native side of the two seed stubs, 1/R, tan lambda, z0;
- per barrel crossing: seed index, layer, crossing z, window half-width in z (tag 5, tag 4);
- per disc crossing: seed index, disc side; per candidate: crossing index, stub z, native side, barrel flag.
No truth is read.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

OT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl"
sys.path.insert(0, OT)
import otcommon as C  # noqa: E402  (read-only import; run with python -B)
import geom as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
ZB = np.arange(-80.0, 80.0 + 1e-9, 0.5)          # signed z bins for the overlap histograms
NZB = len(ZB) - 1


def side_code_to_sign(disc_z, disc_code):
    """Which DTC side code (channel % 24 // 12) is +z: by the disc stubs (their z sign is unambiguous)."""
    m0 = disc_code == 0
    frac_pos0 = float(np.mean(disc_z[m0] > 0)) if m0.any() else 0.5
    return (1, -1) if frac_pos0 > 0.5 else (-1, 1), frac_pos0


def main():
    fnum = int(sys.argv[-1])
    assert len(sys.argv) == 2 or sys.argv[1] == "ttbar"
    assert fnum in (8, 9, 10), "validation / test TTbar files only"
    import uproot
    t0 = time.time()
    tree = uproot.open(C.nano_path("ttbar", fnum))["Events"]
    br = ["L1TOTStub_layer", "L1TOTStub_z", "L1TOTStub_r", "L1TOTStubDTC_region", "L1TOTStubDTC_channel",
          "L1TOTStubDTC_otStubIdx"]
    a = tree.arrays(br, library="np")
    nev = len(a["L1TOTStub_layer"])
    lay = [np.asarray(x, np.int16) for x in a["L1TOTStub_layer"]]
    zz = [np.asarray(x, np.float32) for x in a["L1TOTStub_z"]]
    rr = [np.asarray(x, np.float32) for x in a["L1TOTStub_r"]]
    reg = [np.asarray(x, np.int16) for x in a["L1TOTStubDTC_region"]]
    ch = [np.asarray(x, np.int16) for x in a["L1TOTStubDTC_channel"]]
    row = [np.asarray(x, np.int64) for x in a["L1TOTStubDTC_otStubIdx"]]
    del a
    # native side code per stub (from any of its copies); consistency across copies
    code = []
    incons = 0
    for e in range(nev):
        c = np.full(len(lay[e]), -1, np.int16)
        sc = (ch[e] % 24) // 12
        c[row[e]] = sc
        chk = np.zeros(len(lay[e]), np.int16) - 1
        np.maximum.at(chk, row[e], sc)
        incons += int(np.sum((chk >= 0) & (chk != c)))
        code.append(c)
    allz = np.concatenate(zz)
    alll = np.concatenate(lay)
    allc = np.concatenate(code)
    disc = alll >= 11
    (s0, s1), frac_pos0 = side_code_to_sign(allz[disc & (allc >= 0)], allc[disc & (allc >= 0)])
    sign_of_code = np.array([s0, s1], np.int8)
    nat = [np.where(c >= 0, sign_of_code[np.maximum(c, 0)], 0).astype(np.int8) for c in code]
    natall = np.concatenate(nat)
    barrel = (alll <= 6) & (natall != 0)
    zsign = np.where(allz >= 0, 1, -1)
    mism_barrel = int(np.sum(barrel & (natall != zsign)))
    mism_disc = int(np.sum(disc & (natall != 0) & (natall != zsign)))
    # per nonant-event histograms of stub copies (barrel, near z = 0) and totals
    H = np.zeros((nev * 9, 6, 2, NZB), np.int16)
    TOT = np.zeros((nev * 9, 2, 2), np.int32)          # [ne, barrel/disc, native - / +]
    SLOT = np.zeros((nev * 9, 2, 2, 12), np.int32)     # copies per [ne, own/neighbour region, side code, slot]
    for e in range(nev):
        r_ = row[e]
        ne = e * 9 + reg[e].astype(np.int64)
        L = lay[e][r_].astype(np.int64)
        n_ = nat[e][r_]
        z_ = zz[e][r_]
        isb = L <= 6
        sidx = (n_ > 0).astype(np.int64)
        np.add.at(TOT, (ne, (~isb).astype(np.int64), sidx), 1)
        np.add.at(SLOT, (ne, (ch[e] // 24).astype(np.int64), ((ch[e] % 24) // 12).astype(np.int64),
                         (ch[e] % 12).astype(np.int64)), 1)
        zb = np.floor((z_ + 80.0) / 0.5).astype(np.int64)
        m = isb & (zb >= 0) & (zb < NZB)
        np.add.at(H, (ne[m], L[m] - 1, sidx[m], zb[m]), 1)
    # seeds
    sd = np.load(os.path.join(OT, "out", f"seeds_ttbar_f{fnum:02d}.npz"))
    s_ev = sd["s_ev"].astype(np.int64)
    s_in, s_out = sd["s_inner"].astype(np.int64), sd["s_outer"].astype(np.int64)
    offs = np.r_[0, np.cumsum([len(x) for x in lay])]
    gi, go = offs[s_ev] + s_in, offs[s_ev] + s_out
    allr = np.concatenate(rr)
    S = {"ev": s_ev.astype(np.int32), "sector": sd["s_sector"].astype(np.int8), "seed": sd["s_seed"].astype(np.int8),
         "z_in": allz[gi], "z_out": allz[go], "r_in": allr[gi], "r_out": allr[go],
         "l_in": alll[gi].astype(np.int8), "l_out": alll[go].astype(np.int8),
         "n_in": natall[gi], "n_out": natall[go],
         "rinv": sd["s_rinv"].astype(np.float32), "t": sd["s_t"].astype(np.float32),
         "z0": sd["s_z0"].astype(np.float32)}
    # crossings: z at each barrel layer from the OT study's crossing rule (radius table from TTbar 8 geometry)
    rt_ev = [0, 1, 2, 3, 4]
    tr8 = uproot.open(C.nano_path("ttbar", 8))["Events"].arrays(["L1TOTStub_layer", "L1TOTStub_r", "L1TOTStub_z"],
                                                               entry_stop=5, library="np")
    rt = G.RTable(np.concatenate([np.asarray(tr8["L1TOTStub_layer"][i], np.int64) for i in rt_ev]),
                  np.concatenate([np.asarray(tr8["L1TOTStub_r"][i]) for i in rt_ev]),
                  np.concatenate([np.asarray(tr8["L1TOTStub_z"][i]) for i in rt_ev]))
    cr, Rc, Zc, Pc = G.crossings(rt, sd["s_rinv"], sd["s_phi0"], sd["s_t"], sd["s_z0"])
    del Pc, Rc
    c5 = np.load(os.path.join(OT, "out", f"cands5_ttbar_f{fnum:02d}.npz"))
    c4 = np.load(os.path.join(OT, "out", f"cands4_ttbar_f{fnum:02d}.npz"))
    xs5, xf5, wv5 = c5["x_seed_idx"].astype(np.int64), c5["x_surf"].astype(np.int64), c5["x_wv"]
    xs4, xf4, wv4 = c4["x_seed_idx"].astype(np.int64), c4["x_surf"].astype(np.int64), c4["x_wv"]
    same = len(xs5) == len(xs4) and bool(np.all(xs5 == xs4)) and bool(np.all(xf5 == xf4))
    if not same:      # align tag 4 onto tag 5 crossings by (seed, surface)
        k4 = xs4 * 16 + xf4
        o = np.argsort(k4)
        k5 = xs5 * 16 + xf5
        p = np.clip(np.searchsorted(k4[o], k5), 0, len(k4) - 1)
        hit = k4[o][p] == k5
        wv4 = np.where(hit, wv4[o][p], np.nan).astype(np.float32)
    bar = xf5 <= 6
    X = {"seed_idx": xs5[bar].astype(np.int32), "layer": xf5[bar].astype(np.int8),
         "zc": Zc[xs5[bar], xf5[bar]].astype(np.float32), "wv5": wv5[bar].astype(np.float32),
         "wv4": np.asarray(wv4)[bar].astype(np.float32), "own_crossing_flag": cr[xs5[bar], xf5[bar]]}
    D = {"seed_idx": xs5[~bar].astype(np.int32), "surf": xf5[~bar].astype(np.int8),
         "side": np.sign(sd["s_t"][xs5[~bar]]).astype(np.int8)}
    # candidates (tag 5): stub z and native side, by crossing; barrel crossings re-indexed
    cx = c5["c_x_idx"].astype(np.int64)
    crow = c5["c_row"].astype(np.int64)
    cev = s_ev[xs5[cx]]
    cg = offs[cev] + crow
    xmap = np.full(len(xs5), -1, np.int64)
    xmap[np.flatnonzero(bar)] = np.arange(int(bar.sum()))
    CND = {"x_bar": xmap[cx].astype(np.int32), "seed_idx": xs5[cx].astype(np.int32), "z": allz[cg],
           "nat": natall[cg], "barrel": (alll[cg] <= 6), "rank": c5["c_rank"]}
    res = {f"s_{k}": v for k, v in S.items()}
    res.update({f"x_{k}": v for k, v in X.items()})
    res.update({f"d_{k}": v for k, v in D.items()})
    res.update({f"c_{k}": v for k, v in CND.items()})
    res["H"] = H
    res["TOT"] = TOT
    res["SLOT"] = SLOT
    res["zbins"] = ZB
    res["info"] = np.array([nev, incons, mism_barrel, mism_disc, int(barrel.sum()), int(disc.sum()), frac_pos0,
                            int(same)], np.float64)
    res["sign_of_code"] = sign_of_code
    # every stub (not copy) by layer, native side, z (for the inventory and side checks)
    res["stub_layer"] = alll.astype(np.int8)
    res["stub_z"] = allz
    res["stub_nat"] = natall
    os.makedirs(OUT, exist_ok=True)
    p = os.path.join(OUT, f"ov_ttbar_f{fnum:02d}.npz")
    np.savez_compressed(p, **res)
    print(f"f{fnum:02d}: {nev} events, seeds {len(s_ev)}, barrel crossings {int(bar.sum())}, cands {len(cx)}, "
          f"side check: inconsistent copies {incons}, barrel z-sign mismatch {mism_barrel}, disc {mism_disc}, "
          f"code0 disc +z frac {frac_pos0:.3f}, tag4/5 crossings same {same}; wrote {p} "
          f"{os.path.getsize(p) / 1e6:.1f} MB in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
