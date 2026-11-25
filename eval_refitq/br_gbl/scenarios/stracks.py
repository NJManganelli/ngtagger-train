"""tracks_BRGBL of one (angle scenario, quantization scenario): the track-MVA agent's chain code
(track_mva_shared_network/brgbl_chain.py: build, one_file; imported, never modified) run on this scenario's folders,
for the kept trial of a ranker size, on every role file. Output in the agent's format (one npz per file + meta), in
this scenario's folder: <DRB_SCEN_OUT>/tracks_BRGBL/<ranker>/<sample>_f<NN>.npz.
Environment as for the other scenario scripts (DRB_SPLIT=mixed, DRB_QUANT, DRB_ANGLE, DRB_SCEN_OUT, DRB_SCEN_TABLES).

  python -B scenarios/stracks.py --size d3 [--files ttbar:9,htt:5]
Checks: the choice arrays equal this scenario's pcond_choice files (validation and test); the kept estimate equals the
chooser at price 100 on this scenario's stored 9 combinations (scomb_<ranker>_{val,test}.npz).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

import drb                     # the scenario copies first: brgbl_chain then uses them (sys.modules)
import partb                   # noqa: F401
import rank                    # noqa: F401
import build_table             # noqa: F401
import fitc                    # noqa: F401
import fu2                     # noqa: F401
import fu2b                   # noqa: F401
import fu2c                   # noqa: F401
import fu3
import sclus
import window_occupancy       # noqa: F401

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/track_mva_shared_network"))
import brgbl_chain as BC       # noqa: E402
import xgboost as xgb          # noqa: E402

assert BC.drb is drb and BC.partb is partb, "the agent's code must see this scenario's modules"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", default="d3")
    ap.add_argument("--files", default="")
    a = ap.parse_args()
    assert drb.PREFIX == "rkmx"
    partb.SUF = "_g"
    R = json.load(open(os.path.join(drb.OUT, "eval", f"spick_{a.size}.json")))["kept_ranker"]
    files = [(s, int(f)) for s, f in (x.split(":") for x in a.files.split(","))] if a.files else BC.ALL
    assert not any(BC.forbidden(s, f) for s, f in files)
    od = os.path.join(drb.OUT, "tracks_BRGBL", R)
    os.makedirs(od, exist_ok=True)
    t0 = time.time()
    M, T, rmed, info = BC.build()
    models = {si: xgb.Booster(model_file=os.path.join(drb.OUT, "models", f"step2_{R}_g_slots{BC.SLOTS}_{drb.NAME[drb.SURF[si]]}.ubj"))
              for si in partb.INNER}
    for m in models.values():
        m.set_param({"nthread": 3})
    np.savez(os.path.join(od, "model_constants.npz"), sig_noise=M.sig, rmed=rmed)
    checks, kept = {}, {}
    for s, f in files:
        out, choice = BC.one_file(s, f, M, T, models, R, "AAAA")
        np.savez_compressed(os.path.join(od, f"{s}_f{f:02d}.npz"), **out)
        kept[(s, f)] = (out["fit"] - out["ot"], choice)
        print(s, f, "tracks", len(out["fit"]), "seconds", round(time.time() - t0, 1), flush=True)
    ev = os.path.join(drb.OUT, "eval")
    for setn, roles in (("test", ("test", "test_htt")), ("val", ("val", "val_htt"))):
        parts = [x for r_ in roles for x in drb.SPLIT[r_]]
        if not all(x in kept for x in parts):
            continue
        for r_ in roles:
            pth = os.path.join(ev, f"pcond_choice_{R}_g_slots{BC.SLOTS}_{r_}.npz")
            if os.path.exists(pth):
                Zc = np.load(pth)
                for k in Zc.files:
                    if k != "ids":
                        mine = np.concatenate([kept[x][1][k] for x in drb.SPLIT[r_]])
                        checks[f"choice {r_} {k} identical"] = bool(np.array_equal(np.nan_to_num(mine, nan=-7.0), np.nan_to_num(Zc[k], nan=-7.0)))
        cp = os.path.join(ev, f"scomb_{R}_{setn}.npz")
        if os.path.exists(cp):
            Cz = np.load(cp)
            combos = [(Cz[f"c{oa}{ob}_d"], Cz[f"c{oa}{ob}_chi2"], Cz[f"c{oa}{ob}_O"], Cz[f"c{oa}{ob}_used"], Cz[f"c{oa}{ob}_nskip"].astype(float), (oa, ob))
                      for oa in range(3) for ob in range(3)]
            d_ref = fu3.choose(combos, BC.PRICE, 3)[0]
            mine = np.concatenate([kept[x][0] for x in parts])
            checks[f"kept estimate vs the stored combinations at price 100, {setn}: largest |difference|"] = np.nanmax(np.abs(mine - d_ref), axis=0).tolist()
    meta = {"scenario": {"detector": "AAAA", "angle": sclus.scenario()[1], "quantization": sclus.scenario()[0], "tracks": "BRGBL"},
            "ranker": R, "files": files, "checks": checks, "build": {k: v for k, v in info.items() if k != "training_files"},
            "seconds": round(time.time() - t0, 1), "made": time.strftime("%Y-%m-%d %H:%M %Z"),
            "made_with": "track_mva_shared_network/brgbl_chain.py build + one_file, unchanged, on this scenario's folders"}
    json.dump(meta, open(os.path.join(od, "meta_all.json" if not a.files else "meta_part.json"), "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in meta.items() if k != "build"}, indent=1, default=str))


if __name__ == "__main__":
    main()
