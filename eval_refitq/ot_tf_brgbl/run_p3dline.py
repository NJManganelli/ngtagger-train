"""Phase 3, D3: a displaced line and its two working points (PLAN.md phase-3 addendum, part 2). The displaced fit's
settings come from the environment given on the command line (the variant chosen by D2); the prompt side stays the
phase-3 prompt baseline (62 slots, the phase-2 table), so the line measures the displaced fit alone.
  1. the working-point grid on validation TTbar 8 (tau 0.3-0.9, chi2/ndf 3-inf, price 50);
  2. the two points: (a) the highest efficiency at L1TExtTrack's validation fake rate, (b) the lowest fake rate at
     L1TExtTrack's validation efficiency (dchain_eval scan, OTF_DPICK2=1);
  3. each point on validation TTbar 8, test TTbar 9, 10 and H->tautau 1-5 (records drec<L><a|b>_n50_*), evaluated
     (dchain_eval final: efficiency against |d0| and production radius, fakes, duplicates, resolutions) and the
     per-seed-type resolutions against L1TExtTrack (ddiag track + summary).
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8
  OTF_DSEEDS=dseedsP python -B run_p3dline.py <line tag L> [KEY=VALUE ...]
"""
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

L = sys.argv[1]
SET = dict(kv.split("=", 1) for kv in sys.argv[2:])
SET.setdefault("OTF_PTRK", "cap8")          # the cached 62-slot prompt side (run_p3d1.py), the memory guard
GRID = {"OTF_D_TAUS": "0.3,0.4,0.5,0.6,0.7,0.8,0.9", "OTF_D_CGRID": "3,6,10,20,50,1e9", "OTF_D_NTS": "50"}
FILES = C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]      # TTbar 8; TTbar 9, 10; H->tautau 1-5


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **SET, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p3dline: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


print(f"run_p3dline: line {L}, settings {SET}", flush=True)
if not os.path.exists(os.path.join(C.OUT, f"drun{L}_ttbar_f08.json")):
    run("dchain.py", "run", "ttbar", 8, env=dict(GRID, OTF_DREC_TAG=L))
run("dchain_eval.py", "scan", env={"OTF_DREC_TAG": L, "OTF_DPICK2": "1"})
pick = json.load(open(os.path.join(C.OUT, f"dpick{L}.json")))
for key in ("a", "b"):
    ch = pick[f"chosen_{key}"].get("50")
    if ch is None:
        print(f"run_p3dline: point {key} not reached by the grid", flush=True)
        continue
    cfg = f"50,{ch['tau']},{ch['price']},{ch['C']}"
    rec = f"{L}{key}"
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"drec{rec}_n50_{s}_f{f:02d}.npz")):
            run("dchain.py", "run", s, f, cfg, env={"OTF_DREC_TAG": rec})
    for g in ("val", "test", "test_htt"):
        run("dchain_eval.py", "final", g, env={"OTF_DREC_TAG": rec, "OTF_DPICK_FILE": f"dpick{L}.json",
                                               "OTF_DPICK_KEY": key})
    for s, f in FILES:
        if not os.path.exists(os.path.join(C.OUT, f"ddiag{rec}_{s}_f{f:02d}.npz")):
            run("ddiag.py", "track", s, f, env={"OTF_DREC_TAG": rec})
    for g in ("val", "test", "test_htt"):
        run("ddiag.py", "summary", g, env={"OTF_DREC_TAG": rec})
