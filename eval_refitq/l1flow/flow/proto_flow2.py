"""PROTOTYPE, second iteration (made after seeing the first run's test-file results; labelled as such).

Changes against proto_flow.py (first iteration), all on the generator side or in the model class:
  - conditioning gains the particle's straight-line crossing points with the eight SmartPixels surfaces (barrel
    layers at r = 2.85 / 5.95 / 10.3 / 14.5 cm: crossed outward or not, z at the crossing; discs at |z| = 25.6 /
    32.6 / 41.6 / 53.0 cm: crossed inside r 3.0-16 cm or not, r at the crossing) and the azimuth phi;
    surface positions from INVENTORY.md section 5 (measured on the clusters);
  - efficiency: gradient-boosted trees (HistGradientBoosting) instead of the small MLP;
  - layer mask: autoregressive over the 8 bits (bit k given the particle and bits 0..k-1), one boosted-tree
    classifier per bit, so every sampled mask is a legal 8-bit word and no "other" bucket is needed;
  - the flow is the same architecture, retrained with the larger conditioning.
Pass criteria: unchanged (proto_flow.py docstring). Same files: train TTbar 1,2,3,5,7,8,9,10; test 4, 6; H->tautau 7
files as a process-transfer test (both test sets were looked at for the first iteration).
"""
import json
import os
import pickle
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nsf  # noqa: E402
import proto_flow as P  # noqa: E402
from sklearn.ensemble import HistGradientBoostingClassifier  # noqa: E402

DET = P.DET
# FLOW_COLLECTION=ext: the same chain on the extended collection (L1TExtTrack -> L1TSmartPixelsExtTrack)
COLL = os.environ.get("FLOW_COLLECTION", "prompt")
EXT_KEYS = ["ext_idx"] + ["sxe_" + c for c in ("rInv", "phi", "tanL", "z0", "d0", "spixLayerHitMask",
                                               "spixRefitPerformed")]
if COLL == "ext":
    P.LOAD += EXT_KEYS
    _load_prompt = P.load

    def _load_ext(sample, files):
        d = _load_prompt(sample, files)
        d["trk_idx"] = d["ext_idx"]
        for c in ("rInv", "phi", "tanL", "z0", "d0", "spixLayerHitMask", "spixRefitPerformed"):
            d["spx_" + c] = d["sxe_" + c]
        return d

    P.load = _load_ext
OUT = os.path.join(HERE, f"proto_{DET}_v2" + ("_ext" if COLL == "ext" else ""))
EVAL_ONLY = os.environ.get("EVAL_ONLY") == "1"
R_BARREL = [2.85, 5.95, 10.3, 14.5]
Z_DISC = [25.6, 32.6, 41.6, 53.0]


def crossing_features(d):
    vx, vy, vz = (d[k].astype(np.float64) for k in ("tp_vx", "tp_vy", "tp_vz"))
    phi = d["tp_phi"].astype(np.float64)
    tl = np.sinh(d["tp_eta"].astype(np.float64))
    ux, uy = np.cos(phi), np.sin(phi)
    pu, p2 = vx * ux + vy * uy, vx * vx + vy * vy
    f = []
    for R in R_BARREL:
        ok = p2 < R * R
        s = -pu + np.sqrt(np.clip(pu * pu - p2 + R * R, 0, None))
        f += [ok.astype(np.float32), np.where(ok, (vz + s * tl) / 20.0, 0.0)]
    for Z in Z_DISC:
        zt = Z * np.sign(tl)
        s = (zt - vz) / np.where(np.abs(tl) > 1e-6, tl, 1e-6)
        r = np.hypot(vx + s * ux, vy + s * uy)
        ok = (s > 0) & (r > 3.0) & (r < 16.0)
        f += [ok.astype(np.float32), np.where(s > 0, np.minimum(r, 60.0) / 15.0, -1.0)]
    f += [phi]
    return np.stack(f, 1).astype(np.float32)


def gen2(d):
    return np.concatenate([P.gen_features(d), crossing_features(d)], 1)


