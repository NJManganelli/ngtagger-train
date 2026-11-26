"""Phase 4 closure (PLAN.md phase-4 addendum): the _OTBRGBL records against the end-state evaluations.

Prompt, per file of validation TTbar 8, test TTbar 9, 10, H->tautau 1-5: the recorded tracks against the end state's
final records (final_p2c_cap8_qxf2_n50_*) array for array; then per group the end state's evaluation recomputed with
the recorded tracks in place of the final records (evaluate.py's own functions, the same references and particle
set) against eval_p2c_cap8_qxf2_hyb4_hyb4m_<group>.json.
Displaced: the recorded tracks against point (a)'s field-corrected records (drec_p3waF_n50_*), array for array; then
point (a)'s combined efficiency, fakes, duplicates and the pooled resolutions recomputed from the recorded tracks
against deval_p3waF_<group>.json.
  python -B p4closure.py   -> out/rec_OTBRGBL/closure.json
"""
from __future__ import annotations

import json
import os

import numpy as np

import otcommon as C
import evaluate as EV
import dchain as DC
import dchain_eval as DE

R_ = os.path.join(C.OUT, "rec_OTBRGBL")
PAR = ("rinv", "phi0", "tanl", "z0")
GROUPS = ("val", "test", "test_htt")


def prompt_arrays(s, f):
    r = np.load(os.path.join(R_, f"prompt_{s}_f{f:02d}.npz"))
    t = np.load(os.path.join(R_, f"prompt_truth_{s}_f{f:02d}.npz"))
    fin = np.load(os.path.join(C.OUT, f"final_p2c_cap8_qxf2_n50_{s}_f{f:02d}.npz"), allow_pickle=True)
    par = np.column_stack([r[k] for k in PAR])
    checks = {"n": [len(r["ev_index"]), len(fin["n50_ev"])],
              "ev": bool(np.array_equal(r["ev_index"], fin["n50_ev"])),
              "tp": bool(np.array_equal(t["tp_index"], fin["n50_tp"])),
              "params": bool(np.array_equal(par, fin["n50_params"])),
              "nstub": bool(np.array_equal(r["nstub"], fin["n50_nstub"])),
              "chi2ndf": bool(np.array_equal(r["chi2ndf"], fin["n50_chi2ndf"].astype(np.float32))),
              "seed_type": bool(np.array_equal(r["seed_type"], fin["n50_seed"]))}
    return checks, {"ev": r["ev_index"].astype(np.int64), "tp": t["tp_index"].astype(np.int64), "par": par,
                    "nstub": r["nstub"].astype(float), "chi": r["chi2ndf"].astype(float)}


def prompt_group(g, rec):
    os.environ["OTF_EMU_REFS"] = "hyb4,hyb4m"
    import importlib
    importlib.reload(EV)
    P, R, nev = EV.load_group(g, [50])
    off, parts = 0, []
    for (s, f), x in zip(C.ROLES[g], rec):
        y = dict(x)
        y["ev"] = y["ev"] + off
        parts.append(y)
        off += int(np.load(os.path.join(C.OUT, f"final_p2c_cap8_qxf2_n50_{s}_f{f:02d}.npz"), allow_pickle=True)["nev"][0])
    R["n50"] = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    BM, sgn = {}, {}
    base = {}
    for k in R:
        base[k], BM[k] = EV.summarize(P, R[k], nev, np.ones(nev), 1.0)
        m = (BM[k] >= 0) & P["prompt"]
        sgn[k] = float(np.sign(np.median(R[k]["par"][BM[k][m], 0] * P["q"][m])))
    both = P["prompt"].copy()
    for k in R:
        both &= BM[k] >= 0
    r = EV.residuals(R["n50"], P, both, BM["n50"][both], sgn["n50"])
    w = [EV.weighted_widths(r[:, i], np.ones(int(both.sum()))) for i in range(4)]
    ref = json.load(open(os.path.join(C.OUT, f"eval_p2c_cap8_qxf2_hyb4_hyb4m_{g}.json")))["table"]["n50"]
    out = {}
    for m in ("eff", "fakes_per_event", "dups_per_event"):
        out[m] = [base["n50"][m], ref[m][0], base["n50"][m] == ref[m][0]]
    for i, p in enumerate(PAR):
        for j, wn in enumerate(("core", "w95")):
            v, rv = float(w[i][j]), ref[f"{p}_{wn}_both"][0]
            out[f"{p}_{wn}"] = [v, rv, v == rv]
    return out


