"""Phase 3, P2 screening (PLAN.md deviation 19): a table variant applied to the baseline's kept tracks (the same
chosen stubs, the same seeds), and the per-track ceiling under the variant's model, before any full chain line.

  OTF_FIT_TAG=<variant> OTF_TAG=_p2c ... python -B fitscreen.py <sample> <fnum>
      -> out/scr<T><variant>_<sample>_fNN.npz (par_table, par_track; the rest is in ceil_p2c_cap8_<sample>_fNN.npz)
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import fittables as FT
import fitmodel as FM
from own_resid import stub_arrays, build_rtable
from fitceiling import track_fit

BASE = "ceil_p2c_cap8"


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    tab = FT.Table()                      # the variant (OTF_FIT_TAG); sets FM's switches from the table
    base = np.load(os.path.join(C.OUT, f"{BASE}_{sample}_f{f:02d}.npz"))
    sd = dict(np.load(os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{f:02d}.npz")))
    idx, R, ev_of = base["idx"], base["R"], base["ev"]
    mat = FM.Material(build_rtable())
    per = np.zeros((len(idx), 4), np.float64)
    tabp = np.zeros((len(idx), 4), np.float64)
    nev = int(base["nev"][0])
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            for i in np.flatnonzero(ev_of == e):
                per[i], tabp[i] = track_fit(a, sd, int(idx[i]), R[i].astype(np.int64), mat, tab.alpha_sign, tab)
        print(f"screen {FT.FIT_TAG} {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
    np.savez_compressed(os.path.join(C.OUT, f"scr{C.T}{FT.FIT_TAG}_{sample}_f{f:02d}.npz"), par_table=tabp,
                        par_track=per, config=np.array([str(tab.config)]))
    print("sets: table", tab.n_table, "model", tab.n_model, flush=True)


if __name__ == "__main__":
    main()
