"""Pick, per fold, the best of several trials (train_track.py outputs <tag>_<scenario>_f<k>_s<seed>) by validation loss,
after discarding failed / outlying trials (non-finite, or more than 3 x max(1.4826 MAD, 0.02) above the median), and
copy it to <tag>best_<scenario>_f<k>_s0.{npz,pt,json}. Prints the trial record.

  python select_best.py fcW AAAA
"""
import glob
import json
import os
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402


def main(tag, scen):
    rec = {}
    for k in range(4):
        js = sorted(glob.glob(os.path.join(C.BIG, "preds", f"{tag}_{scen}_f{k}_s*.json")))
        js = [j for j in js if not j.endswith("_dev.json")]
        vals = []
        for j in js:
            d = json.load(open(j))
            vals.append(np.inf if d.get("failed") else float(d["best_val"]))
        vals = np.array(vals)
        fin = np.isfinite(vals)
        med = np.median(vals[fin])
        mad = 1.4826 * np.median(np.abs(vals[fin] - med))
        failed = ~fin | (vals > med + 3 * max(mad, 0.02))
        best = int(np.argmin(np.where(failed, np.inf, vals)))
        src = js[best][:-5]
        for ext in ("npz", "pt", "json"):
            shutil.copyfile(f"{src}.{ext}", os.path.join(C.BIG, "preds", f"{tag}best_{scen}_f{k}_s0.{ext}"))
        rec[k] = {"trials": [os.path.basename(j) for j in js], "val": vals.tolist(), "failed": failed.tolist(),
                  "best": os.path.basename(src)}
        print(tag, scen, "fold", k, "val", np.round(vals, 4).tolist(), "failed", failed.tolist(), "->", os.path.basename(src))
    json.dump(rec, open(os.path.join(C.BIG, "preds", f"{tag}best_{scen}_selection.json"), "w"), indent=1)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
