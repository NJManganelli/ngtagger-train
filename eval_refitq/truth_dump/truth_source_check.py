"""Truth-source check on the TTbar PU200 file: which particles have sim hits in the Inner Tracker pixel modules,
which have pixel digi sim links, which have TrackingParticles. Reads a few events at a time, raw.
usage: python -I truth_source_check.py FILE EVENT [EVENT ...]  -> prints numbers, writes check_<events>.json
"""
import json
import sys
from collections import Counter

import numpy as np
import uproot

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import edmraw as er  # noqa: E402

PIX = ["PixelBarrelLowTof", "PixelBarrelHighTof", "PixelEndcapLowTof", "PixelEndcapHighTof"]


def key(eid, tid):
    return (np.asarray(eid, np.uint64) << np.uint64(32)) | np.asarray(tid, np.uint64)


def main():
    path = sys.argv[1]
    events = [int(x) for x in sys.argv[2:]]
    f = uproot.open(path)
    t = f["Events"]

    def br(name):
        return t[name][name + "obj"]

    b_sh = {c: br(f"PSimHits_g4SimHits_TrackerHits{c}_SIM.") for c in PIX}
    b_st = br("SimTracks_g4SimHits__SIM.")
    b_sv = br("SimVertexs_g4SimHits__SIM.")
    b_ln = br("PixelDigiSimLinkedmDetSetVector_simSiPixelDigis_Pixel_HLT.")
    b_tp = br("TrackingParticles_mix_MergedTrackTruth_HLT.")
    b_tv = br("TrackingVertexs_mix_MergedTrackTruth_HLT.")
    report = {}
    for ev in events:
        r = {}
        sh = {c: er.decode_psimhits(er.raw_entry(b_sh[c], ev)) for c in PIX}
        st = er.decode_simtracks(er.raw_entry(b_st, ev))
        sv = er.decode_simvertices(er.raw_entry(b_sv, ev))
        ln = er.decode_simlinks(er.raw_entry(b_ln, ev))
        tp = er.decode_trackingparticles(er.raw_entry(b_tp, ev))
        tv = er.decode_trackingvertices(er.raw_entry(b_tv, ev))

        # --- sim hits (the TrackerHitsPixel collections also hold the Outer Tracker PS macro-pixel sensors:
        #     subdet 4/5; the Inner Tracker is subdet 1 (barrel) and 2 (endcap))
        allsh0 = {k: np.concatenate([sh[c][k] for c in PIX]) for k in sh[PIX[0]]}
        coll = np.concatenate([np.full(len(sh[c]["detId"]), i) for i, c in enumerate(PIX)])
        itm = ((allsh0["detId"] >> 25) & 7) <= 2
        r["simhits_all_subdets_per_collection"] = {c: int(len(sh[c]["detId"])) for c in PIX}
        r["simhits_IT_per_collection"] = {c: int(np.sum(itm & (coll == i))) for i, c in enumerate(PIX)}
        allsh = {k: v[itm] for k, v in allsh0.items()}
        coll = coll[itm]
        r["simhit_eventId_values"] = {hex(int(k)): int(v) for k, v in Counter(allsh["eventId"].tolist()).items()}
        r["simhit_subdet_all"] = {int(k): int(v) for k, v in Counter(((allsh0["detId"] >> 25) & 7).tolist()).items()}
        r["simtracks"] = int(len(st["trackId"]))
        r["simtrack_eventId_values"] = {hex(int(k)): int(v) for k, v in Counter(st["eventId"].tolist()).items()}
        r["simvertices"] = int(len(sv["vtxId"]))
        sh_tracks = np.unique(allsh["trackId"])
        r["simhit_unique_trackIds"] = int(len(sh_tracks))
        st_ids = set(st["trackId"].tolist())
        r["simhit_trackIds_not_in_SimTracks"] = int(sum(1 for x in sh_tracks.tolist() if x not in st_ids))
        sh_pairs = set(zip(allsh["detId"].tolist(), allsh["trackId"].tolist()))
        r["simhit_unique_module_track_pairs"] = len(sh_pairs)
        r["simhit_pairs_with_multiple_hits"] = int(sum(1 for v in Counter(zip(allsh["detId"].tolist(), allsh["trackId"].tolist())).values() if v > 1))
        r["simhit_processType"] = {int(k): int(v) for k, v in Counter(allsh["processType"].tolist()).most_common(8)}
        r["simhit_particleType_top"] = {int(k): int(v) for k, v in Counter(allsh["particleType"].tolist()).most_common(10)}
        stp = st["p4"]
        st_pt = np.hypot(stp[:, 0], stp[:, 1])
        st_ptmap = dict(zip(st["trackId"].tolist(), st_pt.tolist()))
        st_pid = dict(zip(st["trackId"].tolist(), st["pdgId"].tolist()))
        sh_tr_pt = np.array([st_ptmap.get(x, np.nan) for x in sh_tracks.tolist()])
        r["simhit_tracks_pt_quantiles"] = np.nanquantile(sh_tr_pt, [0.0, 0.1, 0.5, 0.9, 1.0]).round(4).tolist()
        r["simhit_tracks_pt_below_1GeV"] = int(np.sum(sh_tr_pt < 1.0))
        r["simhit_tracks_neutral"] = int(sum(1 for x in sh_tracks.tolist() if st_pid.get(x, 0) in (22, 2112, -2112, 130, 310, 111, 12, 14, 16)))

        # --- sim links
        eid = ln["eventId"]
        bx = er.eid_bx(eid)
        evn = er.eid_event(eid)
        hard = (bx == 0) & (evn == 0)
        r["links"] = int(len(eid))
        r["links_hard"] = int(hard.sum())
        r["links_bx_counts"] = {int(k): int(v) for k, v in sorted(Counter(bx.tolist()).items())}
        lk = key(eid, ln["trackId"])
        r["link_unique_particles"] = int(len(np.unique(lk)))
        r["link_unique_particles_hard"] = int(len(np.unique(lk[hard])))
        r["link_unique_particles_pileup"] = int(len(np.unique(lk[~hard])))
        r["link_unique_pileup_interactions"] = int(len(np.unique(eid[~hard])))
        # unique (module, particle) crossings
        mp = np.unique(np.stack([ln["detId"].astype(np.uint64), lk]), axis=1)
        mp_hard = (er.eid_bx((mp[1] >> np.uint64(32)).astype(np.int64)) == 0) & (er.eid_event((mp[1] >> np.uint64(32)).astype(np.int64)) == 0)
        r["link_module_particle_pairs"] = int(mp.shape[1])
        r["link_module_particle_pairs_hard"] = int(mp_hard.sum())
        r["link_module_particle_pairs_pileup"] = int((~mp_hard).sum())
        r["link_modules"] = int(len(np.unique(ln["detId"])))
        # hard-interaction link pairs vs sim-hit pairs
        hard_pairs = set(zip(mp[0][mp_hard].tolist(), (mp[1][mp_hard] & np.uint64(0xFFFFFFFF)).tolist()))
        r["hard_link_pairs_with_simhit"] = len(hard_pairs & sh_pairs)
        r["hard_link_pairs_without_simhit"] = len(hard_pairs - sh_pairs)
        r["simhit_pairs_without_link"] = len(sh_pairs - hard_pairs)
        # sim-hit pairs without link: energy loss / tof of those hits
        nolink = sh_pairs - hard_pairs
        m_nl = np.array([(d, tr) in nolink for d, tr in zip(allsh["detId"].tolist(), allsh["trackId"].tolist())])
        if m_nl.any():
            r["simhit_without_link_eloss_keV_median"] = float(np.median(allsh["eloss"][m_nl]) * 1e6)
            r["simhit_without_link_tof_ns_quantiles"] = np.quantile(allsh["tof"][m_nl], [0.1, 0.5, 0.9]).round(2).tolist()
            r["simhit_without_link_from_HighTof"] = int(np.sum(m_nl & ((coll == 1) | (coll == 3))))
            r["simhit_without_link_eloss_below_2keV"] = int(np.sum(m_nl & (allsh["eloss"] < 2e-6)))
            r["simhits_IT"] = int(len(m_nl))
            r["simhits_IT_without_link"] = int(m_nl.sum())

        # --- tracking particles
        ntp = len(tp["nHits"])
        tp_eid = np.array([g["eventId"][0] if len(g["eventId"]) else 0 for g in tp["g4"]], np.int64)
        tp_p4 = np.array([g["p4"][0] if len(g["eventId"]) else [np.nan] * 4 for g in tp["g4"]])
        tp_pt = np.hypot(tp_p4[:, 0], tp_p4[:, 1])
        tp_pid = np.array([g["pdgId"][0] if len(g["eventId"]) else 0 for g in tp["g4"]])
        tp_ng4 = np.array([len(g["eventId"]) for g in tp["g4"]])
        tp_hard = (er.eid_bx(tp_eid) == 0) & (er.eid_event(tp_eid) == 0)
        r["tps"] = int(ntp)
        r["tps_hard"] = int(tp_hard.sum())
        r["tps_pileup"] = int((~tp_hard).sum())
        r["tps_no_g4track"] = int((tp_ng4 == 0).sum())
        r["tps_bx_counts"] = {int(k): int(v) for k, v in sorted(Counter(er.eid_bx(tp_eid).tolist()).items())}
        r["tps_pt_min_hard_pileup"] = [float(np.nanmin(tp_pt[tp_hard])), float(np.nanmin(tp_pt[~tp_hard]))]
        r["tps_pt_below_1GeV_hard_pileup"] = [int(np.sum(tp_pt[tp_hard] < 1.0)), int(np.sum(tp_pt[~tp_hard] < 1.0))]
        r["tps_pt_below_0p99GeV"] = int(np.sum(tp_pt < 0.99))
        r["tps_with_trackerhits"] = int(np.sum(tp["nTrackerHits"] > 0))
        r["tps_with_gen_link"] = int(sum(1 for k in tp["genKeys"] if len(k)))
        r["tps_neutral_pid_count"] = int(np.sum(np.isin(np.abs(tp_pid), [22, 2112, 130, 310, 111, 12, 14, 16])))
        tpkeys = {}
        for i, g in enumerate(tp["g4"]):
            for e_, t_ in zip(g["eventId"].tolist(), g["trackId"].tolist()):
                tpkeys[(int(e_) << 32) | int(t_)] = i
        r["tp_g4tracks_total"] = int(tp_ng4.sum())
        # link particles matched to a TP
        ulk = np.unique(lk)
        ul_hard = (er.eid_bx((ulk >> np.uint64(32)).astype(np.int64)) == 0) & (er.eid_event((ulk >> np.uint64(32)).astype(np.int64)) == 0)
        has_tp = np.array([int(x) in tpkeys for x in ulk.tolist()])
        r["link_particles_with_TP_hard"] = [int(has_tp[ul_hard].sum()), int(ul_hard.sum())]
        r["link_particles_with_TP_pileup"] = [int(has_tp[~ul_hard].sum()), int((~ul_hard).sum())]
        pair_has_tp = np.array([int(x) in tpkeys for x in mp[1].tolist()])
        r["link_pairs_with_TP_hard"] = [int(pair_has_tp[mp_hard].sum()), int(mp_hard.sum())]
        r["link_pairs_with_TP_pileup"] = [int(pair_has_tp[~mp_hard].sum()), int((~mp_hard).sum())]
        # charge deposited (link fraction summed per digi is per-channel; count links as proxy)
        link_has_tp = np.array([int(x) in tpkeys for x in lk.tolist()])
        r["links_with_TP_fraction_hard_pileup"] = [float(link_has_tp[hard].mean()), float(link_has_tp[~hard].mean())]
        # the hard-interaction TP keys: do they use eventId 0x7F0000 like the links?
        r["tp_hard_eventId_values"] = {hex(int(k)): int(v) for k, v in Counter(tp_eid[tp_hard].tolist()).items()}
        r["link_hard_eventId_values"] = {hex(int(k)): int(v) for k, v in Counter(eid[hard].tolist()).items()}
        # do PU TPs have tracker hits counted (nTrackerHits > 0) although no PSimHits are stored?
        r["tps_pileup_with_trackerhits"] = int(np.sum((tp["nTrackerHits"] > 0) & ~tp_hard))
        # link-particle pt for hard interaction (from SimTracks) -> below 1 GeV share
        hard_tids = (ulk[ul_hard] & np.uint64(0xFFFFFFFF)).tolist()
        hpt = np.array([st_ptmap.get(int(x), np.nan) for x in hard_tids])
        r["hard_link_particles_pt_below_1GeV"] = int(np.sum(hpt < 1.0))
        r["hard_link_particles_not_in_SimTracks"] = int(np.sum(np.isnan(hpt)))
        # composition of hard-interaction particles that deposit charge (proxy for the pile-up particles, whose
        # SimTracks are not stored)
        st_gen = dict(zip(st["trackId"].tolist(), st["igenpart"].tolist()))
        cat = Counter()
        pdgc = Counter()
        for x, p in zip(hard_tids, hpt.tolist()):
            if np.isnan(p):
                cat["not stored as SimTrack"] += 1
                continue
            prim = "generator" if st_gen[int(x)] >= 0 else "GEANT secondary"
            ptb = "pt<0.1" if p < 0.1 else ("0.1<=pt<1" if p < 1 else "pt>=1")
            cat[f"{prim}, {ptb}"] += 1
            pdgc[int(st_pid[int(x)])] += 1
        r["hard_link_particle_categories"] = dict(cat)
        r["hard_link_particle_pdg_top"] = dict(pdgc.most_common(8))
        # same for module-particle pairs (crossings)
        hp_t = (mp[1][mp_hard] & np.uint64(0xFFFFFFFF)).tolist()
        cc = Counter()
        for x in hp_t:
            p = st_ptmap.get(int(x), np.nan)
            cc["not stored" if np.isnan(p) else ("pt<0.1" if p < 0.1 else ("0.1<=pt<1" if p < 1 else "pt>=1"))] += 1
        r["hard_link_pairs_by_pt"] = dict(cc)
        # pixel-equivalents (sum of link fractions) by origin and TP availability
        fr = ln["fract"]
        r["pixel_equivalents_hard"] = float(fr[hard].sum())
        r["pixel_equivalents_pileup_with_TP"] = float(fr[~hard & link_has_tp].sum())
        r["pixel_equivalents_pileup_without_TP"] = float(fr[~hard & ~link_has_tp].sum())
        # TPs below 1 GeV: ancestors of a selected TP? (decay vertex is the parent vertex of another TP)
        pvset = set(tp["parentVertex"].tolist())
        low = np.where(tp_pt < 0.999)[0]
        anc = sum(1 for i in low if any(int(k) in pvset for k in tp["decayVertices"][i]))
        r["tps_below_1GeV_that_are_ancestors"] = [int(anc), int(len(low))]
        # pile-up TPs that deposit charge in the IT vs pile-up TPs with tracker hits
        tp_in_links = np.zeros(ntp, bool)
        ukset = set(int(x) for x in ulk.tolist())
        for i, g in enumerate(tp["g4"]):
            tp_in_links[i] = any(((int(e_) << 32) | int(t_)) in ukset for e_, t_ in zip(g["eventId"].tolist(), g["trackId"].tolist()))
        r["tps_with_IT_charge_hard_pileup"] = [int(np.sum(tp_in_links & tp_hard)), int(np.sum(tp_in_links & ~tp_hard))]
        # vertices
        r["tvs"] = int(len(tv["inVolume"]))
        report[ev] = r
        print(f"=== event {ev}")
        for k, v in r.items():
            print(f"  {k}: {v}")
        del sh, st, sv, ln, tp, tv
    out = f"check_{'_'.join(map(str, events))}.json"
    with open(out, "w") as fo:
        json.dump(report, fo, indent=1)
    print("wrote", out)


if __name__ == "__main__":
    main()
