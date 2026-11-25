"""Training-statistics census for the L1-track flow feasibility study (reads tp_tables/*.npz only; light).

Population ("acceptance"): in-time (bx 0) charged tracking particles with pT > 2 GeV and |eta| < 2.4 (generator-side
quantities of the TP). For each detector scenario and sample: number of particles, of matched prompt OT tracks
(L1TTrack, looselyGenuine association), of those with a SmartPixels refit performed, and of matched extended OT tracks,
split by particle type, pT, |eta|, production radius, hard interaction vs pileup; K0S daughter pions identified as
opposite-charge pion pairs with a common displaced production vertex and m(pi pi) within 15 MeV of 497.6 MeV.

Output: stats/census.json and a few markdown tables printed to stdout.
"""
import glob
import json
import os
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TAB = os.path.join(HERE, "tp_tables")
OUTD = os.path.join(HERE, "stats")
MPI = 0.13957
MK0 = 0.497611

PT_BINS = [2, 3, 5, 10, 30, 1e9]
ETA_BINS = [0, 1.1, 1.8, 2.4]
R_BINS = [0, 0.05, 0.5, 2, 5, 10, 20, 40, 1e9]


def ptype(pdg):
    a = np.abs(pdg)
    out = np.full(len(a), "other", object)
    for v, n in ((211, "pion"), (321, "kaon"), (2212, "proton"), (11, "electron"), (13, "muon")):
        out[a == v] = n
    return out


def k0s_daughters(z):
    """Boolean per TP: one of an identified K0S -> pi+ pi- pair (both in the table, i.e. both pT > 1 GeV)."""
    n = len(z["tp_pt"])
    flag = np.zeros(n, bool)
    ids = z["ids"][:, 2]
    isp = np.abs(z["tp_pdgId"]) == 211
    r = np.hypot(z["tp_vx"], z["tp_vy"])
    cand = np.nonzero(isp & (r > 0.05))[0]
    if len(cand) == 0:
        return flag
    # group by (event, evt, rounded vertex)
    key = np.stack([ids[cand], z["tp_evt"][cand],
                    np.round(z["tp_vx"][cand] * 1e3), np.round(z["tp_vy"][cand] * 1e3),
                    np.round(z["tp_vz"][cand] * 1e3)], 1)
    order = np.lexsort(key.T[::-1])
    key = key[order]
    cand = cand[order]
    brk = np.nonzero(np.any(np.diff(key, axis=0) != 0, axis=1))[0] + 1
    for grp in np.split(cand, brk):
        if len(grp) < 2:
            continue
        for i in range(len(grp)):
            for j in range(i + 1, len(grp)):
                a, b = grp[i], grp[j]
                if z["tp_charge"][a] * z["tp_charge"][b] >= 0:
                    continue
                p = []
                for t in (a, b):
                    pt, eta, phi = z["tp_pt"][t], z["tp_eta"][t], z["tp_phi"][t]
                    px, py, pz = pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)
                    e = np.sqrt(px * px + py * py + pz * pz + MPI * MPI)
                    p.append((e, px, py, pz))
                e = p[0][0] + p[1][0]
                px = p[0][1] + p[1][1]
                py = p[0][2] + p[1][2]
                pz = p[0][3] + p[1][3]
                m = np.sqrt(max(e * e - px * px - py * py - pz * pz, 0.0))
                if abs(m - MK0) < 0.015:
                    flag[a] = flag[b] = True
    return flag


