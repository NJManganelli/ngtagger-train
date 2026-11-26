"""Shared definitions of the OT track-finding feasibility study (BR-GBL ranking + broken-line fit on the TFPs).

Plan: ~/smartpixels/doc-archive/ot-track-finding-br-gbl/PLAN.md.

File guard: TTbar files 4 and 6 and H->tautau files 7 and 8 are never opened (any scenario). Only AAAA is read.
Truth columns (tp*, TP tables, genuine/combinatoric/unknown flags) are labels and evaluation only; every model
input list is screened by name with `refuse_truth_inputs`.
"""
from __future__ import annotations

import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "hybrid"))

V5 = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
OUT = os.path.join(HERE, "out")
LOGS = os.path.join(HERE, "logs")
DOC = os.path.expanduser("~/smartpixels/doc-archive/ot-track-finding-br-gbl")

CLOSED = {"ttbar": (4, 6), "htt": (7, 8)}
ROLES = {
    "train": [("ttbar", 1), ("ttbar", 2), ("ttbar", 3), ("ttbar", 5), ("ttbar", 7)],
    "val": [("ttbar", 8)],
    "test": [("ttbar", 9), ("ttbar", 10)],
    "test_htt": [("htt", f) for f in (1, 2, 3, 4, 5)],
}


def nano_path(sample: str, fnum: int) -> str:
    """AAAA only. Refuses the closed files before any path is formed."""
    if fnum in CLOSED[sample]:
        raise ValueError(f"{sample} file {fnum} is closed for this study: never opened")
    if sample == "ttbar":
        if fnum not in (1, 2, 3, 5, 7, 8, 9, 10):
            raise ValueError(f"TTbar file {fnum} not allowed")
        return f"{V5}/spstudy_AAAA_f{fnum:02d}_100ev.root"
    if sample == "htt":
        if fnum not in (1, 2, 3, 4, 5):
            raise ValueError(f"H->tautau file {fnum} not allowed")
        return f"{V5}/htt/spstudy_AAAA_htt_f{fnum:02d}.root"
    raise ValueError(sample)


TRUTH_NAME = re.compile(r"(^|_)(tp|TP|gen|genuine|looselyGenuine|combinatoric|unknown|own|label|truth)", re.I)


def refuse_truth_inputs(names):
    """Raise if any model-input name looks truth-derived (tp*, TP, gen*, genuine, label, own ...)."""
    bad = [n for n in names if TRUTH_NAME.search(n)]
    if bad:
        raise ValueError(f"truth-like model inputs refused: {bad}")
    return list(names)


STUB_COLS = ["layer", "isBarrel", "isPS", "isTilted", "isFlipped", "detId", "x", "y", "z", "r", "phi", "bend",
             "innerStrip"]
STUB_TRUTH = ["tpIdxInner", "tpIdxOuter", "tpIdx", "tpGenuine"]
DTC_COLS = ["region", "channel", "index", "otStubIdx", "frameHi", "frameLo"]
TRK_COLS = ["seedType", "nStubs", "rInv", "phi", "tanL", "z0", "d0", "pt", "eta", "chi2XYRed", "chi2ZRed",
            "chi2BendRed", "hitPattern", "phiSector", "etaSector"]
TRK_TRUTH = ["tpIdx", "looselyGenuine", "genuine"]
TP_COLS = ["pt", "eta", "phi0", "d0", "z0", "vx", "vy", "vz", "charge", "bx", "evt", "pdgId"]


