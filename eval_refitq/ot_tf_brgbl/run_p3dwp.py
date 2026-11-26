"""Phase 3, D3 (deviation 33): the two working points on the rule's displaced end state, the phase-3 baseline (the
displaced lines of deviation 32 are not kept on validation), run_p3dline.py with the baseline's settings; then the
field-corrected alternative of each point, post hoc on the same records (the correction changes no chi2)."""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "run_p3dline.py"), "_p3w", "OTF_DFIT_TAG=_p3base"])
if r.returncode:
    sys.exit(r.returncode)
FP = os.path.join(C.OUT, "field_pooled_f.npz")
pick = json.load(open(os.path.join(C.OUT, "dpick_p3w.json")))
for key in ("a", "b"):
    if pick[f"chosen_{key}"].get("50") is None:
        continue
    for g in ("val", "test", "test_htt"):
        t0 = time.time()
        e = dict(os.environ, OTF_DREC_TAG=f"_p3w{key}", OTF_D_FIELD=FP, OTF_D_FIELD_POSTHOC="1")
        rr = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), "ddiag.py", "summary", g], env=e)
        print(f"run_p3dwp: ddiag.py summary {g} _p3w{key} field post hoc exit {rr.returncode} in {time.time() - t0:.0f} s",
              flush=True)
