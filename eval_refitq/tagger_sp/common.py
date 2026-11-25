"""Shared definitions of the SmartPixels jet-tagging study (eval_refitq/tagger_sp).

Scenarios = canonical (coopt) nanos: the whole downstream L1 chain (GTT vertex, PF, PUPPI, SC4 NG
jets) is re-emulated from the SmartPixels (SP) tracks of each IT active-layer mask. IIII =
passthrough (SP track == its OT track), i.e. the OT-only baseline through the identical pipeline.
  SP masks (AAAA, AAAI, IAAA): canon_v5 (refit v3: the seedless SmartPixels refit).
  IIII: canon_v4. canon_v5 has no IIII: it carries no refit, so it would equal canon_v4's; canon_v5
  equals canon_v4 bit for bit on every branch that does not depend on the refit (bridge of
  2026-10-21), so both hold the same events.

Samples (PU200): ttbar = spstudy_<mask>_f01..f10_100ev.root (1000 ev),
htt = htt/spstudy_<mask>_htt_f<NN>.root (QQ -> H -> tautau RelVal; every file
file number finished for ALL masks is used -- `study_files` -- so every scenario sees the
same events and adding tau files is a rerun of run_all.sh). Files younger than MIN_AGE_S
are skipped (may still be being copied). build.py freezes the set it used in a per-mask
manifest that train.py reads (files appearing mid-run are ignored until the next rerun).

Truth: the OT track's TP everywhere track truth is needed (user decision): the SP
heads use trackmva refit_truth="otlink"; jet labels come from GenJet / GenVisTau /
prompt GenPart only (framework labels.py), identical in every scenario.

Event split (identical for every mask; events are the same across masks):
  ttbar: 20% of ALL ttbar events (200) are test, drawn only from f03..f10 -- f01/f02
         trained the cluster-angle CNN (IT angles in-sample), so they are always train.
  htt:   20% of each file's events are test.
  validation: VAL_FRACTION of each sample's TRAINING events (val_table), the same events for every
         mask, cell and trial: early stopping, the trial screen and the trial choice use them only.
Chosen once with SPLIT_SEED on the EVENT IDENTITY (run, lumi, event): the entry order of a
file differs between masks (multithreaded output) and between canon versions, so entries are
never used as keys.
"""
from __future__ import annotations

import os

import numpy as np

# TAGGER_SP_TIER: "canonical" (the canon_v5 / canon_v4 nanos, below) or "slim" (the grid-produced slim tagger tier,
# slimtier.py: per sample (ttbar, htt) its own file inventory, event pairing across masks and hash splits; the stored
# CMSSW track heads)
TIER = os.environ.get("TAGGER_SP_TIER", "canonical")
if TIER not in ("canonical", "slim"):
    raise ValueError(f"TAGGER_SP_TIER {TIER!r}")
# TAGGER_SP_OUT: another output folder (dev tests on a few files)
# TAGGER_SP_COLLECTION: the track collection and the jets built from it. "extended" (the default: every result made
# before 2026-11-13) = L1puppiJetSC4NG + L1SC4NGJetCands -> L1ExtPuppiCand -> L1TSmartPixelsExtTrack / L1TExtTrack, a
# beyond-baseline (displaced-capable) track scenario. "prompt" = L1puppiJetSC4 + L1SC4JetCands -> L1PuppiCand ->
# L1TSmartPixelsTrack / L1TTrack, the 5-parameter prompt fit: the BASELINE (physicist, 2026-11-13).
COLLECTION = os.environ.get("TAGGER_SP_COLLECTION", "extended")
TABLES = {
    "extended": {"family": "canonical_ext", "track": "L1TSmartPixelsExtTrack", "ot": "L1TExtTrack", "jet": "L1puppiJetSC4NG",
                 "link": "L1SC4NGJetCands", "cand": "L1ExtPuppiCand", "link_cand": "L1PuppiCand"},
    "prompt": {"family": "canonical", "track": "L1TSmartPixelsTrack", "ot": "L1TTrack", "jet": "L1puppiJetSC4",
               "link": "L1SC4JetCands", "cand": "L1PuppiCand", "link_cand": None},
}
if COLLECTION not in TABLES:
    raise ValueError(f"TAGGER_SP_COLLECTION {COLLECTION!r}")
