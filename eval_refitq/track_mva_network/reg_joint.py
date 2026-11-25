"""The shared network extended with five track-parameter outputs, trained jointly, on the seedlessRefit Kalman tracks
(the shared network's own base): the ruled six-output network (five widths + start-radius; |d0| beside the d0
variance late into the start-radius output; distilled from the trees at share 0.5) + a regression output.

  python -B reg_joint.py --size 1500|3000 --seed 1 [--reg-hidden 16] [--reg-w 5] [--dry]

Regression output: the trunk's last hidden layer -> K -> ReLU -> 10 outputs (two sets of five; the six's window picks
one). Amendments of 21:35 (REG_PLAN.md): no d0 value among the regression's inputs (so no late input); the loss is
Huber of (S[w] g - t) / sigma_track, sigma_track = the refit's own final sigma (a loss weight only). Target t = true - refit in the
BR-GBL study's units (reg_data.targets: d0, z0 um; 1/R 1e-5/cm; phi0 mrad; tanL 1e-3), per window normalized by a power
of two and capped at the 99.5 % point; the corrected parameter is the refit + S[w] g. Loss: the six's and the
start-radius's per-track losses (train.py, unchanged) + reg_w x the mean over the five parameters of Huber(g - t_n,
delta 1), matched tracks. Everything else is train.py's recipe (r2, 80 passes, QAT 25 at 8 bits). Truth: targets only.
Outputs in OUTR/models/<name>/: record.json, preds.npz (te, va and the stages' F6, S, S1 as train.py writes them, and
REG = the physical corrections of the test and validation tracks), states, exports.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn as nn

import qmodel as QM
import reg_data as RD
import snet

_spec = importlib.util.spec_from_file_location("snet_train", snet.CODE / "train.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)
torch.set_num_threads(int(os.environ.get("SHARED_NET_THREADS", "3")))
MODELS = os.path.join(RD.OUTR, "models")
RULED_W = "clean=16,d0=6,tanl=2,rinv=4,phi=4"


class RegShared(QM.SharedNet):
    def __init__(self, *a, reg_hidden=16, n_dreg=0, **k):
        super().__init__(*a, **k)
        h = self.trunk[-1].out_features
        self.n_dreg = n_dreg
        self.r1 = nn.Linear(h + n_dreg, reg_hidden)
        self.r2 = nn.Linear(reg_hidden, 10)
        self.dreg_int = None

    def layers(self):
        return super().layers() + [("reg1", self.r1), ("reg2", self.r2)]

    def set_quant(self, q, in_int, d0_int, dreg_int, Xcal, Dcal, Rcal):
        self.q, self.in_int = q, np.asarray(in_int)
        self.d0_int = None if d0_int is None else np.asarray(d0_int)
        self.dreg_int = None if dreg_int is None else np.asarray(dreg_int)
        self.act_int = {}
        with torch.no_grad():
            self._forward_q(torch.as_tensor(Xcal), torch.as_tensor(Dcal), None if Rcal is None else torch.as_tensor(Rcal), calibrate=True)

    def _forward_q(self, x, d0=None, dreg=None, calibrate=False):
        b = self.q
        fin = b - self.in_int
        h = QM.fq(x, torch.as_tensor(fin, dtype=x.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
        xq, fx = h, fin
        for j, L in enumerate(self.trunk):
            h, fin = self._act("trunk%d" % j, self._qlin(L, h, fin), calibrate)
        six = self._qlin(self.qout, h, fin)
        if self.skip is not None:
            six = six + self._qlin(self.skip, xq[:, self.skip_idx], fx[self.skip_idx])
        fd = b - self.d0_int
        dq = QM.fq(d0, torch.as_tensor(fd, dtype=d0.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
        z, fz = torch.cat([h, dq], 1), np.concatenate([fin, fd])
        hs, fs = self._act("start1", self._qlin(self.s1, z, fz), calibrate)
        start = self._qlin(self.s2, hs, fs)
        if self.n_dreg:
            fr = b - self.dreg_int
            rq = QM.fq(dreg, torch.as_tensor(fr, dtype=dreg.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
            zr, fzr = torch.cat([h, rq], 1), np.concatenate([fin, fr])
        else:
            zr, fzr = h, fin
        hr, fhr = self._act("reg1", self._qlin(self.r1, zr, fzr), calibrate)
        return six, start, self._qlin(self.r2, hr, fhr)

    def forward(self, x, d0=None, dreg=None):
        if self.q is not None:
            return self._forward_q(x, d0, dreg)
        h = x
        for L in self.trunk:
            h = torch.relu(L(h))
        six = self.qout(h)
        if self.skip is not None:
            six = six + self.skip(x[:, self.skip_idx])
        start = self.s2(torch.relu(self.s1(torch.cat([h, d0], 1))))
        reg = self.r2(torch.relu(self.r1(torch.cat([h, dreg], 1) if self.n_dreg else h)))
        return six, start, reg


def prepare(dry=False):
    d = TR.prepare("AAAA", "alpha_beta", "latevar", 0.5, None, False, False)
    T = d["T"]
    rows = np.load(os.path.join(RD.OUTR, "join_AAAA.npz"))["brgbl_row"]
    B = RD.load_brgbl(("truth", "refit", "ids"))
    truth = B["truth"][rows]
    assert np.array_equal(B["refit"][rows, 0].astype(np.float32), T["r_d0"].astype(np.float32))
    fit = np.column_stack([T["r_d0"], T["r_z0"], T["r_rInv"], T["r_phi"], T["r_tanL"]]).astype(np.float64)
    assert np.array_equal(fit.astype(np.float32), B["refit"][rows, :5].astype(np.float32))
    del B
    tr = np.zeros(len(fit), bool)
    tr[d["tr"]] = True
    win = d["win"]
    assert np.array_equal(win, (np.abs(fit[:, 0]) > RD.D0_SPLIT).astype(np.int64))
    t = RD.targets(fit, truth)
    S, CAP = RD.target_norm(t, win, tr)
    names = list(d["names"])
    sig = RD.sigma_kalman(T["X_alpha_beta"], names)
    tn, rr, m = RD.normalized(t, win, S, CAP, sig)
    # amendment 1: no d0 value in the regression's inputs (no late input: the head reads the trunk only)
    d.update(Dr=np.zeros((len(fit), 0), np.float32), renc=None, tn=tn, rr=rr, mreg=m, S=S, CAP=CAP, fit=fit, truth=truth,
             brgbl_rows=rows)
    snet.truth_screen(names)
    return d


class RBatch(TR.Batch):
    def __init__(self, d, idx, form):
        super().__init__(d, idx, form)
        self.dreg = torch.as_tensor(d["Dr"][idx])
        self.tn = torch.as_tensor(d["tn"][idx])
        self.rr = torch.as_tensor(d["rr"][idx])
        self.mreg = torch.as_tensor(d["mreg"][idx])

    def sub(self, i):
        b = super().sub(i)
        for k in ("dreg", "tn", "rr", "mreg"):
            setattr(b, k, getattr(self, k)[i])
        return b


def reg_out(G, w):
    return torch.gather(G.view(-1, 2, 5), 1, w.view(-1, 1, 1).expand(-1, 1, 5)).squeeze(1)


def huber(x, delta=1.0):                     # amendment 3: delta 1 (in units of the track sigma)
    a = torch.abs(x)
    return torch.where(a <= delta, 0.5 * x * x, delta * (a - 0.5 * delta))


def losses(model, b, form, base, heads, reg_w):
    """(B, 8): the six, the start-radius (train.py's definitions) and the weighted regression term."""
    Fq, A, G = model(b.x, b.d0, b.dreg)
    out = torch.zeros(b.n, 8, dtype=b.x.dtype)
    F = TR.six_out(Fq, b.w, form, base)
    if "clean" in heads:
        out[:, 0] = TR.HEAD_W.get("clean", 1.0) * nn.functional.binary_cross_entropy_with_logits(F[:, 0], b.y, reduction="none")
    for k, h in enumerate(TR.WIDTH, start=1):
        if h in heads:
            Fk = F[:, k]
            l = Fk + 0.5 * b.R2[:, k - 1] * torch.exp(-2 * Fk)
            out[:, k] = TR.HEAD_W.get(h, 1.0) * torch.where(b.m, l, torch.zeros_like(l))
    L = QM.knot_logits(A)
    z = QM.read_curve(L, b.kk, b.ff)
    ls = nn.functional.binary_cross_entropy_with_logits(z, b.lab, reduction="none")
    out[:, 6] = TR.HEAD_W.get("start", 1.0) * torch.where(b.rows, ls, torch.zeros_like(ls)).sum(1)
    lr = huber(b.rr * reg_out(G, b.w) - b.tn).mean(1)
    out[:, 7] = reg_w * torch.where(b.mreg, lr, torch.zeros_like(lr))
    return out


def evaluate_losses(model, b, form, base, heads, reg_w, bs=20000):
    model.eval()
    tot = torch.zeros(8, dtype=torch.float64)
    with torch.no_grad():
        for i in range(0, b.n, bs):
            sl = torch.arange(i, min(i + bs, b.n))
            tot += losses(model, b.sub(sl), form, base, heads, reg_w).double().sum(0)
    v = (tot / b.n).numpy()
    return float(v.sum()), v.tolist()


def fit(model, btr, bva, form, base, heads, reg_w, epochs, lr, seed, bs=1024):
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.0)
    nb = math.ceil(btr.n / bs)
    total, warm, step = epochs * nb, nb, 0
    best, hist = (math.inf, None, -1, None), []
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(btr.n, generator=g)
        for k in range(nb):
            cur = lr * min(1.0, (step + 1) / warm) * (0.01 + 0.99 * 0.5 * (1 + math.cos(math.pi * step / total)))
            for pg in opt.param_groups:
                pg["lr"] = cur
            b = btr.sub(perm[k * bs:(k + 1) * bs])
            opt.zero_grad()
            loss = losses(model, b, form, base, heads, reg_w).sum(1).mean()
            loss.backward()
            opt.step()
            step += 1
        v, per = evaluate_losses(model, bva, form, base, heads, reg_w)
        hist.append(v)
        if np.isfinite(v) and v < best[0]:
            best = (v, copy.deepcopy(model.state_dict()), ep, per)
        if ep % 10 == 0 or ep == epochs - 1:
            snet.log(f"epoch {ep:3d} val {v:.5f} best {best[0]:.5f} @ {best[2]}")
    if best[1] is not None:
        model.load_state_dict(best[1])
    per = best[3]
    return {"val": best[0], "val_per_head": per, "val_six_start": None if per is None else float(sum(per[:7])),
            "val_reg": None if per is None else float(per[7]), "best_epoch": best[2], "history": hist,
            "failed": not np.isfinite(best[0])}


