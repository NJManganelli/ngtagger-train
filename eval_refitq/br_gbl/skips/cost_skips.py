"""Cost [E] of the skips as closed-form removals from the full fit, against the explicit fits (the combinatorics study's
basis: per pipeline, largest pattern k = 8, one multiplication = one DSP; fit 10 k, chi2 (2k)^2 + 2k per pattern).
Pure arithmetic; no data.   python -B cost_skips.py
"""
import json
import math

M_ = 16                     # coordinates at the largest pattern (k = 8)
BASE_FIT = M_ * M_ + 6 * M_  # d = K x (5 m), z = P x (m^2), chi2 = x.z (m): 352
SECOND = {1: 10 + 2 * M_ + M_, 2: 20 + 4 * M_ + M_}   # a second on 1 or 2 surfaces: dK x, dP x, chi2: 58, 100
OPTIONS = {   # outer combinations (a, b on the outer pair: 0 top, 2 skip) x inner combinations (0 top, 1 second, 2 skip)
    "today: outer top × inner top, second or skip": (["00"], [f"{x}{y}" for x in "012" for y in "012"]),
    "outer top or skip, never both, in the final fit only × inner top, second or skip": (["00", "02", "20"], [f"{x}{y}" for x in "012" for y in "012"]),
    "outer top or skip in the final fit only × inner top, second or skip": (["00", "02", "20", "22"], [f"{x}{y}" for x in "012" for y in "012"]),
    "outer top or skip in the final fit only × inner top or skip": (["00", "02", "20", "22"], ["00", "02", "20", "22"]),
}
EXPLICIT = {  # the combinatorics study's per-pipeline final fits and chi2, and UltraRAM per pair of pipelines
    "today: outer top × inner top, second or skip": (1112, 143),
    "outer top or skip, never both, in the final fit only × inner top, second or skip": (2856, 299),
    "outer top or skip in the final fit only × inner top, second or skip": (3520, 352),
    "outer top or skip in the final fit only × inner top or skip": (3520, 352),
}
STEP1_PROJ = 60             # step-1 fit (20) and projection update (40) per pipeline
KMAX_BASE, BASE_SETS = 6, 4984   # the base fits' sets (validation and test together, from the final-fit tables file)


def sym(n):
    return n * (n + 1) // 2


def plan(outs, ins):
    bases = {}
    for o in outs:
        for i in ins:
            b = i.replace("2", "0")
            R = frozenset(k for k, c in enumerate(o + i) if c == "2")    # 0, 1 outer pair; 2, 3 inner pair
            bases.setdefault(b, set())
            if R:
                bases[b].add(R)
    return bases


def cost(outs, ins):
    bases = plan(outs, ins)
    fits = BASE_FIT + sum(SECOND[sum(c == "1" for c in b)] for b in bases if b != "00")
    par = after = 0
    rmax = 0
    for b, Rs in bases.items():
        if not Rs:
            continue
        u = len(set().union(*Rs))
        prods = sym(2 * u)                                # z_i z_j over the coordinates any removal uses
        chi = sum(sym(2 * len(R)) for R in Rs)            # dchi2_R = sum B_ij (z_i z_j)
        dd = sum(10 * len(R) for R in Rs)                 # dd_R = G_R z_R
        par += prods + chi + dd
        after += prods + chi
        rmax = max(rmax, max(len(R) for R in Rs))
    after += 10 * rmax                                    # the kept combination's dd, after the choice (G_R stored)
    after_b = after - 10 * rmax + 4 * rmax * rmax + 10 * rmax   # only B_R stored: w = B_R z_R, then K_R w
    allR = set().union(*bases.values())
    extraB = sum(sym(2 * len(R)) for R in allR)
    extraG = sum(10 * len(R) for R in allR)
    nb = 10 * KMAX_BASE + KMAX_BASE * (2 * KMAX_BASE + 1)
    depth = math.ceil(BASE_SETS / 4096)
    words = lambda n: math.ceil(n * 18 / 72)              # noqa: E731
    return {"base fits": len(bases), "removal sets per track": sum(len(r) for r in bases.values()), "largest removal (surfaces)": rmax,
            "per pipeline: base fits": fits, "per pipeline, every estimate in parallel": fits + par,
            "per pipeline, estimates after the choice (G_R stored)": fits + after,
            "per pipeline, estimates after the choice (only B_R stored)": fits + after_b,
            "stored numbers per set: base (k = 6)": nb, "removal constants B_R": extraB, "removal constants G_R": extraG,
            "UltraRAM per pair of pipelines, B_R and G_R stored": words(nb + extraB + extraG) * depth,
            "UltraRAM per pair of pipelines, only B_R stored": words(nb + extraB) * depth}


def main():
    out = {}
    for nm, (outs, ins) in OPTIONS.items():
        c = cost(outs, ins)
        ex, ur = EXPLICIT[nm]
        c["explicit per pipeline"], c["explicit UltraRAM"] = ex, ur
        for k in ("every estimate in parallel", "estimates after the choice (G_R stored)", "estimates after the choice (only B_R stored)"):
            c[f"DSPs per unit, {k}"] = 2 * (STEP1_PROJ + c[f"per pipeline, {k}"])
        c["DSPs per unit, explicit"] = 2 * (STEP1_PROJ + ex)
        out[nm] = c
        print(nm)
        for k, v in c.items():
            print(f"   {k}: {v}")
    json.dump(out, open("/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval/skips_AAAA_OT_BRGBL_cost.json", "w"), indent=1)


if __name__ == "__main__":
    main()
