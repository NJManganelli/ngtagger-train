"""Study 4: careful comparison of the SmartPixels regression model (its own evaluation dump + the payload as applied in CMSSW)
with the CNN variants, in cotAlpha and cotBeta, at MATCHED incidence angle, in degrees and in cot.

Frame: PixelAV -> CMSSW local = pure swap (cotAlpha_cms = cotB_pix, cotBeta_cms = cotA_pix), no sign flip (convention audit).
Dump residual columns are (true - pred); here everything is (pred - true).
Bins: 5 deg in true angle over the SmartPixels (SP) training range (alpha -47.1..+36.7, beta +-46.9); the CNN is also shown
beyond (the payload there is the clamped edge response, NOT the SP model).
SP dump is a flat PixelAV scan in (alpha, beta); its per-bin width depends on the OTHER angle, so it is also REWEIGHTED to the
CMSSW (alpha, beta) joint distribution of each surface (2D histogram weights, 10 x 10 over the SP range).
Metrics per bin: core RMS about 0 (robust mode-seeded truncated-Gaussian core, v2_common.core_fit), tail (clipped fraction), sigma_MAD, full RMS, median bias, |res| > 5 / > 10
deg fractions, sign accuracy (|true| > 2 deg), all in deg; core RMS / sigma_MAD / bias also in cot.
usage: v2_spcompare.py <barrel tag> <disc tag> [more pairs]      writes results/v2_spcompare.csv, results/v2_spcompare_confusion.npz
"""
import os, sys, numpy as np, pandas as pd
from v2_common import V2, HERE, deg, smad, confusion, core_fit
from v2_eval import load_all, SPDUMP, SPR, surfaces

R = os.path.join(HERE, "results")
pairs = sys.argv[1:]
tags = sorted(set(t for t in pairs if t != "prod"))


def wcore(r, w):
    c, mu, sg, tail = core_fit(r, w)
    return c, tail


def wq(x, w, q):
    o = np.argsort(x); cw = np.cumsum(w[o]); return float(np.interp(q * cw[-1], cw, x[o]))


def binstats(t, p, w=None, pad_sign=2.0):
    w = np.ones(len(t)) if w is None else w
    ok = np.isfinite(p) & (w > 0); t, p, w = t[ok], p[ok], w[ok]
    if len(t) < 100:
        return None
    r = deg(p) - deg(t); rc = p - t
    cr, tail = wcore(r, w); crc, _ = wcore(rc, w)
    med = wq(r, w, 0.5); madv = wq(np.abs(r - med), w, 0.5) * 1.4826
    medc = wq(rc, w, 0.5); madc = wq(np.abs(rc - medc), w, 0.5) * 1.4826
    big = np.abs(deg(t)) > pad_sign
    return dict(n=int(len(t)), neff=float(w.sum() ** 2 / (w ** 2).sum()), core_rms_deg=cr, tail=tail, smad_deg=madv,
                rms_deg=float(np.sqrt(np.average(r ** 2, weights=w))), bias_deg=med, gt5=float(np.average(np.abs(r) > 5, weights=w)),
                gt10=float(np.average(np.abs(r) > 10, weights=w)),
                sign_acc=float(np.average(np.sign(p[big]) == np.sign(t[big]), weights=w[big])) if big.any() else np.nan,
                core_rms_cot=crc, smad_cot=madc, bias_cot=medc)


