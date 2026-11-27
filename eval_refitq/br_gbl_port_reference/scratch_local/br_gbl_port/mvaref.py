"""Reference evaluation of the exported _BRGBL track MVAs (export_mva.py) for the CMSSW fixed-point evaluator.

  python -B mvaref.py check      # check A (numpy-from-JSON = the original models) and check B (clean trees = XGBoost)
  python -B mvaref.py product    # the per-track reference on the port line's TTbar 5
  python -B mvaref.py all

The evaluator (the first part of this file) is plain numpy and reads ONLY the four exported JSON files; the raw inputs
come from the study's own builders (brgbl_inputs.features for the six-output network, reg_data.ot_block + brgbl_block
for the correction network) applied to the chain arrays. Integer arithmetic as the firmware: input codes, weight codes,
per-layer accumulators at the finest fraction acc = max_j(frac_in[j] + w_frac[j]), biases rounded half-to-even at acc,
ReLU activations rounded half-to-even to q unsigned bits, outputs unrounded.

check A: on today's cache, validation tracks: numpy-from-JSON against the torch forward of each network's state_qat8.pt
  in its original class (brgbl_net.JointNet on brgbl_net.prepare's encoded inputs; reg_train.QMLP on the record's
  encoders) and against the recorded preds.npz (float32); the input builder against the cache.
check B: the clean-head conifer JSON (numpy conifer_margin, conifer.h at BDT<float, float>) against XGBoost's margin of
  the booster's head 0, per window, on the same validation tracks.
product: /Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref/ttbar_f05_mva.npz (keys in PRODUCT_DOC).
Truth is not read (the chain files' truth columns are never loaded here).
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

EXPORT = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/export/brgbl_v1"
PREFIX = "AAAA_notruncfloat_both-angles_"
SHARED = "/Users/nmangane/smartpixels/scratch_local/track_mva_shared_network"
PORT_CHAIN = "/Users/nmangane/smartpixels/scratch_local/br_gbl_fixes/chain/AAAA_none_rkmx_out_d3_n50c_port"
CLOSURE = "/Volumes/WDMac/smartpixels_scratch/br_gbl_port/closure_ref"
SIG_KEY = "sigma_noise_cm (surface index, |eta| bin of 0.4, coordinate u/v/dcot/dphi)"
SENT_LIMIT = -1.0e8


# ============================================================================ the evaluator (JSON + numpy only)
def load_mva(folder=EXPORT, prefix=PREFIX):
    f = lambda s: json.load(open(os.path.join(folder, f"{prefix}{s}.json")))      # noqa: E731
    return {"six": f("mva_six"), "corr": f("mva_corr"), "clean": {0: f("mva_clean_prompt"), 1: f("mva_clean_displaced")}}


def log2m(v):
    """Mitchell's log2 for v > 0: e + (v / 2^e - 1), e = floor(log2 v)."""
    m, p = np.frexp(np.asarray(v, np.float64))
    return (p - 1) + (2 * m - 1)


def raw_transform(kind, x, eps):
    if kind == "lin":
        return x
    if kind == "log":
        return log2m(np.maximum(x, 1e-300))
    if kind == "log1p":
        return log2m(1.0 + np.maximum(x, 0.0) / eps)
    if kind == "log1m":
        return -log2m(np.maximum(1.0 - x, 0.0) + 2.0 ** -14)
    if kind == "slog1p":
        return np.sign(x) * log2m(1.0 + np.abs(x) / eps)
    raise ValueError(kind)


def encode(X, inputs):
    """(n, m) raw values -> (n, m) float32 encoded values: (raw - c) 2^k clipped at +-2^(I-1); sentinel -> 0."""
    X = np.asarray(X)
    assert X.shape[1] == len(inputs), (X.shape, len(inputs))
    out = np.empty(X.shape, np.float32)
    for j, e in enumerate(inputs):
        x = X[:, j].astype(np.float64)
        bad = x <= SENT_LIMIT
        y = (raw_transform(e["kind"], np.where(bad, 0.0, x), e["eps"]) - e["c"]) * 2.0 ** e["k"]
        lim = 2.0 ** (e["I"] - 1)
        out[:, j] = np.where(bad, 0.0, np.clip(y, -lim, lim))
    return out


