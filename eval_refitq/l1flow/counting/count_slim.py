"""J/psi, B0, B_s counting and track-level K0S / J/psi-muon records in the grid slim tagger tier (TTbar, the
8,500 events common to the four detector scenarios). Read-only, light: one file at a time.

  python count_slim.py <detector scenario>

The slim tier has no tracking-particle table: generator particles (J/psi, muons, b hadrons) come from GenPart; a K0S
is visible only when BOTH pions were reconstructed as L1 tracks of the chain (the tracks carry their matched
particle's kinematics and production vertex). Truth columns are used for labelling only.
Writes out/slim_<scenario>.json and out/slim_<scenario>.npz.
"""
import json
import os
import sys
import time

import awkward as ak
import numpy as np
import uproot

from count_study import CHAINS, MJPSI, MK0, MPI, OUT, is_b_hadron, p4

INV = "/Volumes/WDMac/smartpixels_scratch/tagger_slimtier/cache/slim_inventory.json"
COMMON = "/Volumes/WDMac/smartpixels_scratch/tagger_slimtier/cache/slim_common_events.npy"
OT_COLS = ("tpIdx", "tpPdgId", "tp_pt", "tp_eta", "tp_phi", "tp_charge", "tp_d0", "tp_z0", "tp_vx", "tp_vy", "tp_vz",
           "tpFromHardInteraction", "pt", "d0", "z0")
SP_COLS = ("l1TrackIdx", "pt", "d0", "z0", "spixRefitPerformed", "spixNAcceptedHits", "spixLayerHitMask", "tpIdx",
           "tpNITClusters")


def wait(p):
    n = 0
    while not os.path.exists(p):
        n += 1
        if n > 120:
            raise SystemExit(f"{p} not reachable after 1 hour")
        print("volume not there, waiting 30 s", flush=True)
        time.sleep(30)


def sp_info(ev, chain, j, tpidx):
    """SmartPixels refit track built from the outer-tracker track at index j."""
    ot, sp = CHAINS[chain]
    r = {"has_sp": 0, "refit": 0, "n_hits": 0, "n_hits_own": 0, "hit_mask": 0, "sp_d0": np.nan, "sp_z0": np.nan}
    s = np.nonzero(ev[f"{sp}_l1TrackIdx"] == j)[0]
    if len(s):
        s = s[0]
        r.update(has_sp=1, sp_d0=ev[f"{sp}_d0"][s], sp_z0=ev[f"{sp}_z0"][s])
        if f"{sp}_spixRefitPerformed" in ev:
            own = ev[f"{sp}_tpIdx"][s] == tpidx
            r.update(refit=int(ev[f"{sp}_spixRefitPerformed"][s]), n_hits=int(ev[f"{sp}_spixNAcceptedHits"][s]),
                     hit_mask=int(ev[f"{sp}_spixLayerHitMask"][s]),
                     n_hits_own=int(ev[f"{sp}_tpNITClusters"][s]) if own else 0)
    return r


