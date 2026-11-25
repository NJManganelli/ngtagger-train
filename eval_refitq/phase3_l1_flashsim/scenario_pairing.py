"""How strongly are the refitted tracks of one particle correlated across detector scenarios?

Pairs the extraction tables of AAAA, AAAI and IAAA by (event number, L1TTP row) -- the tracking-particle table is the
same in every detector scenario, the event order is not -- and reports, for particles with a prompt track in both
scenarios (pT > 2 GeV, |eta| < 2.4): the rank correlation of the d0 and z0 residuals and of sigma(d0), sigma(z0),
and the share with an identical OT track (must be 1). This decides whether detector-scenario differences per particle
need a joint model (pairs drawn together) or can come from separate draws.

usage: python scenario_pairing.py <file numbers ...>
"""
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

TAB = os.path.expanduser("~/smartpixels/scratch_local/l1flow/flow/tp_tables")
files = [int(x) for x in sys.argv[1:]] or [9, 10]
COLS = ["ids", "tp_row", "tp_pt", "tp_eta", "tp_d0", "tp_z0", "trk_idx", "trk_d0", "trk_z0", "spx_d0", "spx_z0",
        "spx_cov_d0_d0", "spx_cov_z0_z0", "spx_spixLayerHitMask"]


def load(det):
    parts = []
    for f in files:
        z = np.load(os.path.join(TAB, f"{det}_ttbar_f{f:02d}.npz"))
        d = {k: z[k] for k in COLS}
        d["key"] = (d["ids"][:, 2].astype(np.int64) * 100 + f) * 1_000_000 + d["tp_row"].astype(np.int64)
        sel = (d["trk_idx"] >= 0) & (d["tp_pt"] > 2) & (np.abs(d["tp_eta"]) < 2.4)
        parts.append({k: v[sel] for k, v in d.items()})
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


D = {det: load(det) for det in ("AAAA", "AAAI", "IAAA")}
res = {"files": files}
for a, b in (("AAAA", "AAAI"), ("AAAA", "IAAA"), ("AAAI", "IAAA")):
    A, B = D[a], D[b]
    common, ia, ib = np.intersect1d(A["key"], B["key"], return_indices=True)
    r = {"n_pairs": int(len(common)),
         "ot_track_identical_share": float(np.mean((A["trk_d0"][ia] == B["trk_d0"][ib]) & (A["trk_z0"][ia] == B["trk_z0"][ib]))),
         "same_layer_mask_share": float(np.mean(A["spx_spixLayerHitMask"][ia] == B["spx_spixLayerHitMask"][ib]))}
    for q, tr in (("d0", "tp_d0"), ("z0", "tp_z0")):
        ra = A["spx_" + q][ia] - A[tr][ia]
        rb = B["spx_" + q][ib] - B[tr][ib]
        r[f"rank_corr_residual_{q}"] = float(spearmanr(ra, rb).correlation)
        sa, sb = np.sqrt(A[f"spx_cov_{q}_{q}"][ia]), np.sqrt(B[f"spx_cov_{q}_{q}"][ib])
        r[f"rank_corr_sigma_{q}"] = float(spearmanr(sa, sb).correlation)
        # OT residual as the common cause
        ot = A["trk_" + q][ia] - A[tr][ia]
        r[f"rank_corr_residual_{q}_with_OT_residual_{a}"] = float(spearmanr(ra, ot).correlation)
        r[f"rank_corr_residual_{q}_with_OT_residual_{b}"] = float(spearmanr(rb, ot).correlation)
    res[f"{a}_vs_{b}"] = r
print(json.dumps(res, indent=1))
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True)
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "scenario_pairing.json"), "w"),
          indent=1)
