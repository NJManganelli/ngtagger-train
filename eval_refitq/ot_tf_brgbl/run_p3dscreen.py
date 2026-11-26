"""Phase 3, D2 screening of the displaced fit on the phase-3 baseline's kept displaced-seed tracks (drec_p3) of
validation TTbar 8 and test TTbar 9, 10 (cumulative): calibrated scales (_dsc); + 7 fit classes of |d0| (_dscf);
+ M1 and M2 (_dscfm). Each: the variant table's fit and the variant model's ceiling, then the per-type summary.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_DSEEDS=dseedsP OTF_DREC_TAG=_p3 python -B run_p3dscreen.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3dscreen: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


FILES = C.ROLES["val"] + C.ROLES["test"]                 # TTbar 8; TTbar 9, 10
VARIANTS = (("_dsc", {"OTF_D_SCALE": "calib"}),
            ("_dscf", {"OTF_D_SCALE": "calib", "OTF_D_FITD0": "fine"}),
            ("_dscfm", {"OTF_D_SCALE": "calib", "OTF_D_FITD0": "fine", "OTF_FIT_SEEDALPHA": "1", "OTF_FIT_DISCRC": "1"}))
for tag, env in VARIANTS:
    env = dict(env, OTF_DFIT_TAG=tag)
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"dscr{tag}_{s}_f{f:02d}.npz")):
            run("dscreen.py", s, f, env=env)
    for g in ("val", "test"):
        run("ddiag.py", "summary", g, f"dscr{tag}")
# deviation 27: the pooled prompt field correction, post hoc, on the baseline and on each variant
FP = os.path.join(C.OUT, "field_pooled_m2f.npz")
if not os.path.exists(FP):
    run("fieldpool.py", "_m2f")
for g in ("val", "test"):
    run("ddiag.py", "summary", g, env={"OTF_D_FIELD": FP, "OTF_D_FIELD_POSTHOC": "1"})
    for tag, _ in VARIANTS:
        run("ddiag.py", "summary", g, f"dscr{tag}", env={"OTF_D_FIELD": FP, "OTF_D_FIELD_POSTHOC": "1"})
