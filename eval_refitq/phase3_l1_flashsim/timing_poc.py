"""Time the generation chain of the proof of concept (efficiency trees, mask trees, sigma regression, flow) per event."""
import os, pickle, sys, time
os.environ["POC_MODE"] = "eval"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import poc_stage_a as P
ck = pickle.load(open(os.path.join(P.OUT, "models.pkl"), "rb"))
generate, _ = P.main(ck)
d = P.load("ttbar", P.TEST_FILES)
nev = len(np.unique(d["evkey"]))
pe = P.eff_pop(d)
t0 = time.time(); x = P.gen_features(d); t_feat = time.time() - t0
t0 = time.time(); p = ck["eff"].predict_proba(x[pe])[:, 1]; t_eff = time.time() - t0
s_ = P.trk_pop(d)
t0 = time.time(); generate(d, s_); t_gen = time.time() - t0
print(f"events {nev}; particles (pT>1.5, |eta|<2.5) {pe.sum()}; tracks generated {s_.sum()}")
print(f"per event: features {1e3*t_feat/nev:.1f} ms, efficiency {1e3*t_eff/nev:.1f} ms, mask+sigma+flow {1e3*t_gen/nev:.1f} ms (2 threads, CPU)")
