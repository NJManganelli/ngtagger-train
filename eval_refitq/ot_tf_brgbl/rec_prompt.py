"""Phase 4: the prompt chain's own tracks for the track MVAs (postfix _OTBRGBL), one file.

The rule's end state (PLAN.md phase 3, deviation 31): table fittab_p2c_qxf2.pkl (the charge bit with its fallback and
the D1D2 / D3D4 sets charge-averaged, the field correction, no M2), 50 x 3 forests, tau 0.6, price 50, chi2/ndf < 30,
62 slots; the same steps as chain.final, then per kept track (after duplicate removal) the per-surface choice details,
the residuals against the fitted helix (fitmodel.x_of, the fit's own definitions) and, in a separate file, the truth.
Also, when missing, the 62-slot phase-2-table prompt side for the displaced chain (out/ptrk_cap8_*), from the same
in-memory scores (dchain_eval.prompt_tracks' configuration).

  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B rec_prompt.py <s> <f>
      -> out/rec_OTBRGBL/prompt_<s>_fNN.npz (inputs), out/rec_OTBRGBL/prompt_truth_<s>_fNN.npz (truth)
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import chain as CH
import fittables as FT
import fitmodel as FM
from own_resid import stub_arrays
import rec_common as RC

assert not os.environ.get("OTF_FIT_TAG"), "the table is given by path"
OUTDIR = os.path.join(C.OUT, "rec_OTBRGBL")
TAB_END = os.path.join(C.OUT, "fittab_p2c_qxf2.pkl")
TAU, PRICE, CCUT, NT = 0.6, 50.0, 30.0, 50
NS = 11                                   # surfaces 1..11 = L1..L6, D1..D5


def scores_for(sample, f, sd, cd):
    p = os.path.join(C.OUT, f"{C.SCORE}_n{NT}_{sample}_f{f:02d}.npy")
    if os.path.exists(p):
        return np.load(p)
    import rankers as RK                  # the training files: the same forests, in memory, not written
    X, S, _, _, _ = RK.features(sample, f, cd=cd, sd=sd)
    sc = RK.score_arrays(X, S, NT)
    del X
    return sc


def ptrk_cap8(sample, f, sd, cd, score):
    """dchain_eval.prompt_tracks with in-memory scores (the phase-2 table, the phase-2 pick)."""
    path = os.path.join(C.OUT, f"ptrk_cap8_{sample}_f{f:02d}.npz")
    if os.path.exists(path):
        return
    ch = json.load(open(os.path.join(C.OUT, f"pick_n{NT}{C.T}_ttbar_f08.json")))["chosen"]
    tab = FT.Table(os.path.join(C.OUT, f"fittab{C.T}.pkl"))
    TOP, SEC = CH.per_surface(sd, cd, score)
    F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, ch["tau"], ch["price"], tab)
    cn = chi2 / np.maximum(ndf, 1)
    keep = CH.dr_and_sector(sd, R, ok & (cn < ch["C"]), params, cn, nproj + 2)
    idx = np.flatnonzero(keep)
    np.savez_compressed(path, ev=sd["s_ev"][idx], sector=sd["s_sector"][idx], rows=R[idx], par=params[idx],
                        nst=nproj[idx] + 2, cn=cn[idx])
    print("wrote", path, len(idx), flush=True)


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    os.makedirs(OUTDIR, exist_ok=True)
    t0 = time.time()
    sd = dict(np.load(os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{f:02d}.npz")))
    cd = dict(np.load(os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{f:02d}.npz")))
    score = scores_for(sample, f, sd, cd)
    ptrk_cap8(sample, f, sd, cd, score)
    tab = FT.Table(TAB_END)               # sets the charge bit, the fallback, the field correction (end state)
    assert tab.config["qbit"] and tab.fcorr is not None and not tab.config["disc_rc"], tab.config
    T = CH.Truth(sample, f, sd)
    TOP, SEC = CH.per_surface(sd, cd, score)
    F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, TAU, PRICE, tab)
    cn = chi2 / np.maximum(ndf, 1)
    keep = CH.dr_and_sector(sd, R, ok & (cn < CCUT), params, cn, nproj + 2)
    idx = np.flatnonzero(keep)
    tp = CH.match(T, sd["s_ev"][idx], R[idx])
    n = len(idx)
    o = np.maximum(opt[idx], 0)
    p0 = np.column_stack([sd["s_rinv"], sd["s_phi0"], sd["s_t"], sd["s_z0"]])[idx]
    par_nf = p0 + F["d"][idx, o]                       # the fit's own helix, before the field correction
    par_nf[:, 1] = G.wrap(par_nf[:, 1])
    # the chosen candidate per surface (chain.track_stubs), with the second-choice and skip flags
    kept = F["kept"][idx]
    use = np.where(kept, TOP[idx], -1)
    sst = F["sstar"][idx]
    op = opt[idx]
    second = np.zeros(use.shape, bool)
    b = np.flatnonzero((op >= 12) & (sst >= 0))
    use[b, sst[b]] = SEC[idx][b, sst[b]]
    second[b, sst[b]] = True
    skip = np.zeros(use.shape, bool)
    sk = np.where(op >= 12, op - 12, op)
    r_ = np.flatnonzero((sk >= 1) & (sk <= 11))
    skip[r_, sk[r_]] = kept[r_, sk[r_]]
    use[r_, sk[r_]] = -1
    second &= use >= 0
    use, second, skip = use[:, 1:], second[:, 1:], skip[:, 1:]
    present = use >= 0
    ux = np.maximum(use, 0)
    rows = R[idx, 2:]
    assert np.array_equal(np.where(present, cd["c_row"][ux], -1), rows)
    best = np.where(TOP[idx] >= 0, score[np.maximum(TOP[idx], 0)], -1.0)[:, 1:]
    inp = {
        "ev_index": sd["s_ev"][idx].astype(np.int32), "nonant": sd["s_sector"][idx].astype(np.int8),
        "track_index": np.arange(n, dtype=np.int32), "seed_type": sd["s_seed"][idx].astype(np.int8),
        "rinv": params[:, 0][idx], "phi0": params[:, 1][idx], "tanl": params[:, 2][idx], "z0": params[:, 3][idx],
        "rinv_nofield": par_nf[:, 0], "phi0_nofield": par_nf[:, 1],
        "seed_rinv": p0[:, 0], "seed_phi0": p0[:, 1], "seed_tanl": p0[:, 2], "seed_z0": p0[:, 3],
        "seed_stub_inner": R[idx, 0].astype(np.int32), "seed_stub_outer": R[idx, 1].astype(np.int32),
        "seed_bendres": cd["s_bendres"][idx].astype(np.float32),
        "present": present, "stub_index": rows.astype(np.int32), "second_choice": second, "skipped": skip,
        "score": np.where(present, score[ux], -1.0).astype(np.float32), "best_score": best.astype(np.float32),
        "u_seed": np.where(present, cd["c_u"][ux], np.nan).astype(np.float32),
        "v_seed": np.where(present & cd["c_ps"][ux].astype(bool), cd["c_v"][ux], np.nan).astype(np.float32),
        "bendres": np.where(present, cd["c_db"][ux].astype(np.float32), np.nan).astype(np.float32),
        "chi2": chi2[idx].astype(np.float32), "ndf": ndf[idx].astype(np.int16), "chi2ndf": cn[idx].astype(np.float32),
        "option": op.astype(np.int8), "nstub": (nproj[idx] + 2).astype(np.int8),
        "hit_mask": (present * (1 << np.arange(NS))[None, :]).sum(1).astype(np.int16),
    }
    # the fit's chi2 of the chosen option split into r-phi and r-z (the base fit's set, the skip by the Schur complement)
    w3 = 3 ** np.arange(12)
    c2rphi, c2rz, c2tot = (np.zeros(n, np.float32) for _ in range(3))
    for ii, s_ in enumerate(idx):
        if op[ii] < 0:
            continue
        cidx = np.where(F["kept"][s_], TOP[s_], -1)
        if op[ii] >= 12:
            cidx[sst[ii]] = SEC[s_, sst[ii]]
        u_, v_, ps_ = CH.stub_coords(cd, cidx)
        u_, v_ = u_.astype(np.float32), v_.astype(np.float32)          # as the chain (float32 coordinates)
        pattern = int((np.where(F["kept"][s_], 1 + ps_.astype(np.int64), 0) * w3).sum())
        kp = FT.key_parts(np.array([sd["s_seed"][s_]]), np.array([sd["s_t"][s_]]), np.array([sd["s_rinv"][s_]]),
                          np.array([sd["s_z0"][s_]]), np.array([pattern]))
        key = tuple(int(np.asarray(v).ravel()[0]) for v in kp) + ((1 if sd["s_rinv"][s_] > 0 else -1,) if FT.QBIT else ())
        K_, P_, _ = tab.get(key)
        sk_ = int(op[ii] - 12 if op[ii] >= 12 else op[ii])
        c2rphi[ii], c2rz[ii], c2tot[ii] = RC.option_terms(u_, v_, FT.pattern_layout(pattern), P_,
                                                          sd["s_t"][s_] < 0, sk_ if 1 <= sk_ <= 11 else -1)
    rel = np.abs(c2tot - chi2[idx]) / np.maximum(np.abs(chi2[idx]), 1e-3)
    print(f"chi2 decomposition: max relative difference to the chain's chi2 {rel.max():.2e}", flush=True)
    assert rel.max() < 1e-3, rel.max()
    inp.update(chi2_rphi=c2rphi, chi2_rz=c2rz)
    # free the chain's arrays before the per-event pass (the 1.4 GB guard)
    import gc
    rows_seed = R[idx, :2].copy()
    pkey, pm = T.pkey, T.pm
    nev = T.nev
    del cd, F, TOP, SEC, score, R, params, chi2, ndf, cn, keep, opt, nproj, T, kept, use, ux, best, sd
    gc.collect()
    # per event: residuals against the fitted helix, the stubs' bend, the measurement-only chi2 sums, the truth
    ufit = np.full((n, NS), np.nan, np.float32)
    vfit = np.full((n, NS), np.nan, np.float32)
    bend = np.full((n, NS), np.nan, np.float32)
    seedbend = np.full((n, 2), np.nan, np.float32)
    psm = np.zeros((n, NS), bool)
    stub_true = np.zeros((n, NS), bool)
    seed_true = np.zeros((n, 2), bool)
    clean = np.zeros(n, bool)
    ev_of = inp["ev_index"]
    col = RC.Collector(n)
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
                sr = rows_seed[i]
                seedbend[i] = a["bend"][sr]
                bend[i, surfs - 1] = a["bend"][rr]
                psm[i, surfs - 1] = a["ps"][rr]
                if len(rr):
                    pj = {k: a[k][rr] for k in ("ps", "tilt", "x", "y", "z", "r", "phi", "strip", "flip")}
                    pj["surf"] = surfs
                    pj["t"] = q[2]
                    x, pc = FM.x_of(pj, q, tab.alpha_sign)
                    for (k, c, _), xv in zip(pc, x):
                        s_ = surfs[k] - 1
                        if c == 0:
                            ufit[i, s_] = xv
                        else:
                            vfit[i, s_] = xv
                if tp[i] >= 0:
                    t_ = tp[i]
                    stub_true[i, surfs - 1] = (a["ci"][rr] == t_) | (a["co"][rr] == t_)
                    seed_true[i] = (a["ci"][sr] == t_) | (a["co"][sr] == t_)
                    clean[i] = bool(stub_true[i, surfs - 1].all() and seed_true[i].all())
        print(f"rec prompt {sample} f{f:02d}: {e0 + len(evs)}/{nev} {time.time() - t0:.0f} s", flush=True)
        del evs, ev, a
        gc.collect()
    inp.update(u_fit=ufit, v_fit=vfit, bend=bend, seed_bend=seedbend, ps=psm)
    inp.update(col.ids)
    # truth (separate file): the matched particle and its properties (the nano's L1TTP table)
    pkey_prompt = set(pkey[pm].tolist())
    key = (ev_of.astype(np.int64) << 32) | np.maximum(tp, 0)
    tru = {"track_index": inp["track_index"], "tp_index": tp.astype(np.int32), "label_loose": tp >= 0,
           "label_clean": clean, "stub_of_particle": stub_true, "seed_stub_of_particle": seed_true,
           "tp_prompt": (tp >= 0) & np.isin(key, np.fromiter(pkey_prompt, np.int64, len(pkey_prompt)))}
    tru.update(col.truth())
    np.savez_compressed(os.path.join(OUTDIR, f"prompt_{sample}_f{f:02d}.npz"), **inp)
    np.savez_compressed(os.path.join(OUTDIR, f"prompt_truth_{sample}_f{f:02d}.npz"), **tru)
    print(f"rec prompt {sample} f{f:02d}: {n} tracks, loose {int((tp >= 0).sum())}, clean {int(clean.sum())}, "
          f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
