"""Stage 2, pass 2: for every seed, the candidates in its window on every projection surface (PLAN.md 3).

  python -B cands.py <sample> <fnum>      -> out/cands_<sample>_fNN.npz

Per (seed, surface) crossing ("x_" arrays): seed index, surface, window count, own available (an inner-credited stub
of the seed's particle on the surface in the nonant), the best rank of an own candidate (-1: none in the window).
Per candidate ("c_" arrays, up to CAP per crossing, nearest first): crossing index, rank, stub row, u, v, w,
normalized distance d, bend residual db, PS, tilted, r, |z|; label (TRUTH: the stub's inner cluster is the seed's
particle) kept in a separate array named lab_ (never a model input).
Per seed ("s_"): the two seed stubs' bend residuals.
"""
from __future__ import annotations

import os
import sys
import time

import numpy as np

import otcommon as C
import geom as G
import windows as W
from own_resid import stub_arrays, build_rtable

CHUNK = 10
CAP = int(os.environ.get("OTF_CANDCAP", 12))
SEED_SURF = np.array([[1, 2], [2, 3], [3, 4], [5, 6], [7, 8], [9, 10], [1, 7], [2, 7]])
PHI_MARGIN = 0.015


class Tables:
    def __init__(self):
        suf = os.environ.get("OTF_TABLES", C.WIN)
        w = np.load(os.path.join(C.OUT, f"windows{suf}.npz"))
        self.WU, self.WV, self.WV2 = w["WU"], w["WV"], w["WV2"]
        self.alpha_sign = float(w["alpha_sign"])
        self.slope = np.load(os.path.join(C.OUT, f"bendtab{suf}.npz"))["slope"]

    def win(self, seed, S, eta, pt, ps):
        eb, pb = W.eta_bin(eta), W.pt_bin(pt)
        wu = self.WU[seed, S, eb, pb]
        wv = np.where(ps | (S <= 6), self.WV[seed, S, eb, pb], self.WV2[seed, S, eb, pb])
        return wu, wv

    def bend_pred(self, surf, ps, tilt, r, absz, rinv):
        return self.slope[W.bend_class(surf, ps, tilt, r, absz)] * rinv


