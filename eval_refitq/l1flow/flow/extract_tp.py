"""Particle-centric extraction for the L1-track flow feasibility study (light, read-only).

One output npz per nano file, in OUT/<tag>.npz, with one entry per in-time (bx == 0) charged tracking particle
(TP) with pT > 1 GeV and |eta| < 3, plus the tracks matched to it:
  - prompt OT track   (L1TTrack, via L1TTrack_tpIdx == TP row; looselyGenuine association)
  - its SmartPixels refit (L1TSmartPixelsTrack with l1TrackIdx == that OT row)
  - extended OT track (L1TExtTrack, via L1TExtTrack_tpIdx) and its SmartPixels refit (L1TSmartPixelsExtTrack)
and per-event summaries (track counts by origin: hard interaction / pileup / unmatched).

Truth columns are used ONLY as labels / conditioning (generator side). Reco quantities are stored separately
(prefix trk_, spx_, ext_, sxe_). TRUTH-ONLY reco-table columns (L1TSmartPixelsTrack_tpIdx) are kept only as a
label (spx_tp_ok) and never as an input.

Usage: python extract_tp.py <nano.root> <tag>   (OMP_NUM_THREADS=2; ~1 GB peak)
"""
import os
import sys
import time

import awkward as ak
import numpy as np
import uproot

OUT = os.path.expanduser("~/smartpixels/scratch_local/l1flow/flow/tp_tables")

TP_COLS = ["pt", "eta", "phi", "charge", "pdgId", "bx", "evt", "vx", "vy", "vz", "d0", "z0", "phi0",
           "genFromB", "genFromC", "genPartIdx"]
