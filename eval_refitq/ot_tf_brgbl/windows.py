"""Stage 2: the window table and the bend table from the own-stub residuals of the training files (PLAN.md 3, 4).

  python -B windows.py        -> out/windows.npz, out/bendtab.npz, printed summary
Windows: per (seed type, surface, |eta| bin of 0.2 to 2.4, pT class < 3, 3-5, 5-10, >= 10 GeV of the SEED),
W_d = 1.1 x the 99.5 % point of |d| of the nearest own stub (d = u, and v for PS / the coarse w for 2S);
bins with < 200 own stubs are merged with neighbours (pT first, then |eta|).
2S disc u: the strip-angle sign giving the narrower own residual (core) is chosen first.
"""
from __future__ import annotations

import os

import numpy as np

import otcommon as C

NETA, ETA_W = 12, 0.2
PT_EDGES = np.array([0.0, 3.0, 5.0, 10.0, 1e9])
NPT = 4
QW, MARGIN, NMIN = 0.99, 1.0, 200      # deviation 2 (PLAN.md 10): was 0.995 x 1.1 on all genuine seeds
SUF = os.environ.get("OTF_SUFFIX", "")
OWN_FILES = os.environ.get("OTF_OWN_FILES")


def eta_bin(eta):
    return np.clip((np.abs(eta) / ETA_W).astype(np.int64), 0, NETA - 1)


def pt_bin(pt):
    return np.clip(np.searchsorted(PT_EDGES, pt, side="right") - 1, 0, NPT - 1)


def load_own(files):
    D = {}
    for sample, f in files:
        d = np.load(os.path.join(C.OUT, f"{C.OWN}_{sample}_f{f:02d}{SUF}.npz"))
        for k in d.files:
            D.setdefault(k, []).append(d[k])
    return {k: np.concatenate(v) for k, v in D.items()}


def quant_merged(vals, eb, pb, nmin=NMIN):
    """Per (eta bin, pT bin): the QW point of |vals| with neighbour merging; returns [NETA, NPT] and counts."""
    out = np.full((NETA, NPT), np.nan)
    cnt = np.zeros((NETA, NPT), int)
    av = np.abs(vals)
    for i in range(NETA):
        for j in range(NPT):
            sel = None
            for de in range(0, NETA):
                # pT first (whole pT range at this eta reach), then widen eta
                for dp in range(0, NPT):
                    m = (np.abs(eb - i) <= de) & (np.abs(pb - j) <= dp)
                    if m.sum() >= nmin:
                        sel = m
                        break
                if sel is not None:
                    break
            if sel is None:
                sel = np.ones(len(av), bool)
            out[i, j] = np.quantile(av[sel], QW) * MARGIN if sel.any() else np.nan
            cnt[i, j] = int(sel.sum())
    return out, cnt


