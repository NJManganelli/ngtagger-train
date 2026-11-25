"""Evaluation of the track MVAs_BRGBL (BRGBL_MVA_PLAN.md, sections 6-7).

  python -B brgbl_eval.py [--detector AAAA] [--quant none] [--ranker rkmx_out_d3_n50c] [--variant alpha_beta]
  -> OUTB/eval_BRGBL_<tag>.json, OUTB/tables_BRGBL_<tag>.md

- Trial choice per size and stage (float, qat8): non-finite failed, outlying above the median + 0.05 (joint loss), the
  best by validation loss; the separate correction networks: + 0.02 on their loss.
- Six outputs_BRGBL against trees_BRGBL: per window, the information of the five widths (joint_heads.Problem from the
  training tracks of the window; constant's loss minus the model's, nats per track) and the start-radius loss
  (standard_retrain_start.track_loss, cumulative form); the clean output is the trees' in both. Paired event bootstrap,
  200 resamples (seed 20261124), the same for both models. Not worse = none of the 11 worse beyond 2 paired errors.
- Five corrections against the fit alone: reg_eval.compare / verdict (core, 95 % width, RMS, median; paired bootstrap
  of the events, seed 7). Pass = no parameter's core worse in any class beyond 2 errors and at least one improved.
- A size passes if both hold. Declared pick: the smallest size passing on VALIDATION (TTbar 8 + H->tautau 4). Every
  size's test verdict is reported (test: TTbar 9, 10 + H->tautau 5).
- In-sample chain: own-cluster rates and fit cores on the training, validation and test files; the trees' information
  and the width-pull calibration on training against validation tracks.
- Output word (192-bit allocation): information lost by the MVA outputs at their allocated widths (clean logit 6 bits,
  widths 7, start logits 5; uniform steps between the 0.1 and 99.9 % points: the trees' on the training tracks, the
  network's on the validation tracks), and the corrected parameters at their fields.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

import numpy as np

import brgbl_inputs as BI
import reg_data as RD
import reg_eval as RE
import snet
from reg_word import FIELDS, quantize, widths

NBOOT = 200
HN = ("clean", "d0", "z0", "tanL", "1/R", "φ0")
PN = ("d0", "z0", "1/R", "φ0", "tanL")
CLS = ("prompt", "b/c daughters", "displaced")


def boot_weights(ev, seed=20261124):
    uev, inv = np.unique(ev, return_inverse=True)
    rng = np.random.default_rng(seed)
    W = np.vstack([np.ones(len(uev))] + [rng.multinomial(len(uev), np.full(len(uev), 1 / len(uev))) for _ in range(NBOOT)])
    return W.astype(float), inv


def boot_ratio(v, c, inv, W):
    """sum v / sum c over the events, per resample: v, c (n, k)."""
    ne = W.shape[1]
    sv = np.stack([np.bincount(inv, weights=v[:, j], minlength=ne) for j in range(v.shape[1])], 1)
    sc = np.stack([np.bincount(inv, weights=c[:, j], minlength=ne) for j in range(c.shape[1])], 1)
    return (W @ sv) / np.maximum(W @ sc, 1e-30)


def ve(a):
    return float(a[0]), float(np.nanstd(a[1:]))


class Six:
    def __init__(self, Z, J, SRS):
        self.Z, self.J, self.SRS = Z, J, SRS
        y, R, tr = Z["y_clean"].astype(np.float64), Z["R"], Z["role"] == "train"
        self.win = Z["win"].astype(int)
        self.P = [J.Problem(y, R, np.flatnonzero(tr & (self.win == w))) for w in (0, 1)]
        self.T = {k: Z[k] for k in ("x_R", "x_r1", "x_r_prod", "x_t")}

    def info_rows(self, F, idx):
        """Per track of idx: (base loss - model loss) per head, NaN-free, and the count (1 where it applies)."""
        v, c = np.zeros((len(idx), 6)), np.zeros((len(idx), 6))
        for w in (0, 1):
            m = self.win[idx] == w
            if not m.any():
                continue
            P, ii = self.P[w], idx[m]
            Lm = P.track_losses(np.asarray(F[m], np.float64), ii)
            Lb = P.track_losses(np.tile(P.base, (len(ii), 1)), ii)
            d = Lb - Lm
            ok = np.isfinite(d)
            v[m], c[m] = np.where(ok, d, 0.0), ok.astype(float)
        return v, c

    def compare(self, F_net, S_net, F_tree, S_tree, idx, ev):
        W, inv = boot_weights(ev[idx])
        out = {}
        for w, wn in ((0, "prompt"), (1, "displaced")):
            m = self.win[idx] == w
            sub = idx[m]
            Wm, invm = boot_weights(ev[sub])
            vn, cn = self.info_rows(F_net[m], sub)
            vt, ct = self.info_rows(F_tree[m], sub)
            In, It = boot_ratio(vn, cn, invm, Wm), boot_ratio(vt, ct, invm, Wm)
            out[wn] = {HN[j]: {"net": ve(In[:, j]), "trees": ve(It[:, j]), "net minus trees": ve(In[:, j] - It[:, j])} for j in range(6)}
        ln, cn = self.SRS.track_loss("cumulative", self.T, idx, S_net)
        lt, ct = self.SRS.track_loss("cumulative", self.T, idx, S_tree)
        okn, okt = np.isfinite(ln), np.isfinite(lt)
        Ln = boot_ratio(np.where(okn, ln, 0)[:, None], np.where(okn, cn, 0)[:, None], inv, W)[:, 0]
        Lt = boot_ratio(np.where(okt, lt, 0)[:, None], np.where(okt, ct, 0)[:, None], inv, W)[:, 0]
        out["start"] = {"net": ve(Ln), "trees": ve(Lt), "gain (trees minus net)": ve(Lt - Ln)}
        worse, better = [], []
        for wn in ("prompt", "displaced"):
            for h in HN[1:]:
                v, e = out[wn][h]["net minus trees"]
                (worse if v < -2 * e else better if v > 2 * e else []).append(f"{h} {wn}")
        v, e = out["start"]["gain (trees minus net)"]
        (worse if v < -2 * e else better if v > 2 * e else []).append("start")
        out["verdict"] = {"worse": worse, "better": better, "not_worse": not worse}
        return out


def five(fit, cor, truth, ev):
    cmp = RE.compare({"fit alone": fit, "corrected": cor}, truth, ev, ["fit alone", "corrected"])
    v = RE.verdict(cmp, "fit alone", "corrected")
    worse = [f"{p} {c}" for p in PN for c in v[p]["worse"]]
    improved = [p for p in PN if v[p]["improved"]]
    return {"metrics": cmp, "verdict": v, "pass": (not worse) and bool(improved), "worse": worse, "improved": improved}


def runs_of(pattern):
    return sorted(r for r in glob.glob(pattern) if not r.endswith("_dry") and os.path.exists(os.path.join(r, "record.json")))


def quant_info_loss(F, Fq, P, idx, j):
    a = P.info(np.asarray(F, np.float64), idx)[j]
    b = P.info(np.asarray(Fq, np.float64), idx)[j]
    return float(a), float(b - a)


def uq(x, lo, hi, bits):
    step = (hi - lo) / 2 ** bits
    k = np.clip(np.floor((x - lo) / step), 0, 2 ** bits - 1)
    return lo + (k + 0.5) * step


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--variant", default="alpha_beta")
    a = ap.parse_args()
    C, J, SR, SRS, D = snet.tree_modules()
    tag = f"{a.variant}_{a.detector}_{a.quant}_{a.ranker}_BRGBL"
    Z = np.load(BI.cache_path(a.detector, a.quant, a.ranker))
    Z = {k: Z[k] for k in Z.files if not k.startswith("X_")}
    role, ev, truth, fit, sample = Z["role"], Z["ev"], Z["truth"], Z["fit"], Z["sample"]
    te, va, trn = np.flatnonzero(role == "test"), np.flatnonzero(role == "val"), np.flatnonzero(role == "train")
    Ft = np.load(os.path.join(BI.OUTB, "trees", f"six_{tag}", "six.npz"))["F"].astype(np.float64)
    St = np.load(os.path.join(BI.OUTB, "trees", f"start_{tag}", "start.npz"))
    St_S, St_S1 = St["S"].astype(np.float64), St["S1"].astype(np.float64)
    six = Six(Z, J, SRS)
    res = {"tracks": "BRGBL", "tag": tag, "sizes": {}, "separate": {}}
    # ---------------------------------------------------------------- the joint network, per size and stage
    configs = [(str(z), f"net11_s{z}") for z in (1500, 3000, 6000)] + \
        [(f"F1k16 1500", "net11_F1k16_s1500"), (f"F1k32 1500", "net11_F1k32_s1500"), (f"F2k16 1500", "net11_F2k16_s1500")] + \
        [(f"F1k16 {z}", f"net11_F1k16_s{z}") for z in (3000, 6000)] + [(f"F2k16 {z}", f"net11_F2k16_s{z}") for z in (3000, 6000)] + \
        [(f"F2dk16 {z}", f"net11_F2dk16_s{z}") for z in (1500, 3000)] + [("six-only 1500", "net6_s1500")]
    for size, prefix in configs:
        runs = runs_of(os.path.join(BI.OUTB, "models", f"{prefix}_{a.variant}_{a.detector}_{a.quant}_{a.ranker}_BRGBL_seed*"))
        if not runs:
            continue
        rs = {}
        for st in ("float", "qat8"):
            run, rec, vals, keep = RE.choose(runs, st, 0.05)
            Pz = np.load(os.path.join(run, "preds.npz"))
            e = {"trial": os.path.basename(run), "trial_vals": vals, "kept": keep, "mults": rec["mults"],
                 "mults_corrections": rec["mults_corrections"]}
            for part, idx in (("val", va), ("test", te)):
                assert np.array_equal(Pz["va" if part == "val" else "te"], idx)
                k = "va" if part == "val" else "te"
                F = Pz[f"{st}_{k}_F6"].astype(np.float64).copy()
                F[:, 0] = Ft[idx, 0]                              # the clean output: the trees_BRGBL
                sx = six.compare(F, Pz[f"{st}_{k}_S"].astype(np.float64), Ft[idx], St_S[idx], idx, ev)
                cor = fit[idx] + Pz[f"{st}_{k}_REG"] / RD.UNIT
                fv = {}
                subs = {"combined": np.ones(len(idx), bool)}
                if part == "test":
                    subs = {"TTbar 9, 10": sample[idx] == 0, "H->tautau 5": sample[idx] == 1, "combined": np.ones(len(idx), bool)}
                for sn, m in subs.items():
                    fv[sn] = five(fit[idx][m], cor[m], truth[idx][m], ev[idx][m])
                prim = fv["TTbar 9, 10"] if part == "test" else fv["combined"]
                e[part] = {"six": sx, "five": fv, "pass": bool(sx["verdict"]["not_worse"] and prim["pass"])}
            rs[st] = e
            print(size, st, os.path.basename(run), "val pass", e["val"]["pass"], "test pass", e["test"]["pass"],
                  "six val", e["val"]["six"]["verdict"], "six test", e["test"]["six"]["verdict"],
                  "five test improved", e["test"]["five"]["TTbar 9, 10"]["improved"], "worse", e["test"]["five"]["TTbar 9, 10"]["worse"], flush=True)
        res["sizes"][str(size)] = rs
    passing = [int(s) for s, r in res["sizes"].items() if s.isdigit() and r.get("qat8", {}).get("val", {}).get("pass")]
    res["declared_pick_8bit"] = min(passing) if passing else None
    fu = {s: r["qat8"]["mults"]["dense"] for s, r in res["sizes"].items() if s.startswith("F") and r.get("qat8", {}).get("val", {}).get("pass")}
    res["follow_up_pick_8bit"] = min(fu, key=fu.get) if fu else None
    # ---------------------------------------------------------------- the separate correction networks (same tracks)
    for cfg in ("brgbl_sep_h16x16_ang1_hub1_A_inner3x3_d3_BRGBL", "brgbl_sep_h32x16_ang0_hub1_A_inner3x3_d3_BRGBL"):
        runs = runs_of(os.path.join(BI.OUTB, "models_sep", cfg + "_seed*"))
        if not runs:
            continue
        rs = {}
        for st in ("float", "qat8"):
            run, rec, vals, keep = RE.choose(runs, st, 0.02)
            Pz = np.load(os.path.join(run, "preds.npz"))
            assert np.array_equal(Pz["te"], te) and np.array_equal(Pz["va"], va)
            e = {"trial": os.path.basename(run), "trial_vals": vals, "kept": keep, "mults": rec["mults"]}
            for part, idx, k in (("val", va, "va"), ("test", te, "te")):
                cor = fit[idx] + Pz[f"{st}_{k}"] / RD.UNIT
                subs = {"combined": np.ones(len(idx), bool)} if part == "val" else \
                    {"TTbar 9, 10": sample[idx] == 0, "H->tautau 5": sample[idx] == 1, "combined": np.ones(len(idx), bool)}
                e[part] = {sn: five(fit[idx][m], cor[m], truth[idx][m], ev[idx][m]) for sn, m in subs.items()}
            rs[st] = e
        res["separate"][cfg] = rs
    # ---------------------------------------------------------------- in-sample chain (accept and quantify)
    cls = RE.classes(truth)
    ins = {}
    for rn, idx in (("train", trn), ("val", va), ("test", te)):
        m = np.zeros(len(role), bool)
        m[idx] = True
        mt = m & (truth[:, 0] > 0)
        il1 = mt & Z["has_own"][:, 0]
        r = RE.resid(fit, truth)
        ins[rn] = {"own IL1 cluster kept (share of matched tracks with an own IL1 cluster)": float(Z["own_used"][il1, 0].mean()),
                   "prompt z0 core": RD.core(r[m & cls["prompt"], 1]), "b/c d0 core": RD.core(r[m & cls["b/c daughters"], 0]),
                   "displaced d0 core": RD.core(r[m & cls["displaced"], 0]), "prompt 1/R core": RD.core(r[m & cls["prompt"], 2])}
        tri = {}
        for w, wn in ((0, "prompt"), (1, "displaced")):
            ii = idx[six.win[idx] == w]
            tri[wn] = {"trees_BRGBL information per head": six.P[w].info(Ft[ii], ii).tolist()}
            pulls = []
            for j in range(5):
                ok = np.isfinite(Z["R"][ii, j])
                pulls.append(RD.core(Z["R"][ii[ok], j] / np.exp(Ft[ii[ok], 1 + j])))
            tri[wn]["width pull core (residual / sigma_hat), d0 z0 tanL 1/R phi"] = pulls
        ins[rn]["trees"] = tri
    res["in_sample"] = ins
    # ---------------------------------------------------------------- output word, for the declared pick (else 1500)
    pick = res["declared_pick_8bit"] or res["follow_up_pick_8bit"] or 1500
    if str(pick) in res["sizes"]:
        run = os.path.join(BI.OUTB, "models", res["sizes"][str(pick)]["qat8"]["trial"])
        Pz = np.load(os.path.join(run, "preds.npz"))
        Fv, Fte = Pz["qat8_va_F6"].astype(np.float64), Pz["qat8_te_F6"].astype(np.float64)
        wd = {"pick": pick, "fields": {}}
        for j, h, bits in ((0, "clean (trees_BRGBL)", 6), (1, "d0 width", 7), (2, "z0 width", 7), (3, "tanL width", 7),
                           (4, "1/R width", 7), (5, "φ0 width", 7)):
            src_tr, src_te = (Ft[trn, 0], Ft[te, 0]) if j == 0 else (Fv[:, j], Fte[:, j])
            lo, hi = np.quantile(src_tr, [0.001, 0.999])
            o = {}
            for w, wn in ((0, "prompt"), (1, "displaced")):
                m = six.win[te] == w
                F = Fte[m].copy()
                F[:, 0] = Ft[te[m], 0]
                Fq = F.copy()
                Fq[:, j] = uq(F[:, j], lo, hi, bits)
                o[wn] = quant_info_loss(F, Fq, six.P[w], te[m], j)
            wd["fields"][h] = {"bits": bits, "range": [float(lo), float(hi)], "information and change (prompt, displaced)": o}
        T = six.T
        lab_thr = {"start beyond 0.01 cm": 0, "start beyond 0.1 cm": 2}
        Sv, Ste, S1v, S1te = Pz["qat8_va_S"], Pz["qat8_te_S"], Pz["qat8_va_S1"], Pz["qat8_te_S1"]
        lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))           # noqa: E731
        has = np.isfinite(T["x_t"][te])
        for h, (pv, pt_, thr) in {"start beyond 0.01 cm": (Sv[:, 0], Ste[:, 0], T["x_R"][te, 0]),
                                  "start beyond 0.1 cm": (Sv[:, 2], Ste[:, 2], T["x_R"][te, 2]),
                                  "start beyond the first crossing": (S1v, S1te, np.where(np.isfinite(T["x_r1"][te]), T["x_r1"][te], 60.0))}.items():
            L = lg(pv.astype(np.float64))
            lo, hi = np.quantile(L[np.isfinite(L)], [0.001, 0.999])
            yb = (np.nan_to_num(T["x_r_prod"][te], nan=-1) > thr)[has]
            p = 1 / (1 + np.exp(-lg(pt_.astype(np.float64))[has]))
            pq = 1 / (1 + np.exp(-uq(lg(pt_.astype(np.float64))[has], lo, hi, 5)))
            ll = lambda q: -np.mean(yb * np.log(np.clip(q, 1e-9, 1)) + (1 - yb) * np.log(np.clip(1 - q, 1e-9, 1)))   # noqa: E731
            p0 = yb.mean()
            i0 = ll(np.full(len(yb), p0)) - ll(p)
            wd["fields"][h] = {"bits": 5, "range": [float(lo), float(hi)], "information": float(i0), "change": float(ll(p) - ll(pq))}
        del lab_thr
        cor = fit[te] + Pz["qat8_te_REG"] / RD.UNIT
        pw = {}
        for en, est in (("fit alone", fit[te]), ("corrected", cor)):
            o = {}
            for j, p in enumerate(PN):
                bits, rng = FIELDS[p]
                beyond = float(np.mean(np.abs(est[:, j]) > rng)) if p != "φ0" else None
                ch = {}
                for c in CLS:
                    m = RE.classes(truth[te])[c]
                    c0, w0 = widths(RE.resid(est[m], truth[te][m])[:, j])
                    dc, dw = [], []
                    for k in range(8):
                        e2 = est[m].copy()
                        e2[:, j] = quantize(est[m][:, j], bits, rng, k / 8, clamp=(p != "φ0"))
                        c1, w1 = widths(RE.resid(e2, truth[te][m])[:, j])
                        dc.append(c1 / c0 - 1), dw.append(w1 / w0 - 1)
                    ch[c] = (float(np.mean(dc)), float(np.mean(dw)))
                o[p] = {"beyond_range": beyond, "core_and_w95_change": ch}
            pw[en] = o
        wd["parameters"] = pw
        res["word"] = wd
    json.dump(res, open(os.path.join(BI.OUTB, f"eval_{tag}.json"), "w"), indent=1, default=float)
    print("declared pick (8 bits, validation):", res["declared_pick_8bit"], "follow-up pick:", res["follow_up_pick_8bit"])


if __name__ == "__main__":
    main()
