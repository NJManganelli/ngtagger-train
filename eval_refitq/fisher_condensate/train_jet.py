"""Proof of concept (b): per-jet b tag on the study tier, like for like. One call = one jet input set, all four folds.

  python train_jet.py --cands IIII --trk fc_AAAA     (IIII candidates + fisherCondensate per-track outputs, AAAA clusters)
  python train_jet.py --cands AAAA --trk refit_AAAA  (refit-chain candidates + refit-variant per-track outputs)
  python train_jet.py --cands IIII                   (IIII candidates only)

Jets: L1puppiJetSC4 of the candidate scenario's own file (pT > 15 GeV, |eta| < 2.4), up to 16 constituents with the
tagger's "baseline" candidate features (build_jets.py). Optional per-track outputs of proof of concept (a), out of fold,
attached by (run, lumi, event, OT track row): d0 [mm], log sigma(d0), d0/sigma, z0 - PV [cm], log sigma(z0), P(heavy flavour),
P(beyond 0.1 cm), P(beyond 2.75 cm), P(hard interaction), P(genuine), has-track flag.
Network: Deep Sets (per-constituent MLP, masked sum and mean, jet pT/eta), 4 classes (b, c, light quark, gluon).
Folds: the same four file folds as (a); per test fold, N_SEEDS trials trained on the other three folds with a fixed 10 %
validation split; the best 3 by validation loss are averaged (the study's tagger policy). Discriminant p_b / (p_b + p_light).
Writes BIG/jetpreds/<cands>__<trk>.npz (out-of-fold scores) and .json.
"""
from __future__ import annotations

import argparse
import glob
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
from train_track import LAB, S_D0, S_Z0  # noqa: E402

N_SEEDS = 5
NTF = 11


def jets(cands):
    X, T, M, FO = [], [], [], []
    for sample, fnum in C.all_files():
        d = np.load(os.path.join(C.BIG, "jets", f"{cands}_{sample}_f{fnum:02d}.npz"))
        X.append(d["X"])
        T.append(d["trk"])
        M.append(d["meta"])
        FO.append(np.full(len(d["meta"]), C.fold_of(sample, fnum)))
    return np.concatenate(X), np.concatenate(T), np.concatenate(M), np.concatenate(FO)


def track_outputs(tag, fill_outside=False):
    """dict (run, lumi, event) -> {track row: feature vector} from the out-of-fold predictions of (a).
    fill_outside (fisherTracks, windowed networks): tracks without a prediction (outside the z0 window) carry their
    OT-only values (d0, its sigma from the OT covariance, z0 - z_vertex, sigma(z0)), probabilities 0, and a 12th input
    "network outputs present" = 0 (1 for tracks inside the window)."""
    variant, scen = tag.split("_")
    rowkey, otv = [], []
    from build_tracks import F_TRK
    i_cd0, i_cz0 = F_TRK.index("log_cov_d0"), F_TRK.index("log_cov_z0")
    for sample, fnum in C.all_files():
        d = np.load(C.track_file(sample, fnum))
        lab = d["lab"]
        k = d["keys"][lab[:, LAB["event_index"]].astype(int)]
        rowkey.append(np.column_stack([k, lab[:, LAB["track_index"]].astype(np.int64)]))
        if fill_outside:
            lsd0 = 0.5 * d["trk_X"][:, i_cd0].astype(np.float64)
            d0 = lab[:, LAB["ot_d0"]]
            otv.append(np.column_stack([np.clip(d0 * 10, -20, 20), lsd0, np.clip(d0 / np.exp(lsd0), -50, 50),
                                        np.clip(lab[:, LAB["ot_z0"]] - lab[:, LAB["pv_z"]], -30, 30),
                                        0.5 * d["trk_X"][:, i_cz0].astype(np.float64), np.zeros((len(lab), 5)),
                                        np.ones(len(lab)), np.zeros(len(lab))]))
    rowkey = np.concatenate(rowkey)
    ntf = NTF + 1 if fill_outside else NTF
    feats = np.concatenate(otv).astype(np.float32) if fill_outside else np.full((len(rowkey), ntf), np.nan, np.float32)
    for f in range(4):
        fs = sorted(glob.glob(os.path.join(C.BIG, "preds", f"{variant}_{scen}_f{f}_s*.npz")))
        fs = [x for x in fs if not x.endswith("_dev.npz")]
        if not fs:
            raise FileNotFoundError(f"no out-of-fold predictions for {tag} fold {f}")
        outs = []
        for x in fs:
            p = np.load(x)
            rows, lab = p["rows"], p["lab"]
            outs.append(p["out"])
        out = np.mean(outs, axis=0)       # several seeds: average (equal rows checked below)
        d0 = lab[:, LAB["ot_d0"]] + out[:, 0] * S_D0
        z0 = lab[:, LAB["ot_z0"]] + out[:, 1] * S_Z0
        lsd, lsz = np.clip(out[:, 2], -7, 5) + np.log(S_D0), np.clip(out[:, 3], -7, 5) + np.log(S_Z0)
        pr = 1 / (1 + np.exp(-out[:, 5:10]))
        cols = [np.clip(d0 * 10, -20, 20), lsd, np.clip(d0 / np.exp(lsd), -50, 50),
                np.clip(z0 - lab[:, LAB["pv_z"]], -30, 30), lsz, pr, np.ones(len(rows))]
        if fill_outside:
            cols.append(np.ones(len(rows)))
        feats[rows] = np.column_stack(cols)
    assert np.isfinite(feats).all(), "some tracks have no out-of-fold prediction"
    table = {}
    for (r, l, e, t), f in zip(rowkey.tolist(), feats):
        table.setdefault((r, l, e), {})[t] = f
    return table