def main():
    D = load_own(eval(OWN_FILES) if OWN_FILES else C.ROLES["train"])
    # prompt particles only (the efficiency denominator's particle cuts), deviation 2
    pr = ((D["o_tp_bx"] == 0) & (D["o_tp_pt"] > 2) & (np.abs(D["o_tp_eta"]) < 2.4) & (np.abs(D["o_tp_z0"]) < 15)
          & (np.abs(D["o_tp_d0"]) < 1.0))
    D = {k: (v[pr] if k.startswith("o_") else v) for k, v in D.items()}
    print("own stubs of prompt particles:", int(pr.sum()), flush=True)
    seed, surf = D["o_seed"], D["o_surf"]
    eb, pb = eta_bin(D["o_eta"]), pt_bin(D["o_pt"])
    # strip-angle sign for 2S disc stubs
    d2s = (surf >= 7) & ~D["o_ps"].astype(bool)
    cores = {k: C.core(D["o_" + k][d2s]) for k in ("u", "u_minus", "u_plain")}
    best = min(cores, key=cores.get)
    alpha_sign = {"u": 1.0, "u_minus": -1.0, "u_plain": 0.0}[best]
    U = np.where(d2s, D["o_" + best], D["o_u"])
    print("2S disc u core [cm]:", {k: round(v * 1e4, 1) for k, v in cores.items()}, "-> alpha sign", alpha_sign)
    ps = D["o_ps"].astype(bool)
    V = np.where(ps, D["o_v"], D["o_w"])
    WU = np.full((8, 12, NETA, NPT), np.nan)
    WV = np.full((8, 12, NETA, NPT), np.nan)
    N = np.zeros((8, 12, NETA, NPT), int)
    # per surface, PS and 2S stubs are pooled within a (seed, surface) bin except on discs, where v (PS) and w (2S)
    # differ in meaning: a disc window holds both a PS and a 2S v-width (WV2 for 2S).
    WV2 = np.full((8, 12, NETA, NPT), np.nan)
    for sd in range(8):
        for S in range(1, 12):
            m = (seed == sd) & (surf == S)
            if m.sum() < 20:
                continue
            WU[sd, S], N[sd, S] = quant_merged(U[m], eb[m], pb[m])
            if S >= 7:
                mp, m2 = m & ps, m & ~ps
                if mp.sum() >= 20:
                    WV[sd, S], _ = quant_merged(V[mp], eb[mp], pb[mp])
                if m2.sum() >= 20:
                    WV2[sd, S], _ = quant_merged(V[m2], eb[m2], pb[m2])
            else:
                WV[sd, S], _ = quant_merged(V[m], eb[m], pb[m])
    # fill missing (seed, surface) cells with the surface's widest window over seed types
    for S in range(1, 12):
        for arr in (WU, WV, WV2):
            col = arr[:, S]
            fill = np.nanmax(col, axis=0) if np.isfinite(col).any() else np.full((NETA, NPT), np.nan)
            for sd in range(8):
                arr[sd, S] = np.where(np.isfinite(arr[sd, S]), arr[sd, S], fill)
    np.savez(os.path.join(C.OUT, f"windows{C.WIN}{SUF}.npz"), WU=WU, WV=WV, WV2=WV2, N=N, alpha_sign=alpha_sign,
             PT_EDGES=PT_EDGES, ETA_W=ETA_W)
    # bend table: least squares bend = slope * rinv_true through the origin, per module class
    bs, bps, bt, br, bz, bb, brv = (D[f"b_{k}"] for k in ("surf", "ps", "tilt", "r", "absz", "bend", "rinv_true"))
    cls = bend_class(bs, bps.astype(bool), bt.astype(bool), br, bz)
    slope = np.full(NCLS, np.nan)
    for c in np.unique(cls):
        m = cls == c
        x, y = brv[m], bb[m]
        if m.sum() < 30:
            continue
        s = np.sum(x * y) / np.sum(x * x)
        res = y - s * x
        keep = np.abs(res) < 3 * max(np.std(res), 0.25)
        slope[c] = np.sum(x[keep] * y[keep]) / np.sum(x[keep] ** 2)
    # unfilled classes: the surface's median slope scaled... fall back to the nearest filled class of the surface
    for c in range(NCLS):
        if not np.isfinite(slope[c]):
            S = c // 200
            same = np.flatnonzero((np.arange(NCLS) // 200 == S) & np.isfinite(slope))
            if len(same):
                slope[c] = slope[same[np.argmin(np.abs(same - c))]]
    np.savez(os.path.join(C.OUT, f"bendtab{C.WIN}{SUF}.npz"), slope=slope)
    pred = slope[cls] * brv
    print("bend residual (strips) core / 99 %:", round(C.core(bb - pred), 3), round(np.quantile(np.abs(bb - pred), 0.99), 3))
    for S in range(1, 12):
        m = bs == S
        print(f"  surface {S}: n {m.sum()}, residual core {C.core(bb[m] - pred[m]):.3f}")
    # summary of windows
    name = ["L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1"]
    for sd in range(8):
        row = []
        for S in range(1, 12):
            if np.isfinite(WU[sd, S]).any() and N[sd, S].max() > 0:
                row.append(f"S{S} u {np.nanmedian(WU[sd, S]) * 10:.1f}mm v {np.nanmedian(WV[sd, S]):.2f}cm")
        print(name[sd], "; ".join(row))


NCLS = 12 * 200


def bend_class(surf, ps, tilt, r, absz):
    """Module class index: barrel: surf * 200 + tilt * 100 + |z|/r bin of 0.1 (< 100);
    disc: surf * 200 + ps * 100 + r bin of 5 cm."""
    surf = np.asarray(surf, np.int64)
    zb = np.clip((absz / np.maximum(r, 1) / 0.1).astype(np.int64), 0, 99)
    rb = np.clip((r / 5.0).astype(np.int64), 0, 99)
    return np.where(surf <= 6, surf * 200 + tilt.astype(np.int64) * 100 + zb,
                    surf * 200 + ps.astype(np.int64) * 100 + rb)


if __name__ == "__main__":
    main()
