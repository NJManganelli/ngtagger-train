"""The start-radius head in its REDUCED cumulative form, one model per quantization scenario, detector scenario AAAA,
prompt collection, trained on the Python replay's real refits of the enlarged sample, exported as conifer JSON for the
CMSSW heads producer (doc-archive/four-variant-embedding/PLAN.md, section 2.8 and package 7, Python half).

  python start_radius_q.py run [--scen notruncfloat truncfloat trunc4744 trunc4444] [--trials 5]
  python start_radius_q.py finish      the MANIFEST.json entries and the parity reference of every finished quantization
                                       scenario (light; reads what `run` wrote)
  (--work, --out: other folders; --files: fewer files, development only; --root-suffix _cmsswdef with --inputs-25-27
  hitsum: the replay scans regenerated with heads.py's CMSSW definitions, regen_cmsswdef.py)

Recipe: start_radius.py's cumulative form, unchanged (start_radius.fit("cumulative", ...), start_radius.cumulative_rows):
XGBoost hist, depth 4, learning rate 0.1, 150 rounds, binary:logistic "produced beyond R?", the model constrained to fall
with ln R (the fifth-last input); tracks produced inside 0.01 cm thinned to one in four with weight 4; trials 0-4 (trial 0
deterministic, the others with subsampling 0.8 of the training entries and of the inputs per node, seed = trial); the
model = the trial with the lowest validation log loss.
Inputs (51 per threshold R; no per-surface inputs): the 38 head inputs as the replay built them (heads.replay_columns via
ext_scan.run_unit: 13 of the OT track, 25 of the quantization scenario's refit; inputs 25-27 in the replay definition),
|d0| and |d0| / max(sigma(d0), 1e-6) of the scenario's refit track (sigma(d0) = the square root of the covariance's d0
entry), then displacement.threshold_inputs with no per-surface inputs: per crossed active surface (six slots, inside
out) ln(crossing radius / R), ln R, crossed surfaces inside R, of them without an accepted hit (= crossed inside R: no
hit is known without per-surface inputs), accepted hits inside R (always 0), accepted hits outside R (always 0). The
crossings are displacement.crossings of the scenario's own refit tanL and z0. MISSING VALUES: every non-finite input is
-999 (ln(r / R) of a slot without a crossing included), never NaN: conifer and XGBoost route NaN differently.
Thresholds: 0.01 (the floor), 0.03, 0.1, 0.3, 1 cm, then the track's crossing radii. Read-out:
displacement.start_quantiles (running minimum, linear in ln R) at 16 / 50 / 84 %; output ln(r / cm).
Label: the production radius of the OT track's particle (prompt_tracks_v3 truth, tp_r_prod, joined on run, lumi, event,
track); a track without a particle is left out of the training. Truth is the label only, never an input.
Data: the replay scans of the prompt collection (ext_scan.scan_of): TTbar files 5, 7-10 from prompt_tracks_v2, TTbar
files 1-3 and H->tautau files 1-5, 7, 8 (numbered 101-108) from prompt_tracks_v2x (prompt_tracks_v2z for up_y_7b).
Split by event identity: the per-quantization-scenario heads' event_split.npz (training = neither test nor validation).
Outputs:
  <out>/SmartPixels/prompt/AAAA/<quantization scenario>/start_radius.json   conifer JSON (float precision) with the
      block "start_radius": everything the C++ evaluation needs besides the trees (constants, thresholds, read-out)
  <out>/MANIFEST.json                 an entry per model (the existing entries are left as they are)
  <out>/start_radius_parity_AAAA_f05.npz   every track of AAAA file 5 per quantization scenario (its key "what" says what
                                      each array is): inputs, thresholds, the conifer float evaluation, the outputs
  <work>/<quantization scenario>/     the trials' boosters, record.json (losses, counts, checks, the test figure)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import displacement as D     # noqa: E402
import ext_scan as XS        # noqa: E402
import start_radius as SR    # noqa: E402

MASK = "AAAA"
COLLECTION = "prompt"
SCENARIOS = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
SCAN_FILES = (5, 7, 8, 9, 10)
FURTHER_FILES = XS.P2X_FILES                      # TTbar 1-3, H->tautau n as 100 + n
SCRATCH = Path("/Volumes/WDMac/smartpixels_scratch/spixbits")
EXPECTED_ROOTS = {"scan": SCRATCH / "prompt_tracks_v2", "further": SCRATCH / "prompt_tracks_v2x", "further_up_y_7b": SCRATCH / "prompt_tracks_v2z"}
LABELS = SCRATCH / "prompt_tracks_v3" / "truth"
SPLIT = Path.home() / "smartpixels/scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged/event_split.npz"
OUT = Path.home() / "smartpixels/cmssw/work/quant_dev/heads"
WORK = Path.home() / "smartpixels/scratch_local/spixbits/start_radius_q" / COLLECTION / MASK
PARITY_FILE = 5
MISSING = -999.0
N_TRACK = 40                                       # the 38 head inputs, |d0|, |d0| / sigma(d0)
LN_R = -5                                          # ln R among the 51 inputs (start_radius.fit's monotone constraint)
FIGURE = "1|all|between 0.1 cm and the first surface|head|0.1"
FIGURE_SIG = "1|all|between 0.1 cm and the first surface||d0|/sigma|0.1"
MIN_FREE_GB = 12.0
INPUTS_25_27 = {"replay": "heads.replay_columns: the chi2-increment totals (inputs 25-27) are float32 sums of the per-hit increments "
                          "rounded to 12 mantissa bits; input 28 is -999",
                "hitsum": "the per-hit chi2 increments rounded to 12 mantissa bits as NanoAOD rounds them, the totals their float32 sum "
                          "left to right in visit order; input 28 -999"}


def log(*a):
    print(time.strftime("[%H:%M:%S]"), *a, flush=True)


def missing(X):
    """The -999 rule, in place: every non-finite input -> -999."""
    X[~np.isfinite(X)] = MISSING
    return X


# start_radius.fit builds its training and validation entries with start_radius.cumulative_rows, looked up when it
# runs: here they get the -999 rule (the recipe is otherwise start_radius.py's own)
_rows = SR.cumulative_rows


def cumulative_rows(T, sel, thin_seed=None):
    X, y, w, i = _rows(T, sel, thin_seed)
    return missing(X), y, w, i


SR.cumulative_rows = cumulative_rows


def threshold_matrix(T, idx, R):
    """The 51 inputs of the tracks idx at their thresholds R (one per track), with the -999 rule."""
    return missing(D.threshold_inputs(T["x_track"][idx], T["x_slots"][idx], T["x_radii"][idx], R, SR.SLOT_KIND))


def head_input_names():
    """The 38 head inputs in model order (trackmva.features of the refit collection)."""
    from ngtagger.train import trackmva as TM

    class Zeros(dict):
        def __missing__(self, k):
            return np.zeros(1)
    names = list(TM.features(Zeros(), "refit"))
    assert len(names) == 38, names
    return names


def feature_names():
    """displacement.threshold_input_names without the per-surface inputs: the 51 model inputs."""
    slot = set(D.input_names(SR.SLOT_KIND))
    names = [n for n in D.threshold_input_names(N_TRACK, SR.SLOT_KIND) if n not in slot]
    assert len(names) == 51 and names[LN_R] == "ln_R", names
    return names


def event_key(run, lumi, event):
    return (np.asarray(run, np.int64) * 1000003 + np.asarray(lumi, np.int64)) * 1000003 + np.asarray(event, np.int64)


def one_to_one(a, b, what):
    """pos with b[pos] == a for two (n, k) integer key arrays holding the same unique keys (asserted)."""
    oa, ob = np.lexsort(a.T[::-1]), np.lexsort(b.T[::-1])
    sa, sb = a[oa], b[ob]
    assert len(a) == len(b) and np.array_equal(sa, sb), f"{what}: the join is not complete"
    assert len(sa) < 2 or np.any(sa[1:] != sa[:-1], axis=1).all(), f"{what}: a key appears twice"
    pos = np.empty(len(a), np.int64)
    pos[oa] = ob
    return pos


def unit_of(name, f, suffix=""):
    """(root, unit file) of quantization scenario `name` on file f in the replay scans (ext_scan.scan_of); suffix: the
    regenerated scan beside each one."""
    further = f in FURTHER_FILES
    ver = XS.scan_of(name, further)
    root = Path(XS.ROOTS[ver])
    want = EXPECTED_ROOTS["scan" if not further else ("further_up_y_7b" if name == "up_y_7b" else "further")]
    assert root == want, (name, f, root, want)
    root = Path(str(root) + suffix)
    k_ = XS.arms_per_unit(ver)
    k = next(i for i in range(0, len(XS.SETS[ver]), k_) if name in XS.SETS[ver][i:i + k_]) // k_
    return root, root / "units" / f"{MASK}_f{f:02d}_{k:02d}.npz"


def load(name, files, suffix=""):
    """Every track of the files as start_radius.cumulative_rows wants it, plus identity, split and figure columns."""
    S = np.load(SPLIT)
    skey = event_key(*S["evid"].T)
    so = np.argsort(skey)
    parts = []
    for f in files:
        root, unit = unit_of(name, f, suffix)
        with np.load(root / "truth" / f"{MASK}_f{f:02d}_truth.npz") as Z:
            t = {k: Z[k] for k in ("run", "lumi", "event", "track", "ot_inputs", "ot_eta")}
        with np.load(unit) as Z:
            u = {k: Z[f"{name}__{k}"] for k in ("inputs", "a", "cov_diag", "refit")}
        with np.load(LABELS / f"{MASK}_f{f:02d}_truth.npz") as Z:
            lab = {k: Z[k] for k in ("run", "lumi", "event", "track", "tp_r_prod", "tp_k0s")}
        n = len(t["run"])
        assert all(len(v) == n for v in u.values()), (name, f)
        ident = lambda d: np.column_stack([d["run"], d["lumi"], d["event"], d["track"]]).astype(np.int64)    # noqa: E731
        pos = one_to_one(ident(t), ident(lab), f"labels of file {f}")
        key = event_key(t["run"], t["lumi"], t["event"])
        sp = so[np.minimum(np.searchsorted(skey[so], key), len(so) - 1)]
        assert np.array_equal(skey[sp], key), f"file {f}: an event is missing from the split"
        parts.append({"file": np.full(n, f, np.int16), "run": t["run"], "lumi": t["lumi"], "event": t["event"], "track": t["track"],
                      "x38": np.concatenate([t["ot_inputs"], u["inputs"]], 1).astype(np.float32), "a": u["a"], "cov_diag": u["cov_diag"],
                      "refit": u["refit"], "r_prod": lab["tp_r_prod"][pos].astype(np.float64), "k0s": lab["tp_k0s"][pos],
                      "eta": t["ot_eta"].astype(np.float64), "key": key, "_test": S["test"][sp], "_val": S["val"][sp]})
    P = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    if set(files) == set(SCAN_FILES) | set(FURTHER_FILES):          # every event of the split is in the sample
        assert np.array_equal(np.unique(P["key"]), np.unique(skey)), "the sample's events are not the split's"
    a = P.pop("a").astype(np.float64)                               # rInv, phi0, tanL, z0, d0 of the scenario's refit
    cov = P.pop("cov_diag").astype(np.float64)
    T = {k: P[k] for k in ("file", "run", "lumi", "event", "track", "key", "_test", "_val", "refit")}
    T["tanL"], T["z0"] = a[:, 2], a[:, 3]
    d0 = np.abs(a[:, 4])
    T["x_absd0"] = d0
    with np.errstate(invalid="ignore", divide="ignore"):
        T["x_sig"] = d0 / np.maximum(np.sqrt(cov[:, 4]), 1e-6)
    T["x_track"] = missing(np.column_stack([P["x38"], d0, T["x_sig"]]).astype(np.float32))
    T["x_slots"] = np.zeros((len(d0), 0), np.float32)
    T["x_radii"] = D.crossings(T["tanL"], T["z0"], MASK)[0]
    T["x_R"] = D.start_thresholds(T["x_radii"], MASK)
    T["x_r_prod"] = P["r_prod"]
    T["x_t"] = np.log(np.maximum(T["x_r_prod"], D.R_FLOOR))         # NaN without a particle
    T["x_r1"] = T["x_radii"][:, 0]
    T["x_k0s"], T["b_eta"] = P["k0s"], P["eta"]
    return T


# ---------------------------------------------------------------- conifer at float precision ----
def read_model(path):
    """A conifer JSON as padded arrays (one tree per entry along axis 0)."""
    m = json.load(open(path))
    assert m["splitting_convention"] == "<" and m["n_classes"] == 2
    trees = [t[0] for t in m["trees"]]
    n = max(len(t["feature"]) for t in trees)
    pad = lambda k, fill, dt: np.array([list(t[k]) + [fill] * (n - len(t[k])) for t in trees], dt)    # noqa: E731
    return {"init": np.float32(m["init_predict"][0]), "feature": pad("feature", -2, np.int64), "threshold": pad("threshold", 0.0, np.float32),
            "value": pad("value", 0.0, np.float64).astype(np.float32), "left": pad("children_left", -1, np.int64),
            "right": pad("children_right", -1, np.int64), "depth": int(m["max_depth"]), "n_features": int(m["n_features"])}


def margin_f32(M, X):
    """conifer's C++ evaluation (BDT<float, float>): split x < threshold in float32, float32 leaf values accumulated in
    tree order from the float32 init."""
    X = np.asarray(X, np.float32)
    assert X.shape[1] == M["n_features"]
    acc = np.full(len(X), M["init"], np.float32)
    ix = np.arange(len(X))
    for k in range(len(M["feature"])):
        node = np.zeros(len(X), np.int64)
        for _ in range(M["depth"] + 1):
            f = M["feature"][k][node]
            go = X[ix, np.maximum(f, 0)] < M["threshold"][k][node]
            node = np.where(f < 0, node, np.where(go, M["left"][k][node], M["right"][k][node]))
        acc = (acc + M["value"][k][node]).astype(np.float32)
    return acc


def sigmoid(m):
    return 1.0 / (1.0 + np.exp(-np.asarray(m, np.float64)))


def curve(T, idx, prob):
    """P(start radius > R) at each threshold (n, 11; NaN where there is none) of the tracks idx; prob(X) -> P."""
    S = np.full((len(idx), T["x_R"].shape[1]), np.nan)
    for j in range(S.shape[1]):
        ok = np.isfinite(T["x_R"][idx, j])
        if ok.any():
            S[ok, j] = prob(threshold_matrix(T, idx[ok], T["x_R"][idx[ok], j]))
    return S


# ---------------------------------------------------------------- run ----
def provenance():
    """The source: the lane job's frozen tree state, or the working tree's commit outside the lane."""
    job = os.environ.get("SP_JOB_DIR")
    if job and (Path(job) / "launch.json").exists():
        L = json.load(open(Path(job) / "launch.json"))
        ts = L.get("tree_state", {})
        return {"repository": "ngtagger-train-spixbits", "commit": ts.get("commit"), "branch": ts.get("branch"), "tree_state": ts.get("state"),
                "modified_files": ts.get("modified_files"), "lane_job": os.environ.get("SP_JOB_ID"), "manifest_hash": L.get("manifest_hash")}
    git = lambda *c: subprocess.run(["git", "-C", str(HERE), *c], capture_output=True, text=True).stdout.strip()    # noqa: E731
    return {"repository": "ngtagger-train-spixbits", "commit": git("rev-parse", "HEAD"), "branch": git("branch", "--show-current"),
            "tree_state": "this file modified against the commit" if git("status", "--porcelain", "--", str(Path(__file__).resolve())) else "this file as committed",
            "lane_job": None}


def free_gb(p):
    st = os.statvfs(p)
    return st.f_bavail * st.f_frsize / 2 ** 30


def run_one(q, a):
    name = SCENARIOS[q]
    work = Path(a.work) / q
    work.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    T = load(name, a.files, a.root_suffix)
    ok = np.isfinite(T["x_t"])
    train_ev, val_ev = ~T["_test"] & ~T["_val"], T["_val"]
    tr, va = np.flatnonzero(ok & train_ev), np.flatnonzero(ok & val_ev)
    log(f"{q} ({name}): {len(T['x_t'])} tracks loaded, {len(tr)} training, {len(va)} validation ({time.time() - t0:.0f} s)")
    losses, boosters = {}, {}
    for t in range(a.trials):
        boosters[t], losses[t] = SR.fit("cumulative", T, tr, va, t)
        boosters[t].save_model(str(work / f"trial{t}.json"))
        log(f"{q} trial {t}: validation log loss {losses[t]:.5f} ({time.time() - t0:.0f} s)")
    best = min(losses, key=losses.get)
    b = boosters[best]                  # the trained object: its configuration carries the training depth conifer records
    # the best trial's own training entries (its thinning), for the counts and the conifer-against-booster check
    sel = np.zeros(len(T["x_t"]), bool)
    sel[tr] = True
    X, y, w, _ = SR.cumulative_rows(T, sel, thin_seed=1000 + best)
    rng = np.random.default_rng(20261121)
    chk = np.sort(rng.choice(len(X), min(a.check_entries, len(X)), replace=False))
    Xc = X[chk]
    n_entries, w_sum, pos_frac = int(len(X)), float(w.sum()), float(np.sum(w * y) / w.sum())
    del X, y, w
    meta = model_meta(q, name, T, tr, va, train_ev, val_ev, losses, best, n_entries, w_sum, pos_frac, a.inputs_25_27)
    p, check = export(b, Xc, work, q, meta, Path(a.out))
    log(f"{q}: {p} written; conifer against the booster max |d| {check['conifer_vs_booster_max_abs']:.3g} "
        f"(relative {check['conifer_vs_booster_max_rel']:.3g}), float emulation against conifer {check['emulation_vs_conifer_max_abs']:.3g}")
    fig = figure(T, boosters, best)
    log(f"{q}: test figure {fig['head']['value']:.3f} +- {fig['head']['sd']:.3f} (|d0|/sigma {fig['abs_d0_over_sigma']['value']:.3f})")
    parity_piece(T, p, work)
    rec = {"quantization_scenario": q, "registry_key": name, "detector_scenario": MASK, "collection": COLLECTION, "model": str(p),
           "sha256": digest(p, "sha256"), "md5": digest(p, "md5"), "files": list(a.files), "root_suffix": a.root_suffix, "inputs_25_27": a.inputs_25_27,
           "training": meta["training"], "trials": meta["trials"],
           "conifer_check": check, "test_figure": fig, "source": provenance(), "seconds": round(time.time() - t0, 1)}
    (work / "record.json").write_text(json.dumps(rec, indent=1))
    log(f"{q}: done ({time.time() - t0:.0f} s)")


def model_meta(q, name, T, tr, va, train_ev, val_ev, losses, best, n_entries, w_sum, pos_frac, inputs_25_27):
    names = feature_names()
    trials = {"trials": len(losses), "validation_log_loss": {str(k): v for k, v in losses.items()}, "best_trial": int(best),
              "validation_log_loss_sd": float(np.std(list(losses.values())))}
    training = {"n_events": int(len(np.unique(T["key"][train_ev]))), "n_tracks": int(train_ev.sum()), "n_tracks_with_particle": int(len(tr)),
                "n_entries_best_trial": n_entries, "weight_sum_best_trial": w_sum, "weighted_share_beyond_R": pos_frac,
                "n_validation_events": int(len(np.unique(T["key"][val_ev]))), "n_validation_tracks_with_particle": int(len(va)),
                "n_test_events": int(len(np.unique(T["key"][T["_test"]])))}
    return {
        "form": "reduced cumulative",
        "quantization_scenario": q, "registry_key": name, "detector_scenario": MASK, "collection": COLLECTION,
        "output": "ln(r / cm) of the start radius at the quantile levels; the floor is ln(R_FLOOR)",
        "outputs": {"head_startLo": 0.16, "head_startMed": 0.5, "head_startHi": 0.84},
        "n_features": len(names), "feature_names": names,
        "track_input_names": head_input_names() + ["abs_d0", "abs_d0_over_sigma_d0"],
        "missing": MISSING,
        "missing_rule": "every non-finite input is -999 (ln(r / R) of a slot without a crossing included); the 38 head inputs carry "
                        "-999 for a missing value as the heads do",
        "inputs": {
            "0-37": f"the 38 head inputs (inputs 25-27, {inputs_25_27}: {INPUTS_25_27[inputs_25_27]})",
            "38": "|d0| of the SmartPixels refit track (cm)",
            "39": "|d0| / max(sigma(d0), 1e-6), sigma(d0) = sqrt of the refit covariance's d0 entry (computed in double, stored float)",
            "40-45": "per crossed active surface j = 1..6 in ascending crossing radius r_j: ln(r_j / R) (double, stored float); -999 if fewer "
                     "than j surfaces are crossed",
            "46": "ln R (double, stored float)",
            "47": "crossed surfaces with r_j < R",
            "48": "crossed surfaces with r_j < R without an accepted hit: equal to input 47 (no per-surface inputs: no hit is known)",
            "49": "accepted hits inside R: always 0", "50": "accepted hits outside R: always 0"},
        "thresholds": {"fixed": list(D.FIXED_THRESHOLDS),
                       "then": "the track's own crossing radii r_1 < ... (up to N_SLOTS), each one a threshold; NaN-padded slots are not evaluated"},
        "crossings": "displacement.crossings(tanL, z0) of the SmartPixels refit track: z(r) = z0 + tanL r; barrel layer k (k = 1..4, active) "
                     "crossed at R_BARREL[k] if |z0 + tanL R_BARREL[k]| <= Z_BARREL; disc k crossed at r = (sign(tanL) Z_DISC[k] - z0) / tanL "
                     "if R_DISC[0] <= r <= R_DISC[1]; the crossings sorted by radius (stable, barrel layers 1-4 before discs 1-4 at equal "
                     "radius), the first N_SLOTS kept",
        "quantiles": list(D.QUANTILES), "R_FLOOR": D.R_FLOOR, "R_MAX": D.R_MAX, "R_BARREL": D.R_BARREL.tolist(), "Z_BARREL": D.Z_BARREL,
        "Z_DISC": D.Z_DISC.tolist(), "R_DISC": list(D.R_DISC), "N_SLOTS": D.N_SLOTS,
        "evaluation": "margin = float32 init_predict + float32 leaf values accumulated in tree order (conifer BDT<float, float>), split "
                      "x < threshold; P(start radius > R) = 1 / (1 + exp(-margin)) (double)",
        "readout": "displacement.start_quantiles: the thresholds in ascending order (absent ones at R_MAX with P = 0), then a last point at "
                   "R_MAX with P = 0; S = the running minimum of P along them, F = 1 - S; for each level q the first point j with F >= q: "
                   "j = 0 gives ln R_FLOOR, otherwise ln r = ln R_(j-1) + w (ln R_j - ln R_(j-1)), w = clip((q - F_(j-1)) / "
                   "max(F_j - F_(j-1), 1e-12), 0, 1)",
        "monotone_constraint": {"feature": len(names) + LN_R, "name": "ln_R", "direction": -1},
        "recipe": {"source": "eval_refitq/spixbits/start_radius_q.py (start_radius.fit, cumulative form)", "xgboost": dict(SR.XGB),
                   "rounds": SR.ROUNDS, "objective": "binary:logistic", "prompt_thinning": f"r < {D.R_FLOOR} cm: one in {SR.PROMPT_KEEP}, "
                   f"weight {SR.PROMPT_KEEP} (seed 1000 + trial)", "trials": "trial 0 deterministic; others subsample 0.8 and "
                   "colsample_bynode 0.8, seed = trial; the best by validation log loss"},
        "training": training, "trials": trials,
    }


def digest(path, algo):
    return hashlib.new(algo, open(path, "rb").read()).hexdigest()


def export(b, Xc, work, q, meta, out):
    """The booster as conifer JSON with the "start_radius" block, checked against the booster and the float emulation."""
    import conifer
    import conifer.backends.cpp.writer as W
    import xgboost as xgb
    W._json_include = lambda: f"-I{os.environ.get('JSON_ROOT', '/opt/homebrew/include')}"
    cfg = conifer.backends.cpp.auto_config()
    cfg["OutputDir"] = str(work / "conifer_build")
    cfg["Precision"] = "float"
    cm = conifer.converters.convert_from_xgboost(b, cfg)
    cm.compile()
    pc = cm.decision_function(Xc).ravel().astype(np.float64)
    pb = b.predict(xgb.DMatrix(Xc), output_margin=True).astype(np.float64)
    tmp = work / "conifer_save.json"
    cm.save(str(tmp))
    m = json.loads(tmp.read_text())
    assert m["n_features"] == meta["n_features"] and m["n_trees"] == SR.ROUNDS and m["max_depth"] == SR.XGB["max_depth"], (m["n_trees"], m["max_depth"])
    m.pop("config")                                  # as the 48 head files: no local build path, user or host name in a shipped model file
    for md in m.get("metadata", []):
        md.pop("user", None), md.pop("host", None)
    m["metadata"] = m.get("metadata", []) + [{"converted_by": "eval_refitq/spixbits/start_radius_q.py", "time": time.strftime("%Y-%m-%dT%H:%M:%S")}]
    m["start_radius"] = meta
    p = out / "SmartPixels" / COLLECTION / MASK / q / "start_radius.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".tmp").write_text(json.dumps(m))
    os.replace(p.with_suffix(".tmp"), p)
    tmp.unlink()
    pe = margin_f32(read_model(p), Xc).astype(np.float64)
    d = np.abs(pc - pb)
    rel = d / np.maximum(1.0, np.abs(pb))
    check = {"n_training_entries": int(len(Xc)), "conifer_vs_booster_max_abs": float(d.max()), "conifer_vs_booster_max_rel": float(rel.max()),
             "material": bool(rel.max() > 1e-5), "emulation_vs_conifer_max_abs": float(np.abs(pe - pc).max()),
             "margin_range": [float(pb.min()), float(pb.max())],
             "what": "conifer C++ backend (float) against booster.predict(output_margin=True) on training entries of the best trial "
                     "(a seeded random sample); material if |d| > 1e-5 x max(1, |margin|); the emulation is margin_f32 on the written file"}
    return p, check


def figure(T, boosters, best):
    """The head-level figure on the TEST events (start_radius.figures): produced beyond the first crossed surface,
    efficiency at 10 % of the background "0.1 cm to the first surface"; event bootstrap (200) of the best trial, and the
    spread over the trials."""
    import xgboost as xgb
    idx = np.flatnonzero(T["_test"])
    r1 = np.where(np.isfinite(T["x_r1"][idx]), T["x_r1"][idx], D.R_MAX)
    base = {"r": np.nan_to_num(T["x_r_prod"][idx], nan=-1.0), "has": np.isfinite(T["x_r_prod"][idx]), "t": T["x_t"][idx], "r1": r1,
            "absd0": T["x_absd0"][idx], "sig": T["x_sig"][idx], "k0s": T["x_k0s"][idx], "eta": T["b_eta"][idx]}
    s1x = threshold_matrix(T, idx, r1)
    per_trial, full = [], None
    for t, b in boosters.items():
        prob = lambda X: b.predict(xgb.DMatrix(X))    # noqa: E731
        Q = D.start_quantiles(curve(T, idx, prob), T["x_R"][idx])
        s1 = np.where(np.isfinite(T["x_r1"][idx]), prob(s1x), 0.0)
        F = SR.figures(dict(base, Q=Q, s1=s1), np.ones(len(idx)))
        per_trial.append(F[FIGURE])
        if t == best:
            full, s1_best, sig = F, s1, F[FIGURE_SIG]
    has, r = base["has"], base["r"]
    sg, bg = has & (r > r1), has & (r >= 0.1) & (r <= r1)
    ev, inv = np.unique(T["key"][idx], return_inverse=True)
    assert abs(SR.weff(s1_best, sg, bg, np.ones(len(idx)), 0.10) - full[FIGURE]) < 1e-12
    rng = np.random.default_rng(5)
    reps = {"head": [], "sig": []}
    for _ in range(SR.N_BOOT):
        w = np.bincount(rng.integers(0, len(ev), len(ev)), minlength=len(ev))[inv].astype(float)
        reps["head"].append(SR.weff(s1_best, sg, bg, w, 0.10)), reps["sig"].append(SR.weff(base["sig"], sg, bg, w, 0.10))
    bo, tr_sd = float(np.std(reps["head"])), float(np.std(per_trial))
    return {"what": "efficiency for tracks produced beyond the first crossed surface at 10 % of the background produced between 0.1 cm "
                    "and the first surface (start_radius.figures key '" + FIGURE + "'), test events, the best trial",
            "n_test_tracks": int(len(idx)), "n_test_events": int(len(ev)), "n_signal": int(sg.sum()), "n_background": int(bg.sum()),
            "head": {"value": float(full[FIGURE]), "boot_sd": bo, "trial_sd": tr_sd, "sd": float(np.hypot(bo, tr_sd)), "per_trial": per_trial},
            "abs_d0_over_sigma": {"value": float(sig), "boot_sd": float(np.std(reps["sig"]))}, "all_figures_best_trial": full}


def parity_piece(T, p, work):
    """Every track of AAAA file 5 with the written model's float evaluation (margin_f32)."""
    M = read_model(p)
    idx = np.flatnonzero(T["file"] == PARITY_FILE)
    R = T["x_R"][idx]
    m = np.full(R.shape, np.nan, np.float32)
    Xthr = np.full(R.shape + (11,), np.nan, np.float32)
    for j in range(R.shape[1]):
        ok = np.isfinite(R[:, j])
        X = threshold_matrix(T, idx[ok], R[ok, j])
        m[ok, j] = margin_f32(M, X)
        Xthr[ok, j] = X[:, N_TRACK:]
    P = sigmoid(m)
    out = {"run": T["run"][idx], "lumi": T["lumi"][idx], "event": T["event"][idx], "track": T["track"][idx].astype(np.int32),
           "x_track": T["x_track"][idx], "tanL": T["tanL"][idx], "z0": T["z0"][idx], "refit": T["refit"][idx], "thresholds": R,
           "threshold_inputs": Xthr, "margin": m, "P": P, "lnr": D.start_quantiles(P, R)}
    np.savez_compressed(work / "parity_piece.npz", model_sha256=np.array(digest(p, "sha256")), **out)


