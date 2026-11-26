"""Phase 2 (c), step 1: windows sized on position-genuine seeds only (smallest-area rectangle, 99.5 % joint on
training), and their validation containment for position-genuine seeds and for all genuine seeds.
  python -B run_p2c1.py   -> out/windows5.npz, out/containment_5.json, out/containment_5_posgen.json"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2c1: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


run("windows_p2.py", 0.995, 5, env={"OTF_WINPOP": "posgen", "OTF_WINRULE": "area"})
run("check_containment.py", 5, env={"OTF_CHECKPOP": "posgen"})
run("check_containment.py", 5, env={"OTF_CHECKPOP": "all"})
