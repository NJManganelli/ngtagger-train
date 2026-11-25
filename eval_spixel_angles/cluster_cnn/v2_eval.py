"""v2 evaluation: continuous core-RMS resolution vs TRUE angle per surface (IL1-4, ID1-4), 18-bin confusion, summaries,
against the SmartPixels references. Test events, helix-consistent labels (v2_common.good).

Width = RMS about ZERO of the Gaussian core of (pred - true) [deg], core = v2_common.core_fit (mode-seeded, robust to mirror peaks; replaces the 3-sigma clip of
resolution_vs_angle_coreRMS.py); tail = fraction clipped; also |res| > 10 deg.
References (CMSSW local frame; PixelAV -> CMSSW = pure swap cotAlpha_cms = cotB_pix, cotBeta_cms = cotA_pix, no sign flip):
  payload     : barrel = pCot* as applied by the CMSSW producer (truth + bias + sigma*N, keyed on TRUE angles, clamped);
                discs  = the same payload JSON evaluated at the disc truth angles (the producer does not fill discs)
  spdump      : the SmartPixels Conv1D_Full-2bit model's own evaluation dump (PixelAV sim, 50x12.5 um, 100 um, 2 time slices)
  SP range    : cotAlpha in [-1.077, 0.746] (alpha -47.1..+36.7 deg), |cotBeta| <= 1.07 (+-46.9 deg); outside = clamp/extrapolation
  usage: v2_eval.py [model tags ...]   (default: every V2/preds/*.parquet + the production base/disc CNN as 'prod')
"""
import os, sys, glob, json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from v2_common import V2, HERE, good, deg, confusion, metrics, core_fit

R = os.path.join(HERE, "results"); FG = os.path.join(HERE, "figs")
A = os.path.join(V2, "arrays")
PAYLOAD = os.path.expanduser("~/smartpixels/cmssw/work/spxsmoke/spix_angle_response_Conv1D_Full-2bit_v4fixed.json")
SPDUMP = os.path.expanduser("~/smartpixels/ngtagger-train/2t-Conv1D_Full-2bit_optimized-vars.parquet")
E = {"A": np.arange(-45, 45.1, 1.5), "B": np.arange(-85, 85.1, 2.5)}
SPR = {"A": (np.degrees(np.arctan(-1.077)), np.degrees(np.arctan(0.746))), "B": (-46.9, 46.9)}
COLS = ["row", "subdet", "layer", "disk", "split", "linkClass", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk",
        "hxDist", "pCotAlpha", "pCotBeta", "pHasAlpha", "pHasBeta"]


def core(r):
    """robust core (v2_common.core_fit: mode-seeded truncated-Gaussian): (core RMS about 0, tail fraction beyond 3 sigma)"""
    c, mu, sg, tail = core_fit(r)
    return c, tail


def profile(t, p, e, minN=200):
    x = deg(t); r = deg(p) - deg(t); out = []
    for i in range(len(e) - 1):
        m = (x >= e[i]) & (x < e[i + 1]) & np.isfinite(r)
        if m.sum() >= minN:
            w, g = core(r[m]); out.append((0.5 * (e[i] + e[i + 1]), w, g, float(np.mean(np.abs(r[m]) > 10)), float(np.median(r[m])), int(m.sum()),
                                           float(np.sqrt(np.mean(r[m] ** 2)))))
    return pd.DataFrame(out, columns=["x", "core_rms", "tail", "gt10", "bias", "n", "full_rms"])


def payload_eval(m):
    from correctionlib import CorrectionSet
    cs = CorrectionSet.from_file(PAYLOAD); n = len(m)
    ta, tb = m.tpLocalCotAlpha.values.astype(float), m.tpLocalCotBeta.values.astype(float)
    args = (np.ones(n, np.int32), ta, tb, np.full(n, -3.81))
    return (ta + cs.compound["spix_angle_alpha_shift"].evaluate(*args, np.ones(n)),
            tb + cs.compound["spix_angle_beta_shift"].evaluate(*args, np.ones(n)))


def load_all(tags):
    ms = []
    for reg in ("barrel", "disc"):
        m = pd.read_parquet(os.path.join(A, f"{reg}_test_meta.parquet"), columns=COLS)
        m = m[good(m)].reset_index(drop=True)
        ms.append(m)
    m = pd.concat(ms, ignore_index=True)
    m["pl_json_A"], m["pl_json_B"] = payload_eval(m)
    m["payload_A"] = np.where(m.subdet == 1, np.where(m.pHasAlpha == 1, m.pCotAlpha, np.nan), m.pl_json_A)
    m["payload_B"] = np.where(m.subdet == 1, np.where(m.pHasBeta == 1, m.pCotBeta, np.nan), m.pl_json_B)
    old = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds/predictions_test_all.parquet",
                          columns=["row", "subdet", "base_cotA", "base_cotB", "disc_cotA", "disc_cotB"]).set_index("row").loc[m.row.values]
    m["prod_A"] = np.where(m.subdet == 1, old.base_cotA.values, old.disc_cotA.values)
    m["prod_B"] = np.where(m.subdet == 1, old.base_cotB.values, old.disc_cotB.values)
    for t in tags:
        P = pd.read_parquet(os.path.join(V2, "preds", f"{t}.parquet")).set_index("row")
        for ang in "AB":
            m[f"{t}_{ang}"] = P[f"cot{ang}"].reindex(m.row.values).values
            if f"cot{ang}_mean" in P:
                m[f"{t}:mean_{ang}"] = P[f"cot{ang}_mean"].reindex(m.row.values).values
    return m


