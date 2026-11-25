"""v2 cluster-angle CNN trainings: input sets x output heads, barrel or disc (ID1-4), then inference on ALL test rows.

Frame: CMSSW module-local (u, v, w) = (local x [25 um], local y [100 um], local z [normal]); cotAlpha = du/dw, cotBeta = dv/dw.
  --region barrel|disc      --layers 1 | 2,3,4 (barrel) / disks (disc): train + evaluate a SUBSYSTEM model only
  --inputs base      : image + layer/disk one-hot + is3D + sizes/charge/truncation (models_def "base"/"disc" + is3D)
           orient    : base + projections of global z_hat (= B direction, beam axis) and of r_hat (module centre) on u, v, w
           orientside: orient + side (sign of the hit z: the half-barrel / disc side), 1-bit position
           canon     : orient inputs, but the IMAGE is canonicalised: columns (v) flipped where the prompt-pointing cotBeta
                       is negative, target cotBeta negated there (and un-negated at read-out). v-reflection is an exact
                       symmetry of the charge image (no drift along v, no time information), so it is label-consistent.
           pos       : orientside + unit vector origin->hit in (u, v, w) (the prompt-pointing direction) + global r, z,
                       localX/Y
  --head   magsign : OLD factorised baseline: atan|f| (smooth-L1) + sign(f) (BCE), f_a = cotA + c_layer (Lorentz fold)
           gnll    : SIGNED single estimate, Gaussian NLL (mean + log sigma) per angle; point = mean
           huber   : SIGNED single estimate, smooth-L1 (beta = 0.01) per angle
           hubsig  : huber point estimate + a per-cluster sigma from a Gaussian NLL on the DETACHED huber estimate
           mdn     : 2-component Gaussian mixture (STUDY ONLY); point = heavier-component mode, also the mixture mean
  --target atan (default: atan(cot), radians, bounded) | cot (cot clipped to +-20)
  --qenc   feed per-pixel electrons (pxQ LUT of the 4-bit dual-slope ADC) instead of ADC/16 (information-identical)
No Lorentz offset is applied to the signed targets. Outputs: V2/models/<tag>/, V2/preds/<tag>.parquet.
"""
import argparse, os, time, json, numpy as np, pandas as pd, torch, torch.nn as nn, torch.nn.functional as F
from models_def import scalars as base_scalars
from v2_common import V2, C_LAYER, smad

p = argparse.ArgumentParser()
p.add_argument("--region", default="barrel", choices=["barrel", "disc"])
p.add_argument("--layers", default="")
p.add_argument("--inputs", default="base", choices=["base", "orient", "orientside", "canon", "pos"])
p.add_argument("--head", default="gnll", choices=["magsign", "gnll", "huber", "hubsig", "mdn"])
p.add_argument("--target", default="atan", choices=["atan", "cot"])
p.add_argument("--qenc", action="store_true")
p.add_argument("--epochs", type=int, default=8)
p.add_argument("--ntrain", type=int, default=10_000_000)
p.add_argument("--bs", type=int, default=1024)
p.add_argument("--lr", type=float, default=2e-3)
p.add_argument("--tag", default=None)
p.add_argument("--threads", type=int, default=4)
a = p.parse_args()
torch.set_num_threads(a.threads); torch.manual_seed(1); np.random.seed(1)
dev = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
tag = a.tag or f"{a.region}{a.layers.replace(',', '')}_{a.inputs}_{a.head}" + ("_cot" if a.target == "cot" else "") + ("_q" if a.qenc else "")
OUT = os.path.join(V2, "models", tag); os.makedirs(OUT, exist_ok=True)
A = os.path.join(V2, "arrays")
LCOL = "layer" if a.region == "barrel" else "disk"
LAYS = [int(x) for x in a.layers.split(",")] if a.layers else None
ORIENT = ["axXz", "axYz", "axZz", "axXr", "axYr", "axZr"]
POS = ["pu", "pv", "pw", "globalR", "globalZ", "localX", "localY"]
Q_LUT = torch.tensor([0.0] + [1750 + 1500 * k for k in range(8)] + [16000 + 6000 * k for k in range(8)]) / 58000.0


def feats(m):
    s = base_scalars(m, "base" if a.region == "barrel" else "disc")
    s["is3D"] = ((m.subdet == 1) & (m.layer == 1)).values.astype(np.float32)
    if a.inputs != "base":
        for c in ORIENT:
            s[c] = m[c].values
    if a.inputs in ("orientside", "pos"):
        s["sideZ"] = m.sideZ.values
    if a.inputs == "pos":
        for c in POS:
            s[c] = m[c].values
    return s.astype(np.float32)


