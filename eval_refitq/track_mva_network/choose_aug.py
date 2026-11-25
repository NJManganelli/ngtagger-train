"""The pre-declared augmentation choice (SHARED_NETWORK.md, 'Augmentation and distillation ... pre-declared', item 2).
Float validation objective (truth targets), seeds 1-3, 3,000 and 6,000; kept trials as in evaluate.py.
-> OUT/choose_aug_<scen>.json; prints the chosen tag or 'none'."""
import json, sys
import numpy as np
import snet

s = sys.argv[1] if len(sys.argv) > 1 else "AAAA"
CANDS = ["augR", "augN0.1", "augN0.25", "augN0.5", "augRN0.25"]

def stat(cfg):
    v = []
    for k in (1, 2, 3):
        p = snet.MODELS / f"{cfg}_seed{k}" / "record.json"
        if p.exists():
            v.append(json.load(open(p))["stages"]["float"]["val"])
    v = np.array(v, float)
    ok = np.isfinite(v)
    if ok.sum() < 3:
        return None
    keep = ok & (v <= np.median(v[ok]) + 0.05)
    return {"vals": v.tolist(), "median": float(np.median(v[keep])), "sd": float(np.std(v[keep]))}

out = {"sizes": {}, "candidates": {}}
for size in (3000, 6000):
    out["sizes"][size] = {"none": stat(f"{s}_alpha_beta_sets_s{size}_d0late_hall_r2")}
    for c in CANDS:
        out["sizes"][size][c] = stat(f"{s}_alpha_beta_sets_s{size}_d0late_hall_{c}_r2")
best, bestv = "none", None
for c in CANDS:
    st = [out["sizes"][z][c] for z in (3000, 6000)]
    if any(x is None for x in st):
        out["candidates"][c] = "not run (fewer than 3 trials)"
        continue
    m = float(np.mean([x["median"] for x in st]))
    beats = all(out["sizes"][z]["none"]["median"] - out["sizes"][z][c]["median"] > max(out["sizes"][z]["none"]["sd"], out["sizes"][z][c]["sd"]) for z in (3000, 6000))
    out["candidates"][c] = {"mean_median": m, "beats_none_at_both": beats}
    if beats and (bestv is None or m < bestv):
        best, bestv = c, m
out["chosen"] = best
json.dump(out, open(snet.OUT / f"choose_aug_{s}.json", "w"), indent=1)
print(json.dumps(out, indent=1))
print("CHOSEN", best)
