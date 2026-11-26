"""_OTBRGBL inputs, targets and baseline tables (PLAN_OTBRGBL.md sections 1-3, 6), from the OT agent's records.

  TQ_OUT=out_OTBRGBL python -B build_otb.py file <sample> <fnum>   -> out_OTBRGBL/b_<sample>_fNN.npz (per file)
  TQ_OUT=out_OTBRGBL python -B build_otb.py merge                  -> features_{prompt,displaced,shared}_OTBRGBL.npz

Per file (the nano read for truth and the baseline only):
  - the chain's tracks (prompt and displaced records), their inputs (common list_OTBRGBL) and truth;
  - the clean label, TTTrackAssociationMap's "genuine": matched, and every stub of the track (seed stubs included)
    genuine (both clusters from one particle, L1TOTStub_tpIdx) and from the matched particle;
  - the particles of the efficiency denominators (prompt and displaced definitions of the OT study);
  - the baseline: L1TTrack and L1TExtTrack with trkMVA1, parameters, and their particle by the OT study's
    nano-only TTTrackAssociator emulation (the same rule as the chain's records).
Truth is kept in separate arrays and enters only labels, targets, loss weights and evaluation.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

REC = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl/out/rec_OTBRGBL"
sys.path.insert(1, "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl")
C_B = 0.01 * 0.299792458 * 3.8112
UNIT = {"d0": 1e4, "z0": 1e4, "tanl": 1e5, "rinv": 1e6, "phi": 1e6}
PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
SEEDS12 = ("L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1", "L2L3L4", "L4L5L6", "L2L3D1", "D1D2L2")
THRESH = (0.01, 0.03, 0.1, 0.3, 1.0, 2.85, 5.95, 10.33, 14.49)
REC_INPUT_COLS = ["rinv", "phi0", "tanl", "z0", "d0", "nonant", "seed_type", "chi2_rphi", "chi2_rz", "chi2ndf", "nstub",
                  "hit_mask", "present", "ps", "score", "second_choice", "skipped", "u_fit", "v_fit", "bend", "bendres"]


def nlaymiss_interior(h):
    out = np.zeros(len(h), np.int64)
    for i, x in enumerate(np.asarray(h, np.int64)):
        x, seq, c = int(x), False, 0
        for b in range(int(np.floor(np.log2(x))) + 1 if x > 0 else 0):
            on = (x >> b) & 1
            seq = seq or bool(on)
            c += int(seq and not on)
        out[i] = c
    return out


def inputs(r, chain):
    """(X, names) of one chain's records, the common list_OTBRGBL (no truth)."""
    n = len(r["rinv"])
    pres = r["present"].astype(bool)
    nu = pres.sum(1)
    nv = (pres & r["ps"].astype(bool)).sum(1)
    br = np.where(pres, np.nan_to_num(r["bendres"]), 0.0)
    X = [r["rinv"], C.wrap(r["phi0"] - 2 * np.pi * r["nonant"] / 9), r["tanl"], r["z0"],
         r["chi2_rphi"] / np.maximum(nu, 1), r["chi2_rz"] / np.maximum(nv, 1), r["chi2ndf"],
         (br ** 2).sum(1) / 0.483 ** 2 / np.maximum(nu, 1), r["nstub"], nlaymiss_interior(r["hit_mask"])]
    names = ["rinv", "phi_local", "tanl", "z0", "chi2rphi", "chi2rz", "chi2ndf", "chi2bend", "nstub", "nlaymiss_interior"]
    st = r["seed_type"].astype(np.int64)
    for k in range(12):
        X.append((st == k).astype(np.float64))
        names.append(f"seed_{SEEDS12[k]}")
    for j, sn in enumerate(C.SURF):
        p = pres[:, j]
        X += [p.astype(np.float64), np.where(p, np.nan_to_num(r["u_fit"][:, j]), 0.0),
              np.where(p, np.nan_to_num(r["v_fit"][:, j]), 0.0), np.where(p, np.nan_to_num(r["bend"][:, j]), 0.0),
              br[:, j], np.where(p, np.clip(r["score"][:, j], 0, 1), 0.0), r["skipped"][:, j].astype(np.float64),
              r["second_choice"][:, j].astype(np.float64)]
        names += [f"{sn}_present", f"{sn}_u", f"{sn}_v", f"{sn}_bend", f"{sn}_dbend", f"{sn}_score", f"{sn}_skip",
                  f"{sn}_second"]
        if j >= 6:
            X.append(np.where(p, r["ps"][:, j], 0).astype(np.float64))
            names.append(f"{sn}_ps")
    X = np.column_stack(X).astype(np.float32)
    C.refuse_truth_inputs(names)
    assert np.isfinite(X).all(), "non-finite input"
    return X, names


