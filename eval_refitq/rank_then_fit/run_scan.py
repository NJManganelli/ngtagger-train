"""Run a list of trainings one after another (never two at once); skip those whose log exists; stop on any failure.

  python -B run_scan.py main|noangle|others|curve [--slope-d0 S --slope-z0 S]
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time

import drb

PY = sys.executable
SLOPE = {"d0": 3.0, "z0": 0.0, "rInv": 0.0, "phi": 0.0, "tanL": 0.0}


def jobs(which):
    out = []
    big = {3: 2000, 4: 2000, 6: 1000, 8: 1000}
    if which == "main":
        for order in ("near", "arr"):
            for target in ("d0", "z0"):
                for depth in (3, 4, 6, 8):
                    out.append(dict(target=target, order=order, depth=depth, trees=300, lr=0.3))
                    out.append(dict(target=target, order=order, depth=depth, trees=big[depth], lr=0.1))
    elif which == "noangle":
        for order in ("near",):
            for target in ("d0", "z0"):
                for depth in (3, 4, 6, 8):
                    out.append(dict(target=target, order=order, depth=depth, trees=big[depth], lr=0.1, angles=0))
    elif which == "others":
        for target in ("rInv", "phi", "tanL"):
            for depth in (3, 4, 6, 8):
                out.append(dict(target=target, order="near", depth=depth, trees=big[depth], lr=0.1))
    elif which == "curve":
        for target in ("d0", "z0"):
            for depth, trees in ((4, 1000), (6, 1000)):
                for frac in (0.25, 0.5):
                    out.append(dict(target=target, order="near", depth=depth, trees=trees, lr=0.1, frac=frac))
    return out


def name_of(j):
    s = SLOPE[j["target"]]
    return (f"{j['target']}_{j['order']}_ang{j.get('angles', 1)}_d{j['depth']}_n{j['trees']}_lr{j['lr']:g}_huber"
            + (f"_slope{s:g}" if s > 0 else "") + (f"_frac{j['frac']:g}" if j.get("frac", 1) < 1 else "")
            + ("_htt" if j.get("htt") else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("which")
    ap.add_argument("--slope-d0", type=float, default=SLOPE["d0"])
    ap.add_argument("--slope-z0", type=float, default=SLOPE["z0"])
    a = ap.parse_args()
    SLOPE["d0"], SLOPE["z0"] = a.slope_d0, a.slope_z0
    for j in jobs(a.which):
        if os.path.exists(os.path.join(drb.OUT, "logs", name_of(j) + ".json")):
            continue
        cmd = [PY, "-B", "train.py", "--target", j["target"], "--order", j["order"], "--depth", str(j["depth"]),
               "--trees", str(j["trees"]), "--lr", str(j["lr"]), "--angles", str(j.get("angles", 1)),
               "--frac", str(j.get("frac", 1.0)), "--slope", str(SLOPE[j["target"]])] + (["--htt"] if j.get("htt") else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        print(r.stdout.strip()[-600:], flush=True)
        if r.returncode != 0:
            print(time.strftime("%H:%M:%S"), "FAILED", name_of(j), r.stderr[-1500:], flush=True)
            raise SystemExit(1)
    print(time.strftime("%H:%M:%S"), "scan", a.which, "complete", flush=True)


if __name__ == "__main__":
    main()
