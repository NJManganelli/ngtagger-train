"""network_OT: one network with shared layers on the common list_OT (PLAN.md section 5), one configuration and seed.

  python -B net.py --target low|next|ideal|stretch --size 1500|3000|6000 --seed 1 [--distill 0.5] [--bits 8,6] [--dry]

Shape: inputs (encoded) -> H1 -> ReLU -> H2 -> ReLU (trunk);
  widths       linear from the trunk: log sigma_hat - base per parameter (the trees' units)
  corrections  linear from the trunk: the correction to the fit in the width units (corrected = fit + output)
  start        [trunk, |d0| (late)] -> K -> ReLU -> 9 knot values; logit at threshold k = a_0 - sum_{1..k} |a_j| (falls
               with R by construction); the 9 thresholds are the knots (no interpolation).
Heads: low = d0 width + d0 correction + start; next = + z0; ideal = five widths + start; stretch = ideal + five
corrections. Losses: widths F + R2 exp(-2F) / 2 (R2 = (1 - L) r^2 + L sigma_teacher^2, capped); start: summed log-loss
over the 9 thresholds (label (1 - L) 1[r_prod > R] + L p_teacher), tracks with a particle; corrections: Huber (delta 1)
of (output - t) / sigma_track, t / sigma clipped to +-20, mean over the corrected parameters. Weights: d0 6, z0 1,
tanl 2, rinv 4, phi 4, start 1, corrections 5. Recipe: AdamW 3e-3, one warm-up pass, cosine, 80 passes, batches of
1,024, the validation-best pass; QAT at each of --bits, 25 passes (1e-3) from the float network.
Fixed point (qmodel.py's, copied): inputs b bits per input (encoder ranges); weights b bits, one power-of-two exponent
per input column of each layer; hidden activations unsigned b bits after ReLU, one scale per layer (99.9 % point on
training tracks); biases at the accumulator's step; outputs = the accumulator (exact). Evaluation in float64: exact.
Outputs: out/models/<name>/ (record.json, preds.npz on validation, test, H->tautau test; state_*.pt; export_qat*.json).
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import encoders as EN  # noqa: E402
import tqcommon as C  # noqa: E402

torch.set_num_threads(3)
PARAMS = ("d0", "z0", "tanl", "rinv", "phi")
HEAD_W = {"d0": 6.0, "z0": 1.0, "tanl": 2.0, "rinv": 4.0, "phi": 4.0}
START_W, CORR_W = 1.0, 5.0
CORR_SCALED = False        # _OTBRGBL deviation 7: correction output = (per seed type and |eta| bin spread) x network output
SIZES = {1500: ((12, 12), 8), 3000: ((26, 16), 12), 6000: ((48, 24), 16)}
TARGETS = {"low": (("d0",), ("d0",), True), "next": (("d0", "z0"), ("d0", "z0"), True),
           "ideal": (PARAMS, (), True), "stretch": (PARAMS, PARAMS, True)}
NK = 9
WINSOR = 99.5
TREES = {"width": "width_{p}_d3_n100_" + C.TAG, "start": "start_d4_n150_" + C.TAG, "widthc": "widthc_d0_d3_n100_" + C.TAG}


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
    return torch.cat([a[:, :1], a[:, :1] - torch.cumsum(torch.abs(a[:, 1:]), 1)], 1)


class TQNet(nn.Module):
    def __init__(self, n_in, trunk, n_w, n_c, K):
        super().__init__()
        dims = [n_in] + list(trunk)
        self.trunk = nn.ModuleList([nn.Linear(a, b) for a, b in zip(dims[:-1], dims[1:])])
        self.wout = nn.Linear(dims[-1], n_w) if n_w else None
        self.cout = nn.Linear(dims[-1], n_c) if n_c else None
        self.s1 = nn.Linear(dims[-1] + 1, K) if K else None
        self.s2 = nn.Linear(K, NK) if K else None
        self.q, self.in_int, self.d0_int, self.act_int = None, None, None, {}

    def layers(self):
        out = [(f"trunk{j}", L) for j, L in enumerate(self.trunk)]
        for nm, L in (("widths", self.wout), ("corrections", self.cout), ("start1", self.s1), ("start2", self.s2)):
            if L is not None:
                out.append((nm, L))
        return out

    def mults(self, binary_inputs):
        dense = sum(L.in_features * L.out_features for _, L in self.layers())
        return {"dense": int(dense), "dsp": int(dense - binary_inputs * self.trunk[0].out_features)}

    # fixed point --------------------------------------------------------------------------------------------
    def set_quant(self, q, in_int, d0_int, Xcal, Dcal):
        self.q, self.in_int, self.d0_int, self.act_int = q, np.asarray(in_int), np.asarray(d0_int), {}
        with torch.no_grad():
            self._fq(torch.as_tensor(Xcal), torch.as_tensor(Dcal), calibrate=True)

    def _wfrac(self, L):
        m = L.weight.detach().abs().amax(dim=0).double().cpu().numpy()
        return self.q - (np.ceil(np.log2(np.maximum(m, 2.0 ** -20))).astype(int) + 1)

    def _qlin(self, L, h, fin):
        fw = self._wfrac(L)
        W = fq(L.weight, torch.as_tensor(fw[None, :]), -2 ** (self.q - 1), 2 ** (self.q - 1) - 1)
        acc = int(np.max(fin + fw))
        b = fq(L.bias, acc, -2.0 ** 60, 2.0 ** 60)
        return h @ W.T.to(h.dtype) + b.to(h.dtype)

    def _act(self, name, z, calibrate):
        r = torch.relu(z)
        if calibrate:
            v = r.flatten()
            v = v[torch.randperm(v.numel())[:400_000]]
            self.act_int[name] = int(math.ceil(math.log2(max(float(torch.quantile(v.float(), 0.999)), 2.0 ** -12))))
        fa = self.q - self.act_int[name]
        return fq(r, fa, 0, 2 ** self.q - 1), np.full(z.shape[1], fa)

    def _fq(self, x, d0, calibrate=False):
        b = self.q
        fin = b - self.in_int
        h = fq(x, torch.as_tensor(fin, dtype=x.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
        for j, L in enumerate(self.trunk):
            h, fin = self._act(f"trunk{j}", self._qlin(L, h, fin), calibrate)
        w = self._qlin(self.wout, h, fin) if self.wout is not None else None
        c = self._qlin(self.cout, h, fin) if self.cout is not None else None
        s = None
        if self.s1 is not None:
            fd = b - self.d0_int
            dq = fq(d0, torch.as_tensor(fd, dtype=d0.dtype), -2 ** (b - 1), 2 ** (b - 1) - 1)
            hs, fs = self._act("start1", self._qlin(self.s1, torch.cat([h, dq], 1), np.concatenate([fin, fd])), calibrate)
            s = self._qlin(self.s2, hs, fs)
        return w, c, s

    def forward(self, x, d0):
        if self.q is not None:
            return self._fq(x, d0)
        h = x
        for L in self.trunk:
            h = torch.relu(L(h))
        w = self.wout(h) if self.wout is not None else None
        c = self.cout(h) if self.cout is not None else None
        s = self.s2(torch.relu(self.s1(torch.cat([h, d0], 1)))) if self.s1 is not None else None
        return w, c, s

    def export(self):
        out = {"q": self.q, "in_int": None if self.in_int is None else self.in_int.tolist(),
               "d0_int": None if self.d0_int is None else self.d0_int.tolist(), "act_int": self.act_int, "layers": {}}
        for name, L in self.layers():
            W = L.weight.detach().double().numpy()
            e = {"W": W.tolist(), "b": L.bias.detach().double().numpy().tolist()}
            if self.q is not None:
                fw = self._wfrac(L)
                acc = None
                e.update(w_frac=fw.tolist(), W_int=np.clip(np.round(W * 2.0 ** fw[None, :]), -2 ** (self.q - 1),
                                                           2 ** (self.q - 1) - 1).astype(int).tolist())
            out["layers"][name] = e
        return out


def flat_weights(absd0_true, m):
    """Per-track weights making |true d0| flat over 0-1 mm (10 bins of 100 um) + one open bin >= 1 mm, on the tracks m;
    mean 1 over m; tracks outside m get 1 (unused)."""
    b = np.minimum((np.nan_to_num(absd0_true, nan=0.0) / 0.01).astype(int), 10)
    cnt = np.bincount(b[m], minlength=11).astype(float)
    w = np.ones(len(b))
    w[m] = (m.sum() / (11 * np.maximum(cnt, 1)))[b[m]]
    w[m] /= w[m].mean()
    return w


def prepare(a, wp, cp):
    z = np.load(os.path.join(C.OUT, C.FEAT))
    Z = {k: z[k] for k in z.files}
    names = list(Z["names"])
    if getattr(a, "drop", ""):                            # ablation: inputs left out
        keepc = [j for j, n_ in enumerate(names) if not n_.endswith(a.drop)]
        Z["X"], names = Z["X"][:, keepc], [names[j] for j in keepc]
    C.refuse_truth_inputs(names + ["abs_d0"])
    role = Z["role"]
    tr = role == 0
    enc = EN.fit(Z["X"], names, tr)
    X = EN.apply(Z["X"], enc)
    del Z["X"]                                            # memory: the raw inputs are not needed after encoding
    denc = EN.fit(Z["absd0"][:, None], ["abs_d0"], tr)
    Dd = EN.apply(Z["absd0"][:, None], denc)
    matched = Z["matched"]
    # widths
    lam = a.distill
    kw = [PARAMS.index(p) for p in wp]
    R = Z["R"][:, kw]
    cap = np.nanpercentile(np.abs(R[tr]), WINSOR, axis=0)
    Rw = np.clip(R, -cap, cap)
    base = np.log(np.nanstd(np.where(tr[:, None], Rw, np.nan), axis=0))
    R2 = np.where(matched[:, None], Rw, 0.0) ** 2
    if lam > 0 and len(wp):
        for j, p in enumerate(wp):
            F = np.load(os.path.join(C.OUT, "trees", TREES["width"].format(p=p), "pred.npz"))["F"]
            sT2 = np.minimum(np.exp(2.0 * F), cap[j] ** 2)
            R2[:, j] = np.where(matched, (1 - lam) * R2[:, j] + lam * sT2, 0.0)
    # _OTBRGBL (PLAN_OTBRGBL section 3): with both a d0 width and a d0 output, the d0 width describes the spread
    # around the network's own corrected d0 (fit + output): its residual is formed in the loss from the output
    d0c = bool(int(Z.get("d0w_corr", np.array([0]))[0])) and ("d0" in wp) and ("d0" in cp)
    Rd0 = np.zeros(len(matched), np.float32)
    sT2d0 = np.zeros(len(matched), np.float32)
    capd0 = 0.0
    if d0c:
        j = wp.index("d0")
        capd0 = float(np.nanpercentile(np.abs(Z["R"][tr, 0]), WINSOR))
        Rd0 = np.where(matched, np.nan_to_num(Z["R"][:, 0]), 0.0).astype(np.float32)   # fit - truth (unclipped)
        if lam > 0:
            twn = TREES["widthc"].replace("_n100_", "_n100_s500_") if getattr(a, "corr_scaled", False) else TREES["widthc"]
            tw = os.path.join(C.OUT, "trees", twn)
            F = np.load(os.path.join(tw, "pred.npz"))["F"]
            capd0 = float(json.load(open(os.path.join(tw, "record.json")))["cap"])
            sT2d0 = np.where(matched, lam * np.minimum(np.exp(2.0 * F), capd0 ** 2), 0.0).astype(np.float32)
        R2[:, j] = 0.0                                        # formed in the loss
    # start
    rp = Z["r_prod"]
    has = np.isfinite(rp)
    lab = (np.nan_to_num(rp, nan=-1.0)[:, None] > Z["thresholds"][None, :]).astype(np.float64)
    if lam > 0:
        ST = np.load(os.path.join(C.OUT, "trees", TREES["start"], "pred.npz"))["S"].astype(np.float64)
        lab = (1 - lam) * lab + lam * ST
    lab = np.where(has[:, None], lab, 0.0)
    p0 = float(np.mean(rp[tr & has] > Z["thresholds"][0]))
    # corrections
    kc = [PARAMS.index(p) for p in cp]
    t = -Z["R"][:, kc]
    s = Z["sig"][:, kc].copy()
    if getattr(a, "corr_scaled", False) and "chain" in Z:    # deviation 7(a): prompt-chain d0 unit 500 um
        Z["sig"] = Z["sig"].copy()
        Z["sig"][:, 0] = np.where(Z["chain"] == 0, 500.0, Z["sig"][:, 0])
        s = Z["sig"][:, kc].copy()
    okc = np.isfinite(t) & (s > 0)
    tn = np.clip(np.where(okc, t / np.where(okc, s, 1), 0.0), -20, 20)
    sg = np.where(okc, s, 1.0)
    mreg = okc.all(1) if len(cp) else np.zeros(len(t), bool)
    sgall = Z["sig"][:, kc] if len(cp) else np.ones((len(t), 0))     # the spread table for every track (hardware table)
    wc = np.ones(len(t))
    if a.flat:                                   # diagnostic: truth as a loss weight only (PLAN.md section 10)
        wc = flat_weights(np.abs(Z["truth"][:, 0]), mreg & tr)
    return {"Z": Z, "X": X.astype(np.float32), "D": Dd.astype(np.float32), "enc": enc, "denc": denc, "names": names,
            "R2": R2.astype(np.float32), "m": matched, "base": base, "cap": cap, "lab": lab.astype(np.float32), "has": has,
            "p0": p0, "tn": tn.astype(np.float32), "sg": sg.astype(np.float32), "mreg": mreg, "wc": wc.astype(np.float32), "sgall": sgall.astype(np.float32), "d0first": len(cp) > 0 and cp[0] == "d0",
            "d0c": d0c, "Rd0": Rd0, "sT2d0": sT2d0, "capd0": capd0, "lam": lam,
            "dwj": (wp.index("d0") if d0c else -1), "dck": (cp.index("d0") if d0c else -1),
            "tr": np.flatnonzero(tr), "va": np.flatnonzero(role == 1), "te": np.flatnonzero(role >= 2)}


class Batch:
    def __init__(self, d, idx):
        self.n = len(idx)
        self.x, self.d0 = torch.as_tensor(d["X"][idx]), torch.as_tensor(d["D"][idx])
        self.R2, self.m = torch.as_tensor(d["R2"][idx]), torch.as_tensor(d["m"][idx])
        self.lab, self.has = torch.as_tensor(d["lab"][idx]), torch.as_tensor(d["has"][idx])
        self.tn, self.sg, self.mreg = torch.as_tensor(d["tn"][idx]), torch.as_tensor(d["sg"][idx]), torch.as_tensor(d["mreg"][idx])
        self.wc = torch.as_tensor(d["wc"][idx])
        self.sgall = torch.as_tensor(d["sgall"][idx])
        self.Rd0, self.sT2d0 = torch.as_tensor(d["Rd0"][idx]), torch.as_tensor(d["sT2d0"][idx])
        self.d0c, self.capd0, self.lam, self.dwj, self.dck = d["d0c"], d["capd0"], d["lam"], d["dwj"], d["dck"]
        self.d0first = bool(d["d0first"])

    def sub(self, i):
        b = copy.copy(self)
        b.n = len(i)
        for k in ("x", "d0", "R2", "m", "lab", "has", "tn", "sg", "mreg", "wc", "Rd0", "sT2d0", "sgall"):
            setattr(b, k, getattr(self, k)[i])
        return b


def huber(x):
    ax = torch.abs(x)
    return torch.where(ax <= 1.0, 0.5 * x * x, ax - 0.5)


def losses(model, b, base, wp, const=False):
    """(n, n_w + 2) per-track weighted losses: widths, start, corrections."""
    if const:
        w = torch.zeros(b.n, len(wp), dtype=b.x.dtype) if len(wp) else None
        c = torch.zeros(b.n, b.tn.shape[1], dtype=b.x.dtype) if b.tn.shape[1] else None
        s = None
    else:
        w, c, s = model(b.x, b.d0)
        if CORR_SCALED and c is not None:
            c = c * b.sgall.to(c.dtype)
    out = torch.zeros(b.n, len(wp) + 2, dtype=b.x.dtype)
    for j, p in enumerate(wp):
        F = w[:, j] + base[j]
        R2j = b.R2[:, j]
        if b.d0c and j == b.dwj:                          # the d0 width around fit + d0 output (output not trained here)
            cj = torch.zeros_like(F) if c is None else c[:, b.dck].detach()
            rr = torch.clamp(b.Rd0 + cj, -b.capd0, b.capd0)
            R2j = (1 - b.lam) * rr * rr + b.sT2d0
        l = F + 0.5 * R2j * torch.exp(-2 * F)
        out[:, j] = HEAD_W[p] * torch.where(b.m, l, torch.zeros_like(l))
    if s is not None or const:
        if const:
            L = model.const_start.to(b.x.dtype).expand(b.n, NK)
        else:
            L = knot_logits(s)
        ls = nn.functional.binary_cross_entropy_with_logits(L, b.lab.to(L.dtype), reduction="none").sum(1)
        out[:, len(wp)] = START_W * torch.where(b.has, ls, torch.zeros_like(ls))
    if c is not None:
        hz = huber((c - b.tn * b.sg) / b.sg)
        hz = torch.cat([hz[:, :1] * b.wc[:, None], hz[:, 1:]], 1) if b.d0first else hz   # flat weights: d0 term only
        lr = hz.mean(1)
        out[:, len(wp) + 1] = CORR_W * torch.where(b.mreg, lr, torch.zeros_like(lr))
    return out


def evaluate(model, b, base, wp, const=False, bs=20000):
    model.eval()
    tot = torch.zeros(len(wp) + 2, dtype=torch.float64)
    with torch.no_grad():
        for i in range(0, b.n, bs):
            tot += losses(model, b.sub(torch.arange(i, min(i + bs, b.n))), base, wp, const).double().sum(0)
    v = (tot / b.n).numpy()
    return float(v.sum()), v.tolist()


def fit(model, btr, bva, base, wp, epochs, lr, seed, bs=1024):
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
            loss = losses(model, btr.sub(perm[k * bs:(k + 1) * bs]), base, wp).sum(1).mean()
            loss.backward()
            opt.step()
            step += 1
        v, per = evaluate(model, bva, base, wp)
        hist.append(v)
        if np.isfinite(v) and v < best[0]:
            best = (v, copy.deepcopy(model.state_dict()), ep, per)
        if ep % 10 == 0 or ep == epochs - 1:
            C.log(f"epoch {ep:3d} val {v:.5f} best {best[0]:.5f} @ {best[2]}")
    if best[1] is not None:
        model.load_state_dict(best[1])
    return {"val": best[0], "val_per_head": best[3], "best_epoch": best[2], "history": hist, "failed": not np.isfinite(best[0])}


def predict(model, d, idx, base, bs=20000):
    model = model.double()
    W, Cc, S = [], [], []
    with torch.no_grad():
        for i in range(0, len(idx), bs):
            j = idx[i:i + bs]
            w, c, s = model(torch.as_tensor(d["X"][j], dtype=torch.float64), torch.as_tensor(d["D"][j], dtype=torch.float64))
            if w is not None:
                W.append(w.numpy() + base[None, :])
            if c is not None:
                Cc.append(c.numpy() * (d["sgall"][j] if CORR_SCALED else 1.0))
            if s is not None:
                S.append(torch.sigmoid(knot_logits(s)).numpy())
    model.float()
    out = {}
    if W:
        out["F"] = np.concatenate(W)
    if Cc:
        out["CORR"] = np.concatenate(Cc)
    if S:
        out["S"] = np.concatenate(S)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--target", default="low")
    ap.add_argument("--size", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--distill", type=float, default=0.5)
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--qat-epochs", type=int, default=25)
    ap.add_argument("--bits", default="8,6")
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--flat", action="store_true", help="diagnostic: correction loss weighted flat in |true d0| (0-1 mm)")
    ap.add_argument("--slim", action="store_true", help="store predictions as float16, all stages on TTbar test only")
    ap.add_argument("--slim8", action="store_true", help="store only the 8-bit stage's predictions (float16; disk)")
    ap.add_argument("--w-z0", type=float, default=None, help="z0 width loss weight (ruled recipe: 1)")
    ap.add_argument("--drop", default="", help="drop the inputs whose names end with this suffix (ablation), e.g. _score")
    ap.add_argument("--corr-scaled", action="store_true", help="correction output x the spread table (deviation 7)")
    a = ap.parse_args()
    wp, cp, start = TARGETS[a.target]
    trunk, K = SIZES[a.size]
    global CORR_SCALED
    CORR_SCALED = bool(a.corr_scaled)
    if a.w_z0 is not None:
        HEAD_W["z0"] = a.w_z0
    name = a.tag or (f"net_{a.target}_s{a.size}_dist{a.distill:g}{'_flat' if a.flat else ''}"
                     f"{'_wz0' + format(a.w_z0, 'g') if a.w_z0 is not None else ''}"
                     f"{'_no' + a.drop.strip('_') if a.drop else ''}{'_cs' if a.corr_scaled else ''}_{C.TAG}_seed{a.seed}")
    if a.dry:
        name += "_dry"
        a.epochs, a.qat_epochs = 2, 2
    out = os.path.join(C.OUT, "models", name)
    if os.path.exists(os.path.join(out, "record.json")):
        C.log(name, "done already")
        return
    os.makedirs(out, exist_ok=True)
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    t0 = time.time()
    d = prepare(a, wp, cp)
    tr = d["tr"] if not a.dry else np.random.default_rng(0).choice(d["tr"], 20000, replace=False)
    btr, bva = Batch(d, tr), Batch(d, d["va"])
    base = torch.as_tensor(d["base"], dtype=torch.float32)
    model = TQNet(d["X"].shape[1], trunk, len(wp), len(cp), K if start else 0)
    with torch.no_grad():
        if model.wout is not None:
            model.wout.weight.mul_(0.1)
            model.wout.bias.zero_()
        if model.cout is not None:
            model.cout.weight.mul_(0.1)
            model.cout.bias.zero_()
        if model.s2 is not None:
            model.s2.weight.mul_(0.1)
            model.s2.bias.zero_()
            model.s2.bias[0] = math.log(d["p0"] / (1 - d["p0"]))
            model.s2.bias[1:] = 0.3
    # the constant prediction's objective (for the outlier rule): widths at base, corrections 0, start at the training
    # rates per threshold
    rates = np.clip([np.mean(d["lab"][d["tr"]][d["has"][d["tr"]], k]) for k in range(NK)], 1e-6, 1 - 1e-6)
    model.const_start = torch.as_tensor(np.log(rates / (1 - rates)))[None, :]
    const_val, const_per = evaluate(model, bva, base, wp, const=True)
    nbin = int(np.sum(d["enc"]["binary"]))
    rec = {"name": name, "tracks": "OT", "args": vars(a), "head_weights": dict(HEAD_W), "widths": list(wp), "corrections": list(cp), "start": bool(start),
           "trunk": list(trunk), "start_hidden": K, "n_in": int(d["X"].shape[1]), "inputs": d["names"], "late_start": ["abs_d0"],
           "n_binary_inputs": nbin, "mults": model.mults(nbin), "base": d["base"].tolist(), "cap": d["cap"].tolist(),
           "const_val": const_val, "const_val_per_head": const_per, "n_train": int(len(tr)), "n_val": int(len(d["va"])),
           "stages": {}}
    C.log(name, "trunk", trunk, "K", K, "mults", rec["mults"], "train", len(tr), "const val", round(const_val, 5))
    r = fit(model, btr, bva, base, wp, a.epochs, 3e-3, a.seed)
    float_state = copy.deepcopy(model.state_dict())
    stages, preds = {"float": r}, {}
    preds["float"] = predict(model, d, np.concatenate([d["va"], d["te"]]), d["base"])
    torch.save(float_state, os.path.join(out, "state_float.pt"))
    cal = np.random.default_rng(a.seed).choice(d["tr"], min(50000, len(d["tr"])), replace=False)
    for bits in [int(x) for x in a.bits.split(",") if x]:
        model.load_state_dict(float_state)
        model.set_quant(bits, d["enc"]["I"], d["denc"]["I"], d["X"][cal], d["D"][cal])
        rq = fit(model, btr, bva, base, wp, a.qat_epochs, 1e-3, a.seed + 1000 * bits)
        rq["act_int"] = dict(model.act_int)
        stages[f"qat{bits}"] = rq
        preds[f"qat{bits}"] = predict(model, d, np.concatenate([d["va"], d["te"]]), d["base"])
        json.dump(model.export(), open(os.path.join(out, f"export_qat{bits}.json"), "w"))
        torch.save(model.state_dict(), os.path.join(out, f"state_qat{bits}.pt"))
        model.q = None
        C.log(name, f"{bits} bits: qat val {rq['val']:.5f}")
    rec["stages"] = stages
    rec["wall_s"] = round(time.time() - t0, 1)
    json.dump({"enc": {k: (v if not isinstance(v, dict) else {str(i): j for i, j in v.items()}) for k, v in d["enc"].items()},
               "denc": {k: (v if not isinstance(v, dict) else {}) for k, v in d["denc"].items()}},
              open(os.path.join(out, "encoders.json"), "w"))
    idx_all = np.concatenate([d["va"], d["te"]])
    if a.slim8:    # disk: the 8-bit stage only, float16
        k8 = {f"qat8_{k}": v.astype(np.float16) for k, v in preds.get("qat8", {}).items()}
        np.savez_compressed(os.path.join(out, "preds.npz"), idx=idx_all, slim=np.array([2]), **k8)
    elif a.slim:     # disk (PLAN.md section 10): float16; TTbar test tracks at every stage, the rest at 8 bits only
        keep_t = np.isin(idx_all, np.flatnonzero(d["Z"]["role"] == 2))
        sl = {}
        for st, p in preds.items():
            for k, v in p.items():
                sel = np.ones(len(idx_all), bool) if st == "qat8" else keep_t
                sl[f"{st}_{k}"] = v[sel].astype(np.float16)
                sl[f"{st}_{k}_idx"] = idx_all[sel]
        np.savez_compressed(os.path.join(out, "preds.npz"), idx=idx_all, slim=np.array([1]), **sl)
    else:
        np.savez_compressed(os.path.join(out, "preds.npz"), idx=idx_all,
                            **{f"{st}_{k}": v.astype(np.float32) for st, p in preds.items() for k, v in p.items()})
    json.dump(rec, open(os.path.join(out, "record.json.tmp"), "w"), indent=1)
    os.replace(os.path.join(out, "record.json.tmp"), os.path.join(out, "record.json"))
    C.log(name, "done", f"{rec['wall_s']} s", "float val", round(r["val"], 5))


if __name__ == "__main__":
    main()