def run(a):
    if free_gb(Path.home()) < MIN_FREE_GB:
        raise SystemExit(f"internal disk below {MIN_FREE_GB} GB free")
    for q in a.scen:
        run_one(q, a)


# ---------------------------------------------------------------- finish ----
PARITY_WHAT = """Parity reference for the C++ start-radius head (start_radius_q.py): every track of detector scenario AAAA, TTbar file 5
of the replay scan (all events, in the scan's order), per quantization scenario under the key prefix "<quantization scenario>/":
  run, lumi, event (int64), track (int32: index of the track along axis 1 of its event)
  x_track (n, 40) float32: the 38 head inputs, |d0|, |d0| / max(sigma(d0), 1e-6), -999 where missing (the model's inputs 0-39)
  tanL, z0 (n,) float64: of the quantization scenario's refit track (stored float32), what the crossings are computed from
  refit (n,) bool: a refit was performed (otherwise the SmartPixels track is the OT track)
  thresholds (n, 11) float64: R [cm] evaluated: 0.01, 0.03, 0.1, 0.3, 1, then the crossing radii ascending; NaN = none
  threshold_inputs (n, 11, 11) float32: the model's inputs 40-50 at each threshold (six ln(r_j / R), ln R, four counts), -999 rule;
      NaN where there is no threshold
  margin (n, 11) float32: the conifer float evaluation (float32 accumulation in tree order from the float32 init)
  P (n, 11) float64: 1 / (1 + exp(-margin)), NaN where there is no threshold
  lnr (n, 3) float64: displacement.start_quantiles(P, thresholds) at 0.16 / 0.5 / 0.84: ln(r / cm) of head_startLo / Med / Hi
  model_sha256: the sha256 of the model file the outputs were computed with
feature_names: the model's 51 inputs."""


