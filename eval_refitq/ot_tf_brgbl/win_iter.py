"""Phase 2 A2/A3 in one job: windows at the declared targets, each checked on validation, stopping at the first that
passes the containment line (99.5 %, then 99.7 %, then 99.9 %).  python -B win_iter.py"""
import json
import os
import subprocess
import sys

import otcommon as C

HERE = os.path.dirname(os.path.abspath(__file__))
for target, tag in ((0.995, "4"), (0.997, "4b"), (0.999, "4c")):
    for script, args in (("windows_p2.py", [str(target), tag]), ("check_containment.py", [tag])):
        r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + args)
        if r.returncode:
            sys.exit(r.returncode)
    rep = json.load(open(os.path.join(C.OUT, f"containment_{tag}.json")))
    print(f"win_iter: target {target} tag {tag} overall {rep['overall']:.4f} passes {rep['line_passes']}", flush=True)
    if rep["line_passes"]:
        break
