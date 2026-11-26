"""Phase 3, D2 screening: a displaced fit variant (dchain's OTF_DFIT_TAG / OTF_D_SCALE / OTF_D_FITD0 /
OTF_FIT_SEEDALPHA) applied to the phase-3 baseline's kept displaced-seed tracks (drec_p3: the same stubs and seeds):
the variant table's fit and the variant model's per-track ceiling.
  python -B dscreen.py <sample> <fnum>   -> out/dscr<DFIT_TAG>_<sample>_fNN.npz (par_table, par_ceil)
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import fitmodel5 as F5
import dchain as DC
from own_resid import stub_arrays
from ddiag import per_track
from fittables import pattern_layout


def table_fit(a, sd, si, rows, tab):
    p = np.array([sd[f"s_{k}"][si] for k in ("rinv", "phi0", "d0", "t", "z0")], float)
    prow = rows[3:]
    surfs = np.flatnonzero(prow >= 0) + 1
    prow = prow[prow >= 0]
    if not len(prow):
        return p
    pj = {k: a[k][prow] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
    pj["surf"] = surfs
    pj["t"] = p[3]
    x, pc = F5.x_of5(pj, p)
    pattern = int(sum((2 if pj["ps"][k] else 1) * 3 ** int(surfs[k]) for k in range(len(surfs))))
    key = tuple(int(np.asarray(v).ravel()[0]) for v in DC.key_parts5(np.array([sd["s_seed"][si]]), np.array([p[3]]),
                                                                       np.array([p[0]]), np.array([p[4]]),
                                                                       np.array([p[2]]), np.array([pattern])))
    v = tab.get(key)
    if v is None:
        return p
    K, P = v
    _, vpos, m = pattern_layout(pattern)
    xm = x.copy()
    if p[3] < 0:
        xm[vpos] *= -1
    d = K @ xm
    if p[3] < 0:
        d[3] *= -1
        d[4] *= -1
    q = p + d
    q[1] = G.wrap(q[1])
    return q


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    r = np.load(os.path.join(C.OUT, f"drec_p3_n50_{sample}_f{f:02d}.npz"))
    sd = DC.load_dseeds(sample, f)
    tab = DC.Table5()
    si, rows, ev_of = r["d_si"], r["d_rows"].astype(np.int64), r["d_ev"]
    pt_, pc_ = np.zeros((len(si), 5)), np.zeros((len(si), 5))
    nev = len(sd["counts"])
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            for i in np.flatnonzero(ev_of == e):
                pt_[i] = table_fit(a, sd, int(si[i]), rows[i], tab)
                pc_[i] = per_track(a, sd, int(si[i]), rows[i], tab.mat)
        print(f"dscreen {DC.DFIT_TAG} {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s, new sets {tab.new}",
              flush=True)
    tab.save()
    np.savez_compressed(os.path.join(C.OUT, f"dscr{DC.DFIT_TAG}_{sample}_f{f:02d}.npz"), par_table=pt_, par_ceil=pc_)


if __name__ == "__main__":
    main()
