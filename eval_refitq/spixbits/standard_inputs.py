"""Per-track inputs of the standard track MVAs with the confirmed list that the track caches lack
(doc-archive/track-mvas-unattached-clusters/PLAN.md, "Standard track MVAs: retraining with the confirmed inputs"),
prompt collection, one study-tier file per call. Joined to the caches by (run, lumi, event, track) of the SAME file.

From the nano (CMSSW's own values):
  ps_cross, ps_att   per surface IL1-IL4, ID1-ID4: a crossing record of the track / an accepted one (refit-hit table)
  ps_schi2      per surface and dimension (x, y, cotAlpha, cotBeta): chi2Inc * sign(pull) of the accepted record,
                i.e. sign(r) r^2 / Sv; SENTINEL where nothing is attached or the dimension was not applied (pull 0)
  tot           the track table's chi2 totals (x, y, alpha, beta); lr_tot the per-hit values summed left to right
From the Python replay of the refit v3 ("implemented now" arm), which the nano lacks:
  lnsv_dim      per dimension the sum over the accepted updates of ln(Sv / sigma^2), from kf_update's own covariance
                arithmetic, recorded by wrappers around arms._apply (the replay is not edited); lndet_sum, the sum of
                ln det C before minus after each step, is its closure (a scalar update multiplies det C by sigma^2 / Sv)
nano_*, replay_*: for the checks (links, counts, d0, the replay's per-surface values and 38 inputs); replay_cross, the
replay's geometric crossings of every track, also for the second version of the crossed flags (tracks without an
attached cluster, which have no crossing record in the nano).
Truth screen: heads.refuse_truth on the 38 inputs' branches, and the titles of the nano columns of the new inputs.

  SPIXBITS_EXT_VERSION=p2x [WPC_CANON=... SPIXBITS_EXT_ROOT=... SPIXBITS_CUT_FILE=...] \\
    python standard_inputs.py --scen AAAA --files 5 7 [--nev 5] --out DIR
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import ext_scan as XS          # noqa: E402  (the replay first: its `common` must be the one the replay modules see)
import run_scan as RS          # noqa: E402
from ngtagger.train import trackmva as TM   # noqa: E402

SURF = (1, 2, 3, 4, 11, 12, 13, 14)
DIMS = ("X", "Y", "Alpha", "Beta")
SENTINEL = -1.0e9              # below every valid value of every input (signed chi2 >= -2e6, the update gate)
HIT, LINK = "L1TSmartPixelsRefitHit", "L1TSmartPixelsTrackCluster"
EXTRA_NANO = (["L1TSmartPixelsTrack_" + c for c in ("spixChi2IncXTot", "spixChi2IncYTot", "spixChi2IncAlphaTot",
                                                     "spixChi2IncBetaTot", "spixLayerHitMask", "spixNCrossings",
                                                     "spixNAcceptedHits")]
              + [f"{HIT}_{c}" for c in ("trackIdx", "layer", "hitAccepted", "chi2IncX", "chi2IncY", "chi2IncAlpha",
                                        "chi2IncBeta", "pullX", "pullY", "pullAlpha", "pullBeta")]
              + [f"{LINK}_trackIdx", f"{LINK}_clusterIdx", "L1TSmartPixelsCluster_surface"])
NANO_MIRRORED = [b for b in EXTRA_NANO if not b.startswith(LINK) and "Cluster_" not in b]
_STASH = {}


def install_wrappers(AR):
    """Per visit step and update dimension ln(Sv / sigma^2), the residual's sign and whether the update was applied,
    recorded around arms._apply; also ln det C before minus after the step, the closure of the per-dimension values."""
    E = AR.E
    if getattr(AR, "_standard_inputs_wrapped", False):
        return
    init0, kf0, apply0 = AR.State.__init__, E.kf_update, AR._apply

    def init(self, *a, **k):
        init0(self, *a, **k)
        n, ns = self.rec["mi"].shape
        self.rec["lnsv"] = np.zeros((n, ns, 4))
        self.rec["lndet"] = np.zeros((n, ns))
        self.rec["psign"] = np.zeros((n, ns, 4))
        self.rec["applied"] = np.zeros((n, ns, 4), bool)

    def kf(a, C, t, J, h0, meas, sig, use_dim, *args, **kw):
        Cb = C[t].copy()
        pull, chi2, applied = kf0(a, C, t, J, h0, meas, sig, use_dim, *args, **kw)
        Jz = J.copy()                                    # kf_update's guard on the Jacobian, then its covariance updates
        bad = ~np.isfinite(Jz).all(1) | (np.abs(np.nan_to_num(Jz, nan=np.inf)) > E.ORP.JACOBIAN_MAX_ABS).any(1)
        Jz[np.repeat(bad[:, None, :], 4, 1)] = 0.0
        lnsv = np.zeros((len(t), 4))
        for k in range(4):
            H = Jz[:, k, :]
            v = np.einsum("nij,nj->ni", Cb, H)
            S = (H * v).sum(1) + sig[:, k] ** 2
            m = applied[:, k]
            lnsv[m, k] = np.log(S[m] / sig[m, k] ** 2)
            Cb[m] -= (v[m] / S[m, None])[:, :, None] * v[m][:, None, :]
        _STASH.update(pull=pull, applied=applied, lnsv=lnsv)
        return pull, chi2, applied

    def apply(arm, st, j, t, *rest):
        if not len(t):
            return apply0(arm, st, j, t, *rest)
        ld0 = np.linalg.slogdet(st.C[t])[1]
        _STASH.clear()
        apply0(arm, st, j, t, *rest)
        if _STASH:
            st.rec["lndet"][t, j] = ld0 - np.linalg.slogdet(st.C[t])[1]
            st.rec["lnsv"][t, j] = _STASH["lnsv"]
            st.rec["psign"][t, j] = np.sign(np.nan_to_num(_STASH["pull"]))
            st.rec["applied"][t, j] = _STASH["applied"]
            _STASH.clear()

    AR.State.__init__, E.kf_update, AR._apply = init, kf, apply
    AR._standard_inputs_wrapped = True


def unit(S, reg, f, scen, nev=None):
    import awkward as ak
    import uproot
    import heads as HD
    ST, AR, CM = S.ST, S.AR, S.CM
    path = XS.input_path(scen, f)
    HD.refuse_truth(path)
    with uproot.open(str(path)) as fh:
        t = fh["Events"]
        marked = [b for b in NANO_MIRRORED if TM.TRUTH_MARK in (t[CM.file_branch(b)].title or "")]
    if marked:
        raise ValueError(f"{path}: columns marked {TM.TRUTH_MARK!r} among the new inputs' nano columns: {marked}")
    cfg = CM.producer_config(path)
    assert CM.mask_of(cfg) == scen
    S.cfg = cfg
    tools = ST.tools(cfg)
    spec = {a["name"]: a["spec"] for a in reg["arms"]}[XS.BASE]
    arm = RS.build_arm(AR, cfg, XS.BASE, spec)
    assert not arm.rr, "reject-and-refit would replace the recorded steps"
    keys = AR.OP._keys(str(path))
    br = list(dict.fromkeys(AR.branches(path) + HD.nano_branches(keys) + ["run", "luminosityBlock", "event"] + EXTRA_NANO))
    rows = []
    for start, A in CM.iterate(path, br, chunk=10, nev=nev):
        ctx = AR.prepare(A, S.geo)
        n = ctx["ntrk"]
        kpt = CM.pt_constant(ctx)
        Ts = HD.stored_columns(A)
        out = AR.run_arm(ctx, S.geo, cfg, scen, arm, tools)
        ev = ctx["tev"]
        toff = np.concatenate([[0], np.cumsum(ctx["T"]["_n"])])
        xs, _ = HD.matrix(Ts)
        X, names = HD.matrix(HD.replay_columns(S, ctx, out, Ts, kpt, cfg, alpha_sent=True))
        rec = out["rec"]
        acc = rec["acc"] & out["refit"][:, None]
        chi2 = np.where(acc[:, :, None], HD.round_mantissa(rec["chi2"].ravel()).reshape(rec["chi2"].shape), 0.0)
        surf = rec["surface"]
        rows_ = np.arange(n)
        r_att = np.stack([(acc & (surf == s)).sum(1) for s in SURF], 1).astype(np.int16)
        r_schi2 = np.full((n, len(SURF), 4), SENTINEL)
        for k, s in enumerate(SURF):
            m = acc & (surf == s)
            j = np.argmax(m, 1)
            ok = m.any(1)[:, None] & rec["applied"][rows_, j]
            r_schi2[:, k] = np.where(ok, rec["psign"][rows_, j] * chi2[rows_, j], SENTINEL)
        # the nano: per-crossing records (inputs), links (check), track table (beta total, checks)
        nano = lambda c: ak.to_numpy(ak.flatten(A["L1TSmartPixelsTrack_" + c])).astype(np.float64)   # noqa: E731
        hflat = lambda c: ak.to_numpy(ak.flatten(A[f"{HIT}_{c}"]))                                  # noqa: E731
        hev = np.repeat(np.arange(len(A)), ak.to_numpy(ak.num(A[f"{HIT}_trackIdx"])))
        ht = toff[hev] + hflat("trackIdx").astype(np.int64)
        hl, ha = hflat("layer").astype(np.int64), hflat("hitAccepted").astype(bool)
        n_cross, n_att = np.zeros((n, len(SURF)), np.int16), np.zeros((n, len(SURF)), np.int16)
        n_schi2 = np.full((n, len(SURF), 4), SENTINEL)
        lr_tot = np.zeros((n, 4), np.float32)
        for d, c in enumerate(DIMS):                  # left to right over the records, in float32
            np.add.at(lr_tot[:, d], ht[ha], hflat(f"chi2Inc{c}")[ha].astype(np.float32))
        for k, s in enumerate(SURF):
            m = hl == s
            np.add.at(n_cross[:, k], ht[m], 1)
            np.add.at(n_att[:, k], ht[m & ha], 1)
            ma = np.flatnonzero(m & ha)
            for d, c in enumerate(DIMS):
                pl = hflat(f"pull{c}")[ma]
                n_schi2[ht[ma], k, d] = np.where(pl != 0, hflat(f"chi2Inc{c}")[ma].astype(np.float64) * np.sign(pl), SENTINEL)
        lev = np.repeat(np.arange(len(A)), ak.to_numpy(ak.num(A[f"{LINK}_trackIdx"])))
        coff = np.concatenate([[0], np.cumsum(ak.to_numpy(ak.num(A["L1TSmartPixelsCluster_surface"])))])
        lsurf = ak.to_numpy(ak.flatten(A["L1TSmartPixelsCluster_surface"]))[coff[lev] + ak.to_numpy(ak.flatten(A[f"{LINK}_clusterIdx"]))]
        ltrk = toff[lev] + ak.to_numpy(ak.flatten(A[f"{LINK}_trackIdx"])).astype(np.int64)
        rows.append({
            "run": np.asarray(A["run"])[ev].astype(np.int64), "lumi": np.asarray(A["luminosityBlock"])[ev].astype(np.int64),
            "event": np.asarray(A["event"])[ev].astype(np.int64), "track": (np.arange(n) - toff[ev]).astype(np.int32),
            "entry": (start + ev).astype(np.int32),
            "ps_cross": n_cross > 0, "ps_att": n_att > 0, "ps_schi2": n_schi2,
            "tot": np.stack([nano(f"spixChi2Inc{c}Tot") for c in DIMS], 1), "lr_tot": lr_tot.astype(np.float64),
            "nano_ncross": n_cross, "nano_natt": n_att,
            "nano_link": np.stack([np.bincount(ltrk[lsurf == s], minlength=n) for s in SURF], 1).astype(np.int16),
            "nano_nacc": nano("spixNAcceptedHits").astype(np.int64), "nano_ncross_tot": nano("spixNCrossings").astype(np.int64),
            "nano_mask": nano("spixLayerHitMask").astype(np.int64), "nano_refit": Ts["r_spixRefitPerformed"] > 0,
            "nano_d0": Ts["r_d0"], "nano_inputs": xs[:, 13:],
            "lnsv_dim": np.where(acc[:, :, None], rec["lnsv"], 0.0).sum(1), "lndet_sum": np.where(acc, rec["lndet"], 0.0).sum(1),
            "replay_d0": out["a"][:, 4], "replay_refit": out["refit"], "replay_natt": r_att, "replay_schi2": r_schi2,
            "replay_cross": np.stack([(rec["visited"] & (surf == s)).any(1) for s in SURF], 1),
            "replay_inputs": X[:, 13:]})
    out = {k: np.concatenate([r[k] for r in rows]) for k in rows[0]}
    out["input_names"] = np.array(names[13:])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", required=True)
    ap.add_argument("--files", nargs="+", type=int, required=True)
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    XS.use_collection()
    S = RS.Study()
    install_wrappers(S.AR)
    reg = json.load(open(XS.out_root() / "arms.json"))          # the frozen registry, read only
    os.makedirs(a.out, exist_ok=True)
    for f in a.files:
        assert f not in (4, 6), "TTbar files 4 and 6 are never read"
        p = Path(a.out) / f"{a.scen}_f{f:03d}{'_dry' if a.nev else ''}.npz"
        if p.exists():
            continue
        t0 = time.time()
        R = unit(S, reg, f, a.scen, a.nev)
        np.savez_compressed(str(p) + ".tmp.npz", **R)
        os.replace(str(p) + ".tmp.npz", p)
        print(time.strftime("%H:%M:%S"), a.scen, f, len(R["run"]), "tracks", f"{time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
