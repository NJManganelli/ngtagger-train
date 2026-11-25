"""Full network chain for one step-1 network: the step-1 fit from the network's outer choices, the narrowed window
re-sized from that step 1 (as the tree study did per forest), the step-2 candidate lists, and their input caches.

  python -B fullchain.py --size <size> --bits <bits> --stage step1|cands|cache   (tag net<size>_<bits>)
The step-1 network per outer surface is the one kept on the validation file (select.py writes the choice); it is
re-evaluated here from its exported integer weights on every slot of TTbar 1, 2, 3, 5, 7, 8, 9, 10.
Bodies of partb.step1 / pairs / window_fit / cands, copied with this study's paths and with the file lists restricted
to the TTbar files of the split (partb loops over every file, H->tautau 7 and 8 included; this copy does not).
TRUTH: own-cluster labels for the window sizing (training files only), the ranker labels, and evaluation.
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import numpy as np

import snr
from snr import drb
import partb  # noqa: E402
import fitc  # noqa: E402
import window_occupancy as WO  # noqa: E402
from drb import FC  # noqa: E402

FILES = snr.ROLES["train"] + snr.ROLES["val"] + snr.ROLES["test"]
CH = snr.cpath("chain")


def cp(name, sample, f, tag):
    return os.path.join(CH, f"{name}_{tag}_{sample}_f{f:02d}.npz")


def net_forward(ex, P):
    """Numpy forward of an exported network (integer weights and formats; float64, exact)."""
    q = ex["q"]
    if q is None:
        h = P.astype(np.float64)
        for j, L in enumerate(ex["layers"]):
            h = h @ L["W"].T + L["b"]
            if j < len(ex["layers"]) - 1:
                h = np.maximum(h, 0)
        return h[:, 0]
    fin = q["i"] - np.asarray(ex["in_int"])
    h = np.clip(np.round(P.astype(np.float64) * 2.0 ** fin), -2 ** (q["i"] - 1), 2 ** (q["i"] - 1) - 1) / 2.0 ** fin
    for j, L in enumerate(ex["layers"]):
        h = h @ (L["W_int"] / 2.0 ** L["w_frac"][None, :]).T + L["b_acc"] / 2.0 ** L["acc_frac"]
        if j < len(ex["layers"]) - 1:
            fa = q["a"] - ex["act_int"][j]
            h = np.clip(np.round(np.maximum(h, 0) * 2.0 ** fa), 0, 2 ** q["a"] - 1) / 2.0 ** fa
    return h[:, 0]


def step1_choices(nets, pick, sample, f):
    """Network step-1 choice arrays for one file (outer surfaces, slots 8 / 4 / 8 / 4)."""
    rows = snr.step1_file(sample, f, False)
    X, names = snr.net_inputs(rows["X"], list(snr.FEAT1))             # the same inputs as train_nets.inputs (step 1)
    sc = np.full(len(rows["y"]), np.nan)
    for si in snr.OUTER:
        g = snr.SN[si]
        assert nets[g]["names"] == names
        k = rows["sidx"] == si
        P = X[k] * nets[g]["fmt"]["s"]                                    # = qnet.prep_ (no torch here)
        lim = np.power(2.0, nets[g]["fmt"]["I"] - 1).astype(np.float32)
        P = np.clip(P, -lim, lim - lim * 2.0 ** -14)
        sc[k] = net_forward(nets[g][pick[g]], P)
    i1, i2, s1, s2 = snr.top2(rows, sc, rows["n_tracks"])
    s1, s2 = 1 / (1 + np.exp(-s1.astype(np.float64))), 1 / (1 + np.exp(-s2.astype(np.float64)))
    return snr.choice_arrays(rows, i1, i2, s1, s2, rows["n_tracks"], snr.OUTER), sc, rows


def step1(tag, nets, pick):
    F1 = partb.fit_outer()
    rec = {}
    for sample, f in FILES:
        snr.check_file(sample, f)
        A, _, _ = step1_choices(nets, pick, sample, f)
        D = fitc.load_role([(sample, f)], [])
        U, V, R = (A[k].copy() for k in "UVR")
        drop = ~(A["s1"] >= snr.THR)
        for M in (U, V, R):
            M[:, snr.INNER] = np.nan
            M[drop] = np.nan
        _, d2, chi2, nc = F1.predict(D, U, V, R)
        np.savez_compressed(cp("step1", sample, f, tag), par=D["ot"] + d2, nouter=(nc // 2).astype(np.int8),
                            chi2=np.nan_to_num(chi2, nan=-1.0).astype(np.float32))
        np.savez_compressed(cp("choice1", sample, f, tag), **A)
        rec[f"{sample}{f}"] = {"class": np.bincount(nc // 2, minlength=3).tolist()}
    return rec


def pairs(tag):
    rows = []
    for sample, f in snr.ROLES["train"]:
        snr.check_file(sample, f)
        S = np.load(cp("step1", sample, f, tag))
        n0 = 0
        for cl, tr, ttp, _ in partb.events(sample, f, None):
            nt = len(ttp)
            t1 = partb.helix1(tr, S["par"][n0:n0 + nt])
            nout = S["nouter"][n0:n0 + nt]
            aeta = np.abs(WO.eta_of(tr))
            for si in snr.INNER:
                s = drb.SURF[si]
                ok, _ = WO.crossing(s, t1)
                m = (cl["surface"] == s) & (cl["tpIdx"] >= 0)
                if not m.any():
                    continue
                ci_all = np.flatnonzero(m)
                o = np.argsort(cl["tpIdx"][ci_all], kind="stable")
                ctp = cl["tpIdx"][ci_all][o]
                tt = np.flatnonzero(ok & (ttp >= 0))
                lo, hi = np.searchsorted(ctp, ttp[tt]), np.searchsorted(ctp, ttp[tt] + 1)
                n = hi - lo
                if n.sum() == 0:
                    continue
                ti = np.repeat(tt, n)
                ci = ci_all[o[np.concatenate([np.arange(x, y) for x, y in zip(lo, hi)])]]
                u, v = WO.residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], t1, ti)
                d = (u / 0.05) ** 2 + np.nan_to_num((v / 0.5) ** 2, nan=1e18)
                best = {}
                for k in np.argsort(d):
                    best.setdefault(ti[k], k)
                k = np.array(list(best.values()), int)
                rows.append(np.column_stack([np.full(len(k), si), tr["pt"][ti[k]], aeta[ti[k]], u[k], v[k],
                                             nout[ti[k]], np.full(len(k), f), np.full(len(k), sample == "htt")]))
            n0 += nt
    return np.concatenate(rows)


def window_fit(P):
    """partb.window_fit on the training files' own-cluster pairs of this step 1."""
    keep = (P[:, 7] == 0) & np.isin(P[:, 6], [f for _, f in snr.ROLES["train"]])
    P = P[keep]
    W = {"q_dir": partb.Q_DIR, "eta_bin": 0.2, "pt_classes": partb.PT_CL.tolist(), "surfaces": {}}
    for si in snr.INNER:
        name = drb.NAME[drb.SURF[si]]
        tab = np.full((3, partb.N_ETA2, 3, 2), np.nan)
        for c in range(3):
            Q = P[(P[:, 0] == si) & (np.minimum(P[:, 5], 2) == c)]
            eb = np.minimum((Q[:, 2] / 0.2).astype(int), partb.N_ETA2 - 1)
            pb = np.searchsorted(partb.PT_CL, Q[:, 1], side="right")
            au, av = np.abs(Q[:, 3]), np.nan_to_num(np.abs(Q[:, 4]), nan=np.inf)
            for e in range(partb.N_ETA2):
                for k in range(3):
                    lo = hi = e
                    m = (eb == e) & (pb == k)
                    if m.sum() < partb.MIN_PAIRS:
                        m = eb == e
                    while m.sum() < partb.MIN_PAIRS and (lo > 0 or hi < partb.N_ETA2 - 1):
                        lo, hi = max(lo - 1, 0), min(hi + 1, partb.N_ETA2 - 1)
                        m = (eb >= lo) & (eb <= hi)
                    if m.sum() >= 50:
                        su, sv = np.quantile(au[m], 0.68), np.quantile(av[m][np.isfinite(av[m])], 0.68)
                        fu, fv = WO.min_area_factors(au[m] / su, av[m] / sv, 0.9825)
                        tab[c, e, k] = [fu * su, fv * sv]
        W["surfaces"][name] = tab.tolist()
    return W


