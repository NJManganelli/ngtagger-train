"""(Copied unchanged from ~/smartpixels/scratch_local/l1flow/flow/nsf.py, 2026-11-13 prototype.)
Minimal conditional neural spline flow (rational-quadratic coupling, Durkan et al. 2019) in plain torch.

No flow library is installed in the ngtagger-train pixi env (zuko / nflows / normflows absent; torch 2.13 present),
so the few pieces needed for the prototype are written here: the monotonic rational-quadratic spline with identity
tails outside [-B, B], an affine-free coupling layer conditioned on a context vector, fixed permutations, and a
standard-normal base. Both directions are exact; log|det J| is exact.
"""
import math

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

MIN_W = 1e-3
MIN_H = 1e-3
MIN_D = 1e-3


def _rqs(x, uw, uh, ud, inverse, B):
    """Rational-quadratic spline on [-B, B]; uw, uh: (..., K); ud: (..., K+1) already padded."""
    K = uw.shape[-1]
    w = F.softmax(uw, -1)
    w = MIN_W + (1 - MIN_W * K) * w
    cw = F.pad(torch.cumsum(w, -1), (1, 0), value=0.0)
    cw = 2 * B * cw - B
    cw[..., 0] = -B
    cw[..., -1] = B
    w = cw[..., 1:] - cw[..., :-1]
    d = MIN_D + F.softplus(ud)
    h = F.softmax(uh, -1)
    h = MIN_H + (1 - MIN_H * K) * h
    ch = F.pad(torch.cumsum(h, -1), (1, 0), value=0.0)
    ch = 2 * B * ch - B
    ch[..., 0] = -B
    ch[..., -1] = B
    h = ch[..., 1:] - ch[..., :-1]

    loc = ch if inverse else cw
    loc = loc.clone()
    loc[..., -1] += 1e-6
    idx = (torch.sum(x[..., None] >= loc, -1) - 1).clamp(0, K - 1)[..., None]
    icw = cw.gather(-1, idx)[..., 0]
    iw = w.gather(-1, idx)[..., 0]
    ich = ch.gather(-1, idx)[..., 0]
    ih = h.gather(-1, idx)[..., 0]
    idelta = (h / w).gather(-1, idx)[..., 0]
    id0 = d.gather(-1, idx)[..., 0]
    id1 = d[..., 1:].gather(-1, idx)[..., 0]

    if inverse:
        a = (x - ich) * (id0 + id1 - 2 * idelta) + ih * (idelta - id0)
        b = ih * id0 - (x - ich) * (id0 + id1 - 2 * idelta)
        c = -idelta * (x - ich)
        disc = (b * b - 4 * a * c).clamp_min(0)
        root = (2 * c) / (-b - torch.sqrt(disc))
        y = root * iw + icw
        t1 = root * (1 - root)
        den = idelta + (id0 + id1 - 2 * idelta) * t1
        dnum = idelta ** 2 * (id1 * root ** 2 + 2 * idelta * t1 + id0 * (1 - root) ** 2)
        return y, -(torch.log(dnum) - 2 * torch.log(den))
    theta = (x - icw) / iw
    t1 = theta * (1 - theta)
    num = ih * (idelta * theta ** 2 + id0 * t1)
    den = idelta + (id0 + id1 - 2 * idelta) * t1
    y = ich + num / den
    dnum = idelta ** 2 * (id1 * theta ** 2 + 2 * idelta * t1 + id0 * (1 - theta) ** 2)
    return y, torch.log(dnum) - 2 * torch.log(den)


def rqs_unconstrained(x, uw, uh, ud, inverse, B):
    inside = (x >= -B) & (x <= B)
    y = x.clone()
    ld = torch.zeros_like(x)
    const = math.log(math.exp(1 - MIN_D) - 1)  # softplus(const) + MIN_D = 1: slope 1 at the edges
    ud = F.pad(ud, (1, 1), value=const)
    if inside.any():
        yi, li = _rqs(x[inside], uw[inside], uh[inside], ud[inside], inverse, B)
        y[inside] = yi
        ld[inside] = li
    return y, ld


