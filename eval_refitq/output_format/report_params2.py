"""Tables of part 1b from OUT/params2.json.   python -B report_params2.py"""
import json
import math

R = json.load(open("/Volumes/WDMac/smartpixels_scratch/output_format/params2.json"))
TOL = 0.01


def first_ok(S, sel, tol=TOL):
    nbs = sorted(int(k) for k in S)
    best = None
    for n in nbs[::-1]:
        x = S[str(n)]["sel"].get(sel)
        if x is None:
            return None
        if abs(x["core_rel"]) < tol and abs(x["w95_rel"]) < tol:
            best = n
        else:
            break
    return best


for en, P in R["scan"].items():
    print("####", en)
    for p, S in P.items():
        sels = list(next(iter(S.values()))["sel"])
        print(" ", p)
        for sel in sels:
            n = first_ok(S, sel)
            x = next(iter(S.values()))["sel"][sel]
            c0 = x["core0"]
            # analytic: LSB <= 0.491 core
            nb_ref = int(sorted(S, key=int)[0])
            lsb_ref = S[str(nb_ref)]["lsb"]
            an = nb_ref + math.ceil(math.log2(lsb_ref / (0.491 * c0)))
            noise = max(S[k]["sel"][sel]["core_sd"] for k in S if int(k) >= (n or 99) ) if n else float("nan")
            lsb_n = S[str(n)]["lsb"] if n else float("nan")
            row = " ".join(f"{k}:{S[k]['sel'][sel]['core_rel'] * 100:+.1f}/{S[k]['sel'][sel]['w95_rel'] * 100:+.1f}" for k in sorted(S, key=int))
            print(f"    {sel:36s} n {x['n']:6d} core {c0:8.3f} w95 {x['w950']:8.1f} sufficient {n} (LSB {lsb_n:.3g}) analytic {an} | {row}")
print()
for en, o in R["rinv_range"].items():
    print("rInv clamp only", en[:40], {h: {c: (round(v['core_rel'] * 100, 2), round(v['w95_rel'] * 100, 2)) for c, v in r.items()} for h, r in o.items()})
for en, o in R["rinv_share"].items():
    print("rInv share beyond", en[:40], {k: round(v * 100, 3) for k, v in o.items()})
for en, o in R["d0_codes"].items():
    print("## d0 codes", en)
    for name, r in o.items():
        print(f"   {name:70s} codes/sign {r['codes_per_sign']:8.0f} bits {r['bits']:3d}",
              {k: f"{v['core_rel'] * 100:+.2f}±{v['core_sd'] * 100:.2f}/{v['w95_rel'] * 100:+.2f}" for k, v in r.items() if isinstance(v, dict)})
