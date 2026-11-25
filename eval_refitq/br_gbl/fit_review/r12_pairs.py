"""Fit review, step 12: are the two own clusters of a (track, surface) both measurements of the track? From r04's pairs:
both within a loose road of the true helix (|u| < 0.1 cm and |v| < 0.3 cm, which holds the scattering of a 2 GeV
track), per surface and same / different module.
  python -B r12_pairs.py
"""
import json
import os

import numpy as np

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
NAMES = {1: "IL1", 2: "IL2", 3: "IL3", 4: "IL4", 11: "ID1", 12: "ID2", 13: "ID3", 14: "ID4"}


def pc(k, n):
    p = k / max(n, 1)
    return [round(100 * p, 1), round(100 * np.sqrt(p * (1 - p) / max(n, 1)), 1), int(n)]


def main():
    G = np.load(os.path.join(OUT, "r04_geometry.npz"))
    cp = str(G["cols_p"]).split()
    P = {c: G["pairs"][:, i] for i, c in enumerate(cp)}
    res = {}
    for s in NAMES:
        k0 = P["surface"] == s
        if k0.sum() < 20:
            continue
        ina = (np.abs(P["ua"]) < 0.1) & (np.abs(np.nan_to_num(P["va"], nan=9)) < 0.3)
        inb = (np.abs(P["ub"]) < 0.1) & (np.abs(np.nan_to_num(P["vb"], nan=9)) < 0.3)
        row = {}
        for lab, kk in (("all", k0), ("same module", k0 & (P["same_det"] > 0)), ("different modules", k0 & (P["same_det"] == 0))):
            n = kk.sum()
            both = kk & ina & inb
            row[lab] = {"pairs": int(n), "both on the track (%)": pc(both.sum(), n), "exactly one (%)": pc((kk & (ina ^ inb)).sum(), n),
                        "neither (%)": pc((kk & ~ina & ~inb).sum(), n)}
            if both.sum() > 10:
                row[lab]["both on the track: median |u_a - u_b|, |v_a - v_b| [um]"] = [
                    round(float(np.median(np.abs(P["ua"] - P["ub"])[both]) * 1e4), 1),
                    round(float(np.nanmedian(np.abs(P["va"] - P["vb"])[both]) * 1e4), 1)]
                row[lab]["both on the track: median |dz|, |dr| [cm]"] = [round(float(np.median(np.abs(P["dz"][both]))), 3),
                                                                        round(float(np.median(np.abs(P["dr"][both]))), 3)]
        res[NAMES[s]] = row
    json.dump(res, open(os.path.join(OUT, "r12_pairs.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
