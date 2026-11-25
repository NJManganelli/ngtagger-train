"""Fit level, hardware-like form (plan: doc-archive/br-gbl/OT_COVARIANCE_BITS.md, section 5): coefficient tables whose
address has the covariance code as an extra field. Training tracks' K and P from the model with their true own clusters
and the prior of their code (bin prior with the variances scaled by the code's predicted spread); sparse keys get
model-computed sets at the key centre with the code's prior (fu3.FullTable's rule). Then the true own clusters and the
chain's choice (9 combinations, price 100, each table with its own chi2) on validation and test.

  python -B table3.py run  --code none|rel:b0,b1,b2,b3,b4|pc1:B|kmeans:B|nstub|chi2:i --prior asis|corr|corrlvl --tag NAME
    (prior: as is; with the corrected trimming factor (sigma x 0.8775); corrected and levelled per table bin)
  python -B table3.py eval --set val|test --tags NAME1,NAME2,...       (the first tag is the reference)
"""
from __future__ import annotations

import argparse
import gc
import json
import os
import pickle
import time

import ocb
import numpy as np
from scipy.cluster.vq import kmeans2

import drb
import fitc
import fu2
from drb import FC
from fu2b import PT4
from fu2c import with_code
from fu3 import DISC_Z, PT_REP, FullTable, all_options

CHOICE = "pcond_choice_rkmx_out_d3_n50c_g_slots8-4-8-4_{}.npz"
PRICE = 100.0
SHIFT = 16                              # address: ladder code (4 bits) + 16 x covariance code


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ---------------------------------------------------------------------------------------------------- the code
class Code:
    """A covariance code (a function of the track word only: own sigma terms, |eta|, pT) and its prior factors per
    (base group, code), both fitted on the training files exactly as in infobits.py."""

    def __init__(self, spec, cal, Tr, prior="asis"):
        self.spec, self.cal = spec, cal
        self.glob = np.ones((len(cal.keys), 5))            # the prior form's factor per base group (0-bit part)
        if prior in ("corr", "corrlvl"):
            self.glob = self.glob * np.sqrt(0.6535 / 0.8487)
        if prior == "corrlvl":
            self.glob = self.glob * cal.base / np.median(cal.base, axis=0)
        m = Tr["matched"] & np.isfinite(Tr["t"]).all(1) & Tr["has_cov"]
        g = ocb.track_group(cal.gid, cal.keys, Tr["eb"], Tr["pb"])
        x = np.log(Tr["sown"])
        self.ng = len(cal.keys)
        kind = spec.split(":")[0]
        self.kind = kind
        if kind == "none":
            self.nc = 1
        elif kind == "nstub":                               # free proxy: the number of stubs (4, 5, 6), 0 extra bits
            self.nc = 3
        elif kind == "chi2":                                # free proxy: one reduced chi2 of the track word, in quartiles
            self.ichi = int(spec.split(":")[1])
            self.qchi = np.quantile(Tr["chi2"][:, self.ichi], [0.25, 0.5, 0.75])
            self.nc = 4
        elif kind == "rel":
            self.bits = [int(b) for b in spec.split(":")[1].split(",")]
            self.edges = [ocb.relative_edges(g[m], x[m, j], self.ng, b) for j, b in enumerate(self.bits)]
            self.nc = 2 ** sum(self.bits)
        elif kind in ("pc1", "kmeans"):
            B = int(spec.split(":")[1])
            self.nc = 2 ** B
            self.med = np.zeros((self.ng, 5))
            for gi in range(self.ng):
                k = m & (g == gi)
                self.med[gi] = np.median(x[k], axis=0) if k.any() else np.median(x[m], axis=0)
            zr = x[m] - self.med[g[m]]
            self.sd = zr.std(0)
            z = zr / self.sd
            if kind == "pc1":
                w, v = np.linalg.eigh(np.cov(z.T))
                self.v1 = v[:, -1] * np.sign(v[:, -1].sum())
                self.edges = ocb.relative_edges(g[m], z @ self.v1, self.ng, B)
            else:
                rng = np.random.default_rng(1)
                sub = rng.choice(len(z), min(len(z), 60000), replace=False)
                self.cen, _ = kmeans2(z[sub], 2 ** B, seed=1, minit="++")
        else:
            raise SystemExit(f"unknown code {spec}")
        c = self(Tr)
        # prior factors per (group, code): the training spread of the code relative to its group
        self.fac = np.ones((self.ng, self.nc, 5))
        if self.nc > 1:
            gg, cc = np.meshgrid(np.arange(self.ng), np.arange(self.nc), indexing="ij")
            gg, cc = gg.ravel(), cc.ravel()
            for j in range(5):
                if kind == "pc1":
                    oc = ocb.OrderedCode().fit(g[m], c[m], Tr["t"][m, j], cal.nu[j], self.ng, self.nc)
                    self.fac[:, :, j] = oc.ratio
                else:
                    H = ocb.HierCode().fit([g[m], g[m] * 2 ** 20 + c[m]], Tr["t"][m, j], cal.nu[j])
                    self.fac[:, :, j] = H([gg, gg * 2 ** 20 + cc]).reshape(self.ng, self.nc)

    def __call__(self, T):
        g = ocb.track_group(self.cal.gid, self.cal.keys, T["eb"], T["pb"])
        x = np.log(T["sown"])
        n = len(g)
        if self.kind == "none":
            return np.zeros(n, np.int64)
        if self.kind == "nstub":
            return np.clip(T["nstub"] - 4, 0, 2).astype(np.int64)
        if self.kind == "chi2":
            return np.searchsorted(self.qchi, T["chi2"][:, self.ichi]).astype(np.int64)
        if self.kind == "rel":
            c, sh = np.zeros(n, np.int64), 0
            for j, b in enumerate(self.bits):
                if b:
                    c += ocb.relative_code(g, x[:, j], self.edges[j]) << sh
                    sh += b
            return c
        z = (x - self.med[g]) / self.sd
        if self.kind == "pc1":
            return ocb.relative_code(g, z @ self.v1, self.edges)
        return ocb.nearest_centre(z, self.cen)

    def factors(self, T, c):
        g = ocb.track_group(self.cal.gid, self.cal.keys, T["eb"], T["pb"])
        return self.fac[g, c] * self.glob[g]

    def factor_of_key(self, eb, pb, cc):
        g = self.cal.gid[eb * 4 + pb]
        return self.fac[g, cc] * self.glob[g]


