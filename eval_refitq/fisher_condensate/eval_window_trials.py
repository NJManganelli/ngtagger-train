"""fisherTracks retraining, old against new at equal trial count. Same tracks as eval_window.py: every OT track inside the
z0 window (twice the GTT association cuts around the OT-only vertex), out of fold, AAAA.

  FC_TRACKS=tracks_otv python eval_window_trials.py  ->  out/fishertracks_retrain_trials.json, _trials_tables.md

Per network fed OT track + vertex (+ refit outputs / + clusters, 1.1M):
  old              vertex from the AAAA files, trained on all tracks, 1 trial per fold
  new, best of 3   OT-only vertex, trained inside the window, best validation loss of 3 trials per fold (select_best.py)
  new, trial 1     the first of those 3 trials per fold (seed 0): equal trial count with the old network
  new, mean of 3   each metric computed per trial and averaged over the 3 trials
Reduced networks (25k / 56k / 116k): old and new both keep the best of 3 trials per fold (train_small.py).
References on the same tracks: OT track as stored, seedlessRefit as stored (AAAA).
Errors: paired event bootstrap (50 replicates): sd of (new - old) and of (new - seedlessRefit as stored).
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
from eval_oof import KEYS, get, oof  # noqa: E402
from train_track import LAB  # noqa: E402

FULL = [("fed OT track + vertex only", "floor", "floorW"),
        ("fed OT track + vertex + refit outputs", "refit", "refitW"),
        ("fed OT track + vertex + clusters, 1.1M", "fc", "fcW")]
REDUCED = [("fed OT track + vertex + clusters, 116k", "smallBm", "smallBmW"),
           ("fed OT track + vertex + clusters, 56k", "smallCe", "smallCeW"),
           ("fed OT track + vertex + clusters, 25k", "smallC", "smallCW")]
NBOOT = int(os.environ.get("FC_NBOOT", "50"))
SUFFIX = "" if NBOOT >= 50 else "_dry"     # dry runs (fewer replicates) write separate files
REF = "seedlessRefit, as stored"


def oof_seed(tag, seed):
    """Out-of-fold predictions of one trial (seed) per fold, sorted by row."""
    rows, outs = [], []
    for f in range(4):
        x = os.path.join(C.BIG, "preds", f"{tag}_AAAA_f{f}_s{seed}.npz")
        if not os.path.exists(x):
            return None
        p = np.load(x)
        rows.append(p["rows"])
        outs.append(p["out"])
    r = np.concatenate(rows)
    o = np.argsort(r)
    return r[o], np.concatenate(outs)[o]


def main():
    assert C.TRACKS_SUBDIR == "tracks_otv", "run with FC_TRACKS=tracks_otv"
    raw, ev = E.file_tables()
    lc = E.trk_logcov_table()
    labs = np.concatenate([np.load(C.track_file(s, f))["lab"] for s, f in C.all_files()])
    inw = np.abs(labs[:, LAB["ot_z0"]] - labs[:, LAB["pv_z"]]) < C.window_cut(labs[:, LAB["ot_eta"]], "gtt2")
    rows = np.where(inw)[0]
    lab = labs[rows]

    def on_rows(r, out, what):
        pos = np.searchsorted(r, rows)
        assert np.array_equal(r[np.clip(pos, 0, len(r) - 1)], rows), f"{what}: in-window tracks missing"
        return E.decode(out[pos], lab)

    P = {"OT track, as stored": E.ot_raw(rows, lab, lc),
         REF: dict(zip(("d0", "z0", "sd0", "sz0"), raw["AAAA"][rows][:, :4].T))}
    groups_of = {}          # network -> list of model keys shown for it
    trial_keys = {}         # network -> keys of the 3 new trials (for the mean over trials)
    for name, old, new in FULL:
        o, b = oof(old, "AAAA"), oof(f"{new}best", "AAAA")
        if o is None or b is None:
            print("skip", name)
            continue
        P[f"{name} | old (1 trial)"] = on_rows(o[0], o[1], old)
        P[f"{name} | new, best of 3"] = on_rows(b[0], b[1], new + "best")
        tk = []
        for s in range(3):
            t = oof_seed(new, s)
            if t is not None:
                P[f"{name} | new, trial {s + 1}"] = on_rows(t[0], t[1], f"{new} s{s}")
                tk.append(f"{name} | new, trial {s + 1}")
        trial_keys[name] = tk
        groups_of[name] = [f"{name} | old (1 trial)", f"{name} | new, best of 3", f"{name} | new, trial 1"]
    for name, old, new in REDUCED:
        o, n = oof(old, "AAAA"), oof(new, "AAAA")
        if o is None or n is None:
            print("skip", name)
            continue
        P[f"{name} | old (best of 3)"] = on_rows(o[0], o[1], old)
        P[f"{name} | new, best of 3"] = on_rows(n[0], n[1], new)
        groups_of[name] = [f"{name} | old (best of 3)", f"{name} | new, best of 3"]
    M = {k: E.metrics(v, lab) for k, v in P.items()}
    for name, tk in trial_keys.items():
        if len(tk) == 3:
            M[f"{name} | new, mean of 3 trials"] = {a: {b: float(np.nanmean([get(M[k], (a, b)) for k in tk]))
                                                       for b in ("core_um", "auc", "eff_at_0.1")}
                                                   for a in {k[0] for k in KEYS}}
            M[f"{name} | new, spread of 3 trials (max - min)"] = {
                a: {b: float(np.nanmax([get(M[k], (a, b)) for k in tk]) - np.nanmin([get(M[k], (a, b)) for k in tk]))
                    for b in ("core_um", "auc", "eff_at_0.1")} for a in {k[0] for k in KEYS}}
    # paired bootstrap
    boot = [REF] + [k for g in groups_of.values() for k in g]
    evr = ev[rows]
    ue, inv = np.unique(evr, return_inverse=True)
    grp = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
    rng = np.random.default_rng(0)
    reps = []
    for _ in range(NBOOT):
        ix = np.concatenate([grp[i] for i in rng.integers(0, len(ue), len(ue))])
        reps.append({k: {kk: get(E.metrics({a: b[ix] for a, b in P[k].items()}, lab[ix], lean=True), kk) for kk in KEYS}
                     for k in boot})
    D = {}
    for name, g in groups_of.items():
        oldk = g[0]
        for newk in g[1:]:
            for kk in KEYS:
                d = [r[newk][kk] - r[oldk][kk] for r in reps]
                D[f"{newk} - {oldk} | {kk[0]} {kk[1]}"] = [get(M[newk], kk) - get(M[oldk], kk), float(np.nanstd(d))]
                if np.isfinite(get(M[REF], kk)):
                    d = [r[newk][kk] - r[REF][kk] for r in reps]
                    D[f"{newk} - {REF} | {kk[0]} {kk[1]}"] = [get(M[newk], kk) - get(M[REF], kk), float(np.nanstd(d))]
    R = {"tracks": int(len(rows)), "events": int(len(ue)), "metrics": M, "differences": D}
    json.dump(R, open(os.path.join(C.OUT, f"fishertracks_retrain_trials{SUFFIX}.json"), "w"), indent=1, default=float)

    def f(x, kk):
        return "–" if not np.isfinite(x) else (f"{x:.0f}" if kk[1] == "core_um" else f"{x:.3f}")
    res_keys, cls_keys = KEYS[:4] + [KEYS[6]], [KEYS[4], KEYS[5], KEYS[7], KEYS[8], KEYS[9], KEYS[10]]
    hdr = {KEYS[0]: "d0 core, displaced (µm)", KEYS[1]: "d0 core, b/c daughters (µm)", KEYS[2]: "d0 core, prompt (µm)",
           KEYS[3]: "z0 core, prompt (µm)", KEYS[6]: "heavy flavour among hard-interaction tracks, by |d0|/σ(d0): AUC",
           KEYS[4]: "heavy flavour among hard-interaction tracks: AUC", KEYS[5]: "… efficiency at 10 %",
           KEYS[7]: "produced beyond 0.1 cm, hard-interaction tracks: AUC",
           KEYS[8]: "beyond IL1 vs 0.1 cm–IL1: efficiency at 10 %", KEYS[9]: "hard interaction vs pileup: AUC",
           KEYS[10]: "genuine: AUC"}
    order = ["OT track, as stored", REF]
    for name in groups_of:
        order += groups_of[name] + [k for k in M if k.startswith(name + " | new, trial ") and k not in groups_of[name]]
        order += [k for k in (f"{name} | new, mean of 3 trials", f"{name} | new, spread of 3 trials (max - min)") if k in M]
    L = [f"{len(rows):,} OT tracks inside the window (twice the GTT association cuts, OT-only vertex), {len(ue)} events, "
         "out of fold, AAAA.\n"]
    for keys in (res_keys, cls_keys):
        L.append("| network | " + " | ".join(hdr[k] for k in keys) + " |")
        L.append("|---" * (1 + len(keys)) + "|")
        for k in order:
            L.append(f"| {k} | " + " | ".join(f(get(M[k], kk), kk) for kk in keys) + " |")
        L.append("")
    L.append("Paired differences (± bootstrap sd of the difference):\n")
    for k, (d, sd) in D.items():
        L.append(f"- {k}: {d:+.3g} ± {sd:.2g}")
    open(os.path.join(C.OUT, f"fishertracks_retrain_trials{SUFFIX}_tables.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