def cmd_file(sample, f):
    import uproot
    path = C.nano_path(sample, f)                 # refuses closed files
    t = uproot.open(path)["Events"]
    cols = (["run", "luminosityBlock", "event", "L1TOTStub_tpIdx", "L1TOTStub_tpIdxInner", "L1TOTStub_tpIdxOuter",
             "L1TOTStub_layer"] + [f"L1TTP_{c}" for c in ("pt", "eta", "phi0", "d0", "z0", "vx", "vy", "charge", "bx",
                                                          "genFromB", "genFromC")]
            + [f"L1TTrack_{c}" for c in ("rInv", "phi", "tanL", "z0", "d0", "trkMVA1", "nStubs", "chi2XYRed", "chi2ZRed",
                                          "genuine")]
            + ["L1TTrackStub_trackIdx", "L1TTrackStub_otStubIdx"]
            + [f"L1TExtTrack_{c}" for c in ("rInv", "phi", "tanL", "z0", "d0", "trkMVA1", "nStubs", "chi2XYRed", "chi2ZRed",
                                             "seedType")]
            + ["L1TExtTrackStub_trackIdx", "L1TExtTrackStub_otStubIdx"])
    nev = t.num_entries

    class _Chunked:
        """Per-event access to the branches, read 10 events at a time (memory: the lane's 1.4 GB guard)."""

        def __init__(self):
            self.lo, self.hi, self.a = -1, -1, None

        def __getitem__(self, key):
            return _Col(self, key)

    class _Col:
        def __init__(self, owner, key):
            self.o, self.k = owner, key

        def __getitem__(self, e):
            o = self.o
            if not (o.lo <= e < o.hi):
                o.lo, o.hi = e - e % 10, min(e - e % 10 + 10, nev)
                o.a = t.arrays(cols, entry_start=o.lo, entry_stop=o.hi, library="np")
            return o.a[self.k][e - o.lo]

        def __len__(self):
            return nev

    A = _Chunked()
    ev_all = np.asarray(t.arrays(["event"], library="np")["event"], np.int64)
    import otcommon as OC                        # the OT study's track_tp (read only)
    out = {"nev": np.array([nev])}
    # ---- particles
    RECS = {}
    for chain in ("prompt", "displaced"):
        r = dict(np.load(os.path.join(REC, f"{chain}_{sample}_f{f:02d}.npz")))
        tr = dict(np.load(os.path.join(REC, f"{chain}_truth_{sample}_f{f:02d}.npz")))
        assert np.array_equal(r["track_index"], tr["track_index"])
        RECS[chain] = (r, tr, np.zeros(len(r["rinv"]), bool))
    P = {k: [] for k in ("ev", "idx", "pt", "eta", "phi0", "d0", "z0", "q", "rprod", "bc", "prompt", "displaced")}
    import resource

    def rss(tag):
        C.log(tag, f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9:.3f} GB")
    rss("before particles")
    for e in range(nev):
        if e % 25 == 0:
            rss(f"event {e}")
        ci = np.asarray(A["L1TOTStub_tpIdxInner"][e], np.int64)
        co = np.asarray(A["L1TOTStub_tpIdxOuter"][e], np.int64)
        lay = np.asarray(A["L1TOTStub_layer"][e], np.int64)
        ntp = len(A["L1TTP_pt"][e])
        si = np.arange(len(ci))
        tps = np.concatenate([ci, co])
        sis = np.concatenate([si, si])
        ok = (tps >= 0) & (tps < ntp)
        pairs = np.unique(np.stack([tps[ok], sis[ok]], 1), axis=0) if ok.any() else np.zeros((0, 2), np.int64)
        nst = np.bincount(pairs[:, 0], minlength=ntp)              # stubs credited to the particle (either cluster)
        pl = np.unique(np.stack([pairs[:, 0], lay[pairs[:, 1]]], 1), axis=0) if len(pairs) else np.zeros((0, 2), np.int64)
        nl = np.bincount(pl[:, 0], minlength=ntp)                  # distinct surfaces
        g = lambda c: np.asarray(A[f"L1TTP_{c}"][e], np.float64)  # noqa: E731
        pt, eta, d0, z0, q, bx = g("pt"), g("eta"), g("d0"), g("z0"), g("charge"), g("bx")
        rv = np.hypot(g("vx"), g("vy"))
        find = (nst >= 4) & (nl >= 4)
        base = (bx == 0) & (pt > 2) & (np.abs(eta) < 2.4) & (q != 0)
        bcf = (g("genFromB") > 0) | (g("genFromC") > 0)
        pm = base & (np.abs(z0) < 15) & (np.abs(d0) < 1) & find
        dm = base & (np.abs(z0) < 30) & (np.abs(d0) >= 0.1) & (np.abs(d0) < 10) & (rv < 20) & find
        keep = pm | dm                                   # only the denominators' particles are stored (memory)
        P["ev"].append(np.full(int(keep.sum()), e)), P["idx"].append(np.flatnonzero(keep))
        P["pt"].append(pt[keep]), P["eta"].append(eta[keep]), P["phi0"].append(g("phi0")[keep]), P["d0"].append(d0[keep])
        P["z0"].append(z0[keep]), P["q"].append(q[keep]), P["rprod"].append(rv[keep]), P["bc"].append(bcf[keep])
        P["prompt"].append(pm[keep]), P["displaced"].append(dm[keep])
        for chain, (r, tr, bcc) in RECS.items():            # the chain tracks' particle b/c flag (truth, evaluation)
            m = (r["ev_index"] == e) & (tr["tp_index"] >= 0)
            tpi = tr["tp_index"][m].astype(np.int64)
            bcc[m] = bcf[tpi]
    for k, v in P.items():
        out["p_" + k] = np.concatenate(v)
    # ---- baseline: hybrid tracks
    for coll, pre in (("L1TTrack", "h"), ("L1TExtTrack", "x")):
        H = {k: [] for k in ("ev", "tp", "par", "mva", "nstub", "chi", "clean")}
        for e in range(nev):
            ci = np.asarray(A["L1TOTStub_tpIdxInner"][e], np.int64)
            co = np.asarray(A["L1TOTStub_tpIdxOuter"][e], np.int64)
            ti = np.asarray(A[f"{coll}Stub_trackIdx"][e], np.int64)
            so = np.asarray(A[f"{coll}Stub_otStubIdx"][e], np.int64)
            n = len(A[f"{coll}_rInv"][e])
            tpk = np.array([OC.track_tp(ci, co, so[ti == k]) for k in range(n)], np.int64)
            H["tp"].append(tpk)
            # the clean rule (the same for the chain's tracks): every stub has the particle on a cluster
            H["clean"].append(np.array([tpk[k] >= 0 and bool(np.all((ci[so[ti == k]] == tpk[k]) | (co[so[ti == k]] == tpk[k])))
                                        for k in range(n)], bool))
            H["ev"].append(np.full(n, e))
            H["par"].append(np.column_stack([A[f"{coll}_{c}"][e] for c in ("d0", "z0", "tanL", "rInv", "phi")]).astype(np.float64)
                            if n else np.zeros((0, 5)))
            H["mva"].append(np.asarray(A[f"{coll}_trkMVA1"][e], np.float64))
            H["nstub"].append(np.asarray(A[f"{coll}_nStubs"][e], np.float64))
            H["chi"].append(np.asarray(A[f"{coll}_chi2XYRed"][e], np.float64) + np.asarray(A[f"{coll}_chi2ZRed"][e], np.float64))
        for k, v in H.items():
            out[f"{pre}_{k}"] = np.concatenate(v)
        if coll == "L1TTrack":                            # check of the clean rule against the nano's own column
            gen = np.concatenate([np.asarray(A["L1TTrack_genuine"][e], bool) for e in range(nev)])
            out["h_check_genuine_agree"] = np.array([np.mean(gen == out["h_clean"])])
            C.log(f"clean rule on L1TTrack: {out['h_clean'].mean():.4f}; L1TTrack_genuine {gen.mean():.4f}; "
                  f"agreement {out['h_check_genuine_agree'][0]:.5f}")
    # ---- the chain's tracks
    sci = [np.asarray(A["L1TOTStub_tpIdxInner"][e], np.int64) for e in range(nev)]
    sco = [np.asarray(A["L1TOTStub_tpIdxOuter"][e], np.int64) for e in range(nev)]
    for chain in ("prompt", "displaced"):
        r, tr, bcc = RECS[chain]
        n = len(r["rinv"])
        if chain == "prompt":
            r["d0"] = np.zeros(n)
        X, names = inputs(r, chain)
        # identity check: event ids against the nano
        ev = r["ev_index"].astype(np.int64)
        assert np.array_equal(r["event"].astype(np.int64), ev_all[ev]), "event order"
        # clean label, TTTrackAssociationMap's "genuine" as emulated by the rule that reproduces L1TTrack_genuine best
        # (99.1 % of tracks, TTbar 8; PLAN_OTBRGBL deviation 1): matched, and every stub (seed stubs included) has the
        # particle on its inner or outer cluster
        tp = tr["tp_index"].astype(np.int64)
        seedcols = [c for c in ("seed_stub_inner", "seed_stub_middle", "seed_stub_outer") if c in r]
        rows = np.column_stack([r[c] for c in seedcols] + [r["stub_index"]]).astype(np.int64)
        clean = np.zeros(n, bool)
        for i in range(n):
            if tp[i] < 0:
                continue
            rr = rows[i][rows[i] >= 0]
            clean[i] = bool(np.all((sci[ev[i]][rr] == tp[i]) | (sco[ev[i]][rr] == tp[i])))
        agree = float(np.mean(clean == np.asarray(tr["label_clean"], bool)))
        out[f"{chain}_check_clean_vs_readme"] = np.array([agree])
        out[f"{chain}_X"] = X
        out[f"{chain}_names"] = np.array(names)
        out[f"{chain}_clean"] = clean
        for c in ("ev_index", "run", "lumi", "event", "nonant", "seed_type", "nstub", "chi2ndf", "rinv", "phi0", "tanl",
                  "z0", "d0"):
            out[f"{chain}_{c}"] = np.asarray(r[c])
        if chain == "displaced":
            for c in ("rinv_nofield", "phi0_nofield"):
                out[f"{chain}_{c}"] = np.asarray(r[c])
        for c in ("tp_index", "label_loose", "label_clean", "tp_pt", "tp_eta", "tp_phi0", "tp_d0", "tp_z0", "tp_rprod",
                  "tp_charge"):
            out[f"{chain}_t_{c}"] = np.asarray(tr[c])
        out[f"{chain}_t_bc"] = bcc
    p = os.path.join(C.OUT, f"b_{sample}_f{f:02d}.npz")
    np.savez_compressed(p + ".tmp.npz", **out)
    os.replace(p + ".tmp.npz", p)
    C.log(f"{sample} f{f:02d}: {nev} events; prompt {len(out['prompt_X'])}, displaced {len(out['displaced_X'])} tracks; "
          f"clean fraction {out['prompt_clean'].mean():.4f} / {out['displaced_clean'].mean():.4f} "
          f"(README either-cluster {out['prompt_t_label_clean'].mean():.4f} / {out['displaced_t_label_clean'].mean():.4f}; "
          f"agreement {out['prompt_check_clean_vs_readme'][0]:.5f} / {out['displaced_check_clean_vs_readme'][0]:.5f})")


