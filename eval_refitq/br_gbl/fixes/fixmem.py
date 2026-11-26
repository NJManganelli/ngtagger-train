"""Coefficient memory of the fix-package lines against the per-SLR budget [E] (plan: FIX_PACKAGE.md, both addenda).
Reads each line's meta and set inventory (the sets its base fits and step 1 address in validation and test).
No data are recomputed.

  python -B fixmem.py --lines rebuild,bits0,fix12345,...  -> eval/memory.json and the tables (markdown) on stdout

Three counts of the final table's sets per line:
- addressed: the sets the base fits address in validation and test (the convention of SKIPS_IN_THE_FIT.md and
  OT_COVARIANCE_BITS.md, 4,984 today);
- complete, estimated: the incidence-based estimate over the 5 files (Chao2), where the line recorded it;
- every set: today's addressed sets x 2^bits (barrel-only patterns x 1 when the class is on disc patterns only), the
  coordinator's basis and the safe size of a table that must hold every key.
Placements:
- one copy per pair of pipelines (dual port), either whole in one SLR (the other pipeline reads the whole word across
  the SLR boundary) or split by width over the pair's two SLRs (each pipeline reads half the word across);
- one copy per SLR, local to the pipeline that reads it.
"""
import argparse
import json
import math
import os

import numpy as np

BASE = os.path.expanduser("~/smartpixels/scratch_local/br_gbl_fixes")
CHAIN, EVAL = os.path.join(BASE, "chain"), os.path.join(BASE, "eval")
K = 6                                    # the largest pattern the base fits address (surfaces), every line
REMOVAL = 104 + 200                      # (P_RR)^-1 and K_R (P_RR)^-1 of the 11 removal sets (18-bit numbers)
WORDS = math.ceil((10 * K + K * (2 * K + 1) + REMOVAL) * 18 / 72)          # 111 words of 72 bits per set
WORDS1 = math.ceil((10 * 2 + 2 * 5 + 56) * 18 / 72)                         # step 1: K1, P1, the check's 56 numbers
URAM_DEPTH, BRAM_DEPTH = 4096, 512
DEV = {  # per SLR (the coordinator's figures) and the residents per SLR
    "VP1802": {"uram": 637, "bram": 1235, "res_uram": (57, 74), "res_bram": (120, 623),
               "copies": {"one per pair": 2, "one per SLR": 4}, "device uram": 2548},
    "VU13P": {"uram": 320, "bram": 672, "res_uram": (18, 30), "res_bram": (40, 277),
              "copies": {"one per pair": 1, "one per SLR": "3-4"}, "device uram": 1280},
}


def inv(name, which="final"):
    return np.load(os.path.join(CHAIN, f"AAAA_none_rkmx_out_d3_n50c_{name}", f"inventory_{which}_valtest.npy"))


def meta(name):
    return json.load(open(os.path.join(CHAIN, f"AAAA_none_rkmx_out_d3_n50c_{name}", "meta_valtest.json")))


def uram(sets):
    return WORDS * math.ceil(sets / URAM_DEPTH)


def per_slr(u, d, share):
    """UltraRAM used in the worst SLR: `share` of a copy plus the residents."""
    lo, hi = math.ceil(u * share) + d["res_uram"][0], math.ceil(u * share) + d["res_uram"][1]
    return [lo, hi, round(lo / d["uram"] * 100), round(hi / d["uram"] * 100)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lines", required=True)
    ap.add_argument("--today", default="rebuild")
    a = ap.parse_args()
    I0, J0 = inv(a.today), inv(a.today, "step1")
    disc0 = int(((I0[:, 2] & 0xF0) > 0).sum())
    bar0 = len(I0) - disc0
    out = {"basis": {"words per set": WORDS, "bits per read": WORDS * 72, "step-1 words per set": WORDS1,
                     "today's sets (final, step 1)": [len(I0), len(J0)], "today's final sets with a disc / barrel only": [disc0, bar0]},
           "lines": {}}
    rows = []
    for nm in a.lines.split(","):
        m = meta(nm)
        cfg, b = m["config"], m["build"]
        bits = cfg["zbits"] or 0
        donly = bool(cfg.get("disc_only", False))
        n_addr = b["final (base fits) sets addressed"]
        n_chao = b.get("final (base fits) sets, estimate of the complete table (Chao2)")
        n_every = (2 ** bits) * disc0 + (bar0 if donly else (2 ** bits) * bar0)
        n1_addr = b["step-1 sets addressed"]
        disc1 = int(((J0[:, 2] & 0xF0) > 0).sum())
        n1_every = (2 ** bits) * disc1 + ((len(J0) - disc1) if donly else (2 ** bits) * (len(J0) - disc1))
        r = {"bits": bits, "class on disc patterns only": donly, "sparse rule": cfg.get("zrule", "model"),
             "copies among the addressed": b.get("final (base fits) sets addressed: copy", 0), "counts": {}}
        for basis, n, n1 in (("addressed", n_addr, n1_addr), ("complete, estimated", n_chao, None), ("every set", n_every, n1_every)):
            if n is None:
                continue
            u = uram(n)
            e = {"sets": n, "depth": math.ceil(n / URAM_DEPTH), "UltraRAM per copy": u}
            if n1 is not None:
                e["step-1 sets"] = n1
                e["step-1 block RAM36 per copy"] = WORDS1 * math.ceil(n1 / BRAM_DEPTH)
            for dv, d in DEV.items():
                e[dv] = {"one copy per SLR, or per pair whole in one SLR": per_slr(u, d, 1.0),
                         "per pair, split by width over its two SLRs": per_slr(u, d, 0.5),
                         "copies on the device": d["copies"],
                         "fits (whole copy / split)": [per_slr(u, d, 1.0)[1] <= d["uram"], per_slr(u, d, 0.5)[1] <= d["uram"]]}
                if n1 is not None:
                    e[dv]["spare block RAM36 after preprocessing and step 1"] = [d["bram"] - d["res_bram"][1] - e["step-1 block RAM36 per copy"],
                                                                                d["bram"] - d["res_bram"][0] - e["step-1 block RAM36 per copy"]]
            r["counts"][basis] = e
            rows.append((nm, bits, donly, r["sparse rule"], basis, e))
        out["lines"][nm] = r
    json.dump(out, open(os.path.join(EVAL, "memory.json"), "w"), indent=1)
    print(f"words per set {WORDS} ({WORDS * 72} bits per read); step 1 {WORDS1} words; today {len(I0)} sets ({disc0} with a disc)")
    print("| line | z0 bits | class on | count | sets | UltraRAM per copy (depth) | VP1802 worst SLR, whole copy | VP1802, split over 2 SLRs | VU13P worst SLR, whole copy | VU13P, split over 2 SLRs |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    for nm, bits, donly, rule, basis, e in rows:
        f = lambda x: f"{x[0]}-{x[1]} ({x[2]}-{x[3]} %)"   # noqa: E731
        print(f"| {nm} | {bits} | {'disc patterns' if donly else 'all'} | {basis} | {e['sets']:,} | {e['UltraRAM per copy']} ({e['depth']}) | "
              f"{f(e['VP1802']['one copy per SLR, or per pair whole in one SLR'])} | {f(e['VP1802']['per pair, split by width over its two SLRs'])} | "
              f"{f(e['VU13P']['one copy per SLR, or per pair whole in one SLR'])} | {f(e['VU13P']['per pair, split by width over its two SLRs'])} |")


if __name__ == "__main__":
    main()
