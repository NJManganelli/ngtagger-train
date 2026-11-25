"""Distillation results: the hardware-sized per-track models against the fit-free network (the teacher), the refit
network and the refit as stored, on the same out-of-fold rows; all folds and fold 0 alone; paired event bootstrap.

  python eval_distill.py   -> out/distill.json, out/distill_tables.md
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import eval_oof as O  # noqa: E402
import eval_track as E  # noqa: E402

KEYS = [("d0_hf", "core_um"), ("d0_displaced", "core_um"), ("z0_prompt", "core_um"), ("hf_in_hard", "eff_at_0.1"),
        ("hf_in_hard", "auc"), ("r275_vs_0p1to2p75", "eff_at_0.1"), ("hard", "auc"), ("genuine", "auc")]
HDR = ["d0 core, b/c daughters (µm)", "d0 core, displaced (µm)", "z0 core, prompt (µm)",
       "heavy flavour in hard: efficiency at 10 %", "… AUC", "beyond IL1 vs 0.1 cm–IL1: efficiency at 10 %",
       "hard interaction vs pileup: AUC", "genuine: AUC"]
NBOOT = 50


def mac_of(tag, scen):
    f = os.path.join(C.BIG, "preds", f"{tag.rstrip('3')}_{scen}.json")
    if os.path.exists(f):
        return json.load(open(f))["mac_per_track"]
    return None


def main():
    raw, ev = E.file_tables()
    lc = E.trk_logcov_table()
    file_fold = []
    for sample, fnum in C.all_files():
        n = len(np.load(C.track_file(sample, fnum))["lab"])
        file_fold += [C.fold_of(sample, fnum)] * n
    file_fold = np.array(file_fold)
    R, L = {}, []
    for scen in C.SCENARIOS:
        small = sorted({os.path.basename(f).split(f"_{scen}_")[0]
                        for f in glob.glob(os.path.join(C.BIG, "preds", f"small*_{scen}_f0_s0.npz"))})
        names = ["refit", "fc"] + small
        preds, base = {}, None
        for v in names:
            o = O.oof(v, scen)
            if o is None:
                continue
            rows, out, lab = o
            if base is None:
                base = (rows, lab)
            assert np.array_equal(rows, base[0]), v
            preds[v] = E.decode(out, lab)
        if base is None or not small:
            continue
        rows, lab = base
        rr = raw[scen][rows]
        preds = {"refitraw": {"d0": rr[:, 0], "z0": rr[:, 1], "sd0": rr[:, 2], "sz0": rr[:, 3]}, **preds}
        evr, fr = ev[rows], file_fold[rows]
        R[scen] = {}
        for part, sel in (("all", np.ones(len(rows), bool)), ("fold0", fr == 0)):
            M = {n: {k: O.get(E.metrics({kk: vv[sel] for kk, vv in P.items()}, lab[sel], lean=True), k) for k in KEYS}
                 for n, P in preds.items()}
            B = {}
            if part == "all":
                ue, inv = np.unique(evr, return_inverse=True)
                groups = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
                rng = np.random.default_rng(0)
                reps = []
                for _ in range(NBOOT):
                    ix = np.concatenate([groups[i] for i in rng.integers(0, len(ue), len(ue))])
                    reps.append({n: O.lean(P, lab, ix, sel) for n, P in preds.items() if n not in ("refitraw",)})
                for n in small:
                    for ref in ("fc", "refit"):
                        for k in KEYS:
                            d = [r[n][k] - r[ref][k] for r in reps]
                            B[f"{n} - {ref} : {k[0]} {k[1]}"] = [M[n][k] - M[ref][k], float(np.nanstd(d))]
            R[scen][part] = {"metrics": M, "bootstrap": B, "mac": {n: mac_of(n, scen) for n in small}}
        names_all = list(preds)
        for part in ("all", "fold0"):
            M = R[scen][part]["metrics"]
            L.append(f"\n#### {scen}, {'all 1,150 events (out of fold)' if part == 'all' else 'fold 0 only'}\n")
            lab_ = {"refitraw": "refit, as stored", "refit": "refit network", "fc": "fit-free network (teacher)"}
            hdr = [lab_.get(n, n.replace("small", "distilled ") + (" (best 3)" if n.endswith("3") else " (best 1)"))
                   for n in names_all]
            L.append("| quantity | " + " | ".join(hdr) + " |")
            L.append("|---" * (len(hdr) + 1) + "|")
            macs = R[scen][part]["mac"]
            L.append("| multiply-accumulates per track | Kalman refit, ~1e4 (estimated) | Kalman + 5e4 (network) | "
                     "1.1 M | " + " | ".join(f"{macs[n]:,}" + (" × 3" if n.endswith("3") else "") if macs.get(n)
                                             else "–" for n in names_all[3:]) + " |")
            for k, h in zip(KEYS, HDR):
                L.append(f"| {h} | " + " | ".join(O.fmt(M[n][k], k) for n in names_all) + " |")
        L.append("\nPaired differences, all folds (distilled minus reference; ± bootstrap sd):\n")
        for key, (d, sd) in R[scen]["all"]["bootstrap"].items():
            if any(x in key for x in ("hf_in_hard eff", "d0_hf", "z0_prompt")):
                L.append(f"- {key}: {d:+.3g} ± {sd:.2g}")
        print(scen, "done", small)
    def keys_to_str(o):
        if isinstance(o, dict):
            return {(" ".join(k) if isinstance(k, tuple) else k): keys_to_str(v) for k, v in o.items()}
        return o
    json.dump(keys_to_str(R), open(os.path.join(C.OUT, "distill.json"), "w"), indent=1, default=float)
    open(os.path.join(C.OUT, "distill_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