# TAGGER_SP_QUANT (prompt collection only): the quantization scenario whose effect is applied to the per-track tagger
# inputs through the prompt parametrization (quant_shift.py); "" = today's tracks ("implemented now").
# TAGGER_SP_HEADSET: the track-quality heads evaluated on those inputs:
#   "quantization"  retrained on that quantization scenario's prompt tracks (five TTbar files, 338 training events);
#   "reference"     (today's tracks only) the "implemented now" heads trained on the same five files and events: the
#                   fair reference of a "quantization" run;
#   "detector"      retrained per detector scenario on today's prompt tracks with the full sample (canon_v5 TTbar +
#                   H->tautau): the comparison that shows what the smaller heads sample costs.
#   "quantization_enlarged" / "reference_enlarged"  the same two, trained on the enlarged sample (the five files plus
#                   TTbar files 1, 2, 3 and H->tautau: every file the "detector" heads use; 844 training events). Only for
#                   the first-pass quantization scenarios (4/4/4/4, 6/6/0/4, 6/6/2/2, network float).
# IIII (OT-only) always uses its full-sample OT heads: no five-file version exists.
# TAGGER_SP_CANDIDATES (prompt collection only): the PUPPI candidate's own dxy and z0 (tagger inputs of every cell).
# "today" = as produced, whatever the quantization scenario (a control: the tagger then sees today's d0 through the
# candidate's coarse dxy code); "reencoded" = re-derived from the (shifted) track with the trigger chain's own
# encoding (quant_shift.encode_candidate), so that they follow the quantization scenario.
QUANT = os.environ.get("TAGGER_SP_QUANT", "")
HEADSET = os.environ.get("TAGGER_SP_HEADSET", "detector")
CANDIDATES = os.environ.get("TAGGER_SP_CANDIDATES", "today")
if COLLECTION != "prompt" and (QUANT or HEADSET != "detector" or CANDIDATES != "today"):
    raise ValueError("TAGGER_SP_QUANT / TAGGER_SP_HEADSET / TAGGER_SP_CANDIDATES need TAGGER_SP_COLLECTION=prompt")
if CANDIDATES not in ("today", "reencoded"):
    raise ValueError(f"TAGGER_SP_CANDIDATES {CANDIDATES!r}")
HEADSETS = {"detector": "", "quantization": "_qheads", "reference": "_refheads", "quantization_enlarged": "_qheads_enlarged",
            "reference_enlarged": "_refheads_enlarged"}               # head set: its suffix in the output folder's name
if HEADSET not in HEADSETS or (HEADSET.startswith("quantization") and not QUANT) \
        or (HEADSET.startswith("reference") and QUANT):
    raise ValueError(f"TAGGER_SP_HEADSET {HEADSET!r} (quantization needs TAGGER_SP_QUANT; reference is for today's tracks)")
_DEFAULT_OUT = "/Volumes/WDMac/smartpixels_scratch/tagger_slimtier" if TIER == "slim" else "/Volumes/WDMac/smartpixels_scratch/tagger_v5"
if COLLECTION == "prompt":                 # its own folders, one per quantization scenario and head set
    _DEFAULT_OUT += "_prompt/" + (QUANT or "implemented_now") + HEADSETS[HEADSET] \
        + ("_reencoded" if CANDIDATES == "reencoded" else "")
