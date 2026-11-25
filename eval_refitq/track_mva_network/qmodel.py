"""One network with shared layers for the seven track MVAs, with fixed-point (power-of-two) quantization, plain torch.

Shape:
  trunk     x (encoded common list [+ window bit]) -> H1 -> ReLU -> H2 -> ReLU -> h
  six       h -> linear -> 12 outputs (two output sets: prompt, displaced; the window picks one set) or 6 (window input)
            outputs: logit P(clean); log sigma_hat of d0, z0, tanL, 1/R, phi (the trees' margins, the same units)
  start     [h (+ the d0 pair, late injection)] -> K -> ReLU -> 13 knot outputs a_0..a_12 of the cumulative form:
            logit P(r > R_k) at fixed radii R_k (knots) = a_0 - sum_{j<=k} |a_j| (falls with R by construction);
            between knots linear in ln R; a threshold R reads l(ln R) (one multiply for a disc crossing; the fixed
            thresholds and the barrel radii are knots).
Quantization (bits b, "w" weights / "a" activations / "i" inputs, all b here):
  inputs   signed, b bits, per-input integer bits (encoders.fit); weights signed b bits with one power-of-two exponent
  per input column of each layer (an alignment shift in the adder tree); hidden activations after ReLU unsigned b bits,
  one power-of-two scale per layer (integer bits from the 99.9 % point on training tracks); biases at the
  accumulator's finest step (exact); outputs: the accumulator, unrounded (only compared / summed downstream).
  Straight-through gradients for the rounding (quantization-aware fine-tuning). Evaluation in float64 is exact.
"""
from __future__ import annotations

import math

import numpy as np
import torch
import torch.nn as nn

KNOTS_CM = (0.01, 0.03, 0.1, 0.3, 1.0, 2.85, 4.2, 5.95, 8.0, 10.33, 12.3, 14.49, 16.2)   # fixed thresholds, barrel radii


class STERound(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x):
        return torch.round(x)

    @staticmethod
    def backward(ctx, g):
        return g


def fq(x, frac, lo, hi):
    s = torch.pow(2.0, torch.as_tensor(frac, dtype=x.dtype))
    return torch.clamp(STERound.apply(x * s), lo, hi) / s


def knot_logits(a):
    """(B, K) raw knot outputs -> (B, K) logits falling with R."""
    return torch.cat([a[:, :1], a[:, :1] - torch.cumsum(torch.abs(a[:, 1:]), 1)], 1)


def interp_index(lnR):
    """Per threshold: knot segment k and fraction f (numpy, fixed per track: they do not depend on the network)."""
    g = np.log(np.asarray(KNOTS_CM))
    x = np.where(np.isfinite(lnR), lnR, g[0])
    k = np.clip(np.searchsorted(g, x, side="right") - 1, 0, len(g) - 2)
    f = np.clip((x - g[k]) / (g[k + 1] - g[k]), 0.0, 1.0)
    return k.astype(np.int64), f.astype(np.float32)


def read_curve(L, k, f):
    """Logit at the thresholds: L (B, K) knot logits, k / f (B, T) segment and fraction."""
    lo = torch.gather(L, 1, k)
    hi = torch.gather(L, 1, k + 1)
    return lo + f * (hi - lo)


