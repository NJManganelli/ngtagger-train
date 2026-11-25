"""Probe (one chunk of 10 events, TTbar training file 1): (1) the spixbits cluster arrays are the nano cluster table
in the same order; (2) the module frames of barrel and disc modules; (3) the nano's global cluster direction from the
local angles and the module frame; (4) what the four quantization scenarios change.   python -B probe_frames.py"""
import json
import os
import sys

import awkward as ak
import numpy as np

sys.path.insert(0, os.path.expanduser("~/smartpixels/ngtagger-train-brgbl/eval_refitq/spixbits"))
import run_scan as RS          # noqa: E402
import emulate as EM           # noqa: E402
from study import AR, CM       # noqa: E402

SPECS = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
path = "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f01_100ev.root"
S = RS.Study()
reg = {x["name"]: x for x in json.load(open(RS.HERE / "arms.json"))["arms"]}
keys = AR.OP._keys(path)
extra = ["globalR", "globalPhi", "globalZ", "surface", "globalClusterPhi", "globalClusterCotTheta", "localX", "localY",
         "localCotAlpha", "localCotBeta", "hasAlpha", "hasBeta", "detId", "tpIdx"]
br = list(dict.fromkeys(AR.branches(path) + ["run", "luminosityBlock", "event"]
                        + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")
                        + ["L1TSmartPixelsCluster_" + c for c in extra]))
out = {}
for start, A in CM.iterate(path, br, chunk=5):
    ctx = AR.prepare(A, S.geo)
    K = ctx["K"]
    N = {c: ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_" + c])) for c in extra}
    out["n_K"], out["n_nano"] = int(len(K["detId"])), int(len(N["detId"]))
    out["same_order"] = {c: bool(np.array_equal(K[c], N[c])) for c in ("detId", "localX", "localY") if c in K}
    out["K_keys"] = sorted(K.keys())[:80]
    geo = S.geo
    mi = K["mi"]
    m = np.maximum(mi, 0)
    ex, ey, ez, org = geo["ex"][m], geo["ey"][m], geo["ez"][m], geo["origin"][m]
    pos = org + K["localX"][:, None] * ex + K["localY"][:, None] * ey
    R = np.hypot(pos[:, 0], pos[:, 1])
    out["pos_check_max_abs_cm"] = {"R": float(np.nanmax(np.abs(R - N["globalR"])[mi >= 0])),
                                   "Z": float(np.nanmax(np.abs(pos[:, 2] - N["globalZ"])[mi >= 0]))}
    # module frames relative to (phi-hat, r-hat, z-hat) at the module origin
    ph = np.arctan2(org[:, 1], org[:, 0])
    phat = np.stack([-np.sin(ph), np.cos(ph), 0 * ph], 1)
    rhat = np.stack([np.cos(ph), np.sin(ph), 0 * ph], 1)
    zhat = np.tile([0.0, 0.0, 1.0], (len(ph), 1))
    fr = {}
    for nm, sel in (("barrel", N["surface"] < 10), ("disc", N["surface"] > 10)):
        s = sel & (mi >= 0)
        fr[nm] = {ax: {b: float(np.median(np.abs(np.einsum("ij,ij->i", v[s], w[s])))) for b, w in (("phi", phat), ("r", rhat), ("z", zhat))}
                  for ax, v in (("ex", ex), ("ey", ey), ("ez", ez))}
    out["frame_|cos|_median"] = fr
    # direction from local angles: d = cotA ex + cotB ey + ez, sign so that it points away from the origin
    ok = (mi >= 0) & (N["hasAlpha"] > 0) & (N["hasBeta"] > 0)
    d = N["localCotAlpha"][:, None] * ex + N["localCotBeta"][:, None] * ey + ez
    sgn = np.sign(np.einsum("ij,ij->i", d, pos))
    d = d * sgn[:, None]
    phid = np.arctan2(d[:, 1], d[:, 0])
    cot = d[:, 2] / np.hypot(d[:, 0], d[:, 1])
    dphi = np.angle(np.exp(1j * (phid - N["globalClusterPhi"])))
    out["dir_check"] = {"n": int(ok.sum()), "phi_max_abs": float(np.nanmax(np.abs(dphi[ok]))),
                        "cot_max_abs": float(np.nanmax(np.abs(cot - N["globalClusterCotTheta"])[ok])),
                        "phi_q99": float(np.nanquantile(np.abs(dphi[ok]), 0.99)),
                        "cot_q99": float(np.nanquantile(np.abs(cot - N["globalClusterCotTheta"])[ok], 0.99)),
                        "nano_dir_nan_when_no_angle": float(np.isnan(N["globalClusterPhi"][(N["hasAlpha"] == 0)]).mean()) if (N["hasAlpha"] == 0).any() else None,
                        "share_no_alpha": float((N["hasAlpha"] == 0).mean()), "share_no_beta": float((N["hasBeta"] == 0).mean())}
    # sensitivity on discs: d(globalPhi_dir)/d(cotA) and d/d(cotB)
    B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT)
    q = {}
    for sc, arm in SPECS.items():
        Q = EM.emulate(ctx, B, reg[arm]["spec"], S.LT)
        KQ = Q["K"]
        sent = Q["kkey"] >= 0 if "kkey" in Q else np.ones(len(mi), bool)
        base_sent = ctx["kkey"] >= 0
        q[sc] = {"sent_share_of_IT": float((sent & (mi >= 0)).sum() / max((base_sent & (mi >= 0)).sum(), 1)),
                 "dlocalX_rms_um": float(np.sqrt(np.nanmean((KQ["localX"] - K["localX"])[mi >= 0] ** 2)) * 1e4),
                 "dlocalY_rms_um": float(np.sqrt(np.nanmean((KQ["localY"] - K["localY"])[mi >= 0] ** 2)) * 1e4),
                 "dcotA_rms": float(np.sqrt(np.nanmean(((KQ["localCotAlpha"] - K["localCotAlpha"])[ok]) ** 2))),
                 "dcotB_rms": float(np.sqrt(np.nanmean(((KQ["localCotBeta"] - K["localCotBeta"])[ok]) ** 2))),
                 "hasAlpha_share": float((KQ["hasAlpha"] > 0)[mi >= 0].mean()), "hasBeta_share": float((KQ["hasBeta"] > 0)[mi >= 0].mean())}
    out["scenarios"] = q
    out["ctx_kkey_all_IT_sent_base"] = float(((ctx["kkey"] >= 0) | (mi < 0)).mean())
    break
print(json.dumps(out, indent=1))
