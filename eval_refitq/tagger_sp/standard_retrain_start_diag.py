"""Diagnostic (does not change the common list): which of the start-radius MVA's present inputs carry what the common
final list lacks. The final list (both angles) plus one group of present inputs at a time, both forms, the deterministic
fit (trial 0), on the test tracks of the given scenarios; paired event bootstrap of the test loss against the final
list alone.

  TAGGER_SP_COLLECTION=prompt python standard_retrain_start_diag.py AAAA IAAA      -> <ROOT>/start_diagnosis.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import joint_heads as J                 # noqa: E402
import standard_retrain_start as ST     # noqa: E402
from standard_retrain_start import D, SR    # noqa: E402

W = len(D.slot_names("start"))          # 12 columns per slot
SLOT = {c: i for i, c in enumerate(D.slot_names("start"))}
REMOVED = ["spixLayerHitMask", "spixChi2ITAtOT", "spixChi2ITAtRefit", "spixShiftChi2", "spixLogDetRatio", "h_nangle",
           "h_chi2_angle_per_cl", "h_chi2_pos_per_hit", "h_mean_wmult", "h_max_angle_pull", "h_second_angle_pull", "h_max_pos_pull"]


def slot_cols(*names):
    return [j * W + SLOT[n] for j in range(D.N_SLOTS) for n in names]


def groups(T):
    n38 = J.feature_names(T, "refit")
    return {"nothing (the final list)": {},
            "|d0| and |d0| / sigma(d0)": {"track": [38, 39]},
            "R-relative inputs (ln slot radius / R; crossed, without hit, hits inside / outside R)": {"rrel": True},
            "slot radius and barrel / disc": {"slots": slot_cols("radius", "is_disc")},
            "slot hit accepted": {"slots": slot_cols("accepted")},
            "slot |pull| x, y": {"slots": slot_cols("abs_pull_x", "abs_pull_y")},
            "slot |pull| alpha": {"slots": slot_cols("abs_pull_alpha")},
            "slot |pull| beta": {"slots": slot_cols("abs_pull_beta")},
            "slot chi2 increment": {"slots": slot_cols("chi2_inc")},
            "slot runner-up margin": {"slots": slot_cols("margin")},
            "slot skip price": {"slots": slot_cols("skip_price")},
            "slot projection widths x, y": {"slots": slot_cols("proj_sig_x", "proj_sig_y")},
            "slot summaries (crossed, first without hit, crossed before the first hit, radius of the first hit)":
                {"slots": list(range(D.N_SLOTS * W, D.N_SLOTS * W + len(D.SUMMARY_NAMES)))},
            "removed inputs of the 38 (#23, #28-38)": {"track": [n38.index(c) for c in REMOVED]},
            "all present inputs": {"track": list(range(40)), "slots": list(range(D.N_SLOTS * W + len(D.SUMMARY_NAMES))), "rrel": True}}


class Plus(ST.Inputs):
    """The final list plus columns of the present inputs (and, in the cumulative form, optionally the R-relative ones)."""

    def __init__(self, T, track=(), slots=(), rrel=False):
        base = ST.Inputs(T, "final", "alpha_beta")
        self.kind, self.slots, self.radii, self.rrel, self.full_slots = "plus", None, T["x_radii"], rrel, T["x_slots"]
        self.track = np.hstack([base.track, T["x_present_track"][:, list(track)], T["x_slots"][:, list(slots)]]).astype(np.float32)
        self.names = base.names + [f"present_{i}" for i in list(track) + [100 + s for s in slots]]

    def threshold_X(self, idx, R):
        cols = [self.track[idx], np.log(R)[:, None]]
        if self.rrel:
            X = D.threshold_inputs(np.zeros((len(idx), 0), np.float32), self.full_slots[idx], self.radii[idx], R, "start")
            ns = self.full_slots.shape[1]
            cols += [X[:, ns:ns + D.N_SLOTS], X[:, ns + D.N_SLOTS + 1:]]        # ln(radius / R); the four counts
        return np.column_stack(cols).astype(np.float32)

    def mono_index(self, ncol):
        return self.track.shape[1]                                          # ln R right after the track inputs


def fit_eval(T, inp, form, tr, va, te):
    import xgboost as xgb
    par = dict(ST.XGB, seed=0, nthread=6)
    if form == "quantiles":
        par.update(objective="reg:quantileerror", quantile_alpha=list(D.QUANTILES))
        b = xgb.train(par, xgb.QuantileDMatrix(inp.quantile_X(tr), label=T["x_t"][tr]), num_boost_round=ST.ROUNDS)
        return ST.track_loss(form, T, te, np.sort(b.predict(xgb.DMatrix(inp.quantile_X(te))), 1))
    X, y, w, _ = ST.cum_rows(T, inp, tr, thin_seed=1000)
    mono = ["0"] * X.shape[1]
    mono[inp.mono_index(X.shape[1])] = "-1"
    par.update(objective="binary:logistic", monotone_constraints="(" + ",".join(mono) + ")")
    dm = xgb.QuantileDMatrix(X, label=y, weight=w)
    del X
    b = xgb.train(par, dm, num_boost_round=ST.ROUNDS)
    S, _ = ST.cum_predict(b, T, inp, te)
    return ST.track_loss(form, T, te, S)


def main():
    out = {}
    for s in sys.argv[1:]:
        T = ST.load(s)
        G = groups(T)
        inps = {g: Plus(T, **spec) for g, spec in G.items()}
        ST.prune(T)
        ok = np.isfinite(T["x_t"])
        tr, va, te = (np.flatnonzero(ok & ~T["_test"] & ~T["_val"]), np.flatnonzero(ok & T["_val"]), np.flatnonzero(T["_test"]))
        ev, inv = np.unique(T["_key"][te], return_inverse=True)
        rng = np.random.default_rng(20261122)
        Wt = np.vstack([np.ones(len(ev))] + [rng.multinomial(len(ev), np.full(len(ev), 1 / len(ev))) for _ in range(ST.N_BOOT)])
        for form in ST.FORMS:
            L = {}
            for g, inp in inps.items():
                l, c = fit_eval(T, inp, form, tr, va, te)
                okl = np.isfinite(l)
                L[g] = (np.bincount(inv, weights=np.where(okl, l, 0), minlength=len(ev)), np.bincount(inv, weights=np.where(okl, c, 0), minlength=len(ev)))
                print(s, form, g, round(float(L[g][0].sum() / L[g][1].sum()), 5), flush=True)
            base = L["nothing (the final list)"]
            for g, (sl, sc) in L.items():
                d = (Wt @ sl) / (Wt @ sc) - (Wt @ base[0]) / (Wt @ base[1])
                out[f"{s}|{form}|{g}"] = {"loss": float(sl.sum() / sc.sum()), "change_vs_final": float(d[0]), "error": float(np.std(d[1:]))}
        del T, inps
        json.dump(out, open(SR.ROOT / "start_diagnosis.json", "w"), indent=1)


if __name__ == "__main__":
    main()
