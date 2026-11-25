"""K0S -> pi+ pi- and J/psi -> mu mu counting in the study-tier TTbar nanos (read-only, light: one process,
events read in small chunks).

  python count_study.py <detector scenario> [first_file last_file]

Writes, per input file, out/study_<scenario>_fNN.json (counters, histograms, J/psi and B lists) and
out/study_<scenario>_fNN.npz (one record per kept K0S pion, per J/psi muon); a file already done is skipped. Truth columns are used for labelling only.
"""
import glob
import json
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import awkward as ak  # noqa: E402
import numpy as np  # noqa: E402
import uproot  # noqa: E402

D = "/Volumes/WDMac/smartpixels_scratch/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
MPI, MK0, MJPSI, MMU = 0.13957039, 0.497611, 3.0969, 0.1056584
CHUNK = 10
CHAINS = {"prompt": ("L1TTrack", "L1TSmartPixelsTrack"), "extended": ("L1TExtTrack", "L1TSmartPixelsExtTrack")}
PT_BINS = [0, 0.5, 1, 2, 3, 5, 10, 20, 50, 1e9]
ETA_BINS = [0, 0.8, 1.6, 2.4, 3, 4, 1e9]
R_BINS = [0, 1, 3, 10, 30, 60, 120, 1e9]
ORIGINS = ["hard", "pileup_in_time", "pileup_out_of_time"]


def files(mask):
    d = "canon_v4" if mask == "IIII" else "canon_v5"
    return sorted(glob.glob(f"{D}{d}/spstudy_{mask}_f*_100ev.root"))


def wait_volume(p):
    n = 0
    while not os.path.exists(p):
        n += 1
        if n > 120:
            raise SystemExit(f"{p} not reachable after 1 hour")
        print("volume not there, waiting 30 s", flush=True)
        time.sleep(30)


