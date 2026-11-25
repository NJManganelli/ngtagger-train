"""Board-budget step, item 3: the ranker size scan. Collects, for every mixed-chain ranker that has a config-0
estimate (eval/fu5_est_<ranker>_0.npz: regression-fitted step 1, slots 8/4/8/4, ladder-bit final fit), the three
headline widths on the test samples (top choice and inner 3 x 3 at price 100), paired against the 4 x 50 ranker,
the IL1 own-cluster rates, and the forests' node counts and LUTs.     DRB_SPLIT=mixed python -B fu6.py
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np

import drb
import fitc
from build_table import disk_guard
from fu3 import DI, HF, PR
from fu4 import cat

REF = "rkmx_out_d4_n50c"
OUTER = {"IL3": 8, "IL4": 4, "ID3": 8, "ID4": 4}
INNER = {"IL1": 8, "IL2": 4, "ID1": 8, "ID2": 4}


def main():
    assert drb.PREFIX == "rkmx"
    disk_guard()
    rk = sorted(os.path.basename(p)[len("fu5_est_"):-len("_0.npz")] for p in glob.glob(os.path.join(drb.OUT, "eval", "fu5_est_rkmx_out_*_0.npz")))
    D = {"TTbar": fitc.load_role(drb.SPLIT["test"], []), "H->tautau": fitc.load_role(drb.SPLIT["test_htt"], [])}
    D["combined"] = cat(D["TTbar"], D["H->tautau"])
    n1 = len(D["TTbar"]["ot"])
    part = {"TTbar": slice(0, n1), "H->tautau": slice(n1, None), "combined": slice(None)}
    out = {}
    for s_, sl in part.items():
        est = {"seedlessRefit": D[s_]["refit"][:, :5].copy()}
        pairs = []
        for r in rk:
            Z = np.load(os.path.join(drb.OUT, "eval", f"fu5_est_{r}_0.npz"))
            for vn, key in (("top choice", "top"), ("3 x 3, price 100", "p100")):
                est[f"{r}: {vn}"] = Z[key][sl]
                if r != REF:
                    pairs.append((f"{r}: {vn}", f"{REF}: {vn}"))
        out[s_] = fitc.evaluate(D[s_], est, 200, pairs=pairs)
    size = {}
    for r in rk:
        base = r[:-1]
        g = json.load(open(os.path.join(drb.OUT, "logs", base + ".json")))["surfaces"]
        P = json.load(open(os.path.join(drb.OUT, "eval", f"partb_results_{r}_slots8-4-8-4.json")))
        I = json.load(open(os.path.join(drb.OUT, "eval", f"fu5_info_{r}_0.json")))
        d, t = int(r.split("_d")[1].split("_")[0]), int(r.split("_n")[1].rstrip("c"))
        ns = [(g[k]["split_nodes"], n) for k, n in OUTER.items()] + [(P["ranker"]["surfaces"][k]["split_nodes"], n) for k, n in INNER.items()]
        nodes = sum(a * b for a, b in ns)
        size[r] = {"depth": d, "trees": t, "nodes_per_pipeline": nodes, "luts_high_per_pipeline": 12 * nodes,
                   "luts_low_per_pipeline": float(sum((1.5 * a + 20 * t) * b for a, b in ns)),
                   "share_of_full_tree": float(np.mean([a for a, _ in ns]) / (t * (2 ** d - 1))),
                   "IL1_top1_TTbar": P["rates"]["IL1|all"]["top1"], "IL1_own_in_slots_TTbar": P["rates"]["IL1|all"]["own_in_step2_slots"],
                   "IL1_own_kept_3x3_TTbar": I["TTbar|inner 3 x 3, price 100"]["own_kept_IL1"]}
    json.dump({"results": out, "size": size}, open(os.path.join(drb.OUT, "eval", "fu6_rankscan.json"), "w"), indent=1)
    for r in sorted(rk, key=lambda x: size[x]["luts_high_per_pipeline"]):
        z = size[r]
        line = f"{r:20s} LUTs/pipeline {z['luts_high_per_pipeline'] / 1e3:6.0f}k (low {z['luts_low_per_pipeline'] / 1e3:5.0f}k) full {z['share_of_full_tree']:.2f} IL1 top1 {z['IL1_top1_TTbar']:.3f}"
        for s_ in ("TTbar", "H->tautau"):
            for vn in ("top choice", "3 x 3, price 100"):
                R = out[s_]
                n = f"{r}: {vn}"
                x, zz, dd = R["d0"][n][HF], R["z0"][n][PR], R["d0"][n][DI]
                vs = f" [{zz.get('core_minus_vs', 0):+.1f}±{zz.get('core_minus_vs_err', 0):.1f}]" if "vs" in zz else ""
                line += f" | {s_[:2]} {vn[:3]}: {x['core']:4.1f} {zz['core']:5.1f}{vs} {dd['core']:4.0f} pd0 {R['d0'][n][PR]['core']:4.1f}"
        print(line)


if __name__ == "__main__":
    main()
