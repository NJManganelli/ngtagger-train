"""Phase 2, B3 report: displaced (triplet) seeds per nonant-event, by seed type; genuine fraction; reproduction of
the hybrid's extended tracks of seed types 8-11 (their seed-layer stubs among the emulated seeds); seed acceptance of
the declared displaced particles against |d0|.
  python -B dseeds_report.py  -> out/dseeds_report.json"""
import json
import os

import numpy as np

import otcommon as C
import dchain as DC

NAMES = {8: "L2L3L4", 9: "L4L5L6", 10: "L2L3D1", 11: "D1D2L2"}
D0 = [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
GROUPS = {"sizing (TTbar 1, 2, 3, 5, 7, 8)": C.ROLES["train"] + C.ROLES["val"], "test (TTbar 9, 10)": C.ROLES["test"]}
if os.path.exists(os.path.join(C.OUT, f"{DC.DSEEDS}_htt_f01.npz")):
    GROUPS["second test (H->tautau 1-5)"] = C.ROLES["test_htt"]


def q(x):
    x = np.asarray(x, float)
    return {"mean": round(float(x.mean()), 1), "q99": round(float(np.quantile(x, 0.99)), 1),
            "q999": round(float(np.quantile(x, 0.999)), 1), "max": int(x.max())}


out = {}
for gname, files in GROUPS.items():
    cnts, gen, tot, rep, rep_by, acc_num, acc_den = [], 0, 0, [], {k: [] for k in NAMES}, np.zeros(6), np.zeros(6)
    gen_by_nonant = []
    for s, f in files:
        d = np.load(os.path.join(C.OUT, f"{DC.DSEEDS}_{s}_f{f:02d}.npz"))
        c = d["counts"]                          # [events, 9, 4]
        cnts.append(c.reshape(-1, 4))
        tp = d["s_tp"]
        gen += int((tp >= 0).sum()); tot += len(tp)
        g = np.zeros((c.shape[0], 9), np.int64)
        np.add.at(g, (d["s_ev"][tp >= 0], d["s_sector"][tp >= 0]), 1)
        gen_by_nonant.append(g.ravel())
        rep.append(d["h_reproduced"])
        for k in NAMES:
            rep_by[k].append(d["h_reproduced"][d["h_seed"] == k])
        P = DC.particle_table(s, f)
        pm = DC.loose_particle(P) & (P["p_nstub"] >= 4) & (P["p_nlay"] >= 4) & (np.hypot(P["p_vx"], P["p_vy"]) < 20)
        key = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
        sk = np.unique((d["s_ev"][tp >= 0].astype(np.int64) << 32) | tp[tp >= 0])
        has = np.isin(key, sk)
        b = np.clip(np.searchsorted(D0, np.abs(P["p_d0"]), side="right") - 1, 0, 5)
        np.add.at(acc_den, b[pm], 1)
        np.add.at(acc_num, b[pm], has[pm].astype(float))
    C4 = np.concatenate(cnts)
    allc = C4.sum(1)
    R = np.concatenate(rep)
    out[gname] = {"nonant_events": int(len(allc)), "seeds_per_nonant_event": q(allc),
                  "by_type": {NAMES[k]: q(C4[:, k - 8]) for k in NAMES},
                  "genuine_per_nonant_event_mean": round(float(np.concatenate(gen_by_nonant).mean()), 1),
                  "genuine_fraction": round(gen / max(tot, 1), 4),
                  "hybrid_ext_triplet_tracks": int(len(R)), "reproduced": round(float(R.mean()), 4) if len(R) else None,
                  "reproduced_by_type": {NAMES[k]: (round(float(np.concatenate(v).mean()), 4) if len(np.concatenate(v))
                                                    else None, int(len(np.concatenate(v)))) for k, v in rep_by.items()},
                  "seed_acceptance_vs_absd0": {"edges_cm": D0, "particles": acc_den.astype(int).tolist(),
                                               "with_genuine_triplet_seed": (acc_num / np.maximum(acc_den, 1)).round(4).tolist()}}
json.dump(out, open(os.path.join(C.OUT, f"{DC.DSEEDS}_report.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