def disp_file(s, f):
    r = np.load(os.path.join(R_, f"displaced_{s}_f{f:02d}.npz"))
    t = np.load(os.path.join(R_, f"displaced_truth_{s}_f{f:02d}.npz"))
    ref = np.load(os.path.join(C.OUT, f"drec_p3waF_n50_{s}_f{f:02d}.npz"))
    par = np.column_stack([r[k] for k in ("rinv", "phi0", "d0", "tanl", "z0")])
    checks = {"n": [len(r["ev_index"]), len(ref["d_ev"])],
              "ev": bool(np.array_equal(r["ev_index"], ref["d_ev"])),
              "tp": bool(np.array_equal(t["tp_index"], ref["d_tp"])),
              "params": bool(np.array_equal(par.astype(ref["d_par"].dtype), ref["d_par"])),
              "stubs": bool(np.array_equal(r["stub_index"], ref["d_rows"][:, 3:]))}
    P = DC.particle_table(s, f)
    nev = len(DC.load_dseeds(s, f)["counts"])
    pmask = DC.displaced_particle(P, True)
    tp_all = np.r_[ref["p_tp"], t["tp_index"]].astype(np.int64)
    ev_all = np.r_[ref["p_ev"], r["ev_index"]].astype(np.int64)
    m, _ = DE.metrics(P, tp_all, ev_all, nev, pmask, np.abs(P["p_d0"]))
    rows = DE.residual_rows(P, r["ev_index"], t["tp_index"].astype(np.int64), par, pmask)
    hyb = DE.residual_rows(P, ref["e_ev"], ref["e_tp"], ref["e_par"], pmask)
    both = sorted(set(rows) & set(hyb))
    return checks, m, nev, [rows[k] for k in both]


def main():
    out = {"prompt": {}, "displaced": {}}
    for g in GROUPS:
        rec, files = [], {}
        for s, f in C.ROLES[g]:
            ch, x = prompt_arrays(s, f)
            files[f"{s} {f}"] = ch
            rec.append(x)
        out["prompt"][g] = {"files": files, "evaluation": prompt_group(g, rec)}
        files, ms, nevs, pooled = {}, [], [], []
        for s, f in C.ROLES[g]:
            ch, m, nev, rows = disp_file(s, f)
            files[f"{s} {f}"] = ch
            ms.append(m)
            nevs.append(nev)
            pooled += rows
        nevs = np.array(nevs)
        comb = {k: float(np.sum([m[k] * n for m, n in zip(ms, nevs)]) / nevs.sum())
                for k in ("fakes_per_event", "dups_per_event", "tracks_per_event")}
        comb["eff_displaced"] = float(np.sum([m["eff_displaced"] * m["n_displaced_particles"] for m in ms])
                                      / max(1, np.sum([m["n_displaced_particles"] for m in ms])))
        ref = json.load(open(os.path.join(C.OUT, f"deval_p3waF_{g}.json")))["n50"]
        rc = ref["combined"]["this_chain"]
        ev_ = {k: [comb[k], rc[k], abs(comb[k] - rc[k]) < 1e-12] for k in ("eff_displaced", "fakes_per_event",
                                                                          "dups_per_event", "tracks_per_event")}
        wr = DE.widths(pooled)
        rr = ref["resolution_displaced_both_found"]["this chain (displaced-seed tracks)"]
        for p in ("rinv", "d0", "z0"):
            for wn in ("core", "w95"):
                ev_[f"{p}_{wn}"] = [wr[p][wn], rr[p][wn], abs(wr[p][wn] - rr[p][wn]) < 1e-12]
        out["displaced"][g] = {"files": files, "evaluation": ev_}
    json.dump(out, open(os.path.join(R_, "closure.json"), "w"), indent=1)
    allok = True
    for chain in ("prompt", "displaced"):
        for g in GROUPS:
            for fk, ch in out[chain][g]["files"].items():
                ok = all(v for k, v in ch.items() if k != "n") and ch["n"][0] == ch["n"][1]
                allok &= ok
                print(chain, g, fk, "tracks", ch["n"][0], "identical" if ok else f"DIFFERENT {ch}")
            for k, v in out[chain][g]["evaluation"].items():
                allok &= bool(v[2])
                print(f"   {chain} {g} {k:16s} recorded {v[0]:.6g}  evaluation {v[1]:.6g}  {'equal' if v[2] else 'DIFFERENT'}")
    print("CLOSURE", "EXACT" if allok else "FAILED")


if __name__ == "__main__":
    main()
