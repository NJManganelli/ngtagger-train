"""Phase 3, P2 end: the working point re-picked for the last kept prompt line (PLAN.md phase-3 addendum): a scan of
validation TTbar 8 at price 50 (tau x chi2/ndf grid), the phase-2 rule at the 4-parameter hybrid's validation fake
rate (pick.py, OTF_PICK_REF=hyb4, price 50), then that point on validation TTbar 8, test TTbar 9, 10 and H->tautau 1-5
(test computed once), evaluated against both hybrid references and paired against the baseline and the line.
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 python -B run_p3wp.py <variant>"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

tag = sys.argv[1]
assert os.path.exists(os.path.join(C.OUT, f"fittab_p2c{tag}.pkl")), tag
REFS = "hyb4,hyb4m"                     # hyb4m: the hybrid with the median field correction (reference, not production)


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3wp: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


senv = {"OTF_FIT_TAG": tag, "OTF_FINALTAG": "_cap8", "OTF_SCAN_PRICES": "50"}
if not os.path.exists(os.path.join(C.OUT, f"scan_n50_p2c{tag}_cap8_ttbar_f08.json")):
    run("chain.py", "scan", "ttbar", 8, 50, env=senv)
run("pick.py", 50, env=dict(senv, OTF_PICK_REF="hyb4", OTF_PICK_PRICE="50"))
ch = json.load(open(os.path.join(C.OUT, f"pick_n50_p2c{tag}_cap8_ttbar_f08.json")))["chosen"]
tau, price, cc = ch["tau"], ch["price"], ch["C"]
print(f"run_p3wp: chosen tau {tau} price {price} chi2/ndf < {cc}", flush=True)
# the line's own point (tau 0.6, price 50, chi2/ndf < 30) reuses the line's records; another point gets its own
same = (float(tau), float(price), float(cc)) == (0.6, 50.0, 30.0)
ft = f"_cap8{tag}" if same else f"_cap8{tag}_wp"
print(f"run_p3wp: {'the same point as the line: its records are reused' if same else 'a new point'} ({ft})", flush=True)
wenv = {"OTF_FIT_TAG": tag, "OTF_FINALTAG": ft}
for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
    if not os.path.exists(os.path.join(C.OUT, f"final_p2c{ft}_n50_{s}_f{f:02d}.npz")):
        run("chain_final.py", s, f, 50, tau, price, cc, env=wenv)
for g in ("val", "test", "test_htt"):
    run("evaluate.py", g, 50, env=dict(wenv, OTF_EMU_REFS=REFS))
    run("p3pair.py", g, "final_p2c_cap8", f"final_p2c{ft}")
