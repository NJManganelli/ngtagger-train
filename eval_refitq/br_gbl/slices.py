"""Time slices per board: OT tracks per phi sector and link per event (measured), and the queueing emulation of P
shared track pipelines fed by k time slices.

  python -B slices.py count [--nev 5]      TTbar 1, 2, 3, 5, 7, 8, 9, 10 and H->tautau 1-5 (7, 8 and TTbar 4, 6 never read)
  python -B slices.py queue [--periods 20000]

Arrival model (stated): 240 MHz clock, 108 clocks per 450 ns period. A time slice delivers one event per period on 2
links; on each link the event's tracks arrive one per clock from the start of the slice's packet (96-bit format).
The two links of a phi sector carry its tracks with eta < 0 and eta >= 0 (my assumption for the split).
A board handling k slices sees k independent events per period; slice j starts at clock offset o_j:
  "spread"   o_j = round(j * 108 / k)   (the slices given to a board are evenly spaced in time)
  "adjacent" o_j = 6 j                   (consecutive bunch crossings, 25 ns = 6 clocks apart)
P shared pipelines take P tracks per clock from one first-in first-out queue. A track that would wait more than W
clocks is dropped (truncation) and does not occupy the queue.
"""
from __future__ import annotations

import argparse
import json
import os
import time

import awkward as ak
import numpy as np
import uproot

import drb
from drb import FC
from build_table import disk_guard

FILES = [("ttbar", f) for f in (1, 2, 3, 5, 7, 8, 9, 10)] + [("htt", f) for f in (1, 2, 3, 4, 5)]
PER = 108


def count(a):
    disk_guard()
    out = {}
    for sample, f in ([("ttbar", 1)] if a.nev else FILES):
        t = uproot.open(FC.nano_path(sample, "AAAA", f))["Events"]
        A = t.arrays(["L1TTrack_phiSector", "L1TTrack_eta", "L1TTrack_pt"], entry_stop=a.nev)
        for e in range(len(A)):
            sec = ak.to_numpy(A["L1TTrack_phiSector"][e]).astype(int)
            eta = ak.to_numpy(A["L1TTrack_eta"][e])
            c = np.zeros((9, 2), int)
            np.add.at(c, (np.clip(sec, 0, 8), (eta >= 0).astype(int)), 1)
            out.setdefault(sample, []).append(c)
    res = {}
    for s, v in out.items():
        C = np.array(v)                                  # [events, 9 sectors, 2 links]
        np.save(os.path.join(drb.OUT, "eval", f"slices_counts_{s}{'_dry' if a.nev else ''}.npy"), C)
        sec, link = C.sum(2).ravel(), C.ravel()
        res[s] = {"events": int(len(C)), "tracks_per_event": float(C.sum((1, 2)).mean()),
                  "per_sector": {"mean": float(sec.mean()), "q50": float(np.quantile(sec, .5)), "q90": float(np.quantile(sec, .9)),
                                 "q99": float(np.quantile(sec, .99)), "q999": float(np.quantile(sec, .999)), "max": int(sec.max())},
                  "per_link": {"mean": float(link.mean()), "q90": float(np.quantile(link, .9)), "q99": float(np.quantile(link, .99)),
                               "q999": float(np.quantile(link, .999)), "max": int(link.max()),
                               "share_above_78": float((link > 78).mean()), "share_above_104": float((link > 104).mean())}}
        print(s, json.dumps(res[s]))
    json.dump(res, open(os.path.join(drb.OUT, "eval", f"slices_counts{'_dry' if a.nev else ''}.json"), "w"), indent=1)


def simulate(C, k, P, W, periods, layout, rng, scale=1.0, nfull=0):
    """-> waits of the served tracks [clocks], number dropped, number arrived. The first nfull slices carry full
    links (104 tracks on each of their two links in every event); the others draw events from C."""
    pool = C.reshape(-1, 2)
    if scale != 1.0:
        pool = np.minimum(np.round(pool * scale).astype(int), 104)
    off = [int(round(j * PER / k)) for j in range(k)] if layout == "spread" else [6 * j for j in range(k)]
    T = periods * PER + 2 * PER
    arr = np.zeros(T, np.int32)
    for j in range(k):
        n = pool[rng.integers(0, len(pool), periods)]                 # [periods, 2] tracks on the slice's two links
        if j < nfull:
            n = np.full((periods, 2), 104)
        for li in range(2):
            m = n[:, li]
            for L in range(1, int(m.max()) + 1):                      # clock L-1 of the packet carries a track if m >= L
                t = np.flatnonzero(m >= L) * PER + off[j] + L - 1
                np.add.at(arr, t, 1)
    waits = np.zeros(W + 2 if W else 4000, np.int64)
    q, dropped, cap = 0, 0, (P * (W + 1) if W else 10 ** 9)
    for t in range(T):
        a_ = int(arr[t])
        if a_:
            adm = min(a_, max(cap - q, 0))
            dropped += a_ - adm
            for i in range(adm):
                w = (q + i) // P
                waits[min(w, len(waits) - 1)] += 1
            q += adm
        q = max(q - P, 0)
    return waits, dropped, int(arr.sum())


