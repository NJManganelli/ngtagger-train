"""Two-FPGA layout study, items 2-5 (TWO_FPGA_LAYOUT.md): ownership rules, overlap widths, duplicated stubs,
stub routing from the DTC boards, seeds per FPGA. Reads out/ov_ttbar_f{08,09,10}.npz and the nano's DTC copies.

  python -B analysis.py            -> out/analysis.json (and printed tables)
"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

OT = "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl"
sys.path.insert(0, OT)
import otcommon as C  # noqa: E402
import geom as G  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FILES = (8, 9, 10)
RREFS = (25.0, 40.0, 55.0, 70.0, 90.0, 110.0)
LAYER_R = {1: 24.9, 2: 37.2, 3: 52.3, 4: 68.8, 5: 86.0, 6: 108.3}
Z0MAX = np.array([15.0, 22.5, 22.5, 22.5, 15.0, 15.0, 15.0, 15.0])   # by prompt seed type (PLAN.md section 2)
EPS = (0.0, 1e-5, 1e-4, 1e-3)
CLK = {"360": 162, "240": 108}


def load(f):
    z = np.load(os.path.join(OUT, f"ov_ttbar_f{f:02d}.npz"))
    return {k: z[k] for k in z.files if k != "H" and not k.startswith("stub_")}


def rules(S, b=0.0):
    """Owner sign (+1 / -1) per seed for every rule."""
    out = {}
    for rr in RREFS:
        zr = G.z_at_r(rr, S["s_z0"].astype(np.float64), S["s_t"].astype(np.float64), S["s_rinv"].astype(np.float64))
        out[f"T{int(rr)}"] = np.where(zr >= b, 1, -1).astype(np.int8)
    out["Tinf"] = np.where(S["s_t"] >= 0, 1, -1).astype(np.int8)
    out["Iz"] = np.where(S["s_z_in"] >= 0, 1, -1).astype(np.int8)
    out["Inat"] = np.where(S["s_n_in"] >= 0, 1, -1).astype(np.int8)
    return out


def items(S, wkey):
    """Needed barrel items per seed: (seed index, layer, lo, hi). wkey: 'wv5', 'wv4', 'stubs' (seed stubs only),
    'cands' (seed stubs + the tag-5 candidates found)."""
    n = len(S["s_ev"])
    idx = [np.arange(n), np.arange(n)]
    L = [S["s_l_in"].astype(np.int64), S["s_l_out"].astype(np.int64)]
    lo = [S["s_z_in"], S["s_z_out"]]
    hi = [S["s_z_in"], S["s_z_out"]]
    if wkey in ("wv5", "wv4"):
        w = S[f"x_{wkey}"]
        idx.append(S["x_seed_idx"].astype(np.int64)); L.append(S["x_layer"].astype(np.int64))
        lo.append(S["x_zc"] - w); hi.append(S["x_zc"] + w)
    elif wkey == "cands":
        m = S["c_barrel"]
        idx.append(S["c_seed_idx"][m].astype(np.int64))
        L.append(S["x_layer"][np.maximum(S["c_x_bar"][m], 0)].astype(np.int64))
        lo.append(S["c_z"][m]); hi.append(S["c_z"][m])
    idx, L, lo, hi = (np.concatenate(x) for x in (idx, L, lo, hi))
    keep = L <= 6
    return idx[keep], L[keep], lo[keep].astype(np.float64), hi[keep].astype(np.float64)


def seed_reach(S, owner, it):
    """Per seed and barrel layer: how far its needed stubs reach across z = 0 toward the other half (cm; -inf none)."""
    idx, L, lo, hi = it
    reach = np.where(owner[idx] > 0, -lo, hi)
    R = np.full((len(owner), 7), -np.inf, np.float32)
    np.maximum.at(R, (idx, L), reach.astype(np.float32))
    return R


def widths(R, owner):
    """Per layer and direction (FPGA+ reaching down, FPGA- reaching up): width at seed loss <= eps."""
    out = {}
    for d, sgn in (("plus", 1), ("minus", -1)):
        m = owner == sgn
        nown = int(m.sum())
        for L in range(1, 7):
            r = np.sort(R[m, L])
            for e in EPS:
                k = int(np.floor(e * nown))          # number of seeds allowed to lose a stub on this layer
                w = r[len(r) - 1 - k] if len(r) > k else -np.inf
                out[(d, L, e)] = max(0.0, float(w))
    return out


def q(x, p):
    return float(np.quantile(x, p))


def need_sets(st, wplus, wminus):
    L, z = st["layer"].astype(np.int64), st["z"]
    barrel = L <= 6
    wp = np.zeros(16)
    wm = np.zeros(16)
    wp[1:7] = wplus
    wm[1:7] = wminus
    need_p = np.where(barrel, z >= -wp[np.minimum(L, 15)], z > 0)
    need_m = np.where(barrel, z <= wm[np.minimum(L, 15)], z < 0)
    return need_p, need_m


DUPCFG = (("wv5", 0.0), ("wv5", 1e-4), ("cands", 0.0), ("wv4", 0.0), ("stubs", 0.0))
SCAN_B = (-10.0, -5.0, -2.0, 0.0, 2.0, 5.0, 10.0)


def stage_widths():
    allS = {f: load(f) for f in FILES}
    res = {"files": list(FILES)}
    inv = {}
    for f, S in allS.items():
        nev, incons, mism_b, mism_d, nb, nd, frac0, same = S["info"]
        inv[f] = {"events": int(nev), "inconsistent_copies": int(incons), "barrel_stubs": int(nb), "disc_stubs": int(nd),
                  "barrel_native_side_not_z_sign": int(mism_b), "disc_native_side_not_z_sign": int(mism_d),
                  "tag4_tag5_crossings_identical": bool(same)}
    res["inventory_checks"] = inv
    owners = {f: rules(S) for f, S in allS.items()}
    rule_names = list(owners[FILES[0]].keys())
    res["rule_names"] = rule_names
    kinds = ("stubs", "cands", "wv5", "wv4")
    W = {}
    for kind in kinds:
        for rn in rule_names:
            Rs, Os = [], []
            for f, S in allS.items():
                Rs.append(seed_reach(S, owners[f][rn], items(S, kind)))
                Os.append(owners[f][rn])
            wd = widths(np.concatenate(Rs), np.concatenate(Os))
            del Rs
            for e in EPS:
                W[f"{kind}|{rn}|{e:g}"] = {"plus": [wd[("plus", L, e)] for L in range(1, 7)],
                                           "minus": [wd[("minus", L, e)] for L in range(1, 7)]}
    res["widths_cm"] = W
    disc_wrong = {}
    for rn in rule_names:
        bad, tot = 0, 0
        for f, S in allS.items():
            o = owners[f][rn][S["d_seed_idx"].astype(np.int64)]
            bad += int(np.sum(o != S["d_side"]))
            tot += len(o)
        disc_wrong[rn] = {"disc_crossings_on_the_other_side": bad, "disc_crossings": tot}
    res["disc_check"] = disc_wrong
    wvmax = {L: 0.0 for L in range(1, 7)}
    for S in allS.values():
        for L in range(1, 7):
            m = S["x_layer"] == L
            if m.any():
                wvmax[L] = max(wvmax[L], float(np.nanmax(S["x_wv5"][m])))
    res["window_halfwidth_max_tag5"] = wvmax
    geo = {}
    for rn in rule_names:
        g = []
        for L in range(1, 7):
            r = LAYER_R[L]
            if rn.startswith("T") and rn != "Tinf":
                b = max(Z0MAX) * abs(1 - r / float(rn[1:]))
            elif rn == "Tinf":
                b = max(Z0MAX)
            else:
                rin = [24.9, 37.2, 52.3, 86.0]
                b = max(z0 * abs(r / ri - 1) for z0, ri in zip((15.0, 22.5, 22.5, 22.5), rin))
            g.append(b + wvmax[L])
        geo[rn] = g
    res["geometric_bound_cm"] = geo
    # seeds per FPGA and seeds formed by the non-owner (tag-5 widths, loss 0)
    seeds = {}
    for rn in rule_names:
        wp, wm = W[f"wv5|{rn}|0"]["plus"], W[f"wv5|{rn}|0"]["minus"]
        wpa, wma = np.r_[0, wp, np.zeros(9)], np.r_[0, wm, np.zeros(9)]
        cp_, cm_, ca_, f2p_, f2m_ = [], [], [], [], []
        lost = 0
        for f, S in allS.items():
            o = owners[f][rn]
            ne = S["s_ev"].astype(np.int64) * 9 + S["s_sector"].astype(np.int64)
            nne = len(S["TOT"])
            ca_.append(np.bincount(ne, minlength=nne))
            cp_.append(np.bincount(ne[o > 0], minlength=nne))
            cm_.append(np.bincount(ne[o < 0], minlength=nne))
            Li, Lo = np.minimum(S["s_l_in"].astype(np.int64), 15), np.minimum(S["s_l_out"].astype(np.int64), 15)
            zi, zo = S["s_z_in"], S["s_z_out"]
            inp = np.where(Li <= 6, zi >= -wpa[Li], zi > 0) & np.where(Lo <= 6, zo >= -wpa[Lo], zo > 0)
            inm = np.where(Li <= 6, zi <= wma[Li], zi < 0) & np.where(Lo <= 6, zo <= wma[Lo], zo < 0)
            if rn in ("Iz", "Inat"):
                inp_f, inm_f = inp & (o > 0), inm & (o < 0)
            else:
                inp_f, inm_f = inp, inm
            f2p_.append(np.bincount(ne[inp_f & (o < 0)], minlength=nne))
            f2m_.append(np.bincount(ne[inm_f & (o > 0)], minlength=nne))
            lost += int(np.sum((o > 0) & ~inp) + np.sum((o < 0) & ~inm))
        cp, cm, ca = (np.concatenate(x) for x in (cp_, cm_, ca_))
        f2p, f2m = np.concatenate(f2p_), np.concatenate(f2m_)
        seeds[rn] = {"all": [float(ca.mean()), q(ca, 0.99), q(ca, 0.999), float(ca.max())],
                     "plus": [float(cp.mean()), q(cp, 0.99), q(cp, 0.999), float(cp.max())],
                     "minus": [float(cm.mean()), q(cm, 0.99), q(cm, 0.999), float(cm.max())],
                     "larger_half_q999_over_all_q999": max(q(cp, 0.999), q(cm, 0.999)) / q(ca, 0.999),
                     "formed_by_non_owner_mean_plus_minus": [float(f2p.mean()), float(f2m.mean())],
                     "formed_total_q999_plus_minus": [q(cp + f2p, 0.999), q(cm + f2m, 0.999)],
                     "owned_seeds_missing_a_seed_stub": lost}
    res["seeds"] = seeds
    # offset scan (T rules): widths and seed balance
    scan = {}
    for rr in RREFS:
        for b in SCAN_B:
            Rs, Os, cps, cms = [], [], [], []
            for f, S in allS.items():
                zr = G.z_at_r(rr, S["s_z0"].astype(np.float64), S["s_t"].astype(np.float64),
                              S["s_rinv"].astype(np.float64))
                o = np.where(zr >= b, 1, -1).astype(np.int8)
                Rs.append(seed_reach(S, o, items(S, "wv5")))
                Os.append(o)
                ne = S["s_ev"].astype(np.int64) * 9 + S["s_sector"].astype(np.int64)
                cps.append(np.bincount(ne[o > 0], minlength=len(S["TOT"])))
                cms.append(np.bincount(ne[o < 0], minlength=len(S["TOT"])))
            wd = widths(np.concatenate(Rs), np.concatenate(Os))
            del Rs
            cp, cm = np.concatenate(cps), np.concatenate(cms)
            scan[f"T{int(rr)}|{b:g}"] = {"widths_plus": [wd[("plus", L, 0.0)] for L in range(1, 7)],
                                         "widths_minus": [wd[("minus", L, 0.0)] for L in range(1, 7)],
                                         "seeds_plus_mean": float(cp.mean()), "seeds_minus_mean": float(cm.mean()),
                                         "imbalance": float((cp.mean() - cm.mean()) / (cp.mean() + cm.mean())),
                                         "q999_plus": q(cp, 0.999), "q999_minus": q(cm, 0.999)}
    res["offset_scan"] = scan
    json.dump(res, open(os.path.join(OUT, "widths.json"), "w"), indent=1, default=float)
    print("wrote widths.json", flush=True)


def stage_dup(f):
    import uproot
    wj = json.load(open(os.path.join(OUT, "widths.json")))
    sign_of_code = np.load(os.path.join(OUT, f"ov_ttbar_f{f:02d}.npz"))["sign_of_code"]
    t = uproot.open(C.nano_path("ttbar", f))["Events"]
    a = t.arrays(["L1TOTStub_layer", "L1TOTStub_z", "L1TOTStubDTC_region", "L1TOTStubDTC_channel",
                  "L1TOTStubDTC_otStubIdx"], library="np")
    nev = len(a["L1TOTStub_layer"])
    ne_, L_, z_, ch_ = [], [], [], []
    for e in range(nev):
        r = np.asarray(a["L1TOTStubDTC_otStubIdx"][e], np.int64)
        ne_.append((e * 9 + np.asarray(a["L1TOTStubDTC_region"][e], np.int64)).astype(np.int32))
        L_.append(np.asarray(a["L1TOTStub_layer"][e], np.int8)[r])
        z_.append(np.asarray(a["L1TOTStub_z"][e], np.float32)[r])
        ch_.append(np.asarray(a["L1TOTStubDTC_channel"][e], np.int8))
    del a
    ch = np.concatenate(ch_).astype(np.int64)
    st = {"ne": np.concatenate(ne_).astype(np.int64), "layer": np.concatenate(L_), "z": np.concatenate(z_),
          "nat": sign_of_code[(ch % 24) // 12], "sc": (ch % 24) // 12, "slot": ch % 12, "nb": ch // 24}
    del ne_, L_, z_, ch_, ch
    nne = nev * 9
    out = {"nne": np.array([nne]), "tot": np.bincount(st["ne"], minlength=nne)}
    for kind, e in DUPCFG:
        for rn in wj["rule_names"]:
            w = wj["widths_cm"][f"{kind}|{rn}|{e:g}"]
            npl, nmi = need_sets(st, w["plus"], w["minus"])
            key = f"{kind}|{rn}|{e:g}"
            out[key + "|both"] = np.bincount(st["ne"][npl & nmi], minlength=nne)
            out[key + "|p"] = np.bincount(st["ne"][npl], minlength=nne)
            out[key + "|m"] = np.bincount(st["ne"][nmi], minlength=nne)
            out[key + "|fwd_p"] = np.bincount(st["ne"][npl & (st["nat"] < 0)], minlength=nne)
            out[key + "|fwd_m"] = np.bincount(st["ne"][nmi & (st["nat"] > 0)], minlength=nne)
            own = np.where(st["nat"] > 0, npl, nmi)
            oth = np.where(st["nat"] > 0, nmi, npl)
            cat = np.where(own & oth, 2, np.where(oth, 1, 0))
            lk = np.zeros((2, 2, 12, 3), np.int64)
            np.add.at(lk, (st["nb"], st["sc"], st["slot"], cat), 1)
            out[key + "|links"] = lk
            # per link and nonant-event: copies the other FPGA needs (forwarding load per link)
            lid = (st["nb"] * 24 + st["sc"] * 12 + st["slot"])
            m = oth
            out[key + "|fwd_per_link_q999"] = np.array([
                q(np.bincount(st["ne"][m & (lid == k)], minlength=nne), 0.999) for k in range(48)])
            del npl, nmi, own, oth, cat
    for k, v in wj["offset_scan"].items():
        npl, nmi = need_sets(st, v["widths_plus"], v["widths_minus"])
        out[f"scan|{k}|both"] = np.array([int(np.sum(npl & nmi))])
    out["ncopies"] = np.array([len(st["ne"])])
    np.savez_compressed(os.path.join(OUT, f"dup_f{f:02d}.npz"), **out)
    print(f"wrote dup_f{f:02d}.npz", flush=True)


def stage_report():
    wj = json.load(open(os.path.join(OUT, "widths.json")))
    D = [dict(np.load(os.path.join(OUT, f"dup_f{f:02d}.npz"))) for f in FILES]
    res = dict(wj)
    tot = np.concatenate([d["tot"] for d in D])
    dup = {}
    for kind, e in DUPCFG:
        for rn in wj["rule_names"]:
            key = f"{kind}|{rn}|{e:g}"
            g = {s: np.concatenate([d[f"{key}|{s}"] for d in D]) for s in ("both", "p", "m", "fwd_p", "fwd_m")}
            lk = sum(d[f"{key}|links"] for d in D)
            links = []
            for nb in (0, 1):
                for sc in (0, 1):
                    for sl in range(12):
                        c = lk[nb, sc, sl]
                        if c.sum():
                            links.append({"neighbour_region": nb, "side_code": sc, "slot": sl, "copies": int(c.sum()),
                                          "other_share": float((c[1] + c[2]) / c.sum()),
                                          "other_only_share": float(c[1] / c.sum())})
            fpl = np.max([d[f"{key}|fwd_per_link_q999"] for d in D], axis=0)
            dup[key] = {"dup_fraction": float(g["both"].sum() / tot.sum()),
                        "copies_per_nonant_event": [float(tot.mean()), q(tot, 0.999), float(tot.max())],
                        "fpga_plus": [float(g["p"].mean()), q(g["p"], 0.999), float(g["p"].max())],
                        "fpga_minus": [float(g["m"].mean()), q(g["m"], 0.999), float(g["m"].max())],
                        "both": [float(g["both"].mean()), q(g["both"], 0.999)],
                        "forward_to_plus": [float(g["fwd_p"].mean()), q(g["fwd_p"], 0.999), float(g["fwd_p"].max())],
                        "forward_to_minus": [float(g["fwd_m"].mean()), q(g["fwd_m"], 0.999), float(g["fwd_m"].max())],
                        "links": links,
                        "links_other_share_gt_1pct": sum(1 for x in links if x["other_share"] > 0.01),
                        "links_other_any": sum(1 for x in links if x["other_share"] > 0),
                        "fwd_per_link_q999_max_over_files": fpl.tolist()}
    res["duplication"] = dup
    ncop = sum(int(d["ncopies"][0]) for d in D)
    for k, v in res["offset_scan"].items():
        v["dup_fraction"] = sum(int(d[f"scan|{k}|both"][0]) for d in D) / ncop
    json.dump(res, open(os.path.join(OUT, "analysis.json"), "w"), indent=1, default=float)
    print("widths [cm] L1..L6, max of the two directions:")
    for kind in ("stubs", "cands", "wv5", "wv4"):
        for rn in wj["rule_names"]:
            w0 = wj["widths_cm"][f"{kind}|{rn}|0"]
            w4 = wj["widths_cm"][f"{kind}|{rn}|0.0001"]
            print(f"  {kind:6s} {rn:5s}", " ".join(f"{max(a, b):6.1f}" for a, b in zip(w0["plus"], w0["minus"])),
                  "| 1e-4:", " ".join(f"{max(a, b):6.1f}" for a, b in zip(w4["plus"], w4["minus"])))
    print("geometric:", {k: [round(x, 1) for x in v] for k, v in wj["geometric_bound_cm"].items()})
    print("disc check:", wj["disc_check"])
    for k, d in dup.items():
        print(f"dup {k:16s} frac {d['dup_fraction']:.3f} cop {d['copies_per_nonant_event'][0]:.0f}/"
              f"{d['copies_per_nonant_event'][1]:.0f} F+ {d['fpga_plus'][0]:.0f}/{d['fpga_plus'][1]:.0f} "
              f"F- {d['fpga_minus'][0]:.0f}/{d['fpga_minus'][1]:.0f} fwd+ {d['forward_to_plus'][0]:.0f}/"
              f"{d['forward_to_plus'][1]:.0f} fwd- {d['forward_to_minus'][0]:.0f}/{d['forward_to_minus'][1]:.0f}"
              f" links>1% {d['links_other_share_gt_1pct']} any {d['links_other_any']}")
    for rn, s in wj["seeds"].items():
        print(f"seeds {rn:5s} all {[round(x) for x in s['all']]} + {[round(x) for x in s['plus']]} "
              f"- {[round(x) for x in s['minus']]} ratio {s['larger_half_q999_over_all_q999']:.3f} "
              f"non-owner {[round(x, 1) for x in s['formed_by_non_owner_mean_plus_minus']]} "
              f"formed q999 {s['formed_total_q999_plus_minus']} lost {s['owned_seeds_missing_a_seed_stub']}")
    for k, v in res["offset_scan"].items():
        print(f"scan {k:10s} dup {v['dup_fraction']:.3f} imbalance {v['imbalance']:+.3f} q999 {v['q999_plus']:.0f}/"
              f"{v['q999_minus']:.0f}")


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "widths":
        stage_widths()
    elif mode == "dup":
        stage_dup(int(sys.argv[-1]))
    elif mode == "report":
        stage_report()
