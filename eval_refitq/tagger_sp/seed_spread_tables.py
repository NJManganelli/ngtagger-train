"""Tables of the seed spread (seed_spread.py outputs, the per-quantization-scenario trial records, the start-radius
reports) for doc-archive/two-layer-track-heads/results/seed_spread.md.

  python seed_spread_tables.py > tables.md
"""
import json
from pathlib import Path

import numpy as np

B = Path("/Volumes/WDMac/smartpixels_scratch/two_layer_heads")
OLDQ = Path.home() / "smartpixels/scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged"
NEWQ = B / "spixbits/heads_retrained_per_quantization_prompt_enlarged"
HEADS = ("clean", "d0", "z0", "tanl", "rinv", "phi")
POINTS = [("notruncfloat", "implemented_now"), ("truncfloat", "network_float"), ("trunc4744", "up_y_7b"), ("trunc4444", "alloc_4444")]


def nano_tables():
    out = []
    for coll in ("prompt", "extended"):
        s = json.load(open(B / f"results/seed_spread_{coll}.json"))["masks"]
        out += [f"### Retrained heads from the nano columns (notruncfloat), {coll} collection", "",
                "Information over the constant, nats per track. Validation: 20 trials' mean ± sd [min, max], trial 0's "
                "rank (1 = best). Test: trial 0 ± event bootstrap, the 20 trials' sd; best-of-20 (chosen on validation) "
                "and the best-3 ensemble (mean margin of the three best on validation) minus trial 0 on the test events, "
                "± paired event bootstrap.", "",
                "| scenario | window | head | validation: mean ± sd [min, max], trial 0 rank | test: trial 0 ± boot | test: seed sd | best-of-20 − trial 0 | best-3 ensemble − trial 0 |",
                "|---|---|---|---|---|---|---|---|"]
        for m, d in s.items():
            for w, e in d.items():
                for h in HEADS:
                    x = e["heads"].get(h)
                    if x is None:
                        continue
                    v, t = x["val"], x["test"]
                    out.append(f"| {m} | {w} | {h} | {v['mean']:.4f} ± {v['sd']:.4f} [{v['min']:.4f}, {v['max']:.4f}], {v['trial0_rank']} | "
                               f"{t['trial0']:.4f} ± {t['trial0_boot_sd']:.4f} | {t['sd']:.4f} | "
                               f"{x['best_of_20_minus_trial0_test']:+.4f} ± {x['best_of_20_minus_trial0_boot_sd']:.4f} | "
                               f"{x['best3_ensemble_minus_trial0_test']:+.4f} ± {x['best3_ensemble_minus_trial0_boot_sd']:.4f} |")
        out.append("")
    return out


def q_tables():
    out = ["### Heads retrained per quantization scenario (prompt collection, replay inputs, enlarged sample)", "",
           "Sum of the five width heads' information on the test events, nats per track: the 20 trials' mean ± sd "
           "[min, max]; trial 0; best-of-20 (chosen on validation). No booster but the best is stored, so no ensemble "
           "and no paired bootstrap here.", "",
           "| scenario | quantization scenario | window | test, 20 trials: mean ± sd [min, max] | trial 0 | best-of-20 − trial 0 | seconds for 20 trials (both windows) |",
           "|---|---|---|---|---|---|---|"]
    for m in ("AAAA", "AAAI", "IAAA", "IIAA"):
        root = NEWQ if m == "IIAA" else OLDQ
        for short, q in POINTS:
            p = root / "trials" / m / f"{q}.json"
            if not p.exists():
                continue
            d = json.load(open(p))
            for w, e in d["windows"].items():
                tt = {int(k): float(np.sum(v["info_test"][1:6])) for k, v in e["trials"].items() if not v["failed"]}
                a = np.array(list(tt.values()))
                out.append(f"| {m} | {short} | {w} | {a.mean():.4f} ± {a.std(ddof=1):.4f} [{a.min():.4f}, {a.max():.4f}] | "
                           f"{tt[0]:.4f} | {tt[e['best_trial']] - tt[0]:+.4f} | {d.get('seconds', float('nan')):.0f} |")
    out.append("")
    return out


def start_tables():
    out = ["### Start-radius head, step 1 (5 trials, best by validation loss)", "",
           "Spread over the 5 trials against the event bootstrap of the test events, for the head's main figures "
           "(cumulative form): efficiency for \"beyond the first surface\" at 10 % of \"0.1 cm to the first surface\", and the "
           "ln r half-width at 0.1-1 cm.", "",
           "| collection | scenario | efficiency: value, boot sd, trial sd | half-width 0.1-1 cm: value, boot sd, trial sd |",
           "|---|---|---|---|"]
    k1, k2 = "1|all|between 0.1 cm and the first surface|head|0.1", "2|0.1-1 cm|half_width_68"
    for coll in ("prompt", "extended"):
        old = json.load(open(B / f"results/start_radius_existing_common_{coll}.json"))["masks"]
        new = json.load(open(B / f"spixbits/start_radius/{coll}/report.json"))["masks"]
        for m, r in list(old.items()) + list(new.items()):
            f = r["forms"]["cumulative"]
            out.append(f"| {coll} | {m} | {f[k1]['value']:.3f}, {f[k1]['boot_sd']:.3f}, {f[k1]['trial_sd']:.3f} | "
                       f"{f[k2]['value']:.2f}, {f[k2]['boot_sd']:.2f}, {f[k2]['trial_sd']:.2f} |")
    out.append("")
    return out


if __name__ == "__main__":
    print("\n".join(nano_tables() + q_tables() + start_tables()))
