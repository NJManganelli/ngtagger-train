"""fisherCondensate exploration: shared paths, file roles, input guard and OT-track extrapolation.

File roles (2026-11-20). The study-tier sample of the SmartPixels study is canon_v5 (refit v3; AAAA / AAAI / IAAA) and
canon_v4 (IIII), TTbar files 1-10 (100 events each) and H->tautau files 1-5, 7, 8 (50 events each). TTbar files 4 and 6
are the protected known-good / gate files of the study: this exploration reads NOTHING from them. Everything here runs on
the remaining 1,150 events (TTbar 1, 2, 3, 5, 7, 8, 9, 10 + all seven H->tautau files), the same events as the existing
1,150-event head sample.

Facts checked on the files (explore1.py, explore2.py):
- L1TSmartPixelsCluster (all 69 columns) and L1TTrack are identical, in the same order, across the AAAA / AAAI / IAAA
  files of one file number and the IIII canon_v4 file, once events are paired by (run, luminosityBlock, event). The
  clusters are therefore read from the AAAA file; a detector scenario is applied by masking surfaces.
- L1PV_z0 == L1GTPV_z0 == L1Vertex_z0 (one GTT vertex per event).
- OT helix convention: rho = +rInv (1/R, |rInv| pT = 0.0114257 GeV/cm), phi_pos(r) = phi0 - asin((d0 + rho (r^2 + d0^2)/2)
  / (r (1 + rho d0))), z(r) = z0 + tanL * s(r), s = (2/rho) asin(rho r / 2). Chosen among the four sign choices by the
  residual to truth-matched clusters (median |r dphi| 232 um barrel against >= 509 um for the others).
"""
from __future__ import annotations

import os
import re

import numpy as np

V5 = "/Volumes/WDMac/smartpixels_scratch/canon_v5"
V4 = "/Volumes/WDMac/smartpixels_scratch/canon_v4"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
BIG = "/Volumes/WDMac/smartpixels_scratch/fisher_condensate"
DOC = os.path.expanduser("~/smartpixels/doc-archive/fisher-condensate")
FIG = os.path.join(DOC, "figures")
PY = os.path.expanduser("~/smartpixels/ngtagger-train/.pixi/envs/default/bin/python")

TTBAR_FILES = [1, 2, 3, 5, 7, 8, 9, 10]          # 4 and 6 protected: never read
HTT_FILES = [1, 2, 3, 4, 5, 7, 8]
PROTECTED_TTBAR = (4, 6)
SCENARIOS = ["AAAA", "AAAI", "IAAA"]
EVENT_ID = ["run", "luminosityBlock", "event"]

# IT surfaces in the cluster table: 1-4 = IL1-IL4 (TBPX), 11-14 = ID1-ID4 (TFPX discs, both sides)
SURFACES = [1, 2, 3, 4, 11, 12, 13, 14]
SURF_NAME = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}


def active_surfaces(scenario: str) -> list[int]:
    """Mask character k (1-based) switches ILk and IDk: 'A' active, 'I' inactive (nano README)."""
    act = []
    for k, ch in enumerate(scenario, start=1):
        if ch == "A":
            act += [k, 10 + k]
    return sorted(act)


def nano_path(sample: str, scenario: str, fnum: int) -> str:
    if sample == "ttbar" and fnum in PROTECTED_TTBAR:
        raise ValueError(f"TTbar file {fnum} is protected (known-good / gate): not read by this study")
    base = V4 if scenario == "IIII" else V5
    if sample == "ttbar":
        return f"{base}/spstudy_{scenario}_f{fnum:02d}_100ev.root"
    return f"{base}/htt/spstudy_{scenario}_htt_f{fnum:02d}.root"


def all_files():
    return [("ttbar", f) for f in TTBAR_FILES] + [("htt", f) for f in HTT_FILES]


def fold_of(sample: str, fnum: int) -> int:
    """Four folds by file (cross-fit): every fold holds two TTbar files and one or two H->tautau files."""
    tt = {1: 0, 9: 0, 2: 1, 10: 1, 3: 2, 7: 2, 5: 3, 8: 3}
    ht = {1: 0, 5: 0, 2: 1, 7: 1, 3: 2, 8: 2, 4: 3}
    return (tt if sample == "ttbar" else ht)[fnum]


# ---------------------------------------------------------------------------------------------------------------
# input guard (truth-leak rule): every model input is screened by its nano title AND by name
# ---------------------------------------------------------------------------------------------------------------
TRUTH_MARK = "TRUTH-ONLY"
# columns that are truth but whose title does not carry TRUTH-ONLY (seen on L1TTrack: genuine, tp_*, tpIdx, ...)
TRUTH_NAME = re.compile(r"(^|_)(tp|gen|Gen|genuine|looselyGenuine|combinatoric|unknown|selTp|selHitClass|"
                        r"clusterMerged|tpEmuClass|tpChargeFrac|tpFromHardInteraction|tpPdgId|tpPt|tpEta)", re.I)
