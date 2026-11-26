"""Everything after the rankers in ONE lane job, skipping steps whose outputs exist:
coefficient tables -> validation scans (both forest sizes) -> the declared pick -> final runs (validation from the
stored candidates; test TTbar 9, 10 and H->tautau 1-5 built in memory) -> metrics with bootstrap -> cost.

  python -B run_rest.py
"""
import gc
import json
import os
import runpy
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402


def run(script, *args):
    """Each step in a fresh child (childwrap: it exits when this parent dies, so the lane guard stops both)."""
    import subprocess
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_rest: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


def have(name):
    return os.path.exists(os.path.join(C.OUT, name))


if not have("fittab.pkl"):
    run("fit_build.py")
for nt in (50, 20):
    if not have(f"scan_n{nt}_ttbar_f08.json"):
        run("chain_scan.py", "ttbar", 8, nt)
    run("pick.py", nt)
for nt in (50, 20):
    ch = json.load(open(os.path.join(C.OUT, f"pick_n{nt}{C.T}_ttbar_f08.json")))["chosen"]
    cfg = (ch["tau"], ch["price"], ch["C"])
    print(f"run_rest: n{nt} config tau {cfg[0]} price {cfg[1]} C {cfg[2]}", flush=True)
    jobs = ([] if C.VAR else [("ttbar", 8)]) + list(C.ROLES["test"] + C.ROLES["test_htt"])
    for s, f in jobs:
        # stored candidates and scores (each step its own child: lower peak memory than the in-memory path)
        if not have(f"{C.SEEDS}_{s}_f{f:02d}.npz"):
            run("seeds.py", s, f)
        if not have(f"{C.CANDS}_{s}_f{f:02d}.npz"):
            run("cands.py", s, f)
        if not have(f"{C.SCORE}_n{nt}_{s}_f{f:02d}.npy"):
            run("score_rk.py", s, f, nt)
        if not have(f"{C.FINAL}_n{nt}_{s}_f{f:02d}.npz"):
            run("chain_final.py", s, f, nt, *cfg)
for g in (("test", "test_htt") if C.VAR else ("val", "test", "test_htt")):
    run("evaluate.py", g, 50, 20)
if not C.VAR:
    run("cost.py")
