"""fisherJets size estimate: share of prompt OT tracks and of SmartPixels clusters near SC4 / SC8 jets, per event and per
phi sector, alone and combined with the fisherTracks z0 window. Study tier, IIII files (the jets and the GTT primary
vertex built from OT-only tracks, as in today's system), TTbar and H->tautau separately; TTbar files 4 and 6 not read.

  python jets_region.py   -> out/fisherjets_region.json

Jet selection (my choice): L1puppiJetSC4 and L1puppiJetSC8 with pT > 15 GeV and |eta| < 2.4 (the tagger's acceptance).
"Near": track (eta, phi0) within dR < 0.4 of an SC4 axis or < 0.8 of an SC8 axis; a cluster's eta is taken from its
position relative to the GTT primary vertex z, its phi is the position azimuth. Sectors: 9 x 40 degrees of phi (track
phi0; cluster position phi), the first starting at -20 degrees (an assumption).
"""
from __future__ import annotations

import json
import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def near(eta, phi, jeta, jphi, r):
    out = np.zeros(len(eta), bool)
    for je, jf in zip(jeta, jphi):
        out |= np.hypot(eta - je, C.wrap(phi - jf)) < r
    return out


def sector(phi):
    return (np.floor((C.wrap(phi) + np.deg2rad(20)) / np.deg2rad(40)).astype(int)) % 9


def q(x, p):
    return float(np.quantile(x, p))


def main():
    res = {}
    for smp in ("ttbar", "htt"):
        ev, sec = [], []
        for sample, fnum in C.all_files():
            if sample != smp:
                continue
            t = uproot.open(C.nano_path(sample, "IIII", fnum))["Events"]
            br = (["L1TTrack_" + c for c in ("eta", "phi", "z0")] + ["L1PV_z0"] +
                  [f"L1puppiJetSC{n}_{c}" for n in (4, 8) for c in ("pt", "eta", "phi")] +
                  ["L1TSmartPixelsCluster_" + c for c in ("globalR", "globalZ", "globalPhi")])
            for A in t.iterate(br, step_size=10):
                for e in range(len(A)):
                    eta, phi, z0 = (ak.to_numpy(A["L1TTrack_" + c][e]) for c in ("eta", "phi", "z0"))
                    pvz = float(A.L1PV_z0[e][0]) if len(A.L1PV_z0[e]) else 0.0
                    J = {}
                    for n in (4, 8):
                        pt, je, jf = (ak.to_numpy(A[f"L1puppiJetSC{n}_{c}"][e]) for c in ("pt", "eta", "phi"))
                        k = (pt > 15) & (np.abs(je) < 2.4)
                        J[n] = (je[k], jf[k])
                    t4 = near(eta, phi, *J[4], 0.4)
                    t8 = near(eta, phi, *J[8], 0.8)
                    win = np.abs(z0 - pvz) < C.window_cut(eta, "gtt2")
                    r, z, cphi = (ak.to_numpy(A["L1TSmartPixelsCluster_" + c][e]) for c in ("globalR", "globalZ", "globalPhi"))
                    ceta = np.arcsinh((z - pvz) / r)
                    c4 = near(ceta, cphi, *J[4], 0.4)
                    c8 = near(ceta, cphi, *J[8], 0.8)
                    nt, nc = max(len(eta), 1), max(len(r), 1)
                    ev.append([len(eta), t4.sum() / nt, t8.sum() / nt, (t4 | t8).sum() / nt, ((t4 | t8) & win).sum() / nt,
                               win.sum() / nt, len(r), c4.sum() / nc, c8.sum() / nc, (c4 | c8).sum() / nc,
                               len(J[4][0]), len(J[8][0])])
                    ts, cs = sector(phi), sector(cphi)
                    for s in range(9):
                        kt, kc = ts == s, cs == s
                        sec.append([kt.sum(), (kt & (t4 | t8)).sum(), (kt & (t4 | t8) & win).sum(), (kt & win).sum(),
                                    kc.sum(), (kc & (c4 | c8)).sum()])
        E, S = np.array(ev, float), np.array(sec, float)
        names = ["tracks", "tracks near SC4", "tracks near SC8", "tracks near SC4 or SC8",
                 "tracks near a jet AND in the z0 window", "tracks in the z0 window", "clusters", "clusters near SC4",
                 "clusters near SC8", "clusters near SC4 or SC8", "SC4 jets", "SC8 jets"]
        R = {"events": int(len(E)), "per_event": {}, "per_sector": {}}
        for i, n in enumerate(names):
            R["per_event"][n] = {"mean": float(E[:, i].mean()), "median": q(E[:, i], .5), "q16": q(E[:, i], .16),
                                 "q84": q(E[:, i], .84), "q99": q(E[:, i], .99), "max": float(E[:, i].max())}
        for i, n in enumerate(["tracks", "tracks near a jet", "tracks near a jet and in the window", "tracks in the window",
                               "clusters", "clusters near a jet"]):
            R["per_sector"][n] = {"mean": float(S[:, i].mean()), "q99": q(S[:, i], .99), "q999": q(S[:, i], .999),
                                  "max": float(S[:, i].max())}
        res[smp] = R
        print(smp, R["events"], "events")
        for n, v in R["per_event"].items():
            print(f"   per event {n:42s} mean {v['mean']:.3f} median {v['median']:.3f} 16-84 {v['q16']:.3f}-{v['q84']:.3f} q99 {v['q99']:.3f} max {v['max']:.3f}")
        for n, v in R["per_sector"].items():
            print(f"   per sector {n:38s} mean {v['mean']:.1f} q99 {v['q99']:.0f} q99.9 {v['q999']:.0f} max {v['max']:.0f}")
    json.dump(res, open(os.path.join(C.OUT, "fisherjets_region.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