d = pd.read_parquet(SPDUMP)
SP = {"A": (d.cotBtrue.values, d.cotB.values), "B": (d.cotAtrue.values, d.cotA.values)}   # swap: CMSSW alpha <- pix cotB
m = load_all(tags)
EB = {"A": np.r_[-47.1, np.arange(-45, 36, 5.0), 36.7, np.arange(40, 90, 5.0)], "B": np.r_[np.arange(-90, -46, 5.0), -46.9, np.arange(-45, 46, 5.0), 46.9, np.arange(50, 91, 5.0)]}
EB = {k: np.unique(v) for k, v in EB.items()}
# 2D reweighting of the SP dump to each surface's (alpha, beta) truth distribution inside the SP range
ga = np.linspace(-1.077, 0.746, 11); gb = np.linspace(-1.07, 1.07, 11)
Hsp, _, _ = np.histogram2d(d.cotBtrue, d.cotAtrue, bins=[ga, gb])
rows, conf = [], {}
for sname, s in [("ALL-barrel", (m.subdet == 1).values)] + surfaces(m):
    ta, tb = m.tpLocalCotAlpha.values[s], m.tpLocalCotBeta.values[s]
    Hs, _, _ = np.histogram2d(ta, tb, bins=[ga, gb])
    W = np.where(Hsp > 0, Hs / Hsp.clip(min=1), 0.0)
    ia = np.clip(np.digitize(d.cotBtrue, ga) - 1, 0, 9); ib = np.clip(np.digitize(d.cotAtrue, gb) - 1, 0, 9)
    wsp = W[ia, ib]
    models = [("spdump_raw", None), ("spdump_rw", None), ("payload", "payload"), ("prod", "prod")] + [(t, t) for t in tags]
    for ang in "AB":
        tt = ta if ang == "A" else tb; e = EB[ang]
        for mod, col in models:
            if mod.startswith("spdump"):
                if sname != "ALL-barrel" and mod == "spdump_raw":
                    continue
                t0, p0 = SP[ang]; w0 = None if mod == "spdump_raw" else wsp
            else:
                if f"{col}_{ang}" not in m:
                    continue
                t0, p0, w0 = tt, m[f"{col}_{ang}"].values[s], None
                if not np.isfinite(p0).any():
                    continue
            x = deg(t0)
            for i in range(len(e) - 1):
                b = (x >= e[i]) & (x < e[i + 1])
                st = binstats(t0[b], p0[b], None if w0 is None else w0[b])
                if st:
                    rows.append(dict(surface=sname, angle=ang, model=mod, lo=e[i], hi=e[i + 1], in_SP_range=bool(e[i] >= SPR[ang][0] - 1e-6 and e[i + 1] <= SPR[ang][1] + 1e-6), **st))
            ins = (x > SPR[ang][0]) & (x < SPR[ang][1])
            st = binstats(t0[ins], p0[ins], None if w0 is None else w0[ins])
            if st:
                rows.append(dict(surface=sname, angle=ang, model=mod, lo=SPR[ang][0], hi=SPR[ang][1], in_SP_range=True, inclusive=True, **st))
            if sname == "ALL-barrel" or not mod.startswith("spdump"):
                conf[f"{mod}|{sname}|{ang}"] = confusion(p0, t0, ang)[0]
S = pd.DataFrame(rows)
S.to_csv(os.path.join(R, "v2_spcompare.csv"), index=False)
np.savez_compressed(os.path.join(R, "v2_spcompare_confusion.npz"), **conf)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
I = S[S.get("inclusive", False) == True]
print(I.pivot_table(index=["angle", "model"], columns="surface", values="core_rms_deg").round(2).to_string())
print(I.pivot_table(index=["angle", "model"], columns="surface", values="smad_deg").round(2).to_string())
print(I.pivot_table(index=["angle", "model"], columns="surface", values="rms_deg").round(2).to_string())
print(I.pivot_table(index=["angle", "model"], columns="surface", values="gt5").round(4).to_string())
print(I.pivot_table(index=["angle", "model"], columns="surface", values="sign_acc").round(4).to_string())
B = S[(S.surface == "ALL-barrel") & (S.get("inclusive", False) != True)]
for ang in "AB":
    print("== ALL-barrel per 5-deg bin, core RMS [deg]", ang)
    print(B[B.angle == ang].pivot_table(index="lo", columns="model", values="core_rms_deg").round(2).to_string())
