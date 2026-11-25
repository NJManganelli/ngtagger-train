"""Input table of the one-step form, one study-tier file per call.

  python -I build_table.py ttbar 1 [--nev N] [--tag _dry]

Per OT track (every L1TTrack, 1:1 with the AAAA L1TSmartPixelsTrack table):
  ot          OT inputs (drb.OT_FEAT)
  near, arr   slots of all 8 surfaces from the 98 % OT-only window (window_occupancy.py, windows.json), in two fill
              orders: nearest first (distance = hypot(u / s_u, v / s_v) with the parametrised 68 % widths of
              windows.json, which depend only on the OT track's pT and |eta|), and arrival order (the cluster
              table's order). Four differences per slot (drb.py); empty slot = SENTINEL.
  own_near, own_arr   TRUTH label per slot: the cluster's particle is the track's
  per surface: cross, nwin (clusters in the window), has_own (TRUTH), own_rank_near / own_rank_arr (TRUTH: position of
              the first own cluster in the full ordered window list, -1 if none in the window),
              refit_sel (seedlessRefit's accepted cluster: 1 own, 0 not own, -1 none; TRUTH for the own part)
  truth       regression targets and classes (TRUTH: targets, labels and evaluation only)
  refit       seedlessRefit as stored (L1TSmartPixelsTrack)
Inputs are screened by common.guard_inputs (TRUTH-ONLY title, truth-like name, allowed tables).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time

import awkward as ak
import numpy as np
import uproot

import drb
import sclus
from drb import FC
import window_occupancy as WO

CL_IN = ["globalR", "globalPhi", "globalZ", "surface", "globalClusterPhi", "globalClusterCotTheta"]
CL_LABEL = ["tpIdx"]
TR_LABEL = ["tpIdx", "genuine", "tp_d0", "tp_z0", "tp_pt", "tp_charge", "tp_phi0", "tp_tanL"]
TP_LABEL = ["evt", "bx", "vx", "vy", "genFromB", "genFromC"]
REF = ["d0", "z0", "rInv", "phi", "tanL", "spixRefitPerformed", "l1TrackIdx", "spixNAcceptedHits"]
HIT = ["trackIdx", "layer", "selClusterIdx", "hitAccepted"]
BEND = 0.0114257


def disk_guard():
    free = int(subprocess.run(["df", "-m", "/"], capture_output=True, text=True).stdout.split("\n")[1].split()[3])
    if free < 12288:
        raise SystemExit(f"internal disk free {free} MB < 12288 MB (12.0 GB): not starting")
    return free


def np_(a):
    return ak.to_numpy(a)


def w68(rows, comp, pt, aeta):
    c = np.minimum((aeta / WO.ETA_CELL).astype(int), WO.N_CELL - 1)
    a = np.array([r[comp][0] if r else np.nan for r in rows])[c]
    b = np.array([r[comp][1] if r else np.nan for r in rows])[c]
    return np.sqrt(a ** 2 + (b / pt) ** 2)


def build(sample, fnum, nev=None, slots=None):
    slots = slots or drb.SLOTS
    off, nslot = drb.slot_layout(slots)
    W = json.load(open(drb.WINDOWS))
    t = uproot.open(FC.nano_path(sample, "AAAA", fnum))["Events"]
    hook = sclus.Hook(sample, fnum)
    XB = sclus.extra_branches()
    in_br = ["L1TSmartPixelsCluster_" + c for c in CL_IN + XB] + ["L1TTrack_" + c for c in drb.OT_IN + ["pt"]]
    titles = FC.guard_inputs(t, in_br)
    lab_br = (["L1TSmartPixelsCluster_" + c for c in CL_LABEL] + ["L1TTrack_" + c for c in TR_LABEL]
              + ["L1TTP_" + c for c in TP_LABEL] + ["L1TSmartPixelsTrack_" + c for c in REF]
              + ["L1TSmartPixelsRefitHit_" + c for c in HIT])
    O = {k: [] for k in ("ot", "cross", "nwin", "has_own", "refit_sel", "truth", "refit", "ids")}
    ev0 = 0
    for A in t.iterate(FC.EVENT_ID + in_br + lab_br, step_size=10, entry_stop=nev):
        for e in range(len(A)):
            cl = hook.apply({c: np_(A["L1TSmartPixelsCluster_" + c][e]) for c in CL_IN + CL_LABEL + XB}, ev0 + e)
            tr = {c: np_(A["L1TTrack_" + c][e]).astype(np.float64) for c in drb.OT_IN + ["pt"]}
            lab = {c: np_(A["L1TTrack_" + c][e]) for c in TR_LABEL}
            tp = {c: np_(A["L1TTP_" + c][e]) for c in TP_LABEL}
            rf = {c: np_(A["L1TSmartPixelsTrack_" + c][e]) for c in REF}
            hit = {c: np_(A["L1TSmartPixelsRefitHit_" + c][e]) for c in HIT}
            nt = len(tr["pt"])
            assert np.array_equal(rf["l1TrackIdx"], np.arange(nt)), "refit table not 1:1 with L1TTrack"
            ttp = lab["tpIdx"]
            eta, pt = WO.eta_of(tr), tr["pt"]
            aeta = np.abs(eta)
            cross = np.zeros((nt, 8), bool)
            nwin = np.zeros((nt, 8), np.int16)
            has_own = np.zeros((nt, 8), bool)
            refit_sel = np.full((nt, 8), -1, np.int8)
            for si, s in enumerate(drb.SURF):
                ok, rref = WO.crossing(s, tr)
                Wu, Wv = WO.window(W, s, pt, aeta, 0.98)
                ok = ok & np.isfinite(Wu) & np.isfinite(Wv)
                tt = np.flatnonzero(ok)
                cross[tt, si] = True
                cm = np.flatnonzero(cl["surface"] == s)
                if not len(tt) or not len(cm):
                    continue
                ctp = cl["tpIdx"][cm]
                has_own[tt, si] = np.isin(ttp[tt], ctp[ctp >= 0]) & (ttp[tt] >= 0)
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
                np.add.at(nwin[:, si], ti, 1)
                # seedlessRefit's accepted cluster on this surface
                hm = (hit["layer"] == s) & hit["hitAccepted"] & (hit["selClusterIdx"] >= 0)
                ht, hc = hit["trackIdx"][hm], hit["selClusterIdx"][hm]
                refit_sel[ht, si] = ((ttp[ht] >= 0) & (cl["tpIdx"][hc] == ttp[ht])).astype(np.int8)
            hp = ((tr["hitPattern"].astype(np.int64)[:, None] >> np.arange(7)) & 1)
            ot = np.column_stack([tr[c] for c in drb.OT_IN if c != "hitPattern"] + [hp]).astype(np.float32)
            assert ot.shape[1] == len(drb.OT_FEAT)
            m = ttp >= 0
            tpi = np.where(m, ttp, 0)
            nan = lambda x: np.where(m, x, np.nan)                                         # noqa: E731
            truth = np.column_stack([
                m, lab["genuine"], nan(lab["tp_d0"]), nan(lab["tp_z0"]), nan(lab["tp_charge"] * BEND / lab["tp_pt"]),
                nan(lab["tp_phi0"]), nan(lab["tp_tanL"]), nan(lab["tp_pt"]),
                m & ((tp["genFromB"][tpi] > 0) | (tp["genFromC"][tpi] > 0)),
                nan(np.hypot(tp["vx"][tpi], tp["vy"][tpi])), m & (tp["evt"][tpi] == 0) & (tp["bx"][tpi] == 0)])
            O["ot"].append(ot)
            O["cross"].append(cross)
            O["nwin"].append(nwin)
            O["has_own"].append(has_own)
            O["refit_sel"].append(refit_sel)
            O["truth"].append(truth.astype(np.float64))
            O["refit"].append(np.column_stack([rf[c] for c in REF[:6]]).astype(np.float64))
            O["ids"].append(np.column_stack([np.full(nt, fnum), np.full(nt, ev0 + e), np.arange(nt), pt, eta]))
        ev0 += len(A)
    out = {k: np.concatenate(v) for k, v in O.items()}
    out["truth_cols"] = np.array(["matched", "genuine", "tp_d0", "tp_z0", "tp_rInv", "tp_phi0", "tp_tanL", "tp_pt", "hf",
                                  "r_prod", "hard"])
    out["refit_cols"] = np.array(REF[:6])
    out["ids_cols"] = np.array(["file", "event", "track", "ot_pt", "ot_eta"])
    out["slots"] = np.array([slots[s] for s in drb.SURF])
    return out, titles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sample")
    ap.add_argument("fnum", type=int)
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--id1", type=int, default=64)
    a = ap.parse_args()
    free = disk_guard()
    t0 = time.time()
    slots = dict(drb.SLOTS)
    slots[11] = a.id1
    out, titles = build(a.sample, a.fnum, a.nev, slots)
    p = drb.table_path(a.sample, a.fnum, a.tag)
    np.savez_compressed(p, **out)
    json.dump({"input_branches_with_titles": titles, "ot_features": drb.OT_FEAT, "scenario": sclus.scenario()},
              open(os.path.join(drb.TABLES, f"input_titles{a.tag}.json"), "w"), indent=1)
    print(time.strftime("%H:%M:%S"), "done", a.sample, a.fnum, "tracks", len(out["ot"]), "file MB",
          round(os.path.getsize(p) / 1e6, 1), "seconds", round(time.time() - t0, 1), "disk free before MB", free, flush=True)


if __name__ == "__main__":
    main()
