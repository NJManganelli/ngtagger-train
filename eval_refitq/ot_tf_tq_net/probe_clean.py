"""Probe (truth-only construction check, no study numbers): which stub-level rule reproduces L1TTrack_genuine?
TTbar 8 (validation), all L1TTrack tracks."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(1, "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl")
import numpy as np, uproot
import tqcommon as C, otcommon as OC
t = uproot.open(C.nano_path("ttbar", 8))["Events"]
cols = ["L1TOTStub_tpIdx", "L1TOTStub_tpIdxInner", "L1TOTStub_tpIdxOuter", "L1TTrack_genuine", "L1TTrack_tpIdx",
        "L1TTrackStub_trackIdx", "L1TTrackStub_otStubIdx"]
res = {"a_tpIdx": [], "b_inner_eq_outer": [], "c_either": [], "gen": [], "tp_same": []}
for e0 in range(0, t.num_entries, 10):
    A = t.arrays(cols, entry_start=e0, entry_stop=min(e0 + 10, t.num_entries), library="np")
    for j in range(len(A["L1TTrack_genuine"])):
        st = np.asarray(A["L1TOTStub_tpIdx"][j], np.int64); ci = np.asarray(A["L1TOTStub_tpIdxInner"][j], np.int64)
        co = np.asarray(A["L1TOTStub_tpIdxOuter"][j], np.int64)
        ti = np.asarray(A["L1TTrackStub_trackIdx"][j], np.int64); so = np.asarray(A["L1TTrackStub_otStubIdx"][j], np.int64)
        gen = np.asarray(A["L1TTrack_genuine"][j], bool); ttp = np.asarray(A["L1TTrack_tpIdx"][j], np.int64)
        for k in range(len(gen)):
            rr = so[ti == k]; tp = OC.track_tp(ci, co, rr)
            res["a_tpIdx"].append(tp != -1 and np.all(st[rr] == tp))
            res["b_inner_eq_outer"].append(tp != -1 and np.all((ci[rr] == tp) & (co[rr] == tp)))
            res["c_either"].append(tp != -1 and np.all((ci[rr] == tp) | (co[rr] == tp)))
            res["gen"].append(gen[k]); res["tp_same"].append(tp == ttp[k])
g = np.array(res["gen"])
print("tracks", len(g), "genuine fraction", g.mean(), "track_tp == L1TTrack_tpIdx", np.mean(res["tp_same"]))
for k in ("a_tpIdx", "b_inner_eq_outer", "c_either"):
    v = np.array(res[k]); print(k, "fraction", round(v.mean(), 4), "agreement with L1TTrack_genuine", round(np.mean(v == g), 5),
                               "rule & not genuine", int((v & ~g).sum()), "genuine & not rule", int((~v & g).sum()))