class Coupling(nn.Module):
    def __init__(self, dim, mask, ctx_dim, hidden=128, bins=8, B=8.0):
        super().__init__()
        self.register_buffer("mask", torch.as_tensor(mask, dtype=torch.bool))
        self.n_id = int(self.mask.sum())
        self.n_tr = dim - self.n_id
        self.K = bins
        self.B = B
        self.net = nn.Sequential(
            nn.Linear(self.n_id + ctx_dim, hidden), nn.SiLU(),
            nn.Linear(hidden, hidden), nn.SiLU(),
            nn.Linear(hidden, self.n_tr * (3 * bins - 1)),
        )
        nn.init.zeros_(self.net[-1].weight)  # start at (near) identity
        nn.init.zeros_(self.net[-1].bias)

    def _params(self, x_id, ctx):
        p = self.net(torch.cat([x_id, ctx], 1)).view(-1, self.n_tr, 3 * self.K - 1)
        return p[..., :self.K], p[..., self.K:2 * self.K], p[..., 2 * self.K:]

    def forward(self, x, ctx):  # data -> latent
        uw, uh, ud = self._params(x[:, self.mask], ctx)
        y_tr, ld = rqs_unconstrained(x[:, ~self.mask], uw, uh, ud, False, self.B)
        y = x.clone()
        y[:, ~self.mask] = y_tr
        return y, ld.sum(1)

    def inverse(self, y, ctx):  # latent -> data
        uw, uh, ud = self._params(y[:, self.mask], ctx)
        x_tr, _ = rqs_unconstrained(y[:, ~self.mask], uw, uh, ud, True, self.B)
        x = y.clone()
        x[:, ~self.mask] = x_tr
        return x


class CondNSF(nn.Module):
    """x (n, dim) | ctx (n, ctx_dim). A context embedding MLP feeds every coupling layer."""

    def __init__(self, dim, ctx_dim, n_layers=8, hidden=128, bins=8, emb=32, seed=0):
        super().__init__()
        g = np.random.default_rng(seed)
        self.dim = dim
        self.embed = nn.Sequential(nn.Linear(ctx_dim, 64), nn.SiLU(), nn.Linear(64, emb))
        self.layers = nn.ModuleList()
        perms = []
        for i in range(n_layers):
            m = np.zeros(dim, bool)
            m[: dim // 2] = True
            if i % 2:
                m = ~m
            self.layers.append(Coupling(dim, m, emb, hidden, bins))
            perms.append(g.permutation(dim))
        self.register_buffer("perms", torch.as_tensor(np.array(perms), dtype=torch.long))
        self.register_buffer("iperms", torch.as_tensor(np.array([np.argsort(p) for p in perms]), dtype=torch.long))

    def log_prob(self, x, ctx):
        e = self.embed(ctx)
        ld = torch.zeros(x.shape[0], device=x.device)
        for layer, p in zip(self.layers, self.perms):
            x = x[:, p]
            x, l = layer(x, e)
            ld = ld + l
        return -0.5 * (x ** 2).sum(1) - 0.5 * self.dim * math.log(2 * math.pi) + ld

    @torch.no_grad()
    def sample(self, ctx, generator=None):
        e = self.embed(ctx)
        z = torch.randn(ctx.shape[0], self.dim, generator=generator, device=ctx.device)
        for layer, ip in zip(reversed(self.layers), reversed(self.iperms)):
            z = layer.inverse(z, e)
            z = z[:, ip]
        return z


def _selftest():
    torch.manual_seed(0)
    f = CondNSF(5, 3, n_layers=4)
    for prm in f.parameters():  # randomize so the test is not at identity
        prm.data.normal_(0, 0.08)
    c = torch.randn(64, 3)
    z = torch.randn(64, 5) * 3
    e = f.embed(c)
    # round trip latent -> data -> latent
    torch.manual_seed(1)
    xs = f.sample(c)
    torch.manual_seed(1)
    z0 = torch.randn(64, 5)
    yy = xs.clone()
    for layer, p in zip(f.layers, f.perms):
        yy = yy[:, p]
        yy, _ = layer(yy, e)
    err = (yy - z0).abs().max().item()
    # numerical log-det check on one coupling via autograd jacobian
    lay = f.layers[0]
    xx = z[:1].clone().requires_grad_(True)
    J = torch.autograd.functional.jacobian(lambda t: lay(t, e[:1])[0], xx)[0, :, 0, :]
    _, ld = lay(xx, e[:1])
    return err, float(torch.logdet(J).item() - ld.item())


if __name__ == "__main__":
    print("round-trip max error, logdet error:", _selftest())
