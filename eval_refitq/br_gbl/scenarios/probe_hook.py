"""Check of the scenario hook on 3 events of TRAINING file TTbar 1: per scenario, what changes against the nano.
Also the recompute path for the reference (forced) against the nano's own columns."""
import json
import os
import sys

import numpy as np
import uproot

os.environ.setdefault("DRB_SCEN_OUT", "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/probe_tmp")
os.environ.setdefault("DRB_SCEN_TABLES", "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios/probe_tmp/tables")
import drb   # noqa: E402,F401
import sclus  # noqa: E402

t = uproot.open("/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f01_100ev.root")["Events"]
cols = ["globalR", "globalPhi", "globalZ", "surface", "globalClusterPhi", "globalClusterCotTheta", "tpIdx"] + list(sclus.LOCAL_BR)
A = t.arrays(["L1TSmartPixelsCluster_" + c for c in cols], entry_stop=3)
out = {}
for q in sclus.QUANTS:
    for a in sclus.ANGLES:
        os.environ["DRB_QUANT"], os.environ["DRB_ANGLE"] = q, a
        forced = (q, a) == ("notruncfloat", "both-angles")
        if forced:
            sclus.is_reference = lambda: False
        H = sclus.Hook("ttbar", 1)
        st = {"dpos_rms_um": [], "dphi_dir_rms": [], "dcot_rms": [], "nan_phi": [], "nan_cot": [], "unsent": [], "dphi_q99": []}
        for e in range(3):
            cl = {c: np.asarray(A["L1TSmartPixelsCluster_" + c][e]) for c in cols}
            o = H.apply(cl, e)
            p0 = np.stack([cl["globalR"] * np.cos(cl["globalPhi"]), cl["globalR"] * np.sin(cl["globalPhi"]), cl["globalZ"]], 1)
            p1 = np.stack([o["globalR"] * np.cos(o["globalPhi"]), o["globalR"] * np.sin(o["globalPhi"]), o["globalZ"]], 1)
            st["dpos_rms_um"].append(float(np.sqrt(np.mean(np.sum((p1 - p0) ** 2, 1))) * 1e4))
            dph = np.angle(np.exp(1j * (o["globalClusterPhi"] - cl["globalClusterPhi"])))
            st["dphi_dir_rms"].append(float(np.sqrt(np.nanmean(dph ** 2))) if np.isfinite(dph).any() else None)
            st["dphi_q99"].append(float(np.nanquantile(np.abs(dph), 0.99)) if np.isfinite(dph).any() else None)
            dc = o["globalClusterCotTheta"] - cl["globalClusterCotTheta"]
            st["dcot_rms"].append(float(np.sqrt(np.nanmean(np.clip(dc, -5, 5) ** 2))) if np.isfinite(dc).any() else None)
            st["nan_phi"].append(float(np.isnan(o["globalClusterPhi"]).mean()))
            st["nan_cot"].append(float(np.isnan(o["globalClusterCotTheta"]).mean()))
            st["unsent"].append(float((o["surface"] < 0).mean()))
        if forced:
            del sclus.is_reference
            import importlib
            importlib.reload(sclus)
        out[f"{a} | {q}{' (forced recompute)' if forced else ''}"] = {k: (np.round(np.mean([x for x in v if x is not None]), 5) if any(x is not None for x in v) else None) for k, v in st.items()}
print(json.dumps({k: {a: (float(b) if b is not None else None) for a, b in v.items()} for k, v in out.items()}, indent=1))
