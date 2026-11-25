"""Agreement of the C++ emulation of the clean-track trees with the Python models, on the AAAA test tracks.

  python compare_clean.py --dir OUT/clean_thr_W18_Fs12      -> <dir>/agreement.json, <dir>/agreement.md

Compares, per window:
- the C++ testbench output (conifer HLS top function, ap_fixed, clang++) with the Python integer model of the same
  quantised forest: largest difference in LSB and the number of tracks that differ (the bit-exactness criterion: 0);
- the C++ output with the float model (the stored xgboost test margins): decisions at the float model's 10 % working
  point (the emulated decision is score >= the float cut, i.e. the score-grid constant ceil(cut)), the largest score
  difference, the information, efficiency and AUC changes; and every changed decision explained: the first node on the
  track's path where the quantised input goes the other way (input, threshold, distance in input LSB), or, if no leaf
  changed, the score rounding.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

import clean_trees_fixed as CT


def first_divergence(F, k, x_float, x_code, tcode):
    """Walk tree k with the float input and with the code input; return the first node where they part."""
    t = F.trees[k]
    node = 0
    while t["split"][node]:
        f = t["feat"][node]
        gf = bool(x_float[f] < t["cond"][node]) if np.isfinite(x_float[f]) else bool(t["dl"][node])
        gq = bool(x_code[f] < tcode[k][node])
        if gf != gq:
            return node, int(f), float(t["cond"][node]), float(x_float[f])
        node = t["left"][node] if gf else t["right"][node]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True)
    a = ap.parse_args()
    d = Path(a.dir)
    summ = json.load(open(d / "export_summary.json"))
    fmt = summ["format"]
    W, Fs, mode = fmt["W"], fmt["Fs"], fmt["mode"]
    D = np.load(CT.OUT / "inputs_AAAA_clean.npz")
    names = json.load(open(CT.OUT / "inputs_AAAA_clean.json"))["names"]
    forests = {w: CT.Forest(w) for w in CT.WINDOWS}
    fm = CT.Formats(list(forests.values()), D, W, mode)
    assert fm.frac.tolist() == fmt["frac_bits"]
    res = {"format": {k: fmt[k] for k in ("mode", "W", "Fs", "score_type", "input_type")}, "windows": {}}
    md = [f"# Clean-track trees: C++ emulation against the Python models (AAAA test tracks)", "",
          f"Inputs: {W}-bit codes, per-input binary point (mode {mode}); score {fmt['score_type']}; leaves rounded to "
          f"nearest on 2^-{Fs}; thresholds pre-rounded up to the input grid.", ""]
    for wn, F in forests.items():
        X = D[f"X_test_{wn}"]
        y = np.load(d / f"y_{wn}.npy").astype(int)
        Ff = np.load(d / f"float_margin_{wn}.npy").astype(np.float64)
        Sref = np.load(d / f"ref_score_codes_{wn}.npy")
        Scpp = np.fromfile(d / f"cpp_score_codes_{wn}.i64", np.int64)
        nq = np.load(d / f"ref_leaf_nodes_{wn}.npy").astype(np.int64)
        nf = np.load(d / f"float_leaf_nodes_{wn}.npy").astype(np.int64)
        e = {"n_test": int(len(y)),
             "cpp_vs_python_integer_model": {"max_abs_lsb": int(np.max(np.abs(Scpp - Sref))),
                                             "tracks_differing": int(np.sum(Scpp != Sref))}}
        S = Scpp * 2.0 ** -Fs
        c = CT.compare(Ff, S, y)
        e["cpp_vs_float"] = c
        cut = c["cut_ref"]
        leafchg = np.any(nq != nf, axis=1)
        dS = S - Ff
        e["tracks_with_a_changed_leaf"] = int(leafchg.sum())
        e["max_abs_score_diff_no_leaf_change"] = float(np.max(np.abs(dS[~leafchg]))) if (~leafchg).any() else 0.0
        e["max_abs_score_diff_with_leaf_change"] = float(np.max(np.abs(dS[leafchg]))) if leafchg.any() else 0.0
        e["score_diff_quantiles_abs"] = {q: float(np.quantile(np.abs(dS), q)) for q in (0.5, 0.9, 0.99, 0.999)}
        # every changed decision, explained
        keep_f, keep_q = Ff >= cut, S >= cut
        Xc = CT.input_codes(X, fm)
        tc = CT.threshold_codes(F, fm)
        flips = []
        for i in np.flatnonzero(keep_f != keep_q):
            fl = {"track": int(i), "float_margin": float(Ff[i]), "emulated": float(S[i]), "cut": cut,
                  "kept_float": bool(keep_f[i]), "label_clean": int(y[i]), "trees": []}
            for k in np.flatnonzero(nq[i] != nf[i]):
                dv = first_divergence(F, k, X[i].astype(np.float64), Xc[i], tc)
                node, f, thr, xv = dv
                lsb = 2.0 ** -int(fm.frac[f])
                fl["trees"].append({"tree": int(k), "input": names[f], "threshold": thr, "value": xv,
                                    "value_minus_threshold_in_lsb": (xv - thr) / lsb,
                                    "leaf_change": float(F.trees[k]["cond"][nq[i, k]] - F.trees[k]["cond"][nf[i, k]])})
            fl["cause"] = "input within one LSB of a threshold" if fl["trees"] else "score rounding (no leaf changed)"
            flips.append(fl)
        e["changed_decisions"] = flips
        res["windows"][wn] = e
        md += [f"## {wn} window ({len(y):,} test tracks)", "",
               f"- C++ vs Python integer model: largest difference {e['cpp_vs_python_integer_model']['max_abs_lsb']} LSB, "
               f"{e['cpp_vs_python_integer_model']['tracks_differing']} tracks differ.",
               f"- C++ vs float model: same decision at the 10 % working point for {c['same_decision'] * 100:.3f} % "
               f"({c['n_flipped']} of {c['n']} changed); largest score difference {c['max_abs_score_diff']:.4f} "
               f"(no leaf changed: {e['max_abs_score_diff_no_leaf_change']:.5f}; {e['tracks_with_a_changed_leaf']} tracks "
               f"with a changed leaf: up to {e['max_abs_score_diff_with_leaf_change']:.4f}); information change "
               f"{c['d_info_nats']:+.2e} nats; efficiency at 10 % {c['eff10_ref']:.4f} -> {c['eff10_ref'] + c['d_eff10']:.4f}; "
               f"AUC change {c['d_auc']:+.2e}.", ""]
        if flips:
            md += ["| track | float margin | emulated | cut | kept (float) | clean | cause: input, value − threshold in LSB |",
                   "|---|---|---|---|---|---|---|"]
            for fl in flips:
                why = "; ".join(f"{t['input']} {t['value_minus_threshold_in_lsb']:+.2f}" for t in fl["trees"]) or fl["cause"]
                md.append(f"| {fl['track']} | {fl['float_margin']:.5f} | {fl['emulated']:.5f} | {fl['cut']:.5f} | "
                          f"{'yes' if fl['kept_float'] else 'no'} | {fl['label_clean']} | {why} |")
            md.append("")
        print(wn, json.dumps({k: v for k, v in e.items() if k != "changed_decisions"}))
    json.dump(res, open(d / "agreement.json", "w"), indent=1)
    open(d / "agreement.md", "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
