"""Distillation: a hardware-sized per-track model (fixed cluster slots + a small MLP) taught by the fit-free network.

  python train_student.py --scenario AAAA --size S [--alpha 0.5] [--trials 5]

Inputs: the same 41 OT-track + vertex inputs as the teacher, plus FIXED SLOTS: on each surface the K nearest window
clusters by normalised distance to the OT extrapolation (IL1 6, IL2 3, IL3 2, IL4 2, ID1 4, ID2 4, ID3 3, ID4 3 = 27
slots), 14 inputs per slot: u/w_u, v/w_v, u [mm], v [mm], ln size, size x, size y, charge per pixel, polar-angle pull,
azimuth pull, the three implied parameter shifts (z0, phi0, d0: residual times a lever arm), present. Inactive surfaces of the detector scenario leave their slots empty (present = 0).
Network: MLP (41 + 297) -> H1 -> H2 -> 10 outputs (the teacher's layout: d0, z0 corrections, two ln sigma, correlation,
five logits), plus a linear path inputs -> (d0, z0). No attention, no per-cluster loop beyond the slot fill.

Loss: 0.5 * per-surface own-cluster cross entropy of the slot gates (the teacher's auxiliary loss, adapted) +
alpha * (the teacher's own label loss: weighted Gaussian + wide mixture for d0 / z0, five BCEs) + (1 - alpha) *
(match the fold's teacher: mean in teacher-sigma units, ln sigma, correlation, soft-label BCE). The fold-k teacher was
trained on the events outside fold k, i.e. on the student's training events; fold k is unseen by both.
Trials: --trials seeds per fold; early stopping and trial selection on the VALIDATION LABEL LOSS (comparable across
alpha); failed = non-finite or > median + 3 * max(1.4826 MAD, 0.02); best-1 and best-3 written for evaluation.
Writes BIG/preds/dist<size><tag>_<scenario>_f<k>_s0.npz (best-1) and ..._best3 (mean of the best three), trial logs.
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
import train_track as T  # noqa: E402
from build_tracks import F_TOK  # noqa: E402

K_SLOTS = {1: 6, 2: 3, 3: 2, 4: 2, 11: 4, 12: 4, 13: 3, 14: 3}
SLOT_FEATS = ["u_n", "v_n", "u_mm", "v_mm", "log_size", "sizeX", "sizeY", "charge_per_pix", "dtheta_pull", "dphis_pull"]
# the residuals expressed as the parameter shift each would imply alone (one multiplication by a lever arm per slot):
# z0 [mm] = v on the barrel, -tan(lambda) * v on a disc (v = dr there); phi0 [mrad] = u / r; d0 [mm] = -u
IMPLIED = ["imp_z0", "imp_phi", "imp_d0"]
NF = len(SLOT_FEATS) + len(IMPLIED) + 1
SIZES = {"XS": (4, 16, 16), "S": (8, 32, 32), "M": (16, 64, 32), "mlpS": (32, 32),
         "2pS": (6, 16, 32, 32), "2pXS": (4, 8, 16, 16), "2pM": (12, 32, 64, 32)}


def slot_layout():
    off, o = {}, 0
    for s in C.SURFACES:
        off[s] = o
        o += K_SLOTS[s]
    return off, o


def load(scenario):
    """Track inputs (the teacher's, scenario-masked), labels, folds, events, and the fixed slots."""
    D = T.load(scenario, use_tok=False, use_ref=False)
    act = C.active_surfaces(scenario)
    off, nslot = slot_layout()
    fi = [F_TOK.index(f) for f in SLOT_FEATS]
    ir = F_TOK.index("rank")
    from build_tracks import F_TRK
    i_tanl, i_u, i_v, i_r = F_TRK.index("tanL"), F_TOK.index("u_mm"), F_TOK.index("v_mm"), F_TOK.index("r_cl")
    S = np.zeros((len(D["trk"]), nslot * NF), np.float16)      # float16 storage keeps the job below 1.5 GB
    O = np.zeros((len(D["trk"]), nslot), bool)          # TRUTH label: slot holds the track's own cluster (aux. loss)
    base = 0
    for sample, fnum in C.all_files():
        d = np.load(C.track_file(sample, fnum))
        n = len(d["trk_X"])
        surf = d["tok_surf"]
        rank = np.rint(d["tok_X"][:, ir].astype(np.float32) * 10).astype(int)
        kcap = np.vectorize(lambda s: K_SLOTS.get(int(s), 0))(surf)
        keep = np.isin(surf, act) & (rank < kcap)
        slot = np.array([off[int(s)] for s in surf[keep]]) + rank[keep]
        row = d["tok_trk"][keep] + base
        tk = d["tok_X"][keep].astype(np.float32)
        x = tk[:, fi]
        tanl = d["trk_X"][d["tok_trk"][keep], i_tanl]
        barrel = surf[keep] < 10
        u, v, r_mm = tk[:, i_u], tk[:, i_v], tk[:, i_r] * 100.0
        imp = np.column_stack([np.where(barrel, v, -tanl * v), u / np.maximum(r_mm, 1.0) * 1e3, -u])
        x = np.concatenate([x, imp], axis=1)
        for j in range(x.shape[1]):
            S[row, slot * NF + j] = x[:, j]
        S[row, slot * NF + NF - 1] = 1.0
        O[row, slot] = d["tok_own"][keep]
        base += n
    assert base == len(D["trk"])
    D["slots"] = S
    D["slot_own"] = O
    return D


class StudentMLP(nn.Module):
    """Plain fixed-slot MLP (development only: it failed, see the README)."""
    def __init__(self, f_in, h, mu, sd):
        super().__init__()
        h1, h2 = h
        self.net = nn.Sequential(nn.Linear(f_in, h1), nn.ReLU(), nn.Linear(h1, h2), nn.ReLU(), nn.Linear(h2, 10))
        self.skip = nn.Linear(f_in, 2)
        self.register_buffer("mu", torch.as_tensor(mu, dtype=torch.float32))
        self.register_buffer("sd", torch.as_tensor(sd, dtype=torch.float32))

    def forward(self, x):
        x = (x - self.mu) / self.sd
        o = self.net(x)
        return torch.cat([o[:, :2] + self.skip(x), o[:, 2:]], dim=1)

    def macs(self):
        f_in = self.skip.in_features
        h1, h2 = self.net[0].out_features, self.net[2].out_features
        return f_in * h1 + h1 * h2 + h2 * 10 + f_in * 2


N_TRK = 41
CTX = ["q_over_pt", "eta", "tanL", "log_pt"]     # track context given to every slot


class StudentGated(nn.Module):
    """Fixed slots, one small scorer shared by all slots (inputs: the slot's 11 features, its surface, 4 track inputs),
    a per-surface softmax with a "none" option that mixes the slots' (d0, z0) proposals and 2-number embeddings, then a
    small MLP on the 41 track inputs + the 8 x 5 pooled numbers; a linear path from the track inputs and the pooled
    proposals to (d0, z0). Hardware reading: 27 scorer evaluations, 8 small softmaxes (lookup-table exponentials), one
    MLP; no iteration."""

    def __init__(self, h, mu, sd):
        super().__init__()
        hs, h1, h2 = h
        from build_tracks import F_TRK
        self.ctx = [F_TRK.index(c) for c in CTX]
        off, nslot = slot_layout()
        surf_of_slot = np.concatenate([[i] * K_SLOTS[s] for i, s in enumerate(C.SURFACES)])
        self.register_buffer("onehot", F.one_hot(torch.as_tensor(surf_of_slot), len(C.SURFACES)).float())
        kmax = max(K_SLOTS.values())
        idx = np.full((len(C.SURFACES), kmax), nslot)                 # nslot = padding slot
        for i, s in enumerate(C.SURFACES):
            idx[i, :K_SLOTS[s]] = off[s] + np.arange(K_SLOTS[s])
        self.register_buffer("idx", torch.as_tensor(idx))
        self.nslot = nslot
        # scorer outputs: selection gate (per surface), (d0, z0) proposal, 2 embedding numbers, combination weight
        self.scorer = nn.Sequential(nn.Linear(NF + len(C.SURFACES) + len(CTX), hs), nn.ReLU(), nn.Linear(hs, 6))
        self.null = nn.Parameter(torch.zeros(len(C.SURFACES)))
        self.null_g = nn.Parameter(torch.zeros(1))
        # per-surface LINEAR (d0, z0) proposal from the slot's own inputs (a residual maps to a parameter shift with a
        # surface-dependent lever arm); added to the scorer's proposal
        self.lin = nn.Parameter(torch.zeros(len(C.SURFACES), NF, 2))
        self.register_buffer("surf_of_slot", torch.as_tensor(surf_of_slot))
        n_s = len(C.SURFACES)
        f_head = N_TRK + (NF + 5) * n_s
        self.trunk = nn.Sequential(nn.Linear(f_head, h1), nn.ReLU(), nn.Linear(h1, h2), nn.ReLU())
        self.reg = nn.Linear(h2, 5)
        self.cls = nn.Linear(h2, 5)
        # linear path: track inputs + the gate-weighted slot inputs per surface -> (d0, z0): a selected cluster's residuals
        # map to the parameter shift linearly (lever arms), so this path needs no hidden layer
        self.skip = nn.Linear(N_TRK + (NF + 2) * n_s, 2)
        self.register_buffer("mu", torch.as_tensor(mu, dtype=torch.float32))
        self.register_buffer("sd", torch.as_tensor(sd, dtype=torch.float32))
        self.h = (hs, h1, h2)

    def forward(self, x):
        present = x[:, N_TRK:].view(len(x), self.nslot, NF)[:, :, NF - 1] > 0.5
        x = (x - self.mu) / self.sd
        xt = x[:, :N_TRK]
        xs = x[:, N_TRK:].view(len(x), self.nslot, NF)
        B = len(x)
        ctx = xt[:, self.ctx][:, None, :].expand(B, self.nslot, len(CTX))
        o = self.scorer(torch.cat([xs, self.onehot[None].expand(B, -1, -1), ctx], dim=-1))   # (B, 27, 5)
        o = self.add_linear(o, xs)
        # combination: one softmax over all present slots (+ "none") of the combination weights mixes the proposals: a
        # learned weighted mean of what each cluster implies (the teacher's proposal readout, without attention)
        qg = o[:, :, 5].masked_fill(~present, -1e9)
        wg = torch.cat([self.null_g.expand(B, 1), qg], dim=1).softmax(-1)
        mu_g = (wg[:, 1:, None] * o[:, :, 1:3]).sum(1)                                       # (B, 2)
        o = o[:, :, :5]
        o = torch.cat([o, torch.zeros(B, 1, 5, device=x.device)], dim=1)                    # padding slot
        pm = torch.cat([present, torch.zeros(B, 1, dtype=torch.bool, device=x.device)], dim=1)
        g = o[:, :, 0].masked_fill(~pm, -1e9)[:, self.idx]                                   # (B, 8, kmax)
        logits = torch.cat([self.null[None, :, None].expand(B, -1, 1), g], dim=2)
        self.last_gates = [logits]
        w = logits.softmax(-1)                                                               # (B, 8, 1 + kmax)
        v = o[:, :, 1:][:, self.idx]                                                         # (B, 8, kmax, 4)
        pooled = (w[:, :, 1:, None] * v).sum(2)                                              # (B, 8, 4)
        xs_p = torch.cat([xs, torch.zeros(B, 1, NF, device=x.device)], dim=1)[:, self.idx]   # (B, 8, kmax, NF)
        sel = (w[:, :, 1:, None] * xs_p).sum(2)                                              # (B, 8, NF)
        feats = torch.cat([sel, pooled, w[:, :, :1]], dim=-1).reshape(B, -1)                 # (B, 8 * (NF + 5))
        z = self.trunk(torch.cat([xt, feats], dim=1))
        r = self.reg(z)
        mu_ = mu_g + r[:, :2] + self.skip(torch.cat([xt, sel.reshape(B, -1), pooled[:, :, :2].reshape(B, -1)], dim=1))
        return torch.cat([mu_, r[:, 2:], self.cls(z)], dim=1)

    def add_linear(self, o, xs):
        lp = torch.einsum("bkf,kfo->bko", xs, self.lin[self.surf_of_slot])
        return torch.cat([o[:, :, :1], o[:, :, 1:3] + lp, o[:, :, 3:]], dim=-1)

    def macs(self):
        hs, h1, h2 = self.h
        f_s = NF + len(C.SURFACES) + len(CTX)
        scorer = self.nslot * (f_s * hs + hs * 6 + NF * 2 + 2)
        n_s = len(C.SURFACES)
        pool = self.nslot * (4 + NF)
        f_head = N_TRK + (NF + 5) * n_s
        head = f_head * h1 + h1 * h2 + h2 * 10 + (N_TRK + (NF + 2) * n_s) * 2
        return scorer + pool + head


class StudentTwoPass(StudentGated):
    """Two passes over the same fixed slots. Pass 1 (as StudentGated) pools per-surface (d0, z0) proposals; a small
    network turns them into one provisional (d0, z0) correction; pass 2 re-scores every slot with that correction as
    extra input (so the choice at IL1, with ~13 candidates, can use what the outer surfaces said), then the head as in
    StudentGated. Still no Kalman update and no chi2: two fixed passes of the same small scorer shape."""

    def __init__(self, h, mu, sd):
        hs, hu, h1, h2 = h
        super().__init__((hs, h1, h2), mu, sd)
        n_s = len(C.SURFACES)
        self.upd = nn.Sequential(nn.Linear(3 * n_s + len(CTX), hu), nn.ReLU(), nn.Linear(hu, 2))
        self.scorer2 = nn.Sequential(nn.Linear(NF + n_s + len(CTX) + 2, hs), nn.ReLU(), nn.Linear(hs, 5))
        self.lin2 = nn.Parameter(torch.zeros(n_s, NF, 2))
        self.null2 = nn.Parameter(torch.zeros(n_s))
        f_head = N_TRK + 5 * n_s + 2
        self.trunk = nn.Sequential(nn.Linear(f_head, h1), nn.ReLU(), nn.Linear(h1, h2), nn.ReLU())
        self.skip = nn.Linear(N_TRK + 2 * n_s + 2, 2)
        self.h2pass = (hs, hu, h1, h2)

    def pool(self, o, pm, null, B):
        o = torch.cat([o, torch.zeros(B, 1, 5, device=o.device)], dim=1)
        g = o[:, :, 0].masked_fill(~pm, -1e9)[:, self.idx]
        logits = torch.cat([null[None, :, None].expand(B, -1, 1), g], dim=2)
        self.last_gates.append(logits)
        w = logits.softmax(-1)
        v = o[:, :, 1:][:, self.idx]
        return (w[:, :, 1:, None] * v).sum(2), w[:, :, :1]

    def forward(self, x):
        present = x[:, N_TRK:].view(len(x), self.nslot, NF)[:, :, NF - 1] > 0.5
        x = (x - self.mu) / self.sd
        B = len(x)
        xt = x[:, :N_TRK]
        xs = x[:, N_TRK:].view(B, self.nslot, NF)
        pm = torch.cat([present, torch.zeros(B, 1, dtype=torch.bool, device=x.device)], dim=1)
        ctx = xt[:, self.ctx]
        base = torch.cat([xs, self.onehot[None].expand(B, -1, -1), ctx[:, None, :].expand(B, self.nslot, len(CTX))], -1)
        self.last_gates = []
        p1, w1 = self.pool(self.add_linear(self.scorer(base), xs), pm, self.null, B)  # pass 1
        d1 = self.upd(torch.cat([p1[:, :, :2].reshape(B, -1), w1.reshape(B, -1), ctx], dim=1))   # provisional (d0, z0)
        o2 = self.scorer2(torch.cat([base, d1[:, None, :].expand(B, self.nslot, 2)], dim=-1))
        lp2 = torch.einsum("bkf,kfo->bko", xs, self.lin2[self.surf_of_slot])
        o2 = torch.cat([o2[:, :, :1], o2[:, :, 1:3] + lp2, o2[:, :, 3:]], dim=-1)
        p2, w2 = self.pool(o2, pm, self.null2, B)                                      # pass 2
        feats = torch.cat([p2, w2], dim=-1).reshape(B, -1)
        z = self.trunk(torch.cat([xt, feats, d1], dim=1))
        r = self.reg(z)
        mu_ = r[:, :2] + self.skip(torch.cat([xt, p2[:, :, :2].reshape(B, -1), d1], dim=1))
        return torch.cat([mu_, r[:, 2:], self.cls(z)], dim=1)

    def macs(self):
        hs, hu, h1, h2 = self.h2pass
        n_s = len(C.SURFACES)
        f_s = NF + n_s + len(CTX)
        s1 = self.nslot * (f_s * hs + hs * 5 + NF * 2)
        u = (3 * n_s + len(CTX)) * hu + hu * 2
        s2 = self.nslot * ((f_s + 2) * hs + hs * 5 + NF * 2)
        pool = 2 * self.nslot * 4
        f_head = N_TRK + 5 * n_s + 2
        head = f_head * h1 + h1 * h2 + h2 * 10 + (N_TRK + 2 * n_s + 2) * 2
        return s1 + u + s2 + pool + head


def make_model(size, f_in, mu, sd):
    if size.startswith("mlp"):
        return StudentMLP(f_in, SIZES[size], mu, sd)
    if size.startswith("2p"):
        return StudentTwoPass(SIZES[size], mu, sd)
    return StudentGated(SIZES[size], mu, sd)


def dist_loss(out, tout):
    """Teacher matching: the five probabilities as soft labels (weight 1) and the (d0, z0) means in units of the
    teacher's sigma floored at 0.1 target units (Huber, weight 0.2). The teacher's widths are not matched: in
    development, matching them (and an unfloored mean term) dominated the loss and degraded every output."""
    ts = tout[:, 2:4].clamp(-7, 5).exp().clamp(min=0.1)
    lm = F.huber_loss((out[:, :2] - tout[:, :2]) / ts, torch.zeros_like(ts), delta=3.0, reduction="none").sum(1).mean()
    lc = F.binary_cross_entropy_with_logits(out[:, 5:10], torch.sigmoid(tout[:, 5:10]))
    return 0.2 * lm + 5 * lc


def assign_loss(model, own, lab):
    """Per surface, cross entropy of the gate softmax against the slot holding the own cluster ("none" when absent);
    matched tracks only. TRUTH used as a label only."""
    if not hasattr(model, "last_gates"):
        return torch.zeros(())
    m = torch.from_numpy(lab[:, T.LAB["matched"]] > 0)
    o = torch.cat([own, torch.zeros(len(own), 1, dtype=torch.bool)], dim=1)[:, model.idx]       # (B, 8, kmax)
    tgt = torch.where(o.any(-1), 1 + o.float().argmax(-1), torch.zeros_like(o[..., 0], dtype=torch.long))
    L = 0
    for lg in model.last_gates:
        L = L + F.cross_entropy(lg[m].reshape(-1, lg.shape[-1]), tgt[m].reshape(-1))
    return L


def label_loss(out, lab):
    L, _ = T.loss_fn(out, None, lab, None, None)
    return L


def run_fold(D, scenario, fold, size, alpha, trials, tag, dev=False, epochs=40, patience=6, bs=1024, lr=3e-3):
    X = D["X"]
    test = np.where(D["fold"] == fold)[0]
    trv = np.where(D["fold"] != fold)[0]
    ev = D["ev"][trv]
    uev = np.unique(ev)
    val_ev = np.random.default_rng(12345 + fold).choice(uev, size=max(1, len(uev) // 10), replace=False)
    isval = np.isin(ev, val_ev)
    tr, va = trv[~isval], trv[isval]
    T.W_BIN = T.d0_weight_table(D["lab"][tr])
    sub = tr[:: max(1, len(tr) // 40000)]
    Xs = np.concatenate([X[0][sub], X[1][sub].astype(np.float32)], axis=1)
    mu, sd = Xs.mean(0), Xs.std(0) + 1e-6
    Xt, Xsl = torch.from_numpy(X[0]), torch.from_numpy(X[1])     # raw inputs; the model standardises (buffers)

    def Xn(ix):
        return torch.cat([Xt[ix], Xsl[ix].float()], dim=1)
    own = torch.from_numpy(D["slot_own"])
    if dev:
        test = va                       # development: report on validation rows only
    tout = torch.from_numpy(np.load(os.path.join(C.BIG, "teacher", f"fc_{scenario}_f{fold}.npz"))["out"])
    res = []
    for t in range(trials):
        torch.manual_seed(1000 * fold + t)
        rng = np.random.default_rng(1000 * fold + t)
        model = make_model(size, len(mu), mu, sd)
        opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=1e-4)
        steps = epochs * ((len(tr) + bs - 1) // bs)
        sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=lr, total_steps=steps, pct_start=0.1)
        best, state, bad, t0 = np.inf, None, 0, time.time()
        for ep in range(epochs):
            model.train()
            for b in T.batches(tr, bs, rng):
                bt = torch.from_numpy(b)
                out = model(Xn(bt))
                L = alpha * label_loss(out, D["lab"][b]) + 0.5 * assign_loss(model, own[bt], D["lab"][b])
                if alpha < 1:
                    L = L + (1 - alpha) * dist_loss(out, tout[bt])
                opt.zero_grad()
                L.backward()
                nn.utils.clip_grad_norm_(model.parameters(), 5.0)
                opt.step()
                sched.step()
            model.eval()
            with torch.inference_mode():
                vl = float(np.mean([label_loss(model(Xn(torch.from_numpy(b))), D["lab"][b]).item() * len(b)
                                    for b in T.batches(va, 8192)]) / np.mean([len(b) for b in T.batches(va, 8192)]))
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
        model.eval()
        with torch.inference_mode():
            pred = np.concatenate([model(Xn(torch.from_numpy(b))).numpy() for b in T.batches(test, 8192)])
        res.append({"trial": t, "val": best, "pred": pred, "seconds": time.time() - t0, "epochs": ep + 1,
                    "state": state})
        T.log(f"{tag} {scenario} fold {fold} trial {t}: val label loss {best:.4f} ({time.time() - t0:.0f} s, {ep + 1} ep)")
    vals = np.array([r["val"] for r in res])
    med = np.median(vals[np.isfinite(vals)])
    mad = 1.4826 * np.median(np.abs(vals[np.isfinite(vals)] - med))
    failed = ~np.isfinite(vals) | (vals > med + 3 * max(mad, 0.02))
    kept = [r for r, f in zip(res, failed) if not f]
    kept.sort(key=lambda r: r["val"])
    lab = D["lab"][test]
    sfx = "_dev" if dev else ""
    np.savez(os.path.join(C.BIG, "preds", f"{tag}_{scenario}_f{fold}_s0{sfx}.npz"), rows=test, out=kept[0]["pred"],
             lab=lab)
    np.savez(os.path.join(C.BIG, "preds", f"{tag}3_{scenario}_f{fold}_s0{sfx}.npz"), rows=test,
             out=np.mean([r["pred"] for r in kept[:3]], axis=0), lab=lab)
    torch.save({"state": kept[0]["state"], "size": size, "slots": K_SLOTS, "slot_feats": SLOT_FEATS},
               os.path.join(C.BIG, "preds", f"{tag}_{scenario}_f{fold}_s0{sfx}.pt"))
    return {"vals": vals.tolist(), "failed": failed.tolist(), "kept": len(kept), "best_trial": kept[0]["trial"],
            "n_train": int(len(tr)), "n_val": int(len(va)), "n_test": int(len(test)),
            "seconds": [r["seconds"] for r in res], "epochs": [r["epochs"] for r in res]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenario", required=True, choices=C.SCENARIOS)
    ap.add_argument("--size", default="S", choices=list(SIZES))
    ap.add_argument("--alpha", type=float, default=0.5)
    ap.add_argument("--trials", type=int, default=5)
    ap.add_argument("--folds", type=int, nargs="*", default=[0, 1, 2, 3])
    ap.add_argument("--threads", type=int, default=6)
    ap.add_argument("--dev", action="store_true", help="fold 0 only, validation rows (development)")
    ap.add_argument("--epochs", type=int, default=40)
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    tag = f"dist{args.size}" + ("" if args.alpha == 0.5 else ("lab" if args.alpha == 1 else f"a{args.alpha:g}"))
    D = load(args.scenario)
    off, nslot = slot_layout()
    f_in = D["trk"].shape[1] + nslot * NF
    D["X"] = (D.pop("trk").astype(np.float32), D.pop("slots"))      # track inputs float32, slots float16
    probe = make_model(args.size, f_in, np.zeros(f_in), np.ones(f_in))
    T.log(f"loaded; inputs {f_in} (41 track + {nslot} slots x {NF}); MAC per track {probe.macs()}")
    info = {"args": vars(args), "inputs": f_in, "mac_per_track": probe.macs(),
            "params": sum(p.numel() for p in probe.parameters() if p.requires_grad), "folds": {}}
    for k in ([0] if args.dev else args.folds):
        info["folds"][k] = run_fold(D, args.scenario, k, args.size, args.alpha, args.trials, tag, dev=args.dev,
                                    epochs=args.epochs)
    json.dump(info, open(os.path.join(C.BIG, "preds", f"{tag}_{args.scenario}{'_dev' if args.dev else ''}.json"), "w"),
              indent=1)
    T.log("done", tag, args.scenario)


if __name__ == "__main__":
    main()
