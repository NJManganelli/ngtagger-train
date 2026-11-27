"""tracks_BRGBL: the BR-GBL chain's recommended selection on every role file, per track, with everything the track
MVAs_BRGBL read (BRGBL_MVA_PLAN.md, sections 1-2).

Chain: ranker 50 trees x depth 3 (rkmx_out_d3_n50c), broken-line step 1 (_g), slots 8/4/8/4, threshold 0.1, inner 3 x 3
(best / second / empty on the two innermost used inner surfaces), price 100, final fit on the ladder-bit tables with
model-computed sets. The step-2 choice comes from the saved step-2 forests on the stored candidates of every file
(partb.step2's code path); the 9 combinations follow fu3.all_options, the kept one fu3.choose (strictly lower
replaces). The model and tables are rebuilt from the training files as fu4.build does; the coefficient sets' covariance
table (the chapter-9 cache's CovTable: per set, the mean over its training tracks of the covariance of the estimate
made with the set's coefficients; model-computed sets at the bin centre) is built beside them. The study's code is
imported from its worktree, never modified.

  python -B brgbl_chain.py [--detector AAAA] [--quant none] [--ranker rkmx_out_d3_n50c] [--files ttbar:9,htt:5]
Writes OUTB/chain/<detector>_<quant>_<ranker>/<sample>_f<NN>.npz and meta_<tag>.json. Checks (test and validation
files): the choice arrays equal the price study's stored pcond_choice files; the kept estimate equals fu3.choose(., 100,
3) on its stored 9 combinations (pcond_combos_*_{val,test}.npz).
Truth (truth, own) is stored for targets and evaluation only.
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
import fu3                    # noqa: E402
import partb                  # noqa: E402
import rank                   # noqa: E402
import window_occupancy as WO  # noqa: E402
from drb import FC            # noqa: E402
from fu2b import PT4          # noqa: E402
from fu2c import SPLIT_R, with_code   # noqa: E402

OUTB = "/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl"
SLOTS = "8-4-8-4"
SLOTS_PER_SURF = np.array([8, 4, 8, 4, 8, 4, 8, 4])       # IL1, IL2 (inner 8/4), IL3, IL4 (outer 8/4), ID1, ID2, ID3, ID4
PRICE = 100.0
LIMIT = 1.35e9
ALL = [("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)] + [("htt", f) for f in (1, 2, 3, 4, 5)]
NANO = {"ttbar": "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_{det}_f{f:02d}_100ev.root",
        "htt": "/Volumes/WDMac/smartpixels_scratch/canon_v5/htt/spstudy_{det}_htt_f{f:02d}.root"}
N_RADII = 6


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


# ------------------------------------------------------------------- the coefficient sets' covariance (chapter 9)
def post_cov(ids, K, Pinv, AB):
    Ce = fu2.prior({"ids": ids}, AB)
    Cxx = np.linalg.inv(Pinv)
    Cpx = np.einsum("nim,nmk->nik", K, Cxx)
    return Ce, Cxx, Cpx


def fix_cov(Ce, Cxx, Cpx, Ktab):
    return (Ce - np.einsum("nim,njm->nij", Ktab, Cpx) - np.einsum("nim,njm->nij", Cpx, Ktab)
            + np.einsum("nim,nmk,njk->nij", Ktab, Cxx, Ktab))


class CovTable(fu3.FullTable):
    """fu3.FullTable unchanged, plus per set the mean model covariance of the estimate made with the set's fixed
    coefficients ("fix"; eta > 0 frame), from a second pass over the training tracks; model-computed sets: at the bin
    centre, both charges averaged (make_cache_fixedfit.CovTable, the same definition)."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.fix = {}

    def add_fix(self, ids, S, K, Pinv):
        Ce, Cxx, Cpx = post_cov(ids, K, Pinv, self.M.AB)
        pat = sum(1 << s for s in S)
        for code in np.unique(ids[:, 5]):
            kc = np.flatnonzero(ids[:, 5] == code)
            self._code = int(code)
            eb, pb, sg = self.keys(ids[kc])
            fin, fout = self.flips(S, sg)
            for e, p_ in set(zip(eb.tolist(), pb.tolist())):
                k = (eb == e) & (pb == p_)
                a = self.sum.get((e, p_, pat))
                if a is None or a[0] < 20 or len(a) > 3:
                    continue
                Kt = (a[1] / a[0])[None] * fout[k][:, :, None] * fin[k][:, None, :]
                C = fix_cov(Ce[kc[k]], Cxx[kc[k]], Cpx[kc[k]], Kt) * fout[k][:, :, None] * fout[k][:, None, :]
                acc = self.fix.setdefault((e, p_, pat), [0, 0.0])
                acc[0] += int(k.sum())
                acc[1] = acc[1] + C.sum(0)

    def make(self, e, p_, pat):
        got, orig = [], self.M._estimate

        def spy(*args, cb=None, **kw):
            ids0 = args[0]["ids"]

            def cb2(ids, S, K, Pinv):
                got.append((post_cov(ids0, K, Pinv, self.M.AB), K))
                return cb(ids, S, K, Pinv)
            return orig(*args, cb=cb2, **kw)
        self.M._estimate = spy
        try:
            out = super().make(e, p_, pat)
        finally:
            del self.M._estimate
        Kt = (got[0][1] + got[1][1]) / 2
        self.fix[(e, p_, pat)] = [1, sum(fix_cov(*g[0], Kt)[0] for g in got) / 2]
        return out

    def entry_var(self, e_full, p_, pat):
        """Diagonal of the set's table covariance (eta > 0 frame; the diagonal does not depend on the mirror)."""
        a = self.sum.get((e_full, p_, pat))
        if a is None or a[0] < 20:
            self.sum[(e_full, p_, pat)] = self.make(e_full, p_, pat)
            self.sum[(e_full, p_, pat)].append("model")
        f = self.fix[(e_full, p_, pat)]
        return np.diag(f[1] / f[0])


