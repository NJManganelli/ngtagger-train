"""The fixed-coefficient broken-line fit of the BR-GBL chain on EVERY file, per track: the inputs and the base of the
track-parameter regression (reg_*.py, SHARED_NETWORK.md, "Regressing the five track parameters").

The reported chain (doc-archive/br-gbl/TRAINING_STUDY.md): ranker 50 trees x depth 4 (rkmx_out_d4_n50c), broken-line
step 1 ("_g"), inner slots 8/4/8/4, score threshold 0.1, the TOP CHOICE, final fit on the fixed ladder-bit tables with
model-computed sets (fu3.FullTable), every track on a table set. The study stores the step-2 choice only for its test
and validation roles; here its stored step-2 forests (models/step2_rkmx_out_d4_n50c_g_slots8-4-8-4_<surface>.ubj) are
re-applied to the stored step-2 candidates of every file, with partb.step2's own code path (load2, feats2, rank.top2).
The model and tables are rebuilt from the training files exactly as fu4.build / the chapter-9 cache do (prior, errors,
material, ladder-bit tables; mixed roles). The study's code is imported from its worktree, never modified.

Files (DRB_SPLIT=mixed): TTbar 1, 2, 3, 5, 7 (training), 8 (validation), 9, 10 (test); H->tautau 1, 2, 3 (training),
4 (validation), 5 (test). TTbar 4, 6 and H->tautau 7, 8 are never opened (asserted).
Check: on the test files the choice equals the stored partb_choice_*_g_slots8-4-8-4[_test_htt].npz and the estimate
equals the stored eval/fu5_est_rkmx_out_d4_n50c_1full.npz "top" (largest difference printed and stored).

Per file -> OUTR/brgbl/<sample>_f<NN>.npz: ids (file, nano entry, track, OT pT, OT eta), run/lumi/event of the entry
(from the nano), ot (the study's 22 OT features), truth (11; TRUTH-ONLY, targets and evaluation only), refit (the
seedlessRefit as stored, 6), fit (the top-choice estimate, 5: d0, z0, 1/R, phi0, tanL), chi2, ncoord, pattern, ladder
code, sig_fix (per track: the square roots of the diagonal of the model covariance of the estimate made with the
table's coefficients, chapter 9's C_fix; d0, z0 cm, 1/R, phi0, tanL; a loss weight of the regression, never an
input), the chosen clusters per surface (U, V against the OT-only projection, R, Z, post-fit residuals u/v, the ranker's
angle differences dct/dph, scores s1/s2), own (TRUTH-ONLY own-cluster flags: diagnostics only).

  python -B reg_brgbl_features.py [--files ttbar:9,htt:5]  (default: all 13)
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import subprocess
import sys
import threading
import time

os.environ["DRB_SPLIT"] = "mixed"
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "3"
os.environ.pop("DRB_DISC_BITS", None)
sys.dont_write_bytecode = True
STUDY = "/Users/nmangane/smartpixels/ngtagger-train-brgbl/eval_refitq/br_gbl"
sys.path.insert(0, STUDY)

import numpy as np            # noqa: E402
import uproot                 # noqa: E402
import xgboost as xgb         # noqa: E402

import drb                    # noqa: E402
import fitc                   # noqa: E402
import fu2                    # noqa: E402
import partb                  # noqa: E402
import rank                   # noqa: E402
from fu2b import PT4          # noqa: E402
from fu2c import SPLIT_R, with_code   # noqa: E402
from fu3 import FullTable     # noqa: E402

OUTR = "/Volumes/WDMac/smartpixels_scratch/track_mva_param_regression"
RANKER = "rkmx_out_d4_n50c"
SLOTS = "8-4-8-4"
LIMIT = 1.35e9
ALL = [("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)] + [("htt", f) for f in (1, 2, 3, 4, 5)]
NANO = {"ttbar": "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f{:02d}_100ev.root",
        "htt": "/Volumes/WDMac/smartpixels_scratch/canon_v5/htt/spstudy_AAAA_htt_f{:02d}.root"}


def forbidden(s, f):
    return (s == "ttbar" and f in (4, 6)) or (s == "htt" and f in (7, 8))


def watchdog():
    while True:
        if resource.getrusage(resource.RUSAGE_SELF).ru_maxrss > LIMIT:
            print("memory guard: peak above 1.35 GB, stopping", flush=True)
            os._exit(3)
        time.sleep(0.3)


def disk_free_mb():
    return int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])


def build():
    """fu4.build without the regression-fitted fit: prior, errors, material, ladder-bit tables (training files)."""
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    assert not any(forbidden(s, f) for s, f in files)
    tr = fu2.load(files)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])]
                     for s in range(4)])
    T = FullTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)},
                    tr["truth|R"][mt], tr["truth|Z"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    info = {"training_files": files, "training_tracks_matched": int(mt.sum()),
            "sets_from_training": sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20), "ladder_radii_cm": rmed.tolist()}
    del tr, trm
    return M, T, rmed, info


def step2_choice(sample, f, models, D):
    """partb.step2's application loop for one file: the chosen and second clusters (inner surfaces from the step-2
    forests on the stored candidates; outer surfaces from the step-1 ranker's stored selection)."""
    slots = dict(zip(partb.INNER, [int(x) for x in SLOTS.split("-")]))
    B = {k: D[f"{RANKER}|{k}"].copy() for k in "UVRO"}
    B2 = {k: D[f"{RANKER}|2|{k}"].copy() for k in "UVRO"}
    s1, s2 = D[RANKER + "|s1"].copy(), D[RANKER + "|s2"].copy()
    nt = len(D["ot"])
    BZ, BZ2 = np.full((nt, 8), np.nan), np.full((nt, 8), np.nan)
    A1, A2 = np.full((nt, 8, 2), np.nan), np.full((nt, 8, 2), np.nan)          # dct, dph of the chosen / second
    c = partb.load2(sample, f, RANKER, slots)
    assert len(c["t_ot"]) == nt
    score = np.zeros(len(c["trk"]), np.float32)
    for si in partb.INNER:
        k = np.flatnonzero(c["sidx"] == si)
        if len(k):
            score[k] = models[si].inplace_predict(partb.feats2(c, k))
    i1, i2, q1, q2 = rank.top2({"trk": c["trk"], "sidx": c["sidx"], "t_ot": c["t_ot"]}, score)
    for idx, T_, q, Q, Zt, At in ((i1, B, q1, s1, BZ, A1), (i2, B2, q2, s2, BZ2, A2)):
        okc = idx >= 0
        j = np.maximum(idx, 0)
        for si in partb.INNER:
            T_["U"][:, si] = np.where(okc[:, si], c["fot"][j[:, si], 0], np.nan)
            T_["V"][:, si] = np.where(okc[:, si], c["fot"][j[:, si], 1], np.nan)
            T_["R"][:, si] = np.where(okc[:, si], c["rz"][j[:, si], 0], np.nan)
            T_["O"][:, si] = okc[:, si] & c["own"][j[:, si]]
            Q[:, si] = q[:, si]
            Zt[:, si] = np.where(okc[:, si], c["rz"][j[:, si], 1], np.nan)
            At[:, si] = np.where(okc[:, si, None], c["feat"][j[:, si], 2:4], np.nan)
    c1 = rank.load_file(sample, f)
    s_ = np.load(os.path.join(drb.OUT, "eval", f"sel_{RANKER}_{sample}_f{f:02d}.npz"))
    for idx, Zt, At in ((s_["i1"], BZ, A1), (s_["i2"], BZ2, A2)):
        for si in partb.OUTER:
            ok = idx[:, si] >= 0
            j = np.maximum(idx[:, si], 0)
            Zt[:, si] = np.where(ok, c1["rz"][j, 1], np.nan)
            At[:, si] = np.where(ok[:, None], c1["feat"][j, 2:4], np.nan)
    del c, c1
    return B, B2, s1, s2, BZ, BZ2, A1, A2


