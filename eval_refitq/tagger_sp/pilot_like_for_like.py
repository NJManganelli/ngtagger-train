"""Like-for-like inputs of the quantization scenarios stored simultaneously in the CMSSW nano (doc-archive/
four-variant-embedding/PLAN.md section 5 item 3, with section 4 "Head level / Against the Python route", the decision of
2026-11-21 item 3 and the rulings of 2026-11-21). The same builder (ngtagger.data.nano.load_jets with the pilot's
"candmva" groups, then features.build_features, as build.build_jets calls them on the slim tier) is fed
  (a) from the CMSSW slim sets: pilot_override.CMSSWSetOverride, the stored set L1TSmartPixelsTrack<Q>;
  (b) from the Python replay re-run on the pilot's own study tier: pilot_python_override.PythonRouteOverride, with the
      Python heads and start-radius models;
and the two builds are compared per constituent (both come from the same tagger file, so jets and constituents align).

Per quantization scenario (AAAA, the pilot's files; pass criteria pre-declared in PLAN.md):
- denominator: constituents with a track whose track chose the same clusters on both sides (the replay's `same`, and
  refitted on both sides or on neither); the others are counted and listed; more than 1 % of them is material;
- track quantities: |delta| <= 0.01 sigma (the CMSSW sigma) for each of the parameters the builder is fed (rInv, tanL,
  z0, d0), for >= 99 % of the denominator (material);
- candidate dxy and z0 codes identical, except where a code boundary lies between the two values: a code change of the
  encoding (quant_shift.dxy_code / z0_code) between the two values' track words; the share of such codes reported,
  material above 1 %;
- heads and start radius, section 4 "against the Python route": the inputs compared first (the CMSSW inputs rebuilt
  with the Python feature builder from the stored slim-set columns, as spixbits/cmssw_heads_implementation.py does: the
  pilot's tiers carry no TEST-ONLY input columns); constituents whose inputs are bit-identical in float32: outputs
  |delta| <= 1e-5 (material); the others' differences attributed to the named inputs that differ (reported); the share
  with any output |delta| > 1e-3 reported, material above 2 % for the trunc scenarios; for notruncfloat (full-precision
  chain against the stored-precision replay) the head comparison is reported only, against the measured floor 5.2 %.

  python pilot_like_for_like.py [--files 1 2 ...] [--scenarios notruncfloat ...] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time

PILOT = "/Volumes/WDMac/smartpixels_scratch/quant_pilot"
OUT_DEFAULT = f"{PILOT}/like_for_like"
# the pilot driver's environment (pilot_cmssw.sh), set before common is imported
ENV = {"TAGGER_SP_TIER": "slim", "TAGGER_SP_COLLECTION": "prompt", "TAGGER_SP_CANDIDATES": "reencoded",
       "TAGGER_SP_PARAM_DIR": f"{PILOT}/tagger/param", "TAGGER_SP_OUT": f"{OUT_DEFAULT}/tagger_sp_out",
       "START_RADIUS_SLIM_DIR": f"{OUT_DEFAULT}/none"}
for _k, _v in ENV.items():
    if os.environ.get(_k, _v) != _v:
        raise SystemExit(f"{_k}={os.environ[_k]!r}: this check runs with {_v!r}")
    os.environ[_k] = _v
if os.environ.get("TAGGER_SP_CMSSW_SET") or os.environ.get("TAGGER_SP_QUANT"):
    raise SystemExit("unset TAGGER_SP_CMSSW_SET / TAGGER_SP_QUANT: the scenario is given to the overrides")

import awkward as ak  # noqa: E402
import numpy as np  # noqa: E402
import uproot  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import pilot_override  # noqa: E402
import pilot_python_override as PPO  # noqa: E402
import quant_shift  # noqa: E402

from ngtagger.data.features import build_features  # noqa: E402
from ngtagger.data.labels import label_jets  # noqa: E402
from ngtagger.data.nano import load_jets  # noqa: E402
from ngtagger.train import trackmva as tm  # noqa: E402

sys.path.insert(0, os.path.join(HERE, os.pardir, "spixbits"))
import cmssw_heads_implementation as CHI  # noqa: E402  (module level: numpy / awkward only)
import heads as HD  # noqa: E402  (Heads.from_npz / margins: the diagnostic of the rebuilt CMSSW inputs)

FILES = (1, 2, 3, 5, 7, 8, 9, 10)
SCENARIOS = ("notruncfloat", "truncfloat", "trunc4744", "trunc4444")
REGISTRY = {"notruncfloat": "implemented_now", "truncfloat": "network_float", "trunc4744": "up_y_7b",
            "trunc4444": "alloc_4444"}
MASK = "AAAA"
GROUPS = C.VARIANTS["candmva"]
assert GROUPS == ["baseline", "trackheads", "trackstartr"], GROUPS
HEADS_NPZ = "/Volumes/WDMac/smartpixels_scratch/spixbits/heads_retrained_per_quantization_prompt_enlarged_cmsswdef/models"
PARAMS = ("rInv", "tanL", "z0", "d0")
PIDX = {"rInv": 0, "phi": 1, "tanL": 2, "z0": 3, "d0": 4}
HEAD_X = [f"trkhead_{h}" for h in ("clean", "d0", "z0", "tanl", "rinv", "phi")]
START_X = ["trkdisp_sr_lo", "trkdisp_sr_med", "trkdisp_sr_hi"]
FLOOR_NOTRUNCFLOAT = 0.052


def log(*a):
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30
    print(time.strftime("%H:%M:%S"), f"[{rss:.2f} GB]", *a, flush=True)


def tagger_file(n):
    return f"{PILOT}/production/prod_f{n:02d}/prod_f{n:02d}_tagger_{MASK}.root"


class Recording:
    """The override as load_jets sees it, keeping the per-track columns it supplied."""

    def __init__(self, ov):
        self.ov, self.fields, self.cols = ov, ov.fields, None
        self.cand_from_track, self.encode_candidate = ov.cand_from_track, ov.encode_candidate

    def columns(self, files, counts, max_events=None):
        self.cols = self.ov.columns(files, counts, max_events)
        return self.cols


def build(fn, override):
    """build.build_jets' calls, without the cache: load_jets with the candmva groups, label_jets, build_features."""
    rec = Recording(override)
    jets, const, gen = load_jets([fn], n_const=C.N_CONST, feature_groups=GROUPS, jet_table=C.JET_TABLE,
                                 link_table=C.LINK_TABLE, cand_table=C.CAND_TABLE, link_cand_table=C.LINK_CAND_TABLE,
                                 track_table=C.TRACK_TABLE, trackmva_model=None, track_override=rec)
    _, _, _, keep = label_jets(jets, gen, max_dr=0.4)
    X, names = build_features(jets, const, n_const=C.N_CONST, feature_groups=GROUPS)
    nj = ak.to_numpy(ak.num(jets.pt, axis=1))
    l1 = ak.to_numpy(ak.fill_none(ak.pad_none(ak.flatten(const["l1TrackIdx"], axis=1), C.N_CONST, axis=1, clip=True), -1))
    return {"X": X, "names": names, "keep": ak.to_numpy(ak.flatten(keep)), "entry": np.repeat(np.arange(len(nj)), nj),
            "jet_in_event": np.concatenate([np.arange(k) for k in nj]) if len(nj) else np.zeros(0, int),
            "l1": l1.astype(np.int64), "cols": rec.cols, "ov": override}


