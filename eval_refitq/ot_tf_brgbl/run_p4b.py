"""Phase 4, second pass: the records remade with the fit's chi2 split into r-phi and r-z (run_p4.py with
OTF_P4_FORCE=1), then the closure (run_p4closure.py)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "run_p4.py")], env=dict(os.environ, OTF_P4_FORCE="1"))
if r.returncode:
    sys.exit(r.returncode)
r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "run_p4closure.py")])
sys.exit(r.returncode)