def read_events(sample, fnum, start=0, stop=None, truth=True, tp_table=True):
    """Per-event dicts of numpy arrays: stub, dtc, trk, trkstub (track index, stub index), tp, and the id."""
    import uproot
    t = uproot.open(nano_path(sample, fnum))["Events"]
    br = (["run", "luminosityBlock", "event"] + [f"L1TOTStub_{c}" for c in STUB_COLS]
          + [f"L1TOTStubDTC_{c}" for c in DTC_COLS] + [f"L1TTrack_{c}" for c in TRK_COLS]
          + ["L1TTrackStub_trackIdx", "L1TTrackStub_otStubIdx"])
    if truth:
        br += [f"L1TOTStub_{c}" for c in STUB_TRUTH] + [f"L1TTrack_{c}" for c in TRK_TRUTH]
    a = t.arrays(br, entry_start=start, entry_stop=stop, library="np")
    n = len(a["event"])
    tp = None
    if truth and tp_table:
        tp = t.arrays([f"L1TTP_{c}" for c in TP_COLS], entry_start=start, entry_stop=stop, library="np")
    out = []
    for i in range(n):
        ev = {"id": (int(a["run"][i]), int(a["luminosityBlock"][i]), int(a["event"][i]))}
        ev["stub"] = {c: a[f"L1TOTStub_{c}"][i] for c in STUB_COLS + (STUB_TRUTH if truth else [])}
        ev["dtc"] = {c: a[f"L1TOTStubDTC_{c}"][i] for c in DTC_COLS}
        ev["trk"] = {c: a[f"L1TTrack_{c}"][i] for c in TRK_COLS + (TRK_TRUTH if truth else [])}
        ev["trkstub"] = (a["L1TTrackStub_trackIdx"][i], a["L1TTrackStub_otStubIdx"][i])
        if tp is not None:
            ev["tp"] = {c: tp[f"L1TTP_{c}"][i] for c in TP_COLS}
        out.append(ev)
    return out


def num_entries(sample, fnum):
    import uproot
    return uproot.open(nano_path(sample, fnum))["Events"].num_entries


# --- truth helpers (labels / evaluation only) --------------------------------------------------------------
def stub_credits(stub):
    """(inner owner, outer owner) TP indices per stub; a stub is credited to T iff T is either owner."""
    return np.asarray(stub["tpIdxInner"], np.int64), np.asarray(stub["tpIdxOuter"], np.int64)


def common_tp(ci, co, a, b):
    """The TP both stubs a and b are credited to (inner owner first), or -1."""
    sa = {int(ci[a]), int(co[a])} - {-1}
    sb = {int(ci[b]), int(co[b])} - {-1}
    common = sa & sb
    if not common:
        return -1
    for t in (int(ci[a]), int(co[a])):
        if t in common:
            return t
    return min(common)


def track_tp(ci, co, rows):
    """Nano-only TTTrackAssociator emulation (looselyGenuine): the unique TP credited (either cluster) on at least
    n - 1 of the n stubs; at least 2 stubs with no credit veto. Returns the TP index or -1."""
    rows = np.asarray(rows, np.int64)
    n = len(rows)
    if n == 0:
        return -1
    unk = int(np.sum((ci[rows] < 0) & (co[rows] < 0)))
    if unk >= 2:
        return -1
    cnt = {}
    for r in rows:
        for t in {int(ci[r]), int(co[r])} - {-1}:
            cnt[t] = cnt.get(t, 0) + 1
    cands = [t for t, c in cnt.items() if c >= n - 1]
    return cands[0] if len(cands) == 1 else -1


def core(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if len(x) < 20:
        return np.nan
    q = np.quantile(x, [0.16, 0.84])
    return float(q[1] - q[0]) / 2


def w95(x):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if len(x) < 40:
        return np.nan
    q = np.quantile(x, [0.025, 0.975])
    return float(q[1] - q[0]) / 2


# candidate-file name (v2: compact dtypes, rank cap 12; the first-format files cands_*.npz are kept, not read)
# variant "caps": the hybrid's own input caps applied to the seeding and to the stubs offered to the projections
VAR = os.environ.get("OTF_VARIANT", "")
SEEDS = "seeds" + VAR
CANDS = "cands3" + VAR
SCORE = "score" + VAR
FINAL = "final" + VAR
# own-residual files and window tables of deviation 2 (prompt particles, 99 %); the first versions are kept, not read
OWN = "own2"
WIN = "2"
