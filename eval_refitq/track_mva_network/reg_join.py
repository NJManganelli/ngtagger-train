"""Join the shared-network study's tracks (OUT/cache/AAAA.npz) to the BR-GBL chain's per-track arrays
(reg_brgbl_features.py), by event identity (sample, file, run, lumi, event) and the track's index in its event.

  python -B reg_join.py -> OUTR/join_AAAA.npz: brgbl_row (per cache track: its index in the concatenated BR-GBL arrays,
                           in the order of reg_data.BRGBL_FILES), checks in OUTR/join_AAAA.json
Run, lumi and event of a cache track: the tree study's per-file input arrays (standard_retrain/inputs/AAAA_f<NNN>.npz:
run, lumi, event, track; verified against the cache key here); of a BR-GBL track: the nano entry's run,
luminosityBlock and event, read from the nano file by reg_brgbl_features.py. Checks: every cache track found once, the
stored seedlessRefit d0 identical in both sources, the OT pT equal, the matched flags equal.
"""
from __future__ import annotations

import json

import numpy as np

import reg_data as RD
import snet


def main():
    C, J, SR, SRS, D = snet.tree_modules()
    T = snet.load_cache("AAAA")
    key = T["_key"]
    smp, fno = (key // 10 ** 13) // 100, (key // 10 ** 13) % 100
    lumi, event = (key // 10 ** 7) % 10 ** 6, key % 10 ** 7
    n = len(key)
    run = np.full(n, -1, np.int64)
    trk = np.full(n, -1, np.int64)
    checks = {}
    for s, si in (("ttbar", 0), ("htt", 1)):
        for f in SR.FILES[s]:
            assert not snet.FORBIDDEN[s] or f not in snet.FORBIDDEN[s]
            m = np.flatnonzero((smp == si) & (fno == f))
            N = np.load(SR.INPUTS / f"AAAA_f{f + (100 if s == 'htt' else 0):03d}.npz")
            ok = (len(N["run"]) == len(m) and np.array_equal(N["lumi"], lumi[m]) and np.array_equal(N["event"], event[m])
                  and np.array_equal(N["nano_d0"].astype(np.float32), T["r_d0"][m].astype(np.float32)))
            checks[f"{s} {f}: cache aligned with the tree study's inputs"] = bool(ok)
            assert ok, (s, f)
            run[m], trk[m] = N["run"], N["track"]
    B = RD.load_brgbl(("sample", "ids", "run", "lumi", "event", "refit", "truth"))
    bkey = {}
    for i, (a, b, c, d_, e, t) in enumerate(zip(B["sample"].tolist(), B["ids"][:, 0].astype(int).tolist(), B["run"].tolist(),
                                                 B["lumi"].tolist(), B["event"].tolist(), B["ids"][:, 2].astype(int).tolist())):
        bkey[(a, b, c, d_, e, t)] = i
    assert len(bkey) == len(B["run"]), "BR-GBL track identities are not unique"
    row = np.array([bkey.get((int(a), int(b), int(c), int(d_), int(e), int(t)), -1)
                    for a, b, c, d_, e, t in zip(smp, fno, run, lumi, event, trk)], np.int64)
    checks["cache tracks"] = int(n)
    checks["cache tracks found in the BR-GBL arrays"] = int((row >= 0).sum())
    assert (row >= 0).all()
    assert len(np.unique(row)) == n
    checks["refit d0 identical"] = bool(np.array_equal(B["refit"][row, 0].astype(np.float32), T["r_d0"].astype(np.float32)))
    pt_cache = 1.0 / np.abs(T["X_alpha_beta"][:, list(T["names_alpha_beta"]).index("inv_pt")].astype(np.float64))
    checks["OT pT, largest relative difference"] = float(np.max(np.abs(B["ids"][row, 3] / pt_cache - 1)))
    m_cache = np.nan_to_num(T["b_tp_pt"], nan=-1.0) > 0
    m_b = B["truth"][row, 0] > 0
    checks["matched flags equal"] = bool(np.array_equal(m_cache, m_b))
    checks["matched: cache / BR-GBL / both"] = [int(m_cache.sum()), int(m_b.sum()), int((m_cache & m_b).sum())]
    both = m_cache & m_b
    checks["true z0 largest |difference| um (both matched)"] = float(np.max(np.abs(B["truth"][row[both], 3] - T["b_tp_z0"][both])) * 1e4)
    checks["true d0 largest |difference| um (both matched)"] = float(np.max(np.abs(B["truth"][row[both], 2] - T["b_tp_d0"][both])) * 1e4)
    checks["true tanL largest |difference| (both matched)"] = float(np.max(np.abs(B["truth"][row[both], 6] - T["b_tp_tanL"][both])))
    np.savez_compressed(RD.OUTR + "/join_AAAA.npz", brgbl_row=row)
    json.dump(checks, open(RD.OUTR + "/join_AAAA.json", "w"), indent=1)
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    main()