def build():
    files = drb.SPLIT["train"] + drb.SPLIT["train_htt"]
    assert not any(forbidden(s, f) for s, f in files)
    tr = fu2.load(files)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])]
                     for s in range(4)])
    T = CovTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)},
                    tr["truth|R"][mt], tr["truth|Z"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add)
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=T.add_fix)
    info = {"training_files": files, "training_tracks_matched": int(mt.sum()),
            "sets_from_training": sum(1 for k, v in T.sum.items() if k[1] >= 0 and v[0] >= 20), "ladder_radii_cm": rmed.tolist()}
    del tr, trm
    return M, T, rmed, info


# ------------------------------------------------------------------- per file
def step2_choice(sample, f, models, D, R):
    slots = dict(zip(partb.INNER, [int(x) for x in SLOTS.split("-")]))
    B = {k: D[f"{R}|{k}"].copy() for k in "UVRO"}
    B2 = {k: D[f"{R}|2|{k}"].copy() for k in "UVRO"}
    s1, s2 = D[R + "|s1"].copy(), D[R + "|s2"].copy()
    nt = len(D["ot"])
    BZ, BZ2 = np.full((nt, 8), np.nan), np.full((nt, 8), np.nan)
    A1, A2 = np.full((nt, 8, 2), np.nan), np.full((nt, 8, 2), np.nan)
    c = partb.load2(sample, f, R, slots)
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
    cross2, nwin2 = c["cross2"].copy(), c["nwin2"].copy()
    c1 = rank.load_file(sample, f)
    s_ = np.load(os.path.join(drb.OUT, "eval", f"sel_{R}_{sample}_f{f:02d}.npz"))
    for idx, Zt, At in ((s_["i1"], BZ, A1), (s_["i2"], BZ2, A2)):
        for si in partb.OUTER:
            ok = idx[:, si] >= 0
            j = np.maximum(idx[:, si], 0)
            Zt[:, si] = np.where(ok, c1["rz"][j, 1], np.nan)
            At[:, si] = np.where(ok[:, None], c1["feat"][j, 2:4], np.nan)
    del c, c1
    return B, B2, s1, s2, BZ, BZ2, A1, A2, cross2, nwin2


