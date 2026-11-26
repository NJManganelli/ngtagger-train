"""Evaluation of trees_OT, network_OT and the hybrid's TrackQuality BDT (PLAN.md sections 3 and 6).

  python -B evaluate.py --nets "net_low_s1500_dist0.5_OT" [...] [--out NAME]   -> out/eval_<NAME>.json (+ .md)

Per test sample (TTbar 9, 10; H->tautau 1-5) and validation (TTbar 8):
  widths       information (nats per track, matched tracks, residual winsorised at the training cap) of trees and network
  start        log-loss per (track, threshold) pair, tracks with a particle
  corrections  core / 95 % width / RMS of (estimate - truth) per class: the fit, the fit + trees, the fit + network
  clean        (trees only; the network has no clean output) information, AUC, efficiency at 1 / 10 / 30 % non-clean kept
Paired errors: 200 resamples of the events (seed 7), the same resamples for every model and head of a sample.
Network trials: non-finite failed; outlying if the validation objective exceeds the median by more than 2 % of the
median trial's gain over the constant prediction; the best remaining by validation objective, per stage.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
UNITS = {"d0": "um", "z0": "um", "tanl": "1e-5", "rinv": "1e-6/cm", "phi": "urad"}
NBOOT = 200
SAMPLES = {"val": (1,), "test": (2,), "test_htt": (3,)}
CLS = ("prompt", "b/c daughters", "displaced", "all matched")


def load():
    z = np.load(os.path.join(C.OUT, C.FEAT))
    return {k: z[k] for k in z.files}


class Boot:
    """Event weights of the resamples of one sample's events (identity first)."""

    def __init__(self, evkey):
        self.uev, self.inv = np.unique(evkey, return_inverse=True)
        rng = np.random.default_rng(7)
        ne = len(self.uev)
        self.w = np.ones((NBOOT + 1, ne))
        for b in range(NBOOT):
            self.w[b + 1] = np.bincount(rng.integers(0, ne, ne), minlength=ne)
        self.tw = self.w[:, self.inv]          # (B + 1, n tracks): each track's weight per resample

    def mean(self, v, m):
        """Weighted mean of v over tracks m per resample -> (B + 1,)."""
        W = self.tw[:, m]
        return (W * v[m][None, :]).sum(1) / np.maximum(W.sum(1), 1e-12)

    def idx(self, m, b):
        """Track indices (with repetition) of resample b restricted to mask m."""
        ii = np.flatnonzero(m)
        return np.repeat(ii, self.tw[b, ii].astype(int))


def summary(v):
    """(value, error) from a resample vector (identity first)."""
    return [float(v[0]), float(np.std(v[1:]))]


def width_loss(F, r):
    return F + 0.5 * r * r * np.exp(-2 * F)


def tree_pred(name):
    p = os.path.join(C.OUT, "trees", name, "pred.npz")
    if not os.path.exists(p):
        return None
    z = np.load(p)
    return {k: z[k] for k in z.files}, json.load(open(os.path.join(C.OUT, "trees", name, "record.json")))


def choose(prefix, stage):
    runs = sorted(r for r in glob.glob(os.path.join(C.OUT, "models", prefix + "_seed*")) if not r.endswith("_dry")
                  and os.path.exists(os.path.join(r, "record.json")))
    if not runs:
        return None
    recs = [json.load(open(os.path.join(r, "record.json"))) for r in runs]
    vals = np.array([rc["stages"].get(stage, {}).get("val", np.nan) for rc in recs], float)
    ok = np.isfinite(vals)
    if not ok.any():
        return None
    med = np.median(vals[ok])
    const = np.median([rc["const_val"] for rc in recs])
    keep = ok & (vals <= med + 0.02 * max(const - med, 0.0))
    i = int(np.flatnonzero(keep)[np.argmin(vals[keep])])
    return {"run": runs[i], "rec": recs[i], "vals": vals.tolist(), "keep": keep.tolist(), "n": len(runs),
            "failed": int((~ok).sum()), "outlying": int((ok & ~keep).sum())}


