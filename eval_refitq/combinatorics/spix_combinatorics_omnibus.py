#!/usr/bin/env python
"""OMNIBUS of SmartPixels companion plots: how each refit family works and performs.

*** THIS SCRIPT IS DELIBERATELY AN OMNIBUS. *** Each study is a `study_*` function registered in
SECTIONS, takes the same prepared arrays, and returns a dict of numbers for the JSON sidecar. Add a
function, register it, done -- do not fork this script. Studies with their own inputs and no use for
the per-crossing arrays live in sibling modules imported here (omnibus_support for shared helpers).

ORGANISATION, by refit family (doc-archive/br-gbl/OMNIBUS_REVIEW.md gives the reasons):
  0   common opening     the clusters' angles (a stand-in for the sensor) and the OT track every
                         family starts from
  1a  seedlessRefit      OT track + IT clusters, first variant: the Kalman refit (not quite hardware
                         compatible). Naive projection (OT track alone), informed projection (after
                         Kalman updates surface by surface), cluster selection, covariance check
  1b  seedlessRefit      production variant: BR-GBL (omnibus_brgbl.py; reads a point folder of the
                         chain's Python reference, --brgbl-point): windows, ranking forests, the
                         broken-line fit, every track MVA; one figure per question into --figdir
  2   parallelFit        IT-only seeds and fits matched to OT tracks: the IT seeding studies
  3   jointFit           IT + OT seeding, then a fit: the IT + OT seed-pair study
  A-C appendices         Kalman sigma cones, seeding support, the stand-in's sigma table
  D   retired            studies the design no longer needs, kept until their removal is confirmed
The seeding studies (2, 3) are BARREL-ONLY BY DESIGN: the seeders they run (tracklet_topology_cost,
tp_findability) implement the barrel IT seeds only, so they get the barrel clusters. Seeding
development is on hold; those studies are kept as they were.

INPUTS. Elements 16Aug26-v3 nanos (GUID names). The four sealed files of that campaign are dropped
from every input list before anything is opened (omnibus_support.expand_inputs). Events are keyed by
their position in the given file list: never pass files of two campaigns in one list (Elements reuses
run/lumi/event numbers), and join across lists on sample + file + (run, lumi, event).

    <python> eval_refitq/combinatorics/spix_combinatorics_omnibus.py \
        -i <nano.root ...> -o <outdir> --geometry <module geometry JSON> [--emulated-mask AAAA]

THE KALMAN REFIT'S PER-CROSSING TABLE. Many studies read L1TSmartPixelsRefitHit[SeedlessRefit<mask>],
the Kalman refit's record of each predicted crossing, joined to the cluster table on (event, detId).
Nanos made since BR-GBL became the default SmartPixels track (v2p6pre3) do not carry it: on those the
studies that need it are recorded as skipped, the naive projection is drawn without its cross-check
against CMSSW, and the Kalman-updated projection runs as a Python emulation for --emulated-mask.
Where the table exists, --variants picks the refit variants: activeSP masks of a COEXIST nano (tables
...SeedlessRefit<mask>), "canonical" for the unsuffixed tables of a one-build nano (mask from its
ParameterSets, or --canonical-mask), or "all". Several variants: the per-variant studies write one
page each into <outdir>/<variant>/, the shared ones one page in <outdir>.

THE CONE of the Kalman-variant studies is built from the OT-track covariance: projOTSigX/Y =
sqrt(diag(H C H^T)) projected to the module, with NO Kalman updates -- the single-shot cold start.
q68 -> 1.00 sigma, q95 -> 1.96 sigma per coordinate. It excludes the measurement term: the question
is how big the search region must be, not how well a cluster fits.

SURFACES. The barrel layers IL1-IL4 and the discs ID1-ID4 (TFPX disks 1-4, both sides). Every
per-layer quantity is per SURFACE, with the nano's codes: 1-4 = IL1-IL4, 11-14 = ID1-ID4. An activeSP
mask character k instruments ILk AND IDk ("AIAI" = IL1, IL3, ID1, ID3). On a disc module local x is
r-phi and local y the RADIUS.

MONITOR. Every run writes spix_monitor_summary.json (key numbers + provenance) into <outdir>;
compare two runs with monitor_diff.py.

FIGURES: one per panel, each with a title that states the result and its own caption (omnibus_support.say), returned
by main() for the notebooks (make_notebooks.py); a study's own further pages and tables are collected beside them
(omnibus_support.Pages). From the command line they are written as PNG and JSON files. One style for all of it
(omnibus_support.STYLE, the BR-GBL section's).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time

import awkward as ak
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
import textwrap
from typing import NamedTuple

import numpy as np
from statistics import NormalDist
import uproot

from ngtagger.data import spix_nano as SPN

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import omnibus_support as OSU   # noqa: E402
import omnibus_brgbl as BRG     # noqa: E402

SENTINEL = -900.0
LAYERS = SPN.BARREL                    # IL1-IL4: the barrel-only (seeding) studies
SURFACES = SPN.SP_SURFACES             # IL1-IL4, ID1-ID4: every per-surface study
SNAME = {s: SPN.surface_name(s) for s in SURFACES}
CONES = {"q68": 1.0, "q95": 1.959964}
RETIRED = "Retired study, kept until its removal is confirmed. "
CONE_WORDS = {"q68": "within 1σ on both axes", "q95": "within 1.96σ on both axes"}
PT_EDGES = np.array([2, 3, 4, 6, 10, 20, 1e9])
ETA_EDGES = np.array([-2.4, -1.6, -0.8, 0.0, 0.8, 1.6, 2.4])
CLUSTER_TABLE = SPN.CLUSTER_TABLE
REF = "L1TTrack"
# eta bin EDGES for the cot(theta) resolution study; cot(theta) = sinh(eta)
ETA_RES_EDGES = np.array([0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4])
Z_HALF_RANGE_CM = 15.0   # +-z0 span a seeding stage would have to slice


# --------------------------------------------------------------------------
# GLOSSARY -- every term this script prints or plots, defined
# --------------------------------------------------------------------------
# Rendered, a few terms at a time, beside the detail pages that use them (the projection pages, the spare
# panel of the sweep figure); not written out as a file. Assume the reader has NOT been in the
# conversation these numbers came from: several of these terms look like each other
# (qX vs pXX), several are conditional in ways that change their meaning
# (containment), and one is a trap (max). None of that is guessable from a column
# heading.
GLOSSARY = [
    ("crossing",
     "One track's PREDICTED intersection with one instrumented module. The unit "
     "most per-surface quantities are counted in -- not a track, not a cluster. One "
     "track normally has one crossing per instrumented surface it reaches."),
    ("surface  (IL1-IL4, ID1-ID4)",
     "An inner-tracker surface the refit visits: the barrel layers IL1-IL4 (codes "
     "1-4) and the discs ID1-ID4 (codes 11-14; TFPX disks 1-4, both sides). The "
     "refit visits the surfaces in PATH order along the OT track, outermost first: "
     "e.g. IL4, IL3, IL2, IL1 for a central track, ID4, ID3, ID2, ID1, IL1 for a "
     "forward one. On a disc module local x is r-phi and local y the RADIUS."),
    ("cluster",
     "A reconstructed group of adjacent fired pixels: one measurement. NOT a single "
     "pixel -- an inclined track fires several pixels and they form one cluster."),
    ("cone / search window",
     "The region around the predicted position on a module inside which clusters are "
     "accepted as CANDIDATES for the refit. Half-width is k times the projected "
     "track uncertainty, applied per axis (local x and local y independently)."),
    ("qX  (cone quantile)",
     "HOW WIDE THE CONE IS -- an INPUT, a design choice. Expressed as the central "
     "Gaussian probability per axis: k = Phi^-1((1+X/100)/2), so q68->k=1.00, "
     "q95->k=1.96, q99->k=2.58, q99.9->k=3.29, q99.99->k=3.89. NOMINAL ONLY: it "
     "assumes unit-width pulls. Ours are 0.81-1.52, so qX is NOT the achieved "
     "efficiency. Use the measured containment for that."),
    ("pXX  (percentile)",
     "WHERE A TRACK SITS in a distribution over tracks -- an OUTPUT. p99 = the "
     "99th-percentile track, i.e. 1 track in 100 is busier. NOT a cone width. "
     "qX and pXX look alike and are unrelated: qX is the window you choose, pXX "
     "describes the spread of what that window returns."),
    ("k  /  k_sigma",
     "Cone half-width in units of the projected track uncertainty. The quantity "
     "actually used in the cut |residual| < k*sigma."),
    ("containment",
     "MEASURED hit-finding efficiency, per crossing, CONDITIONAL ON THE HIT "
     "EXISTING. Denominator: crossings where the correct cluster exists on that "
     "module. Numerator: those where it also falls inside the cone. So it does not "
     "penalise a hit that was never produced, and it is NOT the probability the "
     "refit then PICKS that cluster (that is selection, measured separately). "
     "Averaged over crossings, so builds instrumenting different layers average "
     "different layer mixes -- L1 crossings are intrinsically harder, which is why "
     "an L1-instrumented build scores lower without the algorithm being worse."),
    ("local frame  /  local x, local y",
     "The module's own coordinate system. LOCAL X is the FINE-pitch axis (25 um) and "
     "points along r-phi, i.e. the BENDING plane; LOCAL Y is the coarse axis (100 um) "
     "and points along z on a barrel module, along the RADIUS (inward) on a disc "
     "module. Verified from the CPE resolutions: median sigX = 3.0 um against sigY "
     "= 12.5 um (barrel). Local z is the module NORMAL."),
    ("cotAlpha  (ALPHA = BENDING)",
     "p_x_local / p_z_local, PixelAV convention -- the track's angle in the local x "
     "direction, hence the BENDING-PLANE (r-phi) angle. NOTE it carries almost no pT "
     "information by itself: median |cotAlpha| is flat against pT at every layer "
     "(L1: 0.147 / 0.148 / 0.148 / 0.146 over pT 2-3, 3-5, 5-10, 10+ GeV), because "
     "its value at a barrel module is set by geometry and module tilt rather than by "
     "curvature. Its use is COMPATIBILITY -- does this cluster's angle match what the "
     "track predicts here -- not measuring pT."),
    ("cotBeta  (BETA = LONGITUDINAL)",
     "p_y_local / p_z_local -- the angle in the local y (z) direction, hence the "
     "LONGITUDINAL (r-z) angle, essentially cot(theta) at the module. Verified: "
     "corr(|cotBeta|, |global cot(theta)|) = +0.956 with median difference 0.0089. "
     "The correlation WITHOUT absolute values is only +0.19, because the sign of "
     "local y relative to global z flips module to module -- the same orientation "
     "ambiguity that produced the global-direction sense bug."),
    ("cone is 2D, not phi-only",
     "The candidate cut is a BOX in both local coordinates: |dx| < k*sigma_x AND "
     "|dy| < k*sigma_y, applied independently per axis. So it constrains r-phi and z "
     "together. It uses POSITION ONLY -- no angle information enters the candidate "
     "count, so every combination number here is the no-angle case, and applying "
     "alpha/beta compatibility on top would reduce it further."),
    ("module boundary  (KNOWN BIAS)",
     "Candidates are joined to a crossing by EXACT detId, so a cluster just across a "
     "module edge is invisible even when it lies geometrically inside the cone. "
     "Modules are 3.38 x 4.33 cm. Measured fraction of crossings whose cone reaches "
     "past an edge: 5.0% / 6.7% / 8.2% at q99 / q99.9 / q99.99 for the refit-order "
     "cone, and 8.6% / 11.6% / 14.2% for the seed cone; worst at L4 (14.9%), which is "
     "first-visited and so has the widest cone, mildest at L1 (2.4%). Combination "
     "counts are therefore biased LOW by roughly that much. Separately, the real "
     "system does not project to one module at all -- it sees the aggregate clusters "
     "of an eta x phi sector board -- so these are a FLOOR that assumes perfect "
     "module targeting."),
    ("correct / true cluster",
     "The cluster whose DOMINANT TrackingParticle is the TP the track was matched "
     "to. Dominance is by charge, winner-takes-pixel."),
    ("combinations / track",
     "The number of hit tuples (one cluster per crossed surface) one refit must "
     "test = PRODUCT of the candidate counts over the INSTRUMENTED surfaces it "
     "crosses (IL1-IL4 and ID1-ID4). A surface with no candidate contributes a "
     "factor of 1, not 0, because the refit skips it and carries on. "
     "Worked: 2,1,0,2 -> 2*1*1*2 = 4;  3,2,1,1 -> 6. Pinned by "
     "tests/test_combination_counting.py."),
    ("activeSP  /  A  /  I",
     "Four-character mask; character k describes the barrel layer ILk AND the disc "
     "IDk together. A = that pair IS instrumented with smart pixels; I = it is not. "
     "An uninstrumented surface delivers NO data at L1 latency at all -- "
     "conventional pixels are read out only after an L1 accept -- so it contributes "
     "nothing to L1 track building, not even a position. Each mask is therefore a "
     "candidate DETECTOR BUILD, not an algorithm setting. Example: AAII = IL1, IL2, "
     "ID1, ID2 instrumented, IL3, IL4, ID3, ID4 not."),
    ("nSP", "Number of instrumented layers = count of 'A' in the mask."),
    (">=2hit / >=3hit  (viability)",
     "Fraction of tracks to which the refit actually attached that many hits. 0% for "
     "every two-layer build is STRUCTURAL (only two layers exist to be hit), not a "
     "performance statement."),
    ("projOTSig{X,Y}",
     "Projected track uncertainty from the OT-track covariance alone -- single shot, "
     "no refit updates. The naive cone."),
    ("projSig{X,Y}",
     "RUNNING projected track uncertainty: after multiple-scattering Q has been "
     "added and before this layer's own update. The refit-order cone. Tightens as "
     "the refit walks inward, so the same layer has different widths in different "
     "builds depending on how deep it is visited."),
    ("outsideIn",
     "The refit's layer visit order: outermost instrumented layer first, working "
     "inward. The FIRST-visited layer gets no update and so carries the raw seed "
     "cone."),
    ("pull",
     "(measured - predicted) / claimed uncertainty. Width 1.0 means the claimed "
     "uncertainty is honest; 4.1 means it claims 4x better precision than it has."),
    ("Q  (process noise)",
     "Multiple-scattering term added to the covariance before projecting, so the "
     "cone grows to reflect material the track passed through. Without it the "
     "covariance only ever shrank."),
    ("nonant",
     "One ninth of the azimuth, 2*pi/9 = 698 mrad. The L1 track finder's phi sector, "
     "carried in the nano as phiSector 0-8. Sectors OVERLAP: each spans about 1031 "
     "mrad, so roughly 167 mrad of shared region per side, which is how tracks near a "
     "boundary are still found. Note etaSector exists in the nano but is an unfilled "
     "sentinel (constant 99), so there is no eta sectoring to inherit."),
    ("fixed eta-phi grid  /  bin",
     "In a refit-only design the pre-processing has NO TRACK KNOWLEDGE -- it runs in "
     "parallel with OT track finding and must finish before any track exists. So "
     "clusters are binned onto an ABSOLUTE eta-phi grid, and the only track-dependent "
     "step is a projection choosing which bin to read. THE BIN IS THE SELECTION: no "
     "cone cut is applied, and whatever landed in the bin is what a refit tests."),
    ("f  (bin width multiple)",
     "Bin width expressed as a multiple of that layer's q99 offset between the desired "
     "cluster and the NAIVE projection. f=1 means the bin is as wide as the 99th "
     "percentile offset. NAIVE because binning precedes the refit, so only the OT seed "
     "projection exists (308 um at L1, not the refit-order 37 um) -- sizing against the "
     "refit cone would be circular."),
    ("offset grids  (1grid / 2grid_phi / 4grid)",
     "A single grid leaves the projection at an arbitrary PHASE inside its bin, so a "
     "one-bin read guarantees NOTHING: a cluster just past the edge sits in the "
     "neighbour. Storing the same clusters in offset grids -- edges of one passing "
     "through centres of another -- lets the track pick the grid whose bin centre its "
     "projection lands nearest. Measured at matched containment (~90%, one read): "
     "1grid_1bin needs f=4 and gives 2293 combinations per track; 4grid_1bin needs f=2 and "
     "gives 55, a 42x improvement for 4x the storage. 2grid_phi_1bin buys almost nothing "
     "(2367) because the ETA phase is still arbitrary -- offsetting one dimension while "
     "the other stays misaligned does not help. Both offsets are needed."),
    ("reads  /  neighbour radius",
     "READS is how many bins are fetched per track per layer. The projection lands in "
     "exactly ONE bin; the NEIGHBOUR RADIUS says how many bins outward are fetched as "
     "well, so reads = (2*radius + 1)^2 -- radius 0 is a single bin, radius 1 is a 3x3 "
     "block, i.e. 9 reads. The ring exists because one grid guarantees nothing: a "
     "projection near a bin edge leaves the desired cluster in the neighbour, and "
     "reading the ring recovers it at 9x the bandwidth. Offset grids are the "
     "alternative -- they buy the same protection with 1 read and more storage. Which "
     "is preferable depends on whether bandwidth or memory binds."),
    ("max  (AVOID)",
     "Largest single-track value in the sample. An extreme-value statistic on a "
     "heavy tail: it DOES NOT CONVERGE and grows with the number of events "
     "processed (AIAI: 54 at 100 events, 550 at 500). Rankings built on it reverse "
     "when events are added. Use p99."),
    # ---- OT-only projection study (ot_projection.py) ---------------------
    ("OT-only projection",
     "The OT track's own helix and fit covariance projected onto the inner-tracker "
     "surfaces (IL1-IL4, ID1-ID4) with NO Kalman update and NO multiple-scattering "
     "term: what a refit knows before it has included any IT cluster. Each surface "
     "is projected independently from the OT fit, so IL1 is not informed by IL4. Computed "
     "outside the refit (ot_projection.py) and cross-checked against the "
     "producer's own OT-track projection (projOT*) on every shared crossing."),
    ("surface projection",
     "One OT track projected to one IT surface (a barrel layer, or the disc on the "
     "side it heads to). It may span SEVERAL modules: the ellipse is evaluated on "
     "every module it overlaps, not only on the one the helix lands in, which "
     "removes the 'module boundary' bias above."),
    ("4-sigma ellipse",
     "Mahalanobis distance d < 4 in the module's local (x, y), with the 2x2 "
     "covariance J C J^T: C is the OT fit's helix covariance (L1TTrack_cov_*), J the "
     "numerical Jacobian of the local position with respect to (rInv, phi, tanL, "
     "z0, d0). Evaluated in the frame of the module each cluster is on. The OT "
     "covariance is OPTIMISTIC (see the pull widths printed with the study), so "
     "'4 sigma' of the claimed covariance is fewer true sigma."),
    ("majority-owner TP",
     "The TrackingParticle owning the most GENUINE stubs of the OT track: the "
     "particle the track is for. Its IT clusters are the TARGETS of the refit."),
    ("foreign stub",
     "A GENUINE stub (both clusters from one TP) whose TP is NOT the majority "
     "owner: a real piece of another particle on this track."),
    ("fake stub",
     "A stub that is not genuine: stub-level combinatoric (its two clusters come "
     "from different TPs) or unknown (no TP: noise, out-of-time pileup). Its TPs are "
     "not recorded, so a fake stub cannot name a co-owner. 'Combinatoric' is "
     "deliberately NOT used as a track class: CMSSW uses it for tracks, L1TOTStub for "
     "stubs, and they mean different things."),
    ("track classes  (perfect / foreign-1 / foreign-2+ / fake-1 / fake-2+ / foreign-fake)",
     "By the stubs the OT track is built from. perfect: every stub genuine and owned "
     "by the majority TP. foreign-1 / foreign-2+: 1 / 2 or more foreign stubs, no "
     "fake stub. fake-1 / fake-2+: 1 / 2 or more fake stubs, no foreign stub. "
     "foreign-fake: at least one of each. NB CMSSW's L1TTrack_genuine is NOT "
     "'perfect': it can carry ONE fake stub (1,224 of 17,882 genuine-flagged tracks "
     "on PU200 ttbar)."),
    ("excluded tracks  (tie / no-owner / unjoined / covariance absent)",
     "Not in any class, counted and printed with every result. tie: two TPs own the "
     "same, largest number of genuine stubs, so there is no target. no-owner: no "
     "genuine stub. unjoined: a stub whose truth could not be joined. covariance "
     "absent: L1TTrack_cov_* all zero."),
    ("A  (target)  /  A-in  /  A-out",
     "A cluster of the majority-owner TP anywhere on the surface. A-in lies inside the "
     "4-sigma ellipse, A-out outside; A-out residuals are taken on the target's own "
     "module, so they are frame-consistent too. Containment = fraction of surface "
     "projections with at least one A-in, among those where an A cluster exists."),
    ("B1 / B2 / B3  (background inside the ellipse)",
     "Every other cluster inside the 4-sigma ellipse. B1: owned by a TP that also "
     "owns a foreign stub of this track (the trap a contaminated track sets for "
     "itself). B2: owned by any other TP. B3: no TP (unlinked: mostly soft "
     "sub-0.1 GeV deposits, delta rays, curlers). With the emulator angle source "
     "(angleSource emu: every cluster gets an angle, class C for those without a "
     "trustworthy truth helix) B3 clusters carry an angle like any other, so the "
     "angle-using metrics charge them their mismatch; on payload-era nanos they "
     "carried none, and purities against B3 were not representative there."),
    # ---- the refit monitor (section F) ------------------------------------
    ("core RMS / full RMS",
     "The project's resolution convention: the core RMS is the RMS about ZERO of "
     "the residuals kept by an iterative 3-sigma clip about the mean (so a bias "
     "counts), quoted with the fraction outside the core; the full RMS is the plain "
     "RMS of all residuals."),
    ("pull / coverage",
     "Residual over the uncertainty the fit or table claims for it; width 1 = honest. "
     "Coverage = fraction of |pull| < 1, 2, 3 (Gaussian 0.683, 0.954, 0.997)."),
    ("width68",
     "(q84 - q16) / 2 of a distribution: the emulator sigma table's own definition of "
     "an angle resolution, used wherever a measured width is compared with it."),
    ("class T / class C  (tpEmuClass)",
     "The emulator's two routes. T: the cluster has a TP whose helix passes within "
     "1 cm (truth-consistent) and its angle is the SmartPixels response on the truth. "
     "C: everything else (no TP, delta rays, loopers) -- angle from a CNN plus a donor "
     "residual; its 'true' angle (the dominant TP's helix) is unreliable."),
    ("sigma table",
     "The emulator's angle-resolution lookup (emuSigmaSet, e.g. spix_emu_sigma_v2.json): "
     "sigma per surface and |reported cot|, the error the refit gives every emitted "
     "angle. Read from the nano's ParameterSets, its sha256 recorded in the monitor."),
    ("correct hit / wrong hit",
     "An accepted refit hit whose cluster belongs to the OT track's TP "
     "(L1TTrack_tpIdx; the producer's selHitClass 0) / to another TP or none (1, 2)."),
    ("innovation pull",
     "(cluster - running projection) / sqrt(track projected variance + cluster "
     "variance): the KF's own consistency test on a surface (pullX/Y/Alpha/Beta)."),
    ("residual  (du, dv, dcotAlpha, dcotBeta)",
     "Cluster minus OT-only projection, in the local frame of the module the "
     "cluster is on, after projecting the track onto THAT module's plane: du, dv in "
     "um (on a disc: r-phi, radius); dcotAlpha, dcotBeta unitless, cluster = the "
     "sensor's angle estimate "
     "(localCotAlpha/Beta), track = the helix direction taken through the same "
     "GeomDet::toLocal. Clusters without an angle estimate enter the position "
     "panels only."),
]


def _glossary_text(width=94, terms=None):
    out = []
    for term, body in GLOSSARY:
        if terms is not None and term not in terms:
            continue
        out.append(f"{term}")
        out.extend("    " + l for l in textwrap.wrap(body, width - 4))
        out.append("")
    return "\n".join(out).rstrip()


def robust_sigma(a):
    """MAD-scaled width and the half 16-84 interval, as (mad, q68).

    Both are quoted because they disagree exactly when it matters: the
    cot(theta) residual has tails, and a plain std would chase them.
    """
    a = a[np.isfinite(a)]
    if len(a) < 20:
        return float("nan"), float("nan")
    mad = 1.4826 * np.median(np.abs(a - np.median(a)))
    lo, hi = np.percentile(a, [16, 84])
    return float(mad), float(0.5 * (hi - lo))


# --------------------------------------------------------------------------
# ANGLE-CAP SENTINEL -- run on every invocation, before any study
# --------------------------------------------------------------------------
# A measured cluster angle is used only when |cot| <= SPN.MEAS_ANGLE_MAX_ABS (12,
# the refit's seedlessRefitMeasAngleMaxAbs; ~85 deg from normal incidence). Payload-era
# producers cleared hasAlpha/hasBeta beyond it; the emu producers set them on every
# cluster, so the loader's cap is now the only protection. This counts, per angle
# (alpha, beta, and the pair that globalClusterPhi/CotTheta are built from) and per
# surface / TP link / tpEmuClass, how many valid angles pass and fail the cap, and
# WARNs when a cell's failing fraction exceeds FACTOR x its reference (a band
# measured once per producer era, stored in ANGLE_CAP_REFERENCE with provenance).
ANGLE_CAP_REFERENCE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "angle_cap_reference.json")
ANGLE_CAP_FACTOR = 2.0
_SENTINEL_COLS = ["surface", "hasAlpha", "hasBeta", "localCotAlpha", "localCotBeta", "tpIdx"]


def angle_cap_census_files(files, step=10):
    """SPN.angle_cap_census over every cluster (barrel + ID1-ID4) of `files`,
    with the STORED flags. Returns (census, era, n_events): era 'emu' when every
    cluster has both flags set (the emu producers), else 'payload'."""
    acc, n_ev = None, 0
    with uproot.open(f"{files[0]}:Events") as t:
        keys = t.keys()
    cols = _SENTINEL_COLS + (["tpEmuClass"] if SPN.has_column(keys, CLUSTER_TABLE, "tpEmuClass") else [])
    br = SPN.cluster_branches(keys, cols, disc_scope="sp", cap_angles=False)
    for A in uproot.iterate([f"{f}:Events" for f in files], br, step_size=step):
        if MAX_EVENTS is not None and n_ev >= MAX_EVENTS:
            break
        A = A[:MAX_EVENTS - n_ev] if MAX_EVENTS is not None else A
        D, n = SPN.flat_clusters(A, cols, disc_scope="sp", cap_angles=False)
        n_ev += len(n)
        g = SPN.angle_cap_groups(D["surface"], D["tpIdx"], D.get("tpEmuClass"))
        acc = SPN.angle_cap_census_add(acc, SPN.angle_cap_census(D, g))
    a = acc["angles"]
    emu = all(a[x]["all"]["n_flag_set"] == a[x]["all"]["n_total"] for x in ("alpha", "beta"))
    return acc, ("emu" if emu else "payload"), n_ev


def _angle_cap_compare(census, era, ref_path=ANGLE_CAP_REFERENCE):
    """Attach reference band and status to every cell; returns (cells, n_warn, ref_meta).
    Band = FACTOR x max(ref frac_fail, 1 / ref n_valid): the floor keeps a cell whose
    reference saw no failure from warning on the first one."""
    try:
        with open(ref_path) as fh:
            R = json.load(fh)
    except FileNotFoundError:
        R = {}
    E = R.get("eras", {}).get(era)
    factor = R.get("factor", ANGLE_CAP_FACTOR)
    rows, n_warn = [], 0
    for ang, cells in census["angles"].items():
        for lab, c in cells.items():
            r = (E or {}).get("cells", {}).get(ang, {}).get(lab)
            band, status = None, "no reference"
            if r is not None and r["n_valid"] > 0:
                band = factor * max(r["frac_fail"] or 0.0, 1.0 / r["n_valid"])
                if c["frac_fail"] is None:
                    status = "no valid angle"
                elif c["frac_fail"] > band:
                    status, n_warn = "WARNING", n_warn + 1
                else:
                    status = "ok"
            rows.append(dict(c, angle=ang, group=lab, ref_frac_fail=None if r is None else r["frac_fail"],
                             band=band, status=status))
    meta = ({k: v for k, v in E.items() if k != "cells"} if E else None)
    return rows, n_warn, {"reference_file": ref_path, "era": era, "factor": factor,
                          "rule": R.get("rule"), "reference": meta}


def _fmt_frac(f):
    return "-" if f is None else f"{100 * f:.3f}%"


def angle_cap_sentinel(files, outdir, ref_path=ANGLE_CAP_REFERENCE):
    """Count, print, compare with the reference band, and return the table (its header in "head").
    Returns the JSON block."""
    census, era, n_ev = angle_cap_census_files(files)
    rows, n_warn, meta = _angle_cap_compare(census, era, ref_path)
    print(f"\nANGLE-CAP SENTINEL  |cot| <= {SPN.MEAS_ANGLE_MAX_ABS:g}   era={era}  events={n_ev}  "
          f"reference={os.path.basename(ref_path)}"
          + ("" if meta["reference"] else "  (NO REFERENCE FOR THIS ERA: counts only)"))
    print(f"  {'angle':9s} {'group':18s} {'N total':>10s} {'N valid':>10s} {'N pass':>10s} "
          f"{'N fail':>8s} {'frac fail':>10s} {'dropped':>8s} {'band':>9s}  status")
    for r in rows:
        print(f"  {r['angle']:9s} {r['group']:18s} {r['n_total']:10d} {r['n_valid']:10d} "
              f"{r['n_pass']:10d} {r['n_fail']:8d} {_fmt_frac(r['frac_fail']):>10s} "
              f"{r.get('n_dropped_by_cap', 0):8d} {_fmt_frac(r['band']):>9s}  {r['status']}")
    for r in rows:
        if r["status"] == "WARNING":
            print(f"WARNING *** ANGLE-CAP SENTINEL: {r['angle']} {r['group']}: "
                  f"{_fmt_frac(r['frac_fail'])} of valid angles fail |cot| <= "
                  f"{SPN.MEAS_ANGLE_MAX_ABS:g}, above the band {_fmt_frac(r['band'])} "
                  f"({meta['factor']:g} x the {era} reference {_fmt_frac(r['ref_frac_fail'])}). "
                  "The input's angle population differs from the reference: check the producer.")
    if n_warn:
        print(f"WARNING *** ANGLE-CAP SENTINEL: {n_warn} cell(s) outside the band")
    ref = meta["reference"] or {}
    head = (f"input: {', '.join(os.path.basename(f) for f in files)}   events {n_ev}   era {era} "
            f"(emu = every cluster has both flags set)\n"
            f"valid = not the -999 fill; frac fail = N fail / N valid; dropped by cap = stored flag set "
            f"but not usable (what the loader removes; a -999 under a set flag included)\n"
            f"direction = the (alpha, beta) pair globalClusterPhi/CotTheta are built from: valid when "
            f"both are, passing when both pass\n"
            f"band = {meta['factor']:g} x max(ref frac fail, 1/ref N valid);  reference: "
            f"{ref.get('source', 'none for this era')}  ({ref.get('n_events', '-')} events)\n"
            f"cells outside the band: {n_warn}")
    return {"max_abs": census["max_abs"], "era": era, "n_events": n_ev, "n_warnings": n_warn,
            "band": meta, "cells": rows, "head": head}


def write_angle_cap_reference(files, ref_path=ANGLE_CAP_REFERENCE):
    """Measure the census on `files` and store it as the reference of their era."""
    import datetime
    import subprocess
    census, era, n_ev = angle_cap_census_files(files)
    try:
        with open(ref_path) as fh:
            R = json.load(fh)
    except FileNotFoundError:
        R = {}
    R.setdefault("description",
                 "Reference failing fractions of the measured-angle cap |cot| <= max_abs, per "
                 "angle x cluster group, one entry per producer era. Read by the omnibus's "
                 "angle-cap sentinel; regenerate with spix_combinatorics_omnibus.py "
                 "--write-angle-cap-reference -i <file>.")
    R["rule"] = ("WARNING when a cell's frac_fail > factor x max(reference frac_fail, "
                 "1 / reference n_valid), using the reference of the input's era (emu when "
                 "every cluster has hasAlpha = hasBeta = 1, else payload)")
    R["factor"], R["max_abs"] = ANGLE_CAP_FACTOR, census["max_abs"]
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        commit = subprocess.run(["git", "-C", here, "rev-parse", "--short", "HEAD"],
                                capture_output=True, text=True).stdout.strip()
        if subprocess.run(["git", "-C", here, "status", "--porcelain", "--",
                           os.path.abspath(__file__)], capture_output=True, text=True).stdout.strip():
            commit += " + uncommitted changes to this script"
    except OSError:
        commit = None
    R.setdefault("eras", {})[era] = {
        "source": ", ".join(os.path.abspath(f) for f in files), "n_events": n_ev,
        "created": datetime.date.today().isoformat(), "code_commit": commit,
        "cells": {a: {lab: {"frac_fail": c["frac_fail"], "n_valid": c["n_valid"],
                            "n_fail": c["n_fail"]} for lab, c in cells.items()}
                  for a, cells in census["angles"].items()}}
    with open(ref_path, "w") as fh:
        json.dump(R, fh, indent=1)
    print(f"wrote the {era} reference ({n_ev} events) into {ref_path}")


# --------------------------------------------------------------------------
# loading + the (event, detId) join
# --------------------------------------------------------------------------
# A nano carries one or more SmartPixels REFIT VARIANTS: a prompt SP track table
# plus its per-crossing refit hit table.
#   COEXIST   several activeSP builds refitted side by side in one job; tables
#             L1TSmartPixels{RefitHit,Track}SeedlessRefit<mask>, variant named by
#             its mask (AAIA = IL1, IL2, IL4 instrumented).
#   CANONICAL one build per job (L1TSPStudyNano + @SPActiveLayers<mask>); the
#             unsuffixed L1TSmartPixels{RefitHit,Track}, variant named "canonical".
#             Its mask comes from the job's ParameterSets (the SP track producer's
#             smartPixelsActiveLayers) or from --canonical-mask.
# The study runs on the variants chosen with --variants, never on an implicit
# pick. Only the PROMPT tables are read; the Ext (extended) twins are not used.
CANONICAL = "canonical"
CANONICAL_HIT = "L1TSmartPixelsRefitHit"
COEXIST_HIT_PREFIX = "L1TSmartPixelsRefitHitSeedlessRefit"
MASK_RE = re.compile(r"^[AI]{4}$")
NEED_HIT = ["trackIdx", "layer", "detId", "hitAccepted", "selHitClass",
            "projOTLocalX", "projOTLocalY", "projOTSigX", "projOTSigY",
            "projOTCotAlpha", "projOTCotBeta", "projLocalX", "projLocalY",
            "projCotAlpha", "projCotBeta", "projSigX", "projSigY",
            "recoLocalX", "recoLocalY", "selClusterIdx", "windowMult", "windowTruncated"]


class Variant(NamedTuple):
    name: str   # the mask (coexist) or CANONICAL
    mask: str   # activeSP mask; character i describes TBPX layer i + 1
    hit: str    # the refit hit table

    @property
    def track(self):
        """The variant's SP track table (L1TSmartPixels[...]Track[<suffix>])."""
        return self.hit.replace("RefitHit", "Track")

    @property
    def label(self):
        return self.name if self.name == self.mask else f"{self.name} ({self.mask})"


# --max-events: a DEVELOPMENT cap on the events every in-memory read takes (the
# first N events over the inputs, in order). The streamed studies (19, 20) take
# --proj-nev (defaulted to it); the seeding studies that read their own inputs
# whole (12's OT part, 14) refuse to run under it rather than mix event ranges.
MAX_EVENTS = None


def _concat(files, filter_name):
    """uproot.concatenate of the Events trees, capped at MAX_EVENTS."""
    if MAX_EVENTS is None:
        return uproot.concatenate([f"{f}:Events" for f in files], filter_name=filter_name)
    parts, left = [], MAX_EVENTS
    for f in files:
        if left <= 0:
            break
        with uproot.open(f"{f}:Events") as t:
            n = min(t.num_entries, left)
            parts.append(t.arrays(filter_name=filter_name, entry_stop=n))
        left -= n
    return ak.concatenate(parts)


def _keys(path):
    with uproot.open(f"{path}:Events") as t:
        return set(t.keys())


def _variant_names(keys):
    """Refit variants present in a file's branch set: coexist masks, then CANONICAL."""
    sfx = {k[len(COEXIST_HIT_PREFIX):].split("_", 1)[0] for k in keys
           if k.startswith(COEXIST_HIT_PREFIX)}
    odd = sorted(s for s in sfx if not MASK_RE.match(s))
    if odd:
        print(f"  WARNING: ignoring refit tables with a non-mask suffix: {odd}")
    names = [m for m in SWEEP_ORDER if m in sfx]
    if any(k.startswith(CANONICAL_HIT + "_") for k in keys):
        names.append(CANONICAL)
    return names


def canonical_mask_from_psets(path):
    """activeSP mask of the producer behind the unsuffixed L1TSmartPixelsTrack table.

    Read from the file's ParameterSets tree: the L1TTTrackFlatTableProducer
    writing name=L1TSmartPixelsTrack names its src producer, whose
    smartPixelsActiveLayers ("1110" = IL1-IL3 on) is the mask. None when the
    tree is absent or does not give exactly one answer.
    """
    with uproot.open(path) as F:
        if "ParameterSets" not in F:
            return None
        br = F["ParameterSets"]["IdToParameterSetsBlobs"]
        blob = b"".join(bytes(br.basket(i).data) for i in range(br.num_baskets))
    end = rb"[\x00 ]?\);"          # a string parameter's terminator in the blob
    srcs = set(re.findall(rb"@module_type=\+Z\(L1TTTrackFlatTableProducer" + end
                          + rb"[^>]*?name=\+Z\(L1TSmartPixelsTrack" + end
                          + rb"[^>]*?src=\+t\(([^:)]+)", blob))
    masks = {m for lab in srcs for m in re.findall(
        rb"@module_label=\+Z\(" + re.escape(lab) + end
        + rb"@module_type=\+Z\(L1SmartPixelsTrackProducer" + end
        + rb"[^>]*?smartPixelsActiveLayers=\+Z\(([01]{4})" + end, blob)}
    if len(masks) != 1:
        return None
    return masks.pop().decode().replace("1", "A").replace("0", "I")


def select_variants(files, spec=None, canonical_mask=None):
    """The refit variants to study, as Variant objects, in SWEEP_ORDER.

    spec: None (the input must then carry at most one variant), "all", or a
    comma list of masks and/or "canonical". Every file must carry the same
    variants, and canonical files the same mask; a requested variant that is
    absent is an error, not a fallback. An input without any Kalman refit hit
    table (every nano since BR-GBL became the default track) gives no variant:
    the studies that need the table are then recorded as skipped.
    """
    per_file = {f: _variant_names(_keys(f)) for f in files}
    names = per_file[files[0]]
    bad = [f for f, n in per_file.items() if n != names]
    if bad:
        raise SystemExit(f"inputs disagree on their refit variants: {files[0]} has {names}, "
                         f"{bad[0]} has {per_file[bad[0]]}")
    if not names:
        if spec is not None:
            raise SystemExit(f"--variants {spec}: no Kalman refit hit table ({CANONICAL_HIT} or "
                             f"{COEXIST_HIT_PREFIX}<mask>) in {files[0]}")
        return []
    if spec is None:
        if len(names) > 1:
            raise SystemExit(f"{len(names)} refit variants in the input: {','.join(names)}.\n"
                             "Choose with --variants: a comma list of them, 'all', or 'canonical'.")
        want = names
    elif spec.strip().lower() == "all":
        want = names
    else:
        want = [CANONICAL if s.strip().lower() == CANONICAL else s.strip()
                for s in spec.split(",") if s.strip()]
        odd = [s for s in want if s != CANONICAL and not MASK_RE.match(s)]
        if odd:
            raise SystemExit(f"--variants: {odd} are neither 'all', 'canonical' nor a "
                             "4-character A/I mask")
        if len(set(want)) != len(want):
            raise SystemExit(f"--variants lists a variant twice: {spec}")
        miss = [s for s in want if s not in names]
        if miss:
            raise SystemExit(f"--variants: {','.join(miss)} not in the input "
                             f"(it carries {','.join(names)})")
        want = [n for n in names if n in want]
    if canonical_mask is not None and not MASK_RE.match(canonical_mask):
        raise SystemExit(f"--canonical-mask must be 4 characters of A/I, got {canonical_mask!r}")
    out = []
    for n in want:
        if n != CANONICAL:
            out.append(Variant(n, n, COEXIST_HIT_PREFIX + n))
            continue
        meta = {f: canonical_mask_from_psets(f) for f in files}
        found = set(meta.values()) - {None}
        if len(found) > 1:
            raise SystemExit(f"canonical inputs mix activeSP builds: {meta}")
        mask = found.pop() if found else None
        if canonical_mask and mask and canonical_mask != mask:
            raise SystemExit(f"--canonical-mask {canonical_mask} contradicts the input's "
                             f"ParameterSets ({mask})")
        mask = mask or canonical_mask
        if mask is None:
            raise SystemExit("cannot read the canonical refit's activeSP mask from the "
                             "input's ParameterSets; give it with --canonical-mask")
        out.append(Variant(CANONICAL, mask, CANONICAL_HIT))
    if canonical_mask and CANONICAL not in want:
        print("  NOTE: --canonical-mask ignored (canonical not selected)")
    return out


def _check_hit_columns(keys, v):
    miss_h = [c for c in NEED_HIT if not SPN.has_column(keys, v.hit, c)]
    miss_c = ([CLUSTER_TABLE] if not any(k.startswith(CLUSTER_TABLE + "_") for k in keys)
              else [c for c in ("layer", "detId", "localX", "localY", "charge",
                                "tpPt", "tpLocalCotAlpha", "tpLocalCotBeta", "tpIdx")
                    if not SPN.has_column(keys, CLUSTER_TABLE, c)])
    if miss_h or miss_c:
        raise SystemExit(
            "input cannot support this study.\n"
            f"  missing from {v.hit}: {miss_h or 'none'}\n"
            f"  missing from {CLUSTER_TABLE}: {miss_c or 'none'}\n\n"
            "Produce a Clusters-tier file:\n"
            "  test/makeSpixConfig.py --pu 200 --tier clusters-truth "
            "--variant seedlessRefit:1111 --needs-truth -o <out>.py")


def _matched_tp_branch(files, v):
    """Variant v's track TP link branch, L1TSmartPixels[Ext]Track<suffix>_tpIdx:
    the track's weighted cluster-majority TP (strict majority of 1/2 per stub
    cluster + 1 per accepted IT cluster; -1 unmatched or tied, <= -3 a TP not in
    L1TTP)."""
    return SPN.branch_name(_keys(files[0]), v.track, "tpIdx")


def _ttc():
    """tracklet_topology_cost, loaded by path (the studies below do the same)."""
    import importlib.util as _ilu
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tracklet_topology_cost.py")
    _sp = _ilu.spec_from_file_location("_ttc", _p)
    M = _ilu.module_from_spec(_sp); _sp.loader.exec_module(M)
    return M


def load_clusters(files):
    """Variant-independent inputs: the cluster table K (barrel AND discs), the OT
    tracks' pt/eta (flat, with per-event offsets) and the event count."""
    ccols = ["surface", "layer", "detId", "localX", "localY", "charge", "tpPt",
             "tpLocalCotAlpha", "tpLocalCotBeta", "sizeX", "sizeY", "tpIdx"]
    # sensor angle + CPE sigma, present once the cluster table reads SmartPixelsRecHit
    optional = {"localCotAlpha": "clLocalCotAlpha", "localCotBeta": "clLocalCotBeta",
                "sigAlpha": "clSigAlpha", "sigBeta": "clSigBeta",
                "sigX": "sigX", "sigY": "sigY", "hasAlpha": "clHasAlpha",
                # global frame: cluster POSITION (globalR/Z/Phi) and the sensor's
                # estimate of the track DIRECTION there (gClPhi/gClCotTheta), with
                # rotated uncertainties. Study (7); absent in older files.
                "globalR": "globalR", "globalZ": "globalZ", "globalPhi": "globalPhi",
                "globalClusterPhi": "gClPhi",
                "globalClusterCotTheta": "gClCotTheta",
                "sigGlobalClusterPhi": "gSigPhi",
                "sigGlobalClusterCotTheta": "gSigCotTheta",
                "tpGlobalClusterPhi": "tpGClPhi",
                "tpGlobalClusterCotTheta": "tpGClCotTheta",
                "hasBeta": "clHasBeta", "tpEmuClass": "tpEmuClass"}
    rcols = ["pt", "eta", "tpIdx"]

    avail = _keys(files[0])
    got = [c for c in optional if SPN.has_column(avail, CLUSTER_TABLE, c)]
    # The WHOLE table (disc_scope "all": nothing filtered), so selClusterIdx -- the
    # refit's row of the file's table, barrel or disc -- indexes K directly. The
    # surfaces are IL1-IL4 then ID1-ID4 on a discScope-sp nano; layer is 0 on a disc.
    C = _concat(files, SPN.cluster_branches(avail, ccols + got, disc_scope="all"))
    C = SPN.cluster_columns(C, ccols + got, disc_scope="all")
    R = _concat(files, [f"{REF}_{c}" for c in rcols])
    n_ev = len(R)
    ntrk = ak.to_numpy(ak.num(R[f"{REF}_pt"]))
    T = {"off": np.concatenate([[0], np.cumsum(ntrk)])}
    for c in rcols:
        T[c] = ak.to_numpy(ak.flatten(R[f"{REF}_{c}"]))

    ncl = ak.to_numpy(ak.num(C["layer"]))
    ev_c = np.repeat(np.arange(len(ncl)), ncl)
    K = {c: ak.to_numpy(ak.flatten(C[c])) for c in ccols}
    for c in got:
        K[optional[c]] = ak.to_numpy(ak.flatten(C[c]))
    # THE ANGLE CAP ON THE GLOBAL DIRECTION. gClPhi/gClCotTheta (and their sigmas)
    # are built by the producer from BOTH module-frame angles whatever the flags
    # say, so a cluster whose alpha or beta fails the cap (or is the -999 fill,
    # which on payload-era files becomes a constant gClCotTheta ~ -1) carried a
    # direction every study below used. Set those to the -999 fill, so each
    # study's existing "> SENTINEL" gate drops them; the seed composition and combined IT+OT seeding studies hand the flags
    # to the seeder, which gates on SPN.direction_usable itself.
    pair = {"hasAlpha": "clHasAlpha", "localCotAlpha": "clLocalCotAlpha",
            "hasBeta": "clHasBeta", "localCotBeta": "clLocalCotBeta"}
    if all(v in K for v in pair.values()):
        dir_ok = SPN.direction_usable({k: K[v] for k, v in pair.items()})
        for c in SPN.DIRECTION_COLUMNS:
            if optional.get(c) in K:
                K[optional[c]] = np.where(dir_ok, K[optional[c]], np.float32(-999.0))
        print(f"  angle cap: global direction unusable on {int((~dir_ok).sum())} of "
              f"{len(dir_ok)} clusters (alpha or beta fails |cot| <= "
              f"{SPN.MEAS_ANGLE_MAX_ABS:g} or is absent); set to -999")
    K["event"] = ev_c
    K["_evt_base"] = np.concatenate([[0], np.cumsum(ncl)])
    # per-cluster TP truth at the POCA (tp_d0, tp_z0, ...) from the L1TTP table;
    # study (12) facets on tp_d0 and skips without it
    M = _ttc()
    if all(SPN.has_column(avail, M.TP_TABLE, c) for c in M.TP_COLS):
        TPA = _concat(files, M.tp_branches(files[0]))
        M.attach_tp_truth(K, M.tp_table(TPA, np.arange(len(ncl))))
    sc = np.bincount(K["surface"].astype(np.int64), minlength=23)
    print(f"files={len(files)} events={n_ev} clusters={len(K['layer'])} ("
          + ", ".join(f"{SPN.surface_name(s)} {sc[s]}" for s in np.flatnonzero(sc)) + ")")
    return K, T, n_ev


def barrel_view(K):
    """The barrel rows of K (IL1-IL4), every column but the row-index bookkeeping:
    the input of the barrel-only seeding studies, whose seeders key on the layer
    (0 on a disc) and implement the barrel IT seeds only."""
    m = ~SPN.is_disc_surface(K["surface"])
    return {k: (v[m] if isinstance(v, np.ndarray) and len(v) == len(m) and not k.startswith("_") else v)
            for k, v in K.items()}


def surface_axis(ax, surfaces=SURFACES, label="surface"):
    """Categorical x axis IL1..IL4, ID1..ID4 (values are drawn at 0..n-1)."""
    ax.set_xticks(range(len(surfaces)))
    ax.set_xticklabels([SPN.surface_name(s) for s in surfaces], fontsize=7)
    ax.set_xlabel(label)


def per_surface(values, surfaces=SURFACES):
    """{IL1: v, ..., ID4: v} for a list aligned with `surfaces` (NaN -> None in JSON)."""
    return {SPN.surface_name(s): (None if v is None or (isinstance(v, float) and not np.isfinite(v))
                                  else float(v)) for s, v in zip(surfaces, values)}


def _nan(v):
    """A JSON value for plotting: None -> NaN (a 0.0 stays 0.0)."""
    return np.nan if v is None else v


def load_crossings(files, v, T):
    """Variant v's refit crossings, tagged with event index, the owning OT
    track's pt/eta (T from load_clusters) and the SP track's matched TP."""
    avail = _keys(files[0])
    _check_hit_columns(avail, v)
    H = _concat(files, SPN.branch_names(avail, v.hit, NEED_HIT))
    H = SPN.table_columns(H, v.hit, NEED_HIT)
    # NB the hit table's `layer` is the SURFACE code: 1-4 IL1-IL4, 11-14 ID1-ID4
    ncross = ak.to_numpy(ak.num(H["layer"]))
    ev_x = np.repeat(np.arange(len(ncross)), ncross)
    X = {c: ak.to_numpy(ak.flatten(H[c])) for c in NEED_HIT}
    X["event"] = ev_x
    for c in ("pt", "eta"):
        X[f"trk_{c}"] = T[c][T["off"][ev_x] + X["trackIdx"].astype(np.int64)]
    # the OT track's own truth link (TTTrackAssociator, loosely genuine): the TP the
    # producer's selHitClass is relative to
    X["ot_tpIdx"] = T["tpIdx"][T["off"][ev_x] + X["trackIdx"].astype(np.int64)]

    vname = _matched_tp_branch(files, v)
    vtrk = _concat(files, [vname])
    mtp = ak.to_numpy(ak.flatten(vtrk[vname]))
    nmt = ak.to_numpy(ak.num(vtrk[vname]))
    offm = np.concatenate([[0], np.cumsum(nmt)])
    X["trk_tpIdx"] = mtp[offm[ev_x] + X["trackIdx"].astype(np.int64)]
    print(f"variant={v.label} table={v.hit} crossings={len(X['layer'])}")
    return X


def join_on_module(X, K):
    """Expand to (crossing, cluster) PAIRS sharing (event, detId).

    Fully vectorized: sort clusters by the packed key, searchsorted the crossing
    keys, then expand with repeat + a ramp. A python loop over ~70k crossings x
    ~40 clusters is avoidable and would dominate the runtime.
    """
    ckey = K["event"].astype(np.int64) * (1 << 32) + K["detId"].astype(np.int64)
    order = np.argsort(ckey, kind="stable")
    cs = ckey[order]
    xkey = X["event"].astype(np.int64) * (1 << 32) + X["detId"].astype(np.int64)
    lo = np.searchsorted(cs, xkey, "left")
    hi = np.searchsorted(cs, xkey, "right")
    n = hi - lo
    xi = np.repeat(np.arange(len(xkey)), n)                       # crossing index
    ramp = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)     # 0..n-1 per crossing
    ci = order[np.repeat(lo, n) + ramp]                            # cluster index
    return xi, ci, n


def prepare(X, K):
    xi, ci, n_on_module = join_on_module(X, K)
    P = {}
    P["xi"], P["ci"] = xi, ci
    P["n_on_module"] = n_on_module
    # displacement of each cluster from the SEED projection, in sigma
    dx = K["localX"][ci] - X["projOTLocalX"][xi]
    dy = K["localY"][ci] - X["projOTLocalY"][xi]
    sx = X["projOTSigX"][xi]
    sy = X["projOTSigY"][xi]
    good = (sx > 0) & (sy > 0) & (X["projOTLocalX"][xi] > SENTINEL)
    with np.errstate(divide="ignore", invalid="ignore"):
        P["nsigx"] = np.where(good, dx / sx, np.inf)
        P["nsigy"] = np.where(good, dy / sy, np.inf)
    P["good"] = good
    # Same displacement against the REFIT-ORDER projection: the running covariance
    # after multiple-scattering Q, before this layer's update. projSig* is present on
    # every crossing, including the ones whose window came up empty, so this arm is
    # not silently restricted to crossings that already found a hit.
    dxr = K["localX"][ci] - X["projLocalX"][xi]
    dyr = K["localY"][ci] - X["projLocalY"][xi]
    sxr, syr = X["projSigX"][xi], X["projSigY"][xi]
    good_rf = (sxr > 0) & (syr > 0) & (X["projLocalX"][xi] > SENTINEL)
    with np.errstate(divide="ignore", invalid="ignore"):
        P["nsigx_rf"] = np.where(good_rf, dxr / sxr, np.inf)
        P["nsigy_rf"] = np.where(good_rf, dyr / syr, np.inf)
    P["good_rf"] = good_rf
    # angle mismatch vs the track's expectation at this module
    P["dCotA"] = K["tpLocalCotAlpha"][ci] - X["projOTCotAlpha"][xi]
    P["dCotB"] = K["tpLocalCotBeta"][ci] - X["projOTCotBeta"][xi]
    P["ang_ok"] = (K["tpLocalCotAlpha"][ci] > SENTINEL) & (X["projOTCotAlpha"][xi] > SENTINEL)
    P["sel_gidx"] = selected_global_index(X, K)
    # over PAIRS: is this pair the crossing's selected cluster?
    P["is_selected"] = (P["sel_gidx"][P["xi"]] >= 0) & (P["ci"] == P["sel_gidx"][P["xi"]])
    return P


def in_cone(P, k):
    return P["good"] & (np.abs(P["nsigx"]) < k) & (np.abs(P["nsigy"]) < k)


def in_cone_refit(P, k):
    return P["good_rf"] & (np.abs(P["nsigx_rf"]) < k) & (np.abs(P["nsigy_rf"]) < k)


def selected_global_index(X, K):
    """Global cluster-table row of each crossing's SELECTED cluster, or -1.

    Uses the EXACT selClusterIdx link. Position matching was tried first and is
    unsafe: both tables store coordinates at 10-bit nano mantissa precision, which
    disagrees by up to 9.7 um against a 25 um pitch, so it can silently pick a
    neighbouring cluster.
    """
    g = np.where(X["selClusterIdx"] >= 0,
                 K["_evt_base"][X["event"]] + X["selClusterIdx"].astype(np.int64), -1)
    ok = g >= 0
    if ok.any():
        bad = int((K["detId"][g[ok]] != X["detId"][ok]).sum())
        if bad:
            raise SystemExit(
                f"selClusterIdx integrity check FAILED on {bad} crossings: the cluster it "
                "points at is on a different module. The refit and cluster tables have "
                "diverged in filter or iteration order; do not trust any result from this file.")
    return g


# --------------------------------------------------------------------------
# studies
# --------------------------------------------------------------------------
REGIONS = ("barrel", "disc")


def _region(surf, region):
    """Crossing/cluster mask of a region: barrel (IL1-IL4), disc (ID1-ID4) or all."""
    d = SPN.is_disc_surface(surf)
    return ~d if region == "barrel" else d if region == "disc" else np.ones(len(surf), bool)


def _surface_means(vals, surf, surfaces=SURFACES):
    return [float(vals[surf == S].mean()) if (surf == S).any() else float("nan") for S in surfaces]


def study_cone_occupancy(X, K, P, ax_row, out):
    """clusters inside the seed cone, per surface and vs pT / eta (barrel and
    disc crossings separately)."""
    xs = X["layer"]
    xpos = np.arange(len(SURFACES))
    res = {}
    ax = ax_row[0]
    for cname, k in CONES.items():
        m = in_cone(P, k)
        cnt = np.bincount(P["xi"][m], minlength=len(xs)).astype(float)
        per = _surface_means(cnt, xs)
        res[cname] = {"per_surface_mean": per_surface(per)}
        ax.plot(xpos, per, marker="o", ms=5, label=f"clusters {CONE_WORDS[cname]} of the OT track's projection")
        P[f"cnt_{cname}"] = cnt
    tot = np.bincount(P["xi"], minlength=len(xs)).astype(float)
    allm = _surface_means(tot, xs)
    ax.plot(xpos, allm, marker="s", ms=4, ls=":", color=OSU.C_OT, label="all clusters on the crossed module")
    ax.set_yscale("log"); surface_axis(ax); ax.set_ylabel("clusters per crossing, mean  (lower is better)")
    ax.legend()
    res["all_on_module_per_surface"] = per_surface(allm)
    wide = np.array([_nan(res["q95"]["per_surface_mean"][SNAME[S]]) for S in SURFACES], float)
    OSU.say(ax, f"A box of 1.96σ of the OT covariance holds {OSU.span(wide, '{:.2g}')} clusters per crossing, of "
                f"{OSU.span(allm, '{:.2g}')} on the whole module",
            "Mean number of SmartPixels clusters per recorded crossing inside a box of 1σ or 1.96σ (on both local "
            "axes) around the OT track's projection, σ from the OT covariance with no update, per surface; "
            "dotted: every cluster on the crossed module; log scale. " + ACCEPTED_ONLY + "Read: how many candidates a search sized by "
            "the OT track's stated σ would hand to the selection. Supporting detail: the production variant uses "
            "measured windows instead.")

    for ax, var, edges, lab in ((ax_row[1], "trk_pt", PT_EDGES, r"track $p_T$ [GeV]"),
                                (ax_row[2], "trk_eta", ETA_EDGES, r"track $\eta$")):
        v = X[var]
        idx = np.digitize(v, edges) - 1
        ctr = [0.5 * (edges[i] + min(edges[i + 1], 40)) for i in range(len(edges) - 1)]
        for cname in CONES:
            cnt = P[f"cnt_{cname}"]
            for reg, ls in (("barrel", "-"), ("disc", "--")):
                r = _region(xs, reg)
                ys = [cnt[r & (idx == i)].mean() if (r & (idx == i)).any() else np.nan
                      for i in range(len(edges) - 1)]
                ax.plot(ctr, ys, marker="o", ms=4, ls=ls, color=OSU.PALETTE[list(CONES).index(cname)],
                        label=f"{CONE_WORDS[cname]}, {'barrel layers' if reg == 'barrel' else 'discs'}")
                res.setdefault(f"vs_{var}", {}).setdefault(cname, {"bin_centres": [float(c) for c in ctr]})[reg] = \
                    [float(y) for y in ys]
        ax.set_xlabel("OT track pT [GeV]" if var == "trk_pt" else "OT track η")
        ax.set_ylabel("clusters in the box per crossing, mean  (lower is better)"); ax.legend()
        ax.set_yscale("log")
        d = res[f"vs_{var}"]["q95"]
        OSU.say(ax, "The 1.96σ box holds " + " and ".join(
                    f"{OSU.span(d[reg], '{:.2g}')} clusters on the {'barrel layers' if reg == 'barrel' else 'discs'}"
                    for reg in ("barrel", "disc")) + (" across pT" if var == "trk_pt" else " across η"),
                "Mean number of clusters per crossing inside the 1σ and 1.96σ boxes of the OT track's projection, "
                f"against the OT track's {'pT (the last bin is open-ended)' if var == 'trk_pt' else 'η'}; solid: "
                "barrel layers, dashed: discs; log scale. Read: where a search sized by the OT covariance is "
                "crowded. Supporting detail.")
    out["cone_occupancy"] = res


def study_cone_containment(X, K, P, ax_row, out):
    """does the cone contain the cluster the track actually needs?

    CONDITIONING, stated because it biases the number upward: the only clusters
    known to belong to this track are the ones the refit SELECTED and truth
    labelled selHitClass==0. A truth cluster that the current static window never
    offered cannot appear here. An unbiased efficiency needs a TP identifier on
    every cluster row, which the tier does not yet carry -- listed in the writeup.
    """
    ok = (X["hitAccepted"] > 0) & (X["selHitClass"] == 0) & (X["recoLocalX"] > SENTINEL) \
         & (X["projOTSigX"] > 0) & (X["projOTLocalX"] > SENTINEL)
    res = {"n_reference_hits": int(ok.sum()), "conditioning":
           "selected-and-truth-correct hits only; biased upward, see docstring"}
    ax = ax_row[0]
    for cname, k in CONES.items():
        nx = np.abs(X["recoLocalX"] - X["projOTLocalX"]) / np.where(X["projOTSigX"] > 0, X["projOTSigX"], np.nan)
        ny = np.abs(X["recoLocalY"] - X["projOTLocalY"]) / np.where(X["projOTSigY"] > 0, X["projOTSigY"], np.nan)
        inside = ok & (nx < k) & (ny < k)
        eff = [inside[ok & (X["layer"] == S)].mean() if (ok & (X["layer"] == S)).any() else np.nan
               for S in SURFACES]
        ax.plot(range(len(SURFACES)), eff, marker="o", ms=5, label=f"accepted own clusters {CONE_WORDS[cname]}")
        res[cname] = {"per_surface_eff": per_surface(eff),
                      "overall_eff": float(inside[ok].mean()) if ok.any() else float("nan")}
    # The cone is a per-coordinate BOX cut at k sigma, so for an ideal Gaussian
    # projection the JOINT containment is (2*Phi(k)-1)^2, not 2*Phi(k)-1. Drawing
    # 0.68/0.95 here would make a correctly-sized cone look broken.
    from math import erf, sqrt
    for k, c in ((CONES["q68"], OSU.C_FIT), (CONES["q95"], OSU.C_CORR)):
        ideal = erf(k / sqrt(2.0)) ** 2
        ax.axhline(ideal, color=c, ls=":", lw=1, label=f"a correct Gaussian σ would give {OSU.pct(ideal)}")
        res.setdefault("ideal_box_containment", {})[f"k={k:.2f}"] = float(ideal)
    surface_axis(ax); ax.set_ylabel("accepted own clusters inside the box  (higher is better)")
    ax.legend()
    ax.set_ylim(0, 1.05)
    OSU.say(ax, "Counting only the own clusters the refit accepted: "
                + " and ".join(f"{OSU.pct(res[c]['overall_eff'], 0)} lie {CONE_WORDS[c]}" for c in CONES)
                + " of the OT track's projection (biased upward by construction)",
            RETIRED + "Fraction of the accepted own clusters inside a box of k σ of the OT covariance around the OT "
            "track's projection, per surface. Biased upward: an own cluster the refit's window never offered "
            "cannot appear. The unbiased version, through the truth link, is in the Kalman section.")

    # cone size itself, the thing that drives (1) and (2) together
    ax = ax_row[1]
    for nm, key in (("bending direction (local x; r-φ)", "projOTSigX"),
                    ("other direction (local y; z on a barrel layer, r on a disc)", "projOTSigY")):
        v = [np.median(X[key][(X["layer"] == S) & (X[key] > 0)]) * 1e4
             if ((X["layer"] == S) & (X[key] > 0)).any() else np.nan for S in SURFACES]
        ax.plot(range(len(SURFACES)), v, marker="o", ms=5, label=nm)
        res.setdefault("cone_sigma_um", {})[key] = per_surface(v)
    ax.set_yscale("log"); surface_axis(ax); ax.set_ylabel("median stated σ of the OT track's projection [µm]")
    ax.legend()
    sx = [_nan(x_) for x_ in res["cone_sigma_um"]["projOTSigX"].values()]
    sy = [_nan(x_) for x_ in res["cone_sigma_um"]["projOTSigY"].values()]
    OSU.say(ax, f"The OT track's projection has a stated σ of {OSU.span(sx, '{:.0f}')} µm in the bending direction and "
                f"{OSU.span(sy, '{:,.0f}')} µm in the other",
            RETIRED + "Median σ of the OT track's projection on each surface, from the OT covariance with no update, "
            "in the two local directions; log scale. Read: the size of a search window built from the OT track "
            "alone.")
    out["cone_containment"] = res


def study_angle_discrimination(X, K, P, ax_row, out):
    """how much of the in-cone pool could an alpha/beta cut remove?

    UPPER BOUND, not a capability: the cluster angles here are UNSMEARED truth
    (tpLocalCotAlpha/Beta). A real smart-pixel angle carries the PixelAV response
    smear, so achievable rejection is strictly worse than this. Barrel (solid) and
    disc (dashed) crossings separately: on a disc local y is the radius, so
    cotBeta is the radial angle there.
    """
    m = in_cone(P, CONES["q95"]) & P["ang_ok"]
    correct = (X["hitAccepted"] > 0) & (X["selHitClass"] == 0)
    same = P["is_selected"] & correct[P["xi"]]
    res = {"note": "unsmeared truth angles: an UPPER BOUND on angle rejection"}
    xs = X["layer"][P["xi"]]
    for ax, d, nm in ((ax_row[0], P["dCotA"], "cot alpha"), (ax_row[1], P["dCotB"], "cot beta")):
        g = "α" if "alpha" in nm else "β"
        rng = np.nanpercentile(np.abs(d[m]), 99) if m.any() else 1.0
        bins = np.linspace(-rng, rng, 80)
        key = "dCotAlpha" if "alpha" in nm else "dCotBeta"
        for reg, ls in (("barrel", "-"), ("disc", "--")):
            r = _region(xs, reg)
            a_sig, a_bkg = d[m & same & r], d[m & ~same & r]
            for arr, lab, col in ((a_bkg, "other clusters in the box", OSU.C_CORR), (a_sig, "the track's own cluster", OSU.C_FIT)):
                if len(arr) > 10:
                    ax.hist(arr, bins=bins, histtype="step", density=True, ls=ls, color=col, lw=1.6,
                            label=f"{'barrel layers' if reg == 'barrel' else 'discs'}: {lab} ({len(arr):,})")
            if len(a_sig) > 10 and len(a_bkg) > 10:
                for q in (0.68, 0.95):
                    cut = np.quantile(np.abs(a_sig), q)
                    e = res.setdefault(reg, {}).setdefault(key, {})
                    e[f"keep{int(q*100)}_cut"] = float(cut)
                    e[f"keep{int(q*100)}_bkg_rejected"] = float(np.mean(np.abs(a_bkg) > cut))
        ax.set_xlabel(f"true cot {g} of the cluster minus the track's expectation"); ax.set_ylabel("density"); ax.legend()
        rej = {reg: res.get(reg, {}).get(key, {}).get("keep95_bkg_rejected") for reg in ("barrel", "disc")}
        OSU.say(ax, f"Upper bound with true angles: a cut on cot {g} that keeps 95 % of own clusters removes "
                    + " and ".join(f"{OSU.pct(v_, 0)} of the other clusters on the {'barrel layers' if r_ == 'barrel' else 'discs'}"
                                   for r_, v_ in rej.items() if v_ is not None),
                RETIRED + f"Distribution of the cluster's TRUE local cot {g} minus the value the OT track expects, for "
                "the track's own accepted cluster and for the other clusters inside the 1.96σ box of the projection; "
                "barrel layers solid, discs dashed. The true angle has no sensor response, so the separation is an "
                "upper bound and not what the emulated or a real angle reaches.")
    out["angle_discrimination"] = res


def study_charge_gate(X, K, P, ax_row, out):
    """the READOUT gate: only the N highest-charge clusters per module can be
    formed into L1 outputs; the rest wait for a Level-1 Accept and are useless to
    the trigger. So: what charge rank does the track's own cluster sit at?

    TIES. The charge has coarse digitization steps, so clusters of one module often tie. The own cluster's
    position is given twice: ties broken in its favour (clusters with strictly more charge) and against it
    (clusters with at least its charge, itself not counted). The reference is an ordinary cluster: one of the n
    clusters of its module picked at random is among the N highest with probability min(N, n) / n."""
    ci, xi = P["ci"], P["xi"]
    q_all = K["charge"].astype(np.float64)
    key = K["event"].astype(np.int64) * (1 << 32) + K["detId"].astype(np.int64)
    order = np.lexsort((-q_all, key))
    sk, sq = key[order], q_all[order]
    starts = np.r_[True, sk[1:] != sk[:-1]]
    first = np.flatnonzero(starts)
    grp = np.cumsum(starts) - 1
    pos = np.arange(len(sk)) - first[grp]
    run = np.r_[True, (sk[1:] != sk[:-1]) | (sq[1:] != sq[:-1])]            # a run of equal charge in one module
    rid = np.cumsum(run) - 1
    run_first = np.flatnonzero(run)
    run_last = np.r_[run_first[1:], len(sk)] - 1
    rank_fav, rank_against, n_mod = (np.empty(len(key), np.int64) for _ in range(3))
    rank_fav[order] = pos[run_first][rid]
    rank_against[order] = pos[run_last][rid]
    n_mod[order] = np.diff(np.r_[first, len(sk)])[grp]

    correct = (X["hitAccepted"] > 0) & (X["selHitClass"] == 0)
    match = P["is_selected"] & correct[xi]
    rf, ra, nm = rank_fav[ci][match], rank_against[ci][match], n_mod[ci][match]
    q_own = q_all[ci][match]
    top4 = rank_against < 4
    own_i = ci[match]
    size_words = {w: f"{np.median(K['sizeX'][m]):.0f} × {np.median(K['sizeY'][m]):.0f}"
                  for w, m in (("top four", top4), ("own", own_i))}
    med = float(np.median(q_all))
    at, above = float(np.mean(q_all == med)), float(np.mean(q_all > med))
    res = {"n_matched": int(match.sum()),
           "charge_electrons_p10_p50_p90": {"own accepted clusters": np.percentile(q_own, [10, 50, 90]).tolist() if len(q_own) else None,
                                            "all clusters": np.percentile(q_all, [10, 50, 90]).tolist()},
           "charge_median_value": {"electrons": med, "fraction_exactly_at": at, "fraction_above": above,
                                   "fraction_below": float(np.mean(q_all < med)), "largest_charge": float(q_all.max()),
                                   "own_fraction_exactly_at": float(np.mean(q_own == med)) if len(q_own) else None},
           "median_size_pixels_x_times_y": size_words,
           "median_charge_electrons_top_four": float(np.median(q_all[top4]))}
    charge_note = ("The charge is the cluster charge in electrons (SiPixelCluster::charge). It is not capped: "
                   f"{OSU.pct(at)} of all clusters sit at exactly the median, {med:,.0f} e, {OSU.pct(above)} are above it "
                   f"and the largest is {q_all.max():,.0f} e; {med:,.0f} e is one of the coarse per-pixel digitization "
                   "steps, the commonest value of a one-pixel cluster. Clusters of a module often tie, so every "
                   "position is given with ties broken in favour of the own cluster and against it. ")
    ax = ax_row[0]
    if len(rf) > 10:
        Ns = (1, 2, 4, 8, 16, 32)
        fav = {N: float(np.mean(rf < N)) for N in Ns}
        against = {N: float(np.mean(ra < N)) for N in Ns}
        chance = {N: float(np.mean(np.minimum(N, nm) / nm)) for N in Ns}
        res.update({"survival_vs_topN": against, "survival_vs_topN_ties_in_favour": fav,
                    "survival_vs_topN_ordinary_cluster": chance, "tied_with_another": float(np.mean(ra > rf)),
                    "clusters_on_module_p10_p50_p90": np.percentile(nm, [10, 50, 90]).tolist(),
                    "relative_position_median": {"ties in favour": float(np.median(rf / np.maximum(nm - 1, 1))),
                                                 "ties against": float(np.median(ra / np.maximum(nm - 1, 1)))}})
        # where the own cluster sits in its module's order, as a fraction of the module's clusters
        edges = np.linspace(0.0, 1.0, 21)
        many = nm >= 5
        for r_, lab, colr, ls in ((rf, "ties broken in favour of the own cluster", OSU.C_FIT, "-"),
                                  (ra, "ties broken against it", OSU.C_CORR, "--")):
            ax.hist((r_[many] / (nm[many] - 1)), bins=edges, histtype="step", lw=1.6, color=colr, ls=ls, density=True,
                    label=f"{lab} (median {np.median(r_[many] / (nm[many] - 1)):.2f})")
        ax.axhline(1.0, color=OSU.INK2, ls=":", lw=1.0, label="an ordinary cluster (flat)")
        ax.set_xlabel("position of the own cluster in its module's charge order  (0 = highest charge, 1 = lowest)")
        ax.set_ylabel("density")
        ax.set_ylim(0, None)
        ax.legend()
        lo_, hi_ = sorted((res["relative_position_median"]["ties in favour"], res["relative_position_median"]["ties against"]))
        OSU.say(ax, f"The track's own cluster sits in the lower-charge half of its module: median position {lo_:.2f} to "
                    f"{hi_:.2f} of the way from the highest to the lowest charge, depending on how ties are broken",
                RETIRED + charge_note + "For each accepted own cluster on a module with at least 5 clusters "
                f"({OSU.pct(float(many.mean()), 0)} of them; the median module holds {np.median(nm):.0f} clusters), its position "
                "in the module's charge order divided by the number of other clusters: 0 = highest charge, 1 = lowest. "
                "A cluster that is ordinary in charge would be flat (dotted). Read: whether the own cluster is "
                f"favoured or disfavoured by a charge order; {OSU.pct(res['tied_with_another'], 0)} of the own clusters tie "
                "with another cluster of their module.")
        ax2 = ax_row[1]
        xs_ = list(Ns)
        ax2.fill_between(xs_, [against[N] for N in Ns], [fav[N] for N in Ns], color=OSU.C_FIT, alpha=0.25, lw=0)
        ax2.plot(xs_, [fav[N] for N in Ns], marker="o", ms=5, color=OSU.C_FIT, label="own cluster, ties broken in its favour")
        ax2.plot(xs_, [against[N] for N in Ns], marker="o", ms=5, ls="--", color=OSU.C_CORR, label="own cluster, ties broken against it")
        ax2.plot(xs_, [chance[N] for N in Ns], marker="s", ms=4, ls=":", color=OSU.INK2,
                 label="an ordinary cluster of the same module")
        xs = X["layer"][xi][match]
        for reg in ("barrel", "disc"):
            sel = _region(xs, reg)
            if sel.sum() > 10:
                res.setdefault("survival_vs_topN_by_region", {})[reg] = {
                    "ties in favour": {N: float(np.mean(rf[sel] < N)) for N in Ns},
                    "ties against": {N: float(np.mean(ra[sel] < N)) for N in Ns},
                    "ordinary cluster": {N: float(np.mean(np.minimum(N, nm[sel]) / nm[sel])) for N in Ns}}
        ax2.set_xscale("log", base=2); ax2.set_xticks(xs_, [str(N) for N in Ns])
        ax2.set_xlabel("clusters a module sends, highest charge first")
        ax2.set_ylabel("tracks' own clusters kept  (higher is better)"); ax2.legend()
        ax2.set_ylim(0, 1.05)
        verdict = ("below" if fav[4] < chance[4] else "above" if against[4] > chance[4] else "compatible with")
        OSU.say(ax2, f"Sending the four highest-charge clusters per module would keep {OSU.pct(against[4])} to "
                     f"{OSU.pct(fav[4])} of the tracks' own clusters, {verdict} the {OSU.pct(chance[4])} of an "
                     f"ordinary cluster; {Ns[-1]} per module keep {OSU.pct(against[Ns[-1]], 0)} to {OSU.pct(fav[Ns[-1]], 0)}",
                RETIRED + charge_note + "Fraction of the accepted own clusters that are among the N highest-charge clusters "
                "of their module, against N, all surfaces: ties broken in favour of the own cluster (solid) and against "
                "it (dashed), the band between them, and what a cluster picked at random on the same module would "
                "reach, min(N, n) / n (dotted). Read: a readout of the highest-charge clusters does not favour the "
                "track's cluster, whatever the tie-break: the top of a module's order is taken by large clusters (the "
                f"four highest have a median of {size_words['top four']} pixels and {np.median(q_all[top4]):,.0f} e, the "
                f"tracks' own {size_words['own']} pixels and {np.median(q_own):,.0f} e). No design choice rests on this "
                "study, which is why it stays in this appendix.")
    out["charge_gate"] = res


def study_true_containment(X, K, P, ax_row, out):
    """UNBIASED containment: of the clusters that genuinely belong to this
    track's TrackingParticle and sit on the module it crosses, how many does the
    cone hold?

    This is the study that selClusterIdx and the cluster TP link were added for. Study (2)
    can only ever see clusters the current static window already offered, so it
    cannot detect a true cluster the window never showed the fit -- exactly the
    failure a cone redesign is meant to fix. Here the truth clusters are found by
    joining the cluster's tpIdx to the track's tpIdx, independently of what the
    window did, so a cluster the window missed still counts against the cone.
    """
    xi, ci = P["xi"], P["ci"]
    have = SPN.tp_matched(X["trk_tpIdx"][xi]) & SPN.tp_matched(K["tpIdx"][ci])
    is_true = have & (K["tpIdx"][ci] == X["trk_tpIdx"][xi])
    res = {"n_true_pairs": int(is_true.sum())}
    ax = ax_row[0]
    for cname, k in CONES.items():
        m = is_true & P["good"]
        if m.sum() < 20:
            continue
        inside = m & in_cone(P, k)
        eff = []
        for S in SURFACES:
            sel = m & (X["layer"][xi] == S)
            eff.append(float(inside[sel].mean()) if sel.any() else np.nan)
        res[cname] = {"per_surface_eff": per_surface(eff), "overall_eff": float(inside[m].mean())}
        ax.plot(range(len(SURFACES)), eff, marker="o", ms=5,
                label=f"{CONE_WORDS[cname]}: {OSU.pct(res[cname]['overall_eff'])} over all surfaces")
    # the biased version, for direct contrast on the same axes
    bc = out.get("cone_containment", {})
    for cname in CONES:
        if cname in bc:
            ax.plot(range(len(SURFACES)), [_nan(bc[cname]["per_surface_eff"][SNAME[S]]) for S in SURFACES],
                    marker="s", ls="--", alpha=.6, label=f"{CONE_WORDS[cname]}, only clusters the static window offered")
    surface_axis(ax); ax.set_ylabel("own clusters inside the box  (higher is better)")
    ax.legend(); ax.set_ylim(0, 1.05)
    q68 = res.get("q68", {}).get("overall_eff", np.nan)
    OSU.say(ax, ("The OT track's own stated σ is too small on the SmartPixels surfaces: " if q68 < 0.42 else
                 "The OT track's own stated σ on the SmartPixels surfaces: ")
                + "of own clusters, " + " and ".join(f"{OSU.pct(res[c]['overall_eff'], 0)} lie {CONE_WORDS[c]}"
                                                     for c in CONES if c in res)
                + " (a correct Gaussian σ would give 47 % and 90 %)",
            "Fraction of the particle's own clusters on the crossed module that lie within k σ of the OT track's "
            "projection on both local axes, σ from the OT covariance carried to the surface with no update, per "
            "surface. Own cluster: made by the particle the OT track is matched to, found through the truth link "
            "and not through what a search window offered. " + ACCEPTED_ONLY + "Read: how far the stated σ is from covering the true "
            "scatter, surface by surface; it is why the production variant uses measured windows.")

    # how many true clusters does a track even have on the module it crosses?
    ax = ax_row[1]
    n_true = np.bincount(xi[is_true], minlength=len(X["layer"]))
    mt = _surface_means(n_true.astype(float), X["layer"])
    res["mean_true_clusters_on_module"] = per_surface(mt)
    ax.plot(range(len(SURFACES)), mt, marker="o", ms=5, color=OSU.C_FIT)
    surface_axis(ax); ax.set_ylabel("own clusters on the crossed module, mean per crossing")
    ax.set_ylim(0, None)
    OSU.say(ax, f"A track finds {OSU.span(mt, '{:.2f}')} own clusters on the module it crosses, depending on the surface",
            "Mean number of the particle's own clusters on the module the OT track's projection crosses, per "
            "recorded crossing and surface. " + ACCEPTED_ONLY + "Below 1: the particle left no cluster there, or left it on a "
            "neighbouring module; above 1: overlaps and split clusters. Read: the ceiling of any cluster search "
            "that looks only at the crossed module.")
    res["after_outer_updates"] = _containment_after_updates(X, K, P, is_true, ax_row[2], ax_row[3])
    out["true_containment"] = res


ACCEPTED_ONLY = ("The stored table names a module, and holds projections, only for crossings where the refit accepted a "
                 "cluster; the others are not in this figure. ")


def own_on_surface(X, K, tp):
    """Per recorded crossing: the particle `tp` (a truth link per crossing) left at least one cluster anywhere on the
    crossing's surface. The stored table has no module for a crossing without an accepted cluster, so this is the
    only way to count the crossings where a cluster was there and nothing was accepted."""
    lk = SPN.tp_matched(K["tpIdx"])
    ck = np.unique(K["event"][lk].astype(np.int64) * (1 << 40) + K["tpIdx"][lk].astype(np.int64) * 64
                   + K["surface"][lk].astype(np.int64))
    ok = SPN.tp_matched(tp)
    xk = X["event"].astype(np.int64) * (1 << 40) + np.where(ok, tp, 0).astype(np.int64) * 64 + X["layer"].astype(np.int64)
    return ok & np.isin(xk, ck)


SELECTION_GATE_NSIG = 4.0    # the Kalman refit accepts no cluster beyond this many stored sigma of its running projection
OUTER_UPDATES = 3            # accepted Kalman updates before the inner surface: IL4, IL3 and IL2 for a barrel track
ELLIPSE_K = 4.0              # the glossary's 4-sigma ellipse


def _containment_after_updates(X, K, P, is_true, ax_pt, ax_eta):
    """Own-cluster containment on IL1 once the Kalman refit has accepted a cluster on OUTER_UPDATES surfaces before
    it, against the OT track's pT and |eta|: is an own cluster inside the 4-sigma ellipse of (a) the OT-only
    projection (projOT*, projOTSig*) and (b) the running projection the producer stored for that crossing (proj*,
    projSig*: the state after those updates and the multiple-scattering term, before IL1's own update).
    Everything is read from the producer's per-crossing table: nothing is emulated. Physics: each accepted outer
    cluster shortens the extrapolation and shrinks the covariance; the ellipse holds the own cluster only as long
    as that covariance still covers the true scatter of the projection."""
    xi = P["xi"]
    n = len(X["layer"])
    # accepted updates of the same track on the crossings recorded before this one (the table is in visit order)
    key = X["event"].astype(np.int64) * 100_000 + X["trackIdx"]
    order = np.argsort(key, kind="stable")
    acc = X["hitAccepted"][order].astype(np.int64)
    start = np.r_[0, np.flatnonzero(np.diff(key[order])) + 1]
    before = np.cumsum(acc) - acc
    prior = np.empty(n, np.int64)
    prior[order] = before - np.repeat(before[start], np.diff(np.r_[start, n]))
    ell = lambda sx, sy, ok: ok & (sx ** 2 + sy ** 2 < ELLIPSE_K ** 2)      # noqa: E731
    has = np.bincount(xi[is_true], minlength=n) > 0
    stored = (X["projOTSigX"] > 0) & (X["projOTLocalX"] > SENTINEL)      # the OT-only projection lands on the same module
    arms = (("OT track's projection, no update", OSU.C_OT, ":", np.bincount(xi[is_true & ell(P["nsigx"], P["nsigy"], P["good"])], minlength=n) > 0),
            (f"Kalman state after {OUTER_UPDATES} outer clusters, projected to IL1", OSU.C_FIT, "-",
             np.bincount(xi[is_true & ell(P["nsigx_rf"], P["nsigy_rf"], P["good_rf"])], minlength=n) > 0))
    SHORT = ("OT-only projection", "running projection")
    sel = has & (X["layer"] == 1) & (prior == OUTER_UPDATES)
    # the same crossings plus those where the particle left a cluster on IL1 and the refit accepted nothing (no
    # module, no projection stored): counted as not contained, they give a lower bound
    every = own_on_surface(X, K, X["trk_tpIdx"]) & (X["layer"] == 1) & (prior == OUTER_UPDATES)
    kal_in, ot_in = arms[1][3], arms[0][3]
    bound = float((kal_in & sel).sum() / max((every | sel).sum(), 1))
    ot_where = float(ot_in[sel & stored].mean()) if (sel & stored).any() else float("nan")
    res = {"surface": "IL1", "outer_updates": OUTER_UPDATES, "ellipse_k": ELLIPSE_K, "n_crossings": int(sel.sum()),
           "n_crossings_with_a_cluster_on_the_surface": int((every | sel).sum()), "kalman_lower_bound": bound,
           "ot_projection_on_the_module": float(stored[sel].mean()) if sel.any() else None,
           "ot_contained_where_on_the_module": ot_where, "by_prior_updates": {}}
    for k in range(4):                       # the same two containments for every number of prior updates, as numbers
        m = has & (X["layer"] == 1) & (prior == k)
        res["by_prior_updates"][str(k)] = {"n": int(m.sum()), **{short: (float(ins[m].mean()) if m.any() else None)
                                                                 for short, (_, _, _, ins) in zip(SHORT, arms)}}
    for ax, var, edges, xlabel in ((ax_pt, X["trk_pt"], np.array([2, 3, 4, 6, 10, 100.0]), "OT track pT [GeV]"),
                                   (ax_eta, np.abs(X["trk_eta"]), np.linspace(0, 1.6, 5), "OT track |η|")):
        xc = np.sqrt(edges[:-1] * edges[1:]) if ax is ax_pt else (edges[:-1] + edges[1:]) / 2
        for lab, col, ls, ins in arms:
            v = np.array([BRG.boot_stat(np.mean, ins[m].astype(float), X["event"][m], nboot=60) if m.sum() >= 30 else (np.nan,) * 3
                          for m in (sel & (var >= lo) & (var < hi) for lo, hi in zip(edges[:-1], edges[1:]))])
            ax.fill_between(xc, v[:, 1], v[:, 2], color=col, alpha=0.25, lw=0)
            ax.plot(xc, v[:, 0], color=col, ls=ls, marker="o", lw=1.8, label=f"{lab}: {OSU.pct(ins[sel].mean())}" if sel.any() else lab)
            res.setdefault(SHORT[lab.startswith("Kalman")], {})["pt" if ax is ax_pt else "abs_eta"] = v[:, 0].tolist()
        if ax is ax_pt:
            ax.set_xscale("log")
            ax.set_xticks([2, 3, 5, 10, 20, 50], ["2", "3", "5", "10", "20", "50"])
            ax.minorticks_off()
        ax.set_xlabel(xlabel)
        ax.set_ylabel("own cluster inside the 4σ ellipse (higher is better)")
        ax.legend()
        if sel.any():
            a, b = (ins[sel].mean() for *_, ins in arms)
            OSU.say(ax, f"IL1 after {OUTER_UPDATES} outer clusters, against {'pT' if ax is ax_pt else '|η|'}: the Kalman projection "
                        f"holds the own cluster in {OSU.pct(b)} of crossings with an accepted cluster (at least {OSU.pct(bound)} "
                        f"of all); the OT track's in {OSU.pct(a)} ({OSU.pct(ot_where)} where it points to the same module)",
                    f"Fraction of IL1 crossings whose own cluster lies inside the {ELLIPSE_K:g}σ ellipse of the "
                    f"projection, against the OT track's {'pT' if ax is ax_pt else '|η|'}; crossings with an own "
                    f"cluster on the module and exactly {OUTER_UPDATES} accepted clusters on the surfaces before "
                    f"({int(sel.sum()):,} crossings; bins under 30 left out). Both projections and their σ are read "
                    "from the refit's stored per-crossing table: nothing is emulated. Baseline (dotted): the OT "
                    "track's projection with no update. Bands: 68 %, bootstrap over events. TWO CONDITIONS on these "
                    "numbers. (1) The table holds a module and projections only where the refit accepted a cluster "
                    f"on IL1; adding the {int((every | sel).sum() - sel.sum()):,} crossings where the particle left a "
                    f"cluster on IL1 and nothing was accepted, counted as misses, the Kalman number is at least "
                    f"{OSU.pct(bound)}. (2) The OT track's projection is stored on that module for "
                    f"{OSU.pct(stored[sel].mean())} of the crossings; where it is not (it points to another module), the "
                    f"crossing counts as a miss here; where it is, its ellipse holds the own cluster in {OSU.pct(ot_where)}. "
                    "Physical reason: each "
                    "accepted outer cluster shortens the extrapolation, and the stored covariance still covers "
                    "the projection's true scatter. Read: how much of the naive projection's loss the outer "
                    "updates win back.")
    return res


def study_chi2_weight_scan(X, K, P, ax_row, out):
    """WHICH selection chi2 picks the cleanest hits?

    The refit currently selects the candidate minimising

        sel = (dx/sigx)^2 + (dy/sigy)^2 + [alpha] (dcotA/sigA)^2 + [beta] (dcotB/sigB)^2

    i.e. all four terms at unit weight. That is a choice, not a derivation: the
    angle terms come from a sensor estimator whose resolution is not commensurate
    with the CPE position resolution, and the r-phi and r-z terms are not equally
    informative either. This scans the weights and asks which combination picks
    the TRUTH-CORRECT cluster most often.

    THE FIGURE OF MERIT is per-crossing hit-selection purity: of the crossings
    where the correct cluster is present in the window at all, how often does the
    weighted metric rank it first. That is the quantity the refit's parameter
    resolution is downstream of -- measured earlier, one wrong hit annihilates the
    refit gain, and the whole outsideIn win came from selection rather than from
    fitting.

    Scans, as requested:
      * coarse over (w_rphi, w_rz) applied to the POSITION terms, from the
        physics-informed default (1, 1);
      * 1D over w_alpha alone (bending angle only, the beta term off);
      * 2D over (w_alpha, w_beta).

    The angle terms use the SENSOR estimate and its sigma, not truth, so the rule
    itself is deployable -- unlike anything scanned on truth angles.

    SURFACES. The scan pools the crossings of every surface, barrel and disc,
    because the producer applies ONE metric everywhere; the purity of the
    baseline and of the 4D optimum is also reported per surface (IL1-ID4), so a
    weight set that helps the barrel at the discs' expense is visible.

    HISTORY WORTH KEEPING. This scan was meaningless until 2026-09-05, because
    SmartPixelsRecHitProducer gave NO angle to clusters with no simlink: hasAlpha
    was 99.5% for TP-linked clusters and 0.0% for unlinked ones, so "reports an
    angle" was a perfect proxy for "is real" and any angle weight bought that
    proxy rather than angle information. The scan now runs a LEAK SELF-CHECK on
    every invocation and says so if the two rates diverge again -- a measured
    guard, not a comment that can go stale.
    """
    xi, ci = P["xi"], P["ci"]
    need = ("clLocalCotAlpha", "clLocalCotBeta", "clSigAlpha", "clSigBeta")
    if not all(k in K for k in need):
        print("   (6) SKIPPED: cluster table lacks the sensor angle columns "
              "(localCotAlpha/localCotBeta/sigAlpha/sigBeta)")
        out["chi2_weight_scan"] = {"skipped": "cluster table has no sensor angle columns"}
        for a in ax_row:
            a.axis("off")
        return

    # per-pair residuals against the RUNNING projection (what the refit compares to)
    dx = (K["localX"][ci] - X["projLocalX"][xi]) / np.maximum(K["sigX"][ci], 1e-6)
    dy = (K["localY"][ci] - X["projLocalY"][xi]) / np.maximum(K["sigY"][ci], 1e-6)
    # An angle enters only where the cap allows it (SPN.angle_usable: flag set and
    # |cot| <= MEAS_ANGLE_MAX_ABS), as in the refit. Before 2026-09-27 only the -999
    # fill was excluded, so |cot| > 12 angles entered even on payload-era files,
    # whose flags were already cleared there.
    hasA = K.get("clHasAlpha", np.ones(len(K["clLocalCotAlpha"]), np.uint8))
    hasB = K.get("clHasBeta", np.ones(len(K["clLocalCotBeta"]), np.uint8))
    okA = SPN.angle_usable(hasA[ci], K["clLocalCotAlpha"][ci]) & (K["clSigAlpha"][ci] > 0) \
          & (X["projCotAlpha"][xi] > SENTINEL)
    okB = SPN.angle_usable(hasB[ci], K["clLocalCotBeta"][ci]) & (K["clSigBeta"][ci] > 0) \
          & (X["projCotBeta"][xi] > SENTINEL)
    # A cluster whose sensor reports NO angle must be neither rewarded nor punished
    # for it. Filling its normalized residual with 0 (the naive choice) makes it
    # cost-free, so any large angle weight simply selects angle-less clusters -- an
    # artefact that made angle-only selection look catastrophic (0.064) and made
    # huge weights look beneficial. The unbiased fill is the EXPECTATION of a
    # normalized residual squared, i.e. 1, so a missing term contributes its mean
    # and the comparison stays fair across candidates with different term counts.
    NEUTRAL = 1.0
    da2 = np.where(okA, ((K["clLocalCotAlpha"][ci] - X["projCotAlpha"][xi])
                         / np.maximum(K["clSigAlpha"][ci], 1e-9)) ** 2, NEUTRAL)
    db2 = np.where(okB, ((K["clLocalCotBeta"][ci] - X["projCotBeta"][xi])
                         / np.maximum(K["clSigBeta"][ci], 1e-9)) ** 2, NEUTRAL)

    # the correct cluster for each crossing, from the TP join (window-independent)
    have = SPN.tp_matched(X["trk_tpIdx"][xi]) & SPN.tp_matched(K["tpIdx"][ci])
    is_true = have & (K["tpIdx"][ci] == X["trk_tpIdx"][xi])
    ncross = len(X["layer"])
    has_true = np.zeros(ncross, dtype=bool)
    has_true[xi[is_true]] = True
    inwin = P["good"]

    def purity(wrphi, wrz, wa, wb, per_surface_out=False):
        """Fraction of crossings whose lowest-cost candidate is the correct one
        (per_surface_out: also {surface name: (purity, n)})."""
        cost = wrphi * dx * dx + wrz * dy * dy + wa * da2 + wb * db2
        cost = np.where(inwin, cost, np.inf)
        best = np.full(ncross, np.inf)
        np.minimum.at(best, xi, cost)
        picked_true = np.zeros(ncross, dtype=bool)
        sel = np.isfinite(cost) & (cost <= best[xi]) & is_true
        picked_true[xi[sel]] = True
        d = has_true & np.isfinite(best)
        tot = (float(picked_true[d].mean()) if d.any() else float("nan"), int(d.sum()))
        if not per_surface_out:
            return tot
        ps = {SNAME[S]: {"purity": float(picked_true[d & (X["layer"] == S)].mean())
                         if (d & (X["layer"] == S)).any() else None,
                         "n": int((d & (X["layer"] == S)).sum())} for S in SURFACES}
        return tot, ps

    # SCALE INVARIANCE: the argmin is unchanged by a global rescaling, so only
    # RATIOS matter and w_rphi is pinned to 1. Four weights therefore have THREE
    # free parameters, and they are scanned JOINTLY.
    #
    # The earlier version of this scan was wrong and is worth recording. It
    # optimised GREEDILY: first w_rz at unit angle weights, then the angle weights
    # at that frozen w_rz. That silently assumes the best position balance does not
    # depend on how much the angles are trusted, which is false -- once the angles
    # dominate, the position terms are a tiebreak and their optimal ratio changes.
    # It also mislabelled "position + alpha" as an "alpha-only scan" while the
    # LIMITS block used "alpha only" for alpha with NO position, so two different
    # things carried the same name.
    res = {"note": "w_rphi pinned to 1 (scale invariance); the remaining three weights "
                   "are scanned JOINTLY, not greedily"}
    (base, n_den), base_ps = purity(1, 1, 1, 1, per_surface_out=True)
    res["baseline_all_unit_weights"] = {"purity": base, "n_crossings": n_den, "per_surface": base_ps}
    print(f"   (6) baseline, all four terms at unit weight: purity {base:.4f} "
          f"over {n_den} crossings")

    rzgrid = [0.125, 0.25, 0.5, 1.0, 2.0, 4.0]
    # The angle-weight grid runs to 1e6 rather than stopping at 4096 because it
    # RAILED there: the earlier scan reported its optimum sitting exactly on the
    # ceiling, which means the optimum was outside the range and the reported
    # weights were an artefact of where the grid stopped. A scan that ends on its
    # own boundary has not found a maximum, it has found an edge. Extending far
    # enough to see the purity PLATEAU is what distinguishes "the angles should be
    # weighted very heavily" from "we never looked far enough".
    wgrid = [0.0, 0.25, 1.0, 4.0, 16.0, 64.0, 256.0, 1024.0, 4096.0,
             16384.0, 65536.0, 262144.0, 1048576.0]

    # 3D scan: (w_rphi=1, w_rz, w_alpha), beta OFF. The bending angle only, but
    # the POSITION terms are scanned with it rather than frozen.
    s3 = {}
    for wz in rzgrid:
        for wa in wgrid:
            s3[f"{wz}_{wa}"] = purity(1.0, wz, wa, 0.0)[0]
    b3 = max(s3, key=s3.get)
    res["scan3D_rphi_rz_alpha"] = s3
    res["best3D"] = {"w_rz": float(b3.split("_")[0]), "w_alpha": float(b3.split("_")[1]),
                     "purity": s3[b3]}
    print(f"       3D (w_rz, w_alpha; beta off) best {b3} -> {s3[b3]:.4f}")

    # 4D scan: (w_rphi=1, w_rz, w_alpha, w_beta). Fully joint.
    s4 = {}
    for wz in rzgrid:
        for wa in wgrid:
            for wb in wgrid:
                s4[f"{wz}_{wa}_{wb}"] = purity(1.0, wz, wa, wb)[0]
    b4 = max(s4, key=s4.get)
    wz4, wa4, wb4 = (float(v) for v in b4.split("_"))
    res["scan4D_rphi_rz_alpha_beta"] = s4
    res["best4D"] = {"w_rphi": 1.0, "w_rz": wz4, "w_alpha": wa4, "w_beta": wb4,
                     "purity": s4[b4], "per_surface": purity(1.0, wz4, wa4, wb4, per_surface_out=True)[1]}
    print(f"       4D (w_rz, w_alpha, w_beta) best {b4} -> {s4[b4]:.4f}   "
          f"(baseline {base:.4f}, gain {s4[b4]-base:+.4f})")
    # Does the 4D optimum contain the 3D one? If the best w_rz differs between the
    # two, the greedy version could not have found this point.
    if res["best3D"]["w_rz"] != wz4:
        print(f"       NOTE best w_rz differs between the 3D ({res['best3D']['w_rz']}) and "
              f"4D ({wz4}) scans, which is exactly what the greedy version could not see")
    wr0, wz0 = 1.0, wz4
    a1 = {str(w): s3[f"{wz4}_{w}"] for w in wgrid}   # alpha slice at the 4D-best w_rz
    a2 = {f"{wa}_{wb}": s4[f"{wz4}_{wa}_{wb}"] for wa in wgrid for wb in wgrid}

    # ABLATIONS: each row uses a STRICT SUBSET of the four terms, so a lower purity
    # means that subset carries less information -- NOT that adding information hurt.
    # Ordered smallest subset first so the monotone build-up is visible. These are a
    # different thing from the SCANS above, which always keep the position terms and
    # vary only the weights.
    lim = [("alpha alone              (0,0,1,0)", purity(0.0, 0.0, 1.0, 0.0)[0]),
           ("beta alone               (0,0,0,1)", purity(0.0, 0.0, 0.0, 1.0)[0]),
           ("both angles, no position (0,0,1,1)", purity(0.0, 0.0, 1.0, 1.0)[0]),
           ("position alone           (1,wz,0,0)", purity(1.0, wz0, 0.0, 0.0)[0]),
           ("ALL four, unit weights   (1,1,1,1)", base),
           ("ALL four, weights tuned  (4D best)", s4[b4])]
    res["ablations"] = {k.strip(): v for k, v in lim}
    print("       ABLATIONS -- each row is a STRICT SUBSET of the four terms, so purity")
    print("       RISES as information is added. Subsets, not regressions:")
    for k, v in lim:
        print(f"         {k:<38} {v:.4f}")

    # LEAK SELF-CHECK, measured not asserted. Before the noise payload existed,
    # unlinked clusters carried NO angle (hasAlpha 99.5% TP-linked vs 0.0%
    # unlinked), so "reports an angle" was a perfect proxy for "is real" and any
    # angle weight bought that proxy. Recomputed every run so it cannot go stale.
    if "clHasAlpha" in K:
        lk = SPN.tp_matched(K["tpIdx"])
        ra, rb = float(K["clHasAlpha"][lk].mean()), float(K["clHasAlpha"][~lk].mean())
        res["angle_presence_TPlinked"], res["angle_presence_unlinked"] = ra, rb
        if abs(ra - rb) > 0.05:
            print(f"       *** CONFOUNDED: hasAlpha {100*ra:.1f}% TP-linked vs {100*rb:.1f}% "
                  "unlinked -- angle weight partly buys that proxy. Do not tune on this.")
            res["CONFOUNDED"] = f"angle presence differs by {abs(ra-rb):.3f} between classes"
        else:
            print(f"       leak self-check OK: hasAlpha {100*ra:.1f}% TP-linked vs "
                  f"{100*rb:.1f}% unlinked, so angle presence carries no class information")
    out["chi2_weight_scan"] = res

    ax = ax_row[0]
    for wz in rzgrid:
        ax.plot(wgrid, [s3[f"{wz}_{w}"] for w in wgrid], marker="o", ms=3,
                label=f"weight of the z (or r) term {wz:g}")
    ax.axhline(base, color=OSU.C_OT, ls=":", lw=1.6, label=f"all four weights 1 (the refit's rule): {OSU.pct(base)}")
    ax.set_xscale("symlog", linthresh=0.1)
    ax.set_xlabel("weight of the α term (bending-direction weight 1, β weight 0)")
    ax.set_ylabel("the selection picks the own cluster  (higher is better)")
    ax.legend()
    top = max(s3.values())
    OSU.say(ax, f"Re-weighting the terms of the Kalman refit's cluster-selection χ² moves the right-choice rate from "
                f"{OSU.pct(base)} to at most {OSU.pct(top)}",
            RETIRED + "The Kalman refit picks, among the clusters in its window, the one with the smallest sum of four "
            "squared terms: two position differences and two angle differences, each over the cluster's error. "
            "Shown: the fraction of crossings where that sum picks the particle's own cluster when it is inside the "
            "1.96σ box, against the weight given to the α term, one curve per weight of the z (or r) term. "
            "Dotted: all weights 1. The production variant ranks clusters with forests instead.")

    ax = ax_row[1]
    M2 = np.array([[a2[f"{wa}_{wb}"] for wb in wgrid] for wa in wgrid])
    im2 = ax.imshow(M2, origin="lower", aspect="auto", cmap="viridis")
    ax.set_xticks(range(len(wgrid))); ax.set_xticklabels(wgrid, rotation=45, fontsize=7)
    ax.set_yticks(range(len(wgrid))); ax.set_yticklabels(wgrid, fontsize=7)
    ax.set_xlabel("weight of the β term"); ax.set_ylabel("weight of the α term")
    plt.colorbar(im2, ax=ax, label="the selection picks the own cluster")
    ax.grid(False)
    OSU.say(ax, f"Scanning both angle weights: the right-choice rate spans {OSU.span(100 * M2.ravel(), '{:.1f}')} %",
            RETIRED + "The same right-choice rate with the two position weights at 1, on a grid of the weight of the α "
            "term (vertical) and of the β term (horizontal). The angles are emulated placeholders, so the best "
            "weights say nothing about a real sensor.")



def study_refit_cone_occupancy(X, K, P, ax_row, out):
    """Candidates per crossing: naive SEED cone vs outsideIn REFIT-ORDER cone.

    THIS IS THE HALF OF THE COMBINATORICS QUESTION THAT WAS NEVER BUILT. Study (1)
    projects with the OT seed covariance -- one shot, no updates -- which answers
    "how many clusters would a naive projection have to test". The actual refit
    walks outsideIn and tightens its covariance at every layer, so the number it
    must test is smaller, and by how much is the thing that decides whether the
    per-track combinatorics are affordable. Nothing measured it until projSig*
    existed.

    IT ONLY BECAME MEANINGFUL AFTER THE Q TERM. Before process noise the running
    covariance was up to 2.7x too tight (correct-hit pull width 4.13 at L1), so a
    refit-order cone would have looked spectacularly better than the seed cone for
    the worst possible reason -- it was lying about its own precision and would
    have thrown away real hits. Any number from this study taken before Q is not a
    physics result, it is the bug.

    The reduction reported here is therefore an HONEST one: the covariance now
    passes a two-sided pull test (see eval_refitq/windows/q_acceptance.py).
    """
    xlay = X["layer"]
    xpos = np.arange(len(SURFACES))
    res = {}
    ax = ax_row[0]
    for cname, k in CONES.items():
        ms, mr = in_cone(P, k), in_cone_refit(P, k)
        cs = np.bincount(P["xi"][ms], minlength=len(xlay)).astype(float)
        cr = np.bincount(P["xi"][mr], minlength=len(xlay)).astype(float)
        P[f"cnt_rf_{cname}"] = cr
        ys = _surface_means(cs, xlay)
        yr = _surface_means(cr, xlay)
        col = OSU.PALETTE[list(CONES).index(cname)]
        ax.plot(xpos, ys, marker="o", ms=4, ls=":", color=col, label=f"OT track's projection, {CONE_WORDS[cname]}")
        ax.plot(xpos, yr, marker="s", ms=4, color=col, label=f"Kalman state after the surfaces before, {CONE_WORDS[cname]}")
        res[cname] = {"seed_per_surface": per_surface(ys),
                      "refit_per_surface": per_surface(yr),
                      "reduction_per_surface": per_surface([a / b if b > 0 else float("nan")
                                                            for a, b in zip(ys, yr)])}
    ax.plot(xpos, _surface_means(np.bincount(P["xi"], minlength=len(xlay)).astype(float), xlay),
            marker="^", ms=4, ls="--", color=OSU.C_OT, label="all clusters on the crossed module")
    ax.set_yscale("log"); surface_axis(ax)
    ax.set_ylabel("clusters in the box per crossing, mean  (lower is better)")
    ax.legend()
    red = np.array([_nan(v) for v in res["q95"]["reduction_per_surface"].values()], float)
    OSU.say(ax, f"The OT track's 1.96σ box holds {OSU.span(red, '{:.1f}')} times as many clusters as the Kalman state's, "
                f"depending on the surface; the largest reduction is on {SNAME[SURFACES[int(np.nanargmax(red))]]}",
            "Mean number of clusters per recorded crossing inside a box of 1σ or 1.96σ around the projection, per "
            "surface, for two projections read from the refit's stored table: the OT track's with no update "
            "(dotted, the baseline) and the Kalman state after the clusters accepted on the surfaces visited "
            "before, outside-in (solid). Dashed: every cluster on the crossed module. Log scale. " + ACCEPTED_ONLY + "Read: where a "
            "solid line is below its dotted one, the updates have narrowed the search; where it is above, the Kalman "
            "state's stated σ (which includes a scattering term) is the wider one.")

    # cone half-width itself, in microns: the mechanism behind the count above
    ax = ax_row[1]
    hs, hr = [], []
    for S in SURFACES:
        m = xlay == S
        a = X["projOTSigX"][m]; b = X["projSigX"][m]
        hs.append(float(np.median(a[a > 0]) * 1e4) if (a > 0).any() else np.nan)
        hr.append(float(np.median(b[b > 0]) * 1e4) if (b > 0).any() else np.nan)
    ax.plot(xpos, hs, marker="o", ms=5, ls=":", color=OSU.C_OT, label="OT track's projection, no update")
    ax.plot(xpos, hr, marker="s", ms=5, color=OSU.C_FIT, label="Kalman state after the surfaces before")
    ax.set_yscale("log")
    surface_axis(ax); ax.set_ylabel("median stated σ of the projection in the bending direction [µm]  (lower is better)")
    ax.legend()
    OSU.say(ax, f"The projection's σ in the bending direction is {OSU.span(hs, '{:.0f}')} µm for the OT track alone and "
                f"{OSU.span(hr, '{:.0f}')} µm for the Kalman state, smallest on {SNAME[SURFACES[int(np.nanargmin(hr))]]}",
            "Median σ of the projection in the bending direction (local x), per surface, for the OT track's "
            "projection with no update (dotted) and for the Kalman state after the clusters accepted on the "
            "surfaces before (solid); from the refit's stored table; log scale. Each accepted cluster pins the "
            "track near the next surface, so the extrapolation is short; on the first surface visited there is "
            "no cluster before it and the Kalman state adds only its scattering term. Read: the size of the "
            "window each projection asks for.")
    res["median_sigma_x_um"] = {"seed": per_surface(hs), "refit": per_surface(hr)}

    # does the gain survive at low pT, where scattering is worst?
    ax = ax_row[2]
    idx = np.digitize(X["trk_pt"], PT_EDGES) - 1
    ctr = [0.5 * (PT_EDGES[i] + min(PT_EDGES[i + 1], 40)) for i in range(len(PT_EDGES) - 1)]
    for cname in CONES:
        cs = P[f"cnt_{cname}"] if f"cnt_{cname}" in P else None
        cr = P[f"cnt_rf_{cname}"]
        if cs is None:
            continue
        for reg, ls in (("barrel", "-"), ("disc", "--")):
            rg = _region(xlay, reg)
            ratio = []
            for i in range(len(PT_EDGES) - 1):
                m = rg & (idx == i)
                if not m.any():
                    ratio.append(np.nan); continue
                a, b = cs[m].mean(), cr[m].mean()
                ratio.append(float(a / b) if b > 0 else np.nan)
            ax.plot(ctr, ratio, marker="o", ms=4, ls=ls, color=OSU.PALETTE[list(CONES).index(cname)],
                    label=f"{CONE_WORDS[cname]}, {'barrel layers' if reg == 'barrel' else 'discs'}")
            res.setdefault("reduction_vs_pt", {}).setdefault(cname, {"bin_centres": [float(c) for c in ctr]})[reg] = ratio
    ax.axhline(1.0, color=OSU.INK2, lw=.9, ls=":")
    ax.set_xlabel("OT track pT [GeV]")
    ax.set_ylabel("clusters in the box: OT projection over Kalman projection  (higher is better)")
    ax.legend()
    rp = res.get("reduction_vs_pt", {}).get("q95", {})
    OSU.say(ax, "Against pT, the OT track's 1.96σ box holds "
                + f"{OSU.span(rp.get('barrel', []), '{:.1f}')} times as many clusters as the Kalman state's on the barrel "
                f"layers and {OSU.span(rp.get('disc', []), '{:.1f}')} times on the discs",
            "Ratio of the mean number of clusters inside the box of the OT track's projection to that inside the "
            "box of the Kalman state's projection, against the OT track's pT (the last bin is open-ended); solid: "
            "barrel layers, dashed: discs; dotted line: 1, no gain; below 1 the Kalman state's box is the wider one. Read: "
            "whether a gain survives at low pT, where multiple scattering widens the Kalman projection most.")

    print("\n=== (9) refit-order cone vs naive seed cone ===")
    print("  median projected sigma_x [um] by surface " + " ".join(f"{SNAME[S]:>7}" for S in SURFACES))
    print(f"    seed        : " + "  ".join(f"{v:7.1f}" for v in hs))
    print(f"    refit-order : " + "  ".join(f"{v:7.1f}" for v in hr))
    for cname in CONES:
        r = res[cname]
        print(f"  {cname}: candidates/crossing seed "
              + "/".join(f"{(v if v is not None else np.nan):.2f}" for v in r["seed_per_surface"].values())
              + "  refit " + "/".join(f"{(v if v is not None else np.nan):.2f}" for v in r["refit_per_surface"].values())
              + "  reduction " + "/".join(f"{(v if v is not None else np.nan):.2f}x" for v in r["reduction_per_surface"].values()))
    out["refit_cone_occupancy"] = res


def study_z0_resolution(X, K, P, ax_row, out):
    """sigma(cot theta), and the z0 resolution it implies.

    THE QUESTION. A cluster measures both a POSITION (globalR, globalZ) and a
    DIRECTION (globalClusterCotTheta), so on its own it determines a longitudinal
    impact parameter:

        z0 = z - r * cot(theta)         =>   sigma(z0) = r * sigma(cot theta)

    If that z0 is sharp, a seeding Hough transform gains a third nearly free
    dimension: clusters can be sliced by z0 BEFORE the (phi0, q/pT) transform
    runs, and since random k-layer coincidences scale as the per-cell density to
    the k-th power, the fake rate falls as the CUBE of the slicing factor for a
    3-layer seed. `doc/SmartPixelsSeedingAndFitting.md` (sections 6, 11, 12)
    makes this the single largest factor in the design and flags it as ASSUMED.
    This measures it.

    THE SUPPRESSION FACTOR is Z_range / (4 sigma), not Z_range / (slice width).
    A hit must vote into every slice its z0 could belong to, so it occupies
    ~4 sigma / w of the w-wide slices and the w cancels. Choosing a fine slicing
    buys nothing on its own -- only a small sigma does.

    *** THIS RESIDUAL IS CIRCULAR. IT IS NOT A PHYSICAL RESOLUTION. ***
    SmartPixelsRecHitProducer builds the truth angle as the dominant TP's helix
    PROPAGATED TO THE HIT, with no multiple scattering (:292-319, and the file's
    own header at :32-40), then forms the reco angle as
    `cotB = trueCotB + corrBetaShift_->evaluate(...)` (:330-331). The nano truth
    column is that same trueCotBeta() rotated to global
    (L1SmartPixelsClusterTableProducer.cc:199-202). So (reco - truth) is
    IDENTICALLY the PixelAV payload draw, and what this study measures is the
    payload's own width, not how well a sensor knows a real track's direction.
    The tell is in the output below: sigma comes out equal for pT > 2 and for
    0.5-2 GeV to 0.3%, where a physical resolution would degrade toward low pT.

    What is missing is the scattering between the vertex and the module. It is
    not fatal for z0 -- a kink at radius r_s moves the EXTRAPOLATED z0 by
    r_s * delta(cot theta), not r * delta, so material outside the measurement
    radius does not bias it, and L1 has almost nothing inside it. Estimated
    inflation is +0% (L1, eta 0) to +27% (L4, eta 2, 0.5 GeV). See
    doc/SmartPixelsSeedingAndFitting.md section 4a.

    THE NEXT STEP is a closure test: with the dominant TP's production vz on the
    cluster truth block, compare z0_pred = globalZ - globalR * globalClusterCotTheta
    against the TP's actual z0. That is non-circular, and it is UNIFORM across PU
    and signal (TrackingParticles are post-mixing; 86.5% of clusters carry one).
    It gives a PESSIMISTIC BOUND rather than the true resolution, because the
    simulated cluster pairs a scattered position with an unscattered angle: the
    residual carries +(r - r_s)*delta where the physical term is -r_s*delta. Taken
    together with the number below it brackets the answer, which is enough to
    design against.

    NOT PSimHit. It is the only scattering-aware angle available, but it is
    signal-only at ~1.7% of PU200 clusters, so any resolution derived from it
    describes a population with different pT and eta spectra from pileup and would
    carry that asymmetry into everything downstream. SmartPixelsRecHitProducer
    already refuses PSimHit as a production input for this reason (:36-39); the
    same rule applies to using it as a validation reference.

    Resolving this EXACTLY needs the angle to come from the simulated cluster
    SHAPE for every cluster, rather than from helix-truth plus a payload draw.
    Until then, read every number below as the payload smear.

    METHOD. Robust widths only (MAD*1.4826 and the half 16-84 interval) -- the
    residual has tails a plain std would chase.

    BINNING IN ETA IS NOT OPTIONAL. cot(theta) is read out of cluster LENGTH,
    which is shortest at eta ~ 0, so the resolution is expected to be worst
    exactly where most tracks are. A single global number would be a fiction.
    The binning variable is the TRUE angle, eta = asinh(tpGlobalClusterCotTheta),
    so it is not the quantity being measured.

    PULLS. sigGlobalClusterCotTheta is the estimator's own claimed uncertainty.
    Every weighted vote in the seeding design inherits it, so its pull width is
    checked here rather than trusted; a width far from 1.0 means the segment
    lengths would be set from a miscalibrated sigma.
    """
    need = ("gClCotTheta", "tpGClCotTheta", "globalR", "globalZ")
    if not all(k in K for k in need):
        print("   (7) SKIPPED: cluster table lacks the global-frame angle columns "
              "(globalClusterCotTheta / tpGlobalClusterCotTheta / globalR / globalZ)")
        out["z0_resolution"] = {"skipped": "no global-frame angle columns"}
        for a in ax_row:
            a.axis("off")
        return

    ok = SPN.tp_matched(K["tpIdx"]) & (K["gClCotTheta"] > SENTINEL) & (K["tpGClCotTheta"] > SENTINEL)
    if "clHasBeta" in K:
        ok &= K["clHasBeta"] > 0
    d = K["gClCotTheta"] - K["tpGClCotTheta"]          # cot(theta) residual
    dz0 = K["globalR"] * d                              # cm; z0 = z - r cot(theta)
    eta = np.arcsinh(K["tpGClCotTheta"])                # cot(theta) = sinh(eta)
    lay = K["surface"]                                  # IL1-IL4, ID1-ID4 (z0 = z - r cot on both)
    Zspan = 2.0 * Z_HALF_RANGE_CM

    res = {"n_clusters_used": int(ok.sum()),
           "definition": "sigma = robust width of (reco - truth) on the same cluster",
           "suppression_formula": "Z_range / (4 sigma_z0), w cancels",
           "cotTheta_validated": (
               "globalClusterCotTheta IS the global polar slope dz/dr, verified after the "
               "module-flip fix: per-TP RMS of (z - r*cot) is 0.0087 cm against a 3.18 cm "
               "do-nothing baseline, a 365x collapse. An earlier revision wrongly also "
               "required |cot| to be layer-independent across the POPULATION; that is not a "
               "valid test, because TBPX is a barrel and high-|eta| tracks only reach the "
               "inner layers. Restricted to TPs that reach L4 the medians are flat "
               "(0.577/0.532/0.494/0.477 on L1-L4)."),
           "CIRCULAR": (
               "NOT A PHYSICAL RESOLUTION. SmartPixelsRecHitProducer builds the truth "
               "angle as the TP's helix propagated to the hit with NO multiple scattering "
               "(:292-319), then sets reco = truth + PixelAV draw (:330-331); the nano "
               "truth column is that same value rotated (L1SmartPixelsClusterTableProducer"
               ".cc:199-202). So (reco - truth) IS the payload draw and every sigma below "
               "is the payload's own width. Tell: sigma is equal for pT>2 and 0.5-2 GeV to "
               "0.3%, where a physical resolution would degrade toward low pT. Treat these "
               "as an OPTIMISTIC BOUND. See doc/SmartPixelsSeedingAndFitting.md section 4a.")}

    # ---- per surface, and per surface x |eta| -------------------------------
    per_layer = {}
    for L in SURFACES:
        m = ok & (lay == L)
        s_cot = robust_sigma(d[m])
        s_z0 = robust_sigma(dz0[m])
        per_layer[SNAME[L]] = {
            "n": int(m.sum()),
            "median_r_cm": float(np.median(K["globalR"][m])) if m.any() else float("nan"),
            "sigma_cotTheta_mad": s_cot[0], "sigma_cotTheta_q68": s_cot[1],
            "sigma_z0_cm_mad": s_z0[0], "sigma_z0_cm_q68": s_z0[1],
            "z0_slices": float(Zspan / (4.0 * s_z0[0])) if s_z0[0] == s_z0[0] else float("nan"),
        }
    res["per_surface"] = per_layer

    eta_tab = {}
    for i in range(len(ETA_RES_EDGES) - 1):
        lo, hi = ETA_RES_EDGES[i], ETA_RES_EDGES[i + 1]
        me = ok & (np.abs(eta) >= lo) & (np.abs(eta) < hi)
        row = {}
        for L in SURFACES:
            s = robust_sigma(dz0[me & (lay == L)])
            row[SNAME[L]] = s[0]
        row["n"] = int(me.sum())
        row["sigma_cotTheta_mad"] = robust_sigma(d[me])[0]
        eta_tab[f"{lo:.1f}-{hi:.1f}"] = row
    res["vs_abs_eta"] = eta_tab

    # ---- the two design targets separately (barrel and disc clusters) -------
    if "tpPt" in K:
        for reg in REGIONS:
            rg = _region(lay, reg)
            for nm, sel in (("A_pt_gt_2", ok & rg & (K["tpPt"] > 2.0)),
                            ("B_pt_0p5_to_2", ok & rg & (K["tpPt"] > 0.5) & (K["tpPt"] <= 2.0))):
                s = robust_sigma(dz0[sel])
                res.setdefault("by_target", {}).setdefault(reg, {})[nm] = {
                    "n": int(sel.sum()), "sigma_z0_cm_mad": s[0],
                    "z0_slices": float(Zspan / (4.0 * s[0])) if s[0] == s[0] else float("nan")}

    # ---- cluster-weighted headline + the pull check, barrel and disc --------
    res["overall"], res["pull"] = {}, {}
    for reg in REGIONS:
        rg = ok & _region(lay, reg)
        s_all = robust_sigma(dz0[rg])
        res["overall"][reg] = {"sigma_z0_cm_mad": s_all[0], "sigma_z0_cm_q68": s_all[1],
                               "z0_slices": float(Zspan / (4.0 * s_all[0])) if s_all[0] == s_all[0]
                               else float("nan"),
                               "sigma_for_30_slices_cm": float(Zspan / 120.0)}
        if "gSigCotTheta" in K:
            pm = rg & (K["gSigCotTheta"] > 0)
            pull = d[pm] / K["gSigCotTheta"][pm]
            pw = robust_sigma(pull)
            res["pull"][reg] = {"n": int(pm.sum()), "width_mad": pw[0], "width_q68": pw[1],
                                "median": float(np.median(pull)) if pm.any() else float("nan"),
                                "note": "width far from 1.0 => the stored sigma is miscalibrated"}
        print(f"   (7) {reg}: sigma(z0) {s_all[0]*1e4:.0f} um "
              f"-> {res['overall'][reg]['z0_slices']:.1f} usable z0 slices "
              f"(design assumed 30, which needs {Zspan/120.0*1e4:.0f} um)"
              + (f", pull width {res['pull'][reg]['width_mad']:.3f} (want ~1.0)" if reg in res["pull"] else ""))
    for L in SURFACES:
        p = per_layer[SNAME[L]]
        print(f"       {SNAME[L]}: r={p['median_r_cm']:.1f} cm  sigma(cot)={p['sigma_cotTheta_mad']:.4f}"
              f"  sigma(z0)={p['sigma_z0_cm_mad']*1e4:.0f} um  slices={p['z0_slices']:.1f}")

    # ---- figures -------------------------------------------------------------
    ax = ax_row[0]
    for k_eta, row in eta_tab.items():
        ys = [row[SNAME[L]] * 1e4 for L in SURFACES]
        ax.plot(range(len(SURFACES)), ys, marker="o", ms=4, label=f"cluster |η| {k_eta.replace('-', '–')}")
    ax.axhline(Zspan / 120.0 * 1e4, color=OSU.INK2, ls=":", lw=1.2,
               label=f"needed for 30 z0 slices: {Zspan / 120.0 * 1e4:.0f} µm")
    ax.set_yscale("log"); surface_axis(ax)
    ax.set_ylabel("width of (cluster's z0 − true z0) [µm]  (lower is better)")
    ax.legend()
    ax.set_ylim(None, min(ax.get_ylim()[1], 1e7))
    OSU.say(ax, "One cluster alone points back to z0 within "
                + " and ".join(f"{res['overall'][reg]['sigma_z0_cm_mad'] * 1e4:,.0f} µm on the "
                               f"{'barrel layers' if reg == 'barrel' else 'discs'}" for reg in ("barrel", "disc")
                               if reg in res["overall"])
                + f"; 30 slices of z0 would need {Zspan / 120.0 * 1e4:,.0f} µm",
            "Width (robust, from the median absolute deviation) of the z0 a single cluster gives from its position "
            "and its longitudinal direction, minus the particle's true z0, per surface and bin of the cluster's "
            "|η|; clusters linked to a particle; log scale. Dotted: the width a split of the ±15 cm z0 range into 30 "
            "slices needs. Caution: the cluster direction is emulated from the truth on this sample, so the width "
            "is partly circular. Seeding support, on hold.")

    ax = ax_row[1]
    for reg, ls in (("barrel", "-"), ("disc", "--")):
        rg = ok & _region(lay, reg)
        if reg in res["pull"]:
            pm = rg & (K["gSigCotTheta"] > 0)
            ax.hist(np.clip(d[pm] / K["gSigCotTheta"][pm], -5, 5), bins=80, ls=ls,
                    histtype="step", density=True, lw=1.6,
                    label=f"{'barrel layers' if reg == 'barrel' else 'discs'}: residual / stated σ (width {res['pull'][reg]['width_mad']:.2f})")
    rng = np.nanpercentile(np.abs(d[ok]), 99) if ok.any() else 1.0
    ax.hist(np.clip(d[ok] / max(rng, 1e-9), -5, 5), bins=80, histtype="step", density=True, color=OSU.C_OT, ls=":",
            label="all surfaces: residual / its 99 % point (shape only)")
    ax.set_xlabel("cot θ of the cluster's direction minus the true one, normalised"); ax.set_ylabel("density")
    ax.legend()
    OSU.say(ax, "The stated σ of a cluster's longitudinal direction: pull width "
                + " and ".join(f"{res['pull'][reg]['width_mad']:.2f} on the {'barrel layers' if reg == 'barrel' else 'discs'}"
                               for reg in ("barrel", "disc") if reg in res["pull"]) + " (1 is exact)",
            "Distribution of the cluster direction's cot θ minus the true particle's, divided by the σ the cluster "
            "states for it (barrel layers solid, discs dashed; values beyond ±5 in the edge bins), and, dotted, "
            "the same residual divided by its own 99 % point to show the shape. Read: a pull width near 1 means "
            "the direction's σ can be used to size a z0 slice. Seeding support, on hold.")
    out["z0_resolution"] = res


# --------------------------------------------------------------------------
# (8) Hough example panels
# --------------------------------------------------------------------------
B_FIELD_T = 3.8
# phi_pos = phi0 - C_BEND * r[cm] * kappa[1/GeV]. The DIRECTION turns twice as
# fast as the position azimuth, which is what makes a cluster a SEGMENT.
C_BEND = 0.29979246 * B_FIELD_T / 2.0 / 100.0
HOUGH_PT_POINTS = (1.0, 2.0, 5.0, 10.0, 20.0)
HOUGH_ETA_POINTS = (0.0, 0.4, 0.8, 1.2, 1.6, 2.0, 2.4)
# per surface: IL1-IL4 red/orange/blue/green, ID1-ID4 purple/brown/pink/olive
SURFACE_COLOR = {1: "#d62728", 2: "#ff7f0e", 3: "#1f77b4", 4: "#2ca02c",
                 11: "#9467bd", 12: "#8c564b", 13: "#e377c2", 14: "#bcbd22"}
SURFACE_COLOR_TEXT = ("IL1 red, IL2 orange, IL3 blue, IL4 green; "
                      "ID1 purple, ID2 brown, ID3 pink, ID4 olive")
BAND_ALPHA = (0.95, 0.40, 0.10)      # |d| < 1 sigma, 1-3 sigma, > 3 sigma
CONE_DPHI, CONE_DETA = 0.20, 0.20
SECTOR_DPHI = 2.0 * np.pi / 9.0
Z0_SLICE_NSIG = 2.0
HOUGH_PAGES = 6             # (pT, eta) cells drawn as own pages; every cell stays in the numbers
SECTOR_DRAW_CAP = 3000


def _wrap(a):
    return (a + np.pi) % (2.0 * np.pi) - np.pi


def _half_turn(phi_pos, phi_dir):
    """asin(C_BEND * r * kappa): the half turn from the beamline out to the hit.

    EXACT, not the small-angle form. For a helix from the origin the position
    azimuth lags phi0 by asin(c*r*kappa) and the DIRECTION by twice that, so
    phi_p - phi_d = asin(c*r*kappa) and kappa = sin(phi_p - phi_d) / (c*r).

    HISTORY, because the failure was silent and cost a full round of wrong
    results: before the module-flip fix, `globalClusterPhi` was propagated
    without accounting for modules being physically flipped within a ladder (a
    real feature of the detector, not a code invention). The stored direction
    then pointed inward on flipped modules, so phi_p - phi_d came out as
    pi - asin(...) on some clusters and as +/-asin(...) on others -- correct
    magnitude, scrambled sign. sin() absorbs the pi but NOT the sign, so kappa
    came out with a random sign per cluster and any segment-shortening built on
    it was meaningless.

    Post-fix on spix_postq_500.root: median |phi_p - phi_d| = 0.098 with ZERO
    clusters beyond 2.0 rad (the pi branch is gone), |kappa|*pT = 1.0035, and
    the per-cluster sign agrees with truth 98.1% on clean >=3-layer topologies
    (98.3/98.3/98.1/97.5 on L1-L4).
    """
    return _wrap(phi_pos - phi_dir)


def _hough_bands(centre, sigma, slope, intercept, xlo, xhi, has_angle):
    """Split y = intercept + slope*x into |x-centre| < 1s, 1-3s, >3s.

    Returns three (N,2,2) arrays for LineCollection. A cluster whose sensor
    reports NO angle has centre=sigma=0, which makes bands 1 and 2 empty and
    band 3 span the full range in two pieces -- i.e. it constrains nothing and
    is drawn faintest across the whole line. That is the correct behaviour and
    needs no special case.
    """
    ok = has_angle & np.isfinite(sigma) & (sigma > 0) & np.isfinite(centre)
    c = np.where(ok, centre, 0.0)
    s = np.where(ok, sigma, 0.0)

    def seg(a, b):
        a, b = np.clip(a, xlo, xhi), np.clip(b, xlo, xhi)
        m = b > a
        if not m.any():
            return None
        x0, x1 = a[m], b[m]
        return np.stack([np.stack([x0, intercept[m] + slope[m] * x0], -1),
                         np.stack([x1, intercept[m] + slope[m] * x1], -1)], 1)

    full = np.full_like(c, xlo), np.full_like(c, xhi)
    spans = [[(c - s, c + s)],
             [(c - 3 * s, c - s), (c + s, c + 3 * s)],
             [(full[0], c - 3 * s), (c + 3 * s, full[1])]]
    out = []
    for band in spans:
        parts = [p for p in (seg(a, b) for a, b in band) if p is not None]
        out.append(np.concatenate(parts) if parts else np.empty((0, 2, 2)))
    return out


def _draw_hough(ax, sel, K, xlo, xhi, mode, truth, rasterize, shade=True):
    """One Hough panel. mode='rphi' -> (kappa, phi0); mode='rz' -> (cotTheta, z0).

    shade=False draws the classic POSITION-ONLY Hough line: full range, one shade
    per layer, no angle information used. That is the honest fallback while the
    direction columns carry a per-module orientation convention (see the module
    docstring of the hough examples study).
    """
    from matplotlib.collections import LineCollection
    r = K["globalR"][sel]
    if not shade and mode == "rphi":
        phi_p = K["globalPhi"][sel]
        slope, intercept = C_BEND * r, _wrap(phi_p - truth["phi0"])
        for L in SURFACES:
            m = K["surface"][sel] == L
            if not m.any():
                continue
            x0 = np.full(int(m.sum()), xlo); x1 = np.full(int(m.sum()), xhi)
            segs = np.stack([np.stack([x0, intercept[m] + slope[m] * x0], -1),
                             np.stack([x1, intercept[m] + slope[m] * x1], -1)], 1)
            ax.add_collection(LineCollection(segs, colors=SURFACE_COLOR[L], linewidths=0.6,
                                             alpha=0.45, rasterized=rasterize))
        ax.set_xlim(xlo, xhi)
        return
    if mode == "rphi":
        phi_p = K["globalPhi"][sel]
        slope = C_BEND * r
        intercept = _wrap(phi_p - truth["phi0"])          # plot relative to truth
        half = _half_turn(phi_p, K["gClPhi"][sel])
        centre = np.sin(half) / np.maximum(slope, 1e-12)
        sigma = K["gSigPhi"][sel] * np.abs(np.cos(half)) / np.maximum(slope, 1e-12)
        has = K["gClPhi"][sel] > SENTINEL
    else:
        slope = -r
        intercept = K["globalZ"][sel]
        centre = K["gClCotTheta"][sel]
        sigma = K["gSigCotTheta"][sel]
        has = K["gClCotTheta"][sel] > SENTINEL
    for L in SURFACES:
        m = K["surface"][sel] == L
        if not m.any():
            continue
        bands = _hough_bands(centre[m], sigma[m], slope[m], intercept[m], xlo, xhi, has[m])
        for b, segs in enumerate(bands):
            if len(segs):
                ax.add_collection(LineCollection(
                    segs, colors=SURFACE_COLOR[L], linewidths=0.6, alpha=BAND_ALPHA[b],
                    rasterized=rasterize))
    ax.set_xlim(xlo, xhi)



# --------------------------------------------------------------------------
# (10) combination sweep across activeSP configurations
# --------------------------------------------------------------------------
# Two-sided per-axis Gaussian quantiles, the SAME convention as CONES above
# (q68 -> 1.0, q95 -> 1.96): a "qX cone" means each axis is within k sigma where
# k = Phi^-1((1+X)/2). Joint containment of a 2D box is the square of that, so
# these are per-axis levels and not the probability of keeping the true hit.
SWEEP_Q = [0.90, 0.91, 0.92, 0.93, 0.94, 0.95, 0.96, 0.97, 0.98, 0.99]
SWEEP_COMBO_EDGES = np.array([1, 2, 4, 8, 16, 32, 64, 128, 256, 512, 1024, 4096, 1 << 30],
                             dtype=float)

# Report order: grouped by how many layers are INSTRUMENTED, and within a group by
# which ones. Grouping this way is the point -- the interesting comparisons are
# between builds of equal cost in ASICs, where the only difference is WHICH layers
# were chosen, and those differ by more than an order of magnitude in search cost.
SWEEP_ORDER = ["AIII", "IAII", "IIAI", "IIIA",
               "AAII", "AIAI", "AIIA", "IAAI", "IAIA", "IIAA",
               "AAAI", "AAIA", "AIAA", "IAAA",
               "AAAA"]
# CONE WIDTHS the design table is evaluated at. These are the realistic knob: the
# cone quantile IS how wide the search window is, so it sets both how many true
# hits enter the refit and how much combinatorics comes with them. One total-work
# number cannot express that trade, so every cone gets its own column.
#
# NOMINAL, NOT MEASURED. k = Phi^-1((1+q)/2) assumes unit-width pulls, and ours are
# 0.81 to 1.52 depending on layer and visit depth (see q_acceptance.py), so a
# "q99.99 cone" does NOT deliver 99.99% true-hit containment. That is exactly why
# the table also carries MEASURED containment beside the cost.
SWEEP_TABLE_CONES = [0.99, 0.999, 0.9999]


def _variant_crossings(files, v):
    """Crossings for ONE activeSP variant. Only the columns the sweep needs."""
    hit = v.hit
    cols = ["trackIdx", "layer", "detId", "projLocalX", "projLocalY", "projSigX", "projSigY",
            "hitAccepted"]
    H = _concat(files, [f"{hit}_{c}" for c in cols])
    ncross = ak.to_numpy(ak.num(H[f"{hit}_layer"]))
    X = {c: ak.to_numpy(ak.flatten(H[f"{hit}_{c}"])) for c in cols}
    ev = np.repeat(np.arange(len(ncross)), ncross)
    X["event"] = ev
    # The matched TP is per TRACK and per VARIANT (each variant refits separately),
    # so it has to come from THIS variant's track table.
    tname = _matched_tp_branch(files, v)
    V = _concat(files, [tname])
    mtp = ak.to_numpy(ak.flatten(V[tname]))
    offm = np.concatenate([[0], np.cumsum(ak.to_numpy(ak.num(V[tname])))])
    X["trk_tpIdx"] = mtp[offm[ev] + X["trackIdx"].astype(np.int64)]
    return X


def _combinations_per_track(X, K, kvals):
    """For each k, the number of hit combinations (one cluster per crossed surface,
    IL1-IL4 and ID1-ID4) each track must search.

    Counts are SUMMED over crossings within a surface before the product is taken:
    a track that clips two overlapping modules at one surface has a single
    candidate POOL there, so those crossings must add. Multiplying them would
    invent combinations that the refit never considers, since it takes one hit per
    surface.

    A surface with no candidate contributes a factor of 1, not 0. The refit skips
    it and carries on; treating it as 0 would erase the track from the
    distribution entirely and would bias the result toward the busy tracks.
    """
    xi, ci, _ = join_on_module(X, K)
    dx = K["localX"][ci] - X["projLocalX"][xi]
    dy = K["localY"][ci] - X["projLocalY"][xi]
    sx, sy = X["projSigX"][xi], X["projSigY"][xi]
    ok = (sx > 0) & (sy > 0) & (X["projLocalX"][xi] > SENTINEL)
    with np.errstate(divide="ignore", invalid="ignore"):
        nx = np.where(ok, np.abs(dx / sx), np.inf)
        ny = np.where(ok, np.abs(dy / sy), np.inf)

    tkey = X["event"].astype(np.int64) * (1 << 20) + X["trackIdx"].astype(np.int64)
    key2 = tkey * 32 + X["layer"].astype(np.int64)      # surface codes 1-4, 11-14
    u2, inv2 = np.unique(key2, return_inverse=True)
    tk2 = u2 // 32
    ut, invt = np.unique(tk2, return_inverse=True)

    # TRUE-hit containment, the benefit side of widening the cone. A pair is the
    # true one when the cluster's dominant TP is the TP the track was matched to.
    # Denominator counts only crossings where such a cluster EXISTS on the module,
    # so a layer that simply had no true cluster does not count as an inefficiency.
    is_true = SPN.tp_matched(K["tpIdx"][ci]) & SPN.tp_matched(X["trk_tpIdx"][xi]) & \
              (K["tpIdx"][ci] == X["trk_tpIdx"][xi])
    have_true = np.zeros(len(X["layer"]), bool)
    have_true[xi[is_true]] = True
    n_have = int(have_true.sum())

    out, cont = {}, {}
    for k in kvals:
        m = (nx < k) & (ny < k)
        cnt = np.bincount(xi[m], minlength=len(X["layer"])).astype(np.float64)
        n_tl = np.bincount(inv2, weights=cnt, minlength=len(u2))
        prod = np.ones(len(ut), dtype=np.float64)
        np.multiply.at(prod, invt, np.maximum(n_tl, 1.0))
        out[k] = prod
        found = np.zeros(len(X["layer"]), bool)
        found[xi[is_true & m]] = True
        cont[k] = float((found & have_true).sum() / n_have) if n_have else float("nan")
    return out, len(ut), cont, n_have



def _write_sweep_table(res, sfx, out, n_ev):
    """Persistent activeSP design table: cost AND containment at each cone width.

    THE CONE WIDTH IS THE DESIGN KNOB, so it gets a column rather than a single
    chosen value. Widening the window admits more true hits into the refit and more
    combinatorics with them; a lone total-work number cannot express that trade and
    would let a build look cheap purely because it was quoted at a tight cone.
    Every cone therefore carries both its cost (TOTAL work) and what that cost
    bought (measured true-hit containment).

    CONTAINMENT IS MEASURED, NOT ASSUMED. The quantile is nominal: k =
    Phi^-1((1+q)/2) presumes unit-width pulls and ours run 0.81 to 1.52 depending
    on layer and visit depth, so a "q99.99 cone" does not deliver 99.99%. The
    denominator counts only crossings where a truth-matched cluster actually exists
    on the module, so a layer that had no true cluster is not scored as an
    inefficiency.

    Emitted on every run rather than pasted into a message: every number here moved
    at least once during development.
    """
    order = [s for s in SWEEP_ORDER if s in sfx] + [s for s in sfx if s not in SWEEP_ORDER]
    cones = res["table_cones"]
    ck = [f"{q:.4f}" for q in cones]
    ntrk_ref = max((res[s]["n_tracks"] for s in order), default=0)

    def qlab(q):
        return ("q%g" % (q * 100)).rstrip("0").rstrip(".") if q * 100 % 1 else "q%d" % (q * 100)

    labs = [qlab(q) for q in cones]
    trk_per_ev = ntrk_ref / max(n_ev, 1)
    W = 8
    blk = W * len(labs)
    grp = (f"{'':<10}  " + f"{'combinations / track':^{blk}}" + " | "
           + f"{'p99 (busy track)':^{blk}}" + " | " + f"{'containment':^{blk}}"
           + " | " + f"{'viability':^16}")
    sub = (f"{'cfg':<6}{'nSP':>4}  " + "".join(f"{l:>{W}}" for l in labs) + " | "
           + "".join(f"{l:>{W}}" for l in labs) + " | "
           + "".join(f"{l:>{W}}" for l in labs) + " | "
           + f"{'>=2hit':>8}{'>=3hit':>8}")
    hdr = grp + "\n" + sub
    lines = [
        "activeSP refit search cost vs CONE WIDTH",
        f"  sample        : {n_ev} events, PU200, {ntrk_ref:,} tracks per config",
        *([f"  {res['partial']}"] if res.get("partial") else []),
        "  cone          : nominal per-axis two-sided Gaussian, k = Phi^-1((1+q)/2)",
        "                  " + " | ".join(
            f"{l} k={res['table_k_sigma'][i]:.3f}" for i, l in enumerate(labs)),
        f"                  {trk_per_ev:.0f} refit-able tracks per event",
        "  combinations  : PER TRACK, the number of hit tuples (one cluster per crossed",
        "                  surface) a refit must test = product of the candidate counts over",
        "                  the INSTRUMENTED surfaces it crosses, IL1-IL4 AND ID1-ID4 (mask",
        "                  character k = ILk + IDk). A surface with NO candidate contributes",
        "                  1, not 0 -- the refit skips it and carries on. Worked: 2,1,0,2 ->",
        "                  2*1*1*2 = 4;  3,2,1,1 -> 6. (tests/test_combination_counting.py)",
        "                  The barrel-only (IL) and disc-only (ID) counts are in the JSON",
        "                  (by_region).",
        "  combinations  : MEAN number per track refit at that cone width (see below for",
        "                  what a combination is).",
        f"                  Multiply by {trk_per_ev:.0f} for per-event throughput.",
        "  p99 <cone>    : 99th-percentile track, i.e. the busy-track cost. Stable: 100 ->",
        "                  500 events moves it by at most one unit.",
        "  NOT SHOWN     : the CSV also carries combos_per_track_max, which DOES NOT",
        "                  CONVERGE -- it is an extreme-value statistic on a heavy tail and",
        "                  grows with sample size (AIAI: 54 at 100 events, 550 at 500). It is",
        "                  not a design number without an explicit per-N-events framing, and",
        "                  ranking builds by it produces conclusions that reverse when more",
        "                  events are added. Use p99.",
        "  cfg / nSP     : the activeSP mask, and how many layers it instruments",
        "  <hits>        : mean number of hits the refit attached to a track",
        "  containment   : MEASURED fraction of crossings whose true cluster falls in the",
        "                  cone. The nominal quantile is NOT the achieved containment --",
        "                  pull widths are 0.81-1.52, so this is measured, not assumed.",
        "  >=2hit/>=3hit : fraction of tracks the refit gave that many hits. 0% for every",
        "                  two-layer build is structural, not performance.",
        "",
        "  qX is the cone WIDTH you choose (an input); pXX is where a track sits in the",
        "  resulting distribution (an output). They look alike and are unrelated.",
        "",
        hdr, "-" * len(sub)]
    group = {1: "1 instrumented layer", 2: "2 instrumented layers",
             3: "3 instrumented layers", 4: "4 instrumented layers"}
    last_n = None
    for st in order:
        n = st.count("A")
        if n != last_n:
            lines.append(f"--- {group.get(n, str(n))} ---")
            last_n = n
        r, f = res[st], res[st]["frac_tracks_with_hits"]
        bc = r["by_cone"]
        lines.append(
            f"{st:<6}{n:>4}  "
            + "".join(f"{bc[c]['mean']:>{W}.2f}" for c in ck) + " | "
            + "".join(f"{bc[c]['p99']:>{W}.0f}" for c in ck) + " | "
            + "".join(f"{100 * bc[c]['true_hit_containment']:>{W - 1}.1f}%" for c in ck)
            + " | " + f"{100 * f['ge2']:>7.0f}%{100 * f['ge3']:>7.0f}%")
    txt = "\n".join(lines)
    tp = os.path.join(out["_outdir"], "spix_activesp_table.txt")
    with open(tp, "w") as fh:
        fh.write(txt + "\n")
    print("\n" + txt)
    print(f"\n   (10) wrote {tp}")

    cp = os.path.join(out["_outdir"], "spix_activesp_table.csv")
    with open(cp, "w") as fh:
        fh.write("activeSP,n_sp_layers,cone_q,k_sigma,combos_per_track_mean,"
                 "combos_per_track_median,combos_per_track_p99,combos_per_track_max,"
                 "combos_per_event,total_work_raw,true_hit_containment,"
                 "mean_accepted_hits,frac_ge2hit,frac_ge3hit\n")
        for st in order:
            r, f = res[st], res[st]["frac_tracks_with_hits"]
            for c, d in sorted(r["by_cone"].items(), key=lambda kv: float(kv[0])):
                fh.write(f"{st},{st.count('A')},{float(c):.4f},{d['k_sigma']:.4f},"
                         f"{d['mean']:.4f},{d['median']:.0f},{d['p99']:.0f},{d['max']:.0f},"
                         f"{d['combos_per_event']:.2f},{d['total_work']:.0f},"
                         f"{d['true_hit_containment']:.5f},"
                         f"{r['mean_accepted_hits']:.4f},{f['ge2']:.4f},{f['ge3']:.4f}\n")
    print(f"   (10) wrote {cp}")
    res["_table"] = os.path.basename(tp)
    res["_csv"] = os.path.basename(cp)


def study_combination_sweep(X, K, P, ax_row, out):
    """Search-space size vs cone quantile, for every non-trivial activeSP mask.

    THE QUESTION THIS ANSWERS. Widening the cone buys hit-finding efficiency and
    costs combinatorics, and adding smart-pixel layers tightens the cone for free.
    Neither trade is readable from a covariance: the number that matters is how
    many hit combinations (one cluster per instrumented surface crossed, IL1-IL4
    and, since the disc refit, ID1-ID4) a refit must actually search, and how its
    DISTRIBUTION over tracks moves. A mean is not enough here, because the cost of
    the tail is what sets the hardware budget -- hence a 2D histogram per
    configuration rather than a curve.

    EACH MASK IS A DETECTOR BUILD, NOT AN ALGORITHM SETTING. activeSP is which IT
    layers are INSTRUMENTED with smart pixels. Smart pixels emit cluster data at L1
    latency; a conventional pixel layer is not read out until after an L1 accept. So
    an uninstrumented layer contributes NOTHING to L1 track building of any form --
    not "position but no angle", nothing at all. Measured crossing counts by layer:
    AAAA gives 436/374/296/227, AAII gives 435/373/0/0, IIIA gives 0/0/0/219.

    That means a mask with fewer A's searching fewer layers is not an unfairness in
    the comparison, it IS the trade: instrument less, get less information AND less
    combinatorics. These 15 panels are a cost curve across candidate builds.

    WHICH layers matters as much as HOW MANY, and asymmetrically. L1 is both the
    busiest layer (seed-cone occupancy 1.98 vs 0.82 at L4) and the smallest radius,
    so a build instrumenting only inner layers enters the densest region carrying
    the full untightened OT-seed cone (~308 um). An outer-first build gets
    progressive tightening before it arrives there. Two builds with the same number
    of A's are not interchangeable.

    COMBINATIONS ARE THE COST SIDE ONLY. A build can look cheap because it cannot do
    the job. The third panel therefore carries the viability counterpart -- what
    fraction of tracks even collect enough hits to refit -- and resolution/purity
    per build is still missing and must not be inferred from these histograms.

    The cone widths corroborate the outsideIn ordering: AAAA tightens monotonically
    133.9 / 84.8 / 61.9 / 35.2 um from L4 in to L1, while AAII visits L2 FIRST
    (235.8 um, no update yet) and then L1 (32.6 um). IIIA's only layer, L4, sits at
    133.9 um -- identical to AAAA's L4, which is the check that a first-visited
    layer receives no update in either configuration.
    """
    files = out.get("_inputs")
    if not files:
        return
    # THE SELECTED VARIANTS (--variants), keyed by mask. The full sweep is all 15
    # non-trivial builds; a subset of >= 2 still compares like with like and runs,
    # flagged PARTIAL; one build has nothing to compare against and is skipped.
    vmap = {v.mask: v for v in out["_variants"]}
    if len(vmap) != len(out["_variants"]):
        raise SystemExit("(10) two selected variants share an activeSP mask: "
                         f"{[v.label for v in out['_variants']]}")
    sfx = sorted(vmap)
    if len(sfx) < 2:
        msg = ("not run. It compares detector scenarios and needs one nano that carries the Kalman refit's tables for "
               f"several of them at once (--variants all); this input carries {len(sfx)} "
               f"({', '.join(v.label for v in vmap.values())}). No such nano of the current campaign exists on this "
               "machine, and making one is a new production")
        print(f"   (10) SKIPPED: {msg}")
        out["combination_sweep"] = {"skipped": msg}
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, "(10) combination sweep SKIPPED:\n" + textwrap.fill(msg, 60),
                       fontsize=7, va="center")
        return
    missing = [m for m in SWEEP_ORDER if m not in vmap]
    partial = (f"PARTIAL sweep: {len(sfx)} of {len(SWEEP_ORDER)} builds (missing "
               f"{','.join(missing)})") if missing else ""
    if partial:
        print(f"   (10) {partial}")

    kvals = [NormalDist().inv_cdf(0.5 * (1.0 + q)) for q in SWEEP_Q]
    tabq = [q for q in SWEEP_TABLE_CONES]
    ktab = [NormalDist().inv_cdf(0.5 * (1.0 + q)) for q in tabq]
    # one pass over the join covers plot cones and the wider design cones
    allq = list(SWEEP_Q) + [q for q in tabq if q not in SWEEP_Q]
    allk = kvals + [k for q, k in zip(tabq, ktab) if q not in SWEEP_Q]
    res, per_cfg = {"quantiles": SWEEP_Q, "k_sigma": [float(k) for k in kvals],
                    "table_cones": tabq,
                    "table_k_sigma": [float(k) for k in ktab]}, {}
    n_ev_local = max(int(out.get("n_events", 0)), 1)
    for s in sfx:
        Xv = _variant_crossings(files, vmap[s])
        combos, ntrk, cont, n_have = _combinations_per_track(Xv, K, allk)
        per_cfg[s] = combos
        # the barrel-only count (the pre-disc definition: IL crossings only) and the
        # discs' alone, at the design-table cones
        region = {}
        for reg in REGIONS:
            rm = _region(Xv["layer"], reg)
            if rm.any():
                cr, nr, contr, _ = _combinations_per_track({k_: v_[rm] for k_, v_ in Xv.items()}, K, ktab)
                region[reg] = {"n_tracks": int(nr), "by_cone": {
                    f"{q:.4f}": {"mean": float(cr[k].mean()), "p99": float(np.percentile(cr[k], 99)),
                                 "true_hit_containment": float(contr[k])} for q, k in zip(tabq, ktab)}}
        # Viability: an uninstrumented layer yields no L1 hit at all, so a build can
        # simply run out of hits. Counted from the refit's OWN acceptance rather than
        # from cone occupancy, since that is what it actually kept.
        tk = Xv["event"].astype(np.int64) * (1 << 20) + Xv["trackIdx"].astype(np.int64)
        ut2, inv3 = np.unique(tk, return_inverse=True)
        nacc = np.bincount(inv3, weights=(Xv["hitAccepted"] > 0).astype(float),
                           minlength=len(ut2))
        frac = {f"ge{j}": float((nacc >= j).mean()) for j in (1, 2, 3, 4)}
        res[s] = {"n_tracks": int(ntrk), "frac_tracks_with_hits": frac,
                  "mean_accepted_hits": float(nacc.mean()),
                  "n_crossings_with_true_cluster": int(n_have),
                  # keyed by CONE quantile: each is a different design point
                  "by_cone": {f"{q:.4f}": {
                      "k_sigma": float(k),
                      # RAW SUM over whatever sample ran -- not interpretable on its
                      # own, kept only so the normalised numbers can be rederived.
                      "total_work": float(combos[k].sum()),
                      "combos_per_event": float(combos[k].sum() / max(n_ev_local, 1)),
                      "mean": float(combos[k].mean()),
                      "median": float(np.median(combos[k])),
                      "p99": float(np.percentile(combos[k], 99)),
                      "max": float(combos[k].max()),
                      "true_hit_containment": float(cont[k]),
                  } for q, k in zip(allq, allk)},
                  "median": [float(np.median(combos[k])) for k in kvals],
                  "mean": [float(combos[k].mean()) for k in kvals],
                  "p99": [float(np.percentile(combos[k], 99)) for k in kvals],
                  # p99 ALONE INVERTS THE RANKING and must not be quoted by itself.
                  # At q99 AAAA beats AIII on p99 (12 vs 15) and loses badly on the
                  # deep tail (672 vs 48), because multiplying four layers lets rare
                  # busy tracks produce enormous products. Throughput budget and
                  # worst-case budget disagree here, so both are reported.
                  "p999": [float(np.percentile(combos[k], 99.9)) for k in kvals],
                  "p9999": [float(np.percentile(combos[k], 99.99)) for k in kvals],
                  "max": [float(combos[k].max()) for k in kvals],
                  "total_work": [float(combos[k].sum()) for k in kvals],
                  "by_region": region}
        print(f"   (10) {s}: median combos "
              + "/".join(f"{v:.0f}" for v in res[s]["median"])
              + f"   q99: p99={res[s]['p99'][-1]:.0f} p99.9={res[s]['p999'][-1]:.0f} "
                f"p99.99={res[s]['p9999'][-1]:.0f} max={res[s]['max'][-1]:.0f} "
                f"tot={res[s]['total_work'][-1]:,.0f}"
              + f"   <hits>={res[s]['mean_accepted_hits']:.2f}"
              + f"  >=2hit {100 * frac['ge2']:.0f}%  >=3hit {100 * frac['ge3']:.0f}%")

    # ---- per-configuration 2D histograms -----------------------------------
    ncol = 4
    nrow = int(np.ceil(len(sfx) / ncol))
    f2, axs = plt.subplots(nrow, ncol, figsize=(4.6 * ncol, 3.8 * nrow), squeeze=False)
    vmax = 1
    grids = {}
    for s in sfx:
        g = np.zeros((len(SWEEP_COMBO_EDGES) - 1, len(kvals)))
        for j, k in enumerate(kvals):
            g[:, j] = np.histogram(per_cfg[s][k], bins=SWEEP_COMBO_EDGES)[0]
        grids[s] = g
        vmax = max(vmax, g.max())
    # Clip the shared y-range to the highest OCCUPIED bin. The top edge exists to
    # catch an unbounded tail, but drawn literally it hands most of a log axis to
    # empty space and makes every panel look identical.
    occupied = max((np.flatnonzero(g.sum(axis=1)).max() for g in grids.values()
                    if g.sum() > 0), default=len(SWEEP_COMBO_EDGES) - 2)
    ytop = SWEEP_COMBO_EDGES[min(occupied + 1, len(SWEEP_COMBO_EDGES) - 1)]
    for i, s in enumerate(sfx):
        a = axs[i // ncol][i % ncol]
        mesh = a.pcolormesh(np.arange(len(kvals) + 1), SWEEP_COMBO_EDGES, grids[s],
                            norm=LogNorm(vmin=1, vmax=vmax), cmap="viridis")
        a.set_yscale("log")
        a.set_ylim(1, ytop)
        a.set_xticks(np.arange(len(kvals)) + 0.5)
        a.set_xticklabels([f"{int(q * 100)}" for q in SWEEP_Q], fontsize=7)
        a.set_title(f"activeSP {s}  ({s.count('A')} SP layer"
                    f"{'s' if s.count('A') != 1 else ''})", fontsize=9)
        a.set_xlabel("cone quantile qX [unitless]", fontsize=8)
        a.set_ylabel("combinations per track [count]", fontsize=8)
        f2.colorbar(mesh, ax=a, label="tracks")
    spare = [(i // ncol, i % ncol) for i in range(len(sfx), nrow * ncol)]
    for r_, c_ in spare:
        axs[r_][c_].axis("off")
    if spare:
        # A colour scale and two axis labels do not tell a reader what any of this
        # means, so the legend travels WITH the figure rather than living in a file
        # they may never open.
        a = axs[spare[0][0]][spare[0][1]]
        a.text(0.0, 1.0, _glossary_text(width=52, terms=[
            "activeSP  /  A  /  I", "qX  (cone quantile)", "combinations / track"]),
            transform=a.transAxes, va="top", ha="left", fontsize=5.4, family="monospace")
    f2.suptitle("Cluster combinations per track over the SmartPixels surfaces against the box size, "
                "per detector scenario" + (f"\n{partial}" if partial else ""), y=1.002)
    f2.tight_layout()
    OSU.Pages(out, "spix_combination_sweep").savefig(
        f2, bbox_inches="tight", caption="Retired study. Per detector scenario: the distribution over tracks of the number "
        "of cluster combinations (product over the crossed SmartPixels surfaces of the clusters inside the box), "
        "against the box size.")
    plt.close(f2)

    # ---- summary panels in the omnibus figure -------------------------------
    order = [s for s in SWEEP_ORDER if s in sfx] + [s for s in sfx if s not in SWEEP_ORDER]
    cmap = plt.get_cmap("turbo")
    for a, stat, lab in ((ax_row[0], "total_work", "TOTAL combinations"),
                         (ax_row[1], "max", "worst-case (max)")):
        for i, s in enumerate(order):
            a.plot([q * 100 for q in SWEEP_Q], res[s][stat], marker="osD^vP"[i % 6], ms=4,
                   color=cmap(i / max(len(order) - 1, 1)), label=_build_words(s))
        a.set_yscale("log"); a.set_xlabel("box size: the fraction of own clusters it is sized to hold [%]")
        a.set_ylabel(("combinations summed over all tracks" if stat == "total_work" else "combinations of the worst track")
                     + "  (lower is better)")
        lg = a.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=7.5, title="SmartPixels layers", title_fontsize=7.5)
        lg._omni_keep = True
        ends = [res[s][stat][-1] for s in order]
        OSU.say(a, f"{'Summed over tracks' if stat == 'total_work' else 'For the worst track'}, a box sized for "
                   f"{100 * SWEEP_Q[-1]:.0f} % of own clusters gives {min(ends):.3g} to {max(ends):.3g} cluster combinations, "
                   "depending on the detector scenario",
                RETIRED + "Number of cluster combinations a refit would have to test if it tried every cluster inside "
                "a box around the OT track's projection on every SmartPixels surface it crosses (the product over "
                "the surfaces), against the box size, per detector scenario (named by its SmartPixels layers; in "
                "brackets one letter per layer IL1 to IL4, A = SmartPixels layer). Log scale. The design no "
                "longer tests combinations this way.")
    a = ax_row[2]
    xs = np.arange(len(order))
    for j, mk in ((2, "s"), (3, "^"), (4, "v")):
        a.plot(xs, [res[s]["frac_tracks_with_hits"][f"ge{j}"] for s in order],
               marker=mk, ms=4, label=f"at least {j} accepted clusters")
    a.set_xticks(xs); a.set_xticklabels([_build_words(s) for s in order], rotation=60, ha="right", fontsize=7)
    a.set_xlabel("SmartPixels layers of the detector scenario")
    a.set_ylabel("fraction of tracks  (higher is better)"); a.set_ylim(0, 1.02)
    a.legend()
    g2 = [res[s]["frac_tracks_with_hits"]["ge2"] for s in order]
    OSU.say(a, f"Tracks with at least two accepted clusters: {OSU.span([100 * v for v in g2], '{:.0f}')} % over the "
               "detector scenarios" + (f" ({partial})" if partial else ""),
            RETIRED + "Fraction of tracks whose Kalman refit accepted at least 2, 3 or 4 clusters, per detector "
            "scenario. Read: a scenario with few SmartPixels layers leaves many tracks with too few clusters "
            "to refit.")
    res["variants"] = {s: vmap[s].hit for s in sfx}
    if partial:
        res["partial"] = partial
    _write_sweep_table(res, sfx, out, out.get("n_events", -1))
    out["combination_sweep"] = res
    out["_monitor"]["study10_combination_sweep"] = {
        s: {f"q{100 * float(c):g}": {"mean": d["mean"], "p99": d["p99"],
                                     "containment": d["true_hit_containment"]}
            for c, d in res[s]["by_cone"].items() if float(c) in SWEEP_TABLE_CONES}
        for s in sfx}



# --------------------------------------------------------------------------
# (11) fixed eta-phi bin sizing for a refit-only design
# --------------------------------------------------------------------------
# WHY THE PER-MODULE CONE IS THE WRONG UNIT. A refit-only system never projects to
# a single module. Each eta x phi sector board holds the aggregate clusters its
# region produced, pre-binned in phi and eta, and a track's projection selects
# which bins to read. So the candidate pool is set by the BIN, not by the cone, and
# study (10) is a floor that assumes perfect module targeting.
#
# WHY THE BIN MUST EXCEED THE CONE. The cone is centred on the projection; a fixed
# grid is not. A projection lands at an arbitrary phase within its bin, so the
# desired cluster -- offset from the projection by up to the cone width -- falls in
# a NEIGHBOURING bin whenever the projection sits near an edge. The bin therefore
# has to be inflated relative to the cone, and by how much is an empirical
# question, which is what this study answers.
#
# AND THE CONE IT MUST EXCEED IS THE SEED CONE, not the refit-order one. Binning
# happens BEFORE any refit, so the only uncertainty available is the OT seed
# projection: 308 um at L1 against the refit-order 37 um. Sizing bins against the
# refit cone would be circular and would undersize them by an order of magnitude.
SECTOR_TARGET = 0.99          # required containment of desired clusters
# Bin width as a multiple of the per-layer q99 desired-cluster offset. Capped at 2:
# q99 already fills a large part of a nonant at L1 (92 mrad against 698), so larger
# multiples stop being a grid and become "read the whole sector".
SECTOR_F = [0.25, 0.5, 1.0, 2.0, 4.0]
SECTOR_ANG_NSIG = 3.0         # angle-compatibility cut, in sigma of the ML estimate
# Grid layouts. A single grid gives the projection an arbitrary phase inside its
# bin, so a one-bin read GUARANTEES NOTHING -- a cluster just past the edge sits in
# the neighbour. Storing the same clusters in offset grids (edges of one passing
# through centres of another) lets the track pick the grid whose bin centre its
# projection lands nearest, which is what makes a one-bin read viable at all.
# (label, phi offsets, eta offsets, bins read either side)
# Named for what they DO rather than by an abbreviation. The last field is the
# neighbour RADIUS in bins: 0 reads only the bin the projection landed in, 1 also
# reads every bin touching it, which in two dimensions is a 3x3 block. So
# reads = (2*radius + 1)^2.
SECTOR_GRID_WORDS = {"1grid_1bin": "one grid, read one bin", "1grid_3x3": "one grid, read the bin and its 8 neighbours",
                     "2grid_phi_1bin": "two grids offset in φ (2× storage), read one bin",
                     "4grid_1bin": "four grids offset in φ and η (4× storage), read one bin"}
SECTOR_GRIDS = [
    ("1grid_1bin",      1, 1, 0),   # baseline: one grid, one bin. Guarantees nothing.
    ("1grid_3x3",       1, 1, 1),   # one grid, read the surrounding ring too: 9 reads
    ("2grid_phi_1bin",  2, 1, 0),   # grids offset in phi, 2x storage, 1 read
    ("4grid_1bin",      2, 2, 0),   # grids offset in phi AND eta, 4x storage, 1 read
]


def _helix_project(rinv, phi0, tanl, z0, r):
    """Naive single-shot projection of an L1 track to radius r.

    Validated against 256,876 truth-matched track-cluster pairs: position phi
    residual 2.0 mrad, position z residual 910 um, direction phi residual 14.7 mrad
    and direction cot(theta) residual 0.0190 -- the last two sitting at the sensor's
    own angle resolution (sigma_beta ~ 0.0225), which is what confirms the formulas
    rather than a bug. Note the DIRECTION azimuth turns by TWICE the position
    azimuth (phi0 - 2*asin vs phi0 - asin); using the position form for the
    direction gives 19.3 mrad instead of 14.7.
    """
    half = np.arcsin(np.clip(0.5 * rinv * r, -1.0, 1.0))
    phi_pos = phi0 - half
    small = np.abs(rinv) < 1e-9
    s = np.where(small, r, 2.0 * half / np.where(small, 1.0, rinv))
    z = z0 + tanl * s
    eta = np.arcsinh(z / np.maximum(r, 1e-9))
    return phi_pos, z, eta, phi0 - 2.0 * half


def _helix_project_disc(rinv, phi0, tanl, z0, z):
    """The same naive single-shot projection onto the PLANE z (signed): transverse
    arc s = (z - z0) / tanL, chord radius r = 2 sin(rInv s / 2) / rInv, position
    azimuth phi0 - rInv s / 2, direction azimuth phi0 - rInv s (d0 ignored, as
    _helix_project). Returns (phi_pos, z, eta, phi_dir) like _helix_project."""
    tl = np.where(np.abs(tanl) > 1e-9, tanl, 1e-9)
    s = np.maximum((z - z0) / tl, 0.0)
    half = 0.5 * rinv * s
    small = np.abs(rinv) < 1e-9
    r = np.where(small, s, 2.0 * np.sin(half) / np.where(small, 1.0, rinv))
    eta = np.arcsinh(z / np.maximum(r, 1e-9))
    return phi0 - half, z, eta, phi0 - 2.0 * half


def _project_surface(tr, g, S, nominal):
    """_helix_project (layer: radius `nominal`) or _helix_project_disc (disc: the
    plane at |z| = `nominal` on the side each track heads to) for tracks g."""
    if SPN.is_disc_surface(S):
        z = np.where(tr["tanL"][g] > 0, 1.0, -1.0) * nominal
        return _helix_project_disc(tr["rInv"][g], tr["phi"][g], tr["tanL"][g], tr["z0"][g], z)
    return _helix_project(tr["rInv"][g], tr["phi"][g], tr["tanL"][g], tr["z0"][g], nominal)


def _phase_pick(x, w, ngrid):
    """Choose the offset grid whose bin CENTRE the value lands nearest, and its bin.

    Grid g has edges at (n + g/ngrid)*w. With ngrid=1 the phase is uniform and the
    projection can sit arbitrarily close to an edge, which is exactly why a one-bin
    read cannot guarantee capturing anything. With ngrid=2 the best grid always puts
    the projection within w/4 of a centre.
    """
    ph = x / w
    best_g = np.zeros(len(x), dtype=np.int64)
    best_d = np.full(len(x), np.inf)
    for g in range(ngrid):
        d = np.abs(((ph - g / ngrid) % 1.0) - 0.5)
        take = d < best_d
        best_d = np.where(take, d, best_d)
        best_g = np.where(take, g, best_g)
    ib = np.floor(ph - best_g / ngrid).astype(np.int64)
    return best_g, ib


def _sector_counts(tr, cl, tev, cev, layer, nominal, wphi, weta, gspec, want_c,
                   xl, gil, have_ang):
    """Candidates per crossing, and whether the desired cluster was among them.

    Hash join on the fixed absolute grid rather than a track x cluster outer
    product, which inside one nonant would be ~250M pairs on this sample.

    NO CONE CUT IS APPLIED. The pre-processing runs with zero track knowledge, in
    parallel with OT track finding, so the bin IS the selection: whatever landed in
    the bin is what the refit must test. The only track-dependent step is choosing
    which bin to read.
    """
    _, ngp, nge, ring = gspec   # ring = neighbour radius in bins; reads = (2*ring+1)^2
    csel = cl["surface"] == layer
    if not csel.any():
        return None
    ca = np.flatnonzero(csel)
    phi_p, _, eta_p, phi_dir = _project_surface(tr, slice(None), layer, nominal)
    gp_t, ip_t = _phase_pick(phi_p, wphi, ngp)
    ge_t, ie_t = _phase_pick(eta_p, weta, nge)

    n_x = len(want_c)
    cand = np.zeros(n_x)
    cand_a = np.zeros(n_x)
    cand_ab = np.zeros(n_x)
    found = np.zeros(n_x, bool)
    found_a = np.zeros(n_x, bool)
    found_ab = np.zeros(n_x, bool)

    for gp in range(ngp):
        ipc = np.floor(cl["phi"][ca] / wphi - gp / ngp).astype(np.int64)
        for ge in range(nge):
            iec = np.floor(cl["eta"][ca] / weta - ge / nge).astype(np.int64)
            ck = (cev[ca].astype(np.int64) * 1000003 + ipc) * 1000003 + iec
            o = np.argsort(ck, kind="stable")
            cks, cis = ck[o], ca[o]
            tsel = np.flatnonzero((gp_t == gp) & (ge_t == ge))
            if not len(tsel):
                continue
            for dp in range(-ring, ring + 1):
                for de in range(-ring, ring + 1):
                    tk = ((tev[tsel].astype(np.int64) * 1000003 + ip_t[tsel] + dp)
                          * 1000003 + ie_t[tsel] + de)
                    lo = np.searchsorted(cks, tk, "left")
                    hi = np.searchsorted(cks, tk, "right")
                    n = hi - lo
                    if n.sum() == 0:
                        continue
                    ti = np.repeat(tsel[np.arange(len(tk))], n)
                    ramp = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
                    cj = cis[np.repeat(lo, n) + ramp]
                    # expand track -> that track's crossings on this layer
                    order = np.argsort(gil, kind="stable")
                    gs, xs = gil[order], xl[order]
                    l2 = np.searchsorted(gs, ti, "left")
                    h2 = np.searchsorted(gs, ti, "right")
                    n2 = h2 - l2
                    keep = n2 > 0
                    if not keep.any():
                        continue
                    idx = np.repeat(np.arange(len(ti))[keep], n2[keep])
                    r2 = np.arange(n2[keep].sum()) - np.repeat(
                        np.cumsum(n2[keep]) - n2[keep], n2[keep])
                    xidx = xs[np.repeat(l2[keep], n2[keep]) + r2]
                    cidx = cj[idx]
                    ok_a = np.ones(len(cidx), bool)
                    ok_ab = np.ones(len(cidx), bool)
                    if have_ang:
                        dph = np.abs(_wrap(cl["gphi"][cidx] - phi_dir[ti[idx]]))
                        useA = (cl["sphi"][cidx] > 0) & (cl["gphi"][cidx] > SENTINEL)
                        ok_a = ~useA | (dph < SECTOR_ANG_NSIG * cl["sphi"][cidx])
                        dct = np.abs(cl["gcot"][cidx] - tr["tanL"][ti[idx]])
                        useB = (cl["scot"][cidx] > 0) & (cl["gcot"][cidx] > SENTINEL)
                        ok_ab = ok_a & (~useB | (dct < SECTOR_ANG_NSIG * cl["scot"][cidx]))
                    cand += np.bincount(xidx, minlength=n_x)
                    cand_a += np.bincount(xidx[ok_a], minlength=n_x)
                    cand_ab += np.bincount(xidx[ok_ab], minlength=n_x)
                    hitv = cidx == want_c[xidx]
                    found[xidx[hitv]] = True
                    found_a[xidx[hitv & ok_a]] = True
                    found_ab[xidx[hitv & ok_ab]] = True
    return {"pos": (cand, found), "pos+alpha": (cand_a, found_a),
            "pos+alpha+beta": (cand_ab, found_ab)}


def study_sector_binning(X, K, P, ax_row, out):
    """Fixed eta-phi bin sizing for a refit-only design.

    THE PRE-PROCESSING HAS NO TRACK KNOWLEDGE. It runs in parallel with OT track
    finding and must be finished before any track exists, so the grid is absolute
    and track-independent. The ONLY track-dependent step is a projection choosing
    which bin to read. That means THE BIN IS THE SELECTION -- there is no cone cut
    anywhere in this study, and whatever landed in the bin is what a refit tests.

    BINS MUST EXCEED THE CONE, because the cone is centred on the projection and a
    fixed grid is not. And the relevant cone is the SEED one: binning precedes the
    refit, so only the OT projection exists (308 um at L1, against the refit-order
    37 um). Sizing against the refit cone would be circular.

    DESIRED CLUSTER = the true cluster on the crossing's OWN module, which is what
    the refit wants. An earlier version scored ANY cluster sharing the track's TP,
    which admitted clusters elsewhere in the detector, inflated the L1 q99 offset
    from 92 to 439 mrad, and produced 8e8 combinations per track -- pure artefact.

    DISCS. The same absolute eta-phi grid holds for ID1-ID4: the projection lands
    on the disc's PLANE (the median |z| of its clusters, on the side the track
    heads to) instead of a layer's cylinder, and eta-phi bins are cut the same way
    (eta's sign separates the two sides). The combination count multiplies over
    every instrumented surface the track crosses.
    """
    files = out.get("_inputs")
    if not files:
        return
    tcols = ["rInv", "phi", "tanL", "z0", "pt"]
    T = _concat(files, [f"{REF}_{c}" for c in tcols])
    tpname = _matched_tp_branch(files, out["_variant"])
    MT = _concat(files, [tpname])
    ntr = ak.to_numpy(ak.num(T[f"{REF}_rInv"]))
    tr = {c: ak.to_numpy(ak.flatten(T[f"{REF}_{c}"])) for c in tcols}
    tr["tp"] = ak.to_numpy(ak.flatten(MT[tpname]))
    tev = np.repeat(np.arange(len(ntr)), ntr)
    off = np.concatenate([[0], np.cumsum(ntr)])

    cl = {"surface": K["surface"], "phi": K["globalPhi"],
          "eta": np.arcsinh(K["globalZ"] / np.maximum(K["globalR"], 1e-9)),
          "r": K["globalR"], "z": K["globalZ"], "tpIdx": K["tpIdx"],
          "gphi": K.get("gClPhi"), "gcot": K.get("gClCotTheta"),
          "sphi": K.get("gSigPhi"), "scot": K.get("gSigCotTheta")}
    cev = K["event"]
    have_ang = cl["gphi"] is not None and cl["sphi"] is not None

    xi, ci, _ = join_on_module(X, K)
    is_true = SPN.tp_matched(K["tpIdx"][ci]) & SPN.tp_matched(X["trk_tpIdx"][xi]) & \
              (K["tpIdx"][ci] == X["trk_tpIdx"][xi])
    want_c = np.full(len(X["layer"]), -1, dtype=np.int64)
    want_c[xi[is_true]] = ci[is_true]
    gi = off[X["event"]] + X["trackIdx"].astype(np.int64)

    res = {"target_containment": SECTOR_TARGET, "f_scan": SECTOR_F,
           "grids": [g[0] for g in SECTOR_GRIDS], "layers": {}}
    for L in SURFACES:
        xl = np.flatnonzero((X["layer"] == L) & (want_c >= 0))
        if len(xl) < 200:
            continue
        cj = want_c[xl]
        g = gi[xl]
        disc = SPN.is_disc_surface(L)
        if disc:      # the desired cluster's own plane (signed z), as the cylinder r below
            pp, _, pe, _ = _helix_project_disc(tr["rInv"][g], tr["phi"][g], tr["tanL"][g],
                                               tr["z0"][g], cl["z"][cj])
        else:
            pp, _, pe, _ = _helix_project(tr["rInv"][g], tr["phi"][g], tr["tanL"][g],
                                          tr["z0"][g], cl["r"][cj])
        dphi = np.abs(_wrap(cl["phi"][cj] - pp))
        deta = np.abs(cl["eta"][cj] - pe)
        on = cl["surface"] == L
        res["layers"][L] = {
            "surface": SNAME[L],
            # the nominal surface the grid projection uses: median cluster radius
            # (layer) or median cluster |z| (disc, both sides)
            "nominal": "abs_z_cm" if disc else "r_cm",
            "nominal_cm": float(np.median(np.abs(cl["z"][on]) if disc else cl["r"][on])),
            "n_desired": int(len(cj)),
            "dphi_q68_mrad": float(np.percentile(dphi, 68) * 1e3),
            "dphi_q95_mrad": float(np.percentile(dphi, 95) * 1e3),
            "dphi_q99_mrad": float(np.percentile(dphi, 99) * 1e3),
            "deta_q95": float(np.percentile(deta, 95)),
            "deta_q99": float(np.percentile(deta, 99)),
        }
    if not res["layers"]:
        return

    variants = ["pos", "pos+alpha", "pos+alpha+beta"] if have_ang else ["pos"]
    tk = X["event"].astype(np.int64) * (1 << 20) + X["trackIdx"].astype(np.int64)
    k2 = tk * 32 + X["layer"].astype(np.int64)          # surface codes reach 14
    u2, i2 = np.unique(k2, return_inverse=True)
    ut, it_ = np.unique(u2 // 32, return_inverse=True)
    L1k = min(res["layers"])

    scan = []
    for gspec in SECTOR_GRIDS:
        for f in SECTOR_F:
            cand = {v: np.zeros(len(X["layer"])) for v in variants}
            num = {v: 0 for v in variants}
            den = 0
            for L, d in res["layers"].items():
                wphi = f * d["dphi_q99_mrad"] * 1e-3
                weta = f * d["deta_q99"]
                xl = np.flatnonzero(X["layer"] == L)
                got = _sector_counts(tr, cl, tev, cev, L, d["nominal_cm"], wphi, weta,
                                     gspec, want_c, xl, gi[xl], have_ang)
                if got is None:
                    continue
                dsel = want_c[xl] >= 0
                den += int(dsel.sum())
                for v in variants:
                    c_, fnd = got[v]
                    cand[v] += c_
                    num[v] += int((fnd[xl] & dsel).sum())
            row = {"grid": gspec[0], "n_grids": gspec[1] * gspec[2],
                   "bins_read": (2 * gspec[3] + 1) ** 2, "f": f,
                   "bins_per_nonant_L1": float(
                       2 * np.pi / 9 / (f * res["layers"][L1k]["dphi_q99_mrad"] * 1e-3))}
            for v in variants:
                n_tl = np.bincount(i2, weights=cand[v], minlength=len(u2))
                prod = np.ones(len(ut))
                np.multiply.at(prod, it_, np.maximum(n_tl, 1.0))
                row[f"combos_{v}"] = float(prod.mean())
                row[f"cont_{v}"] = float(num[v] / max(den, 1))
            scan.append(row)
    res["scan"] = scan

    # Pareto front: the only comparison that matters is at MATCHED containment,
    # because any layout can look cheap by being undersized.
    if ax_row is not None:
        styles = {"1grid_1bin": ("o", "-"), "1grid_3x3": ("s", "-"),
                  "2grid_phi_1bin": ("^", "--"), "4grid_1bin": ("D", "--")}
        for a_, v, lab in ((ax_row[0], "pos", "position bin only"),
                           (ax_row[1], "pos+alpha+beta", "bin + both angles")):
            for gname in [g[0] for g in SECTOR_GRIDS]:
                rows = [r for r in scan if r["grid"] == gname]
                if not rows:
                    continue
                mk, ls = styles.get(gname, ("o", "-"))
                a_.plot([100 * r[f"cont_{v}"] for r in rows],
                        [r[f"combos_{v}"] for r in rows],
                        marker=mk, ls=ls, ms=4, label=SECTOR_GRID_WORDS.get(gname, gname))
            a_.set_yscale("log")
            a_.set_xlabel("tracks' own clusters found in the bins read [%]  (higher is better)")
            a_.set_ylabel("cluster combinations per track, mean  (lower is better)")
            a_.legend()
            reach = [r for r in scan if r[f"cont_{v}"] >= SECTOR_TARGET]
            best = min(reach, key=lambda r: r[f"combos_{v}"]) if reach else None
            OSU.say(a_, (f"Fixed η-φ grid, {lab}: the cheapest layout that keeps {OSU.pct(SECTOR_TARGET, 0)} of own clusters is "
                         f"'{SECTOR_GRID_WORDS.get(best['grid'], best['grid'])}', at {best[f'combos_{v}']:.3g} combinations per track"
                         if best else f"Fixed η-φ grid, {lab}: no layout scanned keeps {OSU.pct(SECTOR_TARGET, 0)} of own clusters"),
                    "A design that sorts clusters into a fixed, track-independent η-φ grid before any track exists, "
                    "and then reads the bin the OT track's projection points to: every cluster in the bins read is a "
                    "candidate"
                    + (", here also required to have both angles compatible with the track within "
                       f"{SECTOR_ANG_NSIG:g}σ. " if "alpha" in v else ". ")
                    + "Each curve is one grid layout, each point one bin size (in units of the 99 % offset of the own "
                    "cluster from the projection). x: fraction of crossings whose own cluster is in the bins read; "
                    "y: mean product over the surfaces of the candidates per surface (log scale). Read: layouts "
                    "compare only at equal x; lower right is better. Seeding support, on hold.")
    _write_sector_table(res, out)
    out["sector_binning"] = res
    return res


def _write_sector_table(res, out):
    L1k = min(res["layers"])
    lines = [
        "FIXED eta-phi BIN SIZING for a refit-only design  (the sector bin sizing study)",
        "",
        "  The pre-processing has NO TRACK KNOWLEDGE: it runs in parallel with OT track",
        "  finding and must finish before any track exists. The grid is therefore",
        "  absolute, and THE BIN IS THE SELECTION -- no cone cut is applied anywhere",
        "  here. The only track-dependent step is a projection choosing which bin to",
        "  read, so whatever landed in that bin is what a refit must test.",
        "",
        "  Bins must EXCEED the cone, because the cone is centred on the projection and",
        "  a fixed grid is not. The relevant cone is the SEED one (308 um at L1, not the",
        "  refit-order 37 um): binning precedes the refit, so sizing against the refit",
        "  cone would be circular.",
        "",
        "  desired cluster = the true cluster on the crossing's OWN module, i.e. what the",
        "  refit wants. Its offset from the naive projection:",
        "",
        f"    {'surf':4} {'nominal':>12} {'n':>8} {'dphi q68':>10} {'q95':>9} {'q99':>9}"
        f" {'deta q95':>10} {'q99':>9}",
        "    (nominal = the layer radius r or the disc plane |z| the grid projection uses)",
    ]
    for L, d in sorted(res["layers"].items()):
        nom = f"{'|z|' if d['nominal'] == 'abs_z_cm' else 'r'} {d['nominal_cm']:.2f}cm"
        lines.append(f"    {d['surface']:4} {nom:>12} {d['n_desired']:>8} "
                     f"{d['dphi_q68_mrad']:>9.2f}m {d['dphi_q95_mrad']:>8.2f}m "
                     f"{d['dphi_q99_mrad']:>8.2f}m {d['deta_q95']:>10.5f} {d['deta_q99']:>9.5f}")
    d1 = res["layers"][L1k]
    lines += [
        "",
        f"  HEAVY TAIL, and it sets the design: at {SNAME[L1k]} dphi q95 is "
        f"{d1['dphi_q95_mrad']:.1f} mrad but q99 is {d1['dphi_q99_mrad']:.1f} mrad,",
        f"  a factor {d1['dphi_q99_mrad'] / max(d1['dphi_q95_mrad'], 1e-9):.1f}. "
        "Demanding 99% containment costs that many times the width",
        "  95% would need, and the bin count per nonant falls accordingly.",
        "",
        "  GRID LAYOUTS. One grid gives the projection an arbitrary phase inside its",
        "  bin, so a one-bin read GUARANTEES NOTHING -- a cluster just past the edge is",
        "  in the neighbour. Offset grids (edges of one through centres of another) let",
        "  the track pick the grid whose bin centre it lands nearest, which is what makes",
        "  a one-bin read viable. The cost is storage: clusters are binned n_grids times.",
        "    reads = how many bins are fetched per track per layer. The projection lands",
        "    in ONE bin; a 3x3 layout also reads every bin touching it, recovering the",
        "    case where the projection sat near an edge, at 9x the bandwidth.",
        "",
        "    1grid_1bin       1 grid,  1 read   -- baseline. Guarantees nothing.",
        "    1grid_3x3        1 grid,  9 reads  -- the surrounding ring as well",
        "    2grid_phi_1bin   2 grids, 1 read   -- grids offset in phi only",
        "    4grid_1bin       4 grids, 1 read   -- grids offset in phi AND eta",
        "",
        "  f          = bin width as a multiple of that layer's q99 offset",
        "  bins/nonant= how many bins the L1 grid divides one nonant (698 mrad) into",
        "  ngrid      = how many offset copies of the grid are stored",
        "  reads      = bins fetched per track per layer; see neighbour radius below",
        "  combinations per track = MEAN number a refit must test at that setting",
        "  contain    = MEASURED containment of the desired cluster",
        "  pos        = position bin only.  +a = plus bending-angle (alpha) cut.",
        "  +a+b       = plus longitudinal-angle (beta) cut as well.",
        f"  Angle cuts at {SECTOR_ANG_NSIG:g} sigma of the ML estimate; they are free once",
        "  the cluster has been read out, and they cut candidates without costing bins.",
        "",
        f"  {'grid':<16}{'ngrid':>6}{'reads':>6}{'f':>6}{'bins/nonant':>12} | "
        + "".join(f"{'combinations ' + v:>19}" for v in ("pos", "+a", "+a+b"))
        + " | " + "".join(f"{'contain ' + v:>15}" for v in ("pos", "+a", "+a+b")),
    ]
    vs = ["pos", "pos+alpha", "pos+alpha+beta"]
    for r in res["scan"]:
        lines.append(
            f"  {r['grid']:<16}{r['n_grids']:>6}{r['bins_read']:>6}{r['f']:>6.2f}"
            f"{r['bins_per_nonant_L1']:>12.1f} | "
            + "".join(f"{r.get('combos_' + v, float('nan')):>19.1f}" for v in vs)
            + " | " + "".join(f"{100 * r.get('cont_' + v, float('nan')):>14.1f}%" for v in vs))
    txt = "\n".join(lines)
    p = os.path.join(out["_outdir"], "spix_sector_binning.txt")
    with open(p, "w") as fh:
        fh.write(txt + "\n")
    print("\n" + txt)
    print(f"\n   (11) wrote {p}")



def study_hough_examples(X, K, P, ax_row, out):
    """worked Hough transforms for example TrackingParticles.

    WHAT IS DRAWN. For each (pT, eta) cell one real TP is picked from the file
    and two populations are shown around it: a CONE (legible, shows the signal
    structure) and the full phi SECTOR one processing node would see (honest,
    shows the PU200 background it sits in). Each gets three panels: the r-z
    plane, the r-phi plane, and the r-phi plane again after z0 slicing.

    WHY A CLUSTER IS A SEGMENT, NOT A LINE. Position and direction turn at
    different rates -- phi_p = phi0 - c*r*kappa but phi_d = phi0 - 2*c*r*kappa --
    so a cluster's own angle fixes kappa_hat = (phi_p - phi_d)/(c*r) with
    sigma = sigma(phi_d)/(c*r). The Hough line is drawn dark within 1 sigma of
    that, mid to 3 sigma, faint beyond. Surfaces: IL1 red, IL2 orange, IL3 blue,
    IL4 green; ID1 purple, ID2 brown, ID3 pink, ID4 olive.

    THE r-z PLANE IS THE SAME CONSTRUCTION. z0 = z - r*cot(theta), so a cluster
    is a segment of slope -r there too, and the slope encodes the layer: L1's
    short lever arm makes a nearly flat, tightly-determined z0, L4's a steep and
    loose one. That is the whole reason z0 slicing works, drawn rather than
    asserted.

    ETA COVERAGE IS A RESULT, NOT A PLOTTING PROBLEM. TBPX alone is a barrel:
    measured (barrel-only nanos), the fraction of TPs lighting >=3 layers was
    0.87 at |eta| 0.2-1.0 but 0.21 at 1.4-1.8 and 0.03 above 1.8. The disc
    clusters ID1-ID4 are drawn as well, so the forward cells show what the discs
    add; each page states the pool's fraction reaching >= 3 and >= 4 SURFACES
    (barrel + disc). The disc angles are the emulator's (an effective-incidence
    mapping of a BARREL PixelAV response, no disc-orientation simulation): their
    bands are provisional.

    THE TP PER CELL IS THE TYPICAL ONE, NOT THE BEST ONE -- the median-ranked
    candidate by (n_layers, n_clusters). An earlier version took the argmax, which
    cherry-picked the rare 4-layer survivor at high |eta| and made the panels look
    as though seeding worked there. It also admitted 1-layer TPs to the pool, since
    requiring >=2 layers pre-selects away the very loss these panels exist to show.
    Each page states its pool's acceptance (fraction reaching >=3 and 4 layers)
    independently of which TP was drawn, so the acceptance claim does not rest on
    the single example.

    THE ANGLE SIGMAS ARE THE STORED ONES and sigGlobalClusterCotTheta is known to
    be ~21% optimistic (the z0 resolution study), so the bands here are correspondingly tight.
    They are also drawn from a truth angle that neglects multiple scattering --
    see the CIRCULAR note in study (7).
    """
    need = ("globalR", "globalZ", "globalPhi", "gClPhi", "gClCotTheta",
            "gSigPhi", "gSigCotTheta", "tpGClPhi", "tpGClCotTheta")
    if not all(k in K for k in need):
        print("   (8) SKIPPED: cluster table lacks the global-frame columns")
        out["hough_examples"] = {"skipped": "no global-frame columns"}
        for a in ax_row:
            a.axis("off")
        return

    # ---- per-TP aggregates, fully vectorised -------------------------------
    M = _ttc()
    ok = SPN.tp_matched(K["tpIdx"]) & (K["tpGClPhi"] > SENTINEL) & (K["tpGClCotTheta"] > SENTINEL)
    ukey, inv = np.unique(M.tp_key(K["event"][ok], K["tpIdx"][ok]), return_inverse=True)
    cnt = np.bincount(inv).astype(float)
    # surfaces reached per TP (bit i = SURFACES[i])
    sbit = np.zeros(32, np.int64)
    sbit[list(SURFACES)] = 1 << np.arange(len(SURFACES))
    laymask = np.zeros(len(ukey), dtype=np.int64)
    np.bitwise_or.at(laymask, inv, sbit[K["surface"][ok].astype(np.int64)])
    nlay = sum(((laymask >> i) & 1) for i in range(len(SURFACES)))

    r_ok = K["globalR"][ok]
    half = _half_turn(K["globalPhi"][ok], K["tpGClPhi"][ok])
    kap = np.sin(half) / (C_BEND * r_ok)
    phi0 = _wrap(K["globalPhi"][ok] + half)
    # NOTE z0 here is NOT trustworthy: globalClusterCotTheta is -localCotBeta,
    # not dz/dr (see doc section 4a retraction). Kept only so the r-z panels can
    # be drawn as BLOCKED rather than silently wrong.
    z0 = K["globalZ"][ok] - r_ok * K["tpGClCotTheta"][ok]

    def mean_by(v):
        return np.bincount(inv, weights=v) / cnt

    def median_by(v):
        """Per-TP median. A MEAN is unusable for kappa: a cluster at small r has
        kappa bounded only by 1/(C*r) ~ 60, so a single bad one (secondary,
        merged cluster, broken pi convention) drags the mean by an order of
        magnitude -- which is exactly what put the truth marker at kappa = -2.7
        for a 2.5 GeV track before this was fixed."""
        order = np.lexsort((v, inv))
        vs, gs = v[order], inv[order]
        g = np.arange(len(cnt))
        lo = np.searchsorted(gs, g, "left")
        return vs[lo + (np.searchsorted(gs, g, "right") - lo) // 2]
    tp_pt = median_by(K["tpPt"][ok])
    tp_cot = median_by(K["tpGClCotTheta"][ok])
    tp_eta = np.arcsinh(tp_cot)
    tp_z0 = median_by(z0)
    # kappa's SIGN cannot be taken from the direction columns: their orientation
    # convention varies per module, so (phi_p - phi_d) is sometimes the small bend
    # and sometimes pi minus it, with either sign. |kappa| = 1/tpPt is exact from
    # truth; take the sign from how the POSITION azimuth turns with radius, since
    # phi_p = phi0 - asin(C*r*kappa) means dphi_p/dr < 0 for kappa > 0.
    rc, phi_c = K["globalR"][ok], K["globalPhi"][ok]
    ref = np.arctan2(np.bincount(inv, weights=np.sin(phi_c)),
                     np.bincount(inv, weights=np.cos(phi_c)))     # circular mean
    phi_rel = _wrap(phi_c - ref[inv])                             # wrap-safe residual
    cov = (np.bincount(inv, weights=rc * phi_rel)
           - np.bincount(inv, weights=rc) * np.bincount(inv, weights=phi_rel) / cnt)
    tp_kap = np.where(cov > 0, -1.0, 1.0) / np.maximum(tp_pt, 1e-6)
    # phi0 is circular: average via unit vectors
    tp_phi0 = np.arctan2(mean_by(np.sin(phi0)), mean_by(np.cos(phi0)))
    tp_ev, tp_idx = M.tp_key_parts(ukey)

    clu_eta = np.arcsinh(K["globalZ"] / np.maximum(K["globalR"], 1e-6))
    res, pages = {"cells": {}}, []

    for pt_t in HOUGH_PT_POINTS:
        for eta_t in HOUGH_ETA_POINTS:
            cell = f"pt{pt_t:g}_eta{eta_t:g}"
            # nlay >= 1, NOT >= 2: requiring two layers already pre-selects away
            # the acceptance loss these panels exist to show.
            cand = (np.abs(np.abs(tp_eta) - eta_t) < 0.15) & \
                   (np.abs(np.log(np.maximum(tp_pt, 1e-6) / pt_t)) < np.log(1.3)) & (nlay >= 1)
            if not cand.any():
                res["cells"][cell] = {"found": False,
                                      "reason": "no TP within (dEta<0.15, pT within 30%)"}
                pages.append((cell, None))
                continue
            # TYPICAL, not best. Taking the argmax over (nlay, cnt) cherry-picks the
            # rare 4-layer survivor at high |eta| and hides the barrel acceptance
            # collapse -- the panel then shows an algorithm working on a track that
            # almost no track in that cell resembles. The median-ranked candidate is
            # what a track at this (pT, eta) actually looks like.
            order = np.lexsort((cnt[cand], nlay[cand]))
            idx = np.flatnonzero(cand)[order[len(order) // 2]]
            pool_ge3 = float((nlay[cand] >= 3).mean())
            pool_ge4 = float((nlay[cand] >= 4).mean())
            truth = {"phi0": tp_phi0[idx], "kap": tp_kap[idx],
                     "z0": tp_z0[idx], "cot": tp_cot[idx]}
            ev = tp_ev[idx]
            same_ev = K["event"] == ev
            dphi = _wrap(K["globalPhi"] - tp_phi0[idx])
            cone = same_ev & (np.abs(dphi) < CONE_DPHI) & \
                   (np.abs(clu_eta - tp_eta[idx]) < CONE_DETA)
            sect = same_ev & (np.abs(dphi) < 0.5 * SECTOR_DPHI)
            if sect.sum() > SECTOR_DRAW_CAP:      # keep the figure finite
                keep = np.zeros(sect.sum(), bool)
                keep[np.random.default_rng(0).choice(sect.sum(), SECTOR_DRAW_CAP, False)] = True
                si = np.flatnonzero(sect); sect = np.zeros_like(sect); sect[si[keep]] = True
            res["cells"][cell] = {
                "found": True, "event": int(ev), "tpIdx": int(tp_idx[idx]),
                "tp_pt": float(tp_pt[idx]), "tp_eta": float(tp_eta[idx]),
                "n_surfaces": int(nlay[idx]), "n_clusters_tp": int(cnt[idx]),
                "n_cone": int(cone.sum()), "n_sector": int(sect.sum()),
                "n_candidate_tps": int(cand.sum()),
                "selection": "median-ranked by (n_surfaces, n_clusters) -- TYPICAL, not best",
                # the acceptance statement for this cell, independent of which TP
                # happened to be drawn; surfaces = IL1-IL4 and ID1-ID4
                "pool_frac_ge3_surfaces": pool_ge3, "pool_frac_ge4_surfaces": pool_ge4}
            pages.append((cell, (idx, truth, cone, sect)))

    # ---- render -------------------------------------------------------------
    with OSU.Pages(out, "spix_hough_examples") as pdf:
        for cell, payload in pages[:HOUGH_PAGES]:
            fig, axs = plt.subplots(2, 3, figsize=(16.5, 9))
            if payload is None:
                for a in axs.ravel():
                    a.axis("off")
                axs[0][1].text(0.5, 0.5, f"{cell}\n\nno TrackingParticle found\n"
                               "(no TP with a cluster on IL1-IL4 / ID1-ID4 in this cell)",
                               ha="center", va="center", fontsize=13)
            else:
                idx, truth, cone, sect = payload
                kmax = max(0.6, 1.6 * abs(truth["kap"]))
                for row, (sel, nm, rast) in enumerate(
                        ((cone, "cone", False), (sect, "phi sector", True))):
                    zpred = K["globalZ"][sel] - K["globalR"][sel] * K["gClCotTheta"][sel]
                    zsig = K["globalR"][sel] * np.maximum(K["gSigCotTheta"][sel], 1e-9)
                    sel_sliced = np.zeros_like(sel)
                    sel_sliced[np.flatnonzero(sel)[
                        np.abs(zpred - truth["z0"]) < Z0_SLICE_NSIG * zsig]] = True

                    a = axs[row][0]
                    _draw_hough(a, sel, K, truth["cot"] - 0.5, truth["cot"] + 0.5, "rz", truth, rast)
                    a.axhline(truth["z0"], color="k", lw=0.8, ls="--")
                    a.plot(truth["cot"], truth["z0"], "k*", ms=11, zorder=5)
                    a.set_ylim(truth["z0"] - 15, truth["z0"] + 15)
                    a.set_xlabel(r"$\cot\theta$ [unitless]"); a.set_ylabel(r"$z_0$ [cm]")
                    a.set_title(f"{nm}: r-z plane ({int(sel.sum())} clusters)", fontsize=9)

                    for col, (s, lab) in enumerate(((sel, "all"),
                                                    (sel_sliced, "in $z_0$ slice")), 1):
                        a = axs[row][col]
                        _draw_hough(a, s, K, -kmax, kmax, "rphi", truth, rast)
                        if nlay[idx] >= 2:
                            a.plot(truth["kap"], 0.0, "k*", ms=11, zorder=5)
                            a.axvline(truth["kap"], color="k", lw=0.6, ls=":")
                        else:
                            # one layer: the curvature SIGN comes from how the position
                            # azimuth turns with radius, which a single cluster cannot
                            # give. Show |kappa| = 1/pT on both sides instead of
                            # planting a star at an arbitrary sign.
                            for sgn in (-1.0, 1.0):
                                a.axvline(sgn * abs(truth["kap"]), color="k", lw=0.6, ls=":")
                        a.set_ylim(-0.30, 0.30)
                        a.set_xlabel(r"$q/p_T$ [GeV$^{-1}$]")
                        a.set_ylabel(r"$\phi_0 - \phi_0^{\rm true}$ [rad]")
                        a.set_title(f"{nm}: r-$\\phi$, {lab} ({int(s.sum())})", fontsize=9)
                    for a in axs[row]:
                        a.grid(alpha=.25)
                c = res["cells"][cell]
                fig.suptitle(f"{cell}   |   TYPICAL TP: $p_T$={c['tp_pt']:.2f} GeV, "
                             f"$\\eta$={c['tp_eta']:+.2f}, {c['n_surfaces']} surfaces   |   "
                             f"pool of {c['n_candidate_tps']}: "
                             f"{c['pool_frac_ge3_surfaces']*100:.0f}% reach $\\geq$3 surfaces, "
                             f"{c['pool_frac_ge4_surfaces']*100:.0f}% $\\geq$4\n"
                             f"{SURFACE_COLOR_TEXT}; "
                             f"shade = 1/3$\\sigma$ of the cluster's own angle", fontsize=10)
            fig.tight_layout()
            pdf.savefig(fig, dpi=110, caption=f"Hough pictures around one typical particle of the cell {cell} (pT in GeV, η): the "
                        "r-z plane (each cluster a line in cot θ and z0) and the r-φ plane (each cluster a line in "
                        "charge/pT and φ0), for the clusters in the particle's neighbourhood and for those left "
                        "after the z0 requirement. Star: the true particle. An illustration, not a measurement.")
            plt.close(fig)
    res["n_pages"] = len(pages)
    res["n_cells_found"] = sum(1 for v in res["cells"].values() if v.get("found"))
    print(f"   (8) {len(pages)} cells, {res['n_cells_found']} with a TP")

    # inline: one representative cell, before and after z0 slicing
    shown = next((c for c in ("pt2_eta0.4", "pt2_eta0", "pt5_eta0.4")
                  if res["cells"].get(c, {}).get("found")), None)
    if shown:
        idx, truth, cone, sect = dict(pages)[shown]
        kmax = max(0.6, 1.6 * abs(truth["kap"]))
        zp = K["globalZ"][cone] - K["globalR"][cone] * K["gClCotTheta"][cone]
        zs = K["globalR"][cone] * np.maximum(K["gSigCotTheta"][cone], 1e-9)
        sl = np.zeros_like(cone)
        sl[np.flatnonzero(cone)[np.abs(zp - truth["z0"]) < Z0_SLICE_NSIG * zs]] = True
        ptv, etav = shown[2:].split("_eta")
        n_all, n_sl = int(cone.sum()), int(sl.sum())
        for a, (s, sliced) in zip(ax_row, ((cone, False), (sl, True))):
            _draw_hough(a, s, K, -kmax, kmax, "rphi", truth, False)
            a.plot(truth["kap"], 0.0, "*", color=OSU.INK, ms=11, zorder=5)
            a.set_ylim(-0.30, 0.30)
            a.set_xlabel("charge / pT [1/GeV]"); a.set_ylabel("φ0 minus the true particle's φ0 [rad]")
            OSU.say(a, (f"One {ptv} GeV particle at η {etav}: {n_all} barrel clusters lie in its neighbourhood, each a line "
                        "of the track parameters it allows" if not sliced else
                        f"The same particle after requiring a compatible z0: {n_sl} of the {n_all} clusters remain"),
                    "Hough picture of one example particle (star: its true charge/pT, at φ0 difference 0). Each line is "
                    "one SmartPixels barrel cluster near the particle's path: the (charge/pT, φ0) values of the "
                    "tracks that pass through the cluster's position; a cluster with a usable direction is drawn "
                    f"with a band from its angle. Colours: {SURFACE_COLOR_TEXT.split(';')[0]}. "
                    + ("All clusters in the neighbourhood. " if not sliced else
                       f"Only clusters whose own z0 estimate (position and longitudinal direction) is within "
                       f"{Z0_SLICE_NSIG:g}σ of the particle's z0. ")
                    + "Read: a seed is a place where lines of several layers cross; the star sits on such a crossing, "
                    "and the other crossings are the combinations a seeder has to reject. An illustration, not a "
                    "measurement.")
    else:
        for a in ax_row:
            a.axis("off")
    out["hough_examples"] = res


def study_seed_mode_confusion(X, K, P, ax_row, out):
    """What does each seeding mode LOSE relative to the others, IT and OT?

    A per-seed efficiency cannot answer this. Two seeds that recover the SAME
    TrackingParticles and two that are perfectly complementary give identical
    per-seed numbers; only the overlap of the recovered SETS separates them. That
    is exactly how the union of the two IT pair seeds (0.907) beats the IT
    triplet alone (0.882) even though the triplet beats EITHER pair in EVERY d0
    band -- the pairs fail on different tracks.

    Reported as   M[i][j] = |found_i AND found_j| / |found_j|,
    the fraction of what column j finds that row i also finds. Diagonal is 1 by
    construction; a low off-diagonal says row i misses much of what column j
    carries. Absolute lost counts go to the side table, because a fraction
    without a count hides whether 5 or 5000 tracks are at stake.

    Each column is normalised by ITS OWN mode's finds, so IT and OT sit in one
    matrix despite different notions of findable (IT: a cluster on all three
    layers; OT: a stub on both seed layers and one projection layer).

    BARREL-ONLY BY DESIGN: the seeders it runs (tracklet_topology_cost IT_CONFIGS:
    the L1L2L3 / L2L3L4 barrel triplets and doublets; OT barrel seeds) implement
    no disc seed (the disc seed menu, mem smartpixels-disc-seeding-design, is
    designed, not implemented), so it is given the barrel clusters only
    (barrel_view: the seeders key on the layer, which is 0 on a disc).
    """
    M = _ttc()
    K = barrel_view(K)

    need = ("globalR", "globalZ", "globalPhi", "gClPhi", "gClCotTheta",
            "gSigPhi", "gSigCotTheta", "sigY", "tpIdx", "tpPt", "tp_d0",
            "clHasAlpha", "clHasBeta", "clLocalCotAlpha", "clLocalCotBeta")
    if any(c not in K for c in need):
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.5, 0.5, "seed-mode confusion: input lacks\n"
                       + ", ".join(c for c in need if c not in K),
                       ha="center", va="center", fontsize=9)
        out["seed_mode_confusion"] = {"skipped": [c for c in need if c not in K]}
        return

    D = {"layer": K["layer"], "globalR": K["globalR"], "globalZ": K["globalZ"],
         "globalPhi": K["globalPhi"], "globalClusterPhi": K["gClPhi"],
         "globalClusterCotTheta": K["gClCotTheta"],
         "sigGlobalClusterPhi": K["gSigPhi"],
         "sigGlobalClusterCotTheta": K["gSigCotTheta"], "sigY": K["sigY"],
         "tpIdx": K["tpIdx"], "tpPt": K["tpPt"], "tp_d0": K["tp_d0"], "event": K["event"],
         # the flags + angles the seeder's direction_usable gate reads
         "hasAlpha": K["clHasAlpha"], "hasBeta": K["clHasBeta"],
         "localCotAlpha": K["clLocalCotAlpha"], "localCotBeta": K["clLocalCotBeta"]}
    M.set_limits(M.triplets_for_budget(out.get("_seed_budget_gb", M.DEFAULT_PAIR_BUDGET_GB)),
                 min(out.get("_seed_rss_gb", 6.0), M.SAFE_RSS_FRAC * M.PHYS_RAM_GB))
    PTMIN = 2.0
    ti = M.build_tp_index(D)
    Q = M.it_prepare(D, None)
    allidx = np.arange(len(D["layer"]))
    found, findable = {}, {}
    for cname, cfg in M.IT_CONFIGS.items():
        jobs = [((la, lb), lc, False) for (la, lb), lc in cfg["pairs"]]
        jobs.append((cfg["triplet"][:2], cfg["triplet"][2], True))
        for (la, lb), lc, disp in jobs:
            lbl = f"IT {cname} " + ("triplet" if disp else f"L{la}L{lb}>L{lc}")
            try:
                o = M.it_pair_seed(D, Q, allidx, la, lb, lc, PTMIN, True, disp, 0.0)
            except M.TooWide:
                continue
            if "_trip" in o:
                ga, gb, gc = o["_trip"]
                found[lbl] = M.recovered_keys(D, ga, gb, gc)
                # IT findable: a TP above ptmin with a cluster on all three
                # layers of this configuration. Same for all seeds of a config.
                findable[lbl] = M.findable_keys(D, la, lb, lc, PTMIN)
    # OT, from the same files (not under --max-events: the OT loader reads them whole)
    try:
        srcs = out.get("_inputs") or []
        if srcs and MAX_EVENTS is None:
            O, onev, have = M.load_ot(",".join(srcs), None)
            if "tpIdx" in have:
                cal = M.calibrate_ot_bend(",".join(srcs), None)
                base = np.arange(len(O["layer"]))
                base = base[O["eta"][base] <= M.ETA_MATCHED]
                for sname, S in M.OT_SEEDS.items():
                    if S["disc"]:
                        continue
                    oo = M.ot_seed_cost(O, base, sname, PTMIN, False, cal, M.ETA_MATCHED)
                    fk = oo.get("_found_keys")
                    if fk is not None and len(fk):
                        found[f"OT {sname}"] = fk
                        findable[f"OT {sname}"] = oo.get(
                            "_findable_keys", np.empty(0, np.int64))
    except Exception as exc:                      # OT is a bonus, not a blocker
        print(f"    seed-mode confusion: OT skipped ({type(exc).__name__}: {exc})")

    labels = sorted(found, key=lambda t: (not t.startswith("IT"), t))
    if len(labels) < 2:
        for a in ax_row:
            a.axis("off")
        return
    # Build the per-TP d0/pT table from build_tp_index, which selects matched TPs.
    # An earlier revision keyed on np.maximum(TP link, 0), which folded EVERY noise
    # cluster onto real TP index 0 and corrupts that TP's d0 and pT in every
    # event -- it inflated the |d0| > 500 um count for one seed from ~96 to 455.
    uk, tpd0, tppt = ti["key"], ti["d0"], ti["pt"]
    # RESTRICT EVERY MODE TO pT >= PTMIN. A seed recovers sub-threshold
    # TrackingParticles too -- the gates are not sharp -- and measured, 8,037 of
    # one seed's 81,870 recovered TPs are outside its own findable set, 3,438 of
    # them sitting above d0 = 500 um. Left in, they inflate the inclusive and d0
    # facets while falling outside every pT facet, so the two sets of facets stop
    # describing the same population and neither reconciles with the cost model's
    # efficiency, which counts findable TPs above threshold only.
    inband = uk[tppt >= PTMIN]
    found = {k: np.intersect1d(v, inband, assume_unique=True)
             for k, v in found.items()}
    findable = {k: np.intersect1d(np.unique(v), inband, assume_unique=True)
                for k, v in findable.items()}

    def restrict(lo, hi, arr):
        sel = uk[(arr >= lo) & (arr < hi)]
        return ({k: np.intersect1d(v, sel, assume_unique=True) for k, v in found.items()},
                {k: np.intersect1d(v, sel, assume_unique=True) for k, v in findable.items()})

    facets = {"inclusive": (found, findable)}
    for nm, lo, hi in (("|d0|<100um", 0.0, 100e-4), ("|d0| 100-500um", 100e-4, 500e-4),
                       ("|d0|>500um", 500e-4, 1e9)):
        facets[nm] = restrict(lo, hi, tpd0)
    for nm, lo, hi in (("pT 2-5", 2.0, 5.0), ("pT 5-10", 5.0, 10.0),
                       ("pT 10-20", 10.0, 20.0), ("pT 20+", 20.0, 1e9)):
        facets[nm] = restrict(lo, hi, tppt)

    res, mats = {}, {}
    for fn, (fd, fa) in facets.items():
        n = len(labels)
        frac = np.full((n, n), np.nan); lost = np.zeros((n, n), np.int64)
        for j, lj in enumerate(labels):
            fj = fd[lj]
            for i, li in enumerate(labels):
                both = len(np.intersect1d(fd[li], fj, assume_unique=True))
                frac[i, j] = both / len(fj) if len(fj) else np.nan
                lost[i, j] = len(fj) - both
        mats[fn] = (frac, lost)
        res[fn] = {"n_found": {l: int(len(fd[l])) for l in labels},
                   # DENOMINATOR, per mode and per facet. A recovered count
                   # without the findable count it came from cannot be compared
                   # between modes, because IT and OT do not share a definition
                   # of findable and the bands hold different populations.
                   "n_findable": {l: int(len(fa.get(l, ()))) for l in labels},
                   "efficiency": {l: (len(fd[l]) / len(fa[l])
                                      if len(fa.get(l, ())) else None)
                                  for l in labels},
                   "frac": frac.tolist(), "lost": lost.tolist()}
    out["seed_mode_confusion"] = {"labels": labels, "pt_min": PTMIN, "facets": res}

    short = [_seed_words(l) for l in labels]
    group = [l.split()[1] if l.startswith("IT") else "OT" for l in labels]
    same = np.array([[a == b and i != j for j, b in enumerate(group)] for i, a in enumerate(group)])
    other = np.array([[a != b for b in group] for a in group])
    for ax, fn, word in zip(ax_row, ("inclusive", "|d0|>500um", "pT 20+"),
                            (f"All particles with pT ≥ {PTMIN:g} GeV", "Displaced particles (|d0| > 500 µm)",
                             "Particles with pT > 20 GeV")):
        frac = mats[fn][0]
        nmax = max(res[fn]["n_found"].values()) if res[fn]["n_found"] else 0
        _draw_confusion(ax, frac, short)
        OSU.say(ax, f"{word}: a particle found by one seed type is also found by another of the same three layers in "
                    f"{OSU.span(100 * frac[same], '{:.0f}')} % of cases, and by one of the other three layers in "
                    f"{OSU.span(100 * frac[other], '{:.0f}')} %" if same.any() and other.any() else
                    f"{word}: overlap between the seed types",
                f"Overlap of the IT-only seed types (barrel only, cuts as in the seed census, pT ≥ {PTMIN:g} GeV). "
                "Each cell: of the particles found by the seed type of its column, the fraction also found by the "
                f"seed type of its line. Selection: {word[0].lower() + word[1:]}; the largest seed type found {nmax:,} of them"
                + (", so single cells rest on a handful of particles" if nmax < 100 else "") + ". 'pair A+B, then C': "
                "a seed from clusters on two layers, confirmed on the third; 'triplet': all three at once. Read: a "
                "low cell is a seed type that recovers particles the other misses, which is what a second seed in "
                "a menu is for.")
    _confusion_side_artifacts(out, labels, mats, res)


def _seed_words(label):
    """'IT L1L2L3 L1L2>L3' -> 'pair IL1+IL2, then IL3'; 'IT L1L2L3 triplet' -> 'triplet IL1+IL2+IL3'."""
    if not label.startswith("IT "):
        return label.replace("OT ", "OT stubs ")
    _, layers, kind = label.split()
    il = lambda t: "+".join("I" + t[i:i + 2] for i in range(0, len(t), 2))      # noqa: E731
    if kind == "triplet":
        return "triplet " + il(layers)
    pair, third = kind.split(">")
    return f"pair {il(pair)}, then I{third}"


def _draw_confusion(ax, frac, short):
    """Sequential single hue, light->dark: this encodes magnitude, not identity."""
    from matplotlib.colors import LinearSegmentedColormap
    BLUE = ["#cde2fb", "#b7d3f6", "#9ec5f4", "#86b6ef", "#6da7ec", "#5598e7",
            "#3987e5", "#2a78d6", "#256abf", "#1c5cab", "#184f95", "#104281", "#0d366b"]
    cmap = LinearSegmentedColormap.from_list("seq_blue", BLUE)
    n = len(short)
    ax.imshow(frac, cmap=cmap, vmin=0.0, vmax=1.0, aspect="equal")
    ax.set_xticks(range(n)); ax.set_yticks(range(n))
    ax.set_xticklabels(short, rotation=40, ha="right", fontsize=7)
    ax.set_yticklabels(short, fontsize=7)
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    for i in range(n):
        for j in range(n):
            if np.isnan(frac[i, j]):
                continue
            ax.text(j, i, f"{frac[i,j]:.2f}".lstrip("0"), ha="center", va="center",
                    fontsize=7.5, color=("#fcfcfb" if frac[i, j] > 0.62 else "#0b0b0b"))
    ax.set_xlabel("particles found by this seed type")
    ax.set_ylabel("fraction also found by this seed type")


def _confusion_side_artifacts(out, labels, mats, res):
    """All eight facets as their own figure, plus the absolute lost counts."""
    import matplotlib.pyplot as _plt
    od = out.get("_outdir", ".")
    short = [_seed_words(l) for l in labels]
    names = list(mats)
    ncol = 4; nrow = int(np.ceil(len(names) / ncol))
    f2, axs = _plt.subplots(nrow, ncol, figsize=(4.3 * ncol, 4.1 * nrow),
                            facecolor="#fcfcfb", squeeze=False)
    for ax, fn in zip(axs.ravel(), names):
        _draw_confusion(ax, mats[fn][0], short)
        ax.set_title(f"{fn} (largest seed type: {max(res[fn]['n_found'].values()) if res[fn]['n_found'] else 0:,} particles)")
    for ax in axs.ravel()[len(names):]:
        ax.axis("off")
    f2.suptitle("Overlap of the seed types: of the particles found by the column's seed type, the fraction also "
                "found by the line's", fontsize=11)
    f2.tight_layout()
    OSU.Pages(out, "spix_seed_mode_confusion").savefig(
        f2, facecolor="#fcfcfb", bbox_inches="tight",
        caption="The overlap of the IT-only seed types in eight selections of particles: all, three ranges of |d0| and "
        "four of pT. A low cell is a seed type that finds particles the other misses. Selections with few "
        "particles (see each panel's count) rest on a handful of cases.")
    _plt.close(f2)
    t = os.path.join(od, "spix_seed_mode_confusion.txt")
    with open(t, "w") as fh:
        for fn in names:
            frac, lost = mats[fn]
            fh.write(f"=== {fn}\n")
            fh.write(f"{'mode':<28}{'found':>11}{'findable':>11}{'eff':>8}\n")
            for l in labels:
                nfo = res[fn]["n_found"][l]; nfa = res[fn]["n_findable"][l]
                e = res[fn]["efficiency"][l]
                fh.write(f"{l:<28}{nfo:>11,d}{nfa:>11,d}"
                         + (f"{e:>8.3f}\n" if e is not None else f"{'-':>8}\n"))
            fh.write(f"\nABSOLUTE TPs found by COLUMN but missed by ROW\n")
            fh.write(f"{'':<28}" + "".join(f"{s[:10]:>11}" for s in short) + "\n")
            for i, l in enumerate(labels):
                fh.write(f"{l:<28}" + "".join(f"{lost[i,k]:>11,d}"
                                              for k in range(len(labels))) + "\n")
            fh.write("\n")
    print(f"    wrote {t}")


SEED_COMPOSITION_CHUNK_EV = 10   # events per seeding pass in study (13)


def study_seed_composition(X, K, P, ax_row, out):
    """Can the doublets be aimed at what the TRIPLET misses, in parallel?

    In L1L2L3 the triplet alone reaches 0.882 and the doublets 0.861 / 0.860,
    but all three together reach 0.923 -- so the doublets are largely REDUNDANT
    with the triplet while paying full combinatorial cost. The obvious fix,
    running the triplet first and letting the doublets see only the clusters it
    did not consume, SERIALISES the two and spends latency a trigger does not
    have. So the restriction must be evaluable from the doublet's OWN pair.

    MEASURED, where the triplet actually fails. Its misses concentrate at
    |kappa| in 0.40-0.50, i.e. pT just above threshold, where the three-point
    solve's own sigma(kappa) ~ 0.022 scatters tracks across its |kappa| <=
    kappa_max cut. The doublets recover 74.8% of the misses there against
    0.34-0.43 in every other kappa band, so 76% of their entire non-redundant
    value sits in one band holding 34% of the findable population.

    The regions where the triplet fails for OTHER reasons are not targetable:
    at |cot theta| > 3 or |z0| > 15 cm the doublets fail alongside it, recovering
    0.05 and 0.008 of its misses.

    So the variant scanned here is a LOWER gate on the doublet's own |kappa| --
    equivalently an UPPER pT bound -- which turns the doublets into pure
    threshold-recovery seeds that run concurrently with the triplet.

    BARREL-ONLY BY DESIGN: the seeders it runs (tracklet_topology_cost IT_CONFIGS:
    the L1L2L3 / L2L3L4 barrel triplets and doublets; OT barrel seeds) implement
    no disc seed (the disc seed menu, mem smartpixels-disc-seeding-design, is
    designed, not implemented), so it is given the barrel clusters only
    (barrel_view: the seeders key on the layer, which is 0 on a disc).
    """
    K = barrel_view(K)
    import importlib.util as _ilu
    _p = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "tracklet_topology_cost.py")
    _sp = _ilu.spec_from_file_location("_ttc2", _p)
    M = _ilu.module_from_spec(_sp); _sp.loader.exec_module(M)
    need = ("globalR", "globalZ", "globalPhi", "gClPhi", "gClCotTheta",
            "gSigPhi", "gSigCotTheta", "sigY", "tpIdx", "tpPt",
            "clHasAlpha", "clHasBeta", "clLocalCotAlpha", "clLocalCotBeta")
    if any(c not in K for c in need):
        for a in ax_row:
            a.axis("off")
        out["seed_composition"] = {"skipped": [c for c in need if c not in K]}
        return
    D = {"layer": K["layer"], "globalR": K["globalR"], "globalZ": K["globalZ"],
         "globalPhi": K["globalPhi"], "globalClusterPhi": K["gClPhi"],
         "globalClusterCotTheta": K["gClCotTheta"],
         "sigGlobalClusterPhi": K["gSigPhi"],
         "sigGlobalClusterCotTheta": K["gSigCotTheta"], "sigY": K["sigY"],
         "tpIdx": K["tpIdx"], "tpPt": K["tpPt"], "event": K["event"],
         # the flags + angles the seeder's direction_usable gate reads
         "hasAlpha": K["clHasAlpha"], "hasBeta": K["clHasBeta"],
         "localCotAlpha": K["clLocalCotAlpha"], "localCotBeta": K["clLocalCotBeta"]}
    M.set_limits(M.triplets_for_budget(out.get("_seed_budget_gb", M.DEFAULT_PAIR_BUDGET_GB)),
                 min(out.get("_seed_rss_gb", 6.0), M.SAFE_RSS_FRAC * M.PHYS_RAM_GB))
    PTMIN = 2.0
    KMINS = (0.0, 0.25, 0.30, 0.35, 0.40, 0.45)
    Q = M.it_prepare(D, None)
    nev = int(D["event"].max()) + 1 if len(D["event"]) else 1
    COST = ("tracklets", "match_cand", "tracks_to_fit")
    # EVENT BATCHES. One pass over 100 PU200 events exceeds the seeder's candidate
    # ceiling (TooWide), so seed SEED_COMPOSITION_CHUNK_EV events at a time, summing
    # costs and uniting recovered TP keys. Candidates never pair across events (the
    # pair keys carry the event), so efficiencies are unchanged; costs move at the
    # 1e-5 level (measured, 10 events, batches of 3 vs one pass) because the
    # seeder's z0 "wildcard" routing depends on the batch's widest sigma(z0).
    chunks = [np.flatnonzero((D["event"] >= e0) & (D["event"] < e0 + SEED_COMPOSITION_CHUNK_EV))
              for e0 in range(0, nev, SEED_COMPOSITION_CHUNK_EV)]

    def seed(la, lb, lc, displaced, kmin=0.0):
        cost, keys = dict.fromkeys(COST, 0.0), [np.empty(0, np.int64)]
        for idx in chunks:
            o = M.it_pair_seed(D, Q, idx, la, lb, lc, PTMIN, True, displaced, 0.0, kap_min=kmin)
            for c in COST:
                cost[c] += float(o.get(c, 0))
            if "_trip" in o:
                keys.append(M.recovered_keys(D, *o["_trip"]))
        return cost, np.unique(np.concatenate(keys))
    res = {}
    for cname, cfg in M.IT_CONFIGS.items():
        (pa, la_), (pb, lb_) = cfg["pairs"]
        tri = cfg["triplet"]
        fk = M.findable_keys(D, tri[0], tri[1], tri[2], PTMIN)
        cost_t, kt = seed(tri[0], tri[1], tri[2], True)
        ct = {c: cost_t[c] / nev for c in COST}
        scan = []
        for kmin in KMINS:
            cost_a, ka = seed(pa[0], pa[1], la_, False, kmin)
            cost_b, kb = seed(pb[0], pb[1], lb_, False, kmin)
            uni = np.unique(np.concatenate([kt, ka, kb]))
            scan.append({"kap_min": kmin,
                         "pt_max": (None if kmin == 0 else 1.0 / kmin),
                         "eff_union": float(np.isin(fk, uni).mean()),
                         "beyond_triplet": int(len(np.setdiff1d(np.union1d(ka, kb), kt))),
                         "cost": {c: (cost_a[c] + cost_b[c]) / nev for c in COST}})
        res[cname] = {"n_findable": int(len(fk)), "n_events": nev,
                      "eff_triplet": float(np.isin(fk, kt).mean()),
                      "triplet_cost": ct, "scan": scan}
    out["seed_composition"] = {"pt_min": PTMIN, "configs": res}
    _draw_composition(ax_row, res)
    _composition_side_table(out, res)


def _draw_composition(ax_row, res):
    """The pair seeds' value beyond the triplet, as their own |q/pT| lower bound (an upper pT bound) is raised."""
    C = [OSU.C_FIT, OSU.C_CORR]
    names = list(res)
    word = {cn: "layers " + ", ".join("I" + cn[i:i + 2] for i in range(0, len(cn), 2)) for cn in names}
    what = ("IT-only seeds, barrel only. A seed set is the triplet of three layers plus its two pair seeds (two "
            "clusters, confirmed on the third layer). The pair seeds are restricted to low pT by a lower bound on "
            "their own |charge/pT| (0.35/GeV keeps pairs below 2.9 GeV), which is where the triplet loses particles: "
            "its curvature estimate scatters tracks across its own pT threshold. ")
    first = res[names[0]]
    gate = next((r for r in first["scan"] if abs(r["kap_min"] - 0.35) < 1e-6), first["scan"][-1])
    base = first["scan"][0]
    ax = ax_row[0]
    for ci, cn in enumerate(names):
        e = res[cn]
        x = [r["cost"]["match_cand"] / 1e3 for r in e["scan"]]
        y = [r["eff_union"] for r in e["scan"]]
        ax.plot(x, y, "-o", color=C[ci], ms=5, lw=2, label=f"{word[cn]}: triplet + pairs", zorder=3)
        for r, xx, yy in zip(e["scan"], x, y):
            if r["kap_min"] in (0.0, 0.35, 0.45):
                ax.annotate("no bound" if r["kap_min"] == 0 else f"pT < {1 / r['kap_min']:.1f} GeV", (xx, yy), fontsize=7,
                            xytext=(4, -10), textcoords="offset points", color=OSU.INK2)
        ax.axhline(e["eff_triplet"], color=C[ci], lw=1.2, ls=":", label=f"{word[cn]}: triplet alone")
    ax.set_xlabel("pair-seed candidates per event [thousands]  (lower is better)")
    ax.set_ylabel("particles found by the triplet or a pair  (higher is better)")
    ax.legend()
    OSU.say(ax, f"Keeping only pairs below 2.9 GeV cuts the pair candidates from {base['cost']['match_cand'] / 1e3:,.0f} to "
                f"{gate['cost']['match_cand'] / 1e3:,.0f} thousand per event and the efficiency from {OSU.pct(base['eff_union'])} "
                f"to {OSU.pct(gate['eff_union'])} ({word[names[0]]}; triplet alone {OSU.pct(first['eff_triplet'])})",
            what + "Each point is one bound; x: pair-seed candidates per event that go to the confirmation step; y: "
            "fraction of findable particles found by the triplet or either pair. Dotted: the triplet alone. Cuts "
            "as in the seed census. Read: how much of the pairs' cost can be dropped before the efficiency they "
            "add is lost.")

    ax = ax_row[1]
    for ci, cn in enumerate(names):
        e = res[cn]
        b0 = e["scan"][0]
        ax.plot([r["cost"]["match_cand"] / b0["cost"]["match_cand"] for r in e["scan"]],
                [r["eff_union"] / b0["eff_union"] for r in e["scan"]],
                "-o", color=C[ci], ms=5, lw=2, label=word[cn], zorder=3)
    ax.axhline(1.0, color=OSU.INK2, lw=0.9, ls="--")
    ax.set_xlabel("pair-seed candidates relative to no bound")
    ax.set_ylabel("efficiency relative to no bound")
    ax.legend()
    OSU.say(ax, f"At {OSU.pct(gate['cost']['match_cand'] / base['cost']['match_cand'], 0)} of the pair candidates the seed set keeps "
                f"{OSU.pct(gate['eff_union'] / base['eff_union'])} of its efficiency ({word[names[0]]}, pairs below 2.9 GeV)",
            what + "The same scan as the previous figure, both axes divided by their value with no bound, so the two "
            "seed sets can be compared. Read: a curve that stays near 1 while x falls is cost removed for free.")

    ax = ax_row[2]
    w = 0.38
    xs = np.arange(len(res[names[0]]["scan"]))
    for ci, cn in enumerate(names):
        ax.bar(xs + ci * w, [r["beyond_triplet"] for r in res[cn]["scan"]], w, color=C[ci], label=word[cn])
    ax.set_xticks(xs + w / 2)
    ax.set_xticklabels([("no bound" if r["kap_min"] == 0 else f"< {1 / r['kap_min']:.1f}") for r in res[names[0]]["scan"]])
    ax.set_xlabel("pT bound on the pair seeds [GeV]")
    ax.set_ylabel("particles found by a pair and not by the triplet [count]  (higher is better)")
    ax.grid(False, axis="x"); ax.legend()
    OSU.say(ax, f"With pairs below 2.9 GeV, {gate['beyond_triplet']:,} of the {base['beyond_triplet']:,} particles that only "
                f"the pairs find are kept ({word[names[0]]})",
            what + "Count of particles found by a pair seed and missed by the triplet of the same layers, per bound. "
            "Read: what the pairs add that the triplet does not already give, and how much of it survives each "
            "bound. Counts are for the events read, not per event.")


def _composition_side_table(out, res):
    p = os.path.join(out.get("_outdir", "."), "spix_seed_composition.txt")
    with open(p, "w") as fh:
        fh.write("Doublets aimed at the triplet's failure band, running in PARALLEL.\n"
                 "The gate is a lower bound on the doublet's own |kappa|, i.e. an\n"
                 "UPPER pT bound, so it needs nothing from the triplet.\n\n")
        for cn, e in res.items():
            fh.write(f"=== {cn}  findable {e['n_findable']:,} over {e['n_events']} events\n")
            fh.write(f"  triplet alone: eff {e['eff_triplet']:.4f}, "
                     f"to-fit/ev {e['triplet_cost']['tracks_to_fit']:,.0f}\n")
            fh.write(f"  {'|kap|min':>9}{'pT<=':>8}{'union eff':>11}{'beyond':>9}"
                     f"{'pairs/ev':>11}{'cand/ev':>11}{'fit/ev':>9}{'cost rel':>10}\n")
            b = e["scan"][0]["cost"]["match_cand"]
            for r in e["scan"]:
                pt = "none" if r["pt_max"] is None else f"{r['pt_max']:.1f}"
                fh.write(f"  {r['kap_min']:>9.2f}{pt:>8}{r['eff_union']:>11.4f}"
                         f"{r['beyond_triplet']:>9,d}{r['cost']['tracklets']:>11,.0f}"
                         f"{r['cost']['match_cand']:>11,.0f}"
                         f"{r['cost']['tracks_to_fit']:>9,.0f}"
                         f"{r['cost']['match_cand']/b:>9.2f}x\n")
            fh.write("\n")
    print(f"    wrote {p}")


# ---- (15) seed menus per SmartPixels build ---------------------------------
SEED_MENU_MASKS = ["AAAA", "AAAI", "AAIA", "AIAA", "IAAA", "AAII", "AIAI",
                   "AIIA", "IAAI", "IAIA", "IIAA", "AIII", "IAII", "IIAI", "IIIA"]
IL_OF = {0: 1, 1: 2, 2: 3, 3: 4}
OT_BARREL = (11, 12, 13, 14, 15, 16)


def study_seed_menu_by_build(X, K, P, ax_row, out):
    """Which seed menu does each SmartPixels build support, and how good is it?

    activeSP says which IT layers are INSTRUMENTED. An uninstrumented layer emits
    nothing at L1 -- not position without angle, nothing -- so it cannot appear in
    a seed at all. A 1010 build (AIAI) therefore has exactly one IT-only doublet,
    IL1+IL3, and it can only project to OT layers, because IL2 and IL4 do not
    exist for it. The OT is always the standard full barrel.

    Ranking seeds by cost answers the wrong question: the cheapest eight may all
    recover the same TrackingParticles. So each build's menu is composed GREEDILY
    BY MARGINAL GAIN -- best single seed, then whichever raises the union most --
    and the table reports what each entry uniquely adds, not merely what it finds.

    A build's seeds follow only into ITS OWN surfaces (active IT layers + OT), so
    the census runs one entry per seed and build -- forming and projecting each
    seed once -- and each build's menu is composed from its own entries
    (C["builds"]).

    BARREL-ONLY BY DESIGN: the census (tp_findability) enumerates the barrel IT +
    OT barrel seeds only (seed_arity.enumerate_seeds over IL layers); a mask's
    disc IDk is instrumented with ILk but no disc seed exists to use it yet.
    """
    import importlib.util as _ilu
    _here = os.path.dirname(os.path.abspath(__file__))

    def _mod(name):
        sp = _ilu.spec_from_file_location("_" + name,
                                          os.path.join(_here, name + ".py"))
        m = _ilu.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m
    TF = _mod("tp_findability")
    SA = _mod("seed_arity")
    M = TF.M
    # THIS STUDY STREAMS; the rest of the omnibus does not. load() concatenates
    # every input up front with no event cap, which is fine for one 100-event
    # file and tens of GB across ten, so the census gets its own input spec and
    # the full ttbar set is passed here rather than to -i.
    spec = ",".join(OSU.expand_inputs((out.get("_menu_inputs") or "").split(",")) or out.get("_inputs") or [])
    if not spec:
        for a in ax_row:
            a.axis("off")
        out["seed_menu_by_build"] = {"skipped": "needs _inputs"}
        return
    PTMIN = float(out.get("_menu_ptmin", 2.0))
    NEV = int(out.get("_menu_nev", 100))
    # CHUNKED AND CACHED. Every seed is run once per chunk of events and reduced
    # immediately to a per-TrackingParticle bitmap, so the thousand-event set
    # never needs the whole unified IT+OT table (5.2 GB) or a cache of every
    # seed's recovered key set in memory at once. The shards are keyed on the
    # inputs, so a rerun of this study is a load, not a recomputation.
    try:
        C = TF.build(spec, NEV, PTMIN, list(TF.ALL_LAYERS), 2,
                     int(out.get("_menu_chunk", 16)),
                     out.get("_menu_cache", os.path.join(_here, "cache")),
                     out.get("_menu_cache_mode", "auto"),
                     masks=SEED_MENU_MASKS,
                     budget_gb=float(out.get("_menu_budget_gb", 0.4)),
                     rss_gb=float(out.get("_menu_rss_gb", 8.0)),
                     export_tracks=int(out.get("_menu_export_tracks", 0)), cuts_open=True)
    except Exception as exc:
        for a in ax_row:
            a.axis("off")
        out["seed_menu_by_build"] = {"skipped": f"{type(exc).__name__}: {exc}"}
        return
    nev = max(C["n_events"], 1)
    rmed = {int(k): float(v) for k, v in C["calibration"]["r_median"].items()}
    above = C["pt"] >= PTMIN

    def on_layer(L):
        return (C["hit_it"] if L <= 4 else C["hit_ot"]) & np.uint8(
            1 << ((L - 1) if L <= 4 else (L - 11))) != 0
    ON = {L: on_layer(L) for L in (1, 2, 3, 4) + OT_BARREL}
    # Per-seed recovered sets, as boolean masks over the census rather than key
    # arrays: the greedy composition is then a popcount of (mask & ~have) instead
    # of an np.setdiff1d over 1e5-element int64 arrays, which is what let the
    # composition stay cheap once the census grew to millions of TPs. Keyed by
    # census ENTRY: a seed in two builds is two entries.
    FOUND, COST = {}, {}
    for i, sd in enumerate(C["seeds"]):
        c = C["counters"].get(i, {})
        if c.get("infeasible"):
            continue
        m = TF.seed_mask(C, i)
        if not m.any():
            continue
        q = C["qual"].get(i, np.zeros((0, 5), np.float32))
        FOUND[i] = m
        COST[i] = {"cand": c.get("cand", 0.0) / nev,
                   "arity": sd.arity, "note": C["seed_notes"][i],
                   "nlayer": c.get("nlayer_sum", 0.0) / max(c.get("fit", 1.0), 1.0),
                   "fit": c.get("fit", 0.0) / nev,
                   "fake": 1.0 - c.get("trip_true", 0.0) / max(c.get("trip", 0.0), 1.0),
                   # POST-FIT, from the KF emulation: columns are
                   # (dkappa, dd0, dcot, dz0, nhit), not the old
                   # seed-level (dkappa, dcot, dz0).
                   "sig_kappa": TF.robust_sigma(q[:, 0]),
                   "sig_d0_cm": TF.robust_sigma(q[:, 1]),
                   "sig_cot": TF.robust_sigma(q[:, 2]),
                   "sig_z0_cm": TF.robust_sigma(q[:, 3]),
                   "mean_nhit": float(q[:, 4].mean()) if len(q) else float("nan")}
    if not FOUND:
        for a in ax_row:
            a.axis("off")
        out["seed_menu_by_build"] = {"skipped": "no viable seeds"}
        return
    # TWO PASSES. The common denominator is every TP that ANY seed of ANY build
    # recovers. A per-build denominator -- "TPs some seed of this build found" --
    # is self-referential and makes builds incomparable: it scored a one-layer
    # build (AIII, 0.915) above the fully instrumented one (AAAA, 0.909), an
    # artefact of the crippled build being graded on its own reduced reach.
    DEN = np.zeros(len(C["key"]), bool)
    for m in FOUND.values():
        DEN |= m
    n_den = int(DEN.sum())

    builds = {}
    for mask in SEED_MENU_MASKS:
        il = [IL_OF[i] for i, ch in enumerate(mask) if ch == "A"]
        layers = il + list(OT_BARREL)
        found, cost = {}, {}
        # PER BUILD, including arity: which seeds exist depends on which IT
        # layers are instrumented, and the locality rule that governs mixed
        # seeds is anchored on the OUTERMOST instrumented IT layer, so a build's
        # seed list is not a subset of a richer build's. Tags are unique within
        # a build's menu.
        for i in C["builds"].get(mask, []):
            sd = C["seeds"][i]
            la, lb = sd.layers[0], sd.layers[1]
            if la not in ON or lb not in ON:          # a disc seed of the census: this study is barrel only
                continue
            if float((above & ON[la] & ON[lb]).sum()) / nev < 20.0:
                continue
            if i in FOUND:
                found[sd.tag], cost[sd.tag] = FOUND[i], COST[i]
        if not found:
            builds[mask] = {"n_seeds": 0}
            continue

        def compose(weighted):
            """Greedy menu. weighted=False maximises marginal TPs; True maximises
            marginal TPs PER CANDIDATE, which is what a cost-limited system wants
            and which demotes seeds that buy a few hundred tracks for 1e6
            candidates."""
            m, hv, pl = [], np.zeros(len(C["key"]), bool), dict(found)
            while pl and len(m) < 8:
                gains = {t: int((pl[t] & ~hv).sum()) for t in pl}

                def score(t):
                    return (gains[t] / max(cost[t]["cand"], 1.0) if weighted
                            else gains[t])
                best = max(pl, key=score)
                if gains[best] <= 0:
                    break
                hv |= pl.pop(best)
                m.append({"seed": best, "marginal_tps": gains[best],
                          "cum_eff": float(hv.sum() / max(n_den, 1)),
                          "marg_per_kcand": 1e3 * gains[best]
                                            / max(cost[best]["cand"], 1.0),
                          **cost[best]})
            return m
        menu = compose(False)
        menu_cost = compose(True)
        builds[mask] = {"n_seeds": len(found), "denominator": n_den,
                        "n_it_layers": len(il), "it_layers": [SA.NAME[L] for L in il],
                        "menu": menu, "menu_cost_weighted": menu_cost,
                        "eff_3_cost_weighted": (menu_cost[2]["cum_eff"]
                                                if len(menu_cost) > 2 else 0.0),
                        "cand_3_cost_weighted": sum(m["cand"] for m in menu_cost[:3]),
                        "eff_3": menu[2]["cum_eff"] if len(menu) > 2 else
                                 (menu[-1]["cum_eff"] if menu else 0.0),
                        "cand_3": sum(m["cand"] for m in menu[:3])}
    out["seed_menu_by_build"] = {"n_events": nev, "pt_min": PTMIN, "angle_cuts": "cuts open (no calibrated cut set)",
                                 "inputs": spec,
                                 "n_tp_census": int(len(C["key"])),
                                 "n_seeds_run": len(C["seed_tags"]),
                                 "cache_dir": C["cache_dir"], "builds": builds}
    _draw_menu_by_build(ax_row, builds)
    _menu_by_build_table(out, builds)


def _build_words(mask):
    """'AIAI' -> 'IL1+IL3 (AIAI)': the barrel layers that are SmartPixels layers in this detector scenario."""
    return "+".join(f"IL{i + 1}" for i, c in enumerate(mask) if c == "A") + f" ({mask})"


def _draw_menu_by_build(ax_row, builds):
    """The seed menus of the detector scenarios: every scenario named and legible (colour = number of SmartPixels
    layers, marker = the scenario within that number; one legend beside the axes, sorted by what the menu reaches)."""
    ok = {k: v for k, v in builds.items() if v.get("menu")}
    if not ok:
        for a in ax_row:
            a.axis("off")
        return
    C = {4: OSU.C_FIT, 3: OSU.C_ALT, 2: OSU.C_CORR, 1: OSU.C_6}
    MARK = "osD^vP"
    final = {k: ok[k]["menu"][-1]["cum_eff"] for k in ok}
    order = sorted(ok, key=lambda k: -final[k])
    rank_in_group = {k: sum(ok[j]["n_it_layers"] == ok[k]["n_it_layers"] for j in order[:order.index(k)]) for k in order}
    mk = {k: MARK[rank_in_group[k] % len(MARK)] for k in order}
    nmax = max(len(ok[k]["menu"]) for k in ok)
    by_n = lambda n, v: OSU.span([100 * v[k] for k in ok if ok[k]["n_it_layers"] == n], "{:.0f}")      # noqa: E731
    what = ("Seed menus per detector scenario, barrel only; a seed uses the scenario's SmartPixels layers and the OT "
            "barrel layers. A scenario is named by its SmartPixels layers; "
            "in brackets its four letters for IL1 to IL4 (A: a SmartPixels layer; I: not, so it gives the trigger "
            "nothing and cannot be in a seed). A menu is built greedily: the best single seed type, then the one "
            "that adds most particles. Efficiency: fraction of findable particles with pT ≥ 2 GeV found by at least "
            "one seed of the menu. CUTS OPEN: no calibrated cut set, so candidate counts are upper bounds; a "
            "few-event indication, not a measurement. ")
    ax = ax_row[0]
    for k in order:
        b = ok[k]
        y = [m["cum_eff"] for m in b["menu"]]
        ax.plot(range(1, len(y) + 1), y, marker=mk[k], ms=5, lw=1.4, color=C[b["n_it_layers"]],
                label=f"{_build_words(k)}: {OSU.pct(final[k])}")
    ax.set_xlabel("seed types in the menu"); ax.set_xticks(range(1, nmax + 1))
    ax.set_ylabel("particles found by at least one seed  (higher is better)")
    lg = ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=7.5, title="SmartPixels layers: efficiency of the full menu",
                   title_fontsize=7.5)
    lg._omni_keep = True
    OSU.say(ax, f"All 15 detector scenarios: the full menu finds {by_n(4, final)} % of particles with four SmartPixels "
                f"layers, {by_n(3, final)} % with three, {by_n(2, final)} % with two and {by_n(1, final)} % with one",
            what + "x: number of seed types in the menu; y: the menu's efficiency. Colour: number of SmartPixels "
            "layers (blue 4, green 3, orange 2, red 1); the legend lists every scenario with the efficiency of its "
            "full menu, best first. Read: the first two or three seed types carry almost all of a menu's reach, "
            "and the scenarios differ by a few points, not by factors.")
    ax = ax_row[1]
    e3 = {k: ok[k]["eff_3"] for k in ok}
    o3 = sorted(ok, key=lambda k: e3[k])
    ys = np.arange(len(o3))
    ax.barh(ys, [e3[k] for k in o3], color=[C[ok[k]["n_it_layers"]] for k in o3], height=0.72)
    for y_, k in zip(ys, o3):
        ax.text(e3[k] + 0.004, y_, OSU.pct(e3[k]), va="center", fontsize=7.5, color=OSU.INK2)
    ax.set_yticks(ys); ax.set_yticklabels([_build_words(k) for k in o3], fontsize=7.5)
    ax.set_xlabel("particles found by the best three seed types  (higher is better)")
    ax.set_xlim(0, 1.12 * max(e3.values())); ax.grid(False, axis="y")
    OSU.say(ax, f"With three seed types: {_build_words(o3[-1])} reaches {OSU.pct(e3[o3[-1]])}, the lowest scenario "
                f"({_build_words(o3[0])}) {OSU.pct(e3[o3[0]])}",
            what + "The efficiency of each scenario's first three seed types, sorted; colour: number of SmartPixels "
            "layers (blue 4, green 3, orange 2, red 1). Read: which layers a three-seed menu most needs.")
    ax = ax_row[2]
    for k in order:
        b = ok[k]
        ax.scatter(b["cand_3"], b["eff_3"], s=48, marker=mk[k], color=C[b["n_it_layers"]], edgecolor=OSU.SURFACE, lw=0.8,
                   zorder=3, label=_build_words(k))
        ax.annotate(k, (b["cand_3"], b["eff_3"]), fontsize=7, xytext=(5, 3), textcoords="offset points", color=OSU.INK2)
    ax.set_xscale("log")
    ax.set_xlabel("seed candidates per event, best three seed types  (lower is better)")
    ax.set_ylabel("particles found by those three  (higher is better)")
    lg = ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=7.5, title="SmartPixels layers", title_fontsize=7.5)
    lg._omni_keep = True
    cheap = min(ok, key=lambda k: ok[k]["cand_3"])
    dear = max(ok, key=lambda k: ok[k]["cand_3"])
    OSU.say(ax, f"The three-seed menus cost from {ok[cheap]['cand_3'] / 1e6:.0f} million ({_build_words(cheap)}) to "
                f"{ok[dear]['cand_3'] / 1e6:.0f} million ({_build_words(dear)}) candidates per event for {OSU.span([100 * v for v in e3.values()], '{:.0f}')} % efficiency",
            what + "Each point is one scenario: x, the seed candidates per event its first three seed types form "
            "(log scale); y, their efficiency. Upper left is better. Read: the cost spans more than a decade "
            "while the efficiency moves by a few points, so the choice of layers is first a cost question; with "
            "the cuts open the absolute counts are upper bounds.")


def _menu_by_build_table(out, builds):
    p = os.path.join(out.get("_outdir", "."), "spix_seed_menu_by_build.txt")
    with open(p, "w") as fh:
        fh.write("Seed menu per SmartPixels build. activeSP mask: A = instrumented,\n"
                 "I = not. An uninstrumented IT layer emits nothing at L1 and cannot\n"
                 "appear in a seed. The OT is always the standard full barrel.\n"
                 "Menus are composed greedily by MARGINAL gain, not by cost.\n\n")
        for mask, b in builds.items():
            if not b.get("menu"):
                fh.write(f"=== {mask}: no viable seeds\n\n")
                continue
            fh.write(f"=== {mask}   IT layers {','.join(b['it_layers']) or 'none'}"
                     f"   {b['n_seeds']} viable seeds   denominator {b['denominator']:,}\n")
            for lbl, key in (("greedy by MARGINAL GAIN", "menu"),
                             ("greedy by MARGINAL GAIN PER CANDIDATE", "menu_cost_weighted")):
                fh.write(f"  -- {lbl}\n")
                fh.write(f"  {'#':>2} {'seed':<18}{'marginal':>10}{'cum eff':>9}"
                         f"{'marg/kcand':>12}{'cand/ev':>11}{'fit/ev':>8}{'fake':>7}"
                         f"{'ar':>4}{'nlay':>6}{'sig(kap)':>10}{'sig(d0)um':>11}"
                         f"{'sig(z0)um':>11}{'sig(cot)':>10}\n")
                for i, m in enumerate(b.get(key, []), 1):
                    um = lambda k: (m.get(k, float("nan")) * 1e4
                                    if m.get(k, float("nan")) == m.get(k, float("nan"))
                                    else float("nan"))
                    fh.write(f"  {i:>2} {m['seed']:<18}{m['marginal_tps']:>10,d}"
                             f"{m['cum_eff']:>9.3f}"
                             f"{m.get('marg_per_kcand', float('nan')):>12.1f}"
                             f"{m['cand']:>11,.0f}{m['fit']:>8,.0f}{m['fake']:>7.3f}"
                             f"{m.get('arity', 0):>4d}{m.get('nlayer', float('nan')):>6.1f}"
                             f"{m.get('sig_kappa', float('nan')):>10.4f}"
                             f"{um('sig_d0_cm'):>11,.0f}{um('sig_z0_cm'):>11,.0f}"
                             f"{m.get('sig_cot', float('nan')):>10.4f}\n")
                fh.write("\n")
            fh.write("  marg/kcand = marginal TPs per 1000 candidate triplets per event.\n"
                     "  nhit and the sigmas are POST-FIT, from the 5-parameter KF\n"
                     "  emulation of the OT track finder run on the seed's clusters\n"
                     "  plus one projected hit per remaining layer -- not the seed's\n"
                     "  own three points. Following the projections is worth ~2x on\n"
                     "  sigma(kappa), so the seed-level number was pessimistic.\n\n")
    print(f"    wrote {p}")


# ---------------------------------------------------------------------------
# SECTIONS. The studies fall into four questions, and the figure is now grouped
# and banner-labelled by them rather than being one undifferentiated stack. Each
# entry is (title, function, n_panels, scope); a section is a title plus a one-line
# statement of what the section is for, printed on the figure and in the log.
# SCOPE: VARIANT studies read one refit variant's crossings (X, P, its tables) and
# run once per selected variant; SHARED studies read only the variant-independent
# inputs (clusters, OT tracks, TPs) or, like the sweep (10), all selected variants
# at once, and run once.
# ---------------------------------------------------------------------------
# ---- the two IT-only L1L2L3 designs, named so they cannot be conflated -------
# BASELINE DOUBLETS   triplet + L1L2->L3 + L2L3->L1, both doublets ungated.
#                     Union 0.9231, doublet cost 17,683 candidate triplets/event.
# RECOVERY DOUBLETS   the same three seeds, but each doublet carries a lower gate
#                     on its OWN |kappa| (>= 0.35, i.e. pT <= 2.9 GeV), aiming it
#                     at the band where the triplet fails. Union 0.9185 for 0.35x
#                     the doublet cost. Runs in PARALLEL with the triplet.
# L2L3L4 is retained in the JSON for the record but the design focus is L1L2L3.
IT_DESIGNS = {"baseline doublets": 0.0, "recovery doublets": 0.35}


ITOT_EVENTS = 40             # default event cap of the IT+OT seeding study (it peaked at 6.7 GB on 100 events)


def study_combined_it_ot(X, K, P, ax_row, out):
    """A combined IT+OT tracker: which seeds, and what does projection cost?

    Everything so far treated IT and OT as separate systems joined only at the
    fit. If instead one system seeds, projects and fits across both, the seed
    choice changes, because the two subsystems are complementary in a very
    specific way. MEASURED on truth-matched pairs, 1000 PU200 ttbar events:

      seed pair        dr [cm]   sigma(kappa)   sigma(z0)
      IT L1 + IT L2       3.1       0.0306         73 um     <- best z0
      IT L2 + IT L3       4.3       0.0170        109 um
      IT L3 + OT L1      14.4       0.0093        550 um
      IT L4 + OT L2      22.7       0.0074        550 um
      OT L1 + OT L2      12.5       0.0085      2,483 um     <- best kappa, worst z0

    The IT buys LONGITUDINAL precision -- z0 extrapolates from a short radius and
    its clusters are finely segmented in z -- while a long lever arm buys
    CURVATURE precision. A mixed IT+OT pair also nearly eliminates the d0
    problem: kappa_bias falls from 10.34 per cm (IT L1L2) to 0.49 (IT L4+OT L1),
    so at d0 = 500 um the curvature slack is 5% of kappa_max instead of 103%.

    The projection cost then separates into the WORK (objects inside the
    3-sigma z road, which is what the search actually scans) and the BACKGROUND
    that survives the joint phi-and-z window. The real hit is present by
    construction, so the second number is fakes per projection, not track length.

    BARREL-ONLY BY DESIGN: the seed pairs and target layers are the IT barrel
    layers and the OT barrel (M.load_flat + it_barrel_codes keep IL1-IL4 only); a
    disc seed pair (ID + OT disk) is designed, not implemented.
    """
    M = _ttc()
    srcs = out.get("_inputs") or []
    need = ("globalR", "globalZ", "globalPhi", "tpIdx", "tpPt")
    cap = int(out.get("_itot_nev") or ITOT_EVENTS)       # its own cap: the pair tables grow fast with the events read
    if not srcs or any(c not in K for c in need):
        for a in ax_row:
            a.axis("off")
        out["combined_it_ot"] = {"skipped": "needs _inputs and IT truth columns"}
        return
    PT, NSIG = 2.0, 3.0
    src = ",".join(srcs)
    try:
        I, nev, _ = M.load_flat(src, M.IT_TABLE,
                                ["layer", "globalR", "globalZ", "globalPhi",
                                 "tpIdx", "tpPt"], cap, tp=("tp_z0", "tp_tanL"))
        O, onev, _ = M.load_ot(src, cap)
    except Exception as exc:
        for a in ax_row:
            a.axis("off")
        out["combined_it_ot"] = {"skipped": f"{type(exc).__name__}: {exc}"}
        return
    bar = (O["isBarrel"] > 0) & (O["eta"] <= M.ETA_MATCHED)
    U = {"layer": np.r_[M.it_barrel_codes(I["layer"], "omnibus.study_combined_it_ot"),
                        O["layer"][bar] + 10],
         "r": np.r_[I["globalR"], O["r"][bar]], "z": np.r_[I["globalZ"], O["z"][bar]],
         "phi": np.r_[I["globalPhi"], O["phi"][bar]],
         "tpIdx": np.r_[I["tpIdx"], O["tpIdx"][bar]],
         "tpPt": np.r_[I["tpPt"], O["tpPt"][bar]],
         "event": np.r_[I["event"], O["event"][bar]]}
    mi = SPN.tp_matched(I["tpIdx"]) & np.isfinite(I["tp_z0"])
    kv = M.tp_key(I["event"][mi], I["tpIdx"][mi])
    o = np.argsort(kv, kind="stable")
    kv, z0t, tlt = kv[o], I["tp_z0"][mi][o], I["tp_tanL"][mi][o]
    f = np.r_[True, kv[1:] != kv[:-1]]
    KV, Z0T, TLT = kv[f], z0t[f], tlt[f]

    def firstpertp(L):
        m = (U["layer"] == L) & SPN.tp_matched(U["tpIdx"]) & (U["tpPt"] >= PT)
        idx = np.flatnonzero(m)
        k = M.tp_key(U["event"][idx], U["tpIdx"][idx])
        oo = np.argsort(k, kind="stable")
        k, idx = k[oo], idx[oo]
        ff = np.r_[True, k[1:] != k[:-1]]
        return k[ff], idx[ff]

    def rs(x):
        qq = np.percentile(x, [15.865, 84.135])
        return float(0.5 * (qq[1] - qq[0]))

    NAME = {1: "IT L1", 2: "IT L2", 3: "IT L3", 4: "IT L4",
            11: "OT L1", 12: "OT L2", 13: "OT L3", 14: "OT L4",
            15: "OT L5", 16: "OT L6"}
    SEEDS = [("IT L1+L2", 1, 2), ("IT L2+L3", 2, 3), ("IT L3+OT L1", 3, 11),
             ("IT L4+OT L2", 4, 12), ("OT L1+L2", 11, 12)]
    FP = {}
    qual = {}
    for nm, la, lb in SEEDS:
        for L in (la, lb):
            if L not in FP:
                FP[L] = firstpertp(L)
        ka, ia = FP[la]; kb, ib = FP[lb]
        com = np.intersect1d(np.intersect1d(ka, kb), KV)
        if len(com) < 500:
            continue
        ga = ia[np.searchsorted(ka, com)]; gb = ib[np.searchsorted(kb, com)]
        p = np.searchsorted(KV, com)
        dr = U["r"][gb] - U["r"][ga]
        ok = np.abs(dr) > 0.5
        kap = M.wrap(U["phi"][ga] - U["phi"][gb]) / (M.C_BEND * np.where(ok, dr, 1e9))
        cot = (U["z"][gb] - U["z"][ga]) / np.where(ok, dr, 1e9)
        z0 = U["z"][ga] - U["r"][ga] * cot
        g = ok & (np.abs(kap) < 2) & (np.abs(z0 - Z0T[p]) < 30)
        if g.sum() < 500:
            continue
        qual[nm] = {"dr_cm": float(np.median(dr)),
                    "sig_kappa": rs(np.abs(kap[g]) - 1.0 / U["tpPt"][ga][g]),
                    "sig_z0_cm": rs(z0[g] - Z0T[p][g]),
                    "sig_cot": rs(cot[g] - TLT[p][g]),
                    "n": int(g.sum())}
    # TARGET-LAYER z RESOLUTION, measured against each TP's own helix
    # z = z0 + r*tanL (L1TTP, at the POCA). This MUST enter the z road: an earlier revision used
    # only the seed's z uncertainty and understated IT-seed projection work by
    # 2.9x, because OT 2S modules resolve z to ~1.8 cm and completely dominate
    # the window there.
    def zres(rr, zz, ev, tpi):
        k = M.tp_key(ev, tpi)
        p = np.clip(np.searchsorted(KV, k), 0, len(KV) - 1)
        g = KV[p] == k
        if g.sum() < 200:
            return 0.0
        return rs(zz[g] - (Z0T[p[g]] + rr[g] * TLT[p[g]]))
    layers = {}
    for L in (1, 2, 3, 4):
        m = (I["layer"] == L)
        mt = m & SPN.tp_matched(I["tpIdx"]) & (I["tpPt"] >= PT)
        layers[NAME[L]] = (float(np.median(I["globalR"][m])), m.sum() / nev,
                           float(np.ptp(I["globalZ"][m])),
                           zres(I["globalR"][mt], I["globalZ"][mt],
                                I["event"][mt], I["tpIdx"][mt]))
    for L in range(1, 7):
        m = bar & (O["layer"] == L)
        if m.sum() < 100:
            continue
        mt = m & SPN.tp_matched(O["tpIdx"]) & (O["tpPt"] >= PT)
        layers[NAME[L + 10]] = (float(np.median(O["r"][m])), m.sum() / onev,
                                float(np.ptp(O["z"][m])),
                                zres(O["r"][mt], O["z"][mt], O["event"][mt],
                                     O["tpIdx"][mt]))
    ms = M.THETA_MS_MRAD * 1e-3 / PT
    # WHICH COORDINATE TO SEARCH ON, per target layer. The IT-only study found
    # z-first beat phi-first by 28x -- but that phi window carried the d0
    # allowance (17.5 mrad) that beamline-constrained pairs no longer need, and
    # it projected only into finely-z-segmented IT layers. With the d0 term gone
    # and the target's own z resolution in, the answer REVERSES on nearly every
    # layer, and the seed ranking reverses with it: phi cost scales with
    # sigma(kappa), which is exactly where the long-lever-arm mixed seeds win.
    cost = {}
    for nm, qq in qual.items():
        per = {}
        for tn, (r, occ, zs, stz) in layers.items():
            wz = 2 * NSIG * np.sqrt(qq["sig_z0_cm"] ** 2 + (r * qq["sig_cot"]) ** 2
                                    + stz ** 2)
            wphi = 2 * NSIG * (M.C_BEND * r * qq["sig_kappa"] + ms)
            zc = occ * min(wz / zs, 1.0)
            pc = occ * min(wphi / (2 * np.pi), 1.0)
            per[tn] = {"z_search": float(zc), "phi_search": float(pc),
                       "best": float(min(zc, pc)),
                       "use": ("z" if zc <= pc else "phi"),
                       "background": float(zc * min(wphi / (2 * np.pi), 1.0))}
        sub = [v for k, v in per.items() if k != "ALL"]
        per["ALL"] = {"z_search": float(sum(v["z_search"] for v in sub)),
                      "phi_search": float(sum(v["phi_search"] for v in sub)),
                      "best": float(sum(v["best"] for v in sub)),
                      "background": float(sum(v["background"] for v in sub))}
        cost[nm] = per
    out["combined_it_ot"] = {"pt_min": PT, "n_events": nev, "seed_quality": qual,
                             "layers": {k: {"r": v[0], "obj_per_event": v[1],
                                            "z_span": v[2], "sigma_z_cm": v[3]}
                                        for k, v in layers.items()},
                             "projection_cost": cost,
                             "it_designs": IT_DESIGNS}
    _draw_combined(ax_row, qual, layers, cost)


def _draw_combined(ax_row, qual, layers, cost):
    """Seed pairs across the inner and outer tracker: what each pair measures and what its projection costs."""
    C = list(OSU.PALETTE)
    names = list(qual)
    def pair_words(nm):          # 'IT L3+OT L1' -> 'IL3 + OT layer 1'; 'OT L1+L2' -> 'OT layers 1 + 2'
        a, b = nm.split("+")
        det = a.split()[0]
        if " " not in b:
            return f"IL{a[-1]} + IL{b[-1]}" if det == "IT" else f"OT layers {a[-1]} + {b[-1]}"
        return f"IL{a[-1]} + OT layer {b[-1]}"
    word = {nm: pair_words(nm) for nm in names}
    tword = [t.replace("IT L", "IL").replace("OT L", "OT layer ") for t in layers]
    what = ("Seed pairs of two clusters or stubs on two barrel layers, truth-matched pairs, barrel only. ")
    bz = min(names, key=lambda n: qual[n]["sig_z0_cm"])
    bk = min(names, key=lambda n: qual[n]["sig_kappa"])
    ax = ax_row[0]
    for i, nm in enumerate(names):
        ax.scatter(qual[nm]["sig_kappa"], qual[nm]["sig_z0_cm"] * 1e4, s=80, color=C[i % len(C)], edgecolor=OSU.SURFACE,
                   lw=1.2, zorder=3)
        ax.annotate(word[nm], (qual[nm]["sig_kappa"], qual[nm]["sig_z0_cm"] * 1e4), fontsize=7.5, xytext=(6, 4),
                    textcoords="offset points", color=OSU.INK2)
    ax.set_yscale("log")
    ax.set_xlabel("width of the pair's charge/pT estimate [1/GeV]  (lower is better)")
    ax.set_ylabel("width of the pair's z0 estimate [µm]  (lower is better)")
    ax.margins(x=0.18)
    OSU.say(ax, f"No seed pair is good at both: {word[bz]} gives z0 to {qual[bz]['sig_z0_cm'] * 1e4:.0f} µm but charge/pT to "
                f"{qual[bz]['sig_kappa']:.3f}/GeV; {word[bk]} gives charge/pT to {qual[bk]['sig_kappa']:.4f}/GeV but z0 to "
                f"{qual[bk]['sig_z0_cm'] * 1e4:,.0f} µm",
            what + "Each point is one pair of layers: the width of the pair's own estimate of charge/pT (x) and of "
            "z0 (y, log scale) against the truth. Physical reason: z0 is extrapolated from a short radius with "
            "clusters finely segmented along z, so inner pairs win; curvature needs a long lever arm, so pairs "
            "reaching the OT win. Read: lower left would be best, and nothing is there; a pair of one IT and one "
            "OT layer sits between.")

    ax = ax_row[1]
    for i, nm in enumerate(names):
        ax.plot(range(len(layers)), [cost[nm][t]["z_search"] for t in layers], "-o", color=C[i % len(C)], ms=4, lw=1.8,
                label="seed pair " + word[nm])
    ax.set_yscale("log")
    ax.set_xticks(range(len(layers))); ax.set_xticklabels(tword, rotation=40, ha="right", fontsize=7.5)
    ax.set_xlabel("layer the seed is projected to")
    ax.set_ylabel("clusters or stubs inside the 3σ road in z, per projection  (lower is better)")
    ax.legend()
    ztot = {nm: cost[nm]["ALL"]["z_search"] for nm in names}
    lo, hi = min(ztot, key=ztot.get), max(ztot, key=ztot.get)
    OSU.say(ax, f"Projecting a seed pair costs most where its z0 is poor: summed over the ten layers, {word[hi]} scans "
                f"{ztot[hi]:,.0f} objects in its z road, {word[lo]} scans {ztot[lo]:,.0f}",
            what + "The work of projecting one seed to each of the ten barrel layers (IL1 to IL4, OT layers 1 to 6): "
            "the mean number of clusters or stubs inside the seed's 3σ road in z on that layer, which is what a "
            "search that selects in z first has to scan; log scale. The particle's own cluster is not counted. "
            "Read: a seed with a poor z0 pays on every inner layer; every seed pays the same on the outer OT "
            "layers, where the stubs are long in z.")

    ax = ax_row[2]
    xs = np.arange(len(names))
    ax.bar(xs - 0.25, [cost[n]["ALL"]["z_search"] for n in names], 0.25, color="#9ec5f4", label="select in z first on every layer")
    ax.bar(xs, [cost[n]["ALL"]["phi_search"] for n in names], 0.25, color=OSU.C_FIT, label="select in φ first on every layer")
    ax.bar(xs + 0.25, [cost[n]["ALL"]["best"] for n in names], 0.25, color=OSU.C_CORR, label="the cheaper of the two on each layer")
    ax.set_xticks(xs); ax.set_xticklabels([word[n] for n in names], rotation=20, fontsize=7.5)
    ax.set_xlabel("seed pair")
    ax.set_yscale("log"); ax.grid(False, axis="x")
    ax.set_ylabel("objects scanned per seed, summed over the ten layers  (lower is better)")
    ax.legend()
    gain = max(names, key=lambda n: cost[n]["ALL"]["z_search"] / max(cost[n]["ALL"]["best"], 1e-9))
    OSU.say(ax, f"Selecting in φ first is cheaper for every pair that reaches the OT: for {word[gain]}, "
                f"{cost[gain]['ALL']['best']:,.0f} objects per seed instead of {cost[gain]['ALL']['z_search']:,.0f}",
            what + "Total number of clusters and stubs one seed's projection scans over the ten barrel layers, for "
            "three search orders: the road in z first, the road in φ first, or whichever is cheaper on each layer; "
            "log scale; the particle's own cluster is not counted. Read: the search order matters by up to an "
            "order of magnitude for seeds with a poor z0, and hardly for the inner IT pairs.")


def study_cluster_angles_by_layer(X, K, P, ax_row, out):
    """Per barrel layer: the crossing angle in the bending plane and its resolution, then the residual against
    the seed-census track.

    THE ANGLE. alpha = the angle between the cluster's direction and the radial direction at the cluster, in the
    transverse plane (globalPhi - globalClusterPhi). For a prompt particle sin(alpha) = r / 2R: the TRUE angle
    GROWS with radius (median |alpha| 0.4 deg on IL1, 1.8 deg on IL4 at pT >= 2 GeV) and stays below a few
    degrees. The emitted angle's error is 4-5 deg (core) on every layer, so the emitted distribution is the
    error's, not the crossing angle's.

    WHY NOT dphi/dr. The census carries the angle as dphi/dr = -sin(alpha) / r (its curvature form). That
    variable has a 1/r in it: the same angle error is five times wider on IL1 (r = 2.9 cm) than on IL4
    (14.5 cm), and |dphi/dr| cannot exceed 1/r. A per-layer comparison of dphi/dr widths shows the radii, not a
    physical difference of the angles; the section figures are therefore in degrees and in resolution form
    (core and full RMS of emitted - true), from the cluster table itself.

    DETAIL PAGE (needs a seed census written with its per-track angle records): the residual of the cluster's
    angle against the census track's expectation, per layer, split by whether the cluster is the particle's own
    (line style) and by the track's wrong-cluster count (colour). It stays in the census's dphi/dr and cot
    theta, since that is what a per-cluster gate in the census cuts on; its widths are not comparable between
    layers.

    BARREL-ONLY BY DESIGN: the disc angles are module-frame quantities, monitored per surface in the
    angle-estimate monitor (appendix C)."""
    import importlib.util as _ilu
    _here = os.path.dirname(os.path.abspath(__file__))

    def _mod(name):
        sp = _ilu.spec_from_file_location("_" + name,
                                          os.path.join(_here, name + ".py"))
        m = _ilu.module_from_spec(sp)
        sp.loader.exec_module(m)
        return m

    LAYERS = [1, 2, 3, 4]
    NWLAB = ["no wrong cluster on the track", "1 wrong cluster", "2 wrong clusters", "3 or more wrong clusters"]
    COLS = [OSU.C_FIT, OSU.C_CORR, OSU.C_ALT, OSU.C_6]
    summary = {"per_layer": {}}
    out["cluster_angles_by_layer"] = summary

    need = ("gClPhi", "tpGClPhi", "gClCotTheta", "tpGClCotTheta", "globalPhi", "globalR", "tpEmuClass")
    if not all(c in K for c in need):
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, "not run. The input has no global cluster directions with their true values",
                       fontsize=7, wrap=True, va="center")
        summary["skipped"] = "no global cluster directions with their true values in the input"
        return
    wrap = lambda x: (x + np.pi) % (2.0 * np.pi) - np.pi
    PT_MIN = 2.0
    f64 = lambda c: K[c].astype(np.float64)
    barrel = ~SPN.is_disc_surface(K["surface"])
    lay = K["layer"].astype(int)
    ok = barrel & (K["tpIdx"] >= 0) & (K["tpPt"] >= PT_MIN) & (K["gClPhi"] > SPN.ABSENT_BELOW) \
        & (K["tpGClPhi"] > SPN.ABSENT_BELOW) & (K["tpGClCotTheta"] > SPN.ABSENT_BELOW)
    em_a = np.degrees(wrap(f64("globalPhi") - f64("gClPhi")))
    tr_a = np.degrees(wrap(f64("globalPhi") - f64("tpGClPhi")))
    em_b = np.degrees(np.arctan(f64("gClCotTheta")))
    tr_b = np.degrees(np.arctan(f64("tpGClCotTheta")))
    d_a = np.degrees(wrap(np.radians(em_a - tr_a)))
    d_b = em_b - tr_b
    r_med = {L: float(np.median(K["globalR"][barrel & (lay == L)])) for L in LAYERS if (barrel & (lay == L)).any()}
    LAYERS = [L for L in LAYERS if L in r_med]
    kinds = [(cl, code, colr, AR_WORDS[cl]) for cl, code, colr, _ in AR_CLASSES]
    for L in LAYERS:
        e = summary["per_layer"].setdefault("IL%d" % L, {"r_median_cm": r_med[L]})
        for cl, code, _, _ in kinds:
            m = ok & (lay == L) & (K["tpEmuClass"] == code)
            e[cl] = {"n": int(m.sum())}
            if m.sum() >= AR_MIN_PANEL:
                e[cl].update({"alpha_core_rms_deg": BRG.core_rms(d_a[m]), "alpha_full_rms_deg": BRG.full_rms(d_a[m]),
                              "beta_core_rms_deg": BRG.core_rms(d_b[m]), "beta_full_rms_deg": BRG.full_rms(d_b[m]),
                              "true_alpha_abs_median_deg": float(np.median(np.abs(tr_a[m]))),
                              "prompt_expectation_abs_median_deg": float(np.median(np.degrees(np.arcsin(np.clip(
                                  C_BEND * K["globalR"][m] / K["tpPt"][m], -1, 1)))))})
    summary["population"] = f"barrel clusters linked to a particle with pT >= {PT_MIN:g} GeV, emitted and true direction present"
    get = lambda L, cl, k: summary["per_layer"]["IL%d" % L].get(cl, {}).get(k, np.nan)

    # 1: the true and the emitted crossing angle per layer (truth-emulated estimate)
    ax = ax_row[0]
    bins = np.linspace(-25.0, 25.0, 101)
    for L in LAYERS:
        m = ok & (lay == L) & (K["tpEmuClass"] == 1)
        if m.sum() < AR_MIN_PANEL:
            continue
        ax.hist(em_a[m], bins=bins, histtype="step", density=True, color=COLS[L - 1], lw=1.5,
                label=f"IL{L}, r = {r_med[L]:.1f} cm: emitted ({int(m.sum()):,} clusters)")
        ax.hist(tr_a[m], bins=bins, histtype="step", density=True, color=COLS[L - 1], lw=1.1, ls="--",
                label=f"IL{L}: true (median |α| {get(L, 'T', 'true_alpha_abs_median_deg'):.2f}°)")
    ax.set_yscale("log")
    ax.set_xlabel("crossing angle in the bending plane, α [deg]  (0 = radial)")
    ax.set_ylabel("density [1/deg]")
    ax.legend()
    tm = [get(L, "T", "true_alpha_abs_median_deg") for L in LAYERS]
    cr = [get(L, "T", "alpha_core_rms_deg") for L in LAYERS]
    edge = ", ".join(f"{1.0 / r_med[L]:.3f} on IL{L}" for L in LAYERS)
    as_slope = ", ".join(f"{np.radians(get(L, 'T', 'alpha_core_rms_deg')) / r_med[L]:.3f} on IL{L}" for L in LAYERS)
    OSU.say(ax, f"Crossing angle α [deg]: the true angle grows with radius, median |α| {tm[0]:.2f}° on IL{LAYERS[0]} to "
                f"{tm[-1]:.2f}° on IL{LAYERS[-1]}; the emitted angle is spread by an error of {OSU.span(cr, '{:.1f}')}° (core) "
                "on every layer",
            f"Distribution of the angle α between the cluster direction and the radial direction at the cluster, in the "
            f"transverse plane, per barrel layer: emitted (solid) and true (dashed); clusters of particles with pT ≥ "
            f"{PT_MIN:g} GeV whose angle is emulated from the true direction; 0.5° bins, log scale, ±25° shown. For a "
            "prompt particle sin α = r / 2R (R = radius of curvature), so the true angle is LARGER on the outer layers "
            f"and stays within a few degrees (expected median |α| {OSU.span([get(L, 'T', 'prompt_expectation_abs_median_deg') for L in LAYERS], '{:.2f}')}°, as found); the emitted distributions are several times wider and nearly alike on the "
            "four layers, because they show the emulated angle error, not the crossing angle. Read: at these momenta "
            "the layers differ by their true angle by less than the error. An earlier version of this figure drew "
            f"dφ/dr = −sin α / r [rad/cm]; that variable carries a 1/r (the same core error is {as_slope} rad/cm, against "
            f"a true curvature term of {C_BEND / PT_MIN:.4f} rad/cm at {PT_MIN:g} GeV), and it cannot exceed 1/r ({edge} "
            "rad/cm): its narrower outer layers and its hard edges on IL3 and IL4 were that 1/r, not the particles' "
            "angles and not a range limit of the link.")

    # 2, 3: the resolution per layer, both angles, both kinds of estimate
    xp = np.arange(len(LAYERS))
    for ax, ang, greek, what in ((ax_row[1], "alpha", "α", "crossing angle in the bending plane α"),
                                 (ax_row[2], "beta", "β", "dip angle β = atan(cot θ) of the cluster direction")):
        got = {}
        for cl, code, colr, word in kinds:
            core = [get(L, cl, f"{ang}_core_rms_deg") for L in LAYERS]
            full = [get(L, cl, f"{ang}_full_rms_deg") for L in LAYERS]
            n = sum(summary["per_layer"]["IL%d" % L].get(cl, {}).get("n", 0) for L in LAYERS)
            got[cl] = (core, full)
            ax.plot(xp, core, marker="o", ms=5, color=colr, label=f"{word}: core RMS ({n:,} clusters)")
            ax.plot(xp, full, marker="s", ms=4, ls="--", color=colr, label=f"{word}: full RMS")
        ax.set_xticks(xp, [f"IL{L}\nr = {r_med[L]:.1f} cm" for L in LAYERS])
        ax.set_xlabel("barrel layer")
        ax.set_ylabel(f"RMS of emitted − true {greek} [deg]  (lower is better)")
        ax.set_ylim(0, None)
        ax.legend()
        OSU.say(ax, f"Resolution of {greek} [deg] per barrel layer: emulated from the true direction, core RMS "
                    f"{OSU.span(got['T'][0], '{:.1f}')}° (full {OSU.span(got['T'][1], '{:.1f}')}°); stand-in network, core "
                    f"{OSU.span(got['C'][0], '{:.0f}')}° (full {OSU.span(got['C'][1], '{:.0f}')}°)",
                f"Core RMS (solid; RMS about zero of the 3σ-clipped core) and full RMS (dashed) of the emitted minus the "
                f"true {what}, per barrel layer, for the two kinds of estimate; barrel clusters linked to a particle with "
                f"pT ≥ {PT_MIN:g} GeV. Read: whether the angle error depends on the layer; the gap between core and full "
                "RMS is the tail. For the stand-in network the reference is the linked particle's direction, which "
                "passes more than 1 cm from the cluster or belongs to a neutral particle" + (
                    f" (its median |α| is {OSU.span([get(L, 'C', 'true_alpha_abs_median_deg') for L in LAYERS], '{:.0f}')}°, where "
                    f"a prompt particle gives {OSU.span([get(L, 'C', 'prompt_expectation_abs_median_deg') for L in LAYERS], '{:.1f}')}°)"
                    if ang == "alpha" else "") + ", so its width is largely the reference's and is not a resolution "
                "to quote." + (" In degrees the error is nearly the same on the four layers; divided by r it would "
                                  "fall by a factor of five from IL1 to IL4." if ang == "alpha" else ""))

    # detail page: the residual against the seed-census track, where a census with angle records exists
    TF = _mod("tp_findability")
    KF = TF.KF
    cdir = out.get("_menu_cache") or os.path.join(_here, "cache")
    try:                        # the census there, never one picked from several
        C = TF.load(TF.census_dir(cdir), with_tracks=True)
    except SystemExit as e:
        summary["census_page"] = "not drawn: %s" % e
        return
    per_seed = [v for v in C.get("angles", {}).values() if len(v)]
    if not per_seed:
        summary["census_page"] = "not drawn: the seed census found holds no per-track angle records"
        return
    A = np.concatenate(per_seed, axis=0)
    ci = {n: i for i, n in enumerate(KF.ANGLE_COLS)}
    lay = A[:, ci["layer"]].astype(int)
    res = {"a": A[:, ci["res_a"]].astype(float),
           "b": A[:, ci["res_b"]].astype(float)}
    wrong_cluster = A[:, ci["hit_wrong"]].astype(float) > 0
    nwc = np.clip(A[:, ci["n_wrong"]].astype(float), 0, 3).astype(int)
    summary["n_census_clusters"] = int(len(A))

    f2, axs = plt.subplots(2, len(LAYERS), figsize=(4.3 * len(LAYERS), 7.4),
                           squeeze=False)
    for r, side in enumerate(("a", "b")):
        v = res[side]
        rng = float(np.nanpercentile(np.abs(v), 99)) if len(v) else 1.0
        bins = np.linspace(-rng, rng, 70)
        for c, L in enumerate(LAYERS):
            ax = axs[r][c]
            base = lay == L
            for k in range(4):
                for wrongc, style in ((False, "-"), (True, "--")):
                    s = base & (nwc == k) & (wrong_cluster == wrongc)
                    if s.sum() < 30:
                        continue
                    ax.hist(v[s], bins=bins, histtype="step", density=True,
                            color=COLS[k], linestyle=style, lw=1.1,
                            label="%s, %s (n=%s)" % (
                                NWLAB[k], "another particle's cluster" if wrongc else "own cluster",
                                f"{int(s.sum()):,}"))
                    # robust_sigma returns (mad, half 16-84) and the two
                    # disagree exactly where it matters here: a wrongly
                    # assigned cluster's residual is tail-heavy, so keep both
                    mad, q68 = robust_sigma(v[s])
                    summary.setdefault("residual_sigma", {})[
                        "%s:IL%d/%sTP/%dwrong" % (
                            side, L, "other" if wrongc else "same", k)] = \
                        {"mad": mad, "q68": q68, "n": int(s.sum())}
            ax.set_yscale("log")
            ax.set_xlabel(r"$\Delta(d\phi/dr)$ [rad/cm]" if side == "a"
                          else r"$\Delta\cot\theta$ [unitless]")
            if c == 0:
                ax.set_ylabel("density [1/bin]")
            ax.grid(alpha=.3)
            ax.legend(fontsize=5)
            ax.set_title("IL%d: %s" % (L, "bending plane" if side == "a" else "cot θ"), fontsize=9)
    f2.suptitle("Cluster angle minus the track's expectation, per layer: colour = wrong clusters on the track; "
                "dashed = the cluster itself is from another particle", fontsize=10)
    f2.tight_layout(rect=(0, 0, 1, 0.96))
    OSU.Pages(out, "spix_cluster_angles_by_layer").savefig(
        f2, bbox_inches="tight",
        caption="Cluster angle minus the angle the seed-census track expects at the cluster, per barrel layer, for both "
        "angles, in the census's own variables: dφ/dr = −sin α / r [rad/cm] and cot θ. Solid: the cluster is the "
        "particle's own; dashed: it is from another particle; colour: the number of wrong clusters on the track. "
        "Read: whether a single cluster's angle difference tells a wrong cluster from a right one, whatever the rest "
        "of the track holds. The dφ/dr widths of different layers are not comparable: the variable carries a 1/r. "
        "From a barrel seed census of this sample (its first 10 events).")
    plt.close(f2)


def study_mva_score_correlation(X, K, P, ax_row, out):
    """rank correlation between the shipped discriminants, per activeSP build.

    WHY PER BUILD. The scores are trained ONCE on the whole census, so their
    correlation structure is not guaranteed to be the same in every
    configuration: a build with fewer instrumented IT layers forms different
    seeds, and its tracks are a different population. If two scores are
    redundant in AAAA but separate in IAAA, keeping both is justified by the
    build that needs them, and a single pooled matrix would hide that.

    SPEARMAN, NOT PEARSON. These are selection scores used by thresholding, so
    what matters is whether they ORDER tracks the same way; a monotone
    re-scaling of one score would move Pearson and not change any cut.

    Reads the exported site rather than retraining: the scores are produced by
    export_site (one model per discriminant, trained on event-disjoint folds),
    and retraining here would be a second implementation whose numbers could
    drift from the ones the page actually shows.

    BARREL-ONLY BY DESIGN: the site's scores are built on the barrel seed census.
    """
    od = out.get("_outdir", ".")
    site = out.get("_site") or os.path.join(od, "site")
    mpath = os.path.join(site, "manifest.json")

    def _skip(msg):
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, msg, fontsize=7, wrap=True, va="center")
        out["mva_score_correlation"] = {"skipped": msg}

    if not os.path.exists(mpath):
        return _skip("not run. It reads the exported tables of the old barrel seed census (export_site; looked for at "
                     "%s), which exist only for the retired campaign and are not rebuilt" % site)
    m = json.load(open(mpath))
    if "score" not in m or "track" not in m:
        return _skip("that site carries no score table")
    SC, TR = m["score"], m["track"]
    names = SC["cols"]
    nsc, ntc = len(names), len(TR["cols"])
    N = TR["rows"]
    S = np.memmap(os.path.join(site, SC["file"]), dtype=np.uint8,
                  mode="r").reshape(N, nsc)
    T = np.memmap(os.path.join(site, TR["file"]), dtype=np.float32,
                  mode="r").reshape(N, ntc)
    j_seed = TR["cols"].index("seed_idx")
    tag_of = {s["idx"]: s["tag"] for s in m["seeds"]}

    rng = np.random.default_rng(0)
    take = min(N, 1_500_000)
    sub = np.sort(rng.choice(N, take, replace=False))
    seed_idx = np.asarray(T[sub, j_seed], np.int64)
    SS = np.asarray(S[sub, :], np.float64)

    def rank(v):
        o = np.argsort(v, kind="stable")
        r = np.empty(len(v))
        r[o] = np.arange(len(v))
        return r

    builds = list(m["builds"])
    res, mats = {}, {}
    for b in builds:
        allowed = set(m["builds"][b])
        keep = np.fromiter((tag_of.get(i) in allowed for i in seed_idx),
                           bool, len(seed_idx))
        n = int(keep.sum())
        if n < 5000:
            res[b] = {"n": n, "skipped": "too few tracks"}
            continue
        R = np.column_stack([rank(SS[keep, k]) for k in range(nsc)])
        Cm = np.corrcoef(R, rowvar=False)
        mats[b] = Cm
        iu = np.triu_indices(nsc, 1)
        off = np.abs(Cm[iu])
        res[b] = {"n": n, "max_abs_offdiag": float(off.max()),
                  "mean_abs_offdiag": float(off.mean()),
                  "most_correlated": [names[iu[0][off.argmax()]],
                                      names[iu[1][off.argmax()]]],
                  "matrix": {names[i]: {names[j]: float(Cm[i, j])
                                        for j in range(nsc)}
                             for i in range(nsc)}}

    # main row: how redundant the set is, build by build
    ax = ax_row[0]
    ok = [b for b in builds if b in mats]
    ax.plot(range(len(ok)), [res[b]["max_abs_offdiag"] for b in ok],
            marker="o", ms=4, label="the most correlated pair of scores")
    ax.plot(range(len(ok)), [res[b]["mean_abs_offdiag"] for b in ok],
            marker="s", ms=4, label="mean over all pairs")
    ax.set_xticks(range(len(ok)))
    ax.set_xticklabels([_build_words(b) for b in ok], rotation=60, ha="right", fontsize=7)
    ax.set_xlabel("SmartPixels layers of the detector scenario")
    ax.set_ylabel("rank correlation between two scores, absolute value")
    ax.set_ylim(0, 1)
    ax.axhline(0.95, color=OSU.C_6, ls=":", lw=1, label="0.95: the two scores carry the same information")
    ax.legend()
    OSU.say(ax, f"Scores of the old seed census: the most correlated pair reaches "
                f"{OSU.span([res[b]['max_abs_offdiag'] for b in ok], '{:.2f}')} over the detector scenarios",
            RETIRED + "Spearman rank correlation between the MVA scores the old barrel seed census stored per "
            "candidate, per detector scenario: the largest over all pairs of scores and the mean. Dotted: 0.95, "
            "above which one score of a pair could be dropped.")

    # and the spread of each pair across builds: a pair that is redundant
    # everywhere is a drop candidate, one that varies is not
    ax = ax_row[1]
    iu = np.triu_indices(nsc, 1)
    pair_lab, pair_lo, pair_hi = [], [], []
    for a_, b_ in zip(*iu):
        v = [abs(mats[b][a_, b_]) for b in ok]
        pair_lab.append(f"{names[a_].replace('mva_', '')}/"
                        f"{names[b_].replace('mva_', '')}")
        pair_lo.append(min(v))
        pair_hi.append(max(v))
    order = np.argsort(pair_hi)[::-1][:14]
    y = np.arange(len(order))
    ax.hlines(y, [pair_lo[i] for i in order], [pair_hi[i] for i in order],
              lw=3, alpha=.6)
    ax.plot([pair_hi[i] for i in order], y, "o", ms=3)
    ax.set_yticks(y)
    ax.set_yticklabels([pair_lab[i] for i in order], fontsize=7)
    ax.set_xlabel("rank correlation of the pair, absolute value: range over the detector scenarios")
    ax.set_xlim(0, 1)
    ax.axvline(0.95, color=OSU.C_6, ls=":", lw=1)
    OSU.say(ax, f"The most correlated pair of scores, {pair_lab[order[0]]}, stays between {pair_lo[order[0]]:.2f} and "
                f"{pair_hi[order[0]]:.2f} over the detector scenarios",
            "Retired study, kept until its removal is confirmed. The 14 most correlated pairs of the old seed "
            "census's scores: each bar spans the smallest to the largest absolute rank correlation over the "
            "detector scenarios, the dot the largest. Dotted: 0.95. A pair that is above it in every scenario is "
            "a candidate to drop one score.")

    # extra figure: the full matrix for every build
    nb = len(ok)
    nc = 4
    nr = int(np.ceil(nb / nc))
    f2, axs = plt.subplots(nr, nc, figsize=(3.5 * nc, 3.3 * nr), squeeze=False)
    short = [n.replace("mva_", "") for n in names]
    for i, b in enumerate(ok):
        a = axs[i // nc][i % nc]
        im = a.imshow(mats[b], vmin=-1, vmax=1, cmap="RdBu_r")
        a.set_xticks(range(nsc)); a.set_yticks(range(nsc))
        a.set_xticklabels(short, rotation=90, fontsize=5)
        a.set_yticklabels(short, fontsize=5)
        a.set_title(f"{b}  (n={res[b]['n']:,})", fontsize=8)
        for p in range(nsc):
            for q in range(nsc):
                a.text(q, p, f"{mats[b][p, q]:.2f}", ha="center", va="center",
                       fontsize=3.6,
                       color="white" if abs(mats[b][p, q]) > 0.6 else "black")
    for i in range(nb, nr * nc):
        axs[i // nc][i % nc].axis("off")
    f2.colorbar(im, ax=axs, shrink=0.5,
                label=r"$\rho_{\rm Spearman}$ [unitless]")
    f2.suptitle("Rank correlation between the old seed census's scores, per detector scenario", fontsize=10)
    OSU.Pages(out, "spix_mva_score_correlation").savefig(
        f2, bbox_inches="tight", caption="Retired study. The full matrix of Spearman rank correlations between the old "
        "seed census's scores, one panel per detector scenario.")
    plt.close(f2)
    out["mva_score_correlation"] = {"scores": names, "n_sampled": int(take), "per_build": res}

# ---- (19) OT-only projection: targets vs background, per track class --------
PROJ_CLASS_WORDS = {"perfect": "all stubs from one particle", "foreign-1": "one stub from another particle",
                    "foreign-2+": "two or more stubs from other particles", "fake-1": "one stub from no particle",
                    "fake-2+": "two or more stubs from no particle",
                    "foreign-fake": "stubs from another particle and from none"}
PROJ_EXCLUDED_WORDS = {"tie": "two particles own equally many stubs", "no-owner": "no stub from one particle",
                       "unjoined": "a stub whose truth could not be read", "covariance-absent": "no covariance stored"}
PROJ_TERMS = ["OT-only projection", "surface projection", "4-sigma ellipse",
              "majority-owner TP", "foreign stub", "fake stub",
              "track classes  (perfect / foreign-1 / foreign-2+ / fake-1 / fake-2+ / foreign-fake)",
              "excluded tracks  (tie / no-owner / unjoined / covariance absent)",
              "A  (target)  /  A-in  /  A-out",
              "B1 / B2 / B3  (background inside the ellipse)",
              "residual  (du, dv, dcotAlpha, dcotBeta)"]
PROJ_CAT_STYLE = {0: dict(color=OSU.INK, ls="-", lw=1.6),       # A-in
                  1: dict(color=OSU.INK, ls="--", lw=1.1),      # A-out
                  2: dict(color=OSU.C_CORR, ls="-", lw=1.2),    # B1
                  3: dict(color=OSU.C_FIT, ls="-", lw=1.2),     # B2
                  4: dict(color="#8c8c8c", ls="-", lw=1.2)}     # B3
PROJ_CAT_WORDS = {"A-in": "own cluster, inside the ellipse", "A-out": "own cluster, outside the ellipse",
                  "B1": "inside: of a particle that gave the track a stub", "B2": "inside: of another particle",
                  "B3": "inside: of no particle"}
PROJ_QTY = [("du", "du  [um]", 1e4), ("dv", "dv  [um]", 1e4),
            ("d", "Mahalanobis d  [sigma of the OT fit]", 1.0),
            ("dcotA", "dcotAlpha  [unitless]", 1.0), ("dcotB", "dcotBeta  [unitless]", 1.0)]
# The cross-check against the producer's own seed projection must hold at nano
# precision, or every number below is a statement about a bug here. Measured on
# PU200: |du|,|dv| p99 0.01 um; |dcotAlpha| p99 <= 3e-5, |dcotBeta| <= 4.4e-4;
# cone width ratio median 1.000 (central vs one-sided differences).
PROJ_VALIDATION_LIMITS = {"du_p99_cm": 1e-4, "dv_p99_cm": 1e-4, "dcotA_p99": 2e-3,
                          "dcotB_p99": 5e-3, "sig_ratio_median_tol": 0.02}


def _proj_mad_rms(x):
    x = x[np.isfinite(x)]
    if len(x) < 5:
        return {"n": int(len(x)), "median": float("nan"), "mad": float("nan"), "rms": float("nan")}
    med = float(np.median(x))
    return {"n": int(len(x)), "median": med, "mad": float(1.4826 * np.median(np.abs(x - med))),
            "rms": float(np.std(x))}


# |other angle residual| kept on the cross-cut page, unitless: comfortably wider
# than the target's own core (MAD ~0.02-0.03) and far inside B2's (0.1-2.1)
PROJ_CROSS_CUT = 1.0


def _cat_legend(fig, y=0.005):
    """ONE legend for the cluster categories, outside every axes (figure bottom)."""
    import ot_projection as OPJ
    from matplotlib.lines import Line2D
    h = [Line2D([0], [0], **PROJ_CAT_STYLE[c]) for c in range(5)]
    fig.legend(h, [PROJ_CAT_WORDS[c] for c in OPJ.CATEGORIES], loc="lower center", bbox_to_anchor=(0.5, y), ncol=3,
               fontsize=8.5, frameon=False)


def _draw_proj_crosscut(R, Ls, nsig, n_events, n_perfect, title_extra=""):
    """Perfect tracks: dcotAlpha with |dcotBeta| <= cut, and the converse, per surface.

    Same common normalisation as the per-surface pages: every category in a panel
    is divided by the total AFTER the cut, so relative proportions survive.
    Clusters without an angle estimate cannot enter either panel.
    """
    import ot_projection as OPJ
    cut = PROJ_CROSS_CUT
    fig = plt.figure(figsize=(14, 3.0 * len(Ls) + 2.0))
    gs = fig.add_gridspec(len(Ls), 3, width_ratios=[1, 1, 0.8])
    table = {}
    for li, L in enumerate(Ls):
        base = (R["surface"] == L) & (R["cls"] == 0)
        both = base & np.isfinite(R["dcotA"]) & np.isfinite(R["dcotB"])
        table[SNAME[L]] = {}
        for pi, (q, other, qlab, olab) in enumerate(
                (("dcotA", "dcotB", "dcotAlpha", "dcotBeta"),
                 ("dcotB", "dcotA", "dcotBeta", "dcotAlpha"))):
            ax = fig.add_subplot(gs[li, pi])
            keep = both & (np.abs(R[other]) <= cut)
            n_all = int(keep.sum())
            v = R[q][keep & np.isin(R["cat"], (0, 2, 3, 4))].astype(np.float64)
            hi = np.nanpercentile(np.abs(v), 99.5) if len(v) else 1.0
            edges = np.linspace(-hi, hi, 81)
            rows = {}
            for c in range(5):
                m_all = both & (R["cat"] == c)
                m = keep & (R["cat"] == c)
                x = R[q][m].astype(np.float64)
                rows[OPJ.CATEGORIES[c]] = {
                    "n_with_both_angles": int(m_all.sum()), "n_after_cut": int(m.sum()),
                    "kept_fraction": float(m.sum() / m_all.sum()) if m_all.any() else float("nan"),
                    **{k: v_ for k, v_ in _proj_mad_rms(x).items() if k != "n"}}
                if not len(x):
                    continue
                h, _ = np.histogram(np.clip(x, edges[0], edges[-1]), edges)
                ax.stairs(h / max(n_all, 1), edges, **PROJ_CAT_STYLE[c])
            table[SNAME[L]][f"{qlab} | |{olab}|<={cut:g}"] = rows
            ax.set_yscale("log")
            ax.grid(alpha=.25)
            ax.tick_params(labelsize=7)
            ax.set_xlabel(f"{qlab}  [unitless]   (|{olab}| <= {cut:g}; edge bins hold overflow)",
                          fontsize=7)
            if pi == 0:
                ax.set_ylabel(f"{SNAME[L]}\nfraction of all clusters\nin panel / bin", fontsize=8)
            if li == 0:
                ax.set_title(f"{qlab}, with |{olab}| <= {cut:g}", fontsize=9)
    tax = fig.add_subplot(gs[:, -1])
    tax.axis("off")
    tax.text(0.0, 1.0,
             f"PERFECT tracks only ({n_perfect:,} tracks, {n_events:,} events).\n"
             f"OT-only projection, no KF update between surfaces,\n"
             f"{nsig:g}-sigma ellipse as on the per-surface pages.\n\n"
             f"Each panel: one angle residual, the OTHER\n"
             f"restricted to |d| <= {cut:g} (unitless) -- a 1D view of\n"
             f"the 2D (dcotAlpha, dcotBeta) distribution.\n"
             f"Kept fractions and widths per category: the\n"
             f"table page after this one.\n\n"
             f"Normalised to ALL clusters in the panel after\n"
             f"the cut, so category proportions are preserved.\n\n"
             "A-in / A-out = majority-owner TP's cluster inside /\n"
             "  outside the ellipse; B2 = other TP in ellipse.\n"
             "B1 is empty by definition (a perfect track has no\n"
             "  foreign stub); B3 = no TP.\n"
             "On a disc cotBeta is the RADIAL angle.",
             fontsize=7, va="top", ha="left", family="monospace", transform=tax.transAxes)
    fig.suptitle(f"Perfect tracks: each angle residual with the other angle restricted to "
                 f"|d| <= {cut:g}, per surface{title_extra}", fontsize=12)
    _cat_legend(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    return {"fig": fig, "table": table}


def _proj_validation(V, lim):
    """The study-19 cross-check against the producer's projOT*, per surface."""
    per, bad = {}, []
    for S in np.unique(V["surface"]):
        m = V["surface"] == S
        e = {"n": int(m.sum()),
             "du_p99_um": float(np.percentile(np.abs(V["du"][m]), 99) * 1e4),
             "dv_p99_um": float(np.percentile(np.abs(V["dv"][m]), 99) * 1e4),
             "dcotA_p99": float(np.percentile(np.abs(V["dcotA"][m]), 99)),
             "dcotB_p99": float(np.percentile(np.abs(V["dcotB"][m]), 99)),
             "sigU_ratio_median": float(np.median(V["rsu"][m])),
             "sigV_ratio_median": float(np.median(V["rsv"][m])),
             "sig_ratio_p1_p99": [float(np.percentile(np.r_[V["rsu"][m], V["rsv"][m]], q)) for q in (1, 99)]}
        per[SNAME[int(S)]] = e
        if (e["du_p99_um"] > lim["du_p99_cm"] * 1e4 or e["dv_p99_um"] > lim["dv_p99_cm"] * 1e4
                or e["dcotA_p99"] > lim["dcotA_p99"] or e["dcotB_p99"] > lim["dcotB_p99"]
                or abs(e["sigU_ratio_median"] - 1) > lim["sig_ratio_median_tol"]
                or abs(e["sigV_ratio_median"] - 1) > lim["sig_ratio_median_tol"]):
            bad.append(SNAME[int(S)])
    return per, bad


def study_ot_projection_targets(X, K, P, ax_row, out):
    """OT-only projection: what the refit's TARGET clusters and the
    BACKGROUND clusters inside a 4-sigma ellipse look like, by track class, on
    every surface (IL1-IL4 and ID1-ID4).

    WHY THIS IS SEPARATE FROM THE REST OF THE OMNIBUS. Every other study here
    reads the refit's per-crossing tables, which keep ONE module per surface and
    record the seed projection only where the seed and the KF-updated state share
    a module. This one needs neither restriction, so it projects the OT track
    itself (ot_projection.py) onto every module its ellipse overlaps, and uses
    the refit tables only as a cross-check of its helix, frame and Jacobian. It
    ignores X/K/P and streams its own inputs (--proj-inputs, default -i).

    DISCS. The helix meets a disc's mean-|z| plane on the side it heads to, then
    each candidate module's face (ot_projection.disc_s / surface_s); a disc
    module's local (u, v) is (r-phi, radius). The cross-check against the
    producer's projOT* holds on the disc crossings as on the barrel ones (per
    surface below).

    WHY PER SURFACE. There is no Kalman update between surfaces here, so IL1 and
    IL4 are two independent extrapolations of the same OT fit with different
    lever arms; pooling them would mix different cone sizes.

    WHY BY TRACK CLASS. The target is the majority-owner TP's cluster. On a
    contaminated OT track the projection itself is pulled, and the cluster of a
    TP that owns a foreign stub (B1) is the trap it sets for itself; separating
    classes says whether that trap is visible in position or angle.
    """
    import ot_projection as OPJ

    def _skip(msg):
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, "OT-only projection study SKIPPED:\n" + msg, fontsize=7,
                       wrap=True, va="center")
        out["ot_projection_targets"] = {"skipped": msg}
        print(f"    SKIPPED: {msg}")

    files = out.get("_proj_inputs") or out["_inputs"]
    geom = out.get("_geometry")
    if not geom or not os.path.exists(geom):
        return _skip("no module geometry JSON (--geometry); produce it with "
                     "L1Trigger/Phase3SmartPixels/test/dumpModuleGeometry_cfg.py")
    # THE VALIDATION GATE'S REFIT TABLE. projOT* is the OT track's own projection,
    # identical in every variant, so any refit table of the (possibly separate)
    # projection inputs validates it: a selected variant first, and among those the
    # most instrumented (projOT* is stored on more surfaces there).
    # A nano without any refit hit table (BR-GBL nanos) cannot make the cross-check:
    # the projection is then drawn unchecked, and every page says so.
    have = _variant_names(_keys(files[0]))
    sel = {v.name: v for v in out["_variants"]}
    cand = sorted(have, key=lambda n: (n not in sel, -(sel[n].mask if n in sel else n).count("A")))
    refit = None
    if cand:
        c = cand[0]
        refit = sel[c].hit if c in sel else CANONICAL_HIT if c == CANONICAL else COEXIST_HIT_PREFIX + c
    try:
        OPJ.check_inputs(files[0], with_refit=refit is not None, refit=refit)
    except SystemExit as e:
        return _skip(str(e))
    print(f"    validating against {refit}" if refit else
          "    NOT cross-checked: this nano has no Kalman refit hit table (projOT*)")
    nsig = 4.0
    step = [0]

    def _log(msg):
        step[0] += 1
        if step[0] % 10 == 0:
            print(msg)
    r = OPJ.run(files, geom, nsig=nsig, chunk=out.get("_proj_chunk", 10),
                nev=out.get("_proj_nev"), validate=refit is not None, log=_log, refit=refit)
    pulls = OPJ.param_pulls(files, nev=out.get("_proj_nev"))
    R, PR, V = r["rows"], r["proj"], r["validation"] or None
    classes = OPJ.TRACK_CLASSES
    tbc = r["tracks_by_class"]
    Ls = [S for S in r["surfaces"] if (PR["surface"] == S).any()]

    # ---- the cross-check gate, per surface ------------------------------
    lim = PROJ_VALIDATION_LIMITS
    if V is None:
        per_val, bad, val = {}, [], {"skipped": "no Kalman refit hit table in the input"}
    else:
        per_val, bad = _proj_validation(V, lim)
        val = {"n_refit_seed_crossings": V["n_refit"], "n_compared": V["n_compared"],
               "per_surface": per_val}
        if V["n_compared"] < 0.99 * V["n_refit"]:
            bad.append("n_compared")
    for nm, e in per_val.items():
        print(f"    cross-check vs refit projOT* {nm}: {e['n']} crossings, |du| p99 {e['du_p99_um']:.3f} um, "
              f"|dv| p99 {e['dv_p99_um']:.3f} um, |dcotB| p99 {e['dcotB_p99']:.2e}, "
              f"width ratio {e['sigU_ratio_median']:.4f}/{e['sigV_ratio_median']:.4f}")
    if bad:
        raise SystemExit(f"OT-only projection DISAGREES with the producer's seed projection on "
                         f"{bad}: {val}. Do not trust any result of this study.")
    if r["bound_ratio_max"] > 0.9:
        print(f"    WARNING: an overlapping module sat at {r['bound_ratio_max']:.2f} of the "
              f"candidate bound; widen BOUND_* in ot_projection.py")

    # ---- per class x surface tables --------------------------------------
    table = {}
    for ci, cname in enumerate(classes):
        table[cname] = {}
        for L in Ls:
            m = (PR["cls"] == ci) & (PR["surface"] == L)
            cv = m & PR["covered"]
            ae = m & PR["a_exists"]
            e = {"n_surface_projections": int(m.sum()), "n_covered": int(cv.sum()),
                 "n_lands": int((m & PR["lands"]).sum()), "n_target_exists": int(ae.sum()),
                 "n_target_inside": int((ae & PR["a_in"]).sum()),
                 "n_target_unprojectable": int((ae & PR["a_unprojectable"]).sum()),
                 "containment": float((ae & PR["a_in"]).sum() / max(ae.sum(), 1))
                 if ae.any() else float("nan")}
            for b in ("nB1", "nB2", "nB3"):
                e[f"mean_{b}_per_covered"] = float(PR[b][cv].mean()) if cv.any() else float("nan")
            ld = m & PR["lands"]
            for s_ in ("su", "sv", "sCotA", "sCotB"):
                e[f"median_{s_}"] = float(np.median(PR[s_][ld])) if ld.any() else float("nan")
            rm = (R["cls"] == ci) & (R["surface"] == L)
            e["residuals"] = {OPJ.CATEGORIES[c]: {q: _proj_mad_rms(R[q][rm & (R["cat"] == c)].astype(np.float64))
                                                  for q, _, _ in PROJ_QTY} for c in range(5)}
            table[cname][SNAME[L]] = e

    excl = {k: tbc[k] for k in ("tie", "no-owner", "unjoined", "covariance-absent")}
    pull_txt = "  ".join(f"{p} {pulls[p]['mad']:.2f}" for p in OPJ.HPAR)
    excl_txt = ", ".join(f"{k} {v:,}" for k, v in excl.items())
    cls_txt = "  ".join(f"{c} {tbc[c]:,}" for c in classes)

    # ---- summary row on the omnibus grid ---------------------------------
    ax = ax_row[0]
    xp = np.arange(len(Ls))
    cols_ = [OSU.C_FIT, OSU.C_CORR, OSU.C_6, OSU.C_ALT, OSU.C_5, OSU.C_OT]
    cont = {}
    for ci, cname in enumerate(classes):
        cont[cname] = np.array([table[cname][SNAME[L]]["containment"] for L in Ls], float)
        ax.plot(xp, cont[cname], marker="o", ms=4, color=cols_[ci % len(cols_)], lw=2.2 if ci == 0 else 1.2,
                label=f"{PROJ_CLASS_WORDS.get(cname, cname)} ({tbc[cname]:,} tracks)")
    surface_axis(ax, Ls)
    ax.set_ylabel("own cluster inside the 4σ ellipse  (higher is better)")
    ax.set_ylim(0, 1.02)
    ax.legend()
    c0 = classes[0]
    OSU.say(ax, f"The OT track alone: its 4σ ellipse holds the own cluster in {OSU.span(100 * cont[c0], '{:.0f}')} % of "
                f"projections for tracks whose stubs all come from one particle, lowest on "
                f"{SNAME[Ls[int(np.nanargmin(cont[c0]))]]}",
            "Naive projection: the OT track's helix and covariance carried to each SmartPixels surface with no "
            "update and no scattering term. Fraction of surface projections with an own cluster on the surface "
            "whose own cluster lies inside the 4σ ellipse, per surface. Own cluster: of the particle that made "
            "most of the track's stubs. One curve per kind of OT track, by where its stubs come from. Read: what a "
            "search sized by the OT covariance would miss before any SmartPixels cluster is used; tracks with a "
            "stub from another particle or from none point less well.")
    ax = ax_row[1]
    tots = {}
    for ci, cname in enumerate(classes):
        tots[cname] = np.array([sum(table[cname][SNAME[L]][f"mean_nB{b}_per_covered"] for b in (1, 2, 3)) for L in Ls], float)
        ax.plot(xp, tots[cname], marker="o", ms=4, color=cols_[ci % len(cols_)], lw=2.2 if ci == 0 else 1.2,
                label=PROJ_CLASS_WORDS.get(cname, cname))
    surface_axis(ax, Ls)
    ax.set_yscale("log")
    ax.set_ylabel("other clusters inside the 4σ ellipse, mean per projection  (lower is better)")
    ax.legend()
    OSU.say(ax, f"That ellipse also holds {OSU.span(tots[c0], '{:.2g}')} clusters of other particles per projection, "
                f"most on {SNAME[Ls[int(np.nanargmax(tots[c0]))]]} (tracks whose stubs all come from one particle)",
            "Mean number of clusters that are not the particle's own inside the same 4σ ellipse of the OT track's "
            "projection, per surface projection that lands on a module, per surface and kind of OT track; log "
            "scale. Read: the number of wrong candidates a selection has to reject on each surface if the window "
            "is the OT track's own ellipse; it grows with the extrapolation distance and with the occupancy.")
    # ---- the study's own pages: validation + class counts, then per surface
    defs = _glossary_text(width=58, terms=PROJ_TERMS)
    with OSU.Pages(out, "spix_ot_projection") as pdf:
        pdf.table(
            "Naive projection (OT track alone): cross-check of the OT-only projection against the producer's projOT*",
            ["surface", "crossings", "|du| p99 [um]", "|dv| p99 [um]", "|dcotA| p99", "|dcotB| p99",
             "sigma_u ratio med", "sigma_v ratio med", "ratio p1", "ratio p99"],
            [[nm, f"{e['n']:,}", OSU.fmt(e["du_p99_um"]), OSU.fmt(e["dv_p99_um"]),
              OSU.fmt(e["dcotA_p99"], "{:.2e}"), OSU.fmt(e["dcotB_p99"], "{:.2e}"),
              OSU.fmt(e["sigU_ratio_median"], "{:.4f}"), OSU.fmt(e["sigV_ratio_median"], "{:.4f}"),
              OSU.fmt(e["sig_ratio_p1_p99"][0], "{:.3f}"), OSU.fmt(e["sig_ratio_p1_p99"][1], "{:.3f}")]
             for nm, e in per_val.items()],
            notes=[f"{r['n_events']:,} events; "
                   + (f"validation refit table {refit}; {V['n_compared']:,} of {V['n_refit']:,} crossings with "
                      "projOT* compared (same module as the producer)." if V is not None else
                      "NOT CROSS-CHECKED: the input has no Kalman refit hit table (projOT*)."),
                   "Limits: |du|,|dv| p99 < 1 um, |dcotA| p99 < 2e-3, |dcotB| p99 < 5e-3, width-ratio "
                   "medians within 2%. Widths: ours central differences (disc perturbations refined",
                   "past the 1 um Newton stop), the producer's one-sided. Disc u = r-phi, v = radius.",
                   "OT tracks by where their stubs come from: "
                   + "; ".join(f"{PROJ_CLASS_WORDS.get(c, c)} {tbc[c]:,}" for c in classes),
                   "Left out (no particle to aim at): "
                   + "; ".join(f"{PROJ_EXCLUDED_WORDS[k]} {v:,}" for k, v in excl.items()),
                   f"OT fit pull widths (MAD; 1 = honest): {pull_txt}"])
        crows = []
        for cname in classes:
            for L in Ls:
                e = table[cname][SNAME[L]]
                crows.append([cname, SNAME[L], f"{e['n_surface_projections']:,}", f"{e['n_target_exists']:,}",
                              OSU.fmt(e["containment"]),
                              OSU.fmt(sum(e[f"mean_nB{b}_per_covered"] for b in (1, 2, 3)), "{:.2f}"),
                              OSU.fmt(e["mean_nB1_per_covered"], "{:.2f}"), OSU.fmt(e["mean_nB2_per_covered"], "{:.2f}"),
                              OSU.fmt(e["mean_nB3_per_covered"], "{:.2f}"),
                              OSU.fmt(e["median_su"] * 1e4, "{:.0f}"), OSU.fmt(e["median_sv"] * 1e4, "{:.0f}")])
        pdf.table("Naive projection (OT track alone): own cluster inside the ellipse and other clusters in it, per kind "
                  "of track and surface",
                        ["kind of track", "surface", "projections", "with an own cluster", "own inside", "others inside, mean",
                         "of a particle that gave a stub", "of another particle", "of no particle",
                         "median sigma_u [um]", "median sigma_v [um]"], crows,
                        notes=["own inside = fraction of projections with an own cluster whose own cluster is inside the "
                               "4-sigma ellipse; others inside: mean per projection that lands on a module.",
                               "sigma_u/v: projected OT-fit width on the module(s) the helix lands on "
                               "(disc v = radius)."])
        for L in Ls:
            fig = plt.figure(figsize=(26, 3.0 * len(classes) + 2.0))
            gs = fig.add_gridspec(len(classes), len(PROJ_QTY) + 1,
                                  width_ratios=[1] * len(PROJ_QTY) + [1.25])
            inl = (R["surface"] == L) & np.isin(R["cat"], (0, 2, 3, 4))
            disc = SPN.is_disc_surface(L)
            for qi, (q, qlab, sc) in enumerate(PROJ_QTY):
                v = R[q][inl].astype(np.float64) * sc
                if q == "d":
                    edges = np.linspace(0, 10, 81)
                else:
                    hi = np.nanpercentile(np.abs(v), 99.5) if np.isfinite(v).any() else 1.0
                    edges = np.linspace(-hi, hi, 81)
                if disc:
                    qlab = qlab.replace("du  [um]", "du (r-phi)  [um]").replace("dv  [um]", "dv (radius)  [um]")
                for ci, cname in enumerate(classes):
                    ax = fig.add_subplot(gs[ci, qi])
                    base = (R["surface"] == L) & (R["cls"] == ci)
                    # ONE common normalisation for every category in the panel:
                    # the total of A-in + A-out + B1 + B2 + B3. That keeps the
                    # relative proportions (how much background per target) and
                    # makes A-in and A-out -- two halves of one distribution split
                    # at d = nsig -- join continuously at the ellipse boundary.
                    xall = R[q][base].astype(np.float64)
                    n_all = int(np.isfinite(xall).sum())
                    for c in range(5):
                        x = R[q][base & (R["cat"] == c)].astype(np.float64) * sc
                        x = x[np.isfinite(x)]
                        if not len(x):
                            continue
                        h, _ = np.histogram(np.clip(x, edges[0], edges[-1]), edges)
                        ax.stairs(h / n_all, edges, **PROJ_CAT_STYLE[c])
                    if q == "d":
                        ax.axvline(nsig, color="#555", lw=0.8, ls=":")
                    ax.set_yscale("log")
                    ax.tick_params(labelsize=6)
                    ax.grid(alpha=.25)
                    if ci == len(classes) - 1:
                        ax.set_xlabel(qlab + "   (edge bins hold overflow)", fontsize=7)
                    if qi == 0:
                        e = table[cname][SNAME[L]]
                        ax.set_ylabel(f"{cname}\nfraction of all clusters\nin panel / bin\n"
                                      f"containment {e['containment']:.3f}\n"
                                      f"({e['n_target_inside']:,}/{e['n_target_exists']:,})", fontsize=7)
                    if ci == 0:
                        ax.set_title(qlab, fontsize=8)
            tax = fig.add_subplot(gs[:, -1])
            tax.axis("off")
            tax.text(0.0, 1.0,
                     f"{SNAME[L]}: OT-only projection, no KF update between surfaces\n"
                     f"{r['n_events']:,} events.  Tracks per class: {cls_txt}\n"
                     f"EXCLUDED (no class): {excl_txt}\n"
                     f"OT fit pull widths (MAD): {pull_txt}\n"
                     f"Counts and widths per category: next page.\n\n" + defs,
                     fontsize=5.4, va="top", ha="left", family="monospace",
                     transform=tax.transAxes, wrap=True)
            fig.suptitle(f"The OT track's projection onto {SNAME[L]}: own and other clusters inside the {nsig:g}σ ellipse, "
                         "by kind of OT track", fontsize=12)
            _cat_legend(fig)
            fig.tight_layout(rect=(0, 0.045, 1, 0.975))
            pdf.savefig(fig, caption=f"Naive projection onto {SNAME[L]}: per kind of OT track (lines of panels; 'perfect' = all stubs "
                        "from one particle, 'foreign' = stubs from another particle, 'fake' = stubs from none), the "
                        "distributions of cluster minus projection in the two local directions (du, dv), of the "
                        "distance in units of the OT covariance, and of the two angle differences, for the own "
                        "cluster and for the other clusters inside the ellipse. Read: how well position and angle "
                        "separate the own cluster from the others on this surface.")
            plt.close(fig)
            rows_t = []
            for cname in classes:
                for c in range(5):
                    rr = table[cname][SNAME[L]]["residuals"][OPJ.CATEGORIES[c]]
                    rows_t.append([cname, OPJ.CATEGORIES[c], f"{rr['du']['n']:,}"]
                                  + [OSU.fmt(rr[q]["mad"] * sc, "{:.1f}" if sc > 1 else "{:.3f}")
                                     for q, _, sc in PROJ_QTY])
            pdf.table(f"Naive projection, {SNAME[L]}: clusters and robust widths (MAD x 1.4826) "
                                 f"per class and category",
                            ["class", "category", "n clusters", "du [um]", "dv [um]", "d [sigma]",
                             "dcotA", "dcotB"], rows_t,
                            notes=["Widths of the histograms on the previous page; du, dv in the cluster's "
                                   "module frame" + (" (disc: r-phi, radius)." if disc else ".")])
        # ---- perfect tracks, one angle cut on the other angle -------------
        # A 1D look at the 2D (dcotAlpha, dcotBeta) distribution: each angle's
        # residual with the OTHER restricted to |d| <= PROJ_CROSS_CUT, per
        # surface, barrel and disc on separate pages.
        crosscut = {}
        for grp, title in (([L for L in Ls if not SPN.is_disc_surface(L)], " (barrel)"),
                           ([L for L in Ls if SPN.is_disc_surface(L)], " (discs)")):
            if not grp:
                continue
            cc = _draw_proj_crosscut(R, grp, nsig, r["n_events"], tbc["perfect"], title)
            pdf.savefig(cc["fig"], caption="Tracks whose stubs all come from one particle" + title + ": each angle difference "
                        "(cluster minus projection) with the other angle required to be small, per surface, for the "
                        "own cluster and for the other clusters inside the ellipse. Read: whether one angle still "
                        "separates own from other clusters once the other angle has been used.")
            plt.close(cc["fig"])
            crosscut.update(cc["table"])
            rows_c = []
            for nm, blocks in cc["table"].items():
                for blk, cats in blocks.items():
                    for cat, e in cats.items():
                        rows_c.append([nm, blk, cat, f"{e['n_with_both_angles']:,}", f"{e['n_after_cut']:,}",
                                       OSU.fmt(e["kept_fraction"]), OSU.fmt(e["mad"]), OSU.fmt(e["rms"])])
            pdf.table("Naive projection (OT track alone): perfect tracks, angle residuals after the other-angle cut"
                            + title, ["surface", "panel", "category", "n (both angles)", "n after cut",
                                      "kept", "MAD width", "RMS"], rows_c)
    for cname in classes:
        print(f"    {cname:13s} " + "  ".join(
            f"{SNAME[L]} cont {table[cname][SNAME[L]]['containment']:.3f} "
            f"B/cov {sum(table[cname][SNAME[L]][f'mean_nB{b}_per_covered'] for b in (1, 2, 3)):.2f}"
            for L in Ls))
    out["ot_projection_targets"] = {
        "n_events": r["n_events"], "nsig": nsig, "surfaces": [SNAME[L] for L in Ls],
        "tracks_by_class": tbc, "excluded": excl,
        "ot_fit_pulls": pulls, "validation_vs_refit": val, "validation_refit_table": refit,
        "candidate_bound_ratio_max": r["bound_ratio_max"], "per_class_surface": table,
        "perfect_crosscut": crosscut}
    mon = out["_monitor"].setdefault("study19_ot_projection", {})
    mon.update({"n_events": r["n_events"],
                "containment_perfect": {SNAME[L]: table["perfect"][SNAME[L]]["containment"] for L in Ls},
                "background_per_covered_perfect": {
                    SNAME[L]: sum(table["perfect"][SNAME[L]][f"mean_nB{b}_per_covered"] for b in (1, 2, 3))
                    for L in Ls},
                "median_sigma_u_um_perfect": {SNAME[L]: table["perfect"][SNAME[L]]["median_su"] * 1e4 for L in Ls},
                "validation": {nm: {k: e[k] for k in ("du_p99_um", "sigU_ratio_median", "sigV_ratio_median")}
                               for nm, e in per_val.items()},
                "ot_fit_pull_mad": {p: pulls[p]["mad"] for p in OPJ.HPAR}})


# ---- (20) refit-update projection: A vs B under the projection a refit uses --
REFIT_VAR_STYLE = {"none": dict(color=OSU.C_OT, ls=":", lw=2.0),
                   "innovation": dict(color=OSU.C_FIT, ls="-", lw=1.6),
                   "producer": dict(color=OSU.C_CORR, ls="-", lw=1.6),
                   "tuned": dict(color=OSU.C_5, ls="--", lw=1.2),
                   "oracle": dict(color=OSU.INK, ls="--", lw=1.2)}
REFIT_VAR_WORDS = {"none": "no update: the OT track's projection (baseline)",
                   "innovation": "update with the cluster closest in track + cluster errors",
                   "producer": "update with the cluster the Kalman refit's own rule picks",
                   "tuned": "the refit's rule with the old tuned weights",
                   "oracle": "update with the own cluster (truth; the ceiling)"}
# The replay must reproduce the producer's running projection, or the update here
# is not the refit's. WHAT CAN AND CANNOT CLOSE: the producer's crossings are
# single-precision (GlobalPoint / LocalPoint are float), and its Jacobian is a
# one-sided difference over steps of 1e-6 (rInv) .. 1e-3 cm (z0, d0), so every
# column carries ~1% float noise (measured: emulating float32 crossing points in
# this replay moves its own widths by +-0.7-0.9% p1/p99 at the first visited
# surface, the same spread as against the producer). The FIRST visited surface
# (the OT state) closes exactly in position (p99 0.01 um); after each update the
# noise is carried into the state (larger where the innovation is large), so the
# later surfaces close in the MEDIAN (position and width) with a float-noise band.
# Gated: the path (every recorded crossing on the emulated visit sequence, in
# order), the first visits, the per-surface medians and the width band q05-q95,
# and the selection closure (box window + metric re-derive the producer's pick).
# Re-baselined 2026-10-01 (canon_v2 AAAA, alphaBeta, discs, 10 events): width-ratio
# medians 0.9995-1.0005; q05/q95 0.98/1.02 on IL1-IL3, 0.950-0.957/1.049-1.054 on
# ID1-ID3 (one to three disc updates carry the noise); |du|/sigma p50 <= 0.04;
# first visits p99 <= 0.015 um; selection 0.999-1.000; path 0 off / 0 out of order.
REFIT_REPLAY_LIMITS = {"pos_p50_sig": 0.1, "sig_ratio_median_tol": 0.01, "sig_ratio_q05_min": 0.93,
                       "sig_ratio_q95_max": 1.07, "first_visit_pos_p99_cm": 1e-5,
                       "selection_agreement_min": 0.99, "path_bad_frac_max": 1e-3}


def _refit_tables(res, classes):
    """per variant x class x surface: containment, widths, background, selection."""
    tab = {}
    for v, d in res["variants"].items():
        P, S = d["proj"], d["sel"]
        tab[v] = {}
        for ci, cname in enumerate(classes):
            tab[v][cname] = {}
            for L in res["surfaces"]:
                m = (P["cls"] == ci) & (P["surface"] == L)
                ae, cv, ld = m & P["a_exists"], m & P["covered"], m & P["lands"]
                ms = (S["cls"] == ci) & (S["surface"] == L)
                sa = ms & S["a_in"]
                sn = ms & ~S["a_in"]
                e = {"n_surface_projections": int(m.sum()),
                     "containment": float((ae & P["a_in"]).sum() / ae.sum()) if ae.any() else float("nan"),
                     "median_su_um": float(np.median(P["su"][ld]) * 1e4) if ld.any() else float("nan"),
                     "median_sv_um": float(np.median(P["sv"][ld]) * 1e4) if ld.any() else float("nan"),
                     "B_per_covered": float((P["nB1"] + P["nB2"] + P["nB3"])[cv].mean()) if cv.any() else float("nan"),
                     "n_A_in_exists": int(sa.sum())}
                if v != "none":
                    for lab, code in (("A-in", 0), ("B1", 2), ("B2", 3), ("B3", 4), ("none", -1)):
                        e[f"chosen_{lab}_given_A_in"] = float((S["chosen"][sa] == code).mean()) if sa.any() else float("nan")
                    e["update_without_target"] = float((S["chosen"][sn] >= 0).mean()) if sn.any() else float("nan")
                tab[v][cname][SNAME[L]] = e
    return tab


def _replay_closure(V, lim):
    """Per-surface closure of the replay against the producer (see REFIT_REPLAY_LIMITS)."""
    rows = V["rows"]
    row = V["row"]
    # rows["first"]: a track's first recorded crossing, compared at the OT state
    per, bad = {}, []
    for S in np.unique(V["surface"]):
        m = V["surface"] == S
        sx, sy = rows["sigX_proj"][row[m]], rows["sigY_proj"][row[m]]
        with np.errstate(divide="ignore", invalid="ignore"):
            nu = np.where(sx > 0, np.abs(V["du"][m]) / sx, np.nan)
            nv = np.where(sy > 0, np.abs(V["dv"][m]) / sy, np.nan)
        nu, nv = nu[np.isfinite(nu)], nv[np.isfinite(nv)]
        fv = rows["first"][row[m]]
        acc = (rows["surface"] == S) & rows["accepted"]
        allr = rows["surface"] == S
        e = {"n": int(m.sum()),
             "du_p50_um": float(np.median(np.abs(V["du"][m])) * 1e4),
             "du_p99_um": float(np.percentile(np.abs(V["du"][m]), 99) * 1e4),
             "dv_p50_um": float(np.median(np.abs(V["dv"][m])) * 1e4),
             "dv_p99_um": float(np.percentile(np.abs(V["dv"][m]), 99) * 1e4),
             "du_over_sigma_p50": float(np.median(nu)), "du_over_sigma_p99": float(np.percentile(nu, 99)),
             "dv_over_sigma_p50": float(np.median(nv)), "dv_over_sigma_p99": float(np.percentile(nv, 99)),
             "sigu_ratio_median": float(np.median(V["rsu"][m])),
             "sigv_ratio_median": float(np.median(V["rsv"][m])),
             "sig_ratio_q05": float(min(np.percentile(V["rsu"][m], 5), np.percentile(V["rsv"][m], 5))),
             "sig_ratio_q95": float(max(np.percentile(V["rsu"][m], 95), np.percentile(V["rsv"][m], 95))),
             "within_2pct": float(np.mean((np.abs(V["rsu"][m] - 1) < 0.02) & (np.abs(V["rsv"][m] - 1) < 0.02))),
             "within_5pct": float(np.mean((np.abs(V["rsu"][m] - 1) < 0.05) & (np.abs(V["rsv"][m] - 1) < 0.05))),
             "n_first_visit": int(fv.sum()),
             "first_visit_pos_p99_um": (float(np.percentile(np.r_[np.abs(V["du"][m][fv]), np.abs(V["dv"][m][fv])], 99) * 1e4)
                                        if fv.any() else float("nan")),
             "selection_agreement": float(rows["same_pick"][acc].mean()) if acc.any() else float("nan"),
             "window_mult_agreement": float((rows["emu_mult"][allr] == rows["windowMult"][allr]).mean()) if allr.any() else float("nan"),
             "truncation_agreement": float((rows["emu_truncated"][allr] == rows["windowTruncated"][allr]).mean()) if allr.any() else float("nan")}
        per[SNAME[int(S)]] = e
        if (e["du_over_sigma_p50"] > lim["pos_p50_sig"] or e["dv_over_sigma_p50"] > lim["pos_p50_sig"]
                or abs(e["sigu_ratio_median"] - 1) > lim["sig_ratio_median_tol"]
                or abs(e["sigv_ratio_median"] - 1) > lim["sig_ratio_median_tol"]
                or e["sig_ratio_q05"] < lim["sig_ratio_q05_min"] or e["sig_ratio_q95"] > lim["sig_ratio_q95_max"]
                or (fv.any() and e["first_visit_pos_p99_um"] > lim["first_visit_pos_p99_cm"] * 1e4)
                or (acc.any() and e["selection_agreement"] < lim["selection_agreement_min"])
                or (allr.any() and e["window_mult_agreement"] < lim["selection_agreement_min"])):
            bad.append(SNAME[int(S)])
    n = len(rows["surface"])
    path = {"n_rows": int(n), "off_path": int(rows["off_path"].sum()), "order_bad": int(rows["order_bad"].sum())}
    if n and (path["off_path"] + path["order_bad"]) > lim["path_bad_frac_max"] * n:
        bad.append("path")
    return {"per_surface": per, "path": path, "n_bad_det": int(V["n_bad_det"])}, bad


def _replay_decomposition(V):
    """On the CORRECT accepted hits (selected cluster of the OT track's TP), per
    surface: the KF innovation pull in u, v from the replayed prediction, and the
    three-way split of each angle's innovation -- the measurement against truth
    over the cluster sigma (the sigma table's share), the PREDICTED track angle
    against truth over the track's own projected sigma (the projection
    covariance's share), and the innovation over their quadrature sum."""
    D, rows = V["decomposition"], V["rows"]
    r = D["row"]
    good = (rows["selHitClass"][r] == 0)
    out = {}
    for S in np.unique(D["surface"]):
        m = good & (D["surface"] == S)
        if m.sum() < 20:
            continue
        rr = r[m]
        e = {"n": int(m.sum())}
        for ax_, meas, sigc, pred, strk in (("u", "recoLocalX", "sigX", "u_pred", "su_trk"),
                                            ("v", "recoLocalY", "sigY", "v_pred", "sv_trk")):
            inn = (rows[meas][rr] - D[pred][m]) / np.sqrt(D[strk][m] ** 2 + rows[sigc][rr] ** 2)
            c, fo = OSU.core_rms(inn)
            e[f"innovation_pull_{ax_}"] = {"core_rms": c, "frac_out": fo, "full_rms": OSU.full_rms(inn),
                                           **OSU.coverage(inn)}
        for ang, meas, sig, truth, pred, strk, has in (
                ("alpha", "recoCotAlpha", "sigAlpha", "tpLocalCotAlpha", "a_pred", "sa_trk", "hasAlpha"),
                ("beta", "recoCotBeta", "sigBeta", "tpLocalCotBeta", "b_pred", "sb_trk", "hasBeta")):
            ok = rows[has][rr] & (rows[truth][rr] > SENTINEL) & (rows[sig][rr] > 0)
            if ok.sum() < 20:
                continue
            mm, sg, t = rows[meas][rr][ok], rows[sig][rr][ok], rows[truth][rr][ok]
            h0, st = D[pred][m][ok], D[strk][m][ok]
            parts = {"measurement_vs_truth": (mm - t) / sg,
                     "track_prediction_vs_truth": (h0 - t) / np.maximum(st, 1e-12),
                     "innovation": (mm - h0) / np.sqrt(st ** 2 + sg ** 2)}
            e[ang] = {k: {"core_rms": OSU.core_rms(x)[0], "full_rms": OSU.full_rms(x),
                          "width68": OSU.width68(x)} for k, x in parts.items()}
            e[ang]["median_sigma_meas"] = float(np.median(sg))
            e[ang]["median_sigma_track"] = float(np.median(st))
        out[SNAME[int(S)]] = e
    return out


def _refit_explain_page(res, rep, mask, nsig, cfg):
    fig = plt.figure(figsize=(11, 14))
    fig.text(0.04, 0.975, f"Refit-update projection ({mask}): what the A / B populations look like\n"
             f"under the projection a refit actually uses", fontsize=13, fontweight="bold", va="top")
    surf_txt = ", ".join(SNAME[s] for s in res["surfaces"])
    txt = (
        "WHAT IS DONE\n"
        f"Every OT track (L1TTrack helix + fit covariance) visits the active surfaces ({surf_txt}) in\n"
        "PATH order along the OT helix, OUTERMOST FIRST, as the producer does (e.g. IL4, IL3, IL2, IL1 for a\n"
        "central track; ID4, ID3, ID2, ID1, IL1 for a forward one; a disc is on the path when the helix\n"
        "meets its plane within its radial extent). At each surface the track is projected onto every\n"
        f"module its {nsig:g}-sigma ellipse overlaps (the naive-projection study's code; a disc: the side the track heads to),\n"
        "every cluster is labelled A-in / A-out / B1 / B2 / B3, the variant's metric picks the best\n"
        "in-ellipse cluster, and the track is UPDATED on it before the next surface is projected. The first\n"
        f"visited surface has had no update, so it equals the naive projection. At most {cfg['maxKFUpdates']} updates.\n\n"
        "UPDATE (mirrors the seedlessRefit producer term for term)\n"
        "Sequential scalar Kalman updates in local x, y, then cotAlpha, cotBeta, linearised about the\n"
        "pre-update state (the projection, and so the Jacobian, is recomputed at every surface); a scalar\n"
        "with r^2/S > 2e6 is skipped; Jacobian columns with |H| > 1e4 are zeroed; no update where the\n"
        f"predicted |cot| > 12. Angles used by the emulated variants: {res['use_angles']} (the producer's:\n"
        f"{cfg['useAngles']}).\n"
        + ("COVARIANCE MODEL: CALIBRATED (" + os.path.basename(res["calibration"]) + "), BARREL SURFACES\n"
           "ONLY (the v3 calibration has no disc material or disc seed groups). Seed = reported covariance +\n"
           "a correlated deficit per (OT-track group, stub count, pT bin); Highland scattering on the tkLayout\n"
           "Phase-2 planes x1; the cluster size/angle R lookup.\n\n"
           if res.get("calibration") else
           "COVARIANCE MODEL: the PRODUCER'S. The cluster's own errors (CPE sigX/sigY, sensor sigAlpha/sigBeta,\n"
           "the emulator's sigma table); at every visited surface after the first update, process noise\n"
           "Q = theta0^2 nCross (J_T J_T^T + J_L J_L^T), theta0 = 0.00075 / p, nCross = traversed surfaces\n"
           "since the last constraint (layers within their |z|, discs within their radius, +-1 cm), kink at\n"
           "the last constraint's radius (the same for a disc); the seed is the reported covariance.\n\n")
        + "THE FOUR RANKING METRICS, and the baseline\n"
        "  none        no update at all: the naive (OT-only) projection to every surface.\n"
        "  innovation  d^2 = r^T (J C J^T + R)^-1 r over (du, dv, dcotAlpha, dcotBeta), nothing tuned;\n"
        "              a missing angle is dropped from the form and replaced by its mean, 1.\n"
        "  producer    seedlessRefit's selection: (du/sigX)^2 + (dv/sigY)^2 + (dcotA/sigA)^2 + (dcotB/sigB)^2,\n"
        "              each term over the CLUSTER'S error only, unit weights; a missing angle adds 0.\n"
        "  tuned       the same terms weighted (1, 2, 16384, 16384) (the retired chi2 weight scan; STALE: pre-Q covariance).\n"
        "  oracle      truth: the majority-owner TP's cluster when inside the ellipse, else no update.\n"
        "All variants choose among the SAME candidates: every cluster inside the ellipse on every\n"
        "overlapping module (the producer: a box on ONE module, the first 8 in readout order).\n\n"
        "VALIDATION: REPLAY AGAINST CMSSW (table on the next page)\n"
        "The update is fed exactly the clusters the producer selected, along its visit sequence (rebuilt\n"
        "from the OT helix; Q added at every visited surface after the first update, as the producer does,\n"
        f"also where it recorded no crossing), with ITS useAngles ({cfg['useAngles']}); it must reproduce the\n"
        "recorded running projection (projLocal*, projSig*, projCot*) on every surface. The first visited\n"
        "surface closes exactly; later ones in the median, within a float-noise band: the producer's\n"
        "crossing points are single precision and its one-sided Jacobian steps are 1e-6..1e-3, so each\n"
        "column carries ~1% noise that later updates carry on (emulating float32 crossings in this replay\n"
        "reproduces the spread). SELECTION closure: the producer's box windows (barrel "
        f"{'/'.join(f'{x:g}' for x in cfg['windowRPhi'])} x\n"
        f"{'/'.join(f'{x:g}' for x in cfg['windowZ'])} cm, discs "
        f"{'/'.join(f'{x:g}' for x in cfg['windowDiscRPhi'])} x {'/'.join(f'{x:g}' for x in cfg['windowDiscR'])} cm), "
        f"the first {cfg['maxHitsPerWindow']} in readout order and its metric re-derive\n"
        "its pick, window multiplicity and truncation from the cluster table.\n\n"
        + (f"path: {rep['path']['n_rows']:,} recorded crossings, {rep['path']['off_path']} off the emulated path, "
           f"{rep['path']['order_bad']} out of order; cluster/module mismatches {rep['n_bad_det']}.\n\n" if rep else
           "THIS INPUT HAS NO KALMAN REFIT HIT TABLE: the replay was not made on it.\n\n")
        + "EXCLUDED TRACKS are as in the naive projection (tie / no-owner / unjoined / covariance absent); track\n"
        "classes, A and B categories are defined on the naive projection pages.")
    fig.text(0.04, 0.93, txt, fontsize=7.8, va="top", family="monospace")
    return fig


def _refit_summary_page(tab, res, classes, variants):
    Ls = res["surfaces"]
    qs = [("containment", "target containment  [fraction]", False),
          ("median_su_um", "median projected sigma_u  [um]", True),
          ("B_per_covered", "background clusters per covered projection  [count]", True),
          ("chosen_A-in_given_A_in", "P(chosen = A-in | A-in exists)  [fraction]", False)]
    fig, axs = plt.subplots(len(classes), len(qs), figsize=(19, 3.0 * len(classes) + 1.8), squeeze=False)
    from matplotlib.lines import Line2D
    for ci, cname in enumerate(classes):
        for qi, (key, lab, logy) in enumerate(qs):
            ax = axs[ci][qi]
            for v in variants:
                if key.startswith("chosen") and v == "none":
                    continue
                y = [tab[v][cname][SNAME[L]].get(key, np.nan) for L in Ls]
                ax.plot(range(len(Ls)), y, "o-", ms=3, **REFIT_VAR_STYLE[v])
            ax.set_xticks(range(len(Ls)), [SNAME[L] for L in Ls])
            ax.grid(alpha=.3, which="both")
            ax.tick_params(labelsize=7)
            if logy:
                ax.set_yscale("log")
            if ci == 0:
                ax.set_title(lab, fontsize=9)
            if qi == 0:
                ax.set_ylabel(cname, fontsize=8)
    fig.legend([Line2D([0], [0], **REFIT_VAR_STYLE[v]) for v in variants], variants,
               loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=len(variants), fontsize=9, frameon=False)
    fig.suptitle("Refit-update projection, per track class and surface: containment, window width, "
                 "background in reach, and how often the metric chose the target", fontsize=11)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    return fig


def _refit_surface_page(res, L, cls_sel, title, variants, nsig):
    fig, axs = plt.subplots(len(variants), len(PROJ_QTY), figsize=(24, 2.8 * len(variants) + 1.8),
                            squeeze=False)
    ref = res["variants"]["none"]["rows"]
    inl = (ref["surface"] == L) & np.isin(ref["cls"], cls_sel) & np.isin(ref["cat"], (0, 2, 3, 4))
    for qi, (q, qlab, sc) in enumerate(PROJ_QTY):
        vv = ref[q][inl].astype(np.float64) * sc
        if q == "d":
            edges = np.linspace(0, 10, 81)
        else:
            hi = np.nanpercentile(np.abs(vv), 99.5) if np.isfinite(vv).any() else 1.0
            edges = np.linspace(-hi, hi, 81)
        for vi, v in enumerate(variants):
            ax = axs[vi][qi]
            R = res["variants"][v]["rows"]
            base = (R["surface"] == L) & np.isin(R["cls"], cls_sel)
            n_all = int(np.isfinite(R[q][base].astype(np.float64)).sum())
            for c in range(5):
                x = R[q][base & (R["cat"] == c)].astype(np.float64) * sc
                x = x[np.isfinite(x)]
                if not len(x):
                    continue
                h, _ = np.histogram(np.clip(x, edges[0], edges[-1]), edges)
                ax.stairs(h / max(n_all, 1), edges, **PROJ_CAT_STYLE[c])
            if q == "d":
                ax.axvline(nsig, color="#555", lw=0.8, ls=":")
            ax.set_yscale("log")
            ax.grid(alpha=.25)
            ax.tick_params(labelsize=6)
            if vi == 0:
                ax.set_title(qlab, fontsize=8)
            if qi == 0:
                ax.set_ylabel(f"{v}\nfraction of all\nclusters in panel / bin", fontsize=7)
            if vi == len(variants) - 1:
                ax.set_xlabel(qlab + "   (edge bins hold overflow)", fontsize=7)
    fig.suptitle(f"{SNAME[L]}, {title}: A / B residuals against the projection each variant makes here "
                 f"(the first visited surface of a track is identical for all variants)"
                 + ("; disc: du = r-phi, dv = radius" if SPN.is_disc_surface(L) else ""), fontsize=11)
    _cat_legend(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    return fig


def study_ot_refit_projection(X, K, P, ax_row, out):
    """Refit-update projection: the A vs B picture under the projection a
    refit actually uses -- outside-in along the OT track's path over the active
    surfaces (IL1-IL4 and ID1-ID4), choosing and updating at each -- for four
    ranking metrics plus the no-update baseline. See ot_refit_projection.

    WHY FOUR METRICS. Which cluster a refit updates on decides everything after
    it: a wrong choice pulls the state, and the next surface's window is centred
    on the pulled state. The producer's metric never uses the track's own
    uncertainty; the innovation chi2 does; the tuned weights are an empirical
    approximation of it; the oracle is the ceiling. Running all four on the same
    candidates shows how much of the gap to the ceiling each closes.

    WHY THE REPLAY GATE. The update is a reimplementation; replaying the
    producer's own selections must reproduce its recorded running projection
    (REFIT_REPLAY_LIMITS, per surface, discs included), and its windows + metric
    must re-derive the clusters it picked, or the study measures a different refit.
    The replay uses the producer's useAngles (read from the nano's ParameterSets);
    --refit-use-angles sets the emulated variants' (alphaBeta default, alpha option).
    """
    import ot_refit_projection as RPJ
    import ot_projection as OPJ

    def _skip(msg):
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, "refit-update projection SKIPPED:\n" + msg, fontsize=7,
                       wrap=True, va="center")
        out["ot_refit_projection"] = {"skipped": msg}
        print(f"    SKIPPED: {msg}")

    files = out.get("_proj_inputs") or out["_inputs"]
    geom = out.get("_geometry")
    if not geom or not os.path.exists(geom):
        return _skip("no module geometry JSON (--geometry)")
    # this page's variant: its mask drives the emulated visit order, its refit
    # table the replay of the producer's own selections
    v = out.get("_variant")
    if v is None:
        return _skip("the input has no Kalman refit variant: give the detector mask to emulate with --emulated-mask")
    mask = v.mask
    replay = v.hit is not None        # an emulated-only mask (--emulated-mask) has no table to replay
    try:
        OPJ.check_inputs(files[0], with_refit=replay, refit=v.hit)
    except SystemExit as e:
        return _skip(str(e))
    cfg = dict(RPJ.PRODUCER_DEFAULTS, **out["_refit_config"].get(v.name, {}))
    nsig = 4.0
    step = [0]

    def _log(msg):
        step[0] += 1
        if step[0] % 10 == 0:
            print(msg)
    res = RPJ.run(files, geom, mask=mask, use_angles=out.get("_refit_use_angles", "alphaBeta"), nsig=nsig,
                  chunk=out.get("_proj_chunk", 10), nev=out.get("_proj_nev"), replay=replay, log=_log,
                  calibration=out.get("_refit_calibration"), refit=v.hit, producer=cfg)
    variants = list(res["variants"])
    classes = OPJ.TRACK_CLASSES

    # ---- replay gate --------------------------------------------------------
    rep, decomp = None, {}
    if replay:
        V = res["replay"]
        rep, bad = _replay_closure(V, REFIT_REPLAY_LIMITS)
        for nm, e in rep["per_surface"].items():
            print(f"    replay {nm}: |du| p50 {e['du_p50_um']:.2f} p99 {e['du_p99_um']:.1f} um ({e['du_over_sigma_p50']:.3f}/"
                  f"{e['du_over_sigma_p99']:.2f} sigma), width ratio {e['sigu_ratio_median']:.4f}/{e['sigv_ratio_median']:.4f} "
                  f"(q05 {e['sig_ratio_q05']:.3f}, q95 {e['sig_ratio_q95']:.3f}; within 2% {100 * e['within_2pct']:.1f}%), "
                  f"selection {e['selection_agreement']:.4f}, mult {e['window_mult_agreement']:.4f}")
        print(f"    replay path: {rep['path']}, bad-det {rep['n_bad_det']}")
        if bad or rep["n_bad_det"]:
            out["refit_replay_gate"] = {"disagrees_on": bad, "replay": rep}
            raise SystemExit("the Python replay of the Kalman updates disagrees with the producer on this build "
                             f"(on {', '.join(bad)}), so the emulated informed projection is not shown")
        decomp = _replay_decomposition(V)
    else:
        print("    NOT replayed against CMSSW: this input has no Kalman refit hit table")

    tab = _refit_tables(res, classes)
    tbc = res["tracks_by_class"]

    # ---- summary row on the omnibus grid -------------------------------------
    Ls = res["surfaces"]
    source = ("Replayed against the refit's stored table." if rep else
              "A Python emulation of the Kalman updates, not cross-checked against CMSSW on this input.")
    for ai, (key, lab, logy, what, read) in enumerate((
            ("containment", "own cluster inside the 4σ ellipse  (higher is better)", False,
             "Fraction of surface projections whose own cluster lies inside the 4σ ellipse of the projection",
             "how much of the naive projection's loss the updates on the surfaces before win back"),
            ("median_su_um", "median projected σ in the bending direction [µm]  (lower is better)", True,
             "Median σ of the projection in the bending direction (local x)",
             "how fast the window can shrink as clusters are added, outside-in"),
            ("chosen_A-in_given_A_in", "the picked cluster is the own one  (higher is better)", False,
             "Fraction of projections with the own cluster inside the ellipse where the selection rule picks it",
             "what each selection rule costs against picking by truth"))):
        ax = ax_row[ai]
        ys = {}
        for vv in variants:
            if key.startswith("chosen") and vv == "none":
                continue
            ys[vv] = np.array([tab[vv]["perfect"][SNAME[L]].get(key, np.nan) for L in Ls], float)
            ax.plot(range(len(Ls)), ys[vv], marker="o", ms=4, label=REFIT_VAR_WORDS.get(vv, vv), **REFIT_VAR_STYLE[vv])
        ax.set_xticks(range(len(Ls)), [SNAME[L] for L in Ls]); ax.set_xlabel("surface")
        ax.set_ylabel(lab)
        if logy:
            ax.set_yscale("log")
        ax.legend()
        best = next((v_ for v_ in ("producer", "innovation") if v_ in ys), None)
        f = "{:.0f}" if logy else "{:.2f}"
        OSU.say(ax, f"After Kalman updates, outside-in ({mask}): {lab.split('  (')[0].split(' [')[0]} is "
                    + (f"{OSU.span(ys[best], f)} over the surfaces" if best else "not available")
                    + (f", against {OSU.span(ys['none'], f)} with no update" if "none" in ys else ""),
                f"{what}, per surface, for OT tracks whose stubs all come from one particle; the surfaces are visited "
                f"outside-in and each curve updates the track state with a differently chosen cluster on the surfaces "
                f"before. Baseline (dotted): no update. {source} Read: {read}.")
    # ---- the study's own pages
    contaminated = [ci for ci, c in enumerate(classes) if c != "perfect"]
    with OSU.Pages(out, f"spix_ot_refit_projection_{mask}") as pdf:
        fig = _refit_explain_page(res, rep, mask, nsig, cfg)
        pdf.savefig(fig)
        plt.close(fig)
        _replay_table_pages(pdf, res, rep, decomp, v, mask, cfg)
        fig = _refit_summary_page(tab, res, classes, variants)
        pdf.savefig(fig)
        plt.close(fig)
        for L in Ls:
            for sel_cls, title in (([0], "perfect tracks"),
                                   (contaminated, "contaminated tracks (all non-perfect classes)")):
                fig = _refit_surface_page(res, L, sel_cls, title, variants, nsig)
                pdf.savefig(fig)
                plt.close(fig)
    for vv in variants:
        print(f"    {vv:10s} " + "  ".join(
            f"{SNAME[L]} cont {tab[vv]['perfect'][SNAME[L]]['containment']:.3f} "
            f"su {tab[vv]['perfect'][SNAME[L]]['median_su_um']:.0f}um"
            + (f" pur {tab[vv]['perfect'][SNAME[L]]['chosen_A-in_given_A_in']:.3f}" if vv != "none" else "")
            for L in Ls))
    out["ot_refit_projection"] = {
        "mask": mask, "surfaces": [SNAME[L] for L in Ls], "use_angles": res["use_angles"],
        "producer_config": {k: (list(x) if isinstance(x, tuple) else x) for k, x in cfg.items()},
        "calibration": res.get("calibration"), "n_events": res["n_events"],
        "nsig": nsig, "tracks_by_class": tbc, "replay_vs_cmssw": rep, "pull_decomposition": decomp,
        "gated_scalar_updates": {vv: res["variants"][vv]["gated"] for vv in variants},
        "variant_definitions": RPJ.VARIANT_DEF, "per_variant_class_surface": tab}
    mon = out["_monitor"].setdefault("study20_refit_projection", {}).setdefault(v.name, {})
    mon.update({"n_events": res["n_events"],
                "replay": {nm: {k: e[k] for k in ("du_over_sigma_p50", "sigu_ratio_median", "sig_ratio_q05",
                                                    "sig_ratio_q95", "within_2pct", "selection_agreement")}
                           for nm, e in rep["per_surface"].items()} if rep else None,
                "containment_perfect": {vv: {SNAME[L]: tab[vv]["perfect"][SNAME[L]]["containment"] for L in Ls}
                                        for vv in variants},
                "purity_perfect": {vv: {SNAME[L]: tab[vv]["perfect"][SNAME[L]].get("chosen_A-in_given_A_in")
                                        for L in Ls} for vv in variants if vv != "none"},
                "pull_decomposition": decomp})


def _replay_table_pages(pdf, res, rep, decomp, v, mask, cfg):
    """The two table pages of the replay against CMSSW (closure per surface; which part of the Kalman pull is
    short); nothing where the input had no refit hit table to replay."""
    if rep is None:
        return
    pdf.table(
        f"Informed projection ({mask}): replay of the producer's refit, closure per surface",
        ["surface", "crossings", "|du| p50/p99 [um]", "|dv| p50/p99 [um]", "|du|/sig p50/p99",
         "|dv|/sig p50/p99", "width ratio med u/v", "ratio q05/q95", "within 2%/5%", "first visits",
         "first p99 [um]", "selection", "mult / trunc"],
        [[nm, f"{e['n']:,}", f"{e['du_p50_um']:.2f}/{e['du_p99_um']:.1f}", f"{e['dv_p50_um']:.2f}/{e['dv_p99_um']:.1f}",
          f"{e['du_over_sigma_p50']:.3f}/{e['du_over_sigma_p99']:.2f}",
          f"{e['dv_over_sigma_p50']:.3f}/{e['dv_over_sigma_p99']:.2f}",
          f"{e['sigu_ratio_median']:.4f}/{e['sigv_ratio_median']:.4f}",
          f"{e['sig_ratio_q05']:.3f}/{e['sig_ratio_q95']:.3f}",
          f"{100 * e['within_2pct']:.1f}/{100 * e['within_5pct']:.1f}%", f"{e['n_first_visit']:,}",
          OSU.fmt(e["first_visit_pos_p99_um"], "{:.3f}"), OSU.fmt(e["selection_agreement"], "{:.4f}"),
          f"{OSU.fmt(e['window_mult_agreement'], '{:.4f}')} / {OSU.fmt(e['truncation_agreement'], '{:.4f}')}"]
         for nm, e in rep["per_surface"].items()],
        notes=[f"{res['n_events']:,} events; refit table {v.hit}; producer useAngles {cfg['useAngles']}, "
               f"maxKFUpdates {cfg['maxKFUpdates']}, maxHitsPerWindow {cfg['maxHitsPerWindow']}.",
               f"path: {rep['path']['n_rows']:,} recorded crossings, {rep['path']['off_path']} off the "
               f"emulated visit sequence, {rep['path']['order_bad']} out of order; bad-det {rep['n_bad_det']}.",
               "Gate: |du|/sigma and |dv|/sigma p50 < 0.1 (sigma = the recorded projSigX/Y); width-ratio medians",
               "within 1%, q05 >= 0.93, q95 <= 1.07; first visits p99 < 0.1 um; selection and window "
               "multiplicity >= 99%.",
               "Later surfaces carry the producer's float32 crossing noise (see the explain page)."])
    drows = []
    for nm, e in decomp.items():
        for ang in ("alpha", "beta"):
            if ang not in e:
                continue
            d = e[ang]
            drows.append([nm, ang, f"{e['n']:,}",
                          OSU.fmt(d["measurement_vs_truth"]["core_rms"]), OSU.fmt(d["measurement_vs_truth"]["width68"]),
                          OSU.fmt(d["track_prediction_vs_truth"]["core_rms"]),
                          OSU.fmt(d["track_prediction_vs_truth"]["width68"]),
                          OSU.fmt(d["innovation"]["core_rms"]), OSU.fmt(d["innovation"]["width68"]),
                          OSU.fmt(d["median_sigma_meas"], "{:.4f}"), OSU.fmt(d["median_sigma_track"], "{:.4f}")])
        drows.append([nm, "u / v", f"{e['n']:,}", "-", "-", "-", "-",
                      f"{OSU.fmt(e['innovation_pull_u']['core_rms'])} / {OSU.fmt(e['innovation_pull_v']['core_rms'])}",
                      "-", "-", "-"])
    pdf.table(
        f"Informed projection ({mask}): which part of the KF pull is short -- the cluster sigma or the track's",
        ["surface", "angle", "correct hits", "meas-truth / sigma_table core", "w68",
         "pred-truth / sigma_track core", "w68", "innovation pull core", "w68",
         "median sigma_table", "median sigma_track"], drows,
        notes=["On the producer's CORRECT accepted hits (cluster of the OT track's TP), with the replayed "
               "prediction (= the producer's to float precision).",
               "meas-truth / sigma_table: emitted angle against the TP's true local angle (helix, no "
               "scattering) over the cluster's sigma = the sigma table's honesty;",
               "pred-truth / sigma_track: the track's predicted angle against the same truth over its own "
               "projected sigma sqrt(J C J^T) = the projection covariance's honesty;",
               "innovation: (emitted - predicted) / sqrt(sigma_track^2 + sigma_table^2) = the KF pull. "
               "core = the project's 3-sigma-clipped RMS; w68 = (q84 - q16)/2.",
               "u / v: position innovation pulls (CPE sigma + track sigma)."])


# ---- the monitor studies: track parameters, cluster selection, angle estimates, covariance, track MVAs -------------------------------------------
# Studies meant to run CONTINUOUSLY as the SmartPixels cluster estimate (today the
# emulator's angles and sigma table) is replaced by better simulation: each reads
# its inputs whole, is parametrised by the emulator/sigma-table inputs it finds in
# the nano (or on the command line), and writes trend-friendly numbers into the
# run's monitor summary (spix_monitor_summary.json; compare runs with monitor_diff.py).
R_ETA_EDGES = (0.0, 1.1, 1.8, 2.4)                 # |eta| bins of the monitor
R_ETA_LABELS = ("|eta|<1.1", "1.1-1.8", "1.8-2.4")
R_PT_EDGES = (2.0, 3.0, 5.0, 10.0, 20.0, 1e9)      # true pT bins [GeV]
R_PT_LABELS = ("2-3", "3-5", "5-10", "10-20", ">20")
# (key, label, unit, scale): residual reco - truth; pT as (reco - true) / true
R1_PARAMS = (("d0", "d0", "um", 1e4), ("z0", "z0", "um", 1e4), ("pt", "pT", "rel.", 1.0),
             ("phi", "phi0", "mrad", 1e3), ("tanL", "cotTheta", "unitless", 1.0))
# the covariance entry each parameter's pull divides by (pT: q/pT via rInv)
R1_COV = {"d0": "cov_d0_d0", "z0": "cov_z0_z0", "pt": "cov_rInv_rInv", "phi": "cov_phi_phi",
          "tanL": "cov_tanL_tanL"}
R_TRK = ["rInv", "phi", "tanL", "z0", "d0", "pt", "tpIdx", "cov_rInv_rInv", "cov_phi_phi",
         "cov_tanL_tanL", "cov_z0_z0", "cov_d0_d0"]
R_SP_EXTRA = ["l1TrackIdx", "spixRefitPerformed", "spixNAcceptedHits", "spixLayerHitMask"]
R_TP = ["pt", "eta", "phi0", "d0", "z0", "charge"]
R_FLAG_BAND = (0.85, 1.15)                          # monitor flag: a width ratio / pull outside
R_FLAG_FOLLOW = 0.05                                # a KF pull within 5% of the table's closure is the table's
R_MIN_N = 30                                        # fewer entries: a binned rate is not plotted / monitored
R_PLATEAU_COT = float(np.tan(np.radians(25.0)))     # |true cot| of the emulator's beta plateau


def _flat_tables(files, spec):
    """{table: {col: flat np array, "_ev": event index}, "_n_events": n} for
    spec {table: [cols]}, read whole (track/TP tables are small)."""
    keys = _keys(files[0])
    br = [b for t, cols in spec.items() for b in SPN.branch_names(keys, t, cols)]
    A = _concat(files, br)
    out = {}
    for t, cols in spec.items():
        J = SPN.table_columns(A, t, cols)
        n = ak.to_numpy(ak.num(J[cols[0]]))
        D = {c: ak.to_numpy(ak.flatten(J[c])) for c in cols}
        D["_ev"] = np.repeat(np.arange(len(n)), n)
        D["_off"] = np.concatenate([[0], np.cumsum(n)])
        out[t] = D
    out["_n_events"] = len(A)
    return out


def _truth_rows(TP, ev, tp_idx):
    """Flat L1TTP row of each object's TP (-1 where tpIdx is not a written row)."""
    ok = tp_idx >= 0
    return np.where(ok, TP["_off"][ev] + np.where(ok, tp_idx, 0), -1)


def _param_residuals(trk, TP, row, kpt):
    """{param: (residual, pull)} of tracks against L1TTP rows `row` (>= 0)."""
    pt_t = TP["pt"][row].astype(np.float64)
    tru = {"d0": TP["d0"][row], "z0": TP["z0"][row], "phi": TP["phi0"][row],
           "tanL": np.sinh(TP["eta"][row].astype(np.float64)),
           "rInv": TP["charge"][row] * kpt / np.maximum(pt_t, 1e-9)}
    out = {}
    for k, _, _, _ in R1_PARAMS:
        if k == "pt":
            res = trk["pt"].astype(np.float64) / pt_t - 1.0
            pull = (trk["rInv"] - tru["rInv"]) / np.sqrt(np.abs(trk["cov_rInv_rInv"]))
        else:
            res = trk[k].astype(np.float64) - tru[k]
            if k == "phi":
                res = np.angle(np.exp(1j * res))
            pull = res / np.sqrt(np.abs(trk[R1_COV[k]]))
        out[k] = (res, pull)
    return out


def _res_stats(res, pull, scale):
    c, fo = OSU.core_rms(res * scale) if len(res) >= 20 else (float("nan"), float("nan"))
    pc, _ = OSU.core_rms(pull) if len(pull) >= 20 else (float("nan"), float("nan"))
    return {"n": int(len(res)), "core_rms": c, "frac_out": fo,
            "full_rms": OSU.full_rms(res * scale) if len(res) else float("nan"),
            "pull_core": pc, "pull_full": OSU.full_rms(pull) if len(pull) else float("nan"),
            **({f"pull_{k}": v for k, v in OSU.coverage(pull).items()} if len(pull) >= 20 else {})}


def _binned_stats(R, eta, pt, sel):
    """{eta label: {pt label | "all": {param: stats}}} for the residuals R over `sel`."""
    out = {}
    for ie, el in enumerate(R_ETA_LABELS):
        me = sel & (np.abs(eta) >= R_ETA_EDGES[ie]) & (np.abs(eta) < R_ETA_EDGES[ie + 1])
        row = {}
        for ip, pl in enumerate(R_PT_LABELS + ("all",)):
            m = me & ((pt >= R_PT_EDGES[ip]) & (pt < R_PT_EDGES[ip + 1]) if pl != "all" else (pt >= R_PT_EDGES[0]))
            row[pl] = {k: _res_stats(R[k][0][m], R[k][1][m][np.isfinite(R[k][1][m])], sc)
                       for k, _, _, sc in R1_PARAMS}
        out[el] = row
    return out


def study_track_parameters(X, K, P, ax_row, out):
    """Final track-parameter performance: resolution and pulls of d0, z0, pT,
    phi0 and cotTheta, refit (SmartPixels) vs OT, per variant, against true pT
    and |eta| (< 1.1, 1.1-1.8, 1.8-2.4).

    TRUTH LINKS (the project's conventions): an OT track (L1TTrack) against its
    own tpIdx (TTTrackAssociator, loosely genuine); a SmartPixels track against
    BOTH its own tpIdx (the strict majority owner of its clusters, 1/2 per OT stub
    cluster and 1 per accepted IT cluster) AND the OT link (its OT track's
    tpIdx, via l1TrackIdx). Truth parameters are the L1TTP row's (pT, eta ->
    cotTheta, phi0, d0, z0 at the POCA, charge); a TP outside the L1TTP selection
    (tpIdx <= -3, |p| <= 1 GeV) has no row and is not counted. Binning variables
    are the TRUE pT and |eta|. Every SmartPixels track is counted, refitted or
    passed through (the collection downstream sees); the refitted fraction is
    reported per bin.

    RESOLUTION: core RMS (the project convention: iterative 3-sigma clip about the
    mean, RMS about zero of the kept core, so a bias counts; plus the fraction
    outside the core) and the full RMS. pT is relative, (pT - pT_true) / pT_true;
    its PULL is that of q/pT (rInv / cov_rInv_rInv). PULLS use each track's own
    covariance (L1TTrack_cov_*, the OT KF's; the refit's KF posterior).
    """
    files = out["_inputs"]
    variants = out["_variants"]
    spec = {REF: R_TRK, SPN.TP_TABLE: R_TP}
    for v in variants:
        spec[v.track] = R_TRK + R_SP_EXTRA
    D = _flat_tables(files, spec)
    TP, OT = D[SPN.TP_TABLE], D[REF]
    kpt = float(np.median(OT["pt"] * np.abs(OT["rInv"])))
    res = {"definitions": {
        "resolution": "core RMS = RMS about zero of the iterative 3-sigma-clipped core; full RMS; "
                      "d0, z0 [um], pT relative, phi0 [mrad], cotTheta [unitless]",
        "pull": "residual / sqrt(own covariance); pT pull = q/pT pull (rInv)",
        "truth": "OT: L1TTrack_tpIdx; SP: own tpIdx (cluster majority) and the OT link; "
                 "L1TTP rows only (pruned TPs not counted); binned in TRUE pT and |eta|"},
        "n_events": D["_n_events"], "populations": {}}
    # the OT tracks against their own link
    row_ot = _truth_rows(TP, OT["_ev"], OT["tpIdx"])
    pops = {}
    ok = row_ot >= 0
    eta_ot = np.where(ok, TP["eta"][np.maximum(row_ot, 0)], np.nan)
    pt_ot = np.where(ok, TP["pt"][np.maximum(row_ot, 0)], np.nan)
    R_ot = _param_residuals({k: OT[k][ok] for k in R_TRK}, TP, row_ot[ok], kpt)
    pops["OT"] = _binned_stats(R_ot, eta_ot[ok], pt_ot[ok], np.ones(int(ok.sum()), bool))
    res["populations"]["OT"] = {"tracks": int(len(row_ot)), "matched": int(ok.sum()), "bins": pops["OT"]}
    refit_frac = {}
    for v in variants:
        S = D[v.track]
        g = OT["_off"][S["_ev"]] + S["l1TrackIdx"].astype(np.int64)
        for lab, link in (("SP link", S["tpIdx"]), ("OT link", OT["tpIdx"][g])):
            row = _truth_rows(TP, S["_ev"], link)
            ok = row >= 0
            eta = TP["eta"][row[ok]]
            pt = TP["pt"][row[ok]]
            R = _param_residuals({k: S[k][ok] for k in R_TRK}, TP, row[ok], kpt)
            key = f"{v.name} SP ({lab})"
            pops[key] = _binned_stats(R, eta, pt, np.ones(int(ok.sum()), bool))
            res["populations"][key] = {"tracks": int(len(row)), "matched": int(ok.sum()), "bins": pops[key]}
            if lab == "OT link":
                rf = S["spixRefitPerformed"][ok] > 0
                refit_frac[v.name] = {el: float(rf[(np.abs(eta) >= R_ETA_EDGES[i]) & (np.abs(eta) < R_ETA_EDGES[i + 1])
                                                   & (pt >= 2)].mean())
                                      if ((np.abs(eta) >= R_ETA_EDGES[i]) & (np.abs(eta) < R_ETA_EDGES[i + 1])
                                          & (pt >= 2)).any() else None
                                      for i, el in enumerate(R_ETA_LABELS)}
    res["refit_fraction_pt_ge_2"] = refit_frac

    # ---- grid row: core d0 / z0 resolution vs |eta| (pT >= 2), OT vs SP ------
    xs = np.arange(len(R_ETA_LABELS))
    words = {"OT": "OT track (input)"}
    words.update({f"{v.name} SP (OT link)": "Kalman refit of the same tracks" + (f" ({v.name})" if len(variants) > 1 else "")
                  for v in variants})
    for ax, k, nm, unit, sc in ((ax_row[0], "d0", "d0", "µm", 1.0), (ax_row[1], "z0", "z0", "µm", 1.0),
                                (ax_row[2], "pt", "relative pT", "%", 100.0)):
        ys = {}
        for pn, b in pops.items():
            if pn not in words:
                continue
            ys[pn] = sc * np.array([b[el]["all"][k]["core_rms"] for el in R_ETA_LABELS], float)
            ax.plot(xs, ys[pn], marker="o", ms=5, ls=":" if pn == "OT" else "-", lw=2 if pn == "OT" else 1.6,
                    color=OSU.C_OT if pn == "OT" else None, label=words[pn])
        ax.set_xticks(xs, [el.replace("|eta|", "").replace("<", "0–").replace("-", "–") for el in R_ETA_LABELS])
        ax.set_xlabel("true |η|"); ax.set_yscale("log")
        ax.set_ylabel(f"{nm} core RMS [{unit}]  (lower is better)")
        ax.legend()
        f = "{:,.0f}" if k != "pt" else "{:.1f}"
        refit = [p for p in ys if p != "OT"]
        if refit:
            ratio = ys["OT"] / ys[refit[0]]
            title = (f"{nm}: the Kalman refit's core RMS is {OSU.span(ratio, '{:.1f}')} times narrower than the OT "
                     f"track's ({OSU.span(ys[refit[0]], f)} against {OSU.span(ys['OT'], f)} {unit})"
                     if np.nanmin(ratio) > 1.05 else
                     f"{nm}: the Kalman refit does not narrow the core ({OSU.span(ys[refit[0]], f)} against "
                     f"{OSU.span(ys['OT'], f)} {unit} for the OT track)")
        else:
            title = (f"{nm}: the OT track's core RMS grows from {f.format(ys['OT'][0])} {unit} in the barrel to "
                     f"{f.format(ys['OT'][-1])} {unit} forward")
        OSU.say(ax, title,
                f"Core RMS (RMS about zero of the 3σ-clipped core, so a bias counts) of {nm} minus the true value, in "
                "three bins of the true |η|; tracks matched to a particle with true pT ≥ 2 GeV; every track of the "
                "collection, refitted or not. Baseline (dotted): the OT track the refit starts from. Read: the level "
                "each refit has to beat, and how much worse it is forward. The pulls and the pT dependence are in the "
                "detail appendix.")

    # ---- own pages: curves vs true pT per |eta| bin, pulls, tables
    show = [p for p in pops if "SP link" not in p]
    cmap = plt.get_cmap("tab10" if len(show) <= 11 else "tab20")
    styles = {p: dict(color="k", ls="-", marker="o") if p == "OT" else
              dict(color=cmap((i - 1) % cmap.N), ls="--", marker="s") for i, p in enumerate(show)}
    from matplotlib.lines import Line2D
    with OSU.Pages(out, "spix_refit_track_parameters") as pdf:
        for what, key, ylab in (("resolution", "core_rms", "core RMS"), ("resolution (full)", "full_rms", "full RMS"),
                                ("pull width", "pull_core", "pull core RMS")):
            fig, axs = plt.subplots(len(R1_PARAMS), len(R_ETA_LABELS), figsize=(14, 3.0 * len(R1_PARAMS) + 1.8),
                                    squeeze=False)
            xp = np.arange(len(R_PT_LABELS))
            for i, (k, nm, unit, _) in enumerate(R1_PARAMS):
                for j, el in enumerate(R_ETA_LABELS):
                    ax = axs[i][j]
                    for pn in show:
                        y = [pops[pn][el][pl][k][key] for pl in R_PT_LABELS]
                        ax.plot(xp, y, ms=3, **styles[pn])
                    ax.set_xticks(xp, R_PT_LABELS, fontsize=7)
                    if key != "pull_core":
                        ax.set_yscale("log")
                    else:
                        ax.axhline(1.0, color="#888", lw=0.8, ls=":")
                    ax.grid(alpha=.3, which="both")
                    if i == 0:
                        ax.set_title(f"true {el}", fontsize=9)
                    if j == 0:
                        ax.set_ylabel(f"{nm} {ylab}" + (f" [{unit}]" if key != "pull_core" else ""), fontsize=8)
                    if i == len(R1_PARAMS) - 1:
                        ax.set_xlabel("true pT [GeV]", fontsize=8)
            fig.legend([Line2D([0], [0], **styles[p]) for p in show], show, loc="lower center",
                       bbox_to_anchor=(0.5, 0.0), ncol=min(5, len(show)), fontsize=7, frameon=False)
            fig.suptitle(f"track-parameter {what} vs true pT and |eta|: OT tracks (own link) vs "
                         f"SmartPixels tracks (OT link); {D['_n_events']} events", fontsize=11)
            fig.tight_layout(rect=(0, 0.06, 1, 0.97))
            pdf.savefig(fig, caption=f"Track-parameter {what} against the true pT, per parameter (lines) and bin of the true |η| "
                        "(columns): the OT track (black) and, where the input has it, the Kalman refit of the same "
                        "tracks (dashed). " + ("Pull width: core RMS of (estimate − true) / stated σ; 1 means the "
                                               "stated σ is right." if key == "pull_core" else
                                               "Core RMS: RMS about zero of the 3σ-clipped core; full RMS: no "
                                               "clipping. Log scale; lower is better."))
            plt.close(fig)
        rows = []
        for pn, b in pops.items():
            for el in R_ETA_LABELS:
                st = b[el]["all"]
                rows.append([pn, el, f"{st['d0']['n']:,}"]
                            + [f"{OSU.fmt(st[k]['core_rms'], '{:.1f}' if sc > 1 else '{:.4f}')} / "
                               f"{OSU.fmt(st[k]['full_rms'], '{:.1f}' if sc > 1 else '{:.4f}')}"
                               for k, _, _, sc in R1_PARAMS]
                            + [f"{OSU.fmt(st[k]['pull_core'], '{:.2f}')}" for k, _, _, _ in R1_PARAMS])
        pdf.table("resolution core / full RMS and pull core width, true pT >= 2 GeV",
                        ["population", "true |eta|", "N", "d0 [um]", "z0 [um]", "pT/pT", "phi0 [mrad]",
                         "cotTheta", "pull d0", "pull z0", "pull q/pT", "pull phi0", "pull cotTheta"], rows,
                        notes=["core RMS = RMS about zero of the iterative 3-sigma-clipped core (bias "
                               "counts); full = plain RMS. OT: own link; SP: own (cluster-majority) or OT link.",
                               "Refitted fraction of the SP collection, true pT >= 2: "
                               + "; ".join(f"{vn}: " + ", ".join(f"{el} {OSU.fmt(f, '{:.3f}')}" for el, f in fr.items())
                                           for vn, fr in list(refit_frac.items())[:4])
                               + (" ..." if len(refit_frac) > 4 else "")])
        for pn, b in pops.items():
            rows = []
            for el in R_ETA_LABELS:
                for pl in R_PT_LABELS:
                    st = b[el][pl]
                    rows.append([el, pl, f"{st['d0']['n']:,}"]
                                + [OSU.fmt(st[k]["core_rms"], "{:.1f}" if sc > 1 else "{:.4f}") for k, _, _, sc in R1_PARAMS]
                                + [OSU.fmt(st[k]["pull_core"], "{:.2f}") for k, _, _, _ in R1_PARAMS]
                                + [OSU.fmt(st["d0"].get("pull_lt1"), "{:.3f}"), OSU.fmt(st["z0"].get("pull_lt1"), "{:.3f}")])
            pdf.table(f"{pn}: core RMS and pull core width per true |eta| x pT bin",
                            ["true |eta|", "true pT", "N", "d0 [um]", "z0 [um]", "pT/pT", "phi0 [mrad]",
                             "cotTheta", "pull d0", "pull z0", "pull q/pT", "pull phi0", "pull cotTh",
                             "d0 |pull|<1", "z0 |pull|<1"], rows,
                            notes=["Gaussian coverage |pull| < 1 = 0.683."])
    out["track_parameters"] = res
    mon = out["_monitor"].setdefault("R1_track_parameters", {})
    for pn, b in pops.items():
        mon[pn] = {el: {k: {"core": b[el]["all"][k]["core_rms"], "full": b[el]["all"][k]["full_rms"],
                            "pull_core": b[el]["all"][k]["pull_core"]} for k, _, _, _ in R1_PARAMS}
                   for el in R_ETA_LABELS}
    mon["refit_fraction_pt_ge_2"] = refit_frac
    print("   core RMS d0/z0 [um], pT>=2, per |eta| bin:")
    for pn in show:
        print(f"       {pn:28s} " + "  ".join(
            f"{el}: {OSU.fmt(pops[pn][el]['all']['d0']['core_rms'], '{:.0f}')}/"
            f"{OSU.fmt(pops[pn][el]['all']['z0']['core_rms'], '{:.0f}')}" for el in R_ETA_LABELS))


def study_hit_selection(X, K, P, ax_row, out):
    """Hit selection per SURFACE (IL1-IL4, ID1-ID4), and per the OT track's
    |eta| and pT. Per recorded refit crossing (one per visited surface with a
    valid crossing; NB tracks the refit left without any accepted hit are passed
    through and record NO crossing, so these rates are over the refitted tracks):

      correct exists   a cluster of the OT track's TP (L1TTrack_tpIdx, the TP the
                       producer's selHitClass refers to) on the crossed module
      within the gate  that cluster within SELECTION_GATE_NSIG stored sigma of the running
                       projection on both axes: the ceiling of the selection (see below)
      acceptance       P(the accepted hit IS that TP's | it exists on the module)
      wrong-hit rate   P(the accepted hit is another TP's or no TP's | a hit was
                       accepted), OT-matched tracks only (selHitClass 1 or 2)
      empty window     P(no cluster in the window) = windowMult 0
      truncation       P(the window held more than maxHitsPerWindow clusters)

    Folded together: the cone containment of the refit-order cone (the unbiased containment study,
    q95) and the selection purity of the chi2 metric (the chi2 weight scan study baseline) per
    surface, from this page's earlier studies.
    """
    xi, ci = P["xi"], P["ci"]
    n = len(X["layer"])
    cfg = dict(out["_refit_config"].get(out["_variant"].name, {}))
    import ot_refit_projection as RPJ
    cfg = dict(RPJ.PRODUCER_DEFAULTS, **cfg)
    otm = SPN.tp_matched(X["ot_tpIdx"])
    is_c = otm[xi] & SPN.tp_matched(K["tpIdx"][ci]) & (K["tpIdx"][ci] == X["ot_tpIdx"][xi])
    exists = np.zeros(n, bool)
    exists[xi[is_c]] = True
    # The ceiling of the selection: the own cluster within SELECTION_GATE_NSIG of the running projection on both
    # axes. The configured fixed box (windowRPhi/Z) is NOT what this refit selects from: on the v2p6pre2 sample
    # accepted clusters lie up to 1.4 cm from the projection where the box is 0.2 cm, while none lies beyond 4.0
    # stored sigma; res["accepted_outside_gate"] re-measures that on every run.
    gate = P["good_rf"] & (np.abs(P["nsigx_rf"]) < SELECTION_GATE_NSIG) & (np.abs(P["nsigy_rf"]) < SELECTION_GATE_NSIG)
    in_window = np.zeros(n, bool)
    in_window[xi[is_c & gate]] = True
    acc = X["hitAccepted"] > 0
    picked = P["is_selected"] & acc[xi]
    outside = float(np.mean(~gate[picked])) if picked.any() else float("nan")
    correct = acc & (X["selHitClass"] == 0)
    wrong = acc & otm & (X["selHitClass"] > 0)
    empty = X["windowMult"] == 0
    trunc = X["windowTruncated"] > 0
    eta, pt = np.abs(X["trk_eta"]), X["trk_pt"]
    s5 = out.get("true_containment", {}).get("q95", {}).get("per_surface_eff", {})
    s6 = out.get("chi2_weight_scan", {}).get("baseline_all_unit_weights", {}).get("per_surface", {})

    on_surf = own_on_surface(X, K, X["ot_tpIdx"])

    def rates(m):
        e = m & exists
        a = m & acc & otm
        s = m & (on_surf | exists)
        return {"n_crossings": int(m.sum()), "n_correct_exists": int(e.sum()),
                "own_within_gate": float(in_window[e].mean()) if e.any() else None,
                "acceptance": float(correct[e].mean()) if e.any() else None,
                "n_cluster_on_surface": int(s.sum()),
                "acceptance_of_all": float(correct[s].mean()) if s.any() else None,
                "wrong_hit_rate": float(wrong[a].mean()) if a.any() else None,
                "empty_window": float(empty[m].mean()) if m.any() else None,
                "truncation": float(trunc[m].mean()) if m.any() else None,
                "mean_window_mult": float(X["windowMult"][m].mean()) if m.any() else None}
    res = {"definitions": "see the docstring / PDF notes", "selection_gate_nsig": SELECTION_GATE_NSIG,
           "accepted_outside_gate": outside, "per_surface": {}}
    for S in SURFACES:
        ms = X["layer"] == S
        if not ms.any():
            continue
        e = {"all": rates(ms), "eta": {}, "pt": {}}
        for i, el in enumerate(R_ETA_LABELS):
            e["eta"][el] = rates(ms & (eta >= R_ETA_EDGES[i]) & (eta < R_ETA_EDGES[i + 1]))
        for i, pl in enumerate(R_PT_LABELS):
            e["pt"][pl] = rates(ms & (pt >= R_PT_EDGES[i]) & (pt < R_PT_EDGES[i + 1]))
        e["cone_containment_q95_study5"] = s5.get(SNAME[S])
        e["metric_purity_study6"] = (s6.get(SNAME[S]) or {}).get("purity")
        res["per_surface"][SNAME[S]] = e
    present = [S for S in SURFACES if SNAME[S] in res["per_surface"]]
    xp = np.arange(len(present))
    words = {"acceptance": "the refit accepts the own cluster (crossings where it accepted a cluster)",
             "acceptance_of_all": "the same, counting crossings where the particle left a cluster and nothing was accepted", "own_within_gate": f"the own cluster is within {SELECTION_GATE_NSIG:g}σ of the Kalman projection (the ceiling)",
             "wrong_hit_rate": "accepted cluster is not the particle's own",
             "empty_window": "the refit found no candidate cluster (its stored count is 0)",
             "truncation": "more candidates than the refit reads (its stored flag)"}
    per = lambda k: np.array([_nan(res["per_surface"][SNAME[S]]["all"][k]) for S in present], float)      # noqa: E731
    ax = ax_row[0]
    for k, col, ls in (("own_within_gate", OSU.C_OT, ":"), ("acceptance", OSU.C_FIT, "-"), ("acceptance_of_all", OSU.C_CORR, "--")):
        ax.plot(xp, per(k), marker="o", ms=5, color=col, ls=ls, label=words[k])
    surface_axis(ax, present)
    ax.set_ylabel("fraction of crossings: dotted and solid, of those with an own cluster on the module; dashed, of all "
                  "where the particle left a cluster on the surface  (higher is better)")
    ax.legend()
    OSU.say(ax, f"Where it accepts a cluster, the Kalman refit accepts the own one in {OSU.span(100 * per('acceptance'), '{:.1f}')} % "
                f"of crossings; counting the crossings where the particle left a cluster and nothing was accepted, "
                f"{OSU.span(100 * per('acceptance_of_all'), '{:.1f}')} %, lowest on "
                f"{SNAME[present[int(np.nanargmin(per('acceptance_of_all')))]]}",
            "Per recorded crossing of the Kalman refit that has an own cluster on the crossed module (own: made by "
            "the particle the OT track is matched to), per surface: solid, the accepted cluster is the own one; "
            f"dotted, the own cluster lies within {SELECTION_GATE_NSIG:g}σ of the Kalman state's projection on both local "
            "axes (σ as stored by the refit), the most the selection can reach: on this sample "
            + ("no accepted cluster lies beyond it" if outside == 0 else f"{OSU.pct(outside, 2)} of the accepted clusters lie beyond it")
            + ". These two curves have the same denominator. The configured fixed box in cm is not used as the "
            "ceiling: this refit accepts clusters well outside it. The stored table names a module only where a "
            "cluster was accepted, so those two curves leave out the crossings with nothing accepted; dashed: the "
            "accepted-own fraction of ALL recorded crossings where the particle left a cluster anywhere on the "
            "surface. Tracks left without any accepted cluster record no crossing and are not counted. Read: the gap between the two curves is what the selection loses although the own cluster "
            "is within its reach.")
    ax = ax_row[1]
    for k, col in (("wrong_hit_rate", OSU.C_CORR), ("empty_window", OSU.C_OT), ("truncation", OSU.C_ALT)):
        if k != "truncation" or np.nanmax(per(k)) > 0:            # a flag that is never set is said in the caption, not drawn
            ax.plot(xp, per(k), marker="o", ms=5, color=col, label=words[k])
    surface_axis(ax, present); ax.set_ylabel("fraction of crossings  (lower is better)")
    ax.legend()
    OSU.say(ax, f"{OSU.span(100 * per('wrong_hit_rate'), '{:.1f}')} % of the accepted clusters are not the particle's own; "
                f"the refit finds no candidate on {OSU.span(100 * per('empty_window'), '{:.0f}')} % of crossings",
            "Per surface: the fraction of accepted clusters that belong to another particle or to none (of crossings "
            "with an accepted cluster, tracks matched to a particle); and the fraction of all recorded crossings "
            "where the refit's own stored candidate count is 0. "
            + ("The refit's stored flag for more candidates than it reads is never set on this sample. "
               if not np.nanmax(per("truncation")) > 0 else "Green: the refit's stored flag for more candidates than it reads. ")
            + "Read: how often the refit is pulled by a wrong cluster, and how often it has nothing to pick.")
    ax = ax_row[2]
    low = (2.0, "", "")
    for i, el in enumerate(R_ETA_LABELS):
        bins = [res["per_surface"][SNAME[S]]["eta"][el] for S in present]
        p = np.array([b["acceptance"] if b["n_correct_exists"] >= R_MIN_N else np.nan for b in bins], float)
        if np.isfinite(p).any():
            low = min(low, (float(np.nanmin(p)), SNAME[present[int(np.nanargmin(p))]],
                            el.replace("|eta|", "").replace("<", "0–").replace("-", "–")))
        nb = np.array([max(b["n_correct_exists"], 1) for b in bins])
        ax.errorbar(xp + 0.08 * (i - 1), p, yerr=np.sqrt(p * (1 - p) / nb), fmt="o-", ms=4, capsize=2,
                    label="OT track |η| " + el.replace("|eta|", "").replace("<", "0–").replace("-", "–"))
    surface_axis(ax, present); ax.set_ylabel("the refit accepts the own cluster  (higher is better)"); ax.legend()
    OSU.say(ax, f"Split by |η|, the own-cluster acceptance is lowest on {low[1]} for |η| {low[2]}: {OSU.pct(low[0])}",
            "The solid curve of the first figure (the accepted cluster is the own one, of crossings with an own "
            f"cluster on the module), split in three bins of the OT track's |η|; binomial errors; bins with fewer "
            f"than {R_MIN_N} crossings are left out, so a surface a |η| range does not reach has no point. Read: "
            "which surface and |η| range carries the losses.")

    cols = ["n_crossings", "n_correct_exists", "own_within_gate", "acceptance", "wrong_hit_rate",
            "empty_window", "truncation", "mean_window_mult"]
    hdr = ["surface", "bin", "crossings", "own cluster exists", "own within gate", "own accepted", "wrong accepted",
           "empty", "truncated", "<mult>"]

    def cells(e):
        return [f"{e['n_crossings']:,}", f"{e['n_correct_exists']:,}"] + \
            [OSU.fmt(e[c]) for c in cols[2:7]] + [OSU.fmt(e["mean_window_mult"], "{:.2f}")]
    with OSU.Pages(out, "spix_refit_hit_selection") as pdf:
        rows = []
        for S in present:
            e = res["per_surface"][SNAME[S]]
            rows.append([SNAME[S], "all"] + cells(e["all"]))
            rows += [[SNAME[S], el] + cells(e["eta"][el]) for el in R_ETA_LABELS]
            rows += [[SNAME[S], f"pT {pl}"] + cells(e["pt"][pl]) for pl in R_PT_LABELS]
        notes = [f"variant {out['_variant'].label}; 'within gate' = the own cluster within {SELECTION_GATE_NSIG:g} stored sigma "
                 f"of the running projection on both axes; accepted clusters beyond it on this input: {OSU.fmt(outside, '{:.5f}')}. "
                 "The configured fixed box (barrel "
                 f"{'/'.join(f'{x:g}' for x in cfg['windowRPhi'])} x {'/'.join(f'{x:g}' for x in cfg['windowZ'])} cm, discs "
                 f"{'/'.join(f'{x:g}' for x in cfg['windowDiscRPhi'])} x {'/'.join(f'{x:g}' for x in cfg['windowDiscR'])} cm) "
                 "is not what this refit selects from.",
                 "Per recorded crossing; tracks with NO accepted hit are passed through and record no crossing.",
                 "correct = a cluster of the OT track's TP (L1TTrack_tpIdx); acceptance = P(accepted hit is it | it exists"
                 " on the module); wrong hits = P(accepted hit of another / no TP | accepted), OT-matched tracks.",
                 "|eta| and pT bins: the OT track's."]
        pdf.table(f"hit selection per surface, |eta| and pT ({out['_variant'].label})", hdr, rows, notes)
        pdf.table("Beside the acceptance: own clusters within 1.96 sigma of the OT projection (the unbiased "
                  "containment study) and the right-choice rate of the selection chi2 at unit weights (the chi2 "
                  "weight scan, where it ran)",
                        ["surface", "own cluster accepted", "own within the gate", "own within 1.96 sigma",
                         "chi2 picks the own cluster"],
                        [[SNAME[S], OSU.fmt(res["per_surface"][SNAME[S]]["all"]["acceptance"]),
                          OSU.fmt(res["per_surface"][SNAME[S]]["all"]["own_within_gate"]),
                          OSU.fmt(res["per_surface"][SNAME[S]]["cone_containment_q95_study5"]),
                          OSU.fmt(res["per_surface"][SNAME[S]]["metric_purity_study6"])] for S in present],
                        notes=["The unbiased containment study truth = the SP track's cluster-majority TP; the chi2 weight scan study purity = the unit-weight "
                               "chi2 picks the true cluster when it is in the seed cone."])
    out["hit_selection"] = res
    mon = out["_monitor"].setdefault("R2_hit_selection", {}).setdefault(out["_variant"].name, {})
    for S in present:
        e = res["per_surface"][SNAME[S]]
        mon[SNAME[S]] = {k: e["all"][k] for k in ("acceptance", "own_within_gate", "wrong_hit_rate",
                                                  "empty_window", "truncation")}
        mon[SNAME[S]]["acceptance_by_eta"] = {el: e["eta"][el]["acceptance"] if e["eta"][el]["n_correct_exists"]
                                              >= R_MIN_N else None for el in R_ETA_LABELS}
    print("   acceptance / wrong / empty / truncated per surface: " + "  ".join(
        f"{SNAME[S]} {OSU.fmt(res['per_surface'][SNAME[S]]['all']['acceptance'])}/"
        f"{OSU.fmt(res['per_surface'][SNAME[S]]['all']['wrong_hit_rate'])}/"
        f"{OSU.fmt(res['per_surface'][SNAME[S]]['all']['empty_window'])}/"
        f"{OSU.fmt(res['per_surface'][SNAME[S]]['all']['truncation'])}" for S in present))


def _sigma_table(out):
    """(SigmaTable or None, provenance dict): the emulator sigma table the nano's
    rec-hit producer names (emuSigmaSet), resolved against --cmssw-src, or the
    --emu-sigma-table override."""
    prov = dict(out["_provenance"].get("rechit", {}))
    path = out.get("_emu_sigma_table") or OSU.resolve_data_path(prov.get("emuSigmaSet"), out.get("_cmssw_search", []))
    if not path:
        prov["table_status"] = "not found (pass --emu-sigma-table or --cmssw-src): compared to the per-cluster stored sigma"
        return None, prov
    prov.update({"table_path": os.path.abspath(path), "table_sha256": OSU.sha256(path)})
    return OSU.SigmaTable(path), prov


def study_angle_monitor(X, K, P, ax_row, out):
    """Angle-estimate monitor: the SmartPixels angles the refit is given,
    against the truth and against the sigma table it is told they have, per
    SURFACE (IL1-IL4 and ID1-ID4), angle and emulator class.

    CLUSTERS (variant-independent). For every truth-linked cluster with a valid
    true local angle (tpLocalCotAlpha/Beta: the TP's helix at the hit) and a
    usable emitted angle (|cot| <= 12): the residual emitted - true, binned in
    |emitted cot| on the sigma table's OWN bin edges, per class -- T (truth-
    consistent: TP helix within 1 cm; emitted = the SmartPixels response on the
    truth) and C (no trustworthy truth: emitted = CNN + donor route, its "true"
    angle is the dominant TP's helix and can be a delta ray's parent) -- and
    both together. Widths: (q84 - q16)/2 (the TABLE'S OWN DEFINITION), the core
    RMS and the full RMS; table = the sigma the refit uses in that bin (the
    emulator table named by the nano's emuSigmaSet; its sha256 is recorded).
    The table is built on the INCLUSIVE emulated population (both routes run on
    truth-consistent training clusters), which cannot be rebuilt on data: class
    T alone should sit at or below it, class C's residual is dominated by its
    unreliable truth. These ratios are reported, not flagged; a table bin far
    below both neighbours (a sparse-bin artefact) is flagged.

    REFIT CROSSINGS (per variant). On the CORRECT accepted hits (selHitClass 0):
    the producer's KF angle pulls (pullAlpha / pullBeta: innovation over
    sqrt(track + cluster variance); beta is the 4th sequential scalar), and the
    split that says WHICH variance is short -- (emitted - true) / sigma: the
    table's share; (predicted - true): the track prediction's error, whose
    quadrature with sigma_table must match the innovation. The full split with
    the track's own projected sigma is the informed projection study's replay (pull decomposition).
    FLAGS (outside [0.85, 1.15]): "TABLE" when (emitted - true)/sigma on these
    hits is off (the sigma table does not describe the clusters the refit uses),
    or when the KF pull is off but within 5% of that ratio (it only follows the
    table); "TRACK" when the KF pull is off on its own (the projection covariance).
    """
    need = ("clLocalCotAlpha", "clLocalCotBeta", "clSigAlpha", "clSigBeta", "clHasAlpha", "clHasBeta")
    if not all(c in K for c in need):
        out["angle_monitor"] = {"skipped": "cluster table lacks the sensor angle columns"}
        for a in ax_row:
            a.axis("off")
        return
    T, prov = _sigma_table(out)
    linked = SPN.tp_matched(K["tpIdx"])
    emu = K.get("tpEmuClass", np.full(len(K["tpIdx"]), -1))
    res = {"sigma_table": prov, "clusters": {}, "kf": {}, "flags": []}
    angles = (("alpha", "clLocalCotAlpha", "tpLocalCotAlpha", "clSigAlpha", "clHasAlpha"),
              ("beta", "clLocalCotBeta", "tpLocalCotBeta", "clSigBeta", "clHasBeta"))
    # does the stored per-cluster sigma follow the table? (provenance check)
    if T is not None:
        chk = {}
        for ang, m_, _, s_, h_ in angles:
            ok = (K[h_] > 0) & np.isin(K["surface"], list(T.tables[ang]))
            tab = T.evaluate(ang, K["surface"][ok], np.abs(K[m_][ok]))
            rel = np.abs(K[s_][ok] / tab - 1)
            chk[ang] = {"n": int(ok.sum()), "frac_rel_diff_gt_1e-3": float(np.mean(rel > 1e-3)) if ok.any() else None}
        res["stored_sigma_vs_table"] = chk
    rows_t = []
    for ang, m_, t_, s_, h_ in angles:
        res["clusters"][ang] = {}
        for S in SURFACES:
            base = (K["surface"] == S) & linked & (K[h_] > 0) & (K[t_] > SENTINEL)
            if base.sum() < 50:
                continue
            if T is not None and S in T.tables[ang]:
                edges, tabv = T.bins(ang, S)
            else:
                edges, tabv = np.array([0, 0.1, 0.3, 0.75, 1.5, 3.0, 12.0]), None
            e_s = {}
            for cl, cm in (("T", emu == 1), ("C", emu == 0), ("T+C", np.ones(len(emu), bool))):
                sel = base & cm
                r = K[m_][sel] - K[t_][sel]
                ac = np.abs(K[m_][sel])
                sg = K[s_][sel]
                bins = []
                for b in range(len(edges) - 1):
                    mb = (ac >= edges[b]) & ((ac < edges[b + 1]) if b < len(edges) - 2 else True)
                    if mb.sum() < 30:
                        continue
                    w68 = OSU.width68(r[mb])
                    ref = float(tabv[b]) if tabv is not None else float(np.median(sg[mb]))
                    bins.append({"lo": float(edges[b]), "hi": float(edges[b + 1]), "n": int(mb.sum()),
                                 "width68": w68, "core_rms": OSU.core_rms(r[mb])[0],
                                 "full_rms": OSU.full_rms(r[mb]), "table_sigma": ref,
                                 "ratio": w68 / ref if ref > 0 else float("nan"),
                                 "pull_width68": OSU.width68(r[mb] / sg[mb])})
                    rows_t.append([ang, SNAME[S], cl, f"{edges[b]:g}-{edges[b + 1]:g}", f"{mb.sum():,}",
                                   OSU.fmt(w68, "{:.4f}"), OSU.fmt(OSU.core_rms(r[mb])[0], "{:.4f}"),
                                   OSU.fmt(OSU.full_rms(r[mb]), "{:.3f}"), OSU.fmt(ref, "{:.4f}"),
                                   OSU.fmt(w68 / ref if ref > 0 else None), OSU.fmt(OSU.width68(r[mb] / sg[mb]))])
                n = np.array([b["n"] for b in bins], float)
                ratio = float(np.sum(n * np.array([b["ratio"] for b in bins])) / n.sum()) if len(bins) else float("nan")
                e_s[cl] = {"n": int(sel.sum()), "bins": bins, "ratio_weighted": ratio,
                           "pull_width68": OSU.width68(r / sg), "pull_core": OSU.core_rms(r / sg)[0],
                           "width68": OSU.width68(r), "full_rms": OSU.full_rms(r)}
            res["clusters"][ang][SNAME[S]] = e_s
            # a table bin far below BOTH neighbours is a sparse-bin artefact of the table
            if tabv is not None and len(tabv) >= 3:
                for b in range(1, len(tabv) - 1):
                    if tabv[b] < 0.5 * min(tabv[b - 1], tabv[b + 1]):
                        res["flags"].append(f"table {ang} {SNAME[S]}: bin |cot| {edges[b]:g}-{edges[b + 1]:g} "
                                            f"sigma {tabv[b]:.3f} < half its neighbours "
                                            f"({tabv[b - 1]:.3f}, {tabv[b + 1]:.3f})")
    # ---- the refit crossings, per variant -------------------------------------
    files = out["_inputs"]
    cols = ["layer", "hitAccepted", "selHitClass", "pullAlpha", "pullBeta", "recoCotAlpha", "recoCotBeta",
            "sigAlpha", "sigBeta", "tpLocalCotAlpha", "tpLocalCotBeta", "projCotAlpha", "projCotBeta",
            "hasAlpha", "hasBeta"]
    D = _flat_tables(files, {v.hit: cols for v in out["_variants"]}) if out["_variants"] else {}
    rows_k = []
    for v in out["_variants"]:
        H = D[v.hit]
        good = (H["hitAccepted"] > 0) & (H["selHitClass"] == 0)
        res["kf"][v.name] = {}
        for S in SURFACES:
            ms = good & (H["layer"] == S)
            if ms.sum() < 30:
                continue
            e = {"n": int(ms.sum())}
            for ang, pull, reco, sig, tru, pred, has in (
                    ("alpha", "pullAlpha", "recoCotAlpha", "sigAlpha", "tpLocalCotAlpha", "projCotAlpha", "hasAlpha"),
                    ("beta", "pullBeta", "recoCotBeta", "sigBeta", "tpLocalCotBeta", "projCotBeta", "hasBeta")):
                m = ms & (H[has] > 0) & (H[pull] > SENTINEL) & (H[tru] > SENTINEL)
                if m.sum() < 30:
                    continue
                kp = H[pull][m]
                mt = (H[reco][m] - H[tru][m]) / H[sig][m]
                pe = H[pred][m] - H[tru][m]
                inn = H[reco][m] - H[pred][m]
                # the track-prediction variance the innovation implies, given the table
                implied = OSU.width68(inn) ** 2 - np.median(H[sig][m]) ** 2
                # the SmartPixels model's beta PLATEAU: true |beta| < 25 deg is emitted ~0, so
                # the residual there is ~ -true, whatever |emitted cot| the table is keyed on
                small = np.abs(H[tru][m]) < R_PLATEAU_COT
                e[ang + "_by_true_angle"] = {
                    "lt25deg": {"n": int(small.sum()), "meas_vs_truth_pull_width68": OSU.width68(mt[small])},
                    "ge25deg": {"n": int((~small).sum()), "meas_vs_truth_pull_width68": OSU.width68(mt[~small])}}
                e[ang] = {"n": int(m.sum()), "kf_pull_core": OSU.core_rms(kp)[0], "kf_pull_width68": OSU.width68(kp),
                          "kf_pull_full": OSU.full_rms(kp),
                          "meas_vs_truth_pull_width68": OSU.width68(mt), "meas_vs_truth_pull_core": OSU.core_rms(mt)[0],
                          "pred_minus_truth_width68": OSU.width68(pe), "innovation_width68": OSU.width68(inn),
                          "median_sigma_table": float(np.median(H[sig][m])),
                          "implied_track_sigma": float(np.sqrt(implied)) if implied > 0 else 0.0}
                rows_k.append([v.name, SNAME[S], ang, f"{m.sum():,}", OSU.fmt(e[ang]["kf_pull_core"]),
                               OSU.fmt(e[ang]["kf_pull_width68"]), OSU.fmt(e[ang]["meas_vs_truth_pull_width68"]),
                               OSU.fmt(e[ang]["pred_minus_truth_width68"], "{:.4f}"),
                               OSU.fmt(e[ang]["innovation_width68"], "{:.4f}"),
                               OSU.fmt(e[ang]["median_sigma_table"], "{:.4f}"),
                               f"{OSU.fmt(e[ang + '_by_true_angle']['lt25deg']['meas_vs_truth_pull_width68'])} / "
                               f"{OSU.fmt(e[ang + '_by_true_angle']['ge25deg']['meas_vs_truth_pull_width68'])}"])
                w, mt68 = e[ang]["kf_pull_width68"], e[ang]["meas_vs_truth_pull_width68"]
                # which variance is off: the table's (the measurement against truth over
                # its sigma) or the track's (the KF pull off while the table is right).
                # A KF pull that only follows the table (within R_FLAG_FOLLOW) is the
                # table's, even when the table itself sits just inside the band.
                table_out = np.isfinite(mt68) and not (R_FLAG_BAND[0] <= mt68 <= R_FLAG_BAND[1])
                kf_out = np.isfinite(w) and not (R_FLAG_BAND[0] <= w <= R_FLAG_BAND[1])
                follows = np.isfinite(mt68) and np.isfinite(w) and abs(w / mt68 - 1.0) <= R_FLAG_FOLLOW
                if table_out or (kf_out and follows):
                    res["flags"].append(f"{v.name} {ang} {SNAME[S]}: TABLE sigma {'short' if mt68 > 1 else 'long'}"
                                        f" -- (emitted-true)/sigma width68 {mt68:.2f} on the correct hits "
                                        f"(KF pull {w:.2f})")
                elif kf_out:
                    res["flags"].append(f"{v.name} {ang} {SNAME[S]}: TRACK projection variance "
                                        f"{'short' if w > 1 else 'long'} -- KF pull width68 {w:.2f} while the "
                                        f"table closes ({mt68:.2f})")
            res["kf"][v.name][SNAME[S]] = e
    # ---- grid row -----------------------------------------------------------
    for ax, ang in ((ax_row[0], "alpha"), (ax_row[1], "beta")):
        present = [S for S in SURFACES if SNAME[S] in res["clusters"][ang]]
        xp = np.arange(len(present))
        # the stand-in network's class alone is left to the tables: its "true" angle is unreliable (ratios 2-11)
        g = "α" if ang == "alpha" else "β"
        ys = {}
        for cl, mk, lab in (("T", "o", "clusters emulated from the true direction"),
                            ("T+C", "^", "all linked clusters (with the stand-in network's)")):
            ys[cl] = np.array([res["clusters"][ang][SNAME[S]][cl]["ratio_weighted"] for S in present], float)
            ax.plot(xp, ys[cl], marker=mk, ms=5, label=f"{lab}: width of emitted − true over the table's σ")
        if out["_variants"]:
            v0 = out["_variants"][0].name
            kf = lambda k: [res["kf"].get(v0, {}).get(SNAME[S], {}).get(ang, {}).get(k, np.nan) for S in present]      # noqa: E731
            ax.plot(xp, kf("kf_pull_width68"), marker="*", ms=7, ls="--", color=OSU.INK,
                    label="Kalman refit's angle pull on its accepted own clusters")
            ax.plot(xp, kf("meas_vs_truth_pull_width68"), marker="s", ms=4, ls=":", color=OSU.C_6,
                    label="(emitted − true) / table σ on those clusters")
        ax.axhspan(*R_FLAG_BAND, color=OSU.GRID, alpha=0.7, lw=0)
        ax.axhline(1.0, color=OSU.INK2, lw=0.8, ls=":")
        surface_axis(ax, present); ax.set_ylabel(f"width relative to the stated σ of cot {g}  (1 = exact)")
        ax.legend()
        OSU.say(ax, f"cot {g}: for clusters emulated from the truth the error is {OSU.span(ys['T'], '{:.2f}')} times the σ "
                    f"the refit is told; with the stand-in network's clusters {OSU.span(ys['T+C'], '{:.2f}')} times",
                f"Calibration check of the emulated local angle cot {g}: the width (half the 16 %–84 % span) of emitted "
                "minus true, divided by the σ of the emulator's table for that surface and angle bin, averaged over "
                "the bins weighted by clusters, per surface; clusters linked to a particle. Grey band: within 15 % "
                "of 1. Above 1: the refit is told a σ that is too small. Read: where the σ table describes the "
                "angles the refit is given. The table was built on emulated clusters; this says nothing about a "
                "real sensor.")
    ax = ax_row[2]
    ax.axis("off")
    ax.text(0.0, 1.0, "FLAGS (outside [0.85, 1.15]):\n" + ("\n".join(textwrap.fill(f, 80) for f in res["flags"][:20])
                                                         or "none")
            + f"\n\nsigma table: {prov.get('emuSigmaSet', '?')}\n  {prov.get('table_path', prov.get('table_status', ''))}"
            + (f"\n  sha256 {prov['table_sha256'][:16]}" if "table_sha256" in prov else ""),
            fontsize=5.6, va="top", family="monospace", transform=ax.transAxes)

    with OSU.Pages(out, "spix_refit_angle_monitor") as pdf:
        # residual-width / table curves per surface
        for ang in ("alpha", "beta"):
            present = [S for S in SURFACES if SNAME[S] in res["clusters"][ang]]
            fig, axs = plt.subplots(2, 4, figsize=(17, 8.5), squeeze=False)
            for i, S in enumerate(present[:8]):
                ax = axs[i // 4][i % 4]
                for cl, st in (("T", "o-"), ("C", "s--"), ("T+C", "^-")):
                    b = res["clusters"][ang][SNAME[S]][cl]["bins"]
                    x = [0.5 * (e["lo"] + min(e["hi"], 6)) for e in b]
                    ax.plot(x, [e["width68"] for e in b], st, ms=3, label=f"w68 {cl}")
                b = res["clusters"][ang][SNAME[S]]["T+C"]["bins"]
                ax.step([e["lo"] for e in b] + [min(b[-1]["hi"], 6)] if b else [],
                        [e["table_sigma"] for e in b] + [b[-1]["table_sigma"]] if b else [], where="post",
                        color="k", lw=1.4, label="table sigma")
                ax.set_xscale("symlog", linthresh=0.1); ax.set_yscale("log"); ax.grid(alpha=.3)
                ax.set_title(SNAME[S], fontsize=9)
                ax.set_xlabel(f"|emitted cot{ang}|", fontsize=8); ax.set_ylabel("(q84-q16)/2 of emitted - true", fontsize=8)
            for j in range(len(present), 8):
                axs[j // 4][j % 4].axis("off")
            from matplotlib.lines import Line2D
            fig.legend([Line2D([0], [0], marker=m, ls=l, color=c) for m, l, c in
                        (("o", "-", "C0"), ("s", "--", "C1"), ("^", "-", "C2"), ("", "-", "k"))],
                       ["emulated from the true direction", "stand-in network, linked to a particle", "both together",
                        "σ the refit is told (the emulator's table)"], loc="lower center", ncol=4, frameon=False)
            fig.suptitle(f"Emitted − true cot {ang}: its width against the σ the refit is told, per surface "
                         f"(clusters linked to a particle)", fontsize=11)
            fig.tight_layout(rect=(0, 0.04, 1, 0.97))
            pdf.savefig(fig, caption=f"Per surface: the width (half the 16 %–84 % span) of emitted minus true cot {ang} in bins of "
                        "the emitted |cot|, for the two kinds of estimate and both together, with the σ of the "
                        "emulator's table in the same bins (black). Read: where a coloured line sits above the "
                        "black one, the refit is told a σ that is too small. Emulated placeholders: no statement "
                        "about a real sensor.")
            plt.close(fig)
        pdf.table("cluster angle residual widths vs the sigma table, per surface x class x |cot| bin",
                        ["angle", "surface", "class", "|cot| bin", "n", "width68", "core RMS", "full RMS",
                         "table sigma", "w68/table", "pull w68"], rows_t,
                        notes=[f"sigma table: {prov.get('emuSigmaSet', '?')} -> {prov.get('table_path', prov.get('table_status'))}",
                               "width68 = (q84-q16)/2 (the table's definition); class T = truth-consistent, C = CNN+donor "
                               "route (its 'true' angle unreliable); pull = residual / the cluster's stored sigma.",
                               f"stored sigma vs table: {res.get('stored_sigma_vs_table')}"],
                        highlight=lambda r: r[2] == "T+C" and r[9] not in ("-",) and
                        not (R_FLAG_BAND[0] <= float(r[9]) <= R_FLAG_BAND[1]))
        pdf.table("KF angle pulls on the refit's correct accepted hits",
                        ["variant", "surface", "angle", "n", "KF pull core", "KF pull w68", "meas-truth pull w68",
                         "pred-truth w68", "innovation w68", "median sigma table",
                         "meas-truth w68 |true|<25 / >=25 deg"], rows_k,
                        notes=["KF pull = the producer's (innovation / sqrt(track var + sigma^2)); meas-truth pull = "
                               "(emitted - true)/sigma: ~1 => the table is right;",
                               "pred-truth = the track's predicted angle minus the true one (cot units): with the "
                               "table sigma it should add in quadrature to the innovation width.",
                               "Track-side sigma (projection covariance) per crossing: the informed projection study's pull decomposition.",
                               "Last column: the emulator's beta PLATEAU -- a true |angle| < 25 deg is emitted near 0, "
                               "so the residual there is ~ -true whatever the |emitted cot| key of the table says."])
        pdf.table("flags", ["flag"], [[f] for f in res["flags"]] or [["none"]])
    out["angle_monitor"] = res
    mon = out["_monitor"].setdefault("R3_angle_monitor", {})
    mon["sigma_table"] = {k: prov.get(k) for k in ("emuSigmaSet", "table_sha256", "angleSource", "emuInflation",
                                                    "emuDiscAlphaOffset", "table_status")}
    mon["cluster_width68_over_table"] = {ang: {s: {cl: e[cl]["ratio_weighted"] for cl in e}
                                               for s, e in res["clusters"][ang].items()} for ang in ("alpha", "beta")}
    mon["cluster_pull_width68"] = {ang: {s: {cl: e[cl]["pull_width68"] for cl in e}
                                         for s, e in res["clusters"][ang].items()} for ang in ("alpha", "beta")}
    mon["kf_meas_vs_truth_by_true_angle"] = {
        vn: {s: {ang: {k: v["meas_vs_truth_pull_width68"] if v["n"] >= R_MIN_N else None
                       for k, v in e[ang + "_by_true_angle"].items()}
                 for ang in ("alpha", "beta") if ang + "_by_true_angle" in e}
             for s, e in d.items()} for vn, d in res["kf"].items()}
    mon["kf_meas_vs_truth_pull_width68"] = {
        vn: {s: {ang: e[ang]["meas_vs_truth_pull_width68"] for ang in ("alpha", "beta") if ang in e}
             for s, e in d.items()} for vn, d in res["kf"].items()}
    mon["kf_pull_width68"] = {vn: {s: {ang: e[ang]["kf_pull_width68"] for ang in ("alpha", "beta") if ang in e}
                                   for s, e in d.items()} for vn, d in res["kf"].items()}
    mon["flags"] = res["flags"]
    print(f"   {len(res['flags'])} flag(s): " + "; ".join(res["flags"][:12]))


def study_covariance_check(X, K, P, ax_row, out):
    """Refit covariance calibration check: the pulls and coverage of the
    quantities the refit-calibration scripts tune, per SURFACE and overall.

      innovation pulls  the producer's position pulls pullX / pullY on its correct
                        accepted hits: (cluster - running projection) / sqrt(track
                        variance + CPE variance) -- the seed + material + R model
                        in one number per surface (pullX is the first scalar
                        update; pullY follows it), core / full width and coverage
                        of |pull| < 1, 2, 3 against the Gaussian 0.683 / 0.954 /
                        0.997, per surface and true-pT bin of the OT track;
      final state       the refit track parameters' pulls against truth (from the track-parameter study,
                        SP tracks with the OT link): coverage per parameter and
                        |eta| bin.

    NOT INVOKED: the calibration scripts (refit_calibration.py extraction +
    refit_calibration_fit.py joint fits) are a multi-hour, barrel-only
    pipeline; what a full recalibration with the discs needs is listed on the PDF.
    """
    if not out["_variants"]:
        out["covariance_check"] = {"skipped": "needs the Kalman refit hit table (innovation pulls), absent from this input"}
        for a in ax_row:
            a.axis("off")
        return
    files = out["_inputs"]
    cols = ["layer", "trackIdx", "hitAccepted", "selHitClass", "pullX", "pullY"]
    spec = {v.hit: cols for v in out["_variants"]}
    spec[REF] = ["pt", "eta"]
    D = _flat_tables(files, spec)
    OT = D[REF]
    res = {"innovation": {}, "final_state": {}}
    rows = []
    for v in out["_variants"]:
        H = D[v.hit]
        g = OT["_off"][H["_ev"]] + H["trackIdx"].astype(np.int64)
        pt = OT["pt"][g]
        good = (H["hitAccepted"] > 0) & (H["selHitClass"] == 0) & (H["pullX"] > SENTINEL) & (H["pullY"] > SENTINEL)
        res["innovation"][v.name] = {}
        for S in SURFACES:
            ms = good & (H["layer"] == S)
            if ms.sum() < 30:
                continue
            e = {}
            for axn, col in (("u", "pullX"), ("v", "pullY")):
                p = H[col][ms]
                c, fo = OSU.core_rms(p)
                e[axn] = {"n": int(ms.sum()), "core": c, "frac_out": fo, "full": OSU.full_rms(p), **OSU.coverage(p),
                          "core_by_pt": {pl: (OSU.core_rms(H[col][ms & (pt >= R_PT_EDGES[i]) & (pt < R_PT_EDGES[i + 1])])[0]
                                              if (ms & (pt >= R_PT_EDGES[i]) & (pt < R_PT_EDGES[i + 1])).sum() >= 30
                                              else None) for i, pl in enumerate(R_PT_LABELS)}}
                rows.append([v.name, SNAME[S], axn, f"{ms.sum():,}", OSU.fmt(c), OSU.fmt(fo), OSU.fmt(e[axn]["full"]),
                             OSU.fmt(e[axn]["lt1"]), OSU.fmt(e[axn]["lt2"]), OSU.fmt(e[axn]["lt3"])]
                            + [OSU.fmt(e[axn]["core_by_pt"][pl]) for pl in R_PT_LABELS])
            res["innovation"][v.name][SNAME[S]] = e
    tp = out.get("track_parameters", {}).get("populations", {})
    frows = []
    for pn, b in tp.items():
        if "OT link" not in pn and pn != "OT":
            continue
        res["final_state"][pn] = {el: {k: {c: b["bins"][el]["all"][k].get(c) for c in ("pull_core", "pull_lt1", "pull_lt2", "pull_lt3")}
                                       for k, _, _, _ in R1_PARAMS} for el in R_ETA_LABELS}
        for el in R_ETA_LABELS:
            frows.append([pn, el] + [f"{OSU.fmt(b['bins'][el]['all'][k]['pull_core'], '{:.2f}')} / "
                                     f"{OSU.fmt(b['bins'][el]['all'][k].get('pull_lt1'), '{:.3f}')}"
                                     for k, _, _, _ in R1_PARAMS])
    v0 = out["_variants"][0].name
    many = len(res["innovation"]) > 1
    for ax, axn, word in ((ax_row[0], "u", "the bending direction (local x; r-φ)"),
                          (ax_row[1], "v", "the other direction (local y; z on a barrel layer, r on a disc)")):
        present = [S for S in SURFACES if SNAME[S] in res["innovation"].get(v0, {})]
        xp = np.arange(len(present))
        for vn, d in list(res["innovation"].items())[:6]:
            y = np.array([d.get(SNAME[S], {}).get(axn, {}).get("core", np.nan) for S in present], float)
            ax.plot(xp, y, marker="o", ms=5, label=f"Kalman refit {vn}" if many else "Kalman refit, accepted own clusters")
        y0 = np.array([res["innovation"][v0].get(SNAME[S], {}).get(axn, {}).get("core", np.nan) for S in present], float)
        ax.axhline(1.0, color=OSU.INK2, lw=0.9, ls=":", label="1: the stated σ equals the scatter")
        surface_axis(ax, present); ax.set_ylabel("core RMS of (cluster − projection) / stated σ"); ax.legend()
        OSU.say(ax, f"In {word.split(' (')[0]} the refit's stated σ of cluster minus projection is "
                    + (f"within 15 % of the scatter on every surface (pull width {OSU.span(y0, '{:.2f}')})"
                       if np.nanmax(np.abs(y0 - 1)) < 0.15 else
                       f"off by up to {100 * np.nanmax(np.abs(y0 - 1)):.0f} % (pull width {OSU.span(y0, '{:.2f}')}; 1 is exact)"),
                f"Core RMS of the pull the refit stored for each accepted cluster, in {word}: cluster position minus "
                "the running projection, divided by the σ the refit states for that difference (projection covariance "
                "plus cluster error), per surface; accepted clusters that are the particle's own, at least 30 per "
                "surface. Above 1: the stated σ is too small; below 1: too large. Read: whether the covariance the "
                "Kalman refit propagates can be trusted to size a search window.")
    ax = ax_row[2]
    xq = np.arange(len(R1_PARAMS))
    worst = {}
    for pn, col in zip(res["final_state"], [OSU.C_OT] + list(OSU.PALETTE)):
        for (j, el), mk in zip(enumerate(R_ETA_LABELS), "osD"):
            y = np.array([_nan(res["final_state"][pn][el][k]["pull_core"]) for k, *_ in R1_PARAMS], float)
            worst.setdefault(pn, []).append(y)
            ax.plot(xq + 0.12 * (j - 1), y, marker=mk, ms=5, ls="none", color=col,
                    label=("OT track" if pn == "OT" else "Kalman refit") + ", true |η| "
                    + el.replace("|eta|", "").replace("<", "0–").replace("-", "–"))
    if worst:
        ax.axhline(1.0, color=OSU.INK2, lw=0.9, ls=":")
        ax.set_yscale("log")
        ax.set_xticks(xq, ["d0", "z0", "q/pT", "φ0", "cot θ"]); ax.set_xlabel("track parameter")
        ax.set_ylabel("core RMS of (estimate − true) / stated σ  (1 = exact)"); ax.legend()
        last = np.array(worst[list(worst)[-1]])
        OSU.say(ax, ("The Kalman refit's" if len(worst) > 1 else "The OT track's") + " stated σ of the track parameters: "
                    f"pull widths from {np.nanmin(last):.2f} to {np.nanmax(last):.1f}, widest for "
                    f"{['d0', 'z0', 'q/pT', 'φ0', 'cot θ'][int(np.nanargmax(np.nanmax(last, axis=0)))]}",
                "Core RMS of the pull of each track parameter against the truth (estimate minus true value over "
                "the σ from the track's own covariance; for pT the pull of q/pT), in three bins of the true |η|, "
                "true pT ≥ 2 GeV, for the OT track and for the Kalman refit of the same tracks. 1: the stated σ "
                "equals the scatter; above 1: the σ is too small by that factor. Log scale. Read: which stated σ a "
                "downstream user can take at face value.")
    else:
        ax.axis("off")
    with OSU.Pages(out, "spix_refit_covariance_check") as pdf:
        pdf.table("innovation pulls on the correct accepted hits, per variant and surface",
                        ["variant", "surface", "axis", "n", "core RMS", "frac out", "full RMS", "|p|<1", "|p|<2",
                         "|p|<3"] + [f"core pT {pl}" for pl in R_PT_LABELS], rows,
                        notes=["Gaussian: |p|<1 0.683, |p|<2 0.954, |p|<3 0.997; core = 3-sigma-clipped RMS about 0.",
                               "Disc u = r-phi, v = radius. pT = the OT track's."])
        pdf.table("final-state pulls (core RMS / coverage |pull|<1) against truth",
                        ["population", "true |eta|"] + [f"{nm}" for _, nm, _, _ in R1_PARAMS], frows,
                        notes=["From the track-parameter study (true pT >= 2): OT tracks (own link) and SP tracks (OT link)."])
        fig = plt.figure(figsize=(11.7, 8.3))
        fig.text(0.04, 0.95, "what a full refit-covariance recalibration with the discs needs", fontsize=12,
                 fontweight="bold", va="top")
        fig.text(0.04, 0.9, "\n".join([
            "The calibration pipeline (refit_calibration.py extraction + refit_calibration_fit.py joint fits; v3 JSON",
            "consumed by the informed projection study --refit-calibration) is BARREL-ONLY and was fitted on payload-era barrel refits:",
            "  1. extraction: run ot_projection.evaluate_surface over IL1-IL4 AND ID1-ID4 (the kernel now supports it),",
            "     with the TP truth helix projected onto the disc module planes (disc_s) -- refit_calibration.py loops",
            "     IT_LAYERS only;",
            "  2. seed deficit: re-measure cov(TTTrack - truth at the POCA) per (floor group incl. the OT disk-stub",
            "     groups, stub count, pT bin) on canon_v2 -- the forward OT tracks dominate the disc crossings;",
            "  3. material: disc planes (TFPX module 1.34% X0 at normal incidence, path factor 1/|cos|) and the",
            "     |eta| > 1.2 service shell (1.7-1.9x the barrel gap, tkLayout / D121 scan) in the 'planes' list,",
            "     keyed by z for discs;",
            "  4. R tables: rebuild the CPE / angle error lookup on the emulator clusters, per surface incl. discs",
            "     (disc local y = radius; the emu disc beta has no Gaussian core, see the angle-estimate monitor);",
            "  5. export a v4 JSON with disc planes and groups; then the informed projection study's calibrated mode can visit discs",
            "     (today it is restricted to IL1-IL4 when a calibration is given).",
            "The monitoring here (innovation pulls per surface and pT, final-state coverage) is what such a",
            "recalibration would be judged on; it runs on every omnibus invocation."]),
                 fontsize=9, va="top", family="monospace")
        pdf.savefig(fig, caption="A text page: what a recalibration of the Kalman refit's covariance including the discs "
                    "would need. Kept for the record; the Kalman variant is no longer the production variant.")
        plt.close(fig)
    out["covariance_check"] = res
    mon = out["_monitor"].setdefault("R4_covariance_check", {})
    mon["innovation_pull_core"] = {vn: {s: {a: e[a]["core"] for a in e} for s, e in d.items()}
                                   for vn, d in res["innovation"].items()}
    mon["innovation_coverage_lt1"] = {vn: {s: {a: e[a]["lt1"] for a in e} for s, e in d.items()}
                                      for vn, d in res["innovation"].items()}
    mon["final_state"] = res["final_state"]


def study_track_mva(X, K, P, ax_row, out):
    """Track-MVA performance per variant (ngtagger.train.trackmva, the
    canonical/prompt family): the clean head's AUC and the sigma_hat(d0) head's
    68% coverage against |eta|. A frozen bundle is used when --trackmva-bundle
    holds the variant's (trackmva_<family>_<mask>), otherwise the heads are
    trained with event cross-fitting (outer, 5 folds; --train-only files never
    evaluated). OFF by default (--with-trackmva): it trains several HGB models
    per variant. NB a bundle trained on another build (e.g. the barrel-only
    canon_v1 refit) scores the disc-refit tracks out of its training domain."""
    if not out.get("_with_trackmva"):
        msg = "off by default; enable with --with-trackmva (trains/loads HGB track MVAs per variant)"
        out["track_mva"] = {"skipped": msg}
        for a in ax_row:
            a.axis("off")
        ax_row[0].text(0.02, 0.5, "track MVA SKIPPED:\n" + msg, fontsize=7, va="center")
        return
    from sklearn.metrics import roc_auc_score
    from ngtagger.train import trackmva as TM
    files = out["_inputs"]
    res, rocs = {}, {}
    for v in out["_variants"]:
        family = "canonical" if v.name == CANONICAL else "prompt"
        T, E = TM.build_dataset(files, family, v.mask, step_events=25, max_events=MAX_EVENTS, log=lambda m: None)
        bdir = out.get("_trackmva_bundle")
        bpath = os.path.join(bdir, TM.bundle_stem(family, v.mask) + "_meta.json") if bdir else None
        if bpath and os.path.exists(bpath):
            M = TM.load_bundle(bpath)
            sc = M.predict(T, "refit", quantiles=True)
            outer = np.column_stack([sc[c] for c in TM.EVAL_COLUMNS])
            how = f"frozen bundle {bpath}"
            tested = np.ones(len(outer), bool)
        else:
            # the --train-only entries that name one of these inputs (f01/f02 by default)
            tro = [t for t in out.get("_train_only") or [] if any(t in os.path.basename(f) for f in files)]
            to = TM.train_only_mask(files, tro)
            folds = TM.event_folds(E["file"], to, TM.N_FOLDS, 0)[T["evt"]]
            scores = TM.crossfit(T, "refit", folds, "outer", TM.N_FOLDS, log=lambda m: None)
            outer = TM.outer_scores(scores, folds, "outer")
            tested = folds >= 0
            how = "event cross-fitting (outer, 5 folds)"
        matched, clean, rd0, rz0 = TM.truth(T, "refit", "ot")
        eta = np.abs(T["b_eta"])
        e = {"how": how, "per_eta": {}}
        for i, el in enumerate(R_ETA_LABELS):
            m = tested & (eta >= R_ETA_EDGES[i]) & (eta < R_ETA_EDGES[i + 1]) & np.isfinite(outer[:, 0])
            mm = m & matched
            cov = np.mean((rd0[mm] >= outer[mm, 5]) & (rd0[mm] <= outer[mm, 7])) if mm.any() else np.nan
            e["per_eta"][el] = {"n": int(m.sum()),
                                "auc_clean": float(roc_auc_score(clean[m], outer[m, 0])) if len(set(clean[m])) == 2 else None,
                                "sd0_coverage_68": float(cov)}
        res[v.name] = e
        rocs[v.name] = (outer[:, 0], np.asarray(clean, bool), np.asarray(T["evt"]), tested & np.isfinite(outer[:, 0]), eta, how)
        print(f"   {v.label} [{how}] AUC(clean) / sigma_hat(d0) 68% coverage per |eta|: " + "  ".join(
            f"{el} {OSU.fmt(d['auc_clean'])}/{OSU.fmt(d['sd0_coverage_68'])}" for el, d in e["per_eta"].items()))
    out["track_mva"] = res
    out["_monitor"]["R5_track_mva"] = {vn: e["per_eta"] for vn, e in res.items()}
    ax = ax_row[0]
    xs = np.arange(len(R_ETA_LABELS))
    grid = np.logspace(-3, 0, 60)
    aucs = []
    for vn, (score, lab, evt, ok, eta_, how_) in list(rocs.items())[:1]:
        for i, (el, col) in enumerate(zip(R_ETA_LABELS, OSU.PALETTE)):
            m = ok & (eta_ >= R_ETA_EDGES[i]) & (eta_ < R_ETA_EDGES[i + 1])
            if m.sum() < 200 or lab[m].all() or not lab[m].any():
                continue
            mid, lo, hi, auc, alo, ahi = BRG.roc_band(score[m], lab[m], evt[m], grid)
            aucs.append(auc)
            ax.fill_between(grid, lo, hi, color=col, alpha=0.25, lw=0)
            ax.plot(grid, mid, color=col, lw=2, label=f"|η| {el.replace('|eta|', '').replace('<', '0–').replace('-', '–')}: area "
                    f"{auc:.3f} [{alo:.3f}, {ahi:.3f}]; {int(lab[m].sum()):,} clean, {int((~lab[m]).sum()):,} not")
        ax.set_xscale("log"); ax.set_xlim(1e-3, 1); ax.set_ylim(0, 1.02)
        ax.set_xlabel("tracks that are not clean passing a score cut  (lower is better)")
        ax.set_ylabel("clean tracks passing the cut  (higher is better)"); ax.legend()
        OSU.say(ax, "Clean-track score trained on Kalman-refit tracks (_seedlessRefit): ROC curves per |η| bin, area "
                    f"{OSU.span(aucs, '{:.3f}')}" if aucs else "Clean-track score on Kalman-refit tracks (_seedlessRefit): too few tracks for a ROC curve",
                RETIRED + "ROC curves of the gradient-boosted clean-track score trained and tested on Kalman-refit "
                f"tracks (input tracks: _seedlessRefit), in three bins of the OT track's |η|; {how_}. Bands: 68 %, "
                "bootstrap over events. Trained on the 100 events of this one sample, so the curves show that the "
                "study runs and roughly where it lands, not a performance to quote. The current track MVAs (_BRGBL) "
                "are in the BR-GBL notebook.")
    ax = ax_row[1]
    for vn, e in res.items():
        ax.plot(xs, [e["per_eta"][el]["sd0_coverage_68"] for el in R_ETA_LABELS], "o-", label=f"d0 width output _seedlessRefit ({vn})")
    ax.axhline(0.683, color=OSU.INK2, ls=":", label="68.3 %: the predicted interval is right")
    ax.set_xticks(xs, R_ETA_LABELS); ax.set_xlabel("OT track |η|")
    ax.set_ylabel("true d0 inside the predicted 68 % interval"); ax.legend()
    OSU.say(ax, "Predicted d0 interval on Kalman-refit tracks (_seedlessRefit): fraction of tracks whose true d0 is inside",
            RETIRED + "Fraction of matched tracks whose d0 residual lies inside the 68 % interval predicted by the "
            "width outputs trained on Kalman-refit tracks (_seedlessRefit), in three bins of |η|. Dotted: 68.3 %.")


# --------------------------------------------------------------------------
# G. Angle response: emitted vs true local angle per emulator class
# --------------------------------------------------------------------------
# The design the physicist settled on (2026-10-14), from the prototype
# doc-archive/sketches/angle_byclass_deteta.py: one page per surface x angle, twelve
# panels of DETECTOR |eta| (the cluster POSITION from the origin, asinh(z / r); never the
# particle's eta), x = |true local angle|, y = sign(true) x emitted local angle, per class.
AR_ETA_EDGES = np.array([0, .2, .4, .6, .8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0, 2.2, 2.5])
AR_ETA_LABELS = [f"{AR_ETA_EDGES[i]:.1f}-{AR_ETA_EDGES[i + 1]:.1f}" for i in range(len(AR_ETA_EDGES) - 1)]
# linked clusters of TPs in each pT set (>= 1 GeV in all: angle.error_table's population; see the study): key, title, range
AR_PT_SETS = (("pt_1_2", "TP pT 1-2 GeV", 1.0, 2.0), ("pt_ge_2", "TP pT ≥ 2 GeV", 2.0, np.inf))
AR_NBINS = 16             # equal-population bins of |true| per panel, shared among its clumps
AR_GAP = (3.0, 0.08)      # a gap: an empty |true| stretch wider than max(3 deg, 8 % of the 1-99 % range)
AR_MIN_PANEL = 50         # clusters a panel needs to be drawn
AR_MIN_BIN = 20           # clusters of a class a bin needs to be drawn
AR_C_LABEL = ("linked class C: x = the linked particle's direction at the module, which passes more than 1 cm from "
              "the hit (or is neutral)")
AR_CLASSES = (("T", 1, OSU.C_FIT, "class T (emulated from truth)"), ("C", 0, OSU.C_CORR, AR_C_LABEL))
AR_WORDS = {"T": "emulated from the true direction", "C": "stand-in network, linked to a particle"}
AR_GREEK = {"alpha": "α", "beta": "β"}
AR_ANGLES = (("alpha", "localCotAlpha", "tpLocalCotAlpha", "hasAlpha", "sizeX"),
             ("beta", "localCotBeta", "tpLocalCotBeta", "hasBeta", "sizeY"))
AR_COLS = ["surface", "tpIdx", "tpEmuClass", "tpPt", "globalR", "globalZ"] + [c for a in AR_ANGLES for c in a[1:]]
# the truth-free pages: emitted |angle| against the cluster length along it, per class (no truth cut)
AR_TF_CLASSES = (("T", OSU.C_FIT, "emulated from the true direction"),
                 ("C linked", OSU.C_CORR, "stand-in network, linked to a particle"),
                 ("C unlinked", OSU.C_5, "stand-in network, not linked (no true angle, no particle pT: all)"))
AR_TF_DEG_BINS = 360      # 0.25 deg bins of the emitted |angle| (0-90 deg), for the medians
AR_TF_SIZES = 256         # cluster lengths 0-255 pixels (the nano's uint8)
AR_CONTEXT = [
    "Class C's folded mean near 0 is mainly a SIGN effect: the sign of its emitted alpha agrees with the linked "
    "particle's only ~50 % of the time (class T: 84-98 %). Whether the CNN is wrong or the linked particle (which "
    "passes more than 1 cm from the hit, or is neutral) is the wrong reference cannot be decided from the nano; no "
    "further test is planned (question closed by the physicist, 2026-10-14).",
    "The CNN image crop is 24 x 16 pixels; it truncates only 0.5 % of clusters.",
    "Module-frame angles: atan(localCot*) emitted, atan(tpLocalCot*) true (the TP's helix at the hit); the disc "
    "sense-rule fix does not affect them. Module orientations are combined (they agree within fluctuations).",
    "Unlinked class C has no true angle and is not in the response curves; the truth-free pages (one per surface: "
    "emitted |alpha| vs sizeX, |beta| vs sizeY) show it beside class T and linked class C."]


def _ar_bins(tr):
    """(bins, w) of one panel: AR_NBINS equal-population bins of |true| over its 1-99 % range, shared among
    the clumps of |true| that gaps wider than w = max(3 deg, 8 % of that range) separate; no bin spans a gap."""
    lo1, hi99 = np.percentile(tr, [1, 99])
    w = max(AR_GAP[0], AR_GAP[1] * (hi99 - lo1))
    t = np.sort(tr[(tr >= lo1) & (tr <= hi99)])
    bins = []
    for c in np.split(t, np.where(np.diff(t) > w)[0] + 1):
        k = max(1, int(round(AR_NBINS * len(c) / len(t))))
        e = np.unique(np.quantile(c, np.linspace(0, 1, k + 1)))
        e[-1] = np.nextafter(e[-1], np.inf)
        bins += list(zip(e[:-1], e[1:]))
    return bins, w


def _ar_curve(tr, em, bins):
    """[bin, (mean |true|, mean emitted, sd emitted, n)] over the bins holding >= AR_MIN_BIN clusters."""
    rows = []
    for a, b in bins:
        mb = (tr >= a) & (tr < b)
        if mb.sum() >= AR_MIN_BIN:
            rows.append((tr[mb].mean(), em[mb].mean(), em[mb].std(), mb.sum()))
    return np.array(rows, float).reshape(-1, 4)


def _ar_summary(cv):
    """mean_slope = the count-weighted least-squares slope of the bin means of the emitted angle against the
    bin means of |true| (1 = unbiased response, 0 = flat); median_sd_deg = the median over the bins of the
    emitted angle's sd."""
    if not len(cv):
        return {"n": 0, "n_bins": 0, "mean_slope": None, "median_sd_deg": None}
    x, y, sd, n = cv.T
    slope = None
    if len(cv) >= 2 and np.ptp(x) > 0:
        xm, ym = np.average(x, weights=n), np.average(y, weights=n)
        slope = float(np.sum(n * (x - xm) * (y - ym)) / np.sum(n * (x - xm) ** 2))
    return {"n": int(n.sum()), "n_bins": int(len(cv)), "mean_slope": slope, "median_sd_deg": float(np.median(sd))}


def _ar_load(files):
    """The study's own read, file by file (only its columns). Returns (d, tf, n_all, n_ev), per pT set k of
    AR_PT_SETS:
    d[k][angle] = the folded angles [deg], class and detector |eta| of the linked clusters (tpIdx >= 0) of TPs
    in the set's pT range whose emitted angle is present (the stored has-flag: the omnibus's |cot| <= 12 cap
    is not applied, so the response is shown up to +-90 deg) and whose true angle is not the -999 fill;
    tf[k][angle] = for the truth-free pages, over every cluster with the emitted angle present, per surface x
    class (T / linked C in the set's pT range; unlinked C, which has no TP, in every set) x cluster length: a
    0.25 deg histogram of the emitted |angle| and its sum and sum of squares; n_all = the count of all
    clusters per surface x |eta| bin (a panel without any has no sensors)."""
    deg = {k: {} for k, *_ in AR_PT_SETS}
    shp = (len(SURFACES), len(AR_TF_CLASSES), AR_TF_SIZES)
    tf = {k: {a[0]: {"h": np.zeros(shp + (AR_TF_DEG_BINS,), np.int64), "s1": np.zeros(shp), "s2": np.zeros(shp)}
              for a in AR_ANGLES} for k, *_ in AR_PT_SETS}
    sidx = np.full(32, -1, np.int64)
    sidx[list(SURFACES)] = np.arange(len(SURFACES))
    n_all = {S: np.zeros(len(AR_ETA_EDGES) - 1, np.int64) for S in SURFACES}
    left = MAX_EVENTS
    n_ev = 0
    for f in files:
        if left is not None and left <= 0:
            break
        with uproot.open(f"{f}:Events") as t:
            stop = None if left is None else min(t.num_entries, left)
            A = t.arrays(filter_name=SPN.cluster_branches(t.keys(), AR_COLS, cap_angles=False), entry_stop=stop)
        D, ncl = SPN.flat_clusters(A, AR_COLS, cap_angles=False)
        del A
        n_ev += len(ncl)
        if left is not None:
            left -= len(ncl)
        aeta = np.abs(np.arcsinh(D["globalZ"].astype(np.float64) / D["globalR"].astype(np.float64)))
        ebin = np.digitize(aeta, AR_ETA_EDGES) - 1
        okb = (ebin >= 0) & (ebin < len(AR_ETA_EDGES) - 1)
        for S in SURFACES:
            n_all[S] += np.bincount(ebin[okb & (D["surface"] == S)], minlength=len(n_all[S]))
        linked = D["tpIdx"] >= 0
        c3 = np.where(D["tpEmuClass"] == 1, 0, np.where(D["tpEmuClass"] == 0, np.where(linked, 1, 2), -1))
        si = sidx[np.clip(D["surface"].astype(np.int64), 0, 31)]
        counts = []
        for key, title, lo, hi in AR_PT_SETS:
            inset = linked & (D["tpPt"] >= lo) & (D["tpPt"] < hi)
            counts.append(f"{title} {int(inset.sum())}")
            for ang, em_c, tr_c, has_c, size_c in AR_ANGLES:
                m = inset & (D[has_c] > 0) & (D[tr_c] > SPN.ABSENT_BELOW)
                tr = np.degrees(np.arctan(D[tr_c][m].astype(np.float64)))
                em = np.degrees(np.arctan(D[em_c][m].astype(np.float64)))
                part = {"surface": D["surface"][m].astype(np.int16), "cls": D["tpEmuClass"][m].astype(np.int8),
                        "aeta": aeta[m].astype(np.float32), "tr": np.abs(tr).astype(np.float32),
                        "em": (np.sign(tr) * em).astype(np.float32)}
                for c, v in part.items():
                    deg[key].setdefault(ang, {}).setdefault(c, []).append(v)
                mt = (D[has_c] > 0) & (si >= 0) & (((c3 == 0) | (c3 == 1)) & inset | (c3 == 2))
                a = np.abs(np.degrees(np.arctan(D[em_c][mt].astype(np.float64))))
                cell = ((si[mt] * len(AR_TF_CLASSES) + c3[mt]) * AR_TF_SIZES
                        + np.minimum(D[size_c][mt].astype(np.int64), AR_TF_SIZES - 1))
                ab = np.minimum((a / 90.0 * AR_TF_DEG_BINS).astype(np.int64), AR_TF_DEG_BINS - 1)
                T_ = tf[key][ang]
                T_["h"] += np.bincount(cell * AR_TF_DEG_BINS + ab, minlength=T_["h"].size).reshape(T_["h"].shape)
                T_["s1"] += np.bincount(cell, weights=a, minlength=T_["s1"].size).reshape(shp)
                T_["s2"] += np.bincount(cell, weights=a * a, minlength=T_["s2"].size).reshape(shp)
        print(f"   (G) {os.path.basename(f)}: {len(ncl)} events; linked clusters " + ", ".join(counts))
    return ({key: {ang: {c: np.concatenate(v) for c, v in dd.items()} for ang, dd in d.items()} for key, d in deg.items()},
            tf, n_all, n_ev)


def _ar_size_page(pdf, S, tf, files, pt_title):
    """The truth-free page of surface S: emitted |alpha| vs sizeX and |beta| vs sizeY, per class (T, linked
    C, unlinked C) over every cluster with the angle present: the median (from the 0.25 deg histogram) and
    the median +-1 sd / +-2 sd bands per cluster length with >= AR_MIN_BIN clusters."""
    i = SURFACES.index(S)
    edges = np.linspace(0.0, 90.0, AR_TF_DEG_BINS + 1)
    fig, axs = plt.subplots(1, 2, figsize=(17, 8))
    for ax, (ang, *_, size_c) in zip(axs, AR_ANGLES):
        T_ = tf[ang]
        xmax = 1
        for k, (_, colr, lab) in enumerate(AR_TF_CLASSES):
            h = T_["h"][i, k]
            n = h.sum(1)
            sizes = np.flatnonzero(n >= AR_MIN_BIN)
            if not len(sizes):
                continue
            nn = n[sizes]
            mean = T_["s1"][i, k][sizes] / nn
            sd = np.sqrt(np.maximum(T_["s2"][i, k][sizes] / nn - mean ** 2, 0.0))
            cdf = np.cumsum(h[sizes], 1) / nn[:, None]
            j = np.argmax(cdf >= 0.5, axis=1)
            below = np.where(j > 0, cdf[np.arange(len(j)), j - 1], 0.0)
            med = edges[j] + (0.5 - below) / (cdf[np.arange(len(j)), j] - below) * (edges[1] - edges[0])
            xmax = max(xmax, sizes.max())
            for seg in np.split(np.arange(len(sizes)), np.where(np.diff(sizes) > 1)[0] + 1):
                x = sizes[seg]
                if len(seg) > 1:
                    ax.fill_between(x, (med - 2 * sd)[seg], (med + 2 * sd)[seg], color=colr, alpha=0.12, lw=0)
                    ax.fill_between(x, (med - sd)[seg], (med + sd)[seg], color=colr, alpha=0.32, lw=0)
                else:
                    ax.errorbar(x, med[seg], yerr=2 * sd[seg], fmt="none", ecolor=colr, alpha=0.12, elinewidth=6)
                    ax.errorbar(x, med[seg], yerr=sd[seg], fmt="none", ecolor=colr, alpha=0.32, elinewidth=6)
                ax.plot(x, med[seg], color=colr, lw=1.6, marker="o", ms=2.5)
        ax.set_xlim(0, xmax + 1)
        ax.set_ylim(0, 90)
        ax.set_xlabel(f"cluster length {size_c} [pixels]", fontsize=10)
        ax.set_ylabel(f"emitted |local {ang}| [deg]", fontsize=10)
        ax.grid(alpha=.3)
        ax.set_title(f"{SNAME[S]}: emitted |{ang}| vs {size_c}", fontsize=11)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Line2D([0], [0], color=c, lw=1.6, marker="o", ms=3) for _, c, _ in AR_TF_CLASSES]
    handles += [Patch(color="0.4", alpha=0.45), Patch(color="0.4", alpha=0.15)]
    fig.legend(handles, [lab + ": median" for *_, lab in AR_TF_CLASSES] + ["median ± 1 sd", "median ± 2 sd"],
               loc="lower center", ncol=5, frameon=False, fontsize=9)
    fig.suptitle(f"[{pt_title}]  {SNAME[S]}, TRUTH-FREE: emitted |angle| against the cluster length along it, per "
                 f"class   ({len(files)} inputs; every cluster with the angle present; unlinked class C: all)\nline = "
                 f"median, dark band "
                 f"= median ± 1 sd, light band = median ± 2 sd, per cluster length with ≥ {AR_MIN_BIN} clusters",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.93))
    pdf.savefig(fig, caption=f"{SNAME[S]}, without any truth ({pt_title.replace('TP ', 'particle ')} for the linked clusters): "
                "the emitted |angle| against the cluster's length in pixels along that direction, for the three "
                "kinds of cluster (emulated from the true direction; stand-in network, linked to a particle; "
                "stand-in network, not linked, which has no true angle). Line: median; bands: ±1 and ±2 standard "
                "deviations. Read: whether the emitted angle follows the cluster length the way geometry requires.")
    plt.close(fig)


def _ar_page(pdf, S, ang, d, n_all, files, pt_title):
    """One page: the twelve |eta| panels of surface S, angle `ang`, both classes (the prototype's drawing);
    returns the per-class summary per |eta| bin."""
    s = d["surface"] == S
    fig, axs = plt.subplots(3, 4, figsize=(17, 11.5))
    summ = {cl: {} for cl, *_ in AR_CLASSES}
    for i, ax in enumerate(axs.flat):
        lo, hi = AR_ETA_EDGES[i], AR_ETA_EDGES[i + 1]
        m = s & (d["aeta"] >= lo) & (d["aeta"] < hi)
        ax.set_title(f"|η| {lo:.1f}–{hi:.1f}   N = {m.sum():,}", fontsize=10)
        if m.sum() < AR_MIN_PANEL:
            ax.text(0.5, 0.5, "no sensors in this |η| range" if n_all[S][i] == 0 else f"too few clusters ({m.sum()})",
                    ha="center", transform=ax.transAxes, color="0.5")
            ax.set_xticks([]); ax.set_yticks([])
            continue
        tr, em, cls = d["tr"][m].astype(np.float64), d["em"][m].astype(np.float64), d["cls"][m]
        bins, w = _ar_bins(tr)
        xs = np.array([bins[0][0], bins[-1][1]])
        ax.plot(xs, xs, ls="--", color="0.5", lw=0.9, zorder=0)                  # emitted = true
        for cl, code, colr, lab in AR_CLASSES:
            mc = cls == code
            cv = _ar_curve(tr[mc], em[mc], bins)
            summ[cl][AR_ETA_LABELS[i]] = _ar_summary(cv)
            if not len(cv):
                continue
            pos, mu, sd = cv[:, 0], cv[:, 1], cv[:, 2]
            for seg in np.split(np.arange(len(pos)), np.where(np.diff(pos) > w)[0] + 1):   # never across a gap
                if len(seg) > 1:
                    ax.fill_between(pos[seg], (mu - 2 * sd)[seg], (mu + 2 * sd)[seg], color=colr, alpha=0.12, lw=0)
                    ax.fill_between(pos[seg], (mu - sd)[seg], (mu + sd)[seg], color=colr, alpha=0.32, lw=0)
                else:                                                               # a lone bin: bars
                    ax.errorbar(pos[seg], mu[seg], yerr=2 * sd[seg], fmt="none", ecolor=colr, alpha=0.12, elinewidth=6)
                    ax.errorbar(pos[seg], mu[seg], yerr=sd[seg], fmt="none", ecolor=colr, alpha=0.32, elinewidth=6)
                ax.plot(pos[seg], mu[seg], color=colr, lw=1.6, marker="o", ms=2.5)
        ax.set_ylim(max(ax.get_ylim()[0], -90), min(ax.get_ylim()[1], 90))       # the physical range
        ax.set_xlabel(f"|true local {ang}| [deg]", fontsize=9)
        if i % 4 == 0:
            ax.set_ylabel(f"sign(true) × emitted {ang} [deg]", fontsize=9)
        ax.tick_params(labelsize=8)
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    handles = [Line2D([0], [0], color=c, lw=1.6, marker="o", ms=3) for _, _, c, _ in AR_CLASSES]
    handles += [Patch(color="0.4", alpha=0.45), Patch(color="0.4", alpha=0.15), Line2D([0], [0], ls="--", color="0.5")]
    fig.legend(handles, [AR_WORDS[cl] + (" (reference: the linked particle's direction, which passes more than 1 cm "
                                         "from the cluster or is neutral)" if cl == "C" else "") for cl, *_ in AR_CLASSES]
               + ["±1 standard deviation", "±2 standard deviations", "emitted = true"],
               loc="lower center", ncol=3, frameon=False, fontsize=9)
    fig.suptitle(f"{SNAME[S]}, particle {pt_title.replace('TP ', '')}: emitted against true local angle {AR_GREEK[ang]}, signs "
                 "folded, per bin of the cluster position's |η|\nline = mean, bands = ±1 and ±2 standard deviations; "
                 "both module orientations combined; equal-population bins of the true angle (a lone bin is drawn as bars)",
                 fontsize=11)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    pdf.savefig(fig, caption=f"{SNAME[S]}, local angle {AR_GREEK[ang]}, clusters of particles with {pt_title.replace('TP ', '')}: "
                "the emitted angle against the true one (signs folded), in twelve bins of the cluster position's |η|. "
                "Blue: emulated from the true direction; orange: the stand-in network, linked to a particle. Line: "
                "mean; bands: ±1 and ±2 standard deviations; dashed: emitted = true. Read: where the line leaves the "
                "dashed one the estimate is biased; the band is its spread.")
    plt.close(fig)
    return summ


def study_angle_response(X, K, P, ax_row, out):
    """(G) Angle response: the emitted local angle against the true one, per surface (IL1-IL4, ID1-ID4),
    angle, emulator class and DETECTOR |eta| (of the cluster position: asinh(globalZ / globalR)); the
    physicist's design of 2026-10-14 (prototype doc-archive/sketches/angle_byclass_deteta.py).

    PAGES (the study's own, after the section figure): one per surface x angle, 16 in all, each with 12 panels of |eta|
    (edges AR_ETA_EDGES; a panel without clusters says whether the surface has no sensors there). x =
    |true local angle| [deg], y = sign(true) x emitted local angle [deg] (signs folded), module-frame angles
    atan(localCot*) and atan(tpLocalCot*). Class T (blue: emulated from truth) and linked class C (orange: the
    CNN; x = the linked particle's direction at the module, which passes more than 1 cm from the hit or is
    neutral), each a mean line with +-1 sd (darker) and +-2 sd (lighter) bands; module
    orientations combined; dashed: emitted = true; y within +-90 deg. Bins: AR_NBINS equal-population bins
    of |true| per panel (both classes), shared among the clumps of |true| separated by empty stretches wider
    than max(3 deg, 8 % of the 1-99 % range), so no bin spans an empty stretch; a class needs AR_MIN_BIN
    clusters in a bin; a lone bin is drawn as bars. Then one TRUTH-FREE page per surface (_ar_size_page):
    emitted |alpha| vs sizeX and |beta| vs sizeY for class T, linked class C and unlinked class C (which has
    no true angle), over every cluster with the angle present. The pages come in TWO SETS (the physicist's
    decision of 2026-10-14), TP pT 1-2 GeV and TP pT >= 2 GeV (AR_PT_SETS), each titled with its range;
    unlinked class C has no TP pT and appears whole in both sets' truth-free pages.

    POPULATION. Clusters linked to a TP (tpIdx >= 0) with TP pT >= 1 GeV (the angle table's population,
    angle.error_table pt_min_gev), split at 2 GeV, emitted angle present (the stored has-flag), true angle not
    the -999 fill. The prototype read the P0.3 cache, which holds those clusters, the hard-scatter TPs'
    clusters below 1 GeV and an UNWEIGHTED 1-in-20 sample of all other clusters: a third of its linked
    clusters were below 1 GeV, while the nano's full linked population is ~89 % below 1 GeV (pile-up
    loopers); the 1 GeV cut keeps the prototype's bulk without its sampling artefact. Its orientation
    filter (modules of known orientation) removed no cluster on files 3-10 and is not repeated.

    INPUTS. The study reads its own list, file by file and only its columns (--response-inputs; default
    -i): equal-population bins need every value of a panel, so it keeps those few compact columns of the
    selected clusters, not per-file summaries.

    MONITOR (spix_monitor_summary.json, "G_angle_response"): per pT set x surface x angle x class x |eta| bin,
    the mean slope of emitted vs true (_ar_summary) and the median sd, so emulator versions can be compared."""
    files = out.get("_response_inputs") or out["_inputs"]
    d, tf, n_all, n_ev = _ar_load(files)
    summ = {}
    rows = []
    with OSU.Pages(out, "spix_angle_response") as pdf:
        pdf.table("Angle response, emitted against true local angle, per surface, kind of estimate and |η|: how to read the pages",
                  [], [],
                  notes=[textwrap.fill(p, 150) for p in AR_CONTEXT[:3]]
                  + [textwrap.fill("Population: clusters linked to a particle with pT >= 1 GeV, in two sets of pages: "
                                   + " and ".join(t for _, t, *_ in AR_PT_SETS) + "; emitted angle present, true angle "
                                   "present. Per set: 16 response pages (IL1-IL4, ID1-ID4, both angles), then one "
                                   "truth-free page per surface.", 150),
                     textwrap.fill("|η| = |asinh(z / r)| of the cluster POSITION (not the particle's η). Bins: equal "
                                   "population in the true angle, never across an empty stretch; a lone bin is drawn "
                                   "as bars.", 150),
                     textwrap.fill(AR_CONTEXT[3], 150), f"Inputs ({len(files)} files, {n_ev} events):"]
                  + [f"   {f}" for f in files])
        for key, title, *_ in AR_PT_SETS:
            for S in SURFACES:
                for ang, *_ in AR_ANGLES:
                    sm = _ar_page(pdf, S, ang, d[key][ang], n_all, files, title)
                    summ.setdefault(key, {}).setdefault(SNAME[S], {})[ang] = sm
                    for cl, e in sm.items():
                        for el, v in e.items():
                            rows.append([title, SNAME[S], ang, cl, el, f"{v['n']:,}", v["n_bins"],
                                         OSU.fmt(v["mean_slope"], "{:.3f}"), OSU.fmt(v["median_sd_deg"], "{:.2f}")])
            for S in SURFACES:
                _ar_size_page(pdf, S, tf[key], files, title)
        pdf.table("Angle response per pT set, surface, angle, kind of estimate and |η| bin of the cluster position",
                        ["pT set", "surface", "angle", "class", "|η| bin", "n", "bins", "mean slope", "median sd [deg]"],
                        rows,
                        notes=["mean slope = count-weighted least-squares slope of the bin means of sign(true) x emitted "
                               "against |true| (1 = unbiased, 0 = flat); median sd = median over bins of the emitted sd.",
                               f"Linked clusters, TP pT >= 1 GeV in two sets; {len(files)} inputs, {n_ev} events."])
    res = {"inputs": files, "n_events": n_ev,
           "pt_sets": {k: {"title": t, "pt_min": lo, "pt_max": None if not np.isfinite(hi) else hi}
                       for k, t, lo, hi in AR_PT_SETS},
           "population": "linked clusters, TP pT >= 1 GeV, split into the pt_sets", "eta_edges": AR_ETA_EDGES.tolist(),
           "summary": summ}
    out["angle_response"] = res
    out["_monitor"]["G_angle_response"] = {k: res[k] for k in ("inputs", "n_events", "pt_sets", "population", "eta_edges",
                                                               "summary")}

    def weighted_slope(key, S, ang, cl):
        e = [v for v in summ.get(key, {}).get(SNAME[S], {}).get(ang, {}).get(cl, {}).values() if v["mean_slope"] is not None]
        n = np.array([v["n"] for v in e], float)
        return float(np.sum(n * [v["mean_slope"] for v in e]) / n.sum()) if len(e) else np.nan
    # resolution: core and full RMS of emitted - true against the true angle, clusters of particles with pT >= 2 GeV
    key2 = AR_PT_SETS[-1][0]
    for ax, (ang, *_) in zip(ax_row[:2], AR_ANGLES):
        dd = d[key2][ang]
        edges = np.arange(0.0, 90.1, 7.5)
        mid = 0.5 * (edges[:-1] + edges[1:])
        note = {}
        for cl, code, colr, lab in AR_CLASSES:
            mc = dd["cls"] == code
            diff, tr = (dd["em"][mc] - dd["tr"][mc]).astype(np.float64), dd["tr"][mc]
            which = np.digitize(tr, edges) - 1
            core = np.array([BRG.core_rms(diff[which == i]) if (which == i).sum() >= AR_MIN_PANEL else np.nan
                             for i in range(len(mid))])
            full = np.array([BRG.full_rms(diff[which == i]) if (which == i).sum() >= AR_MIN_PANEL else np.nan
                             for i in range(len(mid))])
            ax.plot(mid, core, marker="o", ms=4, color=colr, label=f"{AR_WORDS[cl]}: core RMS ({mc.sum():,} clusters)")
            ax.plot(mid, full, marker="s", ms=3, ls="--", color=colr, label=f"{AR_WORDS[cl]}: full RMS")
            note[cl] = (BRG.core_rms(diff), BRG.full_rms(diff))
        ax.set_xlabel(f"|true local angle {AR_GREEK[ang]}| [deg]")
        ax.set_ylabel(f"RMS of emitted − true {AR_GREEK[ang]} [deg]  (lower is better)")
        ax.set_ylim(0, None)
        ax.legend()
        res.setdefault("resolution_deg", {})[ang] = {cl: {"core_rms": c, "full_rms": f} for cl, (c, f) in note.items()}
        OSU.say(ax, f"Local angle {AR_GREEK[ang]}: the truth-emulated estimate has a core RMS of {note['T'][0]:.1f}° "
                    f"(full {note['T'][1]:.1f}°); the stand-in network's is {note['C'][0]:.1f}° (full {note['C'][1]:.1f}°)",
                f"Core RMS (solid; RMS about zero of the 3σ-clipped core) and full RMS (dashed) of the emitted local "
                f"angle {AR_GREEK[ang]} minus the true one, signs folded so that the true angle is positive, in 7.5° bins "
                f"of the true angle; all eight surfaces together; clusters linked to a particle with pT ≥ 2 GeV; bins "
                f"with fewer than {AR_MIN_PANEL} clusters are left out. The title's numbers are over all true angles. "
                "Read: how wide the angle error is and how it grows with the true angle; the gap between core and "
                "full RMS is the tail. For the stand-in network the reference is the linked particle's direction, "
                "which passes more than 1 cm from the cluster or belongs to a neutral particle, so part of its width "
                "is the reference's.")
    xp = np.arange(len(SURFACES))
    for ax, (ang, *_) in zip(ax_row[2:4], AR_ANGLES):
        got = {}
        for (key, title, *_), ls in zip(AR_PT_SETS, ("--", "-")):
            for cl, _, colr, lab in AR_CLASSES:
                y = [weighted_slope(key, S, ang, cl) for S in SURFACES]
                got[key, cl] = y
                ax.plot(xp, y, marker="o", ms=4, ls=ls, color=colr,
                        label=f"{AR_WORDS[cl]}, particle pT {'1–2' if key != key2 else '≥ 2'} GeV")
        ax.axhline(1.0, color=OSU.INK2, ls="--", lw=0.9)
        ax.axhline(0.0, color=OSU.INK2, ls=":", lw=0.9)
        surface_axis(ax)
        ax.set_ylabel(f"slope of emitted against true {AR_GREEK[ang]}  (1 = follows the truth, 0 = ignores it)")
        ax.legend()
        nb = sum(SNAME[S].startswith("IL") for S in SURFACES)
        OSU.say(ax, f"Local angle {AR_GREEK[ang]}: the truth-emulated estimate's slope against the truth is "
                    f"{OSU.span(got[key2, 'T'][:nb], '{:.2f}')} on the barrel layers and "
                    f"{OSU.span(got[key2, 'T'][nb:], '{:.2f}')} on the discs; the stand-in network's is "
                    f"{OSU.span(got[key2, 'C'], '{:.2f}')}",
                f"Slope of a straight line through the mean emitted angle against the true angle {AR_GREEK[ang]} (signs "
                "folded; equal-population bins of the true angle; the mean over the bins of the cluster position's |η|, "
                "weighted by clusters), per surface; solid: particles with pT ≥ 2 GeV, dashed: 1–2 GeV. Dashed "
                "horizontal: 1, the estimate follows the truth; dotted: 0, it does not depend on it. Read: the surfaces "
                "where an estimate stops following the true angle. The title's range is for pT ≥ 2 GeV.")


def study_kalman_projection_angles(X, K, P, ax_row, out):
    """The Kalman variant's counterpart of the BR-GBL projection study, from the refit's stored per-crossing table
    (nothing emulated): per surface, the own cluster and the other clusters inside the 4-sigma ellipse of the naive
    projection (the OT track's, no update) and of the informed one (the Kalman state after the clusters accepted on
    the surfaces before); and the cluster's two local angles against the projected track's, as a resolution (core
    and full RMS against the angle) and as distributions for own and other clusters.

    WHAT THE TABLE HOLDS. A module and projections only for crossings where the refit accepted a cluster; the
    OT-only projection only where it lands on that same module. Every panel says which crossings it counts."""
    xi, ci = P["xi"], P["ci"]
    n = len(X["layer"])
    have = SPN.tp_matched(X["trk_tpIdx"][xi]) & SPN.tp_matched(K["tpIdx"][ci])
    own = have & (K["tpIdx"][ci] == X["trk_tpIdx"][xi])
    has = np.bincount(xi[own], minlength=n) > 0
    stored = (X["projOTSigX"] > 0) & (X["projOTLocalX"] > SENTINEL)
    in_ot = P["good"] & (P["nsigx"] ** 2 + P["nsigy"] ** 2 < ELLIPSE_K ** 2)
    in_kal = P["good_rf"] & (P["nsigx_rf"] ** 2 + P["nsigy_rf"] ** 2 < ELLIPSE_K ** 2)
    own_ot, own_kal = (np.bincount(xi[own & m], minlength=n) > 0 for m in (in_ot, in_kal))
    oth_ot, oth_kal = (np.bincount(xi[~own & m], minlength=n).astype(float) for m in (in_ot, in_kal))
    present = [S for S in SURFACES if (has & (X["layer"] == S)).sum() >= R_MIN_N]
    xp = np.arange(len(present))
    per = lambda fn: np.array([fn(X["layer"] == S) for S in present], float)      # noqa: E731
    c_kal = per(lambda m: own_kal[m & has].mean())
    c_ot = per(lambda m: own_ot[m & has & stored].mean() if (m & has & stored).any() else np.nan)
    c_all = per(lambda m: own_ot[m & has].mean())
    f_st = per(lambda m: stored[m & has].mean())
    res = {"ellipse_k": ELLIPSE_K, "surfaces": [SNAME[S] for S in present],
           "own_inside": {"kalman": c_kal.tolist(), "ot_where_on_the_module": c_ot.tolist(), "ot_all": c_all.tolist()},
           "ot_projection_on_the_module": f_st.tolist()}
    ax = ax_row[0]
    ax.plot(xp, c_all, marker="o", ms=4, ls=":", color=OSU.C_OT,
            label="naive: OT track's projection; a crossing where it points to another module counts as a miss")
    ax.plot(xp, c_ot, marker="o", ms=5, ls="--", color=OSU.C_OT, label="naive: OT track's projection, where it points to the same module")
    ax.plot(xp, c_kal, marker="o", ms=5, color=OSU.C_FIT, label="informed: Kalman state after the clusters accepted before")
    surface_axis(ax, present); ax.set_ylabel(f"own cluster inside the {ELLIPSE_K:g}σ ellipse  (higher is better)"); ax.legend()
    OSU.say(ax, f"Own cluster inside the {ELLIPSE_K:g}σ ellipse, per surface: {OSU.span(100 * c_kal, '{:.1f}')} % for the Kalman "
                f"state, {OSU.span(100 * c_ot, '{:.1f}')} % for the OT track where it points to the same module, which it does "
                f"on {OSU.span(100 * f_st, '{:.0f}')} % of crossings",
            f"Naive against informed projection, all surfaces. Fraction of crossings with an own cluster on the module "
            f"whose own cluster lies inside the {ELLIPSE_K:g}σ ellipse of the projection (σ as stored by the refit), per "
            "surface. " + ACCEPTED_ONLY + "The OT track's projection is stored only where it lands on the same module "
            "as the Kalman state's: dashed counts those crossings alone, dotted counts the others as misses. Read: "
            "solid against dashed is the gain of the updates where both projections point to the same module; "
            "dashed against dotted is what the naive projection loses by pointing to another module.")
    o_kal = per(lambda m: oth_kal[m & has].mean())
    o_ot = per(lambda m: oth_ot[m & has & stored].mean() if (m & has & stored).any() else np.nan)
    res["others_inside_mean"] = {"kalman": o_kal.tolist(), "ot_where_on_the_module": o_ot.tolist()}
    ax = ax_row[1]
    ax.plot(xp, o_ot, marker="o", ms=5, ls="--", color=OSU.C_OT, label="naive: OT track's projection, where it points to the same module")
    ax.plot(xp, o_kal, marker="o", ms=5, color=OSU.C_FIT, label="informed: Kalman state after the clusters accepted before")
    ax.set_yscale("log"); surface_axis(ax, present)
    ax.set_ylabel(f"other clusters inside the {ELLIPSE_K:g}σ ellipse, mean per crossing  (lower is better)"); ax.legend()
    OSU.say(ax, f"Other clusters inside the same ellipse, per crossing: {OSU.span(o_kal, '{:.2g}')} for the Kalman state, "
                f"{OSU.span(o_ot, '{:.2g}')} for the OT track",
            f"Mean number of clusters that are not the particle's own inside the {ELLIPSE_K:g}σ ellipse of each projection, "
            "per crossing with an own cluster on the module and per surface; log scale. " + ACCEPTED_ONLY
            + "Read: the number of wrong candidates each projection offers; on the first surface visited no "
            "cluster has been used yet and the Kalman state's σ only adds the scattering term.")

    deg = lambda c: np.degrees(np.arctan(c.astype(np.float64)))      # noqa: E731
    edges = np.array([0, 5, 10, 15, 20, 30, 45, 60, 90.0])
    mid = 0.5 * (edges[:-1] + edges[1:])
    res["angle_resolution_deg"] = {}
    for k, (ang, g, ccol, hcol, pk, pot) in enumerate((("alpha", "α", "clLocalCotAlpha", "clHasAlpha", "projCotAlpha", "projOTCotAlpha"),
                                                    ("beta", "β", "clLocalCotBeta", "clHasBeta", "projCotBeta", "projOTCotBeta"))):
        usable = (K[hcol][ci] > 0) & (K[ccol][ci] > SENTINEL)
        cl = deg(K[ccol][ci])
        note = {}
        ax = ax_row[2 + k]
        for nm, pc, col in (("naive: OT track's projection", pot, OSU.C_OT), ("informed: Kalman state", pk, OSU.C_FIT)):
            m = own & usable & (X[pc][xi] > SENTINEL)
            pr = deg(X[pc][xi][m])
            d = cl[m] - pr
            which = np.digitize(np.abs(pr), edges) - 1
            core = [BRG.core_rms(d[which == i]) if (which == i).sum() >= AR_MIN_PANEL else np.nan for i in range(len(mid))]
            full = [BRG.full_rms(d[which == i]) if (which == i).sum() >= AR_MIN_PANEL else np.nan for i in range(len(mid))]
            ax.plot(mid, core, marker="o", ms=4, color=col, label=f"{nm}: core RMS ({int(m.sum()):,} own clusters)")
            ax.plot(mid, full, marker="s", ms=3, ls="--", color=col, label=f"{nm}: full RMS")
            note[nm.split(":")[0]] = (BRG.core_rms(d), BRG.full_rms(d))
        ax.set_xlabel(f"|projected track angle {g}| [deg]"); ax.set_ylim(0, None)
        ax.set_ylabel(f"RMS of cluster {g} − projected track {g} [deg]  (lower is better)"); ax.legend()
        res["angle_resolution_deg"][ang] = {a: {"core_rms": c, "full_rms": f} for a, (c, f) in note.items()}
        OSU.say(ax, f"Cluster angle {g} against the projected track's, own clusters: core RMS {note['informed'][0]:.1f}° "
                    f"(full {note['informed'][1]:.1f}°) with the Kalman state's projection, {note['naive'][0]:.1f}° "
                    f"(full {note['naive'][1]:.1f}°) with the OT track's",
                f"Core RMS (solid; RMS about zero of the 3σ-clipped core) and full RMS (dashed) of the cluster's emitted "
                f"local angle {g} minus the angle the projected track has at the module, for the particle's own "
                f"clusters with a usable angle, in bins of the projected angle; all surfaces together; bins under "
                f"{AR_MIN_PANEL} clusters left out. Module-frame angles, atan of the stored cotangents. " + ACCEPTED_ONLY
                + "Read: this width is what an angle term in the cluster selection works with; where the two colours "
                "coincide it is set by the cluster's angle error and not by the projection. The cluster angles are "
                "emulated placeholders.")
        ax = ax_row[4 + k]
        m = usable & (X[pk][xi] > SENTINEL) & (X["layer"][xi] == 1)
        d = cl - deg(X[pk][xi])
        lim = 60.0
        width = {}
        for lab, mm, col in (("the particle's own cluster", m & own, OSU.C_FIT), ("other clusters on the module", m & ~own, OSU.C_CORR)):
            if mm.sum() < AR_MIN_PANEL:
                continue
            ax.hist(np.clip(d[mm], -lim, lim), bins=np.linspace(-lim, lim, 81), histtype="step", density=True, color=col, lw=1.6,
                    label=f"{lab} ({int(mm.sum()):,})")
            width[lab] = (BRG.core_rms(d[mm]), BRG.full_rms(d[mm]))
        ax.set_yscale("log")
        ax.set_xlabel(f"cluster {g} − projected track {g} on IL1 [deg]"); ax.set_ylabel("density"); ax.legend()
        res.setdefault("IL1_angle_difference_deg", {})[ang] = {a: {"core_rms": c, "full_rms": f} for a, (c, f) in width.items()}
        if len(width) == 2:
            (co, fo), (cb, fb) = width.values()
            OSU.say(ax, f"IL1, angle {g}: cluster minus projected track has a core RMS of {co:.1f}° (full {fo:.1f}°) for the own "
                        f"cluster and {cb:.1f}° (full {fb:.1f}°) for the other clusters on the module",
                    f"Distribution of the cluster's emitted local angle {g} minus the Kalman-projected track angle, on IL1, "
                    "for the particle's own cluster and for the other clusters on the crossed module that have a usable "
                    "angle; values beyond ±60° in the edge bins; log scale. " + ACCEPTED_ONLY + "Read: how much the "
                    "angle separates the own cluster from the rest, with emulated placeholder angles.")
    out["kalman_projection_angles"] = res


# A study's scope: VARIANT reads one Kalman refit variant's per-crossing table (one page per variant); SHARED
# reads its own inputs; MASK needs a detector mask and reads the table only to replay CMSSW (a variant's page
# where one exists, else the shared page with --emulated-mask).
VARIANT, SHARED, MASK = "variant", "shared", "mask"

SECTIONS = [
    ("0. Common opening: the clusters' angles and the OT track every refit starts from",
     "The resolution of a cluster's two local angles (core and full RMS of emitted minus true, against the true"
     " angle) for the two kinds of estimate in the sample: emulated from the true direction, and the stand-in"
     " network. The angles are PLACEHOLDERS for the SmartPixels sensor: no detector conclusion is drawn from"
     " them. Then the track-parameter resolution of the OT track (and of the Kalman refit where its tables"
     " exist).",
     [("angle response by class", study_angle_response, 4, SHARED),
      ("track-parameter resolution and pulls", study_track_parameters, 3, SHARED)]),

    ("1a. seedlessRefit (OT track + IT clusters), first variant: the Kalman refit",
     "What the OT track alone offers on every surface (its helix and covariance projected with no update),"
     " what it offers after Kalman updates surface by surface, outside-in, and how the Kalman refit then"
     " selects and weighs its clusters.",
     [("naive projection: OT track alone, own vs other clusters", study_ot_projection_targets, 2, SHARED),
      ("informed projection: after Kalman updates", study_ot_refit_projection, 3, MASK),
      ("unbiased containment; own cluster after the outer updates", study_true_containment, 4, VARIANT),
      ("naive vs informed projection; cluster angles",
       study_kalman_projection_angles, 6, VARIANT),
      ("cluster selection per surface", study_hit_selection, 3, VARIANT),
      ("refit covariance check", study_covariance_check, 3, SHARED)]),

    ("1b. seedlessRefit (OT track + IT clusters), production variant: BR-GBL",
     "The chain in its own order, on a point folder of its Python reference (--brgbl-point; evaluation files only):"
     " what the windows offer before and after the step-1 fit, the ranking forests, the broken-line fit, and every"
     " track MVA sent with the track (inputs: BR-GBL chain tracks). Baseline: the same quantity on the OT track."
     " Each panel is also written as its own figure with a caption.",
     [("BR-GBL projections: clusters in the window, cluster angle against track angle", BRG.study_brgbl_projections, 4,
       SHARED),
      ("BR-GBL windows: naive and informed projection", BRG.study_brgbl_windows, 2, SHARED),
      ("BR-GBL ranking forests", BRG.study_brgbl_rankers, 4, SHARED),
      ("BR-GBL fit: residuals, pulls, resolution", BRG.study_brgbl_fit, 4, SHARED),
      ("BR-GBL track MVAs", BRG.study_brgbl_track_mvas, 4, SHARED)]),

    ("2. parallelFit: IT-only seeds and fits matched to OT tracks",
     "The IT-only seeding studies, BARREL-ONLY BY DESIGN (no disc seed is implemented) and unchanged since"
     " seeding development was put on hold: the Hough picture, what each seed type recovers, whether the"
     " pairs can aim at the triplet's failures, and the seed menus.",
     [("hough examples", study_hough_examples, 2, SHARED),
      ("seed-mode confusion", study_seed_mode_confusion, 3, SHARED),
      ("seed composition", study_seed_composition, 3, SHARED),
      ("seed menu per build", study_seed_menu_by_build, 3, SHARED)]),

    ("3. jointFit: IT + OT seeding, then a fit",
     "Seed pairs across the inner and outer tracker (barrel only): what each pair measures and what its"
     " projection costs. Unchanged since seeding development was put on hold.",
     [("combined IT+OT seeding", study_combined_it_ot, 3, SHARED)]),

    ("Appendix A. Kalman variant: sigma cones around the projection",
     "Clusters inside a cone of 1.00 or 1.96 sigma of the OT covariance, before and after the Kalman"
     " updates, per surface. Supporting detail: the production variant uses measured windows instead.",
     [("cone occupancy", study_cone_occupancy, 3, VARIANT),
      ("refit-order cone", study_refit_cone_occupancy, 3, VARIANT)]),

    ("Appendix B. Seeding support",
     "The z0 a single cluster gives from its position and direction (circular on today's emulation, by the"
     " study's own account), and the sizing of a fixed eta-phi grid for a refit-only design.",
     [("z0 resolution (seeding)", study_z0_resolution, 2, SHARED),
      ("sector bin sizing", study_sector_binning, 2, VARIANT)]),

    ("Appendix C. The stand-in's angle estimates against their sigma table",
     "A calibration check of the emulated angles, per surface: the residual width against the sigma the refit"
     " is told, and the crossing angle in the bending plane with its resolution per barrel layer.",
     [("angle-estimate monitor", study_angle_monitor, 3, SHARED),
      ("cluster angles per layer", study_cluster_angles_by_layer, 3, SHARED)]),

    ("Appendix D. Retired: kept until their removal is confirmed",
     "Studies the design no longer needs (OMNIBUS_REVIEW.md, section 3): a containment biased by construction,"
     " a bound from unsmeared true angles, a readout gate on charge, scores of the old seed census, the weights"
     " of the Kalman selection chi2, combinations for 15 detector builds, and gradient-boosted track heads on"
     " Kalman-refit tracks.",
     [("cone containment + size", study_cone_containment, 2, VARIANT),
      ("angle discrimination", study_angle_discrimination, 2, VARIANT),
      ("charge readout gate", study_charge_gate, 2, VARIANT),
      ("MVA score correlation per build", study_mva_score_correlation, 2, SHARED),
      ("chi2 weight scan", study_chi2_weight_scan, 2, VARIANT),
      ("combination sweep (activeSP)", study_combination_sweep, 3, SHARED),
      ("track MVA performance (Kalman-refit tracks)", study_track_mva, 2, SHARED)]),
]

# What a reader sees above a study's figures where the study's name (the key of --only / --skip and of the figure
# files) is a working name.
STUDY_HEADING = {"hough examples": "the Hough picture of one particle", "seed-mode confusion": "overlap of the seed types",
                 "seed composition": "what the pair seeds add to the triplet",
                 "seed menu per build": "seed menus of the 15 detector scenarios",
                 "combined IT+OT seeding": "seed pairs across the inner and outer tracker",
                 "cone occupancy": "clusters inside a box of the OT projection's σ",
                 "refit-order cone": "the same box for the Kalman state: clusters and size",
                 "sector bin sizing": "sizing a fixed η-φ grid",
                 "cone containment + size": "accepted own clusters inside the OT projection's box",
                 "charge readout gate": "the own cluster in its module's charge order",
                 "angle discrimination": "separation by the true angles (an upper bound)",
                 "MVA score correlation per build": "correlation between the old seed census's scores, per detector scenario",
                 "chi2 weight scan": "weights of the Kalman refit's cluster-selection χ²",
                 "combination sweep (activeSP)": "cluster combinations per detector scenario",
                 "angle response by class": "angle resolution and response, by kind of estimate",
                 "naive vs informed projection; cluster angles":
                     "naive against informed projection on every surface; cluster angle against the projected track's",
                 "angle-estimate monitor": "the emulated angles against the σ the refit is told",
                 "unbiased containment; own cluster after the outer updates":
                     "own cluster inside the projection: the OT track alone and after the outer updates"}

# A study that folds another's numbers into its own table runs after it, whatever the page order.
RUN_AFTER = {study_true_containment: (study_cone_containment,),
             study_hit_selection: (study_true_containment, study_chi2_weight_scan),
             study_covariance_check: (study_track_parameters,)}


def _run_order(sections):
    """(section index, index in its group) of every study, in page order except where RUN_AFTER moves one."""
    slots = [(si, ri) for si, (_, _, group) in enumerate(sections) for ri in range(len(group))]
    fn_of = {slot: sections[slot[0]][2][slot[1]][1] for slot in slots}
    done, order = set(), []

    def visit(slot):
        if slot in done:
            return
        done.add(slot)
        for dep in RUN_AFTER.get(fn_of[slot], ()):
            for other in slots:
                if fn_of[other] is dep:
                    visit(other)
        order.append(slot)
    for slot in slots:
        visit(slot)
    return order


def run_page(sections, X, K, P, out):
    """One report: the studies of `sections` on one set of inputs, ONE FIGURE PER PANEL (one question each;
    legends below), returned as a list of records, one per study:
    {"section", "description", "study", "heading", "status", "figures", "pages", "outdir"}; "figures" are the study's panels
    that hold data (a panel of text only is not a figure), each {"fig", "name", "caption"} with the caption the
    study gave the panel (omnibus_support.say) and the input; "pages" its own further figures and
    tables (omnibus_support.Pages). The numbers go into the JSON sidecar in out["_outdir"]. The studies run in
    _run_order. Each study's outcome (ran / skipped, why / FAILED, why), time and memory go into out["_status"];
    a failing study (an exception, or a validation gate's SystemExit) does not stop the others."""
    import traceback
    od = out["_outdir"]
    os.makedirs(od, exist_ok=True)
    page = os.path.relpath(od, out["_status_root"]) if out.get("_status_root") else od
    inputs = ", ".join(os.path.basename(f) for f in out.get("_inputs") or []) or "the BR-GBL point folders"
    records = {}
    for si, row in _run_order(sections):
        name, fn, n, _ = sections[si][2][row]
        panels = [plt.subplots(figsize=(7.4, 5.2)) for _ in range(n)]
        axes = np.array([ax for _, ax in panels])
        print(f"\n{sections[si][0]}\n  study: {name}")
        keys0 = set(out)
        seen = {k: len(v) for k, v in out.get("_pages", {}).items()}
        t0 = time.time()
        try:
            fn(X, K, P, axes, out)
            new = [out[k] for k in set(out) - keys0 if isinstance(out[k], dict)]
            skip = next((d["skipped"] for d in new if "skipped" in d), None)
            status = ("skipped: " + str(skip)) if skip else "ran"
            events = next((d["n_events"] for d in new if isinstance(d.get("n_events"), int)), out.get("n_events"))
        except (Exception, SystemExit) as exc:                 # noqa: BLE001 (reported, run goes on)
            status, events = f"FAILED: {type(exc).__name__}: {exc}", out.get("n_events")
            print(f"  *** study {name} FAILED:\n" + traceback.format_exc())
            for a in axes:
                a.cla()
        rss, foot = OSU.peak_memory_gb()
        out["_status"].append({"page": page, "study": name, "status": status,
                               "seconds": round(time.time() - t0, 1), "max_rss_gb_so_far": round(rss, 2),
                               "max_footprint_gb_so_far": None if foot is None else round(foot, 2)})
        OSU.legends_outside(axes)
        context = (f"Input: {out.get('_label') or inputs}; {events} events ({inputs}). "
                   "SmartPixels angles are placeholders from a stand-in for the sensor: no detector conclusion.")
        slug = re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")
        figures = []
        for fig, ax in panels:
            if not (ax.has_data() or ax.images or ax.collections or ax.patches):
                plt.close(fig)
                continue
            said = getattr(ax, "_omni", None) or {"title": ax.get_title().replace("\n", " "), "caption": ""}
            ax.set_title("")
            if not ax.images:
                OSU.style(ax)
            ax.set_title(OSU.wrap(said["title"], 74), fontsize=10, color=OSU.INK, loc="left")
            ax.set_ylabel(OSU.wrap(ax.get_ylabel().replace("\n", " "), 52), fontsize=8.5)
            fig.tight_layout()
            figures.append({"fig": fig, "name": f"{slug}_{len(figures) + 1}",
                            "caption": (said["caption"] + " " if said["caption"] else "") + context})
        records[(si, row)] = {"section": sections[si][0], "description": sections[si][1], "study": name,
                              "heading": STUDY_HEADING.get(name, name), "status": status,
                              "figures": figures, "outdir": od,
                              "pages": {k: v[seen.get(k, 0):] for k, v in out.get("_pages", {}).items() if len(v) > seen.get(k, 0)}}
    js = os.path.join(od, "spix_combinatorics_omnibus.json")
    with open(js, "w") as fh:
        json.dump(OSU.jsonable({k: v for k, v in out.items() if not k.startswith("_")}), fh, indent=2)
    print(f"\nwrote {js}")
    return [records[k] for k in sorted(records)]


def section_key(title):
    """'1a' of '1a. seedlessRefit ...', 'A' of 'Appendix A. ...'."""
    return title.split(".")[0].replace("Appendix ", "")


def save_report(report):
    """The command line's output: each panel as <outdir>/figures/<study>_<n>.png, each study's own pages as
    <outdir>/pages/<name>_<nn>.png and its tables in <outdir>/pages/<name>_tables.json. Returns the paths."""
    paths = []
    for r in report:
        slug = re.sub(r"[^a-z0-9]+", "_", r["study"].lower()).strip("_")
        os.makedirs(os.path.join(r["outdir"], "figures"), exist_ok=True)
        for f in r["figures"]:
            paths.append(os.path.join(r["outdir"], "figures", f["name"] + ".png"))
            with open(paths[-1], "wb") as fh:
                fh.write(OSU.figure_png(f, True, dpi=140))
        for name, items in r["pages"].items():
            pd_ = os.path.join(r["outdir"], "pages")
            os.makedirs(pd_, exist_ok=True)
            for it in (x for x in items if "png" in x):
                paths.append(os.path.join(pd_, f"{name}_{sum(p.startswith(os.path.join(pd_, name + '_')) for p in paths):02d}.png"))
                with open(paths[-1], "wb") as fh:
                    fh.write(it["png"])
            tables = [x["table"] for x in items if "table" in x]
            if tables:
                paths.append(os.path.join(pd_, f"{name}_{slug}_tables.json"))
                with open(paths[-1], "w") as fh:
                    json.dump(tables, fh, indent=1)
    return paths


def provenance(files, variants, args):
    """(provenance dict for the monitor, {variant name: producer refit config}).

    From every input's ParameterSets: the refit producer behind each variant's
    track table (useAngles, windows, maxKFUpdates, ... and its activeSP mask), the
    rec-hit producer's angle source and emulator tables (emuSigmaSet, ...); the
    inputs (size, mtime); this code's git state; the CMSSW build only via
    --build-hash (the nano does not carry it)."""
    blobs = {f: OSU.pset_blob(f) for f in files}
    refit_config, prod = {}, {}
    for v in variants:
        per = {}
        for f, b in blobs.items():
            lab, params = OSU.producer_params(b, v.track)
            cfgv = OSU.refit_producer_config(params)
            if params:
                cfgv["activeLayers"] = params.get("smartPixelsActiveLayers")
                cfgv["discScope"] = params.get("seedlessRefitDiscScope")
                cfgv["label"] = lab
            per[f] = cfgv
        first = per[files[0]]
        odd = [os.path.basename(f) for f, c in per.items() if c != first]
        if odd:
            print(f"  WARNING: the refit configuration of {v.label} differs between inputs: {odd}")
        refit_config[v.name] = {k: c for k, c in first.items() if k not in ("activeLayers", "discScope", "label")}
        prod[v.name] = {k: (list(c) if isinstance(c, tuple) else c) for k, c in first.items()}
        if first.get("activeLayers") and first["activeLayers"].replace("1", "A").replace("0", "I") != v.mask:
            print(f"  WARNING: {v.label}: producer smartPixelsActiveLayers {first['activeLayers']} != mask {v.mask}")
    lab, rh = OSU.rechit_params(blobs[files[0]])
    keep = ("angleSource", "discScope", "emuSigmaSet", "emuLibrary", "emuBarrelModel", "emuDiscModel",
            "emuBarrelA1", "emuDiscA1", "emuInflation", "emuDiscAlphaOffset", "angleSet", "noiseSet")
    rechit = {k: rh[k] for k in keep if rh and k in rh}
    odd = [os.path.basename(f) for f in files[1:] if (OSU.rechit_params(blobs[f])[1] or {}).get("emuSigmaSet")
           != rechit.get("emuSigmaSet")]
    if odd:
        print(f"  WARNING: the rec-hit producer's emuSigmaSet differs between inputs: {odd}")
    prov = {"created": __import__("datetime").datetime.now().isoformat(timespec="seconds"),
            "inputs": OSU.file_info(files), "n_inputs": len(files),
            "cmssw_build": args.build_hash or "not recorded in the nano (pass --build-hash)",
            "refit_producers": prod, "rechit": dict(rechit, label=lab),
            "ngtagger": OSU.git_state(os.path.abspath(__file__)),
            "variants": [v.label for v in variants], "argv": sys.argv,
            "geometry": ({"path": os.path.abspath(args.geometry), "sha256": OSU.sha256(args.geometry)}
                         if args.geometry and os.path.exists(args.geometry) else None)}
    return prov, refit_config


def main(argv=None):
    """Run the studies in the omnibus's one figure style; return the report (run_page's records, every page of the
    run) for a notebook."""
    with plt.rc_context(OSU.STYLE):
        return _main(argv)


def _main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("-i", "--inputs", nargs="+", default=[],
                    help="nanos; may be omitted to run only the BR-GBL studies that read a point folder (--brgbl-point)")
    ap.add_argument("-o", "--outdir", default="eval_refitq/combinatorics")
    ap.add_argument("--variants", default=None,
                    help="refit variants to study: a comma list of activeSP masks (coexist "
                         "tables L1TSmartPixels{RefitHit,Track}SeedlessRefit<mask>) and/or "
                         "'canonical' (the unsuffixed tables), or 'all'. Default: the input's "
                         "only variant (an error if it carries several). With more than one, "
                         "per-variant studies write one page each into <outdir>/<variant>/ and "
                         "the shared studies (incl. the sweep over the selected set) one page "
                         "into <outdir>")
    ap.add_argument("--brgbl-point", action="append", default=[],
                    help="a point folder of the BR-GBL chain's Python reference (e.g. br_gbl_pre4/matrix/points/"
                         "AAAA_prompt_notruncfloat) for the BR-GBL studies; repeat for more (the first is drawn on "
                         "the page, every one gets its figures)")
    ap.add_argument("--brgbl-chain", default=None,
                    help="the output folder of extract_chain_tracks.py (the Python chain's per-file arrays, each "
                         "checked against its matrix point), for the BR-GBL projection study")
    ap.add_argument("--itot-nev", type=int, default=ITOT_EVENTS,
                    help="events read by the IT + OT seeding study (its own cap, whatever --max-events says)")
    ap.add_argument("--label", default=None,
                    help="a note on the input written on every figure (e.g. the CMSSW build of an older sample)")
    ap.add_argument("--sections", default=None,
                    help="run only these sections: a comma list of their keys (0, 1a, 1b, 2, 3, A, B, C, D)")
    ap.add_argument("--figdir", default=None,
                    help="where the BR-GBL studies write one SVG + PNG per panel, in a folder per point "
                         "(default <outdir>/figures)")
    ap.add_argument("--emulated-mask", default=None,
                    help="detector mask (e.g. AAAA) for the Kalman-updated projection on an input without "
                         "any Kalman refit hit table: the study then runs as a Python emulation, not replayed "
                         "against CMSSW. Ignored where the input carries a refit variant")
    ap.add_argument("--canonical-mask", default=None,
                    help="activeSP mask of the canonical tables (e.g. AAAI); read from the "
                         "input's ParameterSets when omitted, and checked against it when given")
    ap.add_argument("--only", default=None,
                    help="run only studies whose name contains this substring")
    ap.add_argument("--skip", nargs="+", default=[],
                    help="do not run studies whose name contains any of these substrings "
                         "(recorded as skipped in the status). E.g. the barrel seeding studies "
                         "12/13, which read only the cluster table (the same for every variant) "
                         "and peak at ~6.7 GB footprint on 100 events")
    ap.add_argument("--menu-inputs", default=None,
                    help="comma-separated files/globs for the seed menu study's streamed "
                         "census; defaults to -i. The other studies load their "
                         "inputs whole, so the full ttbar set belongs here.")
    ap.add_argument("--menu-nev", type=int, default=100,
                    help="events for the per-build seed menu study (15)")
    ap.add_argument("--menu-chunk", type=int, default=4,
                    help="events per chunk for the seed menu study's cached census; smaller "
                         "is FASTER (measured 27.8 vs 62.9 s/event at 4 vs 16)")
    ap.add_argument("--seed-budget-gb", type=float, default=1.5,
                    help="the seed-mode confusion and seed composition studies: the seeder's candidate-slice memory budget "
                         "(tracklet_topology_cost DEFAULT_PAIR_BUDGET_GB)")
    ap.add_argument("--seed-rss-gb", type=float, default=6.0,
                    help="the seed-mode confusion and seed composition studies: the seeder's RSS ceiling (it raises above it)")
    ap.add_argument("--menu-budget-gb", type=float, default=0.4)
    ap.add_argument("--menu-rss-gb", type=float, default=8.0)
    ap.add_argument("--site", default=None,
                    help="exported site directory, for the MVA score "
                         "correlation study; defaults to <outdir>/site")
    ap.add_argument("--menu-cache",
                    default=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                         "cache"))
    ap.add_argument("--menu-cache-mode", default="auto",
                    choices=["auto", "rebuild", "off", "require"])
    ap.add_argument("--menu-export-tracks", type=int, default=0, nargs="?",
                    const=-1,
                    help="write per-track rows into the census shards for the "
                         "interactive page and the quality MVA; bare flag "
                         "exports every track. This is part of the CACHE KEY, "
                         "so a census built without it cannot be extended with "
                         "it -- set it on the run that is meant to serve both.")
    ap.add_argument("--geometry", default=None,
                    help="module geometry JSON from SmartPixelsModuleGeometryDumper, "
                         "for the OT-only projection study (19)")
    ap.add_argument("--proj-inputs", default=None,
                    help="comma-separated files/globs for the naive projection study, which streams "
                         "its inputs; defaults to -i")
    ap.add_argument("--proj-nev", type=int, default=None,
                    help="event cap for the naive projection and informed projection studies (default: --max-events, else all)")
    ap.add_argument("--max-events", type=int, default=None,
                    help="DEVELOPMENT: read only the first N events of the inputs (in order) in "
                         "every in-memory study; the seed-mode confusion (OT part) and combined IT+OT seeding studies do not run under it")
    ap.add_argument("--refit-calibration", default=None,
                    help="v3 refit calibration JSON (refit_calibration_fit.export_refit_calibration) "
                         "for the informed projection study; default: the producer's covariance model. The v3 model is "
                         "barrel-only: with it the informed projection study visits IL1-IL4 only")
    ap.add_argument("--refit-use-angles", default="alphaBeta", choices=("alphaBeta", "alpha"),
                    help="angles the EMULATED refit variants of the informed projection study update on (the producer's "
                         "setting is alphaBeta). The replay against CMSSW always uses the producer's "
                         "own useAngles, read from the nano's ParameterSets")
    ap.add_argument("--build-hash", default=None,
                    help="CMSSW build (git) the inputs were produced with, for the monitor's "
                         "provenance: the nano does not record it")
    ap.add_argument("--cmssw-src", default=None,
                    help="CMSSW src directory to resolve the nano's data paths (the emulator sigma "
                         "table emuSigmaSet) against; default $CMSSW_BASE/src")
    ap.add_argument("--emu-sigma-table", default=None,
                    help="the emulator sigma-table JSON (angle-estimate monitor), overriding the nano's emuSigmaSet path")
    ap.add_argument("--with-trackmva", action="store_true",
                    help="run the track MVAs on Kalman-refit tracks (per variant: trains HGB heads with event cross-fitting "
                         "unless --trackmva-bundle holds the variant's frozen bundle)")
    ap.add_argument("--trackmva-bundle", default=None,
                    help="directory of frozen trackmva bundles (trackmva_<family>_<mask>) for that study")
    ap.add_argument("--train-only", nargs="*", default=[],
                    help="track MVAs on Kalman-refit tracks: files (substring of the basename) whose events "
                         "only train, never evaluate")
    ap.add_argument("--response-inputs", default=None,
                    help="comma-separated files/globs for the angle-response study (G), which reads "
                         "its own list file by file (only its columns); defaults to -i")
    ap.add_argument("--proj-chunk", type=int, default=10,
                    help="events per chunk for the naive projection study (~0.35 GB RSS at 10)")
    ap.add_argument("--angle-cap-reference", default=ANGLE_CAP_REFERENCE,
                    help="reference JSON for the angle-cap sentinel's WARNING band")
    ap.add_argument("--write-angle-cap-reference", action="store_true",
                    help="measure the angle-cap census on -i, store it as the reference "
                         "of the input's era in --angle-cap-reference, and exit")
    args = ap.parse_args(argv)
    global MAX_EVENTS
    MAX_EVENTS = args.max_events
    if args.proj_nev is None:
        args.proj_nev = args.max_events
    files = OSU.expand_inputs(args.inputs)
    if not files:
        if args.inputs or not args.brgbl_point:
            raise SystemExit("no input file (-i); without nanos only the BR-GBL point studies run (--brgbl-point)")
        sections = [(t, d, [g for g in grp if g[1] in BRG.POINT_STUDIES]) for t, d, grp in SECTIONS]
        return run_page([x for x in sections if x[2]], None, None, None,
                        {"_outdir": args.outdir, "_brgbl_points": args.brgbl_point, "_brgbl_chain": args.brgbl_chain,
                         "_figdir": args.figdir, "_status": [], "_status_root": args.outdir})
    if args.write_angle_cap_reference:
        write_angle_cap_reference(files, args.angle_cap_reference)
        return
    os.makedirs(args.outdir, exist_ok=True)

    variants = select_variants(files, args.variants, args.canonical_mask)
    emulated = None
    if variants:
        print(f"  refit variants: {', '.join(f'{v.label} [{v.hit}]' for v in variants)}")
    else:
        print(f"  no Kalman refit hit table ({CANONICAL_HIT}[SeedlessRefit<mask>]) in the input: the studies "
              "that read it are skipped")
        if args.emulated_mask:
            if not MASK_RE.match(args.emulated_mask):
                raise SystemExit(f"--emulated-mask must be 4 characters of A/I, got {args.emulated_mask!r}")
            emulated = Variant(f"emulated {args.emulated_mask}", args.emulated_mask, None)

    prov, refit_config = provenance(files, variants, args)
    monitor, status = {"provenance": prov}, []
    cmssw_search = [d for d in (args.cmssw_src, os.path.join(os.environ.get("CMSSW_BASE", ""), "src")
                                if os.environ.get("CMSSW_BASE") else None) if d]
    sentinel = angle_cap_sentinel(files, args.outdir, args.angle_cap_reference)
    monitor["angle_cap_sentinel"] = {"era": sentinel["era"], "n_warnings": sentinel["n_warnings"]}
    K, T, n_ev = load_clusters(files)
    base = {"n_events": n_ev, "n_clusters": int(len(K["layer"])),
            "angle_cap_sentinel": sentinel,
            # side-artefact directory for studies that write their own files;
            # stripped before the JSON is dumped
            "_outdir": args.outdir,
            # studies that re-read the file, and the variants the run selected
            "_inputs": files, "_variants": variants,
            "_menu_inputs": args.menu_inputs, "_menu_nev": args.menu_nev, "_menu_chunk": args.menu_chunk,
            "_menu_budget_gb": args.menu_budget_gb,
            "_seed_budget_gb": args.seed_budget_gb, "_seed_rss_gb": args.seed_rss_gb,
            "_menu_rss_gb": args.menu_rss_gb, "_menu_cache": args.menu_cache,
            "_site": args.site, "_brgbl_points": args.brgbl_point, "_figdir": args.figdir,
            "_brgbl_chain": args.brgbl_chain, "_label": args.label, "_itot_nev": args.itot_nev,
            "_menu_cache_mode": args.menu_cache_mode,
            "_menu_export_tracks": args.menu_export_tracks,
            "_geometry": args.geometry, "_proj_nev": args.proj_nev,
            "_proj_chunk": args.proj_chunk,
            "_refit_calibration": args.refit_calibration,
            "_refit_use_angles": args.refit_use_angles, "_refit_config": refit_config,
            "_provenance": prov, "_cmssw_search": cmssw_search, "_emu_sigma_table": args.emu_sigma_table,
            "_with_trackmva": args.with_trackmva, "_trackmva_bundle": args.trackmva_bundle,
            "_train_only": args.train_only,
            "_monitor": monitor, "_status": status, "_status_root": args.outdir,
            "_proj_inputs": OSU.expand_inputs(args.proj_inputs.split(",")) if args.proj_inputs else None,
            "_response_inputs": (OSU.expand_inputs(args.response_inputs.split(","))
                                 if args.response_inputs else None)}

    def skipped_by(name):
        return next((p for p in args.skip if p in name), None)

    def wanted(g):
        return (not args.only or args.only in g[0]) and not skipped_by(g[0])

    keys = args.sections.split(",") if args.sections else None

    def pick(scopes):
        sel = [(t, d, [g for g in grp if g[3] in scopes and wanted(g)]) for t, d, grp in SECTIONS
               if keys is None or section_key(t) in keys]
        return [(t, d, g) for t, d, g in sel if g]
    if not pick((VARIANT, SHARED, MASK)):
        raise SystemExit(f"--only {args.only!r} / --skip {args.skip} / --sections {args.sections} left no study")
    if not variants:
        no_table = f"needs the Kalman refit hit table ({CANONICAL_HIT}), which this input does not carry"
        status.extend({"page": ".", "study": g[0], "status": f"skipped: {no_table}", "seconds": 0.0,
                       "max_rss_gb_so_far": None, "max_footprint_gb_so_far": None}
                      for t, _, grp in SECTIONS for g in grp
                      if g[3] == VARIANT and wanted(g) and (keys is None or section_key(t) in keys))
    status.extend({"page": ".", "study": g[0], "status": f"skipped: --skip {skipped_by(g[0])!r}",
                   "seconds": 0.0, "max_rss_gb_so_far": None, "max_footprint_gb_so_far": None}
                  for _, _, grp in SECTIONS for g in grp
                  if skipped_by(g[0]) and (not args.only or args.only in g[0]))
    # PAGES. One variant: a single page with every study, as before. Several: the
    # shared studies once on <outdir>'s page, the variant studies on one page per
    # variant in <outdir>/<variant>/ -- one grid per build stays readable.
    if not variants:
        pages = [(args.outdir, None, pick((SHARED, MASK)))]
    elif len(variants) == 1:
        pages = [(args.outdir, variants[0], pick((VARIANT, SHARED, MASK)))]
    else:
        pages = ([(args.outdir, None, pick((SHARED,)))]
                 + [(os.path.join(args.outdir, v.name), v, pick((VARIANT, MASK))) for v in variants])
    report = []
    for od, v, sections in pages:
        if not sections:
            continue
        out = dict(base, _outdir=od)
        if v is None:
            X = P = None
            out["variants"] = [v_.label for v_ in variants]
            if emulated:
                out["_variant"] = emulated
        else:
            print(f"\n######## refit variant {v.label}")
            X = load_crossings(files, v, T)
            P = prepare(X, K)
            out.update({"config": v.mask, "n_crossings": int(len(X["layer"])), "_variant": v,
                        "variant": {"name": v.name, "mask": v.mask, "hit_table": v.hit,
                                    "track_table": v.track}})
        report += run_page(sections, X, K, P, out)
        del X, P
    monitor["status"] = status
    mp = os.path.join(args.outdir, "spix_monitor_summary.json")
    with open(mp, "w") as fh:
        json.dump(OSU.jsonable(monitor), fh, indent=1)
    print(f"\nwrote {mp}\n\nSTUDY STATUS")
    for e in status:
        rss, foot = e["max_rss_gb_so_far"], e["max_footprint_gb_so_far"]
        print(f"  {e['page']:>10s}  {e['study']:42s} {e['seconds']:7.1f}s  "
              + ("" if rss is None else f"rss<={rss:5.2f}GB  ")
              + ("" if foot is None else f"footprint<={foot:5.2f}GB  ") + e["status"][:140])
    failed = [e for e in status if e["status"].startswith("FAILED")]
    if failed:
        print(f"{len(failed)} study(ies) FAILED (see above)")
    return report


if __name__ == "__main__":
    for path in save_report(main()):
        print("wrote", path)