def inner3x3(D, A1, A2, s1, s2, estfn):
    """fu3.all_options + fu3.choose(price 100, 3 options), keeping the kept combination's clusters (and their
    angles and scores), not only its estimate."""
    U1, V1, R1, Z1, O1 = (D[f"B|{k}"].copy() for k in "UVRZO")
    U2, V2, R2, Z2, O2 = (D[f"B|2|{k}"] for k in "UVRZO")
    G1, G2 = A1.copy(), A2
    S1, S2 = s1.copy(), s2
    drop = ~(s1 >= partb.THR)
    for A in (U1, V1, R1, Z1):
        A[drop] = np.nan
    O1[drop] = False
    G1[drop] = np.nan
    n = len(U1)
    rows = np.arange(n)
    used = np.isfinite(U1[:, partb.INNER])
    order = np.argsort(~used, axis=1, kind="stable")[:, :2]
    has = np.take_along_axis(used, order, 1)
    surf = np.array(partb.INNER)[order]
    best = None
    for oa in range(3):
        for ob in range(3):
            U, V, R, Z, O, G, S = U1.copy(), V1.copy(), R1.copy(), Z1.copy(), O1.copy(), G1.copy(), S1.copy()
            nskip = np.zeros(n)
            for j, opt in ((0, oa), (1, ob)):
                sj = surf[:, j]
                if opt == 1:
                    w = has[:, j] & np.isfinite(U2[rows, sj])
                    for T_, T2 in ((U, U2), (V, V2), (R, R2), (Z, Z2), (O, O2), (S, S2)):
                        T_[rows[w], sj[w]] = T2[rows[w], sj[w]]
                    G[rows[w], sj[w]] = G2[rows[w], sj[w]]
                elif opt == 2:
                    w = has[:, j]
                    for T_ in (U, V, R, Z):
                        T_[rows[w], sj[w]] = np.nan
                    O[rows[w], sj[w]] = False
                    G[rows[w], sj[w]] = np.nan
                    nskip += w
            d, chi2, nc = estfn(U, V, R, Z)
            cost = np.where(np.isfinite(chi2), chi2, 0.0) + PRICE * nskip
            cur = {"U": U, "V": V, "R": R, "Z": Z, "O": O, "G": G, "S": S, "d": d, "chi2": chi2, "nc": nc,
                   "nskip": nskip, "cost": cost, "comb": np.full(n, 3 * oa + ob)}
            if best is None:
                best = cur
            else:
                b = cost < best["cost"]
                for k in best:
                    best[k][b] = cur[k][b]
    return best


