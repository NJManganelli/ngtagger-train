"""Size of the proposed window-cluster table and its link table, measured on study-tier events.

  python window_size.py   -> out/window_table_size.json

For k = 4 and k = 6 window half-widths (in units of the 40-number width payload out/windows.json; prompt OT tracks;
all 8 surfaces): the union of clusters inside some window (the table), the (track, cluster) pairs (the link table),
the own-cluster window efficiency (TRUTH used only for this check). Bytes: the table keeps the existing
L1TSmartPixelsCluster columns at their stored precision, so its size is measured by writing, for the same events, the
full cluster table and the window subset with the same writer and codec (uproot, ZLIB level 5) and scaling the measured
ZSTD(5) size of the full table in the production nano by the subset / full ratio. The link table is written the same way.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile

import awkward as ak
import numpy as np
import uproot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import windowing as W  # noqa: E402

FILES = (("ttbar", 5), ("ttbar", 7))
N_EV = 15           # per file


def main():
    t0 = uproot.open(C.nano_path("ttbar", "AAAA", 5))["Events"]
    cols = [k for k in t0.keys() if k.startswith("L1TSmartPixelsCluster_")]
    zstd_full = sum(t0[c].compressed_bytes for c in cols + ["nL1TSmartPixelsCluster"]) / t0.num_entries
    out = {"zstd_full_cluster_table_MB_per_event": zstd_full / 1e6}
    tr_cols = ["pt", "phi", "z0", "d0", "rInv", "tanL", "tpIdx"]
    for k in (4.0, 6.0):
        full, sub, link, n_union, n_pairs, n_ev = [], [], [], 0, 0, 0
        den, num = np.zeros(8), np.zeros(8)
        for sample, fnum in FILES:
            t = uproot.open(C.nano_path(sample, "AAAA", fnum))["Events"]
            A = t.arrays(cols + ["L1TTrack_" + c for c in tr_cols], entry_stop=N_EV)
            for e in range(len(A)):
                cl = {c[len("L1TSmartPixelsCluster_"):]: ak.to_numpy(A[c][e]) for c in cols}
                tr = {c: ak.to_numpy(A["L1TTrack_" + c][e]).astype(np.float64) for c in tr_cols}
                cand, crosses = W.candidates(tr, cl, C.SURFACES, k, k)
                u = np.zeros(len(cl["surface"]), bool)
                u[cand["ci"]] = True
                n_union += int(u.sum())
                n_pairs += len(cand["ti"])
                n_ev += 1
                # new cluster index inside the window table
                newidx = np.cumsum(u) - 1
                full.append(cl)
                sub.append({c: v[u] for c, v in cl.items()})
                own = (tr["tpIdx"][cand["ti"]] >= 0) & (cl["tpIdx"][cand["ci"]] == tr["tpIdx"][cand["ti"]])
                order = np.lexsort((cand["ci"], cand["ti"]))
                link.append({"trackIdx": cand["ti"][order].astype(np.uint16),
                             "clusterIdx": newidx[cand["ci"][order]].astype(np.uint16),
                             "ownCluster": own[order].astype(np.uint8)})
                ttp, ctp = tr["tpIdx"], cl["tpIdx"]
                for si, s in enumerate(C.SURFACES):
                    has = (ttp >= 0) & np.isin(ttp, ctp[(cl["surface"] == s) & (ctp >= 0)]) & crosses[:, si]
                    hit = np.zeros(len(ttp), bool)
                    m = (cand["surf"] == s) & own
                    hit[cand["ti"][m]] = True
                    den[si] += has.sum()
                    num[si] += (has & hit).sum()
        sizes = {}
        with tempfile.TemporaryDirectory(dir="/private/tmp/claude-501") as td:
            for name, rows in (("full", full), ("window", sub), ("link", link)):
                arr = ak.Array(rows)
                fn = os.path.join(td, f"{name}.root")
                with uproot.recreate(fn, compression=uproot.ZLIB(5)) as f:
                    f["Events"] = {"T": arr}
                sizes[name] = os.path.getsize(fn) / n_ev
        ratio = sizes["window"] / sizes["full"]
        out[f"k{k:g}"] = {
            "events": n_ev, "union_clusters_per_event": n_union / n_ev, "pairs_per_event": n_pairs / n_ev,
            "zlib_bytes_per_event": sizes, "window_over_full_ratio": ratio,
            "window_table_MB_per_event_zstd_est": ratio * zstd_full / 1e6,
            "link_table_MB_per_event_zstd_est": sizes["link"] / sizes["full"] * zstd_full / 1e6,
            "own_cluster_efficiency": {C.SURF_NAME[s]: float(num[i] / max(den[i], 1)) for i, s in enumerate(C.SURFACES)}}
        print(k, json.dumps(out[f"k{k:g}"], default=float)[:900])
    json.dump(out, open(os.path.join(C.OUT, "window_table_size.json"), "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
