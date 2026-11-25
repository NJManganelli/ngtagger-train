"""The clean MVA with the spare clocks: every clean-forest variant minus the present clean MVA (paired), and its cost.

  python cleaneval.py --scen AAAA -> OUT/cleaneval_<scen>.json, OUT/cleaneval_<scen>.md
Variants: OUT/cleantrees_<scen>_{big,stackout,stackhid}/ (cleantrees.py), and the retrained 100 x 3 as a control.
Metrics per window (the tree report's code): clean information, AUC, efficiency at 10 % of non-clean tracks kept; the
displaced-track check (efficiency for clean tracks of particles at 0.01-0.1 cm and >= 0.1 cm), raw and minus the same
inside 0.01 cm. Costs [estimated]: LUTs per time slice = 2 copies x 12 x comparators (both windows); forest clocks
depth + ceil(log2 trees) + 2; chain latency: larger forest beside the network = max(network, forest); stacking on the
outputs = network + forest; on the hidden layer = encoders + the two shared layers + forest (cost.py's clock model).
"""
from __future__ import annotations

import argparse
import json
import math

import numpy as np

import cost as CO
import evalcore as EC
import snet

KEYS = ["clean/info", "clean/auc", "clean/eff_at_10pct_fake", "clean/eff10_d0_0.0_0.01", "clean/eff10_d0_0.01_0.1",
        "clean/eff10_d0_0.1_inf"]
SETS = (("", "retrained, common list", "control"), ("big", "larger forest, common list", "beside"),
        ("stackout", "+ the network's 8 outputs", "after"), ("stackhid", "+ the network's last hidden layer", "hidden"))


