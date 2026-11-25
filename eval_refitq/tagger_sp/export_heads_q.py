"""The per-quantization-scenario track heads (parametrization/prompt_v2/heads/per_quantization_enlarged/<key>_<mask>.npz,
trained by eval_refitq/spixbits/retrain_heads_q.py on the replay's real refits) as conifer JSON in the CMSSW model
layout of the four quantization scenarios stored simultaneously (doc-archive/four-variant-embedding/PLAN.md, package 6,
section 2.7):

  <out>/SmartPixels/<prompt|ext>/<mask>/<quantization scenario>/<window>/<head>.json  and  <out>/MANIFEST.json

  python export_heads_q.py convert --masks AAAA --collection prompt [--out DIR]
  python export_heads_q.py check   --masks AAAA --collection prompt [--out DIR]
  (--source, --trials-dir, --units: the npz models, their trial records and the replay scan they are checked on, for a
  retrained set; --inputs-25-27 hitsum: the definition of inputs 25-27 of a set trained on the CMSSW definitions)

check: the JSON files, read back as conifer and heads.Heads read them, give the npz models' margins on the inputs
the replay scan stored for file 5 (every track); 38 features; no split on input 28 (index 27).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "spixbits"))
SOURCE = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/parametrization/prompt_v2/heads/per_quantization_enlarged"
TRIALS = Path.home() / "smartpixels/scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged/trials"
DEFAULT_OUT = Path.home() / "smartpixels/cmssw/work/quant_dev/heads"
SCENARIOS = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
HEADS = ("clean", "d0", "z0", "tanl", "rinv", "phi")
WINDOWS = ("prompt", "displaced")
SCAN_UNITS = Path("/Volumes/WDMac/smartpixels_scratch/spixbits/prompt_tracks_v2")
INPUTS_25_27 = {"replay": "heads.replay_columns: the chi2-increment totals (inputs 25-27) are float32 sums of the per-hit increments "
                          "rounded to 12 mantissa bits; input 28 is -999; a track without a refit has 0 crossings and -999 for inputs 29-31",
                "hitsum": "the per-hit chi2 increments rounded to 12 mantissa bits as NanoAOD rounds them, the totals their float32 sum "
                          "left to right in visit order; input 28 -999"}


def digest(path, algo):
    return hashlib.new(algo, open(path, "rb").read()).hexdigest()


def rel(side, mask, q, w, h):
    return f"SmartPixels/{side}/{mask}/{q}/{w}/{h}.json"


def tree_of(M, k):
    """Tree k of an npz model without the padding heads.Heads.save_npz added (unreachable nodes at the end)."""
    left, right = M["left"][k], M["right"][k]
    seen, stack = set(), [0]
    while stack:
        i = stack.pop()
        seen.add(i)
        if left[i] >= 0:
            stack += [int(left[i]), int(right[i])]
    n = max(seen) + 1
    assert len(seen) == n, "a tree whose reachable nodes are not a prefix"
    return {"feature": [int(x) for x in M["feature"][k][:n]], "threshold": [float(x) for x in M["threshold"][k][:n]],
            "value": [float(x) for x in M["value"][k][:n]], "children_left": [int(x) for x in left[:n]],
            "children_right": [int(x) for x in right[:n]]}


def convert(a):
    import heads as HD
    out = Path(a.out)
    man_path = out / "MANIFEST.json"
    man = json.load(open(man_path)) if man_path.exists() else {
        "what": "per-track track-quality heads of the quantization scenarios (conifer JSON, one single-output BDT per "
                "head and window); layout SmartPixels/<collection>/<mask>/<quantization scenario>/<window>/<head>.json",
        "evaluation": "margin = init_predict + sum of the trees' leaf values; clean: P = 1/(1+exp(-margin)); the five "
                      "width heads: margin = log sigma_hat (heads.py)",
        "missing_value": HD.MISSING, "models": {}}
    for mask in a.masks:
        for q, key in SCENARIOS.items():
            src = Path(a.source) / f"{key}_{mask}.npz"
            H = HD.Heads.from_npz(src, mask)
            trial = json.load(open(Path(a.trials_dir) / mask / f"{key}.json"))
            for w in WINDOWS:
                for h in HEADS:
                    M = H.models[(w, h)]
                    trees = [[tree_of(M, k)] for k in range(len(M["feature"]))]
                    model = {"n_classes": 2, "n_features": 38, "n_trees": len(trees), "max_depth": int(M["depth"]),
                             "init_predict": [float(M["init"])], "norm": 1, "library": "xgboost",
                             "splitting_convention": "<", "trees": trees,
                             "metadata": [{"converted_by": "eval_refitq/tagger_sp/export_heads_q.py", "from": str(src),
                                           "time": time.strftime("%Y-%m-%dT%H:%M:%S")}]}
                    r = rel(a.collection, mask, q, w, h)
                    p = out / r
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(json.dumps(model))
                    man["models"][r] = {
                        "sha256": digest(p, "sha256"), "md5": digest(p, "md5"), "n_trees": len(trees), "n_features": 38,
                        "collection": a.collection, "detector_scenario": mask, "quantization_scenario": q,
                        "registry_key": key, "window": w, "head": h,
                        "inputs_25_27": a.inputs_25_27,
                        "inputs_definition": INPUTS_25_27[a.inputs_25_27],
                        "real_refits": True,
                        "training": {"sample": "enlarged prompt sample: canon_v5 TTbar files 1-3, 5, 7-10 and H->tautau "
                                               "files 1-5, 7, 8 (844 training events)",
                                     "events": {w2: {k: trial["windows"][w2][k] for k in ("n_train", "n_val", "n_test")}
                                                for w2 in WINDOWS},
                                     "recipe": "retrain_heads_q.py (XGBoost hist, depth 3, 100 rounds, six heads jointly per "
                                               "window, best of 20 trials by validation information)"},
                        "conifer_vs_booster_max_abs_at_training": trial["model_file_vs_booster_max_abs"],
                        "source": {"npz": str(src), "npz_sha256": digest(src, "sha256"),
                                   "repository": "ngtagger-train-spixbits", "trial_record": str(Path(a.trials_dir) / mask / f"{key}.json")}}
            print(f"converted {mask} {q} ({key}): 12 models", flush=True)
    man_path.write_text(json.dumps(man, indent=1))
    return check(a)


def read_json_heads(out, side, mask, q):
    """heads.Heads on the new layout (its JSON reader, one directory level deeper)."""
    import heads as HD
    H = HD.Heads.__new__(HD.Heads)
    H.mask, H.models = mask, {}
    for w in WINDOWS:
        for h in HEADS:
            m = json.load(open(Path(out) / rel(side, mask, q, w, h)))
            assert m["splitting_convention"] == "<" and m["n_features"] == 38
            trees = [t[0] for t in m["trees"]]
            n = max(len(t["feature"]) for t in trees)
            pad = lambda key, fill, dt: np.array([list(t[key]) + [fill] * (n - len(t[key])) for t in trees], dt)  # noqa: E731
            H.models[(w, h)] = {"init": float(m["init_predict"][0]), "feature": pad("feature", -2, np.int64),
                                "threshold": pad("threshold", 0.0, np.float32), "value": pad("value", 0.0, np.float64),
                                "left": pad("children_left", -1, np.int64), "right": pad("children_right", -1, np.int64),
                                "depth": int(m["max_depth"])}
    return H


def margins_float32(H, X, d0):
    """conifer's C++ evaluation at float precision (BDT<float, float>): float32 leaf values, accumulated in float32 in
    tree order from the float32 init (conifer.h std::accumulate)."""
    import heads as HD
    out = np.full((len(X), len(HEADS)), np.nan)
    prompt = np.abs(d0) <= HD.TM.D0_SPLIT
    for w, sel in (("prompt", prompt), ("displaced", ~prompt)):
        idx = np.flatnonzero(sel)
        for i, h in enumerate(HEADS):
            M = H.models[(w, h)]
            acc = np.full(len(idx), np.float32(M["init"]), np.float32)
            rows = np.arange(len(idx))
            Xi = X[idx]
            for k in range(len(M["feature"])):
                node = np.zeros(len(idx), np.int64)
                for _ in range(M["depth"] + 1):
                    f = M["feature"][k][node]
                    leaf = f < 0
                    go = Xi[rows, np.maximum(f, 0)] < M["threshold"][k][node]
                    node = np.where(leaf, node, np.where(go, M["left"][k][node], M["right"][k][node]))
                acc = (acc + M["value"][k][node].astype(np.float32)).astype(np.float32)
            out[idx, i] = acc
    return out


def check(a):
    import heads as HD
    out = Path(a.out)
    man = json.load(open(out / "MANIFEST.json"))
    res = {}
    for mask in a.masks:
        units = Path(a.units)
        truth = np.load(units / "truth" / f"{mask}_f05_truth.npz")
        for q, key in SCENARIOS.items():
            unit = next(f for f in sorted((units / "units").glob(f"{mask}_f05_*.npz")) if f"{key}__inputs" in np.load(f).files)
            Z = np.load(unit)
            X = np.concatenate([truth["ot_inputs"], Z[f"{key}__inputs"]], 1).astype(np.float32)
            d0 = Z[f"{key}__a"][:, 4]
            ref = HD.Heads.from_npz(Path(a.source) / f"{key}_{mask}.npz", mask).margins(X, d0)
            HJ = read_json_heads(out, a.collection, mask, q)
            got = HJ.margins(X, d0)
            f32 = margins_float32(HJ, X, d0)
            rel_f32 = np.abs(f32 - ref) / np.maximum(1.0, np.abs(ref))
            feats = set()
            for w in WINDOWS:
                for h in HEADS:
                    m = json.load(open(out / rel(a.collection, mask, q, w, h)))
                    feats |= {f for t in m["trees"] for f in t[0]["feature"]}
                    e = man["models"][rel(a.collection, mask, q, w, h)]
                    assert e["md5"] == digest(out / rel(a.collection, mask, q, w, h), "md5")
            res[f"{mask}/{q}"] = {"tracks": int(len(X)), "max_abs_margin_json_vs_npz": float(np.nanmax(np.abs(got - ref))),
                                  "float32_conifer_vs_double": {"max_abs": float(np.nanmax(np.abs(f32 - ref))),
                                                                "max_rel_1e-5_form": float(np.nanmax(rel_f32))},
                                  "n_features": 38, "splits_on_input_28": 27 in feats,
                                  "conifer_vs_booster_at_training": man["models"][rel(a.collection, mask, q, "prompt", "clean")]["conifer_vs_booster_max_abs_at_training"]}
    # the conifer-against-booster criterion in section 4's form, |delta| <= 1e-5 x max(1, |margin|): a float32 sum of
    # 100 leaf values at |margin| ~ 7 has an absolute rounding of order 1e-5 (the training record is absolute)
    ok = all(r["max_abs_margin_json_vs_npz"] == 0.0 and not r["splits_on_input_28"]
             and r["float32_conifer_vs_double"]["max_rel_1e-5_form"] <= 1e-5 for r in res.values())
    res["verdict"] = "PASS" if ok else "FAIL"
    (out / "check_export.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("job", choices=("convert", "check"))
    ap.add_argument("--masks", nargs="+", default=["AAAA"])
    ap.add_argument("--collection", default="prompt", choices=("prompt", "ext"))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    ap.add_argument("--source", default=str(SOURCE), help="the npz models (retrain_heads_q.py's models/)")
    ap.add_argument("--trials-dir", default=str(TRIALS), help="their trial records (retrain_heads_q.py's trials/)")
    ap.add_argument("--units", default=str(SCAN_UNITS), help="the replay scan of file 5 the check reads (truth/ and units/)")
    ap.add_argument("--inputs-25-27", default="replay", choices=tuple(INPUTS_25_27))
    a = ap.parse_args()
    return {"convert": convert, "check": check}[a.job](a)


if __name__ == "__main__":
    raise SystemExit(main())
