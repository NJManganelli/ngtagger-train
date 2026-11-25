"""Side (b) of the like-for-like check of the quantization scenarios stored simultaneously in the CMSSW nano
(doc-archive/four-variant-embedding/PLAN.md section 5 item 3): the tagger inputs of one quantization scenario from the
Python route, the replay re-run on the pilot's own study tier (spixbits/cmssw_inject_closure.py --save), for the same
builder as side (a) (pilot_override.CMSSWSetOverride, the stored CMSSW set):
ngtagger.data.nano.load_jets(track_override=PythonRouteOverride(scenario)).

Per track of the constituents' track table (L1TSmartPixelsTrack) it supplies the fields of CMSSWSetOverride, paired to
the replay's tracks by (run, lumi, event, track index within the event), never by entry order:
  rInv, tanL, z0, d0          the Python track (a_py); tracks the Python did not refit keep the OT track's values;
  cov_d0_d0, cov_z0_z0        the Python covariance diagonal (cov_py); not refitted: the OT track's;
  spixNAcceptedHits           the Python accepted-cluster count (nacc_py; 0 when not refitted);
  chi2XYRed, chi2ZRed,        the OT track's (L1TTrack): the CMSSW sets carry the OT values in these columns, and the
  chi2BendRed, trkMVA1        replay does not change them;
  head_*                      the Python heads (heads_py: P(clean), then the five log sigma_hat margins), evaluated by
                              the replay with the per-quantization-scenario heads it was given;
  disp_sr_lo / med / hi       the Python reduced start-radius model of the scenario (conifer JSON
                              <start_dir>/SmartPixels/prompt/<mask>/<scenario>/start_radius.json) evaluated on the
                              Python track as spixbits/cmssw_start_radius_parity.python_lnr does: the 38 Python head
                              inputs, |d0| and |d0| / max(sqrt(cov_d0_d0), 1e-6) of the Python track, the crossing
                              radii from its tanL and z0.
The candidates' dxy and z0 are re-encoded from the track with the same encoding as side (a)
(quant_shift.TrackOverride.encode_candidate). Nothing of the CMSSW track sets is read. After columns(), `kept` holds
the replay arrays in the track table's order (for the comparison).
"""
from __future__ import annotations

import os
import re
import sys

import awkward as ak
import numpy as np
import uproot

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import pilot_override  # noqa: E402
import quant_shift  # noqa: E402

