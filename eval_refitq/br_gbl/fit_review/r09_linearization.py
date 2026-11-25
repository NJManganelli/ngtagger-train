"""Fit review, step 9: the second-order error of linearizing the differences about the OT helix.
For each matched track and each surface with a cluster in the chain's base fit (r03, test files): at the cluster's r, z,
delta = h(true) - h(OT) + dh/dp (OT - true), the part of (OT helix - true helix) that the fit's linear model x = D e
does not describe; in um, per surface, |eta| bin and pT class.
  python -B r09_linearization.py
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

import fu2  # noqa: E402
from drb import FC  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
PARTS = ["ttbar9", "ttbar10", "htt5"]
NAMES = ["IL1", "IL2", "IL3", "IL4", "ID1", "ID2", "ID3", "ID4"]


def main():
    Z_ = [dict(np.load(os.path.join(OUT, f"r03_test_{p}.npz"))) for p in PARTS]
    D = {k: np.concatenate([z[k] for z in Z_]) for k in ("ot", "truth", "p00_R", "p00_Z", "ids")}
    m = D["truth"][:, 0] > 0
    Pot = D["ot"][m]
    Ptr = D["truth"][m][:, [2, 3, 4, 5, 6]].astype(np.float64)
    R, Zc = D["p00_R"][m].astype(np.float64), D["p00_Z"][m].astype(np.float64)
    aeta, pt = np.abs(D["ids"][m, 4]), D["ids"][m, 3]
    e = Pot - Ptr
    e[:, 3] = FC.wrap(e[:, 3])
    res = {}
    for s in range(8):
        k = np.isfinite(R[:, s])
        if k.sum() < 100:
            continue
        disc = np.full(k.sum(), s >= 4)
        r, z = R[k, s], Zc[k, s]
        ph_o, w_o, _ = fu2.pred(disc, r, z, Pot[k])
        ph_t, w_t, _ = fu2.pred(disc, r, z, Ptr[k])
        J = fu2.jac(disc, r, z, Pot[k])                       # d x / d p with x = cluster - helix: J = -dh/dp
        hu = r * FC.wrap(ph_t - ph_o)                         # h_u(true) - h_u(OT)
        hv = w_t - w_o
        du = hu - np.einsum("ni,ni->n", J[:, 0], e[k])       # h(true) - h(OT) - J e  (J e = -dh/dp e)
        dv = hv - np.einsum("ni,ni->n", J[:, 1], e[k])
        du, dv = du * 1e4, dv * 1e4
        for lo, hi in ((0, 1.2), (1.2, 1.6), (1.6, 2.0), (2.0, 9)):
            for plab, plo, phi_ in (("all pT", 0, 1e9), ("pT > 10", 10, 1e9)):
                kk = (aeta[k] >= lo) & (aeta[k] < hi) & (pt[k] >= plo) & (pt[k] < phi_)
                if kk.sum() < 50:
                    continue
                x = {}
                for c, dd in (("u", du[kk]), ("v", dv[kk])):
                    dd = dd[np.isfinite(dd)]
                    a = np.abs(dd)
                    x[c] = {"|delta| 50/90/99 % [um]": np.quantile(a, [0.5, 0.9, 0.99]).round(2).tolist(),
                            "share above 10 um": round(float(np.mean(a > 10)), 4), "share above 30 um": round(float(np.mean(a > 30)), 4)}
                res[f"{NAMES[s]} |eta| {lo}-{hi} {plab} (n {int(kk.sum())})"] = x
    json.dump(res, open(os.path.join(OUT, "r09_test.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
