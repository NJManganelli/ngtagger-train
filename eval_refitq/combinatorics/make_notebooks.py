"""Build the live version of the omnibus's BR-GBL section: a Jupyter notebook that calls the study functions.

    <python> make_notebooks.py <out folder> --brgbl-point <point> [--brgbl-point <point> ...]

Writes <out folder>/brgbl_companion.ipynb (not executed). Each figure cell calls one Panel of omnibus_brgbl (the
same drawing code as the omnibus page and the SVG export), under a markdown cell with the question, the input and
the caption; each walk-through cell builds one example track's animation with omnibus_walkthrough (play, pause and
step controls; every frame held HOLD_SECONDS). Execute it with
    <python> -m jupyter nbconvert --to notebook --execute --inplace <out folder>/brgbl_companion.ipynb
and read it without a kernel: the outputs are saved in the file.
"""
from __future__ import annotations

import argparse
import json
import os

import nbformat as nbf

import omnibus_brgbl as BRG
import omnibus_walkthrough as WT

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIES = (
    ("windows_panels", "The windows: what the search is offered",
     "How many clusters does a track have to choose from on each surface, before and after the outer clusters are "
     "fitted, and is the particle's own cluster among them?"),
    ("rankers_panels", "The ranking forests",
     "How well does a forest's score tell the track's own cluster from the others, and what does the 0.1 threshold keep?"),
    ("fit_panels", "The broken-line fit: residuals, pulls, resolution",
     "How far is each fitted parameter from the truth, compared with the OT track it started from; is the fit's own "
     "σ right; how does the resolution depend on pT and |η|?"),
    ("track_mva_panels", "The track MVAs (inputs: BR-GBL chain tracks, _BRGBL)",
     "How well does each output sent with the track do its job on all tracks: the clean score against the OT track's "
     "trkMVA1, the start-radius outputs, the predicted widths, the correction network?"),
)


