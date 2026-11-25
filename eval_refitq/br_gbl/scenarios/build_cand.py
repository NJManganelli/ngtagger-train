"""Candidate list of the ranking form, one study-tier file per call: every SmartPixels cluster that the one-step
form's slots hold (98 % OT-only window, nearest first, the ruled slot counts), one entry per (track, surface, slot).

  python -B build_cand.py ttbar 1 [--nev N] [--tag _dry]

Per candidate: trk (index of the OT track in the file's track order, the same order as tables/<sample>_fNN.npz),
sidx (0-7 = IL1-IL4, ID1-ID4), rank (slot position, nearest first), the four differences u, v, dct, dph (drb.py), the
cluster's radius r and z [cm], own (TRUTH label), refit (this cluster is the one seedlessRefit attached on this
surface for this track). Sorted by (trk, sidx, rank). Input columns are screened by common.guard_inputs.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import awkward as ak
import numpy as np
import uproot

import drb
import sclus
from drb import FC
import window_occupancy as WO
from build_table import CL_IN, CL_LABEL, HIT, disk_guard, np_, w68


def build(sample, fnum, nev=None):
    W = json.load(open(drb.WINDOWS))
    t = uproot.open(FC.nano_path(sample, "AAAA", fnum))["Events"]
    hook = sclus.Hook(sample, fnum)
    XB = sclus.extra_branches()
    tr_in = ["pt", "phi", "z0", "d0", "rInv", "tanL"]
    in_br = ["L1TSmartPixelsCluster_" + c for c in CL_IN + XB] + ["L1TTrack_" + c for c in tr_in]
    FC.guard_inputs(t, in_br)
    lab_br = (["L1TSmartPixelsCluster_tpIdx", "L1TTrack_tpIdx"] + ["L1TSmartPixelsRefitHit_" + c for c in HIT])
    O = {k: [] for k in ("trk", "sidx", "rank", "feat", "rz", "own", "refit")}
    n0 = 0
    ent = 0
    for A in t.iterate(in_br + lab_br, step_size=10, entry_stop=nev):
        for e in range(len(A)):
            cl = hook.apply({c: np_(A["L1TSmartPixelsCluster_" + c][e]) for c in CL_IN + CL_LABEL + XB}, ent)
            ent += 1
            tr = {c: np_(A["L1TTrack_" + c][e]).astype(np.float64) for c in tr_in}
            ttp = np_(A["L1TTrack_tpIdx"][e])
            hit = {c: np_(A["L1TSmartPixelsRefitHit_" + c][e]) for c in HIT}
            nt = len(tr["pt"])
            eta, pt = WO.eta_of(tr), tr["pt"]
            aeta = np.abs(eta)
            for si, s in enumerate(drb.SURF):
                ok, rref = WO.crossing(s, tr)
                Wu, Wv = WO.window(W, s, pt, aeta, 0.98)
                ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
                tt = np.flatnonzero(ok)
                cm = np.flatnonzero(cl["surface"] == s)
                if not len(tt) or not len(cm):
                    continue
                o = np.argsort(cl["globalPhi"][cm])
                idx = cm[o]
                ph = cl["globalPhi"][idx]
                ph3, idx3 = np.concatenate([ph - 2 * np.pi, ph, ph + 2 * np.pi]), np.concatenate([idx, idx, idx])
                phiref = FC.phi_at_r(rref[tt], tr["phi"][tt], tr["d0"][tt], tr["rInv"][tt])
                dphi = Wu[tt] / np.maximum(rref[tt] - 1.0, 1.0) + 0.02
                lo, hi = np.searchsorted(ph3, phiref - dphi), np.searchsorted(ph3, phiref + dphi)
                n = hi - lo
                k = np.repeat(np.arange(len(tt)), n)
                pos = np.repeat(lo, n) + (np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n))
                ci, ti = idx3[pos], tt[k]
                u, v = WO.residuals(s, cl["globalR"][ci], cl["globalPhi"][ci], cl["globalZ"][ci], tr, ti)
                inside = (np.abs(u) < Wu[ti]) & (np.abs(v) < Wv[ti])
                ci, ti, u, v = ci[inside], ti[inside], u[inside], v[inside]
                if not len(ci):
                    continue
                r = cl["globalR"][ci]
                dct = np.clip(cl["globalClusterCotTheta"][ci] - tr["tanL"][ti], -50, 50)
                dph = FC.wrap(cl["globalClusterPhi"][ci] - FC.dir_phi_at_r(r, tr["phi"][ti], tr["rInv"][ti]))
                su = w68(W["surfaces"][drb.NAME[s]], "u", pt[ti], aeta[ti])
                sv = w68(W["surfaces"][drb.NAME[s]], "v", pt[ti], aeta[ti])
                od = np.lexsort((np.hypot(u / su, v / sv), ti))
                tio = ti[od]
                start = np.r_[0, np.flatnonzero(np.diff(tio)) + 1]
                rank = np.arange(len(tio)) - np.repeat(start, np.diff(np.r_[start, len(tio)]))
                keep = rank < drb.SLOTS[s]
                od, tio, rank = od[keep], tio[keep], rank[keep]
                cio = ci[od]
                sel = np.full(nt, -1)
                hm = (hit["layer"] == s) & hit["hitAccepted"] & (hit["selClusterIdx"] >= 0)
                sel[hit["trackIdx"][hm]] = hit["selClusterIdx"][hm]
                O["trk"].append((tio + n0).astype(np.int32))
                O["sidx"].append(np.full(len(tio), si, np.int8))
                O["rank"].append(rank.astype(np.int16))
                O["feat"].append(np.column_stack([u[od], v[od], dct[od], dph[od]]).astype(np.float32))
                O["rz"].append(np.column_stack([r[od], cl["globalZ"][cio]]).astype(np.float32))
                O["own"].append((ttp[tio] >= 0) & (cl["tpIdx"][cio] == ttp[tio]))
                O["refit"].append(sel[tio] == cio)
            n0 += nt
    out = {k: np.concatenate(v) for k, v in O.items()}
    od = np.lexsort((out["rank"], out["sidx"], out["trk"]))
    out = {k: v[od] for k, v in out.items()}
    out["n_tracks"] = np.array(n0)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sample")
    ap.add_argument("fnum", type=int)
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--tag", default="")
    a = ap.parse_args()
    disk_guard()
    t0 = time.time()
    out = build(a.sample, a.fnum, a.nev)
    nt = len(np.load(drb.table_path(a.sample, a.fnum, a.tag))["truth"])
    assert int(out["n_tracks"]) == nt, "track count differs from the input table"
    p = os.path.join(drb.OUT, "tables", f"cand_{a.sample}_f{a.fnum:02d}{a.tag}.npz")
    np.savez_compressed(p, **out)
    print(time.strftime("%H:%M:%S"), "done", a.sample, a.fnum, "tracks", nt, "candidates", len(out["trk"]), "own share",
          round(float(out["own"].mean()), 4), "file MB", round(os.path.getsize(p) / 1e6, 1), "s", round(time.time() - t0, 1),
          flush=True)


if __name__ == "__main__":
    main()
