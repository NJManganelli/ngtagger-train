"""Tables of standard_retrain.py: per detector scenario, window and head, the metrics of every model on that scenario's
test tracks, the paired event-bootstrap errors of the comparisons, the seed spread, the input-group gains and the tree
sizes.

  TAGGER_SP_COLLECTION=prompt python standard_retrain_report.py --out DIR      -> DIR/results.json, DIR/tables.md

Per head: information (nats per track: the scenario's constant's loss minus the model's, on its test tracks), the width
W = exp(L - 1/2) of the width heads (in the head's unit), 1-sigma coverage; for the clean head AUC and the efficiency of
clean tracks at 10 % and 1 % of non-clean tracks kept. Errors: 200 resamples of the scenario's test events, the same
resamples for every model, so a difference between two models carries its paired error. Seed spread: SD over the 20
trials of the test information.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_heads as J          # noqa: E402
import standard_retrain as SR    # noqa: E402

N_BOOT = 200
HEADS = [h for h, _, _ in J.head_list()]
FAKE = (0.10, 0.01)
D0_BINS = ((0.0, 0.01), (0.01, 0.1), (0.1, np.inf))


def groups(name):
    """Input group of an input name (for the gain tables)."""
    if name in ("inv_pt", "tanL", "abs_eta", "nStubs", "nmiss_interior", "chi2XYRed", "chi2ZRed", "chi2BendRed", "trkMVA1"):
        return "OT track"
    if name.startswith("sig_kf_"):
        return "OT fit errors"
    if name in ("r_inv_pt", "r_tanL", "dz0_refit", "dtanl_refit", "dinvpt_refit"):
        return "refitted track"
    if name in ("spixRefitPerformed", "spixAnyWindowTruncated", "spixNCrossings", "spixNAcceptedHits", "spixMaxWindowMult",
                "spixLayerHitMask"):
        return "refit counts and flags"
    if name.startswith("spixChi2Inc"):
        return "chi2 totals"
    if name == "lnSvSigma2Sum":
        return "running sum ln(Sv/sigma^2)"
    if name.startswith("final_var_"):
        return "final covariance (variances)"
    if name.endswith("_exists") or name.endswith("_delivered"):
        return "scenario flags"
    if name[:3] in SR.SURFS:
        return "per surface: " + name[4:].replace("schi2", "signed chi2 ")
    return "other (removed from the new list)"


class Scenario:
    """Targets, windows, evaluation Problems, test tracks and bootstrap weights of one detector scenario."""

    def __init__(self, s):
        T = SR.load(s)
        self.y, self.R, _, self.W, self.P = SR.scenario_problem(T)
        self.test, self.key, self.tpd0 = T["_test"], T["_key"], np.abs(T["b_tp_d0"])
        self.ite, self.inv, self.w = {}, {}, {}
        rng = np.random.default_rng(20261121)
        for wn, m in self.W.items():
            ite = np.flatnonzero(m & self.test)
            ev, inv = np.unique(self.key[ite], return_inverse=True)
            self.ite[wn], self.inv[wn] = ite, inv
            self.w[wn] = np.vstack([np.ones(len(ev))] + [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev)))
                                                         for _ in range(N_BOOT)]).astype(float)   # row 0: the sample

    def metrics(self, wn, F):
        """(1 + N_BOOT, metric) arrays: info per head, W and coverage per width head, AUC and efficiencies (clean)."""
        P, ite, inv, Wt = self.P[wn], self.ite[wn], self.inv[wn], self.w[wn]
        L = P.track_losses(F, ite)
        L0 = P.track_losses(np.tile(P.base, (len(ite), 1)), ite)
        ne = Wt.shape[1]
        ev_sum = lambda x: np.bincount(inv, weights=np.nan_to_num(x), minlength=ne)          # noqa: E731
        out = {}
        for k, h in enumerate(HEADS):
            ok = np.isfinite(L[:, k])
            c = Wt @ ev_sum(ok.astype(float))
            out[f"{h}/info"] = (Wt @ ev_sum(np.where(ok, L0[:, k], 0)) - Wt @ ev_sum(np.where(ok, L[:, k], 0))) / c
            if k == 0:
                continue
            out[f"{h}/W"] = np.exp(Wt @ ev_sum(np.where(ok, L[:, k], 0)) / c - 0.5)
            r = P.resid(F, ite, J.head_list()[k][2])
            out[f"{h}/coverage"] = Wt @ ev_sum(np.where(ok, np.abs(r) < np.exp(F[:, k]), 0).astype(float)) / c
        from sklearn.metrics import roc_auc_score
        y = self.y[ite]
        tw = Wt[:, inv]
        out["clean/auc"] = np.array([roc_auc_score(y, F[:, 0], sample_weight=t) for t in tw])
        order = np.argsort(-F[:, 0])
        yo = y[order]
        for fr in FAKE:
            eff = []
            for t in tw:
                to = t[order]
                fk = np.cumsum(to * (1 - yo)) / max((to * (1 - yo)).sum(), 1e-30)
                cut = np.searchsorted(fk, fr, side="right")
                eff.append((to * yo)[:cut].sum() / max((to * yo).sum(), 1e-30))
            out[f"clean/eff_at_{int(fr * 100)}pct_fake"] = np.array(eff)
        # clean tracks kept at the 10 % non-clean working point, by |d0| of their particle (the displaced-track check)
        ad = self.tpd0[ite]
        for lo, hi in D0_BINS:
            sel = (y > 0) & (ad >= lo) & (ad < hi)
            eff = []
            for t in tw:
                to = t[order]
                fk = np.cumsum(to * (1 - yo)) / max((to * (1 - yo)).sum(), 1e-30)
                keep = np.zeros(len(ite), bool)
                keep[order[:np.searchsorted(fk, 0.10, side="right")]] = True
                eff.append((t * (sel & keep)).sum() / max((t * sel).sum(), 1e-30))
            out[f"clean/eff10_d0_{lo}_{hi}"] = np.array(eff)
        out["_L"] = L                                       # per-track losses (the single-track robustness check)
        out["_n_clean_by_d0"] = {f"{lo}_{hi}": int(((y > 0) & (ad >= lo) & (ad < hi)).sum()) for lo, hi in D0_BINS}
        return out


def val_err(a):
    return float(a[0]), float(np.std(a[1:]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    models = {p.name: json.load(open(p / "record.json")) for p in sorted((SR.ROOT / "models").iterdir()) if (p / "record.json").exists()}
    res = {"models": {}, "comparisons": {}, "gains": {}, "nodes": {}, "seed_sd": {}}
    M = {}
    for s in SR.SCENS:
        S = Scenario(s)
        for mname, rec in models.items():
            for bs, v in rec["blocks"]:
                if bs != s:
                    continue
                for wn in ("prompt", "displaced"):
                    F = np.load(SR.ROOT / "models" / mname / f"test_{s}_{v}_{wn}.npy").astype(np.float64)
                    M[(mname, s, v, wn)] = S.metrics(wn, F)
                    tr = rec["windows"][wn]["trials"]
                    ti = np.array([t["info_test"][f"{s}/{v}"] for t in tr.values() if not t["failed"]])
                    res["seed_sd"][f"{mname}|{s}|{v}|{wn}"] = ti.std(0).tolist()
        del S
    for key, m in M.items():
        res["models"]["|".join(key)] = {k: val_err(x) for k, x in m.items() if not k.startswith("_")}
        res["models"]["|".join(key)]["n_clean_by_d0"] = m["_n_clean_by_d0"]

    def compare(name, A, B):
        """B - A per metric, with the paired error; per head also the share of the change carried by the single test
        track with the largest loss change, and the change without that track."""
        if A in M and B in M:
            d = {k: val_err(M[B][k] - M[A][k]) for k in M[A] if k in M[B] and not k.startswith("_")}
            for j, h in enumerate(HEADS):
                dl = M[A]["_L"][:, j] - M[B]["_L"][:, j]             # positive: B better
                ok = np.isfinite(dl)
                dl = dl[ok]
                top = int(np.argmax(np.abs(dl)))
                d[f"{h}/top_track_share"] = float(dl[top] / dl.sum()) if dl.sum() else 0.0
                d[f"{h}/info_without_top_track"] = float((dl.sum() - dl[top]) / max(len(dl) - 1, 1))
            res["comparisons"].setdefault(name, {})["|".join(B) + " - " + "|".join(A)] = d

    for s in SR.SCENS:
        for wn in ("prompt", "displaced"):
            for v in SR.VARIANTS:
                compare("new_vs_old38", (f"old38_{s}", s, "old38", wn), (f"new_{v}_{s}", s, v, wn))
                compare("variant_vs_none", (f"new_none_{s}", s, "none", wn), (f"new_{v}_{s}", s, v, wn))
                compare("pooled_all_vs_dedicated", (f"new_{v}_{s}", s, v, wn), ("pooled_all", s, v, wn))
                compare("pooled_all_3x_vs_dedicated", (f"new_{v}_{s}", s, v, wn), ("pooled_all_3x", s, v, wn))
                compare("dedicated_3x_vs_dedicated", (f"new_{v}_{s}", s, v, wn), (f"new_{v}_{s}_3x", s, v, wn))
            compare("geo_crossings_vs_main", (f"new_alpha_beta_{s}", s, "alpha_beta", wn), (f"geo_alpha_beta_{s}", s, "alpha_beta", wn))
            compare("pooled_scen_vs_dedicated", (f"new_alpha_beta_{s}", s, "alpha_beta", wn), ("pooled_scen", s, "alpha_beta", wn))
            compare("pooled_scen_3x_vs_dedicated", (f"new_alpha_beta_{s}", s, "alpha_beta", wn), ("pooled_scen_3x", s, "alpha_beta", wn))
            compare("pooled_all_vs_pooled_scen", ("pooled_scen", s, "alpha_beta", wn), ("pooled_all", s, "alpha_beta", wn))
            # the final list (new list + the five final variances)
            for v in SR.VARIANTS:
                compare("final_vs_old38", (f"old38_{s}", s, "old38", wn), (f"final_{v}_{s}", s, v, wn))
                compare("final_vs_new", (f"new_{v}_{s}", s, v, wn), (f"final_{v}_{s}", s, v, wn))
                compare("final_variant_vs_none", (f"final_none_{s}", s, "none", wn), (f"final_{v}_{s}", s, v, wn))
                compare("pooled_final_all_vs_final", (f"final_{v}_{s}", s, v, wn), ("pooled_final_all", s, v, wn))
            ab = (f"final_alpha_beta_{s}", s, "alpha_beta", wn)
            compare("final_d0var_effect", (f"final_nod0var_alpha_beta_{s}", s, "alpha_beta", wn), ab)
            compare("final_3x_vs_final", ab, (f"final_alpha_beta_{s}_3x", s, "alpha_beta", wn))
            compare("pooled_final_scen_vs_final", ab, ("pooled_final_scen", s, "alpha_beta", wn))
            compare("pooled_final_scen_3x_vs_final", ab, ("pooled_final_scen_3x", s, "alpha_beta", wn))
            compare("pooled_final_scen_3x_vs_final_3x", (f"final_alpha_beta_{s}_3x", s, "alpha_beta", wn), ("pooled_final_scen_3x", s, "alpha_beta", wn))
            compare("pooled_final_all_vs_pooled_final_scen", ("pooled_final_scen", s, "alpha_beta", wn), ("pooled_final_all", s, "alpha_beta", wn))
    for mname, rec in models.items():
        for wn, e in rec["windows"].items():
            res["nodes"][f"{mname}|{wn}"] = dict(e["nodes"], depth=rec["depth"], rounds=rec["rounds"], inputs=rec["n_inputs"])
            g = {}
            for h, d in e["gains"].items():
                tot = sum(d.values())
                gg = {}
                for n, v in d.items():
                    gg[groups(n)] = gg.get(groups(n), 0.0) + v / tot
                per_surface = {}
                for n, v in d.items():
                    if n[:3] in SR.SURFS:
                        per_surface[n] = v / tot
                g[h] = {"groups": gg, "per_surface_inputs": per_surface}
            res["gains"][f"{mname}|{wn}"] = g
    json.dump(res, open(Path(a.out) / "results.json", "w"), indent=1)
    tables(res, Path(a.out) / "tables.md")
    tables_final(res, Path(a.out) / "tables_final.md")
    print("models", len(models), "evaluations", len(M))


# ---------------------------------------------------------------- tables
def fmt(ve, d=3, sign=False):
    v, e = ve
    return f"{v:+.{d}f} ± {e:.{d}f}" if sign else f"{v:.{d}f} ± {e:.{d}f}"


def verdict(ve):
    v, e = ve
    return "matches" if abs(v) <= 2 * e else ("beats" if v > 0 else "loses")


def tables(res, path):
    R, Cm = res["models"], res["comparisons"]
    W = ("prompt", "displaced")
    L = []
    hdr = "| scenario | window | " + " | ".join(HEADS) + " |"
    sep = "|" + "---|" * (len(HEADS) + 2)
    L += ["## 1. New list (both angles) against the 38 inputs: change of test information, nats per track", "",
          "Positive: the new list carries more information. Error: paired event bootstrap.", "", hdr, sep]
    for s in SR.SCENS:
        for wn in W:
            c = Cm.get("new_vs_old38", {}).get(f"new_alpha_beta_{s}|{s}|alpha_beta|{wn} - old38_{s}|{s}|old38|{wn}")
            if c:
                L.append(f"| {s} | {wn} | " + " | ".join(fmt(c[f"{h}/info"], sign=True) + ("" if abs(c[f"{h}/info"][0]) <= 2 * c[f"{h}/info"][1] else " *") for h in HEADS) + " |")
    L += ["", "*: beyond 2 paired errors.", ""]
    L += ["## 2. Test information per model, nats per track (error: event bootstrap)", "",
          "| scenario | window | model | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 3)]
    for s in SR.SCENS:
        for wn in W:
            for m, v in [(f"old38_{s}", "old38")] + [(f"new_{v}_{s}", v) for v in SR.VARIANTS] + \
                        [("pooled_scen", "alpha_beta")] + [("pooled_all", v) for v in SR.VARIANTS]:
                k = f"{m}|{s}|{v}|{wn}"
                if k in R:
                    lab = {"old38": "38 inputs"}.get(v, f"new, {v.replace('_', '+')}") if not m.startswith("pooled") else \
                          f"{m.replace('_', ' ')}, {v.replace('_', '+')}"
                    L.append(f"| {s} | {wn} | {lab} | " + " | ".join(fmt(R[k][f"{h}/info"]) for h in HEADS) + " |")
    L += ["", "## 3. Angle variants against no angles: change of test information (paired)", "", hdr.replace("| window |", "| window | variant |"),
          "|" + "---|" * (len(HEADS) + 3)]
    for s in SR.SCENS:
        for wn in W:
            for v in ("alpha", "beta", "alpha_beta"):
                c = Cm.get("variant_vs_none", {}).get(f"new_{v}_{s}|{s}|{v}|{wn} - new_none_{s}|{s}|none|{wn}")
                if c:
                    L.append(f"| {s} | {wn} | {v.replace('_', '+')} | " + " | ".join(fmt(c[f"{h}/info"], sign=True) for h in HEADS) + " |")
    L += ["", "## 4. Clean head: AUC and efficiency of clean tracks at 10 % / 1 % of non-clean tracks kept", "",
          "| scenario | window | model | AUC | eff. at 10 % | eff. at 1 % |", "|---|---|---|---|---|---|"]
    for s in SR.SCENS:
        for wn in W:
            for m, v in [(f"old38_{s}", "old38")] + [(f"new_{v}_{s}", v) for v in SR.VARIANTS] + [("pooled_scen", "alpha_beta"), ("pooled_all", "alpha_beta")]:
                k = f"{m}|{s}|{v}|{wn}"
                if k in R:
                    L.append(f"| {s} | {wn} | {m if m.startswith('pooled') else v} | {fmt(R[k]['clean/auc'], 4)} | "
                             f"{fmt(R[k]['clean/eff_at_10pct_fake'])} | {fmt(R[k]['clean/eff_at_1pct_fake'])} |")
    L += ["", "## 5. Width heads: W (head unit) and 1-sigma coverage", "",
          "| scenario | window | model | " + " | ".join(f"{h} W / cov." for h in HEADS[1:]) + " |", "|" + "---|" * (len(HEADS) + 2)]
    for s in SR.SCENS:
        for wn in W:
            for m, v in [(f"old38_{s}", "old38")] + [(f"new_{v}_{s}", v) for v in SR.VARIANTS]:
                k = f"{m}|{s}|{v}|{wn}"
                if k in R:
                    L.append(f"| {s} | {wn} | {v} | " + " | ".join(f"{R[k][f'{h}/W'][0]:.1f} / {R[k][f'{h}/coverage'][0]:.3f}" for h in HEADS[1:]) + " |")
    for name, title in (("geo_crossings_vs_main", "Crossed flags of tracks without an attached cluster: geometric against the nano's (none)"),
                        ("pooled_scen_vs_dedicated", "One model for all detector scenarios (both angles) against the dedicated ones"),
                        ("pooled_all_vs_dedicated", "One model for all detector scenarios and angle variants against the dedicated ones"),
                        ("pooled_all_vs_pooled_scen", "The scenario-and-angle model against the scenario model (both angles)"),
                        ("pooled_scen_3x_vs_dedicated", "The scenario model at 3x tree budget against the dedicated ones"),
                        ("pooled_all_3x_vs_dedicated", "The scenario-and-angle model at 3x against the dedicated ones"),
                        ("dedicated_3x_vs_dedicated", "Dedicated models at 3x against 1x")):
        if name not in Cm:
            continue
        L += ["", f"## {title} (change of test information, paired; verdict within / beyond 2 errors)", "",
              "| comparison | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 1)]
        for k, c in Cm[name].items():
            b = k.split(" - ")[0].split("|")
            L.append(f"| {b[1]} {b[3]} {b[2].replace('_', '+')} | " + " | ".join(f"{fmt(c[f'{h}/info'], sign=True)} {verdict(c[f'{h}/info'])}" for h in HEADS) + " |")
    L += ["", "## Seed spread: SD over the 20 trials of the test information", "",
          "| model | scenario | variant | window | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 4)]
    for k, v in res["seed_sd"].items():
        m, s, var, wn = k.split("|")
        if m.startswith(("old38", "new_alpha_beta", "pooled")) and (not m.startswith("pooled_all") or var == "alpha_beta"):
            L.append(f"| {m} | {s} | {var} | {wn} | " + " | ".join(f"{x:.4f}" for x in v) + " |")
    L += ["", "## Gain per input group (fraction of each head's total gain, best trial)", ""]
    for key, g in res["gains"].items():
        m, wn = key.split("|")
        if not (m.startswith("new_alpha_beta") or m.startswith("old38") or m.startswith("pooled")):
            continue
        grp = sorted({x for h in g.values() for x in h["groups"]})
        L += [f"**{m}, {wn}**", "", "| group | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 1)]
        for x in grp:
            L.append(f"| {x} | " + " | ".join(f"{g[h]['groups'].get(x, 0):.3f}" for h in HEADS) + " |")
        L.append("")
    L += ["## Per-surface inputs the trees use: gain fraction, summed over the six heads / 6 (new list, both angles)", ""]
    for s in SR.SCENS:
        for wn in W:
            key = f"new_alpha_beta_{s}|{wn}"
            if key not in res["gains"]:
                continue
            g = res["gains"][key]
            kinds = ("crossed", "attached", "schi2X", "schi2Y", "schi2Alpha", "schi2Beta")
            L += [f"**{s}, {wn}**", "", "| surface | " + " | ".join(kinds) + " |", "|" + "---|" * (len(kinds) + 1)]
            for sf in SR.SURFS:
                L.append(f"| {sf} | " + " | ".join(f"{sum(g[h]['per_surface_inputs'].get(f'{sf}_{kd}', 0) for h in HEADS) / len(HEADS):.4f}" for kd in kinds) + " |")
            L.append("")
    L += ["## Tree size per form: trees, split nodes (comparators), deepest tree, inputs", "",
          "| model | window | inputs | depth | rounds | trees | split nodes | deepest |", "|---|---|---|---|---|---|---|---|"]
    for k, v in res["nodes"].items():
        m, wn = k.split("|")
        L.append(f"| {m} | {wn} | {v['inputs']} | {v['depth']} | {v['rounds']} | {v['trees']} | {v['split_nodes']} | {v['max_depth']} |")
    open(path, "w").write("\n".join(L) + "\n")


def tables_final(res, path):
    """The final list's tables: the at-a-glance table first."""
    R, Cm, N = res["models"], res["comparisons"], res["nodes"]
    W = ("prompt", "displaced")
    star = lambda ve: " *" if abs(ve[0]) > 2 * ve[1] else ""                     # noqa: E731
    L = ["## At a glance: final list (both angles) minus the 38 inputs, per MVA (test information, nats per track)", "",
         "Paired event-bootstrap error; * beyond 2 errors. Tree size of the final model: inputs, depth, trees, comparators "
         "(split nodes).", "",
         "| scenario | window | " + " | ".join(HEADS) + " | inputs | depth | trees | comparators |", "|" + "---|" * (len(HEADS) + 6)]
    for s in SR.SCENS:
        for wn in W:
            c = Cm.get("final_vs_old38", {}).get(f"final_alpha_beta_{s}|{s}|alpha_beta|{wn} - old38_{s}|{s}|old38|{wn}")
            n = N.get(f"final_alpha_beta_{s}|{wn}")
            if c and n:
                L.append(f"| {s} | {wn} | " + " | ".join(fmt(c[f"{h}/info"], sign=True) + star(c[f"{h}/info"]) for h in HEADS)
                         + f" | {n['inputs']} | {n['depth']} | {n['trees']} | {n['split_nodes']} |")
    L += ["", "Clean MVA, final minus 38 inputs: AUC / efficiency of clean tracks at 10 % of non-clean tracks kept", "",
          "| scenario | window | AUC | efficiency at 10 % |", "|---|---|---|---|"]
    for s in SR.SCENS:
        for wn in W:
            c = Cm.get("final_vs_old38", {}).get(f"final_alpha_beta_{s}|{s}|alpha_beta|{wn} - old38_{s}|{s}|old38|{wn}")
            if c:
                L.append(f"| {s} | {wn} | {fmt(c['clean/auc'], 4, True)} | {fmt(c['clean/eff_at_10pct_fake'], 3, True)} |")
    sections = [("final_vs_new", "Final list minus the new list (the effect of the five final variances)"),
                ("final_variant_vs_none", "Final list: angle variants minus no angles"),
                ("final_3x_vs_final", "Dedicated final models at 3x tree budget minus 1x"),
                ("pooled_final_scen_vs_final", "One final-list model for all six scenarios (both angles) minus the dedicated ones"),
                ("pooled_final_scen_3x_vs_final", "The same at 3x tree budget minus the dedicated ones at 1x"),
                ("pooled_final_scen_3x_vs_final_3x", "The scenario model at 3x minus the dedicated ones at 3x"),
                ("pooled_final_all_vs_final", "One final-list model for all scenarios and angle variants minus the dedicated ones"),
                ("pooled_final_all_vs_pooled_final_scen", "The scenario-and-angle model minus the scenario model (both angles)")]
    for name, title in sections:
        if name not in Cm:
            continue
        L += ["", f"## {title} (test information; verdict within / beyond 2 paired errors)", "",
              "| comparison | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 1)]
        for k, c in Cm[name].items():
            b = k.split(" - ")[0].split("|")
            L.append(f"| {b[1]} {b[3]} {b[2].replace('_', '+')} | " + " | ".join(f"{fmt(c[f'{h}/info'], sign=True)} {verdict(c[f'{h}/info'])}" for h in HEADS) + " |")
    L += ["", "## The d0 check: clean MVA, final list minus the final list without the final d0 variance", "",
          "Efficiency of clean tracks at the window's 10 % non-clean working point, by |d0| of the particle (paired); "
          "and the change of test information per MVA.", "",
          "| scenario | window | |d0| < 0.01 cm | 0.01-0.1 cm | >= 0.1 cm | " + " | ".join(f"{h} info" for h in HEADS) + " |",
          "|" + "---|" * (len(HEADS) + 5)]
    for s in SR.SCENS:
        for wn in W:
            k = f"final_alpha_beta_{s}|{s}|alpha_beta|{wn} - final_nod0var_alpha_beta_{s}|{s}|alpha_beta|{wn}"
            c = Cm.get("final_d0var_effect", {}).get(k)
            nm = R.get(f"final_alpha_beta_{s}|{s}|alpha_beta|{wn}", {}).get("n_clean_by_d0", {})
            if c:
                cells = [f"{fmt(c[f'clean/eff10_d0_{lo}_{hi}'], 3, True)} ({nm.get(f'{lo}_{hi}', '?')})" for lo, hi in D0_BINS]
                L.append(f"| {s} | {wn} | " + " | ".join(cells) + " | " + " | ".join(fmt(c[f"{h}/info"], sign=True) + star(c[f"{h}/info"]) for h in HEADS) + " |")
    L += ["", "## Single-track robustness of the starred changes (final list minus 38 inputs)", "",
          "Share of the change carried by the one test track with the largest loss change, and the change without it.", "",
          "| scenario | window | MVA | change | top-track share | change without it |", "|---|---|---|---|---|---|"]
    for k, c in Cm.get("final_vs_old38", {}).items():
        b = k.split(" - ")[0].split("|")
        if b[2] != "alpha_beta":
            continue
        for h in HEADS:
            if abs(c[f"{h}/info"][0]) > 2 * c[f"{h}/info"][1] or abs(c[f"{h}/top_track_share"]) > 0.5:
                L.append(f"| {b[1]} | {b[3]} | {h} | {fmt(c[f'{h}/info'], sign=True)} | {c[f'{h}/top_track_share']:+.2f} | {c[f'{h}/info_without_top_track']:+.3f} |")
    L += ["", "## Final-list models: test information per MVA (error: event bootstrap)", "",
          "| scenario | window | model | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 3)]
    for s in SR.SCENS:
        for wn in W:
            for m, v in [(f"old38_{s}", "old38")] + [(f"final_{v}_{s}", v) for v in SR.VARIANTS] + \
                        [(f"final_nod0var_alpha_beta_{s}", "alpha_beta"), (f"final_alpha_beta_{s}_3x", "alpha_beta"),
                         ("pooled_final_scen", "alpha_beta"), ("pooled_final_scen_3x", "alpha_beta")] + [("pooled_final_all", v) for v in SR.VARIANTS]:
                k = f"{m}|{s}|{v}|{wn}"
                if k in R:
                    L.append(f"| {s} | {wn} | {m.replace(s, '').strip('_')} {v} | " + " | ".join(fmt(R[k][f"{h}/info"]) for h in HEADS) + " |")
    L += ["", "## Seed spread of the final models: SD over the trials of the test information", "",
          "| model | scenario | variant | window | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 4)]
    for k, v in res["seed_sd"].items():
        m, s, var, wn = k.split("|")
        if m.startswith(("final_alpha_beta", "pooled_final")) and var == "alpha_beta":
            L.append(f"| {m} | {s} | {var} | {wn} | " + " | ".join(f"{x:.4f}" for x in v) + " |")
    L += ["", "## Gain per input group, final list (both angles), fraction of each MVA's total gain", ""]
    for key, g in res["gains"].items():
        m, wn = key.split("|")
        if not (m.startswith("final_alpha_beta_") and not m.endswith("_3x")):
            continue
        grp = sorted({x for h in g.values() for x in h["groups"]})
        L += [f"**{m}, {wn}**", "", "| group | " + " | ".join(HEADS) + " |", "|" + "---|" * (len(HEADS) + 1)]
        for x in grp:
            L.append(f"| {x} | " + " | ".join(f"{g[h]['groups'].get(x, 0):.3f}" for h in HEADS) + " |")
        L.append("")
    L += ["## Tree size per final-list form", "", "| model | window | inputs | depth | rounds | trees | comparators | deepest |",
          "|---|---|---|---|---|---|---|---|"]
    for k, v in N.items():
        m, wn = k.split("|")
        if m.startswith(("final", "pooled_final", "old38")):
            L.append(f"| {m} | {wn} | {v['inputs']} | {v['depth']} | {v['rounds']} | {v['trees']} | {v['split_nodes']} | {v['max_depth']} |")
    open(path, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