def input_codes(Y, frac, q):
    """Signed q-bit codes of float32 encoded values at per-column fractions."""
    v = np.round(Y.astype(np.float64) * 2.0 ** np.asarray(frac, np.float64)[None, :])
    return np.clip(v, -2 ** (q - 1), 2 ** (q - 1) - 1).astype(np.int64)


def layer(xc, xfrac, L):
    """Integer accumulator of one layer: (s int64 (n, out), acc); value = s 2^-acc (exact)."""
    W = np.asarray(L["W_int"], np.int64)
    fw = np.asarray(L["w_frac"], np.int64)
    xfrac = np.asarray(xfrac, np.int64)
    assert W.shape[1] == xc.shape[1] == len(fw) == len(xfrac), (W.shape, xc.shape, len(fw), len(xfrac))
    acc = int(np.max(xfrac + fw))
    Ws = W * (2 ** (acc - (xfrac + fw)))[None, :]
    s = xc @ Ws.T
    if L["b"] is not None:
        s = s + np.round(np.asarray(L["b"], np.float64) * 2.0 ** acc).astype(np.int64)[None, :]
    assert np.abs(s).max(initial=0) < 2 ** 52
    return s, acc


def value(s, acc):
    return s.astype(np.float64) * 2.0 ** -acc


def activation(s, acc, fa, q):
    """ReLU, rounded half-to-even to fraction fa, unsigned q bits: codes (int64)."""
    v = np.round(np.maximum(value(s, acc), 0.0) * 2.0 ** fa)
    return np.clip(v, 0, 2 ** q - 1).astype(np.int64)


def mlp_hidden(J, names, xc, xfrac):
    q = J["q"]
    h, f = xc, np.asarray(xfrac)
    for nm in names:
        L = J["layers"][nm]
        s, acc = layer(h, f, L)
        h = activation(s, acc, L["act_frac"], q)
        f = np.full(h.shape[1], L["act_frac"])
    return h, f


def interp_index(lnR, knots):
    """qmodel.interp_index: segment k and fraction f (float32) of ln R between the knots' ln."""
    g = np.log(np.asarray(knots, np.float64))
    x = np.where(np.isfinite(lnR), lnR, g[0])
    k = np.clip(np.searchsorted(g, x, side="right") - 1, 0, len(g) - 2)
    f = np.clip((x - g[k]) / (g[k + 1] - g[k]), 0.0, 1.0)
    return k.astype(np.int64), f.astype(np.float32)


def knot_logits(A):
    return np.concatenate([A[:, :1], A[:, :1] - np.cumsum(np.abs(A[:, 1:]), axis=1)], axis=1)


def read_curve(L, R, knots):
    """Logit at radius R (n,) [cm]; NaN where R is not finite."""
    lnR = np.log(np.where(np.isfinite(R), R, 1.0))
    k, f = interp_index(lnR, knots)
    n = np.arange(len(L))
    lo, hi = L[n, k], L[n, k + 1]
    out = lo + f.astype(np.float64) * (hi - lo)
    return np.where(np.isfinite(R), out, np.nan)


def six_eval(J, X81, D2, win, r1):
    """The six-output network: per track its window's six outputs (base included), the 13 raw start outputs, the 13
    knot logits and the three start-radius logits (0.01 cm, 0.1 cm, r1)."""
    q = J["q"]
    fin = np.array([e["frac"] for e in J["inputs"]])
    xc = input_codes(encode(X81, J["inputs"]), fin, q)
    h, fh = mlp_hidden(J, ("trunk0", "trunk1"), xc, fin)
    s6, a6 = layer(h, fh, J["layers"]["six"])
    sk = J["skip_idx"]
    ss, aS = layer(xc[:, sk], fin[sk], J["layers"]["skip"])
    F12 = value(s6, a6) + value(ss, aS)
    n = len(X81)
    win = np.asarray(win, np.int64)
    F = F12.reshape(n, 2, 6)[np.arange(n), win] + np.asarray(J["six_base"], np.float64)[win]
    fd = np.array([e["frac"] for e in J["late_d0"]])
    dc = input_codes(encode(D2, J["late_d0"]), fd, q)
    hs, fs = mlp_hidden(J, ("start1",), np.concatenate([h, dc], 1), np.concatenate([fh, fd]))
    s2, a2 = layer(hs, fs, J["layers"]["start2"])
    A = value(s2, a2)
    L = knot_logits(A)
    kn = J["knots_cm"]
    start = np.column_stack([read_curve(L, np.full(n, 0.01), kn), read_curve(L, np.full(n, 0.1), kn), read_curve(L, r1, kn)])
    return {"F12": F12, "F": F, "A": A, "L": L, "start": start}


