"""Probe: emulated prompt tracklet seeds on a few events (timing and counts)."""
import sys
import time
import numpy as np
import otcommon as C
import ot_chain as OC
import cmssw_kf as KF

OC.set_discs(True, True)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
evs = C.read_events("ttbar", 1, 0, n)
for ev in evs:
    t0 = time.time()
    cp = OC.event_copies(ev["stub"], ev["dtc"])
    t1 = time.time()
    cnt = np.zeros((9, 8), int)
    work = {}
    for s in range(9):
        for sd in OC.active_seeds():
            trs = OC.seed_sector(cp, s, sd, KF.K, work)
            cnt[s, sd] = len(trs)
    t2 = time.time()
    print(ev["id"], "copies", len(cp.row), "copies s", round(t1 - t0, 2), "seeding s", round(t2 - t1, 2))
    print(" per sector", cnt.sum(1), "per seed", cnt.sum(0), "work", work)
