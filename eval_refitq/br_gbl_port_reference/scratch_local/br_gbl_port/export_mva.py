"""Export today's _BRGBL track MVAs as JSON for the CMSSW fixed-point evaluator (machinery check: the models were trained
on the pre-fix chain rkmx_out_d3_n50c, inner 3 x 3, price 100).

  python -B export_mva.py

Writes into /Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1/ (prefix AAAA_notruncfloat_both-angles_):
  mva_six.json               the six-output network (brgbl_net.JointNet, net6 = six only: five widths + start radius);
                             its encoders refitted exactly as brgbl_net.prepare does (they are not stored with the model)
                             and verified against the model's recorded preds.npz; output_ranges from the training tracks
  mva_corr.json              the separate correction network (reg_train.QMLP 92 -> 16 -> 16 -> 10, the record's encoders)
  mva_clean_prompt.json      the clean head (output 0) of the six-target clean-track booster of each window, conifer JSON
  mva_clean_displaced.json   (forest_head.py: init_predict = base_score[0], identity link)
and adds the four files (role "payload") and "mva_label" to manifest.json, every other entry unchanged.
Seeds: per network the seed with the lowest record.json stages.qat8.val (the deployed 8-bit stage's validation loss).
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
import types

SHARED = "/Users/nmangane/smartpixels/scratch_local/track_mva_shared_network"
sys.path.insert(1, SHARED)
os.environ.setdefault("SHARED_NET_THREADS", "3")

import numpy as np                 # noqa: E402
import torch                       # noqa: E402

import brgbl_net as BN             # noqa: E402  (imports snet, train.py, reg_data: the encoder kinds as in training)
import forest_head as FH           # noqa: E402
import mvaref as MR                # noqa: E402
import qmodel as QM                # noqa: E402
import reg_data as RD              # noqa: E402

OUT = MR.EXPORT
PREFIX = MR.PREFIX
TODAY = MR.TODAY
CACHE = os.path.join(TODAY, "cache", "inputs_BRGBL_AAAA_none_rkmx_out_d3_n50c.npz")
SIX_DIR = os.path.join(TODAY, "models", "net6_s1500_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL_seed{}")
CORR_DIR = os.path.join(TODAY, "models_sep", "brgbl_sep_h16x16_ang1_hub1_A_inner3x3_d3_BRGBL_seed{}")
TREES = os.path.join(TODAY, "trees", "six_alpha_beta_AAAA_none_rkmx_out_d3_n50c_BRGBL")
SEEDS = (1, 2, 3, 4, 5)
LABEL = ("TEST: today's _BRGBL track MVAs, trained on the pre-fix chain (rkmx_out_d3_n50c, inner 3 x 3, price 100); "
         "machinery check only")
FILES = {k: f"{PREFIX}mva_{k}.json" for k in ("six", "corr", "clean_prompt", "clean_displaced")}
WINDOW_CM = 0.02
SIX_ORDER = ["clean", "d0", "z0", "tanL", "rInv", "phi0"]
CORR_PARAMS = ["d0", "z0", "rInv", "phi0", "tanL"]
ENCODER_NOTE = ("raw(kind, x, eps), float64: lin x; log log2m(max(x, 1e-300)); log1p log2m(1 + max(x, 0) / eps); slog1p "
                "sign(x) log2m(1 + |x| / eps); log1m -log2m(max(1 - x, 0) + 2^-14); log2m(v) = e + (v / 2^e - 1), "
                "e = floor(log2 v) (Mitchell). y = (raw - c) 2^k clipped at +-2^(I-1), held as float32; a raw value <= -1e8 "
                "(the builders' sentinel -1e9, also given to any non-finite value) gives y = 0. 'valid' names the input "
                "whose value 0 implies the sentinel here (informational: the sentinel test alone decides). 'raw_f32': the "
                "Python rounds this raw value to float32 before encoding.")


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def digest(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def sha256(path):
    return digest(path, "sha256")


def pick_seed(fmt):
    vals = {s: float(json.load(open(os.path.join(fmt.format(s), "record.json")))["stages"]["qat8"]["val"]) for s in SEEDS}
    best = min(vals, key=vals.get)
    return best, vals


def enc_entries(P, names, frac, raw_f32):
    out = []
    for j, n in enumerate(names):
        assert str(P["names"][j]) == n
        out.append({"name": n, "kind": str(P["kind"][j]), "eps": float(P["eps"][j]), "c": float(P["c"][j]), "k": int(P["k"][j]),
                    "I": int(P["I"][j]), "valid": int(P["valid"].get(j, -1)), "frac": int(frac[j]), "raw_f32": bool(raw_f32[j])})
    return out


def layer_entry(L, q, act_int):
    return {"W_int": L["W_int"], "w_frac": [int(x) for x in L["w_frac"]], "b": L["b"],
            "act_frac": None if act_int is None else int(q - act_int)}


def write_json(obj, name):
    p = os.path.join(OUT, name)
    json.dump(obj, open(p + ".tmp", "w"))
    os.replace(p + ".tmp", p)
    return p


def six_model(d, sdir):
    E = json.load(open(os.path.join(sdir, "export_qat8.json")))
    trunk, sh = BN.TR.SIZES[1500]
    skip_idx = [j for j, n in enumerate(d["names"]) if n.startswith(("final_var_", "sig_kf_"))]      # brgbl_net.main's
    model = BN.JointNet(81, trunk, 12, sh, n_d0=2, skip_idx=skip_idx, clean_hidden=0, n_late=d["Dr"].shape[1], corr_hidden=0)
    model.load_state_dict(torch.load(os.path.join(sdir, "state_qat8.pt")))
    model.q, model.in_int, model.d0_int = E["q"], np.asarray(E["in_int"]), np.asarray(E["d0_int"])
    model.dreg_int, model.act_int = np.asarray(d["renc"]["I"]), dict(E["act_int"])
    return model, E, skip_idx


def main():
    MR.guard_disk()
    s6, v6 = pick_seed(SIX_DIR)
    sc, vc = pick_seed(CORR_DIR)
    sdir, cdir = SIX_DIR.format(s6), CORR_DIR.format(sc)
    log("seeds: six", s6, v6, "corr", sc, vc)
    # ------------------------------------------------------------------ the six-output network
    a = types.SimpleNamespace(detector="AAAA", quant="none", ranker="rkmx_out_d3_n50c", variant="alpha_beta", corr_block=0)
    d = BN.prepare(a)
    rec = json.load(open(os.path.join(sdir, "record.json")))
    assert rec["inputs"] == d["names"] and rec["late_start"] == ["abs_d0", "final_var_d0"] and rec["trunk"] == [12, 12]
    assert rec["args"]["six_only"] and rec["start_hidden"] == 8
    model, E, skip_idx = six_model(d, sdir)
    q = int(E["q"])
    assert list(E["in_int"]) == [int(x) for x in d["enc"]["I"]] and list(E["d0_int"]) == [int(x) for x in d["denc"]["I"]]
    # the refitted encoders reproduce the model's recorded predictions
    P = np.load(os.path.join(sdir, "preds.npz"))
    assert np.array_equal(P["va"], d["va"])
    pr = BN.predict(model, d, d["va"])
    refit = {k: float(np.nanmax(np.abs(pr[k].astype(np.float32).astype(np.float64) - P[f"qat8_va_{k}"].astype(np.float64))))
             for k in ("F6", "S", "S1")}
    refit["F6 float32-identical"] = bool(np.array_equal(pr["F6"].astype(np.float32), P["qat8_va_F6"]))
    log("refit encoders vs preds.npz (validation tracks):", refit)
    assert refit["F6"] < 1e-5 and refit["S"] < 1e-6 and refit["S1"] < 1e-6, refit
    names = d["names"]
    D_names = ["abs_d0", "final_var_d0"]
    six = {"schema": "brgbl-mva-net-1", "label": LABEL, "q": q,
           "inputs": enc_entries(d["enc"], names, [q - int(x) for x in E["in_int"]], [True] * len(names)),
           "late_d0": enc_entries(d["denc"], D_names, [q - int(x) for x in E["d0_int"]], [False, True]),
           "skip_idx": skip_idx,
           "layers": {nm: layer_entry(E["layers"][nm], q, E["act_int"].get(nm)) for nm in ("trunk0", "trunk1", "six", "skip", "start1", "start2")},
           "knots_cm": [float(x) for x in QM.KNOTS_CM],
           "six_order": SIX_ORDER, "window_abs_d0_cm": WINDOW_CM,
           "six_base": np.asarray(d["base"], np.float64).tolist(),
           "six_layout": ("the 'six' layer has 12 outputs: 0-5 the prompt set, 6-11 the displaced set, each in six_order; window "
                          "= 1 if |fit d0| > window_abs_d0_cm (the BR-GBL fit's d0) picks the set; output = six(trunk1 "
                          "activations) + skip(input codes at skip_idx, their input fractions; no bias) + six_base[window][i]"),
           "six_trained": [False, True, True, True, True, True],
           "six_units": ["logit P(clean) of an UNTRAINED output (no clean loss in brgbl_net: the clean MVA is the clean-track "
                         "trees, mva_clean_*.json)", "ln(sigma_hat / 1 um)", "ln(sigma_hat / 1 um)", "ln(sigma_hat / 1e-5)",
                         "ln(sigma_hat / 1e-6 cm^-1)", "ln(sigma_hat / 1 urad)"],
           "start_layout": ("start1 reads [trunk1 activation codes (fraction trunk1.act_frac), late_d0 codes (their frac)], "
                            "14 columns; start2 -> a_0..a_12 (unrounded); knot logits L_0 = a_0, L_k = a_0 - sum_{j=1..k} |a_j|; "
                            "the logit at a radius R: k = clip(searchsorted_right(ln knots_cm, ln R) - 1, 0, 11), "
                            "f = float32(clip((ln R - ln knot_k) / (ln knot_k+1 - ln knot_k), 0, 1)), L_k + f (L_k+1 - L_k) "
                            "(qmodel.interp_index, read_curve). At 0.01 cm this is L_0, at 0.1 cm L_2."),
           "start_outputs": {"start_0.01": 0.01, "start_0.1": 0.1, "start_first": "radii[:, 0], the first crossing radius, when finite"},
           "late_d0_inputs": "abs_d0 = |fit d0| [cm] (float64); final_var_d0 = the 81-input final_var_d0 (float32)",
           "encoder_note": ENCODER_NOTE,
           "source": {"seed": s6, "seed rule": "lowest record.json stages.qat8.val", "qat8 val per seed": {str(k): v for k, v in v6.items()},
                      "model_dir": sdir, "trees_dir": TREES, "cache": CACHE, "cache_sha256": sha256(CACHE),
                      **{f"{f}_sha256": sha256(os.path.join(sdir, f)) for f in ("export_qat8.json", "state_qat8.pt", "record.json")},
                      "encoders": "refitted as brgbl_net.prepare: EN.fit(X_alpha_beta, names, role == 'train'), "
                                  "EN.fit([x_absd0, final_var_d0], ['abs_d0', 'final_var_d0'], role == 'train')",
                      "refit vs preds.npz qat8_va (largest |difference|)": refit,
                      "exporter_sha256": sha256(os.path.abspath(__file__)), "evaluator_sha256": sha256(os.path.abspath(MR.__file__))}}
    # ------------------------------------------------------------------ the correction network
    rc = json.load(open(os.path.join(cdir, "record.json")))
    Ec = json.load(open(os.path.join(cdir, "export_qat8.json")))
    assert rc["args"]["mode"] == "sep" and rc["args"]["angles"] == 1 and rc["hidden"] == [16, 16] and rc["n_in"] == 92
    qc = int(Ec["q"])
    encc = dict(rc["encoders"], valid=RD.validity_of(rc["encoders"]["names"]))
    cn = list(rc["encoders"]["names"])
    assert cn == rc["inputs"]
    assert list(Ec["in_frac"]) == [qc - int(x) for x in encc["I"]]
    assert np.allclose(rc["S"], d["S"]) and np.allclose(rc["CAP"], d["CAP"])      # the same targets' scales as the cache's
    S = np.asarray(rc["S"], np.float64)
    assert np.all(S == 2.0 ** np.round(np.log2(S)))
    corr = {"schema": "brgbl-mva-net-1", "label": LABEL, "q": qc,
            "inputs": enc_entries(encc, cn, Ec["in_frac"], [False] * len(cn)),
            "layers": {nm: layer_entry(Ec["layers"][nm], qc, Ec["act_int"].get(f"h{nm[1:]}") if nm != "l2" else None)
                       for nm in ("l0", "l1", "l2")},
            "output": {"n_windows": 2, "window_abs_d0_cm": WINDOW_CM,
                       "window": "1 if |fit d0| > 0.02 cm (the BR-GBL fit's own d0, before any correction): the same bit as the six's",
                       "layout": "l2 has 10 outputs: 0-4 the prompt set, 5-9 the displaced set, each in 'params' order",
                       "params": CORR_PARAMS, "scale": S.tolist(), "unit": [float(x) for x in RD.UNIT],
                       "unit_names": list(RD.UNIT_NAME),
                       "corrected = fit + out * scale / unit": True,
                       "meaning": ("out * scale[window] estimates true - fit in the study units (um, um, 1e-5/cm, mrad, 1e-3); "
                                   "fit = the BR-GBL fit (d0 cm, z0 cm, 1/R 1/cm, phi0 rad, tanL); phi0 is not wrapped "
                                   "after the correction (the Python neither)")},
            "encoder_note": ENCODER_NOTE,
            "source": {"seed": sc, "seed rule": "lowest record.json stages.qat8.val", "qat8 val per seed": {str(k): v for k, v in vc.items()},
                       "model_dir": cdir, "encoders": "record.json 'encoders' (fitted on the training tracks at training); valid "
                                                     "= reg_data.validity_of", "chain": MR.CHAIN,
                       **{f"{f}_sha256": sha256(os.path.join(cdir, f)) for f in ("export_qat8.json", "state_qat8.pt", "record.json")},
                       "exporter_sha256": sha256(os.path.abspath(__file__)), "evaluator_sha256": sha256(os.path.abspath(MR.__file__))}}
    # ------------------------------------------------------------------ the clean-track trees: head 0 of each window's booster
    trec = json.load(open(os.path.join(TREES, "record.json")))
    assert trec["inputs"] == names and trec["what"] == "six"
    clean = {}
    for wn in ("prompt", "displaced"):
        p = os.path.join(TREES, f"booster_{wn}.json")
        m = FH.conifer_head_from_xgb(p, 0, len(names), what=f"_BRGBL clean-track trees, {wn} window (|fit d0| "
                                                             f"{'<=' if wn == 'prompt' else '>'} 0.02 cm): logit P(clean)")
        m["metadata"][0].update(label=LABEL, inputs="the 81 raw six-network inputs (float32, sentinel -1e9), mva_six.json order",
                                best_trial=trec["windows"][wn]["best_trial"])
        assert abs(m["init_predict"][0] - trec["windows"][wn]["base"][0]) < 1e-6
        clean[wn] = m
    # ------------------------------------------------------------------ write, then the output ranges on the training tracks
    write_json(corr, FILES["corr"])
    write_json(clean["prompt"], FILES["clean_prompt"])
    write_json(clean["displaced"], FILES["clean_displaced"])
    write_json(six, FILES["six"])
    tr = d["tr"]
    del d, model, P, pr
    M = MR.load_mva()
    Z = np.load(CACHE)
    Xtr = Z["X_alpha_beta"][tr]
    D2 = np.column_stack([Z["x_absd0"][tr], Xtr[:, names.index("final_var_d0")].astype(np.float64)])
    fit, r1 = Z["fit"][tr], Z["x_r1"][tr]
    win = MR.window_of(fit, M["six"])
    Sx = MR.six_eval(M["six"], Xtr, D2, win, r1)
    cl = MR.clean_eval(M, Xtr, win)
    qq = lambda v: [float(x) for x in np.quantile(v[np.isfinite(v)], [0.001, 0.999])]      # noqa: E731
    ranges = {"clean": qq(cl)}
    for j, p in enumerate(SIX_ORDER[1:], start=1):
        ranges[f"logsig_{p}"] = qq(Sx["F"][:, j])
    for j, k in enumerate(("start_0.01", "start_0.1", "start_first")):
        ranges[k] = qq(Sx["start"][:, j])
    six["output_ranges"] = ranges
    six["output_ranges_note"] = (f"0.1 % and 99.9 % points on the {len(tr)} training tracks of today's cache, both windows pooled "
                                 f"({int(win.sum())} displaced); start_first on the {int(np.isfinite(r1).sum())} with a finite "
                                 "first crossing radius; clean = the clean-track trees' margin; evaluated from these JSON files")
    write_json(six, FILES["six"])
    log("output ranges", json.dumps(ranges))
    # ------------------------------------------------------------------ the manifest
    mp = os.path.join(OUT, "manifest.json")
    man = json.load(open(mp))
    for fn, e in man["files"].items():                       # the other files are untouched: their md5 still hold
        if fn not in FILES.values():
            assert digest(os.path.join(OUT, fn), "md5") == e["md5"], fn
    keep = {fn: dict(e) for fn, e in man["files"].items() if fn not in FILES.values()}
    for fn in FILES.values():
        p = os.path.join(OUT, fn)
        keep[fn] = {"md5": digest(p, "md5"), "sha256": digest(p, "sha256"), "bytes": os.path.getsize(p), "role": "payload"}
    man["files"] = {fn: keep[fn] for fn in sorted(keep)}
    man["mva_label"] = LABEL
    json.dump(man, open(mp + ".tmp", "w"), indent=1)
    os.replace(mp + ".tmp", mp)
    log("manifest updated:", json.dumps({fn: man["files"][fn] for fn in FILES.values()}))


if __name__ == "__main__":
    main()
