"""The tagger inputs of one quantization scenario's track set as CMSSW stores it in the tagger-tier nano (the pilot of
the quantization scenarios stored simultaneously, doc-archive/four-variant-embedding/PLAN.md package 8 and section 5
item 2). Used by build.py as ngtagger.data.nano.load_jets(track_override=CMSSWSetOverride(scenario)) when
common.CMSSW_SET names the scenario.

Per track of the constituents' track table (L1TSmartPixelsTrack) it supplies the scenario's stored columns, from the
slim set L1TSmartPixelsTrack<Q> (notruncfloat: the canonical table itself), row for row (the sets share l1TrackIdx and
the OT track count): the track parameters, fit quality and resolution (rInv, tanL, z0, d0, chi2XYRed, chi2ZRed,
chi2BendRed, trkMVA1, cov_d0_d0, cov_z0_z0, spixNAcceptedHits), the six track-quality heads (head_clean = P(clean),
the others log sigma_hat) and the reduced start-radius head (head_startLo / Med / Hi as disp_sr_lo / med / hi). The
candidates' own dxy and z0 are re-derived from the scenario's track with the trigger chain's encoding
(quant_shift.TrackOverride.encode_candidate: the copied puppi_dxy_lut_prompt.json and the z0 word).
Nothing is computed off-line and no model, parametrization or study-tier file is read. What stays as produced: the
particle-flow and PUPPI candidates, the jets and their constituents, the primary vertex.
"""
from __future__ import annotations

import os
import sys

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import quant_shift  # noqa: E402

from ngtagger.train import trackmva as tm  # noqa: E402

SETS = {"notruncfloat": "", "truncfloat": "Truncfloat", "trunc4744": "Trunc4744", "trunc4444": "Trunc4444"}
TRACK_FIELDS = ["rInv", "tanL", "z0", "d0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "trkMVA1", "cov_d0_d0", "cov_z0_z0",
                "spixNAcceptedHits"]
START = {"disp_sr_lo": "head_startLo", "disp_sr_med": "head_startMed", "disp_sr_hi": "head_startHi"}


class CMSSWSetOverride:
    cand_from_track = True
    encode_candidate = staticmethod(quant_shift.TrackOverride.encode_candidate)

    def __init__(self, scenario):
        if scenario not in SETS:
            raise ValueError(f"CMSSWSetOverride: quantization scenario {scenario!r} not in {sorted(SETS)}")
        self.scenario, self.table = scenario, C.TRACK_TABLE + SETS[scenario]
        self.fields = TRACK_FIELDS + quant_shift.HEAD_FIELDS + list(START)

    def columns(self, files, counts, max_events=None):
        if len(files) != 1:
            raise ValueError("CMSSWSetOverride: one file per call")
        t = uproot.open(files[0])["Events"]
        stored = TRACK_FIELDS + quant_shift.HEAD_FIELDS + list(START.values())
        cols = [f"{self.table}_{c}" for c in stored]
        missing = [c for c in cols if c not in t.keys()]
        if missing:
            raise KeyError(f"{files[0]}: the {self.scenario} track set lacks {missing[:5]}")
        truth = [c for c in cols if tm.TRUTH_MARK in (t[c].title or "")]
        if truth:
            raise ValueError(f"{files[0]}: tagger inputs titled {tm.TRUTH_MARK!r}: {truth}")
        idx = [f"{self.table}_l1TrackIdx", f"{C.TRACK_TABLE}_l1TrackIdx"]
        A = t.arrays(cols + list(dict.fromkeys(idx)), entry_stop=max_events)
        n = ak.to_numpy(ak.num(A[cols[0]]))
        if not np.array_equal(n, counts):
            raise RuntimeError(f"{files[0]}: {self.table} has other track counts than {C.TRACK_TABLE}")
        if not ak.all(A[idx[0]] == A[idx[1]]):
            raise RuntimeError(f"{files[0]}: {self.table}_l1TrackIdx differs from {C.TRACK_TABLE}'s")
        out = {c: ak.to_numpy(ak.flatten(A[f"{self.table}_{c}"])) for c in TRACK_FIELDS + quant_shift.HEAD_FIELDS}
        out.update({k: ak.to_numpy(ak.flatten(A[f"{self.table}_{v}"])) for k, v in START.items()})
        return {k: np.asarray(v, np.float32) for k, v in out.items()}