class CodeTable(FullTable):
    """fu3.FullTable with the covariance code in the address (above the 4 ladder bits); a model-computed set uses the
    code's prior factors."""

    def __init__(self, edges, M, rmed, code, fallback=None):
        super().__init__(edges, M, rmed, True)
        self.code = code
        self.fallback = fallback          # the 0-bit table of the same prior form (sparse rule "copy"), or None
        self.n_copy = 0

    def make(self, e, p_, pat):
        if self.fallback is not None:
            code = e // 100
            e0 = e % 100 + 100 * (code % SHIFT)
            a0 = self.fallback.sum.get((e0, p_, pat))
            if a0 is not None and a0[0] >= 20 and len(a0) <= 3:
                self.n_copy += 1
                return [a0[0], a0[1].copy(), a0[2].copy(), "copy"]
        return self.make_model(e, p_, pat)

    def make_model(self, e, p_, pat):
        code = e // 100
        ladder, cc = code % SHIFT, code // SHIFT
        eb = e % 100
        eta = (eb + 0.5) * 0.1
        tl, pt = np.sinh(eta), PT_REP[p_]
        f = self.code.factor_of_key(min(eb, ocb.N_ETA - 1), p_, cc)
        A, B = self.M.AB
        sbin = np.sqrt(np.diag(A[min(eb, ocb.N_ETA - 1)] + B[min(eb, ocb.N_ETA - 1)] / pt ** 2))
        covd = ((sbin * f / self.M.calib[min(eb, ocb.N_ETA - 1)]) ** 2)[None]
        S = [s for s in range(8) if pat >> s & 1]
        Ks, Ps = [], []
        for q in (1.0, -1.0):
            P = np.array([[0.0, 0.0, q * 0.0114257 / pt, 0.0, tl]])
            U = np.full((1, 8), np.nan)
            R, Z = np.full((1, 8), np.nan), np.full((1, 8), np.nan)
            for s in S:
                if s < 4:
                    R[0, s] = self.rmed[s, ladder >> s & 1]
                    Z[0, s] = FC.z_at_r(R[0, s], 0.0, tl, P[0, 2])
                else:
                    Z[0, s] = DISC_Z[s]
                    r = FC.r_at_z(Z[0, s], 0.0, tl, P[0, 2])
                    R[0, s] = r if np.isfinite(r) else 8.0
                U[0, s] = 0.0
            D = {"ot": P, "ids": np.array([[0, 0, 0, pt, eta, code]]), "covdiag": covd}
            got = []
            self.M._estimate(D, U, U.copy(), R, Z, None, None, True, (0, 1), cb=lambda ids, S_, K, Pinv: got.append((K[0], Pinv[0])))
            Ks.append(got[0][0]), Ps.append(got[0][1])
        self.n_synth += 1
        return [1000, 1000 * (Ks[0] + Ks[1]) / 2, 1000 * (Ps[0] + Ps[1]) / 2]


