"""Copy the BR-GBL v1 payload (the manifest's 'payload' files, the manifest, and the coefficient-model reference for the
unit test) into a CMSSW area's external data folder, checking every md5 against the manifest after the copy.
  python -B install_payload.py [--area /Users/nmangane/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil

SRC = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1"
AREA = "/Users/nmangane/smartpixels/cmssw/work/quant_dev/CMSSW_20_1_0_pre1"
SUB = "external/el9_aarch64_gcc13/data/L1Trigger/Phase3SmartPixels/data/brgbl_v1"


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--area", default=AREA)
    a = ap.parse_args()
    man = json.load(open(os.path.join(SRC, "manifest.json")))
    names = [n for n, e in man["files"].items() if e["role"] == "payload"]
    names.append(man["file_prefix"] + "coef_model_reference.json")
    dst = os.path.join(a.area, SUB)
    os.makedirs(dst, exist_ok=True)
    for n in names:
        shutil.copyfile(os.path.join(SRC, n), os.path.join(dst, n))
        got = md5(os.path.join(dst, n))
        if got != man["files"][n]["md5"]:
            raise SystemExit(f"{n}: md5 {got} differs from the manifest's {man['files'][n]['md5']}")
    shutil.copyfile(os.path.join(SRC, "manifest.json"), os.path.join(dst, "manifest.json"))
    print(f"{len(names)} files and the manifest in {dst}, md5 checked")


if __name__ == "__main__":
    main()