ROUTE_DIR = "/Volumes/WDMac/smartpixels_scratch/quant_pilot/route_arrays"
START_DIR = "/Volumes/WDMac/smartpixels_scratch/quant_pilot/heads_cmsswdef"
EVENT_ID = ("run", "luminosityBlock", "event")
OT_FIELDS = ("rInv", "tanL", "z0", "d0", "cov_d0_d0", "cov_z0_z0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "trkMVA1")
PAR = {"rInv": 0, "tanL": 2, "z0": 3, "d0": 4}          # columns of a_py / cov_py (rInv, phi, tanL, z0, d0)
ROUTE_KEYS = ("run", "lumi", "event", "itrk", "refit_py", "refit_cm", "same", "a_py", "a_cm", "sig_cm", "cov_py",
              "nacc_py", "heads_py", "heads_cm", "X_py")


def _parity():
    sys.path.insert(0, os.path.join(HERE, os.pardir, "spixbits"))
    import cmssw_start_radius_parity as P

    return P


def job_number(path):
    m = re.search(r"prod_f(\d+)_tagger_", os.path.basename(os.path.realpath(path)))
    if not m:
        raise ValueError(f"{path}: not a pilot tagger-tier file (prod_fNN_tagger_<mask>.root)")
    return int(m.group(1))


def pair_index(ids_file, ids_route):
    """Row of the replay arrays for each track of the file: both (n, 4) int64 (run, lumi, event, track index). Asserts
    the same set of events on both sides, the same track count per event, and a one-to-one match."""
    ev_f, n_f = np.unique(ids_file[:, :3], axis=0, return_counts=True)
    ev_r, n_r = np.unique(ids_route[:, :3], axis=0, return_counts=True)
    if not np.array_equal(ev_f, ev_r):
        raise RuntimeError(f"the tagger file and the replay hold other events ({len(ev_f)} against {len(ev_r)})")
    if not np.array_equal(n_f, n_r):
        raise RuntimeError("the tagger file and the replay differ in tracks per event")
    of, orr = np.lexsort(ids_file.T[::-1]), np.lexsort(ids_route.T[::-1])
    if not np.array_equal(ids_file[of], ids_route[orr]) or len(np.unique(ids_file, axis=0)) != len(ids_file):
        raise RuntimeError("the (run, lumi, event, track index) keys do not match one to one")
    idx = np.empty(len(ids_file), np.int64)
    idx[of] = orr
    return idx


class PythonRouteOverride:
    cand_from_track = True
    encode_candidate = staticmethod(quant_shift.TrackOverride.encode_candidate)

    def __init__(self, scenario, mask="AAAA", route_dir=ROUTE_DIR, start_dir=START_DIR):
        if scenario not in pilot_override.SETS:
            raise ValueError(f"PythonRouteOverride: quantization scenario {scenario!r} not in {sorted(pilot_override.SETS)}")
        self.scenario, self.mask, self.route_dir, self.start_dir = scenario, mask, route_dir, start_dir
        self.fields = pilot_override.TRACK_FIELDS + quant_shift.HEAD_FIELDS + list(pilot_override.START)
        self.kept = None

    def route_arrays(self, job):
        Z = np.load(os.path.join(self.route_dir, f"prod_f{job:02d}_inject.npz"))
        return {k: Z[f"{self.scenario}__{k}"] for k in ROUTE_KEYS}

    def columns(self, files, counts, max_events=None):
        if len(files) != 1:
            raise ValueError("PythonRouteOverride: one file per call")
        if max_events is not None:
            raise ValueError("PythonRouteOverride: the replay covers whole files")
        t = uproot.open(files[0])["Events"]
        ot, sp = C.OT_TABLE, C.TRACK_TABLE
        A = t.arrays([f"{ot}_{c}" for c in OT_FIELDS] + [f"{sp}_l1TrackIdx", *EVENT_ID])
        n = ak.to_numpy(ak.num(A[f"{ot}_rInv"]))
        if not np.array_equal(n, counts):
            raise RuntimeError(f"{files[0]}: {ot} has other track counts than {sp}")
        l1 = A[f"{sp}_l1TrackIdx"]
        if not ak.all(l1 == ak.local_index(l1)):          # the track index within the event = the row of both tables
            raise RuntimeError(f"{files[0]}: {sp}_l1TrackIdx is not the row index")
        ev = np.repeat(np.arange(len(n)), n)
        itrk = np.arange(len(ev)) - np.repeat(np.cumsum(n) - n, n)
        ids = np.column_stack([ak.to_numpy(A[c]).astype(np.int64)[ev] for c in EVENT_ID] + [itrk])
        R = self.route_arrays(job_number(files[0]))
        idx = pair_index(ids, np.column_stack([R[k].astype(np.int64) for k in ("run", "lumi", "event", "itrk")]))
        R = {k: v[idx] for k, v in R.items()}
        o = {c: ak.to_numpy(ak.flatten(A[f"{ot}_{c}"])).astype(np.float64) for c in OT_FIELDS}
        refit = R["refit_py"]
        out = {p: np.where(refit, R["a_py"][:, i], o[p]) for p, i in PAR.items()}
        out["cov_d0_d0"] = np.where(refit, R["cov_py"][:, 4], o["cov_d0_d0"])
        out["cov_z0_z0"] = np.where(refit, R["cov_py"][:, 3], o["cov_z0_z0"])
        out["spixNAcceptedHits"] = np.where(refit, R["nacc_py"], 0)
        out.update({c: o[c] for c in ("chi2XYRed", "chi2ZRed", "chi2BendRed", "trkMVA1")})
        out["head_clean"] = R["heads_py"][:, 0]
        for i, h in enumerate(quant_shift.HEAD_FIELDS[1:], start=1):
            out[h] = R["heads_py"][:, i]
        # the reduced start-radius head on the Python track (python_lnr of the parity check)
        P = _parity()
        SQ = P.SQ
        ad0 = np.abs(out["d0"])
        x = np.column_stack([R["X_py"], ad0.astype(np.float32),
                             (ad0 / np.maximum(np.sqrt(out["cov_d0_d0"]), 1e-6)).astype(np.float32)]).astype(np.float32)
        x = SQ.missing(x)
        M = SQ.read_model(os.path.join(self.start_dir, "SmartPixels", "prompt", self.mask, self.scenario, "start_radius.json"))
        lnr = P.python_lnr(M, x, out["tanL"], out["z0"], self.mask)[0]
        for i, k in enumerate(pilot_override.START):
            out[k] = lnr[:, i]
        missing = [f for f in self.fields if f not in out]
        if missing:
            raise RuntimeError(f"PythonRouteOverride: fields not filled {missing}")
        self.kept = {**R, "ot": o, "start_x": x, "nonrefit_a_differs_from_ot": int(sum(
            np.count_nonzero((R["a_py"][:, i] != o[p])[~refit]) for p, i in PAR.items()))}
        return {k: np.asarray(out[k], np.float32) for k in self.fields}
