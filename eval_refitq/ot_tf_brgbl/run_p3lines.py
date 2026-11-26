"""Phase 3, P2: the cumulative full chain lines kept by the screening (deviations 21, 22, 25, 28, 29):
  line 1 _m2      M2 (the PS disc stub's r error in u);
  line 2 _qxfm2   + the charge bit with its fallback, the D1D2 / D3D4 seeds' sets charge-averaged;
  line 3 _qxfm2f2 + the field correction (median estimators);
each on validation TTbar 8 and test TTbar 9, 10, paired against the line before (run_p3line.py)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "run_p3line.py"), "_m2", "_qxfm2", "_qxfm2f2"])
sys.exit(r.returncode)
