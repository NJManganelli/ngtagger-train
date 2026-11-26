"""Phase 2, B5: the displaced-seed chain's output joined with the phase-2 prompt chain's output, duplicate removal across
both, and the metrics against the hybrid's extended tracks (L1TExtTrack) on the same events.

  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 python -B dchain_eval.py scan          validation: every config -> dpick.json
  OTF_TAG=_p2 OTF_WIN=4 OTF_CANDS=cands4 python -B dchain_eval.py final <group> chosen config, records + bootstrap
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

import otcommon as C
import geom as G
import chain as CH
import fittables as FT
import dchain as DC

D_RANK = {8: 9, 9: 10, 10: 11, 11: 12}            # after the prompt seed ranks (1-8)
D0_BINS = [0.0, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0]
RV_BINS = [0.0, 0.5, 2.0, 5.0, 10.0, 15.0, 20.0]


def prompt_tracks(sample, f, nt=50):
    """The phase-2 prompt chain's kept tracks (stub rows, params, particle) for one file, recomputed from the stored
    candidates and scores with the picked phase-2 configuration. Phase 3: with OTF_PTRK=<name>, read from (or, in
    `ptrk` mode, written to) out/ptrk_<name>_<sample>_fNN.npz, so the displaced run does not hold the prompt chain's
    memory as well (the lane's 1.4 GB guard)."""
    name = os.environ.get("OTF_PTRK")
    if name and not _PTRK_WRITE:
        d = np.load(os.path.join(C.OUT, f"ptrk_{name}_{sample}_f{f:02d}.npz"))
        return {k: d[k] for k in d.files}
    ch = json.load(open(os.path.join(C.OUT, f"pick_n{nt}{C.T}_ttbar_f08.json")))["chosen"]
    sd, cd, scores = CH.load_inputs(sample, f, nt, False)
    tab = FT.Table()
    score = scores[nt]
    TOP, SEC = CH.per_surface(sd, cd, score)
    F, opt, R, nproj, chi2, ndf, params, ok = CH.run_config(sd, cd, score, TOP, SEC, ch["tau"], ch["price"], tab)
    cn = chi2 / np.maximum(ndf, 1)
    acc = ok & (cn < ch["C"])
    keep = CH.dr_and_sector(sd, R, acc, params, cn, nproj + 2)
    idx = np.flatnonzero(keep)
    return {"ev": sd["s_ev"][idx], "sector": sd["s_sector"][idx], "rows": R[idx], "par": params[idx],
            "nst": nproj[idx] + 2, "cn": cn[idx]}


def ext_tracks(sample, f, nev):
    import uproot
    t = uproot.open(C.nano_path(sample, f))["Events"]
    a = t.arrays([f"L1TExtTrack_{c}" for c in ("rInv", "phi", "d0", "tanL", "z0", "seedType")]
                 + ["L1TExtTrackStub_trackIdx", "L1TExtTrackStub_otStubIdx", "L1TOTStub_tpIdxInner",
                    "L1TOTStub_tpIdxOuter"], library="np")
    out = {"ev": [], "par": [], "tp": [], "seed": []}
    ci = [np.asarray(x, np.int64) for x in a["L1TOTStub_tpIdxInner"]]
    co = [np.asarray(x, np.int64) for x in a["L1TOTStub_tpIdxOuter"]]
    for e in range(nev):
        ti = np.asarray(a["L1TExtTrackStub_trackIdx"][e], np.int64)
        so = np.asarray(a["L1TExtTrackStub_otStubIdx"][e], np.int64)
        n = len(a["L1TExtTrack_rInv"][e])
        for k in range(n):
            out["tp"].append(C.track_tp(ci[e], co[e], so[ti == k]))
        out["ev"].append(np.full(n, e))
        out["par"].append(np.column_stack([a["L1TExtTrack_rInv"][e], a["L1TExtTrack_phi"][e], a["L1TExtTrack_d0"][e],
                                           a["L1TExtTrack_tanL"][e], a["L1TExtTrack_z0"][e]]))
        out["seed"].append(a["L1TExtTrack_seedType"][e])
    return {"ev": np.concatenate(out["ev"]), "par": np.concatenate(out["par"]), "tp": np.asarray(out["tp"]),
            "seed": np.concatenate(out["seed"])}, ci, co


def displaced_kept(sd, dt, i, prompt):
    """Nonant rule and duplicate removal for config i: displaced tracks against each other (seed rank, more stubs,
    lower chi2 / ndf) and against the kept prompt tracks (a displaced track sharing >= 3 stubs with one is dropped)."""
    si = dt[f"c{i}_seed_idx"]
    rows = np.column_stack([sd["s_si"][si], sd["s_sm"][si], sd["s_so"][si], dt[f"c{i}_rows"]])
    par = dt[f"c{i}_par"].astype(np.float64)
    sec = sd["s_sector"][si]
    phicrit = par[:, 1] - np.arcsin(np.clip(0.5 * 55.0 * par[:, 0] + par[:, 2] / 55.0, -1, 1))
    ok = np.abs(G.wrap(phicrit - 2 * np.pi * sec / 9)) <= np.pi / 9
    ev = sd["s_ev"][si]
    ne = ev.astype(np.int64) * 9 + sec
    pne = prompt["ev"].astype(np.int64) * 9 + prompt["sector"]
    rank = np.array([D_RANK[int(s)] for s in sd["s_seed"][si]]) if len(si) else np.zeros(0)
    cand = np.flatnonzero(ok)
    order = np.lexsort((dt[f"c{i}_cn"][cand], -dt[f"c{i}_nst"][cand], rank[cand], ne[cand]))
    cand = cand[order]
    keep = np.zeros(len(si), bool)
    pk = {}
    for j in np.argsort(pne, kind="stable"):
        pk.setdefault(int(pne[j]), []).append(set(int(x) for x in prompt["rows"][j] if x >= 0))
    starts = np.r_[0, np.flatnonzero(ne[cand][1:] != ne[cand][:-1]) + 1, len(cand)] if len(cand) else [0]
    for a_, b_ in zip(starts[:-1], starts[1:]):
        idx = cand[a_:b_]
        kept = list(pk.get(int(ne[idx[0]]), []))
        for i2 in idx:
            s = set(int(x) for x in rows[i2] if x >= 0)
            if any(len(s & k) >= 3 for k in kept):
                continue
            kept.append(s)
            keep[i2] = True
    return {"ev": ev[keep], "rows": rows[keep], "par": par[keep], "nst": dt[f"c{i}_nst"][keep], "cn": dt[f"c{i}_cn"][keep],
            "si": si[keep], "pos": np.flatnonzero(keep)}


def match_rows(ev, rows, ci, co):
    return np.array([C.track_tp(ci[e], co[e], r[r >= 0]) for e, r in zip(ev, rows)], np.int64)


def metrics(P, tracks_tp, tracks_ev, nev, pmask, d0abs):
    pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
    found = np.unique((tracks_ev[tracks_tp >= 0].astype(np.int64) << 32) | tracks_tp[tracks_tp >= 0])
    f = np.isin(pk, found)
    keys = (tracks_ev[tracks_tp >= 0].astype(np.int64) << 32) | tracks_tp[tracks_tp >= 0]
    _, cnt = np.unique(keys, return_counts=True)
    res = {"eff_displaced": float(f[pmask].mean()), "fakes_per_event": float(np.sum(tracks_tp < 0) / nev),
           "dups_per_event": float(np.sum(cnt - 1) / nev), "tracks_per_event": len(tracks_tp) / nev,
           "n_displaced_particles": int(pmask.sum())}
    loose = DC.loose_particle(P) & (P["p_nstub"] >= 4) & (P["p_nlay"] >= 4) & (np.hypot(P["p_vx"], P["p_vy"]) < 20)
    res["eff_vs_absd0"] = [float(f[loose & (d0abs >= lo) & (d0abs < hi)].mean()) if (loose & (d0abs >= lo) & (d0abs < hi)).any()
                           else None for lo, hi in zip(D0_BINS[:-1], D0_BINS[1:])]
    res["n_vs_absd0"] = [int((loose & (d0abs >= lo) & (d0abs < hi)).sum()) for lo, hi in zip(D0_BINS[:-1], D0_BINS[1:])]
    rv = np.hypot(P["p_vx"], P["p_vy"])
    res["eff_vs_rprod"] = [float(f[pmask & (rv >= lo) & (rv < hi)].mean()) if (pmask & (rv >= lo) & (rv < hi)).any()
                           else None for lo, hi in zip(RV_BINS[:-1], RV_BINS[1:])]
    res["n_vs_rprod"] = [int((pmask & (rv >= lo) & (rv < hi)).sum()) for lo, hi in zip(RV_BINS[:-1], RV_BINS[1:])]
    return res, f


def evaluate_file(sample, f, cfg_index=None, dt=None):
    sd = DC.load_dseeds(sample, f)
    P = DC.particle_table(sample, f)
    nev = len(sd["counts"])
    prompt = prompt_tracks(sample, f)
    ext, ci, co = ext_tracks(sample, f, nev)
    ptp = match_rows(prompt["ev"], prompt["rows"], ci, co)
    pmask = DC.displaced_particle(P, True)
    d0abs = np.abs(P["p_d0"])
    res = {"hybrid_ext": metrics(P, ext["tp"], ext["ev"], nev, pmask, d0abs)[0],
           "prompt_only": metrics(P, ptp, prompt["ev"], nev, pmask, d0abs)[0], "configs": []}
    cfgs = range(int(dt["ncfg"][0])) if cfg_index is None else [cfg_index]
    keep_records = {}
    for i in cfgs:
        dk = displaced_kept(sd, dt, i, prompt)
        dtp = match_rows(dk["ev"], dk["rows"], ci, co)
        tp_all = np.r_[ptp, dtp]
        ev_all = np.r_[prompt["ev"], dk["ev"]]
        m, _ = metrics(P, tp_all, ev_all, nev, pmask, d0abs)
        nt, tau, price, Cc = dt[f"c{i}_cfg"]
        m.update(ntrees=int(nt), tau=tau, price=price, C=Cc, index=i, displaced_tracks_per_event=len(dtp) / nev)
        res["configs"].append(m)
        if cfg_index is not None:
            keep_records = {"d_si": dk["si"], "d_rows": dk["rows"].astype(np.int32), "d_cn": dk["cn"],
                            "d_ev": dk["ev"], "d_tp": dtp, "d_par": dk["par"], "d_nst": dk["nst"], "p_ev": prompt["ev"],
                            "p_tp": ptp, "p_par": prompt["par"], "e_ev": ext["ev"], "e_tp": ext["tp"],
                            "e_par": ext["par"]}
            # phase 4: the per-track choice details of dchain's OTF_DREC_EXT mode, for the kept tracks
            for k in dt:
                if k.startswith(f"c{i}_ext_"):
                    keep_records["d_" + k[len(f"c{i}_"):]] = dt[k][dk["pos"]]
    return res, keep_records, P


# phase 3: OTF_DREC_TAG names the record set (scan, pick and evaluation files; empty = the phase-2 files)
REC = os.environ.get("OTF_DREC_TAG", "")


def cmd_scan():
    res = json.load(open(os.path.join(C.OUT, f"drun{REC}_ttbar_f08.json")))
    h = res["hybrid_ext"]
    ok = [g for g in res["configs"] if g["fakes_per_event"] <= h["fakes_per_event"]]
    best = {}
    for nt in (50, 20):
        cand = [g for g in ok if g["ntrees"] == nt]
        best[nt] = max(cand, key=lambda g: (round(g["eff_displaced"] / 0.0005), -g["dups_per_event"])) if cand else None
    res["chosen"] = best
    if os.environ.get("OTF_DPICK2") == "1":
        # phase 3, D3: (a) the highest efficiency at L1TExtTrack's validation fake rate (= chosen); (b) the lowest fake
        # rate at L1TExtTrack's validation efficiency (ties to the higher efficiency); None when the grid cannot reach
        res["chosen_a"] = best
        res["chosen_b"] = {}
        for nt in (50, 20):
            cand = [g for g in res["configs"] if g["ntrees"] == nt and g["eff_displaced"] >= h["eff_displaced"]]
            res["chosen_b"][nt] = min(cand, key=lambda g: (g["fakes_per_event"], -g["eff_displaced"])) if cand else None
        # the grid's reach: its loosest and tightest points
        res["grid_fakes_range"] = [min(g["fakes_per_event"] for g in res["configs"]),
                                   max(g["fakes_per_event"] for g in res["configs"])]
        res["grid_eff_range"] = [min(g["eff_displaced"] for g in res["configs"]),
                                 max(g["eff_displaced"] for g in res["configs"])]
    json.dump(res, open(os.path.join(C.OUT, f"dpick{REC}.json"), "w"), indent=1)
    print("hybrid ext", h)
    print("prompt only", res["prompt_only"])
    for nt in (50, 20):
        print("chosen", nt, best[nt])
        if "chosen_b" in res:
            print("chosen b", nt, res["chosen_b"][nt])


def residual_rows(P, ev, tp, par, pmask):
    """Per declared displaced particle with a matched track (the first one): {particle key: (1/R, d0, z0) residual,
    signs fixed per collection by the median of track x truth}."""
    pk = (P["p_ev"].astype(np.int64) << 32) | P["p_idx"].astype(np.int64)
    key = (ev.astype(np.int64) << 32) | np.maximum(tp, 0)
    ok = (tp >= 0) & np.isin(key, pk[pmask])
    key, pr = key[ok], par[ok]
    _, first = np.unique(key, return_index=True)
    key, pr = key[first], pr[first]
    o = np.argsort(pk)
    jj = o[np.searchsorted(pk[o], key)]
    tru = np.column_stack([P["p_charge"][jj] * G.C_B / P["p_pt"][jj], P["p_d0"][jj], P["p_z0"][jj]])
    cols = (0, 2, 4)
    res = np.empty((len(key), 3))
    for k, (c, tcol) in enumerate(zip(cols, range(3))):
        sgn = np.sign(np.median(pr[:, c] * tru[:, tcol])) if (k < 2 and len(key)) else 1.0
        res[:, k] = sgn * pr[:, c] - tru[:, tcol]
    return dict(zip(key.tolist(), res))


def widths(rows):
    if not rows:
        return {}
    R = np.array(rows)
    return {name: {"core": C.core(R[:, k]), "w95": C.w95(R[:, k])} for k, name in enumerate(("rinv", "d0", "z0"))} | \
        {"n": int(len(R))}


def cmd_final(group):
    # phase 3: OTF_DPICK_FILE / OTF_DPICK_KEY ("a" or "b") pick the point; the records are drec<REC>_n<nt>_*
    pk_ = json.load(open(os.path.join(C.OUT, os.environ.get("OTF_DPICK_FILE", f"dpick{REC}.json"))))
    key = os.environ.get("OTF_DPICK_KEY")
    chosen = pk_[f"chosen_{key}" if key else "chosen"]
    out = {}
    for nt in (50, 20):
        ch = chosen.get(str(nt))
        if ch is None or not os.path.exists(os.path.join(C.OUT, f"drun{REC}_n{nt}_{C.ROLES[group][0][0]}_f"
                                                                  f"{C.ROLES[group][0][1]:02d}.json")):
            continue
        agg = []
        recs = {}
        for sample, f in C.ROLES[group]:
            res = json.load(open(os.path.join(C.OUT, f"drun{REC}_n{nt}_{sample}_f{f:02d}.json")))
            rec = dict(np.load(os.path.join(C.OUT, f"drec{REC}_n{nt}_{sample}_f{f:02d}.npz")))
            P = DC.particle_table(sample, f)
            agg.append((res, len(DC.load_dseeds(sample, f)["counts"])))
            for k, v in rec.items():
                recs.setdefault(k, []).append(v)
            pm = DC.displaced_particle(P, True)
            mine = residual_rows(P, rec["d_ev"], rec["d_tp"], rec["d_par"], pm)
            hyb = residual_rows(P, rec["e_ev"], rec["e_tp"], rec["e_par"], pm)
            both = sorted(set(mine) & set(hyb))
            pooled = out.setdefault(f"n{nt}", {}).setdefault("_pooled", {"mine": [], "hyb": [], "mine_own": [], "hyb_own": []})
            pooled["mine"] += [mine[k] for k in both]
            pooled["hyb"] += [hyb[k] for k in both]
            pooled["mine_own"] += list(mine.values())
            pooled["hyb_own"] += list(hyb.values())
        # event-weighted combination
        nevs = np.array([n for _, n in agg])
        comb = {}
        for who in ("hybrid_ext", "prompt_only"):
            comb[who] = {k: float(np.sum([r[who][k] * n for (r, n) in agg]) / nevs.sum()) for k in
                         ("fakes_per_event", "dups_per_event", "tracks_per_event")}
            comb[who]["eff_displaced"] = float(np.sum([r[who]["eff_displaced"] * r[who]["n_displaced_particles"] for r, _ in agg])
                                               / max(1, np.sum([r[who]["n_displaced_particles"] for r, _ in agg])))
        cfg = [r["configs"][0] for r, _ in agg]
        comb["this_chain"] = {k: float(np.sum([c[k] * n for c, n in zip(cfg, nevs)]) / nevs.sum()) for k in
                              ("fakes_per_event", "dups_per_event", "tracks_per_event", "displaced_tracks_per_event")}
        comb["this_chain"]["eff_displaced"] = float(np.sum([c["eff_displaced"] * c["n_displaced_particles"] for c in cfg])
                                                    / max(1, np.sum([c["n_displaced_particles"] for c in cfg])))
        for who, src in (("hybrid_ext", [r["hybrid_ext"] for r, _ in agg]), ("this_chain", cfg),
                         ("prompt_only", [r["prompt_only"] for r, _ in agg])):
            ns = np.array([s["n_vs_absd0"] for s in src])
            es = np.array([[x if x is not None else 0.0 for x in s["eff_vs_absd0"]] for s in src])
            comb[who]["eff_vs_absd0"] = (np.sum(es * ns, 0) / np.maximum(ns.sum(0), 1)).tolist()
            comb[who]["n_vs_absd0"] = ns.sum(0).tolist()
            nr = np.array([s["n_vs_rprod"] for s in src])
            er = np.array([[x if x is not None else 0.0 for x in s["eff_vs_rprod"]] for s in src])
            comb[who]["eff_vs_rprod"] = (np.sum(er * nr, 0) / np.maximum(nr.sum(0), 1)).tolist()
            comb[who]["n_vs_rprod"] = nr.sum(0).tolist()
        out[f"n{nt}"]["combined"] = comb
        out[f"n{nt}"]["config"] = ch
        pooled = out[f"n{nt}"].pop("_pooled", None)
        if pooled:
            out[f"n{nt}"]["resolution_displaced_both_found"] = {"this chain (displaced-seed tracks)": widths(pooled["mine"]),
                                                                "hybrid extended": widths(pooled["hyb"])}
            out[f"n{nt}"]["resolution_displaced_own"] = {"this chain (displaced-seed tracks)": widths(pooled["mine_own"]),
                                                         "hybrid extended": widths(pooled["hyb_own"])}
    json.dump(out, open(os.path.join(C.OUT, f"deval{REC}_{group}.json"), "w"), indent=1)
    print(json.dumps({k: v.get("combined") for k, v in out.items()}, indent=1))


_PTRK_WRITE = False


def cmd_ptrk(sample, f):
    global _PTRK_WRITE
    _PTRK_WRITE = True
    pt = prompt_tracks(sample, f)
    np.savez_compressed(os.path.join(C.OUT, f"ptrk_{os.environ['OTF_PTRK']}_{sample}_f{f:02d}.npz"), **pt)
    print("prompt tracks", sample, f, len(pt["ev"]), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "ptrk":
        cmd_ptrk(sys.argv[2], int(sys.argv[3]))
    elif sys.argv[1] == "scan":
        cmd_scan()
    elif sys.argv[1] == "final":
        cmd_final(sys.argv[2])
