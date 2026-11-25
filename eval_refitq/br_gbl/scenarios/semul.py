"""What the chip sends, per cluster, in the four quantization scenarios (spixbits emulate.base + emulate, registry
arms.json), for one part (20 events) of one canon_v5 AAAA file. Plan: doc-archive/br-gbl/ANGLE_QUANT_PLAN.md.

  python -B scenarios/semul.py <ttbar|htt> <fnum> <part 0-4>   -> scenarios/clusters/<sample>_f<NN>_p<part>.npz
  python -B scenarios/semul.py geometry                        -> scenarios/clusters/geometry.npz

Arrays run over every cluster of the part's events in the nano's flattened order of L1TSmartPixelsCluster (every
cluster is on one of the chain's 8 surfaces; checked). Stored compactly; the nano itself holds the float positions,
today's angles and has-flags:
  mi (int16 module index), sgn (int8: orientation of the nano's global direction against cot a x + cot b y + n),
  dlx_4744, dlx_4444, dly_q (float16, cm): quantized minus float local x / y (CMS frame; local y is the same in both),
  a_net, b_net (float32: network-float local cot alpha / beta, CMS), ha_net, hb_net,
  a_q4, b_q4 (float16: the 4-bit decoded values, identical in trunc4744 and trunc4444; checked), ha_q4, hb_q4,
  sent_pt, sent_random (the cap of three per 2.4 mm sub-area: pT-ranked; random by the cluster hash).
"""
from __future__ import annotations

import gc
import json
import os
import sys
import time

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.expanduser("~/smartpixels/ngtagger-train-brgbl/eval_refitq/spixbits"))
import run_scan as RS            # noqa: E402
import emulate as EM             # noqa: E402
from study import AR, CM         # noqa: E402

