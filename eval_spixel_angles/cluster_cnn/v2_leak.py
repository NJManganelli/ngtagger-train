"""Leak / tell test + hybrid ("feed truth where we have it") schemes, barrel and disc ID1-4 test events, ALL clusters.

Classifier: HGB, target = unlinked (no TP), trained on even test events, AUC on odd ones.
Feature bases: F0 = shape (sizeX, sizeY, size, charge, layer/disk); F1 = F0 + position (global r, |z|, localX, localY, zOutward).
Angle sources per cluster:
  <model>          : the CNN everywhere (no truth used at inference)
  hybrid_k{K}      : TP-linked with helix-consistent truth (any pT) -> truth + K x payload shift (the SmartPixels response,
                     JSON evaluated at the true angles, K = widening); everything else (unlinked, inconsistent/neutral TP)
                     -> the CNN <model>
  hybrid_cnnres    : as hybrid, but linked-consistent -> truth + a residual resampled from the CNN's own residuals in the
                     same (surface, true-angle bin) on the OTHER event half (i.e. a payload built from the CNN response)
  cnn_sampled / hybrid_k1.5_post (GNLL heads): non-truth clusters get a draw atan(mean) + sigma*N from the CNN's predictive
                     distribution; linked-consistent get truth + 1.5 x payload shift. Strong probe: classifier also sees the
                     CNN mean and sigma (tests the calibration of the draw). GNLL pulls reported.
  hybrid_k1.5_emp  : as _post, but the draw is mean + an EMPIRICAL residual (truth - mean) of linked-consistent clusters from
                     the other event half in the same (surface, predicted-angle bin, sigma quintile) cell (calibrated by construction)
  hybrid_k1.5_knn  : as _emp, but the residual pair comes from one of the 10 nearest linked-consistent clusters in standardised
                     (shape, position, CNN mean, CNN sigma) space (conditional calibration)
  hybrid_knn_uniform_k1.5 : pseudo-truth = TP truth (linked-consistent) or the kNN draw; EVERY cluster = pseudo-truth + 1.5 x
                     payload shift at the pseudo-truth (the RECOMMENDED form: one response model for all clusters)
  hybrid_{post,emp}_uniform_k1.5 : the same uniform response with the Gaussian (GNLL) or the binned empirical draw as pseudo-truth
Prompt-prior diagnostics: for unlinked clusters with a PSimHit (signal only, ~1.5%), CNN vs PSimHit angle; and for all
clusters the fraction whose angle is within 3 deg of the prompt-pointing (origin) direction.
usage: v2_leak.py <barrel_model_tag> <disc_model_tag> [more pairs...]    ('prod' = production base/disc CNN)
"""
import os, sys, json, numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from v2_common import V2, HERE, deg, smad
from v2_eval import payload_eval, E

A = os.path.join(V2, "arrays"); R = os.path.join(HERE, "results")
COLS = ["row", "event", "subdet", "layer", "disk", "linkClass", "tpPt", "tpCharge", "tpLocalCotAlpha", "tpLocalCotBeta", "hxOk",
        "hxDist", "sizeX", "sizeY", "size", "charge", "globalR", "globalZ", "localX", "localY", "zOutward", "cotA_geo", "cotB_geo",
        "shN", "shCotAlpha", "shCotBeta"]
pairs = sys.argv[1:] or ["prod", "prod"]
rng = np.random.default_rng(3)


def auc(X, y, half, nmax=1_000_000):
    tr = np.where(half)[0]
    if len(tr) > nmax:
        tr = rng.choice(tr, nmax, replace=False)
    clf = HistGradientBoostingClassifier(max_iter=200, max_leaf_nodes=31, learning_rate=0.1, random_state=1).fit(X[tr], y[tr])
    return float(roc_auc_score(y[~half], clf.predict_proba(X[~half])[:, 1]))


def cnn(tag, reg, m, sig=False):
    if tag == "prod":
        o = pd.read_parquet("/Volumes/WDMac/smartpixels_scratch/cluster_cnn_preds/predictions_test_all.parquet",
                            columns=["row", "base_cotA", "base_cotB", "disc_cotA", "disc_cotB"]).set_index("row").loc[m.row.values]
        k = "base" if reg == "barrel" else "disc"
        return o[f"{k}_cotA"].values, o[f"{k}_cotB"].values
    P = pd.read_parquet(os.path.join(V2, "preds", f"{tag}.parquet")).set_index("row").reindex(m.row.values)
    if sig:
        return (P.sigA_deg.values, P.sigB_deg.values) if "sigA_deg" in P else (None, None)
    return P.cotA.values, P.cotB.values


