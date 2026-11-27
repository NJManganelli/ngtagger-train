"""The track-MVA closure at core level: the C++ MVAs (test/brgblNanoClosure on the nano, on the C++ chain's tracks)
against the Python reference (mvaref.py on the port line's tracks), with the tolerances of CMSSW_PORT_PLAN.md 4d.
Pairs by (run, lumi, event, track index).
  python -B mvacmp.py [--cpp .../closure_core/ttbar_f05_cpp.root] [--json out.json]
"""
from __future__ import annotations

import argparse
import json

import numpy as np
import uproot

REF = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/ttbar_f05_mva.npz"
CPP = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_core/ttbar_f05_cpp.root"
PAR = ["d0", "z0", "rInv", "phi0", "tanL"]  # the C++ order of mva_logsig


def spread(x):
    x = x[np.isfinite(x)]
    a, b = np.quantile(x, [0.16, 0.84])
    return (b - a) / 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpp", default=CPP)
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    R = np.load(REF)
    C = uproot.open(a.cpp)["tracks"].arrays(library="np")
    kc = {k: i for i, k in enumerate(zip(C["run"].tolist(), C["lumi"].tolist(), C["event"].tolist(), C["track"].tolist()))}
    kr = list(zip(R["run"].tolist(), R["lumi"].tolist(), R["event"].tolist(), R["track"].tolist()))
    assert len(kc) == len(kr) and all(k in kc for k in kr), "the two sides hold different tracks"
    o = np.array([kc[k] for k in kr])
    st = lambda x: np.stack(x)[o] if x.dtype == object else x[o]           # noqa: E731
    res = {"tracks": len(kr)}
    res["window agreement"] = float((st(C["mva_window"]) == R["window"]).mean())
    six, corr = st(C["six_inputs"]).astype(np.float64), st(C["corr_inputs"]).astype(np.float64)

    def inputs(c, r, names):
        bad = {}
        for j, n in enumerate(names):
            d = np.abs(c[:, j] - r[:, j]) / np.maximum(np.abs(r[:, j]), 1e-6)
            q = float(np.quantile(d, 0.99))
            if q > 1e-3:
                bad[str(n)] = q
        return bad
    res["six inputs with a 99 % relative difference above 1e-3"] = inputs(six, R["x_six"].astype(np.float64), R["x_six_names"])
    res["correction inputs with a 99 % relative difference above 1e-3"] = inputs(corr, R["x_corr"], R["x_corr_names"])
    outs = {"clean": (st(C["mva_clean"]), R["clean_logit"])}
    for k, n in enumerate(R["logsig_names"]):
        outs[str(n)] = (st(C["mva_logsig"])[:, PAR.index(str(n)[len("logsig_"):])], R["logsig"][:, k])
    for k, n in enumerate(R["start_names"]):
        c = st(C["mva_start"])[:, k].astype(np.float64)
        outs[str(n)] = (np.where(c > -998, c, np.nan), R["start_logits"][:, k])
    d = R["corrected"] - R["fit"]
    for k, n in enumerate(R["corr_names"]):
        outs["correction " + str(n)] = (st(C["mva_corr"])[:, k], d[:, k])
    table = {}
    for n, (c, r) in outs.items():
        c = c.astype(np.float64)
        ok = np.isfinite(r) & np.isfinite(c)
        s = spread(r)
        f = np.abs(c - r)[ok] / s
        table[n] = {"spread": float(s), "within 1 % of the spread": float((f <= 0.01).mean()),
                    "99 %": float(np.quantile(f, 0.99)), "max": float(f.max()),
                    "1/50/99 % points, relative shift": [float(abs(np.quantile(c[ok], q) - np.quantile(r[ok], q)) / s)
                                                       for q in (0.01, 0.5, 0.99)],
                    "missing on one side": int((np.isfinite(r) != np.isfinite(c)).sum())}
    res["outputs: |C++ - Python| / spread"] = table
    print(json.dumps(res, indent=1))
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)


if __name__ == "__main__":
    main()
