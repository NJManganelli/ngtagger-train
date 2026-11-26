"""Phase 2, A2: windows by the joint (max-norm) rule (PLAN.md phase-2 addendum A2).

  python -B windows_p2.py <target> <tag>     e.g. 0.995 3   -> out/windows<tag>.npz, out/bendtab<tag>.npz (copy of 2)

Per (seed type, surface, |eta| bin of 0.2, pT class of the seed): sigma_d = 68 % half-width of the own-stub residual
per direction; W_d = s sigma_d with s = the <target> point of max(|u| / sigma_u, |v| / sigma_v). Sizing population:
own stubs (inner cluster) of ALL genuine seeds of prompt particles (denominator particle cuts), training files
(own3_*). Bins merged (pT first, then |eta|) until >= 400 own stubs.
"""
from __future__ import annotations

import os
import sys

import numpy as np

import otcommon as C
import windows as W

NMIN = 400
RULE = os.environ.get("OTF_WINRULE", "area")
# sizing population: "all" genuine seeds of prompt particles (A2), or "posgen" (the physicist's (c), 2026-11-26)
POP = os.environ.get("OTF_WINPOP", "all")


def merged_sel(eb, pb, i, j, nmin=NMIN):
    for de in range(0, W.NETA):
        for dp in range(0, W.NPT):
            m = (np.abs(eb - i) <= de) & (np.abs(pb - j) <= dp)
            if m.sum() >= nmin:
                return m
    return np.ones(len(eb), bool)


def min_area(u, v, target, nlev=40):
    """Smallest-area rectangle (W_u, W_v) holding the <target> share of (u, v) jointly (SmartPixels' form)."""
    au, av = np.abs(u), np.abs(v)
    n = len(au)
    best = (np.inf, None, None)
    for lev in np.r_[np.linspace(target, 0.99995, nlev), 1.0]:
        wu = np.quantile(au, lev) * 1.000001 + 1e-9
        inside = au < wu
        need = target * n / max(inside.sum(), 1)
        if need > 1:
            continue
        wv = np.quantile(av[inside], need) * 1.000001 + 1e-9
        if wu * wv < best[0]:
            best = (wu * wv, wu, wv)
    if best[1] is None:
        return float(au.max()) * 1.000001 + 1e-9, float(av.max()) * 1.000001 + 1e-9
    return best[1], best[2]


def core(x):
    q = np.quantile(x, [0.16, 0.84])
    return max((q[1] - q[0]) / 2, 1e-6)


def main():
    target, tag = float(sys.argv[1]), sys.argv[2]
    D = {}
    for sample, f in C.ROLES["train"]:
        d = np.load(os.path.join(C.OUT, f"own3_{sample}_f{f:02d}.npz"))
        for k in d.files:
            if k.startswith("o_"):
                D.setdefault(k, []).append(d[k])
    D = {k: np.concatenate(v) for k, v in D.items()}
    pr = ((D["o_tp_bx"] == 0) & (D["o_tp_pt"] > 2) & (np.abs(D["o_tp_eta"]) < 2.4) & (np.abs(D["o_tp_z0"]) < 15)
          & (np.abs(D["o_tp_d0"]) < 1.0))
    if POP == "posgen":                  # phase 2 (c): only seeds whose two stubs carry the particle's position
        pr &= D["o_posgen"].astype(bool)
    D = {k: v[pr] for k, v in D.items()}
    alpha_sign = -1.0                                   # phase-1 choice (narrower 2S disc residual), kept
    seed, S = D["o_seed"].astype(int), D["o_surf"].astype(int)
    ps = D["o_ps"].astype(bool)
    d2s = (S >= 7) & ~ps
    U = np.where(d2s, D["o_u_minus"], D["o_u"])
    V = np.where(ps, D["o_v"], D["o_w"])
    eb, pb = W.eta_bin(D["o_eta"]), W.pt_bin(D["o_pt"])
    shape = (8, 12, W.NETA, W.NPT)
    WU, WV, WV2 = np.full(shape, np.nan), np.full(shape, np.nan), np.full(shape, np.nan)
    N = np.zeros(shape, int)
    for sd in range(8):
        for s in range(1, 12):
            for kind, arrV in (("ps_or_barrel", WV), ("disc2s", WV2)):
                if kind == "ps_or_barrel":
                    m = (seed == sd) & (S == s) & (ps | (S <= 6))
                else:
                    m = (seed == sd) & (S == s) & d2s
                if m.sum() < 20:
                    continue
                u, v, e, p = U[m], V[m], eb[m], pb[m]
                ok = np.isfinite(u) & np.isfinite(v)
                u, v, e, p = u[ok], v[ok], e[ok], p[ok]
                for i in range(W.NETA):
                    for j in range(W.NPT):
                        sel = merged_sel(e, p, i, j)
                        if RULE == "maxnorm":          # the declared A2 form (kept for the record, deviation 9)
                            su, sv = core(u[sel]), core(v[sel])
                            sc = np.quantile(np.maximum(np.abs(u[sel]) / su, np.abs(v[sel]) / sv), target)
                            wu, wv = sc * su, sc * sv
                        else:                           # smallest-area rectangle, same joint target
                            wu, wv = min_area(u[sel], v[sel], target)
                        if kind == "ps_or_barrel":
                            WU[sd, s, i, j] = wu
                            arrV[sd, s, i, j] = wv
                            N[sd, s, i, j] = int(sel.sum())
                        else:
                            arrV[sd, s, i, j] = wv
                            # a 2S disc u-width from its own stubs where it is wider than the PS one
                            WU[sd, s, i, j] = np.nanmax([WU[sd, s, i, j], wu])
    # unfilled (seed, surface) cells: the surface's widest over seed types (rare crossings)
    for s in range(1, 12):
        for arr in (WU, WV, WV2):
            col = arr[:, s]
            fill = np.nanmax(col, axis=0) if np.isfinite(col).any() else np.full((W.NETA, W.NPT), np.nan)
            for sd in range(8):
                arr[sd, s] = np.where(np.isfinite(arr[sd, s]), arr[sd, s], fill)
    np.savez(os.path.join(C.OUT, f"windows{tag}.npz"), WU=WU, WV=WV, WV2=WV2, N=N, alpha_sign=alpha_sign,
             PT_EDGES=W.PT_EDGES, ETA_W=W.ETA_W, target=target)
    b = np.load(os.path.join(C.OUT, "bendtab2.npz"))
    np.savez(os.path.join(C.OUT, f"bendtab{tag}.npz"), slope=b["slope"])
    print("own stubs (prompt particles, all genuine seeds):", int(pr.sum()), "target", target, "->", f"windows{tag}.npz",
          flush=True)
    for sd, s in ((0, 6), (0, 3), (2, 1), (1, 1), (4, 10)):
        print(W.NAME if hasattr(W, "NAME") else "", sd, s, "W_u median mm", round(float(np.nanmedian(WU[sd, s])) * 10, 2),
              "W_v median cm", round(float(np.nanmedian(WV[sd, s])), 2), flush=True)


if __name__ == "__main__":
    main()
