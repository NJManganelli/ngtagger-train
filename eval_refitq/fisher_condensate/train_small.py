"""Distillation, second design: scaled-down versions of the fit-free network itself (track-conditioned cluster tokens,
gated proposal readout), with optional removal of the transformer layer and of the attention pooling, and a cap on the
clusters per surface (the K nearest by normalised distance). Taught by the fold's teacher plus the labels.

  python train_small.py --scenario AAAA --size C [--trials 3] [--dev]

Sizes (d = token width, tk = token hidden, ht = track hidden, hh = head hidden, enc = transformer layer, caps = per-surface
cluster caps): see SIZES. MAC per track is computed analytically (macs()) with the mean number of clusters per track.
Loss: alpha * (label loss) + (1 - alpha) * (teacher matching, as train_student.dist_loss) + 0.3 * own-cluster BCE on
the tokens (the teacher's auxiliary loss). Trials, failure rule and best-1 / best-3 as train_student.py.
Writes BIG/preds/small<size>_<scenario>_f<k>_s0[_dev].npz and small<size>3_..., json with the per-trial record.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import train_student as ST  # noqa: E402
import train_track as T  # noqa: E402
from build_tracks import F_TOK  # noqa: E402

CAPS27 = ST.K_SLOTS
CAPS_TEACHER = {1: 10, 2: 6, 3: 6, 4: 6, 11: 6, 12: 6, 13: 6, 14: 6}
#        d   tk  ht  hh  enc    pool   caps          msg
SIZES = {"A": (64, 96, 128, 128, False, True, CAPS_TEACHER, False),
         "B": (32, 48, 64, 64, False, False, CAPS_TEACHER, False),
         "C": (16, 24, 32, 32, False, False, CAPS27, False),
         "D": (8, 16, 16, 16, False, False, CAPS27, False),
         "Bm": (32, 48, 64, 64, False, False, CAPS27, True),
         "Cm": (16, 24, 32, 32, False, False, CAPS27, True),
         "Dm": (8, 16, 16, 16, False, False, CAPS27, True),
         "Ce": (16, 24, 32, 32, True, False, CAPS27, False),
         "De": (8, 16, 16, 16, True, False, CAPS27, False)}


class Small(nn.Module):
    def __init__(self, f_trk, f_tok, d, tk, ht, hh, enc, pool, caps=None, msg=False):
        super().__init__()
        self.cfg = (f_trk, f_tok, d, tk, ht, hh, enc, pool, msg)
        # message round (msg): a first gate pools the token states and a provisional (d0, z0); every token is updated
        # from [its state, the pooled state, the provisional (d0, z0)]; then the final gate / proposals. A single-query
        # interaction in place of the transformer layer (cost ~3 d^2 per cluster instead of ~8 d^2 + 2 K d)
        if msg:
            self.gate1 = nn.Linear(d, 1)
            self.gate1_null = nn.Parameter(torch.zeros(1, 1))
            self.prop1 = nn.Linear(d, 2)
            self.msg = nn.Sequential(nn.Linear(2 * d + 2, d), nn.GELU(), nn.Linear(d, d))
        self.trk = nn.Sequential(nn.Linear(f_trk, ht), nn.GELU(), nn.Linear(ht, d), nn.GELU())
        self.semb = nn.Embedding(len(C.SURFACES), 4)
        self.tok = nn.Sequential(nn.Linear(f_tok + 4 + d, tk), nn.GELU(), nn.Linear(tk, d))
        self.enc = nn.TransformerEncoderLayer(d, 2, dim_feedforward=2 * d, dropout=0.0, batch_first=True,
                                              norm_first=True) if enc else None
        self.assign = nn.Linear(d, 1)
        self.gate = nn.Linear(d, 1)
        self.gate_null = nn.Parameter(torch.zeros(1, 1))
        self.prop = nn.Linear(d, 2)
        self.prop_raw = nn.Linear(f_tok, 2)
        self.pool = nn.MultiheadAttention(d, 2, batch_first=True) if pool else None
        self.null = nn.Parameter(torch.zeros(1, 1, d))
        self.reg = nn.Sequential(nn.Linear(2 * d, hh), nn.GELU(), nn.Linear(hh, 5))
        self.cls = nn.Sequential(nn.Linear(2 * d, hh), nn.GELU(), nn.Linear(hh, 5))
        self.skip = nn.Linear(f_trk, 2)

    def forward(self, x, tok, tsurf, mask):
        h = self.trk(x)
        B, K, _ = tok.shape
        ht = self.tok(torch.cat([tok, self.semb(tsurf), h[:, None, :].expand(B, K, h.shape[1])], dim=-1))
        if self.enc is not None:
            em = mask.clone()
            em[~mask.any(1), 0] = True
            ht = self.enc(ht, src_key_padding_mask=~em)
        if self.cfg[-1]:
            g1 = self.gate1(ht).squeeze(-1).masked_fill(~mask, -1e9)
            g1 = torch.cat([self.gate1_null.expand(B, 1), g1], dim=1).softmax(1)
            c = (g1[:, 1:, None] * ht).sum(1)
            mu1 = (g1[:, 1:, None] * (self.prop1(ht) + self.prop_raw(tok))).sum(1)
            ht = ht + self.msg(torch.cat([ht, c[:, None, :].expand(B, K, -1), mu1[:, None, :].expand(B, K, 2)], -1))
        a = self.assign(ht).squeeze(-1)
        g = self.gate(ht).squeeze(-1).masked_fill(~mask, -1e9)
        g = torch.cat([self.gate_null.expand(B, 1), g], dim=1).softmax(1)
        prop = self.prop(ht) + self.prop_raw(tok)
        extra = (g[:, 1:, None] * prop).sum(1)
        if self.pool is not None:
            kv = torch.cat([self.null.expand(B, 1, -1), ht], dim=1)
            km = torch.cat([torch.zeros(B, 1, dtype=torch.bool), ~mask], dim=1)
            p, _ = self.pool(h[:, None, :], kv, kv, key_padding_mask=km)
            p = p[:, 0]
        else:
            p = (g[:, 1:, None] * ht).sum(1)                       # the same gate pools the token states
        z = torch.cat([h, p], dim=-1)
        r = self.reg(z)
        mu = r[:, :2] + self.skip(x) + extra
        return torch.cat([mu, r[:, 2:], self.cls(z)], dim=-1), a

    def macs(self, k_mean):
        f_trk, f_tok, d, tk, ht, hh, enc, pool, msg = self.cfg
        trk = f_trk * ht + ht * d
        per_tok = (f_tok + 4 + d) * tk + tk * d + 2 * d + 2 * d + 2 * f_tok + d   # encoder, assign, gate, proposals, pooling
        if enc:
            per_tok += 4 * d * d + 2 * d * 2 * d + 2 * k_mean * d
        if pool:
            per_tok += 2 * d * d + 2 * d
        if msg:
            per_tok += d + 2 * d + d + (2 * d + 2) * d + d * d + d       # gate1, prop1, pooling, message MLP
        heads = 2 * (2 * d * hh + hh * 5) + f_trk * 2
        return int(trk + k_mean * per_tok + heads)


def cap_tokens(D, caps):
    """Keep, per track and surface, the clusters of distance rank < cap (the build stored the nearest 10 / 6)."""
    ir = F_TOK.index("rank")
    rank = np.rint(D["tok"][:, ir].astype(np.float32) * 10).astype(np.int16)
    cap = np.array([caps[s] for s in C.SURFACES], np.int16)[D["tsurf"].astype(int)]
    keep = rank < cap
    trk_of = np.repeat(np.arange(len(D["off"]) - 1), np.diff(D["off"]))
    D["tok"], D["tsurf"], D["town"] = D["tok"][keep], D["tsurf"][keep], D["town"][keep]
    D["off"] = np.r_[0, np.cumsum(np.bincount(trk_of[keep], minlength=len(D["off"]) - 1))]
    return float(np.diff(D["off"]).mean())


def run_fold(D, scenario, fold, size, alpha, trials, tag, dev, epochs, k_mean, bs=512, lr=2e-3, patience=6,
             window="none", teacher_tag="fc"):
    test = np.where(D["fold"] == fold)[0]
    trv = np.where(D["fold"] != fold)[0]
    ev = D["ev"][trv]
    uev = np.unique(ev)
    val_ev = np.random.default_rng(12345 + fold).choice(uev, size=max(1, len(uev) // 10), replace=False)
    isval = np.isin(ev, val_ev)
    tr, va = trv[~isval], trv[isval]
    if window != "none":
        lab_all = D["lab"]
        inw = np.abs(lab_all[:, T.LAB["ot_z0"]] - lab_all[:, T.LAB["pv_z"]]) < C.window_cut(lab_all[:, T.LAB["ot_eta"]], window)
        tr, va, test = tr[inw[tr]], va[inw[va]], test[inw[test]]
    if dev:
        test = va
    T.W_BIN = T.d0_weight_table(D["lab"][tr])
    norm = {"tm": D["trk"][tr].mean(0), "ts": D["trk"][tr].std(0) + 1e-6}
    sel = np.concatenate([np.arange(D["off"][i], D["off"][i + 1]) for i in tr[:20000]])
    tk = D["tok"][sel].astype(np.float32)
    norm["km"], norm["ks"] = tk.mean(0), tk.std(0) + 1e-6
    tout = torch.from_numpy(np.load(os.path.join(C.BIG, "teacher", f"{teacher_tag}_{scenario}_f{fold}.npz"))["out"])
    d, tkh, ht, hh, enc, pool, caps, msg = SIZES[size]
    res = []
    for t in range(trials):
        torch.manual_seed(2000 * fold + t)
        rng = np.random.default_rng(2000 * fold + t)
        model = Small(D["trk"].shape[1], D["tok"].shape[1], d, tkh, ht, hh, enc, pool, caps, msg)
        opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
        steps = epochs * ((len(tr) + bs - 1) // bs)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
        best, state, bad, t0 = np.inf, None, 0, time.time()
        for ep in range(epochs):
            model.train()
            for b in T.batches(tr, bs, rng):
                x, tok, ts, mk, ow, lab = T.make_batch(D, b, norm, True)
                out, a = model(x, tok, ts, mk)
                Ll, _ = T.loss_fn(out, a, lab, ow, mk)                 # labels + own-cluster auxiliary (0.3)
                L = alpha * Ll + (1 - alpha) * ST.dist_loss(out, tout[torch.from_numpy(b)])
                opt.zero_grad()
                L.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 5.0)
                opt.step()
                sched.step()
            model.eval()
            vl, vn = 0.0, 0
            with torch.inference_mode():
                for b in T.batches(va, 1024):
                    x, tok, ts, mk, ow, lab = T.make_batch(D, b, norm, True)
                    out, a = model(x, tok, ts, mk)
                    Ll, _ = T.loss_fn(out, None, lab, None, None)       # validation: the label loss only
                    vl += Ll.item() * len(b)
                    vn += len(b)
            vl /= vn
            if not np.isfinite(vl):
                break
            if vl < best - 1e-4:
                best, bad, state = vl, 0, {k: v.clone() for k, v in model.state_dict().items()}
            else:
                bad += 1
                if bad >= patience:
                    break
        if state is not None:
            model.load_state_dict(state)
        out, _ = T.predict(model, D, test, norm, True, bs=512)
        res.append({"trial": t, "val": best, "pred": out, "seconds": time.time() - t0, "epochs": ep + 1,
                    "state": state})
        T.log(f"{tag} {scenario} fold {fold} trial {t}: val label loss {best:.4f} ({time.time() - t0:.0f} s, {ep + 1} ep)")
    vals = np.array([r["val"] for r in res])
    fin = np.isfinite(vals)
    med = np.median(vals[fin])
    mad = 1.4826 * np.median(np.abs(vals[fin] - med))
    failed = ~fin | (vals > med + 3 * max(mad, 0.02))
    kept = sorted([r for r, f in zip(res, failed) if not f], key=lambda r: r["val"])
    lab = D["lab"][test]
    sfx = "_dev" if dev else ""
    np.savez(os.path.join(C.BIG, "preds", f"{tag}_{scenario}_f{fold}_s0{sfx}.npz"), rows=test, out=kept[0]["pred"], lab=lab)
    np.savez(os.path.join(C.BIG, "preds", f"{tag}3_{scenario}_f{fold}_s0{sfx}.npz"), rows=test,
             out=np.mean([r["pred"] for r in kept[:3]], axis=0), lab=lab)
    torch.save({"state": kept[0]["state"], "norm": norm, "size": size, "caps": caps},
               os.path.join(C.BIG, "preds", f"{tag}_{scenario}_f{fold}_s0{sfx}.pt"))
    return {"vals": vals.tolist(), "failed": failed.tolist(), "kept": len(kept), "best_trial": kept[0]["trial"],
            "n_train": int(len(tr)), "n_val": int(len(va)), "n_test": int(len(test)),
            "seconds": [r["seconds"] for r in res], "epochs": [r["epochs"] for r in res]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=C.SCENARIOS)
    ap.add_argument("--size", default="C", choices=list(SIZES))
    ap.add_argument("--alpha", type=float, default=0.5)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--folds", type=int, nargs="*", default=[0, 1, 2, 3])
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--dev", action="store_true")
    ap.add_argument("--window", default="none", choices=["none", "gtt", "gtt2", "flat3"])
    ap.add_argument("--teacher-tag", default="fc")
    ap.add_argument("--tag-suffix", default="")
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    tag = f"small{args.size}" + ("" if args.alpha == 0.5 else f"a{args.alpha:g}") + args.tag_suffix
    D = T.load(args.scenario, use_tok=True, use_ref=False)
    k_mean = cap_tokens(D, SIZES[args.size][6])
    probe = Small(D["trk"].shape[1], D["tok"].shape[1], *SIZES[args.size])
    info = {"args": vars(args), "tracks_subdir": C.TRACKS_SUBDIR, "k_mean": k_mean, "mac_per_track": probe.macs(k_mean),
            "params": sum(p.numel() for p in probe.parameters()), "folds": {}}
    T.log(f"loaded; clusters per track {k_mean:.1f}; MAC per track {info['mac_per_track']}; params {info['params']}")
    for k in ([0] if args.dev else args.folds):
        info["folds"][k] = run_fold(D, args.scenario, k, args.size, args.alpha, args.trials, tag, args.dev, args.epochs,
                                    k_mean, window=args.window, teacher_tag=args.teacher_tag)
    json.dump(info, open(os.path.join(C.BIG, "preds", f"{tag}_{args.scenario}{'_dev' if args.dev else ''}.json"), "w"),
              indent=1)
    T.log("done", tag, args.scenario)


if __name__ == "__main__":
    main()