def cands(tag, W, files):
    """partb.cands with this study's step 1 and window (body copied; outputs under OUT/chain)."""
    for sample, f in files:
        snr.check_file(sample, f)
        S = np.load(cp("step1", sample, f, tag))
        O = {k: [] for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own", "refit")}
        n0 = 0
        T = {k: [] for k in ("cross2", "nwin2", "has_own2", "own_in2")}
        for cl, tr, ttp, hit in partb.events(sample, f, None):
            nt = len(ttp)
            par = S["par"][n0:n0 + nt]
            t1 = partb.helix1(tr, par)
            nout = S["nouter"][n0:n0 + nt].astype(int)
            aeta = np.abs(WO.eta_of(tr))
            cross2, nwin2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), np.int16)
            has_own2, own_in2 = np.zeros((nt, 8), bool), np.zeros((nt, 8), bool)
            for si in snr.INNER:
                s = drb.SURF[si]
                ok, rref = WO.crossing(s, t1)
                Wu, Wv = partb.win(W, drb.NAME[s], tr["pt"], aeta, nout)
                ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
                tt = np.flatnonzero(ok)
                cross2[tt, si] = True
                cm = np.flatnonzero(cl["surface"] == s)
                if not len(tt) or not len(cm):
                    continue
                ctp = cl["tpIdx"][cm]
                has_own2[tt, si] = np.isin(ttp[tt], ctp[ctp >= 0]) & (ttp[tt] >= 0)
                o = np.argsort(cl["globalPhi"][cm])
                idx = cm[o]
                ph = cl["globalPhi"][idx]
                ph3, idx3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi]), np.concatenate([idx, idx, idx])
                phiref = FC.phi_at_r(rref[tt], t1["phi"][tt], t1["d0"][tt], t1["rInv"][tt])
                dphi = Wu[tt] / np.maximum(rref[tt] - 1.0, 1.0) + 0.02
                lo, hi = np.searchsorted(ph3, phiref - dphi), np.searchsorted(ph3, phiref + dphi)
                n = hi - lo
                k = np.repeat(np.arange(len(tt)), n)
                pos = np.repeat(lo, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
                ci, ti = idx3[pos], tt[k]
                r, phc, z = cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci]
                u, v = WO.residuals(s, r, phc, z, t1, ti)
                inside = (np.abs(u) < Wu[ti]) & (np.abs(v) < Wv[ti])
                ci, ti, u, v, r, phc, z = (x[inside] for x in (ci, ti, u, v, r, phc, z))
                if not len(ci):
                    continue
                np.add.at(nwin2[:, si], ti, 1)
                uo, vo = WO.residuals(s, r, phc, z, tr, ti)
                dct = np.clip(cl["globalClusterCotTheta"][ci] - t1["tanL"][ti], -50, 50)
                dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, t1["phi"][ti], t1["rInv"][ti]))
                own = (ttp[ti] >= 0) & (cl["tpIdx"][ci] == ttp[ti])
                own_in2[ti[own], si] = True
                od = np.lexsort((np.hypot(u / Wu[ti], v / Wv[ti]), ti))
                tio = ti[od]
                start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
                rk = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
                sel = np.full(nt, -1)
                hm = (hit["layer"] == s) & hit["hitAccepted"] & (hit["selClusterIdx"] >= 0)
                sel[hit["trackIdx"][hm]] = hit["selClusterIdx"][hm]
                keepr = rk < snr.SLOTS2[si]                    # only the 8 / 4 / 8 / 4 slots are ever used
                O["trk"].append((tio[keepr] + n0).astype(np.int32))
                O["sidx"].append(np.full(int(keepr.sum()), si, np.int8))
                O["rank"].append(rk[keepr].astype(np.int16))
                O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]])[keepr].astype(np.float32))
                O["fot"].append(np.column_stack([uo[od], vo[od]])[keepr].astype(np.float32))
                O["rz"].append(np.column_stack([r[od], z[od]])[keepr].astype(np.float32))
                O["own"].append(own[od][keepr])
                O["refit"].append((sel[tio] == ci[od])[keepr])
            for k_, v_ in (("cross2", cross2), ("nwin2", nwin2), ("has_own2", has_own2), ("own_in2", own_in2)):
                T[k_].append(v_)
            n0 += nt
        out = {k: np.concatenate(v) for k, v in O.items()}
        od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
        out = {k: v[od] for k, v in out.items()}
        out.update({k: np.concatenate(v) for k, v in T.items()})
        np.savez_compressed(cp("cand2", sample, f, tag), **out)
        print(time.strftime("%H:%M:%S"), sample, f, "tracks", n0, "step-2 candidates (8 / 4 / 8 / 4 slots)", len(out["trk"]), flush=True)