def net_preds(ch, stage, n):
    z = np.load(os.path.join(ch["run"], "preds.npz"))
    idx = z["idx"]
    out = {}
    for k in ("F", "CORR", "S"):
        key = f"{stage}_{k}"
        if key in z.files:
            A = np.full((n,) + z[key].shape[1:], np.nan, np.float32)        # float32: memory (13 networks x 3 stages)
            A[z[key + "_idx"] if key + "_idx" in z.files else idx] = z[key].astype(np.float32)
            out[k] = A
    return out


def auc(score, y, w=None):
    o = np.argsort(score, kind="stable")
    s, yy = score[o], y[o]
    ww = np.ones(len(s)) if w is None else w[o]
    # rank with ties averaged
    _, inv, cnt = np.unique(s, return_inverse=True, return_counts=True)
    cw = np.bincount(inv, weights=ww)
    cum = np.cumsum(cw) - cw
    rank = (cum + 0.5 * cw)[inv]
    pw, nw = (ww * yy).sum(), (ww * (1 - yy)).sum()
    # sum over positives of w_i x (weight below i + half the weight tied with i), minus the positives' own share W+^2 / 2
    return float(((rank * ww * yy).sum() - 0.5 * pw * pw) / (pw * nw)) if pw > 0 and nw > 0 else np.nan


def eff_at(score, y, w, frac):
    neg = y == 0
    if not neg.any():
        return np.nan
    o = np.argsort(-score[neg], kind="stable")
    sn, wn = score[neg][o], w[neg][o]
    c = np.cumsum(wn) / wn.sum()
    k = np.searchsorted(c, frac)
    thr = sn[min(k, len(sn) - 1)]
    pos = y == 1
    return float((w[pos] * (score[pos] > thr)).sum() / w[pos].sum())


def clean_metrics(score, prob, y, B, m):
    """Per resample: info (if prob), AUC, efficiency at 1, 10, 30 % non-clean kept."""
    out = {"auc": [], "eff1": [], "eff10": [], "eff30": [], "info": []}
    ym = y[m].astype(float)
    sm = score[m]
    pm = None if prob is None else np.clip(prob[m], 1e-7, 1 - 1e-7)
    for b in range(NBOOT + 1):
        w = B.tw[b, m]
        out["auc"].append(auc(sm, ym, w))
        for f, k in ((0.01, "eff1"), (0.10, "eff10"), (0.30, "eff30")):
            out[k].append(eff_at(sm, ym, w, f))
        if pm is not None:
            pbar = (w * ym).sum() / w.sum()
            l0 = -(ym * np.log(pbar) + (1 - ym) * np.log(1 - pbar))
            l1 = -(ym * np.log(pm) + (1 - ym) * np.log(1 - pm))
            out["info"].append(float((w * (l0 - l1)).sum() / w.sum()))
    return {k: np.array(v) for k, v in out.items() if len(v)}