def corr_eval(J, X92, win, fit):
    """The correction network: the 10 raw outputs, the window's five physical corrections and the corrected fit."""
    q = J["q"]
    fin = np.array([e["frac"] for e in J["inputs"]])
    xc = input_codes(encode(X92, J["inputs"]), fin, q)
    h, fh = mlp_hidden(J, ("l0", "l1"), xc, fin)
    s, acc = layer(h, fh, J["layers"]["l2"])
    G = value(s, acc)
    o = J["output"]
    n = len(X92)
    win = np.asarray(win, np.int64)
    g = G.reshape(n, o["n_windows"], 5)[np.arange(n), win]
    phys = g * np.asarray(o["scale"], np.float64)[win]
    corrected = np.asarray(fit, np.float64) + phys / np.asarray(o["unit"], np.float64)
    return {"G": G, "phys": phys, "corrected": corrected}


def conifer_margin(model, X):
    """conifer.h at BDT<float, float>: float32 compare x < threshold (splitting_convention '<'), float32 leaves summed in
    tree order from the float32 init (portdump.conifer_margin)."""
    assert model["splitting_convention"] == "<"
    X = np.asarray(X, np.float32)
    acc = np.full(len(X), np.float32(model["init_predict"][0]), np.float32)
    rows = np.arange(len(X))
    for t in model["trees"]:
        t = t[0]
        f, th = np.array(t["feature"]), np.array(t["threshold"], np.float32)
        val, L, R = np.array(t["value"], np.float32), np.array(t["children_left"]), np.array(t["children_right"])
        node = np.zeros(len(X), np.int64)
        for _ in range(model["max_depth"] + 1):
            ff = f[node]
            leaf = ff < 0
            go = X[rows, np.maximum(ff, 0)] < th[node]
            node = np.where(leaf, node, np.where(go, L[node], R[node]))
        acc = (acc + val[node]).astype(np.float32)
    return acc


def clean_eval(M, X81, win):
    out = np.full(len(X81), np.nan, np.float64)
    for w in (0, 1):
        m = np.asarray(win) == w
        if m.any():
            out[m] = conifer_margin(M["clean"][w], X81[m])
    return out


def window_of(fit, J):
    return (np.abs(np.asarray(fit)[:, 0]) > J["window_abs_d0_cm"]).astype(np.int64)


def evaluate_all(M, X81, D2, X92, fit, r1):
    """Every output of the three MVAs from the raw inputs."""
    win = window_of(fit, M["six"])
    assert np.array_equal(win, window_of(fit, M["corr"]["output"]))
    S = six_eval(M["six"], X81, D2, win, r1)
    C = corr_eval(M["corr"], X92, win, fit)
    return win, S, C, clean_eval(M, X81, win)


# ============================================================================ the study's input builders
def guard_disk():
    import shutil
    free = {p: shutil.disk_usage(p).free / 2 ** 30 for p in ("/", "/Volumes/WDMac")}
    assert free["/"] > 12.0 and free["/Volumes/WDMac"] > 5.0, f"disk free (GB): {free}"
    return free


def _study_path():
    if SHARED not in sys.path:
        sys.path.insert(1, SHARED)
    os.environ.setdefault("SHARED_NET_THREADS", "3")