def loader(tag):
    def load2(sample, f):
        c = dict(np.load(cp("cand2", sample, f, tag)))
        d = np.load(drb.table_path(sample, f))
        S = np.load(cp("step1", sample, f, tag))
        keep = c["rank"] < np.array([snr.SLOTS2.get(int(s), 0) for s in range(8)])[c["sidx"]]
        for k in ("trk", "sidx", "rank", "feat", "fot", "rz", "own", "refit"):
            c[k] = c[k][keep]
        c["t_ot"], c["t_truth"] = d["ot"], d["truth"]
        c["t_step"] = np.column_stack([S["par"] - d["ot"][:, fitc.OT_COL], S["nouter"], S["chi2"]]).astype(np.float32)
        return c
    return load2


def load_step1_nets(size, bits):
    """The kept step-1 network per outer surface (validation rule of select_eval.pick) and its exported weights."""
    from select_eval import pick
    picks, info = pick(1, None, size, bits)
    nets, keys = {}, {}
    for g, seed in picks.items():
        d = pickle.load(open(snr.cpath("models", f"nets_step1_surface_{g}_s{size}_seed{seed}.pkl"), "rb"))[g]
        nets[g] = {"fmt": d["fmt"], "names": d["names"], f"{size}|{seed}|{bits}": d[f"{size}|{seed}|{bits}"]}
        keys[g] = f"{size}|{seed}|{bits}"
    return nets, keys, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", required=True)
    ap.add_argument("--bits", required=True)
    ap.add_argument("--stage", choices=["step1", "cands", "cache"], required=True)
    a = ap.parse_args()
    snr.disk_guard()
    os.makedirs(CH, exist_ok=True)
    t0 = time.time()
    tag = f"net{a.size}_{a.bits}"
    if a.stage == "step1":
        nets, keys, info = load_step1_nets(a.size, a.bits)
        rec = step1(tag, nets, keys)
        json.dump({"step1_picks": keys, "step1_trials": info, "step1_classes": rec}, open(os.path.join(CH, f"info_{tag}.json"), "w"),
                  indent=1, default=str)
    elif a.stage == "cands":
        P = pairs(tag)
        W = window_fit(P)
        json.dump(W, open(os.path.join(CH, f"windows_{tag}.json"), "w"))
        print(time.strftime("%H:%M:%S"), "window sized from", len(P), "own pairs", round(time.time() - t0, 1), flush=True)
        cands(tag, W, FILES)
    else:
        for role, kinds in (("train", ["train"]), ("val", ["eval", "train"]), ("test", ["eval"])):
            for kind in kinds:
                p2 = snr.concat_files([snr.step2_file(s, f, kind == "train", loader=loader(tag)) for s, f in snr.ROLES[role]])
                np.savez_compressed(snr.cpath("cache", f"step2_{role}_{kind}_{tag}.npz"), **p2)
                del p2
    print(time.strftime("%H:%M:%S"), a.stage, tag, "seconds", round(time.time() - t0, 1), flush=True)


if __name__ == "__main__":
    main()
