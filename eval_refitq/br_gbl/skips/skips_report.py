"""Markdown tables of the skips study from its JSON outputs (no computation of new numbers).
  python -B skips_report.py > /Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval/skips_AAAA_OT_BRGBL_report.md
"""
import json
import os

EV = "/Volumes/WDMac/smartpixels_scratch/br_gbl_skips/eval"
P = "skips_AAAA_OT_BRGBL"
LBL = {"today": "today: outer top × inner top, second or skip",
       "fs27": "outer top or skip, never both, in the final fit only × inner top, second or skip",
       "fs36": "outer top or skip in the final fit only × inner top, second or skip",
       "fs16": "outer top or skip in the final fit only × inner top or skip",
       "rr36": "outer top or skip with step 1 rerun × inner top, second or skip",
       "rr16": "outer top or skip with step 1 rerun × inner top or skip"}
FORMS = {"x": "explicit fits", "c": "closed-form removals", "ce": "closed-form choice, explicit estimate",
         "s": "sum of the one-surface removals"}
COLS = [("prompt z0", "core", "prompt z0 core"), ("prompt z0", "w95", "prompt z0 95 %"), ("b/c d0", "core", "b/c d0"),
        ("prompt d0", "core", "prompt d0"), ("displaced d0", "core", "displaced d0"), ("displaced not b/c d0", "core", "displaced, not b/c, d0")]
DEC = {"prompt z0 core", "prompt z0 95 %", "b/c d0", "prompt d0", "displaced d0"}


def load(name):
    p = os.path.join(EV, f"{P}_{name}.json")
    return json.load(open(p)) if os.path.exists(p) else None


def fmt(v, k):
    if v is None or v != v:
        return "nan"
    return f"{v:.0f}" if (k == "w95" or abs(v) >= 200) else f"{v:.1f}" if abs(v) >= 20 else f"{v:.2f}"


def fd(v, e, k):
    if v is None or v != v:
        return "—"
    return f"{v:+.0f} ± {e:.0f}" if k == "w95" or abs(v) >= 50 or e >= 5 else f"{v:+.2f} ± {e:.2f}"


def width_table(W, rows, ref, title):
    L = [f"\n**{title}**\n", "| " + " | ".join(["estimate"] + [c[2] for c in COLS]) + " |", "|---" * (len(COLS) + 1) + "|"]
    for key, lab in rows:
        if key not in W:
            continue
        cells = []
        for met, k, _ in COLS:
            w = W[key].get(met)
            if not w:
                cells.append("—")
                continue
            s = fmt(w[k], k)
            vs = w.get(f"vs {ref}") if ref else None
            if vs and key != ref:
                s += f" ({fd(vs[k], vs[f'{k}_err'], k)})"
            cells.append(s)
        L.append(f"| {lab} | " + " | ".join(cells) + " |")
    return L


def reading(W, op):
    out = {}
    for form in ("c", "ce", "s"):
        key = f"{op}|{form}"
        better, worse = [], []
        for met, k, nm in COLS:
            if nm not in DEC:
                continue
            vs = W[key][met].get(f"vs {op}|x")
            if not vs:
                continue
            if vs[k] < -2 * vs[f"{k}_err"]:
                better.append(nm)
            elif vs[k] > 2 * vs[f"{k}_err"]:
                worse.append(nm)
        out[form] = (better, worse)
    return out


