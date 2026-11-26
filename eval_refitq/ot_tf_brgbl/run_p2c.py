"""Phase 2 (c): the prompt rerun with windows sized on position-genuine seeds (tag 5), in ONE lane job (each step in a watched child; steps whose outputs exist are skipped):
candidates with the 99 % windows -> slots -> rankers (both sizes) -> scores -> ranker check -> coefficient tables ->
validation scans on the widened grid -> pick -> final runs (validation, test TTbar 9, 10, H->tautau 1-5) -> metrics,
forest-size comparison, cost.

  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_PICK_REF=hyb4 OTF_PICK_PRICE=50 python -B run_p2c.py
The working point: the declared rule restricted to price 50, at the 4-parameter hybrid's validation fake rate.
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2c" and C.CANDS == "cands5" and C.WIN == "5", "run with the phase-2 (c) environment"
assert os.environ.get("OTF_PICK_REF") == "hyb4"


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2c: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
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
    print(f"run_p2c: n{nt} config tau {cfg[0]} price {cfg[1]} C {cfg[2]}", flush=True)
    for s, f in [("ttbar", 8)] + C.ROLES["test"] + C.ROLES["test_htt"]:
        if not have(f"{C.FINAL}_n{nt}_{s}_f{f:02d}.npz"):
            run("chain_final.py", s, f, nt, *cfg)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50, 20, env={"OTF_EMU_REFS": "hyb4"})
run("size_cmp.py", "val")
run("cost.py")