def build_inputs(B, sig_noise, rmed, six_names, corr_names):
    """The raw inputs of one chain-array dict: the 81 (float32), the late d0 pair, the 92 (float64)."""
    _study_path()
    import brgbl_inputs as BI
    import reg_data as RD
    X81, names, _ = BI.features(B, sig_noise, "alpha_beta")
    assert names == list(six_names), "six-network input names differ from the export"
    D2 = np.column_stack([np.abs(B["fit"][:, 0]), X81[:, names.index("final_var_d0")].astype(np.float64)])
    B = dict(B, rmed=np.asarray(rmed, np.float64))
    Xo, no = RD.ot_block(B)
    Xb, nb = RD.brgbl_block(B, angles=True)
    assert no + nb == list(corr_names), "correction-network input names differ from the export"
    return X81, D2, np.column_stack([Xo, Xb])


SIX_KEYS = ("ids", "ot_feat", "fit", "ot", "U", "post", "ang", "cxx_tab", "nwin", "cross", "pattern", "var_tab", "radii")
CORR_KEYS = ("chi2", "code", "R", "Z", "s1", "s2")


def load_arrays(path, extra=()):
    z = np.load(path)
    return {k: z[k] for k in SIX_KEYS + CORR_KEYS + tuple(extra)}


# ============================================================================ check A and check B
TODAY = "/Volumes/WDMac/smartpixels_scratch/track_mva_brgbl"
CHAIN = os.path.join(TODAY, "chain", "AAAA_none_rkmx_out_d3_n50c")


def maxabs(a, b):
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    both = np.isfinite(a) & np.isfinite(b)
    assert np.array_equal(np.isfinite(a), np.isfinite(b)), "finite masks differ"
    return float(np.abs(a[both] - b[both]).max()) if both.any() else 0.0


