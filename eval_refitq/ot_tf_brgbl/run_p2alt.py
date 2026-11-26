"""Phase 2, deviation 11: the price-50 alternative (50 x 3, tau 0.6, price 50, chi2/ndf < 50) on validation, test and
H->tautau, as one lane job.  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 OTF_FINALTAG=_price50 python -B run_p2alt.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2" and C.FINALTAG == "_price50"


def run(script, *args):
    t0 = time.time()
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args])
    print(f"run_p2alt: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for s, f in [("ttbar", 8)] + C.ROLES["test"] + C.ROLES["test_htt"]:
    if not os.path.exists(os.path.join(C.OUT, f"{C.FINAL}_n50_{s}_f{f:02d}.npz")):
        run("chain_final.py", s, f, 50, 0.6, 50.0, 50.0)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50)