def summarize(files):
    acc_all = defaultdict(int)
    out = {"files": len(files), "events": 0}
    tabs = defaultdict(lambda: np.zeros(4, np.int64))
    k0 = defaultdict(lambda: np.zeros(4, np.int64))
    pairs = np.zeros(4, np.int64)  # K0S pairs: both in acc, both prompt-matched, both ext-matched, both refit
    evsum = None
    for fn in files:
        z = dict(np.load(fn, allow_pickle=False))
        out["events"] += len(z["ev"])
        evsum = z["ev"][:, 3:].sum(0) if evsum is None else evsum + z["ev"][:, 3:].sum(0)
        pt, eta = z["tp_pt"], np.abs(z["tp_eta"])
        acc = (pt > 2) & (eta < 2.4)
        r = np.hypot(z["tp_vx"], z["tp_vy"])
        mp = z["trk_idx"] >= 0
        me = z["ext_idx"] >= 0
        rf = mp & (z["spx_spixRefitPerformed"] == 1)
        typ = ptype(z["tp_pdgId"])
        hard = z["tp_evt"] == 0
        k0d = k0s_daughters(z)
        cols = np.stack([acc, acc & mp, acc & rf, acc & me], 1).astype(np.int64)

        def add(name, sel):
            tabs[name] += cols[sel].sum(0)

        add("all", np.ones(len(pt), bool))
        add("origin=hard interaction", hard)
        add("origin=pileup (in time)", ~hard)
        for t in ("pion", "kaon", "proton", "electron", "muon", "other"):
            add("type=" + t, typ == t)
        for lo, hi in zip(PT_BINS[:-1], PT_BINS[1:]):
            add(f"pT={lo}-{hi if hi < 1e8 else 'inf'}", (pt >= lo) & (pt < hi))
        for lo, hi in zip(ETA_BINS[:-1], ETA_BINS[1:]):
            add(f"|eta|={lo}-{hi}", (eta >= lo) & (eta < hi))
        for lo, hi in zip(R_BINS[:-1], R_BINS[1:]):
            add(f"r_prod={lo}-{hi if hi < 1e8 else 'inf'} cm", (r >= lo) & (r < hi))
            add(f"pion, r_prod={lo}-{hi if hi < 1e8 else 'inf'} cm", (r >= lo) & (r < hi) & (typ == "pion"))
        add("muon, hard interaction", (typ == "muon") & hard)
        add("muon, pT>3.5", (typ == "muon") & (pt > 3.5))
        add("K0S daughter pion (pair found, both pT>1)", k0d)
        for lo, hi in zip(R_BINS[:-1], R_BINS[1:]):
            k0[f"r_prod={lo}-{hi if hi < 1e8 else 'inf'} cm"] += cols[k0d & (r >= lo) & (r < hi)].sum(0)
        add("K0S daughter pion, hard interaction", k0d & hard)
        # pairs: count pairs where both daughters satisfy each column (pairs found share a vertex)
        idx = np.nonzero(k0d)[0]
        if len(idx):
            key = np.stack([z["ids"][idx, 2], np.round(z["tp_vx"][idx] * 1e3), np.round(z["tp_vy"][idx] * 1e3),
                            np.round(z["tp_vz"][idx] * 1e3)], 1)
            _, inv = np.unique(key, axis=0, return_inverse=True)
            for g in np.unique(inv):
                mem = idx[inv.ravel() == g]
                if len(mem) == 2:
                    pairs += cols[mem].min(0)
    out["census"] = {k: v.tolist() for k, v in tabs.items()}
    out["k0s_by_r"] = {k: v.tolist() for k, v in k0.items()}
    out["k0s_pairs"] = pairs.tolist()
    ev_cols = ["nPU", "n_tp_sel", "n_tp_hard", "trk_n", "trk_unmatched", "trk_hard", "trk_pu_intime", "trk_oot",
               "ext_n", "ext_unmatched", "ext_hard", "ext_pu_intime", "ext_oot"]
    out["per_event_mean"] = {c: float(v) / out["events"] for c, v in zip(ev_cols, evsum)}
    return out


def main():
    os.makedirs(OUTD, exist_ok=True)
    groups = defaultdict(list)
    for fn in sorted(glob.glob(os.path.join(TAB, "*.npz"))):
        tag = os.path.basename(fn)[:-4]
        det, sample, _ = tag.split("_")
        groups[(det, sample)].append(fn)
    res = {}
    for (det, sample), files in sorted(groups.items()):
        res[f"{det}_{sample}"] = summarize(files)
        print(det, sample, res[f"{det}_{sample}"]["events"], "events")
    with open(os.path.join(OUTD, "census.json"), "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
