"""PROTOTYPE: generator-level charged particle -> L1 prompt SmartPixels track ("implemented now"), one detector
scenario. Evidence of feasibility only (in-sample design, small sample); NOT a validated model.

Chain (each piece conditioned on generator-side quantities only):
  1. efficiency classifier  P(prompt OT track matched | particle)               small MLP, BCE
  2. layer-mask classifier  P(SmartPixels accepted-hit layer mask | particle)  small MLP, softmax over 32 classes
  3. conditional spline flow p(5 helix residuals | particle, mask)              plain-torch NSF (nsf.py)
Target track: L1TSmartPixelsTrack (refit where performed, else the OT pass-through), matched through
L1TTrack_tpIdx -> L1TSmartPixelsTrack_l1TrackIdx. Residuals: 1/R relative, phi0, tanL, z0, d0 (track - particle).

PASS CRITERIA, fixed before the first run (written 2026-11-13 about 23:07 CST; first run started about 23:09) for this prototype:
  C2ST  (HistGradientBoosting, 2-fold by event, real test tracks vs one generated track per real one,
         features = particle conditions + layer mask + 5 scaled residuals):  AUC <= 0.55 pass, 0.55-0.60 marginal.
  widths: 68 % half-width of each residual in 6 (pT x |eta|) bins: |gen/real - 1| <= max(5 %, 2 sd).
  tails:  share beyond 3 x the real 68 % half-width: ratio within max(20 %, 2 sd).
  efficiency: per bin of pT, |eta|, production radius, environment: |eps_gen - eps_real| <= max(0.02, 2 sd).
Limits: torch 2 threads, OMP 2 threads, < 3 GB, total training budget <= 15 min.
"""
import json
import os
import sys
import time

os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
import torch  # noqa: E402
import torch.nn as nn  # noqa: E402
import torch.nn.functional as F  # noqa: E402

torch.set_num_threads(2)
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import nsf  # noqa: E402

DET = os.environ.get("FLOW_DET", "AAAA")
TAB = os.path.join(HERE, "tp_tables")
OUT = os.path.join(HERE, "proto_" + DET)
TRAIN_FILES = [1, 2, 3, 5, 7, 8, 9, 10]
TEST_FILES = [4, 6]
KRINV = 0.011425697  # |rInv| * pT [GeV/cm], measured on the tracks (spread 1e-9)
SEED = 20261113
FLOW_MAX_S = float(os.environ.get("FLOW_MAX_S", 540))
EVAL_ONLY = os.environ.get("EVAL_ONLY") == "1"  # reload proto_models.pt (trained by an earlier run) and evaluate
PARAMS = ["rinv_rel", "phi0", "tanL", "z0", "d0"]
UNITS = ["(1/R)/(1/R)_true - 1", "rad", "", "cm", "cm"]

LOAD = ["ids", "tp_pt", "tp_eta", "tp_phi", "tp_charge", "tp_pdgId", "tp_evt", "tp_vx", "tp_vy", "tp_vz", "tp_d0",
        "tp_z0", "tp_phi0", "env_all", "env_hard", "trk_idx", "spx_idx", "spx_rInv", "spx_phi", "spx_tanL", "spx_z0",
        "spx_d0", "spx_spixLayerHitMask", "spx_spixRefitPerformed"]


def load(sample, files):
    parts = []
    for f in files:
        fn = os.path.join(TAB, f"{DET}_{sample}_f{f:02d}.npz")
        if not os.path.exists(fn):
            continue
        z = np.load(fn)
        d = {k: z[k] for k in LOAD}
        d["file"] = np.full(len(d["tp_pt"]), f, np.int16)
        parts.append(d)
    return {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}