def stats(r):
    if len(r) < 40:
        return np.full(3, np.nan)
    q = np.quantile(r, (0.16, 0.84, 0.025, 0.975))
    return np.array([(q[1] - q[0]) / 2, (q[3] - q[2]) / 2, np.sqrt(np.mean(r * r))])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--stages", default="float,qat8,qat6")
    ap.add_argument("--out", default="main")
    ap.add_argument("--no-clean", action="store_true")
    ap.add_argument("--clean-label", default="genuine", help="genuine (the declared label) | matched (side metric: "
                    "the track has a particle, L1TTrack_tp_pt > 0, closer to the hybrid BDT's own real/fake target)")
    ap.add_argument("--corr-boot", type=int, default=NBOOT)
    a = ap.parse_args()
    Z = load()
    n = len(Z["role"])
    role = Z["role"]
    tr = role == 0
    R = Z["R"]
    caps = np.nanpercentile(np.abs(R[tr]), 99.5, axis=0)
    Rw = np.clip(R, -caps, caps)
    base = np.log(np.nanstd(np.where(tr[:, None], Rw, np.nan), axis=0))
    trees = {p: tree_pred(f"width_{p}_d3_n100_{C.TAG}") for p in PARAMS}
    tstart = tree_pred(f"start_d4_n150_{C.TAG}")
    tcorr = {p: tree_pred(f"corr_{p}_d3_n100_{C.TAG}") for p in PARAMS}
    tcorr_flat = {p: tree_pred(f"corr_{p}_d3_n100_flat_{C.TAG}") for p in PARAMS}
    thr = Z["thresholds"]
    rp = Z["r_prod"]
    has = np.isfinite(rp)
    lab = (np.nan_to_num(rp, nan=-1)[:, None] > thr[None, :]).astype(float)
    cls = {"prompt": Z["cls_reg"][:, 0], "b/c daughters": Z["cls_reg"][:, 1], "displaced": Z["cls_reg"][:, 2],
           "all matched": Z["matched"]}
    nets = {}
    for pre in a.nets:
        for st in a.stages.split(","):
            ch = choose(pre, st)
            if ch is not None:
                nets[(pre, st)] = (ch, net_preds(ch, st, n))
    res = {"nets": {f"{p}|{s}": {"run": os.path.basename(c["run"]), "n_trials": c["n"], "failed": c["failed"],
                                 "outlying": c["outlying"], "vals": c["vals"], "mults": c["rec"]["mults"],
                                 "widths": c["rec"]["widths"], "corrections": c["rec"]["corrections"]}
                    for (p, s), (c, _) in nets.items()}, "samples": {}}
    # clean: isotonic calibration of trkMVA1 on training tracks
    from sklearn.isotonic import IsotonicRegression
    iso = IsotonicRegression(y_min=1e-6, y_max=1 - 1e-6, out_of_bounds="clip").fit(Z["trkMVA1"][tr], Z["y"][tr].astype(float))
    mva_cal = iso.predict(Z["trkMVA1"])
    cleans = {}
    if not a.no_clean:
        for nm in (f"clean_d3_n100_{C.TAG}", f"clean_d4_n100_{C.TAG}", f"clean_d3_n100_hw7_{C.TAG}"):
            t = tree_pred(nm)
            if t is not None:
                F = t[0]["F"]
                cleans[nm] = (F, 1 / (1 + np.exp(-F)))
        cleans["hybrid_trkMVA1"] = (Z["trkMVA1"], mva_cal)
        cleans["hybrid_hwMVAQuality"] = (Z["hwMVAQuality"].astype(np.float64), None)
    ylab = Z["y"] if a.clean_label == "genuine" else Z["matched"]
    if a.clean_label != "genuine":            # the isotonic map of trkMVA1 refitted on the side label
        iso = IsotonicRegression(y_min=1e-6, y_max=1 - 1e-6, out_of_bounds="clip").fit(Z["trkMVA1"][tr], ylab[tr].astype(float))
        cleans["hybrid_trkMVA1"] = (Z["trkMVA1"], iso.predict(Z["trkMVA1"]))
    res["clean_label"] = a.clean_label
    for sname, rc in SAMPLES.items():
        m_s = np.isin(role, rc)
        B = Boot(Z["evkey"][m_s])
        sub = np.flatnonzero(m_s)
        S = {"n_events": int(len(B.uev)), "n_tracks": int(m_s.sum()), "widths": {}, "start": {}, "corrections": {}, "clean": {}}
        # widths ---------------------------------------------------------------------------------------------
        for k, p in enumerate(PARAMS):
            mt = np.isfinite(R[sub, k])
            r = Rw[sub, k]
            l0 = np.where(mt, width_loss(np.full(len(sub), base[k]), np.nan_to_num(r)), 0)
            entry = {}
            models = {}
            if trees[p] is not None:
                models["trees"] = trees[p][0]["F"][sub]
            for (pre, st), (ch, pr) in nets.items():
                if p in ch["rec"]["widths"] and np.isfinite(pr["F"][sub, 0]).all():     # slim runs: stage stored?
                    models[f"{pre}|{st}"] = pr["F"][sub, ch["rec"]["widths"].index(p)]
            info = {}
            for mn, F in models.items():
                l1 = np.where(mt, width_loss(np.nan_to_num(F), np.nan_to_num(r)), 0)
                info[mn] = B.mean(l0 - l1, mt)
                entry[mn] = summary(info[mn])
            if "trees" in info:
                for mn in info:
                    if mn != "trees":
                        entry[mn + " minus trees"] = summary(info[mn] - info["trees"])
            # per class diagnostics (information within the class)
            for cn in ("prompt", "displaced"):
                mc = mt & cls[cn][sub]
                for mn, F in models.items():
                    l1 = np.where(mt, width_loss(np.nan_to_num(F), np.nan_to_num(r)), 0)
                    entry[f"{mn} [{cn}]"] = summary(B.mean(l0 - l1, mc))
            S["widths"][p] = entry
        # start ----------------------------------------------------------------------------------------------
        mh = has[sub]
        models = {}
        if tstart is not None:
            models["trees"] = tstart[0]["S"][sub]
        for (pre, st), (ch, pr) in nets.items():
            if "S" in pr and np.isfinite(pr["S"][sub, 0]).all():
                models[f"{pre}|{st}"] = pr["S"][sub]
        loss = {}
        for mn, Pm in models.items():
            Pc = np.clip(np.nan_to_num(Pm, nan=0.5), 1e-7, 1 - 1e-7)
            l = -(lab[sub] * np.log(Pc) + (1 - lab[sub]) * np.log(1 - Pc)).mean(1)
            loss[mn] = B.mean(np.where(mh, l, 0), mh)
            S["start"][mn] = summary(loss[mn])
        if "trees" in loss:
            for mn in loss:
                if mn != "trees":
                    S["start"][mn + " gain over trees"] = summary(loss["trees"] - loss[mn])
        # corrections ----------------------------------------------------------------------------------------
        for k, p in enumerate(PARAMS):
            mods = {}
            if tcorr[p] is not None:
                mods["trees"] = tcorr[p][0]["F"][sub]
            if tcorr_flat[p] is not None:
                mods["trees (flat |d0| weights)"] = tcorr_flat[p][0]["F"][sub]
            for (pre, st), (ch, pr) in nets.items():
                if p in ch["rec"]["corrections"] and np.isfinite(pr["CORR"][sub, 0]).all():
                    mods[f"{pre}|{st}"] = pr["CORR"][sub, ch["rec"]["corrections"].index(p)]
            if not mods:
                continue
            entry = {}
            r0 = R[sub, k]
            for cn, cm in cls.items():
                mc = cm[sub] & np.isfinite(r0)
                if mc.sum() < 40:
                    continue
                vals = {"fit": []}
                vals.update({mn: [] for mn in mods})
                for b in range(a.corr_boot + 1):
                    ii = B.idx(mc, b) if b else np.flatnonzero(mc)
                    vals["fit"].append(stats(r0[ii]))
                    for mn, cc in mods.items():
                        vals[mn].append(stats(r0[ii] + cc[ii]))
                e = {"n": int(mc.sum()), "fit": np.array(vals["fit"])[0].tolist()}
                for mn in mods:
                    A_ = np.array(vals[mn])
                    F_ = np.array(vals["fit"])
                    e[mn] = A_[0].tolist()
                    d = A_ - F_
                    e[mn + " minus fit"] = [[float(d[0, j]), float(np.std(d[1:, j]))] for j in range(3)]
                entry[cn] = e
            S["corrections"][p] = entry
        # clean ----------------------------------------------------------------------------------------------
        if cleans:
            allm = np.ones(len(sub), bool)
            cm_ = {}
            for nm, (sc, pr) in cleans.items():
                cm_[nm] = clean_metrics(sc[sub], None if pr is None else pr[sub], ylab[sub], B, allm)
                S["clean"][nm] = {k: summary(v) for k, v in cm_[nm].items()}
            ref = "hybrid_trkMVA1"
            for nm in cm_:
                if nm != ref:
                    S["clean"][nm + " minus hybrid_trkMVA1"] = {k: summary(cm_[nm][k] - cm_[ref][k]) for k in cm_[nm]
                                                                if k in cm_[ref]}
            S["clean"]["clean_fraction"] = float(ylab[sub].mean())
        res["samples"][sname] = S
        C.log("evaluated", sname, S["n_events"], "events", S["n_tracks"], "tracks")
    p = os.path.join(C.OUT, f"eval_{a.out}.json")
    json.dump(res, open(p, "w"), indent=1)
    C.log("wrote", p)


if __name__ == "__main__":
    main()
