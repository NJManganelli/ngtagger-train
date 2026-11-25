"""Markdown tables of the shared-network study from OUT/eval_<scen>.json and OUT/cost.json (printed; pasted into
doc-archive/track-mvas-unattached-clusters/SHARED_NETWORK.md).

  python report.py --scen AAAA [--form sets] > tables.md
"""
from __future__ import annotations

import argparse
import json

import numpy as np

import snet

SIZES = (1500, 3000, 6000, 12000)
STAGE_NAME = {"float": "float", "qat8": "8 bits", "qat6": "6 bits", "ptq8": "8 bits, rounded after training", "ptq6": "6 bits, rounded after training"}
HN = {"clean": "clean", "d0": "d0", "z0": "z0", "tanl": "tanL", "rinv": "1/R", "phi": "φ"}


def nm(lst):
    """Plain MVA names in a verdict list."""
    out = []
    for x in lst:
        h, _, w = x.partition(" ")
        out.append("start-radius" if x == "start" else f"{HN.get(h, h)} {w}".strip())
    return ", ".join(out)


def ve(x, d=3, star=True):
    v, e = x
    s = f"{v:+.{d}f} ± {e:.{d}f}"
    return s + (" *" if star and abs(v) > 2 * e else "")


def cfg_name(s, size, form="sets", d0="none", heads="all", variant="alpha_beta"):
    return f"{s}_{variant}_{form}_s{size}_d0{d0}_h{heads}_r2"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scen", default="AAAA")
    ap.add_argument("--form", default="sets")
    a = ap.parse_args()
    s = a.scen
    R = json.load(open(snet.OUT / f"eval_{s}.json"))
    C = R["configs"]
    P = []
    pr = P.append
    # ---- main table
    for wn, extra in (("prompt", True), ("displaced", False)):
        pr(f"**{wn.capitalize()} window{' and the start-radius MVA' if extra else ''}: network minus trees** "
           "(information, nats per track; start-radius: loss gain, positive = the network is better; `*` beyond 2 paired errors)")
        pr("")
        pr("| size (multiplications) | format | " + " | ".join(HN[h] for h in snet.HEADS) + (" | start-radius |" if extra else " | verdict (13 comparisons) |"))
        pr("|" + "---|" * (2 + len(snet.HEADS) + 1))
        for size in SIZES:
            c = C.get(cfg_name(s, size, a.form))
            if not c:
                continue
            for st in ("float", "qat8", "qat6"):
                e = c["stages"].get(st)
                if not e:
                    continue
                m = e["minus_trees"]
                cells = [ve(m[wn][f"{h}/info"]) for h in snet.HEADS]
                if extra:
                    cells.append(ve(m["start"]["loss_gain"], 4))
                else:
                    v = e["verdict"]
                    cells.append(("NOT WORSE" if v["not_worse"] else "worse: " + nm(v["worse"]))
                                 + (("; better: " + nm(v["better"])) if v["better"] else ""))
                pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | " + " | ".join(cells) + " |")
        pr("")
    # ---- clean MVA: AUC, efficiency
    pr("**Clean MVA, network minus trees: AUC and efficiency of clean tracks at the window's 10 % non-clean working point**")
    pr("")
    pr("| size | format | AUC prompt | eff. prompt | AUC displaced | eff. displaced |")
    pr("|---|---|---|---|---|---|")
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if not c:
            continue
        for st in ("float", "qat8", "qat6"):
            e = c["stages"].get(st)
            if e:
                m = e["minus_trees"]
                pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | {ve(m['prompt']['clean/auc'], 4)} | {ve(m['prompt']['clean/eff_at_10pct_fake'])} | "
                   f"{ve(m['displaced']['clean/auc'], 4)} | {ve(m['displaced']['clean/eff_at_10pct_fake'])} |")
    pr("")
    # ---- absolute values
    pr("**Absolute test values (sample; error: event bootstrap): trees and the networks (float)**")
    pr("")
    pr("| model | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS) + " | start-radius loss |")
    pr("|" + "---|" * (2 + 12))
    T = R["trees"]["alpha_beta"]
    pr("| trees | " + " | ".join(f"{T[w][f'{h}/info'][0]:.4f}" for w in snet.WINDOWS for h in snet.HEADS) + f" | {T['start']['loss'][0]:.4f} |")
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if c:
            for st in ("float", "qat8", "qat6"):
                S = c["stages"][st]["summary"]
                pr(f"| {c['mults']['dense']:,}, {STAGE_NAME[st]} | " + " | ".join(f"{S[w][f'{h}/info'][0]:.4f}" for w in snet.WINDOWS for h in snet.HEADS)
                   + f" | {S['start']['loss'][0]:.4f} |")
    pr(f"| start-radius trees, former inputs (with the d0 pair) | " + " | ".join("" for _ in range(12)) + f" | {R['present']['start']['loss'][0]:.4f} |")
    pr("")
    # ---- seed spread
    pr("**Seed spread (SD over the kept trials of the test information / loss): networks against the trees' 20 trials**")
    pr("")
    pr("| model | trials kept | " + " | ".join(f"{HN[h]} {w[0]}" for w in snet.WINDOWS for h in snet.HEADS) + " | start-radius |")
    pr("|" + "---|" * (3 + 12))
    tsd = R["trees_seed_sd"]["alpha_beta"]
    pr("| trees | 20 | " + " | ".join(f"{tsd[w][j]:.4f}" for w in snet.WINDOWS for j in range(6)) + f" | {tsd['start_loss']:.4f} |")
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if c:
            for st in ("float", "qat8", "qat6"):
                e = c["stages"][st]
                sd = e["seed_sd"]
                pr(f"| {c['mults']['dense']:,}, {STAGE_NAME[st]} | {sum(e['kept'])} of {len(e['kept'])} | "
                   + " | ".join(f"{sd[w][j]:.4f}" for w in snet.WINDOWS for j in range(6)) + f" | {sd.get('start_loss', float('nan')):.4f} |")
    pr("")
    # ---- PTQ vs QAT
    pr("**Rounded after training against quantization-aware training (network minus trees, the 13 comparisons' verdict)**")
    pr("")
    pr("| size | 8 bits, rounded after training | 8 bits, quantization-aware | 6 bits, rounded after training | 6 bits, quantization-aware |")
    pr("|---|---|---|---|---|")
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if c:
            cells = []
            for st in ("ptq8", "qat8", "ptq6", "qat6"):
                v = c["stages"][st]["verdict"]
                cells.append(("not worse" if v["not_worse"] else f"worse in {len(v['worse'])}") + (f", better in {len(v['better'])}" if v["better"] else ""))
            pr(f"| {c['mults']['dense']:,} | " + " | ".join(cells) + " |")
    pr("")
    # ---- window form
    pr("**Window form at about 3,000 multiplications (float; validation objective, the pre-declared choice uses the six only)**")
    pr("")
    pr("| form | trials | six outputs: validation objective, best / median | start-radius output: validation loss term, best trial | network minus trees on test: worse / better |")
    pr("|---|---|---|---|---|")
    for form in ("sets", "winput"):
        c = C.get(cfg_name(s, 3000, form))
        if not c:
            continue
        recs = [json.load(open(snet.MODELS / f"{cfg_name(s, 3000, form)}_seed{k}" / "record.json")) for k in range(1, 1 + c["n_trials"])]
        six = np.array([sum(r["stages"]["float"]["val_per_head"][:6]) for r in recs])
        st_term = [r["stages"]["float"]["val_metrics"]["start_loss"] for r in recs]
        b = int(np.argmin(six))
        v = c["stages"]["float"]["verdict"]
        pr(f"| {'two output sets' if form == 'sets' else 'window as an input'} | {len(recs)} | {six.min():.4f} / {np.median(six):.4f} | "
           f"{st_term[b]:.4f} | {nm(v['worse']) or 'none'} / {nm(v['better']) or 'none'} |")
    pr("")
    # ---- d0 late injection
    NV = R.get("net_vs_net", {})
    BINS = (("prompt", "0.01_0.1", "prompt, 0.01-0.1 cm"), ("displaced", "0.01_0.1", "displaced, 0.01-0.1 cm"),
            ("displaced", "0.1_inf", "displaced, >= 0.1 cm"))
    pr("**The d0 pair injected late (start-radius output only): start-radius test loss gain** (positive: better)")
    pr("")
    pr("| size | format | late minus the same network without it | late minus trees (common list) | late minus trees (former inputs, with the d0 pair) | without it: minus trees (common list) |")
    pr("|---|---|---|---|---|---|")
    for size in SIZES:
        cl, cn = C.get(cfg_name(s, size, a.form, d0="late")), C.get(cfg_name(s, size, a.form))
        if not (cl and cn):
            continue
        for st in ("float", "qat8", "qat6"):
            k = f"{cfg_name(s, size, a.form, d0='late')} - {cfg_name(s, size, a.form)} | {st}"
            nv = NV.get("d0late_minus_none", {}).get(k)
            el, en = cl["stages"][st], cn["stages"][st]
            pr(f"| {cl['mults']['dense']:,} | {STAGE_NAME[st]} | {ve(nv['start']['loss_gain'], 4) if nv else '-'} | "
               f"{ve(el['minus_trees']['start']['loss_gain'], 4)} | {ve(el['start_minus_present_inputs']['loss_gain'], 4)} | "
               f"{ve(en['minus_trees']['start']['loss_gain'], 4)} |")
    pr("")
    pr("**The d0 pair injected late: the six track-quality outputs, late minus the same network without it** "
       "(information beyond 2 paired errors; clean-output efficiency at the 10 % working point by the particle's |d0|)")
    pr("")
    pr("| size | format | MVAs changed beyond 2 errors | " + " | ".join(b[2] for b in BINS) + " |")
    pr("|---|---|---|" + "---|" * len(BINS))
    for size in SIZES:
        cl = C.get(cfg_name(s, size, a.form, d0="late"))
        if not cl:
            continue
        for st in ("float", "qat8", "qat6"):
            k = f"{cfg_name(s, size, a.form, d0='late')} - {cfg_name(s, size, a.form)} | {st}"
            nv = NV.get("d0late_minus_none", {}).get(k)
            if not nv:
                continue
            ch = [f"{HN[h]} {wn} {nv[wn][f'{h}/info'][0]:+.3f} ± {nv[wn][f'{h}/info'][1]:.3f}" for wn in snet.WINDOWS for h in snet.HEADS
                  if abs(nv[wn][f"{h}/info"][0]) > 2 * nv[wn][f"{h}/info"][1]]
            pr(f"| {cl['mults']['dense']:,} | {STAGE_NAME[st]} | {'; '.join(ch) or 'none'} | "
               + " | ".join(ve(nv[w][f"clean/eff10_d0_{b}"]) for w, b, _ in BINS) + " |")
    pr("")
    # ---- leak check
    pr("**Leak check: clean-output efficiency for clean tracks at the window's 10 % working point, by the particle's |d0| "
       "(no d0 pair anywhere)**")
    pr("")
    n_by = R["trees"]["alpha_beta"]
    pr("| size | format | network minus trees: " + " | ".join(b[2] for b in BINS) + " | with the start-radius output minus without it: "
       + " | ".join(b[2] for b in BINS) + " |")
    pr("|---|---|" + "---|" * (2 * len(BINS)))
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if not c:
            continue
        for st in ("float", "qat8", "qat6"):
            m = c["stages"][st]["minus_trees"]
            k = f"{cfg_name(s, size, a.form)} - {cfg_name(s, size, a.form, heads='six')} | {st}"
            nv = NV.get("all_minus_six_only", {}).get(k)
            pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | " + " | ".join(ve(m[w][f"clean/eff10_d0_{b}"]) for w, b, _ in BINS) + " | "
               + (" | ".join(ve(nv[w][f"clean/eff10_d0_{b}"]) for w, b, _ in BINS) if nv else " | ".join("-" for _ in BINS)) + " |")
    pr("")
    pr("Clean test tracks per bin: " + ", ".join(f"{lab} {n_by[w]['n_clean_by_d0'][b]}" for w, b, lab in BINS))
    pr("")
    # ---- six-only against seven outputs: the six
    pr("**The six track-quality outputs with the start-radius output in the trunk's training, minus without it** "
       "(information; MVAs beyond 2 paired errors)")
    pr("")
    pr("| size | format | MVAs changed beyond 2 errors |")
    pr("|---|---|---|")
    for size in SIZES:
        c = C.get(cfg_name(s, size, a.form))
        if not c:
            continue
        for st in ("float", "qat8", "qat6"):
            k = f"{cfg_name(s, size, a.form)} - {cfg_name(s, size, a.form, heads='six')} | {st}"
            nv = NV.get("all_minus_six_only", {}).get(k)
            if nv:
                ch = [f"{HN[h]} {wn} {nv[wn][f'{h}/info'][0]:+.3f} ± {nv[wn][f'{h}/info'][1]:.3f}" for wn in snet.WINDOWS for h in snet.HEADS
                      if abs(nv[wn][f"{h}/info"][0]) > 2 * nv[wn][f"{h}/info"][1]]
                pr(f"| {c['mults']['dense']:,} | {STAGE_NAME[st]} | {'; '.join(ch) or 'none'} |")
    pr("")
    # ---- angle variants
    TV = R.get("trees_variant_minus_none", {})
    VV = NV.get("variant_minus_none", {})
    if TV and VV:
        pr("**Angle variants minus no angles: the clean MVA (information; AUC), networks against the trees** (paired)")
        pr("")
        pr("| model | variant | clean prompt | clean displaced | AUC prompt | AUC displaced | other MVAs changed beyond 2 errors |")
        pr("|---|---|---|---|---|---|---|")
        for v in ("alpha", "beta", "alpha_beta"):
            t = TV[v]
            oth = [f"{HN[h]} {wn} {t[wn][f'{h}/info'][0]:+.3f}" for wn in snet.WINDOWS for h in snet.HEADS[1:]
                   if abs(t[wn][f"{h}/info"][0]) > 2 * t[wn][f"{h}/info"][1]]
            pr(f"| trees | {v.replace('_', ' + ')} | {ve(t['prompt']['clean/info'])} | {ve(t['displaced']['clean/info'])} | "
               f"{ve(t['prompt']['clean/auc'], 4)} | {ve(t['displaced']['clean/auc'], 4)} | {'; '.join(oth) or 'none'} |")
        for size in (6000, 12000):
            for st in ("float", "qat8"):
                for v in ("alpha", "beta", "alpha_beta"):
                    k = f"{cfg_name(s, size, a.form, variant=v)} - {cfg_name(s, size, a.form, variant='none')} | {st}"
                    t = VV.get(k)
                    if not t:
                        continue
                    oth = [f"{HN[h]} {wn} {t[wn][f'{h}/info'][0]:+.3f}" for wn in snet.WINDOWS for h in snet.HEADS[1:]
                           if abs(t[wn][f"{h}/info"][0]) > 2 * t[wn][f"{h}/info"][1]]
                    mults = C[cfg_name(s, size, a.form, variant=v)]["mults"]["dense"]
                    pr(f"| network {mults:,}, {STAGE_NAME[st]} | {v.replace('_', ' + ')} | {ve(t['prompt']['clean/info'])} | {ve(t['displaced']['clean/info'])} | "
                       f"{ve(t['prompt']['clean/auc'], 4)} | {ve(t['displaced']['clean/auc'], 4)} | {'; '.join(oth) or 'none'} |")
        pr("")
    print("\n".join(P))


if __name__ == "__main__":
    main()
