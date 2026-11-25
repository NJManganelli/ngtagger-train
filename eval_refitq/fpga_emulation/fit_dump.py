"""Dump the final broken-line fit (top choice) of the reported chain, per test track, for the C++ emulation.

  python -B guard.py -- python -B fit_dump.py --ranker rkmx_out_d4_n50c [--short]
      -> OUT/fit_dump_<ranker>_top[_short].npz

Read only: the direct-regression study's code (imported, not modified; DRB_SPLIT=mixed set here before the import) and
its stored inputs. The chain: broken-line step 1, inner slots 8/4/8/4, score threshold 0.1, the final fit on the
fixed ladder-bit tables (fu4.build: sets from the training tracks where a bin has >= 20, else computed from the model;
no disc bits), top choice on every surface. Training files: TTbar 1, 2, 3, 5, 7 and H->tautau 1, 2, 3; test files:
TTbar 9, 10 and H->tautau 5 (TTbar 4, 6 and H->tautau 7, 8 are never read).

Per test track: the 16 residuals x (U, V on the 8 surfaces; 0 where a surface is unused), the coefficient set used (its
index into the dumped table of sets in the full 16-coordinate layout, sign of eta for the mirror), the float fit
d = K x (5 corrections: d0, z0, 1/R, phi0, tan lambda) and chi2 = x^T P x. Checks: the recorded per-track matrices
equal the table's set with the sign flips (exactly), and d equals the stored estimate of the study
(eval/fu5_est_<ranker>_1full.npz, "top") minus the OT track.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

os.environ["DRB_SPLIT"] = "mixed"
DRB = "/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt"
sys.path.insert(0, DRB)
import numpy as np  # noqa: E402

import drb  # noqa: E402
import fu2  # noqa: E402
import fu4  # noqa: E402
import fu5  # noqa: E402
from fu2b import Table  # noqa: E402
from fu2c import with_code  # noqa: E402
from partb import THR  # noqa: E402

OUT = Path("/Volumes/WDMac/smartpixels_scratch/fpga_emulation")
FORBIDDEN = {("ttbar", 4), ("ttbar", 6), ("htt", 7), ("htt", 8)}
NC = 16                                     # 8 surfaces x (U, V)


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ranker", default="rkmx_out_d4_n50c")
    ap.add_argument("--short", action="store_true", help="one training file (memory measurement only)")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx"
    train = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    roles = train + drb.SPLIT["test"] + drb.SPLIT["test_htt"]
    assert not FORBIDDEN & set(roles), roles
    if a.short:
        train = train[:1]
    r = a.ranker
    log("building the tables from", train)
    F, M, T, ninfo = fu4.build(train)
    del F
    log("tables built", ninfo)
    Dt = fu5.get(drb.SPLIT["test"], r, "_g", "8-4-8-4", "")
    Dh = fu5.get(drb.SPLIT["test_htt"], r, "_g", "8-4-8-4", "_test_htt")
    n1 = len(Dt["ot"])
    Dc = fu4.cat(Dt, Dh)
    del Dt, Dh
    U, V, R, Z = (Dc[f"B|{k}"].copy() for k in "UVRZ")
    drop = ~(Dc["B|s1"] >= THR)
    for A in (U, V, R, Z):
        A[drop] = np.nan
    Dw = with_code(Dc, R, Z)
    rec = []

    class Recorder:
        def __call__(self, ids, pat, S, K, Pinv):
            K2, P2 = T(ids, pat, S, K, Pinv)
            rec.append((ids.copy(), int(pat), list(S), K2.copy(), P2.copy()))
            return K2, P2
    d, chi2, nc = M.estimate(Dw, U, V, R, Z, table=Recorder())
    log("fit done", len(d), "tracks;", len(rec), "pattern groups")
    n = len(U)
    xs = np.zeros((n, NC))
    used = np.isfinite(U)
    for s in range(8):
        xs[:, 2 * s] = np.where(used[:, s], U[:, s], 0.0)
        xs[:, 2 * s + 1] = np.where(used[:, s], V[:, s], 0.0)
    pat = (used * (1 << np.arange(8))).sum(1)
    # map the recorded groups back to tracks: the same chunks and pattern order as fu2.Model.estimate
    set_of, keys, Ks, Ps = np.full(n, -1, np.int64), {}, [], []
    sg_all = np.where(Dw["ids"][:, 4] < 0, -1.0, 1.0)
    max_flip_diff = 0.0
    j = 0
    tab = Table(T.edges)
    for i in fu2.chunks(n):
        pi = pat[i]
        for p_ in np.unique(pi):
            if p_ == 0:
                continue
            idx = i[pi == p_]
            ids, pg, S, K2, P2 = rec[j]
            j += 1
            assert pg == p_ and np.array_equal(ids, Dw["ids"][idx]), "recorded group does not match"
            cols = [2 * s + c for s in S for c in (0, 1)]
            code = Dw["ids"][idx, 5].astype(int)
            eb, pb, sg = tab.keys(Dw["ids"][idx])
            fin, fout = Table.flips(S, sg)
            for t, (e, b, cd) in enumerate(zip(eb.tolist(), pb.tolist(), code.tolist())):
                key = (e + 100 * cd, b, int(p_))
                if key not in keys:
                    entry = T.sum[key]
                    Kf, Pf = np.zeros((5, NC)), np.zeros((NC, NC))
                    Kf[:, cols] = entry[1] / entry[0]
                    Pf[np.ix_(cols, cols)] = entry[2] / entry[0]
                    keys[key] = len(Ks)
                    Ks.append(Kf)
                    Ps.append(Pf)
                k = keys[key]
                set_of[idx[t]] = k
                Kt = Ks[k][:, cols] * fout[t][:, None] * fin[t][None, :]
                Pt = Ps[k][np.ix_(cols, cols)] * fin[t][:, None] * fin[t][None, :]
                max_flip_diff = max(max_flip_diff, float(np.max(np.abs(Kt - K2[t]))), float(np.max(np.abs(Pt - P2[t]))))
    assert j == len(rec)
    Kset, Pset = np.array(Ks), np.array(Ps)
    # the float fit from the dumped table, against the study's own output and its stored estimate
    has = set_of >= 0
    fin_full = np.ones((n, NC))
    for s in range(4):
        fin_full[:, 2 * s + 1] = sg_all
    fout = np.column_stack([np.ones(n), sg_all, np.ones(n), np.ones(n), sg_all])
    dd = np.zeros((n, 5))
    dd[has] = np.einsum("nij,nj->ni", Kset[set_of[has]], xs[has] * fin_full[has]) * fout[has]
    out = {"max_abs_table_vs_recorded_matrices": max_flip_diff,
           "max_abs_refit_vs_study_fit": float(np.max(np.abs(dd[has] - d[has]))),
           "tracks": n, "tracks_with_a_fit": int(has.sum()), "sets_used": len(Ks), "sets_in_table": len(T.sum),
           "model_sets_used": int(sum(1 for kk in keys if len(T.sum[kk]) > 3))}
    st = OUT.parent / "direct_regression_bdt" / "eval" / f"fu5_est_{r}_1full.npz"
    if st.exists() and not a.short:
        E = np.load(st)
        out["max_abs_vs_stored_estimate"] = float(np.nanmax(np.abs((Dc["ot"] + d) - E["top"])))
    log(out)
    np.savez_compressed(OUT / f"fit_dump_{r}_top{'_short' if a.short else ''}.npz", x=xs, d=d, chi2=chi2, nc=nc, pat=pat,
                        set_of=set_of, sg=sg_all, Kset=Kset, Pset=Pset, set_keys=np.array(list(keys.keys())), n1=n1,
                        ot=Dc["ot"], **{f"check_{k}": np.array(v) for k, v in out.items()})


if __name__ == "__main__":
    main()
