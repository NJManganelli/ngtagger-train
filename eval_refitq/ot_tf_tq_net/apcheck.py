"""Bit-accurate check (measured): the deployed 8-bit network in C++ with ap_fixed types (hls4ml's ap_types headers)
against this study's Python fixed-point model, on every test track (TTbar 9, 10).

  python -B apcheck.py <network prefix> [--stage qat8]   -> out/apcheck_<prefix>/{net.cpp, agreement.json}

C++ (generated): inputs = the 8-bit input codes x 2^-f (ap_fixed, exact); weights and biases as ap_fixed wide enough to
hold every value exactly; products and sums in ap_fixed<64, 24> (exact, as the hardware's adder tree); after every
hidden layer ReLU then ap_ufixed<b, I, AP_RND_CONV, AP_SAT> (round half to even, saturate), the hardware's activation
format; outputs = the accumulators. Compiled with clang++ -O1 (memory). Criterion: 0 LSB on every output of every track.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import evaluate as E  # noqa: E402
import net as NT  # noqa: E402
import tqcommon as C  # noqa: E402

AP = "/Users/nmangane/smartpixels/ngtagger-train/.pixi/envs/default/lib/python3.12/site-packages/hls4ml/templates/vivado/ap_types"


def cpp_array(name, a, typ):
    vals = ", ".join(repr(float(v)) for v in np.ravel(a))
    return f"static const {typ} {name}[{a.size}] = {{{vals}}};\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prefix")
    ap.add_argument("--stage", default="qat8")
    ap.add_argument("--phase", default="all", help="write | compile | all (two steps keep the compile apart from the data)")
    a = ap.parse_args()
    if a.phase == "compile":
        out = os.path.join(C.OUT, f"apcheck_{a.prefix}")
        meta = json.load(open(os.path.join(out, "meta.json")))
        r = subprocess.run(["clang++", "-std=c++14", "-O1", "-I", AP, "-o", os.path.join(out, "net_check"),
                            os.path.join(out, "net.cpp")], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[:3000])
        subprocess.run([os.path.join(out, "net_check")], check=True)
        py = np.load(os.path.join(out, "py_out.npy"))
        cpp = np.fromfile(os.path.join(out, "cpp_out.f64"), dtype=np.float64).reshape(py.shape)
        diff = np.abs(cpp - py)
        res = dict(meta, max_abs_diff=float(diff.max()), tracks_with_any_difference=int((diff > 0).any(1).sum()),
                   criterion_0_LSB=bool((diff == 0).all()))
        json.dump(res, open(os.path.join(out, "agreement.json"), "w"), indent=1)
        C.log(json.dumps(res))
        return
    ch = E.choose(a.prefix, a.stage)
    rec = ch["rec"]
    bits = int(a.stage[3:])
    exp = json.load(open(os.path.join(ch["run"], f"export_{a.stage}.json")))
    out = os.path.join(C.OUT, f"apcheck_{a.prefix}")
    os.makedirs(out, exist_ok=True)
    # the Python fixed-point model: rebuild, load, encode the test tracks exactly as in training
    ns = argparse.Namespace(distill=rec["args"]["distill"], flat=rec["args"].get("flat", False))
    wp, cp, start = NT.TARGETS[rec["args"]["target"]]
    d = NT.prepare(ns, wp, cp)
    te = np.flatnonzero(d["Z"]["role"] == 2)
    model = NT.TQNet(d["X"].shape[1], rec["trunk"], len(wp), len(cp), rec["start_hidden"] if start else 0)
    model.load_state_dict(torch.load(os.path.join(ch["run"], f"state_{a.stage}.pt")))
    model.q, model.in_int, model.d0_int, model.act_int = bits, np.asarray(exp["in_int"]), np.asarray(exp["d0_int"]), exp["act_int"]
    model = model.double().eval()
    x = torch.as_tensor(d["X"][te], dtype=torch.float64)
    dd = torch.as_tensor(d["D"][te], dtype=torch.float64)
    with torch.no_grad():
        w, c, s = model._fq(x, dd)
    py = np.column_stack([t.numpy() for t in (w, c, s) if t is not None])
    # input codes (the hardware's 8-bit words)
    fin = bits - np.asarray(exp["in_int"])
    fd = bits - np.asarray(exp["d0_int"])
    lo, hi = -2 ** (bits - 1), 2 ** (bits - 1) - 1
    xc = np.clip(np.round(d["X"][te].astype(np.float64) * 2.0 ** fin[None, :]), lo, hi).astype(np.int8)   # b <= 8
    dc = np.clip(np.round(d["D"][te].astype(np.float64) * 2.0 ** fd[None, :]), lo, hi).astype(np.int8)
    xc.tofile(os.path.join(out, "x_codes.i8"))
    dc.tofile(os.path.join(out, "d_codes.i8"))
    # weights, biases: the quantized values (exact dyadic numbers)
    src = [f'#include "ap_fixed.h"\n#include <cstdio>\n#include <cstdint>\n#include <vector>\n',
           "typedef ap_fixed<64, 24> acc_t;\ntypedef ap_fixed<32, 12> val_t;\n"]
    layers = []
    for name, L in model.layers():
        fw = model._wfrac(L)
        Wq = (np.clip(np.round(L.weight.detach().numpy() * 2.0 ** fw[None, :]), lo, hi) * 2.0 ** (-fw[None, :]))
        layers.append((name, L.in_features, L.out_features))
        src.append(cpp_array(f"W_{name}", Wq, "val_t"))
    # biases depend on the accumulator step of each layer's inputs: take them from the torch model's own rounding
    fins = {}
    f_in = fin.copy()
    acts = {}
    for j in range(len(model.trunk)):
        fins[f"trunk{j}"] = f_in
        fw = model._wfrac(model.trunk[j])
        acts[f"trunk{j}"] = bits - exp["act_int"][f"trunk{j}"]
        f_in = np.full(model.trunk[j].out_features, acts[f"trunk{j}"])
    for nm in ("widths", "corrections"):
        fins[nm] = f_in
    if start:
        fins["start1"] = np.concatenate([f_in, fd])
        acts["start1"] = bits - exp["act_int"]["start1"]
        fins["start2"] = np.full(rec["start_hidden"], acts["start1"])
    for name, L in model.layers():
        fw = model._wfrac(L)
        accf = int(np.max(fins[name] + fw))
        bq = np.round(L.bias.detach().numpy() * 2.0 ** accf) / 2.0 ** accf
        src.append(cpp_array(f"B_{name}", bq, "acc_t"))
    body = ["int main(int argc, char** argv) {\n", f"  const int N = {len(te)}, NI = {d['X'].shape[1]};\n",
            "  std::vector<int8_t> X((size_t)N * NI), Dd(N);\n",
            f'  FILE* f = fopen("{out}/x_codes.i8", "rb"); fread(X.data(), 1, X.size(), f); fclose(f);\n',
            f'  f = fopen("{out}/d_codes.i8", "rb"); fread(Dd.data(), 1, Dd.size(), f); fclose(f);\n',
            f'  FILE* fo = fopen("{out}/cpp_out.f64", "wb");\n',
            "  for (int t = 0; t < N; t++) {\n"]
    body.append(f"    val_t h0[{d['X'].shape[1]}];\n")
    for j in range(d["X"].shape[1]):
        body.append(f"    h0[{j}] = val_t(X[(size_t)t * NI + {j}]) * val_t({float(2.0 ** -fin[j])!r});\n")
    body.append(f"    val_t dl = val_t(Dd[t]) * val_t({float(2.0 ** -fd[0])!r});\n")

    def dense(name, src_arr, n_in, n_out, dst, act):
        s = [f"    acc_t {dst}_a[{n_out}];\n", f"    for (int o = 0; o < {n_out}; o++) {{ acc_t z = B_{name}[o];\n",
             f"      for (int i = 0; i < {n_in}; i++) z += acc_t({src_arr}[i]) * acc_t(W_{name}[o * {n_in} + i]);\n",
             f"      {dst}_a[o] = z; }}\n"]
        if act is not None:
            ai = bits - act
            s += [f"    val_t {dst}[{n_out}];\n", f"    for (int o = 0; o < {n_out}; o++) {{ acc_t r = {dst}_a[o] > 0 ? {dst}_a[o] : acc_t(0);\n",
                  f"      ap_ufixed<{bits}, {ai}, AP_RND_CONV, AP_SAT> q = r; {dst}[o] = q; }}\n"]
        return s
    prev, nprev = "h0", d["X"].shape[1]
    for j in range(len(model.trunk)):
        body += dense(f"trunk{j}", prev, nprev, model.trunk[j].out_features, f"h{j + 1}", acts[f"trunk{j}"])
        prev, nprev = f"h{j + 1}", model.trunk[j].out_features
    outs = []
    if model.wout is not None:
        body += dense("widths", prev, nprev, len(wp), "ow", None)
        outs.append(("ow_a", len(wp)))
    if model.cout is not None:
        body += dense("corrections", prev, nprev, len(cp), "oc", None)
        outs.append(("oc_a", len(cp)))
    if start:
        body.append(f"    val_t zs[{nprev + 1}]; for (int i = 0; i < {nprev}; i++) zs[i] = {prev}[i]; zs[{nprev}] = dl;\n")
        body += dense("start1", "zs", nprev + 1, rec["start_hidden"], "hs", acts["start1"])
        body += dense("start2", "hs", rec["start_hidden"], NT.NK, "os", None)
        outs.append(("os_a", NT.NK))
    for o, n in outs:
        body.append(f"    for (int k = 0; k < {n}; k++) {{ double v = {o}[k].to_double(); fwrite(&v, 8, 1, fo); }}\n")
    body.append("  }\n  fclose(fo);\n  return 0;\n}\n")
    open(os.path.join(out, "net.cpp"), "w").write("".join(src + body))
    if a.phase == "write":
        np.save(os.path.join(out, "py_out.npy"), py)
        json.dump({"run": os.path.basename(ch["run"]), "stage": a.stage, "tracks": int(len(te)), "outputs": int(py.shape[1])},
                  open(os.path.join(out, "meta.json"), "w"))
        C.log("written", out)
        return
    exe = os.path.join(out, "net_check")
    r = subprocess.run(["clang++", "-std=c++14", "-O1", "-I", AP, "-o", exe, os.path.join(out, "net.cpp")], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[:3000])
    subprocess.run([exe], check=True)
    cpp = np.fromfile(os.path.join(out, "cpp_out.f64"), dtype=np.float64).reshape(len(te), -1)
    diff = np.abs(cpp - py)
    res = {"run": os.path.basename(ch["run"]), "stage": a.stage, "tracks": int(len(te)), "outputs": int(py.shape[1]),
           "max_abs_diff": float(diff.max()), "tracks_with_any_difference": int((diff > 0).any(1).sum()),
           "criterion_0_LSB": bool((diff == 0).all())}
    json.dump(res, open(os.path.join(out, "agreement.json"), "w"), indent=1)
    C.log(json.dumps(res))


if __name__ == "__main__":
    main()