out = {}
for i in range(0, len(pairs), 2):
    for reg, tag in (("barrel", pairs[i]), ("disc", pairs[i + 1])):
        m = pd.read_parquet(os.path.join(A, f"{reg}_test_meta.parquet"), columns=COLS)
        L = "layer" if reg == "barrel" else "disk"
        y = (m.linkClass == 1).values.astype(int)
        ev = np.sort(m.event.unique()); half = m.event.isin(ev[::2]).values
        valid = ((m.linkClass == 2) & (m.tpCharge != 0) & (m.tpLocalCotAlpha > -900)).values
        cons = valid & (m.hxOk == 1).values & (m.hxDist < 1.0).values
        classes = {"linked, helix-consistent truth (-> payload)": float(cons.mean()),
                   "linked, truth invalid/neutral/inconsistent (-> CNN)": float(((m.linkClass == 2).values & ~cons).mean()),
                   "unlinked (-> CNN)": float(y.mean()),
                   "unlinked with a PSimHit (signal only)": float(((m.linkClass == 1) & (m.shN > 0) & (m.shCotAlpha > -900)).mean())}
        cA, cB = cnn(tag, reg, m)
        ta = np.where(valid, m.tpLocalCotAlpha.values, 0.0); tb = np.where(valid, m.tpLocalCotBeta.values, 0.0)
        mm = m.assign(tpLocalCotAlpha=ta, tpLocalCotBeta=tb)
        plA, plB = payload_eval(mm)
        shA, shB = plA - ta, plB - tb
        src = {tag: (cA, cB)}
        for K in (1.0, 1.5, 3.0):
            src[f"hybrid_k{K}"] = (np.where(cons, ta + K * shA, cA), np.where(cons, tb + K * shB, cB))
        # CNN-residual resampling in (surface, true-angle bin), donor = other event half
        hA, hB = cA.copy(), cB.copy()
        for ang, t, c, h in (("A", ta, cA, hA), ("B", tb, cB, hB)):
            bins = np.digitize(deg(t), E[ang])
            res = deg(c) - deg(t)
            key = m[L].values * 1000 + bins
            for hf in (True, False):
                donor = cons & (half != hf) & np.isfinite(res); tgt = cons & (half == hf)
                dk = pd.Series(res[donor]).groupby(key[donor])
                pools = {k: v.values for k, v in dk}
                for k in np.unique(key[tgt]):
                    ii = np.where(tgt & (key == k))[0]
                    pool = pools.get(k)
                    if pool is None or len(pool) < 20:
                        continue
                    h[ii] = np.tan(np.radians(np.clip(deg(t[ii]) + rng.choice(pool, len(ii)), -89.9, 89.9)))
        src["hybrid_cnnres"] = (hA, hB)
        # posterior sampling (GNLL heads only): non-truth clusters get atan(mean) + sigma * N; linked-consistent get
        # truth + 1.5 x payload shift (= the target response by construction)
        sA, sB = cnn(tag, reg, m, sig=True)
        extra = {}
        if sA is not None:
            zA, zB = rng.standard_normal(len(m)), rng.standard_normal(len(m))
            dA = np.tan(np.radians(np.clip(deg(cA) + sA * zA, -89.9, 89.9))); dB = np.tan(np.radians(np.clip(deg(cB) + sB * zB, -89.9, 89.9)))
            src["cnn_sampled"] = (dA, dB)
            src["hybrid_k1.5_post"] = (np.where(cons, ta + 1.5 * shA, dA), np.where(cons, tb + 1.5 * shB, dB))
            # EMPIRICAL calibrated draw: mean + a residual (truth - mean) drawn from linked-consistent clusters of the OTHER
            # event half in the same cell (surface, predicted-angle bin, sigma quintile)
            eA, eB = cA.copy(), cB.copy()
            for ang, t, c, sg, h in (("A", ta, cA, sA, eA), ("B", tb, cB, sB, eB)):
                qs = np.nanquantile(sg, [0.2, 0.4, 0.6, 0.8])
                key = (m[L].values * 1000 + np.digitize(deg(c), E[ang])) * 10 + np.digitize(sg, qs)
                res_ = deg(t) - deg(c)
                for hf in (True, False):
                    donor = cons & (half != hf) & np.isfinite(res_); tgt = ~cons & (half == hf)
                    pools = {k: v.values for k, v in pd.Series(res_[donor]).groupby(key[donor])}
                    for k in np.unique(key[tgt]):
                        ii = np.where(tgt & (key == k))[0]; pool = pools.get(k)
                        r_ = rng.choice(pool, len(ii)) if pool is not None and len(pool) >= 20 else sg[ii] * rng.standard_normal(len(ii))
                        h[ii] = np.tan(np.radians(np.clip(deg(c[ii]) + r_, -89.9, 89.9)))
            src["hybrid_k1.5_emp"] = (np.where(cons, ta + 1.5 * shA, eA), np.where(cons, tb + 1.5 * shB, eB))
            # kNN-conditioned draw: residual pair (A, B) of one of the 10 nearest linked-consistent clusters (other event half,
            # <= 600k donors) in standardised (shape, position, CNN mean, CNN sigma) space
            from sklearn.neighbors import NearestNeighbors
            Z = np.c_[m.sizeX, m.sizeY, m.charge, m[L], m.globalR, np.abs(m.globalZ), m.localX, m.localY, m.zOutward,
                      deg(cA), deg(cB), sA, sB].astype(np.float64)
            Z = (Z - np.nanmean(Z, 0)) / np.where(np.nanstd(Z, 0) > 0, np.nanstd(Z, 0), 1)
            kA, kB = cA.copy(), cB.copy()
            rA, rB = deg(ta) - deg(cA), deg(tb) - deg(cB)
            for hf in (True, False):
                dn = np.where(cons & (half != hf) & np.isfinite(rA + rB) & np.isfinite(Z).all(1))[0]
                dn = rng.choice(dn, min(len(dn), 600_000), replace=False)
                tg = np.where(~cons & (half == hf) & np.isfinite(Z).all(1))[0]
                nn = NearestNeighbors(n_neighbors=10).fit(Z[dn])
                _, idx = nn.kneighbors(Z[tg])
                pick = dn[idx[np.arange(len(tg)), rng.integers(0, 10, len(tg))]]
                kA[tg] = np.tan(np.radians(np.clip(deg(cA[tg]) + rA[pick], -89.9, 89.9)))
                kB[tg] = np.tan(np.radians(np.clip(deg(cB[tg]) + rB[pick], -89.9, 89.9)))
            src["hybrid_k1.5_knn"] = (np.where(cons, ta + 1.5 * shA, kA), np.where(cons, tb + 1.5 * shB, kB))
            # UNIFORM response: pseudo-truth T = TP truth (linked-consistent) or the kNN draw (all others); EVERY cluster then
            # gets T + 1.5 x payload shift evaluated at T (the SmartPixels response widened to the target)
            TA, TB = np.where(cons, ta, kA), np.where(cons, tb, kB)
            qA, qB = payload_eval(m.assign(tpLocalCotAlpha=TA, tpLocalCotBeta=TB))
            src["hybrid_knn_uniform_k1.5"] = (TA + 1.5 * (qA - TA), TB + 1.5 * (qB - TB))
            for nm, (dA_, dB_) in (("post", (dA, dB)), ("emp", (eA, eB))):   # production-friendly pseudo-truth draws
                TA, TB = np.where(cons, ta, dA_), np.where(cons, tb, dB_)
                qA, qB = payload_eval(m.assign(tpLocalCotAlpha=TA, tpLocalCotBeta=TB))
                src[f"hybrid_{nm}_uniform_k1.5"] = (TA + 1.5 * (qA - TA), TB + 1.5 * (qB - TB))
            for ang, t, c, sg in (("A", ta, cA, sA), ("B", tb, cB, sB)):
                pull = (deg(t) - deg(c)) / sg
                for nm, s_ in (("linked_consistent", cons), ("IL2-4/ID linked_consistent", cons & ((m[L].values >= 2) if reg == "barrel" else True))):
                    pu = pull[s_ & np.isfinite(pull)]
                    extra[f"pull {ang} {nm}: smad / frac|pull|>3"] = [smad(pu), float(np.mean(np.abs(pu) > 3))]
        F0 = np.c_[m.sizeX, m.sizeY, m["size"], m.charge, m[L]]
        F1 = np.c_[F0, m.globalR, np.abs(m.globalZ), m.localX, m.localY, m.zOutward]
        res = {"classes": classes, "F0 shape only": auc(F0, y, half), "F1 shape+position": auc(F1, y, half), **extra}
        if sA is not None:
            base_probe = np.c_[F1, cA, cB, sA, sB]
            res["F1 + CNN mean & sigma (no angle source)"] = auc(base_probe, y, half)
            res["F1 + hybrid_k1.5_post + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src["hybrid_k1.5_post"][0], src["hybrid_k1.5_post"][1]], y, half)
            for nm in ("post", "emp"):
                res[f"F1 + hybrid_{nm}_uniform_k1.5 + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src[f"hybrid_{nm}_uniform_k1.5"][0], src[f"hybrid_{nm}_uniform_k1.5"][1]], y, half)
            res["F1 + hybrid_knn_uniform_k1.5 + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src["hybrid_knn_uniform_k1.5"][0], src["hybrid_knn_uniform_k1.5"][1]], y, half)
            res["F1 + hybrid_k1.5_knn + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src["hybrid_k1.5_knn"][0], src["hybrid_k1.5_knn"][1]], y, half)
            res["F1 + hybrid_k1.5_emp + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src["hybrid_k1.5_emp"][0], src["hybrid_k1.5_emp"][1]], y, half)
            res["F1 + hybrid_k1.5 (no sampling) + CNN mean & sigma (strong probe)"] = auc(np.c_[base_probe, src["hybrid_k1.5"][0], src["hybrid_k1.5"][1]], y, half)
        for s, (a_, b_) in src.items():
            if os.environ.get("LEAK_FAST") and s not in (tag, "hybrid_k1.5", "hybrid_k1.5_emp", "hybrid_k1.5_knn", "hybrid_knn_uniform_k1.5", "hybrid_post_uniform_k1.5", "hybrid_emp_uniform_k1.5", "cnn_sampled"):
                continue
            res[f"F0 + angles[{s}]"] = auc(np.c_[F0, a_, b_], y, half)
            res[f"F1 + angles[{s}]"] = auc(np.c_[F1, a_, b_], y, half)
            res[f"F1 + angles + prompt-pointing residual[{s}]"] = auc(np.c_[F1, a_, b_, deg(a_) - deg(m.cotA_geo.values),
                                                                       deg(b_) - deg(m.cotB_geo.values)], y, half)
        # prompt-prior diagnostics
        ush = ((m.linkClass == 1) & (m.shN > 0) & (m.shCotAlpha > -900)).values
        pp = {}
        for nm, (a_, b_) in [("cnn", (cA, cB)), ("psimhit_truth", (m.shCotAlpha.values, m.shCotBeta.values))]:
            for cl, s in [("unlinked", y == 1), ("unlinked_w_psimhit", ush), ("linked_consistent", cons)]:
                if nm == "psimhit_truth" and cl != "unlinked_w_psimhit":
                    continue
                pp[f"{nm}|{cl}|frac |beta-beta_prompt|<3deg"] = float(np.mean(np.abs(deg(b_[s]) - deg(m.cotB_geo.values[s])) < 3))
                pp[f"{nm}|{cl}|frac |alpha-alpha_prompt|<3deg"] = float(np.mean(np.abs(deg(a_[s]) - deg(m.cotA_geo.values[s])) < 3))
        pp["truth|linked_consistent|frac |beta-beta_prompt|<3deg"] = float(np.mean(np.abs(deg(tb[cons]) - deg(m.cotB_geo.values[cons])) < 3))
        for ang, c, t in (("A", cA, m.shCotAlpha.values), ("B", cB, m.shCotBeta.values)):
            r = deg(c[ush]) - deg(t[ush])
            pp[f"cnn vs psimhit (unlinked) {ang}: smad_deg"] = smad(r)
            pp[f"cnn vs psimhit (unlinked) {ang}: sign_acc|true|>10"] = float(np.mean((np.sign(c) == np.sign(t))[ush & (np.abs(deg(t)) > 10)]))
            pp[f"cnn vs psimhit (unlinked) {ang}: frac|res|>10"] = float(np.mean(np.abs(r) > 10))
        res["prompt_prior"] = pp
        out[f"{reg}:{tag}"] = res
        print(reg, tag, json.dumps(res, indent=1), flush=True)
name = "_".join(pairs)[:80]
json.dump(out, open(os.path.join(R, f"v2_leak_{name}.json"), "w"), indent=1)
