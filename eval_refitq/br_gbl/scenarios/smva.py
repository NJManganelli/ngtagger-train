"""trees_BRGBL per (angle scenario, quantization scenario), AAAA: the track-MVA agent's recipes, imported unchanged
(track_mva_shared_network/brgbl_inputs.py, brgbl_trees.py; 20 trials), run on this scenario's tracks_BRGBL, with every
output in this scenario's folder (<DRB_SCEN_OUT>/mva_BRGBL/). No network is trained here.
Environment: DRB_QUANT, DRB_ANGLE, DRB_SCEN_OUT (the scenario folder).

  python -B scenarios/smva.py inputs                 the common list_BRGBL (all angle variants; the scenario's is used)
  python -B scenarios/smva.py trees --what six|start the six-head joint forest (clean 100 x 3 + width teachers); the
                                                     start-radius forest
  python -B scenarios/smva.py rows                   per test track: information rows, start loss, clean output
  python -B scenarios/smva.py compare                every scenario against (both-angles, notruncfloat), paired

The angle variant follows the scenario (BRGBL_SCENARIOS_FOR_MVA.md): both-angles -> alpha_beta (dphi and dcot),
bending-only -> alpha (dphi, the bending-plane difference), non-bending-only -> beta (dcot), neither -> none.
"""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MVA = os.path.expanduser("~/smartpixels/scratch_local/track_mva_shared_network")
sys.path.insert(0, MVA)
ROOT = "/Volumes/WDMac/smartpixels_scratch/direct_regression_bdt/scenarios"
VARIANT = {"both-angles": "alpha_beta", "bending-only": "alpha", "non-bending-only": "beta", "neither": "none"}
QUANTS = ("notruncfloat", "truncfloat", "trunc4744", "trunc4444")
ANGLES = ("both-angles", "bending-only", "non-bending-only", "neither")
NBOOT = 200


def scen():
    return os.environ["DRB_QUANT"], os.environ["DRB_ANGLE"], os.environ["DRB_SCEN_OUT"]


def ranker(O):
    return json.load(open(os.path.join(O, "eval", "spick_d3.json")))["kept_ranker"]


def setup():
    """Point the agent's modules at this scenario: chain = tracks_BRGBL/<ranker>, outputs = mva_BRGBL/."""
    q, a, O = scen()
    import brgbl_inputs as BI
    out = os.path.join(O, "mva_BRGBL")
    os.makedirs(out, exist_ok=True)
    BI.OUTB = out
    BI.chain_dir = lambda det, quant, rk: os.path.join(O, "tracks_BRGBL", rk)                # noqa: E731
    return BI, q, a, O, out, f"{a}-{q}"


def run_inputs():
    BI, q, a, O, out, tag = setup()
    sys.argv = ["brgbl_inputs.py", "--detector", "AAAA", "--quant", tag, "--ranker", ranker(O)]
    BI.main()


def run_trees(what):
    BI, q, a, O, out, tag = setup()
    import brgbl_trees as BT
    BT.OUTB = out
    sys.argv = ["brgbl_trees.py", "--what", what, "--variant", VARIANT[a], "--detector", "AAAA", "--quant", tag, "--ranker", ranker(O), "--trials", "20"]
    BT.main()


def tree_dir(out, what, a, tag, rk):
    return os.path.join(out, "trees", f"{what}_{VARIANT[a]}_AAAA_{tag}_{rk}_BRGBL")


def run_rows():
    """Per test track (with its event): information rows of the six heads per window (the agent's Six.info_rows),
    the start-radius loss row (cumulative form), and the clean output and target. Stored for the paired comparison."""
    BI, q, a, O, out, tag = setup()
    import snet
    from brgbl_eval import Six
    C, J, SR, SRS, D = snet.tree_modules()
    rk = ranker(O)
    Z = np.load(BI.cache_path("AAAA", tag, rk))
    Z = {k: Z[k] for k in Z.files if not k.startswith("X_")}
    te = np.flatnonzero(Z["role"] == "test")
    F = np.load(os.path.join(tree_dir(out, "six", a, tag, rk), "six.npz"))["F"].astype(np.float64)
    S = np.load(os.path.join(tree_dir(out, "start", a, tag, rk), "start.npz"))["S"].astype(np.float64)
    six = Six(Z, J, SRS)
    v, c = six.info_rows(F[te], te)
    ls, cs = SRS.track_loss("cumulative", six.T, te, S[te])
    np.savez_compressed(os.path.join(out, "test_rows_BRGBL.npz"), te=te, ev=Z["ev"][te], win=six.win[te], v=v, c=c,
                        ls=np.where(np.isfinite(ls), ls, 0.0), cs=np.where(np.isfinite(ls), cs, 0.0),
                        clean=F[te, 0], y=Z["y_clean"][te], sample=Z["sample"][te], ids=Z["ids"][te] if "ids" in Z else te)
    print("rows", a, q, "test tracks", len(te), flush=True)


