"""Metrics of proof of concept (a) from BIG/preds/*.npz.

  python eval_track.py --tags fc_AAAA_f0_s0_dev refit_AAAA_f0_s0_dev ...      (development: validation rows)
  python eval_track.py --oof --variants floor refit fc fcref --scenarios AAAA AAAI IAAA   (final: out-of-fold test)

Residual = estimate - truth on matched tracks; core = half of the central 68 % interval; RMS within +-5 core; tail =
share beyond 5 core. Classification: AUC and efficiency at 10 % / 1 % false-positive rate. Errors: paired event
bootstrap (all models evaluated on the same rows and replicates).
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import sys

import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
from train_track import LAB, S_D0, S_Z0  # noqa: E402

PT_BINS = [(2, 3), (3, 5), (5, 10), (10, 1e9)]


def file_tables():
    """Concatenated per-track reference arrays in the order train_track.load uses: raw refit per scenario, global event id."""
    raw = {s: [] for s in C.SCENARIOS}
    ev, base = [], 0
    for sample, fnum in C.all_files():
        d = np.load(C.track_file(sample, fnum))
        for s in C.SCENARIOS:
            raw[s].append(d[f"ref_raw_{s}"])
        e = d["lab"][:, LAB["event_index"]].astype(np.int64)
        ev.append(e + base)
        base += int(e.max()) + 1
    return {s: np.concatenate(v) for s, v in raw.items()}, np.concatenate(ev)


def decode(out, lab):
    d0 = lab[:, LAB["ot_d0"]] + out[:, 0] * S_D0
    z0 = lab[:, LAB["ot_z0"]] + out[:, 1] * S_Z0
    sd0 = np.exp(np.clip(out[:, 2], -7, 5)) * S_D0
    sz0 = np.exp(np.clip(out[:, 3], -7, 5)) * S_Z0
    p = 1 / (1 + np.exp(-out[:, 5:10]))
    return {"d0": d0, "z0": z0, "sd0": sd0, "sz0": sz0, "p_hf": p[:, 0], "p_r01": p[:, 1], "p_r275": p[:, 2],
            "p_hard": p[:, 3], "p_gen": p[:, 4], "rho": np.tanh(out[:, 4]) * 0.98}


def res(r):
    r = r[np.isfinite(r)]
    c = C.core_width(r)
    return {"core_um": c * 1e4, "rms5_um": C.full_rms(r, 5 * c) * 1e4, "tail": float((np.abs(r) > 5 * c).mean()),
            "n": int(len(r))}


def eff_at(y, s, fprs=(0.1, 0.01)):
    if len(np.unique(y)) < 2:
        return {}
    fpr, tpr, _ = roc_curve(y, s)
    out = {"auc": float(roc_auc_score(y, s))}
    for f in fprs:
        out[f"eff_at_{f:g}"] = float(np.interp(f, fpr, tpr))
    return out


def metrics(P, lab, extra=None, lean=False):
    m = lab[:, LAB["matched"]] > 0
    t_d0, t_z0 = lab[:, LAB["tp_d0"]], lab[:, LAB["tp_z0"]]
    pt = lab[:, LAB["ot_pt"]]
    r = np.nan_to_num(lab[:, LAB["r_prod"]], nan=0)
    hf = lab[:, LAB["hf"]] > 0
    M = {"d0": res((P["d0"] - t_d0)[m]), "z0": res((P["z0"] - t_z0)[m])}
    if not lean:
        M["d0_by_pt"] = {f"{a}-{b:g}": res((P["d0"] - t_d0)[m & (pt >= a) & (pt < b)]) for a, b in PT_BINS}
    M["d0_hf"] = res((P["d0"] - t_d0)[m & hf])
    M["d0_prompt"] = res((P["d0"] - t_d0)[m & (r <= 0.1)])
    M["d0_displaced"] = res((P["d0"] - t_d0)[m & (r > 0.1)])
    M["z0_prompt"] = res((P["z0"] - t_z0)[m & (r <= 0.1)])
    hard = (lab[:, LAB["hard"]] > 0) & m
    if "sd0" in P:
        M["pull_d0"] = res(((P["d0"] - t_d0) / P["sd0"])[m])
        M["pull_z0"] = res(((P["z0"] - t_z0) / P["sz0"])[m])
        for k in ("pull_d0", "pull_z0"):
            M[k] = {"core": M[k]["core_um"] / 1e4, "rms5": M[k]["rms5_um"] / 1e4, "tail": M[k]["tail"]}
        M["hf_by_ip_significance"] = eff_at(hf[m], (np.abs(P["d0"]) / P["sd0"])[m])
        M["hf_in_hard_by_ip_significance"] = eff_at(hf[hard], (np.abs(P["d0"]) / P["sd0"])[hard])
    if "p_hf" in P:
        M["hf"] = eff_at(hf[m], P["p_hf"][m])
        M["hf_in_hard"] = eff_at(hf[hard], P["p_hf"][hard])
        M["r01_in_hard"] = eff_at((r > 0.1)[hard], P["p_r01"][hard])
        M["r01"] = eff_at((r > 0.1)[m], P["p_r01"][m])
        M["r275"] = eff_at((r > 2.75)[m], P["p_r275"][m])
        sel = m & (r > 0.1)
        M["r275_vs_0p1to2p75"] = eff_at((r > 2.75)[sel], P["p_r275"][sel])
        M["hard"] = eff_at((lab[:, LAB["hard"]] > 0)[m], P["p_hard"][m])
        M["genuine"] = eff_at(lab[:, LAB["genuine"]] > 0, P["p_gen"])
    return M


def boot_diff(fa, fb, ev, B=100, seed=0):
    """Paired event bootstrap of f(rows) for two models: returns (a, b, b - a, sd of b - a)."""
    rng = np.random.default_rng(seed)
    ue, inv = np.unique(ev, return_inverse=True)
    groups = np.split(np.argsort(inv, kind="stable"), np.cumsum(np.bincount(inv))[:-1])
    a0, b0 = fa(np.arange(len(ev))), fb(np.arange(len(ev)))
    ds = []
    for _ in range(B):
        pick = rng.integers(0, len(ue), len(ue))
        rows = np.concatenate([groups[i] for i in pick])
        ds.append(fb(rows) - fa(rows))
    return a0, b0, b0 - a0, float(np.std(ds))


def ot_raw(rows, lab, trk_logcov):
    return {"d0": lab[:, LAB["ot_d0"]], "z0": lab[:, LAB["ot_z0"]], "sd0": np.exp(0.5 * trk_logcov[rows, 1]),
            "sz0": np.exp(0.5 * trk_logcov[rows, 0])}


def trk_logcov_table():
    from build_tracks import F_TRK
    i_z0, i_d0 = F_TRK.index("log_cov_z0"), F_TRK.index("log_cov_d0")
    out = []
    for sample, fnum in C.all_files():
        d = np.load(C.track_file(sample, fnum))
        out.append(d["trk_X"][:, [i_z0, i_d0]])
    return np.concatenate(out)


def load_pred(tag):
    d = np.load(os.path.join(C.BIG, "preds", tag + ".npz"))
    return d["rows"], d["out"], d["lab"], (d["assign"] if "assign" in d.files else None)


def short(M):
    g = lambda k, kk="core_um": M.get(k, {}).get(kk, np.nan)  # noqa: E731
    s = (f"d0 core {g('d0'):6.1f} prompt {g('d0_prompt'):6.1f} displ {g('d0_displaced'):6.1f} HF {g('d0_hf'):6.1f} | "
         f"z0 core {g('z0'):6.1f} prompt {g('z0_prompt'):6.1f}")
    if "pull_d0" in M:
        s += (f" | pull d0 {M['pull_d0']['core']:.2f} z0 {M['pull_z0']['core']:.2f} | IP-sig HF-in-hard AUC "
              f"{M['hf_in_hard_by_ip_significance'].get('auc', np.nan):.3f}")
    if "hf" in M:
        s += (f" | HF-in-hard AUC {M['hf_in_hard']['auc']:.3f} eff10 {M['hf_in_hard']['eff_at_0.1']:.3f} | r>0.1-in-hard AUC {M['r01_in_hard']['auc']:.3f} | "
              f"r>2.75 vs 0.1-2.75 eff10 {M['r275_vs_0p1to2p75']['eff_at_0.1']:.3f} | hard AUC {M['hard']['auc']:.3f} | "
              f"genuine AUC {M['genuine']['auc']:.3f}")
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tags", nargs="*", default=[])
    ap.add_argument("--scenario", default="AAAA")
    args = ap.parse_args()
    raw, ev = file_tables()
    lc = trk_logcov_table()
    rows0 = None
    for tag in args.tags:
        rows, out, lab, assign = load_pred(tag)
        if rows0 is None:
            rows0 = rows
            print(f"{'OT only (raw)':>28s}: " + short(metrics(ot_raw(rows, lab, lc), lab)))
            for s in C.SCENARIOS:
                rr = raw[s][rows]
                P = {"d0": rr[:, 0], "z0": rr[:, 1], "sd0": rr[:, 2], "sz0": rr[:, 3]}
                print(f"{'refit ' + s + ' (raw)':>28s}: " + short(metrics(P, lab)))
        assert np.array_equal(rows, rows0), "models evaluated on different rows"
        M = metrics(decode(out, lab), lab)
        print(f"{tag:>28s}: " + short(M))
        if assign is not None:
            has = assign[:, 3] > 0
            print(f"{'':>28s}  top-scored window cluster is the own cluster: {assign[has, 1].mean():.3f} "
                  f"(tracks with an own cluster in a window: {has.mean():.3f})")


if __name__ == "__main__":
    main()
