"""Run several study steps one after another, each in its own child (childwrap), inside ONE lane job.
  python -B seq.py "<script.py> args" ["<script.py> args" ...]
Stops at the first failing step."""
import os
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PY = sys.executable
for cmd in sys.argv[1:]:
    t0 = time.time()
    print(time.strftime("%H:%M:%S"), "step:", cmd, flush=True)
    toks = shlex.split(cmd)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="3")
    while toks and "=" in toks[0] and not toks[0].endswith(".py"):     # leading VAR=value: this step's environment
        k, v = toks.pop(0).split("=", 1)
        env[k] = v
    r = subprocess.run([PY, "-B", os.path.join(HERE, "childwrap.py")] + toks, env=env)
    print(time.strftime("%H:%M:%S"), f"step exit {r.returncode} ({time.time() - t0:.0f} s):", cmd, flush=True)
    if r.returncode != 0:
        sys.exit(r.returncode)
print(time.strftime("%H:%M:%S"), "all steps done", flush=True)
