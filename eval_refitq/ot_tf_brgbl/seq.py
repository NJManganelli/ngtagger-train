"""Run several study commands one after another inside ONE lane job, IN THIS PROCESS (runpy), so that the lane's
memory guard sees and stops all of them (a subprocess would survive the guard killing this parent).
  python -B seq.py "<script.py> args" "<script.py> args" ...   (stops at the first failure)"""
import gc
import os
import runpy
import shlex
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for cmd in sys.argv[1:]:
    parts = shlex.split(cmd)
    t0 = time.time()
    sys.argv = [os.path.join(HERE, parts[0])] + parts[1:]
    try:
        runpy.run_path(sys.argv[0], run_name="__main__")
        rc = 0
    except SystemExit as e:
        rc = e.code or 0
    print(f"seq: {cmd} exit {rc} in {time.time() - t0:.0f} s", flush=True)
    gc.collect()
    if rc:
        sys.exit(rc)
