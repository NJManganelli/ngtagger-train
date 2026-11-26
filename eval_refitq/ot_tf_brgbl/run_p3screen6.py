"""Phase 3, P2 screening, sixth set (deviation 28): M3 with the median estimators: _m2f2 (from _m2f), _qfm2f2 (from
_qm2f, with the charge fallback); _qxfm2f2 (deviation 29: and the D1D2, D3D4 seeds' sets charge-averaged); the same
training tracks' field inputs (fit_calib_p3_m2f.npz). On the 62-slot
baseline's kept tracks of validation TTbar 8 and test TTbar 9, 10.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8 python -B run_p3screen6.py"""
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
    print(f"run_p3screen6: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


FILES = C.ROLES["val"] + C.ROLES["test"]                 # TTbar 8; TTbar 9, 10
for src, tag, extra in (("_m2f", "_m2f2", ()), ("_qm2f", "_qfm2f2", ("qfall",)),
                        ("_qm2f", "_qxfm2f2", ("qfall", "qavg=4,5"))):      # deviation 29: D1D2, D3D4 averaged
    if not os.path.exists(os.path.join(C.OUT, f"fittab_p2c{tag}.pkl")):
        run("mkfield2.py", src, "_m2f", tag, *extra)
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"scr_p2c{tag}_{s}_f{f:02d}.npz")):
            run("fitscreen.py", s, f, env={"OTF_FIT_TAG": tag})
    for g in ("val", "test"):
        run("ceil_eval.py", g, "ceil_p2c_cap8", f"scr_p2c{tag}")