def check():
    _study_path()
    import types

    import torch
    import xgboost as xgb

    import brgbl_net as BN
    import encoders as EN
    import qmodel as QM
    import reg_data as RD
    import reg_train as RT
    M = load_mva()
    J6, JC = M["six"], M["corr"]
    src6, srcC = J6["source"], JC["source"]
    res = {"seeds": {"six": src6["seed"], "corr": srcC["seed"]}}
    # ---------------------------------------------------------------- the six-output network, validation tracks
    a = types.SimpleNamespace(detector="AAAA", quant="none", ranker="rkmx_out_d3_n50c", variant="alpha_beta", corr_block=0)
    d = BN.prepare(a)
    va = d["va"]
    Z = np.load(os.path.join(TODAY, "cache", "inputs_BRGBL_AAAA_none_rkmx_out_d3_n50c.npz"))
    names = list(Z["names_alpha_beta"])
    X81 = Z["X_alpha_beta"][va]
    D2 = np.column_stack([Z["x_absd0"][va], X81[:, names.index("final_var_d0")].astype(np.float64)])
    fit = Z["fit"][va]
    r1 = Z["x_r1"][va]
    win = window_of(fit, J6)
    assert np.array_equal(win, d["win"][va])
    S = six_eval(J6, X81, D2, win, r1)
    # torch forward of state_qat8.pt in brgbl_net.JointNet on prepare's encoded inputs
    E = json.load(open(os.path.join(src6["model_dir"], "export_qat8.json")))
    trunk, sh = BN.TR.SIZES[1500]
    skip_idx = [j for j, nm in enumerate(d["names"]) if nm.startswith(("final_var_", "sig_kf_"))]      # brgbl_net.main's
    model = BN.JointNet(81, trunk, 12, sh, n_d0=2, skip_idx=skip_idx, clean_hidden=0, n_late=d["Dr"].shape[1], corr_hidden=0)
    model.load_state_dict(torch.load(os.path.join(src6["model_dir"], "state_qat8.pt")))
    model.q, model.in_int, model.d0_int = E["q"], np.asarray(E["in_int"]), np.asarray(E["d0_int"])
    model.dreg_int, model.act_int = np.asarray(d["renc"]["I"]), dict(E["act_int"])
    model = model.double().eval()
    with torch.no_grad():
        t = lambda v: torch.as_tensor(v, dtype=torch.float64)          # noqa: E731
        Fq, At, _ = model(t(d["X"][va]), t(d["D"][va]), t(d["Dr"][va]))
        w = torch.as_tensor(d["win"][va])
        Ft = BN.TR.six_out(Fq, w, "sets", torch.as_tensor(d["base"])).numpy()
        Lt = QM.knot_logits(At)
        rd = lambda R: QM.read_curve(Lt, *(torch.as_tensor(x) for x in QM.interp_index(np.log(np.where(np.isfinite(R), R, 1.0))[:, None])))  # noqa: E731
        st = np.column_stack([rd(np.full(len(va), 0.01)).numpy()[:, 0], rd(np.full(len(va), 0.1)).numpy()[:, 0],
                              np.where(np.isfinite(r1), rd(r1).numpy()[:, 0], np.nan)])
        Lt, At = Lt.numpy(), At.numpy()
    six_names = ["clean (network output, untrained)", "logsig_d0", "logsig_z0", "logsig_tanL", "logsig_rInv", "logsig_phi0"]
    A6 = {"tracks": int(len(va)),
          "vs torch JointNet(state_qat8.pt), largest |difference|": {
              **{nm: maxabs(S["F"][:, j], Ft[:, j]) for j, nm in enumerate(six_names)},
              "12 raw six outputs (both windows)": maxabs(S["F12"], Fq.numpy()),
              "13 raw start outputs": maxabs(S["A"], At), "13 knot logits": maxabs(S["L"], Lt),
              "start_0.01": maxabs(S["start"][:, 0], st[:, 0]), "start_0.1": maxabs(S["start"][:, 1], st[:, 1]),
              "start_first": maxabs(S["start"][:, 2], st[:, 2])}}
    P = np.load(os.path.join(src6["model_dir"], "preds.npz"))
    assert np.array_equal(P["va"], va)
    sig = lambda z: 1.0 / (1.0 + np.exp(-z))                                        # noqa: E731
    A6["vs preds.npz qat8_va (float32), largest |difference|"] = {
        **{nm: maxabs(S["F"][:, j], P["qat8_va_F6"][:, j]) for j, nm in enumerate(six_names)},
        "sigmoid start_0.01 vs S[:, 0]": maxabs(sig(S["start"][:, 0]), P["qat8_va_S"][:, 0]),
        "sigmoid start_0.1 vs S[:, 2]": maxabs(sig(S["start"][:, 1]), P["qat8_va_S"][:, 2]),
        "sigmoid start_first vs S1 (0 without r1)": maxabs(np.nan_to_num(sig(S["start"][:, 2]), nan=0.0), P["qat8_va_S1"])}
    A6["float32(numpy) == preds.npz exactly (log sigma)"] = bool(np.array_equal(S["F"][:, 1:].astype(np.float32), P["qat8_va_F6"][:, 1:]))
    res["check A, six-output network"] = A6
    del d, model, Fq, At, Lt, P
    # ---------------------------------------------------------------- the builders on the validation files, both networks
    RD.CHAIN_DIR = CHAIN
    C0 = np.load(os.path.join(CHAIN, "model_constants.npz"))
    off, parts = 0, []
    for s, f in RD.BRGBL_FILES:
        assert f not in RD.FORBIDDEN[s]
        p = os.path.join(CHAIN, f"{s}_f{f:02d}.npz")
        n = len(np.load(p)["ids"])
        if RD.ROLE[(s, f)] == "val":
            parts.append((off, n, load_arrays(p)))
        off += n
    rows = np.concatenate([np.arange(o, o + n) for o, n, _ in parts])
    assert np.array_equal(rows, va)
    Bv = {k: np.concatenate([p[k] for _, _, p in parts]) for k in parts[0][2]}
    X81b, D2b, X92 = build_inputs(Bv, C0["sig_noise"], C0["rmed"], [e["name"] for e in J6["inputs"]], [e["name"] for e in JC["inputs"]])
    res["input builder vs the cache (validation tracks), largest |difference|"] = {
        "81 six inputs": maxabs(X81b, X81), "abs_d0, final_var_d0": maxabs(D2b, D2)}
    Cn = corr_eval(JC, X92, win, Bv["fit"])
    # torch forward of state_qat8.pt in reg_train.QMLP on the record's encoders
    rc = json.load(open(os.path.join(srcC["model_dir"], "record.json")))
    Ec = json.load(open(os.path.join(srcC["model_dir"], "export_qat8.json")))
    enc = dict(rc["encoders"], valid=RD.validity_of(rc["encoders"]["names"]))
    Xe = EN.apply(X92, enc)
    qm = RT.QMLP(92, tuple(rc["hidden"]), 10)
    qm.load_state_dict(torch.load(os.path.join(srcC["model_dir"], "state_qat8.pt")))
    qm.q, qm.act_int = Ec["q"], dict(Ec["act_int"])
    qm.in_frac = np.asarray(Ec["in_frac"])
    qm.in_lo, qm.in_hi = torch.full((92,), -2.0 ** (qm.q - 1)), torch.full((92,), 2.0 ** (qm.q - 1) - 1)
    qm = qm.double().eval()
    with torch.no_grad():
        Gt = qm(torch.as_tensor(Xe, dtype=torch.float64)).numpy()
    phys_t = RT.predict(qm, Xe, win, np.asarray(rc["S"]))
    Pc = np.load(os.path.join(srcC["model_dir"], "preds.npz"))
    assert np.array_equal(Pc["va"], va)
    pn = JC["output"]["params"]
    res["check A, correction network"] = {
        "tracks": int(len(va)),
        "vs torch QMLP(state_qat8.pt), largest |difference|": {
            "10 raw outputs": maxabs(Cn["G"], Gt), **{f"correction {p}": maxabs(Cn["phys"][:, j], phys_t[:, j]) for j, p in enumerate(pn)}},
        "vs preds.npz qat8_va (float32), largest |difference| (study units)": {
            f"correction {p} [{JC['output']['unit_names'][j]}]": maxabs(Cn["phys"][:, j], Pc["qat8_va"][:, j]) for j, p in enumerate(pn)},
        "float32(numpy) == preds.npz exactly": bool(np.array_equal(Cn["phys"].astype(np.float32), Pc["qat8_va"]))}
    # ---------------------------------------------------------------- check B: the clean trees
    F6 = np.load(os.path.join(src6["trees_dir"], "six.npz"))["F"][va]
    cn = clean_eval(M, X81, win)
    B_ = {}
    for wi, wn in enumerate(("prompt", "displaced")):
        m = win == wi
        bst = xgb.Booster(model_file=os.path.join(src6["trees_dir"], f"booster_{wn}.json"))
        bst.set_param({"nthread": 3})
        ref = bst.predict(xgb.DMatrix(X81[m]), output_margin=True)[:, 0].astype(np.float64)
        dd = np.abs(cn[m] - ref)
        B_[wn] = {"tracks": int(m.sum()), "largest |conifer - XGBoost margin|": float(dd.max()),
                  "tracks with |difference| > 1e-5": int((dd > 1e-5).sum()),
                  "largest |conifer - six.npz F[:, 0]| (the trees' stored clean output)": maxabs(cn[m], F6[m, 0]),
                  "largest |XGBoost margin|": float(np.abs(ref).max())}
    res["check B, clean trees (validation tracks)"] = B_
    print(json.dumps(res, indent=1), flush=True)
    return res