OUT = os.environ.get("TAGGER_SP_OUT", _DEFAULT_OUT)
# TAGGER_SP_MASKS: the masks of a run (space separated; default the four below). The file set of a run is the files
# finished for every one of them (freeze_fileset).
MASKS = os.environ.get("TAGGER_SP_MASKS", "IIII AAAA AAAI IAAA").split()       # IIII = OT baseline (passthrough)
BASELINE_MASK = "IIII"
# the two-layer detector scenarios: the canon_v5 recipe on the same input events, produced later with the CMSSW tip of
# 2026-11-20 (streamlined job; doc-archive/two-layer-track-heads/README.md)
TWO_LAYER_MASKS = ("AAII", "IAAI", "IIAA")
# the SP masks read canon_v5 (refit v3); IIII reads canon_v4 (canon_v5 has none: see the docstring)
CANON = {"sp": "/Volumes/WDMac/smartpixels_scratch/canon_v5", BASELINE_MASK: "/Volumes/WDMac/smartpixels_scratch/canon_v4",
         "two_layer": "/Volumes/WDMac/smartpixels_scratch/two_layer_heads/study_tier"}
# TAGGER_SP_TWO_LAYER_DIR: another production of some two-layer scenarios (AAII / IAAI on the refit tables with their two
# skip-price entries), read for the scenarios in TAGGER_SP_TWO_LAYER_DIR_MASKS (default: all three); the others keep
# the first production
TWO_LAYER_DIR = os.environ.get("TAGGER_SP_TWO_LAYER_DIR", CANON["two_layer"])
TWO_LAYER_DIR_MASKS = tuple(os.environ.get("TAGGER_SP_TWO_LAYER_DIR_MASKS", " ".join(TWO_LAYER_MASKS)).split())
# TAGGER_SP_SPLIT_REFERENCE (canonical tier): a JSON {sample: {file number: [[run, lumi, event], ...]}} of the full canon
# event list. The test and validation events are then chosen on that list and looked up by event identity, so a run
# whose files are a subset of the canon files (the two-layer scenarios: H->tautau files 4, 5, 7, 8 are missing) gives
# every event it has the role it has in the full-sample runs. Each file must hold exactly its reference file's events.
SPLIT_REFERENCE = os.environ.get("TAGGER_SP_SPLIT_REFERENCE", "")
SAMPLES = {   # sample: (sub-directory of the canon folder, file pattern, file numbers or None = every one present)
    "ttbar": ("", "spstudy_{mask}_f{n:02d}_100ev.root", range(1, 11)),
    "htt": ("htt", "spstudy_{mask}_htt_f{n:02d}.root", None),
}
MIN_AGE_S = 180
TTBAR_TRAIN_ONLY = (1, 2)       # cluster-CNN training files
TEST_FRACTION = 0.2
VAL_FRACTION = 0.1              # of each sample's training events (val_table)
SPLIT_SEED = 20260930

FAMILY = TABLES[COLLECTION]["family"]        # extended: L1TExtTrack + L1TSmartPixelsExtTrack (+ ext refit hits)
TRACK_TABLE = TABLES[COLLECTION]["track"]    # what the candidates' l1TrackIdx points into (coopt)
OT_TABLE, JET_TABLE, LINK_TABLE = (TABLES[COLLECTION][k] for k in ("ot", "jet", "link"))
CAND_TABLE, LINK_CAND_TABLE = TABLES[COLLECTION]["cand"], TABLES[COLLECTION]["link_cand"]
REFIT_TRUTH = "otlink"          # SP heads: the OT track's TP for residuals and clean (user)
N_CONST = 16

# acceptance of the study (train and test): reco jet pT > 15 GeV (the framework's lowest
# weight bin) and |eta| < 2.4 (tracker acceptance; outside it the scenarios cannot differ
# except through PU)
PT_MIN, ETA_MAX = 15.0, 2.4
ETA_BINS = [0.0, 1.1, 1.8, 2.4]
PT_BINS = [15, 25, 40, 70, 1e9]