def predict(model, d, idx, form, bs=20000):
    model = model.double()
    F6, S, S1, REG = [], [], [], []
    with torch.no_grad():
        for i in range(0, len(idx), bs):
            j = idx[i:i + bs]
            x = torch.as_tensor(d["X"][j], dtype=torch.float64)
            w = torch.as_tensor(d["win"][j])
            Fq, A, G = model(x, torch.as_tensor(d["D"][j], dtype=torch.float64), torch.as_tensor(d["Dr"][j], dtype=torch.float64))
            F6.append(TR.six_out(Fq, w, form, torch.as_tensor(d["base"])).numpy())
            L = QM.knot_logits(A)
            z = QM.read_curve(L, torch.as_tensor(d["kk"][j]), torch.as_tensor(d["ff"][j], dtype=torch.float64))
            S.append(np.where(np.isfinite(d["T"]["x_R"][j]), torch.sigmoid(z).numpy(), np.nan))
            z1 = QM.read_curve(L, torch.as_tensor(d["k1"][j])[:, None], torch.as_tensor(d["f1"][j], dtype=torch.float64)[:, None])
            S1.append(np.where(d["has_r1"][j], torch.sigmoid(z1[:, 0]).numpy(), 0.0))
            REG.append(reg_out(G, w).numpy() * d["S"][d["win"][j]])
    model.float()
    return {"F6": np.concatenate(F6), "S": np.concatenate(S), "S1": np.concatenate(S1), "REG": np.concatenate(REG)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--reg-hidden", type=int, default=16)
    ap.add_argument("--reg-w", type=float, default=5.0)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--qat-epochs", type=int, default=25)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--qat-lr", type=float, default=1e-3)
    ap.add_argument("--bits", default="8")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    TR.HEAD_W.update({k: float(v) for k, v in (x.split("=") for x in RULED_W.split(","))})
    form = "sets"
    heads = set(TR.SIX) - {"clean"} | {"start"}
    trunk, sh = TR.SIZES[a.size]
    name = f"kalman_joint_s{a.size}_r{a.reg_hidden}_w{a.reg_w:g}_A_seed{a.seed}" + ("_dry" if a.dry else "")
    if a.dry:
        a.epochs, a.qat_epochs = 2, 2
    out = os.path.join(MODELS, name)
    if os.path.exists(os.path.join(out, "record.json")):
        snet.log(name, "done already")
        return
    os.makedirs(out, exist_ok=True)
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    t0 = time.time()
    d = prepare()
    tr = d["tr"]
    if a.dry:
        tr = np.random.default_rng(0).choice(tr, 20000, replace=False)
    btr, bva = RBatch(d, tr, form), RBatch(d, d["va"], form)
    base = torch.as_tensor(d["base"], dtype=torch.float32)
    n_in = d["X"].shape[1]
    skip_idx = [j for j, n in enumerate(d["names"]) if n.startswith(("final_var_", "sig_kf_"))]
    model = RegShared(n_in, trunk, 12, sh, n_d0=2, skip_idx=skip_idx, clean_hidden=0, reg_hidden=a.reg_hidden, n_dreg=0)
    with torch.no_grad():                                 # train.py's initialisation; the regression starts at the refit
        model.s2.weight.mul_(0.1)
        model.s2.bias.zero_()
        model.s2.bias[0] = math.log(0.13 / 0.87)
        model.s2.bias[1:] = 0.3
        model.qout.weight.mul_(0.1)
        model.qout.bias.zero_()
        model.skip.weight.zero_()
        model.r2.weight.mul_(0.1)
        model.r2.bias.zero_()
    nbin = int(np.sum(d["enc"]["binary"]))
    m6 = model.mults(nbin, n_used_q=2 * 5)
    reg_m = (model.r1.in_features * model.r1.out_features + model.r2.in_features * model.r2.out_features)
    rec = {"name": name, "args": vars(a), "heads": sorted(heads | {"reg"}), "trunk": list(trunk), "start_hidden": sh,
           "reg_hidden": a.reg_hidden, "n_in": n_in, "inputs": d["names"], "late_start": ["abs_d0", "final_var_d0"],
           "late_reg": [], "n_binary_inputs": nbin, "mults": m6, "mults_regression_output": int(reg_m),
           "S": d["S"].tolist(), "CAP": d["CAP"].tolist(), "n_train": int(len(tr)), "n_val": int(len(d["va"])), "stages": {}}
    snet.log(name, "trunk", trunk, "start", sh, "reg hidden", a.reg_hidden, "mults", m6, "of which regression", reg_m)
    r = fit(model, btr, bva, form, base, heads, a.reg_w, a.epochs, a.lr, a.seed)
    float_state = copy.deepcopy(model.state_dict())
    stages = {"float": r}
    preds = {"float": predict(model, d, d["te"], form)}
    preds["float_va"] = {"REG": predict(model, d, d["va"], form)["REG"]}
    torch.save(float_state, os.path.join(out, "state_float.pt"))
    cal = np.random.default_rng(a.seed).choice(d["tr"], 50000, replace=False)
    for bits in [int(x) for x in a.bits.split(",") if x]:
        model.load_state_dict(float_state)
        model.set_quant(bits, d["enc"]["I"], d["denc"]["I"], None, d["X"][cal], d["D"][cal], None)
        rq = fit(model, btr, bva, form, base, heads, a.reg_w, a.qat_epochs, a.qat_lr, a.seed + 1000 * bits)
        rq["act_int"] = dict(model.act_int)
        stages[f"qat{bits}"] = rq
        preds[f"qat{bits}"] = predict(model, d, d["te"], form)
        preds[f"qat{bits}_va"] = {"REG": predict(model, d, d["va"], form)["REG"]}
        json.dump(model.export(), open(os.path.join(out, f"export_qat{bits}.json"), "w"))
        torch.save(model.state_dict(), os.path.join(out, f"state_qat{bits}.pt"))
        model.q = None
        snet.log(name, f"{bits} bits: qat val {rq['val']:.5f}")
    rec["stages"] = stages
    rec["wall_s"] = round(time.time() - t0, 1)
    np.savez_compressed(os.path.join(out, "preds.npz"), te=d["te"], va=d["va"],
                        **{f"{st}_{k}": v.astype(np.float32) for st, p in preds.items() for k, v in p.items()})
    json.dump(rec, open(os.path.join(out, "record.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(out, "record.json.tmp"), os.path.join(out, "record.json"))
    snet.log(name, "done", f"{rec['wall_s']} s", "float val", r["val"])


if __name__ == "__main__":
    main()