def attach(T, M, table, ntf=NTF):
    out = np.zeros(T.shape + (ntf,), np.float32)
    for j in range(len(T)):
        ev = table.get((int(M[j, 0]), int(M[j, 1]), int(M[j, 2])))
        for c in range(T.shape[1]):
            t = T[j, c]
            if t >= 0 and ev is not None and t in ev:
                out[j, c] = ev[t]
    return out


class DeepSets(nn.Module):
    def __init__(self, f, d=64):
        super().__init__()
        self.phi = nn.Sequential(nn.Linear(f, d), nn.GELU(), nn.Linear(d, d), nn.GELU())
        self.rho = nn.Sequential(nn.Linear(2 * d + 2, 64), nn.GELU(), nn.Dropout(0.1), nn.Linear(64, 4))

    def forward(self, x, m, j):
        h = self.phi(x) * m[..., None]
        s = h.sum(1)
        mean = s / m.sum(1, keepdim=True).clamp(min=1)
        return self.rho(torch.cat([s / 16, mean, j], dim=-1))


def train_one(Xn, Mk, J, y, tr, va, seed, epochs=60, patience=8):
    torch.manual_seed(seed)
    rng = np.random.default_rng(seed)
    model = DeepSets(Xn.shape[2])
    opt = torch.optim.AdamW(model.parameters(), lr=2e-3, weight_decay=1e-3)
    tX, tM, tJ, ty = (torch.from_numpy(a) for a in (Xn, Mk, J, y))
    best, state, bad = np.inf, None, 0
    for ep in range(epochs):
        model.train()
        perm = torch.from_numpy(rng.permutation(tr))
        for i in range(0, len(perm), 256):
            b = perm[i:i + 256]
            L = F.cross_entropy(model(tX[b], tM[b], tJ[b]), ty[b])
            opt.zero_grad()
            L.backward()
            opt.step()
        model.eval()
        with torch.inference_mode():
            vb = torch.from_numpy(va)
            vl = float(F.cross_entropy(model(tX[vb], tM[vb], tJ[vb]), ty[vb]))
        if vl < best - 1e-4:
            best, bad, state = vl, 0, {k: v.clone() for k, v in model.state_dict().items()}
        else:
            bad += 1
            if bad >= patience:
                break
    model.load_state_dict(state)
    return model, best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cands", required=True, choices=["IIII"] + C.SCENARIOS)
    ap.add_argument("--trk", default="none")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--fill-outside", action="store_true",
                    help="fisherTracks: tracks outside the z0 window carry OT-only values and a flag")
    args = ap.parse_args()
    torch.set_num_threads(args.threads)
    t0 = time.time()
    X, T, M, FO = jets(args.cands)
    lab = M[:, 7].astype(int)
    keep = lab >= 0
    X, T, M, FO, lab = X[keep], T[keep], M[keep], FO[keep], lab[keep]
    mask = (X[:, :, 16] > 0).astype(np.float32)          # isfilled
    if args.trk != "none":
        X = np.concatenate([X, attach(T, M, track_outputs(args.trk, args.fill_outside),
                                      NTF + 1 if args.fill_outside else NTF)], axis=2)
    J = np.column_stack([np.log(M[:, 4]), M[:, 5]]).astype(np.float32)
    # global event index for the validation split and the bootstrap
    ev_ids = {k: i for i, k in enumerate(sorted(set(map(tuple, M[:, :3].astype(np.int64).tolist()))))}
    ev = np.array([ev_ids[tuple(k)] for k in M[:, :3].astype(np.int64).tolist()])
    scores = np.zeros((len(lab), 4), np.float32)
    info = {"folds": {}}
    for f in range(4):
        test = np.where(FO == f)[0]
        trv = np.where(FO != f)[0]
        uev = np.unique(ev[trv])
        vev = np.random.default_rng(777 + f).choice(uev, size=len(uev) // 10, replace=False)
        isv = np.isin(ev[trv], vev)
        tr, va = trv[~isv], trv[isv]
        mu = (X[tr] * mask[tr, :, None]).sum((0, 1)) / mask[tr].sum()
        sd = np.sqrt((((X[tr] - mu) ** 2) * mask[tr, :, None]).sum((0, 1)) / mask[tr].sum()) + 1e-6
        Xn = (((X - mu) / sd) * mask[..., None]).astype(np.float32)
        runs = []
        for s in range(N_SEEDS):
            model, vl = train_one(Xn, mask, J, lab.astype(np.int64), tr, va, seed=100 * f + s)
            model.eval()
            with torch.inference_mode():
                p = torch.softmax(model(torch.from_numpy(Xn[test]), torch.from_numpy(mask[test]),
                                        torch.from_numpy(J[test])), -1).numpy()
            runs.append((vl, p))
        runs.sort(key=lambda r: r[0])
        scores[test] = np.mean([r[1] for r in runs[:3]], axis=0)
        info["folds"][f] = {"val_losses": [float(r[0]) for r in runs], "n_train": int(len(tr)), "n_test": int(len(test))}
    os.makedirs(os.path.join(C.BIG, "jetpreds"), exist_ok=True)
    tag = f"{args.cands}__{args.trk}" + ("__otv" if C.TRACKS_SUBDIR == "tracks_otv" else "")
    np.savez(os.path.join(C.BIG, "jetpreds", tag + ".npz"), scores=scores, label=lab, ev=ev, meta=M)
    info.update({"cands": args.cands, "trk": args.trk, "n_jets": int(len(lab)), "seconds": time.time() - t0,
                 "trials_per_fold": N_SEEDS, "kept_per_fold": 3})
    json.dump(info, open(os.path.join(C.BIG, "jetpreds", tag + ".json"), "w"), indent=1)
    from sklearn.metrics import roc_auc_score, roc_curve
    sel = (lab == 0) | (lab == 2)
    disc = scores[sel, 0] / (scores[sel, 0] + scores[sel, 2] + 1e-9)
    fpr, tpr, _ = roc_curve(lab[sel] == 0, disc)
    print(tag, "jets", len(lab), "b vs light-quark AUC %.3f" % roc_auc_score(lab[sel] == 0, disc),
          "b eff at 10%% light: %.3f" % np.interp(0.1, fpr, tpr), "(%.0f s)" % (time.time() - t0))


if __name__ == "__main__":
    main()
