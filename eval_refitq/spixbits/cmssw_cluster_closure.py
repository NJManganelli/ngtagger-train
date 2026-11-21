"""The in-job cluster closure of the CMSSW output emulator (doc-archive/four-variant-embedding/PLAN.md section 4,
cluster level, in-job, with Round 2 amendment 3 and the decision of 2026-11-21): a study-tier nano made with the
emulator's TEST-ONLY integer tables (smartPixelsNanoParams(process, quantTestOutputs=True)) against emulate.py run on
the same file's stored cluster values. Every integer output must be identical for every cluster (material).

  python cmssw_cluster_closure.py <study-tier nano> [--nev N] [--out result.json] [--defect NAME]

--defect plants a defect on the Python side (section 4, "planted defects that must fail the closure"): facing_flipped,
residual_negated, one_draw_per_event, hash_key_moved (the hash of localX one float32 step away, as a hash not at the
stored value), cap_off, angles_swapped, range_from_quantized (the link's z side from the quantized position). The
closure must then fail.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import awkward as ak
import numpy as np

SCEN = {"truncfloat": "network_float", "trunc4744": "up_y_7b", "trunc4444": "alloc_4444"}
FIELDS = ("sent", "tx", "ty", "link", "rangeGroup", "signA", "signB", "classT", "drawPos", "exactCell", "ixLocalX",
          "iyLocalY", "codeAlpha", "codeBeta", "flagAlpha", "flagBeta")


DEFECTS = ("facing_flipped", "residual_negated", "one_draw_per_event", "hash_key_moved", "cap_off", "angles_swapped",
           "range_from_quantized")


def plant(EM, S, B, ctx, A, defect, spec):
    """B with a planted defect (see the module doc)."""
    if defect == "hash_key_moved":
        K = dict(ctx["K"])
        K["localX"] = np.nextafter(K["localX"].astype(np.float32), np.float32(np.inf))
        Bh = EM.base(dict(ctx, K=K), S.geo, A, S.net, S.links, S.LT)
        B = dict(B)
        for k in ("hash", "phase_x", "phase_y", "sent", "sent_pt", "draw_row", "net_A", "net_B"):
            B[k] = Bh[k]
    elif defect == "cap_off":
        B = dict(B, sent_pt=np.ones(len(B["sent_pt"]), bool))
    elif defect == "angles_swapped":
        B = dict(B, net_A=B["net_B"], net_B=B["net_A"])
    elif defect == "range_from_quantized" and spec.get("step_x_um"):
        m = np.maximum(ctx["K"]["mi"], 0)
        qy = EM.quantize_position(B["y"], B["y0"], spec["step_x_um"] * 1e-4, B["phase_y"])
        import awkward as ak
        J = S.AR.SPN.cluster_columns(A, ["ring", "globalZ"], disc_scope="all")
        gz = ak.to_numpy(ak.flatten(J["globalZ"])) + (qy - B["y"]) * S.geo["ey"][m, 2]
        link = S.links.code(ctx["K"]["mi"], ak.to_numpy(ak.flatten(J["ring"])), gz)
        pool, sA, sB = S.LT.link_index(link)
        B = dict(B, link=link, pool=pool, sA=sA, sB=sB)
    return B


def python_outputs(EM, S, B, ctx, spec):
    """The integer outputs emulate.py implies, per cluster, in the cluster table's order."""
    K = ctx["K"]
    m = np.maximum(K["mi"], 0)
    hw, hl = S.geo["hw"][m], S.geo["hl"][m]
    x, y = B["x"], B["y"]
    o = {"sent": B["sent_pt"].astype(np.int64),
         "tx": np.clip(np.floor((x + hw) / EM.SUBAREA_CM), 0, 63).astype(np.int64),
         "ty": np.clip(np.floor((y + hl) / EM.SUBAREA_CM), 0, 63).astype(np.int64),
         "link": B["link"].astype(np.int64), "rangeGroup": B["pool"].astype(np.int64),
         "signA": np.where(B["sA"] < 0, -1, 1), "signB": np.where(B["sB"] < 0, -1, 1),
         "classT": B["class_T"].astype(np.int64), "exactCell": B["exact_cell"].astype(np.int64)}
    inv = np.empty_like(S.net.order)
    inv[S.net.order] = np.arange(len(S.net.order))
    o["drawPos"] = np.where(B["draw_row"] >= 0, inv[np.maximum(B["draw_row"], 0)], -1)
    for col, v, v0, ph, step in (("ixLocalX", x, B["x0"], B["phase_x"], spec.get("step_y_um")),
                                 ("iyLocalY", y, B["y0"], B["phase_y"], spec.get("step_x_um"))):
        o[col] = np.floor((v - v0) / (step * 1e-4) - ph).astype(np.int64) if step else np.zeros(len(v), np.int64)
    # angle codes, in the link frame of the cluster's range group, for the angles the cluster has
    for out, flag_out, a, v, has, bits, s in (("codeBeta", "flagBeta", "A", B["net_A"], B["net_hasA"], spec.get("bits_alpha"), B["sA"]),
                                              ("codeAlpha", "flagAlpha", "B", B["net_B"], B["net_hasB"], spec.get("bits_beta"), B["sB"])):
        code, flag = np.zeros(len(v), np.int64), np.zeros(len(v), np.int64)
        if bits:
            r = S.LT.range[a][B["pool"]]
            lo, hi = np.where(s > 0, r[:, 0], -r[:, 1]), np.where(s > 0, r[:, 1], -r[:, 0])
            n = 2 ** int(bits) - 2
            st = (hi - lo) / n
            with np.errstate(invalid="ignore"):
                c = np.where(v < lo, -1, np.where(v >= hi, n, np.floor((v - lo) / st)))
                f = np.where(v < lo, -1, np.where(v >= hi, 1, 0))
            code = np.where(has, c, 0).astype(np.int64)
            flag = np.where(has, f, 0).astype(np.int64)
        o[out], o[flag_out] = code, flag
    return o


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("nano")
    ap.add_argument("--nev", type=int, default=None)
    ap.add_argument("--out", default="")
    ap.add_argument("--defect", default="", choices=("",) + DEFECTS)
    a = ap.parse_args()
    import uproot
    import heads as HD
    import run_scan as RS
    import study as ST
    ST.CM.set_collection("prompt")
    HD.expect_collection("prompt")
    S = RS.Study()
    EM, AR, CM = S.EM, S.AR, S.CM
    S.links.flip_facing = a.defect == "facing_flipped"
    reg = json.load(open(Path(__file__).resolve().parent / "arms.json"))
    specs = {x["name"]: x["spec"] for x in reg["arms"]}
    path = a.nano
    keys = AR.OP._keys(path)
    br = list(dict.fromkeys(AR.branches(path) + ["run", "luminosityBlock", "event"]
                            + AR.SPN.cluster_branches(keys, list(EM.EXTRA_CLUSTER_COLS), disc_scope="all")))
    tf = uproot.open(path)["Events"]
    tnames = {q: f"L1TSmartPixelsClusterOut{q[:1].upper()}{q[1:]}" for q in SCEN}
    res = {q: {"clusters": 0, "mismatch": {f: 0 for f in FIELDS}, "examples": []} for q in SCEN}
    nev = 0
    for start, A in CM.iterate(path, br, chunk=10, nev=a.nev):
        ctx = AR.prepare(A, S.geo)
        B = EM.base(ctx, S.geo, A, S.net, S.links, S.LT,
                    defect=a.defect if a.defect in ("residual_negated", "one_draw_per_event") else "")
        K = ctx["K"]
        n_ev = len(A["event"])
        nev += n_ev
        for q, key in SCEN.items():
            T = tf.arrays([f"{tnames[q]}_{f}" for f in FIELDS + ("detId", "idxInDet")], entry_start=start,
                          entry_stop=start + n_ev)
            got = {f: ak.to_numpy(ak.flatten(T[f"{tnames[q]}_{f}"])).astype(np.int64) for f in FIELDS + ("detId", "idxInDet")}
            assert len(got["detId"]) == len(K["detId"]) and np.array_equal(got["detId"], K["detId"].astype(np.int64)), \
                "the TEST-ONLY table is not aligned with the cluster table"
            want = python_outputs(EM, S, plant(EM, S, B, ctx, A, a.defect, specs[key]), ctx, specs[key])
            r = res[q]
            r["clusters"] += len(K["detId"])
            for f in FIELDS:
                bad = got[f] != want[f]
                r["mismatch"][f] += int(bad.sum())
                for i in np.flatnonzero(bad)[:3]:
                    if len(r["examples"]) < 20:
                        r["examples"].append({"entry": int(start), "cluster": int(i), "field": f, "cmssw": int(got[f][i]),
                                              "python": int(want[f][i])})
    ok = all(v == 0 for r in res.values() for v in r["mismatch"].values()) and all(r["clusters"] > 0 for r in res.values())
    out = {"nano": path, "events": nev, "defect": a.defect, "scenarios": res, "verdict": "PASS (100 % identical)" if ok else "FAIL"}
    print(json.dumps(out, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=1))
    return 0 if ok else 1


if __name__ == "__main__":
    os.environ.setdefault("SPIXBITS_EXT_VERSION", "p2")
    sys.exit(main())
