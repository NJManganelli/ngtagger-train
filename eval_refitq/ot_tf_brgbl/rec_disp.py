"""Phase 4: the displaced chain's own tracks for the track MVAs (postfix _OTBRGBL), one file.

Input: the displaced chain's kept displaced-seed tracks at point (a) (tau 0.3, price 50, no chi2 cut; the phase-3
baseline settings, the field correction applied after the fit: the physicist's ruling of 2026-11-26), recorded by
`dchain.py run` with OTF_DREC_EXT=1 as out/drec_OTBRGBLa_n50_<s>_fNN.npz. Adds the residuals against the fitted helix
(fitmodel5.x_of5 at the fit's own parameters, before the field correction), the stubs' bend, event identity and, in a
separate file, the truth.
  OTF_TAG=_p2c OTF_DSEEDS=dseedsP python -B rec_disp.py <s> <f>
      -> out/rec_OTBRGBL/displaced_<s>_fNN.npz, out/rec_OTBRGBL/displaced_truth_<s>_fNN.npz
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import fitmodel as FM
import fitmodel5 as F5
import dchain as DC
from own_resid import stub_arrays
import rec_common as RC

OUTDIR = os.path.join(C.OUT, "rec_OTBRGBL")
NS = 11


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    os.makedirs(OUTDIR, exist_ok=True)
    t0 = time.time()
    assert FM.SCALE == {"inner": 1.0, "ot": 1.0, "noise": 1.0}, FM.SCALE      # the displaced baseline's model scales
    r = dict(np.load(os.path.join(C.OUT, f"drec_OTBRGBLa_n50_{sample}_f{f:02d}.npz")))
    sd = DC.load_dseeds(sample, f)
    P = DC.particle_table(sample, f)
    si = r["d_si"].astype(np.int64)
    n = len(si)
    rows_all = r["d_rows"].astype(np.int64)          # 3 seed stubs, then surfaces 1..11
    seedrows, rows = rows_all[:, :3], rows_all[:, 3:]
    present = rows >= 0
    par = r["d_par"].astype(np.float64)              # field-corrected (default)
    par_nf = r["d_ext_par_nofield"].astype(np.float64)
    ev_of = r["d_ev"].astype(np.int64)
    tp = r["d_tp"].astype(np.int64)
    inp = {
        "ev_index": ev_of.astype(np.int32), "nonant": sd["s_sector"][si].astype(np.int8),
        "track_index": np.arange(n, dtype=np.int32), "seed_type": sd["s_seed"][si].astype(np.int8),
        "rinv": par[:, 0], "phi0": par[:, 1], "d0": par[:, 2], "tanl": par[:, 3], "z0": par[:, 4],
        "rinv_nofield": par_nf[:, 0], "phi0_nofield": par_nf[:, 1], "d0_nofield": par_nf[:, 2],
        "tanl_nofield": par_nf[:, 3], "z0_nofield": par_nf[:, 4],
        "seed_rinv": sd["s_rinv"][si], "seed_phi0": sd["s_phi0"][si], "seed_d0": sd["s_d0"][si],
        "seed_tanl": sd["s_t"][si], "seed_z0": sd["s_z0"][si],
        "seed_stub_inner": seedrows[:, 0].astype(np.int32), "seed_stub_middle": seedrows[:, 1].astype(np.int32),
        "seed_stub_outer": seedrows[:, 2].astype(np.int32),
        "present": present, "stub_index": rows.astype(np.int32), "second_choice": r["d_ext_second"],
        "skipped": r["d_ext_skip"], "score": r["d_ext_score"], "best_score": r["d_ext_best"],
        "u_seed": r["d_ext_useed"], "v_seed": r["d_ext_vseed"], "bendres": r["d_ext_db"],
        "chi2": r["d_ext_chi2"], "ndf": r["d_ext_ndf"], "chi2ndf": r["d_cn"].astype(np.float32),
        "chi2_rphi": r["d_ext_chi2_rphi"], "chi2_rz": r["d_ext_chi2_rz"],
        "option": r["d_ext_opt"], "nstub": r["d_nst"].astype(np.int8),
        "hit_mask": (present * (1 << np.arange(NS))[None, :]).sum(1).astype(np.int16),
    }
    ufit = np.full((n, NS), np.nan, np.float32)
    vfit = np.full((n, NS), np.nan, np.float32)
    bend = np.full((n, NS), np.nan, np.float32)
    seedbend = np.full((n, 3), np.nan, np.float32)
    psm = np.zeros((n, NS), bool)
    stub_true = np.zeros((n, NS), bool)
    seed_true = np.zeros((n, 3), bool)
    clean = np.zeros(n, bool)
    nev = len(sd["counts"])
    col = RC.Collector(n)
    import gc
    for e0 in range(0, nev, 5):                    # 5 events per read, the reads freed as they go (memory)
        evs = C.read_events(sample, f, e0, min(e0 + 5, nev), tp_table=True)
        for j, ev in enumerate(evs):
            e = e0 + j
            a = stub_arrays(ev["stub"])
            for i in np.flatnonzero(ev_of == e):
                col.fill(ev, i, int(tp[i]))
                q = par_nf[i]
                surfs = np.flatnonzero(present[i]) + 1
                rr = rows[i][present[i]]
                sr = seedrows[i]
                seedbend[i] = a["bend"][sr]
                bend[i, surfs - 1] = a["bend"][rr]
                psm[i, surfs - 1] = a["ps"][rr]
                if len(rr):
                    pj = {k: a[k][rr] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
                    pj["surf"] = surfs
                    pj["t"] = q[3]
                    x, pc = F5.x_of5(pj, q)
                    for (k, c, _), xv in zip(pc, x):
                        s_ = surfs[k] - 1
                        if c == 0:
                            ufit[i, s_] = xv
                        else:
                            vfit[i, s_] = xv
                if tp[i] >= 0:
                    stub_true[i, surfs - 1] = (a["ci"][rr] == tp[i]) | (a["co"][rr] == tp[i])
                    seed_true[i] = (a["ci"][sr] == tp[i]) | (a["co"][sr] == tp[i])
                    clean[i] = bool(stub_true[i, surfs - 1].all() and seed_true[i].all())
        print(f"rec displaced {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
        del evs, ev, a
        gc.collect()
    inp.update(u_fit=ufit, v_fit=vfit, bend=bend, seed_bend=seedbend, ps=psm)
    inp.update(col.ids)
    # truth (separate file): the matched particle and its properties (the nano's L1TTP table)
    pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
    key = (ev_of << 32) | np.maximum(tp, 0)
    dkeys = pk[DC.displaced_particle(P, True)]
    tru = {"track_index": inp["track_index"], "tp_index": tp.astype(np.int32), "label_loose": tp >= 0,
           "label_clean": clean, "stub_of_particle": stub_true, "seed_stub_of_particle": seed_true,
           "tp_displaced": (tp >= 0) & np.isin(key, dkeys)}
    tru.update(col.truth())
    np.savez_compressed(os.path.join(OUTDIR, f"displaced_{sample}_f{f:02d}.npz"), **inp)
    np.savez_compressed(os.path.join(OUTDIR, f"displaced_truth_{sample}_f{f:02d}.npz"), **tru)
    print(f"rec displaced {sample} f{f:02d}: {n} tracks, loose {int((tp >= 0).sum())}, clean {int(clean.sum())}, "
          f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
