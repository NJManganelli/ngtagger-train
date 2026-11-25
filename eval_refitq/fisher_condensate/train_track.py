"""Proof of concept (a): per OT track, no fit. One training = (variant, detector scenario, test fold, seed).

  python train_track.py --variant fc --scenario AAAA --fold 0 [--seed 0] [--dev]

Variants (same network, same events, same targets; only the inputs differ):
  floor   OT track + GTT vertex                                   (the IIII floor, OT-only information)
  refit   OT track + GTT vertex + refit-chain track outputs        (the existing chain's information, learned the same way)
  fc      OT track + GTT vertex + clusters in the OT windows        (fisherCondensate per track: no fit)
  fcref   all of the above                                          (diagnostic: do clusters carry more than the refit?)

Targets (TRUTH, labels only): d0 and z0 of the matched particle (as corrections to the OT values) with a predicted 2x2
covariance (Gaussian likelihood; my design choice), and P(heavy-flavour daughter), P(produced beyond 0.1 cm),
P(produced beyond 2.75 cm), P(hard interaction), P(genuine); auxiliary: P(window cluster is the track's own).

Split: four folds by file (common.fold_of). Test = one fold; the other three train, with a fixed 10 % of their events
(event-level, seed-independent) for early stopping. --dev runs fold 0 and reports VALIDATION metrics only.
Writes BIG/preds/<variant>_<scenario>_f<fold>_s<seed>.npz (test predictions) and a json log.
"""
from __future__ import annotations

import argparse
import json
import os
import resource
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

S_D0, S_Z0 = 0.05, 0.2          # target scales [cm]
T_CLIP = 40.0
LAB = {k: i for i, k in enumerate(["matched", "genuine", "tp_d0", "tp_z0", "tp_pt", "hf", "r_prod", "hard", "ot_d0",
                                   "ot_z0", "ot_pt", "ot_eta", "event_index", "track_index", "pv_z"])}
N_SURF_FEATS = 8     # nwin_* and cross_* blocks in trk_X (last 16 columns)


def log(*a):
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30
    print(time.strftime("%H:%M:%S"), f"[{rss:.2f} GB]", *a, flush=True)


def load(scenario, use_tok, use_ref):
    """All 1,150 events; tokens preallocated (two passes) to keep the resident peak low."""
    act = C.active_surfaces(scenario)
    act_idx = [i for i, s in enumerate(C.SURFACES) if s in act]
    files = [C.track_file(sm, fn) for sm, fn in C.all_files()]
    T, L, R, FOLD, EV, CNT = [], [], [], [], [], []
    evbase = 0
    ntok = 0
    for (sample, fnum), path in zip(C.all_files(), files):
        d = np.load(path)
        trk = d["trk_X"].copy()
        # detector scenario: window multiplicity / crossing features of inactive surfaces are zeroed
        nf = trk.shape[1]
        for i in range(len(C.SURFACES)):
            if i not in act_idx:
                trk[:, nf - 2 * N_SURF_FEATS + i] = 0
                trk[:, nf - N_SURF_FEATS + i] = 0
        if use_ref:
            trk = np.concatenate([trk, d[f"ref_X_{scenario}"]], axis=1)
        T.append(trk)
        lab = d["lab"]
        L.append(lab)
        n = len(trk)
        FOLD.append(np.full(n, C.fold_of(sample, fnum), np.int8))
        EV.append(lab[:, LAB["event_index"]].astype(np.int64) + evbase)
        evbase += int(lab[:, LAB["event_index"]].max()) + 1
        if use_tok:
            keep = np.isin(d["tok_surf"], act)
            CNT.append(np.bincount(d["tok_trk"][keep], minlength=n))
            ntok += int(keep.sum())
    D = {"trk": np.concatenate(T), "lab": np.concatenate(L), "fold": np.concatenate(FOLD), "ev": np.concatenate(EV)}
    del T, L
    if use_tok:
        D["off"] = np.r_[0, np.cumsum(np.concatenate(CNT))]
        tok = None
        tsurf = np.empty(ntok, np.int8)
        town = np.empty(ntok, bool)
        pos = 0
        for path in files:
            d = np.load(path)
            keep = np.isin(d["tok_surf"], act)
            x = d["tok_X"][keep]
            if tok is None:
                tok = np.empty((ntok, x.shape[1]), np.float16)
            k = len(x)
            tok[pos:pos + k] = x
            tsurf[pos:pos + k] = np.searchsorted(C.SURFACES, d["tok_surf"][keep])
            town[pos:pos + k] = d["tok_own"][keep]
            pos += k
            del x, d
        assert pos == ntok == D["off"][-1]
        D["tok"], D["tsurf"], D["town"] = tok, tsurf, town
    return D


