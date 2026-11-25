"""Data of the track-parameter regression (SHARED_NETWORK.md, "Regressing the five track parameters"): the BR-GBL chain's
per-track arrays (reg_brgbl_features.py), the network input blocks, the targets, the roles and the evaluation.

Bases:
  brgbl    the fixed-coefficient broken-line fit of the BR-GBL chain, top choice (the physicist's priority)
  kalman   the seedlessRefit Kalman refit as stored (the shared network's own base)
Targets (both bases): t = true - fit per parameter, the BR-GBL study's order and units: d0, z0 [um], 1/R [1e-5 / cm],
phi0 [mrad, wrapped], tanL [1e-3]; matched tracks only (truth[:, 0] > 0). The corrected estimate is fit + network output.
Per window w (|fit d0| <= 0.02 cm prompt, > 0.02 cm displaced: the shared network's window, on the base's own d0) the
target is capped at the 99.5 % point of |t| (the shared network's winsorisation); the network output g is the correction
in units of a power-of-two scale S[w] (2^round(log2 core), core = half the 16-84 % interval of t on the training tracks
of w). Amendments of 2026-11-24 21:35 (before any test result; REG_PLAN.md): (1) no d0 value in any regression input;
(2) the loss is Huber of (S[w] g - t) / sigma_track, sigma_track the fit's own per-track sigma (a loss weight only).
Truth: only in the targets, the matched flag (which tracks enter the loss) and the evaluation; every input name passes
snet.truth_screen and trackmva.refuse_truth_inputs.
"""
from __future__ import annotations

import os

import numpy as np

import encoders as EN