def build(sample, fnum):
    """All candidates of one file, as a dict of arrays (the npz content)."""
    sd = dict(np.load(os.environ.get("OTF_SEEDS_FILE") or os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{fnum:02d}.npz")))
    T = Tables()
    rt = build_rtable()
    nev = len(sd["ids"])
    X = {k: [] for k in ("seed_idx", "surf", "nwin", "own_avail", "own_rank", "wu", "wv")}
    Cc = {k: [] for k in ("x_idx", "rank", "row", "u", "v", "w", "d", "db", "ps", "tilt", "r", "absz")}
    LAB = []
    SB = np.zeros((len(sd["s_ev"]), 2), np.float32)
    nx = 0
    t0 = time.time()
    s_ev = sd["s_ev"]
    for start in range(0, nev, CHUNK):
        evs = C.read_events(sample, fnum, start, min(start + CHUNK, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = start + j
            a = stub_arrays(ev["stub"])
            ci = a["ci"]
            reg = np.asarray(ev["dtc"]["region"], np.int64)
            row = np.asarray(ev["dtc"]["otStubIdx"], np.int64)
            m_all = np.flatnonzero(s_ev == e)
            if not len(m_all):
                continue
            # seed stubs' bend residuals
            rinv_all = sd["s_rinv"][m_all]
            for c, key in enumerate(("s_inner", "s_outer")):
                rr = sd[key][m_all]
                SB[m_all, c] = a["bend"][rr] - T.bend_pred(a["surf"][rr], a["ps"][rr], a["tilt"][rr], a["r"][rr],
                                                          np.abs(a["z"][rr]), rinv_all)
            for sec in range(9):
                m = m_all[sd["s_sector"][m_all] == sec]
                if not len(m):
                    continue
                if "ok_row" in sd:          # caps variant: only the stub copies the hybrid's input memories keep
                    okm = sd["ok_ev"] == e
                    rows_sec = np.unique(sd["ok_row"][okm][sd["ok_region"][okm] == sec])
                else:
                    rows_sec = np.unique(row[reg == sec])
                rinv, phi0, t, z0 = (sd[f"s_{k}"][m] for k in ("rinv", "phi0", "t", "z0"))
                seed = sd["s_seed"][m]
                tp = sd["s_tp"][m]
                eta = np.arcsinh(t)
                pt = G.C_B / np.maximum(np.abs(rinv), 1e-9)
                cr, Rc, Zc, Pc = G.crossings(rt, rinv, phi0, t, z0)
                phic = 2 * np.pi * sec / 9
                for S in range(1, 12):
                    k_cross = np.flatnonzero(cr[:, S] & (SEED_SURF[seed, 0] != S) & (SEED_SURF[seed, 1] != S))
                    if not len(k_cross):
                        continue
                    st_rows = rows_sec[a["surf"][rows_sec] == S]
                    # own availability (truth, bookkeeping only)
                    own_av = np.zeros(len(k_cross), bool)
                    if len(st_rows):
                        for side in ((-1, 1) if S >= 7 else (0,)):
                            if S >= 7:
                                rs = st_rows[np.sign(a["z"][st_rows]) == side]
                                kk = k_cross[np.sign(t[k_cross]) == side]
                            else:
                                rs, kk = st_rows, k_cross
                            if not len(kk) or not len(rs):
                                continue
                            own_rows = np.isin(tp[kk], ci[rs]) & (tp[kk] >= 0)
                            own_av[np.searchsorted(k_cross, kk)] = own_rows
                    # windows per crossing (PS / 2S disc v-width chosen per candidate below)
                    wu_k, wvps_k = T.win(seed[k_cross], S, eta[k_cross], pt[k_cross], np.ones(len(k_cross), bool))
                    _, wv2s_k = T.win(seed[k_cross], S, eta[k_cross], pt[k_cross], np.zeros(len(k_cross), bool))
                    base = nx
                    nx += len(k_cross)
                    X["seed_idx"].append(m[k_cross].astype(np.int32)); X["surf"].append(np.full(len(k_cross), S, np.int8))
                    X["own_avail"].append(own_av); X["wu"].append(wu_k.astype(np.float32))
                    X["wv"].append(wvps_k.astype(np.float32))
                    nwin = np.zeros(len(k_cross), np.int16)
                    own_rank = np.full(len(k_cross), -1, np.int16)
                    if len(st_rows):
                        sphi = G.wrap(a["phi"][st_rows] - phic)
                        o = np.argsort(sphi)
                        st_rows, sphi = st_rows[o], sphi[o]
                        pc = G.wrap(Pc[k_cross, S] - phic)
                        rc = np.where(np.isfinite(Rc[k_cross, S]), Rc[k_cross, S], 50.0)
                        dphi = wu_k / rc + 0.5 * np.abs(rinv[k_cross]) * 6.0 + PHI_MARGIN
                        lo = np.searchsorted(sphi, pc - dphi)
                        hi = np.searchsorted(sphi, pc + dphi)
                        cnt = hi - lo
                        if cnt.sum():
                            ki = np.repeat(np.arange(len(k_cross)), cnt)
                            off = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
                            rr = st_rows[np.repeat(lo, cnt) + off]
                            kg = k_cross[ki]
                            if S >= 7:
                                ok = np.sign(a["z"][rr]) == np.sign(t[kg])
                                ki, rr, kg = ki[ok], rr[ok], kg[ok]
                            u, v, w = G.residuals(np.full(len(rr), S), a["ps"][rr], a["x"][rr], a["y"][rr], a["z"][rr],
                                                  a["r"][rr], a["phi"][rr], a["strip"][rr], a["flip"][rr], rinv[kg],
                                                  phi0[kg], t[kg], z0[kg], alpha_sign=T.alpha_sign)
                            vv = np.where(a["ps"][rr], v, w)
                            wv_c = np.where(a["ps"][rr] | (S <= 6), wvps_k[ki], wv2s_k[ki])
                            ok = (np.abs(u) < wu_k[ki]) & (np.abs(vv) < wv_c) & np.isfinite(u) & np.isfinite(vv)
                            ki, rr, kg, u, v, w, vv, wv_c = (x[ok] for x in (ki, rr, kg, u, v, w, vv, wv_c))
                            d = np.sqrt((u / wu_k[ki]) ** 2 + (vv / wv_c) ** 2)
                            o = np.lexsort((d, ki))
                            ki, rr, kg, u, v, w, d = (x[o] for x in (ki, rr, kg, u, v, w, d))
                            cnt2 = np.bincount(ki, minlength=len(k_cross))
                            nwin = cnt2.astype(np.int16)
                            rank = np.arange(len(ki)) - (np.cumsum(cnt2) - cnt2)[ki]   # grouped by ki, nearest first
                            lab = (tp[kg] >= 0) & (ci[rr] == tp[kg])
                            own_r = np.where(lab, rank, 9999)
                            mn = np.full(len(k_cross), 9999)
                            np.minimum.at(mn, ki, own_r)
                            own_rank = np.where(mn < 9999, mn, -1).astype(np.int16)
                            keep = rank < CAP
                            ki, rr, kg, u, v, w, d, rank, lab = (x[keep] for x in (ki, rr, kg, u, v, w, d, rank, lab))
                            db = a["bend"][rr] - T.bend_pred(np.full(len(rr), S), a["ps"][rr], a["tilt"][rr], a["r"][rr],
                                                            np.abs(a["z"][rr]), rinv[kg])
                            Cc["x_idx"].append((base + ki).astype(np.int32)); Cc["rank"].append(rank.astype(np.int8))
                            Cc["row"].append(rr.astype(np.int32)); Cc["u"].append(u.astype(np.float32))
                            Cc["v"].append(v.astype(np.float32)); Cc["w"].append(w.astype(np.float32))
                            Cc["d"].append(d.astype(np.float16)); Cc["db"].append(db.astype(np.float16))
                            Cc["ps"].append(a["ps"][rr]); Cc["tilt"].append(a["tilt"][rr])
                            Cc["r"].append(a["r"][rr].astype(np.float16))
                            Cc["absz"].append(np.abs(a["z"][rr]).astype(np.float16))
                            LAB.append(lab)
                    X["nwin"].append(nwin); X["own_rank"].append(own_rank)
        print(f"{sample} f{fnum:02d}: {start + len(evs)}/{nev}, crossings {nx}, "
              f"cands {sum(len(x) for x in Cc['row'])}, {time.time() - t0:.0f} s", flush=True)
    res = {f"x_{k}": np.concatenate(v) for k, v in X.items()}
    res.update({f"c_{k}": np.concatenate(v) for k, v in Cc.items()})
    res["lab_own"] = np.concatenate(LAB)
    res["s_bendres"] = SB
    return res


def main():
    sample, fnum = sys.argv[1], int(sys.argv[2])
    res = build(sample, fnum)
    out = os.path.join(C.OUT, f"{C.CANDS}_{sample}_f{fnum:02d}{os.environ.get('OTF_SUFFIX', '')}.npz")
    np.savez_compressed(out, **res)
    print("wrote", out, os.path.getsize(out) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    main()
