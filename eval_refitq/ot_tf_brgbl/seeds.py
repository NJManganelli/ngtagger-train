"""Stage 1: the hybrid's prompt seeds per nonant (emulated, no truncation), with truth labels, plus the hybrid's
L1TTrack seed-layer stubs for the builder check, and the prompt-particle table.

  python -B seeds.py <sample> <file number>
Writes out/seeds_<sample>_fNN.npz.
"""
from __future__ import annotations

import dataclasses
import os
import sys
import time

import numpy as np

import otcommon as C
import ot_chain as OC
import cmssw_kf as KF

OC.set_discs(True, True)
CHUNK = 10
# chain layer code (1-6 barrel, 7-11 D1-D5) -> L1TOTStub layer (1-6, 11-15)
def nano_layer(code):
    return code if code <= 6 else code + 4


def phi0_global(phi0_rel, sector):
    return KF.reduce_phi(phi0_rel + sector * KF.K.dphisector - 0.5 * KF.K.dphisector_hg)


def tp_stub_counts(ci, co, layer, ntp):
    """Per TP: stubs credited (a stub counts once) and distinct surfaces."""
    rows = np.r_[np.arange(len(ci)), np.arange(len(co))]
    tps = np.r_[ci, co]
    ok = tps >= 0
    pairs = np.unique(np.c_[tps[ok], rows[ok]], axis=0)
    nst = np.bincount(pairs[:, 0], minlength=ntp)
    lp = np.unique(np.c_[pairs[:, 0], layer[pairs[:, 1]]], axis=0)
    nly = np.bincount(lp[:, 0], minlength=ntp)
    return nst, nly