def flipsign(m):
    """+1 / -1 per cluster: -1 = image v-flipped and cotBeta target negated (canon only)"""
    return np.where(m.cotB_geo.values < 0, -1.0, 1.0).astype(np.float32) if a.inputs == "canon" else np.ones(len(m), np.float32)


class Net(nn.Module):
    def __init__(self, ns, nout, WX=24, WY=16):
        super().__init__()
        def blk(i, o, s=1):
            return nn.Sequential(nn.Conv2d(i, o, 3, s, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU())
        self.conv = nn.Sequential(blk(4, 32), blk(32, 32), blk(32, 64, 2), blk(64, 64), blk(64, 64, 2))
        gx, gy = torch.meshgrid(torch.linspace(-1, 1, WX), torch.linspace(-1, 1, WY), indexing="ij")
        self.register_buffer("coords", torch.stack([gx, gy])[None])
        self.register_buffer("qlut", Q_LUT)
        nflat = 64 * ((WX + 3) // 4) * ((WY + 3) // 4)
        self.head = nn.Sequential(nn.Linear(nflat + ns, 256), nn.ReLU(), nn.Linear(256, 128), nn.ReLU(), nn.Linear(128, nout))

    def forward(self, x, s, flip):
        x = torch.where(flip[:, None, None] < 0, x.flip(2), x)        # canon: reflect v (columns)
        adc = self.qlut[x.long().clamp(max=16)] if a.qenc else x.float() / 16.0
        occ = (x > 0).float()
        z = torch.cat([adc[:, None], occ[:, None], self.coords.expand(x.shape[0], -1, -1, -1)], 1)
        return self.head(torch.cat([self.conv(z).flatten(1), s], 1))


NOUT = {"magsign": 6, "gnll": 6, "huber": 4, "hubsig": 6, "mdn": 14}[a.head]


def targets(m):
    fl = flipsign(m)
    cA = m.tpLocalCotAlpha.values; cB = m.tpLocalCotBeta.values * fl
    if a.head == "magsign":
        c = C_LAYER[m.layer.values] if a.region == "barrel" else 0.0
        fa = cA + c
        y = [np.arctan(np.abs(fa)), np.arctan(np.abs(cB)), fa > 0, cB > 0]
    else:
        tA, tB = (np.arctan(cA), np.arctan(cB)) if a.target == "atan" else (np.clip(cA, -20, 20), np.clip(cB, -20, 20))
        y = [tA, tB, np.zeros(len(m)), np.zeros(len(m))]
    return np.stack(y + [m.tx_hx.values, m.ty_hx.values * fl], 1).astype(np.float32)


def mdn_nll(o, y):
    lw = F.log_softmax(o[:, 0:2], 1); mu = o[:, 2:4]; ls = o[:, 4:6].clamp(-7, 2)
    return -torch.logsumexp(lw - 0.5 * ((y[:, None] - mu) / ls.exp()) ** 2 - ls, 1).mean()


def gnll(mu, ls, y):
    ls = ls.clamp(-7, 3)
    return (0.5 * ((y - mu) / ls.exp()) ** 2 + ls).mean()


def loss_fn(o, y, msk):
    if a.head == "magsign":
        la = F.smooth_l1_loss(F.softplus(o[:, 0]), y[:, 0], beta=0.01) + F.smooth_l1_loss(F.softplus(o[:, 1]), y[:, 1], beta=0.01)
        ls = F.binary_cross_entropy_with_logits(o[:, 2], y[:, 2]) + F.binary_cross_entropy_with_logits(o[:, 3], y[:, 3])
        main = 20 * la + 0.3 * ls
    elif a.head == "gnll":
        main = 0.2 * (gnll(o[:, 0], o[:, 2], y[:, 0]) + gnll(o[:, 1], o[:, 3], y[:, 1]))
    elif a.head == "hubsig":
        main = 20 * (F.smooth_l1_loss(o[:, 0], y[:, 0], beta=0.01) + F.smooth_l1_loss(o[:, 1], y[:, 1], beta=0.01)) \
            + 0.2 * (gnll(o[:, 0].detach(), o[:, 2], y[:, 0]) + gnll(o[:, 1].detach(), o[:, 3], y[:, 1]))
    elif a.head == "huber":
        sc = 0.01 if a.target == "atan" else 0.02
        main = 20 * (F.smooth_l1_loss(o[:, 0], y[:, 0], beta=sc) + F.smooth_l1_loss(o[:, 1], y[:, 1], beta=sc))
    else:
        main = 0.2 * (mdn_nll(o[:, 0:6], y[:, 0]) + mdn_nll(o[:, 6:12], y[:, 1]))
    px, py = o[:, -2], o[:, -1]
    lp = ((F.smooth_l1_loss(px, y[:, 4], beta=0.1, reduction="none") + F.smooth_l1_loss(py, y[:, 5], beta=0.1, reduction="none"))
          * msk).sum() / msk.sum().clamp(min=1)
    return main + 0.1 * lp


def tocot(v):
    return np.tan(np.clip(v, -1.5707, 1.5707)) if a.target == "atan" else v


def readout(o, m):
    """numpy outputs -> predicted columns in the TRUE module frame (canon flips undone)"""
    fl = flipsign(m); r = {}
    if a.head == "magsign":
        c = C_LAYER[m.layer.values] if a.region == "barrel" else 0.0
        magA, magB = np.logaddexp(0, o[:, 0]), np.logaddexp(0, o[:, 1])
        r["cotA"] = np.where(o[:, 2] > 0, 1, -1) * np.tan(magA) - c
        r["cotB"] = np.where(o[:, 3] > 0, 1, -1) * np.tan(magB) * fl
        r["pA"] = 1 / (1 + np.exp(-o[:, 2])); r["pB"] = 1 / (1 + np.exp(-o[:, 3]))
    elif a.head in ("gnll", "huber", "hubsig"):
        r["cotA"] = tocot(o[:, 0]); r["cotB"] = tocot(o[:, 1]) * fl
        if a.head in ("gnll", "hubsig"):
            s = np.exp(np.clip(o[:, 2:4], -7, 3))
            if a.target == "atan":
                r["sigA_deg"], r["sigB_deg"] = np.degrees(s[:, 0]), np.degrees(s[:, 1])
            else:  # propagate the cot sigma to degrees at the estimate
                r["sigA_deg"] = np.degrees(s[:, 0] / (1 + o[:, 0] ** 2)); r["sigB_deg"] = np.degrees(s[:, 1] / (1 + o[:, 1] ** 2))
    else:
        for k, ang, f in [(0, "A", 1.0), (6, "B", fl)]:
            w = np.exp(o[:, k:k + 2] - o[:, k:k + 2].max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
            mu = o[:, k + 2:k + 4]; sg = np.exp(np.clip(o[:, k + 4:k + 6], -7, 2))
            j = w.argmax(1); ii = np.arange(len(o))
            r[f"cot{ang}"] = tocot(mu[ii, j]) * f; r[f"cot{ang}_mean"] = tocot((w * mu).sum(1)) * f
            r[f"w{ang}"] = w[ii, j]; r[f"sig{ang}_deg"] = np.degrees(sg[ii, j])
            r[f"other{ang}"] = tocot(mu[ii, 1 - j]) * f
    r["tx"], r["ty"] = o[:, -2], o[:, -1] * fl
    return r


def sub(m, img=None):
    if LAYS is None:
        return m, img
    k = np.where(m[LCOL].isin(LAYS).values)[0]
    return m.iloc[k].reset_index(drop=True), (None if img is None else np.ascontiguousarray(img[k]))


mtr, itr = sub(pd.read_parquet(os.path.join(A, f"{a.region}_train_meta.parquet")), np.load(os.path.join(A, f"{a.region}_train_img.npy")))
mva, iva = sub(pd.read_parquet(os.path.join(A, f"{a.region}_val_meta.parquet")), np.load(os.path.join(A, f"{a.region}_val_img.npy")))
ntr = min(len(mtr), a.ntrain)
Str = feats(mtr.iloc[:ntr])
mu, sd = Str.mean(), Str.std().replace(0, 1).fillna(1)
json.dump({"mu": mu.to_dict(), "sd": sd.to_dict(), "cols": list(Str.columns), **vars(a)}, open(os.path.join(OUT, "norm.json"), "w"))
X_tr = torch.from_numpy(np.ascontiguousarray(itr[:ntr])); del itr
S_tr = torch.from_numpy(((Str - mu) / sd).values.astype(np.float32))
F_tr = torch.from_numpy(flipsign(mtr.iloc[:ntr]))
Y_tr = torch.from_numpy(targets(mtr.iloc[:ntr]))
M_tr = torch.from_numpy(((mtr.hxDist < 0.1) & (mtr.hxOk == 1)).values[:ntr].astype(np.float32))
Xv = torch.from_numpy(iva).to(dev); Sv = torch.from_numpy(((feats(mva) - mu) / sd).values.astype(np.float32)).to(dev)
Fv = torch.from_numpy(flipsign(mva)).to(dev)
Yv = torch.from_numpy(targets(mva)).to(dev); Mv = torch.from_numpy(((mva.hxDist < 0.1) & (mva.hxOk == 1)).values.astype(np.float32)).to(dev)
print(tag, "train", ntr, "scalars", list(Str.columns), flush=True)

net = Net(S_tr.shape[1], NOUT).to(dev)
opt = torch.optim.AdamW(net.parameters(), lr=a.lr, weight_decay=1e-4)
steps = a.epochs * (ntr // a.bs)
sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=a.lr, total_steps=steps, pct_start=0.1)
log, t0, CH = [], time.time(), 400_000


def infer(X, S, Fl):
    net.eval(); outs = []
    with torch.no_grad():
        for i in range(0, len(X), 8192):                     # MPS: keep batches <= 8192
            outs.append(net(torch.as_tensor(X[i:i + 8192]).to(dev), torch.as_tensor(S[i:i + 8192]).to(dev),
                            torch.as_tensor(Fl[i:i + 8192]).to(dev)).cpu().numpy())
    return np.concatenate(outs)


for ep in range(a.epochs):
    net.train(); perm = torch.randperm(ntr); tot, nb = 0.0, 0
    for c0 in range(0, ntr - a.bs + 1, CH):
        sel = perm[c0:c0 + CH]
        X, S, Fl, Y, M = X_tr[sel].to(dev), S_tr[sel].to(dev), F_tr[sel].to(dev), Y_tr[sel].to(dev), M_tr[sel].to(dev)
        for b0 in range(0, len(sel) - a.bs + 1, a.bs):
            b = slice(b0, b0 + a.bs)
            l = loss_fn(net(X[b], S[b], Fl[b]), Y[b], M[b])
            opt.zero_grad(); l.backward(); opt.step()
            if sched.last_epoch < steps - 1:
                sched.step()
            tot += l.item(); nb += 1
    ov = infer(Xv, Sv, Fv); r = readout(ov, mva)
    with torch.no_grad():
        vl = float(loss_fn(torch.from_numpy(ov).to(dev), Yv, Mv))
    dA = np.degrees(np.arctan(r["cotA"])) - np.degrees(np.arctan(mva.tpLocalCotAlpha.values))
    dB = np.degrees(np.arctan(r["cotB"])) - np.degrees(np.arctan(mva.tpLocalCotBeta.values))
    rec = dict(epoch=ep, train_loss=tot / max(nb, 1), val_loss=vl, val_smadA_deg=smad(dA), val_smadB_deg=smad(dB),
               val_signA=float(np.mean(np.sign(r["cotA"]) == np.sign(mva.tpLocalCotAlpha.values))),
               val_signB=float(np.mean(np.sign(r["cotB"]) == np.sign(mva.tpLocalCotBeta.values))),
               val_tail10A=float(np.mean(np.abs(dA) > 10)), val_tail10B=float(np.mean(np.abs(dB) > 10)), minutes=(time.time() - t0) / 60)
    log.append(rec); print(json.dumps(rec), flush=True)
    torch.save({k: v.cpu() for k, v in net.state_dict().items()}, os.path.join(OUT, "model.pt"))
json.dump(log, open(os.path.join(OUT, "trainlog.json"), "w"), indent=1)
del X_tr, S_tr, Y_tr

# ---- inference on ALL test rows (linked + unlinked) of the region / subsystem
mte = pd.read_parquet(os.path.join(A, f"{a.region}_test_meta.parquet"))
ite = np.load(os.path.join(A, f"{a.region}_test_img.npy"), mmap_mode="r")
if LAYS is not None:
    k = np.where(mte[LCOL].isin(LAYS).values)[0]; mte = mte.iloc[k].reset_index(drop=True); ite = ite[k]
Ste = ((feats(mte) - mu) / sd).values.astype(np.float32); Fte = flipsign(mte)
outs = [infer(np.ascontiguousarray(ite[i:i + 400_000]), Ste[i:i + 400_000], Fte[i:i + 400_000]) for i in range(0, len(mte), 400_000)]
r = readout(np.concatenate(outs), mte)
os.makedirs(os.path.join(V2, "preds"), exist_ok=True)
pd.DataFrame({"row": mte.row.values, **{k: np.asarray(v, np.float32) for k, v in r.items()}}).to_parquet(os.path.join(V2, "preds", f"{tag}.parquet"))
print("done", tag, (time.time() - t0) / 60, "min", flush=True)