class Logged:
    """Records the (bin, pattern) keys a fit addresses and which tracks sit on a model-computed set (ids column 6 =
    track index), as combi.LoggedTable."""

    def __init__(self, T, n):
        self.T, self.n = T, n
        self.keys, self.model = set(), np.zeros(n, bool)

    def __call__(self, ids, pat, S, K, Pinv):
        res = self.T(ids, pat, S, K, Pinv)
        for code in np.unique(ids[:, 5]):
            kc = np.flatnonzero(ids[:, 5] == code)
            self.T._code = int(code)
            eb, pb, _ = self.T.keys(ids[kc])
            for e, p_ in set(zip(eb.tolist(), pb.tolist())):
                key = (int(e), int(p_), int(pat))
                self.keys.add(key)
                if len(self.T.sum[key]) > 3 and self.T.sum[key][3] != "copy":
                    self.model[ids[kc[(eb == e) & (pb == p_)], 6].astype(np.int64)] = True
        return res


def coded(D, R_, Z, c, idx=True):
    E = with_code(D, R_, Z)
    ids = E["ids"].copy()
    ids[:, 5] = ids[:, 5] + SHIFT * c
    E["ids"] = np.column_stack([ids, np.arange(len(ids))]) if idx else ids
    return E


# ---------------------------------------------------------------------------------------------------- build and fit
def run(a):
    ocb.wd_guard()
    t0 = time.time()
    tb = pickle.load(open(ocb.TPKL, "rb"))
    M, T0 = tb["M"], tb["T"]
    cal = pickle.load(open(ocb.CAL, "rb"))
    Tr = ocb.load_tracks(ocb.ROLES["train"], M.AB)
    code = Code(a.code, cal, Tr, a.prior)
    code0 = Code("none", cal, Tr, a.prior) if a.sparse == "copy" else None
    info = {"code": a.code, "prior": a.prior, "codes": code.nc, "factor quantiles 5/50/95 % per parameter over (group, code)":
            {p: np.quantile(code.fac[:, :, j], [0.05, 0.5, 0.95]).round(3).tolist() for j, p in enumerate(ocb.PN)}}
    del Tr
    # ladder radii as in combi.tables (training matched tracks' true own clusters), needed for model-computed sets
    rmed = T0.rmed
    # sparse rule "copy": the 0-bit table of the same prior form, from the same training tracks
    TB = CodeTable(PT4, M, rmed, code0) if code0 is not None else None
    TC = CodeTable(PT4, M, rmed, code, fallback=TB)
    for sample, f in ocb.ROLES["train"]:
        D = fu2.load([(sample, f)])
        mt = D["truth"][:, 0] > 0
        trm = {k: v[mt] for k, v in D.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
        Tt = ocb.load_tracks([(sample, f)], M.AB)
        assert np.array_equal(Tt["ids"][:, :3], D["ids"][:, :3].astype(np.float64))
        Tt = {k: v[mt] for k, v in Tt.items() if isinstance(v, np.ndarray) and len(v) == len(mt)}
        c = code(Tt)
        fac = code.factors(Tt, c)
        E = coded(trm, trm["truth|R"], trm["truth|Z"], c, idx=False)
        E["covdiag"] = (Tt["sbin"] * fac / M.calib[Tt["eb"]]) ** 2
        M.estimate(E, *(E[f"truth|{k}"] for k in "UVRZ"), per_track=True, cb=TC.add)
        if TB is not None:
            E0 = coded(trm, trm["truth|R"], trm["truth|Z"], np.zeros_like(c), idx=False)
            E0["covdiag"] = (Tt["sbin"] * TB.code.factors(Tt, np.zeros_like(c)) / M.calib[Tt["eb"]]) ** 2
            M.estimate(E0, *(E0[f"truth|{k}"] for k in "UVRZ"), per_track=True, cb=TB.add)
            del E0
        del D, trm, E, Tt
        gc.collect()
        log("training", sample, f, "keys", len(TC.sum), round(time.time() - t0))
    n_train = sum(1 for k, v in TC.sum.items() if k[1] >= 0 and v[0] >= 20)
    info["sets from training tracks"] = n_train
    if a.code == "none" and a.prior == "asis":
        # check: the rebuilt 0-bit table against today's
        dif = []
        for k, v in T0.sum.items():
            if len(v) > 3 or k[1] < 0:
                continue
            w = TC.sum.get(k)
            if w is None:
                dif.append(np.inf)
                continue
            dif.append(max(abs(v[0] - w[0]), float(np.max(np.abs(v[1] - w[1]) / (np.abs(v[1]).max() + 1e-30))),
                           float(np.max(np.abs(v[2] - w[2]) / (np.abs(v[2]).max() + 1e-30)))))
        info["0-bit check: largest relative difference of a training set from today's table"] = float(np.max(dif))
        info["0-bit check: today's training sets"] = sum(1 for k, v in T0.sum.items() if len(v) <= 3 and k[1] >= 0 and v[0] >= 20)
    sets = {}
    for role in ("val", "val_htt", "test", "test_htt"):
        D = fu2.load(ocb.ROLES[role])
        Zc = np.load(os.path.join(ocb.EV, CHOICE.format(role)))
        assert np.array_equal(Zc["ids"], D["ids"][:, :3].astype(np.int32))
        for k in "UVRO":
            D[f"B|{k}"], D[f"B|2|{k}"] = Zc[k], Zc["2" + k]
        D["B|Z"], D["B|2|Z"], D["B|s1"], D["B|s2"] = Zc["Z"], Zc["Z2"], Zc["s1"], Zc["s2"]
        Tt = ocb.load_tracks(ocb.ROLES[role], M.AB)
        c = code(Tt)
        n = len(c)
        out = {"ids": D["ids"][:, :3].astype(np.int32), "code": c.astype(np.int16)}
        LT = Logged(TC, n)
        tU = [D[f"truth|{k}"] for k in "UVRZ"]
        d, chi2, nc = M.estimate(coded(D, tU[2], tU[3], c), *tU, table=LT)
        out["true_d"] = d.astype(np.float32)
        keys_true, model_true = set(LT.keys), LT.model.copy()
        per_combo = []

        def fn(U, V, R_, Z, D=D, c=c):
            LT.keys, LT.model = set(), np.zeros(n, bool)
            r = M.estimate(coded(D, R_, Z, c), U, V, R_, Z, table=LT)
            per_combo.append((set(LT.keys), LT.model.copy()))
            return r
        cmb = all_options(fn, D, "B")
        chi2 = np.stack([x[1] for x in cmb]).astype(np.float64)
        nsk = np.stack([x[4] for x in cmb]).astype(np.float64)
        idx = np.argmin(chi2 + PRICE * nsk, axis=0)
        rows = np.arange(n)
        out["chain_idx"] = idx.astype(np.int8)
        out["chain_d"] = np.stack([x[0] for x in cmb]).astype(np.float32)[idx, rows]
        out["chain_O"] = np.stack([x[2] for x in cmb])[idx, rows]
        out["chain_used"] = np.stack([x[3] for x in cmb])[idx, rows]
        model_kept = np.stack([pc[1] for pc in per_combo])[idx, rows]
        base_keys = set().union(*[per_combo[i][0] for i in (0, 1, 3, 4)])        # p00, p01, p10, p11: no skips
        all_keys = set().union(*[pc[0] for pc in per_combo])
        sets[role] = {"true": keys_true, "base": base_keys, "all9": all_keys}
        out["share_true_on_model_sets"] = np.array(float(model_true[D["truth"][:, 0] > 0].mean()))
        out["share_chain_kept_on_model_sets"] = np.array(float(model_kept.mean()))
        np.savez_compressed(os.path.join(ocb.OUT, f"fit3_{a.tag}_{role}.npz"), **out)
        log(role, "done", round(time.time() - t0))
        del D, Zc, Tt, cmb
        gc.collect()
    for lab in ("true", "base", "all9"):
        u = set().union(*[sets[r][lab] for r in sets])
        info[f"sets addressed in validation and test: {lab}"] = len(u)
        info[f"of them model-computed: {lab}"] = sum(1 for k in u if len(TC.sum[k]) > 3 and TC.sum[k][3] != "copy")
        info[f"of them copied from the 0-bit table: {lab}"] = sum(1 for k in u if len(TC.sum[k]) > 3 and TC.sum[k][3] == "copy")
    info["model-computed sets made"] = TC.n_synth
    info["sparse rule"] = a.sparse
    info["sparse (bin, code) sets copied from the 0-bit table"] = TC.n_copy
    info["seconds"] = round(time.time() - t0)
    json.dump(info, open(os.path.join(ocb.OUT, f"fit3_{a.tag}_info.json"), "w"), indent=1)
    log("run", a.tag, json.dumps(info))


# ---------------------------------------------------------------------------------------------------- evaluation
def evaluate(a):
    from covbits import CLS, DEC, ETAB, PTB, boot_widths, eta_name, nd_of
    from check_slots import classes
    from pricecond import draws_of
    tb = pickle.load(open(ocb.TPKL, "rb"))
    tags = a.tags.split(",")
    tts = [ocb.load_tracks(ocb.ROLES[r], tb["M"].AB) for r in ocb.SETS[a.set]]
    Tt = {k: np.concatenate([t[k] for t in tts]) for k in tts[0]}
    ot5 = Tt["ot"][:, fitc.OT_COL]
    tru = Tt["truth"]
    est, extra = {}, {}
    for tag in tags:
        parts = [dict(np.load(os.path.join(ocb.OUT, f"fit3_{tag}_{r}.npz"))) for r in ocb.SETS[a.set]]
        ids = np.concatenate([p_["ids"] for p_ in parts])
        assert np.array_equal(ids.astype(np.float64), Tt["ids"][:, :3])
        est[f"true own clusters: {tag}"] = ot5 + np.concatenate([p_["true_d"] for p_ in parts])
        est[f"the chain's choice: {tag}"] = ot5 + np.concatenate([p_["chain_d"] for p_ in parts])
        idx = np.concatenate([p_["chain_idx"] for p_ in parts])
        if tag == "t0asis":
            # check: the rebuilt 0-bit table must give today's fits (the ceiling job's fixed-table line)
            C = [np.load(os.path.join(ocb.OUT, f"ceiling_{r}.npz")) for r in ocb.SETS[a.set]]
            for kind in ("true", "chain"):
                ref = np.concatenate([c_[f"{kind}_today_d"] for c_ in C])
                new = np.concatenate([p_[f"{kind}_d"] for p_ in parts])
                dd = np.abs(ref[:, :2] - new[:, :2]) * 1e4
                extra.setdefault("check", {})[kind] = {"share of tracks with |d0| or |z0| differing > 0.01 um from today's": float((dd.max(1) > 0.01).mean())}
        extra[tag] = {"idx": idx, "model share (true, per file)": [float(p_["share_true_on_model_sets"]) for p_ in parts],
                      "model share (chain kept, per file)": [float(p_["share_chain_kept_on_model_sets"]) for p_ in parts]}
    names = list(est)
    R = np.stack([est[nm] - tru[:, fitc.TR_COL] for nm in names], axis=2)
    R[:, 3, :] = drb.FC.wrap(R[:, 3, :])
    R = (R * fitc.SCALE[None, :, None]).astype(np.float32)
    cl = classes(tru)
    aeta, pt = np.abs(Tt["ids"][:, 4]), Tt["ids"][:, 3]
    masks = [(f"{ocb.PN[j]} {cn}", j, cl[ck]) for j in range(5) for cn, ck in CLS.items()]
    for dn, j, cn, _ in DEC:
        for lo, hi in ETAB:
            masks.append((f"{dn} | {eta_name(lo, hi)}", j, cl[CLS[cn]] & (aeta >= lo) & (aeta < hi)))
        for pn, lo, hi in PTB:
            masks.append((f"{dn} | {pn}", j, cl[CLS[cn]] & (pt >= lo) & (pt < hi)))
    masks = list({m_[0]: m_ for m_ in masks}.values())
    draws = draws_of({"sample": Tt["sample"].astype(int), "ids": Tt["ids"]}, a.boot)
    W = boot_widths(R, masks, draws)
    out = {"set": a.set, "names": names, "widths": {}, "diffs": {}}
    pairs = [(f"{k}: {t}", f"{k}: {tags[0]}") for k in ("true own clusters", "the chain's choice") for t in tags[1:]]
    for mn, (c, w, C, Wd) in W.items():
        out["widths"][mn] = {nm: {"core": float(c[i]), "core_err": float(np.nanstd(C[:, i])), "w95": float(w[i]), "w95_err": float(np.nanstd(Wd[:, i]))}
                             for i, nm in enumerate(names)}
        out["diffs"][mn] = {f"{x} || {y}": {"core": float(c[names.index(x)] - c[names.index(y)]),
                                             "core_err": float(np.nanstd(C[:, names.index(x)] - C[:, names.index(y)])),
                                             "w95": float(w[names.index(x)] - w[names.index(y)]),
                                             "w95_err": float(np.nanstd(Wd[:, names.index(x)] - Wd[:, names.index(y)]))} for x, y in pairs}
    m = tru[:, 0] > 0
    out["kept combination differs from the reference's (matched)"] = {t: float((extra[t]["idx"] != extra[tags[0]]["idx"])[m].mean()) for t in tags[1:]}
    out["model-computed shares"] = {t: {k: v for k, v in extra[t].items() if k != "idx"} for t in tags}
    out["0-bit check against today's fits"] = extra.get("check")
    name = a.name or a.set
    json.dump(out, open(os.path.join(ocb.OUT, f"eval3_{name}.json"), "w"), indent=1)
    L = [f"### Code in the table address, {a.set} files", "", "| line | " + " | ".join(d[0] for d in DEC) + " |", "|---|" + "---|" * len(DEC)]
    for nm in names:
        L.append(f"| {nm} | " + " | ".join(f"{out['widths'][f'{ocb.PN[j]} {cn}'][nm][kd]:.{nd_of(dn)}f} ± {out['widths'][f'{ocb.PN[j]} {cn}'][nm][kd + '_err']:.{nd_of(dn)}f}"
                                           for dn, j, cn, kd in DEC) + " |")
    L += ["", "| line − reference | " + " | ".join(d[0] for d in DEC) + " |", "|---|" + "---|" * len(DEC)]
    for x, y in pairs:
        pk = f"{x} || {y}"
        L.append(f"| {x} − {y.split(': ')[1]} | " + " | ".join(f"{out['diffs'][f'{ocb.PN[j]} {cn}'][pk][kd]:+.{nd_of(dn)}f} ± {out['diffs'][f'{ocb.PN[j]} {cn}'][pk][kd + '_err']:.{nd_of(dn)}f}"
                                                         for dn, j, cn, kd in DEC) + " |")
    subs = [eta_name(lo, hi) for lo, hi in ETAB] + [p_[0] for p_ in PTB]
    for x, y in pairs:
        pk = f"{x} || {y}"
        L += ["", f"**{x} − {y.split(': ')[1]}, by |η| and pT**", "", "| column | " + " | ".join(subs) + " |", "|---|" + "---|" * len(subs)]
        for dn, j, cn, kd in DEC:
            L.append(f"| {dn} | " + " | ".join(f"{out['diffs'][f'{dn} | {s}'][pk][kd]:+.{nd_of(dn)}f} ± {out['diffs'][f'{dn} | {s}'][pk][kd + '_err']:.{nd_of(dn)}f}" for s in subs) + " |")
    L += ["", f"Kept combination differs from the reference: {json.dumps(out['kept combination differs from the reference\'s (matched)'])}",
          f"Model-computed shares: {json.dumps(out['model-computed shares'])}", ""]
    L.append(f"0-bit check against today's fits: {json.dumps(out['0-bit check against today\'s fits'])}")
    open(os.path.join(ocb.OUT, f"eval3_{name}.md"), "w").write("\n".join(L))
    log("eval3", a.set, "written")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("--code")
    ap.add_argument("--tag")
    ap.add_argument("--prior", default="asis", choices=["asis", "corr", "corrlvl"])
    ap.add_argument("--sparse", default="model", choices=["model", "copy"],
                    help="sparse (bin, code) sets: model-computed with the code's prior (fu3 rule) or the 0-bit training set")
    ap.add_argument("--set")
    ap.add_argument("--tags")
    ap.add_argument("--name", default="")
    ap.add_argument("--boot", type=int, default=200)
    a = ap.parse_args()
    {"run": run, "eval": evaluate}[a.cmd](a)


if __name__ == "__main__":
    main()