class Model(nn.Module):
    def __init__(self, f_trk, f_tok, use_tok, d=64, heads=4):
        super().__init__()
        self.use_tok = use_tok
        self.trk = nn.Sequential(nn.Linear(f_trk, 128), nn.GELU(), nn.Linear(128, d), nn.GELU())
        if use_tok:
            self.semb = nn.Embedding(len(C.SURFACES), 8)
            self.tok = nn.Sequential(nn.Linear(f_tok + 8 + d, 96), nn.GELU(), nn.Linear(96, d))
            self.enc = nn.TransformerEncoderLayer(d, heads, dim_feedforward=128, dropout=0.0, batch_first=True,
                                                  norm_first=True)
            self.assign = nn.Linear(d, 1)
            self.null = nn.Parameter(torch.zeros(1, 1, d))
            self.pool = nn.MultiheadAttention(d, heads, batch_first=True)
            # proposal readout: every window cluster proposes a (d0, z0) correction, linear in its own features and in
            # its encoded state; a softmax gate (with a "none" option) mixes the proposals. No fit: a learned weighted mean.
            self.prop = nn.Linear(d, 2)
            self.prop_raw = nn.Linear(f_tok, 2)
            self.gate = nn.Linear(d, 1)
            self.gate_null = nn.Parameter(torch.zeros(1, 1))
            hin = 2 * d
        else:
            hin = d
        # separate output networks for the regression (d0, z0, covariance) and the five classifications, plus a linear
        # path from the track inputs to (d0, z0) so that an input estimate (e.g. the refit's) can pass through exactly
        self.reg = nn.Sequential(nn.Linear(hin, 128), nn.GELU(), nn.Dropout(0.1), nn.Linear(128, 64), nn.GELU(),
                                 nn.Linear(64, 5))
        self.cls = nn.Sequential(nn.Linear(hin, 128), nn.GELU(), nn.Dropout(0.1), nn.Linear(128, 64), nn.GELU(),
                                 nn.Linear(64, 5))
        self.skip = nn.Linear(f_trk, 2)

    def head(self, z, x, extra=None):
        r = self.reg(z)
        mu = r[:, :2] + self.skip(x) + (extra if extra is not None else 0)
        return torch.cat([mu, r[:, 2:], self.cls(z)], dim=-1)

    def forward(self, x, tok=None, tsurf=None, mask=None):
        h = self.trk(x)                                            # (B, d)
        if not self.use_tok:
            return self.head(h, x), None
        B, K, _ = tok.shape
        ht = torch.cat([tok, self.semb(tsurf), h[:, None, :].expand(B, K, h.shape[1])], dim=-1)
        ht = self.tok(ht)                                          # (B, K, d) track-conditioned tokens
        enc_mask = mask.clone()
        enc_mask[~mask.any(1), 0] = True                           # rows without clusters: keep the encoder finite
        ht = self.enc(ht, src_key_padding_mask=~enc_mask)
        a = self.assign(ht).squeeze(-1)                            # (B, K) own-cluster logits
        kv = torch.cat([self.null.expand(B, 1, -1), ht], dim=1)    # a null token lets the track attend to nothing
        km = torch.cat([torch.zeros(B, 1, dtype=torch.bool, device=x.device), ~mask], dim=1)
        p, _ = self.pool(h[:, None, :], kv, kv, key_padding_mask=km)
        prop = self.prop(ht) + self.prop_raw(tok)                  # (B, K, 2)
        g = self.gate(ht).squeeze(-1).masked_fill(~mask, -1e9)
        g = torch.cat([self.gate_null.expand(B, 1), g], dim=1).softmax(1)
        extra = (g[:, 1:, None] * prop).sum(1)
        return self.head(torch.cat([h, p[:, 0]], dim=-1), x, extra), a