ALLOWED_TABLES = ("L1TTrack_", "L1TSmartPixelsCluster_", "L1PV_", "L1TSmartPixelsTrack_", "L1TSmartPixelsRefitHit_",
                  "L1PuppiCand_", "L1puppiJetSC4_", "L1SC4JetCands_")


def guard_inputs(tree, branches) -> list[str]:
    """Raise if any input branch carries TRUTH-ONLY in its title, or has a truth-like name, or is outside the
    reconstruction tables this study takes inputs from. Returns the branch list with titles (for the report)."""
    bad, out = [], []
    for b in branches:
        title = tree[b].title or ""
        col = b.split("_", 1)[1] if "_" in b else b
        if TRUTH_MARK in title or TRUTH_NAME.search(col) or not b.startswith(ALLOWED_TABLES):
            bad.append(b)
        out.append(f"{b} | {title[:110]}")
    if bad:
        raise ValueError(f"truth or non-reconstruction model inputs refused: {bad}")
    return out


# ---------------------------------------------------------------------------------------------------------------
# OT track extrapolation (straight helix from the track parameters; no fit, no material)
# ---------------------------------------------------------------------------------------------------------------
def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def phi_at_r(r, phi0, d0, rinv):
    arg = (d0 + rinv * (r * r + d0 * d0) / 2) / (r * (1 + rinv * d0))
    return phi0 - np.arcsin(np.clip(arg, -1, 1))


def s_at_r(r, rinv):
    """Transverse arc length from the PCA to radius r (d0 neglected in the arc)."""
    x = np.clip(rinv * r / 2, -1, 1)
    small = np.abs(rinv) < 1e-9
    return np.where(small, r, 2 * np.arcsin(x) / np.where(small, 1, rinv))


def z_at_r(r, z0, tanl, rinv):
    return z0 + tanl * s_at_r(r, rinv)


def r_at_z(z, z0, tanl, rinv):
    """Radius where the helix reaches global z (discs); NaN when it goes the other way or curls up."""
    s = (z - z0) / np.where(np.abs(tanl) < 1e-6, np.nan, tanl)
    s = np.where(s > 0, s, np.nan)
    small = np.abs(rinv) < 1e-9
    r = np.where(small, s, 2 * np.sin(np.clip(rinv * s / 2, -np.pi / 2, np.pi / 2)) / np.where(small, 1, rinv))
    return np.where(np.abs(rinv * s) < np.pi, np.abs(r), np.nan)


def dir_phi_at_r(r, phi0, rinv):
    """Azimuth of the track DIRECTION at radius r (d0 neglected): phi0 - asin(rho r / 2) * 2 = phi0 - rho s."""
    return phi0 - rinv * s_at_r(r, rinv)


def core_width(x):
    """Half of the central 68 % interval."""
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if len(x) < 10:
        return np.nan
    q = np.quantile(x, [0.16, 0.84])
    return float((q[1] - q[0]) / 2)


def full_rms(x, clip=None):
    x = np.asarray(x)
    x = x[np.isfinite(x)]
    if clip is not None:
        x = x[np.abs(x) < clip]
    return float(np.sqrt(np.mean(x ** 2))) if len(x) else np.nan


# ---------------------------------------------------------------------------------------------------------------
# per-track datasets and the fisherTracks z0 window (2026-11-21)
# ---------------------------------------------------------------------------------------------------------------
TRACKS_SUBDIR = os.environ.get("FC_TRACKS", "tracks")    # "tracks": vertex from the AAAA files (built from seedlessRefit
                                                         # tracks); "tracks_otv": the OT-only GTT primary vertex (IIII)


def track_file(sample, fnum):
    return os.path.join(BIG, TRACKS_SUBDIR, f"{sample}_f{fnum:02d}.npz")


# GTT track-vertex association cuts (L1Trigger/L1TTrackMatch/python/l1tTrackVertexAssociationProducer_cfi.py l. 15-16)
GTT_EDGES = np.array([0.0, 0.7, 1.0, 1.2, 1.6, 2.0, 2.4])
GTT_DZ = np.array([0.37, 0.50, 0.60, 0.75, 1.00, 1.60])


def window_cut(eta, name):
    """|z0 - z_vertex| limit [cm] of a window choice: 'gtt' (the association cuts), 'gtt2' (twice), 'flat3' (3 cm)."""
    i = np.clip(np.searchsorted(GTT_EDGES, np.abs(eta), side="right") - 1, 0, len(GTT_DZ) - 1)
    return {"gtt": GTT_DZ[i], "gtt2": 2 * GTT_DZ[i], "flat3": np.full(np.shape(eta), 3.0)}[name]
