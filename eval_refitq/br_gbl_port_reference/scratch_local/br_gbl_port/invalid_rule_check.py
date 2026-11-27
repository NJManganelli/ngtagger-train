"""The port line with the invalid-set rule (fixchain LINES["port"] avoid_invalid) against its stored outputs: stages 3-8
re-run per file, every output array compared. python -B invalid_rule_check.py [--files ttbar:5,...]"""
from __future__ import annotations

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/br_gbl_port"))
import export_cmssw as EX         # noqa: E402

import numpy as np                # noqa: E402

FX, partb = EX.FX, EX.partb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", default="ttbar:5")
    a = ap.parse_args()
    FX.guard_disk()
    cfg, S = EX.load_line()
    assert cfg.get("avoid_invalid"), cfg
    M, T, T1 = S["T"].M, S["T"], S["T1"]
    imodels = FX.inner_models()
    partb.SUF = "_g"
    W = json.load(open(EX.NARROWED))
    res = {}
    for x in a.files.split(","):
        s, f = x.split(":")
        f = int(f)
        assert not FX.BC.forbidden(s, f)
        out, _, _ = FX.run_file(s, f, cfg, M, T, T1, imodels, W)
        ref = np.load(os.path.join(EX.LINE_DIR, f"{FX.tagf(s, f)}.npz"))
        diff = [k for k in ref.files if not np.array_equal(out[k], ref[k], equal_nan=True)]
        res[x] = {"tracks": int(len(out["ids"])), "invalid avoided": int(out["invalid_avoided"].sum()),
                  "arrays differing from the stored output": diff}
        print(x, json.dumps(res[x]), flush=True)
    print(json.dumps(res))


if __name__ == "__main__":
    main()
