"""How much of the hybrid's efficiency is lost to its own truncation: the copied hybrid emulation (ot_chain, checked
against CMSSW at 96-98 % identical stub sets) run with its step caps on and off, on the same events, with this study's
particle definition and track-to-particle rule. Caps off keeps the fixed memory sizes (128 per router, 15 per bin,
63 projections per page), which are word widths; the TrackletProcessor 108-step / 127-tracklet and projection-
calculator caps are not emulated in either run.

  python -B hybrid_emul.py <sample> <fnum>   -> out/hybemul_<sample>_fNN.json
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

import otcommon as C
import ot_chain as OC
from seeds_report import prompt_mask

OC.set_discs(True, True)


def main():
    sample, f = sys.argv[1], int(sys.argv[2])
    sd = dict(np.load(os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")))
    pm = prompt_mask(sd, True)
    pk = (sd["p_ev"].astype(np.int64) << 32) | sd["p_idx"].astype(np.int64)
    nev = len(sd["ids"])
    found = {"caps_on": set(), "caps_off": set(), "production": set()}
    fakes = {k: 0 for k in found}
    ntrk = {k: 0 for k in found}
    t0 = time.time()
    for e0 in range(0, nev, 10):
        evs = C.read_events(sample, f, e0, min(e0 + 10, nev), tp_table=False)
        for j, ev in enumerate(evs):
            e = e0 + j
            ci, co = C.stub_credits(ev["stub"])
            for name, caps in (("caps_on", True), ("caps_off", False)):
                cp = OC.event_copies(ev["stub"], ev["dtc"])
                _, dr = OC.run_copies(cp, caps=caps)
                for t in dr:
                    tp = C.track_tp(ci, co, np.array(t.rows, np.int64))
                    ntrk[name] += 1
                    if tp < 0:
                        fakes[name] += 1
                    else:
                        found[name].add((e << 32) | tp)
            m = sd["h_ev"] == e
            for tp in sd["h_tp"][m]:
                ntrk["production"] += 1
                if tp < 0:
                    fakes["production"] += 1
                else:
                    found["production"].add((e << 32) | int(tp))
        print(f"{sample} f{f:02d}: {e0 + len(evs)}/{nev} events, {time.time() - t0:.0f} s", flush=True)
    den = pk[pm]
    res = {k: {"eff": float(np.isin(den, np.array(sorted(v), np.int64)).mean()), "fakes_per_event": fakes[k] / nev,
               "tracks_per_event": ntrk[k] / nev} for k, v in found.items()}
    res["events"] = nev
    res["prompt_particles"] = int(pm.sum())
    json.dump(res, open(os.path.join(C.OUT, f"hybemul_{sample}_f{f:02d}.json"), "w"), indent=1)
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
