"""Fit review, step 4 (diagnostic only; TRUTH for diagnosis): where the matched tracks' own SmartPixels clusters really
are, from the nano (test files TTbar 9, 10, H->tautau 5).
  (a) per (matched L1 track, barrel layer): the helix z at the nominal radius (OT and true helix) and whether an own cluster
      exists on the layer; the own clusters' r and z;
  (b) per (matched track, disc): the helix radius at the nominal disc z, own cluster present, its z and r;
  (c) every pair of own clusters on one surface: same module or not, the separations, sizes.
  python -B r04_geometry.py
Writes /Volumes/WDMac/smartpixels_scratch/fit_review/r04_geometry.npz (small).
"""
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import awkward as ak  # noqa: E402
import numpy as np  # noqa: E402
import uproot  # noqa: E402

import drb  # noqa: E402,F401
from drb import FC  # noqa: E402
import window_occupancy as WO  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
FILES = [("ttbar", 9), ("ttbar", 10), ("htt", 5)]
CL = ["globalR", "globalPhi", "globalZ", "surface", "tpIdx", "detId", "sizeX", "sizeY", "size", "localX", "localY",
      "ring", "sigX", "sigY", "charge", "tpChargeFrac"]
TR = ["pt", "phi", "z0", "d0", "rInv", "tanL", "tpIdx", "tp_z0", "tp_tanL", "tp_d0", "tp_phi0", "tp_pt", "tp_charge"]
BEND = 0.0114257