def main():
    sample, fnum = sys.argv[1], int(sys.argv[2])
    out = os.path.join(C.OUT, f"{C.SEEDS}_{sample}_f{fnum:02d}.npz")
    caps_mode = C.VAR == "caps"
    OK = {"ev": [], "region": [], "row": []}
    nev = int(os.environ.get("OTF_MAXEV", 0)) or C.num_entries(sample, fnum)
    S = {k: [] for k in ("ev", "sector", "seed", "inner", "outer", "rinv", "phi0", "t", "z0", "tp",
                         "irinv", "iphi0", "iz0", "it")}
    caps_cnt, nocap_cnt, ids = [], [], []
    H = {k: [] for k in ("ev", "seed", "sector", "inner", "outer", "reproduced", "ntrk_pairs", "tp")}
    T = {k: [] for k in ("ev", "idx", "pt", "eta", "phi0", "d0", "z0", "vx", "vy", "charge", "bx", "evt",
                         "nstub", "nlay")}
    t0 = time.time()
    for start in range(0, nev, CHUNK):
        evs = C.read_events(sample, fnum, start, min(start + CHUNK, nev))
        for j, ev in enumerate(evs):
            e = start + j
            ids.append(ev["id"])
            st = ev["stub"]
            ci, co = C.stub_credits(st)
            cp = OC.event_copies(st, ev["dtc"])
            if caps_mode:          # the hybrid's input caps: seeds and the stubs offered to the projections
                cp = dataclasses.replace(cp, alive=None, te_ok=None, me_ok=None)
                OC.input_caps(cp, True)
                okc = cp.alive & cp.me_ok
                OK["ev"].append(np.full(int(okc.sum()), e, np.int32))
                OK["region"].append(cp.region[okc].astype(np.int8)); OK["row"].append(cp.row[okc].astype(np.int32))
            cnt = np.zeros((9, 8), np.int32)
            pairs_by = {}
            for s in range(9):
                for sd in OC.active_seeds():
                    trs = OC.seed_sector(cp, s, sd, KF.K)
                    cnt[s, sd] = len(trs)
                    for tr in trs:
                        a, b = int(cp.row[tr.inner]), int(cp.row[tr.outer])
                        S["ev"].append(e); S["sector"].append(s); S["seed"].append(sd)
                        S["inner"].append(a); S["outer"].append(b)
                        S["rinv"].append(tr.rinv); S["phi0"].append(phi0_global(tr.phi0, s))
                        S["t"].append(tr.t); S["z0"].append(tr.z0)
                        S["tp"].append(C.common_tp(ci, co, a, b))
                        S["irinv"].append(tr.ipars[0]); S["iphi0"].append(tr.ipars[1])
                        S["iz0"].append(tr.ipars[2]); S["it"].append(tr.ipars[3])
                        pairs_by.setdefault((sd, s), set()).add((a, b))
            nocap_cnt.append(cnt)
            # the hybrid's input caps (reference count)
            cp2 = dataclasses.replace(cp, alive=None, te_ok=None, me_ok=None)
            OC.input_caps(cp2, True)
            cc = np.zeros((9, 8), np.int32)
            for s in range(9):
                for sd in OC.active_seeds():
                    cc[s, sd] = len(OC.seed_sector(cp2, s, sd, KF.K))
            caps_cnt.append(cc)
            # the hybrid's tracks: seed-layer stubs
            tk = ev["trk"]
            ti, so = ev["trkstub"]
            ti, so = np.asarray(ti, np.int64), np.asarray(so, np.int64)
            lay = np.asarray(st["layer"], np.int64)
            zs = np.asarray(st["z"])
            for k in range(len(tk["seedType"])):
                sd = int(tk["seedType"][k])
                if sd < 0 or sd > 7:
                    continue
                la, lb = (nano_layer(c) for c in OC.SEEDS[sd])
                rows = so[ti == k]
                ra, rb = rows[lay[rows] == la], rows[lay[rows] == lb]
                sec = int(tk["phiSector"][k])
                have = pairs_by.get((sd, sec), set())
                rep = any((int(a), int(b)) in have for a in ra for b in rb
                          if (la <= 6 or np.sign(zs[a]) == np.sign(zs[b])))
                H["ev"].append(e); H["seed"].append(sd); H["sector"].append(sec)
                H["inner"].append(int(ra[0]) if len(ra) else -1); H["outer"].append(int(rb[0]) if len(rb) else -1)
                H["reproduced"].append(rep); H["ntrk_pairs"].append(len(ra) * len(rb))
                H["tp"].append(C.track_tp(ci, co, rows))
            # particles
            tp = ev["tp"]
            ntp = len(tp["pt"])
            nst, nly = tp_stub_counts(ci, co, lay, ntp)
            sel = np.flatnonzero((np.asarray(tp["pt"]) > 1.5) & (np.asarray(tp["charge"]) != 0))
            T["ev"].append(np.full(len(sel), e, np.int32)); T["idx"].append(sel.astype(np.int32))
            for c in ("pt", "eta", "phi0", "d0", "z0", "vx", "vy", "charge", "bx", "evt"):
                T[c].append(np.asarray(tp[c])[sel])
            T["nstub"].append(nst[sel].astype(np.int16)); T["nlay"].append(nly[sel].astype(np.int16))
        print(f"{sample} f{fnum:02d}: {start + len(evs)}/{nev} events, {len(S['ev'])} seeds, "
              f"{time.time() - t0:.0f} s", flush=True)
    res = {f"s_{k}": np.asarray(v) for k, v in S.items()}
    res.update({f"h_{k}": np.asarray(v) for k, v in H.items()})
    res.update({f"p_{k}": np.concatenate(v) for k, v in T.items()})
    if caps_mode:
        res.update({f"ok_{k}": np.concatenate(v) for k, v in OK.items()})
    res["nocap"] = np.asarray(nocap_cnt)
    res["caps"] = np.asarray(caps_cnt)
    res["ids"] = np.asarray(ids, np.int64)
    np.savez_compressed(out, **res)
    print("wrote", out, os.path.getsize(out) / 1e6, "MB", flush=True)


if __name__ == "__main__":
    main()
