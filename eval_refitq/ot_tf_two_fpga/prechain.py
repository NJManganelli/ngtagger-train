"""Pass 2 of the two-FPGA layout study (TWO_FPGA_LAYOUT.md, item 6): every accepted track of the OT study's chain
BEFORE duplicate removal, for one file, so that duplicate removal can be redone jointly and per FPGA.

  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 python -B prechain.py ttbar <fnum>   -> out/pre_p2_price50_ttbar_fNN.npz

Configuration: tag-4 windows and forests (74 slots), 50 x 3, score threshold 0.6, price 50, chi2/ndf < 50 (the
physicist's headline price; deviation 11 of PLAN.md). The OT study's code is imported read-only (run with -B); its
functions are called unchanged. Closure: the joint duplicate removal here must give the kept-track count of
out/final_p2_price50_n50_ttbar_fNN.npz.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

OT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl"
sys.path.insert(0, OT)
assert os.environ.get("OTF_TAG") == "_p2" and os.environ.get("OTF_CANDS") == "cands4" and os.environ.get("OTF_WIN") == "4"
import otcommon as C  # noqa: E402
import geom as G  # noqa: E402
import chain as CH  # noqa: E402
import fittables as FT  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
TAU, PRICE, CCUT = 0.6, 50.0, 50.0


def main():
    fnum = int(sys.argv[-1])
    assert fnum in (8, 9, 10)
    t0 = time.time()
    sd, cd, scores = CH.load_inputs("ttbar", fnum, 50, False)
    score = scores[50]
    tab = FT.Table()
    TOP, SEC = CH.per_surface(sd, cd, score)
    F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, TAU, PRICE, tab)
    del F, cd, score, scores, TOP, SEC
    cn = chi2 / np.maximum(ndf, 1)
    acc = ok & (cn < CCUT)
    keep = CH.dr_and_sector(sd, R, acc, params, cn, nproj + 2)
    sec = sd["s_sector"]
    phi55 = G.phi_at_r(55.0, params[:, 1], params[:, 0])
    insec = np.abs(G.wrap(phi55 - 2 * np.pi * sec / 9)) <= np.pi / 9
    idx = np.flatnonzero(acc & insec)
    fin = np.load(os.path.join(OT, "out", f"final_p2_price50_n50_ttbar_f{fnum:02d}.npz"), allow_pickle=True)
    n_ref = len(fin["n50_ev"])
    T = CH.Truth("ttbar", fnum, sd)
    tp = CH.match(T, sd["s_ev"][idx], R[idx])
    out = {"idx": idx.astype(np.int32), "ev": sd["s_ev"][idx].astype(np.int32), "sector": sec[idx].astype(np.int8),
           "seed": sd["s_seed"][idx].astype(np.int8), "R": R[idx].astype(np.int32),
           "params": params[idx].astype(np.float64), "chi2ndf": cn[idx].astype(np.float32),
           "nstub": (nproj[idx] + 2).astype(np.int8), "keep_joint": keep[idx], "tp": tp,
           "prompt_keys": T.pkey[T.pm], "nev": np.array([T.nev]), "closure": np.array([int(keep.sum()), n_ref])}
    p = os.path.join(HERE, "out", f"pre_p2_price50_ttbar_f{fnum:02d}.npz")
    np.savez_compressed(p, **out)
    print(f"f{fnum:02d}: accepted in sector {len(idx)}, kept jointly {int(keep.sum())} (OT study final: {n_ref}); "
          f"wrote {p} {os.path.getsize(p) / 1e6:.1f} MB in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
