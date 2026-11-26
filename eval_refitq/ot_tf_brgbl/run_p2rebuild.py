"""Phase 3, deviation 24: rebuild the phase-2 table's calibration file (out/fit_calib_p2c.npz, overwritten by the
first phase-3 builds) with the phase-2 settings, check the rebuilt table is the phase-2 table and that the chain with
it reproduces phase 2's validation records (TTbar 8), then put the calibration back under its original name.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B run_p2rebuild.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

ENV = {"OTF_FIT_TAG": "_p2rebuild", "OTF_FINALTAG": "_cap8_p2rebuild"}
for k in ("OTF_FIT_ETAW", "OTF_FIT_Z0BITS", "OTF_FIT_SEEDALPHA", "OTF_FIT_PRIOR", "OTF_FIT_DISCRC", "OTF_FIT_RBITS",
          "OTF_FIT_QBIT", "OTF_FIT_FIELD"):
    assert k not in os.environ, k


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2rebuild: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


if not os.path.exists(os.path.join(C.OUT, "fittab_p2c_p2rebuild.pkl")):
    run("fit_build.py", env=ENV)
run("p2check.py", "table")
if not os.path.exists(os.path.join(C.OUT, "final_p2c_cap8_p2rebuild_n50_ttbar_f08.npz")):
    run("chain_final.py", "ttbar", 8, 50, 0.6, 50.0, 30.0, env=ENV)
run("p2check.py", "records")
src, dst = os.path.join(C.OUT, "fit_calib_p3_p2rebuild.npz"), os.path.join(C.OUT, "fit_calib_p2c.npz")
os.replace(src, dst)
print(f"run_p2rebuild: the phase-2 calibration is back as {dst}", flush=True)
