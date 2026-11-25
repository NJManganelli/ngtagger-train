"""PROOF OF CONCEPT, stage A of the L1 flashsim design: generator charged particle -> prompt SmartPixels-refitted
L1 track, one detector scenario (AAAA, "unquantized, no cluster limit" as in the files), 200 pileup as in the files.
Evidence of feasibility only; NOT a validated model. Placeholder angles: nothing here is about the sensor.

What is new against the 2026-11-13 prototype (~/smartpixels/scratch_local/l1flow/flow/proto_flow2.py, reused here):
  - 7 generated quantities instead of 5: the residuals of 1/R (so pT), phi0, tanL (so eta), z0, d0 AND the track's
    own errors sigma(z0), sigma(d0) from the refit covariance, generated jointly (the bits-study parametrization
    failed its joint test exactly on the errors and head outputs);
  - a density in z as conditioning: other in-time charged particles (pT > 1 GeV) within dR < 0.3 AND |dz0| < 1 cm;
  - pileup-design tests: closure separately for hard-interaction and pileup particles (one pooled model), tracks per
    pileup interaction against its hardness, and a dispersion test of the independent-draw assumption (efficiency of
    particles of one interaction / one z slice / one eta-phi-z region, against the binomial expectation);
  - test files 9 and 10 (never looked at for the earlier architecture choices, which were made on files 4 and 6);
    train on files 1-8. H->tautau (7 files) as a process-transfer test.

Chain, every step conditioned on generator-side quantities only (particle kinematics, type, production vertex, helix
d0/z0, straight-line crossings of the 8 SmartPixels surfaces, densities of other generator particles):
  1. efficiency   P(prompt OT track matched | particle)                   HistGradientBoosting
  2. layer mask   8 bits autoregressive, one tree classifier per bit        HistGradientBoosting
  3. flow         p(7 targets | particle, mask)                            plain-torch rational-quadratic spline flow
Truth (L1TTP and the tp_* copies) is on the conditioning side and as labels only; the generated quantities are the
L1 track's.

ITERATION 2 (2026-11-20, about 17:05 CST), made AFTER seeing iteration 1's results on test files 9-10 and H->tautau, so
these test sets are no longer blind (iteration 1 is kept as poc_stage_a_iter1.py, results in out/poc_stage_a_AAAA_iter1):
  - the errors: iteration 1 generated log sigma relative to the (pT, |eta|) bin median; the classifier separated
    them (0.75) because the conditional spread of a Kalman error given the hits is narrow. Now a boosted-tree
    regression predicts log sigma from (particle, mask) (two-fold cross-fit by event, so the flow sees
    out-of-fold residuals as at application), and the flow generates the residual of log sigma about it, scaled by
    its per-bin 68 % width;
  - the flow trains up to 100 epochs (iteration 1 was still improving at 60), early-stopping patience 8;
  - training and each evaluation run as separate processes (memory).
Pass criteria unchanged.

PASS CRITERIA, fixed before the first run (2026-11-20, about 17:25 CST), test files 9-10 and H->tautau separately:
  C2ST (HistGradientBoosting, 2-fold by event, real vs one generated track per real one; features = conditioning +
       mask + the 7 targets): AUC <= 0.55, overall and in each subset with >= 1,000 tracks (hard interaction,
       pileup, production radius > 1 cm, |eta| > 1.8).
  widths: 68 % half-width of each residual, per (pT x |eta|) bin: |gen/real - 1| <= max(5 %, 2 sd).
  errors: median sigma(d0), sigma(z0) and the 68 % half-width of the pulls (residual / own sigma), per bin: same.
  efficiency per bin of pT, |eta|, production radius, density in z: |gen - real| <= max(0.02, 2 sd).
  dispersion (a measurement of the independence assumption, not of the model): reported with its error.
Limits: torch and OMP 2 threads; peak memory measured (lane if above 1.5 GB); training <= 15 min.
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
import resource  # noqa: E402

from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

DET = os.environ.get("POC_DET", "AAAA")
TAB = os.path.expanduser("~/smartpixels/scratch_local/l1flow/flow/tp_tables")
OUT = os.environ.get("POC_OUT", os.path.join(HERE, "out", f"poc_stage_a_{DET}"))
TRAIN_FILES = [1, 2, 3, 4, 5, 6, 7, 8]
TEST_FILES = [9, 10]
HTT_FILES = [1, 2, 3, 4, 5, 7, 8]
KRINV = 0.011425697  # |rInv| * pT [GeV/cm], measured on the tracks
SEED = 20261120
FLOW_MAX_S = float(os.environ.get("FLOW_MAX_S", 600))
MAX_EPOCHS = int(os.environ.get("MAX_EPOCHS", 100))
MODE = os.environ.get("POC_MODE", "train")  # train | eval
EVAL_SAMPLE = os.environ.get("POC_EVAL", "test_ttbar")
SUBSAMPLE = float(os.environ.get("POC_SUBSAMPLE", 1.0))  # for quick dry runs
TARGETS = ["rinv_rel", "phi0", "tanL", "z0", "d0", "log_sig_z0", "log_sig_d0"]
N_RES = 5
R_BARREL = [2.85, 5.95, 10.3, 14.5]
Z_DISC = [25.6, 32.6, 41.6, 53.0]
LOAD = ["ids", "tp_pt", "tp_eta", "tp_phi", "tp_charge", "tp_pdgId", "tp_evt", "tp_vx", "tp_vy", "tp_vz", "tp_d0",
        "tp_z0", "tp_phi0", "env_all", "env_hard", "trk_idx", "spx_rInv", "spx_phi", "spx_tanL", "spx_z0",
        "spx_d0", "spx_spixLayerHitMask", "spx_cov_z0_z0", "spx_cov_d0_d0"]


def load(sample, files):
    parts = []
    for f in files:
        fn = os.path.join(TAB, f"{DET}_{sample}_f{f:02d}.npz")
        z = np.load(fn)
        d = {k: (z[k] if k == "ids" or z[k].dtype.kind != "f" else z[k].astype(np.float32)) for k in LOAD}
        d["ids"] = d["ids"][:, 2:3].astype(np.int64)  # event number only
        d["file"] = np.full(len(d["tp_pt"]), f, np.int16)
        parts.append(d)
    d = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    d["evkey"] = d["ids"][:, 0] * 100 + d["file"]
    d["env_dz"] = density_in_z(d)
    d["inter_key"] = d["evkey"] * 1000 + d["tp_evt"].astype(np.int64)
    keep = eff_pop(d)  # superset of every population used below; the densities above used all particles
    return {k: v[keep] for k, v in d.items()}


def density_in_z(d, dr=0.3, dz=1.0):
    """Other in-time charged particles (pT > 1 GeV, all in the table) within dR < dr and |dz0| < dz. Computable at
    application time from the generated event (hard interaction + overlaid generator-level pileup)."""
    out = np.zeros(len(d["tp_pt"]), np.float32)
    order = np.argsort(d["evkey"], kind="stable")
    ek = d["evkey"][order]
    starts = np.r_[0, np.nonzero(np.diff(ek))[0] + 1, len(ek)]
    eta, phi, z0 = d["tp_eta"][order], d["tp_phi"][order], d["tp_z0"][order]
    res = np.zeros(len(order), np.float32)
    for a, b in zip(starts[:-1], starts[1:]):
        e, p, z = eta[a:b], phi[a:b], z0[a:b]
        for i0 in range(0, b - a, 512):
            sl = slice(i0, min(i0 + 512, b - a))
            de = e[sl, None] - e[None, :]
            dp = np.angle(np.exp(1j * (p[sl, None] - p[None, :])))
            m = (de * de + dp * dp < dr * dr) & (np.abs(z[sl, None] - z[None, :]) < dz)
            res[a + i0:a + i0 + m.shape[0]] = m.sum(1) - 1
    out[order] = res
    return out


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


def gen_features(d):
    """Generator side only."""
    pt, eta = d["tp_pt"].astype(np.float64), d["tp_eta"].astype(np.float64)
    r = np.hypot(d["tp_vx"], d["tp_vy"])
    a = np.abs(d["tp_pdgId"])
    onehot = np.stack([a == 211, a == 321, a == 2212, a == 11, a == 13], 1).astype(np.float32)
    onehot = np.concatenate([onehot, (onehot.sum(1, keepdims=True) == 0)], 1)
    x = np.stack([np.log(pt), eta, np.abs(eta), d["tp_charge"], d["tp_z0"] / 10.0,
                  np.arcsinh(d["tp_d0"] / 0.01) / 5.0, np.log10(r + 1e-3), d["tp_vz"] / 30.0,
                  np.log1p(d["env_all"]), np.log1p(d["env_hard"]), np.log1p(d["env_dz"])], 1).astype(np.float32)
    return np.concatenate([x, onehot, crossing_features(d)], 1)


def targets_raw(d):
    rinv_t = KRINV * d["tp_charge"] / d["tp_pt"]
    return np.stack([d["spx_rInv"] / rinv_t - 1.0,
                     np.angle(np.exp(1j * (d["spx_phi"] - d["tp_phi0"]))),
                     d["spx_tanL"] - np.sinh(d["tp_eta"]),
                     d["spx_z0"] - d["tp_z0"],
                     d["spx_d0"] - d["tp_d0"],
                     0.5 * np.log(d["spx_cov_z0_z0"]),
                     0.5 * np.log(d["spx_cov_d0_d0"])], 1)


PT_E = np.array([2, 2.5, 3, 4, 5, 7, 10, 20, 50, 1e9])
ETA_E = np.array([0, 0.4, 0.8, 1.1, 1.4, 1.8, 2.1, 2.4, 9])


def _bin(pt, ae):
    ip = np.clip(np.searchsorted(PT_E, pt, "right") - 1, 0, len(PT_E) - 2)
    ie = np.clip(np.searchsorted(ETA_E, ae, "right") - 1, 0, len(ETA_E) - 2)
    return ip, ie


def scale_table(pt, ae, t, musig):
    """Per (pT, |eta|) bin: 68 % half-width of each residual and of each log sigma about its predicted mean
    (deterministic functions of the particle and the mask)."""
    ip, ie = _bin(pt, ae)
    u = np.concatenate([t[:, :N_RES], t[:, N_RES:] - musig], 1)
    tab = np.zeros((len(PT_E) - 1, len(ETA_E) - 1, t.shape[1]))
    glob = np.quantile(np.abs(u), 0.68, axis=0)
    for i in range(tab.shape[0]):
        for j in range(tab.shape[1]):
            s = (ip == i) & (ie == j)
            tab[i, j] = np.quantile(np.abs(u[s]), 0.68, axis=0) if s.sum() > 50 else glob
    return tab


def to_latent(t, tab, pt, ae, musig):
    ip, ie = _bin(pt, ae)
    s = tab[ip, ie]
    return np.concatenate([np.arcsinh(t[:, :N_RES] / s[:, :N_RES]), np.arcsinh((t[:, N_RES:] - musig) / s[:, N_RES:])],
                          1)


def from_latent(y, tab, pt, ae, musig):
    ip, ie = _bin(pt, ae)
    s = tab[ip, ie]
    yy = np.sinh(np.clip(y, -30, 30))
    return np.concatenate([yy[:, :N_RES] * s[:, :N_RES], musig + yy[:, N_RES:] * s[:, N_RES:]], 1)


def predict_musig(sreg, ctx, evkey):
    """Two-fold cross-fit: the fold model that did not see this event (training), or a fixed fold by event key
    (application): every prediction comes from a half-data model, as in training."""
    fold = ((evkey // 100 + evkey) % 2).astype(int)  # (event number + file) parity
    out = np.zeros((len(ctx), 2))
    for k in (0, 1):
        m = fold == k
        if m.any():
            out[m] = np.stack([r.predict(ctx[m]) for r in sreg[1 - k]], 1)
    return out


def rss_gb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e9  # bytes on macOS


def hgb(seed=0, it=300):
    return HistGradientBoostingClassifier(max_iter=it, learning_rate=0.1, max_leaf_nodes=63, random_state=seed,
                                          early_stopping=True, validation_fraction=0.1, n_iter_no_change=15)


def c2st(fa, fb, ea, eb, seed=0):
    """Classifier two-sample test, 2-fold by event; AUC (0.5 = indistinguishable)."""
    X = np.concatenate([fa, fb])
    y = np.r_[np.zeros(len(fa)), np.ones(len(fb))]
    ev = np.r_[ea, eb]
    u = np.random.default_rng(seed).permutation(np.unique(ev))
    f = np.isin(ev, u[: len(u) // 2])
    sc = np.zeros(len(y))
    for tr in (f, ~f):
        clf = HistGradientBoostingClassifier(max_iter=200, learning_rate=0.1, max_leaf_nodes=31, random_state=seed)
        clf.fit(X[tr], y[tr])
        sc[~tr] = clf.predict_proba(X[~tr])[:, 1]
    return float(roc_auc_score(y, sc))


def mask_feats(m):
    bb = ((m[:, None] >> np.arange(8)[None, :]) & 1).astype(np.float32)
    return np.concatenate([bb, bb.sum(1, keepdims=True) / 4.0], 1)


def eff_pop(d):
    return (d["tp_pt"] > 1.5) & (np.abs(d["tp_eta"]) < 2.5)


def trk_pop(d):
    return (d["trk_idx"] >= 0) & (d["tp_pt"] > 2) & (np.abs(d["tp_eta"]) < 2.4)


def dispersion(groups, obs, p):
    """sum_g (O_g - E_g)^2 / sum_g V_g with E, V the binomial mean and variance of independent draws; 1 = the
    independent model explains the group-to-group spread. Error from a bootstrap over groups."""
    u, inv = np.unique(groups, return_inverse=True)
    O = np.bincount(inv, weights=obs.astype(float))
    E = np.bincount(inv, weights=p)
    V = np.bincount(inv, weights=p * (1 - p))
    keep = V > 0
    O, E, V = O[keep], E[keep], V[keep]
    val = float(((O - E) ** 2).sum() / V.sum())
    rng = np.random.default_rng(1)
    bs = []
    for _ in range(200):
        i = rng.integers(0, len(O), len(O))
        bs.append(((O[i] - E[i]) ** 2).sum() / V[i].sum())
    return {"ratio": val, "sd": float(np.std(bs)), "n_groups": int(len(O)), "mean_expected_per_group": float(E.mean())}


def main(ck=None):
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(SEED)
    torch.manual_seed(SEED)
    t_all = time.time()
    rep = {"detector_scenario": DET, "train_files": TRAIN_FILES, "test_files": TEST_FILES, "htt_files": HTT_FILES,
           "targets": TARGETS}
    if ck is None:
        train = load("ttbar", TRAIN_FILES)
        rep["load_seconds"] = time.time() - t_all
        print("loaded train", len(train["tp_pt"]), f"{time.time() - t_all:.0f} s", flush=True)
        if SUBSAMPLE < 1:
            keep_ev = np.unique(train["evkey"])[: max(1, int(SUBSAMPLE * len(np.unique(train["evkey"]))))]
            m = np.isin(train["evkey"], keep_ev)
            train = {k: v[m] for k, v in train.items()}

        # ---- 1. efficiency ----
        se = eff_pop(train)
        st = trk_pop(train)
        xall = gen_features(train)
        xg, xm = xall[se], xall[st]
        del xall
        mu, sd = xg.mean(0), xg.std(0) + 1e-6
        norm = lambda x: ((x - mu) / sd).astype(np.float32)  # noqa: E731
        t0 = time.time()
        eff = hgb(1).fit(xg, (train["trk_idx"][se] >= 0).astype(int))
        rep["efficiency_train"] = {"n": int(se.sum()), "seconds": time.time() - t0, "iterations": int(eff.n_iter_)}
        print("eff", rep["efficiency_train"], flush=True)

        # ---- 2. layer mask ----
        masks_tr = np.nan_to_num(train["spx_spixLayerHitMask"][st]).astype(int)
        bits_tr = (masks_tr[:, None] >> np.arange(8)[None, :]) & 1
        t0 = time.time()
        bitm = []
        for k in range(8):
            yk = bits_tr[:, k]
            if yk.min() == yk.max():
                bitm.append(float(yk[0]))
                continue
            bitm.append(hgb(10 + k, 200).fit(np.concatenate([xm, bits_tr[:, :k]], 1), yk))
        rep["mask_train"] = {"n": int(st.sum()), "seconds": time.time() - t0}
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

        # ---- 3a. log sigma mean: boosted-tree regression on (particle, mask), two-fold cross-fit by event ----
        t_tr = targets_raw(train)[st]
        pt_tr, ae_tr = train["tp_pt"][st], np.abs(train["tp_eta"][st])
        ctx_tr = np.concatenate([norm(xm), mask_feats(masks_tr)], 1).astype(np.float32)
        ev_tr = train["evkey"][st]
        t0 = time.time()
        sreg = []
        for k in (0, 1):
            m = ((ev_tr // 100 + ev_tr) % 2) == k
            sreg.append([HistGradientBoostingRegressor(max_iter=400, learning_rate=0.1, max_leaf_nodes=63,
                                                       random_state=30 + 2 * k + j, early_stopping=True,
                                                       validation_fraction=0.1, n_iter_no_change=20)
                         .fit(ctx_tr[m], t_tr[m, N_RES + j]) for j in (0, 1)])
        musig_tr = predict_musig(sreg, ctx_tr, ev_tr)  # out-of-fold for every training track
        rep["sigma_regression"] = {"seconds": time.time() - t0,
                                   "residual_68_width_log": np.quantile(np.abs(t_tr[:, N_RES:] - musig_tr), 0.68,
                                                                        axis=0).tolist(),
                                   "bin_median_68_width_log_iteration1": np.quantile(
                                       np.abs(t_tr[:, N_RES:] - np.median(t_tr[:, N_RES:], 0)), 0.68, axis=0).tolist()}
        print("sigma regression", rep["sigma_regression"], f"rss {rss_gb():.2f} GB", flush=True)

        # ---- 3b. flow on the 7 targets ----
        stab = scale_table(pt_tr, ae_tr, t_tr, musig_tr)
        y_tr = to_latent(t_tr, stab, pt_tr, ae_tr, musig_tr).astype(np.float32)
        rep["latent_range_train"] = {"min": y_tr.min(0).tolist(), "max": y_tr.max(0).tolist(),
                                     "share_outside_8": float((np.abs(y_tr) > 8).any(1).mean())}
        uev = np.unique(ev_tr)
        isval = np.isin(ev_tr, rng.choice(uev, len(uev) // 10, replace=False))
        flow = nsf.CondNSF(len(TARGETS), ctx_tr.shape[1], n_layers=8, hidden=128, bins=8, emb=32, seed=SEED)
        opt = torch.optim.Adam(flow.parameters(), lr=2e-3)
        Xt, Ct = torch.as_tensor(y_tr[~isval]), torch.as_tensor(ctx_tr[~isval])
        Xv, Cv = torch.as_tensor(y_tr[isval]), torch.as_tensor(ctx_tr[isval])
        bs, n = 2048, len(Xt)
        sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=MAX_EPOCHS * ((n + bs - 1) // bs))
        best, best_state, bad, hist = 1e9, None, 0, []
        g = torch.Generator().manual_seed(SEED)
        t0 = time.time()
        for ep in range(MAX_EPOCHS):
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
            if bad >= 8 or time.time() - t0 > FLOW_MAX_S:
                break
        flow.load_state_dict(best_state)
        flow.eval()
        rep["flow_train"] = {"n_train": int(n), "n_val": int(len(Xv)), "epochs": len(hist), "seconds": time.time() - t0,
                             "best_val_nll": best, "history": hist,
                             "n_params": int(sum(p.numel() for p in flow.parameters()))}
        pickle.dump({"eff": eff, "bits": bitm, "flow": flow.state_dict(), "mu": mu, "sd": sd, "stab": stab,
                     "sreg": sreg, "ctx_dim": int(ctx_tr.shape[1])}, open(os.path.join(OUT, "models.pkl"), "wb"))
        rep["rss_gb_after_training"] = rss_gb()
        json.dump(rep, open(os.path.join(OUT, "report_train.json"), "w"), indent=1, default=float)
        print("training done", f"rss {rss_gb():.2f} GB", flush=True)
    else:
        eff, bitm, mu, sd, stab, sreg = ck["eff"], ck["bits"], ck["mu"], ck["sd"], ck["stab"], ck["sreg"]
        flow = nsf.CondNSF(len(TARGETS), ck["ctx_dim"], n_layers=8, hidden=128, bins=8, emb=32, seed=SEED)
        flow.load_state_dict(ck["flow"])
        flow.eval()
    norm = lambda x: ((x - mu) / sd).astype(np.float32)  # noqa: E731

    def sample_masks(x):
        b = np.zeros((len(x), 8), int)
        for k in range(8):
            if isinstance(bitm[k], float):
                b[:, k] = int(bitm[k])
                continue
            p = bitm[k].predict_proba(np.concatenate([x, b[:, :k]], 1))[:, 1]
            b[:, k] = (rng.random(len(x)) < p).astype(int)
        return (b << np.arange(8)[None, :]).sum(1)


    def generate(d, s_, real_mask=False, seed=7):
        x = gen_features(d)[s_]
        m = np.nan_to_num(d["spx_spixLayerHitMask"][s_]).astype(int) if real_mask else sample_masks(x)
        ctx_np = np.concatenate([norm(x), mask_feats(m)], 1).astype(np.float32)
        ctx = torch.as_tensor(ctx_np)
        gg = torch.Generator().manual_seed(SEED + seed)
        y = np.concatenate([flow.sample(ctx[i:i + 8192], generator=gg).numpy() for i in range(0, len(ctx), 8192)])
        musig = predict_musig(sreg, ctx_np, d["evkey"][s_])
        return y, from_latent(y, stab, d["tp_pt"][s_], np.abs(d["tp_eta"][s_]), musig), m, norm(x)

    def evaluate(d, name):
        s_ = trk_pop(d)
        t_real = targets_raw(d)[s_]
        pt, ae = d["tp_pt"][s_], np.abs(d["tp_eta"][s_])
        ev = d["evkey"][s_]
        m_real = np.nan_to_num(d["spx_spixLayerHitMask"][s_]).astype(int)
        musig_real = predict_musig(sreg, np.concatenate([norm(gen_features(d)[s_]), mask_feats(m_real)], 1), ev)
        y_real = to_latent(t_real, stab, pt, ae, musig_real)
        y_gen, t_gen, m_gen, xn = generate(d, s_)
        y_genm, t_genm, _, _ = generate(d, s_, real_mask=True, seed=8)
        # classifier features: one fixed invertible map T(physical value; particle, SHOWN mask), so that comparing
        # (particle, mask, T) is comparing (particle, mask, physical value). Real tracks show the real mask; full-chain
        # generated tracks show their sampled mask, so y_gen is the flow's own output (mapped with that mask);
        # real-mask generated tracks use the real mask (identical to the flow output, recomputed for clarity).
        y_genm = to_latent(t_genm, stab, pt, ae, musig_real)
        # references: (a) Gaussian residuals with the bin's 68 % width and sigma = bin median (a smearing table);
        # (b) the flow's residuals with sigma drawn from the real sigmas of the same (pT, |eta|) bin, independently
        #     of the residual (what a table parametrization does)
        y_gauss = y_real.copy()
        y_gauss[:, :N_RES] = np.arcsinh(rng.standard_normal((len(y_real), N_RES)))
        y_gauss[:, N_RES:] = 0.0
        ip, ie = _bin(pt, ae)
        cell = ip * 100 + ie
        y_indep = y_genm.copy()
        for c in np.unique(cell):
            ii = np.nonzero(cell == c)[0]
            y_indep[ii, N_RES:] = y_real[rng.choice(ii, len(ii)), N_RES:]
        fr = lambda y, m: np.concatenate([xn, mask_feats(m), y], 1)  # noqa: E731
        hard = d["tp_evt"][s_] == 0
        rprod = np.hypot(d["tp_vx"][s_], d["tp_vy"][s_])
        subsets = {"all": np.ones(len(pt), bool), "hard_interaction": hard, "pileup": ~hard,
                   "r_prod_gt_1cm": rprod > 1.0, "abs_eta_gt_1.8": ae > 1.8, "pt_gt_10": pt > 10}
        o = {"n_tracks": int(s_.sum()), "n_events": int(len(np.unique(ev))),
             "subset_sizes": {k: int(v.sum()) for k, v in subsets.items()}}
        c = {}
        for k, m in subsets.items():
            if m.sum() < 300:
                continue
            c[k] = {"full_chain": c2st(fr(y_real, m_real)[m], fr(y_gen, m_gen)[m], ev[m], ev[m]),
                    "given_real_mask": c2st(fr(y_real, m_real)[m], fr(y_genm, m_real)[m], ev[m], ev[m])}
        c["all"]["residuals_only_5"] = c2st(fr(y_real[:, :N_RES], m_real), fr(y_genm[:, :N_RES], m_real), ev, ev)
        c["all"]["errors_only_2_given_real_mask"] = c2st(fr(y_real[:, N_RES:], m_real), fr(y_genm[:, N_RES:], m_real),
                                                         ev, ev)
        c["all"]["ref_gauss_smearing_table"] = c2st(fr(y_real, m_real), fr(y_gauss, m_real), ev, ev)
        c["all"]["ref_flow_residuals_with_independent_errors"] = c2st(fr(y_real, m_real), fr(y_indep, m_real), ev, ev)
        h = np.isin(ev, np.unique(ev)[::2])
        c["all"]["ref_real_vs_real_halves"] = c2st(fr(y_real, m_real)[h], fr(y_real, m_real)[~h], ev[h], ev[~h] + 1)
        c["all"]["mask_only"] = c2st(np.concatenate([xn, mask_feats(m_real)], 1),
                                     np.concatenate([xn, mask_feats(m_gen)], 1), ev, ev)
        o["c2st"] = c
        # efficiency
        pe = eff_pop(d)
        xe = gen_features(d)[pe]
        p_eff = eff.predict_proba(xe)[:, 1]
        y_e = d["trk_idx"][pe] >= 0
        draw = rng.random(len(p_eff)) < p_eff
        o["c2st_efficiency"] = c2st(np.c_[xe, y_e], np.c_[xe, draw], d["evkey"][pe], d["evkey"][pe])
        # independence of draws (dispersion), particles with pT > 2 GeV, |eta| < 2.4
        q = (d["tp_pt"][pe] > 2) & (np.abs(d["tp_eta"][pe]) < 2.4)
        ekey = d["evkey"][pe][q]
        zsl = np.floor(d["tp_z0"][pe][q] / 1.0).astype(np.int64)
        etab = np.floor((d["tp_eta"][pe][q] + 2.4) / 0.8).astype(np.int64)
        phib = np.floor((d["tp_phi"][pe][q] + np.pi) / (np.pi / 4)).astype(np.int64)
        ob, pp = y_e[q], p_eff[q]
        o["dispersion"] = {
            "by_interaction": dispersion(d["inter_key"][pe][q], ob, pp),
            "by_event": dispersion(ekey, ob, pp),
            "by_z_slice_1cm": dispersion(ekey * 1000 + zsl + 500, ob, pp),
            "by_z1cm_eta08_phi45deg_region": dispersion(((ekey * 1000 + zsl + 500) * 10 + etab) * 10 + phib, ob, pp),
            "same_with_generated_draws_by_z_slice": dispersion(ekey * 1000 + zsl + 500, draw[q], pp),
        }
        # tracks per pileup interaction against hardness (sum pT of its charged particles pT > 2, |eta| < 2.4)
        ik = d["inter_key"][pe][q]
        u, inv = np.unique(ik, return_inverse=True)
        sumpt = np.bincount(inv, weights=d["tp_pt"][pe][q])
        n_real = np.bincount(inv, weights=ob.astype(float))
        n_gen = np.bincount(inv, weights=draw[q].astype(float))
        is_pu = (u % 1000) > 0
        edges = [0, 2.5, 5, 10, 20, 40, 1e9]
        rows = []
        for lo, hi in zip(edges[:-1], edges[1:]):
            b = is_pu & (sumpt >= lo) & (sumpt < hi)
            rows.append([lo, hi, int(b.sum()), float(n_real[b].mean()), float(n_gen[b].mean()),
                         float(n_real[b].std()), float(n_gen[b].std())])
        o["tracks_per_pileup_interaction_vs_sumpt"] = rows
        # event-level: tracks per event (pT > 2, |eta| < 2.4 particles) real vs generated, and near the hard vertex
        ue, einv = np.unique(ekey, return_inverse=True)
        nr = np.bincount(einv, weights=ob.astype(float))
        ng = np.bincount(einv, weights=draw[q].astype(float))
        zh = {}
        for e_ in ue:
            mm = (d["evkey"] == e_) & (d["tp_evt"] == 0) & (np.hypot(d["tp_vx"], d["tp_vy"]) < 0.05)
            zh[e_] = float(np.median(d["tp_vz"][mm])) if mm.any() else np.nan
        near = np.abs(d["tp_z0"][pe][q] - np.array([zh[e_] for e_ in ekey])) < 1.0
        nr_near = np.bincount(einv, weights=(ob & near).astype(float))
        ng_near = np.bincount(einv, weights=(draw[q] & near).astype(float))
        o["event_level"] = {"tracks_per_event_real": [float(nr.mean()), float(nr.std())],
                            "tracks_per_event_gen": [float(ng.mean()), float(ng.std())],
                            "rms_gen_minus_real": float(np.std(ng - nr)),
                            "binomial_expectation_rms": float(np.sqrt(np.bincount(einv, weights=pp * (1 - pp)).mean())),
                            "tracks_within_1cm_of_hard_vertex_real": [float(nr_near.mean()), float(nr_near.std())],
                            "tracks_within_1cm_of_hard_vertex_gen": [float(ng_near.mean()), float(ng_near.std())]}
        np.savez_compressed(os.path.join(OUT, f"eval_{name}.npz"), t_real=t_real, t_gen=t_gen, t_genm=t_genm,
                            m_real=m_real, m_gen=m_gen, pt=pt, aeta=ae, rprod=rprod, hard=hard, ev=ev,
                            pdg=d["tp_pdgId"][s_], env_dz=d["env_dz"][s_],
                            e_pt=d["tp_pt"][pe], e_aeta=np.abs(d["tp_eta"][pe]),
                            e_r=np.hypot(d["tp_vx"][pe], d["tp_vy"][pe]), e_envdz=d["env_dz"][pe],
                            e_real=y_e, e_p=p_eff, e_hard=d["tp_evt"][pe] == 0,
                            int_sumpt=sumpt, int_nreal=n_real, int_ngen=n_gen, int_ispu=is_pu)
        return o

    return generate, evaluate


def run():
    if MODE == "train":
        main()
        return
    # evaluation in its own process: rebuild the models from models.pkl
    ck = pickle.load(open(os.path.join(OUT, "models.pkl"), "rb"))
    generate, evaluate = main(ck)
    nm, sample, files = {"test_ttbar": ("test_ttbar", "ttbar", TEST_FILES),
                         "transfer_htt": ("transfer_htt", "htt", HTT_FILES)}[EVAL_SAMPLE]
    t_ev = time.time()
    dd = load(sample, files)
    o = evaluate(dd, nm)
    o["eval_seconds"] = time.time() - t_ev
    o["rss_gb"] = rss_gb()
    json.dump(o, open(os.path.join(OUT, f"report_{nm}.json"), "w"), indent=1, default=float)
    print(nm, json.dumps(o["c2st"]), f"rss {rss_gb():.2f} GB", flush=True)


if __name__ == "__main__":
    run()