def gen_features(d):
    """Generator-side conditioning only (truth of the particle; never reco)."""
    pt, eta = d["tp_pt"].astype(np.float64), d["tp_eta"].astype(np.float64)
    r = np.hypot(d["tp_vx"], d["tp_vy"])
    a = np.abs(d["tp_pdgId"])
    onehot = np.stack([a == 211, a == 321, a == 2212, a == 11, a == 13], 1).astype(np.float32)
    onehot = np.concatenate([onehot, (onehot.sum(1, keepdims=True) == 0)], 1)
    x = np.stack([np.log(pt), eta, np.abs(eta), d["tp_charge"], d["tp_z0"] / 10.0,
                  np.arcsinh(d["tp_d0"] / 0.01) / 5.0, np.log10(r + 1e-3), d["tp_vz"] / 30.0,
                  np.log1p(d["env_all"]), np.log1p(d["env_hard"])], 1).astype(np.float32)
    return np.concatenate([x, onehot], 1)


GEN_NAMES = ["log pT", "eta", "|eta|", "charge", "z0/10", "asinh(d0/100um)/5", "log10 r_prod", "vz/30",
             "log1p env_all", "log1p env_hard", "pion", "kaon", "proton", "electron", "muon", "other"]


def residuals(d):
    rinv_t = KRINV * d["tp_charge"] / d["tp_pt"]
    res = np.stack([d["spx_rInv"] / rinv_t - 1.0,
                    np.angle(np.exp(1j * (d["spx_phi"] - d["tp_phi0"]))),
                    d["spx_tanL"] - np.sinh(d["tp_eta"]),
                    d["spx_z0"] - d["tp_z0"],
                    d["spx_d0"] - d["tp_d0"]], 1)
    return res


PT_E = np.array([2, 2.5, 3, 4, 5, 7, 10, 20, 50, 1e9])
ETA_E = np.array([0, 0.4, 0.8, 1.1, 1.4, 1.8, 2.1, 2.4, 9])


def scale_table(pt, aeta, res):
    ip = np.clip(np.searchsorted(PT_E, pt, "right") - 1, 0, len(PT_E) - 2)
    ie = np.clip(np.searchsorted(ETA_E, aeta, "right") - 1, 0, len(ETA_E) - 2)
    tab = np.zeros((len(PT_E) - 1, len(ETA_E) - 1, res.shape[1]))
    glob = np.quantile(np.abs(res), 0.68, axis=0)
    for i in range(tab.shape[0]):
        for j in range(tab.shape[1]):
            s = (ip == i) & (ie == j)
            tab[i, j] = np.quantile(np.abs(res[s]), 0.68, axis=0) if s.sum() > 50 else glob
    return tab


def scales(tab, pt, aeta):
    ip = np.clip(np.searchsorted(PT_E, pt, "right") - 1, 0, len(PT_E) - 2)
    ie = np.clip(np.searchsorted(ETA_E, aeta, "right") - 1, 0, len(ETA_E) - 2)
    return tab[ip, ie]


class MLP(nn.Module):
    def __init__(self, nin, nout, hidden=128):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(nin, hidden), nn.SiLU(), nn.Linear(hidden, hidden), nn.SiLU(),
                                 nn.Linear(hidden, nout))

    def forward(self, x):
        return self.net(x)