EPS_OUT, S_WIDE = 0.05, 20.0     # outlier share and width (target units) of the wide component


def gauss2_nll(out, t):
    """Core 2D Gaussian (predicted mean, widths, correlation) mixed with a fixed 5 % wide Gaussian of 20 units around
    the same mean, so that tails (wrong particle, secondaries) cannot dominate the likelihood or the validation loss."""
    mu = out[:, :2]
    ls = out[:, 2:4].clamp(-7, 5)
    rho = torch.tanh(out[:, 4]) * 0.98
    z = (t - mu) / ls.exp()
    q = (z[:, 0] ** 2 - 2 * rho * z[:, 0] * z[:, 1] + z[:, 1] ** 2) / (1 - rho ** 2)
    core = ls.sum(1) + 0.5 * torch.log(1 - rho ** 2) + 0.5 * q
    wide = 2 * np.log(S_WIDE) + 0.5 * (((t - mu) / S_WIDE) ** 2).sum(1)
    return -torch.logsumexp(torch.stack([np.log(1 - EPS_OUT) - core, np.log(EPS_OUT) - wide]), dim=0)


def batches(idx, bs, rng=None):
    if rng is not None:
        idx = rng.permutation(idx)
    for i in range(0, len(idx), bs):
        yield idx[i:i + bs]


def make_batch(D, b, norm, use_tok, kmax=52):
    x = torch.from_numpy(((D["trk"][b] - norm["tm"]) / norm["ts"]).astype(np.float32))
    lab = D["lab"][b]
    tok = tsurf = mask = town = None
    if use_tok:
        lo, hi = D["off"][b], D["off"][b + 1]
        n = np.minimum(hi - lo, kmax)
        K = max(int(n.max()), 1)
        rows = np.repeat(np.arange(len(b)), n)
        cols = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
        src = np.repeat(lo, n) + cols
        tk = np.zeros((len(b), K, D["tok"].shape[1]), np.float32)
        tk[rows, cols] = (D["tok"][src].astype(np.float32) - norm["km"]) / norm["ks"]
        ts = np.zeros((len(b), K), np.int64)
        ts[rows, cols] = D["tsurf"][src].astype(np.int64)
        mk = np.zeros((len(b), K), bool)
        mk[rows, cols] = True
        ow = np.zeros((len(b), K), np.float32)
        ow[rows, cols] = D["town"][src]
        tok, tsurf, mask, town = (torch.from_numpy(tk), torch.from_numpy(ts), torch.from_numpy(mk),
                                  torch.from_numpy(ow))
    return x, tok, tsurf, mask, town, lab


# d0 / z0 likelihood weights: flat in log10 |true d0| (bins below), so the regression behaves like a measurement and is not
# pulled to the beam line by the prompt majority (the classifications stay unweighted). Set in main() from training rows.
W_EDGES = np.array([-3.0, -2.5, -2.0, -1.5, -1.0, -0.5, 0.0])
W_BIN = None


def d0_weight_table(lab):
    m = lab[:, LAB["matched"]] > 0
    b = np.searchsorted(W_EDGES, np.log10(np.abs(lab[m, LAB["tp_d0"]]) + 1e-9))
    n = np.bincount(b, minlength=len(W_EDGES) + 1).astype(float)
    # square root of the flat-in-log weights: half way between the plain posterior mean and a flat prior (variance)
    w = np.sqrt(np.clip((n.sum() / len(n)) / np.maximum(n, 1), 0.05, 30))
    wm = (w[b]).mean()
    return w / wm


