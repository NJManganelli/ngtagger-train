"""Phase 2, deviation 14: the operating point picked at the 4-parameter hybrid's validation fake rate (2.57), the
declared rule (price 5) and the price-50 alternative, 50 x 3, tau 0.6, chi2/ndf < 30; validation, test, H->tautau.
  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 python -B run_p2vs4.py"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

assert C.T == "_p2" and not C.FINALTAG


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p2vs4: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


for tag, price in (("_vs4price5", 5.0), ("_vs4price50", 50.0)):
    for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
        if not os.path.exists(os.path.join(C.OUT, f"final_p2{tag}_n50_{s}_f{f:02d}.npz")):
            run("chain_final.py", s, f, 50, 0.6, price, 30.0, env={"OTF_FINALTAG": tag})
    for g in ("val", "test", "test_htt"):
        run("evaluate.py", g, 50, env={"OTF_FINALTAG": tag, "OTF_EMU_REFS": "hyb4"})
