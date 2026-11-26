"""Run one study script over several (sample, file) pairs, one after another, inside ONE lane job and IN THIS
PROCESS (runpy), so that the lane's memory guard sees and stops everything.

  python -B multi.py <script.py> <sample:fnum> [<sample:fnum> ...] [-- extra args]
"""
import gc
import os
import runpy
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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
    sys.argv = [os.path.join(HERE, script), sample, f] + extra
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
        r = 0
    except SystemExit as e:
        r = e.code or 0
    print(f"multi: {script} {sample} {f} exit {r} in {time.time() - t0:.0f} s", flush=True)
    gc.collect()
    rc = rc or r
sys.exit(rc)
