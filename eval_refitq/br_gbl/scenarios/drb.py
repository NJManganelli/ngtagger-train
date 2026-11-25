"""Shared definitions of the direct-regression study (doc-archive/br-gbl/TRAINING_STUDY.md).
SCENARIO COPY (scenarios/, doc-archive/br-gbl/ANGLE_QUANT_PLAN.md): every output goes to DRB_SCEN_OUT (one folder per
angle x quantization scenario); the per-file track tables to DRB_SCEN_TABLES (one folder per quantization scenario
and cap kind). The study modules of the parent folder are imported unchanged and see this module as `drb`.

Slots: per inner surface a fixed number of input slots, each holding one SmartPixels cluster of the 98 % OT-only
window as four differences against the OT-only projection:
  u   = r * (phi_cluster - phi_helix(r))                     [cm]   (r-phi position)
  v   = z_cluster - z_helix(r) (barrel), r_cluster - r_helix(z) (discs)  [cm]
  dct = cluster direction cot(theta) - track tan(lambda)     (the beta-like angle, global frame)
  dph = cluster direction azimuth - track direction azimuth at r  [rad] (the alpha-like angle, global frame)
An empty slot holds SENTINEL in all four.
"""
from __future__ import annotations

import os
import sys

import numpy as np

sys.path.insert(1, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))      # the study's own modules
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/fisher_condensate"))
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/track_mvas_unattached_clusters"))
import common as FC  # noqa: E402  (helix; nano_path refuses TTbar files 4 and 6; guard_inputs)

OUT = os.environ["DRB_SCEN_OUT"]
TABLES = os.environ["DRB_SCEN_TABLES"]
for _d in ("tables", "eval", "models", "logs", "cache"):
    os.makedirs(os.path.join(OUT, _d), exist_ok=True)
os.makedirs(TABLES, exist_ok=True)
DOC = os.path.expanduser("~/smartpixels/doc-archive/br-gbl")
WINDOWS = "/Volumes/WDMac/smartpixels_scratch/window_occupancy/windows.json"
SENTINEL = np.float32(-1e9)

SURF = [1, 2, 3, 4, 11, 12, 13, 14]
NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}
SLOTS = {1: 64, 2: 32, 3: 16, 4: 4, 11: 64, 12: 32, 13: 16, 14: 8}
DIFF = ["u", "v", "dct", "dph"]
ANGLE = ("dct", "dph")

# file roles (by file; TTbar 4 and 6 are never read)
SPLIT = {"train": [("ttbar", 1), ("ttbar", 2), ("ttbar", 3), ("ttbar", 5), ("ttbar", 7)],
         "val": [("ttbar", 8)],
         "test": [("ttbar", 9), ("ttbar", 10)],
         "train_htt": [("htt", 1), ("htt", 2), ("htt", 3), ("htt", 4), ("htt", 5)],
         "val_htt": [("htt", 7)], "test_htt": [("htt", 8)]}

# Mixed assignment (2026-11-22, the coordinator's choice): H->tautau 1, 2, 3 training, 4 validation, 5 test.
# H->tautau 7 and 8 are in no role: no script run with DRB_SPLIT=mixed opens them (the clean final check).
PREFIX = "rk"
if os.environ.get("DRB_SPLIT") == "mixed":
    SPLIT = {"train": [("ttbar", 1), ("ttbar", 2), ("ttbar", 3), ("ttbar", 5), ("ttbar", 7)],
             "val": [("ttbar", 8)], "test": [("ttbar", 9), ("ttbar", 10)],
             "train_htt": [("htt", 1), ("htt", 2), ("htt", 3)], "val_htt": [("htt", 4)], "test_htt": [("htt", 5)]}
    PREFIX = "rkmx"

OT_IN = ["rInv", "phi", "tanL", "z0", "d0", "cov_rInv_rInv", "cov_phi_phi", "cov_tanL_tanL", "cov_z0_z0",
         "cov_d0_d0", "chi2XYRed", "chi2ZRed", "chi2BendRed", "nStubs", "hitPattern", "trkMVA1"]
OT_FEAT = (["ot_rInv", "ot_phi", "ot_tanL", "ot_z0", "ot_d0", "ot_cov_rInv", "ot_cov_phi", "ot_cov_tanL", "ot_cov_z0",
            "ot_cov_d0", "ot_chi2XYRed", "ot_chi2ZRed", "ot_chi2BendRed", "ot_nStubs", "ot_trkMVA1"]
           + [f"ot_hitPattern_bit{b}" for b in range(7)])
PARAMS = ["d0", "z0", "rInv", "phi", "tanL"]
ETA_BENCH = [("|eta|<0.1", 0.0, 0.1), ("0.3-0.5", 0.3, 0.5), ("0.7-0.9", 0.7, 0.9), ("1.3-1.5", 1.3, 1.5),
             ("1.7-1.9", 1.7, 1.9), ("2.1-2.3", 2.1, 2.3), ("|eta|>=2.3", 2.3, 9.9)]


def slot_layout(slots=None):
    """(offsets per surface, total slots)."""
    slots = slots or SLOTS
    off, n = {}, 0
    for s in SURF:
        off[s] = n
        n += slots[s]
    return off, n


def slot_names(slots=None):
    slots = slots or SLOTS
    return [f"{NAME[s]}_slot{k:03d}_{d}" for s in SURF for k in range(slots[s]) for d in DIFF]


def table_path(sample, fnum, tag=""):
    return os.path.join(TABLES, f"{sample}_f{fnum:02d}{tag}.npz")


def core(x):
    """Half of the 16-84 % interval."""
    if len(x) < 20:
        return np.nan
    q = np.quantile(x, [0.16, 0.84])
    return float(q[1] - q[0]) / 2


def w95(x):
    """Half of the 2.5-97.5 % interval."""
    if len(x) < 40:
        return np.nan
    q = np.quantile(x, [0.025, 0.975])
    return float(q[1] - q[0]) / 2