def one_file(sample, f, M, T, models):
    assert not forbidden(sample, f)
    D = fu2.load([(sample, f)], [RANKER])
    B, B2, s1, s2, BZ, BZ2, A1, A2 = step2_choice(sample, f, models, D)
    # the top choice (fu3.all_options, combination 0): drop the surfaces whose top score is below the threshold
    U, V, R, Z, O = B["U"].copy(), B["V"].copy(), B["R"].copy(), BZ.copy(), B["O"].copy()
    drop = ~(s1 >= partb.THR)
    for A in (U, V, R, Z):
        A[drop] = np.nan
    O[drop] = False
    Dc = with_code(D, R, Z)
    n = len(U)
    Dc["ids"] = np.column_stack([Dc["ids"], np.arange(n)])          # row number, for the covariance recorder
    sig = np.full((n, 5), np.nan)

    def rec(ids, S, K, Pinv):
        """Per track: the model covariance of the estimate made with the table's coefficients (the chapter-9 cache's
        C_fix = C_e - K_tab Cov(x, t) - Cov(t, x) K_tab^T + K_tab Cov(x, x) K_tab^T); its diagonal, as sigma."""
        rows = ids[:, 6].astype(int)
        Ce = fu2.prior({"ids": ids}, M.AB)
        Cxx = np.linalg.inv(Pinv)
        Cpx = np.einsum("nim,nmk->nik", K, Cxx)
        pat = sum(1 << s_ for s_ in S)
        Kt = T(ids[:, :6], pat, S, K, Pinv)[0]
        C = (Ce - np.einsum("nim,njm->nij", Kt, Cpx) - np.einsum("nim,njm->nij", Cpx, Kt)
             + np.einsum("nim,nmk,njk->nij", Kt, Cxx, Kt))
        sig[rows] = np.sqrt(np.clip(np.einsum("nii->ni", C), 0, None))

    d, chi2, nc = M.estimate(Dc, U, V, R, Z, table=T, cb=rec)
    Dc["ids"] = Dc["ids"][:, :6]
    post = np.full((n, 8, 2), np.nan)
    for i in fu2.chunks(n):
        E = fu2.sub(D, i)
        Dm = M.parts(E, U[i], V[i], R[i], Z[i])[0]
        X = np.stack([U[i], V[i]], axis=2)
        post[i] = X + np.einsum("nsci,ni->nsc", Dm[:, :, :2], d[i])
    used = np.isfinite(U)
    pat = (used * (1 << np.arange(8))).sum(1)
    ev = uproot.open(NANO[sample].format(f))["Events"].arrays(["run", "luminosityBlock", "event"], library="np")
    ent = D["ids"][:, 1].astype(np.int64)
    out = {"ids": D["ids"], "sample": np.full(n, 0 if sample == "ttbar" else 1, np.int8),
           "run": ev["run"][ent].astype(np.int64), "lumi": ev["luminosityBlock"][ent].astype(np.int64),
           "event": ev["event"][ent].astype(np.int64),
           "ot_feat": np.load(drb.table_path(sample, f))["ot"], "ot": D["ot"], "truth": D["truth"], "refit": D["refit"],
           "fit": D["ot"] + d, "d": d, "chi2": chi2, "ncoord": nc.astype(np.int8), "pattern": pat.astype(np.int16),
           "code": Dc["ids"][:, 5].astype(np.int16), "sig_fix": sig, "U": U, "V": V, "R": R, "Z": Z, "post": post,
           "ang": np.where(used[:, :, None], A1, np.nan), "s1": s1, "s2": s2,
           "own": O, "has_own": D["has_own"]}
    choice = {"U": B["U"], "V": B["V"], "R": B["R"], "O": B["O"], "Z": BZ, "s1": s1, "s2": s2,
              "2U": B2["U"], "2V": B2["V"], "2R": B2["R"], "2O": B2["O"], "Z2": BZ2}
    return out, choice


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", default="")
    a = ap.parse_args()
    threading.Thread(target=watchdog, daemon=True).start()
    free0 = disk_free_mb()
    if free0 < 12288:
        raise SystemExit(f"internal disk free {free0} MB < 12,288 MB: not starting")
    assert drb.PREFIX == "rkmx"
    partb.SUF = "_g"                                        # broken-line step 1 (partb.main sets it from --s1 gbl)
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else ALL
    assert not any(forbidden(s, f) for s, f in files)
    os.makedirs(os.path.join(OUTR, "brgbl"), exist_ok=True)
    t0 = time.time()
    M, T, rmed, info = build()
    info["seconds_build"] = round(time.time() - t0, 1)
    print("model and tables built", info, flush=True)
    models = {si: xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{RANKER}_g_slots{SLOTS}_{drb.NAME[drb.SURF[si]]}.ubj"))
              for si in partb.INNER}
    for m in models.values():
        m.set_param({"nthread": 3})
    stored_est = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{RANKER}_1full.npz"))
    checks = {}
    test_parts = {}
    for s, f in files:
        out, choice = one_file(s, f, M, T, models)
        np.savez_compressed(os.path.join(OUTR, "brgbl", f"{s}_f{f:02d}.npz.tmp.npz"), rmed=rmed, **out)
        os.replace(os.path.join(OUTR, "brgbl", f"{s}_f{f:02d}.npz.tmp.npz"), os.path.join(OUTR, "brgbl", f"{s}_f{f:02d}.npz"))
        if (s, f) in drb.SPLIT["test"] or (s, f) in drb.SPLIT["test_htt"]:
            test_parts[(s, f)] = (out["fit"], choice)
        print(s, f, "tracks", len(out["fit"]), "seconds", round(time.time() - t0, 1),
              "peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3), flush=True)
    # checks against the study's stored test-file choices and estimates
    tt = [x for x in drb.SPLIT["test"] if x in test_parts]
    if len(tt) == 2 and drb.SPLIT["test_htt"][0] in test_parts:
        h = drb.SPLIT["test_htt"][0]
        est = np.concatenate([test_parts[x][0] for x in tt] + [test_parts[h][0]])
        diff = np.abs(est - stored_est["top"])
        checks["estimate vs fu5_est_1full top: largest |difference| (d0, z0 cm; 1/R; phi; tanL)"] = diff.max(0).tolist()
        for suf, parts in (("", tt), ("_test_htt", [h])):
            Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{RANKER}_g_slots{SLOTS}{suf}.npz"))
            for k in Zc.files:
                mine = np.concatenate([test_parts[x][1][k] for x in parts])
                same = np.array_equal(np.nan_to_num(mine, nan=-7.0), np.nan_to_num(Zc[k], nan=-7.0))
                checks[f"choice{suf or '_test'} {k} identical"] = bool(same)
    info.update({"files": files, "checks": checks, "seconds": round(time.time() - t0, 1),
                 "peak_rss_GB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3),
                 "disk_free_MB_before_after": [free0, disk_free_mb()], "made": time.strftime("%Y-%m-%d %H:%M %Z"),
                 "study_head": subprocess.run(["git", "-C", STUDY, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()})
    tag = "_".join(f"{s}{f}" for s, f in files) if a.files else "all"
    json.dump(info, open(os.path.join(OUTR, "brgbl", f"meta_{tag}.json"), "w"), indent=1, default=str)
    print(json.dumps(info, indent=1, default=str))


if __name__ == "__main__":
    main()