def cmssw_inputs(fn, q):
    """The 38 head inputs of the CMSSW set from its stored columns (cmssw_heads_implementation.py's construction): the OT
    columns of L1TTrack, the set's track columns, the seven hit aggregates and inputs 25-27 ("hitsum") from the set's
    columns (notruncfloat: from the refit-hit table), input 28 -999. Also the input names."""
    t = uproot.open(fn)["Events"]
    keys = set(t.keys())
    A = t.arrays(list(dict.fromkeys(tm.nano_branches(keys, C.FAMILY, "", False))))
    base, ntrk = tm.tracks_from_batch(A, C.FAMILY, "", False, False)
    tab = C.TRACK_TABLE + pilot_override.SETS[q]
    flat = lambda c: ak.to_numpy(ak.flatten(t[c].array()))  # noqa: E731
    T = {k: v for k, v in base.items() if k.startswith("b_")}
    T.update({"r_" + c: flat(f"{tab}_{c}").astype(np.float64) for c in tm.REFIT_COLS})
    n = len(T["r_pt"])
    if q == "notruncfloat":
        hn = "L1TSmartPixelsRefitHit"
        H = t.arrays([f"{hn}_{c}" for c in tm.HIT_COLS])
        nh = ak.to_numpy(ak.num(H[f"{hn}_trackIdx"]))
        off = np.concatenate([[0], np.cumsum(ntrk)[:-1]])
        g = np.repeat(off, nh) + ak.to_numpy(ak.flatten(H[f"{hn}_trackIdx"])).astype(np.int64)
        hits = {c: ak.to_numpy(ak.flatten(H[f"{hn}_{c}"])) for c in tm.HIT_COLS if c != "trackIdx"}
        T.update(tm.hit_aggregates({c: v.astype(np.float64) for c, v in hits.items()}, g, n))
        tot = CHI.hitsum(hits, g, n)
    else:
        T.update({h: flat(f"{tab}_{c}").astype(np.float64) for h, c in CHI.SLIM_AGG.items()})
        tot = {c: flat(f"{tab}_spixChi2Inc{c}TotHitSum") for c in CHI.TOT}
    refit = T["r_spixRefitPerformed"] > 0
    for c in CHI.TOT:
        T[f"r_spixChi2Inc{c}Tot"] = np.where(refit, tot[c].astype(np.float64), T[f"r_spixChi2Inc{c}Tot"])
    T["r_spixChi2ITAtOT"] = np.full(n, quant_shift.MISSING)
    T["b_nmiss_interior"] = base["b_nmiss_interior"]
    return quant_shift.matrix(T, "refit"), list(tm.features(T, "refit")), T["r_d0"]


