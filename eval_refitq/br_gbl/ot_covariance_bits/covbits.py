"""OT covariance bits pre-study. Plan: doc-archive/br-gbl/OT_COVARIANCE_BITS.md. Detector scenario AAAA, input tracks
_OT, output tracks _BRGBL. Reads the chain's stored files (read only); writes under
/Volumes/WDMac/smartpixels_scratch/ot_covariance_bits. Truth only for fits on training files, labels and evaluation.

  python -B covbits.py calib                       # training files: nu, base scales, the "predicted spread" model
  python -B covbits.py fit2 --role val|val_htt|test|test_htt   # fit-level ceiling: true own clusters, the chain's choice
  python -B covbits.py eval2 --set val|test        # its evaluation (event bootstrap, paired)
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import ocb
import numpy as np

import drb
import fitc
import fu2
from check_slots import classes
from pricecond import DI, HF, PR, draws_of

CHOICE = "pcond_choice_rkmx_out_d3_n50c_g_slots8-4-8-4_{}.npz"
O00 = "cmb_AAAA_OT_BRGBL_{}_o00.npz"
PRICE = 100.0
# Lines (all but "today" with per-track coefficients). The trimming factor of fu2.robust_cov is 0.6535; the right one
# for a 5-dimensional Gaussian trimmed at its 90 % point is 0.8487 (the fit review, FIT_MODEL_REVIEW.md), so the
# corrected prior is the prior as is times 0.6535 / 0.8487 in variance (sigma x 0.8775).
FCORR = float(np.sqrt(0.6535 / 0.8487))
LINES = ["today", "bin", "own", "pred", "binc", "ownc", "predc", "lvlc", "predlvlc"]
LNAME = {"today": "fixed table (today)",
         "bin": "per-track coefficients, bin prior as is",
         "own": "per-track coefficients, own σ rescaled, prior as is",
         "pred": "per-track coefficients, predicted spread, prior as is",
         "binc": "per-track coefficients, bin prior corrected",
         "ownc": "per-track coefficients, own σ rescaled, corrected",
         "predc": "per-track coefficients, predicted spread, corrected",
         "lvlc": "per-track coefficients, bin prior corrected and levelled per table bin",
         "predlvlc": "per-track coefficients, predicted spread, corrected and levelled per table bin",
         "lvl10": "per-track coefficients, bin prior corrected, levelled in the pT ≥ 10 GeV bins only"}
COV_PAIRS = [("own", "bin"), ("pred", "bin"), ("ownc", "binc"), ("predc", "binc"), ("predlvlc", "lvlc")]
TABLE_PAIRS = [("binc", "bin"), ("lvlc", "binc")]
COMBOS = [(oa, ob) for oa in range(3) for ob in range(3)]
CROSS = {(ln, ref): f"the chain's choice: chosen with the χ² of '{LNAME[ref].split(', ', 1)[1]}', estimated with '{LNAME[ln].split(', ', 1)[1]}'"
         for ln, ref in COV_PAIRS}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ==================================================================================================== calibration
def calib(a):
    ocb.wd_guard()
    tb = pickle.load(open(ocb.TPKL, "rb"))
    M = tb["M"]
    T = ocb.load_tracks(ocb.ROLES["train"], M.AB)
    m = T["matched"]
    info = {"tracks": int(len(m)), "matched": int(m.sum()), "share with all five covariance terms > 0": float(T["has_cov"].mean()),
            "share of matched with all five > 0": float(T["has_cov"][m].mean())}
    for j, p in enumerate(ocb.PN):
        c = T["cov"][:, j]
        pos = c[c > 0]
        r = (T["sown"][:, j] / T["sbin"][:, j])[m & T["has_cov"]]
        info[f"{p}: share zero"] = float((c == 0).mean())
        info[f"{p}: distinct positive values"] = int(len(np.unique(pos)))
        info[f"{p}: own sigma quantiles 1/16/50/84/99 % [display units]"] = (np.quantile(np.sqrt(pos), [0.01, 0.16, 0.5, 0.84, 0.99]) * fitc.SCALE[j]).round(4).tolist()
        info[f"{p}: own / bin sigma quantiles 16/50/84 % (matched)"] = np.quantile(r, [0.16, 0.5, 0.84]).round(4).tolist()
    info["number of stubs: counts"] = {int(k): int(v) for k, v in zip(*np.unique(T["nstub"], return_counts=True))}
    info["distinct hit patterns"] = int(len(np.unique(T["hitpat"])))
    log(json.dumps(info, indent=1))
    cal = ocb.Calib().fit(T)
    info["nu per parameter"] = dict(zip(ocb.PN, cal.nu.tolist()))
    info["base groups (50 tracks)"] = len(cal.keys)
    info["smooth-model groups (300 tracks)"] = len(cal.skeys)
    info["smooth models fitted"] = len(cal.smooth)
    pickle.dump(cal, open(ocb.CAL, "wb"))
    json.dump(info, open(os.path.join(ocb.OUT, "calib_info.json"), "w"), indent=1)
    log("nu", info["nu per parameter"], "| groups", len(cal.keys), len(cal.skeys), "| models", len(cal.smooth))


# ==================================================================================================== fit-level ceiling
def level_factor(cal, Tt):
    """Per track and parameter: the Student-t scale of (OT - truth) / bin sigma in the track's table-bin group (training)
    over its median across groups. Bringing every bin to the typical bin's level is a 0-bit change of the table."""
    g = ocb.track_group(cal.gid, cal.keys, Tt["eb"], Tt["pb"])
    return cal.base[g] / np.median(cal.base, axis=0)


