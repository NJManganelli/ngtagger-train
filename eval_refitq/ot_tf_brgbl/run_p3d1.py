"""Phase 3, D1 in one lane job: the displaced chain's records again (the phase-2 configuration, 50 x 3, tau 0.6,
price 50, chi2/ndf < 20; the prompt side now with 62 slots), with seeds and stub rows kept (drec_p3), on validation
TTbar 8, test TTbar 9, 10 and H->tautau 1, 2, 3, 4, 5; then the per-track ceiling and the diagnosis per seed type.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_DSEEDS=dseedsP OTF_DFILT=n50
  OTF_DREC_TAG=_p3 python -B run_p3d1.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert os.environ.get("OTF_DREC_TAG") == "_p3" and os.environ.get("OTF_SLOTCAP_OVERRIDE") == "D2:8,D4:8"


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3d1: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


FILES = C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]      # TTbar 8; TTbar 9, 10; H->tautau 1-5
# the phase-2 model-set cache (fittab_d.pkl) stays as it is: the baseline run reads and extends a copy of it
import shutil  # noqa: E402
if not os.path.exists(os.path.join(C.OUT, "fittab_d_p3base.pkl")):
    shutil.copyfile(os.path.join(C.OUT, "fittab_d.pkl"), os.path.join(C.OUT, "fittab_d_p3base.pkl"))
# the 62-slot prompt side's tracks, computed once per file in their own child (the memory guard)
for s, f in FILES:
    if not os.path.exists(os.path.join(C.OUT, f"ptrk_cap8_{s}_f{f:02d}.npz")):
        run("dchain_eval.py", "ptrk", s, f, env={"OTF_PTRK": "cap8"})
for s, f in FILES:
    if not os.path.exists(os.path.join(C.OUT, f"drec_p3_n50_{s}_f{f:02d}.npz")):
        run("dchain.py", "run", s, f, "50,0.6,50.0,20.0", env={"OTF_DFIT_TAG": "_p3base", "OTF_PTRK": "cap8"})
for s, f in FILES:
    if not os.path.exists(os.path.join(C.OUT, f"ddiag_p3_{s}_f{f:02d}.npz")):
        run("ddiag.py", "track", s, f)
for g in ("val", "test", "test_htt"):
    run("ddiag.py", "summary", g)
# then the D2 screening (run_p3dscreen.py's steps, in the same lane job)
run_screen = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), "run_p3dscreen.py"])
print(f"run_p3d1: run_p3dscreen.py exit {run_screen.returncode}", flush=True)
sys.exit(run_screen.returncode)
