"""network_BRGBL: one network with 11 outputs on tracks_BRGBL (BRGBL_MVA_PLAN.md, section 5): the five widths and
the start-radius output (the ruled six-output design: |d0| beside the table d0 variance late into the start-radius
output; distilled at share 0.5 from the tree teachers_BRGBL) and the five parameter corrections added to the fit
(linear outputs of the shared trunk, with the signed fit - OT shifts of z0, phi0, tanL and 1/R late; no d0 value;
Huber delta 1 of (S_w g - t) / sigma_track, weight 5).

  python -B brgbl_net.py --size 1500|3000|6000 --seed 1 [--detector AAAA] [--quant none] [--variant alpha_beta] [--dry]

The six's losses and the recipe are train.py's (r2: d0 6, tanL 2, 1/R 4, phi 4, z0 1, start 1; 80 passes, AdamW 3e-3
cosine, batches of 1,024, the validation-best pass; QAT 25 passes at 8 bits). Inputs: the common list_BRGBL
(brgbl_inputs.py), encoded by encoders.py; truth only in the targets. Outputs: OUTB/models/<name>/ (record.json,
preds.npz with the stages' F6, S, S1 and REG = the physical corrections, on the validation and the test tracks).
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

import brgbl_inputs as BI
import encoders as EN
import qmodel as QM
import reg_data as RD
import snet

_spec = importlib.util.spec_from_file_location("snet_train", snet.CODE / "train.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)
torch.set_num_threads(int(os.environ.get("SHARED_NET_THREADS", "3")))
MODELS = os.path.join(BI.OUTB, "models")
RULED_W = "clean=16,d0=6,tanl=2,rinv=4,phi=4"
HEADS = {"d0", "z0", "tanl", "rinv", "phi", "start"}
LAMBDA = 0.5


class JointNet(QM.SharedNet):
    """qmodel.SharedNet (the ruled six-output shape) + the corrections: [trunk's last hidden layer, late shifts] -> 10."""

    def __init__(self, *a, n_late=4, corr_hidden=0, **k):
        super().__init__(*a, **k)
        self.n_late, self.corr_hidden = n_late, corr_hidden
        nin = self.trunk[-1].out_features + n_late
        self.rh = nn.Linear(nin, corr_hidden) if corr_hidden else None      # follow-up F1 / F2: a private layer
        self.rout = nn.Linear(corr_hidden or nin, 10)
        self.dreg_int = None
        self.detach_corr = False                 # follow-up F2d: the corrections do not train the shared layers

    def layers(self):
        return super().layers() + ([("corr1", self.rh)] if self.rh is not None else []) + [("corr", self.rout)]

    def set_quant(self, q, in_int, d0_int, dreg_int, Xcal, Dcal, Rcal):
        self.q, self.in_int = q, np.asarray(in_int)
        self.d0_int, self.dreg_int = np.asarray(d0_int), np.asarray(dreg_int)
        self.act_int = {}
        with torch.no_grad():
            self._forward_q(torch.as_tensor(Xcal), torch.as_tensor(Dcal), torch.as_tensor(Rcal), calibrate=True)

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
        hs, fs = self._act("start1", self._qlin(self.s1, torch.cat([h, dq], 1), np.concatenate([fin, fd])), calibrate)
        start = self._qlin(self.s2, hs, fs)
        fr = b - self.dreg_int
        rq = QM.fq(dreg, torch.as_tensor(fr, dtype=dreg.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
        zc, fzc = torch.cat([h.detach() if self.detach_corr else h, rq], 1), np.concatenate([fin, fr])
        if self.rh is not None:
            zc, fzc = self._act("corr1", self._qlin(self.rh, zc, fzc), calibrate)
        corr = self._qlin(self.rout, zc, fzc)
        return six, start, corr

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
        zc = torch.cat([h.detach() if self.detach_corr else h, dreg], 1)
        if self.rh is not None:
            zc = torch.relu(self.rh(zc))
        return six, start, self.rout(zc)


def teacher_paths(a):
    tag = f"{a.variant}_{a.detector}_{a.quant}_{a.ranker}_BRGBL"
    return (os.path.join(BI.OUTB, "trees", f"six_{tag}", "six.npz"), os.path.join(BI.OUTB, "trees", f"start_{tag}", "start.npz"))


def late_block(a):
    """Follow-up F2's late block (the separate network's BR-GBL block without angles), built once and stored as float32
    (OUTB/cache/lateblock_BRGBL_<...>.npz): building it beside the training data passed the 1.4 GB guard."""
    p = os.path.join(BI.OUTB, "cache", f"lateblock_BRGBL_{a.detector}_{a.quant}_{a.ranker}.npz")
    if not os.path.exists(p):
        RD.CHAIN_DIR = BI.chain_dir(a.detector, a.quant, a.ranker)
        Bk = RD.load_brgbl(("ids", "fit", "ot", "chi2", "code", "U", "R", "Z", "post", "s1", "s2", "ang"))
        Xb, nb = RD.brgbl_block(Bk, angles=False)
        del Bk
        snet.truth_screen(nb)
        np.savez(p + ".tmp.npz", X=Xb.astype(np.float32), names=np.array(nb))
        os.replace(p + ".tmp.npz", p)
        del Xb
    z = np.load(p)
    return z["X"], list(z["names"])


def prepare(a):
    C, J, SR, SRS, D = snet.tree_modules()
    if getattr(a, "corr_block", 0):
        LB = late_block(a)
    Z = np.load(BI.cache_path(a.detector, a.quant, a.ranker))
    names = list(Z[f"names_{a.variant}"])
    snet.truth_screen(names)
    Xraw = Z[f"X_{a.variant}"]
    role = Z["role"]
    tr = role == "train"
    win = Z["win"].astype(np.int64)
    y, R = Z["y_clean"].astype(np.float64), Z["R"]
    W = {"prompt": win == 0, "displaced": win == 1}
    P = {wn: J.Problem(y, R, np.flatnonzero(m & tr)) for wn, m in W.items()}
    enc = EN.fit(Xraw, names, tr)
    X = EN.apply(Xraw, enc)
    Draw = np.column_stack([Z["x_absd0"], Xraw[:, names.index("final_var_d0")].astype(np.float64)])
    denc = EN.fit(Draw, ["abs_d0", "final_var_d0"], tr)
    Dd = EN.apply(Draw, denc)
    Rc = np.full(R.shape, np.nan)
    for wi, wn in enumerate(snet.WINDOWS):
        m = win == wi
        Rc[m] = P[wn].R[m]
    matched = np.isfinite(R[:, 0])
    Rc = np.where(matched[:, None], Rc, 0.0)
    base = np.stack([P[wn].base for wn in snet.WINDOWS])
    T = {k: Z[k] for k in ("x_R", "x_r1", "x_r_prod", "x_t")}
    has = np.isfinite(T["x_t"])
    Rthr = T["x_R"]
    rows = np.isfinite(Rthr) & has[:, None]
    lab = (np.nan_to_num(T["x_r_prod"], nan=-1.0)[:, None] > np.nan_to_num(Rthr, nan=np.inf)).astype(np.float32)
    kk, ff = QM.interp_index(np.log(np.where(np.isfinite(Rthr), Rthr, 1.0)))
    r1 = T["x_r1"]
    k1, f1 = QM.interp_index(np.log(np.where(np.isfinite(r1), r1, 1.0))[:, None])
    R2 = (Rc ** 2).astype(np.float32)
    if LAMBDA >= 0:
        p6, ps = teacher_paths(a)
        F = np.load(p6)["F"].astype(np.float64)
        Sst = np.load(ps)["S"].astype(np.float64)
        cap2 = np.stack([P[wn].cap for wn in snet.WINDOWS])[win] ** 2
        sT2 = np.minimum(np.exp(2.0 * F[:, 1:]), cap2)
        R2 = np.where(matched[:, None], (1 - LAMBDA) * Rc ** 2 + LAMBDA * sT2, 0.0).astype(np.float32)
        lab = np.where(rows, (1 - LAMBDA) * lab + LAMBDA * np.nan_to_num(Sst, nan=0.0), 0.0).astype(np.float32)
    # the corrections
    t = Z["t"]
    S, CAP = RD.target_norm(t, win, tr)
    tn, rr, mreg = RD.normalized(t, win, S, CAP, Z["sig"])
    late, late_names = Z["shifts"], list(Z["shift_names"])
    if getattr(a, "corr_block", 0):              # follow-up F2: the separate network's BR-GBL block, late
        late, late_names = LB                    # it contains the four signed shifts of z0, phi0, tanL and 1/R
    renc = EN.fit(late, late_names, tr)
    Dr = EN.apply(late, renc)
    return {"T": T, "X": X, "Xref": None, "D": Dd, "enc": enc, "denc": denc, "renc": renc, "names": names,
            "y": y.astype(np.float32), "R2": R2, "R": Rc.astype(np.float32), "matched": matched, "win": win, "base": base,
            "rows": rows, "lab": lab, "kk": kk, "ff": ff, "k1": k1[:, 0], "f1": f1[:, 0], "has_r1": np.isfinite(r1),
            "Dr": Dr, "tn": tn, "rr": rr, "mreg": mreg, "S": S, "CAP": CAP,
            "tr": np.flatnonzero(tr), "va": np.flatnonzero(role == "val"), "te": np.flatnonzero(role == "test")}


class RBatch(TR.Batch):
    def __init__(self, d, idx, form):
        super().__init__(d, idx, form)
        self.dreg, self.tn = torch.as_tensor(d["Dr"][idx]), torch.as_tensor(d["tn"][idx])
        self.rr, self.mreg = torch.as_tensor(d["rr"][idx]), torch.as_tensor(d["mreg"][idx])

    def sub(self, i):
        b = super().sub(i)
        for k in ("dreg", "tn", "rr", "mreg"):
            setattr(b, k, getattr(self, k)[i])
        return b


def reg_out(G, w):
    return torch.gather(G.view(-1, 2, 5), 1, w.view(-1, 1, 1).expand(-1, 1, 5)).squeeze(1)


def huber(x, delta=1.0):
    ax = torch.abs(x)
    return torch.where(ax <= delta, 0.5 * x * x, delta * (ax - 0.5 * delta))


def losses(model, b, base, reg_w):
    Fq, A, G = model(b.x, b.d0, b.dreg)
    out = torch.zeros(b.n, 8, dtype=b.x.dtype)
    F = TR.six_out(Fq, b.w, "sets", base)
    for k, h in enumerate(TR.WIDTH, start=1):
        Fk = F[:, k]
        l = Fk + 0.5 * b.R2[:, k - 1] * torch.exp(-2 * Fk)
        out[:, k] = TR.HEAD_W.get(h, 1.0) * torch.where(b.m, l, torch.zeros_like(l))
    L = QM.knot_logits(A)
    z = QM.read_curve(L, b.kk, b.ff)
    ls = nn.functional.binary_cross_entropy_with_logits(z, b.lab, reduction="none")
    out[:, 6] = torch.where(b.rows, ls, torch.zeros_like(ls)).sum(1)
    lr = huber(b.rr * reg_out(G, b.w) - b.tn).mean(1)
    out[:, 7] = reg_w * torch.where(b.mreg, lr, torch.zeros_like(lr))
    return out


def evaluate_losses(model, b, base, reg_w, bs=10000):
    model.eval()
    tot = torch.zeros(8, dtype=torch.float64)
    with torch.no_grad():
        for i in range(0, b.n, bs):
            tot += losses(model, b.sub(torch.arange(i, min(i + bs, b.n))), base, reg_w).double().sum(0)
    v = (tot / b.n).numpy()
    return float(v.sum()), v.tolist()


def fit(model, btr, bva, base, reg_w, epochs, lr, seed, bs=1024):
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
            opt.zero_grad()
            loss = losses(model, btr.sub(perm[k * bs:(k + 1) * bs]), base, reg_w).sum(1).mean()
            loss.backward()
            opt.step()
            step += 1
        v, per = evaluate_losses(model, bva, base, reg_w)
        hist.append(v)
        if np.isfinite(v) and v < best[0]:
            best = (v, copy.deepcopy(model.state_dict()), ep, per)
        if ep % 10 == 0 or ep == epochs - 1:
            snet.log(f"epoch {ep:3d} val {v:.5f} best {best[0]:.5f} @ {best[2]}")
    if best[1] is not None:
        model.load_state_dict(best[1])
    return {"val": best[0], "val_per_head": best[3], "best_epoch": best[2], "history": hist, "failed": not np.isfinite(best[0])}


def predict(model, d, idx, bs=10000):
    model = model.double()
    F6, S, S1, REG = [], [], [], []
    with torch.no_grad():
        for i in range(0, len(idx), bs):
            j = idx[i:i + bs]
            w = torch.as_tensor(d["win"][j])
            Fq, A, G = model(torch.as_tensor(d["X"][j], dtype=torch.float64), torch.as_tensor(d["D"][j], dtype=torch.float64),
                             torch.as_tensor(d["Dr"][j], dtype=torch.float64))
            F6.append(TR.six_out(Fq, w, "sets", torch.as_tensor(d["base"])).numpy())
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
    ap.add_argument("--detector", default="AAAA")
    ap.add_argument("--quant", default="none")
    ap.add_argument("--ranker", default="rkmx_out_d3_n50c")
    ap.add_argument("--variant", default="alpha_beta")
    ap.add_argument("--reg-w", type=float, default=5.0)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--qat-epochs", type=int, default=25)
    ap.add_argument("--bits", default="8")
    ap.add_argument("--corr-hidden", type=int, default=0, help="follow-up F1: a private hidden layer for the corrections")
    ap.add_argument("--corr-block", type=int, default=0, help="follow-up F2: the separate network's BR-GBL block late")
    ap.add_argument("--corr-detach", type=int, default=0, help="follow-up F2d: stop the corrections' gradient at the trunk")
    ap.add_argument("--six-only", action="store_true", help="reference: the six-output network_BRGBL without corrections (their loss weight 0)")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    TR.HEAD_W.update({k: float(v) for k, v in (x.split("=") for x in RULED_W.split(","))})
    trunk, sh = TR.SIZES[a.size]
    fu = (f"_F{2 if a.corr_block else 1}{'d' if a.corr_detach else ''}k{a.corr_hidden}" if (a.corr_hidden or a.corr_block) else "")
    if a.six_only:
        a.reg_w = 0.0
    name = f"{'net6' if a.six_only else 'net11'}{fu}_s{a.size}_{a.variant}_{a.detector}_{a.quant}_{a.ranker}_BRGBL_seed{a.seed}" + ("_dry" if a.dry else "")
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
    d = prepare(a)
    tr = d["tr"] if not a.dry else np.random.default_rng(0).choice(d["tr"], 20000, replace=False)
    btr, bva = RBatch(d, tr, "sets"), RBatch(d, d["va"], "sets")
    base = torch.as_tensor(d["base"], dtype=torch.float32)
    skip_idx = [j for j, n in enumerate(d["names"]) if n.startswith(("final_var_", "sig_kf_"))]
    model = JointNet(d["X"].shape[1], trunk, 12, sh, n_d0=2, skip_idx=skip_idx, clean_hidden=0, n_late=d["Dr"].shape[1],
                     corr_hidden=a.corr_hidden)
    model.detach_corr = bool(a.corr_detach)
    with torch.no_grad():                                         # train.py's initialisation; corrections start at 0
        model.s2.weight.mul_(0.1)
        model.s2.bias.zero_()
        model.s2.bias[0] = math.log(0.13 / 0.87)
        model.s2.bias[1:] = 0.3
        model.qout.weight.mul_(0.1)
        model.qout.bias.zero_()
        model.skip.weight.zero_()
        model.rout.weight.mul_(0.1)
        model.rout.bias.zero_()
    nbin = int(np.sum(d["enc"]["binary"]))
    m = model.mults(nbin, n_used_q=2 * 5)
    m_corr = model.rout.in_features * model.rout.out_features + (0 if model.rh is None else model.rh.in_features * model.rh.out_features)
    rec = {"name": name, "tracks": "BRGBL", "args": vars(a), "heads": sorted(HEADS | {"corrections"}), "trunk": list(trunk),
           "start_hidden": sh, "n_in": int(d["X"].shape[1]), "inputs": d["names"], "late_start": ["abs_d0", "final_var_d0"],
           "late_corrections": ["shift_z0", "shift_phi", "shift_tanl", "shift_rinv"], "n_binary_inputs": nbin, "mults": m,
           "mults_corrections": int(m_corr), "S": d["S"].tolist(), "CAP": d["CAP"].tolist(), "teacher_share": LAMBDA,
           "n_train": int(len(tr)), "n_val": int(len(d["va"])), "stages": {}}
    snet.log(name, "trunk", trunk, "start", sh, "mults", m, "corrections", m_corr, "train", len(tr))
    r = fit(model, btr, bva, base, a.reg_w, a.epochs, 3e-3, a.seed)
    float_state = copy.deepcopy(model.state_dict())
    stages, preds = {"float": r}, {}
    for part in ("va", "te"):
        preds[f"float_{part}"] = predict(model, d, d[part])
    torch.save(float_state, os.path.join(out, "state_float.pt"))
    cal = np.random.default_rng(a.seed).choice(d["tr"], 50000, replace=False)
    for bits in [int(x) for x in a.bits.split(",") if x]:
        model.load_state_dict(float_state)
        model.set_quant(bits, d["enc"]["I"], d["denc"]["I"], d["renc"]["I"], d["X"][cal], d["D"][cal], d["Dr"][cal])
        rq = fit(model, btr, bva, base, a.reg_w, a.qat_epochs, 1e-3, a.seed + 1000 * bits)
        rq["act_int"] = dict(model.act_int)
        stages[f"qat{bits}"] = rq
        for part in ("va", "te"):
            preds[f"qat{bits}_{part}"] = predict(model, d, d[part])
        json.dump(model.export(), open(os.path.join(out, f"export_qat{bits}.json"), "w"))
        torch.save(model.state_dict(), os.path.join(out, f"state_qat{bits}.pt"))
        model.q = None
        snet.log(name, f"{bits} bits: qat val {rq['val']:.5f}")
    rec["stages"] = stages
    rec["wall_s"] = round(time.time() - t0, 1)
    np.savez_compressed(os.path.join(out, "preds.npz"), va=d["va"], te=d["te"],
                        **{f"{st}_{k}": v.astype(np.float32) for st, p in preds.items() for k, v in p.items()})
    json.dump(rec, open(os.path.join(out, "record.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(out, "record.json.tmp"), os.path.join(out, "record.json"))
    snet.log(name, "done", f"{rec['wall_s']} s", "float val", r["val"])


if __name__ == "__main__":
    main()