def targets(lab):
    m = lab[:, LAB["matched"]] > 0
    t = np.zeros((len(lab), 2), np.float32)
    t[m, 0] = (lab[m, LAB["tp_d0"]] - lab[m, LAB["ot_d0"]]) / S_D0
    t[m, 1] = (lab[m, LAB["tp_z0"]] - lab[m, LAB["ot_z0"]]) / S_Z0
    t = np.clip(t, -T_CLIP, T_CLIP)
    r = np.nan_to_num(lab[:, LAB["r_prod"]], nan=0)
    cls = np.column_stack([lab[:, LAB["hf"]], r > 0.1, r > 2.75, lab[:, LAB["hard"]], lab[:, LAB["genuine"]]])
    w = np.zeros(len(lab), np.float32)
    b = np.searchsorted(W_EDGES, np.log10(np.abs(np.nan_to_num(lab[m, LAB["tp_d0"]])) + 1e-9))
    w[m] = W_BIN[b]
    return torch.from_numpy(t), torch.from_numpy(m), torch.from_numpy(cls.astype(np.float32)), torch.from_numpy(w)


def loss_fn(out, a, lab, town, mask):
    t, m, cls, w = targets(lab)
    nll = (gauss2_nll(out[m], t[m]) * w[m]).sum() / w[m].sum()
    bce_m = F.binary_cross_entropy_with_logits(out[m][:, 5:9], cls[m][:, :4])
    bce_g = F.binary_cross_entropy_with_logits(out[:, 9], cls[:, 4])
    L = nll + 4 * bce_m + bce_g
    if a is not None:
        mm = mask & m[:, None]
        L = L + 0.3 * F.binary_cross_entropy_with_logits(a[mm], town[mm])
    return L, nll


