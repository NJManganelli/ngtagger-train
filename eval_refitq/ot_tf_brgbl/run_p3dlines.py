"""Phase 3, D2 lines (deviation 32): the displaced chain at the phase-2 point (50 x 3, tau 0.6, price 50,
chi2/ndf < 20) with the cached 62-slot prompt side, on validation TTbar 8, test TTbar 9, 10, H->tautau 1-5:
  _p3dsc   the calibrated scales (the _dsc model-set cache);
  _p3dscF  + the field correction (pooled prompt medians, fieldpool.py _f);
  _p3F     the field correction on the baseline's scales;
each paired (dpair.py) against the line before; then the per-seed-type diagnosis of each (ddiag track + summary).
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8 OTF_DSEEDS=dseedsP
  python -B run_p3dlines.py"""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

FILES = C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, OTF_PTRK="cap8", **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3dlines: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


FP = os.path.join(C.OUT, "field_pooled_f.npz")
if not os.path.exists(FP):
    run("fieldpool.py", "_f")
# the field-corrected lines read and extend copies of their scale's model-set cache
for src, dst in (("_dsc", "_dscF"), ("_p3base", "_p3F")):
    if not os.path.exists(os.path.join(C.OUT, f"fittab_d{dst}.pkl")):
        shutil.copyfile(os.path.join(C.OUT, f"fittab_d{src}.pkl"), os.path.join(C.OUT, f"fittab_d{dst}.pkl"))
LINES = (("_p3dsc", {"OTF_D_SCALE": "calib", "OTF_DFIT_TAG": "_dsc"}, "_p3"),
         ("_p3dscF", {"OTF_D_SCALE": "calib", "OTF_DFIT_TAG": "_dscF", "OTF_D_FIELD": FP}, "_p3dsc"),
         ("_p3F", {"OTF_DFIT_TAG": "_p3F", "OTF_D_FIELD": FP}, "_p3"))
for tag, env, prev in LINES:
    env = dict(env, OTF_DREC_TAG=tag)
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"drec{tag}_n50_{s}_f{f:02d}.npz")):
            run("dchain.py", "run", s, f, "50,0.6,50.0,20.0", env=env)
    for g in ("val", "test", "test_htt"):
        run("dpair.py", g, prev, tag)
for tag, env, _ in LINES:
    env = dict(env, OTF_DREC_TAG=tag)
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"ddiag{tag}_{s}_f{f:02d}.npz")):
            run("ddiag.py", "track", s, f, env=env)
    for g in ("val", "test", "test_htt"):
        run("ddiag.py", "summary", g, env=env)
