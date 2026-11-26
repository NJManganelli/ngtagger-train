"""The common list_OT (PLAN.md section 2), the targets (section 3) and the construction checks, from out/raw_*.npz.

  python -B features.py      -> out/features_OT.npz, out/features_OT.json

Inputs (84): the track block (1/R, local phi0, tanL, z0), the fit block (three chi2, nstub, nlaymiss_interior, 7 hit-
pattern bits), 8 seed-type bits, per surface present / u / v / bend / dbend (+ PS bit on discs). Truth enters only the
targets, the classes, the start-radius target and the loss weights' companions (the KF variances are weights only).
The bend table and the d0-term sign of the helix are fixed on the training files without truth.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

UNIT = {"d0": 1e4, "z0": 1e4, "tanl": 1e5, "rinv": 1e6, "phi": 1e6}
PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
BEND_RES = 0.483
THRESH = (0.01, 0.03, 0.1, 0.3, 1.0, 2.85, 5.95, 10.33, 14.49)     # cm: fixed + nominal IT barrel radii


def load_raw():
    parts = []
    for role, s, f in C.ALL_FILES:
        z = np.load(os.path.join(C.OUT, f"raw_{s}_f{f:02d}.npz"))
        d = {k: z[k] for k in ("ev", "run", "lumi", "event", "T", "S", "Y", "W")}
        n = len(d["ev"])
        d["role"] = np.full(n, C.ROLE_CODE[role], np.int8)
        d["sample"] = np.full(n, 0 if s == "ttbar" else 1, np.int8)
        d["file"] = np.full(n, f, np.int8)
        parts.append(d)
        names = {k: list(z[k]) for k in ("TRK", "TRU", "WGT", "STB")}
    D = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    return D, names


def col(D, names, block, c):
    return D[block][:, names[{"T": "TRK", "Y": "TRU", "W": "WGT"}[block]].index(c)]


def bend_classes(S):
    """(n, 11) integer class per stub slot: surface, PS, tilted, ring (disc: 5 cm in r; tilted barrel: 10 cm in |z|)."""
    r, z, ps, tl = S[..., 1], S[..., 3], S[..., 5], S[..., 6]
    s = np.arange(C.NSURF)[None, :].repeat(len(S), 0)
    disc = s >= 6
    ring = np.where(disc, np.clip((r / 5.0).astype(int), 0, 30), np.where(tl > 0, np.clip((np.abs(z) / 10).astype(int), 0, 15), 0))
    return ((s * 2 + ps.astype(int)) * 2 + tl.astype(int)) * 32 + ring


def correction_factor(S):
    r, z, tl = S[..., 1].astype(np.float64), S[..., 3].astype(np.float64), S[..., 6]
    s = np.arange(C.NSURF)[None, :]
    with np.errstate(divide="ignore", invalid="ignore"):
        c = np.where(s >= 6, np.abs(z) / r, np.where(tl > 0, 0.886454 * np.abs(z) / r + 0.504148, 1.0))
    return np.where(S[..., 0] > 0, c, 1.0)


def stub_bend(S):
    """Front-end bend with CMSSW's sign flip on the negative-z discs."""
    s = np.arange(C.NSURF)[None, :]
    return np.where((s >= 6) & (S[..., 3] < 0), -S[..., 4], S[..., 4]).astype(np.float64)