# ------------------------------------------------------------------ code boundaries
def _changes(codes):
    return np.concatenate([[0], np.cumsum(codes[1:] != codes[:-1])])


Z0_WORDS = np.arange(-2048, 2048)
Z0_CHG = _changes(quant_shift.z0_code((Z0_WORDS + 0.5) * quant_shift.Z0_WORD_CM))
D0_ABS = np.arange(0, 4097)                            # |hwD0| of a 13-bit word (-4096 ... 4095)
D0_CHG = _changes(quant_shift.dxy_code(np.where(D0_ABS < 4096, (D0_ABS + 0.5), -4096 + 0.5) / quant_shift.D0_WORD_PER_CM))


def z0_word(z0):
    return np.clip(np.floor(np.asarray(z0, np.float64) / quant_shift.Z0_WORD_CM), -2048, 2047).astype(np.int64)


def d0_word(d0):
    return np.clip(np.floor(np.asarray(d0, np.float64) * quant_shift.D0_WORD_PER_CM), -4096, 4095).astype(np.int64)


def boundary_between_z0(za, zb):
    """A z0 code change between the two values' track words (the code is monotone in the word)."""
    wa, wb = z0_word(za), z0_word(zb)
    return Z0_CHG[np.minimum(wa, wb) + 2048] != Z0_CHG[np.maximum(wa, wb) + 2048]


def boundary_between_dxy(da, db):
    """A dxy code change anywhere between the two values: the code is a function of |hwD0|, so the words between the two
    values map to the |hwD0| interval [lo, hi] (containing 0 when the words change sign)."""
    ka, kb = d0_word(da), d0_word(db)
    k0, k1 = np.minimum(ka, kb), np.maximum(ka, kb)
    lo = np.where(k0 >= 0, k0, np.where(k1 <= 0, -k1, 0))
    hi = np.where(k0 >= 0, k1, np.where(k1 <= 0, -k0, np.maximum(-k0, k1)))
    return D0_CHG[lo] != D0_CHG[hi]


# ------------------------------------------------------------------ attribution of output differences
def heads_out(model, X, d0):
    m = model.margins(X, d0)
    return np.column_stack([1 / (1 + np.exp(-m[:, 0])), m[:, 1:]])


def attribute_heads(model, Xa, Xb, d0a, d0b, rows):
    """Per row (a track): for each of the 38 inputs, does putting side (a)'s value into side (b)'s inputs, alone, move a
    head output by more than 1e-3; column 39: does side (a)'s d0 alone (the prompt / displaced window) do so."""
    out = np.zeros((len(rows), 39), bool)
    if not len(rows):
        return out
    xa, xb, db = Xa[rows], Xb[rows], d0b[rows]
    base = heads_out(model, xb, db)
    k, j = np.nonzero(xa != xb)
    if len(k):
        Xs = xb[k].copy()
        Xs[np.arange(len(k)), j] = xa[k, j]
        out[k, j] = (np.abs(heads_out(model, Xs, db[k]) - base[k]) > 1e-3).any(1)
    out[:, 38] = (np.abs(heads_out(model, xb, d0a[rows]) - base) > 1e-3).any(1)
    return out


def attribute_start(P, M, xa, xb, ta, tb, za, zb, rows):
    """The same for the start radius: its 40 inputs, then tanL and z0 (the crossing radii)."""
    out = np.zeros((len(rows), 42), bool)
    if not len(rows):
        return out
    va = np.column_stack([xa[rows].astype(np.float64), ta[rows], za[rows]])
    vb = np.column_stack([xb[rows].astype(np.float64), tb[rows], zb[rows]])
    lnr = lambda v: np.nan_to_num(P.python_lnr(M, v[:, :40].astype(np.float32), v[:, 40], v[:, 41], MASK)[0])  # noqa: E731
    base = lnr(vb)
    k, j = np.nonzero(va[:, :40].astype(np.float32) != vb[:, :40].astype(np.float32))
    k2, j2 = np.nonzero(va[:, 40:] != vb[:, 40:])
    k, j = np.concatenate([k, k2]), np.concatenate([j, j2 + 40])
    if len(k):
        Vs = vb[k].copy()
        Vs[np.arange(len(k)), j] = va[k, j]
        out[k, j] = (np.abs(lnr(Vs) - base[k]) > 1e-3).any(1)
    return out


