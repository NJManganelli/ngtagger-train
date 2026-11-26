"""Phase 2, deviation 16: closure of the ported displaced front end (dseedsP) against B3 (dseeds) and L1TExtTrack.

Per seed type: (a) the B3 triplets behind L1TExtTrack's tracks of types 8-11 (all three stubs are seed-layer stubs of
such a track, same event and phi sector) and the share the port keeps (rule: >= 99 %); (b) the seed-stub
reproduction of those tracks by the port (rule: overall >= B3's 98.1 %); (c) the step-budget count.
  python -B dfront_closure.py   -> out/dfront_closure.json
"""
import json
import os

import numpy as np

import otcommon as C
import geom as G
from dispseeds import SEEDS

NAMES = {8: "L2L3L4", 9: "L4L5L6", 10: "L2L3D1", 11: "D1D2L2"}
FILES = C.ROLES["train"] + C.ROLES["val"] + C.ROLES["test"]


def ext_seed_stubs(sample, f):
    import uproot
    t = uproot.open(C.nano_path(sample, f))["Events"]
    a = t.arrays(["L1TExtTrack_seedType", "L1TExtTrack_phiSector", "L1TExtTrackStub_trackIdx",
                  "L1TExtTrackStub_otStubIdx", "L1TOTStub_layer"], library="np")
    out = []
    for e in range(len(a["L1TOTStub_layer"])):
        surf = G.surface_of_layer(np.asarray(a["L1TOTStub_layer"][e], np.int64))
        ti = np.asarray(a["L1TExtTrackStub_trackIdx"][e], np.int64)
        so = np.asarray(a["L1TExtTrackStub_otStubIdx"][e], np.int64)
        for k, sd in enumerate(np.asarray(a["L1TExtTrack_seedType"][e], np.int64)):
            if sd < 8:
                continue
            li, lm, lo, _ = SEEDS[int(sd)]
            rows = so[ti == k]
            out.append((e, int(sd), int(a["L1TExtTrack_phiSector"][e][k]), set(rows[surf[rows] == li].tolist()),
                        set(rows[surf[rows] == lm].tolist()), set(rows[surf[rows] == lo].tolist())))
    return out


def main():
    res = {NAMES[k]: {"behind": 0, "kept": 0, "tracks": 0, "rep_b3": 0, "rep_port": 0} for k in NAMES}
    budget = []
    for s, f in FILES:
        B = np.load(os.path.join(C.OUT, f"dseeds_{s}_f{f:02d}.npz"))
        P = np.load(os.path.join(C.OUT, f"dseedsP_{s}_f{f:02d}.npz"))
        kp = set(zip(P["s_ev"].tolist(), P["s_seed"].tolist(), P["s_sector"].tolist(), P["s_si"].tolist(),
                     P["s_sm"].tolist(), P["s_so"].tolist()))
        # B3 triplets per (event, seed, sector)
        grp = {}
        for e, sd, sec, si, sm, so in zip(B["s_ev"].tolist(), B["s_seed"].tolist(), B["s_sector"].tolist(),
                                          B["s_si"].tolist(), B["s_sm"].tolist(), B["s_so"].tolist()):
            grp.setdefault((e, sd, sec), []).append((si, sm, so))
        for e, sd, sec, ri, rm, ro in ext_seed_stubs(s, f):
            r = res[NAMES[sd]]
            r["tracks"] += 1
            behind = [t for t in grp.get((e, sd, sec), []) if t[0] in ri and t[1] in rm and t[2] in ro]
            r["behind"] += len(behind)
            r["kept"] += sum((e, sd, sec) + t in kp for t in behind)
        for k in NAMES:
            m = B["h_seed"] == k
            res[NAMES[k]]["rep_b3"] += int(B["h_reproduced"][m].sum())
            m = P["h_seed"] == k
            res[NAMES[k]]["rep_port"] += int(P["h_reproduced"][m].sum())
        budget.append(P["tpd_triplets_per_instance"])
        print("closure", s, f, flush=True)
    for v in res.values():
        v["kept_share"] = v["kept"] / max(v["behind"], 1)
        v["rep_b3_share"] = v["rep_b3"] / max(v["tracks"], 1)
        v["rep_port_share"] = v["rep_port"] / max(v["tracks"], 1)
    tot = {k: sum(v[k] for v in res.values()) for k in ("behind", "kept", "tracks", "rep_b3", "rep_port")}
    b = np.concatenate(budget)
    out = {"by_type": res, "overall": {"kept_share": tot["kept"] / max(tot["behind"], 1),
                                       "rep_b3_share": tot["rep_b3"] / max(tot["tracks"], 1),
                                       "rep_port_share": tot["rep_port"] / max(tot["tracks"], 1), **tot},
           "rule_kept_99_per_type": all(v["kept_share"] >= 0.99 for v in res.values()),
           "rule_rep_ge_b3": tot["rep_port"] / max(tot["tracks"], 1) >= 0.981,
           "tpd_instances": int(len(b)), "tpd_over_step_budget": int((b > 10108).sum()),
           "tpd_triplets_q999": float(np.quantile(b, 0.999)), "tpd_triplets_max": int(b.max())}
    json.dump(out, open(os.path.join(C.OUT, "dfront_closure.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
