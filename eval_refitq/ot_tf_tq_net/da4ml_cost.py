"""da4ml (measured): adders if every multiplication of one 8-bit network went to LUTs (constant-matrix multiplication).

  python -B da4ml_cost.py <network prefix> [--layers trunk0,trunk1,...] -> out/da4ml_<prefix>.json

The deployed trial of the prefix (evaluate.choose, stage qat8) is read; cost.da4ml_cost solves each layer with its
exact fixed-point weights and input grids; cost = adder bits (about LUTs), depth = adder levels. Single-threaded numba
(the threaded solver passed the 1.4 GB lane limit).
"""
from __future__ import annotations

import os

os.environ["NUMBA_NUM_THREADS"] = "1"

import argparse  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cost as CO  # noqa: E402
import evaluate as E  # noqa: E402
import tqcommon as C  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix")
    ap.add_argument("--layers", default="")
    a = ap.parse_args()
    ch = E.choose(a.prefix, "qat8")
    exp = json.load(open(os.path.join(ch["run"], "export_qat8.json")))
    if a.layers:
        keep = a.layers.split(",")
        exp["layers"] = {k: v for k, v in exp["layers"].items() if k in keep}
    res = CO.da4ml_cost(exp)
    res["run"] = os.path.basename(ch["run"])
    json.dump(res, open(os.path.join(C.OUT, f"da4ml_{a.prefix}{'_' + a.layers.replace(',', '_') if a.layers else ''}.json"), "w"), indent=1)
    C.log(json.dumps(res))


if __name__ == "__main__":
    main()
