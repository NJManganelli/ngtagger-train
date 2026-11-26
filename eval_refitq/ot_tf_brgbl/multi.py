"""Run one study script over several (sample, file) pairs, one after another, inside ONE lane job. Each file runs in
a fresh child (childwrap: it exits when this parent is stopped, so the lane guard stops everything) so that memory
does not accumulate across files.

  python -B multi.py <script.py> <sample:fnum> [<sample:fnum> ...] [-- extra args]
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
args = sys.argv[1:]
script, rest = args[0], args[1:]
extra = []
if "--" in rest:
    i = rest.index("--")
    rest, extra = rest[:i], rest[i + 1:]
rc = 0
for job in rest:
    sample, f = job.split(":")
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script, sample, f] + extra)
    print(f"multi: {script} {sample} {f} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    rc = rc or r.returncode
sys.exit(rc)
