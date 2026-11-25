"""All-mask study-20 table: CNN (v4, sign-folded calibrated / producer) vs the payload-angle v3 reference
(refit_study20_{cal,prod}_<mask>), perfect tracks, per visited layer.
  oc = oracle containment, ic = innovation containment, ip = innovation purity P(A-in chosen | A-in),
  pc/pp = producer-metric containment / purity, su/sv = innovation-variant window sigma [um]."""
import json, sys
from pathlib import Path

R = Path(__file__).resolve().parents[1]
MASKS = "AAAA AAAI AAIA AIAA IAAA AAII AIAI AIIA IAAI IAIA IIAA AIII IAII IIAI IIIA".split()


def get(d):
    f = R / d / "spix_combinatorics_omnibus.json"
    return json.load(open(f))["ot_refit_projection"] if f.exists() else None


out = {}
for model, new, old in (("cal", "refit_study20_cnn_cal_{}", "refit_study20_cal_{}"),
                        ("prod", "refit_study20_cnn_prod_{}", "refit_study20_prod_{}")):
    print(f"\n######## {model}: CNN v4 {'(sign-folded)' if model == 'cal' else '(producer covariance, LUT R)'}  vs  v3 payload")
    print("  mask  layer | oracle cont  CNN / v3 | innov cont CNN / v3 | innov purity CNN / v3 | producer-metric cont, purity CNN / v3 | su, sv CNN (v3) um")
    for m in MASKS:
        a, b = get(new.format(m)), get(old.format(m))
        if a is None:
            print(f"  {m}: not run")
            continue
        rep = a["replay_vs_cmssw"]
        out[f"{model}_{m}"] = {}
        for L in a["layers"]:
            k = f"IL{L}"
            g = lambda r, v, q: r["per_variant_class_layer"][v]["perfect"][k].get(q, float("nan")) if r else float("nan")
            row = {q: (g(a, v, x), g(b, v, x)) for q, v, x in (("oc", "oracle", "containment"), ("ic", "innovation", "containment"),
                                                                 ("ip", "innovation", "chosen_A-in_given_A_in"),
                                                                 ("pc", "producer", "containment"), ("pp", "producer", "chosen_A-in_given_A_in"),
                                                                 ("su", "innovation", "median_su_um"), ("sv", "innovation", "median_sv_um"),
                                                                 ("B2", "innovation", "chosen_B2_given_A_in"), ("B3", "innovation", "chosen_B3_given_A_in"))}
            out[f"{model}_{m}"][k] = row
            print(f"  {m}  {k}  | {row['oc'][0]:.3f} / {row['oc'][1]:.3f} | {row['ic'][0]:.3f} / {row['ic'][1]:.3f} | "
                  f"{row['ip'][0]:.3f} / {row['ip'][1]:.3f} (B2 {row['B2'][0]:.3f}/{row['B2'][1]:.3f} B3 {row['B3'][0]:.3f}/{row['B3'][1]:.3f}) | "
                  f"{row['pc'][0]:.3f},{row['pp'][0]:.3f} / {row['pc'][1]:.3f},{row['pp'][1]:.3f} | {row['su'][0]:.0f},{row['sv'][0]:.0f} ({row['su'][1]:.0f},{row['sv'][1]:.0f})")
        bad = rep["n_bad_det"] or any(e["within_2pct"] < 0.85 for e in rep["per_layer"].values())
        if bad:
            print(f"  {m}: REPLAY GATE PROBLEM {rep}")
json.dump(out, open(Path(__file__).resolve().parent / "summary_masks.json", "w"), indent=1)
