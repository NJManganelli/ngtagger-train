"""Fit-free information of the OT track's own covariance diagonal (plan: doc-archive/br-gbl/OT_COVARIANCE_BITS.md,
section 4). Scales fitted on the training files; the information figure on the evaluation set. The joint code's bit
allocation is chosen on validation (run --set val first); test reuses it.

  python -B infobits.py --set val|test [--boot 200]
"""
from __future__ import annotations

import argparse
import json
import os
import pickle
import time

import ocb
import numpy as np
from scipy.cluster.vq import kmeans2

from pricecond import draws_of

LN2 = np.log(2.0)
KS = list(range(0, 9))
ALLOC = os.path.join(ocb.OUT, "info_alloc_val.json")


def log(*a):
    import resource
    print(time.strftime("%H:%M:%S"), f"[max rss {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.2f} GB]", *a, flush=True)


def prep(T, cal, m):
    """Restrict to mask m and add: g (base group), x = log own sigma, xr = x - group median (training medians)."""
    S = {k: v[m] for k, v in T.items() if isinstance(v, np.ndarray) and len(v) == len(m)}
    S["g"] = ocb.track_group(cal.gid, cal.keys, S["eb"], S["pb"])
    S["x"] = np.log(S["sown"])
    return S


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    ocb.wd_guard()
    t0 = time.time()
    tb = pickle.load(open(ocb.TPKL, "rb"))
    AB = tb["M"].AB
    cal = pickle.load(open(ocb.CAL, "rb"))
    log("start")
    Tr = ocb.load_tracks(ocb.ROLES["train"], AB)
    log("training tracks loaded")
    Tv = [ocb.load_tracks(ocb.ROLES[r], AB) for r in ocb.SETS[a.set]]
    Te = {k: np.concatenate([t[k] for t in Tv]) for k in Tv[0]}
    ok = lambda T: T["matched"] & np.isfinite(T["t"]).all(1) & T["has_cov"]   # noqa: E731
    R, E = prep(Tr, cal, ok(Tr)), prep(Te, cal, ok(Te))
    ng = len(cal.keys)
    nu = cal.nu
    n = len(E["g"])
    # group medians of log own sigma (training) and global spreads, for the standardized log ratios
    med = np.zeros((ng, 5))
    for gi in range(ng):
        k = R["g"] == gi
        med[gi] = np.median(R["x"][k], axis=0) if k.any() else np.median(R["x"], axis=0)
    zr_tr, zr_te = R["x"] - med[R["g"]], E["x"] - med[E["g"]]
    sd = zr_tr.std(0)
    z_tr, z_te = zr_tr / sd, zr_te / sd
    # base: one scale per group (cal.base, fitted on all tracks of the group's range)
    sb = cal.base[E["g"]]
    nll_b = np.column_stack([ocb.nll(E["t"][:, j], sb[:, j], nu[j]) for j in range(5)])
    log("prepared")
    draws = draws_of({"sample": E["sample"].astype(int), "ids": E["ids"]}, a.boot)
    log("draws")
    Wd = np.stack([np.bincount(d, minlength=n) for d in draws]).astype(np.float32)
    Nd = np.array([len(d) for d in draws], np.float32)
    res = {"set": a.set, "tracks": n, "nu": dict(zip(ocb.PN, nu.tolist())), "families": {}}
    store = {}

    def record(fam, key, ratio):
        """ratio [n, 5]: predicted scale / base scale per track and parameter."""
        s = sb * ratio
        dI = np.column_stack([(nll_b[:, j] - ocb.nll(E["t"][:, j], s[:, j], nu[j])) for j in range(5)]) / LN2 * 1000
        dI = dI.astype(np.float32)
        boot = (Wd @ dI) / Nd[:, None]
        rms = np.sqrt(np.mean(np.log(ratio) ** 2, axis=0))
        out = {"dI_mbit": dI.mean(0).tolist(), "dI_err": boot.std(0).tolist(), "total": float(dI.sum(1).mean()),
               "total_err": float(boot.sum(1).std()), "rms_log_ratio": rms.tolist()}
        res["families"].setdefault(fam, {})[str(key)] = out
        store[(fam, str(key))] = boot
        return out

    # ---- float references: the smooth "predicted spread" models (own term; all five terms)
    for which in ("own", "all"):
        record("float", which, cal.predicted_factor(E, which))
    log("float done")
    # ---- per term, k bits, global log scale and relative to the table bin
    for k in KS:
        rg, rr = np.ones((n, 5)), np.ones((n, 5))
        for j in range(5):
            cg_tr, cg_te = ocb.global_code(R["x"][:, j], cal.lo[j], cal.hi[j], k), ocb.global_code(E["x"][:, j], cal.lo[j], cal.hi[j], k)
            rg[:, j] = ocb.OrderedCode().fit(R["g"], cg_tr, R["t"][:, j], nu[j], ng, 2 ** k)(E["g"], cg_te)
            Ed = ocb.relative_edges(R["g"], R["x"][:, j], ng, k)
            cr_tr, cr_te = ocb.relative_code(R["g"], R["x"][:, j], Ed), ocb.relative_code(E["g"], E["x"][:, j], Ed)
            rr[:, j] = ocb.OrderedCode().fit(R["g"], cr_tr, R["t"][:, j], nu[j], ng, 2 ** k)(E["g"], cr_te)
        record("per term, global log scale", k, rg)
        record("per term, relative to the table bin", k, rr)
    log("per-term codes done", round(time.time() - t0))
    # relative per-term codes at every k, for the joint codes
    rel = {}
    for k in KS:
        for j in range(5):
            Ed = ocb.relative_edges(R["g"], R["x"][:, j], ng, k)
            rel[(j, k)] = (ocb.relative_code(R["g"], R["x"][:, j], Ed), ocb.relative_code(E["g"], E["x"][:, j], Ed))

    def joint_ratio(c_tr, c_te):
        r = np.ones((n, 5))
        for j in range(5):
            H = ocb.HierCode().fit([R["g"], R["g"] * 2 ** 20 + c_tr], R["t"][:, j], nu[j])
            r[:, j] = H([E["g"], E["g"] * 2 ** 20 + c_te])
        return r

    def alloc_code(bits):
        c_tr, c_te, sh = np.zeros(len(R["g"]), np.int64), np.zeros(n, np.int64), 0
        for j in range(5):
            if bits[j]:
                a_, b_ = rel[(j, bits[j])]
                c_tr, c_te = c_tr + (a_ << sh), c_te + (b_ << sh)
                sh += bits[j]
        return c_tr, c_te

    # ---- joint codes: greedy bit allocation (chosen on validation), the first principal component, k-means
    if a.set == "val":
        bits = [0] * 5
        path = []
        for B in range(1, 9):
            best = None
            for j in range(5):
                if bits[j] >= 8:
                    continue
                trial = bits.copy()
                trial[j] += 1
                o = record("joint: bit allocation trials", f"{B}:{trial}", joint_ratio(*alloc_code(trial)))
                if best is None or o["total"] > best[0]:
                    best = (o["total"], trial)
            bits = best[1]
            path.append(bits.copy())
        json.dump({"allocations": path}, open(ALLOC, "w"))
    path = json.load(open(ALLOC))["allocations"]
    for B, bits in enumerate(path, start=1):
        record("joint: bit allocation (chosen on validation)", f"{B} bits {bits}", joint_ratio(*alloc_code(bits)))
    w, v = np.linalg.eigh(np.cov(z_tr.T))
    v1 = v[:, -1] * np.sign(v[:, -1].sum())
    res["first principal component (standardized log ratios d0, z0, 1/R, phi0, tanL)"] = v1.round(3).tolist()
    res["its share of the variance"] = float(w[-1] / w.sum())
    p_tr, p_te = z_tr @ v1, z_te @ v1
    for B in range(1, 9):
        Ed = ocb.relative_edges(R["g"], p_tr, ng, B)
        c_tr, c_te = ocb.relative_code(R["g"], p_tr, Ed), ocb.relative_code(E["g"], p_te, Ed)
        r = np.ones((n, 5))
        for j in range(5):
            r[:, j] = ocb.OrderedCode().fit(R["g"], c_tr, R["t"][:, j], nu[j], ng, 2 ** B)(E["g"], c_te)
        record("joint: first principal component", B, r)
    for B in range(1, 7):
        rng = np.random.default_rng(1)
        sub = rng.choice(len(z_tr), min(len(z_tr), 60000), replace=False)
        cen, _ = kmeans2(z_tr[sub], 2 ** B, seed=1, minit="++")
        record("joint: k-means", B, joint_ratio(ocb.nearest_centre(z_tr, cen), ocb.nearest_centre(z_te, cen)))
    log("joint codes done", round(time.time() - t0))
    # ---- free proxies in the track word, and the covariance beyond them
    ns_tr, ns_te = np.clip(R["nstub"] - 4, 0, 2), np.clip(E["nstub"] - 4, 0, 2)
    hp_tr, hp_te = R["hitpat"], E["hitpat"]
    prox = {"number of stubs": (ns_tr, ns_te), "hit pattern": (hp_tr, hp_te), "number of stubs and hit pattern": (ns_tr * 128 + hp_tr, ns_te * 128 + hp_te)}
    q = np.quantile(R["chi2"], [0.25, 0.5, 0.75], axis=0)
    cq_tr = np.column_stack([np.searchsorted(q[:, i], R["chi2"][:, i]) for i in range(3)])
    cq_te = np.column_stack([np.searchsorted(q[:, i], E["chi2"][:, i]) for i in range(3)])
    for i, nm in enumerate(("chi2 r-phi", "chi2 r-z", "bend chi2")):
        prox[f"extra: {nm} (training quartiles)"] = (cq_tr[:, i], cq_te[:, i])
    prox["extra: the three chi2 (quartiles each)"] = (cq_tr @ [1, 4, 16], cq_te @ [1, 4, 16])
    for nm, (p_tr_, p_te_) in prox.items():
        record("free proxies (0 extra bits)", nm, joint_ratio(p_tr_, p_te_))
    for pn in ("number of stubs", "hit pattern"):
        p_tr_, p_te_ = prox[pn]
        lv_tr = [R["g"], R["g"] * 2 ** 20 + p_tr_]
        lv_te = [E["g"], E["g"] * 2 ** 20 + p_te_]
        base_p = np.ones((n, 5))
        for j in range(5):
            base_p[:, j] = ocb.HierCode().fit(lv_tr, R["t"][:, j], nu[j])(lv_te)
        o_base = record(f"beyond the {pn}: the proxy alone", "proxy", base_p)
        for k in (1, 2, 3, 4):
            r = np.ones((n, 5))
            for j in range(5):
                c_tr, c_te = rel[(j, k)]
                H = ocb.HierCode().fit(lv_tr + [lv_tr[1] * 256 + c_tr], R["t"][:, j], nu[j])
                r[:, j] = H(lv_te + [lv_te[1] * 256 + c_te])
            o = record(f"beyond the {pn}: proxy + per-term relative code", k, r)
            o["beyond the proxy, total"] = o["total"] - o_base["total"]
            o["beyond the proxy, total err"] = float((store[(f"beyond the {pn}: proxy + per-term relative code", str(k))].sum(1)
                                                      - store[(f"beyond the {pn}: the proxy alone", "proxy")].sum(1)).std())
        # float beyond the proxy: the predicted-spread factor on top of the proxy's scale
        o = record(f"beyond the {pn}: proxy + float (all five terms)", "float", base_p * cal.predicted_factor(E, "all"))
    log("proxies done", round(time.time() - t0))
    # ---- saturation: per parameter and in total, against the better float on this set (paired bootstrap)
    fl = res["families"]["float"]
    best_j = ["own" if fl["own"]["dI_mbit"][j] >= fl["all"]["dI_mbit"][j] else "all" for j in range(5)]
    fb = np.column_stack([store[("float", best_j[j])][:, j] for j in range(5)])
    res["float per parameter (better of own / all)"] = best_j
    res["float total"] = float(sum(fl[best_j[j]]["dI_mbit"][j] for j in range(5)))
    res["float total err"] = float(fb.sum(1).std())
    sat = {}
    for fam in ("per term, global log scale", "per term, relative to the table bin", "joint: bit allocation (chosen on validation)",
                "joint: first principal component", "joint: k-means"):
        dd = {}
        keys = list(res["families"][fam])
        for j in list(range(5)) + ["total"]:
            hit = None
            for kk in keys:
                b = store[(fam, kk)]
                if j == "total":
                    diff, ref = b.sum(1) - fb.sum(1), res["float total"]
                    val = res["families"][fam][kk]["total"]
                else:
                    diff, ref = b[:, j] - fb[:, j], fl[best_j[j]]["dI_mbit"][j]
                    val = res["families"][fam][kk]["dI_mbit"][j]
                if val >= ref - diff.std():
                    hit = kk
                    break
            dd[ocb.PN[j] if j != "total" else "total"] = hit
        sat[fam] = dd
    res["saturation (smallest budget within one paired error of float)"] = sat
    # secondary (declared after the first look): per-term codes use only their own term, so also against the own-term float
    fo = store[("float", "own")]
    sat2 = {}
    for fam in ("per term, global log scale", "per term, relative to the table bin"):
        dd = {}
        for j in range(5):
            hit = None
            for kk in res["families"][fam]:
                b = store[(fam, kk)]
                if res["families"][fam][kk]["dI_mbit"][j] >= fl["own"]["dI_mbit"][j] - (b[:, j] - fo[:, j]).std():
                    hit = kk
                    break
            dd[ocb.PN[j]] = hit
        sat2[fam] = dd
    res["saturation of per-term codes against the own-term float"] = sat2
    # ---- calibration: does the spread follow the own sigma? quintiles of the sigma ratio per group
    cal_out = {}
    for lab, S in (("training", R), (a.set, E)):
        per = {}
        for j in range(5):
            slopes, wts, ratios = [], [], []
            for gi in range(ng):
                kk = np.flatnonzero(S["g"] == gi)
                if len(kk) < 250:
                    continue
                r = S["x"][kk, j]
                qe = np.quantile(r, [0.2, 0.4, 0.6, 0.8])
                cq = np.searchsorted(qe, r)
                cores = np.array([ocb.drb.core(S["t"][kk[cq == i], j]) for i in range(5)])
                meds = np.array([np.median(r[cq == i]) for i in range(5)])
                allc = ocb.drb.core(S["t"][kk, j])
                if not (np.all(np.isfinite(cores)) and allc > 0):
                    continue
                b = np.polyfit(meds, np.log(cores), 1)[0]
                slopes.append(b)
                wts.append(len(kk))
                ratios.append(cores[4] / cores[0])
            wts = np.array(wts, float)
            sl = np.array(slopes)
            mu = float(np.sum(wts * sl) / wts.sum())
            se = float(np.sqrt(np.sum(wts * (sl - mu) ** 2) / wts.sum() / max(len(sl) - 1, 1)))
            per[ocb.PN[j]] = {"groups": len(sl), "slope log core vs log own sigma (track-weighted)": mu, "its error (spread over groups)": se,
                              "core ratio top / bottom quintile, track-weighted mean": float(np.sum(wts * np.array(ratios)) / wts.sum()),
                              "core ratio top / bottom quintile, median over groups": float(np.median(ratios))}
        cal_out[lab] = per
    # pooled calibration curve: deciles of own / bin sigma
    curve = {}
    rr = E["sown"] / E["sbin"]
    for j in range(5):
        qe = np.quantile(rr[:, j], np.arange(1, 10) / 10)
        cq = np.searchsorted(qe, rr[:, j])
        pts = []
        for i in range(10):
            kk = cq == i
            pts.append([float(np.median(rr[kk, j])), float(ocb.drb.core(E["t"][kk, j]))])
        curve[ocb.PN[j]] = pts
    cal_out["calibration curve (deciles of own / bin sigma: median ratio, core of e / bin sigma)"] = curve
    cal_out["own-sigma level factor calib (median bin / own sigma, per |eta| interval), median over intervals"] = np.median(tb["M"].calib, axis=0).round(3).tolist()
    res["calibration"] = cal_out
    # ---- off-diagonal indication: correlation of the OT errors across hit patterns and own-sigma groups
    od = {}
    pairs = [(0, 3, "d0-phi0"), (0, 2, "d0-1/R"), (3, 2, "phi0-1/R"), (1, 4, "z0-tanL")]
    for lab, S in (("training", R), (a.set, E)):
        for i1, i2, pn in pairs:
            for sub_n, sub in (("hit pattern", S["hitpat"]), ("own-sigma quintile of the first term", None)):
                zs, ws, chi = [], [], []
                for gi in range(ng):
                    kk = np.flatnonzero(S["g"] == gi)
                    if len(kk) < 400:
                        continue
                    a1, a2 = S["t"][kk, i1], S["t"][kk, i2]
                    keep = (np.abs(a1) < 4 * ocb.drb.core(a1)) & (np.abs(a2) < 4 * ocb.drb.core(a2))
                    rho_g = np.corrcoef(a1[keep], a2[keep])[0, 1]
                    if sub is None:
                        qe = np.quantile(S["x"][kk, i1], [0.2, 0.4, 0.6, 0.8])
                        sg = np.searchsorted(qe, S["x"][kk, i1])
                    else:
                        sg = sub[kk]
                    for v_ in np.unique(sg):
                        m_ = keep & (sg == v_)
                        if m_.sum() < 100:
                            continue
                        rho = np.corrcoef(a1[m_], a2[m_])[0, 1]
                        zdiff = np.arctanh(np.clip(rho, -0.999, 0.999)) - np.arctanh(np.clip(rho_g, -0.999, 0.999))
                        chi.append(zdiff ** 2 * (m_.sum() - 3))
                        zs.append(rho - rho_g)
                        ws.append(m_.sum())
                ws = np.array(ws, float)
                od[f"{lab}: {pn} by {sub_n}"] = {"subgroups": len(zs), "chi2 per subgroup (1 = statistics only)": float(np.mean(chi)) if chi else None,
                                                 "track-weighted rms of (rho - rho of the group)": float(np.sqrt(np.sum(ws * np.array(zs) ** 2) / ws.sum())) if zs else None}
    res["off-diagonal indication"] = od
    json.dump(res, open(os.path.join(ocb.OUT, f"info_{a.set}.json"), "w"), indent=1)
    log("info", a.set, "written; seconds", round(time.time() - t0))


if __name__ == "__main__":
    main()
