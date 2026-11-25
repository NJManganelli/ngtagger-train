"""Jet charge on the slim tagger tier: does the L1 jet carry separation power for the parton charge?

  TAGGER_SP_TIER=slim python eval_refitq/tagger_sp/jet_charge.py build --mask AAAA     per-jet charge caches
  TAGGER_SP_TIER=slim python eval_refitq/tagger_sp/jet_charge.py analyze               AUCs, ROC curves, report

Inputs: the frozen usable slim-tier files of the tagger study (slimtier.frozen_files; read-only) and its events common
to every mask (common.event_filter). Nothing of the study's caches or results is written.
Per jet (L1puppiJetSC4NG; labelled jets of label_jets, events common to every mask):
  - truth: the 8-class label (label_jets), and the parton charge class of the deltaR-matched GenJet's partonFlavour
    (labels.parton_charge_class: d, s, b, ubar, cbar -> q-; u, c, dbar, sbar, bbar -> q+; gluon / unmatched neutral),
    with the raw partonFlavour and hadronFlavour;
  - reco: the charge and pT of the tagger's 16 constituent slots (the baseline one-hot charge flags of the PUPPI
    candidates, as the model sees them).
Benchmark (charge_baseline.jet_charge_kappa, study B.2.3): Q_kappa = sum_i q_i pt_i^kappa / (sum_i pt_i)^kappa.
Separation power: the ROC AUC of Q_kappa for q+ against q- parton charge per truth class (neutral excluded), with a
paired event bootstrap; and the fraction of jets with sign(Q_kappa) = the parton-charge sign (Q = 0 counted wrong).
Acceptance at analysis: jet pT > common.PT_MIN, |eta| < common.ETA_MAX (as the tagger study).
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OUTC = os.environ.get("JET_CHARGE_OUT", "/Volumes/WDMac/smartpixels_scratch/tagger_slimtier_charge")
EVENT_ID = ["run", "luminosityBlock", "event"]
KAPPAS = [0.3, 0.5, 0.7, 1.0]
KAPPA_PLOT = 0.5
TRUTH = ["b", "charm", "light"]          # the quark classes with a parton charge; gluon jets are the neutral check
N_BOOT = 200
PLUS = ["isElectronPlus", "isMuonPlus", "isChargedHadronPlus"]
MINUS = ["isElectronMinus", "isMuonMinus", "isChargedHadronMinus"]


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def cache_path(mask, job):
    d = os.path.join(OUTC, "cache")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{mask}_{job:04d}.npz")


# ---------------------------------------------------------------- build
def build(mask):
    import awkward as ak
    import uproot

    from ngtagger.data.features import build_features
    from ngtagger.data.labels import _match, _take, label_jets, parton_charge_class
    from ngtagger.data.nano import load_jets

    if C.TIER != "slim":
        raise SystemExit("set TAGGER_SP_TIER=slim")
    import slimtier

    fs = slimtier.frozen_files("ttbar", mask)      # TTbar only (the study of 2026-10-26; its caches carry no sample)
    fs = fs[:int(os.environ.get("JET_CHARGE_DEV_FILES", "0")) or None]      # dev tests only: the first N files
    for job, path in fs:
        out = cache_path(mask, job)
        if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(path):
            continue
        jets, const, gen = load_jets([path], n_const=C.N_CONST, feature_groups=["baseline"],
                                     track_table=C.TRACK_TABLE)
        label, _, _, keep = label_jets(jets, gen, max_dr=0.4)
        gj = gen["GenJet"]
        idx, matched = _match(jets, gj, 0.4)
        pflav = _take(gj.partonFlavour, idx, matched, 0)
        hflav = _take(gj.hadronFlavour, idx, matched, -1)
        qcls = parton_charge_class(pflav)
        X, names = build_features(jets, const, n_const=C.N_CONST, feature_groups=["baseline"])
        fi = {n: i for i, n in enumerate(names)}
        q16 = sum(X[..., fi[n]] for n in PLUS) - sum(X[..., fi[n]] for n in MINUS)
        pt16 = X[..., fi["pt"]]
        nj = ak.to_numpy(ak.num(jets.pt, axis=1))
        entry = np.repeat(np.arange(len(nj)), nj)
        with uproot.open(path) as f:
            evid = np.column_stack([f["Events"][c].array(library="np").astype(np.int64) for c in EVENT_ID])
        flat = lambda a: ak.to_numpy(ak.flatten(a))  # noqa: E731
        k = flat(keep).astype(bool) & C.event_filter("ttbar", evid)[entry]
        np.savez_compressed(
            out, label=flat(label)[k].astype(np.int8), qcls=flat(qcls)[k].astype(np.int8),
            pflav=flat(pflav)[k].astype(np.int16), hflav=flat(hflav)[k].astype(np.int16),
            pt=flat(jets.pt)[k].astype(np.float32), eta=flat(jets.eta)[k].astype(np.float32),
            evid=evid[entry[k]], q16=q16[k].astype(np.int8), pt16=pt16[k].astype(np.float32),
            source=np.array(path), n_jets_all=int(len(k)))
        log(f"{mask} job {job}: {int(k.sum())} labelled jets of {len(k)}")
    with open(os.path.join(OUTC, f"manifest_{mask}.json"), "w") as f:
        json.dump({"mask": mask, "files": [[j, p] for j, p in fs], "n_const": C.N_CONST,
                   "inventory": os.path.join(C.OUT, "cache", "slim_inventory.json"),
                   "created": time.strftime("%Y-%m-%dT%H:%M:%S%z")}, f, indent=1)
    log(f"{mask}: {len(fs)} files")


# ---------------------------------------------------------------- analyze
def load(mask):
    man = json.load(open(os.path.join(OUTC, f"manifest_{mask}.json")))
    parts = [np.load(cache_path(mask, j)) for j, _ in man["files"]]
    D = {k: np.concatenate([p[k] for p in parts]) for k in ("label", "qcls", "pflav", "hflav", "pt", "eta", "evid",
                                                            "q16", "pt16")}
    acc = (D["pt"] > C.PT_MIN) & (np.abs(D["eta"]) < C.ETA_MAX)
    return {k: v[acc] for k, v in D.items()}


def qkappa(q16, pt16, kappa):
    from ngtagger.eval.charge_baseline import jet_charge_kappa

    return jet_charge_kappa(q16.astype(np.float64), pt16.astype(np.float64), kappa=kappa)


def analyze():
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from sklearn.metrics import roc_auc_score, roc_curve

    import slimtier
    from ngtagger.data.labels import CLASS_LABELS

    CI = {c: i for i, c in enumerate(CLASS_LABELS)}
    D = {m: load(m) for m in C.MASKS}
    keys = slimtier.common_keys()                                    # the events common to every mask (sorted)
    rng = np.random.default_rng(20261026)
    W = np.vstack([np.ones(len(keys))] + [rng.multinomial(len(keys), np.full(len(keys), 1 / len(keys)))
                                          for _ in range(N_BOOT)])     # (1 + N_BOOT, n_events), paired across masks
    res = {}
    for m, d in D.items():
        ev_w = W[:, np.searchsorted(keys, slimtier.key64(d["evid"]))]  # (1 + N_BOOT, n_jets)
        for kap in KAPPAS:
            Q = qkappa(d["q16"], d["pt16"], kap)
            for t in TRUTH + ["quark"]:
                sel = (np.isin(d["label"], [CI[c] for c in TRUTH]) if t == "quark" else d["label"] == CI[t]) \
                    & (d["qcls"] != 1)
                y = d["qcls"][sel] == 2
                aucs = np.array([roc_auc_score(y, Q[sel], sample_weight=w[sel]) for w in ev_w])
                sgn = np.where(y, 1, -1)
                right = np.sign(Q[sel]) == sgn
                res[(m, kap, t)] = {"n": int(sel.sum()), "n_plus": int(y.sum()), "n_minus": int((~y).sum()),
                                    "auc": float(aucs[0]), "auc_err": float(aucs[1:].std(ddof=1)),
                                    "auc_boot": aucs, "right_sign": float(right.mean()),
                                    "zero_q": float(np.mean(Q[sel] == 0))}
            g = d["label"] == CI["gluon"]
            res[(m, kap, "gluon")] = {"n": int(g.sum()), "mean_q": float(Q[g].mean()), "rms_q": float(Q[g].std())}
    # differences to IIII (paired bootstrap)
    lines = [f"Jet charge Q_kappa on the slim tagger tier: q+ vs q- parton charge (neutral excluded). "
             f"Events common to all masks: {len(keys)}; jets pT > {C.PT_MIN:g} GeV, |eta| < {C.ETA_MAX:g}; "
             f"errors: paired event bootstrap ({N_BOOT})."]
    for kap in KAPPAS:
        lines.append(f"\nkappa = {kap}")
        lines.append(f"{'truth':7s} {'mask':5s} {'n(q+/q-)':>13s}  {'AUC':>15s}  {'AUC - IIII':>16s}  {'right sign':>10s}  "
                     f"{'Q=0':>5s}")
        for t in TRUTH + ["quark"]:
            for m in C.MASKS:
                r = res[(m, kap, t)]
                dlt = r["auc_boot"] - res[("IIII", kap, t)]["auc_boot"]
                dd = "" if m == "IIII" else f"{dlt[0]:+.3f} ± {dlt[1:].std(ddof=1):.3f}"
                lines.append(f"{t:7s} {m:5s} {r['n_plus']:6d}/{r['n_minus']:<6d}  {r['auc']:.3f} ± {r['auc_err']:.3f}"
                             f"  {dd:>16s}  {r['right_sign']:10.3f}  {r['zero_q']:5.3f}")
        lines.append("gluon jets (neutral check): " + ", ".join(
            f"{m} <Q> {res[(m, kap, 'gluon')]['mean_q']:+.4f} (rms {res[(m, kap, 'gluon')]['rms_q']:.3f}, "
            f"n {res[(m, kap, 'gluon')]['n']})" for m in C.MASKS))
    text = "\n".join(lines)
    print(text)
    os.makedirs(os.path.join(OUTC, "results"), exist_ok=True)
    with open(os.path.join(OUTC, "results", "jet_charge.txt"), "w") as f:
        f.write(__doc__ + "\n" + text + "\n")
    with open(os.path.join(OUTC, "results", "jet_charge.json"), "w") as f:
        json.dump({f"{m}@{k}@{t}": {kk: vv for kk, vv in r.items() if kk != "auc_boot"}
                   for (m, k, t), r in res.items()}, f, indent=1)

    # figure: ROC (q+ efficiency vs q- efficiency) at KAPPA_PLOT per truth class, and the AUC vs kappa
    STY = {"IIII": ("#000000", "--", "IIII (OT only)"), "AAAA": ("#0072B2", "-", "AAAA"),
           "AAAI": ("#E69F00", "-.", "AAAI"), "IAAA": ("#009E73", ":", "IAAA")}
    NAME = {"b": "b", "charm": "c", "light": "light (uds)", "quark": "all quark (b, c, uds)"}
    fig, axes = plt.subplots(2, 4, figsize=(18, 8.6))
    for c, t in enumerate(TRUTH + ["quark"]):
        ax = axes[0, c]
        for m in C.MASKS:
            d = D[m]
            sel = (np.isin(d["label"], [CI[x] for x in TRUTH]) if t == "quark" else d["label"] == CI[t]) & (d["qcls"] != 1)
            fpr, tpr, _ = roc_curve(d["qcls"][sel] == 2, qkappa(d["q16"], d["pt16"], KAPPA_PLOT)[sel])
            r = res[(m, KAPPA_PLOT, t)]
            col, ls, lab = STY[m]
            ax.plot(fpr, tpr, color=col, ls=ls, lw=2, label=f"{lab}: AUC {r['auc']:.3f} ± {r['auc_err']:.3f}")
        ax.plot([0, 1], [0, 1], color="#999999", lw=0.8, ls=":")
        r0 = res[("IIII", KAPPA_PLOT, t)]
        ax.set_title(f"{NAME[t]} jets ({r0['n_plus']} q+ / {r0['n_minus']} q−), κ = {KAPPA_PLOT}", fontsize=10)
        ax.set_xlabel("q− parton jets with Q_κ above cut")
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.grid(True, color="#dddddd", lw=0.6)
        ax.legend(loc="lower right", fontsize=8, frameon=False)
        ax2 = axes[1, c]
        for i, m in enumerate(C.MASKS):
            col, _, lab = STY[m]
            a = [res[(m, k, t)]["auc"] for k in KAPPAS]
            e = [res[(m, k, t)]["auc_err"] for k in KAPPAS]
            ax2.errorbar(np.array(KAPPAS) + (i - 1.5) * 0.012, a, yerr=e, fmt="o", color=col, ms=5, capsize=2, label=lab)
        ax2.axhline(0.5, color="#999999", lw=0.8, ls=":")
        ax2.set_xlabel("κ")
        ax2.set_title(f"{NAME[t]}: AUC (q+ vs q−) vs κ", fontsize=10)
        ax2.grid(True, color="#dddddd", lw=0.6)
    axes[0, 0].set_ylabel("q+ parton jets with Q_κ above cut")
    axes[1, 0].set_ylabel("AUC")
    axes[1, 0].legend(loc="best", fontsize=8, frameon=False)
    fig.suptitle("Jet charge Q_κ = Σ qᵢ pTᵢ^κ / (Σ pTᵢ)^κ (16 tagger constituents) against the matched GenJet's parton "
                 "charge", fontsize=12)
    fig.text(0.01, 0.005, f"Slim tagger tier (grid; RelValTTbar_14TeV PU200 D121, the CMSSW_20_1_0_pre2 RelVal); the tagger "
             f"study's frozen files; {len(keys)} events common to all masks (all events: no training here). Jets pT > "
             f"{C.PT_MIN:g} GeV, |η| < {C.ETA_MAX:g}; truth class = the 8-class label; q± from GenJet partonFlavour "
             f"(neutral excluded). Errors: paired event bootstrap ({N_BOOT}). Placeholder angles: descriptive only.",
             fontsize=7, color="#555555", wrap=True)
    fig.tight_layout(rect=(0, 0.035, 1, 0.96))
    for ext in ("svg", "png", "pdf"):
        fig.savefig(os.path.join(OUTC, "results", f"jet_charge.{ext}"), **({"dpi": 110} if ext == "png" else {}))
    log(f"results in {os.path.join(OUTC, 'results')}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["build", "analyze"])
    ap.add_argument("--mask", choices=C.MASKS)
    a = ap.parse_args()
    if a.what == "build":
        for m in ([a.mask] if a.mask else C.MASKS):
            build(m)
    else:
        analyze()


if __name__ == "__main__":
    main()
