"""Truth guard of the track-parameter regression: the nano columns its inputs come from carry no TRUTH-ONLY mark in
their titles, the shared network's inputs pass trackmva.refuse_truth_inputs, and every input name passes the study's
name screen. One TTbar and one H->tautau file (test files TTbar 9 and H->tautau 5; nothing else is opened).

  python -B reg_guard.py -> OUTR/guard.json
"""
from __future__ import annotations

import json
import os

import uproot

import reg_data as RD
import snet

SOURCES = (["L1TTrack_" + c for c in ("rInv", "tanL", "d0", "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0",
                                      "cov_d0_d0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "nStubs", "hitPattern", "trkMVA1",
                                      "phi", "z0")]
           + ["L1TSmartPixelsCluster_" + c for c in ("surface", "globalR", "globalPhi", "globalZ", "globalClusterPhi",
                                                     "globalClusterCotTheta")]
           + ["L1TSmartPixelsTrack_" + c for c in ("d0", "cov_d0_d0", "z0", "phi", "rInv", "tanL")])
# OT phi and z0 make the OT-only projection (the cluster differences); the SmartPixels track's d0 and its variance are
# the Kalman base's late inputs, its five parameters the Kalman base itself.


def main():
    from ngtagger.train import trackmva as tm
    out = {}
    for lab, path in (("TTbar 9", RD.OUTR and "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f09_100ev.root"),
                      ("H->tautau 5", "/Volumes/WDMac/smartpixels_scratch/canon_v5/htt/spstudy_AAAA_htt_f05.root")):
        t = uproot.open(path)["Events"]
        bad = [c for c in SOURCES if tm.TRUTH_MARK in (t[c].title or "")]
        tm.refuse_truth_inputs(t, "canonical", "AAAA")       # canon_v5 table names (family "canonical")
        out[lab] = {"source columns checked": len(SOURCES), "marked TRUTH-ONLY": bad,
                    "refuse_truth_inputs (the shared network's inputs)": "passed"}
        assert not bad, bad
    B = RD.load_brgbl(("ids", "sample", "ot_feat", "ot", "fit", "chi2", "code", "U", "R", "Z", "post", "s1", "s2", "ang"))
    names = RD.ot_block(B)[1] + RD.brgbl_block(B, True)[1] + ["kf_d0", "kf_var_d0"]
    snet.truth_screen(names)
    out["input names screened"] = len(names)
    out["inputs"] = names
    json.dump(out, open(os.path.join(RD.OUTR, "guard.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "inputs"}, indent=1))


if __name__ == "__main__":
    main()
