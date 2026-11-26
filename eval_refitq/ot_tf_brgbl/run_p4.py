"""Phase 4 in one lane job: the _OTBRGBL records of the prompt and displaced chains on all 13 files, then point (a)'s
field-corrected reference records for the closure (validation TTbar 8, test TTbar 9, 10, H->tautau 1-5).
Order: validation, test, H->tautau, then training TTbar 1, 2, 3, 5, 7 (TTbar 4, 6 and H->tautau 7, 8 never opened).
  OTF_TAG=_p2c OTF_WIN=5 OTF_CANDS=cands5 OTF_CANDCAP=20 OTF_SLOTCAP_OVERRIDE=D2:8,D4:8 OTF_FINALTAG=_cap8
  OTF_DSEEDS=dseedsP python -B run_p4.py"""
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import otcommon as C  # noqa: E402

FP = os.path.join(C.OUT, "field_pooled_f.npz")
POINT_A = "50,0.3,50.0,1000000000.0"
FILES = C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"] + C.ROLES["train"]
assert not ({("ttbar", 4), ("ttbar", 6), ("htt", 7), ("htt", 8)} & set(FILES))
DISP = {"OTF_DFIT_TAG": "_p4", "OTF_D_FIELD": FP, "OTF_PTRK": "cap8"}


def run(script, *args, env=None):
    t0 = time.time()
    e = dict(os.environ, **(env or {}))
    r = subprocess.run([sys.executable, "-B", os.path.join(HERE, "childwrap.py"), script] + [str(a) for a in args], env=e)
    print(f"run_p4: {script} {' '.join(map(str, args))} {env or ''} exit {r.returncode} in {time.time() - t0:.0f} s",
          flush=True)
    if r.returncode:
        sys.exit(r.returncode)


# the displaced model-set cache: a copy of the baseline's (its model sets do not depend on the field correction)
if not os.path.exists(os.path.join(C.OUT, "fittab_d_p4.pkl")):
    shutil.copyfile(os.path.join(C.OUT, "fittab_d_p3base.pkl"), os.path.join(C.OUT, "fittab_d_p4.pkl"))
R = os.path.join(C.OUT, "rec_OTBRGBL")
# OTF_P4_FORCE=1 remakes this phase's own records (they are replaced, not deleted: the first version, before the chi2
# split, was never handed over)
FORCE = os.environ.get("OTF_P4_FORCE") == "1"
for s, f in FILES:
    if FORCE or not os.path.exists(os.path.join(R, f"prompt_truth_{s}_f{f:02d}.npz")):
        run("rec_prompt.py", s, f)
    if FORCE or not os.path.exists(os.path.join(C.OUT, f"drec_OTBRGBLa_n50_{s}_f{f:02d}.npz")):
        run("dchain.py", "run", s, f, POINT_A, env=dict(DISP, OTF_DREC_TAG="_OTBRGBLa", OTF_DREC_EXT="1"))
    if FORCE or not os.path.exists(os.path.join(R, f"displaced_truth_{s}_f{f:02d}.npz")):
        run("rec_disp.py", s, f)
# point (a) with the field correction in the chain, by the standard machinery (no extended records): the reference
for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
    if not os.path.exists(os.path.join(C.OUT, f"drec_p3waF_n50_{s}_f{f:02d}.npz")):
        run("dchain.py", "run", s, f, POINT_A, env=dict(DISP, OTF_DREC_TAG="_p3waF"))
for g in ("val", "test", "test_htt"):
    run("dchain_eval.py", "final", g, env={"OTF_DREC_TAG": "_p3waF", "OTF_DPICK_FILE": "dpick_p3w.json",
                                           "OTF_DPICK_KEY": "a"})
