"""Phase 2, the displaced seed filter in one lane job, on the ported front end's seeds: filter features on the
training files, both forest sizes, scores on validation / test / H->tautau, the validation pick and the report.
  OTF_DSEEDS=dseedsP python -B run_p2f.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_p2f: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


def have(name):
    return os.path.exists(os.path.join(C.OUT, name))


import dchain as DC  # noqa: E402
P = DC.DSEEDS
assert P == "dseedsP", "the filter trains on the ported front end's seeds (coordinator, 2026-11-26)"
for s, f in C.ROLES["train"]:
    if not have(f"dfeat_{P}_{s}_f{f:02d}.npz"):
        run("dfilter.py", "features", s, f)
for nt in (50, 20):
    if not have(f"dfilt_{P}_n{nt}.json"):
        run("dfilter.py", "train", nt)
for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
    if not have(f"dfilt_score_{P}_{s}_f{f:02d}.npz"):
        run("dfilter.py", "score", s, f)
run("dfilter.py", "pick")
