"""Phase 2, the like-for-like hybrid reference (coordinator, 23:00): the copied hybrid emulation (ot_chain: seeding,
match processors, track builders, merge duplicate removal, the ported Kalman filter) with all its caps on, and the
Kalman filter in its 5-parameter (canon_v5 posture, the nano's L1TTrack) or 4-parameter (production default, d0 dropped
from the state as KFParamsComb does for nHelixPar = 4) mode.

  python -B hyb4.py <sample> <fnum> <npar>     -> out/hyb<npar>_<sample>_fNN.npz (+ .json closure for npar 5)

Records per output track: event, particle (the study's nano-only track-to-particle rule), (1/R, phi0, tan lambda, z0),
d0, stub count. With npar 5, the closure against the nano's L1TTrack on the same events: production tracks whose exact
stub set the emulation also outputs, and among those the share with identical parameters (float32 equality after the
tracklet LSB floor; phi0 compared modulo 2 pi).
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "hybrid"))
import otcommon as C  # noqa: E402
import ot_chain as OC  # noqa: E402
import cmssw_kf as KF  # noqa: E402

OC.set_discs(True, True)


def main():
    sample, f, npar = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    KF.set_npar(npar)
    nev = C.num_entries(sample, f)
    R = {k: [] for k in ("ev", "tp", "par", "d0", "nstub")}
    clos = {"production_tracks": 0, "same_stubs": 0, "same_stubs_same_params": 0, "emulated_tracks": 0,
            "max_abs_dpar_same_stubs": [0.0] * 5}
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            ci, co = C.stub_credits(ev["stub"])
            cp = OC.event_copies(ev["stub"], ev["dtc"])
            _, dr = OC.run_copies(cp, caps=True)
            emu = {}
            for t in dr:
                rows = np.array(t.rows, np.int64)
                rinv, phi0, tanl, z0, d0 = t.out.track
                R["ev"].append(e); R["tp"].append(C.track_tp(ci, co, rows))
                R["par"].append((rinv, phi0, tanl, z0)); R["d0"].append(d0); R["nstub"].append(len(rows))
                emu[frozenset(rows.tolist())] = np.array([rinv, phi0, tanl, z0, d0], float)
            clos["emulated_tracks"] += len(dr)
            if npar == 5:
                ti, so = (np.asarray(x, np.int64) for x in ev["trkstub"])
                trk = ev["trk"]
                for k in range(len(trk["rInv"])):
                    clos["production_tracks"] += 1
                    key = frozenset(so[ti == k].tolist())
                    if key not in emu:
                        continue
                    clos["same_stubs"] += 1
                    p = np.array([trk["rInv"][k], trk["phi"][k], trk["tanL"][k], trk["z0"][k], trk["d0"][k]], float)
                    dp = emu[key] - p
                    dp[1] = (dp[1] + np.pi) % (2 * np.pi) - np.pi
                    clos["max_abs_dpar_same_stubs"] = [max(a, abs(float(b))) for a, b in
                                                       zip(clos["max_abs_dpar_same_stubs"], dp)]
                    tol = np.abs(p) * 2e-7 + np.array([1e-9, 1e-7, 1e-6, 1e-5, 1e-5])
                    if np.all(np.abs(dp) <= tol):
                        clos["same_stubs_same_params"] += 1
        print(f"hyb{npar} {sample} f{f:02d}: {e0 + len(evs)}/{nev} events, {time.time() - t0:.0f} s", flush=True)
    out = {k: np.asarray(v) for k, v in R.items()}
    out["nev"] = np.array([nev])
    np.savez_compressed(os.path.join(C.OUT, f"hyb{npar}_{sample}_f{f:02d}.npz"), **out)
    if npar == 5:
        n = max(clos["production_tracks"], 1)
        clos["share_same_stubs"] = clos["same_stubs"] / n
        clos["share_same_stubs_same_params"] = clos["same_stubs_same_params"] / max(clos["same_stubs"], 1)
        json.dump(clos, open(os.path.join(C.OUT, f"hyb5_closure_{sample}_f{f:02d}.json"), "w"), indent=1)
        print(json.dumps(clos), flush=True)


if __name__ == "__main__":
    main()
