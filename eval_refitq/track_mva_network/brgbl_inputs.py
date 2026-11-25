"""The common input list_BRGBL, the targets and the start-radius arrays of tracks_BRGBL (BRGBL_MVA_PLAN.md, sections
2-3), from the chain arrays of brgbl_chain.py.

  python -B brgbl_inputs.py [--detector AAAA] [--quant none] [--ranker rkmx_out_d3_n50c]
  -> OUTB/cache/inputs_BRGBL_<detector>_<quant>_<ranker>.npz (+ .json)

The input names are the shared network's (so the encoders and the tree and network code read them unchanged); their
content is the BR-GBL track's, as declared in the plan. Every array of the file is for tracks_BRGBL. Truth enters only
the targets (y_clean, R, t, x_r_prod) and the evaluation (truth); the input names pass snet.truth_screen. Check: the OT
block equals the shared network's cache (seedlessRefit tracks share the OT track) on the tracks of its 11 files.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

import reg_data as RD
import snet

OUTB = "/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl"
FILES = RD.BRGBL_FILES
ROLE = RD.ROLE
SURFS = ("IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4")
SLOTS_PER_SURF = np.array([8, 4, 8, 4, 8, 4, 8, 4])
BEND = 0.0114257                                  # |1/R| x pT [GeV / cm]
UNIT_J = np.array([1e4, 1e4, 1e5, 1e6, 1e6])      # joint_heads.UNIT, its order d0, z0, tanL, 1/R, phi
SENT = -1.0e9
R_FLOOR = 0.01
FIXED_THRESHOLDS = (R_FLOOR, 0.03, 0.1, 0.3, 1.0)
OT = RD.OT_FEAT


def chain_dir(det, quant, ranker):
    return os.path.join(OUTB, "chain", f"{det}_{quant}_{ranker}")


def cache_path(det, quant, ranker, variant="alpha_beta"):
    return os.path.join(OUTB, "cache", f"inputs_BRGBL_{det}_{quant}_{ranker}.npz")


KEYS = ("ids", "sample", "run", "lumi", "event", "ot_feat", "ot", "truth", "fit", "U", "post", "ang", "cxx_tab", "nwin",
        "cross", "pattern", "var_tab", "sig_fix", "own", "has_own", "radii", "kept_comb")


def load_chain(det, quant, ranker):
    parts = []
    for s, f in FILES:
        assert f not in RD.FORBIDDEN[s]
        z = np.load(os.path.join(chain_dir(det, quant, ranker), f"{s}_f{f:02d}.npz"))
        d = {k: z[k] for k in KEYS}
        d["_role"] = np.full(len(d["ids"]), ROLE[(s, f)])
        parts.append(d)
    out = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    C = np.load(os.path.join(chain_dir(det, quant, ranker), "model_constants.npz"))
    return out, C["sig_noise"]


def features(B, sig_noise, variant):
    from ngtagger.train.trkquality import nlaymiss_interior
    ang = {"none": (), "alpha": ("alpha",), "beta": ("beta",), "alpha_beta": ("alpha", "beta")}[variant]
    of = lambda k: B["ot_feat"][:, OT.index(k)].astype(np.float64)                      # noqa: E731
    n = len(B["fit"])
    cols, names = [], []

    def add(nm, v, angle=None):
        if angle is None or angle in ang:
            v = np.asarray(v, np.float64)
            cols.append(np.where(np.isfinite(v), v, SENT).astype(np.float32)), names.append(nm)

    ot_pt, fit = B["ids"][:, 3].astype(np.float64), B["fit"]
    inv = lambda pt: 1.0 / np.maximum(pt, 1e-3)                                          # noqa: E731
    hp = sum(of(f"ot_hitPattern_bit{b}").astype(np.int64) << b for b in range(7))
    # OT track (13): trackmva.features' definitions
    for nm, v in (("inv_pt", inv(ot_pt)), ("tanL", of("ot_tanL")), ("abs_eta", np.abs(B["ids"][:, 4])), ("nStubs", of("ot_nStubs")),
                  ("nmiss_interior", nlaymiss_interior(hp).astype(np.float64)), ("chi2XYRed", of("ot_chi2XYRed")),
                  ("chi2ZRed", of("ot_chi2ZRed")), ("chi2BendRed", of("ot_chi2BendRed")), ("trkMVA1", of("ot_trkMVA1")),
                  ("sig_kf_rinv", np.sqrt(np.abs(of("ot_cov_rInv")))), ("sig_kf_phi", np.sqrt(np.abs(of("ot_cov_phi")))),
                  ("sig_kf_tanl", np.sqrt(np.abs(of("ot_cov_tanL")))), ("sig_kf_z0", np.sqrt(np.abs(of("ot_cov_z0"))))):
        add(nm, v)
    # the BR-GBL fit (5)
    fit_pt = BEND / np.maximum(np.abs(fit[:, 2]), 1e-12)
    add("r_inv_pt", inv(fit_pt))
    add("r_tanL", fit[:, 4])
    add("dz0_refit", np.abs(fit[:, 1] - B["ot"][:, 1]))
    add("dtanl_refit", np.abs(fit[:, 4] - B["ot"][:, 4]))
    add("dinvpt_refit", inv(fit_pt) - inv(ot_pt))
    # per-surface pulls: post-fit residuals (u, v) and angle differences to the fitted track (dcot, dphi), over the
    # model's fitted measurement sigma (per surface and |eta| bin of 0.4)
    used = np.isfinite(B["U"])
    b = np.minimum((np.abs(B["ids"][:, 4]) / 0.4).astype(int), 6)
    sg = sig_noise[:, b, :].transpose(1, 0, 2)                                          # (n, 8, 4): u, v, dcot, dphi
    pu, pv = B["post"][:, :, 0] / sg[:, :, 0], B["post"][:, :, 1] / sg[:, :, 1]
    pb, pa = B["ang"][:, :, 0] / sg[:, :, 2], B["ang"][:, :, 1] / sg[:, :, 3]           # beta-like dcot, alpha-like dphi
    sq = lambda p: np.where(used, np.sign(p) * p * p, SENT)                              # noqa: E731
    tot = lambda p: np.where(used, p * p, 0.0).sum(1)                                     # noqa: E731
    lnv = np.where(used[:, :, None], np.log(np.maximum(B["cxx_tab"], 1e-30) / np.maximum(sg[:, :, :2] ** 2, 1e-30)), 0.0).sum((1, 2))
    trunc = ((B["nwin"] > SLOTS_PER_SURF[None]) & B["cross"]).any(1)
    add("spixRefitPerformed", (B["pattern"] > 0).astype(float))
    add("spixAnyWindowTruncated", trunc.astype(float))
    add("spixNCrossings", B["cross"].sum(1).astype(float))
    add("spixNAcceptedHits", used.sum(1).astype(float))
    add("spixMaxWindowMult", np.where(B["cross"], B["nwin"], 0).max(1).astype(float))
    add("spixChi2IncXTot", tot(pu))
    add("spixChi2IncYTot", tot(pv))
    add("spixChi2IncAlphaTot", tot(pa), "alpha")
    add("spixChi2IncBetaTot", tot(pb), "beta")
    add("lnSvSigma2Sum", lnv)
    for k, s in enumerate(SURFS):
        add(f"{s}_crossed", B["cross"][:, k].astype(float))
        add(f"{s}_attached", used[:, k].astype(float))
        add(f"{s}_schi2X", sq(pu)[:, k])
        add(f"{s}_schi2Y", sq(pv)[:, k])
        add(f"{s}_schi2Alpha", sq(pa)[:, k], "alpha")
        add(f"{s}_schi2Beta", sq(pb)[:, k], "beta")
    # the coefficient set's covariance diagonal (1/R, phi, tanL, z0, d0); for a track without any cluster the OT
    # track's own variances (its estimate is the OT track)
    vt = B["var_tab"].copy()
    none = ~np.isfinite(vt).all(1)
    vt[none] = np.column_stack([of("ot_cov_d0"), of("ot_cov_z0"), of("ot_cov_rInv"), of("ot_cov_phi"), of("ot_cov_tanL")])[none]
    for v, j in (("rInv", 2), ("phi", 3), ("tanL", 4), ("z0", 1), ("d0", 0)):
        add(f"final_var_{v}", vt[:, j])
    X = np.column_stack(cols)
    del cols
    return X, names, vt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    a = ap.parse_args()
    B, sig_noise = load_chain(a.detector, a.quant, a.ranker)
    n = len(B["fit"])
    out, info = {}, {"tracks": "BRGBL", "chain": f"{a.ranker}, broken-line step 1, slots 8/4/8/4, threshold 0.1, inner 3 x 3, price 100",
                     "n_tracks": int(n)}
    for v in ("none", "alpha", "beta", "alpha_beta"):
        X, names, vt = features(B, sig_noise, v)
        snet.truth_screen(names)
        out[f"X_{v}"], out[f"names_{v}"] = X, np.array(names)
    info["n_inputs"] = {v: int(out[f"X_{v}"].shape[1]) for v in ("none", "alpha", "beta", "alpha_beta")}
    truth, fit = B["truth"], B["fit"]
    matched = truth[:, 0] > 0
    # targets
    used = np.isfinite(B["U"])
    clean = (truth[:, 1] > 0) & ~(used & ~B["own"]).any(1)
    Rj = np.column_stack([fit[:, 0] - truth[:, 2], fit[:, 1] - truth[:, 3], fit[:, 4] - truth[:, 6], fit[:, 2] - truth[:, 4],
                          RD.wrap(fit[:, 3] - truth[:, 5])]) * UNIT_J
    Rj[~matched] = np.nan
    t = RD.targets(fit, truth)                                                         # true - fit, BR-GBL units
    sig = RD.sigma_brgbl(B)
    d = fit - B["ot"]
    d[:, 3] = RD.wrap(d[:, 3])
    shifts = np.column_stack([d[:, 1], d[:, 3], d[:, 4], d[:, 2]])                     # z0, phi0, tanL, 1/R (no d0)
    r_prod = np.where(matched, truth[:, 9], np.nan)
    radii = B["radii"]
    x_R = np.column_stack([np.tile(FIXED_THRESHOLDS, (n, 1)), radii])
    absd0 = np.abs(fit[:, 0])
    out.update(y_clean=clean.astype(np.float32), R=Rj, t=t, sig=sig, shifts=shifts, shift_names=np.array(["shift_z0", "shift_phi", "shift_tanl", "shift_rinv"]),
               x_r_prod=r_prod, x_t=np.log(np.maximum(r_prod, R_FLOOR)), x_R=x_R, x_radii=radii,
               x_r1=np.where(np.isfinite(radii[:, 0]), radii[:, 0], np.nan), x_absd0=absd0,
               x_sig=absd0 / np.sqrt(np.maximum(vt[:, 0], 1e-30)), x_var_d0=vt[:, 0],
               win=(absd0 > 0.02).astype(np.int8), matched=matched, role=B["_role"].astype("U5"),
               ev=((B["sample"].astype(np.int64) * 100 + B["ids"][:, 0].astype(np.int64)) * 10 ** 6 + B["ids"][:, 1].astype(np.int64)),
               ids=B["ids"], sample=B["sample"], run=B["run"], lumi=B["lumi"], event=B["event"], truth=truth, fit=fit,
               ot=B["ot"], own_used=(used & B["own"]), used=used, has_own=B["has_own"], kept_comb=B["kept_comb"])
    # check: the OT block equals the shared network's cache on its tracks (the same OT tracks, joined by event identity)
    rows = np.load(os.path.join(RD.OUTR, "join_AAAA.npz"))["brgbl_row"]
    Cz = np.load(snet.cache_path("AAAA"))
    nm_c = list(Cz["names_alpha_beta"])
    Xc = Cz["X_alpha_beta"]
    X = out["X_alpha_beta"]
    nm = list(out["names_alpha_beta"])
    diffs = {}
    for k in nm[:13]:
        a_, b_ = X[rows, nm.index(k)].astype(np.float64), Xc[:, nm_c.index(k)].astype(np.float64)
        diffs[k] = float(np.max(np.abs(a_ - b_) / np.maximum(np.abs(b_), 1e-12)))
    info["OT block vs the shared network's cache: largest relative difference"] = diffs
    assert max(diffs.values()) < 1e-5, diffs
    info.update(clean_share_train=float(clean[B["_role"] == "train"].mean()), matched_share=float(matched.mean()),
                roles={r: int((B["_role"] == r).sum()) for r in ("train", "val", "test")},
                displaced_window_share=float((absd0 > 0.02).mean()))
    os.makedirs(os.path.join(OUTB, "cache"), exist_ok=True)
    p = cache_path(a.detector, a.quant, a.ranker)
    np.savez_compressed(p + ".tmp.npz", **out)
    os.replace(p + ".tmp.npz", p)
    json.dump(info, open(p.replace(".npz", ".json"), "w"), indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