GROUPS_ALL = ["baseline", "track", "trkquality", "vertexdz_pv", "trackres", "trackmva"]
# the slim tier carries the CMSSW-computed reference heads (*_head_*): the "plus track-quality heads" cell reads them
# ("trackheads", the deployed path) instead of fitting the Python heads
# (prompt collection: no stored heads exist; the same "trackheads" slots are filled from the Python heads, quant_shift.py)
HEAD_GROUP = "trackheads" if (TIER == "slim" or COLLECTION == "prompt") else "trackmva"
if HEAD_GROUP == "trackheads":
    GROUPS_ALL = [g if g != "trackmva" else HEAD_GROUP for g in GROUPS_ALL]
# Feature variants (cumulative), all with the same tagger / training protocol. The FACTORISATION
# LADDER (user): L0 = "baseline" on IIII (the OT reference, NGT-like tagger); L1 = "baseline" on an
# SP mask (refit tracks only through PF/PUPPI/jets upstream); L2 = "track" (+ the constituent
# track's parameters, fit quality, resolution, IT hits); L3 = "trackmva" (+ track-MVA scores).
# Controls: L2' / L3' = "track" / "trackmva" on IIII (the same slots filled from the OT track,
# OT-only MVA heads) -> separates "more features" from "better tracks".
# DUPLICATE INPUT REMOVED 2026-10-30 (physicist): until then "track" and "trackmva" also had vtxpv_dxy (group
# "vertexdxy_pv"), an exact copy of trk_d0. Every "track" / "trackmva" training since this study began (2026-09-30)
# carries it: the canon_v2 ladder, canon_v5 jobs 1 and 2, the d0 upper-bound and joint-heads studies, the first
# slim-tier run, and every tagger training of the prompt collection, the quantization scenarios and the start-radius /
# candidates input sets (2026-11-13 to 2026-11-22, made on BR-GBLv1 before this fix was merged into it). Their prediction files record those inputs, so trial_select / analyze treat them as stale
# (stale_reason): they can only be re-analysed with the code they were made with.
# Branch L1h = "heads" (user): "baseline" + the track-quality heads WITHOUT the "track" inputs -- the case where
# the track's own parameters cannot be carried from the tracks through PF / PUPPI / Correlator Layer 2
# clustering to the jet inference, but the per-track head outputs can; L1h' = "heads" on IIII (OT-only heads).
# "heads" and the prompt collection's "candheads" (below) are the same inputs under two names: "heads" is the name of
# slim-tier run 2 (2026-11-03), "candheads" that of the later prompt-collection runs (2026-11-18 on).
VARIANTS = {
    "baseline": ["baseline"],
    "track": ["baseline", "track", "trkquality", "vertexdz_pv", "trackres"],
    "trackmva": ["baseline", "track", "trkquality", "vertexdz_pv", "trackres", HEAD_GROUP],
    "heads": ["baseline", HEAD_GROUP],
}
# jointly trained track-quality heads (joint_heads.py): the "track" inputs + the six heads of one head version
# (reference = uncoupled, A = outputs apart, B = errors apart), each from its own jet caches (jets_dir)
JOINT_VERSIONS = ("ref", "A", "B")
VARIANTS.update({f"joint_{v}": VARIANTS["track"] + ["trackjoint"] for v in JOINT_VERSIONS})
LEVEL = {"baseline": 1, "track": 2, "trackmva": 3, "heads": "1h", **{f"joint_{v}": 3 for v in JOINT_VERSIONS}}
# Prompt collection: further sets of tagger inputs with the per-track displacement heads (second version,
# eval_refitq/spixbits/displacement.py, supplied by quant_shift.py): "trackrange" = + the production-radius range (low,
# median, high); "trackrangep" = + the range and the class probabilities. SmartPixels detector scenarios only (IIII has
# no surface to divide on: no displacement head); today's tracks only (no quantization scenario yet).
# "trackband" = + the FIRST version's class probabilities alone (fixed radii 2.85 / 5.95 / 10.3 / 14.5 cm, without its ln r);
# "tracklnr" = + the first version's regressed ln r alone: the test of where the first version's tagger gain came from.
DISP_GROUPS = ["trackdisp", "trackdispp", "trackdisp1", "trackdisp1r"]
DISP_VARIANTS = ["trackrange", "trackrangep", "trackband", "tracklnr"]
if COLLECTION == "prompt":
    VARIANTS["trackrange"] = VARIANTS["trackmva"] + ["trackdisp"]
    VARIANTS["trackrangep"] = VARIANTS["trackmva"] + ["trackdisp", "trackdispp"]
    VARIANTS["trackband"] = VARIANTS["trackmva"] + ["trackdisp1"]
    VARIANTS["tracklnr"] = VARIANTS["trackmva"] + ["trackdisp1r"]
    LEVEL.update(trackrange=4, trackrangep=4, trackband=4, tracklnr=4)
    if not QUANT:
        GROUPS_ALL = GROUPS_ALL + DISP_GROUPS