def one_event(ev, evid, cnt, recs, jpsi, bmes):
    def add(name, v=1):
        cnt[name] = cnt.get(name, 0) + int(v)

    add("events")
    g_pdg, g_mo = ev["GenPart_pdgId"], ev["GenPart_genPartIdxMother"].astype(int)
    gb = is_b_hadron(g_pdg)

    def b_ancestor(i):
        n = 0
        while i >= 0 and n < 60:
            if gb[i]:
                return int(i)
            i, n = g_mo[i], n + 1
        return -1

    # ---- K0S with both pions reconstructed, per chain
    k0 = {}
    for c, (ot, sp) in CHAINS.items():
        g = lambda k: ev[f"{ot}_{k}"]  # noqa: E731
        cand = np.nonzero((np.abs(g("tpPdgId")) == 211) & (g("tpIdx") >= 0))[0]
        # one track per particle: the highest-pT track of each tpIdx
        cand = cand[np.argsort(-g("pt")[cand], kind="stable")]
        _, first = np.unique(g("tpIdx")[cand], return_index=True)
        ndup = len(cand) - len(first)
        cand = cand[first]
        vx, vy, vz, q = g("tp_vx")[cand], g("tp_vy")[cand], g("tp_vz")[cand], g("tp_charge")[cand]
        order = np.lexsort((q, vz, vy, vx))
        s = cand[order]
        vx, vy, vz, q = vx[order], vy[order], vz[order], q[order]
        same = (vx[1:] == vx[:-1]) & (vy[1:] == vy[:-1]) & (vz[1:] == vz[:-1])
        newgrp = np.concatenate([[True], ~same]) if len(s) else np.zeros(0, bool)
        size = np.bincount(np.cumsum(newgrp) - 1) if len(s) else np.zeros(0, int)
        two = np.nonzero(newgrp)[0][size == 2]
        a, b = s[two], s[two + 1] if len(two) else s[two]
        ok = (g("tp_charge")[a] < 0) & (g("tp_charge")[b] > 0)
        a, b = a[ok], b[ok]
        A = p4(g("tp_pt")[a], g("tp_eta")[a], g("tp_phi")[a], MPI)
        B = p4(g("tp_pt")[b], g("tp_eta")[b], g("tp_phi")[b], MPI)
        E, px, py, pz = (A[i] + B[i] for i in range(4))
        m = np.sqrt(np.maximum(E * E - px * px - py * py - pz * pz, 0))
        add(f"{c}/tracked_pion_pair_vertices", len(m))
        add(f"{c}/tracked_pion_pair_vertices_sideband_0.45_0.55", ((np.abs(m - MK0) < 0.05) & (np.abs(m - MK0) >= 0.001)).sum())
        add(f"{c}/duplicate_pion_tracks", ndup)
        k = np.abs(m - MK0) < 0.001
        a, b, px, py, pz = a[k], b[k], px[k], py[k], pz[k]
        hard = g("tpFromHardInteraction")[a].astype(bool)
        add(f"{c}/k0s_both_pions_tracked/hard", hard.sum())
        add(f"{c}/k0s_both_pions_tracked/pileup", (~hard).sum())
        k0[c] = [(px[i], py[i], pz[i], g("tp_vx")[a[i]], g("tp_vy")[a[i]], g("tp_vz")[a[i]]) for i in np.nonzero(hard)[0]]
        for n_ in range(len(a)):
            for j in (a[n_], b[n_]):
                rec = {"run": evid[0], "lumi": evid[1], "event": evid[2], "k0_id": n_, "origin": 0 if hard[n_] else 1,
                       "k0_pt": np.hypot(px[n_], py[n_]), "k0_r": np.hypot(g("tp_vx")[j], g("tp_vy")[j]),
                       "k0_eta": np.arcsinh(pz[n_] / max(np.hypot(px[n_], py[n_]), 1e-9)),
                       "pt": g("tp_pt")[j], "eta": g("tp_eta")[j], "d0": g("tp_d0")[j], "z0": g("tp_z0")[j],
                       "ot_d0": g("d0")[j], "ot_z0": g("z0")[j], "ot_pt": g("pt")[j]}
                rec.update(sp_info(ev, c, j, g("tpIdx")[j]))
                recs.setdefault(f"pion_{c}", []).append(rec)

    # ---- B0, B_s (the decaying copy)
    for sp_ in (511, 531):
        n_dec = 0
        for i in np.nonzero(np.abs(g_pdg) == sp_)[0]:
            if np.any(np.abs(g_pdg[g_mo == i]) == sp_):
                continue
            n_dec += 1
            bmes.append({"pdgId": int(g_pdg[i]), "pt": float(ev["GenPart_pt"][i]), "eta": float(ev["GenPart_eta"][i])})
        add(f"b_mesons/{sp_}", n_dec)
        add(f"events_with/{sp_}", n_dec > 0)

    # ---- J/psi
    n_mumu = 0
    for i in np.nonzero(g_pdg == 443)[0]:
        d = np.nonzero(g_mo == i)[0]
        if np.any(g_pdg[d] == 443):
            continue
        ba = b_ancestor(g_mo[i])
        chain, j = [], g_mo[i]
        while j >= 0 and len(chain) < 6:
            chain.append(int(g_pdg[j]))
            j = g_mo[j]
        mu = [int(x) for x in d if abs(g_pdg[x]) == 13]
        rec = {"event": evid, "pt": float(ev["GenPart_pt"][i]), "eta": float(ev["GenPart_eta"][i]),
               "phi": float(ev["GenPart_phi"][i]), "vertex": [float(ev[f"GenPart_vert{c}"][i]) for c in "XYZ"],
               "primary_vertex": [float(ev[f"GenVtx_{c}"]) for c in "xyz"],
               "daughters": [int(x) for x in g_pdg[d]], "mothers": chain, "from_b": ba >= 0,
               "b_ancestor_pdgId": int(g_pdg[ba]) if ba >= 0 else 0, "to_mumu": len(mu) == 2}
        add("jpsi/all")
        add("jpsi/from_b", ba >= 0)
        Ej, pxj, pyj, pzj = p4(ev["GenPart_pt"][i:i + 1], ev["GenPart_eta"][i:i + 1], ev["GenPart_phi"][i:i + 1], MJPSI)
        for c in CHAINS:
            cand = []
            for (px, py, pz, x, y, z) in k0[c]:
                ek = np.sqrt(px * px + py * py + pz * pz + MK0 ** 2)
                mm = np.sqrt(max((Ej[0] + ek) ** 2 - (pxj[0] + px) ** 2 - (pyj[0] + py) ** 2 - (pzj[0] + pz) ** 2, 0))
                u = np.array([px, py, pz])
                u = u / np.linalg.norm(u)
                dv = np.array([x, y, z], float) - np.array(rec["vertex"])
                cand.append({"mass": float(mm), "line_to_jpsi_vertex_cm": float(np.linalg.norm(dv - np.dot(dv, u) * u)),
                             "k0_pt": float(np.hypot(px, py)), "k0_r": float(np.hypot(x, y))})
            rec[f"{c}_tracked_hard_k0s"] = cand
        if len(mu) == 2:
            n_mumu += 1
            add("jpsi/to_mumu")
            add("jpsi/to_mumu/from_b", ba >= 0)
            mpt, meta, mphi = ev["GenPart_pt"][mu], ev["GenPart_eta"][mu], ev["GenPart_phi"][mu]
            add("jpsi/to_mumu/both_muons_pt_gt_2_abs_eta_lt_2.4", bool(np.all((mpt > 2) & (np.abs(meta) < 2.4))))
            rec["muon_pt"], rec["muon_eta"] = [float(x) for x in mpt], [float(x) for x in meta]
            for n_, x in enumerate(mu):
                mr = {"run": evid[0], "lumi": evid[1], "event": evid[2], "from_b": ba >= 0, "jpsi_pt": rec["pt"],
                      "pt": mpt[n_], "eta": meta[n_], "partner_pt": mpt[1 - n_], "partner_eta": meta[1 - n_]}
                for c, (ot, sp) in CHAINS.items():
                    dphi = np.abs((ev[f"{ot}_tp_phi"] - mphi[n_] + np.pi) % (2 * np.pi) - np.pi)
                    w = np.nonzero((ev[f"{ot}_tpPdgId"] == g_pdg[x]) & (np.abs(ev[f"{ot}_tp_pt"] / mpt[n_] - 1) < 0.03)
                                   & (np.abs(ev[f"{ot}_tp_eta"] - meta[n_]) < 0.01) & (dphi < 0.01))[0]
                    mr[f"{c}_n_ot"] = len(w)
                    for k_ in ("ot_d0", "ot_z0", "ot_pt", "d0", "z0", "sp_d0", "sp_z0"):
                        mr[f"{c}_{k_}"] = np.nan
                    for k_ in ("has_sp", "refit", "n_hits", "n_hits_own", "hit_mask"):
                        mr[f"{c}_{k_}"] = 0
                    if len(w):
                        j = w[np.argmax(ev[f"{ot}_pt"][w])]
                        mr.update({f"{c}_ot_d0": ev[f"{ot}_d0"][j], f"{c}_ot_z0": ev[f"{ot}_z0"][j],
                                   f"{c}_ot_pt": ev[f"{ot}_pt"][j], f"{c}_d0": ev[f"{ot}_tp_d0"][j],
                                   f"{c}_z0": ev[f"{ot}_tp_z0"][j]})
                        mr.update({f"{c}_{k_}": v for k_, v in sp_info(ev, c, j, ev[f"{ot}_tpIdx"][j]).items()})
                recs.setdefault("muon", []).append(mr)
        jpsi.append(rec)
    add("events_with/jpsi", np.any(g_pdg == 443))
    add("events_with/jpsi_to_mumu", n_mumu > 0)
    for c in CHAINS:
        add(f"{c}/events_with/jpsi_and_tracked_hard_k0s", bool(np.any(g_pdg == 443)) and len(k0[c]) > 0)
        add(f"{c}/events_with/jpsi_to_mumu_and_tracked_hard_k0s", n_mumu > 0 and len(k0[c]) > 0)


