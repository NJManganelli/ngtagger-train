"""STEP 1 DIAGNOSIS: how the CNN angles and their static sigma LUT behave as refit measurements.

Records: perfect-track target clusters (extract_cnn.py), truth = the TP helix projected on the
cluster's module (angles: scattering-insensitive at pT > 2 GeV, ~1e-4 vs sigma >= 0.03).

  A. angle pulls (CNN - truth) / sigma_LUT per layer x |true cot| and per layer x pT:
     MAD width, coverage of |pull| < 1, 2, 3 (Gaussian .683/.954/.997), tail > 5,
     sign accuracy, and for WRONG-SIGN clusters the ratio CNN/true (bimodality: -1 = mirrored);
     split clean (primary & helix-consistent) vs primary-inconsistent vs non-primary.
  B. position pulls (CPE - truth) / published sig and / the v3 R table, per layer x pT
     (positions are not CNN outputs: a regression check that nothing moved).
  C. the angle residual against the UN-UPDATED seed projection over sqrt(J C_hyb J^T + sig^2)
     (the first innovation the refit sees: CNN error + track angle error).
  D. f01/f02 (CNN training events) vs f03-f10.
"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cnn_common as CC
F = CC.F

OUTJ = Path(__file__).resolve().parent / "diag_cnn.json"
PTB = [2, 3, 5, 10, 20, 1e9]
COTB = {"alpha": [0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.07, 99], "beta": [0, 0.3, 0.6, 1.07, 1.5, 2.5, 4, 99]}


def stats(pull, true=None, meas=None):
    f = np.isfinite(pull)
    pull = pull[f]
    n = len(pull)
    if n < 30:
        return {"n": n}
    a = np.abs(pull)
    o = {"n": n, "mad": CC.rs(pull)[0], "med": float(np.median(pull)),
         "c1": float(np.mean(a < 1)), "c2": float(np.mean(a < 2)), "c3": float(np.mean(a < 3)),
         "t5": float(np.mean(a > 5)), "c4": float(np.mean(a < 4))}
    if true is not None:
        true, meas = true[f], meas[f]
        s = np.abs(true) > 0.02                              # sign defined
        if s.sum() > 20:
            ok = np.sign(meas[s]) == np.sign(true[s])
            o["sign_acc"] = float(ok.mean())
            if (~ok).sum() > 20:
                o["wrong_ratio_med"] = float(np.median(meas[s][~ok] / true[s][~ok]))
                o["wrong_pull_mad"] = CC.rs(pull[s][~ok])[0]
                o["wrong_c2"] = float(np.mean(np.abs(pull[s][~ok]) < 2))
                o["right_pull_mad"] = CC.rs(pull[s][ok])[0]
    return o


def fmt(o, keys=("n", "mad", "c1", "c2", "c3", "t5", "sign_acc")):
    if o.get("n", 0) < 30:
        return f"n {o.get('n', 0):6d}  (few)"
    s = f"n {o['n']:6d} MAD {o['mad']:.2f} cov1/2/3 {o['c1']:.2f}/{o['c2']:.2f}/{o['c3']:.3f} >5 {o['t5']:.3f}"
    if "sign_acc" in o:
        s += f" sign {o['sign_acc']:.2f}"
    if "wrong_ratio_med" in o:
        s += (f" | wrong-sign: cnn/true {o['wrong_ratio_med']:+.2f} pullMAD {o['wrong_pull_mad']:.2f}"
              f" cov2 {o['wrong_c2']:.2f} (right-sign MAD {o['right_pull_mad']:.2f})")
    return s


def main():
    D = CC.load()
    out = {}
    tr = D["truth"]
    sig = D["sig"]
    subsets = {"clean": D["clean"], "primary_inconsistent": D["primary"] & ~D["consistent"],
               "non_primary": ~D["primary"]}
    print("== label consistency (fraction of target clusters), per layer")
    for L in (1, 2, 3, 4):
        m = D["layer"] == L
        print(f"  IL{L}: n {m.sum():6d}  clean {np.mean(D['clean'][m]):.3f}  primary-inconsistent "
              f"{np.mean((D['primary'] & ~D['consistent'])[m]):.3f}  non-primary {np.mean(~D['primary'][m]):.3f}"
              f"  (non-primary & consistent {np.mean((~D['primary'] & D['consistent'])[m]):.3f})")
    # truth cross-check: our helix projection vs CMSSW's tpLocalCot (clean)
    c = D["clean"]
    for k, nm in ((0, "alpha"), (1, "beta")):
        d = D["cltruth"][c, k] - tr[c, 2 + k]
        print(f"  truth check {nm}: |helix - tpLocalCot| p50 {np.nanmedian(np.abs(d)):.2e} p99 {np.nanpercentile(np.abs(d), 99):.2e}")

    # ---- A: angle pulls vs truth
    out["A"] = {}
    for k, nm, has in ((2, "alpha", D["hasA"]), (3, "beta", D["hasB"])):
        pull = (D["meas"][:, k] - tr[:, k]) / sig[:, k]
        out["A"][nm] = {}
        print(f"\n== A. {nm}: (CNN - truth) / sigma_LUT")
        print(f"   hasAngle fraction {has.mean():.5f};  LUT sigma median by layer: " +
              " ".join(f"IL{L} {np.median(sig[has & (D['layer'] == L), k]):.3f}" for L in (1, 2, 3, 4)))
        for sname, sm in subsets.items():
            out["A"][nm][sname] = {}
            print(f"  -- {sname}")
            for L in (1, 2, 3, 4):
                ml = sm & has & (D["layer"] == L)
                row = {"all": stats(pull[ml], true=tr[ml, k], meas=D["meas"][ml, k])}
                print(f"   IL{L} all      {fmt(row['all'])}")
                if sname != "clean":
                    out["A"][nm][sname][f"IL{L}"] = row
                    continue
                edges = COTB[nm]
                row["cot"] = []
                for lo, hi in zip(edges[:-1], edges[1:]):
                    mb = ml & (np.abs(tr[:, k]) >= lo) & (np.abs(tr[:, k]) < hi)
                    o = stats(pull[mb], true=tr[mb, k], meas=D["meas"][mb, k])
                    o["lut_sig_med"] = float(np.median(sig[mb, k])) if mb.any() else np.nan
                    o["res_mad"] = CC.rs(D["meas"][mb, k] - tr[mb, k])[0] if mb.sum() > 30 else np.nan
                    row["cot"].append([lo, hi, o])
                    print(f"      |cot| [{lo:g},{hi:g})  {fmt(o)}  LUTsig {o['lut_sig_med']:.3f} resMAD {o['res_mad']:.3f}")
                row["pt"] = []
                for lo, hi in zip(PTB[:-1], PTB[1:]):
                    mb = ml & (D["pt"] >= lo) & (D["pt"] < hi)
                    o = stats(pull[mb], true=tr[mb, k], meas=D["meas"][mb, k])
                    row["pt"].append([lo, hi, o])
                print("      pT MAD: " + " ".join(f"[{lo:g},{'inf' if hi > 1e8 else f'{hi:g}'}) {o.get('mad', np.nan):.2f}/c2 {o.get('c2', np.nan):.2f}"
                                          for lo, hi, o in row["pt"]))
                out["A"][nm][sname][f"IL{L}"] = row

    # ---- A2: bimodality -- histogram of CNN/true for clean, |true| > 0.05, per layer (alpha, beta)
    print("\n== A2. CNN/true ratio quantiles (clean, |true| > 0.05): mirrored sign -> mass near -1")
    out["A2"] = {}
    for k, nm in ((2, "alpha"), (3, "beta")):
        for L in (1, 2, 3, 4):
            m = D["clean"] & (D["layer"] == L) & (np.abs(tr[:, k]) > 0.05) & (D["hasA"] if k == 2 else D["hasB"])
            q = D["meas"][m, k] / tr[m, k]
            h, e = np.histogram(np.clip(q, -3, 3), bins=12, range=(-3, 3))
            out["A2"][f"{nm}_IL{L}"] = {"edges": e.tolist(), "frac": (h / max(1, h.sum())).tolist(), "n": int(m.sum())}
            print(f"   {nm} IL{L} n {m.sum():6d}  frac in [-3..3] bins of 0.5: " + " ".join(f"{x:.2f}" for x in h / max(1, h.sum())))

    # ---- B: positions
    print("\n== B. position pulls (CPE - truth), clean, per layer x pT: published sig | v3 R table")
    v3 = json.load(open(Path(__file__).resolve().parents[1] / "refit_calibration" / "R_tables_tp.json"))
    Rv3 = F.apply_R(v3, D["sizeX"], D["sizeY"], tr[:, 2], tr[:, 3], sig)
    out["B"] = {}
    for k, nm in ((0, "u"), (1, "v")):
        pp = (D["meas"][:, k] - tr[:, k]) / sig[:, k]
        pr = (D["meas"][:, k] - tr[:, k]) / Rv3[:, k]
        for L in (1, 2, 3, 4):
            ml = D["clean"] & (D["layer"] == L)
            s1 = [CC.rs(pp[ml & (D["pt"] >= lo) & (D["pt"] < hi)])[0] for lo, hi in zip(PTB[:-1], PTB[1:])]
            s2 = [CC.rs(pr[ml & (D["pt"] >= lo) & (D["pt"] < hi)])[0] for lo, hi in zip(PTB[:-1], PTB[1:])]
            out["B"][f"{nm}_IL{L}"] = {"pub": s1, "Rv3": s2}
            print(f"   {nm} IL{L}: pub " + " ".join(f"{x:.2f}" for x in s1) + "   Rv3 " + " ".join(f"{x:.2f}" for x in s2))

    # ---- C: angle innovation vs the seed projection (reported C, then + v3 hybrid deficit)
    print("\n== C. angle residual vs the UN-UPDATED seed projection, clean: pull over sqrt(J C J^T + sigLUT^2)")
    S = np.einsum("nij,njk,nlk->nil", D["J"], D["C"], D["J"])
    out["C"] = {}
    for k, nm, has in ((2, "alpha", D["hasA"]), (3, "beta", D["hasB"])):
        p = D["res"][:, k] / np.sqrt(S[:, k, k] + sig[:, k] ** 2)
        tw = np.sqrt(S[:, k, k])
        for L in (1, 2, 3, 4):
            ml = D["clean"] & has & (D["layer"] == L)
            o = stats(p[ml])
            o["track_sig_med"] = float(np.median(tw[ml]))
            o["lut_sig_med"] = float(np.median(sig[ml, k]))
            out["C"][f"{nm}_IL{L}"] = o
            print(f"   {nm} IL{L}: {fmt(o)}  track angle sigma {o['track_sig_med']:.4f} vs LUT {o['lut_sig_med']:.3f}")

    # ---- D: training files vs clean files
    print("\n== D. f01/f02 (CNN-training events) vs f03-f10: clean alpha/beta pull MAD and cov2")
    out["D"] = {}
    for k, nm, has in ((2, "alpha", D["hasA"]), (3, "beta", D["hasB"])):
        pull = (D["meas"][:, k] - tr[:, k]) / sig[:, k]
        for L in (1, 2, 3, 4):
            r = {}
            for lab, fs in (("f01-02", CC.TRAIN_FILES), ("f03-10", CC.CLEAN_FILES)):
                m = D["clean"] & has & (D["layer"] == L) & np.isin(D["file"], fs)
                r[lab] = stats(pull[m], true=tr[m, k], meas=D["meas"][m, k])
            out["D"][f"{nm}_IL{L}"] = r
            print(f"   {nm} IL{L}: f01-02 {fmt(r['f01-02'])}\n             f03-10 {fmt(r['f03-10'])}")
    json.dump(out, open(OUTJ, "w"), indent=1, default=float)
    print(f"\nwrote {OUTJ}")


if __name__ == "__main__":
    main()