# The start-radius head (third version), trained on the slim tagger tier itself, out of fold (start_radius_slim.py): input
# sets "trackstart" (+ low, median, high ln r of the cumulative form) and "trackstartq" (of the quantile form). Every
# detector scenario including IIII; today's tracks only.
START_GROUPS = ["trackstart", "trackstartq"]
# The fourth set of tagger inputs (physicist, 2026-11-17 / 18: "candidates + track-quality heads ... probably the most
# realistic expanded inputs for the multiclass taggers", "grouped together with the other mvas on tracks"): "candmva" =
# candidates + track MVA outputs = the candidates, the six track-quality head outputs and the start-radius head's low /
# median / high, WITHOUT the raw track quantities. The start-radius head is here in its REDUCED form ("trackstartr": no
# per-surface inputs; start_radius_slim.py --reduced), the only form a quantization scenario can be given; the reference
# uses the same form, and "candmvafull" (reference only) the full step-2 head, to measure what the reduction costs.
# TAGGER_SP_START_REDUCED=1 puts the reduced head's outputs into the jet inputs (they must exist for the run's quantization
# scenario); without it nothing changes for runs that do not use the fourth set.
START_REDUCED = os.environ.get("TAGGER_SP_START_REDUCED", "") == "1"
if COLLECTION == "prompt":
    VARIANTS["trackstart"] = VARIANTS["trackmva"] + ["trackstart"]
    VARIANTS["trackstartq"] = VARIANTS["trackmva"] + ["trackstartq"]
    VARIANTS["candmva"] = ["baseline", HEAD_GROUP, "trackstartr"]
    VARIANTS["candmvafull"] = ["baseline", HEAD_GROUP, "trackstart"]
    # "candheads" = candidates + track-quality heads: the candidates and the six track-quality head outputs ONLY (physicist,
    # 2026-11-18). It isolates each block by a paired difference: the start-radius head = candmva - candheads; the
    # track-quality heads alone = candheads - baseline; the raw track quantities = trackmva - candheads.
    VARIANTS["candheads"] = ["baseline", HEAD_GROUP]
    LEVEL.update(trackstart=4, trackstartq=4, candmva=2, candmvafull=2, candheads=2)
    if TIER == "slim" and not QUANT:
        GROUPS_ALL = GROUPS_ALL + START_GROUPS
    if TIER == "slim" and START_REDUCED:
        GROUPS_ALL = GROUPS_ALL + ["trackstartr"]
        START_GROUPS = START_GROUPS + ["trackstartr"]
# TAGGER_SP_CMSSW_SET: the pilot of the quantization scenarios stored simultaneously in the CMSSW nano (pilot_cmssw.sh):
# the tagger inputs of one stored track set (notruncfloat, truncfloat, trunc4744, trunc4444; pilot_override.py), the
# fourth set of inputs only ("candmva": candidates + the stored track-quality heads + the stored reduced start-radius head)
CMSSW_SET = os.environ.get("TAGGER_SP_CMSSW_SET", "")
if CMSSW_SET:
    if TIER != "slim" or COLLECTION != "prompt" or QUANT:
        raise ValueError("TAGGER_SP_CMSSW_SET needs TAGGER_SP_TIER=slim, TAGGER_SP_COLLECTION=prompt and no TAGGER_SP_QUANT")
    GROUPS_ALL = ["baseline", HEAD_GROUP, "trackstartr"]