def auc(s, y):
    o = np.argsort(s, kind="stable")
    r = np.empty(len(s))
    r[o] = np.arange(1, len(s) + 1)
    n1, n0 = y.sum(), (~y).sum()
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / max(n1 * n0, 1))


def eff10(s, y):
    """Share of clean tracks kept at the cut that keeps 10 % of the non-clean tracks."""
    if (~y).sum() < 10 or y.sum() < 10:
        return np.nan
    return float((s[y] > np.quantile(s[~y], 0.9)).mean())


def run_compare():
    """Every scenario's trees_BRGBL on the test tracks, paired with (both-angles, notruncfloat): event bootstrap,
    the same resamples for every scenario (seed 20261124, 200 draws)."""
    R = {}
    for q in QUANTS:
        for a in ANGLES:
            f = os.path.join(ROOT, f"BRGBL_AAAA_{a}_{q}", "mva_BRGBL", "test_rows_BRGBL.npz")
            if os.path.exists(f):
                R[(a, q)] = dict(np.load(f))
    ref = R[("both-angles", "notruncfloat")]
    uev = np.unique(ref["ev"])
    rng = np.random.default_rng(20261124)
    W = np.vstack([np.ones(len(uev))] + [rng.multinomial(len(uev), np.full(len(uev), 1 / len(uev))) for _ in range(NBOOT)])
    heads = ("clean", "d0", "z0", "tanL", "1/R", "phi0")

    def per_draw(Rs, sel):
        inv = np.searchsorted(uev, Rs["ev"])
        out = {}
        for w, wn in ((0, "prompt"), (1, "displaced")):
            m = sel & (Rs["win"] == w)
            for j, h in enumerate(heads):
                sv = np.bincount(inv[m], weights=Rs["v"][m, j], minlength=len(uev))
                sc = np.bincount(inv[m], weights=Rs["c"][m, j], minlength=len(uev))
                out[f"{wn} {h} information"] = (W @ sv) / np.maximum(W @ sc, 1e-30)
        sv = np.bincount(inv[sel], weights=Rs["ls"][sel], minlength=len(uev))
        sc = np.bincount(inv[sel], weights=Rs["cs"][sel], minlength=len(uev))
        out["start-radius loss"] = (W @ sv) / np.maximum(W @ sc, 1e-30)
        # clean AUC and efficiency at 10 % non-clean, per window: the full sample and 40 resamples (rank metrics)
        for w, wn in ((0, "prompt"), (1, "displaced")):
            m = sel & (Rs["win"] == w)
            s, y = Rs["clean"][m], Rs["y"][m].astype(bool)
            vals_a, vals_e = [auc(s, y)], [eff10(s, y)]
            invm = inv[m]
            for b in range(1, 41):
                wt = W[b][invm]
                idx = np.repeat(np.arange(len(s)), wt.astype(int))
                vals_a.append(auc(s[idx], y[idx]))
                vals_e.append(eff10(s[idx], y[idx]))
            out[f"{wn} clean AUC"] = np.array(vals_a)
            out[f"{wn} clean eff. at 10 % non-clean"] = np.array(vals_e)
        return out

    res = {}
    for lab, fn in (("TTbar test", lambda Rs: Rs["sample"] == 0), ("H->tautau test", lambda Rs: Rs["sample"] == 1),
                    ("combined", lambda Rs: np.ones(len(Rs["ev"]), bool))):
        D0 = per_draw(ref, fn(ref))
        res[lab] = {}
        for k, Rs in R.items():
            Dk = per_draw(Rs, fn(Rs))
            res[lab][f"{k[0]} | {k[1]}"] = {m: {"value": float(Dk[m][0]), "err": float(np.nanstd(Dk[m][1:])),
                                                 "vs_ref": float(Dk[m][0] - D0[m][0]), "vs_ref_err": float(np.nanstd(Dk[m][1:] - D0[m][1:len(Dk[m])]))}
                                             for m in Dk}
    json.dump({"tracks": "BRGBL", "what": "trees_BRGBL (six-head joint forest, start-radius forest), test tracks",
               "results": res, "written": time.strftime("%Y-%m-%d %H:%M:%S %Z")}, open(os.path.join(ROOT, "compare_trees_AAAA_BRGBL.json"), "w"), indent=1)
    print("compare written", flush=True)


def main():
    cmd = sys.argv[1]
    if cmd == "inputs":
        run_inputs()
    elif cmd == "trees":
        run_trees(sys.argv[sys.argv.index("--what") + 1])
    elif cmd == "rows":
        run_rows()
    elif cmd == "compare":
        run_compare()


if __name__ == "__main__":
    main()
