"""Phase 2, the D2 / D4 cap-at-8 line (a measurement only): the (c) working point (50 x 3, tau 0.6, price 50,
chi2/ndf < 30) with the slots of D2 and D4 capped at 8, on validation TTbar 8, test TTbar 9, 10 and H->tautau 1-5.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8 python -B run_p2cap8.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2c" and C.FINALTAG == "_cap8" and os.environ.get("OTF_SLOTCAP_OVERRIDE") == "D2:8,D4:8"


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2cap8: {script} {' '.join(map(str, args))} exit {r.returncode} in {time.time() - t0:.0f} s", flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:      # TTbar 8, 9, 10; H->tautau 1-5
    if not os.path.exists(os.path.join(C.OUT, f"{C.FINAL}_n50_{s}_f{f:02d}.npz")):
        run("chain_final.py", s, f, 50, 0.6, 50.0, 30.0)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50, env={"OTF_EMU_REFS": "hyb4"})
