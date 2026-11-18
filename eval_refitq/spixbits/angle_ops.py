"""How much WORK the refit's two-layer hit choice does with both SmartPixels angles, with one, with none (physicist,
2026-11-17: the computational impact of the angles, not only the resolution).

  python angle_ops.py [--files 5 7] [--scen AAAA AAAI IAAA] --out DIR

Counts operations of the Python replay of refit version 3 (replay/arms.py: _tree2_step, _cands, _apply, _tree2_commit;
the same structure as SmartPixelsRefitV3.cc Engine::run / candidates / apply) for the four quantization scenarios at
unquantized positions: both angles (network_float), SmartPixels beta only (bending_float), SmartPixels alpha only
(down_beta_notsent), no angles (positions_only_float), on the SAME outer-tracker tracks of the prompt collection.
The replay itself is not edited: its three functions are wrapped here for the duration of the run, the wrappers only
count and then call the originals (results are unchanged).
Per (track, visit step) = per crossing of a surface by a track:
  copies            copies of the track visiting the surface (1; up to 3 while a two-layer window is open: best,
                    runner-up, skip)
  window (kept)     clusters inside the position window of the copy that is kept in the end
  ranked            clusters inside the position windows summed over the visiting copies = ranking chi2 evaluations
  gate chi2         the two-layer chi2 of best and runner-up per copy (at most 2 per copy)
  applied           clusters applied to a copy (best on the track, runner-up on its copy)
  scalar updates    scalar Kalman updates of the applied clusters: 2 positions + the angles in use and usable
Per track: the sums, the second-layer values compared when its windows are committed (2 per pending copy), accepted hits.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import numpy as np

import ext_scan as XS
import run_scan as RS

CASES = {"both angles": "network_float", "SmartPixels beta only": "bending_float", "SmartPixels alpha only": "down_beta_notsent",
         "no angles": "positions_only_float"}
NS = 16
CNT = {}


def reset(n):
    for k in ("copies", "ranked", "gate", "applied", "scalar"):
        CNT[k] = np.zeros((n, NS), np.int32)
    CNT["combos"] = np.zeros(n, np.int32)


def wrap(AR):
    cands0, apply0, commit0 = AR._cands, AR._apply, AR._tree2_commit

    def cands(arm, st, j, t, S, ctx, geo, tools, kpt, cfg):
        got = cands0(arm, st, j, t, S, ctx, geo, tools, kpt, cfg)
        np.add.at(CNT["copies"], (st.o[t], j), 1)
        if got is not None:
            X = got[0]
            np.add.at(CNT["ranked"], (st.o[X["t"]], j), X["ncand"])
            np.add.at(CNT["gate"], (st.o[X["t"]], j), np.minimum(X["ncand"], 2))
        return got

    def apply(arm, st, j, t, mi, ci, h0, J, gr, ctx, geo, tools, path, S):
        if len(t):
            _, _, has = AR.measurements(ctx, geo, ci, mi, h0[:, 2], h0[:, 3], arm, tools)
            ud = AR.angle_dims(arm, "update", geo["surface"][mi], has)
            np.add.at(CNT["applied"], (st.o[t], j), 1)
            np.add.at(CNT["scalar"], (st.o[t], j), 2 + ud.sum(1))
        return apply0(arm, st, j, t, mi, ci, h0, J, gr, ctx, geo, tools, path, S)

    def commit(arm, st, idx, x2):
        if x2 is not None:
            np.add.at(CNT["combos"], st.o[idx], 2)
        return commit0(arm, st, idx, x2)

    AR._cands, AR._apply, AR._tree2_commit = cands, apply, commit


def stats(v):
    v = np.asarray(v, np.float64)
    return {"mean": float(v.mean()), "p50": float(np.quantile(v, 0.5)), "p99": float(np.quantile(v, 0.99)), "p999": float(np.quantile(v, 0.999)),
            "max": float(v.max()), "n": int(len(v))} if len(v) else None


def main():
    import study as ST
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", type=int, nargs="+", default=[5, 7])
    ap.add_argument("--scen", nargs="+", default=list(ST.SCENARIOS))
    ap.add_argument("--out", required=True)
    ap.add_argument("--nev", type=int, default=None, help="development: the first events of each file only")
    a = ap.parse_args()
    XS.VERSION = "p2"                       # the prompt collection
    XS.use_collection()
    S = RS.Study()
    EM, AR, CM = S.EM, S.AR, S.CM
    wrap(AR)
    reg = json.load(open(Path(XS.ROOTS["p2"]) / "arms.json"))          # the registry frozen with the prompt scan
    specs = {x["name"]: x["spec"] for x in reg["arms"]}
    res = {}
    for scen in a.scen:
        per = {c: {k: [] for k in ("copies", "window_kept", "ranked", "gate", "applied", "scalar", "trk_ranked", "trk_gate", "trk_scalar", "trk_combos",
                                   "trk_accepted", "trk_crossings", "trk_copies_max")} for c in CASES}
        t0 = time.time()
        for f in a.files:
            path = XS.input_path(scen, f)
            cfg = CM.producer_config(path)
            S.cfg = cfg
            tools = ST.tools(cfg)
            keys = AR.OP._keys(str(path))
            br = list(dict.fromkeys(AR.branches(path) + ["run", "luminosityBlock", "event"]
                                    + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
            for _, A in CM.iterate(path, br, chunk=10, nev=a.nev):
                ctx = AR.prepare(A, S.geo)
                B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
                for case, name in CASES.items():
                    spec = specs[name]
                    reset(ctx["ntrk"])
                    out = AR.run_arm(EM.emulate(ctx, B, spec, S.LT), S.geo, cfg, scen, RS.build_arm(AR, cfg, name, spec), S.tools_for(tools, spec))
                    vis = CNT["copies"] > 0
                    acc = out["rec"]["acc"] & out["refit"][:, None]
                    P = per[case]
                    for k in ("copies", "ranked", "gate", "applied", "scalar"):
                        P[k].append(CNT[k][vis])
                    P["window_kept"].append(out["rec"]["ncand"][out["rec"]["visited"]])
                    trk = vis.any(1)
                    for k, v in (("trk_ranked", CNT["ranked"].sum(1)), ("trk_gate", CNT["gate"].sum(1)), ("trk_scalar", CNT["scalar"].sum(1)),
                                 ("trk_combos", CNT["combos"]), ("trk_accepted", acc.sum(1)), ("trk_crossings", vis.sum(1)),
                                 ("trk_copies_max", CNT["copies"].max(1))):
                        P[k].append(v[trk])
        res[scen] = {c: {k: stats(np.concatenate(v)) for k, v in P.items()} for c, P in per.items()}
        print(scen, f"{time.time() - t0:.0f} s", {c: round(res[scen][c]["ranked"]["mean"], 3) for c in CASES}, flush=True)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    json.dump({"what": __doc__.split("\n")[0], "files": a.files, "collection": "prompt", "quantization_scenarios": CASES, "detector_scenarios": res},
              open(out / "angle_ops.json", "w"), indent=1)


if __name__ == "__main__":
    main()