def one_file(sample, f, M, T, models, R, det):
    assert not forbidden(sample, f)
    D = fu2.load([(sample, f)], [R])
    B, B2, s1, s2, BZ, BZ2, A1, A2, cross2, nwin2 = step2_choice(sample, f, models, D, R)
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = B[k], B2[k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = BZ, BZ2, s1, s2
    n = len(D["ot"])
    estfn = lambda U, V, R_, Z: M.estimate(with_code(D, R_, Z), U, V, R_, Z, table=T)       # noqa: E731
    K = inner3x3(D, A1, A2, s1, s2, estfn)
    U, V, Rr, Z = K["U"], K["V"], K["R"], K["Z"]
    # the kept fit again, with the recorder: per-track model sigma, table covariance, table Cov(x, x) diagonal
    Dc = with_code(D, Rr, Z)
    Dc["ids"] = np.column_stack([Dc["ids"], np.arange(n)])
    sig_fix = np.full((n, 5), np.nan)
    var_tab = np.full((n, 5), np.nan)
    cxx_tab = np.full((n, 8, 2), np.nan)

    def rec(ids, S, Kk, Pinv):
        rows = ids[:, 6].astype(int)
        Ce, Cxx, Cpx = post_cov(ids, Kk, Pinv, M.AB)
        pat = sum(1 << s_ for s_ in S)
        Kt, Pt = T(ids[:, :6], pat, S, Kk, Pinv)
        sig_fix[rows] = np.sqrt(np.clip(np.einsum("nii->ni", fix_cov(Ce, Cxx, Cpx, Kt)), 0, None))
        cx = np.einsum("nii->ni", np.linalg.inv(Pt))
        for a_, s_ in enumerate(S):
            cxx_tab[rows, s_, 0], cxx_tab[rows, s_, 1] = cx[:, 2 * a_], cx[:, 2 * a_ + 1]
        eb = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
        pb = np.clip(np.searchsorted(PT4, ids[:, 3], side="right") - 1, 0, len(PT4) - 1)
        code = ids[:, 5].astype(int)
        kk = (eb + 100 * code) * 10 + pb
        for u in np.unique(kk):
            j = kk == u
            var_tab[rows[j]] = T.entry_var(int(u // 10), int(u % 10), pat)

    d2, chi2, nc = M.estimate(Dc, U, V, Rr, Z, table=T, cb=rec)
    assert np.array_equal(np.nan_to_num(d2), np.nan_to_num(K["d"])), "kept estimate differs on the recorder pass"
    Dc["ids"] = Dc["ids"][:, :6]
    fit = D["ot"] + d2
    post = np.full((n, 8, 2), np.nan)
    for i in fu2.chunks(n):
        E = fu2.sub(D, i)
        Dm = M.parts(E, U[i], V[i], Rr[i], Z[i])[0]
        post[i] = np.stack([U[i], V[i]], axis=2) + np.einsum("nsci,ni->nsc", Dm[:, :, :2], d2[i])
    used = np.isfinite(U)
    pat = (used * (1 << np.arange(8))).sum(1)
    # angle differences of the kept clusters to the FITTED track (the stored ones are to the OT track for the outer
    # surfaces, to the step-1 track for the inner ones)
    S1p = np.load(partb.p("step1", sample, f, R))["par"]
    ang = np.full((n, 8, 2), np.nan)
    for s in range(8):
        ref = D["ot"] if s in partb.OUTER else S1p
        r = Rr[:, s]
        dct = K["G"][:, s, 0] + ref[:, 4] - fit[:, 4]
        dph = FC.wrap(K["G"][:, s, 1] + FC.dir_phi_at_r(r, ref[:, 3], ref[:, 2]) - FC.dir_phi_at_r(r, fit[:, 3], fit[:, 2]))
        ang[:, s, 0], ang[:, s, 1] = np.where(used[:, s], dct, np.nan), np.where(used[:, s], dph, np.nan)
    # crossings and windows the board has: OT-only projection on the outer surfaces, step 1 on the inner ones
    tab = np.load(drb.table_path(sample, f))
    cross = tab["cross"].copy()
    nwin = tab["nwin"].astype(np.int16).copy()
    cross[:, partb.INNER], nwin[:, partb.INNER] = cross2[:, partb.INNER], nwin2[:, partb.INNER]
    # crossing radii of the fitted track (the start-radius thresholds), ascending, NaN-padded
    hel = {"pt": D["ids"][:, 3], "z0": fit[:, 1], "tanL": fit[:, 4], "rInv": fit[:, 2]}
    rr = np.full((n, 8), np.nan)
    for si, code in enumerate(drb.SURF):
        ok, rref = WO.crossing(code, hel)
        rr[:, si] = np.where(ok, rref, np.nan)
    rr = np.sort(rr, axis=1)[:, :N_RADII]
    ev = uproot.open(NANO[sample].format(det=det, f=f))["Events"].arrays(["run", "luminosityBlock", "event"], library="np")
    ent = D["ids"][:, 1].astype(np.int64)
    out = {"ids": D["ids"], "sample": np.full(n, 0 if sample == "ttbar" else 1, np.int8),
           "run": ev["run"][ent].astype(np.int64), "lumi": ev["luminosityBlock"][ent].astype(np.int64),
           "event": ev["event"][ent].astype(np.int64), "ot_feat": tab["ot"], "ot": D["ot"], "truth": D["truth"],
           "refit": D["refit"], "fit": fit, "chi2": chi2, "ncoord": nc.astype(np.int8), "pattern": pat.astype(np.int16),
           "code": Dc["ids"][:, 5].astype(np.int16), "sig_fix": sig_fix, "var_tab": var_tab, "cxx_tab": cxx_tab,
           "U": U, "V": V, "R": Rr, "Z": Z, "post": post, "ang": ang, "score": np.where(used, K["S"], np.nan),
           "s1": s1, "s2": s2, "own": K["O"], "has_own": D["has_own"], "cross": cross, "nwin": nwin, "radii": rr,
           "kept_comb": K["comb"].astype(np.int8), "nskip": K["nskip"].astype(np.int8)}
    choice = {"U": B["U"], "V": B["V"], "R": B["R"], "O": B["O"], "Z": BZ, "s1": s1, "s2": s2,
              "2U": B2["U"], "2V": B2["V"], "2R": B2["R"], "2O": B2["O"], "Z2": BZ2}
    return out, choice


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--files", default="")
    a = ap.parse_args()
    if a.detector != "AAAA" or a.quant != "none":
        raise SystemExit("the BR-GBL chain's tables, candidates and forests exist for AAAA at full float only; another "
                         "scenario needs the chain rebuilt for it first (drb tables, rank, partb, the step-2 forests)")
    threading.Thread(target=watchdog, daemon=True).start()
    free0 = disk_free_mb()
    if free0 < 12288:
        raise SystemExit(f"internal disk free {free0} MB < 12,288 MB: not starting")
    assert drb.PREFIX == "rkmx"
    partb.SUF = "_g"
    R = a.ranker
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else ALL
    assert not any(forbidden(s, f) for s, f in files)
    od = os.path.join(OUTB, "chain", f"{a.detector}_{a.quant}_{R}")
    os.makedirs(od, exist_ok=True)
    t0 = time.time()
    M, T, rmed, info = build()
    info["seconds_build"] = round(time.time() - t0, 1)
    print("model and tables built", {k: v for k, v in info.items() if k != "training_files"}, flush=True)
    models = {si: xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R}_g_slots{SLOTS}_{drb.NAME[drb.SURF[si]]}.ubj"))
              for si in partb.INNER}
    for m in models.values():
        m.set_param({"nthread": 3})
    np.savez(os.path.join(od, "model_constants.npz"), sig_noise=M.sig, rmed=rmed)
    checks, kept = {}, {}
    for s, f in files:
        out, choice = one_file(s, f, M, T, models, R, a.detector)
        np.savez_compressed(os.path.join(od, f"{s}_f{f:02d}.npz.tmp.npz"), **out)
        os.replace(os.path.join(od, f"{s}_f{f:02d}.npz.tmp.npz"), os.path.join(od, f"{s}_f{f:02d}.npz"))
        kept[(s, f)] = (out["fit"] - out["ot"], choice)
        print(s, f, "tracks", len(out["fit"]), "seconds", round(time.time() - t0, 1),
              "peak GB", round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3), flush=True)
    ev = os.path.join(drb.OUT, "eval")
    tag = f"{R}_g_slots{SLOTS}"
    for setn, roles, pc in (("test", ("test", "test_htt"), ("test", "test_htt")), ("val", ("val", "val_htt"), ("val", "val_htt"))):
        parts = [x for r_ in roles for x in drb.SPLIT[r_]]
        if not all(x in kept for x in parts):
            continue
        for r_, suf in zip(roles, pc):
            pth = os.path.join(ev, f"pcond_choice_{tag}_{suf}.npz")
            if os.path.exists(pth):
                Zc = np.load(pth)
                for k in Zc.files:
                    if k == "ids":
                        continue
                    mine = np.concatenate([kept[x][1][k] for x in drb.SPLIT[r_]])
                    checks[f"choice {suf} {k} identical"] = bool(np.array_equal(np.nan_to_num(mine, nan=-7.0), np.nan_to_num(Zc[k], nan=-7.0)))
        cp = os.path.join(ev, f"pcond_combos_{R}_g_{setn}.npz")
        if os.path.exists(cp):
            Cz = np.load(cp)
            combos = [(Cz[f"c{oa}{ob}_d"], Cz[f"c{oa}{ob}_chi2"], Cz[f"c{oa}{ob}_O"], Cz[f"c{oa}{ob}_used"], Cz[f"c{oa}{ob}_nskip"].astype(float), (oa, ob))
                      for oa in range(3) for ob in range(3)]
            d_ref = fu3.choose(combos, PRICE, 3)[0]
            mine = np.concatenate([kept[x][0] for x in parts])
            checks[f"kept estimate vs choose(stored combinations, 100, 3), {setn}: largest |difference|"] = np.nanmax(np.abs(mine - d_ref), axis=0).tolist()
    info.update({"files": files, "checks": checks, "seconds": round(time.time() - t0, 1), "price": PRICE,
                 "peak_rss_GB": round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9, 3),
                 "disk_free_MB_before_after": [free0, disk_free_mb()], "made": time.strftime("%Y-%m-%d %H:%M %Z"),
                 "study_head": subprocess.run(["git", "-C", STUDY, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()})
    t = "_".join(f"{s}{f}" for s, f in files) if a.files else "all"
    json.dump(info, open(os.path.join(od, f"meta_{t}.json"), "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in info.items() if k not in ("training_files", "ladder_radii_cm")}, indent=1, default=str))


if __name__ == "__main__":
    main()
