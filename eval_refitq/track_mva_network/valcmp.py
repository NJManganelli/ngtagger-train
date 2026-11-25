"""Validation-only comparison of runs with the trees (for recipe choices; the test tracks are not looked at).

  python valcmp.py RUN [RUN ...]
Trees: the best trial's validation information per MVA and window (standard_retrain record.json), the start-radius
MVA's best validation loss (standard_retrain_start record.json). The trees' numbers are best-of-20 by validation.
"""
from __future__ import annotations

import json
import sys

import snet


def trees(s="AAAA", v="alpha_beta"):
    r = json.load(open(snet.TREES / "models" / f"final_{v}_{s}" / "record.json"))
    out = {}
    for wn in snet.WINDOWS:
        e = r["windows"][wn]
        out[wn] = e["trials"][str(e["best_trial"])]["info_val"]
    rs = json.load(open(snet.TREES / "start_models" / f"start_final_{v}_{s}" / "record.json"))
    out["start_loss"] = rs["forms"]["cumulative"]["best_val_loss"]
    return out


def main():
    t = trees()
    print(f"{'run':60s} {'stage':6s} " + " ".join(f"{w[0]}:{h:5s}" for w in snet.WINDOWS for h in snet.HEADS) + "  start")
    print(f"{'trees':60s} {'':6s} " + " ".join(f"{t[w][j]:7.4f}" for w in snet.WINDOWS for j in range(6)) + f"  {t['start_loss']:.4f}")
    for run in sys.argv[1:]:
        r = json.load(open(snet.MODELS / run / "record.json"))
        for st, e in r["stages"].items():
            vm = e.get("val_metrics")
            if not vm:
                continue
            print(f"{run[:60]:60s} {st:6s} " + " ".join(f"{vm[w][j] - t[w][j]:+7.4f}" for w in snet.WINDOWS for j in range(6))
                  + (f"  {t['start_loss'] - vm['start_loss']:+.4f}" if "start_loss" in vm else ""))


if __name__ == "__main__":
    main()
