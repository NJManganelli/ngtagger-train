"""C++ against Python for the reduced start-radius head on the same stored inputs (doc-archive/four-variant-embedding
PLAN.md section 4, head level, implementation; package 7): a study-tier nano made with the start-radius heads and their
TEST-ONLY inputs (smartPixelsNanoParams(process, quantStartRadius=True, quantTestOutputs=True)). Per quantization
scenario, the Python evaluation (start_radius_q.margin_f32, displacement.threshold_inputs and start_quantiles) on the
CMSSW inputs: the 38 written head inputs, |d0| and |d0| / sigma(d0) formed from the stored columns as the producer forms
them, and the track's crossing radii from its stored tanL and z0.

Material: |delta ln r| <= 1e-4 for >= 99.9 % of tracks, each other track listed (the rest only where a quantile falls
on a flat part of the curve).

  python cmssw_start_radius_parity.py <study-tier nano> --models <model dir> [--mask AAAA] [--out result.json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import awkward as ak
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import displacement as D        # noqa: E402
import start_radius_q as SQ     # noqa: E402

SCEN = ("notruncfloat", "truncfloat", "trunc4744", "trunc4444")
OUT_COLS = ("startLo", "startMed", "startHi")


def table(q):
    return "L1TSmartPixelsTrack" + ("" if q == "notruncfloat" else q[:1].upper() + q[1:])


def python_lnr(M, x_track, tanl, z0, mask):
    radii = D.crossings(tanl, z0, mask)[0]
    R = D.start_thresholds(radii, mask)
    P = np.full(R.shape, np.nan)
    empty = np.zeros((len(x_track), 0), np.float32)
    for j in range(R.shape[1]):
        ok = np.isfinite(R[:, j])
        if ok.any():
            X = SQ.missing(D.threshold_inputs(x_track[ok], empty[ok], radii[ok], R[ok, j], "start"))
            P[ok, j] = SQ.sigmoid(SQ.margin_f32(M, X))
    return D.start_quantiles(P, R), P, R


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nano")
    ap.add_argument("--models", required=True)
    ap.add_argument("--mask", default="AAAA")
    ap.add_argument("--out", default="")
    a = ap.parse_args()
    import uproot
    ev = uproot.open(a.nano)["Events"]
    keys = set(ev.keys())
    res = {"nano": a.nano, "models": a.models, "scenarios": {}}
    for q in SCEN:
        t = table(q)
        feat = [f"{t}_head_feature{i}" for i in range(38)]
        need = feat + [f"{t}_{c}" for c in ("d0", "cov_d0_d0", "tanL", "z0")] + [f"{t}_head_{c}" for c in OUT_COLS]
        if not all(c in keys for c in need):
            res["scenarios"][q] = {"absent": sorted(c for c in need if c not in keys)[:5]}
            continue
        C = ev.arrays(need + ["run", "event"])
        n = ak.num(C[f"{t}_d0"])
        flat = {c: ak.to_numpy(ak.flatten(C[c])) for c in need}
        d0 = flat[f"{t}_d0"].astype(np.float64)
        ad0 = np.abs(d0)
        x = np.column_stack([flat[c] for c in feat] + [ad0.astype(np.float32), (ad0 / np.maximum(
            np.sqrt(flat[f"{t}_cov_d0_d0"].astype(np.float64)), 1e-6)).astype(np.float32)]).astype(np.float32)
        x = SQ.missing(x)
        M = SQ.read_model(Path(a.models) / "SmartPixels" / "prompt" / a.mask / q / "start_radius.json")
        py, P, R = python_lnr(M, x, flat[f"{t}_tanL"].astype(np.float64), flat[f"{t}_z0"].astype(np.float64), a.mask)
        cm = np.column_stack([flat[f"{t}_head_{c}"] for c in OUT_COLS]).astype(np.float64)
        d = np.abs(cm - py)
        good = (d <= 1e-4).all(1)
        run = np.repeat(ak.to_numpy(C["run"]), n)
        evt = np.repeat(ak.to_numpy(C["event"]), n)
        itrk = np.concatenate([np.arange(k) for k in ak.to_numpy(n)]) if len(n) else np.zeros(0, int)
        # a quantile on a flat part of the curve: two neighbouring thresholds with equal cumulative probability there
        F = 1.0 - np.minimum.accumulate(np.column_stack([np.where(np.isfinite(R), P, 0.0), np.zeros(len(P))]), 1)
        flat_part = (np.abs(np.diff(F, axis=1)) < 1e-6).any(1)
        bad = np.flatnonzero(~good)
        res["scenarios"][q] = {
            "tracks": int(len(good)), "share_within_1e-4": float(good.mean()) if len(good) else float("nan"),
            "max_abs_delta": float(d.max()) if len(d) else 0.0,
            "others": [{"run": int(run[i]), "event": int(evt[i]), "track": int(itrk[i]), "delta": d[i].tolist(),
                        "curve_has_flat_part": bool(flat_part[i])} for i in bad[:100]],
            "material_pass": bool(len(good) and good.mean() >= 0.999 and flat_part[bad].all())}
    res["verdict"] = "PASS" if all(r.get("material_pass", False) for r in res["scenarios"].values()) else "FAIL"
    print(json.dumps(res, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(res, indent=1))
    return 0 if res["verdict"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
