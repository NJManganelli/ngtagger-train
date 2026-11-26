"""Phase 3, P2 screening, second set (deviation 20): the radius bits (_rb), + the seed strip angle (_rbsa),
+ the empirical prior (_rbsaem), on the 62-slot baseline's kept tracks of validation TTbar 8 and test TTbar 9, 10.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8 python -B run_p3screen2.py"""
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
    print(f"run_p3screen2: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


FILES = C.ROLES["val"] + C.ROLES["test"]                 # TTbar 8; TTbar 9, 10
if not os.path.exists(os.path.join(C.OUT, "seedprior.npz")):
    run("seedprior.py")
VARIANTS = (("_rb", {"OTF_FIT_RBITS": "1"}),
            ("_rbsa", {"OTF_FIT_RBITS": "1", "OTF_FIT_SEEDALPHA": "1"}),
            ("_rbsaem", {"OTF_FIT_RBITS": "1", "OTF_FIT_SEEDALPHA": "1", "OTF_FIT_PRIOR": "emp"}))
for tag, env in VARIANTS:
    env = dict(env, OTF_FIT_TAG=tag)
    if not os.path.exists(os.path.join(C.OUT, f"fittab_p2c{tag}.pkl")):
        run("fit_build.py", env=env)
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"scr_p2c{tag}_{s}_f{f:02d}.npz")):
            run("fitscreen.py", s, f, env=env)
    for g in ("val", "test"):
        run("ceil_eval.py", g, "ceil_p2c_cap8", f"scr_p2c{tag}")
