"""Final metrics of proof of concept (a): out-of-fold test predictions, all variants, three detector scenarios.

  python eval_oof.py   ->  out/poc_track.json, out/poc_track_tables.md, figures

Rows = every OT track of the 1,150 events (each predicted by the model whose training excluded its fold).
Also reported: fold 0 alone (its test events were never looked at during development; folds 1-3 contain the
development validation events). Errors: paired event bootstrap (100 replicates), same rows and replicates for every model.
"""
from __future__ import annotations

import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import eval_track as E  # noqa: E402
from train_track import LAB  # noqa: E402

VARIANTS = ["floor", "refit", "fc", "fcref", "fcnoang"]
NAMES = {"ot": "OT only, as stored", "refitraw": "refit, as stored", "floor": "network: OT + vertex",
         "refit": "network: OT + vertex + refit outputs", "fc": "network: OT + vertex + window clusters (no fit)",
         "fcref": "network: all of the above", "fcnoang": "network: window clusters, angles switched off"}


def oof(variant, scen):
    rows, outs, labs = [], [], []
    for f in range(4):
        fs = sorted(x for x in glob.glob(os.path.join(C.BIG, "preds", f"{variant}_{scen}_f{f}_s*.npz"))
                    if not x.endswith("_dev.npz"))
        if not fs:
            return None
        ps = [np.load(x) for x in fs]
        for p in ps[1:]:
            assert np.array_equal(p["rows"], ps[0]["rows"])
        rows.append(ps[0]["rows"])
        outs.append(np.mean([p["out"] for p in ps], axis=0))
        labs.append(ps[0]["lab"])
    r = np.concatenate(rows)
    o = np.argsort(r)
    return r[o], np.concatenate(outs)[o], np.concatenate(labs)[o]


KEYS = [("d0_displaced", "core_um"), ("d0_hf", "core_um"), ("d0_prompt", "core_um"), ("z0_prompt", "core_um"),
        ("hf_in_hard", "auc"), ("hf_in_hard", "eff_at_0.1"), ("hf_in_hard_by_ip_significance", "auc"),
        ("r01_in_hard", "auc"), ("r275_vs_0p1to2p75", "eff_at_0.1"), ("hard", "auc"), ("genuine", "auc")]


NBOOT = 50


def lean(P, lab, ix, sel):
    """The KEYS metrics only, on rows ix of the selection (fast enough for the bootstrap)."""
    Ps = {k: v[sel][ix] for k, v in P.items()}
    M = E.metrics(Ps, lab[ix], lean=True)
    return {k: get(M, k) for k in KEYS}


def get(M, k):
    a, b = k
    return M.get(a, {}).get(b, np.nan)


def main():
    raw, ev = E.file_tables()
    lc = E.trk_logcov_table()
    R = {}
    for scen in C.SCENARIOS:
        preds = {}
        base = None
        for v in VARIANTS:
            vv = oof(v, "AAAA" if v == "floor" else scen)
            if vv is None:
                continue
            rows, out, lab = vv
            if base is None:
                base = (rows, lab)
            assert np.array_equal(rows, base[0])
            preds[v] = E.decode(out, lab)
        if base is None:
            continue
        rows, lab = base
        rr = raw[scen][rows]
        preds = {"ot": E.ot_raw(rows, lab, lc), "refitraw": {"d0": rr[:, 0], "z0": rr[:, 1], "sd0": rr[:, 2],
                                                            "sz0": rr[:, 3]}, **preds}
        evr = ev[rows]
        R[scen] = {"all": {}, "fold0": {}}
        # fold of each row (rows index the concatenated track arrays in common.all_files() order)
        file_fold = []
        for sample, fnum in C.all_files():
            d = np.load(C.track_file(sample, fnum))
            file_fold += [C.fold_of(sample, fnum)] * len(d["lab"])
        fold_of_row = np.array(file_fold)[rows]
        for part, sel in (("all", np.ones(len(rows), bool)), ("fold0", fold_of_row == 0)):
            for name, P in preds.items():
                Ps = {k: v[sel] for k, v in P.items()}
                R[scen][part][name] = E.metrics(Ps, lab[sel])
            # paired bootstrap: every model's metrics on the same event replicates; differences against the refit as
            # stored and against the refit network (only the keys both define)
            B = {}
            if part == "all":
                lsel, esel = lab[sel], evr[sel]
                ue, inv = np.unique(esel, return_inverse=True)
                groups = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
                rng = np.random.default_rng(0)
                reps = []
                for _ in range(NBOOT):
                    ix = np.concatenate([groups[i] for i in rng.integers(0, len(ue), len(ue))])
                    reps.append({nm: lean(P, lsel, ix, sel) for nm, P in preds.items()})
                for name in preds:
                    if name in ("ot", "refitraw"):
                        continue
                    for ref in ("refitraw", "refit"):
                        if ref == name or ref not in preds:
                            continue
                        for k in KEYS:
                            a0, b0 = get(R[scen][part][ref], k), get(R[scen][part][name], k)
                            if not (np.isfinite(a0) and np.isfinite(b0)):
                                continue
                            d = [r[name].get(k, np.nan) - r[ref].get(k, np.nan) for r in reps]
                            B[f"{name} - {ref} : {k[0]} {k[1]}"] = [a0, b0, b0 - a0, float(np.nanstd(d))]
            R[scen][part]["bootstrap"] = B
        print(scen, "done")
    json.dump(R, open(os.path.join(C.OUT, "poc_track.json"), "w"), indent=1, default=float)
    tables(R)


def fmt(x, k):
    if not np.isfinite(x):
        return "–"
    return f"{x:.0f}" if k[1] == "core_um" else f"{x:.3f}"


def tables(R):
    L = []
    hdr = ["d0 core, displaced (µm)", "d0 core, b/c daughters (µm)", "d0 core, prompt (µm)", "z0 core, prompt (µm)",
           "heavy flavour among hard-interaction tracks: AUC", "… efficiency at 10 %", "… by |d0|/σ(d0): AUC",
           "produced beyond 0.1 cm, hard-interaction tracks: AUC", "beyond IL1 vs 0.1 cm–IL1: efficiency at 10 %",
           "hard interaction vs pileup: AUC", "genuine: AUC"]
    for scen, RR in R.items():
        for part in ("all", "fold0"):
            M = RR[part]
            L.append(f"\n#### {scen}, {'all 1,150 events (out of fold)' if part == 'all' else 'fold 0 only (never seen in development)'}\n")
            L.append("| quantity | " + " | ".join(NAMES[n] for n in M if n != "bootstrap") + " |")
            L.append("|---" * (1 + len([n for n in M if n != "bootstrap"])) + "|")
            for k, h in zip(KEYS, hdr):
                L.append(f"| {h} | " + " | ".join(fmt(get(M[n], k), k) for n in M if n != "bootstrap") + " |")
            Bt = M["bootstrap"]
            L.append("\nPaired differences (model minus reference; ± bootstrap sd):\n")
            for key, (a, b, d, sd) in Bt.items():
                if key.startswith(("fc - refit", "fcref - refit", "floor - refitraw", "fcnoang - refit")):
                    L.append(f"- {key}: {d:+.3g} ± {sd:.2g}")
    open(os.path.join(C.OUT, "poc_track_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
