"""Preparation of the upward scan from 4/7/4/4 (prompt collection), as one checkpointed job for the lane: the per-track
scan of its 14 quantization scenarios and "implemented now" on the five scan files (ext_scan.py --version p4), the
parametrization fitted on it and exported in the prompt_v2 form into parametrization/prompt_v2_from4744/
(param_run.py --version p4), and the candidate re-encoding table and the OT-only control's heads copied beside it (they
do not depend on the quantization scenario).

  python from4744_prep.py [--steps scan param finish] [--workers 2]
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
PARAM = Path.home() / "smartpixels/doc-archive/spix-bits-refit-study/parametrization"
README = """# Parametrization for the upward scan from 4/7/4/4 (prompt collection)

Same form, code and fit as `../prompt_v2/` (its README describes the files and the helper), fitted on the per-track scan
`p4` (the five scan files, prompt collection): the 14 quantization scenarios `y7_up_*` = 4/7/4/4 with one of x, beta,
alpha raised (x 5-9 bits and unquantized; beta and alpha 5-7 bits and unquantized), y held at 7 bits. 4/7/4/4 itself
(`up_y_7b`) is in `../prompt_v2/`. `heads/per_quantization_enlarged/` holds each scenario's track-quality heads retrained
on the enlarged sample; `puppi_dxy_lut_prompt.json` and `heads/detector/SmartPixels/IIII` are copies of prompt_v2's (they do
not depend on the quantization scenario).
Used by the tagger study through TAGGER_SP_PARAM_DIR. Results: `results/ptcap/tagger_1d_scan_from_4744_prompt.md`.
"""


def main():
    import study as ST
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", nargs="+", default=["scan", "param", "finish"])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    mark = ST.LOCAL / "checks" / "from4744_prep"
    mark.mkdir(parents=True, exist_ok=True)
    cmds = {"scan": ["ext_scan.py", "supervise", "--version", "p4", "--workers", str(a.workers)], "param": ["param_run.py", "--version", "p4"]}
    for step in a.steps:
        if (mark / f"{step}.done").exists():
            print(time.strftime("[%H:%M:%S]"), "skip", step, flush=True)
            continue
        print(time.strftime("[%H:%M:%S]"), "start", step, flush=True)
        if step == "finish":
            out = PARAM / "prompt_v2_from4744"
            shutil.copy(PARAM / "prompt_v2" / "puppi_dxy_lut_prompt.json", out / "puppi_dxy_lut_prompt.json")
            iiii = Path("heads") / "detector" / "SmartPixels" / "IIII"          # the OT-only control's heads: no quantization scenario
            if not (out / iiii).exists():
                shutil.copytree(PARAM / "prompt_v2" / iiii, out / iiii)
            (out / "README.md").write_text(README)
            code = 0 if all((out / f"spixbits_{m}.json.gz").exists() and (out / f"spixbits_{m}_maps.npz").exists() for m in ST.SCENARIOS) else 1
        else:
            code = subprocess.run([sys.executable, str(HERE / cmds[step][0]), *cmds[step][1:]]).returncode
        print(time.strftime("[%H:%M:%S]"), "end", step, "exit", code, flush=True)
        if code:
            return code
        (mark / f"{step}.done").write_text(time.strftime("%Y-%m-%d %H:%M:%S\n"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
