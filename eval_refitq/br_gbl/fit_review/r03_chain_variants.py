"""Fit review, step 3 (diagnostic only; nothing retrained; TRUTH for evaluation): the reported chain's final-fit
clusters (today's step 1 and inner candidates, outer top, inner top or second = the four base fits), refitted with
  A  the fixed coefficient table (the chain as built; reproduces the stored fits),
  B  the per-track model (same prior table, measurement errors and material; the track's own geometry and pT),
(the per-track OT covariance is measured by another study, OT_COVARIANCE_BITS.md, and is not varied here)
and the 27-combination choice (outer top or skip never both, inner top, second or skip; price 100; closed-form
removals) done for each. One file per job (memory).
  python -B r03_chain_variants.py --set test --files ttbar:9
Writes /Volumes/WDMac/smartpixels_scratch/fit_review/r03_<set>_<sample><f>.npz (small).
"""
import argparse
import os
import pickle
import sys
import time

os.environ.setdefault("DRB_SPLIT", "mixed")
sys.path.insert(0, os.path.expanduser("~/smartpixels/scratch_local/direct_regression_bdt"))
import numpy as np  # noqa: E402

import combi  # noqa: E402
from combi import TPKL  # noqa: E402
from fu2b import PT4  # noqa: E402
from fu2c import with_code  # noqa: E402

OUT = "/Volumes/WDMac/smartpixels_scratch/fit_review"
BASES = ["p00", "p01", "p10", "p11"]
OUTS = ["00", "02", "20"]
FIS = [f"p{x}{y}" for x in range(3) for y in range(3)]
OUTER, INNER = [2, 3, 6, 7], [0, 1, 4, 5]


def pairs_of(S):
    so = [s for s in OUTER if s in S][:2]
    si = [s for s in INNER if s in S][:2]
    return (so + [-1, -1])[:2] + (si + [-1, -1])[:2]


class Rec:
    def __init__(self, T, U, V, n):
        self.T, self.U, self.V = T, U, V
        self.dchi = np.zeros((n, 16))
        self.dd = np.zeros((n, 16, 5))
        self.pair = np.full((n, 4), -1, np.int8)
        self.model = np.zeros(n, bool)
        self.code = np.full(n, -1, np.int64)
        self.d = np.zeros((n, 5))
        self.chi = np.zeros(n)

    def __call__(self, ids, pat, S, K, Pinv):
        Kt, Pt = (K, Pinv) if self.T is None else self.T(ids, pat, S, K, Pinv)
        rows = ids[:, 6].astype(np.int64)
        x = np.column_stack([np.nan_to_num(A[rows, s]) for s in S for A in (self.U, self.V)])
        pr = pairs_of(S)
        pos = {s: i for i, s in enumerate(S)}
        self.pair[rows] = pr
        self.code[rows] = ids[:, 5]
        z = np.einsum("nij,nj->ni", Pt, x)
        self.d[rows] = np.einsum("nim,nm->ni", Kt, x)
        self.chi[rows] = (x * z).sum(1)
        for mask in range(1, 16):
            surf = [pr[b] for b in range(4) if mask >> b & 1 and pr[b] >= 0]
            if not surf:
                continue
            idx = [2 * pos[s] + c for s in surf for c in (0, 1)]
            zR = z[:, idx]
            w = np.linalg.solve(Pt[:, idx][:, :, idx], zR[..., None])[..., 0]
            self.dchi[rows, mask] = (zR * w).sum(1)
            self.dd[rows, mask] = np.einsum("nim,nm->ni", Kt[:, :, idx], w)
        if self.T is not None:
            eb = np.minimum((np.abs(ids[:, 4]) / 0.1).astype(int), 25)
            pb = np.clip(np.searchsorted(PT4, ids[:, 3], side="right") - 1, 0, 3)
            code = ids[:, 5].astype(int)
            self.model[rows] = [len(self.T.sum.get((int(e) + 100 * int(c), int(p_), pat), [0, 0, 0])) > 3
                                for e, p_, c in zip(eb, pb, code)]
        return Kt, Pt