def main():
    rows_b, rows_d, rows_p, rows_c = [], [], [], []
    for fi, (sample, f) in enumerate(FILES):
        t = uproot.open(FC.nano_path(sample, "AAAA", f))["Events"]
        br = ["L1TSmartPixelsCluster_" + c for c in CL] + ["L1TTrack_" + c for c in TR]
        for A in t.iterate(br, step_size=10):
            for e in range(len(A)):
                cl = {c: ak.to_numpy(A["L1TSmartPixelsCluster_" + c][e]) for c in CL}
                tr = {c: ak.to_numpy(A["L1TTrack_" + c][e]).astype(np.float64) for c in TR}
                m = tr["tpIdx"] >= 0
                if not m.any():
                    continue
                ti = np.flatnonzero(m)
                trt = {"z0": tr["tp_z0"][ti], "tanL": tr["tp_tanL"][ti], "rInv": tr["tp_charge"][ti] * BEND / tr["tp_pt"][ti],
                       "d0": tr["tp_d0"][ti], "phi": tr["tp_phi0"][ti]}
                tro = {k: tr[k][ti] for k in ("z0", "tanL", "rInv", "d0", "phi")}
                tp = tr["tpIdx"][ti].astype(np.int64)
                aeta = np.abs(np.arcsinh(tr["tanL"][ti]))
                for s in drb.SURF:
                    cm = np.flatnonzero((cl["surface"] == s) & (cl["tpIdx"] >= 0))
                    ctp = cl["tpIdx"][cm].astype(np.int64)
                    o = np.argsort(ctp, kind="stable")
                    cm, ctp = cm[o], ctp[o]
                    lo, hi = np.searchsorted(ctp, tp), np.searchsorted(ctp, tp + 1)
                    nown = hi - lo
                    if s < 10:
                        R0 = WO.BARREL_R[s]
                        zt = FC.z_at_r(np.full(len(ti), R0), trt["z0"], trt["tanL"], trt["rInv"])
                        zo = FC.z_at_r(np.full(len(ti), R0), tro["z0"], tro["tanL"], tro["rInv"])
                        geo_t, geo_o = zt, zo
                    else:
                        zs = np.sign(tro["tanL"]) * WO.DISC_Z[s]
                        geo_o = FC.r_at_z(zs, tro["z0"], tro["tanL"], tro["rInv"])
                        geo_t = FC.r_at_z(np.sign(trt["tanL"]) * WO.DISC_Z[s], trt["z0"], trt["tanL"], trt["rInv"])
                    # nearest own cluster to the true helix (in z for barrel / r for disc), its position
                    rr = np.full(len(ti), np.nan)
                    zz = np.full(len(ti), np.nan)
                    sy = np.full(len(ti), np.nan)
                    for j in np.flatnonzero(nown > 0):
                        ks = cm[lo[j]:hi[j]]
                        if s < 10:
                            pred = FC.z_at_r(cl["globalR"][ks], trt["z0"][j], trt["tanL"][j], trt["rInv"][j])
                            dv = np.abs(cl["globalZ"][ks] - pred)
                        else:
                            pred = FC.r_at_z(cl["globalZ"][ks], trt["z0"][j], trt["tanL"][j], trt["rInv"][j])
                            dv = np.abs(cl["globalR"][ks] - pred)
                        k = ks[np.nanargmin(np.nan_to_num(dv, nan=1e9))]
                        rr[j], zz[j], sy[j] = cl["globalR"][k], cl["globalZ"][k], cl["sizeY"][k]
                        if len(ks) >= 2:
                            for a_ in range(len(ks)):
                                for b_ in range(a_ + 1, len(ks)):
                                    ka, kb = ks[a_], ks[b_]
                                    rbar = 0.5 * (cl["globalR"][ka] + cl["globalR"][kb])
                                    # residuals of both against the true helix (u, v)
                                    res = []
                                    for kk in (ka, kb):
                                        r_ = cl["globalR"][kk]
                                        ph = FC.phi_at_r(r_, trt["phi"][j], trt["d0"][j], trt["rInv"][j])
                                        u_ = r_ * FC.wrap(cl["globalPhi"][kk] - ph)
                                        if s < 10:
                                            v_ = cl["globalZ"][kk] - FC.z_at_r(r_, trt["z0"][j], trt["tanL"][j], trt["rInv"][j])
                                        else:
                                            v_ = r_ - FC.r_at_z(cl["globalZ"][kk], trt["z0"][j], trt["tanL"][j], trt["rInv"][j])
                                        res += [u_, v_]
                                    rows_p.append([fi, s, len(ks), aeta[j], tr["pt"][ti[j]], float(cl["detId"][ka] == cl["detId"][kb]),
                                                   cl["globalZ"][kb] - cl["globalZ"][ka], cl["globalR"][kb] - cl["globalR"][ka],
                                                   rbar * FC.wrap(cl["globalPhi"][kb] - cl["globalPhi"][ka]),
                                                   cl["sizeX"][ka], cl["sizeY"][ka], cl["sizeX"][kb], cl["sizeY"][kb],
                                                   cl["ring"][ka], cl["ring"][kb], cl["tpChargeFrac"][ka], cl["tpChargeFrac"][kb],
                                                   cl["localX"][ka], cl["localY"][ka], cl["localX"][kb], cl["localY"][kb]] + res)
                    rec = np.column_stack([np.full(len(ti), fi), np.full(len(ti), s), aeta, tr["pt"][ti], geo_t, geo_o, nown, rr, zz,
                                           trt["z0"], tro["z0"], sy])
                    (rows_b if s < 10 else rows_d).append(rec)
                # all own clusters (any track) on barrel layers: r, z, sizes, sig, for the geometry census
                cb = np.flatnonzero((cl["surface"] < 10) & (cl["tpIdx"] >= 0))
                rows_c.append(np.column_stack([cl["surface"][cb], cl["globalR"][cb], cl["globalZ"][cb], cl["sizeX"][cb], cl["sizeY"][cb],
                                               cl["sigX"][cb], cl["sigY"][cb], cl["localX"][cb], cl["localY"][cb]]).astype(np.float32))
        print("file", sample, f, "done", flush=True)
    cols_b = "file surface abs_eta_ot pt geo_true geo_ot n_own r_own z_own z0_true z0_ot sizeY_own"
    cols_p = ("file surface n_own abs_eta pt same_det dz dr rdphi sizeXa sizeYa sizeXb sizeYb ringa ringb fraca fracb "
              "lxa lya lxb lyb ua va ub vb")
    np.savez_compressed(os.path.join(OUT, "r04_geometry.npz"), barrel=np.concatenate(rows_b).astype(np.float32),
                        disc=np.concatenate(rows_d).astype(np.float32), pairs=np.array(rows_p, np.float32),
                        clusters=np.concatenate(rows_c)[::5], cols_bd=np.array(cols_b), cols_p=np.array(cols_p),
                        cols_c=np.array("surface r z sizeX sizeY sigX sigY localX localY"))
    print("written", flush=True)


if __name__ == "__main__":
    main()
