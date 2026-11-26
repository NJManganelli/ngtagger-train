"""Per-track raw tables of L1TTrack (the hybrid's prompt tracks, 5-parameter KF) with their stubs per OT surface.

  python -B build.py <sample> <fnum> [--stop N]      -> out/raw_<sample>_fNN.npz

Per track (index along axis 0 = tracks of the file, in the nano's event and track order):
  ev, run, lumi, event                   event index in the file and its identity
  T (n, len(TRK)) float64                the track word / KF output columns named in TRK (model-input sources)
  S (n, 11, len(STB)) float32            per surface: present, r, phi, z, bend (front end), isPS, isTilted
  Y (n, len(TRU)) float64                truth (labels / targets / evaluation only), named in TRU
  W (n, len(WGT)) float64                the KF's own variances: loss weights only, never inputs
The nano titles of every input-feeding branch are screened for truth marks before reading.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tqcommon as C  # noqa: E402

TRK = ["rInv", "localPhi", "phi", "tanL", "z0", "d0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "nStubs", "hitPattern",
       "seedType", "phiSector", "etaSector", "trkMVA1", "hwMVAQuality", "pt", "eta"]
WGT = ["cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]
TRU = ["genuine", "looselyGenuine", "tpIdx", "tp_pt", "tp_eta", "tp_phi0", "tp_tanL", "tp_charge", "tp_d0", "tp_z0",
       "tp_vx", "tp_vy", "genFromB", "genFromC"]
STUBC = ["layer", "r", "phi", "z", "bend", "isPS", "isTilted"]
STB = ["present", "r", "phi", "z", "bend", "isPS", "isTilted"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sample")
    ap.add_argument("fnum", type=int)
    ap.add_argument("--stop", type=int, default=None)
    a = ap.parse_args()
    import awkward as ak
    import uproot
    path = C.nano_path(a.sample, a.fnum)
    t = uproot.open(path)["Events"]
    inp = [f"L1TTrack_{c}" for c in TRK] + [f"L1TOTStub_{c}" for c in STUBC] + ["L1TTrackStub_trackIdx",
                                                                                  "L1TTrackStub_otStubIdx"]
    C.screen_titles(t, inp)
    C.refuse_truth_inputs(TRK + STUBC)
    br = (["run", "luminosityBlock", "event"] + inp + [f"L1TTrack_{c}" for c in WGT]
          + [f"L1TTrack_{c}" for c in TRU[:-2]] + ["L1TTP_genFromB", "L1TTP_genFromC"])
    nev = t.num_entries if a.stop is None else min(a.stop, t.num_entries)
    parts = {k: [] for k in ("ev", "run", "lumi", "event", "T", "S", "Y", "W")}
    for e0 in range(0, nev, 10):
        A = t.arrays(br, entry_start=e0, entry_stop=min(e0 + 10, nev))
        for j in range(len(A)):
            e = e0 + j
            n = len(A["L1TTrack_rInv"][j])
            T = np.column_stack([ak.to_numpy(A[f"L1TTrack_{c}"][j]).astype(np.float64) for c in TRK]) if n else np.zeros((0, len(TRK)))
            Wt = np.column_stack([ak.to_numpy(A[f"L1TTrack_{c}"][j]).astype(np.float64) for c in WGT]) if n else np.zeros((0, len(WGT)))
            Y = np.zeros((n, len(TRU)))
            for k, c in enumerate(TRU[:-2]):
                Y[:, k] = ak.to_numpy(A[f"L1TTrack_{c}"][j]).astype(np.float64)
            tpi = Y[:, TRU.index("tpIdx")].astype(np.int64)
            gb, gc = ak.to_numpy(A["L1TTP_genFromB"][j]), ak.to_numpy(A["L1TTP_genFromC"][j])
            ok = tpi >= 0
            Y[ok, TRU.index("genFromB")] = gb[tpi[ok]]
            Y[ok, TRU.index("genFromC")] = gc[tpi[ok]]
            S = np.zeros((n, C.NSURF, len(STB)), np.float32)
            ti = ak.to_numpy(A["L1TTrackStub_trackIdx"][j]).astype(np.int64)
            si = ak.to_numpy(A["L1TTrackStub_otStubIdx"][j]).astype(np.int64)
            st = {c: ak.to_numpy(A[f"L1TOTStub_{c}"][j]) for c in STUBC}
            surf = C.surface_index(st["layer"][si])
            seen = np.zeros((n, C.NSURF), bool)
            for k in range(len(ti)):
                tr, s, row = ti[k], surf[k], si[k]
                if seen[tr, s]:
                    raise RuntimeError(f"{a.sample} f{a.fnum} event {e}: track {tr} has two stubs on surface {s}")
                seen[tr, s] = True
                S[tr, s] = (1.0, st["r"][row], st["phi"][row], st["z"][row], st["bend"][row], st["isPS"][row],
                            st["isTilted"][row])
            if n and not np.array_equal(seen.sum(1), T[:, TRK.index("nStubs")].astype(int)):
                raise RuntimeError(f"{a.sample} f{a.fnum} event {e}: stub links disagree with nStubs")
            parts["ev"].append(np.full(n, e, np.int32))
            for k, c in (("run", "run"), ("lumi", "luminosityBlock"), ("event", "event")):
                parts[k].append(np.full(n, int(A[c][j]), np.int64))
            parts["T"].append(T), parts["S"].append(S), parts["Y"].append(Y), parts["W"].append(Wt)
        C.log(f"{a.sample} f{a.fnum:02d}: {min(e0 + 10, nev)}/{nev} events")
    out = {k: np.concatenate(v) for k, v in parts.items()}
    suf = "" if a.stop is None else f"_stop{a.stop}"
    p = os.path.join(C.OUT, f"raw_{a.sample}_f{a.fnum:02d}{suf}.npz")
    np.savez_compressed(p + ".tmp.npz", **out, TRK=np.array(TRK), TRU=np.array(TRU), WGT=np.array(WGT), STB=np.array(STB),
                        nev=np.array([nev]))
    os.replace(p + ".tmp.npz", p)
    C.log(f"wrote {p}: {len(out['ev'])} tracks, {os.path.getsize(p) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