OUTS = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios"
CANON = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
SURF = (1, 2, 3, 4, 11, 12, 13, 14)
ARMS = {"truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
ALLOWED = {("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)} | {("htt", f) for f in (1, 2, 3, 4, 5)}
PART = 20
COLS = {"mi": np.int16, "sgn": np.int8, "dlx_4744": np.float16, "dlx_4444": np.float16, "dly_q": np.float16,
        "a_net": np.float32, "b_net": np.float32, "ha_net": bool, "hb_net": bool, "a_q4": np.float16, "b_q4": np.float16,
        "ha_q4": bool, "hb_q4": bool, "sent_pt": bool, "sent_random": bool}


def path_of(sample, f):
    assert (sample, f) in ALLOWED, f"{sample} {f} is not a role file of this study (TTbar 4, 6 and H->tautau 7, 8 are never read)"
    return f"{CANON}/spstudy_AAAA_f{f:02d}_100ev.root" if sample == "ttbar" else f"{CANON}/htt/spstudy_AAAA_htt_f{f:02d}.root"


def main():
    os.makedirs(os.path.join(OUTS, "clusters"), exist_ok=True)
    S = RS.Study()
    if sys.argv[1] == "geometry":
        g = S.geo
        np.savez_compressed(os.path.join(OUTS, "clusters", "geometry.npz"), **{k: np.asarray(g[k]) for k in ("origin", "ex", "ey", "ez")})
        return
    sample, f, part = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    path = path_of(sample, f)
    t = uproot.open(path)["Events"]
    nent = t.num_entries
    e0, e1 = part * PART, min((part + 1) * PART, nent)
    if e0 >= nent:
        print("no events in part", part, flush=True)
        return
    ncl = ak.to_numpy(ak.num(t["L1TSmartPixelsCluster_surface"].array(entry_start=e0, entry_stop=e1)))
    ntot = int(ncl.sum())
    O = {k: np.zeros(ntot, dt) for k, dt in COLS.items()}
    reg = {x["name"]: x for x in json.load(open(RS.HERE / "arms.json"))["arms"]}
    keys = AR.OP._keys(path)
    extra = ["surface", "globalClusterPhi", "globalClusterCotTheta", "localCotAlpha", "localCotBeta"]
    br = list(dict.fromkeys(AR.branches(path) + ["run", "luminosityBlock", "event"]
                            + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")
                            + ["L1TSmartPixelsCluster_" + c for c in extra]))
    t0 = time.time()
    checks = {"all_on_chain_surfaces_with_module": True, "q4_angles_4744_equal_4444": True, "ly_4744_equal_4444": True,
              "nano_order": True}
    geo = S.geo
    pos, nev = 0, 0
    for start, A in CM.iterate(path, br, chunk=2):
        if start < e0:
            del A
            continue
        if start >= e1:
            break
        ctx = AR.prepare(A, S.geo)
        K = ctx["K"]
        surf = ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_surface"]))
        n = len(surf)
        mi = K["mi"]
        checks["nano_order"] &= bool(n == len(K["detId"]) and np.array_equal(ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_localX"])), K["localX"]))
        checks["all_on_chain_surfaces_with_module"] &= bool(np.isin(surf, SURF).all() and (mi >= 0).all())
        B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
        Q = {sc: EM.emulate(ctx, B, reg[arm]["spec"], S.LT)["K"] for sc, arm in ARMS.items()}
        m = np.maximum(mi, 0)
        gphi = ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_globalClusterPhi"])).astype(np.float64)
        gcot = ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_globalClusterCotTheta"])).astype(np.float64)
        dn = np.nan_to_num(np.stack([np.cos(gphi), np.sin(gphi), gcot], 1))
        d = K["localCotAlpha"][:, None] * geo["ex"][m] + K["localCotBeta"][:, None] * geo["ey"][m] + geo["ez"][m]
        sl = slice(pos, pos + n)
        O["mi"][sl] = mi
        O["sgn"][sl] = np.where(np.einsum("ij,ij->i", d, dn) < 0, -1, 1)
        O["dlx_4744"][sl] = Q["trunc4744"]["localX"] - K["localX"]
        O["dlx_4444"][sl] = Q["trunc4444"]["localX"] - K["localX"]
        O["dly_q"][sl] = Q["trunc4744"]["localY"] - K["localY"]
        O["a_net"][sl], O["b_net"][sl] = Q["truncfloat"]["localCotAlpha"], Q["truncfloat"]["localCotBeta"]
        O["ha_net"][sl], O["hb_net"][sl] = Q["truncfloat"]["hasAlpha"] > 0, Q["truncfloat"]["hasBeta"] > 0
        O["a_q4"][sl], O["b_q4"][sl] = Q["trunc4744"]["localCotAlpha"], Q["trunc4744"]["localCotBeta"]
        O["ha_q4"][sl], O["hb_q4"][sl] = Q["trunc4744"]["hasAlpha"] > 0, Q["trunc4744"]["hasBeta"] > 0
        O["sent_pt"][sl], O["sent_random"][sl] = B["sent_pt"], B["sent"]
        checks["q4_angles_4744_equal_4444"] &= bool(np.array_equal(Q["trunc4744"]["localCotAlpha"], Q["trunc4444"]["localCotAlpha"])
                                                    and np.array_equal(Q["trunc4744"]["localCotBeta"], Q["trunc4444"]["localCotBeta"]))
        checks["ly_4744_equal_4444"] &= bool(np.array_equal(Q["trunc4744"]["localY"], Q["trunc4444"]["localY"]))
        pos += n
        nev += len(A)
        del ctx, K, B, Q, A, d, dn, gphi, gcot
        gc.collect()
    assert pos == ntot and nev == e1 - e0, (pos, ntot, nev, e0, e1)
    out = dict(O, entry_start=np.int64(e0), entry_stop=np.int64(e1), n_per_event=ncl.astype(np.int32))
    np.savez_compressed(os.path.join(OUTS, "clusters", f"{sample}_f{f:02d}_p{part}.npz"), **out)
    info = {"file": f"{sample} {f} part {part}", "entries": [e0, e1], "clusters": ntot, "checks": checks,
            "sent_pt_share": float(O["sent_pt"].mean()), "sent_random_share": float(O["sent_random"].mean()),
            "max_abs_dlx_4744_um": float(np.abs(O["dlx_4744"].astype(np.float32)).max() * 1e4),
            "max_abs_dlx_4444_um": float(np.abs(O["dlx_4444"].astype(np.float32)).max() * 1e4),
            "max_abs_dly_um": float(np.abs(O["dly_q"].astype(np.float32)).max() * 1e4), "seconds": round(time.time() - t0, 1)}
    json.dump(info, open(os.path.join(OUTS, "clusters", f"{sample}_f{f:02d}_p{part}.json"), "w"), indent=1)
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    main()
