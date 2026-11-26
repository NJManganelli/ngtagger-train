"""Phase 2, part A in ONE lane job (each step in a watched child; steps whose outputs exist are skipped):
candidates with the 99 % windows -> slots -> rankers (both sizes) -> scores -> ranker check -> coefficient tables ->
validation scans on the widened grid -> pick -> final runs (validation, test TTbar 9, 10, H->tautau 1-5) -> metrics,
forest-size comparison, cost.

  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 OTF_CANDCAP=20 python -B run_p2a.py
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2" and C.CANDS == "cands4" and C.WIN == "4", "run with the phase-2 environment"


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_p2a: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


def have(name):
    return os.path.exists(os.path.join(C.OUT, name))


files = [("ttbar", 8)] + C.ROLES["train"] + C.ROLES["test"] + C.ROLES["test_htt"]
for s, f in files:
    if not have(f"{C.CANDS}_{s}_f{f:02d}.npz"):
        run("cands.py", s, f)
if not have(f"slots{C.T}.json"):
    run("slots.py")
for nt in (50, 20):
    if not have(f"rk_n{nt}{C.T}_S11.json"):
        for grp in ("1,2,3", "4,5,6", "7,8,9", "10,11"):      # in groups: memory under the guard
            run("rankers.py", "train", nt, grp)
    for s, f in [("ttbar", 8)] + C.ROLES["test"] + C.ROLES["test_htt"]:
        if not have(f"{C.SCORE}_n{nt}_{s}_f{f:02d}.npy"):
            run("score_rk.py", s, f, nt)
    run("rank_report.py", nt)
if not have(f"fittab{C.T}.pkl"):
    run("fit_build.py")
for nt in (50, 20):
    if not have(f"scan_n{nt}{C.T}_ttbar_f08.json"):
        run("chain_scan.py", "ttbar", 8, nt)
    run("pick.py", nt)
for nt in (50, 20):
    ch = json.load(open(os.path.join(C.OUT, f"pick_n{nt}{C.T}_ttbar_f08.json")))["chosen"]
    cfg = (ch["tau"], ch["price"], ch["C"])
    print(f"run_p2a: n{nt} config tau {cfg[0]} price {cfg[1]} C {cfg[2]}", flush=True)
    for s, f in [("ttbar", 8)] + C.ROLES["test"] + C.ROLES["test_htt"]:
        if not have(f"{C.FINAL}_n{nt}_{s}_f{f:02d}.npz"):
            run("chain_final.py", s, f, nt, *cfg)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50, 20)
run("size_cmp.py", "val")
run("cost.py")