def spdump_profiles():
    d = pd.read_parquet(SPDUMP)
    return {"A": profile(d.cotBtrue.values, d.cotB.values, E["A"], 100), "B": profile(d.cotAtrue.values, d.cotA.values, E["B"], 100)}


def surfaces(m):
    return [(f"IL{k}", ((m.subdet == 1) & (m.layer == k)).values) for k in (1, 2, 3, 4)] + \
           [(f"ID{k}", ((m.subdet == 2) & (m.disk == k)).values) for k in (1, 2, 3, 4)]


if __name__ == "__main__":
    tags = sys.argv[1:] or sorted(os.path.basename(f)[:-8] for f in glob.glob(os.path.join(V2, "preds", "*.parquet")))
    m = load_all(tags)
    models = ["payload", "pl_json", "prod"] + tags + [c[:-2] for c in m.columns if ":mean_A" in c]
    SP = spdump_profiles()
    prof_rows, summ, conf = [], [], {}
    for ang, tcol in (("A", "tpLocalCotAlpha"), ("B", "tpLocalCotBeta")):
        for row in SP[ang].itertuples(index=False):
            prof_rows.append(dict(angle=ang, surface="PixelAV", model="spdump", **row._asdict()))
        for sname, s in surfaces(m):
            t = m[tcol].values[s]
            pref = profile(t, m[f"payload_{ang}"].values[s], E[ang])
            for mod in models:
                if f"{mod}_{ang}" not in m or not np.isfinite(m[f"{mod}_{ang}"].values[s]).any():
                    continue
                p = m[f"{mod}_{ang}"].values[s]
                pr = profile(t, p, E[ang])
                for row in pr.itertuples(index=False):
                    prof_rows.append(dict(angle=ang, surface=sname, model=mod, **row._asdict()))
                # summary: SP-range bins, ratio to the payload and to the SmartPixels dump, near-normal core RMS
                j = pr.merge(pref[["x", "core_rms"]].rename(columns={"core_rms": "pl"}), on="x").merge(
                    SP[ang][["x", "core_rms"]].rename(columns={"core_rms": "sp"}), on="x", how="left")
                inr = (j.x > SPR[ang][0]) & (j.x < SPR[ang][1])
                near = np.abs(j.x) < 3
                xs = deg(t); inr_c = (xs > SPR[ang][0]) & (xs < SPR[ang][1])
                w_all, g_all = core((deg(p) - deg(t))[np.isfinite(p) & inr_c]) if (np.isfinite(p) & inr_c).sum() > 50 else (np.nan, np.nan)
                mt = metrics(p[inr_c], t[inr_c])
                summ.append(dict(angle=ang, surface=sname, model=mod, n=int(np.isfinite(p).sum()),
                                 core_rms_near_normal=float(j.core_rms[near].mean()),
                                 core_rms_SPrange_inclusive=w_all, tail_SPrange_inclusive=g_all,
                                 full_rms_SPrange_inclusive=float(np.sqrt(np.nanmean(((deg(p) - deg(t))[inr_c]) ** 2))),
                                 ratio_payload_median_SPrange=float(np.nanmedian((j.core_rms / j.pl)[inr])),
                                 ratio_payload_max_SPrange=float(np.nanmax((j.core_rms / j.pl)[inr])) if inr.any() else np.nan,
                                 ratio_spdump_median_SPrange=float(np.nanmedian((j.core_rms / j.sp)[inr])),
                                 frac_bins_ratio_le_1p5=float(np.mean((j.core_rms / j.pl)[inr] <= 1.5)) if inr.any() else np.nan,
                                 core_rms_max_SPrange=float(j.core_rms[inr].max()) if inr.any() else np.nan,
                                 gt10_all=float(np.mean(np.abs(deg(p) - deg(t)) > 10)), gt5_all=float(np.mean(np.abs(deg(p) - deg(t)) > 5)),
                                 opp_sign_true_gt10=metrics(p, t).get("opp_sign_true_gt10"), smad_SPrange=mt.get("smad_deg"),
                                 rms_SPrange=mt.get("rms_deg"), bias_SPrange=mt.get("bias_deg")))
                Hn, H = confusion(p, t, ang); conf[f"{mod}|{sname}|{ang}"] = Hn
    PR = pd.DataFrame(prof_rows); S = pd.DataFrame(summ)
    tagname = "all" if not sys.argv[1:] else "_".join(sys.argv[1:])[:60]
    PR.to_csv(os.path.join(R, f"v2_profiles_{tagname}.csv"), index=False); S.to_csv(os.path.join(R, f"v2_summary_{tagname}.csv"), index=False)
    np.savez_compressed(os.path.join(V2, f"confusion_{tagname}.npz"), **conf)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 400)
    for col in ["core_rms_near_normal", "core_rms_SPrange_inclusive", "ratio_payload_median_SPrange", "frac_bins_ratio_le_1p5",
                "gt10_all", "opp_sign_true_gt10"]:
        print("==", col); print(S.pivot_table(index=["angle", "model"], columns="surface", values=col).round(3).to_string())