def build(points, out, nanos=(), payload=None, events=40):
    nb = nbf.v4.new_notebook()
    md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [md(
        "# BR-GBL companion plots (live version of the omnibus, section 1b)\n\n"
        "seedlessRefit, production variant: OT track + SmartPixels clusters, ranked by forests and fitted by a "
        "table-driven broken-line fit. Detector scenario AAAA. The chain is described in "
        "`doc-archive/br-gbl/ALGORITHM.md`; the plan of these plots in `doc-archive/br-gbl/OMNIBUS_REVIEW.md`.\n\n"
        "- **One code path.** Every figure cell calls a study function of `omnibus_brgbl.py` or "
        "`omnibus_walkthrough.py`; nothing is drawn by code in this notebook.\n"
        "- **Reading it.** The outputs are saved in the file: no kernel is needed. Each figure answers one question; "
        "its title states the answer and the cell above gives the input and the caption.\n"
        "- **Baseline.** The same quantity on the OT track the chain started from. Bands are 68 % intervals from a "
        "bootstrap over events.\n"
        "- **Samples.** Elements 16Aug26-v3 only; the points' evaluation files (validation role). The four sealed files "
        "are refused by name.\n"
        "- **Angles.** The SmartPixels angles are placeholders from a stand-in for the sensor: nothing here is a "
        "conclusion about the real detector.\n\n"
        "Contents: 1. example tracks, stage by stage (animated); then per point: the windows, the ranking "
        "forests, the fit, the track MVAs; last, from the nano: clusters in the naive and informed projections and "
        "cluster angle against the projected track's angle."),
        code("import os, sys, json\nimport matplotlib\nimport matplotlib.pyplot as plt\nfrom IPython.display import HTML, display\n"
             f"sys.path.insert(0, {HERE!r})\nimport omnibus_brgbl as BRG\nimport omnibus_walkthrough as WT\n"
             "matplotlib.rcParams['animation.embed_limit'] = 80\n\n"
             "def show(panel):\n    fig, ax = plt.subplots(figsize=(7.6, 4.8))\n    panel.draw(ax)\n    plt.show()\n\n"
             "def play(ev, pay, i, scores=True):\n    fig, anim = WT.walkthrough(ev, pay, i, recomputed_scores=scores)\n"
             "    html = anim.to_jshtml(default_mode='loop')\n    plt.close(fig)\n    return HTML(html)")]
    # ---- the walk-throughs
    cfg = json.load(open(WT.EXAMPLES))
    cells.append(md(
        "## 1. Example tracks, stage by stage\n\n"
        f"Each animation holds every frame {WT.HOLD_SECONDS:g} s and has play, pause and step controls. Frame 1 shows the "
        "track in the detector (x-y and r-z, in cm). The other frames are **the same two projections zoomed to "
        "millimetres about the OT track**: the horizontal axis is a cluster's distance from the OT helix (r Δφ in the "
        "r-φ view; Δz on a barrel layer or Δr on a disc in the r-z view), the vertical axis the radius. The OT track "
        "is the dotted vertical line; a window is a bar; a refitted track is a line that leaves the dotted one.\n\n"
        "**Where the numbers come from** (each frame says which):\n"
        "- *stored in the nano* (CMSSW v2p6pre4, set Trunc4744): the OT track, the clusters, the kept cluster per "
        "surface, the top and second score, the window count, the disc pair ranker's choice and score, the step-1 "
        "correction and χ², the fit, the χ² word, the kept combination, the track MVAs;\n"
        "- *recomputed (Python emulation)*: the window sizes (the payload's window tables), which clusters are in a "
        "window, and each candidate's score (the payload's forests on inputs formed as ALGORITHM.md stages 2 and 6 "
        "describe). The disc pair ranker is not emulated: ID3 and ID4 candidates carry no single score.\n\n"
        "**The emulation approximates CMSSW**: it reads the nano's full-float cluster values, where the Trunc4744 chain "
        "uses quantized ones. On 2 TTbar events (about 450 tracks) its highest-scored candidate is the nano's top "
        "cluster on 96-98 % of barrel surfaces and 74-82 % of inner-disc surfaces, and its window count equals the "
        "nano's on 93-99 % of surfaces (IL1: 70 %). **Every example below was chosen only among tracks where, on every "
        "surface, the emulated window count and top choice equal the nano's and the emulated top score is within 0.02 "
        "of the stored one**; the cell refuses to draw otherwise and prints the comparison. One exception is marked: "
        "no displaced track met the score rule, so that example shows stored scores only (the kept cluster's).\n\n"
        "Truth (the particle's own clusters, starred; its helix in the last frame) is for the reader only."))
    cells.append(code("cfg = json.load(open(WT.EXAMPLES))\nexamples = {ex['name']: ex for ex in cfg['tracks']}\n\n"
                      "def example(name):\n    ev, pay, i, rec = WT.load_example(examples[name], cfg)\n"
                      "    scores = examples[name].get('recomputed_scores', True)\n    assert WT.matches(rec, scores), rec\n    print(WT.describe(ev, i))\n"
                      "    for surface, e in rec.items():\n        print(f'  {surface}: ' + ', '.join(f'{k} {v:.3g}' if isinstance(v, float) else f'{k} {v}' for k, v in e.items()))\n"
                      "    return play(ev, pay, i, scores)"))
    for ex in cfg["tracks"]:
        cells.append(md(f"### {ex['name'].replace('_', ' ')}\n\n**Why this track:** {ex['reason']}.\n\n"
                        f"**Which:** sample {ex['sample']}, file {ex['file']}, run {ex['run']}, lumi {ex['lumi']}, event "
                        f"{ex['event']}, BR-GBL track index {ex['track']} ({ex['collection']} collection)."))
        cells.append(code(f"example({ex['name']!r})"))
    # ---- the studies, per point
    n = 2
    for folder in points:
        P = BRG.load_point(folder)
        m = P["meta"]
        cells.append(md(f"# Point {m['label']}\n\nBR-GBL chain {m['chain_version']} on **{m['ot_table']}** ({m['collection']} "
                        f"collection), {m['n_tracks']:,} evaluation tracks in {m['n_events']:,} events of {len(m['files'])} "
                        f"files.\n\nInput folder: `{m['folder']}`"))
        cells.append(code(f"P = BRG.load_point({folder!r})\nnumbers = {{}}"))
        for fn, title, question in STUDIES:
            panels = getattr(BRG, fn)(P, {})
            cells.append(md(f"## {n}. {title} — {m['collection']}\n\n**Question:** {question}"))
            cells.append(code(f"panels = BRG.{fn}(P, numbers)"))
            for k, pn in enumerate(panels):
                cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
                cells.append(code(f"show(panels[{k}])"))
            n += 1
    if nanos and payload:
        D = BRG.collect_projections(nanos, payload, max_events=len(nanos))        # one event per file: names and captions
        cells.append(md(f"# Projections and angles, from the nano (set Trunc4744, prompt collection)\n\n## {n}. Clusters in "
                        "the naive and the informed projection; cluster angle against the projected track's angle\n\n"
                        "**Question:** is the particle's own cluster inside the window, and how many other clusters share "
                        "it, before the step-1 fit (the OT track's projection) and after it; and how do a cluster's two "
                        "angles compare with the projected track's, for own and for other clusters?\n\n"
                        "The Kalman variant's counterpart (own cluster inside a 4 σ ellipse before and after Kalman updates, "
                        "per surface) is on the omnibus page of section 1a, from its Python emulation.\n\n"
                        f"Input: {len(nanos)} validation-role TTbar nanos, {events} events; payload `{payload}`."))
        cells.append(code(f"D = BRG.collect_projections({nanos!r},\n    {payload!r}, max_events={events})\n"
                          "panels = BRG.projection_panels(D, numbers)"))
        for k, pn in enumerate(BRG.projection_panels(D, {})):
            cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
            cells.append(code(f"show(panels[{k}])"))
    nb["cells"] = cells
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "brgbl_companion.ipynb")
    nbf.write(nb, path)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--brgbl-point", action="append", required=True)
    ap.add_argument("--nanos", nargs="*", default=[], help="nanos for the projection and angle section")
    ap.add_argument("--brgbl-payload", default=None, help="the payload folder those nanos were made with")
    ap.add_argument("--events", type=int, default=40)
    a = ap.parse_args()
    import omnibus_support as OSU
    print(build(a.brgbl_point, a.out, OSU.expand_inputs(a.nanos), a.brgbl_payload, a.events))
