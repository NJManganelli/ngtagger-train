"""The tree study's downstream chain, imported unchanged: fixed broken-line coefficient tables with the ladder bit and
model-computed sets (fu3.FullTable), score threshold 0.1 (partb.THR), top choice per surface, inner 2 x 2, inner 3 x 3
with "empty" at the frozen price of 100 (fu3.all_options / fu3.choose), the regression-fitted fit (fitc.LinFit) as a
comparison line, and the paired event bootstrap (fitc.evaluate, 200 replicas, seed 7).

Tables are built exactly as fu3.main builds them: from the training tracks of TTbar 1, 2, 3, 5, 7 and H->tautau 1-5
(the tree study's coefficient files), and pickled once to OUT/models/chain_tables.pkl.
"""
from __future__ import annotations

import os
import pickle

import numpy as np

import snr
from snr import drb
import fitc  # noqa: E402
import fu2  # noqa: E402
from fu2b import PT4, rates as choice_rates  # noqa: E402
from fu2c import SPLIT_R, with_code  # noqa: E402
from fu3 import DI, HF, PR, FullTable, all_options, choose  # noqa: E402

TABLES = snr.cpath("models", "chain_tables.pkl")
LINES = (("top choice", 1, 0.0), ("inner 2 x 2", 2, 0.0), ("inner 3 x 3, price 100", 3, 100.0))


def build_tables():
    for s, f in drb.SPLIT["train"] + drb.SPLIT["train_htt"]:
        snr.check_file(s, f)
    tr = fu2.load(drb.SPLIT["train"] + drb.SPLIT["train_htt"])
    F = fitc.LinFit().fit(tr)
    AB = fu2.fit_prior(tr)
    M = fu2.Model(fu2.Material(), AB, fu2.fit_calib(tr, AB)).fit_noise(tr)
    mt = tr["truth"][:, 0] > 0
    Rt = tr["truth|R"][mt][:, :4]
    rmed = np.array([[np.nanmedian(Rt[:, s][Rt[:, s] <= SPLIT_R[s]]), np.nanmedian(Rt[:, s][Rt[:, s] > SPLIT_R[s]])]
                     for s in range(4)])
    TF = FullTable(PT4, M, rmed, True)
    trm = with_code({k: v[mt] for k, v in tr.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}, tr["truth|R"][mt])
    M.estimate(trm, *(trm[f"truth|{k}"] for k in "UVRZ"), cb=TF.add)
    n_train_sets = sum(1 for k, v in TF.sum.items() if k[1] >= 0 and v[0] >= 20)
    T = {"F": F, "M": M, "TF": TF, "rmed": rmed, "n_train_sets": n_train_sets}
    pickle.dump(T, open(TABLES, "wb"))
    return T


def load_tables():
    return pickle.load(open(TABLES, "rb"))


def load_D(role):
    for s, f in snr.ROLES[role]:
        snr.check_file(s, f)
    return fu2.load(snr.ROLES[role], [])


def attach(D, A, name):
    """A: choice arrays (U, V, R, Z, O, 2U, ..., s1, s2) of all 8 surfaces -> D[name|...]."""
    for k in "UVRZO":
        D[f"{name}|{k}"], D[f"{name}|2|{k}"] = A[k], A["2" + k]
    D[f"{name}|s1"], D[f"{name}|s2"] = A["s1"], A["s2"]
    return D


def tree_choice(r, role="test"):
    """The tree study's stored two-step choices (outer: step-1 forests, inner: step-2 forests)."""
    Z = np.load(os.path.join(snr.TREE, "eval", f"partb_choice_{r}_slots8-4-8-4{'_val' if role == 'val' else ''}.npz"))
    A = {k: Z[k] for k in ("U", "V", "R", "O", "s1", "s2")}
    A.update({"2" + k: Z["2" + k] for k in "UVRO"})
    A["Z"], A["2Z"] = Z["Z"], Z["Z2"]
    return A


def lines(T, D, name, which=LINES, regression=False):
    """-> {line: (estimate [n, 5], rates)} for the hardware-form lines (fixed ladder-bit tables)."""
    fix = lambda U, V, R, Z: T["M"].estimate(with_code(D, R), U, V, R, Z, table=T["TF"])      # noqa: E731
    cmb = all_options(fix, D, name)
    out = {}
    for nm, nopt, price in which:
        d, O, used = choose(cmb, price, nopt)
        out[nm] = (D["ot"] + d, choice_rates(D, O, used, name))
    if regression:
        d2 = fitc.combos(T["F"], D, name, 0, snr.THR)[0]
        out["top choice, regression-fitted"] = (D["ot"] + d2, {})
    return out


def summary(res, n):
    d, z = res["d0"][n], res["z0"][n]
    o = {"bc_d0": [d[HF]["core"], d[HF]["core_err"], d[HF]["w95"]], "prompt_z0": [z[PR]["core"], z[PR]["core_err"], z[PR]["w95"]],
         "displaced_d0": [d[DI]["core"], d[DI]["core_err"], d[DI]["w95"]]}
    if "vs" in d[HF]:
        o["vs"] = d[HF]["vs"]
        o["minus_vs"] = {"bc_d0": [d[HF]["core_minus_vs"], d[HF]["core_minus_vs_err"]],
                         "prompt_z0": [z[PR]["core_minus_vs"], z[PR]["core_minus_vs_err"]],
                         "displaced_d0": [d[DI]["core_minus_vs"], d[DI]["core_minus_vs_err"]]}
    return o
