"""Physics check of the emulated broken-line fit (top choice): core widths against the float fit, paired errors.

  python -B guard.py -- python -B fit_physics.py --ranker rkmx_out_d4_n50c   -> OUT/fit_top_<ranker>/physics.json

Read only: the direct-regression study's evaluation code (fitc.load_role, fitc.evaluate; DRB_SPLIT=mixed), test files
TTbar 9, 10 and H->tautau 5 (truth for evaluation only). Estimates: OT track + correction, float (the dump) and the C++
output codes (both residual-format variants).
"""
from __future__ import annotations

import argparse
import json
import os
import sys

os.environ["DRB_SPLIT"] = "mixed"
sys.path.insert(0, "/Users/nmangane/smartpixels/scratch_local/direct_regression_bdt")
import numpy as np  # noqa: E402

import drb  # noqa: E402
import fitc  # noqa: E402
from fu3 import DI, HF, PR  # noqa: E402
from fu4 import cat  # noqa: E402

import fit_fixed as FF  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ranker", default="rkmx_out_d4_n50c")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx"
    D = cat(fitc.load_role(drb.SPLIT["test"], []), fitc.load_role(drb.SPLIT["test_htt"], []))
    Z = np.load(FF.OUT / f"fit_dump_{a.ranker}_top.npz")
    assert np.array_equal(Z["ot"], D["ot"]), "track order differs"
    est = {"seedlessRefit": D["refit"][:, :5].copy(), "float fit": D["ot"] + Z["d"]}
    pairs = []
    for tag in ("", "_discv15"):
        d = FF.OUT / f"fit_top_{a.ranker}{tag}"
        ix = np.load(d / "track_index.npy")
        c = np.fromfile(d / "cpp_d_codes.i64", np.int64).reshape(-1, FF.NP) * np.exp2(-FF.FOUT)[None, :]
        dd = np.zeros_like(Z["d"])
        dd[ix] = c
        nm = "C++ fit" + (", disc r residuals at 15 fractional bits" if tag else "")
        est[nm] = D["ot"] + dd
        pairs.append((nm, "float fit"))
    res = fitc.evaluate(D, est, 200, pairs=pairs)
    out = {}
    for n in est:
        row = {}
        for lab, par, cl in (("b/c d0", "d0", HF), ("prompt z0", "z0", PR), ("displaced d0", "d0", DI)):
            x = res[par][n][cl]
            row[lab] = {"core": x["core"], "core_err": x["core_err"]}
            if "core_minus_vs" in x:
                row[lab].update({"minus_float": x["core_minus_vs"], "minus_float_err": x["core_minus_vs_err"]})
        out[n] = row
        print(n, json.dumps(row))
    json.dump(out, open(FF.OUT / f"fit_top_{a.ranker}" / "physics.json", "w"), indent=1)


if __name__ == "__main__":
    main()