TRK_COLS = ["tpIdx", "pt", "eta", "phi", "rInv", "tanL", "z0", "d0", "nStubs", "genuine", "trkMVA1",
            "chi2XYRed", "chi2ZRed", "chi2BendRed",
            "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]
SPX_COLS = ["l1TrackIdx", "rInv", "phi", "tanL", "z0", "d0", "spixRefitPerformed", "spixNAcceptedHits",
            "spixLayerHitMask", "tpIdx",
            "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]


def branches(tree):
    br = ["run", "luminosityBlock", "event", "Pileup_nPU"]
    br += ["L1TTP_" + c for c in TP_COLS]
    for tab in ("L1TTrack", "L1TExtTrack"):
        br += [f"{tab}_{c}" for c in TRK_COLS]
    for tab in ("L1TSmartPixelsTrack", "L1TSmartPixelsExtTrack"):
        br += [f"{tab}_{c}" for c in SPX_COLS]
    have = set(tree.keys())
    return [b for b in br if b in have]


def match_tracks(tp_rows, trk_tpidx, trk_pt, tp_pt):
    """For each selected TP row: index of the matched track (closest in 1/pT if duplicates), count."""
    n = len(tp_rows)
    best = np.full(n, -1, np.int32)
    nmatch = np.zeros(n, np.int8)
    if len(trk_tpidx) == 0:
        return best, nmatch
    pos = {r: i for i, r in enumerate(tp_rows)}
    bestd = np.full(n, np.inf)
    for j, r in enumerate(trk_tpidx):
        i = pos.get(int(r))
        if i is None:
            continue
        nmatch[i] += 1
        d = abs(1.0 / trk_pt[j] - 1.0 / tp_pt[i])
        if d < bestd[i]:
            bestd[i] = d
            best[i] = j
    return best, nmatch


def env_counts(eta, phi, sel_hard, pt, dr=0.3):
    """Number of OTHER in-time charged TPs (hard interaction, pT > 1) within dR < dr, and of all in-time ones."""
    ok_h = sel_hard & (pt > 1.0)
    ok_a = pt > 1.0
    deta = eta[:, None] - eta[None, :]
    dphi = np.angle(np.exp(1j * (phi[:, None] - phi[None, :])))
    close = (deta * deta + dphi * dphi) < dr * dr
    np.fill_diagonal(close, False)
    return (close & ok_h[None, :]).sum(1).astype(np.int16), (close & ok_a[None, :]).sum(1).astype(np.int16)


def main(path, tag):
    os.makedirs(OUT, exist_ok=True)
    outp = os.path.join(OUT, tag + ".npz")
    if os.path.exists(outp):
        print("exists", outp)
        return
    t0 = time.time()
    tree = uproot.open(path)["Events"]
    br = branches(tree)
    has_ext = "L1TSmartPixelsExtTrack_l1TrackIdx" in br
    cols = {}
    ev_rows = []

    def push(k, v):
        cols.setdefault(k, []).append(v)

    for a in tree.iterate(br, step_size=20, library="ak"):
        for e in range(len(a)):
            ev = a[e]
            tp = {c: ak.to_numpy(ev["L1TTP_" + c]) for c in TP_COLS}
            sel = (tp["bx"] == 0) & (tp["charge"] != 0) & (tp["pt"] > 1.0) & (np.abs(tp["eta"]) < 3.0)
            rows = np.nonzero(sel)[0]
            hard = (tp["evt"][rows] == 0)
            n = len(rows)
            trk = {c: ak.to_numpy(ev["L1TTrack_" + c]) for c in TRK_COLS}
            def grab(tab, names):
                # IIII (canon_v4) has pass-through SmartPixels tables without the refit columns: fill those
                nn = len(ev[f"{tab}_rInv"])
                return {c: (ak.to_numpy(ev[f"{tab}_{c}"]) if f"{tab}_{c}" in br
                            else np.full(nn, -1 if c == "tpIdx" else np.nan)) for c in names}

            spx = grab("L1TSmartPixelsTrack", SPX_COLS)
            ext = {c: ak.to_numpy(ev["L1TExtTrack_" + c]) for c in TRK_COLS}
            sxe = grab("L1TSmartPixelsExtTrack", SPX_COLS) if has_ext else None

            # environment (generator-side): other hard-interaction / all in-time charged TPs, dR < 0.3
            env_h, env_a = env_counts(tp["eta"][rows], tp["phi"][rows], hard, tp["pt"][rows])

            # matches
            jt, nt = match_tracks(rows, trk["tpIdx"], trk["pt"], tp["pt"][rows])
            je, ne = match_tracks(rows, ext["tpIdx"], ext["pt"], tp["pt"][rows])
            # SmartPixels refit of the matched OT track (l1TrackIdx -> OT row)
            inv_s = np.full(len(trk["pt"]), -1, np.int32)
            for k, j in enumerate(spx["l1TrackIdx"]):
                if 0 <= j < len(inv_s):
                    inv_s[j] = k
            js = np.where(jt >= 0, inv_s[np.clip(jt, 0, None)] if len(inv_s) else -1, -1)
            if has_ext:
                inv_x = np.full(len(ext["pt"]), -1, np.int32)
                for k, j in enumerate(sxe["l1TrackIdx"]):
                    if 0 <= j < len(inv_x):
                        inv_x[j] = k
                jx = np.where(je >= 0, inv_x[np.clip(je, 0, None)] if len(inv_x) else -1, -1)
            else:
                jx = np.full(n, -1, np.int32)

            ids = np.array([int(ev["run"]), int(ev["luminosityBlock"]), int(ev["event"])], np.int64)
            push("ids", np.repeat(ids[None, :], n, 0))
            push("tp_row", rows.astype(np.int32))
            for c in TP_COLS:
                if c in ("bx",):
                    continue
                push("tp_" + c, tp[c][rows])
            push("env_hard", env_h)
            push("env_all", env_a)
            push("n_prompt", nt)
            push("n_ext", ne)

            def take(d, j, cname, fill=np.nan):
                v = d[cname]
                out = np.full(n, fill, np.float32)
                ok = j >= 0
                if ok.any():
                    out[ok] = v[j[ok]]
                return out

            for pref, d, j in (("trk", trk, jt), ("ext", ext, je)):
                push(pref + "_idx", j)
                for c in ("rInv", "phi", "tanL", "z0", "d0", "pt", "eta", "nStubs", "genuine", "trkMVA1",
                          "chi2XYRed", "chi2ZRed", "chi2BendRed",
                          "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"):
                    push(f"{pref}_{c}", take(d, j, c))
            for pref, d, j in (("spx", spx, js), ("sxe", sxe, jx)):
                push(pref + "_idx", j)
                for c in ("rInv", "phi", "tanL", "z0", "d0", "spixRefitPerformed", "spixNAcceptedHits",
                          "spixLayerHitMask",
                          "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"):
                    push(f"{pref}_{c}", take(d, j, c) if d is not None else np.full(n, np.nan, np.float32))
                # label only (TRUTH-ONLY column): the refit's cluster-majority TP is this TP
                if d is not None:
                    lab = np.zeros(n, np.int8)
                    ok = j >= 0
                    lab[ok] = (d["tpIdx"][j[ok]] == rows[ok]).astype(np.int8)
                    push(pref + "_tpok_label", lab)
                else:
                    push(pref + "_tpok_label", np.zeros(n, np.int8))

            # per-event track census by origin (prompt and extended OT tracks)
            def census(d):
                ti = d["tpIdx"]
                ntr = len(ti)
                unm = int(np.sum(ti < 0))
                okm = ti >= 0
                rr = ti[okm]
                hardm = int(np.sum((tp["evt"][rr] == 0) & (tp["bx"][rr] == 0)))
                oot = int(np.sum(tp["bx"][rr] != 0))
                return [ntr, unm, hardm, int(okm.sum()) - hardm - oot, oot]

            ev_rows.append(list(ids) + [int(ev["Pileup_nPU"]), n, int(hard.sum())] + census(trk) + census(ext))

    np.savez_compressed(outp, ev=np.array(ev_rows, np.int64),
                        ev_cols=np.array(["run", "lumi", "event", "nPU", "n_tp_sel", "n_tp_hard",
                                          "trk_n", "trk_unmatched", "trk_hard", "trk_pu_intime", "trk_oot",
                                          "ext_n", "ext_unmatched", "ext_hard", "ext_pu_intime", "ext_oot"]),
                        **{k: np.concatenate(v) for k, v in cols.items()})
    print(f"{tag}: {sum(len(x) for x in cols['tp_row'])} TPs, {len(ev_rows)} events, {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
