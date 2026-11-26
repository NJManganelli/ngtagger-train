"""Phase 3, the end of part 1 in one lane job: the working point re-picked for the rule's end state (_qxf2,
deviation 31) and for the M2 path's (_qxfm2f2), each on validation TTbar 8, test TTbar 9, 10 and H->tautau 1-5
(run_p3wp.py: an unchanged point reuses the line's records); then the M2 path's lines against the median hybrid
reference (run_p3reeval.py)."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for cmd in (["run_p3wp.py", "_qxf2"], ["run_p3wp.py", "_qxfm2f2"], ["run_p3reeval.py"]):
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, cmd[0])] + cmd[1:])
    print(f"run_p3end: {' '.join(cmd)} exit {r.returncode}", flush=True)
    if r.returncode:
        sys.exit(r.returncode)