# ============================================================================ the product
PRODUCT_DOC = {
    "run, lumi, event, track": "the track's identity (track = ids[:, 2], its index in the event); join on these",
    "window": "1 if |fit d0| > 0.02 cm (displaced set), else 0",
    "fit": "the BR-GBL fit (d0 [cm], z0 [cm], 1/R [1/cm], phi0 [rad], tanL), the correction's base",
    "x_six (names x_six_names)": "the 81 raw six-network inputs (float32, sentinel -1e9), = the clean trees' inputs",
    "x_late_d0 (names x_late_d0_names)": "the start-radius late pair: |fit d0| (float64), final_var_d0 (float32 of x_six)",
    "x_corr (names x_corr_names)": "the 92 raw correction-network inputs (float64, sentinel -1e9)",
    "clean_logit": "the clean-track trees' margin of the track's window (logit P(clean))",
    "logsig (names logsig_names)": "the six network's five log sigma_hat of the track's window, six_base included",
    "knot_logits": "the 13 knot logits L_0..L_12 (start-radius curve at knots_cm)",
    "start_logits (names start_names)": "logit P(production radius > R) at 0.01 cm, 0.1 cm and the first crossing radius "
                                        "radii[:, 0] (NaN where not finite)",
    "corr_raw": "the correction network's 10 raw outputs (rows 0-4 prompt set, 5-9 displaced set)",
    "corr_phys (names corr_names)": "the track's window's five corrections out * scale [study units: um, um, 1e-5/cm, mrad, 1e-3]",
    "corrected (names corr_names)": "fit + corr_phys / unit (d0 [cm], z0 [cm], 1/R [1/cm], phi0 [rad, not wrapped], tanL)",
}


