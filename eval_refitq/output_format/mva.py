"""Output track word study, part 2: bits for the MVA outputs of the ruled design (AAAA).

  OMP_NUM_THREADS=3 python -B mva.py   -> OUT/mva.json

Per output: quantize the stored output uniformly between its 0.1 % and 99.9 % points on the TRAINING tracks (clamped
outside), decode at the step centre, and measure the drop of the test information (nats per track) with the tree
report's own losses, windows, test tracks and event bootstrap (200 resamples; paired: same resamples for float and
quantized). For probabilities: the same in the logit domain and in the probability domain.

Read only (the shared-network study's code and outputs, and the tree study's stored test outputs; nothing is written
there; run with python -B so no byte-code is written either):
  shared network: evalcore.Eval (Scenario, losses, bootstrap), cache/AAAA.npz, cache/AAAA_netout_qat8.npz (the ruled
  network's chosen trial at 8 bits on every track: five log sigma_hat of the own window and the start-radius logits at
  0.01 cm, 0.1 cm and the first crossing), cache/AAAA_teacher.npz (the present tree models on every track: the clean
  output, used for the training-track range only), standard_retrain/models/final_alpha_beta_AAAA/test_*.npy (the
  present clean trees on the test tracks: the ruled clean-track MVA, 100 trees x depth 3 per window).
Test tracks: the shared-network study's own test events (its event-level split of TTbar 1, 2, 3, 5, 7, 8, 9, 10 and
H->tautau 1, 2, 3); TTbar 9 and 10 hold its training events too, so they cannot serve as its test files.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys

import numpy as np

sys.dont_write_bytecode = True
SNET = "/Users/nmangane/smartpixels/scratch_local/track_mva_shared_network"
sys.path.insert(0, SNET)
import evalcore as EC  # noqa: E402
import snet  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/output_format"
HEADS = snet.HEADS                  # clean, d0, z0, tanl, rinv, phi
BITS = list(range(1, 11))


def disk_free():
    free = int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])
    if free < 12288:
        raise SystemExit(f"internal disk free {free} MB < 12288 MB: not starting")
    return free


def qu(x, lo, hi, nb):
    n = 2 ** nb
    step = (hi - lo) / n
    k = np.clip(np.floor((x - lo) / step), 0, n - 1)
    return lo + (k + 0.5) * step


def sig(x):
    return 1 / (1 + np.exp(-x))


def logit(p):
    p = np.clip(p, 1e-12, 1 - 1e-12)
    return np.log(p / (1 - p))


def main():
    print("internal disk free MB:", disk_free(), flush=True)
    E = EC.Eval("AAAA")
    T, S = E.T, E.six
    tr = ~T["_test"] & ~T["_val"]
    NO = np.load(snet.CACHE / "AAAA_netout_qat8.npz")
    X, names = NO["X"].astype(np.float64), [str(x) for x in NO["names"]]
    print("netout run:", str(NO["run"]), names, flush=True)
    TE = np.load(snet.CACHE / "AAAA_teacher.npz")["F"].astype(np.float64)
    tree = {wn: np.load(snet.TREES / "models" / "final_alpha_beta_AAAA" / f"test_AAAA_alpha_beta_{wn}.npy").astype(np.float64)
            for wn in snet.WINDOWS}
    # the clean output on every track: the teacher file; check it against the stored test outputs of the clean trees
    chk = {wn: float(np.max(np.abs(TE[S.ite[wn], 0] - tree[wn][:, 0]))) for wn in snet.WINDOWS}
    print("clean: teacher vs stored test outputs, max abs difference:", chk, flush=True)
    res = {"checks": {"clean_teacher_vs_test": chk}, "ranges": {}, "six": {}, "start": {}, "n_test": {}}
    # F per window: column 0 the clean trees, 1-5 the network's five log sigma_hat
    F = {wn: np.column_stack([tree[wn][:, 0], X[S.ite[wn], :5]]) for wn in snet.WINDOWS}
    win_all = np.where(np.abs(T["r_d0"]) > 0.02, 1, 0)

    def info(wn, Fw):
        P, ite, inv, Wt = S.P[wn], S.ite[wn], S.inv[wn], S.w[wn]
        L = P.track_losses(Fw, ite)
        L0 = P.track_losses(np.tile(P.base, (len(ite), 1)), ite)
        ne = Wt.shape[1]
        out = np.empty((Wt.shape[0], len(HEADS)))
        for k in range(len(HEADS)):
            ok = np.isfinite(L[:, k])
            es = lambda x: np.bincount(inv, weights=x, minlength=ne)                      # noqa: E731
            c = Wt @ es(ok.astype(float))
            out[:, k] = (Wt @ es(np.where(ok, L0[:, k], 0)) - Wt @ es(np.where(ok, L[:, k], 0))) / c
        return out

    def eff10(wn, f):
        """Clean tracks kept at 10 % of non-clean tracks kept (sample only)."""
        y = S.y[S.ite[wn]]
        o = np.argsort(-f, kind="stable")
        yo = y[o]
        fk = np.cumsum(1 - yo) / max((1 - yo).sum(), 1)
        cut = np.searchsorted(fk, 0.10, side="right")
        return float(yo[:cut].sum() / max(yo.sum(), 1))

    I0 = {wn: info(wn, F[wn]) for wn in snet.WINDOWS}
    res["float_info"] = {wn: {h: [float(I0[wn][0, k]), float(np.std(I0[wn][1:, k]))] for k, h in enumerate(HEADS)} for wn in snet.WINDOWS}
    res["n_test"] = {wn: int(len(S.ite[wn])) for wn in snet.WINDOWS}
    print("float information:", res["float_info"], flush=True)
    # training-track values of each output (pooled over the windows: one field carries the own window's value)
    trainvals = {"clean": TE[tr, 0]}
    for k, h in enumerate(HEADS[1:]):
        trainvals[h] = X[tr, k]
    for k, h in enumerate(HEADS):
        v = trainvals[h]
        lo, hi = np.quantile(v, [0.001, 0.999])
        res["ranges"][h] = {"lo": float(lo), "hi": float(hi), "min": float(v.min()), "max": float(v.max()),
                            "per_window": {wn: [float(x) for x in np.quantile(v[win_all[tr] == wi], [0.001, 0.999])]
                                           for wi, wn in enumerate(snet.WINDOWS)}}
        doms = ["logit"] if h != "clean" else ["logit", "probability"]
        for dom in doms:
            rows = {}
            for nb in BITS:
                rw = {}
                for wn in snet.WINDOWS:
                    Fq = F[wn].copy()
                    if dom == "logit":
                        Fq[:, k] = qu(F[wn][:, k], lo, hi, nb)
                    else:
                        plo, phi_ = sig(lo), sig(hi)
                        Fq[:, k] = logit(qu(sig(F[wn][:, k]), plo, phi_, nb))
                    Iq = info(wn, Fq)
                    d = I0[wn][:, k] - Iq[:, k]
                    rw[wn] = {"drop": float(d[0]), "drop_err": float(np.std(d[1:])), "info": float(I0[wn][0, k]),
                              "info_err": float(np.std(I0[wn][1:, k])), "rel": float(d[0] / I0[wn][0, k])}
                    if h == "clean":
                        rw[wn]["eff10"], rw[wn]["eff10_float"] = eff10(wn, Fq[:, 0]), eff10(wn, F[wn][:, 0])
                rows[nb] = rw
            res["six"][f"{h}|{dom}"] = rows
            print("done", h, dom, flush=True)
    # start-radius logits: three binary questions, "produced beyond R?", all tracks with a particle, no window
    te = np.flatnonzero(T["_test"])
    rp = T["x_r_prod"]
    has = np.isfinite(rp)
    r1 = T["x_r1"]
    R = {"net_start_logit_0p01cm": np.full(len(rp), 0.01), "net_start_logit_0p1cm": np.full(len(rp), 0.1),
         "net_start_logit_first_crossing": np.where(np.isfinite(r1), r1, 16.2)}
    ev, inv = np.unique(T["_key"][te], return_inverse=True)
    rng = np.random.default_rng(20261122)
    Wt = np.vstack([np.ones(len(ev))] + [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev))) for _ in range(200)]).astype(float)
    for j, nm in enumerate(names[5:]):
        col = 5 + j
        y = (np.nan_to_num(rp, nan=-1.0) > R[nm]).astype(float)
        trm = tr & has
        base = float(y[trm].mean())
        lo, hi = np.quantile(X[trm, col], [0.001, 0.999])
        res["ranges"][nm] = {"lo": float(lo), "hi": float(hi), "min": float(X[trm, col].min()), "max": float(X[trm, col].max()),
                             "base_rate": base}
        m = has[te]
        yy = y[te]

        def inf_(z):
            p = np.clip(sig(z), 1e-12, 1 - 1e-12)
            L = -(yy * np.log(p) + (1 - yy) * np.log(1 - p))
            L0 = -(yy * np.log(base) + (1 - yy) * np.log(1 - base))
            es = lambda x: np.bincount(inv, weights=np.where(m, x, 0), minlength=Wt.shape[1])   # noqa: E731
            return (Wt @ es(L0) - Wt @ es(L)) / (Wt @ es(np.ones(len(te))))

        z0 = X[te, col]
        I = inf_(z0)
        rows = {"float": [float(I[0]), float(np.std(I[1:]))], "n": int(m.sum()), "positives": int(yy[m].sum())}
        for dom in ("logit", "probability"):
            rr = {}
            for nb in BITS:
                zq = qu(z0, lo, hi, nb) if dom == "logit" else logit(qu(sig(z0), sig(lo), sig(hi), nb))
                Iq = inf_(zq)
                d = I - Iq
                rr[nb] = {"drop": float(d[0]), "drop_err": float(np.std(d[1:])), "rel": float(d[0] / I[0])}
            rows[dom] = rr
        res["start"][nm] = rows
        print("done", nm, rows["float"], flush=True)
    json.dump(res, open(os.path.join(OUT, "mva.json"), "w"), indent=1)
    print("written", os.path.join(OUT, "mva.json"))


if __name__ == "__main__":
    main()