def hgb(seed=0, it=300):
    return HistGradientBoostingClassifier(max_iter=it, learning_rate=0.1, max_leaf_nodes=63, random_state=seed,
                                          early_stopping=True, validation_fraction=0.1, n_iter_no_change=15)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(P.SEED)
    torch.manual_seed(P.SEED)
    t_all = time.time()
    rep = {"detector_scenario": DET, "iteration": 2, "collection": COLL}
    train, test = P.load("ttbar", P.TRAIN_FILES), P.load("ttbar", P.TEST_FILES)
    htt = P.load("htt", [1, 2, 3, 4, 5, 7, 8])
    evkey = lambda d: d["ids"][:, 2] * 100 + d["file"]  # noqa: E731
    eff_pop = lambda d: (d["tp_pt"] > 1.5) & (np.abs(d["tp_eta"]) < 2.5)  # noqa: E731
    trk_pop = lambda d: (d["trk_idx"] >= 0) & (d["tp_pt"] > 2) & (np.abs(d["tp_eta"]) < 2.4)  # noqa: E731
    mpath = os.path.join(OUT, "proto2_models.pkl")
    ck = pickle.load(open(mpath, "rb")) if EVAL_ONLY else {}

    # ---- efficiency (trees) ----
    se = eff_pop(train)
    xg = gen2(train)[se]
    mu, sd = xg.mean(0), xg.std(0) + 1e-6
    norm = lambda x: ((x - mu) / sd).astype(np.float32)  # noqa: E731
    t0 = time.time()
    if EVAL_ONLY:
        eff = ck["eff"]
    else:
        eff = hgb(1).fit(xg, (train["trk_idx"][se] >= 0).astype(int))
    rep["efficiency_train"] = {"n": int(se.sum()), "seconds": None if EVAL_ONLY else time.time() - t0,
                               "iterations": int(eff.n_iter_)}
    print("eff", rep["efficiency_train"], flush=True)

    # ---- layer mask: autoregressive bits (trees) ----
    st = trk_pop(train)
    xm = gen2(train)[st]
    masks_tr = np.nan_to_num(train["spx_spixLayerHitMask"][st]).astype(int)
    bits_tr = (masks_tr[:, None] >> np.arange(8)[None, :]) & 1
    t0 = time.time()
    if EVAL_ONLY:
        bitm = ck["bits"]
    else:
        bitm = []
        for k in range(8):
            yk = bits_tr[:, k]
            if yk.min() == yk.max():
                bitm.append(float(yk[0]))
                continue
            bitm.append(hgb(10 + k, 200).fit(np.concatenate([xm, bits_tr[:, :k]], 1), yk))
    rep["mask_train"] = {"n": int(st.sum()), "seconds": None if EVAL_ONLY else time.time() - t0}
    print("mask", rep["mask_train"], flush=True)

    def sample_masks(x):
        b = np.zeros((len(x), 8), int)
        for k in range(8):
            if isinstance(bitm[k], float):
                b[:, k] = int(bitm[k])
                continue
            p = bitm[k].predict_proba(np.concatenate([x, b[:, :k]], 1))[:, 1]
            b[:, k] = (rng.random(len(x)) < p).astype(int)
        return (b << np.arange(8)[None, :]).sum(1)

    def mask_feats(m):
        bb = ((m[:, None] >> np.arange(8)[None, :]) & 1).astype(np.float32)
        return np.concatenate([bb, bb.sum(1, keepdims=True) / 4.0], 1)

    # ---- flow ----
    res_tr = P.residuals(train)[st]
    pt_tr, ae_tr = train["tp_pt"][st], np.abs(train["tp_eta"][st])
    stab = ck["stab"] if EVAL_ONLY else P.scale_table(pt_tr, ae_tr, res_tr)
    y_tr = np.arcsinh(res_tr / P.scales(stab, pt_tr, ae_tr)).astype(np.float32)
    ctx_tr = np.concatenate([norm(xm), mask_feats(masks_tr)], 1).astype(np.float32)
    ev_tr = evkey(train)[st]
    uev = np.unique(ev_tr)
    val_ev = set(rng.choice(uev, len(uev) // 10, replace=False).tolist())
    isval = np.array([e in val_ev for e in ev_tr])
    flow = nsf.CondNSF(5, ctx_tr.shape[1], n_layers=8, hidden=128, bins=8, emb=32, seed=P.SEED)
    if EVAL_ONLY:
        flow.load_state_dict(ck["flow"])
    else:
        opt = torch.optim.Adam(flow.parameters(), lr=2e-3)
        Xt, Ct = torch.as_tensor(y_tr[~isval]), torch.as_tensor(ctx_tr[~isval])
        Xv, Cv = torch.as_tensor(y_tr[isval]), torch.as_tensor(ctx_tr[isval])
        bs, n, max_ep = 2048, len(Xt), 60
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max_ep * ((n + bs - 1) // bs))
        best, best_state, bad, hist = 1e9, None, 0, []
        g = torch.Generator().manual_seed(P.SEED)
        t0 = time.time()
        for ep in range(max_ep):
            flow.train()
            perm = torch.randperm(n, generator=g)
            tot = 0.0
            for i in range(0, n, bs):
                b = perm[i:i + bs]
                loss = -flow.log_prob(Xt[b], Ct[b]).mean()
                opt.zero_grad()
                loss.backward()
                nn.utils.clip_grad_norm_(flow.parameters(), 5.0)
                opt.step()
                sched.step()
                tot += loss.item() * len(b)
            flow.eval()
            with torch.no_grad():
                vl = float(-flow.log_prob(Xv, Cv).mean())
            hist.append((ep, tot / n, vl, time.time() - t0))
            print(f"  flow epoch {ep} train {tot / n:.4f} val {vl:.4f} ({time.time() - t0:.0f} s)", flush=True)
            if vl < best - 1e-4:
                best, bad, best_state = vl, 0, {k: v.clone() for k, v in flow.state_dict().items()}
            else:
                bad += 1
            if bad >= 5 or time.time() - t0 > P.FLOW_MAX_S:
                break
        flow.load_state_dict(best_state)
        rep["flow_train"] = {"n_train": int(n), "n_val": int(len(Xv)), "epochs": len(hist),
                             "seconds": time.time() - t0, "best_val_nll": best, "history": hist,
                             "n_params": int(sum(p.numel() for p in flow.parameters()))}
        pickle.dump({"eff": eff, "bits": bitm, "flow": flow.state_dict(), "mu": mu, "sd": sd, "stab": stab},
                    open(mpath, "wb"))
    flow.eval()

    def generate(d, s_, real_mask=False):
        x = gen2(d)[s_]
        m = np.nan_to_num(d["spx_spixLayerHitMask"][s_]).astype(int) if real_mask else sample_masks(x)
        ctx = torch.as_tensor(np.concatenate([norm(x), mask_feats(m)], 1).astype(np.float32))
        gg = torch.Generator().manual_seed(P.SEED + 7)
        y = np.concatenate([flow.sample(ctx[i:i + 8192], generator=gg).numpy() for i in range(0, len(ctx), 8192)])
        sc = P.scales(stab, d["tp_pt"][s_], np.abs(d["tp_eta"][s_]))
        return y, np.sinh(np.clip(y, -30, 30)) * sc, m, norm(x)

    def knn_donor(d, s_, k=10):
        from sklearn.neighbors import NearestNeighbors
        cols = [0, 1, 3, 4, 5, 6, 8] + list(range(10, 16))
        a = np.concatenate([norm(xm)[:, cols], mask_feats(masks_tr)], 1)
        b = np.concatenate([norm(gen2(d)[s_])[:, cols],
                            mask_feats(np.nan_to_num(d["spx_spixLayerHitMask"][s_]).astype(int))], 1)
        _, idx = NearestNeighbors(n_neighbors=k).fit(a).kneighbors(b)
        return y_tr[idx[np.arange(len(b)), rng.integers(0, k, len(b))]]

    def wt_table(res, res_gen, sel_bins):
        out = []
        for bn, b_ in sel_bins:
            row = {"bin": bn, "n": int(b_.sum())}
            for k, p in enumerate(P.PARAMS):
                r_, g_ = res[b_, k], res_gen[b_, k]
                w_r, w_g = np.quantile(np.abs(r_), 0.68), np.quantile(np.abs(g_), 0.68)
                bsr = []
                for _ in range(100):
                    ii = rng.integers(0, len(r_), len(r_))
                    jj = rng.integers(0, len(g_), len(g_))
                    bsr.append(np.quantile(np.abs(g_[jj]), 0.68) / np.quantile(np.abs(r_[ii]), 0.68))
                t_r, t_g = np.mean(np.abs(r_) > 3 * w_r), np.mean(np.abs(g_) > 3 * w_r)
                t10_r, t10_g = np.mean(np.abs(r_) > 10 * w_r), np.mean(np.abs(g_) > 10 * w_r)
                n_ = len(r_)
                row[p] = {"w68_real": float(w_r), "w68_gen": float(w_g), "ratio": float(w_g / w_r),
                          "ratio_sd": float(np.std(bsr)), "tail3_real": float(t_r), "tail3_gen": float(t_g),
                          "tail3_sd": float(np.sqrt((t_r * (1 - t_r) + t_g * (1 - t_g)) / n_)),
                          "tail10_real": float(t10_r), "tail10_gen": float(t10_g)}
            out.append(row)
        return out

    def evaluate(d, name):
        s_ = trk_pop(d)
        res = P.residuals(d)[s_]
        sc = P.scales(stab, d["tp_pt"][s_], np.abs(d["tp_eta"][s_]))
        y_real = np.arcsinh(res / sc)
        ev = evkey(d)[s_]
        m_real = np.nan_to_num(d["spx_spixLayerHitMask"][s_]).astype(int)
        y_gen, res_gen, m_gen, xn = generate(d, s_)
        y_genm, res_genm, _, _ = generate(d, s_, real_mask=True)
        donor = knn_donor(d, s_)
        gauss = np.arcsinh(rng.standard_normal(y_real.shape))
        fr = lambda y, m: np.concatenate([xn, mask_feats(m), y], 1)  # noqa: E731
        disp = np.hypot(d["tp_vx"][s_], d["tp_vy"][s_]) > 1.0
        o = {"n_tracks": int(s_.sum()), "n_events": int(len(np.unique(ev))), "n_displaced_r_gt_1cm": int(disp.sum())}
        o["c2st_flow_full_chain"] = P.c2st(fr(y_real, m_real), fr(y_gen, m_gen), ev, ev)
        o["c2st_flow_given_real_mask"] = P.c2st(fr(y_real, m_real), fr(y_genm, m_real), ev, ev)
        o["c2st_gauss_given_real_mask"] = P.c2st(fr(y_real, m_real), fr(gauss, m_real), ev, ev)
        o["c2st_knn_donor_given_real_mask"] = P.c2st(fr(y_real, m_real), fr(donor, m_real), ev, ev)
        o["c2st_mask_only"] = P.c2st(np.concatenate([xn, mask_feats(m_real)], 1),
                                     np.concatenate([xn, mask_feats(m_gen)], 1), ev, ev)
        o["c2st_flow_full_chain_displaced"] = P.c2st(fr(y_real, m_real)[disp], fr(y_gen, m_gen)[disp], ev[disp],
                                                     ev[disp])
        o["c2st_flow_given_real_mask_displaced"] = P.c2st(fr(y_real, m_real)[disp], fr(y_genm, m_real)[disp],
                                                          ev[disp], ev[disp])
        o["c2st_knn_donor_given_real_mask_displaced"] = P.c2st(fr(y_real, m_real)[disp], fr(donor, m_real)[disp],
                                                               ev[disp], ev[disp])
        h = np.isin(ev, np.unique(ev)[::2])
        o["c2st_real_vs_real_halves"] = P.c2st(fr(y_real, m_real)[h], fr(y_real, m_real)[~h], ev[h], ev[~h] + 1)
        hd = h & disp
        o["c2st_real_vs_real_halves_displaced"] = P.c2st(fr(y_real, m_real)[hd], fr(y_real, m_real)[~h & disp],
                                                         ev[hd], ev[~h & disp] + 1)
        pt, ae = d["tp_pt"][s_], np.abs(d["tp_eta"][s_])
        r = np.hypot(d["tp_vx"][s_], d["tp_vy"][s_])
        bins = [("pT 2-5, |eta|<1.1", (pt < 5) & (ae < 1.1)), ("pT>=5, |eta|<1.1", (pt >= 5) & (ae < 1.1)),
                ("pT 2-5, |eta| 1.1-1.8", (pt < 5) & (ae >= 1.1) & (ae < 1.8)),
                ("pT>=5, |eta| 1.1-1.8", (pt >= 5) & (ae >= 1.1) & (ae < 1.8)),
                ("pT 2-5, |eta| 1.8-2.4", (pt < 5) & (ae >= 1.8)), ("pT>=5, |eta| 1.8-2.4", (pt >= 5) & (ae >= 1.8)),
                ("r_prod 1-5 cm", (r > 1) & (r < 5)), ("r_prod 5-40 cm", (r >= 5) & (r < 40)),
                ("muons", np.abs(d["tp_pdgId"][s_]) == 13)]
        o["widths_tails_full_chain"] = wt_table(res, res_gen, bins)
        o["widths_tails_given_real_mask"] = wt_table(res, res_genm, bins)
        pe = eff_pop(d)
        p_eff = eff.predict_proba(gen2(d)[pe])[:, 1]
        y_e = d["trk_idx"][pe] >= 0
        rr = np.hypot(d["tp_vx"][pe], d["tp_vy"][pe])
        o["c2st_efficiency"] = P.c2st(np.concatenate([gen2(d)[pe], y_e[:, None]], 1),
                                      np.concatenate([gen2(d)[pe], (rng.random(len(p_eff)) < p_eff)[:, None]], 1),
                                      evkey(d)[pe], evkey(d)[pe])
        eb = {}
        for var, vals_, edges in (("pT", d["tp_pt"][pe], [1.5, 1.8, 2.0, 2.2, 2.5, 3, 4, 6, 10, 30, 1e9]),
                                  ("|eta|", np.abs(d["tp_eta"][pe]), [0, 0.4, 0.8, 1.1, 1.4, 1.8, 2.1, 2.5]),
                                  ("r_prod [cm]", rr, [0, 0.05, 0.5, 2, 5, 10, 20, 40, 1e9]),
                                  ("env_all", d["env_all"][pe], [0, 2, 4, 8, 16, 1e9]),
                                  ("|z0| [cm]", np.abs(d["tp_z0"][pe]), [0, 5, 10, 15, 20, 30, 1e9])):
            rows = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                b_ = (vals_ >= lo) & (vals_ < hi) & (d["tp_pt"][pe] > (2.0 if var != "pT" else 0))
                if b_.sum() == 0:
                    continue
                er, eg = y_e[b_].mean(), p_eff[b_].mean()
                rows.append([lo, hi, int(b_.sum()), float(er), float(eg), float(np.sqrt(er * (1 - er) / b_.sum()))])
            eb[var] = rows
        o["efficiency_bins"] = eb
        np.savez_compressed(os.path.join(OUT, f"eval_{name}.npz"), res_real=res, res_gen=res_gen, res_genm=res_genm,
                            y_real=y_real, y_gen=y_gen, y_genm=y_genm, m_real=m_real, m_gen=m_gen, pt=pt, aeta=ae,
                            rprod=r, ev=ev, pdg=d["tp_pdgId"][s_])
        return o

    t_ev = time.time()
    for nm, dd in (("test_ttbar", test), ("transfer_htt", htt)):
        rep[nm] = evaluate(dd, nm)
        print(nm, json.dumps({k: round(v, 3) for k, v in rep[nm].items() if k.startswith("c2st")}), flush=True)
    rep["eval_seconds"] = time.time() - t_ev
    rep["total_seconds"] = time.time() - t_all
    json.dump(rep, open(os.path.join(OUT, "proto2_report.json"), "w"), indent=1)
    print("total", rep["total_seconds"])


if __name__ == "__main__":
    main()