def setup(role):
    """The role's tracks (fu2.load: OT, truth, true own clusters, covariance diagonal) with the chain's stored choice
    attached as B|*, the per-track arrays of ocb, and the prior factor per line (F: C = F C_bin F, correlations kept)."""
    tb = pickle.load(open(ocb.TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    cal = pickle.load(open(ocb.CAL, "rb"))
    files = ocb.ROLES[role]
    D = fu2.load(files)
    Zc = np.load(os.path.join(ocb.EV, CHOICE.format(role)))
    assert np.array_equal(Zc["ids"], D["ids"][:, :3].astype(np.int32)), "choice and tracks not aligned"
    for k in "UVRO":
        D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
    D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
    Tt = ocb.load_tracks(files, M.AB)
    assert np.array_equal(Tt["ids"][:, :3], D["ids"][:, :3].astype(np.float64)), "track tables not aligned"
    f_pred = cal.predicted_factor(Tt, "own")
    own = M.calib[Tt["eb"]] * Tt["sown"] / Tt["sbin"]
    own = np.where(np.isfinite(own) & (own > 0), own, 1.0)
    lvl = level_factor(cal, Tt)
    one = np.ones_like(f_pred)
    F = {"pred": f_pred, "binc": FCORR * one, "ownc": FCORR * own, "predc": FCORR * f_pred, "lvlc": FCORR * lvl,
         "predlvlc": FCORR * lvl * f_pred}
    Dx = {}
    for ln, f in F.items():
        Dx[ln] = dict(D)
        Dx[ln]["covdiag"] = (Tt["sbin"] * f / M.calib[Tt["eb"]]) ** 2      # fu2.prior(per_track=True) then gives exactly f
    return M, T, D, Dx, Tt, F


def estfns(M, T, D, Dx):
    from fu2c import with_code
    fn = {"today": lambda U, V, R_, Z: M.estimate(with_code(D, R_, Z), U, V, R_, Z, table=T),
          "bin": lambda U, V, R_, Z: M.estimate(D, U, V, R_, Z),
          "own": lambda U, V, R_, Z: M.estimate(D, U, V, R_, Z, per_track=True)}
    for ln, Dl in Dx.items():
        fn[ln] = (lambda Dl_: (lambda U, V, R_, Z: M.estimate(Dl_, U, V, R_, Z, per_track=True)))(Dl)
    return fn


def fit2(a):
    from fu3 import all_options
    ocb.wd_guard()
    t0 = time.time()
    M, T, D, Dx, Tt, F = setup(a.role)
    n = len(D["ot"])
    fn = estfns(M, T, D, Dx)
    out = {"ids": D["ids"][:, :3].astype(np.int32), "has_own": D["has_own"], "f_pred": F["pred"].astype(np.float32),
           "f_lvl": (F["lvlc"] / FCORR).astype(np.float32)}
    info = {"tracks": n, "share with a covariance": float(Tt["has_cov"].mean())}
    # (a) true own clusters
    tU = [D[f"truth|{k}"] for k in "UVRZ"]
    for ln in LINES:
        d, chi2, nc = fn[ln](*tU)
        out[f"true_{ln}_d"], out[f"true_{ln}_chi2"], out[f"true_{ln}_nc"] = d.astype(np.float32), np.nan_to_num(chi2).astype(np.float32), nc.astype(np.int8)
        log(a.role, "true own clusters", ln, round(time.time() - t0))
    # (b) the chain's choice: 9 combinations, lowest chi2 + 100 x skips (ties to the earlier), each line with its own chi2
    dall = {}
    for ln in LINES:
        cmb = all_options(fn[ln], D, "B")
        assert [c[5] for c in cmb] == COMBOS
        chi2 = np.stack([c[1] for c in cmb]).astype(np.float64)
        nsk = np.stack([c[4] for c in cmb]).astype(np.float64)
        idx = np.argmin(chi2 + PRICE * nsk, axis=0)
        rows = np.arange(n)
        dall[ln] = np.stack([c[0] for c in cmb]).astype(np.float32)
        out[f"chain_{ln}_idx"] = idx.astype(np.int8)
        out[f"chain_{ln}_chi2"] = chi2.astype(np.float32)
        out[f"chain_{ln}_d"] = dall[ln][idx, rows]
        out[f"chain_{ln}_O"] = np.stack([c[2] for c in cmb])[idx, rows]
        out[f"chain_{ln}_used"] = np.stack([c[3] for c in cmb])[idx, rows]
        out["chain_nsk"] = nsk.astype(np.int8)
        log(a.role, "chain", ln, round(time.time() - t0))
    for ln, ref in COV_PAIRS:                                     # chosen with ref's chi2, estimated with ln
        out[f"chain_{ln}_by_{ref}_d"] = dall[ln][out[f"chain_{ref}_idx"].astype(int), np.arange(n)]
    # reproduction check of today's line against the stored combination fits
    set_ = "val" if a.role.startswith("val") else "test"
    Z0 = np.load(os.path.join(ocb.EV, O00.format(set_)))
    key = lambda x: (x[:, 0].astype(np.int64) * 10 ** 7 + x[:, 1].astype(np.int64) * 10 ** 3 + x[:, 2]).astype(np.int64)  # noqa: E731
    k0 = key(Z0["ids"])
    pos = {int(k): i for i, k in enumerate(k0)}
    kk = key(out["ids"])
    j0 = np.array([pos.get(int(k), -1) for k in kk])
    info["tracks found in the stored combination file"] = float((j0 >= 0).mean())
    for i, (oa, ob) in enumerate(COMBOS):
        ok = j0 >= 0
        dd = np.abs(dall["today"][i][ok, :2] - Z0[f"p{oa}{ob}_d"][j0[ok], :2]) * 1e4
        info[f"today {oa}{ob}: share with |d0| or |z0| differing > 0.01 um from the stored fit"] = float((dd.max(1) > 0.01).mean())
    out["info"] = np.array(json.dumps(info))
    np.savez_compressed(os.path.join(ocb.OUT, f"ceiling_{a.role}.npz"), **out)
    log("fit2", a.role, json.dumps(info), "seconds", round(time.time() - t0))


# ==================================================================================================== evaluation
ETAB = [(0.0, 0.4), (0.4, 0.8), (0.8, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 2.4), (2.4, 9.0)]
PTB = [("pT below 3 GeV", 0.0, 3.0), ("pT 3-10 GeV", 3.0, 10.0), ("pT at least 10 GeV", 10.0, 1e9)]
CLS = {"prompt": PR, "b/c": HF, "displaced": DI}
UNITS = ["µm", "µm", "1e-5/cm", "mrad", "1e-3"]
DEC = [("b/c d0", 0, "b/c", "core"), ("prompt z0", 1, "prompt", "core"), ("prompt z0 95 %", 1, "prompt", "w95"),
       ("prompt d0", 0, "prompt", "core"), ("displaced d0", 0, "displaced", "core"), ("prompt 1/R", 2, "prompt", "core"),
       ("prompt φ0", 3, "prompt", "core"), ("prompt tan λ", 4, "prompt", "core")]


def eta_name(lo, hi):
    return f"|η| {lo:g}-{hi:g}" if hi < 9 else f"|η| at least {lo:g}"


def load_set(set_):
    tb = pickle.load(open(ocb.TPKL, "rb"))
    parts, tts = [], []
    for role in ocb.SETS[set_]:
        parts.append(dict(np.load(os.path.join(ocb.OUT, f"ceiling_{role}.npz"))))
        tts.append(ocb.load_tracks(ocb.ROLES[role], tb["M"].AB))
    F = {}
    for k in parts[0]:
        if k == "info":
            F[k] = [p_[k] for p_ in parts]
        elif k == "chain_nsk" or (k.startswith("chain_") and k.endswith("_chi2")):
            F[k] = np.concatenate([p_[k] for p_ in parts], axis=1)          # [9 combinations, tracks]
        else:
            F[k] = np.concatenate([p_[k] for p_ in parts], axis=0)
    Tt = {k: np.concatenate([t[k] for t in tts]) for k in tts[0]}
    assert np.array_equal(F["ids"].astype(np.float64), Tt["ids"][:, :3])
    return F, Tt


def boot_widths(R, masks, draws):
    """R: [n, 5, L] scaled residuals; masks: list of (name, j, mask). -> {name: (core [L], w95 [L], core draws [B, L],
    w95 draws [B, L])}."""
    res = {}
    for nm, j, mk in masks:
        c, w = fitc.widths(R[mk, j, :])
        res[nm] = [c, w, [], []]
    for d in draws:
        Rd = R[d]
        for nm, j, mk in masks:
            c, w = fitc.widths(Rd[mk[d], j, :])
            res[nm][2].append(c)
            res[nm][3].append(w)
    return {k: (v[0], v[1], np.array(v[2]), np.array(v[3])) for k, v in res.items()}


def eval2(a):
    F, Tt = load_set(a.set)
    n = len(F["ids"])
    ot5 = Tt["ot"][:, fitc.OT_COL]
    tru = Tt["truth"]
    est = {"OT track": ot5.copy()}
    hi = (Tt["ids"][:, 3] >= 10.0)[:, None]
    for kind, lab in (("true", "true own clusters"), ("chain", "the chain's choice")):
        for ln in LINES:
            est[f"{lab}: {LNAME[ln]}"] = ot5 + F[f"{kind}_{ln}_d"]
        # composed (each track's fit depends only on its own prior): levelled in the pT >= 10 GeV table bins only
        est[f"{lab}: {LNAME['lvl10']}"] = ot5 + np.where(hi, F[f"{kind}_lvlc_d"], F[f"{kind}_binc_d"])
    for (ln, ref), nm in CROSS.items():
        est[nm] = ot5 + F[f"chain_{ln}_by_{ref}_d"]
    names = list(est)
    R = np.stack([est[nm] - tru[:, fitc.TR_COL] for nm in names], axis=2)
    R[:, 3, :] = drb.FC.wrap(R[:, 3, :])
    R = (R * fitc.SCALE[None, :, None]).astype(np.float32)
    cl = classes(tru)
    aeta, pt = np.abs(Tt["ids"][:, 4]), Tt["ids"][:, 3]
    masks = []
    for j in range(5):
        for cn, ck in CLS.items():
            masks.append((f"{ocb.PN[j]} {cn}", j, cl[ck]))
    for dn, j, cn, _ in DEC:
        for lo, hi in ETAB:
            masks.append((f"{dn} | {eta_name(lo, hi)}", j, cl[CLS[cn]] & (aeta >= lo) & (aeta < hi)))
        for pn, lo, hi in PTB:
            masks.append((f"{dn} | {pn}", j, cl[CLS[cn]] & (pt >= lo) & (pt < hi)))
    masks = list({m_[0]: m_ for m_ in masks}.values())
    Dd = {"sample": Tt["sample"].astype(int), "ids": Tt["ids"]}
    draws = draws_of(Dd, a.boot)
    t0 = time.time()
    W = boot_widths(R, masks, draws)
    log("bootstrap done", round(time.time() - t0))
    tl = {kind: f"{lab}: " for kind, lab in (("true", "true own clusters"), ("chain", "the chain's choice"))}
    pairs = []
    for kind in ("true", "chain"):
        for ln, ref in COV_PAIRS + TABLE_PAIRS + [("lvl10", "binc"), ("predc", "lvl10")]:
            pairs.append((tl[kind] + LNAME[ln], tl[kind] + LNAME[ref]))
        for ln in ("bin", "binc", "lvlc", "predc", "predlvlc"):
            pairs.append((tl[kind] + LNAME[ln], tl[kind] + LNAME["today"]))
    for (ln, ref), nm in CROSS.items():
        pairs.append((nm, tl["chain"] + LNAME[ref]))                   # the estimate's part, at ref's choice
        pairs.append((tl["chain"] + LNAME[ln], nm))                    # the choice's part, with the same estimate
    out_pairs = pairs
    out = {"set": a.set, "tracks": n, "names": names, "widths": {}, "diffs": {}, "pairs": out_pairs}
    for mn, (c, w, C, Wd) in W.items():
        out["widths"][mn] = {nm: {"core": float(c[i]), "core_err": float(np.nanstd(C[:, i])), "w95": float(w[i]), "w95_err": float(np.nanstd(Wd[:, i]))}
                             for i, nm in enumerate(names)}
        out["widths"][mn]["n"] = int(next(mk for nm_, _, mk in masks if nm_ == mn).sum())
        dd = {}
        for x, y in pairs:
            i, k = names.index(x), names.index(y)
            dd[f"{x} || {y}"] = {"core": float(c[i] - c[k]), "core_err": float(np.nanstd(C[:, i] - C[:, k])),
                                 "w95": float(w[i] - w[k]), "w95_err": float(np.nanstd(Wd[:, i] - Wd[:, k]))}
        out["diffs"][mn] = dd
    # choice bookkeeping
    m = tru[:, 0] > 0
    hown = F["has_own"] & m[:, None]
    from partb import INNER, OUTER
    bk = {}
    for ln in LINES:
        O, used = F[f"chain_{ln}_O"], F[f"chain_{ln}_used"]
        r = {}
        for sn, S in (("outer", OUTER), ("inner", INNER)):
            h = hown[:, S]
            u = used[:, S] & m[:, None]
            r[f"own kept, {sn}"] = float(O[:, S][h].sum() / max(h.sum(), 1))
            r[f"kept cluster not own, {sn}"] = float((u & ~O[:, S]).sum() / max(u.sum(), 1))
        ref = "bin" if ln in ("own", "pred", "binc") else ("binc" if ln in ("ownc", "predc", "lvlc") else ("lvlc" if ln == "predlvlc" else "bin"))
        r["kept combination differs from its reference bin prior's (matched tracks)"] = float((F[f"chain_{ln}_idx"] != F[f"chain_{ref}_idx"])[m].mean())
        r["kept combination differs from today's (matched tracks)"] = float((F[f"chain_{ln}_idx"] != F["chain_today_idx"])[m].mean())
        r["kept combination not the first (matched)"] = float((F[f"chain_{ln}_idx"] > 0)[m].mean())
        bk[LNAME[ln]] = r
    out["choice"] = bk
    f = F["f_pred"][m & Tt["has_cov"]]
    out["predicted spread factor quantiles 5/16/50/84/95 %"] = {p: np.quantile(f[:, j], [0.05, 0.16, 0.5, 0.84, 0.95]).round(4).tolist() for j, p in enumerate(ocb.PN)}
    f = F["f_lvl"][m]
    out["level factor quantiles 5/16/50/84/95 % (before the 0.8775 correction)"] = {p: np.quantile(f[:, j], [0.05, 0.16, 0.5, 0.84, 0.95]).round(4).tolist() for j, p in enumerate(ocb.PN)}
    out["info"] = [json.loads(str(x)) for x in F["info"]]
    json.dump(out, open(os.path.join(ocb.OUT, f"ceiling_{a.set}.json"), "w"), indent=1)
    write_md2(out)
    log("eval2", a.set, "written")


def fmt(v, e, nd=1):
    return f"{v:.{nd}f} ± {e:.{nd}f}"


def nd_of(dn):
    return 2 if any(x in dn for x in ("1/R", "φ0", "tan λ")) else 1


def write_md2(o):
    L = [f"### Fit-level ceiling, {o['set']} files ({o['tracks']} tracks)", ""]
    names = o["names"]
    W, Dd = o["widths"], o["diffs"]

    def dec(nm, dn, j, cn, kind):
        r = W[f"{ocb.PN[j]} {cn}"][nm]
        return fmt(r[kind], r[kind + "_err"], nd_of(dn))
    L.append("| line | " + " | ".join(d[0] for d in DEC) + " |")
    L.append("|---|" + "---|" * len(DEC))
    for nm in names:
        L.append(f"| {nm} | " + " | ".join(dec(nm, dn, j, cn, kind) for dn, j, cn, kind in DEC) + " |")
    L += ["", "Paired differences (line minus reference; negative = better):", ""]
    L.append("| line − reference | " + " | ".join(d[0] for d in DEC) + " |")
    L.append("|---|" + "---|" * len(DEC))
    for pk in [f"{x} || {y}" for x, y in o["pairs"]]:
        cells_ = []
        for dn, j, cn, kind in DEC:
            r = Dd[f"{ocb.PN[j]} {cn}"][pk]
            cells_.append(f"{r[kind]:+.{nd_of(dn)}f} ± {r[kind + '_err']:.{nd_of(dn)}f}")
        L.append(f"| {pk.replace(' || ', ' − ')} | " + " | ".join(cells_) + " |")
    L += ["", "Full grid (core / 95 % width, units: d0, z0 µm; 1/R 1e-5/cm; φ0 mrad; tan λ 1e-3):", ""]
    hdr = [f"{p} {cn}" for p in ocb.PN for cn in CLS]
    L.append("| line | " + " | ".join(hdr) + " |")
    L.append("|---|" + "---|" * len(hdr))
    for nm in names:
        L.append(f"| {nm} | " + " | ".join(f"{W[h][nm]['core']:.3g} / {W[h][nm]['w95']:.3g}" for h in hdr) + " |")
    L += ["", "Where the difference sits (paired; core unless marked):", ""]
    for kind in ("true own clusters", "the chain's choice"):
        for ln, ref in [("pred", "bin"), ("predc", "binc"), ("predlvlc", "lvlc"), ("binc", "bin"), ("lvlc", "binc"), ("ownc", "binc"),
                        ("lvl10", "binc"), ("predc", "lvl10")]:
            pk = f"{kind}: {LNAME[ln]} || {kind}: {LNAME[ref]}"
            L.append(f"**{kind}: '{LNAME[ln].split(', ', 1)[1]}' − '{LNAME[ref].split(', ', 1)[1]}'**")
            L.append("")
            subs = [eta_name(lo, hi) for lo, hi in ETAB] + [p_[0] for p_ in PTB]
            L.append("| column | " + " | ".join(subs) + " |")
            L.append("|---|" + "---|" * len(subs))
            for dn, j, cn, kd in DEC:
                cs = []
                for s in subs:
                    r = Dd[f"{dn} | {s}"][pk]
                    cs.append(f"{r[kd]:+.{nd_of(dn)}f} ± {r[kd + '_err']:.{nd_of(dn)}f}")
                L.append(f"| {dn} | " + " | ".join(cs) + " |")
            L.append("")
    L += ["Choice bookkeeping (the chain's choice):", "", "| line | " + " | ".join(next(iter(o["choice"].values()))) + " |",
          "|---|" + "---|" * len(next(iter(o["choice"].values())))]
    for ln, r in o["choice"].items():
        L.append(f"| {ln} | " + " | ".join(f"{v:.4f}" for v in r.values()) + " |")
    L += ["", f"Predicted spread factor quantiles: {json.dumps(o['predicted spread factor quantiles 5/16/50/84/95 %'])}", "",
          f"Level factor quantiles: {json.dumps(o['level factor quantiles 5/16/50/84/95 % (before the 0.8775 correction)'])}", "",
          f"Checks: {json.dumps(o['info'])}", ""]
    open(os.path.join(ocb.OUT, f"ceiling_{o['set']}.md"), "w").write("\n".join(L))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--role")
    ap.add_argument("--set")
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    {"calib": calib, "fit2": fit2, "eval2": eval2}[a.cmd](a)


if __name__ == "__main__":
    main()
