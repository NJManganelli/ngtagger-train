"""Markdown tables from augeval_<scen>_*.json: python augreport.py AAAA augT TnnE612 -> OUT/augtables_<scen>.md"""
import json
import re
import sys

import snet

s, tags = sys.argv[1], sys.argv[2:]
HEADS = ["clean", "d0", "z0", "tanl", "rinv", "phi"]


def f(v, d=3):
    x, e = v
    return f"{x:+.{d}f} ± {e:.{d}f}{' *' if abs(x) > 2 * e else ''}"


def vtxt(v):
    t = "not worse" if v["not_worse"] else "worse: " + ", ".join(v["worse"])
    return t + ("; better: " + ", ".join(v["better"]) if v["better"] else "")


def size_of(cfg, d):
    m = re.search(r"_s(\d+)_", cfg)
    return int(m.group(1)) if m else d["mults"]["dense"]


L = []
for tag in tags:
    R = json.load(open(snet.OUT / f"augeval_{s}_{tag}.json"))
    for tn, t in R.get("teacher", {}).items():
        L += [f"**Teacher {tn} (float ensemble) minus the trees, test**: {vtxt(t['verdict_baseline'])}", "",
              "| window | " + " | ".join(HEADS) + " | clean AUC | clean eff. @10 % | clean check 0.01-0.1 cm |", "|---" * 10 + "|"]
        for wn in ("prompt", "displaced"):
            m = t["minus_trees"][wn]
            L.append(f"| {wn} | " + " | ".join(f(m[f'{h}/info']) for h in HEADS) + f" | {f(m['clean/auc'])} | {f(m['clean/eff_at_10pct_fake'])} | {f(m['clean/eff10_d0_0.01_0.1'])} |")
        L += [f"start-radius vs former-input trees: {f(t['start_minus_present_inputs']['loss_gain'], 4)}", ""]
    rows = []
    for cfg, e in R["configs"].items():
        for st, d in e["stages"].items():
            rows.append((cfg, st, d))
    rows.sort(key=lambda r: (("_hall_" not in r[0]), re.sub(r"_s\d+_", "", r[0]), size_of(r[0], r[2]), r[1]))
    L += [f"**{tag}: each configuration's chosen trial minus the trees (13 comparisons, ruled baseline), and minus the "
          "same network without distillation / augmentation (information, paired; `*` beyond 2 errors)**", "",
          "| configuration | size | format | mults | val (median ± seed sd) | verdict vs trees | clean p vs trees | clean check p 0.01-0.1 cm vs trees | minus no-KD/no-aug: clean p, d0 p, 1/R p, clean d, start | minus tree-teacher run: d0 p, z0 p, tanL p, 1/R p, phi p, start |",
          "|---" * 10 + "|"]
    for cfg, st, d in rows:
        mt = d["minus_trees"]
        if "_hall_" not in cfg:
            # no clean output: the design keeps the present clean trees, so the clean comparisons are 0 by construction
            v = dict(d["verdict_baseline"])
            v["worse"] = [w for w in v["worse"] if not w.startswith("clean")]
            v["better"] = [w for w in v["better"] if not w.startswith("clean")]
            v["not_worse"] = not v["worse"]
            d = dict(d, verdict_baseline=v)
            mt = {wn: dict(mt[wn], **{"clean/info": (0.0, 0.0), "clean/eff10_d0_0.01_0.1": (0.0, 0.0)}) for wn in ("prompt", "displaced")}
            if "minus_no_kd" in d:
                d["minus_no_kd"] = {k: (dict(v_, **{"clean/info": (0.0, 0.0)}) if k in ("prompt", "displaced") else v_)
                                    for k, v_ in d["minus_no_kd"].items()}
        short = re.sub(rf"^{s}_alpha_beta_sets_s\d+_d0late_", "", cfg).replace("hd0+z0+tanl+rinv+phi+start", "six-out + clean trees")
        ref = d.get("minus_no_kd") or (d.get("minus_reference") if "_aug" in cfg else None)
        rtxt = "-"
        if ref:
            parts = [f(ref["prompt"]["clean/info"]), f(ref["prompt"]["d0/info"]), f(ref["prompt"]["rinv/info"]), f(ref["displaced"]["clean/info"])]
            parts.append(f(ref["start"]["loss_gain"], 4) if "start" in ref else "-")
            rtxt = "; ".join(parts)
        ttxt = "-"
        if d.get("minus_reference") and "_aug" not in cfg:
            mr = d["minus_reference"]
            ttxt = "; ".join([f(mr["prompt"][f"{h}/info"]) for h in HEADS[1:]] + [f(mr["start"]["loss_gain"], 4) if "start" in mr else "-"])
        L.append(f"| {short} | {size_of(cfg, d)} | {st} | {d['mults']['dense']} | {d['val_median']:.3f} ± {d['val_sd']:.3f} | "
                 f"{vtxt(d['verdict_baseline'])} | {f(mt['prompt']['clean/info'])} | {f(mt['prompt']['clean/eff10_d0_0.01_0.1'])} | {rtxt} | {ttxt} |")
    L.append("")
p = snet.OUT / f"augtables_{s}.md"
p.write_text("\n".join(L))
print("written", p)
