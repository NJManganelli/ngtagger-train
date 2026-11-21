"""The head-level implementation check of the quantization scenarios stored simultaneously in the CMSSW nano
(doc-archive/four-variant-embedding/PLAN.md section 4, head level, implementation, material): on a study-tier nano
made with the heads' TEST-ONLY inputs (smartPixelsNanoParams(process, quantTestOutputs=True)), per quantization
scenario,
- the Python feature builder (heads.matrix, trackmva.features) on the same stored columns gives the written inputs
  bit for bit in float32 (100 % of tracks): the OT columns of L1TTrack, the scenario's track table, the seven hit
  aggregates (trackmva.hit_aggregates on the refit-hit table, or the slim set's columns), inputs 25-27 in the "hitsum"
  definition (the float32 sum left to right of the stored per-hit increments, or the slim set's columns) and input 28
  -999;
- the Python evaluation of the models (heads.Heads) on the written inputs gives the written outputs within
  1e-5 x max(1, |value|).

  python cmssw_heads_implementation.py <study-tier nano> [--heads <npz dir>] [--out result.json]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import awkward as ak
import numpy as np

SCEN = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
HEADS_DIR = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2/heads/per_quantization_enlarged"
HEAD_OUT = ("clean", "d0", "z0", "tanl", "rinv", "phi")
SLIM_AGG = {"h_nangle": "spixHitNAngle", "h_chi2_angle_per_cl": "spixHitChi2AnglePerCl",
            "h_chi2_pos_per_hit": "spixHitChi2PosPerHit", "h_mean_wmult": "spixHitMeanWindowMult",
            "h_max_angle_pull": "spixHitMaxAnglePull", "h_second_angle_pull": "spixHitSecondAnglePull",
            "h_max_pos_pull": "spixHitMaxPosPull"}
TOT = ("X", "Y", "Alpha")


def suffix(q):
    return "" if q == "notruncfloat" else q[:1].upper() + q[1:]


def hitsum(hits, g, n):
    """Inputs 25-27 of the "hitsum" definition: the float32 sum, left to right in the table's (visit) order."""
    out = {c: np.zeros(n, np.float32) for c in TOT}
    for i in np.flatnonzero(hits["hitAccepted"] > 0):
        for c in TOT:
            out[c][g[i]] = np.float32(out[c][g[i]] + np.float32(hits[f"chi2Inc{c}"][i]))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nano")
    ap.add_argument("--heads", default=str(HEADS_DIR))
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    import uproot
    import heads as HD
    import study as ST          # puts the replay modules (common) on the path
    from ngtagger.train import trackmva as TM
    CM = ST.CM
    CM.set_collection("prompt")
    HD.expect_collection("prompt")
    ev = uproot.open(a.nano)["Events"]
    keys = set(ev.keys())
    A = ev.arrays(list(dict.fromkeys(HD.nano_branches(keys))))
    base = HD.stored_columns(A)
    mask = CM.mask_of(CM.producer_config(a.nano))
    res = {"nano": a.nano, "detector_scenario": mask, "scenarios": {}}
    ok = True
    for q, key in SCEN.items():
        t = "L1TSmartPixelsTrack" + suffix(q)
        feat = [f"{t}_head_feature{i}" for i in range(38)]
        if not all(c in keys for c in feat):
            res["scenarios"][q] = {"absent": "no TEST-ONLY head inputs"}
            ok = False
            continue
        C = ev.arrays(feat + [f"{t}_head_{h}" for h in HEAD_OUT] + [f"{t}_{c}" for c in TM.REFIT_COLS])
        T = {k: v for k, v in base.items() if k.startswith("b_")}
        T.update({"r_" + c: ak.to_numpy(ak.flatten(C[f"{t}_{c}"])).astype(np.float64) for c in TM.REFIT_COLS})
        n = len(T["r_pt"])
        if q == "notruncfloat":
            hn = "L1TSmartPixelsRefitHit"
            H = ev.arrays([f"{hn}_{c}" for c in TM.HIT_COLS])
            nh = ak.to_numpy(ak.num(H[f"{hn}_trackIdx"]))
            ntrk = ak.to_numpy(ak.num(C[f"{t}_pt"]))
            off = np.concatenate([[0], np.cumsum(ntrk)[:-1]])
            g = np.repeat(off, nh) + ak.to_numpy(ak.flatten(H[f"{hn}_trackIdx"])).astype(np.int64)
            hits = {c: ak.to_numpy(ak.flatten(H[f"{hn}_{c}"])) for c in TM.HIT_COLS if c != "trackIdx"}
            T.update(TM.hit_aggregates({c: v.astype(np.float64) for c, v in hits.items()}, g, n))
            tot = hitsum(hits, g, n)
        else:
            S = ev.arrays([f"{t}_{c}" for c in SLIM_AGG.values()] + [f"{t}_spixChi2Inc{c}TotHitSum" for c in TOT])
            T.update({h: ak.to_numpy(ak.flatten(S[f"{t}_{c}"])).astype(np.float64) for h, c in SLIM_AGG.items()})
            tot = {c: ak.to_numpy(ak.flatten(S[f"{t}_spixChi2Inc{c}TotHitSum"])) for c in TOT}
        refit = T["r_spixRefitPerformed"] > 0
        for c in TOT:
            T[f"r_spixChi2Inc{c}Tot"] = np.where(refit, tot[c].astype(np.float64), T[f"r_spixChi2Inc{c}Tot"])
        T["r_spixChi2ITAtOT"] = np.full(n, HD.MISSING)
        T["b_nmiss_interior"] = base["b_nmiss_interior"]
        X_py, names = HD.matrix(T)
        X_cm = np.column_stack([ak.to_numpy(ak.flatten(C[c])) for c in feat]).astype(np.float32)
        same = (X_py == X_cm) | (np.isnan(X_py) & np.isnan(X_cm))
        heads = HD.Heads.from_npz(Path(a.heads) / f"{key}_{mask}.npz", mask)
        m = heads.margins(X_cm, T["r_d0"])
        o_py = np.column_stack([1 / (1 + np.exp(-m[:, 0])), m[:, 1:]])
        o_cm = np.column_stack([ak.to_numpy(ak.flatten(C[f"{t}_head_{h}"])) for h in HEAD_OUT]).astype(np.float64)
        within = np.abs(o_cm - o_py) <= 1e-5 * np.maximum(1.0, np.abs(o_py))
        r = {"tracks": int(n), "share_inputs_bit_identical": float(same.all(1).mean()),
             "inputs_differing": {f"{i + 1} {names[i]}": int((~same[:, i]).sum()) for i in range(38) if (~same[:, i]).any()},
             "examples": [{"track": int(i), "input": int(j) + 1, "cmssw": float(X_cm[i, j]), "python": float(X_py[i, j])}
                          for i, j in zip(*np.nonzero(~same))][:10],
             "share_outputs_within_1e-5": float(within.all(1).mean()),
             "max_abs_output_delta": float(np.abs(o_cm - o_py).max())}
        r["material_pass"] = bool(same.all() and within.all())
        ok &= r["material_pass"]
        res["scenarios"][q] = r
    res["verdict"] = "PASS" if ok else "FAIL"
    print(json.dumps(res, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    os.environ.setdefault("SPIXBITS_EXT_VERSION", "p2")
    sys.exit(main())
