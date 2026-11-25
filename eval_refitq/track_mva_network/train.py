"""Train one shared network (one configuration, one seed): float training, then post-training and quantization-aware
fixed point at 8 and 6 bits; test predictions and validation scores of every stage.

  python train.py --scen AAAA --size 3000 --seed 1 [--form sets|winput] [--variant alpha_beta] [--d0 none|late]
                  [--heads all|six|clean,d0,...|start] [--epochs 80] [--qat-epochs 25] [--tag NAME] [--dry]
                  [--aug-reflect] [--aug-noise F] [--teacher FILE --distill L [--distill-clean]]

Augmentation (training batches only, float and QAT passes; validation and test untouched):
  --aug-reflect  eta reflection z -> -z with probability 1/2 per track: the inputs measured odd by symcheck.py
                 (OUT/symcheck_<scen>.json) are negated in raw space, then encoded with the unchanged encoders. Every
                 target is even (clean label, |residual| via r^2, window, start radius), so the targets are kept.
                 (phi rotations: no input carries phi, so a rotation is the identity on the inputs: nothing to do.)
  --aug-noise F  each continuous encoded input + U(-F, F) x its training standard deviation (valid values only: not the
                 binary inputs, not the integer counts, not a zeroed sentinel), then the input's saturation.
Distillation:
  --teacher FILE a teacher file in OUT/cache (default <scen>_teacher.npz, the trees; nnteacher.py writes network
                 ensembles); --distill L mixes the width and start-radius targets as before; --distill-clean also
                 mixes the clean label: y -> (1 - L) y + L sigmoid(teacher clean margin).

Targets and losses (the trees', from the tree code):
  clean    logistic on J.targets' clean label (joint_heads.Problem.track_losses, "logistic")
  d0..phi  Gaussian negative log-likelihood of the residual (the window's winsorisation cap, matched tracks only):
           F + r^2 exp(-2F) / 2, F = log sigma_hat in the trees' units
  start    the cumulative form (standard_retrain_start): per track, the log-loss of "produced beyond R?" at each of its
           thresholds (the five fixed ones and its crossing radii), tracks with a particle; all tracks, no window. The
           trees thin prompt tracks to a quarter with weight 4: an unbiased subsample of the same sum, so all rows at
           weight 1 here.
  joint    per track: the six of its window + the start-radius log-loss summed over its thresholds; mean over tracks.
Events: the tree study's split (training = not test, not validation); early stopping and every choice on validation.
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
import qmodel as QM
import snet

torch.set_num_threads(int(os.environ.get("SHARED_NET_THREADS", "3")))

SIZES = {  # multiplications per track (two output sets): trunk (H1, H2), start-radius hidden width
    1500: ((12, 12), 8), 3000: ((26, 16), 12), 6000: ((48, 24), 16), 12000: ((96, 32), 24)}
SIX = snet.HEADS
WIDTH = ("d0", "z0", "tanl", "rinv", "phi")


def prepare(scen, variant, d0mode, distill=-1.0, teacher=None, distill_clean=False, reflect=False):
    C, J, SR, SRS, D = snet.tree_modules()
    T = snet.load_cache(scen, variant)
    y, R, _, W, P = SR.scenario_problem(T)
    names = list(T[f"names_{variant}"])
    snet.truth_screen(names)
    tr = ~T["_test"] & ~T["_val"]
    win = W["displaced"].astype(np.int64)                         # 0 prompt, 1 displaced (|refit d0| > 0.02 cm)
    enc = EN.fit(T[f"X_{variant}"], names, tr)
    X = EN.apply(T[f"X_{variant}"], enc)
    Xref = None
    if reflect:                     # z -> -z: negate the inputs measured odd (symcheck.py), re-encode
        sc = json.load(open(snet.OUT / f"symcheck_{scen}.json"))
        jr = sc["joint"]["reflected"]
        assert abs(jr["auc"] - 0.5) < 3 * jr["err"] + 0.005, f"z -> -z is not a symmetry of the data: {jr}"
        odd = set(sc["odd"])
        Xr = T[f"X_{variant}"].copy()
        for j, n in enumerate(names):
            if n in odd:
                ok = Xr[:, j] > -1e8
                Xr[ok, j] = -Xr[ok, j]
        Xref = EN.apply(Xr, enc)
        del Xr
    # per-input noise scale (encoded units) and the rows where each input holds a value (not a zeroed sentinel)
    # continuous = not binary and not an integer count (counts are exact in hardware: no noise on them)
    Xtr_raw = T[f"X_{variant}"][tr]
    Xtr = X[tr]
    sd = np.zeros(X.shape[1], np.float32)
    for j in range(X.shape[1]):
        ok = (Xtr[:, enc["valid"][j]] > 0.5) if j in enc["valid"] else np.ones(len(Xtr), bool)
        xr = Xtr_raw[ok, j]
        integer = bool(np.all(xr == np.round(xr)) and len(np.unique(xr)) <= 64)
        if not enc["binary"][j] and not integer and ok.any():
            sd[j] = Xtr[ok, j].std()
    del Xtr, Xtr_raw
    lim = (2.0 ** (np.asarray(enc["I"]) - 1)).astype(np.float32)
    Dd = None
    denc = None
    if d0mode == "late":            # |d0| and |d0| / sigma(d0), the start-radius MVA's present pair
        Draw = np.column_stack([T["x_absd0"], T["x_sig"]])
        denc = EN.fit(Draw, ["abs_d0", "abs_d0_over_sigma_d0"], tr)
        Dd = EN.apply(Draw, denc)
    elif d0mode == "latevar":       # |d0| and the d0 variance separately (sigma(d0) = sqrt(final_var_d0), checked)
        Draw = np.column_stack([T["x_absd0"], T[f"X_{variant}"][:, names.index("final_var_d0")].astype(np.float64)])
        denc = EN.fit(Draw, ["abs_d0", "final_var_d0"], tr)
        Dd = EN.apply(Draw, denc)
    # per track: its window's winsorised residuals, matched flag
    Rc = np.full(R.shape, np.nan)
    for wi, wn in enumerate(snet.WINDOWS):
        m = win == wi
        Rc[m] = P[wn].R[m]
    matched = np.isfinite(R[:, 0])
    Rc = np.where(matched[:, None], Rc, 0.0)
    base = np.stack([P[wn].base for wn in snet.WINDOWS])           # (2, 6): the windows' constant margins
    # start-radius rows
    has = np.isfinite(T["x_t"])
    Rthr = T["x_R"]
    rows = np.isfinite(Rthr) & has[:, None]
    lab = (np.nan_to_num(T["x_r_prod"], nan=-1.0)[:, None] > np.nan_to_num(Rthr, nan=np.inf)).astype(np.float32)
    kk, ff = QM.interp_index(np.log(np.where(np.isfinite(Rthr), Rthr, 1.0)))
    r1 = T["x_r1"]
    k1, f1 = QM.interp_index(np.log(np.where(np.isfinite(r1), r1, 1.0))[:, None])
    # knowledge distillation from the trees (teacher.py): lambda = the teacher's share of each target
    R2 = (Rc ** 2).astype(np.float32)
    if distill >= 0:
        Tch = np.load(snet.CACHE / (teacher or f"{scen}_teacher.npz"))
        # the teacher's sigma^2, winsorised like the truth (the window's residual cap): the trees' log sigma_hat is not
        # bounded and reaches sigma = 1 m for a few z0 tracks, which made the uncapped distillation unstable
        cap2 = np.stack([P[wn].cap for wn in snet.WINDOWS])[win] ** 2
        sT2 = np.minimum(np.exp(2.0 * Tch["F"][:, 1:].astype(np.float64)), cap2)
        R2 = ((1 - distill) * Rc ** 2 + distill * sT2).astype(np.float32)
        R2 = np.where(matched[:, None], R2, 0.0).astype(np.float32)
        ST = np.nan_to_num(Tch["S"].astype(np.float64), nan=0.0)
        lab = np.where(rows, (1 - distill) * lab + distill * ST, 0.0).astype(np.float32)
        if distill_clean:
            y = (1 - distill) * y + distill / (1 + np.exp(-Tch["F"][:, 0].astype(np.float64)))
    return {"T": T, "X": X, "Xref": Xref, "sd": sd, "lim": lim, "valid": enc["valid"], "D": Dd, "enc": enc, "denc": denc, "names": names, "y": y.astype(np.float32), "R2": R2,
            "R": Rc.astype(np.float32), "matched": matched, "win": win, "base": base, "P": P, "W": W,
            "rows": rows, "lab": lab, "kk": kk, "ff": ff, "k1": k1[:, 0], "f1": f1[:, 0], "has_r1": np.isfinite(r1),
            "tr": np.flatnonzero(tr), "va": np.flatnonzero(T["_val"]), "te": np.flatnonzero(T["_test"])}


class Batch:
    """Tensors of a set of tracks."""

    def __init__(self, d, idx, form):
        self.x = torch.as_tensor(d["X"][idx])
        self.xref = None if d.get("Xref") is None else torch.as_tensor(d["Xref"][idx])
        if form == "winput":
            self.x = torch.cat([self.x, torch.as_tensor(d["win"][idx], dtype=torch.float32)[:, None]], 1)
            if self.xref is not None:
                self.xref = torch.cat([self.xref, torch.as_tensor(d["win"][idx], dtype=torch.float32)[:, None]], 1)
        self.d0 = None if d["D"] is None else torch.as_tensor(d["D"][idx])
        self.y = torch.as_tensor(d["y"][idx])
        self.R = torch.as_tensor(d["R"][idx])
        self.R2 = torch.as_tensor(d["R2"][idx])
        self.m = torch.as_tensor(d["matched"][idx])
        self.w = torch.as_tensor(d["win"][idx])
        self.rows = torch.as_tensor(d["rows"][idx])
        self.lab = torch.as_tensor(d["lab"][idx])
        self.kk = torch.as_tensor(d["kk"][idx])
        self.ff = torch.as_tensor(d["ff"][idx])
        self.n = len(idx)

    def sub(self, i):
        b = copy.copy(self)
        for k in ("x", "xref", "d0", "y", "R", "R2", "m", "w", "rows", "lab", "kk", "ff"):
            v = getattr(self, k)
            setattr(b, k, None if v is None else v[i])
        b.n = len(i)
        return b


class Augment:
    """Training-batch augmentation (see the module docstring)."""

    def __init__(self, d, reflect, noise):
        self.reflect, self.noise = reflect, noise
        n = d["X"].shape[1]
        self.sd = torch.as_tensor(d["sd"])
        self.lim = torch.as_tensor(d["lim"])
        self.valid = d["valid"]                      # {input: its validity bit}
        self.n = n

    def __call__(self, b, g):
        x = b.x
        if self.reflect:
            flip = torch.rand(b.n, generator=g) < 0.5
            x = torch.where(flip[:, None], b.xref, x)
        if self.noise > 0:
            xn = x[:, :self.n]
            u = (torch.rand(xn.shape, generator=g) * 2 - 1) * self.noise * self.sd
            if self.valid:
                m = torch.ones_like(xn)
                for j, v in self.valid.items():
                    m[:, int(j)] = (xn[:, int(v)] > 0.5).float()
                u = u * m
            xn = torch.maximum(torch.minimum(xn + u, self.lim), -self.lim)
            x = torch.cat([xn, x[:, self.n:]], 1) if x.shape[1] > self.n else xn
        if x is b.x:
            return b
        b = copy.copy(b)
        b.x = x
        return b


def six_out(F, w, form, base):
    """(B, 6) margins of each track's own window (base: the window's constant, added as a fixed offset)."""
    if form == "sets":
        F = F.view(-1, 2, 6)
        F = torch.gather(F, 1, w.view(-1, 1, 1).expand(-1, 1, 6)).squeeze(1)
    return F + base[w]


HEAD_W = {}                       # loss weights per MVA (1: the plain sum of the seven log-likelihoods)
RECIPE = "r2"                     # r2: the recipe fixed on validation (09:28): skip from the variances, the weights below
RECIPE_W = "clean=16,d0=6,tanl=2,rinv=4,phi=4"


def losses(model, b, form, base, heads, start_w=1.0):
    """Per track: (B, 7) losses of the six and the start-radius (summed over its thresholds), NaN-free (0 where a head
    does not apply)."""
    Fq, A = model(b.x, b.d0)
    out = torch.zeros(b.n, 7, dtype=b.x.dtype)
    if Fq is not None:
        F = six_out(Fq, b.w, form, base)
        if "clean" in heads:
            out[:, 0] = HEAD_W.get("clean", 1.0) * nn.functional.binary_cross_entropy_with_logits(F[:, 0], b.y, reduction="none")
        for k, h in enumerate(WIDTH, start=1):
            if h in heads:
                Fk = F[:, k]
                l = Fk + 0.5 * b.R2[:, k - 1] * torch.exp(-2 * Fk)          # R2: r^2, or its mix with the teacher's sigma^2
                out[:, k] = HEAD_W.get(h, 1.0) * torch.where(b.m, l, torch.zeros_like(l))
    if A is not None:
        L = QM.knot_logits(A)
        z = QM.read_curve(L, b.kk, b.ff)
        l = nn.functional.binary_cross_entropy_with_logits(z, b.lab, reduction="none")
        out[:, 6] = HEAD_W.get("start", start_w) * torch.where(b.rows, l, torch.zeros_like(l)).sum(1)
    return out


def evaluate_losses(model, b, form, base, heads, bs=20000):
    model.eval()
    tot = torch.zeros(7, dtype=torch.float64)
    with torch.no_grad():
        for i in range(0, b.n, bs):
            sl = torch.arange(i, min(i + bs, b.n))
            tot += losses(model, b.sub(sl), form, base, heads).double().sum(0)
    v = (tot / b.n).numpy()
    return float(v.sum()), v.tolist()


def fit(model, btr, bva, form, base, heads, epochs, lr, seed, bs=1024, wd=0.0, log_every=10, aug=None):
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=wd)
    nb = math.ceil(btr.n / bs)
    total = epochs * nb
    warm = nb
    best = (math.inf, None, -1, None)
    hist = []
    step = 0
    for ep in range(epochs):
        model.train()
        perm = torch.randperm(btr.n, generator=g)
        for k in range(nb):
            cur = lr * min(1.0, (step + 1) / warm) * (0.01 + 0.99 * 0.5 * (1 + math.cos(math.pi * step / total)))
            for pg in opt.param_groups:
                pg["lr"] = cur
            b = btr.sub(perm[k * bs:(k + 1) * bs])
            if aug is not None:
                b = aug(b, g)
            opt.zero_grad()
            loss = losses(model, b, form, base, heads).sum(1).mean()
            loss.backward()
            opt.step()
            step += 1
        v, per = evaluate_losses(model, bva, form, base, heads)
        hist.append(v)
        if np.isfinite(v) and v < best[0]:
            best = (v, copy.deepcopy(model.state_dict()), ep, per)
        if ep % log_every == 0 or ep == epochs - 1:
            snet.log(f"epoch {ep:3d} val {v:.5f} best {best[0]:.5f} @ {best[2]}")
    if best[1] is not None:
        model.load_state_dict(best[1])
    return {"val": best[0], "val_per_head": best[3], "best_epoch": best[2], "history": hist,
            "failed": not np.isfinite(best[0])}


def predict(model, d, idx, form, base, bs=20000):
    """Float64 forward (exact for the fixed-point model): six margins of the own window, the curve at the thresholds,
    P(r > r1)."""
    model = model.double()
    F6, S, S1 = [], [], []
    with torch.no_grad():
        for i in range(0, len(idx), bs):
            j = idx[i:i + bs]
            x = torch.as_tensor(d["X"][j], dtype=torch.float64)
            w = torch.as_tensor(d["win"][j])
            if form == "winput":
                x = torch.cat([x, w.double()[:, None]], 1)
            d0 = None if d["D"] is None else torch.as_tensor(d["D"][j], dtype=torch.float64)
            Fq, A = model(x, d0)
            F6.append(six_out(Fq, w, form, torch.as_tensor(d["base"])).numpy() if Fq is not None else np.zeros((len(j), 6)))
            if A is not None:
                L = QM.knot_logits(A)
                z = QM.read_curve(L, torch.as_tensor(d["kk"][j]), torch.as_tensor(d["ff"][j], dtype=torch.float64))
                s = torch.sigmoid(z).numpy()
                S.append(np.where(np.isfinite(d["T"]["x_R"][j]), s, np.nan))
                z1 = QM.read_curve(L, torch.as_tensor(d["k1"][j])[:, None], torch.as_tensor(d["f1"][j], dtype=torch.float64)[:, None])
                S1.append(np.where(d["has_r1"][j], torch.sigmoid(z1[:, 0]).numpy(), 0.0))
    model.float()
    out = {"F6": np.concatenate(F6)}
    if S:
        out["S"], out["S1"] = np.concatenate(S), np.concatenate(S1)
    return out


def val_metrics(d, pv):
    """Validation information per MVA and window (the trees' own measure, on the validation tracks) and the start-radius
    validation loss (its trees' selection measure)."""
    import standard_retrain_start as SRS
    va = d["va"]
    out = {}
    for wi, wn in enumerate(snet.WINDOWS):
        m = d["win"][va] == wi
        out[wn] = d["P"][wn].info(pv["F6"][m].astype(np.float64), va[m]).tolist()
    if "S" in pv:
        l, c = SRS.track_loss("cumulative", d["T"], va, pv["S"].astype(np.float64))
        out["start_loss"] = float(np.nansum(l) / c[np.isfinite(l)].sum())
    return out


def aug_tag(a):
    t = ""
    if a.teacher:
        t += "_T" + a.teacher.replace(f"{a.scen}_", "").replace(".npz", "")
    if a.distill_clean:
        t += "C"
    if a.aug_reflect or a.aug_noise > 0:
        t += "_aug" + ("R" if a.aug_reflect else "") + (f"N{a.aug_noise:g}" if a.aug_noise > 0 else "")
    return t


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--size", type=int, default=3000)
    ap.add_argument("--trunk", default=None, help="H1,H2 (overrides --size)")
    ap.add_argument("--start-hidden", type=int, default=None)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--form", default="sets", choices=["sets", "winput"])
    ap.add_argument("--variant", default="alpha_beta")
    ap.add_argument("--d0", default="none", choices=["none", "late", "latevar"])
    ap.add_argument("--clean-hidden", type=int, default=0, help="a private hidden layer of this width for the clean output")
    ap.add_argument("--distill", type=float, default=-1.0, help="teacher share of the targets (0 truth only, 1 teacher only)")
    ap.add_argument("--start-detach", action="store_true", help="stop the start-radius loss's gradient at the shared layers")
    ap.add_argument("--teacher", default=None, help="teacher file in OUT/cache (default: <scen>_teacher.npz, the trees)")
    ap.add_argument("--distill-clean", action="store_true", help="also mix the clean label with the teacher's P(clean)")
    ap.add_argument("--aug-reflect", action="store_true", help="eta reflection (z -> -z) of training tracks, p = 1/2")
    ap.add_argument("--aug-noise", type=float, default=0.0, help="uniform input noise, +-F training standard deviations")
    ap.add_argument("--heads", default="all")
    ap.add_argument("--epochs", type=int, default=80)
    ap.add_argument("--qat-epochs", type=int, default=25)
    ap.add_argument("--lr", type=float, default=3e-3)
    ap.add_argument("--qat-lr", type=float, default=1e-3)
    ap.add_argument("--bits", default="8,6")
    ap.add_argument("--bs", type=int, default=1024)
    ap.add_argument("--wd", type=float, default=0.0)
    ap.add_argument("--exact-log", action="store_true", help="exact log2 encoders (a lookup table) instead of Mitchell's")
    ap.add_argument("--skip", default="var", choices=["", "var"], help="linear skip from the variances into the six outputs")
    ap.add_argument("--head-w", default=RECIPE_W, help="loss weights per MVA (recipe r2: clean 16, d0 6, tanL 2, 1/R 4, phi 4)")
    ap.add_argument("--tag", default="")
    ap.add_argument("--dry", action="store_true", help="2 epochs, 2 QAT epochs, 20k training tracks; name ends _dry")
    a = ap.parse_args()
    HEAD_W.update({k: float(v) for k, v in (x.split("=") for x in a.head_w.split(",") if x)})
    EN.EXACT_LOG = a.exact_log
    heads = set(SIX) | {"start"} if a.heads == "all" else (set(SIX) if a.heads == "six" else set(a.heads.split(",")))
    trunk, sh = SIZES.get(a.size, (None, None))
    if a.trunk:
        trunk = tuple(int(x) for x in a.trunk.split(","))
    sh = a.start_hidden or sh
    name = (a.tag or f"{a.scen}_{a.variant}_{a.form}_s{a.size}_d0{a.d0}_h{a.heads.replace(',', '+')}{'_det' if a.start_detach else ''}{f'_kd{a.distill:g}c' if a.distill >= 0 else ''}{f'_ch{a.clean_hidden}' if a.clean_hidden else ''}{aug_tag(a)}_{RECIPE}") + f"_seed{a.seed}"
    if a.dry:
        name += "_dry"
        a.epochs, a.qat_epochs = 2, 2
    out = snet.MODELS / name
    if (out / "record.json").exists():
        snet.log(name, "done already")
        return
    out.mkdir(parents=True, exist_ok=True)
    torch.manual_seed(a.seed)
    np.random.seed(a.seed)
    t0 = time.time()
    assert not (a.distill_clean and a.distill < 0), "--distill-clean needs --distill"
    d = prepare(a.scen, a.variant, a.d0, a.distill, a.teacher, a.distill_clean, a.aug_reflect)
    aug = Augment(d, a.aug_reflect, a.aug_noise) if (a.aug_reflect or a.aug_noise > 0) else None
    tr = d["tr"]
    if a.dry:
        tr = np.random.default_rng(0).choice(tr, 20000, replace=False)
    btr, bva = Batch(d, tr, a.form), Batch(d, d["va"], a.form)
    base = torch.as_tensor(d["base"], dtype=torch.float32)
    n_in = d["X"].shape[1] + (1 if a.form == "winput" else 0)
    six = set(SIX) & heads
    n_q = 0 if not six else (12 if a.form == "sets" else 6)
    skip_idx = [j for j, n in enumerate(d["names"]) if n.startswith(("final_var_", "sig_kf_"))] if a.skip == "var" else None
    model = QM.SharedNet(n_in, trunk, n_q, sh if "start" in heads else None, n_d0=2 if a.d0 != "none" else 0, skip_idx=skip_idx,
                         clean_hidden=a.clean_hidden)
    model.detach_start = a.start_detach
    with torch.no_grad():                                 # the start-radius curve starts near its constant
        if model.s2 is not None:
            model.s2.weight.mul_(0.1)
            model.s2.bias.zero_()
            model.s2.bias[0] = math.log(0.13 / 0.87)
            model.s2.bias[1:] = 0.3
        if model.qout is not None:
            model.qout.weight.mul_(0.1)
            model.qout.bias.zero_()
        if model.skip is not None:
            model.skip.weight.zero_()
        if model.c2 is not None:
            model.c2.weight.mul_(0.1)
            model.c2.bias.zero_()
    nbin = int(np.sum(d["enc"]["binary"])) + (1 if a.form == "winput" else 0)
    rec = {"name": name, "args": vars(a), "heads": sorted(heads), "trunk": list(trunk), "start_hidden": sh, "n_in": n_in,
           "inputs": d["names"] + (["window_displaced"] if a.form == "winput" else []),
           "n_binary_inputs": nbin, "mults": model.mults(nbin, n_used_q=(2 if a.form == "sets" else 1) * len(six)), "n_train": int(len(tr)), "n_val": int(len(d["va"])),
           "encoders": {k: v for k, v in d["enc"].items() if k != "valid"}, "stages": {}}
    snet.log(name, "inputs", n_in, "trunk", trunk, "start hidden", sh, "mults", rec["mults"], "train", len(tr))
    r = fit(model, btr, bva, a.form, base, heads, a.epochs, a.lr, a.seed, bs=a.bs, wd=a.wd, aug=aug)
    float_state = copy.deepcopy(model.state_dict())
    stages = {"float": r}
    preds = {"float": predict(model, d, d["te"], a.form, d["base"])}
    r["val_metrics"] = val_metrics(d, predict(model, d, d["va"], a.form, d["base"]))
    torch.save(float_state, out / "state_float.pt")
    rng = np.random.default_rng(a.seed)
    cal = rng.choice(d["tr"], 50000, replace=False)
    Xcal = d["X"][cal]
    if a.form == "winput":
        Xcal = np.column_stack([Xcal, d["win"][cal].astype(np.float32)])
    Dcal = None if d["D"] is None else d["D"][cal]
    in_int = list(d["enc"]["I"]) + ([2] if a.form == "winput" else [])
    d0_int = None if d["denc"] is None else d["denc"]["I"]
    for bits in [int(x) for x in a.bits.replace("\"", "").split(",") if x]:
        model.load_state_dict(float_state)
        model.set_quant(bits, in_int, d0_int, Xcal, Dcal)
        v, per = evaluate_losses(model, bva, a.form, base, heads)
        stages[f"ptq{bits}"] = {"val": v, "val_per_head": per, "act_int": dict(model.act_int),
                                "val_metrics": val_metrics(d, predict(model, d, d["va"], a.form, d["base"]))}
        preds[f"ptq{bits}"] = predict(model, d, d["te"], a.form, d["base"])
        rq = fit(model, btr, bva, a.form, base, heads, a.qat_epochs, a.qat_lr, a.seed + 1000 * bits, bs=a.bs, wd=a.wd, aug=aug)
        rq["act_int"] = dict(model.act_int)
        rq["val_metrics"] = val_metrics(d, predict(model, d, d["va"], a.form, d["base"]))
        stages[f"qat{bits}"] = rq
        preds[f"qat{bits}"] = predict(model, d, d["te"], a.form, d["base"])
        json.dump(model.export(), open(out / f"export_qat{bits}.json", "w"))
        torch.save(model.state_dict(), out / f"state_qat{bits}.pt")
        model.q = None
        snet.log(name, f"{bits} bits: ptq val {v:.5f}, qat val {rq['val']:.5f}")
    rec["stages"] = stages
    rec["wall_s"] = round(time.time() - t0, 1)
    np.savez_compressed(out / "preds.npz", te=d["te"], **{f"{st}_{k}": v.astype(np.float32) for st, p in preds.items()
                                                          for k, v in p.items()})
    json.dump(rec, open(out / "record.json.tmp", "w"), indent=1)
    os.replace(out / "record.json.tmp", out / "record.json")
    snet.log(name, "done", f"{rec['wall_s']} s", "float val", r["val"])


if __name__ == "__main__":
    main()
