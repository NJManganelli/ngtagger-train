"""Small per-slot scoring networks with fixed-point (power-of-two) quantization, in plain torch.

Input formats (hardware-shaped, one fixed-point format per input, set once from the training files):
  x -> x * 2^k, k such that the median of |x| lands in (0.5, 1]; integer bits I (sign included) such that the
  99.9 % point of |x * 2^k| is representable; saturating at +-2^(I-1). Binary inputs: scale 1, I = 2.
Quantized forward (bit configuration {"w": W_w, "a": W_a, "i": W_in}):
  inputs   signed, W_in bits per input, I integer bits: step 2^-(W_in - I)
  weights  signed, W_w bits, one power-of-two exponent per input column of each layer (largest weight of the column
           representable); in hardware the exponent is a fixed alignment of that product in the adder tree
  hidden   after ReLU, unsigned, W_a bits, one power-of-two scale per layer: integer bits = ceil(log2 q99.9) of the
           activation on training slots
  bias     rounded to the accumulator's finest step: exact in the adder tree
  output   the final sum, unrounded (only compared)
Straight-through gradients for the rounding (quantization-aware fine-tuning).
"""
from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn as nn

torch.set_num_threads(3)


def input_formats(X, binary_mask, nmax=300_000, seed=0):
    """-> {"s": power-of-two scale per input, "I": integer bits per input (sign included)}."""
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(X), nmax, replace=False) if len(X) > nmax else slice(None)
    A = np.abs(X[idx]).astype(np.float32)
    q50 = np.array([np.quantile(A[:, j], 0.5) for j in range(A.shape[1])])
    q999 = np.array([np.quantile(A[:, j], 0.999) for j in range(A.shape[1])])
    ref = np.where(q50 > 0, q50, q999)
    k = np.where(ref > 0, -np.ceil(np.log2(np.maximum(ref, 1e-30))), 0.0)
    s = np.power(2.0, k)
    s[binary_mask] = 1.0
    I = np.maximum(1, np.ceil(np.log2(np.maximum(q999 * s, 1e-30)))).astype(int) + 1
    I[binary_mask] = 2
    return {"s": s.astype(np.float32), "I": I}


def prep_(X, fmt):
    """In place: X <- saturate(X * s, +-2^(I-1))."""
    X *= fmt["s"]
    lim = np.power(2.0, fmt["I"] - 1).astype(np.float32)
    np.clip(X, -lim, lim - lim * 2.0 ** -14, out=X)
    return X