def groups_for(mask: str) -> list[str]:
    """The feature groups of a mask's jet caches: no displacement heads for the OT-only control."""
    return [g for g in GROUPS_ALL if not (mask == BASELINE_MASK and g in DISP_GROUPS)]


def sample_dir(sample: str, mask: str) -> str:
    if mask in TWO_LAYER_DIR_MASKS:
        root = TWO_LAYER_DIR
    else:
        root = CANON[BASELINE_MASK if mask == BASELINE_MASK else "two_layer" if mask in TWO_LAYER_MASKS else "sp"]
    return os.path.join(root, SAMPLES[sample][0])


def path(sample: str, mask: str, n: int) -> str:
    return os.path.join(sample_dir(sample, mask), SAMPLES[sample][1].format(mask=mask, n=n))


def files(sample: str, mask: str, require_all: bool = False) -> list[tuple[int, str]]:
    """(file number, path) of the finished files present (no *_rerun; older than MIN_AGE_S)."""
    import glob
    import re
    import time

    _, pat, nums = SAMPLES[sample]
    d = sample_dir(sample, mask)
    if nums is None:
        rx = re.compile(re.escape(pat.format(mask=mask, n=0)).replace("00", r"(\d+)", 1) + "$")
        nums = sorted(int(m.group(1)) for f in glob.glob(os.path.join(d, f"spstudy_{mask}_*.root"))
                      if (m := rx.match(os.path.basename(f))))
    out = [(n, path(sample, mask, n)) for n in nums if os.path.exists(path(sample, mask, n))
           and time.time() - os.path.getmtime(path(sample, mask, n)) > MIN_AGE_S]
    if require_all and len(out) != len(nums):
        raise FileNotFoundError(f"{sample} {mask}: {len(out)}/{len(nums)} files present")
    return out


def slim():
    import slimtier

    return slimtier


def fileset_path() -> str:
    return os.path.join(OUT, "cache", "fileset.json")


def freeze_fileset(samples) -> dict:
    """Freeze, for this run, the file numbers per sample finished for EVERY mask (run_all.sh
    calls it once at the start, so files finishing mid-run cannot split the masks)."""
    import json

    if TIER == "slim":                # per sample, its own inventory (complete files, markers, common events)
        out = slim().freeze(list(samples))
        return {s: {m: [u["job"] for u in inv["masks"][m]["usable"]] for m in inv["masks"]} for s, inv in out.items()}
    fs = {s: sorted(set.intersection(*(set(n for n, _ in files(s, m)) for m in MASKS))) for s in samples}
    os.makedirs(os.path.dirname(fileset_path()), exist_ok=True)
    with open(fileset_path(), "w") as f:
        json.dump(fs, f)
    return fs


def study_files(sample: str, mask: str) -> list[tuple[int, str]]:
    """The files of `mask` whose file NUMBER is in the frozen file set (freeze_fileset), or,
    without one, finished for every mask. TTbar must be complete (the split spans all ten)."""
    import json

    if TIER == "slim":
        return slim().frozen_files(sample, mask)
    if os.path.exists(fileset_path()):
        common = set(json.load(open(fileset_path()))[sample])
    else:
        common = set.intersection(*(set(n for n, _ in files(sample, m)) for m in MASKS))
    out = [(n, p) for n, p in files(sample, mask, require_all=(sample == "ttbar")) if n in common]
    if sample == "ttbar" and len(out) != len(SAMPLES[sample][2]):
        raise FileNotFoundError(f"ttbar: files {sorted(common)} common to all masks")
    return out


def manifest_path(mask: str) -> str:
    return os.path.join(OUT, "cache", f"manifest_{mask}.json")


def built_samples(mask: str) -> list[str]:
    """The samples of the mask's current build (its manifest): prediction files of another sample set
    (an earlier run) are stale and ignored."""
    import json

    with open(manifest_path(mask)) as f:
        return list(json.load(f)["samples"])


