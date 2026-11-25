"""Statistical structure of the efficiency-vs-gen-pT curves at 10 % light+gluon mistag, run 2.

  python make_turnon_stats_v2.py <tag b|c|tau> <input set baseline|heads|track|trackmva> <region both|ttbar|htt>

Per gen-pT bin and mask:
  s_total   bootstrap SD of the efficiency: test EVENTS resampled (500 multinomial replicates, the same weights for every
            mask: analyze.replicates), the 10 % threshold RE-DERIVED on each replicate's light+gluon jets of the region;
  s_fixed   the same with the threshold held at its nominal value: the counting (binomial-like) part;
  s_thr     sqrt(s_total^2 - s_fixed^2): the threshold's own uncertainty, which moves every bin of a curve together;
  bin-bin   the mean correlation between different pT bins of one curve (total, and with the threshold fixed);
  s_trial   SD across the training's kept single trials (each at its own threshold): training randomness of ONE trial;
            the deployed 3-trial mean scatters less;
and per bin, mask M against IIII:
  corr      correlation of the two efficiencies over the replicates (the same test events);
  s_diff    SD of eff(M) - eff(IIII): paired (from the replicates) against unpaired sqrt(s1^2 + s2^2);
  migration the same physical jet in both masks (matched by event, class and gen pT): passing only in IIII / only in M /
            both / neither.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2common as V  # noqa: E402

import numpy as np  # noqa: E402

OUTDIR = os.path.dirname(os.path.abspath(__file__))
TAG = sys.argv[1] if len(sys.argv) > 1 else "b"
VAR = sys.argv[2] if len(sys.argv) > 2 else "baseline"
REGION = sys.argv[3] if len(sys.argv) > 3 else "ttbar"
SIG = {"b": ["b"], "c": ["charm"], "tau": ["taup", "taum"]}[TAG]
BINS = {"tau": np.array([5, 15, 20, 30, 40, 60, 100, 250])}.get(TAG, np.array([15, 20, 30, 40, 50, 60, 80, 100, 150, 250]))
N_BOOT = 500
CI = V.CI


def disc_of(prob):
    num = prob[:, [CI[c] for c in SIG]].sum(1)
    return num / np.maximum(num + prob[:, CI["light"]] + prob[:, CI["gluon"]], 1e-12)


def thresholds(db, Wb):
    o = np.argsort(-db)
    ds, ws = db[o], Wb[:, o]
    frac = np.cumsum(ws, axis=1) / ws.sum(1, keepdims=True)
    i = np.argmax(frac >= 0.10, axis=1)
    return ds[np.minimum(i + 1, len(ds) - 1)]


def effs(disc, sig, bi, W, thr):
    passed = disc[None, :] > thr[:, None]
    out = np.full((W.shape[0], len(BINS) - 1), np.nan)
    for b in range(len(BINS) - 1):
        s = sig & (bi == b)
        den = W[:, s].sum(1)
        out[:, b] = np.where(den > 0, (W[:, s] * passed[:, s]).sum(1) / np.maximum(den, 1e-12), np.nan)
    return out


P, ev, samples = V.load()
rsel = {rk: f for rk, _, f in V.regions(samples)}[REGION]
W = V.A.replicates(ev, N_BOOT)
R = {}
for m in V.MASKS:
    x = P[(VAR, m)]
    d = x["ens"]
    S = V.aux(m, P[("baseline", m)]["ens"], samples)
    reg = rsel(d["sample"])
    Wj = W[:, np.searchsorted(ev, d["key"])][:, reg]
    disc, lab, g = disc_of(d["prob"])[reg], d["label"][reg], S["gen_pt"][reg]
    bkg = np.isin(lab, [CI["light"], CI["gluon"]])
    sig = np.isin(lab, [CI[c] for c in SIG])
    bi = np.digitize(g, BINS) - 1
    thr = thresholds(disc[bkg], Wj[:, bkg])
    tr = []
    for t in x["trials"].values():
        dt = disc_of(t["prob"])[reg]
        th = thresholds(dt[bkg], np.ones((1, int(bkg.sum()))))
        tr.append(effs(dt, sig, bi, np.ones((1, len(dt))), th)[0])
    R[m] = {"tot": effs(disc, sig, bi, Wj, thr), "fix": effs(disc, sig, bi, Wj, np.full(len(thr), thr[0])),
            "trials": np.array(tr), "n": [int((sig & (bi == b)).sum()) for b in range(len(BINS) - 1)],
            "pass": disc > thr[0], "sig": sig, "bi": bi, "thr": thr,
            "id": [(int(k), int(l), round(float(p), 3)) for k, l, p in zip(d["key"][reg], lab, g)]}


def bincorr(E):
    E = E[1:][:, ~np.isnan(E[0])]
    c = np.corrcoef(E.T)
    return float(np.nanmean(c[~np.eye(len(c), dtype=bool)]))


lines = [f"{TAG} vs udsg at 10 % mistag, input set '{VAR}', region '{REGION}'; test events (both samples) {len(ev)}; "
         f"{N_BOOT} paired event replicates. Bins (gen pT, GeV): " + ", ".join(f"{a:g}-{b:g}" for a, b in zip(BINS[:-1], BINS[1:]))]
for m in V.MASKS:
    r = R[m]
    st, sf = np.nanstd(r["tot"][1:], 0, ddof=1), np.nanstd(r["fix"][1:], 0, ddof=1)
    sthr = np.sqrt(np.maximum(st ** 2 - sf ** 2, 0))
    strial = r["trials"].std(0, ddof=1) if len(r["trials"]) > 1 else np.full(len(st), np.nan)
    lines.append(f"\n{m}: threshold {r['thr'][0]:.4f} ± {r['thr'][1:].std(ddof=1):.4f}; mean bin-bin correlation: total "
                 f"{bincorr(r['tot']):+.2f}, threshold fixed {bincorr(r['fix']):+.2f}; kept single trials {len(r['trials'])}")
    lines.append(f"  {'bin':>8s} {'n':>5s} {'eff':>6s} {'s_total':>8s} {'s_fixed':>8s} {'s_thr':>7s} {'s_trial(1)':>10s}")
    for b in range(len(BINS) - 1):
        lines.append(f"  {BINS[b]:>3g}-{BINS[b + 1]:<4g} {r['n'][b]:5d} {r['tot'][0, b]:6.3f} {st[b]:8.3f} {sf[b]:8.3f} "
                     f"{sthr[b]:7.3f} {strial[b]:10.3f}")
ref = R["IIII"]
idx = {k: i for i, k in enumerate(ref["id"])}
for m in V.MASKS[1:]:
    r = R[m]
    dif = r["tot"] - ref["tot"]
    mi = np.array([idx.get(k, -1) for k in r["id"]])
    matched = (mi >= 0) & r["sig"]
    lines.append(f"\n{m} − IIII per bin: difference | corr | s_diff paired vs unpaired | migration: only IIII / only {m} / "
                 "both / neither (matched of all)")
    for b in range(len(BINS) - 1):
        if r["n"][b] < 5 or ref["n"][b] < 5:
            continue
        c = np.corrcoef(ref["tot"][1:, b], r["tot"][1:, b])[0, 1]
        sp = np.nanstd(dif[1:, b], ddof=1)
        su = np.hypot(np.nanstd(ref["tot"][1:, b], ddof=1), np.nanstd(r["tot"][1:, b], ddof=1))
        sel = matched & (r["bi"] == b)
        pm, pr = r["pass"][sel], ref["pass"][mi[sel]]
        lines.append(f"  {BINS[b]:>3g}-{BINS[b + 1]:<4g} {dif[0, b]:+.3f}  corr {c:+.2f}  s_diff {sp:.3f} vs {su:.3f}  "
                     f"migration {int((pr & ~pm).sum()):4d} / {int((~pr & pm).sum()):4d} / {int((pr & pm).sum()):4d} / "
                     f"{int((~pr & ~pm).sum()):4d}  ({int(sel.sum())} of {r['n'][b]})")
text = "\n".join(lines)
print(text)
open(os.path.join(OUTDIR, f"turnon_stats_{TAG}_{VAR}_{REGION}.txt"), "w").write(__doc__ + f"\njob {V.JOB}\n" + text + "\n")
