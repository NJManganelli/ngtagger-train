"""Stage 1 report: seeds per nonant-event, genuine / fake, prompt-particle coverage, builder check against the
hybrid's L1TTrack seeds. Writes out/stage1_report.json and prints a markdown summary.

  python -B seeds_report.py
"""
from __future__ import annotations

import json
import os

import numpy as np

import otcommon as C

SEEDN = ["L1L2", "L2L3", "L3L4", "L5L6", "D1D2", "D3D4", "L1D1", "L2D1"]
GROUPS = {"sizing (TTbar 1,2,3,5,7,8)": C.ROLES["train"] + C.ROLES["val"], "test TTbar 9,10": C.ROLES["test"],
          "H->tautau 1-5": C.ROLES["test_htt"]}


def prompt_mask(d, findable=True):
    m = ((d["p_bx"] == 0) & (d["p_pt"] > 2) & (np.abs(d["p_eta"]) < 2.4) & (np.abs(d["p_z0"]) < 15)
         & (np.abs(d["p_d0"]) < 1) & (d["p_charge"] != 0))
    if findable:
        m &= (d["p_nstub"] >= 4) & (d["p_nlay"] >= 4)
    return m


def q(x, p):
    return float(np.quantile(x, p)) if len(x) else float("nan")


def main():
    rep = {}
    for gname, files in GROUPS.items():
        tot, totc, per_seed, gen, fake, gen_prompt = [], [], [], [], [], []
        cov_n = cov_d = hyb_n = 0
        cov_nf = cov_df = 0
        h_rep, h_seed = [], []
        nev = 0
        for sample, f in files:
            p = os.path.join(C.OUT, f"seeds_{sample}_f{f:02d}.npz")
            if not os.path.exists(p):
                continue
            d = np.load(p)
            n_ev = d["nocap"].shape[0]
            nev += n_ev
            tot.append(d["nocap"].sum(2).ravel())
            totc.append(d["caps"].sum(2).ravel())
            per_seed.append(d["nocap"].reshape(-1, 8))
            key = d["s_ev"].astype(np.int64) * 9 + d["s_sector"]
            g = d["s_tp"] >= 0
            gen.append(np.bincount(key[g], minlength=n_ev * 9))
            fake.append(np.bincount(key[~g], minlength=n_ev * 9))
            # prompt particles
            for findable in (True, False):
                pm = prompt_mask(d, findable)
                pk = (d["p_ev"].astype(np.int64) << 32) | d["p_idx"].astype(np.int64)
                sk = np.unique((d["s_ev"][g].astype(np.int64) << 32) | d["s_tp"][g].astype(np.int64))
                hk = np.unique((d["h_ev"][d["h_tp"] >= 0].astype(np.int64) << 32)
                               | d["h_tp"][d["h_tp"] >= 0].astype(np.int64))
                if findable:
                    cov_n += int(np.isin(pk[pm], sk).sum()); cov_d += int(pm.sum())
                    hyb_n += int(np.isin(pk[pm], hk).sum())
                    gp = np.isin((d["s_ev"].astype(np.int64) << 32) | d["s_tp"].astype(np.int64), pk[pm]) & g
                    gen_prompt.append(np.bincount(key[gp], minlength=n_ev * 9))
                else:
                    cov_nf += int(np.isin(pk[pm], sk).sum()); cov_df += int(pm.sum())
            h_rep.append(d["h_reproduced"]); h_seed.append(d["h_seed"])
        if not tot:
            continue
        tot, totc = np.concatenate(tot), np.concatenate(totc)
        per_seed = np.concatenate(per_seed)
        gen, fake, gen_prompt = np.concatenate(gen), np.concatenate(fake), np.concatenate(gen_prompt)
        h_rep, h_seed = np.concatenate(h_rep), np.concatenate(h_seed)
        r = {"events": nev, "nonant_events": len(tot),
             "seeds": {"mean": float(tot.mean()), "q99": q(tot, 0.99), "q999": q(tot, 0.999), "max": int(tot.max())},
             "seeds_hybrid_input_caps": {"mean": float(totc.mean()), "q99": q(totc, 0.99), "q999": q(totc, 0.999)},
             "per_seed_type": {SEEDN[s]: {"mean": float(per_seed[:, s].mean()), "q99": q(per_seed[:, s], 0.99),
                                          "q999": q(per_seed[:, s], 0.999)} for s in range(8)},
             "genuine": {"mean": float(gen.mean()), "q99": q(gen, 0.99)},
             "genuine_prompt_particle": {"mean": float(gen_prompt.mean())},
             "fake": {"mean": float(fake.mean()), "q99": q(fake, 0.99), "q999": q(fake, 0.999)},
             "genuine_fraction": float(gen.sum() / max(tot.sum(), 1)),
             "prompt_with_genuine_seed": cov_n / max(cov_d, 1), "prompt_particles": cov_d,
             "prompt_found_by_hybrid": hyb_n / max(cov_d, 1),
             "prompt_with_genuine_seed_no_stub_rule": cov_nf / max(cov_df, 1),
             "builder_reproduces_hybrid_seeds": float(h_rep.mean()), "hybrid_tracks_checked": int(len(h_rep)),
             "builder_by_seed": {SEEDN[s]: [float(h_rep[h_seed == s].mean()) if (h_seed == s).any() else None,
                                            int((h_seed == s).sum())] for s in range(8)}}
        rep[gname] = r
    json.dump(rep, open(os.path.join(C.OUT, "stage1_report.json"), "w"), indent=1)
    for g, r in rep.items():
        print(f"## {g}: {r['events']} events, {r['nonant_events']} nonant-events")
        print(f"seeds per nonant-event: mean {r['seeds']['mean']:.1f}, 99 % {r['seeds']['q99']:.0f}, "
              f"99.9 % {r['seeds']['q999']:.0f}, max {r['seeds']['max']}")
        c = r["seeds_hybrid_input_caps"]
        print(f"  with the hybrid's input caps: mean {c['mean']:.1f}, 99 % {c['q99']:.0f}, 99.9 % {c['q999']:.0f}")
        print("  per seed type (mean / 99 / 99.9):", ", ".join(f"{k} {v['mean']:.1f}/{v['q99']:.0f}/{v['q999']:.0f}"
                                                         for k, v in r["per_seed_type"].items()))
        print(f"genuine {r['genuine']['mean']:.1f} (of a prompt particle {r['genuine_prompt_particle']['mean']:.1f}),"
              f" fake {r['fake']['mean']:.1f} per nonant-event; genuine fraction {r['genuine_fraction']:.3f}")
        print(f"prompt particles with >= 1 genuine seed: {r['prompt_with_genuine_seed']:.4f} of {r['prompt_particles']}"
              f" (hybrid finds {r['prompt_found_by_hybrid']:.4f}); without the stub rule "
              f"{r['prompt_with_genuine_seed_no_stub_rule']:.4f}")
        print(f"builder reproduces {r['builder_reproduces_hybrid_seeds']:.4f} of {r['hybrid_tracks_checked']} hybrid "
              f"tracks' seeds; by type {r['builder_by_seed']}")


if __name__ == "__main__":
    main()