def main():
    mask = sys.argv[1]
    wait(INV)
    inv = json.load(open(INV))
    com = np.load(COMMON)
    common = set(map(tuple, com.tolist()))
    cnt, recs, jpsi, bmes = {}, {}, [], []
    t0 = time.time()
    done = []
    for u in inv["masks"][mask]["usable"]:
        p = u["path"]
        for attempt in range(40):
            try:
                wait(p)
                tree = uproot.open(p)["Events"]
                keys = set(tree.keys())
                want = ["run", "luminosityBlock", "event", "GenVtx_x", "GenVtx_y", "GenVtx_z"]
                want += [f"GenPart_{c}" for c in ("pdgId", "genPartIdxMother", "pt", "eta", "phi", "vertX", "vertY", "vertZ")]
                for ot, sp in CHAINS.values():
                    want += [f"{ot}_{c}" for c in OT_COLS] + [f"{sp}_{c}" for c in SP_COLS]
                want = [w for w in want if w in keys]
                arr = tree.arrays(want)
                break
            except OSError as e:
                print(f"read problem on {p}: {type(e).__name__}: {e}; waiting 60 s", flush=True)
                time.sleep(60)
        else:
            raise SystemExit(f"{p}: 40 failed attempts")
        for ie in range(len(arr)):
            evid = (int(arr["run"][ie]), int(arr["luminosityBlock"][ie]), int(arr["event"][ie]))
            if evid not in common:
                cnt["events_not_common_skipped"] = cnt.get("events_not_common_skipped", 0) + 1
                continue
            ev = {k: ak.to_numpy(arr[k][ie]) for k in want}
            one_event(ev, evid, cnt, recs, jpsi, bmes)
        done.append(p)
        if len(done) % 10 == 0:
            print(f"{mask}: {len(done)} files, {cnt['events']} events, {time.time() - t0:.0f} s", flush=True)
    out = {"scenario": mask, "n_files": len(done), "n_events": cnt["events"], "counters": cnt, "jpsi": jpsi,
           "b_mesons": bmes}
    json.dump(out, open(os.path.join(OUT, f"slim_{mask}.json"), "w"), indent=1)
    save = {}
    for kind, rows in recs.items():
        for k in rows[0]:
            save[f"{kind}_{k}"] = np.array([r[k] for r in rows])
    np.savez_compressed(os.path.join(OUT, f"slim_{mask}.npz"), **save)
    print("written", mask, cnt["events"], flush=True)


if __name__ == "__main__":
    main()
