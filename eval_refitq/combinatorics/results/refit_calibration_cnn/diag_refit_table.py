"""STEP 1b: the production refit's OWN innovations (L1TSmartPixelsRefitHitDigiRefitAAAA), CNN nanos
vs the payload-angle itot_tp nanos. pullX/Y/Alpha = r / sqrt(H C H^T + sig^2) as the producer
computed them (alpha-only production: pullBeta never applied). For beta a proxy is formed,
(recoCotBeta - projCotBeta) / sigBeta (no projected-angle variance: the track's beta error,
~0.003, is negligible against the CNN LUT, >= 0.2). Split by the selected cluster's truth class
(selHitClass 0 = the track's TP, 1 = another TP, 2 = no TP) and, for class 0, by whether the
parent's true direction (tpLocalCot*) agrees with the track prediction (|d cotA| < 0.05 and
|d cotB| < 0.1: helix-consistent; otherwise a delta ray / looper / secondary).
"""
import sys, glob
import numpy as np
import awkward as ak
import uproot

PFX = "L1TSmartPixelsRefitHitDigiRefitAAAA_"
COLS = ["layer", "hitAccepted", "trackIdx", "selHitClass", "pullX", "pullY", "pullAlpha", "recoCotAlpha",
        "recoCotBeta", "projCotAlpha", "projCotBeta", "sigAlpha", "sigBeta", "tpLocalCotAlpha", "tpLocalCotBeta"]
SETS = {"cnn f03-10": sorted(glob.glob("/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2/itot_cnn_f*_100ev.root"))[2:],
        "cnn f01-02": sorted(glob.glob("/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2/itot_cnn_f*_100ev.root"))[:2],
        "payload itot_tp": sorted(glob.glob("/Users/nmangane/smartpixels/cmssw/work/otstub_arm/itot_tp_f*_100ev.root"))}
PTB = [2, 3, 5, 10, 1e9]
ACOT = [0, 0.05, 0.1, 0.2, 99]
BCOT = [0, 0.6, 1.07, 2.5, 99]


def rs(x):
    x = x[np.isfinite(x)]
    if len(x) < 30:
        return np.nan, 0
    m = np.median(x)
    return 1.4826 * np.median(np.abs(x - m)), len(x)


def cov(x, k):
    x = x[np.isfinite(x)]
    return np.mean(np.abs(x) < k) if len(x) >= 30 else np.nan


def load(files):
    br = [PFX + c for c in COLS] + ["L1TTrack_pt"]
    out = {c: [] for c in COLS + ["pt"]}
    for A in uproot.iterate([f"{f}:Events" for f in files], br, step_size=50):
        for c in COLS:
            out[c].append(ak.to_numpy(ak.flatten(A[PFX + c])).astype(np.float64))
        pt = A["L1TTrack_pt"]
        ti = ak.values_astype(A[PFX + "trackIdx"], np.int64)
        out["pt"].append(ak.to_numpy(ak.flatten(pt[ti])).astype(np.float64))
    return {k: np.concatenate(v) for k, v in out.items()}


def main():
    for name, files in SETS.items():
        H = load(files)
        acc = (H["hitAccepted"] > 0)
        cons = (np.abs(H["tpLocalCotAlpha"] - H["projCotAlpha"]) < 0.05) & (np.abs(H["tpLocalCotBeta"] - H["projCotBeta"]) < 0.1)
        pb = np.where(H["sigBeta"] > 0, (H["recoCotBeta"] - H["projCotBeta"]) / H["sigBeta"], np.nan)
        pa = np.where(H["pullAlpha"] > -900, H["pullAlpha"], np.nan)
        print(f"\n===== {name}: {len(files)} files, accepted hits {acc.sum():,}")
        for L in (4, 3, 2, 1):
            m = acc & (H["layer"] == L)
            fr = [np.mean(H["selHitClass"][m] == c) for c in (0, 1, 2)]
            print(f" IL{L}: selected class sameTP/otherTP/noTP {fr[0]:.3f}/{fr[1]:.3f}/{fr[2]:.3f};"
                  f" sameTP helix-consistent {np.mean(cons[m & (H['selHitClass'] == 0)]):.3f}")
            for lab, s in (("sameTP consistent", m & (H["selHitClass"] == 0) & cons),
                           ("sameTP inconsistent", m & (H["selHitClass"] == 0) & ~cons),
                           ("otherTP", m & (H["selHitClass"] == 1)), ("noTP", m & (H["selHitClass"] == 2))):
                if s.sum() < 30:
                    continue
                print(f"   {lab:20s} n {s.sum():7d}  pullX MAD {rs(H['pullX'][s])[0]:.2f}  pullY {rs(H['pullY'][s])[0]:.2f}"
                      f"  pullAlpha MAD {rs(pa[s])[0]:.2f} cov2/3 {cov(pa[s], 2):.3f}/{cov(pa[s], 3):.3f} >5 {np.mean(np.abs(pa[s][np.isfinite(pa[s])]) > 5):.3f}"
                      f"  betaProxy MAD {rs(pb[s])[0]:.2f} cov3 {cov(pb[s], 3):.3f} >5 {np.mean(np.abs(pb[s][np.isfinite(pb[s])]) > 5):.3f}")
            s = m & (H["selHitClass"] == 0) & cons
            print("     sameTP-consistent pullAlpha MAD by |projCotAlpha|: " + "  ".join(
                f"[{lo:g},{hi:g}) {rs(pa[s & (np.abs(H['projCotAlpha']) >= lo) & (np.abs(H['projCotAlpha']) < hi)])[0]:.2f}"
                for lo, hi in zip(ACOT[:-1], ACOT[1:])))
            print("     sameTP-consistent pullAlpha MAD by pT:            " + "  ".join(
                f"[{lo:g},{hi:g}) {rs(pa[s & (H['pt'] >= lo) & (H['pt'] < hi)])[0]:.2f}" for lo, hi in zip(PTB[:-1], PTB[1:])))
            print("     sameTP-consistent betaProxy cov3 by |projCotBeta|: " + "  ".join(
                f"[{lo:g},{hi:g}) {cov(pb[s & (np.abs(H['projCotBeta']) >= lo) & (np.abs(H['projCotBeta']) < hi)], 3):.3f}"
                for lo, hi in zip(BCOT[:-1], BCOT[1:])))


if __name__ == "__main__":
    main()
