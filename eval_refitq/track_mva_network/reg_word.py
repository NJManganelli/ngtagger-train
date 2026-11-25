"""Do the corrected parameters still fit today's output word? The 192-bit allocation of br-gbl/OUTPUT_FORMAT.md: 1/R 15
bits at +-0.0072 / cm, phi0 14 bits at +-pi/4 (sector-local: only its step is applied here, the global phi0 has no
sector range), tanL 17 bits at +-8, z0 16 bits at +-20.47 cm, d0 17 bits uniform at +-16 cm. Uniform steps, values
decoded at the step centre and clamped at the range; the change of the core and 95 % width of (estimate - truth) from the
rounding is offset-averaged over 8 grid shifts (as OUTPUT_FORMAT.md), per category, for the fit and for the corrected
estimate; and the share of values beyond the range.

  python -B reg_word.py -> OUTR/word_check.json, OUTR/word_check.md (reads OUTR/reg_eval.json for the chosen trials)
"""
from __future__ import annotations

import json
import os

import numpy as np

import reg_data as RD
from reg_eval import classes, resid

FIELDS = {"d0": (17, 16.0), "z0": (16, 20.47), "1/R": (15, 0.0072), "φ0": (14, np.pi / 4), "tanL": (17, 8.0)}
PN = ("d0", "z0", "1/R", "φ0", "tanL")


def quantize(x, bits, rng, shift, clamp=True):
    lsb = 2 * rng / 2 ** bits
    q = np.round(x / lsb - shift) + shift
    if clamp:
        q = np.clip(q, -2 ** (bits - 1), 2 ** (bits - 1) - 1)
    return q * lsb


def widths(r):
    q = np.quantile(r, (0.16, 0.84, 0.025, 0.975))
    return (q[1] - q[0]) / 2, (q[3] - q[2]) / 2


def main():
    R = json.load(open(os.path.join(RD.OUTR, "reg_eval.json")))
    B = RD.load_brgbl(("fit", "truth"))
    out, L = {}, ["| estimate | parameter | beyond the range | " + " | ".join(f"{c}: core / 95 % change" for c in ("prompt", "b/c daughters", "displaced")) + " |",
                  "|---|---|---|---|---|---|"]
    for cfg, rc in R["configs"].items():
        if "_sep_" not in cfg or "d0v" in cfg:
            continue
        st = rc["stages"]["qat8"]
        P = np.load(os.path.join(RD.OUTR, "models", st["trial"], "preds.npz"))
        te = P["te"]
        fit, truth = B["fit"][te], B["truth"][te]
        ests = {"fit alone": fit, f"{cfg} (8 bits)": fit + P["qat8_te"] / RD.UNIT}
        cls = classes(truth)
        for en, est in ests.items():
            if en in out:
                continue
            o = {}
            for j, p in enumerate(PN):
                bits, rng = FIELDS[p]
                beyond = float(np.mean(np.abs(est[:, j]) > rng)) if p != "φ0" else None
                ch = {}
                for c in ("prompt", "b/c daughters", "displaced"):
                    m = cls[c]
                    r0 = resid(est[m], truth[m])[:, j]
                    c0, w0 = widths(r0)
                    dc, dw = [], []
                    for k in range(8):
                        e2 = est[m].copy()
                        e2[:, j] = quantize(est[m][:, j], bits, rng, k / 8, clamp=(p != "φ0"))
                        c1, w1 = widths(resid(e2, truth[m])[:, j])
                        dc.append(c1 / c0 - 1), dw.append(w1 / w0 - 1)
                    ch[c] = (float(np.mean(dc)), float(np.mean(dw)))
                o[p] = {"beyond_range": beyond, "core_and_w95_change": ch}
                L.append(f"| {en} | {p} | {'-' if beyond is None else f'{100 * beyond:.3f} %'} | "
                         + " | ".join(f"{100 * ch[c][0]:+.2f} % / {100 * ch[c][1]:+.2f} %" for c in ("prompt", "b/c daughters", "displaced")) + " |")
            out[en] = o
    json.dump(out, open(os.path.join(RD.OUTR, "word_check.json"), "w"), indent=1)
    open(os.path.join(RD.OUTR, "word_check.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
