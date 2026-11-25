"""Input caches of the slot-network study: the tree study's exact slot inputs, per role, for both steps.

  python -B build_cache.py [--dry]
Writes OUT/cache/step1_<role>_<train|eval>.npz and step2_<role>_<train|eval>_t4x50.npz (the narrowed window of the
4 x 50 trees' step 1, i.e. the tree study's partb candidate lists), and OUT/cache/input_screen.json.
Truth: only the own-cluster flag 'y' (label) is stored with the inputs; inputs are screened by nano title and name.
"""
from __future__ import annotations

import argparse
import json
import time

import numpy as np
import uproot

import snr
from snr import drb


def check_titles():
    """Independent truth-leak screen on the nano titles of every input branch (TTbar file 1)."""
    from build_table import CL_IN
    t = uproot.open(drb.FC.nano_path("ttbar", "AAAA", 1))["Events"]
    br = ["L1TSmartPixelsCluster_" + c for c in CL_IN] + ["L1TTrack_" + c for c in drb.OT_IN + ["pt"]]
    titles = drb.FC.guard_inputs(t, br)                       # raises on TRUTH-ONLY titles or truth-like names
    bad = [x for x in titles if "TRUTH" in x.upper()]
    assert not bad, bad
    snr.screen_names(snr.FEAT1 + ["has_outer"])
    snr.screen_names(snr.FEAT2 + ["has_outer"])
    return titles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--roles", nargs="+", default=["train", "val", "test"])
    a = ap.parse_args()
    snr.disk_guard()
    t0 = time.time()
    titles = check_titles()
    json.dump({"input_branches_with_titles": titles, "step1_inputs": snr.FEAT1 + ["has_outer"],
               "step2_inputs": snr.FEAT2 + ["has_outer"]}, open(snr.cpath("cache", "input_screen.json"), "w"), indent=1)
    import rank
    assert snr.FEAT1 == rank.feature_names("out") and len(snr.FEAT2) == 39
    tag = "_dry" if a.dry else ""
    roles = {"val": ["eval", "train"]} if a.dry else {"train": ["train"], "val": ["eval", "train"], "test": ["eval"]}
    roles = {k: v for k, v in roles.items() if a.dry or k in a.roles}
    for role, kinds in roles.items():
        files = snr.ROLES[role]
        for kind in kinds:
            p1 = snr.concat_files([snr.step1_file(s, f, kind == "train") for s, f in files])
            assert p1["X"].shape[1] == 32
            np.savez(snr.cpath("cache", f"step1_{role}_{kind}{tag}.npz"), **p1)
            n1 = (len(p1["y"]), float(p1["y"].mean()), np.bincount(p1["sidx"], minlength=8).tolist())
            if not a.dry:
                del p1
            p2 = snr.concat_files([snr.step2_file(s, f, kind == "train") for s, f in files])
            assert p2["X"].shape[1] == 39
            np.savez(snr.cpath("cache", f"step2_{role}_{kind}_t4x50{tag}.npz"), **p2)
            print(time.strftime("%H:%M:%S"), role, kind, "step 1 rows", n1[0], "own share", round(n1[1], 3),
                  "| step 2 rows", len(p2["y"]), "own share", round(float(p2["y"].mean()), 3),
                  "| by surface", n1[2], np.bincount(p2["sidx"], minlength=8).tolist(), flush=True)
            if a.dry and kind == "train":                   # input statistics on the dry run only (memory: 2026-11-22 kill)
                X, names = snr.net_inputs(p1["X"], snr.FEAT1)
                for nm, X_, N in (("step 1", X, names), ("step 2", *snr.net_inputs(p2["X"], snr.FEAT2))):
                    q = np.quantile(np.abs(X_), [0.5, 0.99, 1.0], axis=0)
                    print(nm, {n: [float(f"{v:.3g}") for v in q[:, i]] for i, n in enumerate(N)}, flush=True)
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