class SharedNet(nn.Module):
    def __init__(self, n_in, trunk, n_q, start_hidden=None, n_d0=0, skip_idx=None, clean_hidden=0):
        super().__init__()
        # optional private hidden layer for the clean output (two output sets: clean is output 0 and 6)
        self.c1 = nn.Linear(trunk[-1], clean_hidden) if clean_hidden else None
        self.c2 = nn.Linear(clean_hidden, 2) if clean_hidden else None
        # optional linear skip from a few inputs (the variances) straight into the six outputs
        self.skip_idx = None if not skip_idx else list(skip_idx)
        self.skip = nn.Linear(len(skip_idx), n_q, bias=False) if (skip_idx and n_q) else None
        dims = [n_in] + list(trunk)
        self.trunk = nn.ModuleList([nn.Linear(a, b) for a, b in zip(dims[:-1], dims[1:])])
        self.qout = nn.Linear(dims[-1], n_q) if n_q else None
        self.n_d0 = n_d0
        if start_hidden:
            self.s1 = nn.Linear(dims[-1] + n_d0, start_hidden)
            self.s2 = nn.Linear(start_hidden, len(KNOTS_CM))
        else:
            self.s1 = self.s2 = None
        self.detach_start = False          # True: the start-radius loss does not train the shared layers
        self.q = None
        self.in_int = self.d0_int = None
        self.act_int = {}

    # ------------------------------------------------------------------ counting
    def layers(self):
        out = [("trunk%d" % j, L) for j, L in enumerate(self.trunk)]
        if self.qout is not None:
            out.append(("six", self.qout))
        if self.skip is not None:
            out.append(("skip", self.skip))
        if self.c1 is not None:
            out += [("clean1", self.c1), ("clean2", self.c2)]
        if self.s1 is not None:
            out += [("start1", self.s1), ("start2", self.s2)]
        return out

    def mults(self, binary_inputs=0, interp=12, n_used_q=None):
        """Multiplications per track: every weight once (dense count); 'dsp' without the products with binary inputs
        (an AND gate); plus the cumulative form's reads between knots (disc crossings, up to 6 x 2). n_used_q: the
        six-MVA outputs actually trained (a network for fewer MVAs keeps the 12-output layer but counts only those)."""
        dense = sum(L.in_features * (n_used_q if (nm in ("six", "skip") and n_used_q is not None) else L.out_features)
                    for nm, L in self.layers())
        start = interp if self.s1 is not None else 0
        return {"dense": dense + start, "dsp": dense - binary_inputs * self.trunk[0].out_features + start}

    # ------------------------------------------------------------------ quantization
    def set_quant(self, q, in_int, d0_int, Xcal, Dcal=None):
        """Fix the bit widths and calibrate the hidden layers' integer bits on training tracks."""
        self.q, self.in_int = q, np.asarray(in_int)
        self.d0_int = None if d0_int is None else np.asarray(d0_int)
        self.act_int = {}
        with torch.no_grad():
            self._forward_q(torch.as_tensor(Xcal), None if Dcal is None else torch.as_tensor(Dcal), calibrate=True)

    def _wfrac(self, L):
        m = L.weight.detach().abs().amax(dim=0).double().cpu().numpy()
        return self.q - (np.ceil(np.log2(np.maximum(m, 2.0 ** -20))).astype(int) + 1)

    def _qlin(self, L, h, fin):
        fw = self._wfrac(L)
        W = fq(L.weight, torch.as_tensor(fw[None, :]), -2 ** (self.q - 1), 2 ** (self.q - 1) - 1)
        acc = int(np.max(fin + fw))
        y = h @ W.T.to(h.dtype)
        if L.bias is None:
            return y
        b = fq(L.bias, acc, -2.0 ** 60, 2.0 ** 60)
        return y + b.to(h.dtype)

    def _act(self, name, z, calibrate):
        r = torch.relu(z)
        if calibrate:
            v = r.flatten()
            v = v[torch.randperm(v.numel())[:400_000]]
            self.act_int[name] = int(math.ceil(math.log2(max(float(torch.quantile(v.float(), 0.999)), 2.0 ** -12))))
        fa = self.q - self.act_int[name]
        return fq(r, fa, 0, 2 ** self.q - 1), np.full(z.shape[1], fa)

    def _forward_q(self, x, d0=None, calibrate=False):
        b = self.q
        fin = b - self.in_int
        h = fq(x, torch.as_tensor(fin, dtype=x.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
        xq, fx = h, fin
        for j, L in enumerate(self.trunk):
            h, fin = self._act("trunk%d" % j, self._qlin(L, h, fin), calibrate)
        six = self._qlin(self.qout, h, fin) if self.qout is not None else None
        if self.skip is not None:
            six = six + self._qlin(self.skip, xq[:, self.skip_idx], fx[self.skip_idx])
        if self.c1 is not None:
            hc, fc = self._act("clean1", self._qlin(self.c1, h, fin), calibrate)
            six = self._clean_into(six, self._qlin(self.c2, hc, fc))
        start = None
        if self.s1 is not None:
            z, fz = (h.detach() if self.detach_start else h), fin
            if self.n_d0:
                fd = b - self.d0_int
                dq = fq(d0, torch.as_tensor(fd, dtype=d0.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
                z, fz = torch.cat([h, dq], 1), np.concatenate([fin, fd])
            hs, fs = self._act("start1", self._qlin(self.s1, z, fz), calibrate)
            start = self._qlin(self.s2, hs, fs)
        return six, start

    @staticmethod
    def _clean_into(six, c):
        """Replace the clean outputs (0 and 6 of the two output sets) by the private layer's."""
        six = six.clone()
        six[:, 0], six[:, 6] = c[:, 0], c[:, 1]
        return six

    def forward(self, x, d0=None):
        if self.q is not None:
            return self._forward_q(x, d0)
        h = x
        for L in self.trunk:
            h = torch.relu(L(h))
        six = self.qout(h) if self.qout is not None else None
        if self.skip is not None:
            six = six + self.skip(x[:, self.skip_idx])
        if self.c1 is not None:
            six = self._clean_into(six, self.c2(torch.relu(self.c1(h))))
        start = None
        if self.s1 is not None:
            hh = h.detach() if self.detach_start else h
            z = torch.cat([hh, d0], 1) if self.n_d0 else hh
            start = self.s2(torch.relu(self.s1(z)))
        return six, start

    def export(self):
        """Weights, and in fixed point their integer codes and exponents (the record of a quantized model)."""
        out = {"q": self.q, "in_int": None if self.in_int is None else self.in_int.tolist(),
               "d0_int": None if self.d0_int is None else self.d0_int.tolist(), "act_int": self.act_int, "layers": {}}
        for name, L in self.layers():
            W = L.weight.detach().double().numpy()
            bb = None if L.bias is None else L.bias.detach().double().numpy().tolist()
            e = {"W": W.tolist(), "b": bb}
            if self.q is not None:
                fw = self._wfrac(L)
                e.update(w_frac=fw.tolist(), W_int=np.clip(np.round(W * 2.0 ** fw[None, :]), -2 ** (self.q - 1),
                                                           2 ** (self.q - 1) - 1).astype(int).tolist())
            out["layers"][name] = e
        return out
