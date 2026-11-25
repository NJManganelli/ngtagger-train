"""The track MVAs_BRGBL recipe as one command per scenario (BRGBL_MVA_PLAN.md, section 8).

  python brgbl_mva.py all --detector AAAA --angles alpha_beta --quant none [--sizes 1500,3000,6000] [--seeds 1,2,3,4,5]
                          [--ranker rkmx_out_d3_n50c] [--no-separate] [--dry-print]
Stages, each one guarded job (coop_guard.sh: this study's guard, < 1.4 GB, 3 threads, the heavy lane respected), each
skipped when its output exists:
  chain    brgbl_chain.py   tracks_BRGBL: the recommended selection on the 13 role files (detector, quantization scenario)
  inputs   brgbl_inputs.py  the common list_BRGBL (all four angle variants), targets, start-radius arrays
  trees    brgbl_trees.py   six-head trees_BRGBL (clean trees + width teachers) and the start-radius forest_BRGBL
  nets     brgbl_net.py     network_BRGBL (11 outputs), per size and seed
  separate reg_train.py     the separate correction network on the same tracks (16 x 16 with angles, 32 x 16 without)
  eval     brgbl_eval.py    comparisons, the declared pick, the in-sample check, the output-word check
The detector and quantization scenarios select the chain's inputs (today the BR-GBL chain exists for AAAA at full
float only: brgbl_chain.py refuses anything else until the chain is rebuilt for it); the angle scenario selects the input
variant (none, alpha, beta, alpha_beta).
"""
from __future__ import annotations

import argparse
import os
import subprocess

import brgbl_inputs as BI

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd, env=None, dry=False):
    print(" ".join(cmd), flush=True)
    if not dry:
        subprocess.run(["bash", os.path.join(HERE, "coop_guard.sh")] + cmd, check=True, cwd=HERE, env=env)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["all", "chain", "inputs", "trees", "nets", "separate", "eval"])
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--angles", default="alpha_beta", choices=["none", "alpha", "beta", "alpha_beta"])
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--sizes", default="1500,3000,6000")
    ap.add_argument("--seeds", default="1,2,3,4,5")
    ap.add_argument("--no-separate", action="store_true")
    ap.add_argument("--dry-print", action="store_true", help="print the commands only")
    a = ap.parse_args()
    sc = ["--detector", a.detector, "--quant", a.quant, "--ranker", a.ranker]
    st = (lambda s: a.stage in ("all", s))                                                    # noqa: E731
    cdir = BI.chain_dir(a.detector, a.quant, a.ranker)
    if st("chain") and not os.path.exists(os.path.join(cdir, "meta_all.json")):
        run(["brgbl_chain.py"] + sc, dry=a.dry_print)
    if st("inputs") and not os.path.exists(BI.cache_path(a.detector, a.quant, a.ranker)):
        run(["brgbl_inputs.py"] + sc, dry=a.dry_print)
    if st("trees"):
        for what in ("six", "start"):
            run(["brgbl_trees.py", "--what", what, "--variant", a.angles] + sc, dry=a.dry_print)
    if st("nets"):
        for seed in a.seeds.split(","):
            for size in a.sizes.split(","):
                run(["brgbl_net.py", "--size", size, "--seed", seed, "--variant", a.angles] + sc, dry=a.dry_print)
    if st("separate") and not a.no_separate:
        env = dict(os.environ, REG_CHAIN_DIR=cdir, REG_MODELS=os.path.join(BI.OUTB, "models_sep"),
                   REG_NAME_SUFFIX="_inner3x3_d3_BRGBL" if (a.detector, a.quant) == ("AAAA", "none") else f"_inner3x3_d3_{a.detector}_{a.quant}_BRGBL")
        for seed in a.seeds.split(","):
            run(["reg_train.py", "--mode", "sep", "--hidden", "16,16", "--huber", "1", "--seed", seed], env=env, dry=a.dry_print)
            run(["reg_train.py", "--mode", "sep", "--hidden", "32,16", "--angles", "0", "--huber", "1", "--seed", seed], env=env, dry=a.dry_print)
    if st("eval"):
        run(["brgbl_eval.py", "--variant", a.angles] + sc, dry=a.dry_print)


if __name__ == "__main__":
    main()
