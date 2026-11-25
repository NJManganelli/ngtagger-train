"""Context for the LUT: CNN angle pulls (localCot - tpLocalCot) / sigma_LUT over ALL linked barrel
clusters (not just refit targets), by layer x TP pT, f03-f04 (out-of-sample). No helix-consistency
split here (label contamination included, 7-28% by pT per the CNN study) -- the LUT was built on
truth-consistent linked clusters of all pT, so pT > 2 refit targets are a sub-population of it."""
import numpy as np, awkward as ak, uproot
P = "L1TSmartPixelsCluster_"
cols = ["subdet", "layer", "localCotAlpha", "localCotBeta", "sigAlpha", "sigBeta", "tpLocalCotAlpha", "tpLocalCotBeta", "tpPt", "tpKey"]
files = [f"/Volumes/WDMac/smartpixels_scratch/cnn_nano_v2/itot_cnn_f{i:02d}_100ev.root:Events" for i in (3, 4)]
A = uproot.concatenate(files, [P + c for c in cols])
X = {c: ak.to_numpy(ak.flatten(A[P + c])).astype(float) for c in cols}
m0 = (X["subdet"] == 1) & (X["tpKey"] >= 0)
ptb = [0.1, 0.5, 1, 2, 5, 1e9]
def rs(x):
    x = x[np.isfinite(x)]; m = np.median(x); return 1.4826 * np.median(np.abs(x - m))
for k, nm in (("Alpha", "alpha"), ("Beta", "beta")):
    p = (X["localCot" + k] - X["tpLocalCot" + k]) / X["sig" + k]
    print(f"== {nm}: pull MAD | |pull|<3 fraction, by TP pT bins {ptb[:-1]}")
    for L in (1, 2, 3, 4):
        s = ""
        for lo, hi in zip(ptb[:-1], ptb[1:]):
            m = m0 & (X["layer"] == L) & (X["tpPt"] >= lo) & (X["tpPt"] < hi) & np.isfinite(p) & (np.abs(X["tpLocalCot" + k]) < 50)
            s += f"  [{lo:g},{hi:g}) n {m.sum():7d} MAD {rs(p[m]):.2f} c3 {np.mean(np.abs(p[m]) < 3):.3f}"
        print(f"  IL{L}:{s}")
