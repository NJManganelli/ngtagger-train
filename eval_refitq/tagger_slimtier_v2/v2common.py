"""Shared access to the slim-tier run 2 (TTbar + H->tautau, 4 IT masks x 4 input sets) for the plotting scripts here.

Reads the run's deployed taggers through the study's own analyze.load_preds (mean of the 3 deployed trials per training)
and, for each mask, the gen pT and the stock NG tagger's scores of the same test jets from the jet caches, rebuilt in
train.py's order (samples, then the manifest's files) and checked jet by jet (event key, reco pT, label). Read-only.
"""
import json
import os
import sys

OUT = os.path.expanduser("~/smartpixels/scratch_local/tagger_slimtier_v2")
os.environ["TAGGER_SP_TIER"] = "slim"
os.environ["TAGGER_SP_OUT"] = OUT
CODE = os.path.expanduser("~/smartpixels/ngtagger-train-brgbl")           # the merged code (BR-GBLv1). The run used tagger-slimtier
# 686cfcb; the merged code loads the run's 16 trainings and test events identically (checked 2026-11-24).
sys.path.insert(0, os.path.join(CODE, "eval_refitq/tagger_sp"))
sys.path.insert(0, os.path.join(CODE, "src"))

import numpy as np  # noqa: E402

import analyze as A  # noqa: E402
import common as C  # noqa: E402

JOB = "20261103T043835Z-tagger-slimtier-v2-67071"
MASKS = ["IIII", "AAAA", "AAAI", "IAAA"]
INPUT_SETS = [("baseline", "baseline"), ("heads", "+ heads"), ("track", "+ tracks"), ("trackmva", "+ tracks & heads")]
SAMPLE_NAME = {"ttbar": "TTbar", "htt": "H→ττ"}
CI = A.CI
STOCK_COLS = {"b": "bTagScore", "charm": "cTagScore", "light": "udsTagScore", "gluon": "gTagScore",
              "taup": "tau_pTagScore", "taum": "tau_nTagScore", "muon": "muTagScore", "electron": "eTagScore"}
FOOT = (f"Slim tagger tier run 2 (job {JOB}): TTbar + QQToHToTauTau, PU200 D121 RelVals (CMSSW_20_0_0_pre1 "
        "...STD_D121_RegeneratedGS_PU_16Aug26-v3); test events: TTbar 1,693, H→ττ 1,644; jets pT > 15 GeV, |η| < 2.4. "
        "Retrained = mean of the 3 deployed trials. Placeholder angles (stand-in CNN): descriptive only.")


def load():
    """(P, ev, samples): the deployed taggers per (input set, mask), the test-event keys, the sample names."""
    P = A.load_preds()
    ev = A.test_events(P)
    samples = C.built_samples("IIII")
    return P, ev, samples


def aux(mask, ens, samples):
    """{'gen_pt', 'stock' (n, 8) in the study's class order, 'sample'} for the mask's test jets, in ens's order."""
    man = json.load(open(C.manifest_path(mask)))
    parts = []
    for si, s in enumerate(samples):
        for s2, n, _ in man["files"]:
            if s2 != s:
                continue
            d = np.load(os.path.join(C.jets_dir(None), C.tag(s, mask, n) + ".npz"))
            use_ev = C.event_filter(s, d["evid"])
            acc = (d["pt"] > C.PT_MIN) & (np.abs(d["eta"]) < C.ETA_MAX) & use_ev[d["entry"]]
            te = d["is_test"][acc]
            parts.append({"key": C.event_key(si, n, d["evid"][d["entry"][acc][te]]), "pt": d["pt"][acc][te],
                          "label": d["label"][acc][te], "gen_pt": d["truth_pt"][acc][te],
                          "sample": np.full(int(te.sum()), si),
                          "stock": np.column_stack([d["stock_" + STOCK_COLS[c]][acc][te] for c in A.CLASSES])})
    S = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    for k in ("key", "pt", "label", "sample"):
        if not np.array_equal(S[k], ens[k]):
            raise RuntimeError(f"{mask}: the cache's test jets differ from the deployed tagger's ({k})")
    return S


def regions(samples):
    """[(name, label, function(sample index array) -> bool mask)]: both samples, then each sample."""
    out = [("both", "TTbar + H→ττ", lambda s: np.ones(len(s), bool))]
    for si, s in enumerate(samples):
        out.append((s, SAMPLE_NAME.get(s, s), lambda x, si=si: x == si))
    return out
