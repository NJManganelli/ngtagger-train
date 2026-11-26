"""Phase 2, part B in ONE lane job (each step a watched child; steps with outputs are skipped):
displaced seeds -> own residuals -> windows -> training sample -> forests and slots -> validation run (every config)
-> pick -> test runs (chosen config per forest size) -> metrics.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_DFILT=n50 python -B run_p2b.py   (prompt side: the (c) working point)"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

FILES = C.ROLES["train"] + C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_p2b: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


def have(name):
    return os.path.exists(os.path.join(C.OUT, name))


import dchain as DC  # noqa: E402
assert DC.DSEEDS == "dseedsP", "the chain runs on the ported front end's seeds (deviation 16)"
for s, f in FILES:
    assert have(f"{DC.DSEEDS}_{s}_f{f:02d}.npz"), (s, f)
# the seed filter's scores on the training files too (the windows and forests see the surviving seeds; the filter
# was trained on these files, so their survivors are those of its own training sample)
for s, f in C.ROLES["train"]:
    if not have(f"dfilt_score_{DC.DSEEDS}_{s}_f{f:02d}.npz"):
        run("dfilter.py", "score", s, f)
for s, f in C.ROLES["train"]:
    if not have(f"down_{s}_f{f:02d}.npz"):
        run("dchain.py", "own", s, f)
if not have("windows_d.npz"):
    run("dchain.py", "windows")
for s, f in C.ROLES["train"]:
    if not have(f"dsample_{s}_f{f:02d}.npz"):
        run("dchain.py", "sample", s, f)
for nt in (50, 20):
    if not have(f"rkd_n{nt}_S11.json"):
        for grp in ("1,2,3", "4,5,6", "7,8,9", "10,11"):
            run("dchain.py", "train", nt, grp)
if not have("drun_ttbar_f08.json"):
    run("dchain.py", "run", "ttbar", 8)
run("dchain_eval.py", "scan")
pk = json.load(open(os.path.join(C.OUT, "dpick.json")))["chosen"]
for nt in ("50", "20"):
    ch = pk.get(nt)
    if not ch:
        continue
    cfg = f"{ch['ntrees']},{ch['tau']},{ch['price']},{ch['C']}"
    for s, f in C.ROLES["test"] + C.ROLES["test_htt"]:
        if not have(f"drec_n{nt}_{s}_f{f:02d}.npz"):
            run("dchain.py", "run", s, f, cfg)
for g in ("test", "test_htt"):
    run("dchain_eval.py", "final", g)
