"""Phase 3, P1 in one lane job: the per-track ceiling on validation TTbar 8, test TTbar 9, 10 and H->tautau 1, 2, 3,
4, 5 for the 62-slot baseline (tau 0.6, price 50, chi2/ndf < 30), then its evaluation.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8 python -B run_p3ceil.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2c" and C.FINALTAG == "_cap8" and os.environ.get("OTF_SLOTCAP_OVERRIDE") == "D2:8,D4:8"


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_p3ceil: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:      # TTbar 8; TTbar 9, 10; H->tautau 1-5
    if not os.path.exists(os.path.join(C.OUT, f"ceil_p2c_cap8_{s}_f{f:02d}.npz")):
        run("fitceiling.py", s, f, 0.6, 50.0, 30.0)
for g in ("val", "test", "test_htt"):
    run("ceil_eval.py", g, "ceil_p2c_cap8")