# ------------------------------------------------------------------ one file, one scenario
def compare_file(n, q, heads_cm_model):
    fn = tagger_file(n)
    Ba = build(fn, pilot_override.CMSSWSetOverride(q))
    Bb = build(fn, PPO.PythonRouteOverride(q, mask=MASK))
    names = Ba["names"]
    for k in ("names", "keep", "entry", "l1"):
        if not np.array_equal(Ba[k], Bb[k]):
            raise RuntimeError(f"f{n:02d} {q}: the two builds differ in {k}")
    i = {nm: names.index(nm) for nm in names}
    moved = ["dxy", "z0"] + HEAD_X + START_X
    fixed = [i[nm] for nm in names if nm not in moved]
    if not np.array_equal(Ba["X"][..., fixed], Bb["X"][..., fixed]):
        raise RuntimeError(f"f{n:02d} {q}: features outside dxy, z0, heads and start radius differ between the builds")
    K = Bb["ov"].kept                                   # the replay's arrays in the track table's order
    ntrk = ak.to_numpy(ak.num(uproot.open(fn)["Events"][f"{C.TRACK_TABLE}_l1TrackIdx"].array()))
    toff = np.cumsum(ntrk) - ntrk
    ca, cb = Ba["cols"], Bb["cols"]
    # per constituent
    filled = Ba["X"][..., i["isfilled"]] == 1
    has = filled & (Ba["l1"] >= 0)
    jet, slot = np.nonzero(has)
    row = toff[Ba["entry"][jet]] + Ba["l1"][jet, slot]
    same_pair = K["same"] & (K["refit_py"] == K["refit_cm"])
    r = {"fileno": np.full(len(row), n), "jet": jet, "slot": slot, "row": row, "kept": Ba["keep"][jet],
         "run": K["run"][row].astype(np.int64), "lumi": K["lumi"][row].astype(np.int64),
         "event": K["event"][row].astype(np.int64), "jet_in_event": Ba["jet_in_event"][jet], "itrk": K["itrk"][row],
         "same": same_pair[row], "refit_py": K["refit_py"][row], "refit_cm": K["refit_cm"][row],
         "nacc_py": cb["spixNAcceptedHits"][row].astype(np.int64), "nacc_cm": ca["spixNAcceptedHits"][row].astype(np.int64)}
    sig = np.where(K["sig_cm"] > 0, K["sig_cm"], 1.0)
    for p in PARAMS:
        r[f"dsig_{p}"] = np.abs(ca[p][row].astype(np.float64) - cb[p][row].astype(np.float64)) / sig[row, PIDX[p]]
    r["dsig_phi_route"] = np.abs(K["a_cm"][row, 1] - K["a_py"][row, 1]) / sig[row, 1]   # not fed to the builder
    for c in ("cov_d0_d0", "cov_z0_z0"):
        va, vb = ca[c][row].astype(np.float64), cb[c][row].astype(np.float64)
        r[f"rel_{c}"] = np.abs(va - vb) / np.maximum(np.abs(va), 1e-30)
    # candidate codes: the builder's outputs, and the codes of the fed values
    for side, B, cols in (("a", Ba, ca), ("b", Bb, cb)):
        r[f"dxy_code_{side}"] = np.rint(B["X"][jet, slot, i["dxy"]].astype(np.float64) / quant_shift.DXY_CAND_CM).astype(np.int64)
        r[f"z0_code_{side}"] = np.rint(B["X"][jet, slot, i["z0"]].astype(np.float64) / quant_shift.Z0_CAND_CM).astype(np.int64)
        r[f"dxy_code_fed_{side}"] = quant_shift.dxy_code(cols["d0"][row])
        r[f"z0_code_fed_{side}"] = quant_shift.z0_code(cols["z0"][row])
    r["dxy_boundary"] = boundary_between_dxy(ca["d0"][row], cb["d0"][row])
    r["z0_boundary"] = boundary_between_z0(ca["z0"][row], cb["z0"][row])
    # heads and start radius, as the builder delivers them
    ha = Ba["X"][jet, slot][:, [i[h] for h in HEAD_X]].astype(np.float64)
    hb = Bb["X"][jet, slot][:, [i[h] for h in HEAD_X]].astype(np.float64)
    sa = Ba["X"][jet, slot][:, [i[h] for h in START_X]].astype(np.float64)
    sb = Bb["X"][jet, slot][:, [i[h] for h in START_X]].astype(np.float64)
    r["dhead"], r["dstart"] = np.abs(ha - hb), np.abs(sa - sb)
    r["head_b"] = hb
    r["head_x_matches_cols"] = np.all([np.array_equal(ha[:, k], ca[f][row]) and np.array_equal(hb[:, k], cb[f][row])
                                       for k, f in enumerate(quant_shift.HEAD_FIELDS)])
    # the inputs: the CMSSW set's (rebuilt from its stored columns) against the replay's
    Xcm, in_names, r_d0_cm = cmssw_inputs(fn, q)
    Xpy = K["X_py"]
    diff_in = Xcm != Xpy
    ad0 = np.abs(ca["d0"].astype(np.float64))
    xs_cm = np.column_stack([ad0.astype(np.float32), (ad0 / np.maximum(np.sqrt(ca["cov_d0_d0"].astype(np.float64)), 1e-6))
                             .astype(np.float32)])
    xs_py = Bb["ov"].kept["start_x"][:, 38:]
    diff_start = np.column_stack([diff_in, xs_cm != xs_py, ca["tanL"] != cb["tanL"], ca["z0"] != cb["z0"]])
    r["inputs_identical"] = ~diff_in[row].any(1)
    r["start_inputs_identical"] = ~diff_start[row].any(1)
    r["diff_inputs"] = diff_start[row]                  # 38 head inputs, |d0|, |d0|/sigma(d0), tanL, z0
    va = np.column_stack([Xcm, xs_cm, ca["tanL"], ca["z0"]]).astype(np.float64)[row]
    vb = np.column_stack([Xpy, xs_py, cb["tanL"], cb["z0"]]).astype(np.float64)[row]
    r["rel_inputs"] = (np.abs(va - vb) / np.maximum(np.abs(va), 1e-30)).astype(np.float32)
    # attribution: which single input (side (a)'s value put into side (b)'s inputs) moves an output by > 1e-3
    P = PPO._parity()
    M = P.SQ.read_model(os.path.join(PPO.START_DIR, "SmartPixels", "prompt", MASK, q, "start_radius.json"))
    d0_b = np.where(K["refit_py"], K["a_py"][:, 4], K["ot"]["d0"])
    t_b = np.where(K["refit_py"], K["a_py"][:, 2], K["ot"]["tanL"])
    z_b = np.where(K["refit_py"], K["a_py"][:, 3], K["ot"]["z0"])
    xs_full_cm = P.SQ.missing(np.column_stack([Xcm, xs_cm]).astype(np.float32))
    pick = (r["dhead"] > 1e-3).any(1)
    r["attr_head"] = np.zeros((len(row), 39), bool)     # the 38 inputs, then the window (prompt / displaced by |d0|)
    r["attr_head"][pick] = attribute_heads(heads_cm_model, Xcm, Xpy, r_d0_cm, d0_b, row[pick])
    pick = (r["dstart"] > 1e-3).any(1)
    r["attr_start"] = np.zeros((len(row), 42), bool)    # the 40 inputs, tanL, z0
    r["attr_start"][pick] = attribute_start(P, M, xs_full_cm, Bb["ov"].kept["start_x"], ca["tanL"].astype(np.float64),
                                            t_b, ca["z0"].astype(np.float64), z_b, row[pick])
    # diagnostics of the construction
    ho = heads_out(heads_cm_model, Xcm, r_d0_cm)
    h_stored = np.column_stack([ca[f] for f in quant_shift.HEAD_FIELDS]).astype(np.float64)
    s_rebuilt = P.python_lnr(M, xs_full_cm, ca["tanL"].astype(np.float64), ca["z0"].astype(np.float64), MASK)[0]
    s_stored = np.column_stack([ca[f] for f in pilot_override.START]).astype(np.float64)
    a_cm_study = K["a_cm"][:, [PIDX[p] for p in PARAMS]].astype(np.float32)
    cache = np.load(f"{PILOT}/tagger/{q}/cache/jets/ttbar_{MASK}_f{n:02d}.npz")
    diag = {
        "side_a_equals_pilot_jet_cache": bool([str(x) for x in cache["feature_names"]] == names
                                              and np.array_equal(cache["X"], Ba["X"][Ba["keep"]])),
        "events": int(len(ntrk)),
        "tracks": int(len(Xcm)),
        "rebuilt_cmssw_inputs_heads_within_1e-5rel_of_stored": float(
            (np.abs(ho - h_stored) <= 1e-5 * np.maximum(1, np.abs(h_stored))).all(1).mean()),
        "rebuilt_cmssw_inputs_heads_max_abs_delta": float(np.abs(ho - h_stored).max()),
        "rebuilt_cmssw_inputs_start_within_1e-4_of_stored": float((np.abs(s_rebuilt - s_stored) <= 1e-4).all(1).mean()),
        "rebuilt_cmssw_inputs_start_max_abs_delta": float(np.abs(s_rebuilt - s_stored).max()),
        "tagger_set_params_equal_study_set": float((np.column_stack([ca[p] for p in PARAMS]) == a_cm_study).all(1).mean()),
        "tagger_set_heads_equal_study_set": float((h_stored.astype(np.float32) == K["heads_cm"].astype(np.float32)).all(1).mean()),
        "nonrefit_python_params_differ_from_ot": int(K["nonrefit_a_differs_from_ot"]),
        "builder_codes_equal_fed_codes": bool(all(np.array_equal(r[f"{c}_code_{s}"], r[f"{c}_code_fed_{s}"])
                                                 for c in ("dxy", "z0") for s in ("a", "b"))),
        "builder_heads_equal_override_columns": bool(r["head_x_matches_cols"]),
        # track level (every track of the file), for comparison with the in-job closure
        "track_share_any_head_gt_1e-3": float((np.abs(h_stored - K["heads_py"].astype(np.float32)) > 1e-3).any(1).mean()),
    }
    del r["head_x_matches_cols"]
    return r, diag, in_names


