"""The slim per-scenario cache of the shared-network study (snet.load_slim), plus the truth screen by column title.

  python build_cache.py --scen AAAA [--dry]        -> OUT/cache/AAAA.npz (--dry: the first two TTbar files, AAAA_dry.npz)

Truth screen: on the first allowed study-tier file of each sample, every nano column that feeds an input of the final
list or the d0 pair (OT track table, SmartPixels track table incl. the final covariance, refit-hit table) must not
carry "TRUTH-ONLY" in its title; the input names are screened by snet.truth_screen.
"""
from __future__ import annotations

import argparse
import os

import numpy as np

import snet

BASE = ["pt", "eta", "tanL", "z0", "d0", "trkMVA1", "chi2XYRed", "chi2ZRed", "chi2BendRed", "nStubs", "hitPattern",
        "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0"]
REFIT = ["pt", "tanL", "z0", "d0", "spixRefitPerformed", "spixAnyWindowTruncated", "spixNCrossings", "spixNAcceptedHits",
         "spixMaxWindowMult", "spixChi2IncXTot", "spixChi2IncYTot", "spixChi2IncAlphaTot", "spixChi2IncBetaTot"] + \
        [f"cov_{v}_{v}" for v in ("rInv", "phi", "tanL", "z0", "d0")]
HITS = ["trackIdx", "layer", "hitAccepted"] + [f"{a}{d}" for a in ("chi2Inc", "pull") for d in ("X", "Y", "Alpha", "Beta")]


def title_screen(mask):
    import uproot
    from ngtagger.train import trackmva as tm
    C, J, SR, SRS, D = snet.tree_modules()
    out = {}
    for sample, n in (("ttbar", 1), ("htt", 1)):
        root = SR.STUDY_TIER[mask]
        f = (os.path.join(root, "htt", f"spstudy_{mask}_htt_f{n:02d}.root") if sample == "htt"
             else os.path.join(root, f"spstudy_{mask}_f{n:02d}_100ev.root"))
        t = uproot.open(f)["Events"]
        br = ([f"L1TTrack_{c}" for c in BASE] + [f"L1TSmartPixelsTrack_{c}" for c in REFIT]
              + [f"L1TSmartPixelsRefitHit_{c}" for c in HITS])
        keys = set(t.keys())
        missing = [b for b in br if b not in keys]
        marked = [b for b in br if b in keys and tm.TRUTH_MARK in (t[b].title or "")]
        if marked:
            raise ValueError(f"{f}: input columns marked {tm.TRUTH_MARK!r}: {marked}")
        out[sample] = {"file": f, "checked": len([b for b in br if b in keys]), "missing": missing}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", required=True)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--variants", default="none,alpha,beta,alpha_beta", help="angle variants to store (fewer: a smaller cache)")
    a = ap.parse_args()
    snet.CACHE.mkdir(parents=True, exist_ok=True)
    scr = title_screen(a.scen)
    snet.log("title screen", scr)
    C, J, SR, SRS, D = snet.tree_modules()
    if a.dry:                                   # the first two TTbar files only
        keep = SR.FILES
        SR.FILES = {"ttbar": (1, 2), "htt": ()}
    try:
        T = snet.load_slim(a.scen, variants=tuple(a.variants.split(",")))
    finally:
        if a.dry:
            SR.FILES = keep
    for v in a.variants.split(","):
        snet.truth_screen(T[f"names_{v}"])
    p = snet.CACHE / f"{a.scen}{'_dry' if a.dry else ''}.npz"
    T.pop("_mask")
    np.savez_compressed(str(p) + ".tmp.npz", **T)
    os.replace(str(p) + ".tmp.npz", p)
    snet.log(a.scen, "tracks", len(T["_test"]), "test", int(T["_test"].sum()), "val", int(T["_val"].sum()),
             "inputs", {v: len(T[f"names_{v}"]) for v in a.variants.split(",")}, "->", p)


if __name__ == "__main__":
    main()