def stats(waits, dropped, n):
    c = np.cumsum(waits)
    tot = c[-1]
    qv = lambda p: int(np.searchsorted(c, p * tot))                                       # noqa: E731
    return {"mean": float((waits * np.arange(len(waits))).sum() / max(tot, 1)), "q99": qv(0.99), "q999": qv(0.999),
            "max": int(np.flatnonzero(waits)[-1]) if tot else 0, "dropped_share": float(dropped / max(n, 1))}


def queue(a):
    disk_guard()
    rng = np.random.default_rng(11)
    res = {}
    for s in ("ttbar", "htt"):
        C = np.load(os.path.join(drb.OUT, "eval", f"slices_counts_{s}.npy"))
        mean_sec = C.sum(2).mean()
        for layout in ("spread", "adjacent"):
            for k in (1, 2, 3, 4, 6, 9):
                for P in (2, 3, 4):
                    util = k * mean_sec / (P * PER)
                    key = f"{s}|{layout}|k{k}|P{P}"
                    r = {"utilisation": float(util)}
                    w, d, n = simulate(C, k, P, 0, a.periods, layout, rng)
                    r["no_limit"] = stats(w, d, n)
                    for W in (20, 50, 100):
                        w, d, n = simulate(C, k, P, W, a.periods, layout, rng)
                        r[f"W{W}"] = stats(w, d, n)
                    res[key] = r
                    print(key, f"util {util:.2f} | wait mean {r['no_limit']['mean']:.2f} q99 {r['no_limit']['q99']} q99.9 {r['no_limit']['q999']} "
                          f"max {r['no_limit']['max']} | dropped at W=20/50/100: {r['W20']['dropped_share']:.2e} {r['W50']['dropped_share']:.2e} "
                          f"{r['W100']['dropped_share']:.2e}", flush=True)
    # occupancy scaled up (TTbar x 2, x 3, x 5, capped at the link's 104 tracks), spread layout
    C = np.load(os.path.join(drb.OUT, "eval", "slices_counts_ttbar.npy"))
    for sc in (2.0, 3.0, 5.0):
        for k in (3, 4, 9):
            for P in (2, 4):
                w, d, n = simulate(C, k, P, 50, a.periods, "spread", rng, scale=sc)
                key = f"ttbar_x{sc:g}|spread|k{k}|P{P}"
                res[key] = {"utilisation": float(k * min(C.sum(2).mean() * sc, 208) / (P * PER)), "W50": stats(w, d, n)}
                print(key, f"util {res[key]['utilisation']:.2f} | W=50: wait mean {res[key]['W50']['mean']:.1f} q99 {res[key]['W50']['q99']} dropped "
                      f"{res[key]['W50']['dropped_share']:.2e}", flush=True)
    json.dump(res, open(os.path.join(drb.OUT, "eval", "slices_queue.json"), "w"), indent=1)


def mix(a):
    """No-drop shared queue: one slice at full links and the others at TTbar occupancy; and all slices full."""
    disk_guard()
    rng = np.random.default_rng(13)
    C = np.load(os.path.join(drb.OUT, "eval", "slices_counts_ttbar.npy"))
    res = {}
    for k in (1, 2, 3, 4, 6, 9):
        for P in sorted({2, 3, 4, 6, 2 * k - 1, 2 * k} - {0, 1}):
            if P > 2 * k:
                continue
            for nfull, lab in ((1, "one slice full, others TTbar"), (k, "all slices full")):
                w, d, n = simulate(C, k, P, 0, a.periods, "spread", rng, nfull=nfull)
                st = stats(w, d, n)
                util = (1.93 * nfull + (k - nfull) * C.sum(2).mean() / PER) / P
                key = f"k{k}|P{P}|{lab}"
                res[key] = st | {"utilisation": float(util)}
                print(f"{key:40s} util {util:5.2f} | wait mean {st['mean']:7.1f} q99 {st['q99']:5d} q99.9 {st['q999']:5d} max {st['max']:5d}"
                      + ("  (queue grows without bound)" if util > 1.0 else ""), flush=True)
    json.dump(res, open(os.path.join(drb.OUT, "eval", "slices_mix.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["count", "queue", "mix"])
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--periods", type=int, default=20000)
    a = ap.parse_args()
    {"count": count, "queue": queue, "mix": mix}[a.cmd](a)


if __name__ == "__main__":
    main()
