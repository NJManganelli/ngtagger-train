"""Phase 2, B3 in one lane job: the displaced seeds of TTbar 1, 2, 3, 5, 7, 8, 9, 10 (each file in a watched child),
then the report.   python -B run_p2b3.py"""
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
    print(f"run_p2b3: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for s, f in C.ROLES["train"] + C.ROLES["val"] + C.ROLES["test"]:
    if not os.path.exists(os.path.join(C.OUT, f"dseeds_{s}_f{f:02d}.npz")):
        run("dispseeds.py", s, f)
run("dseeds_report.py")
