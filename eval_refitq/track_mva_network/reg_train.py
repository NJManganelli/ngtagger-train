"""Train one track-parameter regression network on the BR-GBL fit (one configuration, one seed): float, then
quantization-aware fixed point at 8 bits; validation and test predictions of every stage.

  python -B reg_train.py --mode sep|frozen --hidden 32,16 [--angles 0] --seed 1 [--huber 2] [--dry]

Modes (SHARED_NETWORK.md, "Regressing the five track parameters: pre-declared"):
  sep     a separate network: the OT block (20) + the BR-GBL block (58, or 74 with the angles) -> H1 -> H2 -> 10 outputs.
          The BR-GBL study's file roles: training TTbar 1, 2, 3, 5, 7 + H->tautau 1, 2, 3; validation TTbar 8 +
          H->tautau 4; test TTbar 9, 10 + H->tautau 5.
  ksep    the separate network on the seedlessRefit Kalman tracks: the 81 common inputs + the refit's signed d0 and its
          variance -> H1 -> H2 -> 10; the shared-network study's split; test = its 175 test events.
  frozen  the shared form: the ruled six-output network's shared layers, frozen (reg_trunk.py: its last hidden layer,
          12 values, already in fixed point at 8 bits), + the BR-GBL block, late -> K -> 10 outputs. The shared-network
          study's tracks and event split, without any event of TTbar 9 and 10 in training or validation (the BR-GBL
          test files); test = its test events in TTbar 9 and 10.
Outputs: two sets of five (the window: |fit d0| <= 0.02 cm or above), each the correction g in units of S[w]; the
corrected parameter is fit + S[w] g (S a power of two: a shift). Loss (amendment 2): Huber (delta in units of the
track's own sigma) of (S[w] g - t) / sigma_track, mean over the five parameters, matched tracks only. Amendment 1: no
d0 value among the inputs (--d0value 1 only for the labelled diagnostic). Run names end in _A (the amended form). AdamW 3e-3 cosine, 80 passes, batches of 1,024, the validation-best pass kept; QAT 8
bits, 25 passes at 1e-3 from the float network (the shared network's recipe).
Fixed point (qmodel.py's scheme): inputs, weights and hidden activations b bits with power-of-two scales; the trunk's
hidden values enter as unsigned b-bit numbers in their own format; biases and sums exact; outputs unrounded sums.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn as nn

import encoders as EN
import reg_data as RD
from qmodel import STERound, fq

torch.set_num_threads(int(os.environ.get("SHARED_NET_THREADS", "3")))
MODELS = os.environ.get("REG_MODELS", os.path.join(RD.OUTR, "models"))
NAME_SUFFIX = os.environ.get("REG_NAME_SUFFIX", "")      # e.g. "_inner3x3_d3_BRGBL" for another chain's base


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


class QMLP(nn.Module):
    """inputs -> [Linear -> ReLU] x len(hidden) -> Linear (n_out). Fixed point as qmodel.SharedNet."""

    def __init__(self, n_in, hidden, n_out):
        super().__init__()
        dims = [n_in] + list(hidden) + [n_out]
        self.layers = nn.ModuleList([nn.Linear(a, b) for a, b in zip(dims[:-1], dims[1:])])
        self.q, self.act_int = None, {}
        self.in_frac = self.in_lo = self.in_hi = None

    def mults(self, n_binary):
        dense = sum(L.in_features * L.out_features for L in self.layers)
        return {"dense": int(dense), "dsp": int(dense - n_binary * self.layers[0].out_features)}

    def set_quant(self, q, in_frac, in_lo, in_hi, Xcal):
        self.q = q
        self.in_frac, self.in_lo, self.in_hi = np.asarray(in_frac), torch.as_tensor(in_lo), torch.as_tensor(in_hi)
        self.act_int = {}
        with torch.no_grad():
            self._forward_q(torch.as_tensor(Xcal), calibrate=True)

    def _wfrac(self, L):
        m = L.weight.detach().abs().amax(dim=0).double().cpu().numpy()
        return self.q - (np.ceil(np.log2(np.maximum(m, 2.0 ** -20))).astype(int) + 1)

    def _qlin(self, L, h, fin):
        fw = self._wfrac(L)
        W = fq(L.weight, torch.as_tensor(fw[None, :]), -2 ** (self.q - 1), 2 ** (self.q - 1) - 1)
        acc = int(np.max(fin + fw))
        y = h @ W.T.to(h.dtype)
        return y + fq(L.bias, acc, -2.0 ** 60, 2.0 ** 60).to(h.dtype)

    def _act(self, name, z, calibrate):
        r = torch.relu(z)
        if calibrate:
            v = r.flatten()
            v = v[torch.randperm(v.numel())[:400_000]]
            self.act_int[name] = int(math.ceil(math.log2(max(float(torch.quantile(v.float(), 0.999)), 2.0 ** -12))))
        fa = self.q - self.act_int[name]
        return fq(r, fa, 0, 2 ** self.q - 1), np.full(z.shape[1], fa)

    def _forward_q(self, x, calibrate=False):
        fin = self.in_frac
        s = torch.pow(2.0, torch.as_tensor(fin, dtype=x.dtype))
        h = torch.minimum(torch.maximum(STERound.apply(x * s), self.in_lo.to(x.dtype)), self.in_hi.to(x.dtype)) / s
        for j, L in enumerate(self.layers):
            z = self._qlin(L, h, fin)
            if j == len(self.layers) - 1:
                return z
            h, fin = self._act(f"h{j}", z, calibrate)

    def forward(self, x):
        if self.q is not None:
            return self._forward_q(x)
        h = x
        for j, L in enumerate(self.layers):
            h = L(h)
            if j < len(self.layers) - 1:
                h = torch.relu(h)
        return h

    def export(self):
        out = {"q": self.q, "act_int": self.act_int, "in_frac": None if self.in_frac is None else self.in_frac.tolist(), "layers": {}}
        for j, L in enumerate(self.layers):
            e = {"W": L.weight.detach().double().numpy().tolist(), "b": L.bias.detach().double().numpy().tolist()}
            if self.q is not None:
                fw = self._wfrac(L)
                e.update(w_frac=fw.tolist(), W_int=np.clip(np.round(L.weight.detach().double().numpy() * 2.0 ** fw[None, :]),
                                                           -2 ** (self.q - 1), 2 ** (self.q - 1) - 1).astype(int).tolist())
            out["layers"][f"l{j}"] = e
        return out


# ------------------------------------------------------------------------------------------------ data
KEYS = ("ids", "sample", "ot_feat", "ot", "truth", "fit", "refit", "chi2", "code", "U", "R", "Z", "post", "s1", "s2", "ang", "sig_fix")


def prepare(mode, angles, dry=False, d0value=False):
    B = RD.load_brgbl(KEYS)
    if mode == "sep":
        Xo, no = RD.ot_block(B, d0value)
        Xb, nb = RD.brgbl_block(B, angles, d0value)
        sig = RD.sigma_brgbl(B)
        X, names = np.column_stack([Xo, Xb]), no + nb
        del Xo, Xb
        role = B["_role"]
        ev = (B["sample"].astype(np.int64) * 100 + B["ids"][:, 0].astype(np.int64)) * 10 ** 6 + B["ids"][:, 1].astype(np.int64)
        fit, truth = B["fit"], B["truth"]
        Hraw, h_frac = None, None
        rows = np.arange(len(fit))
    elif mode == "ksep":
        import snet
        T = snet.load_cache("AAAA")
        rows = np.load(os.path.join(RD.OUTR, "join_AAAA.npz"))["brgbl_row"]
        names = list(T["names_alpha_beta"])
        X81 = T["X_alpha_beta"].astype(np.float64)
        sig = RD.sigma_kalman(X81, names)
        if d0value:                                              # the d0-value diagnostic only
            X = np.column_stack([X81, T["r_d0"].astype(np.float64)])
            names = names + ["kf_d0"]
        else:
            X = X81
        del X81
        role = np.where(T["_test"], "test", np.where(T["_val"], "val", "train")).astype(object)
        ev = T["_key"]
        fit = np.column_stack([T["r_d0"], T["r_z0"], T["r_rInv"], T["r_phi"], T["r_tanL"]]).astype(np.float64)
        assert np.array_equal(fit.astype(np.float32), B["refit"][rows, :5].astype(np.float32))
        truth = B["truth"][rows]
        Hraw, h_frac = None, None
        del T
    else:
        import snet
        Cz = np.load(snet.cache_path("AAAA"))
        key, te_, va_ = Cz["_key"], Cz["_test"].astype(bool), Cz["_val"].astype(bool)
        rows = np.load(os.path.join(RD.OUTR, "join_AAAA.npz"))["brgbl_row"]
        smp, fno = (key // 10 ** 13) // 100, (key // 10 ** 13) % 100
        brg_test_file = (smp == 0) & np.isin(fno, (9, 10))
        role = np.where(te_, "test", np.where(va_, "val", "train")).astype(object)
        role[brg_test_file & (role != "test")] = "excluded"      # BR-GBL test files: never trained or validated on
        role[(role == "test") & ~brg_test_file] = "excluded"     # the regression test: TTbar 9, 10 test events only
        ev = key
        n0 = len(B["fit"])
        for k in list(B):
            if isinstance(B[k], np.ndarray) and len(B[k]) == n0:
                B[k] = B[k][rows]
        Xb, nb = RD.brgbl_block(B, angles, d0value)
        X, names = Xb, nb
        sig = RD.sigma_brgbl(B)
        fit, truth = B["fit"], B["truth"]
        Hraw, h_frac = {}, {}
        for st in ("float", "qat8"):
            Z = np.load(os.path.join(RD.OUTR, f"trunk_{st}.npz"))
            Hraw[st], h_frac[st] = Z["H"].astype(np.float32), (None if int(Z["act_int_last"]) < 0 else 8 - int(Z["act_int_last"]))
    del B
    RD.screen(names)
    train, val, test = role == "train", role == "val", role == "test"
    if dry:
        k = np.flatnonzero(train)
        keep = np.zeros(len(train), bool)
        keep[np.random.default_rng(0).choice(k, 20000, replace=False)] = True
        train = keep
    win = (np.abs(fit[:, 0]) > RD.D0_SPLIT).astype(np.int64)
    t = RD.targets(fit, truth)
    S, CAP = RD.target_norm(t, win, train)
    tn, rr, m = RD.normalized(t, win, S, CAP, sig)
    enc = EN.fit(X, names, train)
    Xe = EN.apply(X, enc)
    return {"X": Xe, "names": names, "enc": enc, "H": Hraw, "h_frac": h_frac, "win": win, "t": t, "tn": tn, "rr": rr, "m": m,
            "S": S, "CAP": CAP, "tr": np.flatnonzero(train), "va": np.flatnonzero(val), "te": np.flatnonzero(test),
            "ev": ev, "rows": rows, "fit": fit, "truth": truth}


def inputs(d, stage):
    """Network input matrix of a stage (frozen: the stage's trunk values first)."""
    if d["H"] is None:
        return d["X"]
    return np.column_stack([d["H"]["float" if stage == "float" else "qat8"], d["X"]]).astype(np.float32)


def outputs(G, w):
    """(B, 10) -> (B, 5) of each track's own window."""
    return torch.gather(G.view(-1, 2, 5), 1, w.view(-1, 1, 1).expand(-1, 1, 5)).squeeze(1)


def huber(x, delta):
    a = torch.abs(x)
    return torch.where(a <= delta, 0.5 * x * x, delta * (a - 0.5 * delta))


def track_loss(model, x, w, tn, rr, m, delta):
    g = outputs(model(x), w)
    l = huber(rr * g - tn, delta).mean(1)
    return torch.where(m, l, torch.zeros_like(l))


def val_loss(model, x, w, tn, rr, m, delta, bs=20000):
    model.eval()
    tot, n = 0.0, int(m.sum())
    with torch.no_grad():
        for i in range(0, len(x), bs):
            tot += float(track_loss(model, x[i:i + bs], w[i:i + bs], tn[i:i + bs], rr[i:i + bs], m[i:i + bs], delta).double().sum())
    return tot / max(n, 1)


def fit(model, D, epochs, lr, seed, delta, bs=1024):
    xtr, wtr, ttr, rtr, mtr, xva, wva, tva, rva, mva = D
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=0.0)
    nb = math.ceil(len(xtr) / bs)
    total, warm, step = epochs * nb, nb, 0
    best, hist = (math.inf, None, -1), []
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(xtr), generator=g)
        for k in range(nb):
            cur = lr * min(1.0, (step + 1) / warm) * (0.01 + 0.99 * 0.5 * (1 + math.cos(math.pi * step / total)))
            for pg in opt.param_groups:
                pg["lr"] = cur
            i = perm[k * bs:(k + 1) * bs]
            opt.zero_grad()
            l = track_loss(model, xtr[i], wtr[i], ttr[i], rtr[i], mtr[i], delta)
            loss = l.sum() / mtr[i].sum().clamp(min=1)
            loss.backward()
            opt.step()
            step += 1
        v = val_loss(model, xva, wva, tva, rva, mva, delta)
        hist.append(v)
        if np.isfinite(v) and v < best[0]:
            best = (v, copy.deepcopy(model.state_dict()), ep)
        if ep % 10 == 0 or ep == epochs - 1:
            log(f"epoch {ep:3d} val {v:.5f} best {best[0]:.5f} @ {best[2]}")
    if best[1] is not None:
        model.load_state_dict(best[1])
    return {"val": best[0], "best_epoch": best[2], "history": hist, "failed": not np.isfinite(best[0])}


