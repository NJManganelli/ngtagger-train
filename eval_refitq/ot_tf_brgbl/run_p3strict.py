"""Phase 3, deviation 31: the rule's cumulative path without M2. A table build with the field inputs only (_f), the
table variants from existing training sums (mktable.py), then the full lines _qx, _qxf2, _f2 on validation TTbar 8 and
test TTbar 9, 10, evaluated against both hybrid references (hyb4, hyb4m) and paired: _qx vs the baseline, _qxf2 vs
_qx, _f2 vs the baseline.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B run_p3strict.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

REFS = "hyb4,hyb4m"


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3strict: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


if not os.path.exists(os.path.join(C.OUT, "fittab_p2c_f.pkl")):
    run("fit_build.py", env={"OTF_FIT_TAG": "_f", "OTF_FIT_FIELD": "1"})
for dst, args in (("_qx", ("_q", "_qx", "qfall", "qavg=4,5")), ("_qxf2", ("_q", "_qxf2", "qfall", "qavg=4,5", "field=_f")),
                  ("_f2", ("_f", "_f2", "field=_f"))):
    if not os.path.exists(os.path.join(C.OUT, f"fittab_p2c{dst}.pkl")):
        run("mktable.py", *args)
FILES = C.ROLES["val"] + C.ROLES["test"]
for tag, prev in (("_qx", "final_p2c_cap8"), ("_qxf2", "final_p2c_cap8_qx"), ("_f2", "final_p2c_cap8")):
    env = {"OTF_FIT_TAG": tag, "OTF_FINALTAG": f"_cap8{tag}"}
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"final_p2c_cap8{tag}_n50_{s}_f{f:02d}.npz")):
            run("chain_final.py", s, f, 50, 0.6, 50.0, 30.0, env=env)
    for g in ("val", "test"):
        run("evaluate.py", g, 50, env=dict(env, OTF_EMU_REFS=REFS))
        run("p3pair.py", g, prev, f"final_p2c_cap8{tag}")
# the M2 path's line 2 against the baseline too (deviation 31: line 1 not kept)
for g in ("val", "test"):
    run("p3pair.py", g, "final_p2c_cap8", "final_p2c_cap8_qxfm2")
