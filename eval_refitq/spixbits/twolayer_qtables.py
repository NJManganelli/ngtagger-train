"""The heads retrained per quantization scenario (enlarged sample, prompt collection) of the two-layer detector scenarios
beside AAAA / AAAI / IAAA, in the format of results/ptcap/heads_per_quantization_scenario_prompt.md (its enlarged-sample
table), on the SAME test events: the files the two-layer production has (H->tautau files 4, 5, 7, 8 left out of
AAAA / AAAI / IAAA's evaluation by event weight 0). heads_q_tables.entry does the arithmetic.

  SPIXBITS_Q_VERSION=p2x python twolayer_qtables.py --new IIAA [--new-root DIR] [--out FILE.md]

Per detector scenario, quantization scenario and window: W own heads / notruncfloat heads on the scenario's tracks /
notruncfloat heads on today's tracks (µm, d0 and z0 heads), and G = own minus notruncfloat heads (nats per track) with
its recalibration and retraining parts, ± the event bootstrap (200) ⊕ trial ⊕ training-sample spread.
"""
import argparse
import json
from pathlib import Path

import numpy as np

import heads_q_tables as HT
import retrain_heads_q as RQ

OLD = Path.home() / "smartpixels/scratch_local/spixbits/heads_retrained_per_quantization_prompt_enlarged"
NEW = Path("/Volumes/WDMac/smartpixels_scratch/two_layer_heads/spixbits/heads_retrained_per_quantization_prompt_enlarged")
POINTS = [("truncfloat", "network_float"), ("trunc4744", "up_y_7b"), ("trunc4444", "alloc_4444")]
ABSENT = {104, 105, 107, 108}


def file_of(root):
    S = np.load(root / "event_split.npz")
    key = RQ.event_key(*S["evid"].T)
    return dict(zip(key.tolist(), S["fileno"].tolist()))


def rows(scen, root, common):
    d = root / "eval" / scen
    TS = json.load(open(d / "train_spread.json"))
    fmap = file_of(root)
    out = {}
    for short, name in POINTS:
        J, Z = json.load(open(d / f"{name}.json")), dict(np.load(d / f"{name}.npz"))
        keep = np.array([fmap[int(k)] not in ABSENT for k in Z["event_key"]]) if common else np.ones(len(Z["event_key"]), bool)
        for k in list(Z):                                          # common test events: excluded events weigh 0
            if k.endswith("/sum") or k.endswith("/count"):
                Z[k] = Z[k] * keep[:, None]
        n_ev = int(keep.sum())
        rng = np.random.default_rng(20261113)
        W = [rng.multinomial(n_ev, np.full(n_ev, 1 / n_ev)).astype(np.float64) for _ in range(HT.N_BOOT)]
        W = [_expand(w, keep) for w in W]
        out[short] = {"events": n_ev, **{w: HT.entry(J, Z, TS, w, W) for w in ("prompt", "displaced")}}
    return out


def _expand(w, keep):
    full = np.zeros(len(keep))
    full[np.flatnonzero(keep)] = w
    return full


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--new", nargs="+", required=True)
    ap.add_argument("--new-root", default=str(NEW))
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    res = {s: rows(s, OLD, True) for s in ("AAAA", "AAAI", "IAAA")}
    res.update({s: rows(s, Path(a.new_root), False) for s in a.new})
    lines = ["| quantization scenario | window | detector scenario | test events | d0 head: W own / notruncfloat heads / today [µm] | "
             "G [nats/track] (recalibration + retraining) | z0 head: W own / notruncfloat heads / today [µm] | G |",
             "|---|---|---|---|---|---|---|---|"]
    for short, _ in POINTS:
        for w in ("prompt", "displaced"):
            for s, r in res.items():
                e = r[short][w]
                cell = []
                for h in (1, 2):
                    cell.append(f"{e['W_a'][h]:.1f} / {e['W_b'][h]:.1f} / {e['W_c'][h]:.1f}")
                    cell.append(f"{e['G'][h]:+.3f} ± {e['sd_total'][h]:.3f} ({e['G_recalibration'][h]:+.3f} + {e['G_retraining'][h]:+.3f})")
                lines.append(f"| {short} | {w} | {s} | {r[short]['events']} | " + " | ".join(cell) + " |")
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n")
        json.dump({s: {p: {w: {k: v for k, v in e.items() if k != "_reps"} if isinstance(e, dict) else e for w, e in d.items()}
                       for p, d in r.items()} for s, r in res.items()}, open(Path(a.out).with_suffix(".json"), "w"), indent=1)


if __name__ == "__main__":
    main()