_REFERENCE = {}


def reference_evids(sample: str) -> dict[int, np.ndarray]:
    """{file number: (n, 3) event identities} of the split reference (SPLIT_REFERENCE)."""
    import json

    if sample not in _REFERENCE:
        with open(SPLIT_REFERENCE) as f:
            _REFERENCE.update({s: {int(n): np.asarray(e, np.int64).reshape(-1, 3) for n, e in d.items()}
                               for s, d in json.load(f).items()})
    return _REFERENCE[sample]


def _on_reference(sample: str, evids: dict[int, np.ndarray], table) -> dict[int, np.ndarray]:
    """table(reference evids) looked up by event identity in the files of `evids`."""
    ref = reference_evids(sample)
    out = {}
    for n, e in evids.items():
        if n not in ref or set(map(tuple, np.asarray(e, np.int64))) != set(map(tuple, ref[n])) or len(e) != len(ref[n]):
            raise ValueError(f"{sample} file {n}: its events are not the split reference's")
        pos = {tuple(x): i for i, x in enumerate(ref[n])}
        out[n] = table[n][[pos[tuple(x)] for x in np.asarray(e, np.int64)]]
    return out


def stale_reason(variant: str, mask: str, d) -> str | None:
    """Why a prediction file `d` of train.py is not a current training of (variant, mask): another sample set (an
    earlier run), or inputs other than VARIANTS[variant] resolves to today (e.g. trainings with the duplicate
    vtxpv_dxy). None if it is current."""
    from ngtagger.data.features import resolve_feature_groups

    samples = [str(x) for x in d["samples"]]
    if samples != built_samples(mask):
        return f"samples {samples}"
    if [str(x) for x in d["features"]] != resolve_feature_groups(VARIANTS[variant]):
        return "other inputs than the current input set"
    return None


def split_table(sample: str, evids: dict[int, np.ndarray]) -> dict[int, np.ndarray]:
    """{file number: bool test mask in the file's entry order}, from each file's (n, 3)
    (run, lumi, event) array. The choice is made on the events sorted by identity, so it
    is the same set of events in every mask whatever the entry order."""
    if TIER == "slim":                               # a hash of the identity (per sample): stable as files arrive
        return {n: slim().is_test(sample, e) for n, e in evids.items()}
    if SPLIT_REFERENCE:
        ref = reference_evids(sample)
        return _on_reference(sample, evids, _split_table(sample, ref))
    return _split_table(sample, evids)


def _split_table(sample: str, evids: dict[int, np.ndarray]) -> dict[int, np.ndarray]:
    order = {n: np.lexsort(e.T[::-1]) for n, e in evids.items()}      # entry indices, sorted by id
    test = {n: np.zeros(len(e), bool) for n, e in evids.items()}
    if sample == "ttbar":
        rng = np.random.default_rng([SPLIT_SEED, 0])
        total = sum(len(e) for e in evids.values())
        pool = [(n, i) for n in sorted(evids) if n not in TTBAR_TRAIN_ONLY for i in order[n]]
        for j in rng.permutation(len(pool))[:int(round(TEST_FRACTION * total))]:
            n, i = pool[j]
            test[n][i] = True
    else:
        for n in sorted(evids):
            k = len(evids[n])
            pick = np.random.default_rng([SPLIT_SEED, 1, n]).permutation(k)[:int(round(TEST_FRACTION * k))]
            test[n][order[n][pick]] = True
    return test


def val_table(sample: str, evids: dict[int, np.ndarray], test: dict[int, np.ndarray]) -> dict[int, np.ndarray]:
    """{file number: bool validation mask in the file's entry order}: VAL_FRACTION of the sample's
    TRAINING events (not in `test`), chosen on the events sorted by identity, so it is the same set
    of events in every mask, cell and trial."""
    if TIER == "slim":
        return {n: slim().is_val(sample, e) & ~test[n] for n, e in evids.items()}
    if SPLIT_REFERENCE:
        ref = reference_evids(sample)
        val = _on_reference(sample, evids, _val_table(sample, ref, _split_table(sample, ref)))
        if any((val[n] & test[n]).any() for n in val):
            raise ValueError(f"{sample}: validation events inside the test events (split reference not used for the test)")
        return val
    return _val_table(sample, evids, test)


