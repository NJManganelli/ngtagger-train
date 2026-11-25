"""Exact description of every per-track model and of the jet tagger: layers, widths, parameter counts (from the code AND
checked against the saved checkpoints), multiply-accumulate (MAC) counts with an explicit convention, token counts.

  python describe_models.py   -> out/model_description.json (and a printout)

MAC convention (per track, inference):
- a Linear layer in -> out costs in * out MAC each time it is applied (bias additions not counted);
- per-cluster layers are applied once per cluster token; the token count is given both as the mean over the study's
  tracks (AAAA unless stated) and as the fixed maximum the hardware would have to provision;
- self-attention (one transformer layer, d wide, K tokens): Q, K, V projections 3 d^2 and output projection d^2 per token,
  scores K d and weighted sum K d per token; feed-forward 2 d f per token (f = hidden width);
- attention pooling with one query over K + 1 keys (the "none" key): Q projection d^2 once, K and V projections
  2 d^2 per key, scores and weighted sum 2 (K + 1) d, output projection d^2;
- gated pooling (softmax over K + 1 gate logits): K * (pooled width) MAC for the weighted sums;
- not counted as MAC, listed separately: nonlinear functions (GELU, ReLU, exp in softmax, tanh, LayerNorm's mean,
  variance, square root and division), embedding look-ups.
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np
import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402
import train_jet as TJ  # noqa: E402
import train_small as SM  # noqa: E402
import train_track as T  # noqa: E402

F_TRK, F_REF, F_TOK = 41, 27, 28


def token_counts():
    """Mean window clusters per track (all OT tracks of the 1,150 events) per detector scenario, for the full-size caps
    (10 at IL1, 6 elsewhere: at most 52) and the reduced-size caps (6/3/2/2/4/4/3/3: at most 27)."""
    out = {}
    ir = None
    from build_tracks import F_TOK as NAMES
    ir = NAMES.index("rank")
    for scen in C.SCENARIOS:
        act = C.active_surfaces(scen)
        n_trk, n_full, n_27 = 0, 0, 0
        for sample, fnum in C.all_files():
            d = np.load(os.path.join(C.BIG, "tracks", f"{sample}_f{fnum:02d}.npz"))
            surf = d["tok_surf"]
            rank = np.rint(d["tok_X"][:, ir].astype(np.float32) * 10).astype(int)
            cap = np.array([SM.CAPS27.get(int(s), 0) for s in range(15)])[surf]
            keep = np.isin(surf, act)
            n_trk += len(d["trk_X"])
            n_full += int(keep.sum())
            n_27 += int((keep & (rank < cap)).sum())
        out[scen] = {"tracks": n_trk, "mean_tokens_full_caps": n_full / n_trk, "mean_tokens_27_caps": n_27 / n_trk}
    return out


def layer_table(model):
    rows = []
    for name, mod in model.named_modules():
        if isinstance(mod, nn.Linear):
            rows.append((name, "Linear", mod.in_features, mod.out_features, sum(p.numel() for p in mod.parameters())))
        elif isinstance(mod, nn.Embedding):
            rows.append((name, "Embedding", mod.num_embeddings, mod.embedding_dim, mod.weight.numel()))
        elif isinstance(mod, nn.LayerNorm):
            rows.append((name, "LayerNorm", mod.normalized_shape[0], mod.normalized_shape[0],
                         sum(p.numel() for p in mod.parameters())))
        elif isinstance(mod, nn.MultiheadAttention):
            rows.append((name, f"MultiheadAttention({mod.num_heads} heads)", mod.embed_dim, mod.embed_dim,
                         sum(p.numel() for p in mod.parameters())))
    free = [(n, tuple(p.shape)) for n, p in model.named_parameters() if "." not in n]
    return rows, free


def macs_teacher(f_trk, f_tok, K, d=64, heads=4, use_tok=True):
    """train_track.Model (full size)."""
    m = {}
    m["track MLP"] = f_trk * 128 + 128 * d
    hin = d
    if use_tok:
        m["cluster token MLP"] = K * ((f_tok + 8 + d) * 96 + 96 * d)
        m["transformer layer"] = K * (4 * d * d + 2 * d * 128) + 2 * K * K * d
        m["own-cluster score"] = K * d
        m["attention pooling"] = d * d + 2 * d * d * (K + 1) + 2 * (K + 1) * d + d * d
        m["proposals and gate"] = K * (d * 2 + f_tok * 2 + d) + K * 2
        hin = 2 * d
    m["output networks (2)"] = 2 * (hin * 128 + 128 * 64 + 64 * 5)
    m["linear path"] = f_trk * 2
    return m


def macs_small(f_trk, f_tok, K, d, tk, ht, hh, enc, pool, msg):
    """train_small.Small (reduced sizes)."""
    m = {"track MLP": f_trk * ht + ht * d, "cluster token MLP": K * ((f_tok + 4 + d) * tk + tk * d)}
    if enc:
        m["transformer layer (2 heads)"] = K * (4 * d * d + 2 * d * 2 * d) + 2 * K * K * d
    if msg:
        m["message round"] = K * (d + 2 * d + d + (2 * d + 2) * d + d * d + d)
    m["own-cluster score, gate, proposals, gated pooling"] = K * (d + d + 2 * d + 2 * f_tok + d)
    m["output networks (2)"] = 2 * (2 * d * hh + hh * 5)
    m["linear path"] = f_trk * 2
    return m


def main():
    tc = token_counts()
    print(json.dumps(tc, indent=1))
    R = {"token_counts": tc, "models": {}}
    K_full = {s: tc[s]["mean_tokens_full_caps"] for s in C.SCENARIOS}
    K_27 = {s: tc[s]["mean_tokens_27_caps"] for s in C.SCENARIOS}
    fam = {
        "fit-free, full size": ("fc", T.Model(F_TRK, F_TOK, True), F_TRK, True),
        "OT + vertex only (floor)": ("floor", T.Model(F_TRK, 0, False), F_TRK, False),
        "refit + classifier network": ("refit", T.Model(F_TRK + F_REF, 0, False), F_TRK + F_REF, False),
        "refit + clusters to the classifier": ("fcref", T.Model(F_TRK + F_REF, F_TOK, True), F_TRK + F_REF, True),
    }
    for name, (tag, model, f_in, use_tok) in fam.items():
        ck = torch.load(os.path.join(C.BIG, "preds", f"{tag}_AAAA_f0_s0.pt"), weights_only=False)["state"]
        n_code = sum(p.numel() for p in model.parameters())
        n_ck = sum(v.numel() for k, v in ck.items())
        model.load_state_dict(ck)          # raises if the architecture differs from the trained one
        rows, free = layer_table(model)
        entry = {"tag": tag, "inputs": f_in, "token_inputs": F_TOK if use_tok else 0, "params_code": n_code,
                 "params_checkpoint": n_ck, "layers": rows, "free_parameters": free, "macs": {}}
        for scen in C.SCENARIOS:
            for kname, K in (("mean", K_full[scen]), ("max", 52)):
                mm = macs_teacher(f_in, F_TOK, K, use_tok=use_tok)
                entry["macs"][f"{scen}_{kname}"] = {"total": int(sum(mm.values())), "parts": {k: int(v) for k, v in mm.items()}}
        R["models"][name] = entry
        print(name, "params", n_code, "(checkpoint", n_ck, ")", "MAC AAAA mean", entry["macs"]["AAAA_mean"]["total"],
              "max", entry["macs"]["AAAA_max"]["total"])
    for name, size in (("fit-free, 12x", "Bm"), ("fit-free, 5.6x", "Ce"), ("fit-free, 2.5x", "C")):
        d, tk, ht, hh, enc, pool, caps, msg = SM.SIZES[size]
        model = SM.Small(F_TRK, F_TOK, d, tk, ht, hh, enc, pool, caps, msg)
        ck = torch.load(os.path.join(C.BIG, "preds", f"small{size}_AAAA_f0_s0.pt"), weights_only=False)["state"]
        model.load_state_dict(ck)
        rows, free = layer_table(model)
        entry = {"tag": f"small{size}", "label": size, "inputs": F_TRK, "token_inputs": F_TOK,
                 "params_code": sum(p.numel() for p in model.parameters()),
                 "params_checkpoint": sum(v.numel() for v in ck.values()),
                 "config": {"d": d, "token_hidden": tk, "track_hidden": ht, "head_hidden": hh, "transformer_layer": enc,
                            "attention_pooling": pool, "message_round": msg, "caps": {C.SURF_NAME[k]: v for k, v in caps.items()}},
                 "layers": rows, "free_parameters": free, "macs": {}}
        for scen in C.SCENARIOS:
            for kname, K in (("mean", K_27[scen]), ("max", 27)):
                mm = macs_small(F_TRK, F_TOK, K, d, tk, ht, hh, enc, pool, msg)
                entry["macs"][f"{scen}_{kname}"] = {"total": int(sum(mm.values())), "parts": {k: int(v) for k, v in mm.items()}}
        R["models"][name] = entry
        print(name, f"[{size}]", "params", entry["params_code"], "MAC AAAA mean", entry["macs"]["AAAA_mean"]["total"],
              "max", entry["macs"]["AAAA_max"]["total"])
    # jet tagger (Deep Sets), both input widths
    for f in (20, 31):
        m = TJ.DeepSets(f)
        rows, free = layer_table(m)
        mac = 16 * (f * 64 + 64 * 64) + (2 * 64 + 2) * 64 + 64 * 4
        R["models"][f"jet tagger, {f} inputs per constituent"] = {"params_code": sum(p.numel() for p in m.parameters()),
                                                                  "layers": rows, "macs": {"per_jet_16_constituents": mac}}
        print("jet tagger", f, "params", sum(p.numel() for p in m.parameters()), "MAC per jet", mac)
    json.dump(R, open(os.path.join(C.OUT, "model_description.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