def product(path=os.path.join(PORT_CHAIN, "ttbar_f05.npz"), out=os.path.join(CLOSURE, "ttbar_f05_mva.npz")):
    guard_disk()
    M = load_mva()
    pay = json.load(open(os.path.join(EXPORT, f"{PREFIX}model.json")))
    sig_noise = np.asarray(pay[SIG_KEY], np.float64)
    rmed = np.asarray(pay["ladder_median_radius"], np.float64)
    assert sig_noise.shape == (8, 7, 4) and rmed.shape == (4, 2)
    B = load_arrays(path, extra=("run", "lumi", "event"))
    six_names = [e["name"] for e in M["six"]["inputs"]]
    corr_names = [e["name"] for e in M["corr"]["inputs"]]
    X81, D2, X92 = build_inputs(B, sig_noise, rmed, six_names, corr_names)
    r1 = np.where(np.isfinite(B["radii"][:, 0]), B["radii"][:, 0], np.nan)
    win, S, C, clean = evaluate_all(M, X81, D2, X92, B["fit"], r1)
    o = M["corr"]["output"]
    res = dict(run=B["run"], lumi=B["lumi"], event=B["event"], track=B["ids"][:, 2].astype(np.int32), window=win.astype(np.int8),
               fit=B["fit"], x_six=X81, x_six_names=np.array(six_names), x_late_d0=D2,
               x_late_d0_names=np.array([e["name"] for e in M["six"]["late_d0"]]), x_corr=X92, x_corr_names=np.array(corr_names),
               clean_logit=clean, logsig=S["F"][:, 1:], logsig_names=np.array([f"logsig_{p}" for p in M["six"]["six_order"][1:]]),
               knot_logits=S["L"], knots_cm=np.asarray(M["six"]["knots_cm"]), start_logits=S["start"],
               start_names=np.array(["start_0.01", "start_0.1", "start_first"]), corr_raw=C["G"],
               corr_phys=C["phys"], corrected=C["corrected"], corr_names=np.array(o["params"]),
               doc=np.array(json.dumps(PRODUCT_DOC)), mva_label=np.array(M["six"]["label"]))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    np.savez_compressed(out + ".tmp.npz", **res)
    os.replace(out + ".tmp.npz", out)
    summ = {"file": path, "out": out, "bytes": os.path.getsize(out), "tracks": int(len(win)), "displaced window": int(win.sum()),
            "finite": {k: int(np.isfinite(v).all(1).sum() if v.ndim > 1 else np.isfinite(v).sum())
                       for k, v in (("clean_logit", clean), ("logsig", S["F"][:, 1:]), ("start_first", S["start"][:, 2]),
                                    ("corrected", C["corrected"]))},
            "medians": {"clean_logit": float(np.median(clean)), "logsig": np.median(S["F"][:, 1:], 0).tolist(),
                        "|corr_phys|": np.median(np.abs(C["phys"]), 0).tolist()}}
    print(json.dumps(summ, indent=1), flush=True)
    return summ


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    assert what in ("check", "product", "all"), what
    if what in ("check", "all"):
        check()
    if what in ("product", "all"):
        product()


if __name__ == "__main__":
    main()