def _val_table(sample: str, evids: dict[int, np.ndarray], test: dict[int, np.ndarray]) -> dict[int, np.ndarray]:
    order = {n: np.lexsort(e.T[::-1]) for n, e in evids.items()}
    val = {n: np.zeros(len(e), bool) for n, e in evids.items()}
    pool = [(n, i) for n in sorted(evids) for i in order[n] if not test[n][i]]
    for j in np.random.default_rng([SPLIT_SEED, 2, list(SAMPLES).index(sample)]).permutation(len(pool))[
            :int(round(VAL_FRACTION * len(pool)))]:
        n, i = pool[j]
        val[n][i] = True
    return val


def event_key(sample_idx, fileno, evid):
    """int64 key of (sample, file, lumi, event) -- unique within the study (one run per sample). The slim tier keys by
    (sample, lumi, event) (its job numbers do not identify the same events in another mask); the sample keeps an
    identity that repeats across samples apart."""
    evid = np.asarray(evid, np.int64)
    if TIER == "slim":
        fileno = 0
    sr = np.unique(np.column_stack([np.broadcast_to(np.asarray(sample_idx, np.int64), (len(evid),)), evid[:, 0]]),
                   axis=0)
    if len(np.unique(sr[:, 0])) != len(sr):
        raise ValueError("event_key leaves out the run: one run per sample")
    if (evid[:, 2] >= 10**7).any() or (evid[:, 1] >= 10**6).any():
        raise ValueError("event / lumi number beyond the key range")
    return ((np.asarray(sample_idx, np.int64) * 100 + fileno) * 10**6 + evid[:, 1]) * 10**7 + evid[:, 2]


def key_sample_idx(key) -> np.ndarray:
    """The sample index of event_key keys."""
    return np.asarray(key, np.int64) // (100 * 10**13)


def event_filter(sample: str, evid) -> np.ndarray:
    """Per (run, lumi, event) of `sample`: used by the study? The slim tier uses only the sample's events present in
    every mask."""
    evid = np.asarray(evid, np.int64).reshape(-1, 3)
    return slim().in_common(sample, evid) if TIER == "slim" else np.ones(len(evid), bool)


def tag(sample: str, mask: str, n: int) -> str:
    return f"{sample}_{mask}_f{n:02d}"


def cache_dir(kind: str) -> str:
    d = os.path.join(OUT, "cache", kind)
    os.makedirs(d, exist_ok=True)
    return d


def tf_setup(threads: int = 2, gpu: bool = False):
    """Keras on TensorFlow with bounded CPU threads (shared machine); the Metal GPU is
    hidden unless `gpu` (another study may be using it)."""
    os.environ.setdefault("KERAS_BACKEND", "tensorflow")
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")
    import tensorflow as tf

    if not gpu:
        tf.config.set_visible_devices([], "GPU")
    tf.config.threading.set_intra_op_parallelism_threads(threads)
    tf.config.threading.set_inter_op_parallelism_threads(threads)


def jets_dir(variant: str | None = None) -> str:
    """The jet caches a variant trains on: the joint-head variants have their own (joint_heads.py jets)."""
    return cache_dir(f"jets_{variant}") if variant and variant.startswith("joint_") else cache_dir("jets")


def masks_with_jets(sample: str) -> list[str]:
    """Masks whose jet caches exist for every file of `sample` present on disk."""
    out = []
    for m in MASKS:
        fs = files(sample, m)
        if fs and all(os.path.exists(os.path.join(cache_dir("jets"), tag(sample, m, n) + ".npz"))
                      for n, _ in fs):
            out.append(m)
    return out

