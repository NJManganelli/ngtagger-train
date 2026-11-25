"""Quantised-input rerun of the vertexing pilot NN arms (vertex_study.run_z /
run_xy, imported unchanged) under the track-word quantisation schemes of
quant_formats.py. PRELIMINARY / exploratory.

One work unit = (study, collection, scheme, score mode, arm, seed); each unit
writes its own npz under SCRATCH/quant/ and is skipped if that file exists, so
the queue can be split over --nworkers processes (1 TF thread each; the task
limit is 4 threads in total) and resumed.

Score modes: full = the 5 pilot MVA scores (float); 2f = P(clean) + log
sigma_hat(d0) only (float); 2q3 = the same two at 3 bits each (6-bit hwMVAOther).
"""
from __future__ import annotations

import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)

OUT = os.environ.get("QUANT_OUT", "/Volumes/WDMac/smartpixels_scratch/vtx_study/quant")
SEEDS = (0, 1, 2)
XY_SCHEMES = ["float", "word_lin", "word_d0float", "word_r0.1", "word_mulaw", "word_r0.05", "word_r0.2",
              "word_r0.4", "word_sqrt", "word_quantile"]


def units():
    """Work queue, most informative first."""
    U = []
    for seed in SEEDS:
        for coll in ("refit", "base"):
            for scheme in ("float", "word_lin"):
                for arm in ("stock", "mva"):
                    U.append(("z", coll, scheme, "full", arm, seed))
        for scheme in XY_SCHEMES[:3]:
            for arm in ("stock", "d0mva"):
                U.append(("xy", "refit", scheme, "full", arm, seed))
    for seed in SEEDS:
        for sm in ("2f", "2q3"):
            U.append(("z", "refit", "word_lin", sm, "mva", seed))
            U.append(("xy", "refit", "word_lin", sm, "d0mva", seed))
        for arm in ("stock", "mva"):
            U.append(("z", "refit", "word_lin_tqfloat", "full", arm, seed))
        for scheme in XY_SCHEMES[3:]:
            for arm in ("stock", "d0mva"):
                U.append(("xy", "refit", scheme, "full", arm, seed))
    return U


def unit_path(u):
    study, coll, scheme, sm, arm, seed = u
    return f"{OUT}/pred_{study}_{coll}_{scheme}_{sm}_{arm}_s{seed}.npz"


def tf_setup_1thread():
    os.environ.setdefault("KERAS_BACKEND", "tensorflow")
    import tensorflow as tf
    tf.config.set_visible_devices([], "GPU")
    tf.config.threading.set_intra_op_parallelism_threads(1)
    tf.config.threading.set_inter_op_parallelism_threads(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--nworkers", type=int, default=1)
    ap.add_argument("--epochs", type=int, default=400)
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()
    U = units()
    if a.list:
        for i, u in enumerate(U):
            print(i, u, os.path.exists(unit_path(u)))
        return
    os.makedirs(OUT, exist_ok=True)
    tf_setup_1thread()
    import numpy as np
    from quant_formats import scheme_tracks, scores_2feat
    from track_mvas import SCRATCH, event_folds, load
    from vertex_study import Coll, run_xy, run_z
    T0, E = load(f"{SCRATCH}/vtx_dataset_cnn10.npz")
    S = np.load(f"{SCRATCH}/track_mva_scores_cnn10.npz")
    folds = event_folds(E)
    log = lambda s: print(f"[w{a.worker}] {s}", flush=True)
    for i, u in enumerate(U):
        if i % a.nworkers != a.worker or os.path.exists(unit_path(u)):
            continue
        st = os.statvfs("/")
        if st.f_bavail * st.f_frsize < 10e9:
            log("internal disk < 10 GB free: stopping"); return
        study, coll, scheme, sm, arm, seed = u
        T, _ = scheme_tracks(T0, E, scheme, coll, folds)
        sc = S[f"{coll}_scores"]
        if sm != "full":
            sc = scores_2feat(sc, T0, folds, q3=(sm == "2q3"))
        C = Coll(T, E, coll, sc)
        t0 = time.perf_counter()
        log(f"unit {i} {u}")
        if study == "z":
            (zp, ap_), = run_z(C, [arm], [seed], a.epochs, log).values()
            np.savez_compressed(unit_path(u), z=zp, assoc=ap_.astype(np.float32))
        else:
            (xyp,) = run_xy(C, [(arm, "learn")], [seed], a.epochs, log).values()
            np.savez_compressed(unit_path(u), xy=xyp)
        log(f"unit {i} done {time.perf_counter() - t0:.0f}s")


if __name__ == "__main__":
    main()
