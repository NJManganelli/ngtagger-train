"""_OTBRGBL evaluation (PLAN_OTBRGBL sections 3, 5): per chain (prompt / displaced) and sample, every model mapped onto
the shared layout's track order, so separate (i) and shared (ii) layouts are compared on the same tracks with the same
event resamples.

  TQ_OUT=out_OTBRGBL python -B evaluate_otb.py --nets "<layout>:<prefix>" ... [--stages qat8] [--out NAME]
      layout: prompt | displaced | shared; prefix without _<layout>_OTBRGBL_seedN, e.g. net_low_s1500_dist0.5
  -> out_OTBRGBL/evalotb_<NAME>.json

Widths: information (nats per track) against a common constant (the fit's residual at the training spread), so that
models whose d0 width is around their own d0 estimate (fit + output) are compared on the same footing (the
difference is the difference of their Gaussian log-likelihoods of the truth). Trees: width_<p> around the fit, and
for d0 also widthc_d0 around the d0 correction forest's estimate. Start radius: log-loss per (track, threshold).
Corrections: core / 95 % / RMS of (fit + output − truth) per class, against the fit alone. Clean: trees only.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluate as E  # noqa: E402
import tqcommon as C  # noqa: E402

PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
CHAINS = {0: "prompt", 1: "displaced"}
SAMPLES = {"val": (1,), "test": (2,), "test_htt": (3,)}


def load(layout):
    z = np.load(os.path.join(C.OUT, f"features_{layout}_OTBRGBL.npz"))
    return {k: z[k] for k in z.files if k not in ("X", "names")}        # the inputs are not needed here (memory)


def offset_of(layout, n_prompt):
    return 0 if layout in ("prompt", "shared") else n_prompt


def tree(layout, head):
    p = os.path.join(C.OUT, "trees", f"{head}_{layout}_OTBRGBL", "pred.npz")
    if not os.path.exists(p):
        return None
    z = np.load(p)
    return {k: z[k] for k in z.files}


def place(n, off, A):
    out = np.full((n,) + A.shape[1:], np.nan, np.float32)         # float32: memory
    out[off:off + len(A)] = A
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--nets", nargs="*", default=[])
    ap.add_argument("--stages", default="float,qat8,qat6")
    ap.add_argument("--out", default="main")
    ap.add_argument("--corr-boot", type=int, default=200)
    a = ap.parse_args()
    Z = load("shared")
    n = len(Z["role"])
    n_prompt = int((Z["chain"] == 0).sum())
    assert np.all(Z["chain"][:n_prompt] == 0) and np.all(Z["chain"][n_prompt:] == 1)
    role, chain = Z["role"], Z["chain"]
    tr = role == 0
    R = Z["R"]
    caps = np.nanpercentile(np.abs(R[tr]), 99.5, axis=0)
    Rw = np.clip(R, -caps, caps)
    base = np.log(np.nanstd(np.where(tr[:, None], Rw, np.nan), axis=0))
    thr = Z["thresholds"]
    rp = Z["r_prod"]
    has = np.isfinite(rp)
    lab = (np.nan_to_num(rp, nan=-1)[:, None] > thr[None, :]).astype(float)
    cls = {"prompt": Z["cls_reg"][:, 0], "b/c daughters": Z["cls_reg"][:, 1], "displaced": Z["cls_reg"][:, 2],
           "all matched": Z["matched"]}
    # ---- models: trees per layout, networks per layout/prefix/stage, all in the shared order
    W, ST, CO, CL = {}, {}, {}, {}
    for layout in ("prompt", "displaced", "shared"):
        off = offset_of(layout, n_prompt)
        for p in PARAMS:
            t = tree(layout, f"width_{p}_d3_n100")
            if t is not None:
                W.setdefault(p, {})[f"trees[{layout}]"] = (place(n, off, t["F"]), None)
            t = tree(layout, f"corr_{p}_d3_n100")
            if t is not None:
                CO.setdefault(p, {})[f"trees[{layout}]"] = place(n, off, t["F"])
            t = tree(layout, f"corr_{p}_d3_n100_flat")
            if t is not None:
                CO.setdefault(p, {})[f"trees flat[{layout}]"] = place(n, off, t["F"])
        t = tree(layout, "widthc_d0_d3_n100")
        if t is not None and "trees[" + layout + "]" in CO.get("d0", {}):
            W.setdefault("d0", {})[f"trees, around their d0 estimate[{layout}]"] = (place(n, off, t["F"]), CO["d0"][f"trees[{layout}]"])
        # deviation 7(a): the forests with the prompt chain's d0 unit 500 um
        for nm, key in (("corr_d0_d3_n100_s500", "trees s500"), ("corr_d0_d3_n100_flat_s500", "trees flat s500")):
            t = tree(layout, nm)
            if t is not None:
                CO.setdefault("d0", {})[f"{key}[{layout}]"] = place(n, off, t["F"])
        t = tree(layout, "widthc_d0_d3_n100_s500")
        if t is not None and f"trees s500[{layout}]" in CO.get("d0", {}):
            W.setdefault("d0", {})[f"trees s500, around their d0 estimate[{layout}]"] = (place(n, off, t["F"]), CO["d0"][f"trees s500[{layout}]"])
        t = tree(layout, "start_d4_n150")
        if t is not None:
            ST[f"trees[{layout}]"] = place(n, off, t["S"])
        for nm in ("clean_d3_n100", "clean_d4_n100", "clean_d3_n100_hw7"):
            t = tree(layout, nm)
            if t is not None:
                CL[f"{nm}[{layout}]"] = place(n, off, t["F"])
    nets = {}
    for spec in a.nets:
        layout, pre = spec.split(":")
        off = offset_of(layout, n_prompt)
        for st in a.stages.split(","):
            ch = E.choose(f"{pre}_{layout}_OTBRGBL", st)
            if ch is None:
                continue
            nn = int((Z["chain"] == (1 if layout == "displaced" else 0)).sum()) if layout != "shared" else n
            pr = E.net_preds(ch, st, nn)
            key = f"{pre}[{layout}]|{st}"
            rec = ch["rec"]
            nets[key] = {"run": os.path.basename(ch["run"]), "n_trials": ch["n"], "failed": ch["failed"],
                         "outlying": ch["outlying"], "vals": ch["vals"], "mults": rec["mults"], "widths": rec["widths"],
                         "corrections": rec["corrections"], "layout": layout, "stage": st}
            corr = None
            if "CORR" in pr:
                for k, p in enumerate(rec["corrections"]):
                    CO.setdefault(p, {})[key] = place(n, off, pr["CORR"][:, k])
                if "d0" in rec["corrections"]:
                    corr = place(n, off, pr["CORR"][:, rec["corrections"].index("d0")])
            if "F" in pr:
                for k, p in enumerate(rec["widths"]):
                    around = corr if (p == "d0" and corr is not None) else None
                    W.setdefault(p, {})[key] = (place(n, off, pr["F"][:, k]), around)
            if "S" in pr:
                ST[key] = place(n, off, pr["S"])
    res = {"nets": nets, "chains": {}}
    for ci, cn in CHAINS.items():
        res["chains"][cn] = {}
        for sname, rc in SAMPLES.items():
            m_s = np.isin(role, rc) & (chain == ci)
            sub = np.flatnonzero(m_s)
            B = E.Boot(Z["evkey"][m_s])
            S = {"n_events": int(len(B.uev)), "n_tracks": int(m_s.sum()), "widths": {}, "start": {}, "corrections": {},
                 "clean": {}}
            # widths ---------------------------------------------------------------------------------------------
            for k, p in enumerate(PARAMS):
                mt = np.isfinite(R[sub, k])
                r0 = np.nan_to_num(Rw[sub, k])
                l0 = np.where(mt, E.width_loss(np.full(len(sub), base[k]), r0), 0)
                info = {}
                for mn, (F, around) in W.get(p, {}).items():
                    Fs = F[sub]
                    if not np.isfinite(Fs).all():
                        continue
                    r = r0 if around is None else np.clip(np.nan_to_num(R[sub, k]) + around[sub], -caps[k], caps[k])
                    l1 = np.where(mt, E.width_loss(Fs, r), 0)
                    info[mn] = B.mean(l0 - l1, mt)
                    # calibration: the pull (residual / sigma_hat) core and 95 % half-width on matched tracks
                    pull = (r / np.exp(Fs))[mt]
                    q = np.quantile(pull, [0.025, 0.16, 0.84, 0.975]) if len(pull) > 40 else [np.nan] * 4
                    S["widths"].setdefault(p, {})[mn] = E.summary(info[mn]) + [float((q[2] - q[1]) / 2), float((q[3] - q[0]) / 2)]
                for mn in info:                    # layout (ii) shared minus layout (i) separate, same prefix and stage
                    if "|" in mn and nets[mn]["layout"] == "shared":
                        sep = mn.replace("[shared]", f"[{cn}]")
                        if sep in info:
                            S["widths"][p][mn + " minus " + sep] = E.summary(info[mn] - info[sep])
                for mn in info:
                    if "|" not in mn:
                        continue
                    lay = nets[mn]["layout"]
                    # the reference: the trees of the same layout (around their estimate when the network's is)
                    refs = [r_ for r_ in info if r_.startswith("trees") and r_.endswith(f"[{lay}]")]
                    ref = [r_ for r_ in refs if ("around" in r_) == (W[p][mn][1] is not None)]
                    if W[p][mn][1] is not None:    # around an estimate: the forests with the same d0 unit
                        ref = [r_ for r_ in ref if ("s500" in r_) == ("_cs" in mn)] or ref
                    if ref:
                        S["widths"][p][mn + " minus " + ref[0]] = E.summary(info[mn] - info[ref[0]])
            # start ----------------------------------------------------------------------------------------------
            mh = has[sub]
            loss = {}
            for mn, Pm in ST.items():
                Ps = Pm[sub]
                if not np.isfinite(Ps).all():
                    continue
                Pc = np.clip(Ps, 1e-7, 1 - 1e-7)
                l = -(lab[sub] * np.log(Pc) + (1 - lab[sub]) * np.log(1 - Pc)).mean(1)
                loss[mn] = B.mean(np.where(mh, l, 0), mh)
                S["start"][mn] = E.summary(loss[mn])
            for mn in list(loss):
                if "|" in mn:
                    ref = f"trees[{nets[mn]['layout']}]"
                    if ref in loss:
                        S["start"][mn + " gain over " + ref] = E.summary(loss[ref] - loss[mn])
                    if nets[mn]["layout"] == "shared":
                        sep = mn.replace("[shared]", f"[{cn}]")
                        if sep in loss:
                            S["start"][mn + " gain over " + sep] = E.summary(loss[sep] - loss[mn])
            # corrections ----------------------------------------------------------------------------------------
            for k, p in enumerate(PARAMS):
                mods = {mn: v[sub] for mn, v in CO.get(p, {}).items() if np.isfinite(v[sub]).all()}
                if not mods:
                    continue
                entry = {}
                r0 = R[sub, k]
                for cname, cm in cls.items():
                    mc = cm[sub] & np.isfinite(r0)
                    if mc.sum() < 40:
                        continue
                    vals = {"fit": []}
                    vals.update({mn: [] for mn in mods})
                    for b in range(a.corr_boot + 1):
                        ii = B.idx(mc, b) if b else np.flatnonzero(mc)
                        vals["fit"].append(E.stats(r0[ii]))
                        for mn, cc in mods.items():
                            vals[mn].append(E.stats(r0[ii] + cc[ii]))
                    e = {"n": int(mc.sum()), "fit": np.array(vals["fit"])[0].tolist()}
                    for mn in mods:
                        A_, F_ = np.array(vals[mn]), np.array(vals["fit"])
                        e[mn] = A_[0].tolist()
                        d = A_ - F_
                        e[mn + " minus fit"] = [[float(d[0, j]), float(np.std(d[1:, j]))] for j in range(3)]
                        sep = mn.replace("[shared]", f"[{cn}]")
                        if "[shared]" in mn and sep in mods:
                            d2 = A_ - np.array(vals[sep])
                            e[mn + " minus " + sep] = [[float(d2[0, j]), float(np.std(d2[1:, j]))] for j in range(3)]
                    entry[cname] = e
                S["corrections"][p] = entry
            # clean (trees) --------------------------------------------------------------------------------------
            y = Z["y"][sub].astype(float)
            for mn, F in CL.items():
                Fs = F[sub]
                if not np.isfinite(Fs).all():
                    continue
                cm_ = E.clean_metrics(Fs, 1 / (1 + np.exp(-Fs)), y, B, np.ones(len(sub), bool))
                S["clean"][mn] = {k: E.summary(v) for k, v in cm_.items()}
            S["clean"]["clean_fraction"] = float(y.mean())
            res["chains"][cn][sname] = S
            C.log("evaluated", cn, sname, S["n_events"], "events", S["n_tracks"], "tracks")
    p = os.path.join(C.OUT, f"evalotb_{a.out}.json")
    json.dump(res, open(p, "w"), indent=1)
    C.log("wrote", p)


if __name__ == "__main__":
    main()