def predict(model, x, w, S, bs=20000):
    """Physical corrections (the study's units) of each track's own window, float64 (exact for the fixed point)."""
    model = model.double()
    out = []
    with torch.no_grad():
        for i in range(0, len(x), bs):
            out.append(outputs(model(torch.as_tensor(x[i:i + bs], dtype=torch.float64)), torch.as_tensor(w[i:i + bs])).numpy())
    model.float()
    G = np.concatenate(out)
    return G * S[w]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", required=True, choices=["sep", "frozen", "ksep"])
    ap.add_argument("--hidden", default="32,16")
    ap.add_argument("--angles", type=int, default=1)
    ap.add_argument("--d0value", type=int, default=0, help="1: the d0-value diagnostic (fit and OT d0 as inputs)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--huber", type=float, default=2.0)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--qat-epochs", type=int, default=25)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--qat-lr", type=float, default=1e-3)
    ap.add_argument("--bits", default="8")
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    hidden = tuple(int(x) for x in a.hidden.split(","))
    base = "kalman" if a.mode == "ksep" else "brgbl"
    name = (a.tag or f"{base}_{a.mode}_h{'x'.join(map(str, hidden))}_ang{a.angles}_hub{a.huber:g}{'_d0v' if a.d0value else ''}_A{NAME_SUFFIX}") + f"_seed{a.seed}"
    if a.dry:
        name += "_dry"
        a.epochs, a.qat_epochs = 2, 2
    out = os.path.join(MODELS, name)
    if os.path.exists(os.path.join(out, "record.json")):
        log(name, "done already")
        return
    os.makedirs(out, exist_ok=True)
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    t0 = time.time()
    d = prepare(a.mode, bool(a.angles), a.dry, bool(a.d0value))
    nbin = int(np.sum(d["enc"]["binary"]))
    n_h = 0 if d["H"] is None else d["H"]["float"].shape[1]
    model = QMLP(n_h + d["X"].shape[1], hidden, 10)
    with torch.no_grad():                                   # start at the fit itself: zero corrections
        model.layers[-1].weight.mul_(0.1)
        model.layers[-1].bias.zero_()
    rec = {"name": name, "args": vars(a), "inputs": ([f"trunk_h{i}" for i in range(n_h)] + d["names"]), "n_in": n_h + d["X"].shape[1],
           "n_binary_inputs": nbin, "mults": model.mults(nbin), "hidden": list(hidden), "S": d["S"].tolist(), "CAP": d["CAP"].tolist(),
           "n_train": int(len(d["tr"])), "n_val": int(len(d["va"])), "n_test": int(len(d["te"])),
           "encoders": {k: v for k, v in d["enc"].items() if k != "valid"}, "stages": {}}
    log(name, "inputs", rec["n_in"], "hidden", hidden, "mults", rec["mults"], "train", len(d["tr"]))
    preds = {}
    tt = lambda v: torch.as_tensor(v)                                                     # noqa: E731
    for stage in ["float"] + [f"qat{b}" for b in a.bits.split(",") if b]:
        Xs = inputs(d, stage)
        D = (tt(Xs[d["tr"]]), tt(d["win"][d["tr"]]), tt(d["tn"][d["tr"]]), tt(d["rr"][d["tr"]]), tt(d["m"][d["tr"]]),
             tt(Xs[d["va"]]), tt(d["win"][d["va"]]), tt(d["tn"][d["va"]]), tt(d["rr"][d["va"]]), tt(d["m"][d["va"]]))
        if stage == "float":
            r = fit(model, D, a.epochs, a.lr, a.seed, a.huber)
            float_state = copy.deepcopy(model.state_dict())
        else:
            bits = int(stage[3:])
            model.load_state_dict(float_state)
            I = np.asarray(d["enc"]["I"])
            frac = bits - I
            lo, hi = np.full(len(I), -2.0 ** (bits - 1)), np.full(len(I), 2.0 ** (bits - 1) - 1)
            if n_h:
                frac = np.concatenate([np.full(n_h, d["h_frac"]["qat8"]), frac])
                lo, hi = np.concatenate([np.zeros(n_h), lo]), np.concatenate([np.full(n_h, 2.0 ** bits - 1), hi])
            cal = np.random.default_rng(a.seed).choice(d["tr"], min(50000, len(d["tr"])), replace=False)
            model.set_quant(bits, frac, lo, hi, Xs[cal])
            r = fit(model, D, a.qat_epochs, a.qat_lr, a.seed + 1000 * bits, a.huber)
            r["act_int"] = dict(model.act_int)
            json.dump(model.export(), open(os.path.join(out, f"export_{stage}.json"), "w"))
        torch.save(model.state_dict(), os.path.join(out, f"state_{stage}.pt"))
        for part in ("va", "te"):
            preds[f"{stage}_{part}"] = predict(model, Xs[d[part]], d["win"][d[part]], d["S"]).astype(np.float32)
        rec["stages"][stage] = r
        log(name, stage, "val", r["val"])
        if stage != "float":
            model.q = None
    np.savez_compressed(os.path.join(out, "preds.npz"), va=d["va"], te=d["te"], **preds)
    rec["wall_s"] = round(time.time() - t0, 1)
    json.dump(rec, open(os.path.join(out, "record.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(out, "record.json.tmp"), os.path.join(out, "record.json"))
    log(name, "done", rec["wall_s"], "s")


if __name__ == "__main__":
    main()