def finish(a):
    out = Path(a.out)
    recs = {}
    for q in SCENARIOS:
        f = Path(a.work) / q / "record.json"
        if f.exists():
            recs[q] = json.load(open(f))
    assert recs, "no finished quantization scenario"
    arrays = {"what": np.array(PARITY_WHAT), "feature_names": np.array(feature_names())}
    for q, rec in recs.items():
        Z = np.load(Path(a.work) / q / "parity_piece.npz")
        p = out / "SmartPixels" / COLLECTION / MASK / q / "start_radius.json"
        assert str(Z["model_sha256"]) == rec["sha256"] == digest(p, "sha256"), f"{q}: the model file changed since its run"
        arrays.update({f"{q}/{k}": Z[k] for k in Z.files})
    np.savez_compressed(out / "start_radius_parity_AAAA_f05.npz.tmp.npz", **arrays)
    os.replace(out / "start_radius_parity_AAAA_f05.npz.tmp.npz", out / "start_radius_parity_AAAA_f05.npz")
    man_path = out / "MANIFEST.json"
    man = json.load(open(man_path))
    before = {k: json.dumps(v, sort_keys=True) for k, v in man["models"].items() if not k.endswith("/start_radius.json")}
    for q, rec in recs.items():
        tr = rec["training"]
        man["models"][f"SmartPixels/{COLLECTION}/{MASK}/{q}/start_radius.json"] = {
            "sha256": rec["sha256"], "md5": rec["md5"], "n_trees": SR.ROUNDS, "n_features": len(feature_names()),
            "collection": COLLECTION, "detector_scenario": MASK, "quantization_scenario": q, "registry_key": rec["registry_key"],
            "head": "start_radius", "form": "reduced cumulative", "metadata": "inside the model file, key \"start_radius\"",
            "inputs_25_27": rec.get("inputs_25_27", "replay"),
            "inputs_definition": INPUTS_25_27[rec.get("inputs_25_27", "replay")] + "; then |d0|, |d0| / sigma(d0) and the 11 threshold inputs "
                                 "(the model file's \"start_radius\" block); every non-finite input -999",
            "real_refits": True,
            "training": {"sample": "enlarged prompt sample: canon_v5 TTbar files 1-3, 5, 7-10 and H->tautau files 1-5, 7, 8 "
                                   f"({tr['n_events']} training events)", "events": tr, "trials": rec["trials"],
                         "recipe": "start_radius_q.py (start_radius.py's cumulative form, reduced: XGBoost hist, depth 4, 150 rounds, "
                                   f"falling with ln R; best of {rec['trials']['trials']} trials by validation log loss)"},
            "conifer_vs_booster_max_abs": rec["conifer_check"]["conifer_vs_booster_max_abs"],
            "conifer_vs_booster_max_rel": rec["conifer_check"]["conifer_vs_booster_max_rel"],
            "conifer_check": rec["conifer_check"],
            "test_figure": {k: rec["test_figure"][k] for k in ("what", "head", "abs_d0_over_sigma", "n_test_events", "n_test_tracks")},
            "parity": "start_radius_parity_AAAA_f05.npz",
            "source": dict(rec["source"], file="eval_refitq/spixbits/start_radius_q.py", record=str(Path(a.work) / q / "record.json"))}
    after = {k: json.dumps(v, sort_keys=True) for k, v in man["models"].items() if not k.endswith("/start_radius.json")}
    assert after == before, "an existing manifest entry would change"
    man_path.with_suffix(".tmp").write_text(json.dumps(man, indent=1))
    os.replace(man_path.with_suffix(".tmp"), man_path)
    log(f"manifest: {len(recs)} start-radius entries beside {len(before)} others; parity reference of {sorted(recs)} written")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("job", choices=("run", "finish"))
    ap.add_argument("--scen", nargs="+", default=list(SCENARIOS), choices=list(SCENARIOS))
    ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("--files", type=int, nargs="+", default=list(SCAN_FILES) + list(FURTHER_FILES), help="development only")
    ap.add_argument("--check-entries", type=int, default=20000)
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--work", default=str(WORK))
    ap.add_argument("--root-suffix", default="", help="read the regenerated replay scans <scan root><suffix>")
    ap.add_argument("--inputs-25-27", default="replay", choices=tuple(INPUTS_25_27))
    a = ap.parse_args()
    {"run": run, "finish": finish}[a.job](a)


if __name__ == "__main__":
    main()
