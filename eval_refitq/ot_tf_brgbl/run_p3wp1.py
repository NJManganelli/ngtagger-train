"""Phase 3, P2 end: the working point re-picked for line 3 (_qxfm2f2), run_p3wp.py; then the baseline and the three
lines evaluated again against the hybrid as emulated and the hybrid with the median field correction (hyb4m, the
estimators of the kept correction, deviation 28; reference, not production)."""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "run_p3wp.py"), "_qxfm2f2"])
if r.returncode:
    sys.exit(r.returncode)
for ft, groups in (("_cap8", ("val", "test", "test_htt")), ("_cap8_m2", ("val", "test")), ("_cap8_qxfm2", ("val", "test")),
                   ("_cap8_qxfm2f2", ("val", "test"))):
    for g in groups:
        t0 = time.time()
        e = dict(os.environ, OTF_FINALTAG=ft, OTF_EMU_REFS="hyb4,hyb4m")
        r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), "evaluate.py", g, "50"], env=e)
        print(f"run_p3wp1: evaluate.py {g} 50 {ft} hyb4,hyb4m exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
        if r.returncode:
            sys.exit(r.returncode)