def fit_classifier(x, y, nout, epochs, lr=2e-3, bs=4096, tag=""):
    g = torch.Generator().manual_seed(SEED)
    m = MLP(x.shape[1], nout)
    opt = torch.optim.Adam(m.parameters(), lr=lr)
    xt, yt = torch.as_tensor(x), torch.as_tensor(y)
    n = len(xt)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=epochs * ((n + bs - 1) // bs))
    t0 = time.time()
    for ep in range(epochs):
        perm = torch.randperm(n, generator=g)
        tot = 0.0
        for i in range(0, n, bs):
            b = perm[i:i + bs]
            out = m(xt[b])
            loss = (F.binary_cross_entropy_with_logits(out[:, 0], yt[b].float()) if nout == 1
                    else F.cross_entropy(out, yt[b].long()))
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item() * len(b)
        print(f"  {tag} epoch {ep} loss {tot / n:.4f} ({time.time() - t0:.0f} s)", flush=True)
    m.eval()
    return m, time.time() - t0


def c2st(feat_a, feat_b, ev_a, ev_b, seed=0):
    """Classifier two-sample test, 2-fold by event; returns AUC (0.5 = indistinguishable)."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.metrics import roc_auc_score
    X = np.concatenate([feat_a, feat_b])
    y = np.concatenate([np.zeros(len(feat_a)), np.ones(len(feat_b))])
    ev = np.concatenate([ev_a, ev_b])
    fold = (np.random.default_rng(seed).permutation(np.unique(ev)))
    half = set(fold[: len(fold) // 2].tolist())
    f = np.array([e in half for e in ev])
    scores = np.zeros(len(y))
    for k in (0, 1):
        tr = f if k == 0 else ~f
        clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, max_leaf_nodes=31, random_state=seed)
        clf.fit(X[tr], y[tr])
        scores[~tr] = clf.predict_proba(X[~tr])[:, 1]
    return float(roc_auc_score(y, scores))


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    torch.manual_seed(SEED)
    t_all = time.time()
    report = {"detector_scenario": DET, "train_files": TRAIN_FILES, "test_files": TEST_FILES}
    train, test = load("ttbar", TRAIN_FILES), load("ttbar", TEST_FILES)
    htt = load("htt", [1, 2, 3, 4, 5, 7, 8])
    evkey = lambda d: d["ids"][:, 2] * 100 + d["file"]  # noqa: E731  event key within a sample

    # ---------------- 1. efficiency ----------------
    def eff_pop(d):
        return (d["tp_pt"] > 1.5) & (np.abs(d["tp_eta"]) < 2.5)

    sel = eff_pop(train)
    xg = gen_features(train)[sel]
    mu, sd = xg.mean(0), xg.std(0) + 1e-6
    norm = lambda x: ((x - mu) / sd).astype(np.float32)  # noqa: E731
    y_eff = (train["trk_idx"][sel] >= 0).astype(np.float32)
    print(f"efficiency: {sel.sum()} particles, matched share {y_eff.mean():.3f}", flush=True)
    ck = torch.load(os.path.join(OUT, "proto_models.pt"), weights_only=False) if EVAL_ONLY else None
    if EVAL_ONLY:
        eff_model = MLP(xg.shape[1], 1)
        eff_model.load_state_dict(ck["eff_model"])
        eff_model.eval()
        t_eff = None
    else:
        eff_model, t_eff = fit_classifier(norm(xg), y_eff, 1, epochs=6, tag="eff")
    report["efficiency_train"] = {"n": int(sel.sum()), "seconds": t_eff}

    # ---------------- 2. layer mask ----------------
    def trk_pop(d):
        return (d["trk_idx"] >= 0) & (d["tp_pt"] > 2) & (np.abs(d["tp_eta"]) < 2.4)

    st = trk_pop(train)
    masks_tr = np.nan_to_num(train["spx_spixLayerHitMask"][st]).astype(int)
    vals, cnt = np.unique(masks_tr, return_counts=True)
    order = np.argsort(-cnt)
    top = ck["mask_top"] if EVAL_ONLY else vals[order[:31]]
    other_pool = masks_tr[~np.isin(masks_tr, top)]
    cls_of = {int(v): i for i, v in enumerate(top)}
    to_cls = lambda m: np.array([cls_of.get(int(v), 31) for v in m])  # noqa: E731
    report["mask_classes"] = {"top31_share": float(cnt[order[:31]].sum() / cnt.sum()), "n_masks": int(len(vals))}
    xg_t = norm(gen_features(train)[st])
    if EVAL_ONLY:
        mask_model = MLP(xg_t.shape[1], 32)
        mask_model.load_state_dict(ck["mask_model"])
        mask_model.eval()
        t_mask = None
    else:
        mask_model, t_mask = fit_classifier(xg_t, to_cls(masks_tr), 32, epochs=5, tag="mask")
    report["mask_train"] = {"n": int(st.sum()), "seconds": t_mask}

    def mask_feats(m):
        bits = ((m[:, None] >> np.arange(8)[None, :]) & 1).astype(np.float32)
        return np.concatenate([bits, bits.sum(1, keepdims=True) / 4.0], 1)

    def sample_masks(xn):
        with torch.no_grad():
            p = F.softmax(mask_model(torch.as_tensor(xn)), 1).numpy()
        c = (p.cumsum(1) > rng.random((len(p), 1))).argmax(1)
        m = np.where(c < 31, top[np.minimum(c, 30)], rng.choice(other_pool, len(c)))
        return m.astype(int)

    # ---------------- 3. flow ----------------
    res_tr = residuals(train)[st]
    pt_tr, ae_tr = train["tp_pt"][st], np.abs(train["tp_eta"][st])
    stab = ck["scale_table"] if EVAL_ONLY else scale_table(pt_tr, ae_tr, res_tr)
    y_tr = np.arcsinh(res_tr / scales(stab, pt_tr, ae_tr)).astype(np.float32)
    ctx_tr = np.concatenate([xg_t, mask_feats(masks_tr)], 1).astype(np.float32)
    ev_tr = evkey(train)[st]
    uev = np.unique(ev_tr)
    val_ev = set(rng.choice(uev, len(uev) // 10, replace=False).tolist())
    isval = np.array([e in val_ev for e in ev_tr])
    flow = nsf.CondNSF(5, ctx_tr.shape[1], n_layers=8, hidden=128, bins=8, emb=32, seed=SEED)
    opt = torch.optim.Adam(flow.parameters(), lr=2e-3)
    Xt, Ct = torch.as_tensor(y_tr[~isval]), torch.as_tensor(ctx_tr[~isval])
    Xv, Cv = torch.as_tensor(y_tr[isval]), torch.as_tensor(ctx_tr[isval])
    bs, n = 2048, len(Xt)
    max_ep = 60
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max_ep * ((n + bs - 1) // bs))
    best, best_state, bad, hist = 1e9, None, 0, []
    t0 = time.time()
    g = torch.Generator().manual_seed(SEED)
    print(f"flow: {n} train / {len(Xv)} val tracks, ctx {ctx_tr.shape[1]}", flush=True)
    for ep in range(0 if EVAL_ONLY else max_ep):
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
            best, bad = vl, 0
            best_state = {k: v.clone() for k, v in flow.state_dict().items()}
        else:
            bad += 1
        if bad >= 5 or time.time() - t0 > FLOW_MAX_S:
            break
    flow.load_state_dict(ck["flow"] if EVAL_ONLY else best_state)
    flow.eval()
    if not EVAL_ONLY:
        report["flow_train"] = {"n_train": int(n), "n_val": int(len(Xv)), "epochs": len(hist), "seconds": time.time() - t0,
                            "best_val_nll": best, "history": hist,
                            "n_params": int(sum(p.numel() for p in flow.parameters()))}
    if not EVAL_ONLY:
        torch.save({"flow": flow.state_dict(), "mask_model": mask_model.state_dict(), "eff_model": eff_model.state_dict(),
                "mu": mu, "sd": sd, "scale_table": stab, "mask_top": top, "other_pool": other_pool,
                    "gen_names": GEN_NAMES}, os.path.join(OUT, "proto_models.pt"))
    else:
        report["flow_train"] = {"note": "trained by the earlier run, see train_log.txt", "n_train": int(n),
                                "n_val": int(len(Xv)),
                                "n_params": int(sum(p.numel() for p in flow.parameters()))}

    # ---------------- evaluation ----------------
    def generate(d, sel_, real_mask=False):
        xn = norm(gen_features(d)[sel_])
        m = (np.nan_to_num(d["spx_spixLayerHitMask"][sel_]).astype(int) if real_mask else sample_masks(xn))
        ctx = torch.as_tensor(np.concatenate([xn, mask_feats(m)], 1).astype(np.float32))
        gg = torch.Generator().manual_seed(SEED + 7)
        ys = []
        for i in range(0, len(ctx), 8192):
            ys.append(flow.sample(ctx[i:i + 8192], generator=gg).numpy())
        y = np.concatenate(ys)
        s = scales(stab, d["tp_pt"][sel_], np.abs(d["tp_eta"][sel_]))
        return y, np.sinh(np.clip(y, -30, 30)) * s, m, xn

    def knn_donor(d, sel_, k=10):
        from sklearn.neighbors import NearestNeighbors
        cols = [0, 1, 3, 4, 5, 6, 8] + list(range(10, 16))
        a = np.concatenate([xg_t[:, cols], mask_feats(masks_tr)], 1)
        xn = norm(gen_features(d)[sel_])
        b = np.concatenate([xn[:, cols], mask_feats(np.nan_to_num(d["spx_spixLayerHitMask"][sel_]).astype(int))], 1)
        nnm = NearestNeighbors(n_neighbors=k).fit(a)
        _, idx = nnm.kneighbors(b)
        pick = idx[np.arange(len(b)), rng.integers(0, k, len(b))]
        return y_tr[pick]

    def evaluate(d, name):
        se = trk_pop(d)
        res = residuals(d)[se]
        s = scales(stab, d["tp_pt"][se], np.abs(d["tp_eta"][se]))
        y_real = np.arcsinh(res / s)
        ev = evkey(d)[se]
        m_real = np.nan_to_num(d["spx_spixLayerHitMask"][se]).astype(int)
        y_gen, res_gen, m_gen, xn = generate(d, se)
        y_genm, _, _, _ = generate(d, se, real_mask=True)
        gauss = np.arcsinh(rng.standard_normal(y_real.shape) * 1.0)  # Gaussian with the bin's 68 % width
        donor = knn_donor(d, se)
        fr = lambda y, m: np.concatenate([xn, mask_feats(m), y], 1)  # noqa: E731
        out = {"n_tracks": int(se.sum()), "n_events": int(len(np.unique(ev)))}
        out["c2st_flow_full_chain"] = c2st(fr(y_real, m_real), fr(y_gen, m_gen), ev, ev)
        out["c2st_flow_given_real_mask"] = c2st(fr(y_real, m_real), fr(y_genm, m_real), ev, ev)
        out["c2st_gauss_given_real_mask"] = c2st(fr(y_real, m_real), fr(gauss, m_real), ev, ev)
        out["c2st_knn_donor_given_real_mask"] = c2st(fr(y_real, m_real), fr(donor, m_real), ev, ev)
        out["c2st_mask_only"] = c2st(np.concatenate([xn, mask_feats(m_real)], 1),
                                     np.concatenate([xn, mask_feats(m_gen)], 1), ev, ev)
        disp = np.hypot(d["tp_vx"][se], d["tp_vy"][se]) > 1.0
        out["n_displaced_r_gt_1cm"] = int(disp.sum())
        if disp.sum() > 200:
            out["c2st_flow_full_chain_displaced"] = c2st(fr(y_real, m_real)[disp], fr(y_gen, m_gen)[disp],
                                                         ev[disp], ev[disp])
        # real vs real noise floor: two halves of the events, with another random half as "generated"
        h = np.isin(ev, np.unique(ev)[::2])
        out["c2st_real_vs_real_halves"] = c2st(fr(y_real, m_real)[h], fr(y_real, m_real)[~h], ev[h], ev[~h] + 1)
        # widths and tails per bin
        pt, ae = d["tp_pt"][se], np.abs(d["tp_eta"][se])
        bins = [("pT 2-5, |eta|<1.1", (pt < 5) & (ae < 1.1)), ("pT>=5, |eta|<1.1", (pt >= 5) & (ae < 1.1)),
                ("pT 2-5, |eta| 1.1-1.8", (pt < 5) & (ae >= 1.1) & (ae < 1.8)),
                ("pT>=5, |eta| 1.1-1.8", (pt >= 5) & (ae >= 1.1) & (ae < 1.8)),
                ("pT 2-5, |eta| 1.8-2.4", (pt < 5) & (ae >= 1.8)), ("pT>=5, |eta| 1.8-2.4", (pt >= 5) & (ae >= 1.8)),
                ("r_prod > 1 cm (all pT, |eta|)", disp)]
        wt = []
        for bn, bs_ in bins:
            row = {"bin": bn, "n": int(bs_.sum())}
            for k, p in enumerate(PARAMS):
                r_, g_ = res[bs_, k], res_gen[bs_, k]
                w_r, w_g = np.quantile(np.abs(r_), 0.68), np.quantile(np.abs(g_), 0.68)
                # bootstrap sd of the ratio (100 replicas, by track; light)
                bsr = []
                for _ in range(100):
                    ii = rng.integers(0, len(r_), len(r_))
                    bsr.append(np.quantile(np.abs(g_[ii]), 0.68) / np.quantile(np.abs(r_[ii]), 0.68))
                t_r, t_g = np.mean(np.abs(r_) > 3 * w_r), np.mean(np.abs(g_) > 3 * w_r)
                t_sd = np.sqrt(t_r * (1 - t_r) / len(r_) + t_g * (1 - t_g) / len(r_))
                row[p] = {"w68_real": float(w_r), "w68_gen": float(w_g), "ratio": float(w_g / w_r),
                          "ratio_sd": float(np.std(bsr)), "tail3_real": float(t_r), "tail3_gen": float(t_g),
                          "tail3_sd": float(t_sd)}
            wt.append(row)
        out["widths_tails"] = wt
        # efficiency closure
        pe = eff_pop(d)
        with torch.no_grad():
            p_eff = torch.sigmoid(eff_model(torch.as_tensor(norm(gen_features(d)[pe])))[:, 0]).numpy()
        y_e = (d["trk_idx"][pe] >= 0)
        eb = {}
        r = np.hypot(d["tp_vx"][pe], d["tp_vy"][pe])
        for var, vals_, edges in (("pT", d["tp_pt"][pe], [1.5, 1.8, 2.0, 2.2, 2.5, 3, 4, 6, 10, 30, 1e9]),
                                  ("|eta|", np.abs(d["tp_eta"][pe]), [0, 0.4, 0.8, 1.1, 1.4, 1.8, 2.1, 2.5]),
                                  ("r_prod [cm]", r, [0, 0.05, 0.5, 2, 5, 10, 20, 40, 1e9]),
                                  ("env_all", d["env_all"][pe], [0, 1, 2, 4, 8, 16, 1e9]),
                                  ("|z0| [cm]", np.abs(d["tp_z0"][pe]), [0, 5, 10, 15, 20, 30, 1e9])):
            rows = []
            for lo, hi in zip(edges[:-1], edges[1:]):
                s_ = (vals_ >= lo) & (vals_ < hi) & (d["tp_pt"][pe] > (2.0 if var != "pT" else 0))
                if s_.sum() == 0:
                    continue
                er, eg = y_e[s_].mean(), p_eff[s_].mean()
                rows.append([lo, hi, int(s_.sum()), float(er), float(eg), float(np.sqrt(er * (1 - er) / s_.sum()))])
            eb[var] = rows
        out["efficiency_bins"] = eb
        np.savez_compressed(os.path.join(OUT, f"eval_{name}.npz"), res_real=res, res_gen=res_gen, y_real=y_real,
                            y_gen=y_gen, m_real=m_real, m_gen=m_gen, pt=pt, aeta=ae,
                            rprod=np.hypot(d["tp_vx"][se], d["tp_vy"][se]), ev=ev,
                            tp_charge=d["tp_charge"][se], tp_pt=d["tp_pt"][se], tp_eta=d["tp_eta"][se],
                            tp_phi0=d["tp_phi0"][se], tp_vx=d["tp_vx"][se], tp_vy=d["tp_vy"][se],
                            tp_vz=d["tp_vz"][se], tp_pdg=d["tp_pdgId"][se], tp_evt=d["tp_evt"][se],
                            tp_d0=d["tp_d0"][se], tp_z0=d["tp_z0"][se], ids=d["ids"][se], file_id=d["file"][se])
        return out

    t_ev = time.time()
    report["test_ttbar"] = evaluate(test, "ttbar_test")
    print(json.dumps({k: v for k, v in report["test_ttbar"].items() if k.startswith("c2st")}, indent=1), flush=True)
    report["transfer_htt"] = evaluate(htt, "htt_all")
    print(json.dumps({k: v for k, v in report["transfer_htt"].items() if k.startswith("c2st")}, indent=1), flush=True)
    report["eval_seconds"] = time.time() - t_ev
    report["total_seconds"] = time.time() - t_all
    with open(os.path.join(OUT, "proto_report.json"), "w") as f:
        json.dump(report, f, indent=1)
    print("total", report["total_seconds"])


if __name__ == "__main__":
    main()