def predict(model, D, idx, norm, use_tok, bs=512):
    model.eval()
    outs, assigns = [], []
    with torch.inference_mode():
        for b in batches(idx, bs):
            x, tok, ts, mk, ow, lab = make_batch(D, b, norm, use_tok)
            o, a = model(x, tok, ts, mk)
            outs.append(o.numpy())
            if a is not None:
                # top-scoring window cluster per track and whether it is the own cluster (diagnostic)
                s = a.masked_fill(~mk, -1e9)
                j = s.argmax(1)
                hit = ow[torch.arange(len(b)), j].numpy()
                assigns.append(np.column_stack([torch.sigmoid(s.max(1).values).numpy(), hit, mk.sum(1).numpy(),
                                                (ow.sum(1) > 0).numpy()]))
    model.train()
    return np.concatenate(outs), (np.concatenate(assigns) if assigns else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variant", required=True, choices=["floor", "refit", "fc", "fcref", "fcnoang"])
    ap.add_argument("--scenario", default="AAAA", choices=C.SCENARIOS)
    ap.add_argument("--fold", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patience", type=int, default=6)
    ap.add_argument("--bs", type=int, default=512)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--max-train", type=int, default=0, help="dry run: cap the training tracks")
    ap.add_argument("--window", default="none", choices=["none", "gtt", "gtt2", "flat3"],
                    help="fisherTracks: train, validate and predict only tracks with |z0 - z_vertex| inside this window")
    ap.add_argument("--tag-suffix", default="", help="appended to the variant in output file names")
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    use_tok = args.variant in ("fc", "fcref", "fcnoang")
    use_ref = args.variant in ("refit", "fcref")
    D = load(args.scenario, use_tok, use_ref)
    if args.variant == "fcnoang":
        # angle switch: every token feature derived from the SmartPixels angles is set to 0 (a constant input)
        from build_tracks import F_TOK
        ang = ["dtheta", "sig_theta", "dtheta_pull", "dphis", "sig_phis", "dphis_pull", "point_pull", "cotA", "cotB",
               "sigA", "sigB", "satA", "satB"]
        D["tok"][:, [F_TOK.index(a) for a in ang]] = 0
    log("loaded", {k: v.shape for k, v in D.items()})
    fold = D["fold"]
    test = np.where(fold == args.fold)[0]
    trv = np.where(fold != args.fold)[0]
    # fixed event-level validation split (independent of the training seed)
    ev = D["ev"][trv]
    uev = np.unique(ev)
    val_ev = np.random.default_rng(12345 + args.fold).choice(uev, size=max(1, len(uev) // 10), replace=False)
    isval = np.isin(ev, val_ev)
    tr, va = trv[~isval], trv[isval]
    if args.window != "none":
        lab_all = D["lab"]
        inw = np.abs(lab_all[:, LAB["ot_z0"]] - lab_all[:, LAB["pv_z"]]) < C.window_cut(lab_all[:, LAB["ot_eta"]], args.window)
        tr, va, test = tr[inw[tr]], va[inw[va]], test[inw[test]]
        log(f"window {args.window}: {inw.mean():.3f} of tracks inside (vertex from {C.TRACKS_SUBDIR})")
    if args.max_train:
        tr = tr[:args.max_train]
    global W_BIN
    W_BIN = d0_weight_table(D["lab"][tr])
    log("d0 likelihood weights per log10|d0| bin:", np.round(W_BIN, 3).tolist())
    norm = {"tm": D["trk"][tr].mean(0), "ts": D["trk"][tr].std(0) + 1e-6}
    if use_tok:
        sel = np.concatenate([np.arange(D["off"][i], D["off"][i + 1]) for i in tr[:20000]])
        tk = D["tok"][sel].astype(np.float32)
        norm["km"], norm["ks"] = tk.mean(0), tk.std(0) + 1e-6
    model = Model(D["trk"].shape[1], D["tok"].shape[1] if use_tok else 0, use_tok)
    nparam = sum(p.numel() for p in model.parameters())
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    steps = args.epochs * ((len(tr) + args.bs - 1) // args.bs)
    sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=args.lr, total_steps=steps, pct_start=0.1)
    log(f"variant {args.variant} {args.scenario} fold {args.fold} seed {args.seed}: train {len(tr)} val {len(va)} "
        f"test {len(test)} params {nparam}")
    best, best_state, bad, hist = np.inf, None, 0, []
    for ep in range(args.epochs):
        t0 = time.time()
        tot = 0.0
        nb = 0
        for b in batches(tr, args.bs, rng):
            x, tok, ts, mk, ow, lab = make_batch(D, b, norm, use_tok)
            out, a = model(x, tok, ts, mk)
            L, _ = loss_fn(out, a, lab, ow, mk)
            opt.zero_grad()
            L.backward()
            nn.utils.clip_grad_norm_(model.parameters(), 5.0)
            opt.step()
            sched.step()
            tot += L.item()
            nb += 1
        # validation loss
        model.eval()
        vl, vn = 0.0, 0
        with torch.inference_mode():
            for b in batches(va, 1024):   # smaller evaluation batches keep the resident peak below 1.5 GB
                x, tok, ts, mk, ow, lab = make_batch(D, b, norm, use_tok)
                out, a = model(x, tok, ts, mk)
                L, _ = loss_fn(out, a, lab, ow, mk)
                vl += float(L) * len(b)
                vn += len(b)
        model.train()
        vl /= vn
        hist.append((ep, tot / nb, vl, time.time() - t0))
        log(f"epoch {ep} train {tot / nb:.4f} val {vl:.4f} ({time.time() - t0:.0f} s)")
        if not np.isfinite(vl):
            break
        if vl < best - 1e-4:
            best, bad = vl, 0
            best_state = {k: v.clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= args.patience:
                break
    failed = best_state is None
    if not failed:
        model.load_state_dict(best_state)
    os.makedirs(os.path.join(C.BIG, "preds"), exist_ok=True)
    tag = f"{args.variant}{args.tag_suffix}_{args.scenario}_f{args.fold}_s{args.seed}" + ("_dev" if args.dev else "")
    ev_idx = va if args.dev else test
    out, assign = predict(model, D, ev_idx, norm, use_tok)
    res = {"rows": ev_idx, "out": out, "lab": D["lab"][ev_idx]}
    if assign is not None:
        res["assign"] = assign
    np.savez(os.path.join(C.BIG, "preds", tag + ".npz"), **res)
    if not failed:
        torch.save({"state": best_state, "norm": norm, "args": vars(args)}, os.path.join(C.BIG, "preds", tag + ".pt"))
    with open(os.path.join(C.BIG, "preds", tag + ".json"), "w") as f:
        json.dump({"args": vars(args), "tracks_subdir": C.TRACKS_SUBDIR, "params": nparam, "best_val": best, "failed": failed, "history": hist,
                   "n_train": len(tr), "n_val": len(va), "n_eval": len(ev_idx), "eval_set": "val" if args.dev else "test"},
                  f, indent=1)
    log("done", tag, "best val", best)


if __name__ == "__main__":
    main()