def main():
    D, nm = load_raw()
    S = D["S"]
    pres = S[..., 0] > 0
    tr = D["role"] == 0
    rinv, phi0, tanl, z0, d0 = (col(D, nm, "T", c) for c in ("rInv", "phi", "tanL", "z0", "d0"))
    r, ph, zz = S[..., 1].astype(np.float64), S[..., 2].astype(np.float64), S[..., 3].astype(np.float64)
    x = np.clip(r * rinv[:, None] / 2, -1, 1)
    asn = np.arcsin(x)
    # d0 term sign of the helix: the smaller r-phi residual spread on training stubs (no truth)
    rms = {}
    for sgn in (+1, -1):
        u = r * C.wrap(ph - (phi0[:, None] - asn - sgn * d0[:, None] / np.where(pres, r, 1.0)))
        v = u[pres & tr[:, None]]
        rms[sgn] = float(np.sqrt(np.mean(np.clip(v, -1, 1) ** 2)))
    sgn = min(rms, key=rms.get)
    with np.errstate(divide="ignore", invalid="ignore"):
        U = r * C.wrap(ph - (phi0[:, None] - asn - sgn * d0[:, None] / np.where(pres, r, 1.0)))
        s_arc = np.where(np.abs(rinv[:, None]) > 1e-9, 2 * asn / np.where(np.abs(rinv[:, None]) > 1e-9, rinv[:, None], 1.0), r)
        V = zz - (z0[:, None] + tanl[:, None] * s_arc)
    U, V = np.where(pres, U, 0.0), np.where(pres, V, 0.0)
    # bend table (no truth): k = median of -bend c / (r 1/R / 2) per module class, training-file track stubs
    cls = bend_classes(S)
    corr = correction_factor(S)
    bend = stub_bend(S)
    arg = r * rinv[:, None] / 2
    use = pres & tr[:, None] & (np.abs(arg) > 0.01)
    kval = np.where(use, -bend * corr / np.where(use, arg, 1.0), np.nan)
    table, coarse = {}, {}
    for key in np.unique(cls[use]):
        m = (cls == key) & use
        if m.sum() >= 30:
            table[int(key)] = float(np.median(kval[m]))
    for key in np.unique(cls[use] // 32):
        m = (cls // 32 == key) & use
        coarse[int(key)] = float(np.median(kval[m]))
    kk = np.zeros(cls.shape)
    for key in np.unique(cls[pres]):
        m = (cls == key) & pres
        kk[m] = table.get(int(key), coarse.get(int(key) // 32, 0.0))
    pred = -kk * arg / corr
    DB = np.where(pres, bend - pred, 0.0)
    BEND = np.where(pres, bend, 0.0)
    # inputs
    hp = col(D, nm, "T", "hitPattern").astype(np.int64)
    bits = ((hp[:, None] >> np.arange(7)[None, :]) & 1).astype(np.float64)
    nlm = np.zeros(len(hp))
    for i in range(len(hp)):                       # CMSSW featureTransform's nlaymiss_interior
        h, seq, c = int(hp[i]), False, 0
        nb = int(np.floor(np.log2(h))) + 1 if h > 0 else 0
        for b in range(nb):
            on = (h >> b) & 1
            if on and not seq:
                seq = True
            if (not on) and seq:
                c += 1
        nlm[i] = c
    seed = col(D, nm, "T", "seedType").astype(np.int64)
    X = [rinv, col(D, nm, "T", "localPhi"), tanl, z0, col(D, nm, "T", "chi2XYRed"), col(D, nm, "T", "chi2ZRed"),
         col(D, nm, "T", "chi2BendRed"), col(D, nm, "T", "nStubs"), nlm]
    names = ["rinv", "phi_local", "tanl", "z0", "chi2rphi", "chi2rz", "chi2bend", "nstub", "nlaymiss_interior"]
    X += [bits[:, b] for b in range(7)]
    names += [f"hp{b}" for b in range(7)]
    X += [(seed == k).astype(np.float64) for k in range(8)]
    names += [f"seed_{s}" for s in C.SEEDS]
    for j, sn in enumerate(C.SURF):
        X += [pres[:, j].astype(np.float64), U[:, j], V[:, j], BEND[:, j], DB[:, j]]
        names += [f"{sn}_present", f"{sn}_u", f"{sn}_v", f"{sn}_bend", f"{sn}_dbend"]
        if j >= 6:
            X.append(np.where(pres[:, j], S[:, j, 5], 0.0).astype(np.float64))
            names.append(f"{sn}_ps")
    X = np.column_stack(X).astype(np.float32)
    C.refuse_truth_inputs(names)
    assert X.shape[1] == 84 and np.isfinite(X).all()
    hw7 = ["tanl", "z0", "chi2bend", "nstub", "nlaymiss_interior", "chi2rphi", "chi2rz"]       # today's BDT's seven
    # targets (truth: labels / targets / evaluation only)
    y = col(D, nm, "Y", "genuine") > 0
    tpt = col(D, nm, "Y", "tp_pt")
    matched = tpt > 0
    q = col(D, nm, "Y", "tp_charge")
    kr_m = matched & y & tr & (q != 0)
    k_r = float(np.median(rinv[kr_m] * tpt[kr_m] / q[kr_m]))
    with np.errstate(divide="ignore", invalid="ignore"):
        true_rinv = np.where(matched, q * k_r / tpt, np.nan)
    tp = {"d0": col(D, nm, "Y", "tp_d0"), "z0": col(D, nm, "Y", "tp_z0"), "tanl": col(D, nm, "Y", "tp_tanL"),
          "rinv": true_rinv, "phi": col(D, nm, "Y", "tp_phi0")}
    fitp = {"d0": d0, "z0": z0, "tanl": tanl, "rinv": rinv, "phi": phi0}
    R = np.full((len(y), 5), np.nan)
    for k, p in enumerate(PARAMS):
        dd = fitp[p] - tp[p]
        if p == "phi":
            dd = C.wrap(dd)
        R[:, k] = np.where(matched, dd * UNIT[p], np.nan)
    tpi = col(D, nm, "Y", "tpIdx")
    vx, vy = col(D, nm, "Y", "tp_vx"), col(D, nm, "Y", "tp_vy")
    has = (tpi >= 0) & (vx > -998) & (vy > -998)
    r_prod = np.where(has, np.hypot(vx, vy), np.nan)
    bc = matched & ((col(D, nm, "Y", "genFromB") > 0) | (col(D, nm, "Y", "genFromC") > 0))
    rp = np.nan_to_num(r_prod, nan=0.0)
    cls_reg = np.stack([matched & (rp <= 0.1), bc, matched & (rp > 0.1)], 1)       # prompt, b/c daughters, displaced
    sig = np.sqrt(np.abs(D["W"][:, [4, 3, 2, 0, 1]])) * np.array([UNIT[p] for p in PARAMS])   # d0 z0 tanl rinv phi
    sig[:, 3] = sig[:, 3]                                   # 1/R variance in (1/cm)^2 -> 1e-6 / cm
    evkey = (D["sample"].astype(np.int64) * 100 + D["file"].astype(np.int64)) * 1000 + D["ev"].astype(np.int64)
    # construction checks (training tracks)
    nst = pres.sum(1)
    chi2b_mine = (DB ** 2 / BEND_RES ** 2).sum(1) / np.maximum(nst, 1)
    cb = col(D, nm, "T", "chi2BendRed")
    chk = {"d0_term_sign": int(sgn), "u_rms_by_sign_cm": {str(k): v for k, v in rms.items()},
           "bend_table_classes": len(table), "bend_coarse_classes": len(coarse),
           "chi2bend_corr_train": float(np.corrcoef(np.log1p(chi2b_mine[tr]), np.log1p(cb[tr]))[0, 1]),
           "chi2bend_median_ratio_train": float(np.median(chi2b_mine[tr] / np.maximum(cb[tr], 1e-6))),
           "u_core_cm_train_by_surface": {sn: C.core(U[tr & pres[:, j], j]) for j, sn in enumerate(C.SURF)},
           "v_core_cm_train_by_surface": {sn: C.core(V[tr & pres[:, j], j]) for j, sn in enumerate(C.SURF)},
           "dbend_core_train_by_surface": {sn: C.core(DB[tr & pres[:, j], j]) for j, sn in enumerate(C.SURF)},
           "corr_sum_u2_vs_chi2rphi_train": float(np.corrcoef(np.log1p((U[tr] ** 2).sum(1) * 1e4), np.log1p(col(D, nm, "T", "chi2XYRed")[tr]))[0, 1]),
           "corr_sum_v2_vs_chi2rz_train": float(np.corrcoef(np.log1p((V[tr] ** 2).sum(1) * 1e2), np.log1p(col(D, nm, "T", "chi2ZRed")[tr]))[0, 1]),
           "k_rinv": k_r,
           "n_tracks": {k: int((D["role"] == v).sum()) for k, v in C.ROLE_CODE.items()}}
    out = os.path.join(C.OUT, "features_OT.npz")
    np.savez_compressed(out + ".tmp.npz", X=X, names=np.array(names), hw7=np.array(hw7), y=y, matched=matched, R=R,
                        r_prod=r_prod, cls_reg=cls_reg, sig=sig.astype(np.float64), absd0=np.abs(d0), fit=np.column_stack([fitp[p] for p in PARAMS]),
                        truth=np.column_stack([tp[p] for p in PARAMS]), trkMVA1=col(D, nm, "T", "trkMVA1"),
                        hwMVAQuality=col(D, nm, "T", "hwMVAQuality"), role=D["role"], sample=D["sample"], fnum=D["file"],
                        ev=D["ev"], evkey=evkey, phiSector=col(D, nm, "T", "phiSector"), pt=col(D, nm, "T", "pt"),
                        eta=col(D, nm, "T", "eta"), run=D["run"], lumi=D["lumi"], event=D["event"],
                        thresholds=np.array(THRESH))
    os.replace(out + ".tmp.npz", out)
    json.dump({"names": names, "hw7": hw7, "checks": chk, "bend_table": table}, open(os.path.join(C.OUT, "features_OT.json"), "w"), indent=1)
    C.log("features", X.shape, json.dumps(chk)[:2000])


if __name__ == "__main__":
    main()
