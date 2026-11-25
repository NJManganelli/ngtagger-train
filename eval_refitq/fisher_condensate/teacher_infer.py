"""Distillation targets: the fold-k fit-free network (the "teacher", trained on the events outside fold k) applied to
every track, so that the fold-k student can learn from the teacher on the teacher's own training events and is tested
on fold k, which neither has seen.

  python teacher_infer.py --scenario AAAA [--folds 0 1 2 3]   ->  BIG/teacher/fc_<scenario>_f<k>.npz (rows, out)
"""
from __future__ import annotations

import argparse
import os
import sys
import time

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import train_track as T  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=C.SCENARIOS)
    ap.add_argument("--folds", type=int, nargs="*", default=[0, 1, 2, 3])
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--model-tag", default="fc", help="checkpoint tag in BIG/preds (e.g. fcWbest)")
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    D = T.load(args.scenario, use_tok=True, use_ref=False)
    T.log("loaded")
    os.makedirs(os.path.join(C.BIG, "teacher"), exist_ok=True)
    rows = np.arange(len(D["trk"]))
    for k in args.folds:
        ck = torch.load(os.path.join(C.BIG, "preds", f"{args.model_tag}_{args.scenario}_f{k}_s0.pt"), weights_only=False)
        model = T.Model(D["trk"].shape[1], D["tok"].shape[1], True)
        model.load_state_dict(ck["state"])
        t0 = time.time()
        out, _ = T.predict(model, D, rows, ck["norm"], True, bs=512)
        np.savez(os.path.join(C.BIG, "teacher", f"{args.model_tag}_{args.scenario}_f{k}.npz"), rows=rows,
                 out=out.astype(np.float32))
        T.log(f"teacher {args.scenario} fold {k}: {len(rows)} tracks in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