def cmd_merge():
    parts = {"prompt": [], "displaced": []}
    for role, s, f in C.ALL_FILES:
        b = np.load(os.path.join(C.OUT, f"b_{s}_f{f:02d}.npz"))
        for chain in parts:
            d = {k[len(chain) + 1:]: b[k] for k in b.files if k.startswith(chain + "_") and "check" not in k}
            n = len(d["X"])
            d["role"] = np.full(n, C.ROLE_CODE[role], np.int8)
            d["sample"] = np.full(n, 0 if s == "ttbar" else 1, np.int8)
            d["fnum"] = np.full(n, f, np.int8)
            d["chain"] = np.full(n, 0 if chain == "prompt" else 1, np.int8)
            parts[chain].append(d)
    meta = {}
    for layout in ("prompt", "displaced", "shared"):
        L = parts["prompt"] + parts["displaced"] if layout == "shared" else parts[layout]
        names = list(L[0]["names"])
        keys = [k for k in L[0] if k != "names"]
        D = {k: np.concatenate([x[k] for x in L]) for k in keys}
        # seed bits: keep the layout's own types (prompt 8, displaced 4, shared 12)
        keep_seed = {"prompt": SEEDS12[:8], "displaced": SEEDS12[8:], "shared": SEEDS12}[layout]
        cols = [j for j, nm in enumerate(names) if not nm.startswith("seed_") or nm[5:] in keep_seed]
        X = D["X"][:, cols]
        names = [names[j] for j in cols]
        tr = D["role"] == 0
        tp = D["t_tp_index"].astype(np.int64)
        matched = tp >= 0
        q, tpt = D["t_tp_charge"].astype(np.float64), D["t_tp_pt"].astype(np.float64)
        rinv = D["rinv"].astype(np.float64)
        k_r = {}
        true_rinv = np.full(len(rinv), np.nan)
        for ch in (0, 1):                                   # the bending constant per chain (clean matched training)
            mk = (D["chain"] == ch) & matched & D["clean"] & tr & (q != 0)
            if mk.any():
                k_r[ch] = float(np.median(rinv[mk] * tpt[mk] / q[mk]))
                m2 = (D["chain"] == ch) & matched
                true_rinv[m2] = q[m2] * k_r[ch] / tpt[m2]
        fit = np.column_stack([D["d0"], D["z0"], D["tanl"], rinv, D["phi0"]]).astype(np.float64)
        truth = np.column_stack([D["t_tp_d0"], D["t_tp_z0"], np.sinh(D["t_tp_eta"]), true_rinv, D["t_tp_phi0"]]).astype(np.float64)
        R = np.full(fit.shape, np.nan)
        for k, p in enumerate(PARAMS):
            dd = fit[:, k] - truth[:, k]
            if p == "phi":
                dd = C.wrap(dd)
            R[:, k] = np.where(matched, dd * UNIT[p], np.nan)
        rp = np.where(matched, D["t_tp_rprod"].astype(np.float64), np.nan)
        rpz = np.nan_to_num(rp, nan=0.0)
        cls_reg = np.stack([matched & (rpz <= 0.1), matched & D["t_bc"].astype(bool), matched & (rpz > 0.1)], 1)
        eta = np.arcsinh(D["tanl"].astype(np.float64))
        # loss-weight scale per (chain, seed type, |eta| bin of 0.4): core of fit - truth on clean matched training
        sig = np.ones(fit.shape)
        eb = np.minimum((np.abs(eta) / 0.4).astype(int), 5)
        for k in range(5):
            allc = C.core(R[matched & D["clean"] & tr, k])
            for st in np.unique(D["seed_type"]):
                for b_ in range(6):
                    m = (D["seed_type"] == st) & (eb == b_)
                    mm = m & matched & D["clean"] & tr
                    c = C.core(R[mm, k]) if mm.sum() >= 50 else allc
                    sig[m, k] = c if np.isfinite(c) and c > 0 else allc
        evkey = (D["sample"].astype(np.int64) * 100 + D["fnum"].astype(np.int64)) * 1000 + D["ev_index"].astype(np.int64)
        hw7 = ["tanl", "z0", "chi2bend", "nstub", "nlaymiss_interior", "chi2rphi", "chi2rz"]
        C.refuse_truth_inputs(names)
        out = os.path.join(C.OUT, f"features_{layout}_OTBRGBL.npz")
        np.savez_compressed(out + ".tmp.npz", X=X, names=np.array(names), hw7=np.array(hw7), y=D["clean"], matched=matched,
                            R=R, r_prod=rp, cls_reg=cls_reg, sig=sig, absd0=np.abs(D["d0"]).astype(np.float64), fit=fit,
                            truth=truth, role=D["role"], sample=D["sample"], fnum=D["fnum"], ev=D["ev_index"],
                            evkey=evkey, phiSector=D["nonant"].astype(np.float64), pt=C_B / np.maximum(np.abs(rinv), 1e-9),
                            eta=eta, run=D["run"], lumi=D["lumi"], event=D["event"], thresholds=np.array(THRESH),
                            chain=D["chain"], tp_index=tp, seed_type=D["seed_type"], nstub=D["nstub"],
                            chi2ndf=D["chi2ndf"], d0w_corr=np.array([1]),
                            rinv_nofield=D.get("rinv_nofield", rinv), label_clean_eithercluster=D["t_label_clean"])
        os.replace(out + ".tmp.npz", out)
        meta[layout] = {"n": int(len(X)), "n_inputs": len(names), "names": names, "k_rinv": k_r,
                        "clean_fraction_train": float(D["clean"][tr].mean()),
                        "n_by_role": {r_: int((D["role"] == v).sum()) for r_, v in C.ROLE_CODE.items()}}
        C.log(layout, X.shape, meta[layout]["n_by_role"], "k", k_r)
    json.dump(meta, open(os.path.join(C.OUT, "features_OTBRGBL.json"), "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "file":
        cmd_file(sys.argv[2], int(sys.argv[3]))
    else:
        cmd_merge()
