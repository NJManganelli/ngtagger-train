"""Phase 2, deviation 16 in one lane job: the ported displaced front end on TTbar 1, 2, 3, 5, 7-10 and H->tautau 1-5,
its closure, and the seed report on the ported seeds.   python -B run_p2front.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2front: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for s, f in C.ROLES["train"] + C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
    if not os.path.exists(os.path.join(C.OUT, f"dseedsP_{s}_f{f:02d}.npz")):
        run("dispfront.py", s, f)
run("dfront_closure.py")
run("dseeds_report.py", env={"OTF_DSEEDS": "dseedsP"})
