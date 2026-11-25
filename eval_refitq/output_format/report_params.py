"""Tables of part 1 from OUT/params.json (no computation beyond reading).   python -B report_params.py"""
import json
import math

R = json.load(open("/Volumes/WDMac/smartpixels_scratch/output_format/params.json"))
PARAMS = ["d0", "z0", "rInv", "phi", "tanL"]
WORD = {"d0": (13, 16.0), "z0": (12, 20.46912512), "rInv": (15, 0.006), "phi": (12, 0.7853981696), "tanL": (16, 8.0)}
SCALE = {"d0": 1e4, "z0": 1e4, "rInv": 1e5, "phi": 1e3, "tanL": 1e3}
TOL = 0.01


def first_ok(S, sel):
    """Smallest width such that it and every larger scanned width keep |core| and |95 %| changes below 1 %."""
    nbs = sorted(int(k) for k in S)
    ok = [abs(S[str(n)]["sel"][sel]["core_rel"]) < TOL and abs(S[str(n)]["sel"][sel]["w95_rel"]) < TOL
          if sel in S[str(n)]["sel"] else None for n in nbs]
    if all(o is None for o in ok):
        return None
    best = None
    for n, o in zip(nbs[::-1], ok[::-1]):
        if o is None:
            continue
        if not o:
            break
        best = n
    return best


def analytic(core, half):
    """sqrt(core^2 + LSB^2 / 12) <= 1.01 core  ->  LSB <= sqrt(12 (1.01^2 - 1)) core = 0.491 core."""
    lsb = math.sqrt(12 * (1.01 ** 2 - 1)) * core
    return math.ceil(math.log2(2 * half / lsb))


for en, P in R["scan"].items():
    print("####", en)
    for p in PARAMS:
        S = P[p]
        sels = list(S[str(WORD[p][0])]["sel"])
        nb0, half = WORD[p]
        out = []
        for sel in sels:
            n = first_ok(S, sel)
            c0 = S[str(nb0)]["sel"][sel]["core0"]
            an = analytic(c0 / SCALE[p], half)
            ch0 = S[str(nb0)]["sel"][sel]
            out.append((sel, n, an, c0, ch0["core_rel"], ch0["w95_rel"]))
        print(f"  {p}: word {nb0} bits, LSB {2 * half / 2 ** nb0 * SCALE[p]:.4g}")
        for sel, n, an, c0, cr, wr in out:
            print(f"     {sel:40s} core {c0:8.3f}  measured-sufficient {n}  analytic {an}   at word width: core {cr * 100:+.2f}% w95 {wr * 100:+.2f}%")
print()
for k, v in R["nonuniform_try"].items():
    print(k, v["lsb_um"], f"codes {v['codes_per_sign']:.0f} bits {v['bits']}",
          {c: (round(x["core_rel"] * 100, 2), round(x["w95_rel"] * 100, 2)) for c, x in v.items() if isinstance(x, dict)})
for en, o in R["nonuniform_d0"].items():
    print("##", en)
    for k, x in o.items():
        print(f"  |d0| {k:10s} n {x['n']:6d} share {x['share_of_matched']:.4f} core {x['core']:.1f} um", {c: (y['n'], round(y['core'], 1) if y['core'] == y['core'] else None) for c, y in x["classes"].items()})
for en, o in R["z0_by_value"].items():
    print("## z0 by |z0|", en, {k: (x["n"], round(x["core"], 1)) for k, x in o.items()})
for en, o in R["ranges"].items():
    print("## ranges", en, o)
for en in R["eta"]:
    print("## eta", en)
    for p in PARAMS:
        print("  ", p, {k: round(x["core"], 2) for k, x in R["eta"][en][p].items() if not k.startswith("displaced")})
    print("## pT", en)
    for p in PARAMS:
        print("  ", p, {k: (x["n"], round(x["core"], 2)) for k, x in R["pt"][en][p].items()})