def main():
    L = []
    for set_ in ("test", "val"):
        A = load(f"evala_{set_}")
        if not A:
            continue
        L.append(f"\n## Part A and B1, {set_} files\n")
        L.append("**Checks:** " + "; ".join(f"{k}: {v}" for k, v in A["info"].items() if "step-1 equals" not in k))
        # removal statistics
        L += [f"\n**Closed-form removals against the explicit fits, every fit with a removal ({set_}; |difference|: median / 95 % / 99 % points)**\n",
              "| removed | surfaces | sets of the explicit fit | fits | d0, µm | z0, µm | 1/R, 1e-5/cm | φ0, mrad | tan λ, 1e-3 | χ² | share \\|Δχ²\\| > 10 |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        order = {"inner": 0, "outer": 1, "outer and inner": 2}
        stats = sorted(A["removal stats"], key=lambda r: (r["class"].startswith("IL3"), order.get(r["class"], 3), r["class"], r["surfaces removed"], r["sets"]))
        for r in stats:
            q = lambda x: " / ".join(f"{v:.2g}" if v < 10 else f"{v:.0f}" for v in x)   # noqa: E731
            L.append(f"| {r['class']} | {r['surfaces removed']} | {r['sets']} | {r['fits']} | {q(r['d']['d0'])} | {q(r['d']['z0'])} | "
                     f"{q(r['d']['1/R'])} | {q(r['d']['phi0'])} | {q(r['d']['tanL'])} | {q(r['chi2'])} | {100 * r['share |dchi2| > 10']:.1f} % |")
        # choice changes
        L += [f"\n**Kept combination different from the explicit fits' ({set_})**\n",
              "| option | form | all tracks | prompt | b/c daughters | displaced, not b/c |", "|---|---|---|---|---|---|"]
        for op, cc in A["choice changes"].items():
            for form, v in cc.items():
                L.append(f"| {LBL[op]} | {form} | {100 * v['all tracks']:.2f} % | {100 * v.get('prompt', float('nan')):.2f} % | "
                         f"{100 * v.get('b/c daughters', float('nan')):.2f} % | {100 * v.get('displaced, not b/c', float('nan')):.2f} % |")
        for lab in ("combined", "TTbar", "H->tautau"):
            W = A["results"][lab]["widths"]
            L += width_table(W, [("today|x", LBL["today"] + ", explicit fits"), ("seedlessRefit", "seedlessRefit")], None,
                             f"{lab} {set_}: references (µm)")
            for op in ("today", "fs27", "fs36", "fs16"):
                rows = [(f"{op}|{f}", f"{FORMS[f]}") for f in ("x", "c", "ce", "s")]
                L += width_table(W, rows, f"{op}|x", f"{lab} {set_}: {LBL[op]}; value, and change against its explicit fits ± paired error (µm)")
            if lab == "combined":
                L += ["\n**The declared reading** (combined; better or worse than the explicit fits beyond 2 paired errors on a decision column)\n",
                      "| option | form | better | worse |", "|---|---|---|---|"]
                for op in ("today", "fs27", "fs36", "fs16"):
                    for form, (b, w) in reading(W, op).items():
                        L.append(f"| {LBL[op]} | {FORMS[form]} | {', '.join(b) or '—'} | {', '.join(w) or '—'} |")
                rows = [("today|x", "today, explicit"), ("fs27|x", LBL["fs27"] + ", explicit"), ("fs27|c", LBL["fs27"] + ", closed form"),
                        ("fs36|x", LBL["fs36"] + ", explicit"), ("fs36|c", LBL["fs36"] + ", closed form"), ("rr36|x", LBL["rr36"]),
                        ("fs16|x", LBL["fs16"] + ", explicit"), ("fs16|c", LBL["fs16"] + ", closed form"), ("rr16|x", LBL["rr16"])]
                L += width_table(W, rows, "today|x", f"{lab} {set_}: Part B1, against today (µm)")
            S = A["results"][lab]["shares"]
            L += [f"\n**{lab} {set_}: share of the step-1-rerun gain kept** ((today − form) / (today − step-1-rerun form) ± draw error; "
                  "the step-1-rerun gain ± error in brackets; 'n.q.' where that gain is within 2 errors)\n",
                  "| option | form | " + " | ".join(c[2] for c in COLS) + " |", "|---" * (len(COLS) + 2) + "|"]
            for grp, opk in (("27", "fs27"), ("36", "fs36"), ("16", "fs16")):
                for fk, r in S[grp].items():
                    cells = []
                    for _, _, nm in COLS:
                        v = r.get(nm.replace("prompt z0 core", "prompt z0").replace("displaced, not b/c, d0", "displaced not b/c d0"))
                        if not v:
                            cells.append("—")
                            continue
                        g = f"[{v['ref gain']:+.2f} ± {v['ref gain err']:.2f}]" if abs(v["ref gain"]) < 50 else f"[{v['ref gain']:+.0f} ± {v['ref gain err']:.0f}]"
                        cells.append((f"{100 * v['share']:.0f} ± {100 * v['share err']:.0f} % " if v["quoted"] else "n.q. ") + g)
                    L.append(f"| {LBL[opk]} | {FORMS[fk.split('|')[1]]} | " + " | ".join(cells) + " |")
        if A.get("remedy trigger (validation)"):
            t = A["remedy trigger (validation)"]
            L.append("\n**Remedy trigger (validation, combined; step-1-rerun form minus final-fit-only form, explicit fits, inner top, second or skip):** "
                     + "; ".join(f"{c}: {v['diff']:+.2f} ± {v['err']:.2f}" for c, v in t["columns"].items()) + f". **Triggered: {t['triggered']}.**")
    for set_ in ("test", "val"):
        Mx = load(f"mech_{set_}")
        if not Mx:
            continue
        L.append(f"\n## Part B2, {set_} files\n")
        L.append(f"Kept outer skips: {json.dumps(Mx['kept'])}")
        for lab in ("combined", "TTbar", "H->tautau"):
            R = Mx["results"][lab]
            cols = ["prompt z0", "b/c d0", "prompt d0", "displaced d0", "displaced not b/c d0"]
            L += [f"\n**{lab} {set_}: tracks where the step-1-rerun form and the final-fit-only form (× inner top, second or skip) keep different "
                  f"estimates: {R['tracks whose kept estimates differ']}. Contribution = width change when only the group takes the step-1-rerun "
                  "estimate (core; 95 % for prompt z0), µm**\n",
                  "| group | tracks | " + " | ".join(cols) + " |", "|---" * (len(cols) + 2) + "|"]
            for nm, e in list(R["groups"].items()) + [("all differing tracks", dict(R["all differing tracks"], tracks=R["tracks whose kept estimates differ"]))]:
                cells = []
                for c in cols:
                    v = e.get(c)
                    if not v:
                        cells.append("—")
                        continue
                    s = f"{v['core']:+.2f}" if abs(v["core"]) < 20 else f"{v['core']:+.0f}"
                    if c == "prompt z0":
                        s += f", {v['95 %']:+.0f}"
                    if "tracks in class" in v:
                        s += f" ({v['tracks in class']})"
                    cells.append(s)
                L.append(f"| {nm} | {e['tracks']} | " + " | ".join(cells) + " |")
        L += [f"\n**{set_}: own inner clusters offered to the final fit, today's step 1 against the step 1 without that outer surface** "
              "(share of (track, inner surface) pairs with an own cluster)\n",
              "| outer pair surface and its top cluster | tracks | pairs | offered, today | offered, without it | in a slot, today | in a slot, without it |",
              "|---|---|---|---|---|---|---|"]
        for nm, e in Mx["direct"].items():
            g = lambda k: f"{100 * e[k]:.1f} %" if e.get(k) is not None else "—"   # noqa: E731
            L.append(f"| {nm} | {e['tracks']} | {e['(track, inner surface) pairs with an own cluster']} | {g('offered, step 1 today')} | "
                     f"{g('offered, step 1 without that surface')} | {g('in a slot, step 1 today')} | {g('in a slot, step 1 without that surface')} |")
    for set_ in ("test", "val"):
        R = load(f"evalr_{set_}")
        if not R:
            continue
        L.append(f"\n## Part B3, {set_} files\n")
        W = R["results"]["combined"]["widths"]
        rows = [("today|x", "today"), ("fs36|x", LBL["fs36"] + ", explicit"), ("rr36|x", LBL["rr36"])]
        def rlab(k):
            c = k.split("_")[1][1:]
            fit = "final fit 27 (never both)" if "_n27" in k else "final fit 36"
            form = "closed form" if k.endswith("cf") else "explicit"
            return f"remedy: {R['labels'][k[1]]}, c {c}, {fit}, {form}"
        rows += [("fs27|x", LBL["fs27"] + ", explicit")]
        rows += [(k, rlab(k)) for k in W if k.startswith("r") and "_c" in k]
        L += width_table(W, rows, "fs36|x", f"combined {set_}: remedies; change against the final-fit-only form (explicit fits) ± paired error (µm)")
        if "picks" in R:
            L.append("\n**Validation picks:** " + json.dumps(R["picks"]))
    print("\n".join(L))


if __name__ == "__main__":
    main()