# ------------------------------------------------------------------ the criteria
def q_(v, ps=(0.5, 0.9, 0.99, 1.0)):
    return {f"p{int(p * 100)}" if p < 1 else "max": float(np.quantile(v, p)) for p in ps} if len(v) else {}


def summarize(q, R, in_names, scope):
    sel = R["kept"] if scope == "labelled_jets" else np.ones(len(R["row"]), bool)
    R = {k: v[sel] for k, v in R.items()}
    n_trk = len(R["row"])
    den = R["same"]
    nd = int(den.sum())
    out = {"constituents_with_track": n_trk, "denominator": nd, "excluded": int(n_trk - nd),
           "excluded_share": float((n_trk - nd) / n_trk) if n_trk else float("nan")}
    out["denominator_material_pass"] = bool(out["excluded_share"] <= 0.01)
    # track quantities
    dsig = np.column_stack([R[f"dsig_{p}"] for p in PARAMS])[den]
    out["track_share_all_params_within_0.01_sigma"] = float((dsig <= 0.01).all(1).mean())
    out["track_share_within_0.01_sigma_per_param"] = {p: float((dsig[:, k] <= 0.01).mean()) for k, p in enumerate(PARAMS)}
    out["track_max_delta_sigma_per_param"] = {p: float(dsig[:, k].max()) for k, p in enumerate(PARAMS)}
    out["track_phi_not_fed_share_within_0.01_sigma"] = float((R["dsig_phi_route"][den] <= 0.01).mean())
    out["track_material_pass"] = bool(out["track_share_all_params_within_0.01_sigma"] >= 0.99)
    out["sigma_rel_delta"] = {c: q_(R[f"rel_{c}"][den]) for c in ("cov_d0_d0", "cov_z0_z0")}
    out["accepted_hits_equal_share"] = float((R["nacc_py"][den] == R["nacc_cm"][den]).mean())
    # candidate codes
    codes = {}
    for c in ("dxy", "z0"):
        differ = (R[f"{c}_code_a"] != R[f"{c}_code_b"])[den]
        bnd = R[f"{c}_boundary"][den]
        codes[c] = {"differ": int(differ.sum()), "boundary_between": int(bnd.sum()),
                    "differ_without_boundary": int((differ & ~bnd).sum()),
                    "boundary_between_but_equal": int((bnd & ~differ).sum()),
                    "share_boundary_between": float(bnd.mean()), "share_differ": float(differ.mean())}
    either = (((R["dxy_code_a"] != R["dxy_code_b"]) | (R["z0_code_a"] != R["z0_code_b"]))[den])
    out["codes"] = codes
    out["codes_share_constituents_either_code_differs"] = float(either.mean())
    out["codes_material_pass"] = bool(all(v["differ_without_boundary"] == 0 and v["share_boundary_between"] <= 0.01
                                          for v in codes.values()))
    # heads and start radius
    dh, ds = R["dhead"][den], R["dstart"][den]
    ident, sident = R["inputs_identical"][den], R["start_inputs_identical"][den]
    any_h, any_s = (dh > 1e-3).any(1), (ds > 1e-3).any(1)
    hv = {"share_inputs_bit_identical": float(ident.mean()), "share_start_inputs_bit_identical": float(sident.mean()),
          "identical_inputs_heads_within_1e-5": float((dh[ident] <= 1e-5).all(1).mean()) if ident.any() else float("nan"),
          "identical_inputs_heads_within_1e-5_relative": float(
              (dh[ident] <= 1e-5 * np.maximum(1, np.abs(R["head_b"][den][ident]))).all(1).mean()) if ident.any() else float("nan"),
          "identical_inputs_heads_max_abs_delta": float(dh[ident].max()) if ident.any() else float("nan"),
          "identical_inputs_start_within_1e-5": float((ds[sident] <= 1e-5).all(1).mean()) if sident.any() else float("nan"),
          "identical_inputs_start_within_1e-4": float((ds[sident] <= 1e-4).all(1).mean()) if sident.any() else float("nan"),
          "identical_inputs_start_max_abs_delta": float(ds[sident].max()) if sident.any() else float("nan"),
          "share_any_head_gt_1e-3": float(any_h.mean()), "share_any_start_gt_1e-3": float(any_s.mean()),
          "share_any_head_or_start_gt_1e-3": float((any_h | any_s).mean()),
          "max_abs_delta_heads": q_(dh.max(1)), "max_abs_delta_start": q_(ds.max(1))}
    hv["identical_inputs_count"] = int(ident.sum())
    hv["identical_start_inputs_count"] = int(sident.sum())
    # attribution: the inputs that differ (all of the denominator), and, for the constituents whose outputs differ by
    # more than 1e-3, the single inputs whose side-(a) value alone moves an output of side (b) by more than 1e-3
    dn, rel = R["diff_inputs"][den], R["rel_inputs"][den]
    labels = [f"{k + 1} {nm}" for k, nm in enumerate(in_names)] + ["39 |d0|", "40 |d0|/sigma(d0)", "start tanL", "start z0"]
    hdiff, sdiff = (dh > 1e-5).any(1), (ds > 1e-5).any(1)
    ah, ast = R["attr_head"][den], R["attr_start"][den]
    hlab, slab = labels[:38] + ["window (|d0| prompt / displaced)"], labels
    hv["attribution"] = {
        "inputs_differing_in_denominator": {labels[k]: {"constituents": int(dn[:, k].sum()),
                                                        "rel_delta": q_(rel[dn[:, k], k].astype(np.float64))}
                                            for k in range(len(labels)) if dn[:, k].any()},
        "heads_differ_gt_1e-5": int(hdiff.sum()),
        "heads_differ_gt_1e-5_with_identical_inputs": int((hdiff & ident).sum()),
        "heads_gt_1e-3": int(any_h.sum()),
        "heads_gt_1e-3_attributed_to_single_input": {hlab[k]: int(v) for k, v in enumerate(ah[any_h].sum(0)) if v},
        "heads_gt_1e-3_without_single_input": int((any_h & ~ah.any(1)).sum()),
        "heads_gt_1e-3_attributed_input_rel_delta": q_(rel[any_h][:, :38][ah[any_h][:, :38]].astype(np.float64)),
        "heads_max_abs_delta_nonidentical_inputs": q_(dh[~ident].max(1)),
        "start_differ_gt_1e-5": int(sdiff.sum()),
        "start_differ_gt_1e-5_with_identical_inputs": int((sdiff & sident).sum()),
        "start_gt_1e-3": int(any_s.sum()),
        "start_gt_1e-3_attributed_to_single_input": {slab[k]: int(v) for k, v in enumerate(ast[any_s].sum(0)) if v},
        "start_gt_1e-3_without_single_input": int((any_s & ~ast.any(1)).sum()),
        "start_gt_1e-3_attributed_input_rel_delta": q_(rel[any_s][ast[any_s]].astype(np.float64)),
        "start_max_abs_delta_nonidentical_inputs": q_(ds[~sident].max(1)),
    }
    # bit-identical inputs: outputs within 1e-5 (an empty set is reported as such, the check then holds vacuously)
    ok_h = not ident.any() or hv["identical_inputs_heads_within_1e-5"] == 1.0
    ok_s = not sident.any() or hv["identical_inputs_start_within_1e-5"] == 1.0
    hv["identical_inputs_rule_pass"] = bool(ok_h and ok_s)
    if q == "notruncfloat":
        hv["class"] = ("reported (m): full-precision chain against the stored-precision replay, decision of 2026-11-21 "
                       f"item 3; measured floor {FLOOR_NOTRUNCFLOAT:.3f} (heads), floor + 2 pp = {FLOOR_NOTRUNCFLOAT + 0.02:.3f}")
        hv["heads_above_floor_plus_2pp"] = bool(hv["share_any_head_gt_1e-3"] > FLOOR_NOTRUNCFLOAT + 0.02)
        hv["heads_or_start_above_floor_plus_2pp"] = bool(hv["share_any_head_or_start_gt_1e-3"] > FLOOR_NOTRUNCFLOAT + 0.02)
        hv["material_pass"] = None
    else:
        hv["class"] = ("material: share of constituents with any of the six heads or three start-radius outputs "
                       "|delta| > 1e-3 above 2 % (floor 0 + 2 pp); bit-identical inputs within 1e-5")
        hv["material_pass"] = bool(hv["share_any_head_or_start_gt_1e-3"] <= 0.02 and hv["identical_inputs_rule_pass"])
    out["heads_start"] = hv
    gates = [out["denominator_material_pass"], out["track_material_pass"], out["codes_material_pass"]]
    if hv["material_pass"] is not None:
        gates.append(hv["material_pass"])
    out["verdict"] = "PASS" if all(gates) else "FAIL"
    ex = np.flatnonzero(~den)
    out["excluded_list"] = [{"file": int(R["fileno"][j]), "run": int(R["run"][j]), "lumi": int(R["lumi"][j]),
                             "event": int(R["event"][j]), "jet_in_event": int(R["jet_in_event"][j]), "slot": int(R["slot"][j]),
                             "track": int(R["itrk"][j]), "refit_py": bool(R["refit_py"][j]), "refit_cm": bool(R["refit_cm"][j]),
                             "nacc_py": int(R["nacc_py"][j]), "nacc_cm": int(R["nacc_cm"][j]),
                             "dsig_max": float(max(R[f"dsig_{p}"][j] for p in PARAMS))} for j in ex]
    return out


