"""Extract the inputs of the clean-track trees (detector scenario AAAA) for the C++ emulation.

  python extract_clean_inputs.py            -> OUT/inputs_AAAA_clean.npz, OUT/inputs_AAAA_clean.json

Read only: the shared-network study's slim cache (its snet.load_cache) and the tree study's scenario_problem (windows,
clean labels, test / validation split by event identity). Nothing in either study is written.

Per window (prompt: |refit d0| <= 0.02 cm; displaced: > 0.02 cm):
  X_test_<w>, X_val_<w>   float32 inputs (81, the final list with both angles), in the order of the tree report;
  y_test_<w>, y_val_<w>   the clean label (truth: evaluation only);
  F_test_<w>              the stored test margins of the present six-target booster (column 0 = clean);
  train_min_<w>, train_max_<w>, train_nsent_<w>, train_nnan_<w>: per input over the window's training tracks, excluding
                          the -1e9 sentinel and NaN (used only to choose input formats; test tracks are not used for that).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

SN = Path("/Users/nmangane/smartpixels/scratch_local/track_mva_shared_network")
sys.path.insert(0, str(SN))
import snet  # noqa: E402

OUT = Path("/Volumes/WDMac/smartpixels_scratch/fpga_emulation")
MODEL = snet.TREES / "models" / "final_alpha_beta_AAAA"


def main():
    s = "AAAA"
    C, J, SR, SRS, D = snet.tree_modules()
    T = snet.load_cache(s)
    X = T["X_alpha_beta"]
    names = [str(n) for n in T["names_alpha_beta"]]
    snet.truth_screen(names)
    rec = json.load(open(MODEL / "record.json"))
    assert rec["inputs"] == names, "input names differ from the tree model's"
    y, _R, _k, W, _P = SR.scenario_problem(T)
    out, meta = {}, {"scenario": s, "names": names, "model": str(MODEL), "windows": {}}
    for wn in snet.WINDOWS:
        itr = np.flatnonzero(W[wn] & ~T["_test"] & ~T["_val"])
        iva = np.flatnonzero(W[wn] & T["_val"])
        ite = np.flatnonzero(W[wn] & T["_test"])
        Fst = np.load(MODEL / f"test_{s}_alpha_beta_{wn}.npy")
        assert Fst.shape[0] == len(ite), (wn, Fst.shape, len(ite))
        Xtr = X[itr].astype(np.float64)
        sent = Xtr <= snet.SENTINEL / 2
        nan = ~np.isfinite(Xtr)
        ok = ~sent & ~nan
        out[f"X_test_{wn}"] = X[ite].astype(np.float32)
        out[f"X_val_{wn}"] = X[iva].astype(np.float32)
        out[f"y_test_{wn}"] = np.asarray(y[ite], np.int8)
        out[f"y_val_{wn}"] = np.asarray(y[iva], np.int8)
        out[f"F_test_{wn}"] = Fst.astype(np.float32)
        out[f"idx_test_{wn}"] = ite
        out[f"train_min_{wn}"] = np.array([Xtr[ok[:, j], j].min() if ok[:, j].any() else np.nan for j in range(X.shape[1])])
        out[f"train_max_{wn}"] = np.array([Xtr[ok[:, j], j].max() if ok[:, j].any() else np.nan for j in range(X.shape[1])])
        out[f"train_nsent_{wn}"] = sent.sum(0)
        out[f"train_nnan_{wn}"] = nan.sum(0)
        meta["windows"][wn] = {"n_train": int(len(itr)), "n_val": int(len(iva)), "n_test": int(len(ite)),
                               "test_clean_share": float(np.mean(y[ite])),
                               "test_nan_inputs": int((~np.isfinite(X[ite])).sum()),
                               "test_sentinel_inputs": int((X[ite] <= snet.SENTINEL / 2).sum())}
        snet.log(wn, meta["windows"][wn])
        del Xtr, sent, nan, ok
    np.savez_compressed(OUT / f"inputs_{s}_clean.npz", **out)
    json.dump(meta, open(OUT / f"inputs_{s}_clean.json", "w"), indent=1)


if __name__ == "__main__":
    main()
