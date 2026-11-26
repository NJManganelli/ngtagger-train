"""Duplicated stub-copy fraction for given per-layer overlap widths, from the per-nonant-event histograms of
overlap.py (barrel stub copies in signed z bins of 0.5 cm, |z| < 80 cm).   python -B dupwidths.py"""
import json, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
w = json.load(open(os.path.join(OUT, "widths.json")))
dv = json.load(open(os.path.join(OUT, "dispov.json")))
H, TOT = [], []
for f in (8, 9, 10):
    z = np.load(os.path.join(OUT, f"ov_ttbar_f{f:02d}.npz"))
    H.append(z["H"].astype(np.int64)); TOT.append(z["TOT"].sum(axis=(1, 2)))
    zb = z["zbins"]
H, TOT = np.concatenate(H), np.concatenate(TOT)
c = 0.5 * (zb[1:] + zb[:-1])
def frac(wp, wm):
    both = np.zeros(len(H))
    for L in range(6):
        m = (c >= -wp[L]) & (c <= wm[L])
        both += H[:, L, :, m].sum(axis=(1, 2)) if False else H[:, L][:, :, m].sum(axis=(1, 2))
    return float(both.sum() / TOT.sum()), float(np.quantile(both, 0.999))
out = {}
p = w["widths_cm"]["wv5|T70|0"]
out["prompt_T70"] = frac(p["plus"], p["minus"])
d = dv["rules"]["T70"]["filtered"]["0"]
out["displaced_filtered_T70_sym"] = frac(d, d)
u = [max(a, b) for a, b in zip(p["plus"], d)]; v = [max(a, b) for a, b in zip(p["minus"], d)]
out["prompt_plus_displaced_filtered_T70"] = frac(u, v)
d2 = dv["rules"]["T70"]["all"]["0"]
u2 = [max(a, b) for a, b in zip(p["plus"], d2)]; v2 = [max(a, b) for a, b in zip(p["minus"], d2)]
out["prompt_plus_displaced_all_T70"] = frac(u2, v2)
s = w["widths_cm"]["stubs|T70|0"]
out["seed_stubs_only_T70"] = frac(s["plus"], s["minus"])
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(OUT, "dupwidths.json"), "w"), indent=1)