class STERound(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        return torch.round(x)

    @staticmethod
    def backward(ctx, g):
        return g


def fq(x, frac, lo, hi):
    """Fixed point with 'frac' fractional bits (scalar or per column), integer range [lo, hi] in step units."""
    s = torch.pow(2.0, torch.as_tensor(frac, dtype=x.dtype))
    return torch.clamp(STERound.apply(x * s), lo, hi) / s


class QNet(nn.Module):
    def __init__(self, n_in, hidden):
        super().__init__()
        dims = [n_in] + list(hidden) + [1]
        self.layers = nn.ModuleList([nn.Linear(a, b) for a, b in zip(dims[:-1], dims[1:])])
        self.q = None                     # {"w", "a", "i"} bits
        self.in_int = None                # integer bits per input
        self.act_int = None               # integer bits per hidden layer

    def set_quant(self, q, in_int, Xcal=None):
        self.q, self.in_int = q, np.asarray(in_int)
        with torch.no_grad():
            h, ints = self.quant_in(torch.as_tensor(Xcal)), []
            for L in self.layers[:-1]:
                h = torch.relu(h @ self.qw(L)[0].T + L.bias)
                v = h.flatten()
                v = v[torch.randperm(v.numel())[:200_000]]
                ints.append(int(math.ceil(math.log2(max(float(torch.quantile(v, 0.999)), 2 ** -12)))))
                h = fq(h, q["a"] - ints[-1], 0, 2 ** q["a"] - 1)
            self.act_int = ints

    def in_frac(self):
        return self.q["i"] - self.in_int

    def quant_in(self, x):
        return fq(x, self.in_frac(), -2 ** (self.q["i"] - 1), 2 ** (self.q["i"] - 1) - 1)

    def wfrac(self, L):
        m = L.weight.detach().abs().amax(dim=0).double().numpy()                 # per input column
        return self.q["w"] - (np.ceil(np.log2(np.maximum(m, 2 ** -16))).astype(int) + 1)

    def qw(self, L):
        fw = self.wfrac(L)
        return fq(L.weight, fw[None, :], -2 ** (self.q["w"] - 1), 2 ** (self.q["w"] - 1) - 1), fw

    def forward(self, x):
        if self.q is None:
            h = x
            for L in self.layers[:-1]:
                h = torch.relu(L(h))
            return self.layers[-1](h).squeeze(-1)
        q = self.q
        fin = self.in_frac()
        h = self.quant_in(x)
        for j, L in enumerate(self.layers):
            W, fw = self.qw(L)
            b = fq(L.bias, int(np.max(fin + fw)), -2 ** 50, 2 ** 50)
            h = h @ W.T + b
            if j < len(self.layers) - 1:
                fa = q["a"] - self.act_int[j]
                h = fq(torch.relu(h), fa, 0, 2 ** q["a"] - 1)
                fin = np.full(L.weight.shape[0], fa)
        return h.squeeze(-1)

    def export(self):
        """Weights as integers and formats (for the record and the numpy forward)."""
        out = {"q": self.q, "in_int": None if self.in_int is None else self.in_int.tolist(), "act_int": self.act_int,
               "layers": []}
        fin = None if self.q is None else self.in_frac()
        for j, L in enumerate(self.layers):
            W, b = L.weight.detach().double().numpy(), L.bias.detach().double().numpy()
            if self.q is None:
                out["layers"].append({"W": W, "b": b})
                continue
            fw = self.wfrac(L)
            acc = int(np.max(fin + fw))
            out["layers"].append({"W_int": np.clip(np.round(W * 2.0 ** fw[None, :]), -2 ** (self.q["w"] - 1), 2 ** (self.q["w"] - 1) - 1),
                                  "w_frac": fw, "in_frac": np.asarray(fin), "b_acc": np.round(b * 2.0 ** acc), "acc_frac": acc})
            if j < len(self.layers) - 1:
                fin = np.full(L.weight.shape[0], self.q["a"] - self.act_int[j])
        return out


def forward_np(model, X, batch=50_000):
    """Exact evaluation in float64 (fixed-point values and sums are exact in float64)."""
    m = model.double()
    out = []
    with torch.no_grad():
        for i in range(0, len(X), batch):
            out.append(m(torch.as_tensor(X[i:i + batch], dtype=torch.float64)).numpy())
    model.float()
    return np.concatenate(out) if out else np.zeros(0)


def bce(model, X, y, batch=50_000):
    lf = nn.BCEWithLogitsLoss(reduction="sum")
    tot = 0.0
    with torch.no_grad():
        for i in range(0, len(X), batch):
            tot += float(lf(model(torch.as_tensor(X[i:i + batch])), torch.as_tensor(y[i:i + batch])))
    return tot / max(len(X), 1)


def fit(model, Xtr, ytr, Xva, yva, epochs, lr, seed, bs=4096, lr_end=None):
    """Adam, cosine learning rate, BCE on logits; returns the state of the epoch with the lowest validation loss."""
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    lr_end = lr / 100 if lr_end is None else lr_end
    Xt, yt = torch.as_tensor(Xtr), torch.as_tensor(ytr)
    lf = nn.BCEWithLogitsLoss()
    best, hist = (math.inf, None, -1), []
    nb = math.ceil(len(Xt) / bs)
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(len(Xt), generator=g)
        for k in range(nb):
            cur = lr_end + 0.5 * (lr - lr_end) * (1 + math.cos(math.pi * (ep + k / nb) / epochs))
            for pg in opt.param_groups:
                pg["lr"] = cur
            i = perm[k * bs:(k + 1) * bs]
            opt.zero_grad()
            loss = lf(model(Xt[i]), yt[i])
            loss.backward()
            opt.step()
        model.eval()
        vl = bce(model, Xva, yva)
        hist.append(vl)
        if vl < best[0]:
            best = (vl, {k: v.clone() for k, v in model.state_dict().items()}, ep)
    if best[1] is not None:
        model.load_state_dict(best[1])
    return {"val_loss": best[0], "best_epoch": best[2], "history": hist}