def is_b_hadron(pdg):
    a = np.abs(pdg)
    return (a > 100) & (((a // 100) % 10 == 5) | ((a // 1000) % 10 == 5))


def p4(pt, eta, phi, m):
    pt, eta, phi = pt.astype(float), eta.astype(float), phi.astype(float)
    px, py, pz = pt * np.cos(phi), pt * np.sin(phi), pt * np.sinh(eta)
    return np.sqrt(px * px + py * py + pz * pz + m * m), px, py, pz


def origin_of(bx, evt):
    return np.where(bx != 0, 2, np.where(evt == 0, 0, 1))


def track_info(ev, chain, tp_index):
    """Per target tracking particle: the matched outer-tracker track and its SmartPixels refit track."""
    ot, sp = CHAINS[chain]
    n = len(tp_index)
    r = {k: np.full(n, np.nan, np.float32) for k in ("ot_d0", "ot_z0", "ot_pt", "sp_d0", "sp_z0", "sp_pt")}
    r.update({k: np.zeros(n, np.int16) for k in ("n_ot", "has_sp", "refit", "n_hits", "n_hits_own", "hit_mask",
                                                 "sp_own_match")})
    tpi = ev[f"{ot}_tpIdx"]
    l1i = ev[f"{sp}_l1TrackIdx"]
    for k, i in enumerate(tp_index):
        if i < 0:
            continue
        j = np.nonzero(tpi == i)[0]
        r["n_ot"][k] = len(j)
        if not len(j):
            continue
        j = j[np.argmax(ev[f"{ot}_pt"][j])]
        r["ot_d0"][k], r["ot_z0"][k], r["ot_pt"][k] = ev[f"{ot}_d0"][j], ev[f"{ot}_z0"][j], ev[f"{ot}_pt"][j]
        s = np.nonzero(l1i == j)[0]
        if not len(s):
            continue
        s = s[0]
        r["has_sp"][k] = 1
        r["sp_d0"][k], r["sp_z0"][k], r["sp_pt"][k] = ev[f"{sp}_d0"][s], ev[f"{sp}_z0"][s], ev[f"{sp}_pt"][s]
        if f"{sp}_spixRefitPerformed" in ev:
            r["refit"][k] = ev[f"{sp}_spixRefitPerformed"][s]
            r["n_hits"][k] = ev[f"{sp}_spixNAcceptedHits"][s]
            r["hit_mask"][k] = ev[f"{sp}_spixLayerHitMask"][s]
            own = ev[f"{sp}_tpIdx"][s] == i
            r["sp_own_match"][k] = own
            r["n_hits_own"][k] = ev[f"{sp}_tpNITClusters"][s] if own else 0
    return r


def cluster_mask(ev, tp_index):
    """Bit mask of the SmartPixels surfaces on which the particle owns a cluster (bits 0-3 barrel layers 1-4,
    bits 4-7 discs 1-4), whether or not a track used it."""
    out = np.zeros(len(tp_index), np.int16)
    if "L1TSmartPixelsCluster_tpIdx" not in ev:
        return out - 1
    ct, cs = ev["L1TSmartPixelsCluster_tpIdx"], ev["L1TSmartPixelsCluster_surface"]
    sel = np.isin(ct, tp_index[tp_index >= 0])
    ct, cs = ct[sel], cs[sel].astype(int)
    bit = np.where(cs < 10, cs - 1, cs - 11 + 4)
    for k, i in enumerate(tp_index):
        for b in np.unique(bit[ct == i]):
            out[k] |= 1 << int(b)
    return out


def main():
    mask = sys.argv[1]
    fl = files(mask)
    if len(sys.argv) > 3:
        fl = fl[int(sys.argv[2]):int(sys.argv[3])]
    os.makedirs(OUT, exist_ok=True)
    wait_volume(D)
    t0 = time.time()
    for p in fl:
        tag = f"{mask}_{os.path.basename(p).split('_')[2]}"
        if os.path.exists(os.path.join(OUT, f"study_{tag}.npz")):
            continue
        for attempt in range(40):
            try:
                one_file(mask, p, tag)
                break
            except OSError as e:                     # the volume dropped out: wait, redo this file from scratch
                print(f"read problem on {p}: {type(e).__name__}: {e}; waiting 60 s", flush=True)
                time.sleep(60)
                wait_volume(D)
        else:
            raise SystemExit(f"{p}: 40 failed attempts")
        print(f"{tag} done, {time.time() - t0:.0f} s", flush=True)


def one_file(mask, p, tag):
    cnt, hist, generic = {}, {}, {}
    recs = {"pion": [], "muon": []}
    jpsi, bmes = [], []

    def add(name, v=1):
        cnt[name] = cnt.get(name, 0) + int(v)

    def addh(name, x, bins):
        h = np.histogram(x, bins=bins)[0]
        hist[name] = (hist[name] + h) if name in hist else h

    tree = uproot.open(p)["Events"]
    keys = set(tree.keys())
    want = ["run", "luminosityBlock", "event", "GenVtx_x", "GenVtx_y", "GenVtx_z", "Pileup_nPU"]
    want += [f"L1TTP_{c}" for c in ("pdgId", "charge", "pt", "eta", "phi", "vx", "vy", "vz", "d0", "z0", "bx", "evt",
                                    "genPartIdx")]
    want += [f"GenPart_{c}" for c in ("pdgId", "genPartIdxMother", "pt", "eta", "phi", "vertX", "vertY", "vertZ")]
    for ot, sp in CHAINS.values():
        want += [f"{ot}_{c}" for c in ("tpIdx", "pt", "d0", "z0")]
        want += [f"{sp}_{c}" for c in ("l1TrackIdx", "pt", "d0", "z0", "spixRefitPerformed", "spixNAcceptedHits",
                                       "spixLayerHitMask", "tpIdx", "tpNITClusters")]
    want += ["L1TSmartPixelsCluster_tpIdx", "L1TSmartPixelsCluster_surface"]
    want = [w for w in want if w in keys]
    for start in range(0, tree.num_entries, CHUNK):
        arr = tree.arrays(want, entry_start=start, entry_stop=start + CHUNK)
        for ie in range(len(arr)):
            ev = {k: ak.to_numpy(arr[k][ie]) for k in want}
            one_event(ev, add, addh, recs, jpsi, bmes, generic)
        del arr
    out = {"scenario": mask, "file": p, "n_events": cnt["events"], "counters": cnt,
           "hist": {k: v.tolist() for k, v in hist.items()},
           "bins": {"pt": PT_BINS, "abs_eta": ETA_BINS, "r": R_BINS}, "jpsi": jpsi, "b_mesons": bmes,
           "generic": generic}
    save = {}
    for kind, rows in recs.items():
        if rows:
            for k in rows[0]:
                save[f"{kind}_{k}"] = np.array([r[k] for r in rows])
    json.dump(out, open(os.path.join(OUT, f"study_{tag}.json"), "w"), indent=1)
    np.savez_compressed(os.path.join(OUT, f"study_{tag}.npz"), **save)      # written last: marks the file as done


def one_event(ev, add, addh, recs, jpsi, bmes, generic):
    evid = (int(ev["run"]), int(ev["luminosityBlock"]), int(ev["event"]))
    add("events")
    pdg, bx, evt = ev["L1TTP_pdgId"], ev["L1TTP_bx"], ev["L1TTP_evt"]
    pt, eta, phi = ev["L1TTP_pt"], ev["L1TTP_eta"], ev["L1TTP_phi"]
    vx, vy, vz = ev["L1TTP_vx"], ev["L1TTP_vy"], ev["L1TTP_vz"]

    # ---- K0S -> pi+ pi- by pairing pions with a bit-identical production vertex
    ipi = np.nonzero(np.abs(pdg) == 211)[0]
    order = np.lexsort((pdg[ipi], vz[ipi], vy[ipi], vx[ipi], evt[ipi], bx[ipi]))
    s = ipi[order]
    same = (bx[s][1:] == bx[s][:-1]) & (evt[s][1:] == evt[s][:-1]) & (vx[s][1:] == vx[s][:-1]) & \
           (vy[s][1:] == vy[s][:-1]) & (vz[s][1:] == vz[s][:-1])
    # group boundaries: a vertex with exactly two pions, of opposite charge
    newgrp = np.concatenate([[True], ~same])
    gid = np.cumsum(newgrp) - 1
    size = np.bincount(gid)
    first = np.nonzero(newgrp)[0]
    two = first[size == 2]
    a, b = s[two], s[two + 1]                       # sorted by pdgId: a = pi- (-211), b = pi+ (211)
    ok = (pdg[a] == -211) & (pdg[b] == 211)
    a, b = a[ok], b[ok]
    A, B = p4(pt[a], eta[a], phi[a], MPI), p4(pt[b], eta[b], phi[b], MPI)
    E, px, py, pz = (A[i] + B[i] for i in range(4))
    m = np.sqrt(np.maximum(E * E - px * px - py * py - pz * pz, 0))
    add("pion_pair_vertices", len(m))
    add("pion_pair_vertices_sideband_0.45_0.55", ((np.abs(m - MK0) < 0.05) & (np.abs(m - MK0) >= 0.001)).sum())
    k = np.abs(m - MK0) < 0.001
    a, b, px, py, pz = a[k], b[k], px[k], py[k], pz[k]
    kpt = np.hypot(px, py)
    keta = np.arcsinh(pz / np.maximum(kpt, 1e-9))
    kphi = np.arctan2(py, px)
    r = np.hypot(vx[a], vy[a])
    org = origin_of(bx[a], evt[a])
    pa, pb = pt[a] * np.cosh(eta[a]), pt[b] * np.cosh(eta[b])
    acc = lambda i: (pt[i] > 2) & (np.abs(eta[i]) < 2.4)  # noqa: E731
    both_acc = acc(a) & acc(b)
    both_p1 = (pa > 1) & (pb > 1)
    for o, name in enumerate(ORIGINS):
        q = org == o
        add(f"k0s_pipi/{name}/all_visible", q.sum())
        add(f"k0s_pipi/{name}/abs_eta_lt_2.4", (q & (np.abs(keta) < 2.4)).sum())
        add(f"k0s_pipi/{name}/both_pions_p_gt_1", (q & both_p1).sum())
        add(f"k0s_pipi/{name}/both_pions_pt_gt_2_abs_eta_lt_2.4", (q & both_acc).sum())
        addh(f"k0s_pipi/{name}/all_visible/pt", kpt[q], PT_BINS)
        addh(f"k0s_pipi/{name}/all_visible/abs_eta", np.abs(keta[q]), ETA_BINS)
        addh(f"k0s_pipi/{name}/all_visible/r", r[q], R_BINS)
        c = q & (np.abs(keta) < 2.4)
        addh(f"k0s_pipi/{name}/abs_eta_lt_2.4/pt", kpt[c], PT_BINS)
        addh(f"k0s_pipi/{name}/abs_eta_lt_2.4/r", r[c], R_BINS)
        c = q & both_p1
        addh(f"k0s_pipi/{name}/both_pions_p_gt_1/pt", kpt[c], PT_BINS)
        addh(f"k0s_pipi/{name}/both_pions_p_gt_1/r", r[c], R_BINS)
        c = q & both_acc
        addh(f"k0s_pipi/{name}/both_pions_pt_gt_2_abs_eta_lt_2.4/pt", kpt[c], PT_BINS)
        addh(f"k0s_pipi/{name}/both_pions_pt_gt_2_abs_eta_lt_2.4/r", r[c], R_BINS)
    n_hard_k0 = int((org == 0).sum())
    n_hard_k0_acc = int(((org == 0) & both_acc).sum())

    # kept K0S: hard interaction, or in-time with a pion above the L1 threshold
    keep = np.nonzero((org == 0) | ((org == 1) & (acc(a) | acc(b))))[0]
    tp_index = np.concatenate([a[keep], b[keep]])
    info = {c: track_info(ev, c, tp_index) for c in CHAINS}
    cl = cluster_mask(ev, tp_index)
    nk = len(keep)
    for h, (side, partner) in enumerate(((a, b), (b, a))):
        for n_, kk in enumerate(keep):
            row = h * nk + n_
            i = side[kk]
            rec = {"run": evid[0], "lumi": evid[1], "event": evid[2], "k0_id": int(kk), "origin": int(org[kk]),
                   "k0_pt": kpt[kk], "k0_eta": keta[kk], "k0_phi": kphi[kk], "k0_r": r[kk],
                   "vx": vx[i], "vy": vy[i], "vz": vz[i], "charge": 1 if h else -1,
                   "pt": pt[i], "eta": eta[i], "phi": phi[i], "d0": ev["L1TTP_d0"][i], "z0": ev["L1TTP_z0"][i],
                   "partner_pt": pt[partner[kk]], "partner_eta": eta[partner[kk]], "cluster_mask": cl[row]}
            for c in CHAINS:
                for f, v in info[c].items():
                    rec[f"{c}_{f}"] = v[row]
            recs["pion"].append(rec)

    # ---- neutral K0S tracking particles of the hard interaction with a kept generator ancestor
    g_pdg, g_mo = ev["GenPart_pdgId"], ev["GenPart_genPartIdxMother"].astype(int)
    gb = is_b_hadron(g_pdg)

    def b_ancestor(i):
        """GenPart index of the nearest b-hadron ancestor (the particle itself included), or -1."""
        n = 0
        while i >= 0 and n < 60:
            if gb[i]:
                return int(i)
            i, n = g_mo[i], n + 1
        return -1

    kz = np.nonzero((pdg == 310) & (bx == 0) & (evt == 0))[0]
    add("k0s_neutral_tp/hard", len(kz))
    k0_b = []
    for i in kz:
        g = int(ev["L1TTP_genPartIdx"][i])
        anc = -3 - g if g <= -3 else (g if g >= 0 else -1)
        ba = b_ancestor(anc) if anc >= 0 else -1
        add("k0s_neutral_tp/hard/with_kept_ancestor", anc >= 0)
        add("k0s_neutral_tp/hard/with_b_hadron_ancestor", ba >= 0)
        if ba >= 0:
            k0_b.append((ba, int(g_pdg[ba]), float(pt[i]), float(eta[i]), float(phi[i])))

    # ---- B0 and B_s (the decaying copy: no daughter of the same species, mixing included)
    for sp_ in (511, 531):
        idx = np.nonzero(np.abs(g_pdg) == sp_)[0]
        n_dec = 0
        for i in idx:
            d = np.nonzero(g_mo == i)[0]
            if np.any(np.abs(g_pdg[d]) == sp_):
                continue
            n_dec += 1
            bmes.append({"event": evid, "pdgId": int(g_pdg[i]), "pt": float(ev["GenPart_pt"][i]),
                         "eta": float(ev["GenPart_eta"][i])})
        add(f"b_mesons/{sp_}", n_dec)
        add(f"events_with/{sp_}", n_dec > 0)

    # ---- J/psi
    n_jpsi_mumu = 0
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
               "b_ancestor_pdgId": int(g_pdg[ba]) if ba >= 0 else 0, "to_mumu": len(mu) == 2,
               "n_hard_k0s_pipi_in_event": n_hard_k0, "n_hard_k0s_pipi_both_pions_in_acceptance": n_hard_k0_acc}
        add("jpsi/all")
        add("jpsi/from_b", ba >= 0)
        # K0S of the same b hadron: (a) neutral K0S tracking particles whose kept ancestor chain reaches that b hadron
        rec["k0s_tp_same_b_hadron"] = [x for x in k0_b if x[0] == ba] if ba >= 0 else []
        # (b) kinematics: mass of J/psi + each hard-interaction K0S -> pi pi, and how close the K0S line of flight
        #     passes to the J/psi vertex
        hk = np.nonzero(org == 0)[0]
        Ej, pxj, pyj, pzj = p4(ev["GenPart_pt"][i:i + 1], ev["GenPart_eta"][i:i + 1], ev["GenPart_phi"][i:i + 1], MJPSI)
        cand = []
        for kk in hk:
            ek = np.sqrt(px[kk] ** 2 + py[kk] ** 2 + pz[kk] ** 2 + MK0 ** 2)
            mm = np.sqrt(max((Ej[0] + ek) ** 2 - (pxj[0] + px[kk]) ** 2 - (pyj[0] + py[kk]) ** 2
                             - (pzj[0] + pz[kk]) ** 2, 0))
            u = np.array([px[kk], py[kk], pz[kk]])
            u = u / np.linalg.norm(u)
            dv = np.array([vx[a[kk]], vy[a[kk]], vz[a[kk]]], float) - np.array(rec["vertex"])
            miss = float(np.linalg.norm(dv - np.dot(dv, u) * u))
            cand.append({"mass": float(mm), "line_to_jpsi_vertex_cm": miss, "k0_pt": float(kpt[kk]),
                         "k0_r": float(r[kk]), "forward": bool(np.dot(dv, u) > 0)})
        rec["k0s_candidates"] = [c for c in cand if c["line_to_jpsi_vertex_cm"] < 0.01 or abs(c["mass"] - 5.32) < 0.15]
        if len(mu) == 2:
            n_jpsi_mumu += 1
            add("jpsi/to_mumu")
            add("jpsi/to_mumu/from_b", ba >= 0)
            mpt, meta = ev["GenPart_pt"][mu], ev["GenPart_eta"][mu]
            inacc = bool(np.all((mpt > 2) & (np.abs(meta) < 2.4)))
            add("jpsi/to_mumu/both_muons_pt_gt_2_abs_eta_lt_2.4", inacc)
            rec["muon_pt"], rec["muon_eta"] = [float(x) for x in mpt], [float(x) for x in meta]
            tpi = []
            for x in mu:
                w = np.nonzero((ev["L1TTP_genPartIdx"] == x) & (np.abs(pdg) == 13))[0]
                tpi.append(int(w[0]) if len(w) else -1)
            tpi = np.array(tpi)
            minfo = {c: track_info(ev, c, tpi) for c in CHAINS}
            mcl = cluster_mask(ev, tpi)
            for n_, x in enumerate(mu):
                mr = {"run": evid[0], "lumi": evid[1], "event": evid[2], "from_b": ba >= 0, "tp_index": tpi[n_],
                      "jpsi_pt": rec["pt"], "pt": mpt[n_], "eta": meta[n_], "partner_pt": mpt[1 - n_],
                      "partner_eta": meta[1 - n_],
                      "d0": ev["L1TTP_d0"][tpi[n_]] if tpi[n_] >= 0 else np.nan,
                      "z0": ev["L1TTP_z0"][tpi[n_]] if tpi[n_] >= 0 else np.nan, "cluster_mask": mcl[n_]}
                for c in CHAINS:
                    for f, v in minfo[c].items():
                        mr[f"{c}_{f}"] = v[n_]
                recs["muon"].append(mr)
        jpsi.append(rec)
    add("events_with/jpsi", np.any(g_pdg == 443))
    add("events_with/jpsi_to_mumu", n_jpsi_mumu > 0)
    add("events_with/hard_k0s_pipi", n_hard_k0 > 0)
    add("events_with/hard_k0s_pipi_both_pions_in_acceptance", n_hard_k0_acc > 0)
    add("events_with/jpsi_and_hard_k0s_pipi", bool(np.any(g_pdg == 443)) and n_hard_k0 > 0)
    add("events_with/jpsi_to_mumu_and_hard_k0s_pipi", n_jpsi_mumu > 0 and n_hard_k0 > 0)
    add("events_with/jpsi_to_mumu_and_hard_k0s_pipi_both_pions_in_acceptance", n_jpsi_mumu > 0 and n_hard_k0_acc > 0)

    # ---- generic charged particles above the L1 threshold (context for a generic gen-particle -> track model)
    ch = np.nonzero((ev["L1TTP_charge"] != 0) & (bx == 0) & (pt > 2) & (np.abs(eta) < 2.4))[0]
    rp = np.hypot(vx[ch], vy[ch])
    rb = np.digitize(rp, R_BINS[1:-1])
    og = np.where(evt[ch] == 0, 0, 1)
    ap = np.abs(pdg[ch])
    sp_class = np.select([ap == 211, ap == 321, ap == 2212, ap == 11, ap == 13], [0, 1, 2, 3, 4], 5)
    for c, (ot, sp) in CHAINS.items():
        tpi = ev[f"{ot}_tpIdx"]
        has = np.isin(ch, tpi[tpi >= 0])
        refit = np.zeros(len(ch), bool)
        if f"{sp}_spixRefitPerformed" in ev:
            l1 = ev[f"{sp}_l1TrackIdx"]
            okk = (l1 >= 0) & ev[f"{sp}_spixRefitPerformed"].astype(bool) & (ev[f"{sp}_spixNAcceptedHits"] > 0)
            refit = np.isin(ch, tpi[l1[okk]][tpi[l1[okk]] >= 0])
        key = og * 1000 + sp_class * 10 + rb
        for kk in np.unique(key):
            q = key == kk
            g = generic.setdefault(f"{ORIGINS[kk // 1000]}/{['pion', 'kaon', 'proton', 'electron', 'muon', 'other'][(kk // 10) % 100]}/r{kk % 10}", {})
            if c == "prompt":
                g["n"] = g.get("n", 0) + int(q.sum())
            g[f"{c}_track"] = g.get(f"{c}_track", 0) + int(has[q].sum())
            g[f"{c}_refit_with_hits"] = g.get(f"{c}_refit_with_hits", 0) + int(refit[q].sum())


if __name__ == "__main__":
    main()
