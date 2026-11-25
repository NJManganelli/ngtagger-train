"""Figures of the proofs of concept (PNG + SVG in the document's figures/)."""
from __future__ import annotations

import json
import os
import sys

import numpy as np
from sklearn.metrics import roc_curve

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import eval_oof as O  # noqa: E402
import eval_track as E  # noqa: E402
import plotstyle as PS  # noqa: E402
from train_track import LAB  # noqa: E402


def track_figures(scen="AAAA"):
    import matplotlib.pyplot as plt
    raw, ev = E.file_tables()
    lc = E.trk_logcov_table()
    P = {}
    base = None
    for v in ("floor", "refit", "fc"):
        o = O.oof(v, "AAAA" if v == "floor" else scen)
        if o is None:
            return
        rows, out, lab = o
        base = (rows, lab)
        P[v] = E.decode(out, lab)
    rows, lab = base
    rr = raw[scen][rows]
    P["refitraw"] = {"d0": rr[:, 0], "sd0": rr[:, 2]}
    P["ot"] = E.ot_raw(rows, lab, lc)
    m = lab[:, LAB["matched"]] > 0
    hard = m & (lab[:, LAB["hard"]] > 0)
    hf = lab[:, LAB["hf"]] > 0
    r = np.nan_to_num(lab[:, LAB["r_prod"]], nan=0)
    # 1. d0 residual of b/c-hadron daughters
    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    bins = np.linspace(-0.12, 0.12, 97)
    sel = m & hf
    for name, col, lab_ in (("ot", PS.GREY, "OT only, as stored"), ("refitraw", PS.C1, f"refit {scen}, as stored"),
                            ("fc", PS.C2, f"fit-free network, {scen} window clusters")):
        ax.hist((P[name]["d0"] - lab[:, LAB["tp_d0"]])[sel], bins=bins, histtype="step", lw=2, color=col, label=lab_)
    ax.set_yscale("log")
    ax.set_xlabel("d0 estimate − d0 truth [cm]")
    ax.set_ylabel("tracks")
    ax.set_title(f"Transverse impact parameter of b/c-hadron daughters (out of fold, {sel.sum():,} tracks)", loc="left")
    ax.legend(frameon=False, loc="upper right")
    PS.finish(fig, ax, f"poc_track_d0_hf_{scen}")
    # 2. ROC: heavy flavour among hard-interaction tracks
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    y = hf[hard]
    curves = [("refitraw", "ip", PS.C1, f"refit {scen} |d0|/σ(d0), as stored"),
              ("refit", "p", PS.C3, "network: OT + vertex + refit outputs"),
              ("fc", "p", PS.C2, "network: OT + vertex + window clusters"),
              ("floor", "p", PS.GREY, "network: OT + vertex")]
    for name, kind, col, lab_ in curves:
        s = (np.abs(P[name]["d0"]) / P[name]["sd0"]) if kind == "ip" else P[name]["p_hf"]
        fpr, tpr, _ = roc_curve(y, s[hard])
        ax.plot(tpr, fpr, color=col, lw=2, label=lab_)
    ax.set_yscale("log")
    ax.set_ylim(1e-3, 1)
    ax.set_xlabel("b/c-hadron daughters kept")
    ax.set_ylabel("other hard-interaction tracks kept")
    ax.set_title(f"Heavy-flavour daughters among hard-interaction tracks ({scen}, out of fold)", loc="left")
    ax.legend(frameon=False, loc="lower right")
    PS.finish(fig, ax, f"poc_track_hf_roc_{scen}")


def jet_figure():
    import matplotlib.pyplot as plt
    J = json.load(open(os.path.join(C.OUT, "poc_jets.json")))
    order = [("IIII__none", "IIII candidates"), ("IIII__floor_AAAA", "IIII candidates + OT/vertex network"),
             ("IIII__fc_IAAA", "IIII candidates + fit-free tracks, IAAA clusters"),
             ("IIII__fc_AAAI", "IIII candidates + fit-free tracks, AAAI clusters"),
             ("IIII__fc_AAAA", "IIII candidates + fit-free tracks, AAAA clusters"),
             ("IIII__fcnoang_AAAA", "IIII candidates + fit-free tracks, AAAA, angles off"),
             ("IIII__refit_IAAA", "IIII candidates + refit network, IAAA"),
             ("IIII__refit_AAAI", "IIII candidates + refit network, AAAI"),
             ("IIII__refit_AAAA", "IIII candidates + refit network, AAAA"),
             ("IAAA__none", "IAAA refit-chain candidates"), ("AAAI__none", "AAAI refit-chain candidates"),
             ("AAAA__none", "AAAA refit-chain candidates"),
             ("IAAA__refit_IAAA", "IAAA refit-chain candidates + refit network"),
             ("AAAI__refit_AAAI", "AAAI refit-chain candidates + refit network"),
             ("AAAA__refit_AAAA", "AAAA refit-chain candidates + refit network"),
             ("AAAA__fcref_AAAA", "AAAA refit-chain cand. + refit+cluster network")]
    order = [(k, n) for k, n in order if k in J]
    fig, ax = plt.subplots(figsize=(9.0, 0.42 * len(order) + 1.4))
    y = np.arange(len(order))[::-1]
    for yi, (k, n) in zip(y, order):
        col = (PS.C3 if "__fcref" in k else PS.C2 if "__fc" in k
               else PS.C1 if ("refit" in k or k.startswith(("AAAA", "AAAI", "IAAA"))) else PS.GREY)
        ax.errorbar(J[k]["eff10"], yi, xerr=J[k]["sd"], fmt="o", color=col, ms=7, capsize=3, lw=2)
        ax.text(J[k]["eff10"] + J[k]["sd"] + 0.01, yi, f"{J[k]['eff10']:.2f}", va="center", fontsize=9, color=PS.INK2)
    ax.set_yticks(y, [n for _, n in order])
    ax.set_xlabel("b efficiency at 10 % light-quark fake rate")
    ax.set_xlim(0.2, 0.95)
    ax.set_title("Jet b tag on the study tier (out of fold): same events and network", loc="right")
    PS.finish(fig, ax, "poc_jets_beff")


if __name__ == "__main__":
    PS.setup()
    for s in C.SCENARIOS:
        track_figures(s)
    if os.path.exists(os.path.join(C.OUT, "poc_jets.json")):
        jet_figure()