def git_state():
    import subprocess

    run = lambda *a: subprocess.run(["git", "-C", HERE, *a], capture_output=True, text=True).stdout.strip()  # noqa: E731
    mine = [os.path.join(HERE, f) for f in ("pilot_like_for_like.py", "pilot_python_override.py", "pilot_override.py",
                                             "quant_shift.py", "common.py")]
    return {"commit": run("rev-parse", "HEAD"), "uncommitted": run("status", "--porcelain", "--", *mine)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--files", type=int, nargs="+", default=list(FILES))
    ap.add_argument("--scenarios", nargs="+", default=list(SCENARIOS), choices=SCENARIOS)
    ap.add_argument("--out", default=OUT_DEFAULT)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    tag = "" if (a.files == list(FILES) and a.scenarios == list(SCENARIOS)) else \
        "_f" + "-".join(f"{n:02d}" for n in a.files) + "_" + "-".join(a.scenarios)
    res = {"what": __doc__.split("\n")[0], "mask": MASK, "files": a.files, "groups": GROUPS,
           "route_dir": PPO.ROUTE_DIR, "start_models": PPO.START_DIR, "heads_for_diagnostic": HEADS_NPZ,
           "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "git": git_state(), "scenarios": {}}
    for q in a.scenarios:
        model = HD.Heads.from_npz(os.path.join(HEADS_NPZ, f"{REGISTRY[q]}_{MASK}.npz"), MASK)
        rows, diags, names = [], {}, None
        for n in a.files:
            r, d, names = compare_file(n, q, model)
            rows.append(r)
            diags[f"f{n:02d}"] = d
            log(f"{q} f{n:02d}: {len(r['row'])} constituents with a track, {int(r['same'].sum())} in the denominator")
        R = {k: np.concatenate([x[k] for x in rows]) for k in rows[0]}
        np.savez_compressed(os.path.join(a.out, f"constituents_{q}{tag}.npz"), **R)
        res["scenarios"][q] = {"registry": REGISTRY[q], "per_file_diagnostics": diags,
                               **{s: summarize(q, R, names, s) for s in ("labelled_jets", "all_jets")}}
        s = res["scenarios"][q]["labelled_jets"]
        log(f"{q}: {s['verdict']} (labelled jets): excluded {s['excluded_share']:.4%}, track "
            f"{s['track_share_all_params_within_0.01_sigma']:.4%}, codes dxy {s['codes']['dxy']['share_boundary_between']:.4%} "
            f"z0 {s['codes']['z0']['share_boundary_between']:.4%}, heads/start > 1e-3 "
            f"{s['heads_start']['share_any_head_or_start_gt_1e-3']:.4%}")
    res["peak_rss_gb"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30
    with open(os.path.join(a.out, f"like_for_like{tag}.json"), "w") as f:
        json.dump(res, f, indent=1)
    log("written", os.path.join(a.out, f"like_for_like{tag}.json"))


if __name__ == "__main__":
    main()
