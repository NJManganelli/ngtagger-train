"""Follow-up 2, addition: fixed broken-line coefficient tables that also know which ladder radius group the barrel
clusters sit on (one bit per barrel layer: inner or outer ladders), since the per-track coefficients differ from the
per-bin ones through the cluster radii.   python -B fu2c.py [--short]
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

import drb
import fitc
import fu2
from build_table import disk_guard
from fu2b import PT4, Table, options

SPLIT_R = np.array([3.1, 6.25, 10.6, 14.75])


class LadderTable(Table):
    def add(self, ids, S, K, Pinv):
        for code in np.unique(ids[:, 5]):
            k = ids[:, 5] == code
            self._code = int(code)
            super().add(ids[k], S, K[k], Pinv[k])

    def __call__(self, ids, pat, S, K, Pinv):
        K, Pinv = K.copy(), Pinv.copy()
        for code in np.unique(ids[:, 5]):
            k = ids[:, 5] == code
            self._code = int(code)
            K[k], Pinv[k] = super().__call__(ids[k], pat, S, K[k], Pinv[k])
        return K, Pinv

    def keys(self, ids):
        eb, pb, sg = super().keys(ids)
        return eb + 100 * self._code, pb, sg


# Disc group bits (DRB_DISC_BITS=1): each disc has four sub-planes in |z|; two bits per disc say which one the
# cluster sits on, the disc analogue of the barrel ladder bit.
DISC_BITS = os.environ.get("DRB_DISC_BITS") == "1"
ZSPLIT = np.array([[24.65, 25.25, 25.85], [31.65, 32.25, 32.85], [40.52, 41.17, 41.82], [51.92, 52.57, 53.22]])
ZPLANE = np.array([[24.4, 25.0, 25.6, 26.2], [31.4, 32.0, 32.6, 33.2], [40.32, 40.82, 41.62, 42.12], [51.72, 52.22, 53.02, 53.52]])


def with_code(D, R, Z=None):
    E = dict(D)
    code = ((np.nan_to_num(R[:, :4], nan=0.0) > SPLIT_R) * (1 << np.arange(4))).sum(1)
    if DISC_BITS and Z is not None:
        for j in range(4):
            g = np.searchsorted(ZSPLIT[j], np.abs(np.nan_to_num(Z[:, 4 + j], nan=0.0)))
            code = code + (g << (4 + 2 * j))
    E["ids"] = np.column_stack([D["ids"][:, :5], code])
    return E


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--short", action="store_true")
    a = ap.parse_args()
    disk_guard()
    tr = fu2.load(drb.SPLIT["train"][:1] if a.short else drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    F = fitc.LinFit().fit(tr)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    TL = LadderTable(PT4)
    mt = tr["truth"][:, 0] > 0
    trm = {k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
    trm = with_code(trm, trm["truth|R"])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=TL.add)
    nsets = sum(1 for k, v in TL.sum.items() if k[1] >= 0 and v[0] >= 20)
    del tr, trm
    out = {"sets": nsets}
    for r in (("rk_out_d4_n50c",) if a.short else ("rk_out_d3_n20c", "rk_out_d4_n50c")):
        D = fu2.load(drb.SPLIT["test"], [r])
        Zc = np.load(os.path.join(drb.OUT, "eval", f"partb_choice_{r}_slots8-4-8-4.npz"))
        for k in "UVRO":
            D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
        D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
        gl = lambda U, V, R, Z: M.estimate(with_code(D, R), U, V, R, Z, table=TL)                # noqa: E731
        reg = lambda U, V, R, Z: (lambda o: (o[1], o[2], o[3]))(F.predict(D, U, V, R))          # noqa: E731
        est = {"OT track": D["ot"].copy(), "seedlessRefit": D["refit"][:, :5].copy()}
        tU = [D[f"truth|{k}"] for k in "UVRZ"]
        TL.used = TL.missed = 0
        est["TRUTH-ONLY: regression-fitted (Part C ceiling)"] = D["ot"] + reg(*tU)[0]
        est["TRUTH-ONLY: broken-line, fixed coefficients with ladder groups"] = D["ot"] + gl(*tU)[0]
        fb_truth = TL.missed / max(TL.used + TL.missed, 1)
        TL.used = TL.missed = 0
        est["top choice: regression-fitted (Part B, N = 1)"] = D["ot"] + options(reg, D, "B", 1, 0)[0]
        est["top choice: broken-line, fixed coefficients with ladder groups"] = D["ot"] + options(gl, D, "B", 1, 0)[0]
        fb_top = TL.missed / max(TL.used + TL.missed, 1)
        pairs = [("TRUTH-ONLY: broken-line, fixed coefficients with ladder groups", "TRUTH-ONLY: regression-fitted (Part C ceiling)"),
                 ("top choice: broken-line, fixed coefficients with ladder groups", "top choice: regression-fitted (Part B, N = 1)")]
        res = fitc.evaluate(D, est, 3 if a.short else 200, pairs=pairs)
        out[r] = {"results": res, "fallback_share_truth": fb_truth, "fallback_share_top_choice": fb_top}
        hf, pr, dk = "b/c-hadron daughters", "prompt (production radius <= 1 mm)", "displaced (production radius > 1 mm)"
        print("#####", r, "sets", nsets, "fallback to per-track coefficients: truth", round(fb_truth, 3), "top choice", round(fb_top, 3))
        for n in est:
            d, z = res["d0"][n], res["z0"][n]
            x = d[hf]
            vs = (f" | d0 {x['core_minus_vs']:+.1f}±{x['core_minus_vs_err']:.1f} z0 {z[pr]['core_minus_vs']:+.1f}±"
                  f"{z[pr]['core_minus_vs_err']:.1f} displ {d[dk]['core_minus_vs']:+.0f}±{d[dk]['core_minus_vs_err']:.0f}") if "vs" in x else ""
            print(f"{n:68s} {x['core']:5.1f}±{x['core_err']:3.1f} ({x['w95']:4.0f}) displ {d[dk]['core']:4.0f}±{d[dk]['core_err']:2.0f} "
                  f"z0 {z[pr]['core']:5.1f}±{z[pr]['core_err']:3.1f} ({z[pr]['w95']:4.0f}){vs}")
    json.dump(out, open(os.path.join(drb.OUT, "eval", "fu2c_results_dry.json" if a.short else "fu2c_results.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
