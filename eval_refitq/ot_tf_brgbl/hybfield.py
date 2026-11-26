"""Phase 3 (coordinator, 01:56): the reference line of the emulated 4-parameter hybrid with the same field correction
as M3 (deviation 23), fitted on validation TTbar 8 and applied to every file; labelled "reference, not production".
Per |eta| bin of 0.1: 1/R <- 1/R / (1 + b), phi0 <- phi0 - a * 1/R, (b, a) by fittables.fit_field on the hybrid's
tracks matched to prompt particles of TTbar 8 (one track per particle: most stubs).
  python -B hybfield.py [ls|median]   -> out/hyb4f_<s>_fNN.npz (ls: the first version, deviation 23's estimators) or
      out/hyb4m_<s>_fNN.npz (median: deviation 28's, the ones this chain's kept correction uses) for validation TTbar 8,
      test TTbar 9, 10, H->tautau 1-5; out/<name>_fit.json (the table)"""
from __future__ import annotations

import json
import os

import numpy as np

import sys

import otcommon as C
import geom as G
import fittables as FT


def truth_of(s, f):
    d = np.load(os.path.join(C.OUT, f"final_p2c_cap8_n50_{s}_f{f:02d}.npz"), allow_pickle=True)
    return {k: d[k] for k in ("p_key", "p_pt", "p_eta", "p_phi0", "p_charge", "p_prompt")}


def matched(h, P):
    key = (h["ev"].astype(np.int64) << 32) | h["tp"].astype(np.int64)
    ok = np.flatnonzero(h["tp"] >= 0)
    o = np.lexsort((-h["nstub"][ok], key[ok]))
    ok = ok[o]
    first = np.r_[True, key[ok][1:] != key[ok][:-1]]
    ok = ok[first]
    po = np.argsort(P["p_key"])
    j = po[np.minimum(np.searchsorted(P["p_key"][po], key[ok]), len(po) - 1)]
    hit = (P["p_key"][j] == key[ok]) & P["p_prompt"][j]
    return ok[hit], j[hit]


h = dict(np.load(os.path.join(C.OUT, "hyb4_ttbar_f08.npz")))
P = truth_of("ttbar", 8)
ti, pj = matched(h, P)
par = h["par"][ti].astype(float)
sg = float(np.sign(np.median(par[:, 0] * P["p_charge"][pj])))
tru0 = sg * P["p_charge"][pj] * G.C_B / P["p_pt"][pj]
cal = {"seed": np.zeros(len(ti), np.int64), "eta": np.arcsinh(par[:, 2]), "tru0": tru0, "est0": par[:, 0] * sg,
       "tru1": P["p_phi0"][pj], "est1": par[:, 1]}
METHOD = sys.argv[1] if len(sys.argv) > 1 else "ls"
NAME = {"ls": "hyb4f", "median": "hyb4m"}[METHOD]
fc, fn = FT.fit_field(cal, METHOD)
fc[1:] = fc[0]                                    # one table (no seed types): every index the same
json.dump({"b": fc[0, :, 0].tolist(), "a_cm": fc[0, :, 1].tolist(), "tracks": fn[0].tolist(), "fit_on": "ttbar 8",
           "sign": sg, "method": METHOD}, open(os.path.join(C.OUT, f"{NAME}_fit.json"), "w"), indent=1)
print("hybrid field correction b [%] by |eta| bin:", np.round(fc[0, :, 0] * 100, 2))
print("a [cm]:", np.round(fc[0, :, 1], 3))
for s, f in C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"]:
    d = dict(np.load(os.path.join(C.OUT, f"hyb4_{s}_f{f:02d}.npz")))
    p = d["par"].astype(float).copy()
    p[:, 0] *= sg                                  # into the truth's sign convention, corrected, and back
    p = FT.field_correct(p, np.zeros(len(p), np.int64), fc)
    p[:, 0] *= sg
    d["par"] = p.astype(d["par"].dtype)
    np.savez_compressed(os.path.join(C.OUT, f"{NAME}_{s}_f{f:02d}.npz"), **d)
print("wrote", NAME, "for", C.ROLES["val"] + C.ROLES["test"] + C.ROLES["test_htt"])
