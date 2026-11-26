"""Phase 2, the like-for-like hybrid reference in one lane job (coordinator, 23:00): the emulated hybrid with its
5-parameter Kalman filter (closure against the nano's L1TTrack) and 4-parameter Kalman filter (production default)
on validation TTbar 8, test TTbar 9, 10 and H->tautau 1-5; then the evaluations with both references, for the
declared operating point (price 15) and the price-50 alternative.
  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 python -B run_p2h4.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2"


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2h4: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


files = C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]
for npar in (5, 4):
    for s, f in files:
        if not os.path.exists(os.path.join(C.OUT, f"hyb{npar}_{s}_f{f:02d}.npz")):
            run("hyb4.py", s, f, npar)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50, env={"OTF_EMU_REFS": "hyb5"})                       # closure: emulated 5 vs nano
    run("evaluate.py", g, 50, 20, env={"OTF_EMU_REFS": "hyb4"})                   # price 15 (declared)
    run("evaluate.py", g, 50, env={"OTF_EMU_REFS": "hyb4", "OTF_FINALTAG": "_price50"})   # price 50 (alternative)
