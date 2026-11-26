"""Phase 3, full chain lines: the 62-slot baseline's configuration (50 x 3, tau 0.6, price 50, chi2/ndf < 30) with the
coefficient table of each variant in turn (cumulative lines), on validation TTbar 8, test TTbar 9, 10 and H->tautau
1, 2, 3, 4, 5; each evaluated against the 4-parameter hybrid as emulated (hyb4, production) and the hybrid with the
field correction (hyb4f, reference, not production), and paired against the line before. H->tautau only with --htt
(the brief asks for validation then test per line; the disk is near its floor).
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B run_p3line.py
      [--htt] <variant> [<variant> ...]   (each variant's table must exist: out/fittab_p2c<variant>.pkl)"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

REFS = "hyb4,hyb4f"                     # hyb4f: reference, not production


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3line: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


HTT = "--htt" in sys.argv[1:]
tags = [t for t in sys.argv[1:] if t != "--htt"]
GROUPS = ("val", "test", "test_htt") if HTT else ("val", "test")
FILES = C.ROLES["val"] + C.ROLES["test"] + (C.ROLES["test_htt"] if HTT else [])
for tag in tags:
    assert os.path.exists(os.path.join(C.OUT, f"fittab_p2c{tag}.pkl")), tag
base_env = {"OTF_FINALTAG": "_cap8", "OTF_EMU_REFS": REFS}
for g in GROUPS:                                       # the baseline against both references
    if not os.path.exists(os.path.join(C.OUT, f"eval_p2c_cap8_hyb4_hyb4f_{g}.json")):
        run("evaluate.py", g, 50, env=base_env)
prev = "final_p2c_cap8"
for tag in tags:
    env = {"OTF_FIT_TAG": tag, "OTF_FINALTAG": f"_cap8{tag}"}
    for s, f in FILES:                    # TTbar 8; TTbar 9, 10 (and H->tautau 1-5 with --htt)
        if not os.path.exists(os.path.join(C.OUT, f"final_p2c_cap8{tag}_n50_{s}_f{f:02d}.npz")):
            run("chain_final.py", s, f, 50, 0.6, 50.0, 30.0, env=env)
    for g in GROUPS:
        run("evaluate.py", g, 50, env=dict(env, OTF_EMU_REFS=REFS))
        run("p3pair.py", g, prev, f"final_p2c_cap8{tag}")
    prev = f"final_p2c_cap8{tag}"
