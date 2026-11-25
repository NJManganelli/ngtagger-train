"""Memory per chunk of the emulation steps (training file TTbar 1, 12 events), to find what grows.
  python -B scenarios/probe_mem.py <mode: read|prepare|base|emulate>"""
import gc
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/ngtagger-train-brgbl/eval_refitq/spixbits"))
import run_scan as RS            # noqa: E402
import emulate as EM             # noqa: E402
from study import AR, CM         # noqa: E402


def rss():
    return int(subprocess.run(["ps", "-o", "rss=", "-p", str(os.getpid())], capture_output=True, text=True).stdout) / 1e6


mode = sys.argv[1]
path = "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f01_100ev.root"
S = RS.Study()
reg = {x["name"]: x for x in json.load(open(RS.HERE / "arms.json"))["arms"]}
keys = AR.OP._keys(path)
br = list(dict.fromkeys(AR.branches(path) + ["run", "luminosityBlock", "event"]
                        + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
print("start", round(rss(), 3), flush=True)
n = 0
for start, A in CM.iterate(path, br, chunk=2):
    if mode != "read":
        ctx = AR.prepare(A, S.geo)
        if mode in ("base", "emulate"):
            B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
            if mode == "emulate":
                Q = EM.emulate(ctx, B, reg["up_y_7b"]["spec"], S.LT)
                del Q
            del B
        del ctx
    del A
    gc.collect()
    n += 2
    print(mode, n, round(rss(), 3), flush=True)
    if n >= 12:
        break