def trunk_clocks(n_in, trunk):
    def layer(fan, lpc):
        return 3 + math.ceil(math.ceil(math.log2(fan + 1)) / lpc) + 1
    dims = [n_in] + list(trunk)
    return [(2 if lpc == 2 else 4) + sum(layer(a, lpc) for a in dims[:-1]) for lpc in (2, 1)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    a = ap.parse_args()
    s = a.scen
    E = EC.Eval(s)
    tree_F = {wn: np.load(snet.TREES / "models" / f"final_alpha_beta_{s}" / f"test_{s}_alpha_beta_{wn}.npy").astype(np.float64)
              for wn in snet.WINDOWS}
    M0 = {wn: E.six_metrics(wn, tree_F[wn]) for wn in snet.WINDOWS}
    nf = json.load(open(snet.CACHE / f"{s}_netfeatures_qat8.json"))
    rec_net = json.load(open(snet.MODELS / nf["run"] / "record.json"))
    co = CO.cost(None, 8, 81, int(rec_net["n_binary_inputs"]), 53, n_q=10, d0=True, trunk=tuple(rec_net["trunk"]),
                 K=rec_net["start_hidden"])
    net_clk, trk_clk = co["clocks_A"], trunk_clocks(81, rec_net["trunk"])
    out = {"network": {"run": nf["run"], "mults": rec_net["mults"], "clocks": net_clk, "shared_layer_clocks": trk_clk},
           "present": {wn: {k: EC.val_err(M0[wn][k]) for k in KEYS} for wn in snet.WINDOWS}, "variants": []}
    for tag, label, chain in SETS:
        d = snet.OUT / (f"cleantrees_{s}" + (f"_{tag}" if tag else ""))
        if not (d / "record.json").exists():
            continue
        rec = json.load(open(d / "record.json"))
        for shape, e in rec["shapes"].items():
            if tag == "" and shape != "t100_d3":
                continue
            rounds, depth = int(shape.split("_")[0][1:]), int(shape.split("_")[1][1:])
            v = {"set": tag, "label": label, "shape": f"{rounds} x {depth}", "comparators": {wn: e[wn]["comparators"] for wn in snet.WINDOWS}}
            Ms = {}
            for wn in snet.WINDOWS:
                F = tree_F[wn].copy()
                F[:, 0] = np.load(d / f"test_{shape}_{wn}.npy").astype(np.float64)
                M = E.six_metrics(wn, F)
                Ms[wn] = M
                dd = EC.diff(M0[wn], M, KEYS)
                for b in ("0.01_0.1", "0.1_inf"):
                    x = (M[f"clean/eff10_d0_{b}"] - M0[wn][f"clean/eff10_d0_{b}"]) - (M["clean/eff10_d0_0.0_0.01"] - M0[wn]["clean/eff10_d0_0.0_0.01"])
                    dd[f"corrected_{b}"] = EC.val_err(x)
                dd["abs_eff"] = EC.val_err(M["clean/eff_at_10pct_fake"])
                dd["abs_auc"] = EC.val_err(M["clean/auc"])
                v[wn] = dd
            fc = depth + math.ceil(math.log2(rounds)) + 2
            v["lut_per_slice"] = 2 * 12 * sum(v["comparators"].values())
            v["forest_clocks"] = fc
            v["chain_clocks"] = {"control": [fc, fc], "beside": [max(x, fc) for x in net_clk], "after": [x + fc for x in net_clk],
                                 "hidden": [x + fc for x in trk_clk]}[chain]
            bad = any(v[wn][k][0] < -2 * v[wn][k][1] for wn in snet.WINDOWS for k in ("clean/info",))
            good = any(v[wn]["clean/info"][0] > 2 * v[wn]["clean/info"][1] for wn in snet.WINDOWS)
            chk_bad = any(v[wn][k][0] < -2 * v[wn][k][1] for wn in snet.WINDOWS
                          for k in ("clean/eff10_d0_0.01_0.1", "clean/eff10_d0_0.1_inf", "corrected_0.01_0.1", "corrected_0.1_inf"))
            v["improves"] = good and not bad and not chk_bad
            v["check_fails"] = chk_bad
            out["variants"].append(v)
            snet.log(label, shape, "improves:", v["improves"], "prompt info", v["prompt"]["clean/info"], "eff", v["prompt"]["clean/eff_at_10pct_fake"])
    json.dump(out, open(snet.OUT / f"cleaneval_{s}.json", "w"), indent=1)
    ve = lambda x, dd=3: f"{x[0]:+.{dd}f} ± {x[1]:.{dd}f}" + (" *" if abs(x[0]) > 2 * x[1] else "")   # noqa: E731
    pres = out["present"]
    L = [f"Present clean MVA (100 × 3 per window): prompt information {pres['prompt']['clean/info'][0]:.4f}, AUC "
         f"{pres['prompt']['clean/auc'][0]:.4f}, efficiency {pres['prompt']['clean/eff_at_10pct_fake'][0]:.3f}; displaced "
         f"{pres['displaced']['clean/info'][0]:.4f}, {pres['displaced']['clean/auc'][0]:.4f}, {pres['displaced']['clean/eff_at_10pct_fake'][0]:.3f}. "
         f"Network for stacking: {nf['run']} ({rec_net['mults']['dense']:,} multiplications, 8 bits), its clocks "
         f"{net_clk[0]}-{net_clk[1]}, its shared layers {trk_clk[0]}-{trk_clk[1]}.", "",
         "| clean forest | trees × depth | info p | AUC p | eff. p | info d | AUC d | eff. d | check p 0.01-0.1 cm (raw / corrected) | "
         "check d ≥ 0.1 cm (raw / corrected) | improves | LUTs per time slice | chain clocks |", "|" + "---|" * 13]
    for v in out["variants"]:
        p_, d_ = v["prompt"], v["displaced"]
        L.append(f"| {v['label']} | {v['shape']} | {ve(p_['clean/info'], 4)} | {ve(p_['clean/auc'], 4)} | {ve(p_['clean/eff_at_10pct_fake'])} | "
                 f"{ve(d_['clean/info'], 4)} | {ve(d_['clean/auc'], 4)} | {ve(d_['clean/eff_at_10pct_fake'])} | "
                 f"{ve(p_['clean/eff10_d0_0.01_0.1'])} / {ve(p_['corrected_0.01_0.1'])} | {ve(d_['clean/eff10_d0_0.1_inf'])} / {ve(d_['corrected_0.1_inf'])} | "
                 f"{'yes' if v['improves'] else 'no'} | {v['lut_per_slice']:,} | {v['chain_clocks'][0]}-{v['chain_clocks'][1]} |")
    (snet.OUT / f"cleaneval_{s}.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
