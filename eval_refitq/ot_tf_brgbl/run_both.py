"""The nominal remainder, then the hybrid-caps variant on the test files, in ONE lane job (each in a watched child)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for var in ("", "caps"):
    env = dict(os.environ, OTF_VARIANT=var)
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), "run_rest.py"], env=env)
    print(f"run_both: variant '{var}' exit {r.returncode}", flush=True)
    if r.returncode:
        sys.exit(r.returncode)