OUTR = "/Volumes/WDMac/smartpixels_scratch/track_mva_param_regression"
BRGBL_FILES = [("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)] + [("htt", f) for f in (1, 2, 3, 4, 5)]
ROLE = {("ttbar", 1): "train", ("ttbar", 2): "train", ("ttbar", 3): "train", ("ttbar", 5): "train", ("ttbar", 7): "train",
        ("ttbar", 8): "val", ("ttbar", 9): "test", ("ttbar", 10): "test",
        ("htt", 1): "train", ("htt", 2): "train", ("htt", 3): "train", ("htt", 4): "val", ("htt", 5): "test"}
PARAMS = ("d0", "z0", "rinv", "phi", "tanl")
TR_COL = (2, 3, 4, 5, 6)                       # truth columns of the BR-GBL tables: tp_d0, tp_z0, tp_rInv, tp_phi0, tp_tanL
UNIT = np.array([1e4, 1e4, 1e5, 1e3, 1e3])     # cm -> um, 1/cm -> 1e-5/cm, rad -> mrad, 1 -> 1e-3
UNIT_NAME = ("um", "um", "1e-5/cm", "mrad", "1e-3")
SURF = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
DISC_Z = (25.65, 32.65, 41.57, 52.97)          # fu3.DISC_Z: nominal |z| of the discs, cm
D0_SPLIT = 0.02
WINSOR = 99.5
SENT = -1.0e9
FORBIDDEN = {"ttbar": (4, 6), "htt": (7, 8)}

# OT inputs from the BR-GBL tables (drb.OT_FEAT); phi0 and z0 left out (no position input, as in the common list)
OT_KEEP = ["ot_rInv", "ot_tanL", "ot_d0", "ot_cov_rInv", "ot_cov_phi", "ot_cov_tanL", "ot_cov_z0", "ot_cov_d0",
           "ot_chi2XYRed", "ot_chi2ZRed", "ot_chi2BendRed", "ot_nStubs", "ot_trkMVA1"] + [f"ot_hitPattern_bit{b}" for b in range(7)]
OT_FEAT = ['ot_rInv', 'ot_phi', 'ot_tanL', 'ot_z0', 'ot_d0', 'ot_cov_rInv', 'ot_cov_phi', 'ot_cov_tanL', 'ot_cov_z0',
           'ot_cov_d0', 'ot_chi2XYRed', 'ot_chi2ZRed', 'ot_chi2BendRed', 'ot_nStubs', 'ot_trkMVA1'] + [f"ot_hitPattern_bit{b}" for b in range(7)]

# encoder kinds of this study's inputs (EN.kind_of for the rest)
KIND = {"ot_rInv": "lin", "ot_tanL": "lin", "ot_d0": "slog1p", "ot_cov_rInv": "log", "ot_cov_phi": "log", "ot_cov_tanL": "log",
        "ot_cov_z0": "log", "ot_cov_d0": "log", "ot_chi2XYRed": "log1p", "ot_chi2ZRed": "log1p", "ot_chi2BendRed": "log1p",
        "ot_nStubs": "lin", "ot_trkMVA1": "log1m", "bg_chi2": "log1p", "kf_d0": "slog1p", "kf_var_d0": "log"}


def kind_of(name):
    n = str(name)
    if n in KIND:
        return KIND[n]
    if n.startswith("bg_d") and n[4:] in ("d0", "z0", "rinv", "phi", "tanl"):
        return "slog1p"
    if n.startswith("bg_") and n.endswith(("_postu", "_postv", "_dct", "_dph")):
        return "slog1p"
    if n.startswith("bg_"):
        return "lin"
    return _KIND0(n)


def validity_of(names):
    names = [str(x) for x in names]
    out = {}
    for j, n in enumerate(names):
        if n.startswith("bg_") and n.endswith(("_postu", "_postv", "_dct", "_dph", "_dpos")):
            out[j] = names.index(n.rsplit("_", 1)[0] + "_used")
    out.update(_VALID0(names))
    return out


_KIND0, _VALID0 = EN.kind_of, EN.validity_of
EN.kind_of, EN.validity_of = kind_of, validity_of          # this process only: the encoders read these two


# ------------------------------------------------------------------------------------------------ BR-GBL arrays
CHAIN_DIR = os.environ.get("REG_CHAIN_DIR")    # another chain's per-file arrays (brgbl_chain.py); default: the top choice


def load_brgbl(keys=None):
    parts = []
    src = CHAIN_DIR or os.path.join(OUTR, "brgbl")
    for s, f in BRGBL_FILES:
        assert f not in FORBIDDEN[s]
        d = np.load(os.path.join(src, f"{s}_f{f:02d}.npz"))
        ks = [k for k in keys if not k.startswith("_")] if keys else [k for k in d.files if k != "rmed"]
        parts.append({k: d[k] for k in ks})
        parts[-1]["_role"] = np.full(len(d["ids"]), ROLE[(s, f)])
    out = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    out["rmed"] = (np.load(os.path.join(src, "model_constants.npz"))["rmed"] if CHAIN_DIR
                   else np.load(os.path.join(OUTR, "brgbl", "ttbar_f01.npz"))["rmed"])
    return out


def brgbl_block(B, angles=True, d0value=False):
    """The BR-GBL fit's per-track quantities as network inputs (no truth): fit - OT (5), the fit chi2, per surface the
    used bit, post-fit residuals u / v, the cluster's position inside its group (barrel: radius minus its ladder group's
    median radius; disc: |z| minus the disc's nominal |z|), the ranker's top and second scores, optionally the angle
    differences of the chosen cluster (dct, dph; placeholder angles), and the four ladder bits."""
    n = len(B["fit"])
    cols, names = [], []
    d = B["fit"] - B["ot"]
    d[:, 3] = (d[:, 3] + np.pi) % (2 * np.pi) - np.pi
    for j, p in enumerate(PARAMS):
        if p == "d0" and not d0value:           # amendment 1: no d0 value in any regression input
            continue
        cols.append(d[:, j]), names.append(f"bg_d{p}")
    cols.append(np.where(np.isfinite(B["chi2"]), B["chi2"], 0.0)), names.append("bg_chi2")
    used = np.isfinite(B["U"])
    code = B["code"].astype(int)
    rmed = B["rmed"]
    for s, sn in enumerate(SURF):
        u = used[:, s]
        cols.append(u.astype(np.float64)), names.append(f"bg_{sn}_used")
        for c, cn in ((0, "postu"), (1, "postv")):
            cols.append(np.where(u, B["post"][:, s, c], SENT)), names.append(f"bg_{sn}_{cn}")
        if s < 4:
            dpos = B["R"][:, s] - np.where((code >> s) & 1, rmed[s, 1], rmed[s, 0])
        else:
            dpos = np.abs(B["Z"][:, s]) - DISC_Z[s - 4]
        cols.append(np.where(u, dpos, SENT)), names.append(f"bg_{sn}_dpos")
        cols.append(np.nan_to_num(B["s1"][:, s], nan=0.0)), names.append(f"bg_{sn}_s1")
        cols.append(np.nan_to_num(B["s2"][:, s], nan=0.0)), names.append(f"bg_{sn}_s2")
        if angles:
            for c, cn in ((0, "dct"), (1, "dph")):
                cols.append(np.where(u, B["ang"][:, s, c], SENT)), names.append(f"bg_{sn}_{cn}")
    for s in range(4):
        cols.append(((code >> s) & 1).astype(np.float64)), names.append(f"bg_ladder{s + 1}")
    X = np.column_stack(cols)
    X = np.where(np.isfinite(X), X, SENT)
    assert X.shape == (n, len(names))
    return X, names


def ot_block(B, d0value=False):
    keep = [k for k in OT_KEEP if d0value or k != "ot_d0"]       # amendment 1: no d0 value in any regression input
    X = B["ot_feat"][:, [OT_FEAT.index(k) for k in keep]].astype(np.float64)
    return X, keep


def sigma_brgbl(B):
    """Per track: the fit's own sigma (the model covariance of the estimate made with the table's coefficients; for a
    track without any cluster, where the estimate is the OT track, the OT track's own variances), the study's units.
    Amendment 2: a weight of the loss only, never an input or an output scale."""
    s = B["sig_fix"].copy()
    ot = B["ot_feat"][:, [OT_FEAT.index(k) for k in ("ot_cov_d0", "ot_cov_z0", "ot_cov_rInv", "ot_cov_phi", "ot_cov_tanL")]]
    bad = ~np.isfinite(s).all(1)
    s[bad] = np.sqrt(np.clip(ot[bad].astype(np.float64), 0, None))
    return floor_sigma(s * UNIT)


def sigma_kalman(X81, names):
    """Per track: the refit's own final variances (in the common list), the study's units."""
    cols = [names.index(f"final_var_{p}") for p in ("d0", "z0", "rInv", "phi", "tanL")]
    return floor_sigma(np.sqrt(np.clip(X81[:, cols].astype(np.float64), 0, None)) * UNIT)


def floor_sigma(s):
    """No sigma below a tenth of the parameter's median sigma (a few tracks have a near-zero model variance)."""
    med = np.nanmedian(s, axis=0)
    return np.maximum(np.nan_to_num(s, nan=np.inf), 0.1 * med)


def screen(names):
    """Truth guard on the input names (the study's screen); the titles of the source nano columns are checked by
    reg_guard.py (TRUTH-ONLY marks, trackmva.refuse_truth_inputs)."""
    import snet
    snet.truth_screen(names)


# ------------------------------------------------------------------------------------------------ targets
def wrap(x):
    return (x + np.pi) % (2 * np.pi) - np.pi


def targets(fit, truth):
    """true - fit in the study's units, NaN for unmatched tracks."""
    t = (truth[:, list(TR_COL)] - fit) * UNIT
    t[:, 3] = wrap((truth[:, 5] - fit[:, 3])) * UNIT[3]
    t[~(truth[:, 0] > 0)] = np.nan
    return t


def core(x):
    q = np.quantile(x, [0.16, 0.84])
    return float(q[1] - q[0]) / 2


def target_norm(t, win, train):
    """Per window and parameter: power-of-two scale and the 99.5 % cap, from the training tracks."""
    S, CAP = np.zeros((2, 5)), np.zeros((2, 5))
    for w in range(2):
        k = train & (win == w) & np.isfinite(t[:, 0])
        for j in range(5):
            S[w, j] = 2.0 ** np.round(np.log2(core(t[k, j])))
            CAP[w, j] = np.nanpercentile(np.abs(t[k, j]), WINSOR)
    return S, CAP


def normalized(t, win, S, CAP, sig):
    """Amendment 2: the loss compares, per track and parameter, (S[w] g - t) / sigma_track, with g the network output
    (the correction in units of the window's power-of-two scale S[w]). Returns t / sigma (capped t), S[w] / sigma, matched."""
    tc = np.clip(t, -CAP[win], CAP[win])
    m = np.isfinite(tc[:, 0]) & np.isfinite(sig).all(1)
    tn = np.where(m[:, None], tc / sig, 0.0).astype(np.float32)
    rr = np.where(m[:, None], S[win] / sig, 1.0).astype(np.float32)
    return tn, rr, m
