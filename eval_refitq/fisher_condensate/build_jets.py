"""Per-jet dataset for proof of concept (b), one (file, detector scenario) per call.

  python build_jets.py ttbar 1 IIII   ->  BIG/jets/IIII_ttbar_f01.npz

Jets: L1puppiJetSC4 (prompt chain) with pT > 15 GeV, |eta| < 2.4; constituents from L1SC4JetCands (stored slot order,
first 16) -> L1PuppiCand. Candidate features mirror the tagger's "baseline" group (ngtagger.data.features). Each
constituent keeps the row of its OT track (L1PuppiCand.l1TrackIdx -> L1TSmartPixelsTrack.l1TrackIdx -> L1TTrack), so
per-track outputs of proof of concept (a) can be attached at training time by (event, OT track row).
Labels (TRUTH, labels only), as ngtagger.data.labels.label_jets: GenJet within dR 0.4 with pT > 5 GeV; jets matched to a
visible tau or a prompt e/mu (pT > 5 GeV) are excluded; b = hadronFlavour 5, c = 4, light quark = hadronFlavour 0 and
|partonFlavour| 1-3, gluon = hadronFlavour 0 and partonFlavour 21.
"""
from __future__ import annotations

import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

NC = 16
PC = ["pt", "eta", "phi", "mass", "id", "charge", "z0", "dxy", "puppiWeight", "hwEmID", "hwQual", "l1TrackIdx"]
F_CAND = ["pt", "pt_rel", "pt_log", "deta", "dphi", "mass", "isPhoton", "isElectronPlus", "isElectronMinus",
          "isMuonPlus", "isMuonMinus", "isNeutralHadron", "isChargedHadronPlus", "isChargedHadronMinus", "z0", "dxy",
          "isfilled", "puppiweight", "emid", "quality"]
IS_PROMPT = 1


def np_(a):
    return ak.to_numpy(a)


def nearest(eta, phi, geta, gphi, max_dr=0.4):
    if len(eta) == 0 or len(geta) == 0:
        return np.full(len(eta), -1)
    dr = np.hypot(eta[:, None] - geta[None, :], C.wrap(phi[:, None] - gphi[None, :]))
    j = np.argmin(dr, axis=1)
    return np.where(dr[np.arange(len(eta)), j] < max_dr, j, -1)


def main(sample, fnum, scen):
    fn = C.nano_path(sample, scen, fnum)
    t = uproot.open(fn)["Events"]
    in_br = ["L1puppiJetSC4_" + c for c in ("pt", "eta", "phi")] + ["L1PuppiCand_" + c for c in PC] + \
        ["L1SC4JetCands_" + c for c in ("jetIdx", "candIdx", "slot")] + ["L1TSmartPixelsTrack_l1TrackIdx", "L1PV_z0"]
    C.guard_inputs(t, [b for b in in_br if not b.endswith("l1TrackIdx") and not b.endswith(("jetIdx", "candIdx", "slot"))])
    lab_br = ["GenJet_" + c for c in ("pt", "eta", "phi", "hadronFlavour", "partonFlavour")] + \
        ["GenVisTau_" + c for c in ("pt", "eta", "phi")] + ["GenPart_" + c for c in ("pt", "eta", "phi", "pdgId", "statusFlags")]
    X, TRK, META = [], [], []
    for A in t.iterate(C.EVENT_ID + in_br + lab_br, step_size=25):
        for e in range(len(A)):
            key = (int(A.run[e]), int(A.luminosityBlock[e]), int(A.event[e]))
            jp, je, jf = (np_(A["L1puppiJetSC4_" + c][e]) for c in ("pt", "eta", "phi"))
            acc = np.where((jp > 15) & (np.abs(je) < 2.4))[0]
            if len(acc) == 0:
                continue
            pvz = float(A.L1PV_z0[e][0]) if len(A.L1PV_z0[e]) else 0.0
            pc = {c: np_(A["L1PuppiCand_" + c][e]) for c in PC}
            sp_l1 = np_(A.L1TSmartPixelsTrack_l1TrackIdx[e])
            jc_j, jc_c, jc_s = (np_(A["L1SC4JetCands_" + c][e]) for c in ("jetIdx", "candIdx", "slot"))
            # labels
            gpt, geta, gphi = (np_(A["GenJet_" + c][e]) for c in ("pt", "eta", "phi"))
            ghf, gpf = np_(A.GenJet_hadronFlavour[e]), np_(A.GenJet_partonFlavour[e])
            tpt, teta, tphi = (np_(A["GenVisTau_" + c][e]) for c in ("pt", "eta", "phi"))
            gp = {c: np_(A["GenPart_" + c][e]) for c in ("pt", "eta", "phi", "pdgId", "statusFlags")}
            lep = ((np.abs(gp["pdgId"]) == 11) | (np.abs(gp["pdgId"]) == 13)) & ((gp["statusFlags"] & IS_PROMPT) != 0) & (gp["pt"] > 5)
            gj = nearest(je[acc], jf[acc], geta, gphi)
            tau = nearest(je[acc], jf[acc], teta, tphi) >= 0
            lm = nearest(je[acc], jf[acc], gp["eta"][lep], gp["phi"][lep]) >= 0
            for k, j in enumerate(acc):
                label = -1
                if gj[k] >= 0 and gpt[gj[k]] > 5 and not tau[k] and not lm[k]:
                    hf, pf = ghf[gj[k]], gpf[gj[k]]
                    label = 0 if hf == 5 else 1 if hf == 4 else 2 if (hf == 0 and 1 <= abs(pf) <= 3) else 3 if (hf == 0 and pf == 21) else -1
                sel = np.where(jc_j == j)[0]
                sel = sel[np.argsort(jc_s[sel])][:NC]
                ci = jc_c[sel]
                ci = ci[ci >= 0]
                x = np.zeros((NC, len(F_CAND)), np.float32)
                trk = np.full(NC, -1, np.int64)
                n = len(ci)
                if n:
                    pid, ch = pc["id"][ci], pc["charge"][ci]
                    cpt = pc["pt"][ci]
                    x[:n] = np.column_stack([
                        cpt, cpt / jp[j], np.log(np.maximum(cpt, 1e-3)), pc["eta"][ci] - je[j], C.wrap(pc["phi"][ci] - jf[j]),
                        pc["mass"][ci], pid == 3, (pid == 1) & (ch > 0), (pid == 1) & (ch < 0), (pid == 4) & (ch > 0),
                        (pid == 4) & (ch < 0), pid == 2, (pid == 0) & (ch > 0), (pid == 0) & (ch < 0), pc["z0"][ci],
                        pc["dxy"][ci], np.ones(n), pc["puppiWeight"][ci], pc["hwEmID"][ci], pc["hwQual"][ci]])
                    li = pc["l1TrackIdx"][ci]
                    ok = li >= 0
                    trk[:n][ok] = sp_l1[li[ok]]
                X.append(x)
                TRK.append(trk)
                META.append([*key, j, jp[j], je[j], jf[j], label, pvz])
    os.makedirs(os.path.join(C.BIG, "jets"), exist_ok=True)
    meta = np.array(META, np.float64)
    np.savez(os.path.join(C.BIG, "jets", f"{scen}_{sample}_f{fnum:02d}.npz"), X=np.array(X), trk=np.array(TRK), meta=meta)
    lab = meta[:, 7]
    print("done", scen, sample, fnum, "jets", len(meta), "b", int((lab == 0).sum()), "c", int((lab == 1).sum()),
          "light", int((lab == 2).sum()), "gluon", int((lab == 3).sum()))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