def fit(M, Dall, U, V, R_, Z, table, per_track=False):
    n = len(U)
    E = with_code(Dall, R_, Z)
    E["ids"] = np.column_stack([E["ids"], np.arange(n)])
    rec = Rec(table, U, V, n)
    M.estimate(E, U, V, R_, Z, table=rec, per_track=per_track)
    return rec


def choose(recs, n, price=100.0):
    """27 combinations: outer 00, 02, 20 x inner p00 ... p22; closed-form removal from the base fit; ties to earlier."""
    keys, cost, dlist, chis = [], [], [], []
    for o in OUTS:
        for fi in FIS:
            b = "p" + fi[1].replace("2", "0") + fi[2].replace("2", "0")
            mask = (o[0] == "2") * 1 + (o[1] == "2") * 2 + (fi[1] == "2") * 4 + (fi[2] == "2") * 8
            r = recs[b]
            nsk = sum((r.pair[:, k] >= 0).astype(int) for k in range(4) if mask >> k & 1) if mask else np.zeros(n, int)
            chi = r.chi - (r.dchi[:, mask] if mask else 0.0)
            d = r.d - (r.dd[:, mask] if mask else 0.0)
            keys.append((o, fi, mask, b))
            cost.append(chi + price * nsk)
            dlist.append(d)
            chis.append(chi)
    cost = np.stack(cost)
    k = np.argmin(cost, axis=0)
    rows = np.arange(n)
    dW = np.stack(dlist)[k, rows]
    chiW = np.stack(chis)[k, rows]
    maskW = np.array([kk[2] for kk in keys])[k]
    baseW = np.array([BASES.index(kk[3]) for kk in keys])[k]
    # the same inner choice with the outer pair kept (outer 00): the 'kept' alternative
    k_alt = k % len(FIS)
    d_alt = np.stack(dlist)[k_alt, rows]
    return {"d": dW, "chi2": chiW, "mask": maskW, "base": baseW, "k": k, "d_outer_kept": d_alt}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", default="test")
    ap.add_argument("--files", required=True)
    a = ap.parse_args()
    files = [(x.split(":")[0], int(x.split(":")[1])) for x in a.files.split(",")]
    combi.set_files = lambda set_: files
    tb = pickle.load(open(TPKL, "rb"))
    M, T = tb["M"], tb["T"]
    t0 = time.time()
    G, Dall, info = combi.gather(a.set, (0, 0), tb)
    n = len(Dall["ot"])
    srcs = combi.inner_sources(G, BASES)
    out = {"ids": Dall["ids"][:, :5].astype(np.float32), "truth": Dall["truth"].astype(np.float32),
           "ot": Dall["ot"].astype(np.float64), "o00_O": G["Oo"], "nouter": G["nouter"]}
    for var, table, pt_ in (("A", T, False), ("B", None, False)):
        recs = {}
        for b in BASES:
            src, nsk = srcs[b]
            U, V, R_, Z, Oa = combi.merged(G, src)
            recs[b] = fit(M, Dall, U, V, R_, Z, table, per_track=pt_)
            if var == "A":
                out[f"{b}_O"], out[f"{b}_used"] = Oa, np.isfinite(U)
                if b == "p00":
                    out["p00_R"], out["p00_Z"] = R_.astype(np.float32), Z.astype(np.float32)
                    out["p00_U"], out["p00_V"] = U.astype(np.float32), V.astype(np.float32)
        ch = choose(recs, n)
        for k_, v_ in ch.items():
            out[f"{var}_{k_}"] = v_
        r0 = recs["p00"]
        out[f"{var}_p00_chi2"], out[f"{var}_p00_dchi"] = r0.chi.astype(np.float32), r0.dchi.astype(np.float32)
        out[f"{var}_p00_d"] = r0.d
        out[f"{var}_p00_pair"] = r0.pair
        if var == "A":
            out["A_p00_model"] = r0.model
            out["A_p00_code"] = r0.code
        print(time.strftime("%H:%M:%S"), "variant", var, "done", round(time.time() - t0, 1), flush=True)
    tag = "_".join(f"{s}{f}" for s, f in files)
    np.savez_compressed(os.path.join(OUT, f"r03_{a.set}_{tag}.npz"), **out)
    print("written", tag, "tracks", n, flush=True)


if __name__ == "__main__":
    main()
