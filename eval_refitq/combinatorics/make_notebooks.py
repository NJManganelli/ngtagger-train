"""Build the live version of the omnibus: Jupyter notebooks that call the study functions.

    <python> make_notebooks.py <out folder> --brgbl-point <point> [--brgbl-point <point> ...] \
        [--brgbl-scores <folder of scores__*.npz>] --pre4-nano <nano> --kalman-nano <v2p6pre2 nano> --geometry <module geometry JSON> --work <scratch folder> \
        --figures <figure folder> --sample "<the sample in words>"

Writes into <out folder>, not executed:
  omnibus_0_common_opening.ipynb   section 0 on the pre4 nano
  omnibus_1a_kalman.ipynb          section 1a (and section 0's resolution and pulls, appendix A) on the one older
                                   v2p6pre2 sample that still carries the Kalman refit's per-crossing table
  brgbl_companion.ipynb            section 1b: the example tracks' walk-throughs, the cluster angles (own against
                                   unmatched clusters), the BR-GBL studies per point (with the rankers' three highest
                                   scores per surface), the windows' contents before and after the step-1 fit, the
                                   full-precision against trunc4744 comparison
  omnibus_2_parallelFit.ipynb      section 2 (seed menu with the cuts open)
  omnibus_3_jointFit.ipynb         section 3 (its own event cap)
  omnibus_appendix_detail.ipynb    each study's own further figures and tables for sections 0, 1a and 2
  omnibus_appendices.ipynb         appendices B, C and D
A runner notebook's cell calls spix_combinatorics_omnibus.main with the listed arguments and shows what it returns:
one figure per section, then each study's own figures and tables. A BR-GBL figure cell calls one Panel of
omnibus_brgbl; a walk-through cell animates one track record of extract_chain_tracks.py. Execute with
    <python> -m jupyter nbconvert --to notebook --execute --inplace <out folder>/<name>.ipynb
and read without a kernel: the outputs are saved in the file.
"""
from __future__ import annotations

import argparse
import glob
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



md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
PACKAGE = os.path.abspath(os.path.join(HERE, '..', '..', 'src'))
RULES = ("- **Samples.** Elements 16Aug26-v3 only. The four sealed files are refused by name.\n"
         "- **Angles.** The SmartPixels angles are placeholders from a stand-in for the sensor: nothing here is a "
         "conclusion about the real detector.\n"
         "- **Reading it.** The outputs are saved in the file: no kernel is needed. Nothing is drawn by code in this "
         "notebook: every cell calls the committed study code.")


def write(cells, out, stem):
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb.metadata["kernelspec"] = {"display_name": "Python 3", "language": "python", "name": "python3"}
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, f"{stem}.ipynb")
    nbf.write(nb, path)
    return path


def runner(out, stem, title, intro, runs, supporting=False):
    """A notebook of omnibus runs: `runs` = [(heading, text, argv, figure folder or None)]; each cell runs main(argv)
    and shows the report: every figure under its own caption (and written, with the caption, to the figure folder),
    or, with supporting=True, the studies' own further pages and tables."""
    cells = [md(f"# {title}\n\n{intro}\n\n{RULES}"),
             code(f"import sys\nsys.path[:0] = [{HERE!r}, {PACKAGE!r}]      # this worktree's studies and its ngtagger package\nimport matplotlib\nmatplotlib.use('Agg')\n"
                  "import spix_combinatorics_omnibus as OM\nimport omnibus_support as OSU")]
    for heading, text, argv, figdir in runs:
        log = os.path.join(argv[argv.index("-o") + 1], "run.log")
        cells.append(md(f"## {heading}\n\n{text}\n\nArguments: `{' '.join(argv)}`\n\nThe studies' printed log: `{log}`"))
        cells.append(code("import contextlib, os\n"
                          f"os.makedirs(os.path.dirname({log!r}), exist_ok=True)\n"
                          f"with open({log!r}, 'w') as log, contextlib.redirect_stdout(log):      # the page shows figures, not the log\n"
                          f"    report = OM.main({argv!r})\n"
                          f"OSU.show_report(report, supporting={supporting}, figdir={figdir!r})"))
    return write(cells, out, stem)


def build_runners(out, pre4, kalman, geometry, work, figures, sample):
    """`figures`: the folder the section figures are written to (sections_pre4/ and kalman_v2p6pre2/ in it);
    `sample`: the inputs' sample in words (both nanos are the same file of the campaign, in two builds)."""
    w = lambda name: os.path.join(work, name)            # noqa: E731
    fp, fk = (os.path.join(figures, d) if figures else None for d in ("sections_pre4", "kalman_v2p6pre2"))
    build = "CMSSW v2p6pre2 (older build: the one sample that still has the Kalman refit's per-crossing table)"
    kal = ["-i", kalman, "--variants", "canonical", "--geometry", geometry, "--label", f"{sample}, {build}"]
    pre = ["-i", pre4, "--label", f"{sample}, CMSSW v2p6pre4"]
    how = ("Each figure has its own caption above it: what is plotted, the one thing to read, and the input. The "
           "figure's title states the result, with the numbers of this run.")
    return [
        runner(out, "omnibus_0_common_opening", "Omnibus section 0: the common opening",
               "What every refit starts from: the resolution of the clusters' two local angles, and the resolution of "
               f"the OT track. Input: {sample}, CMSSW v2p6pre4, `{pre4}`. {how}",
               [("0. Angle resolution and the OT track's resolution",
                 "Angle resolution first (core and full RMS of emitted minus true, against the true angle), then how "
                 "well each estimate follows the truth per surface. The pre4 nano carries no Kalman refit table, so "
                 "the track-parameter figures show the OT track alone here; the Kalman variant's are in the 1a notebook.",
                 pre + ["-o", w("nb_0"), "--sections", "0"], fp)]),
        runner(out, "omnibus_1a_kalman", "Omnibus section 1a: seedlessRefit, first variant (the Kalman refit)",
               f"**Older build.** Every figure here is from ONE sample: {sample}, {build}: `{kalman}` (100 events). The "
               "pre4 nanos no longer carry this variant's per-crossing table (`L1TSmartPixelsRefitHit`). Every caption "
               f"names the build. {how}\n\n"
               "**What the stored table holds.** A module and projections only for crossings where the refit accepted a "
               "cluster, and the OT track's projection only where it lands on that same module. Every figure built on "
               "the table says so in its caption, and the figures give the number with and without those crossings "
               "where it can be counted (the cluster selection; the containment on IL1).\n\n"
               "**Own cluster after the outer updates.** The figures 'IL1 after 3 outer clusters ...' read the producer's "
               "own stored projections and widths: nothing is emulated. The Python replay of the Kalman updates does "
               "NOT reproduce this build's stored refit (its check fails on every surface; the informed projection "
               "study says so and shows nothing), so no emulated containment is shown and none should be quoted.",
               [("Resolution of the Kalman variant; 1a. projections, containment, cluster selection, covariance",
                 "In order: the Kalman refit against the OT track it starts from; the naive projection (the OT track "
                 "alone); the own-cluster containment on IL1 before and after the outer updates; naive against informed "
                 "projection on every surface and the cluster's angles against the projected track's; the cluster "
                 "selection per surface; whether the stated σ can be trusted.",
                 kal + ["-o", w("nb_1a"), "--sections", "0,1a", "--skip", "angle response"], fk),
                ("Appendix A. Clusters inside a box of the projection's σ, before and after the Kalman updates",
                 "Supporting detail of the Kalman variant: the number of candidate clusters and the size of the "
                 "projection's σ, for the OT track alone and for the Kalman state.",
                 kal + ["-o", w("nb_1a_A"), "--sections", "A"], fk)]),
        runner(out, "omnibus_2_parallelFit", "Omnibus section 2: parallelFit (IT-only seeds)",
               "Seeding is on hold: these studies are maintained, not developed. Barrel only by design. The seed menu runs "
               "with the **cuts open (no calibrated cut set)**: deriving a cut set is a design input, not done here. Input: "
               f"{sample}, CMSSW v2p6pre4, `{pre4}`, its first 20 events (the seed census of the menu: 10 events; with the "
               "cuts open it takes about 90 s and up to 3.6 GB per event, so the numbers are few-event indications, not "
               f"measurements). {how}",
               [("2. Hough picture, overlap of the seed types, pairs beyond the triplet, seed menus of the 15 detector scenarios",
                 "", pre + ["-o", w("nb_2"), "--sections", "2", "--max-events", "20", "--menu-nev", "10", "--menu-chunk", "4",
                            "--menu-cache", w("menu_cache")], fp)]),
        runner(out, "omnibus_3_jointFit", "Omnibus section 3: jointFit (IT + OT seeding)",
               f"Seeding is on hold: maintained, not developed. Barrel only by design. Input: {sample}, CMSSW v2p6pre4, "
               f"`{pre4}`. The study reads its own stated number of events (40), which fits in memory beside the other "
               f"jobs; it peaked at 6.7 GB on 100. {how}",
               [("3. Seed pairs across the inner and outer tracker", "",
                 pre + ["-o", w("nb_3"), "--sections", "3", "--itot-nev", "40"], fp)]),
        runner(out, "omnibus_appendix_detail", "Omnibus appendix: supporting detail of sections 0, 1a and 2",
               "The same studies as the section notebooks, here with each study's own further pages and tables: the angle "
               "response per surface, angle and |η|, the track-parameter resolution and pulls against pT, the naive "
               "projection per kind of track and surface, the first Hough cells. These are working pages of several "
               "panels each; every page has a caption above it saying what it shows and how to read it. Sections 0 and 2 "
               f"on the pre4 nano `{pre4}`; 1a on the one sample of {build}.",
               [("Section 0 in detail (pre4 nano)", "", pre + ["-o", w("nb_d0"), "--sections", "0"], None),
                ("Sections 0 (track parameters) and 1a in detail (older sample)", "",
                 kal + ["-o", w("nb_d1a"), "--sections", "0,1a", "--skip", "angle response"], None),
                ("Section 2 in detail: Hough cells and the overlap of the seed types in eight selections", "",
                 pre + ["-o", w("nb_d2"), "--sections", "2", "--skip", "seed menu", "seed composition",
                        "--max-events", "20"], None)], supporting=True),
        runner(out, "omnibus_appendices", "Omnibus appendices B, C and D",
               f"Supporting and retired studies. B and C run on the pre4 nano `{pre4}`; the studies that need the Kalman "
               f"refit's per-crossing table (the fixed-grid sizing in B, most of D) run on the one sample of {build}, "
               f"`{kalman}`, and their captions name it. Appendix A is in the 1a notebook. {how}",
               [("Appendix B and C on the pre4 nano",
                 "Studies that need the Kalman table are recorded as not shown here. The cluster angles per layer are "
                 "drawn from the cluster table, in degrees and as a resolution; their one detail page reads a seed census "
                 "of 10 events written with its per-track angle records.",
                 pre + ["-o", w("nb_BC"), "--sections", "B,C", "--menu-cache", w("menu_cache_tracks")], fp),
                ("Appendix B (fixed-grid sizing) and D on the older sample",
                 "Appendix D: the 7 retired studies, kept until their removal is confirmed. Two of them are not run: "
                 "they need inputs that do not exist for the current campaign on this machine (each says which). The "
                 "track MVAs on Kalman-refit tracks are trained here on this one sample's 100 events.",
                 kal + ["-o", w("nb_BD_kalman"), "--sections", "B,D", "--skip", "z0 resolution", "--with-trackmva"], fk)])]


def top_scores_cells(label, collection, scores, figures):
    """The cells of the rankers' three highest scores for one point, from its scores__*.npz files in `scores`."""
    files = sorted(glob.glob(os.path.join(scores, f"scores__{label}__*.npz"))) if scores else []
    head = (f"### The three highest ranker scores per track, per surface — {collection}\n\n**Question:** when a ranker "
            "scores a track's candidates on a surface, how do the highest, the second-highest and the third-highest score "
            "distribute, and how are the two highest related: one clear winner, or two candidates rated alike?\n\n")
    if not files:
        return [md(head + f"**Not shown:** no ranker-score file of point `{label}` (`extract_chain_tracks.py --scores-only`)"
                   + (f" in `{scores}`." if scores else "; no folder given (`--brgbl-scores`)."))]
    S = BRG.load_scores(files)
    figdir = os.path.join(figures, "ranker_top3", label) if figures else None
    cells = [md(head + "Six figures, each a grid of the surfaces (IL1-IL4 above, the discs below): the three distributions for "
                "all matched tracks, then for the tracks whose highest-scoring cluster is the particle's own and for those where "
                "it is not; then the highest against the second-highest score, for the same three groups. **ID3 + ID4 are "
                "scored as pairs by the disc pair ranker:** their one panel shows the three highest-scored pair choices, not "
                f"cluster scores. Input: {S['meta']['n_tracks']:,} OT tracks in {S['meta']['n_events']:,} events of the point's "
                f"{len(S['meta']['files'])} validation-role files, from the Python chain's re-run with the scores kept (each file "
                "checked bit for bit against the point's stored arrays)."
                + (f" The figures are also written to `{figdir}`." if figdir else "") + "\n\n**" + BRG.PLACEHOLDER + "**"),
             code(f"S = BRG.load_scores({files!r})\npanels = BRG.top_scores_panels(S, numbers)"
                  + (f"\nsaved = [pn.save({figdir!r}) for pn in panels]" if figdir else ""))]
    for k, pn in enumerate(BRG.top_scores_panels(S, {})):
        cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
        cells.append(code(f"show(panels[{k}])"))
    return cells


def build(points, out, chain, compare=None, scenarios=None, figures=None, scores=None):
    cells = [md(
        "# BR-GBL companion plots (live version of the omnibus, section 1b)\n\n"
        "seedlessRefit, production variant: OT track + SmartPixels clusters, ranked by forests and fitted by a "
        "table-driven broken-line fit. Detector scenario AAAA. The chain is described in "
        "`doc-archive/br-gbl/ALGORITHM.md`; the plan of these plots in `doc-archive/br-gbl/OMNIBUS_REVIEW.md`.\n\n"
        "- **Source: the Python chain, full precision.** Every number is the Python BR-GBL chain's own, from the matrix "
        "points `AAAA_prompt_notruncfloat` and `AAAA_extended_notruncfloat`.\n"
        "- **Baseline.** The same quantity on the OT track the chain started from. Bands are 68 % intervals from a "
        "bootstrap over events.\n" + RULES + "\n\n"
        "Contents: 1. example tracks, stage by stage (animated); 2. cluster angles: true-matched against unmatched "
        "clusters, per surface; then per point: the windows, the ranking forests (with the three highest scores per track and "
        "surface), the fit, the track MVAs; then the "
        "clusters in the naive and the informed projection; one comparison of full precision against trunc4744; last, what "
        "the other quantization scenarios and detector scenarios cost, from the finished matrix points."),
        code("import glob, os, sys, json\nimport matplotlib\nimport matplotlib.pyplot as plt\nfrom IPython.display import HTML, display\n"
             f"sys.path.insert(0, {HERE!r})\nimport omnibus_brgbl as BRG\nimport omnibus_walkthrough as WT\n"
             "matplotlib.rcParams['animation.embed_limit'] = 80\n\n"
             "def show(panel):\n    fig = panel.figure()\n    for t in list(fig.texts):\n        if t.get_gid() == 'caption':\n            t.remove()      # the caption is the cell above\n    plt.show()\n\n"
             f"def play(name):\n    rec = WT.load_track(WT.track_file(name, {chain!r}))\n    print(WT.describe(rec))\n    print(rec['meta']['exactness'])\n"
             "    fig, anim = WT.walkthrough(rec)\n    html = anim.to_jshtml(default_mode='loop')\n    plt.close(fig)\n    return HTML(html)")]
    exact = [json.load(open(f)) for f in sorted(glob.glob(os.path.join(chain, "exactness__*.json")))]
    cells.append(md(
        "## 1. Example tracks, stage by stage\n\n"
        f"Each animation holds every frame {WT.HOLD_SECONDS:g} s and has play, pause and step controls. **Every cluster of "
        "a track is drawn on every frame, at the same place; only its marker changes** as the chain selects among them "
        "(near the track, ranked, chosen by a ranker, in the final fit, left out, faded when not chosen). The legend, the "
        "axes and the box of fit quality and track-MVA outputs are the same on every frame; a value not yet computed "
        "shows as a dash. A score label (the 3 highest per surface, the 3 highest disc pairs) appears when its surface is "
        "ranked and then stays where it is. Frame 1 shows the "
        "track in the detector (x-y and r-z, in cm). The other frames are **the same two projections zoomed to "
        "millimetres about the OT track**: the horizontal axis is a cluster's distance from the OT helix (r Δφ in the "
        "r-φ view; Δz on a barrel layer or Δr on a disc in the r-z view), the vertical axis the radius. The OT track "
        "is the dotted vertical line; a window is a bar; a refitted track is a line that leaves the dotted one.\n\n"
        "**Where the numbers come from: the Python chain, full precision.** `extract_chain_tracks.py` re-runs the chain "
        "on the example tracks' files with every stage's intermediates kept (windows, the clusters in them, their "
        "differences, every ranker score, the step-1 fit, the 27 combinations, the final fit) and compares the re-run "
        "with the matrix point's stored arrays, bit for bit, before anything is written:\n\n"
        + "\n".join(f"- {os.path.basename(e['point'])}, {e['file']} ({e['tracks']:,} tracks): stage 1-2 "
                    f"{e['stage 1-2 against the stored fetch cache']['equal']}/{e['stage 1-2 against the stored fetch cache']['arrays compared']} "
                    f"arrays equal, stages 3-8 {e['stages 3-8 against the stored chain output']['equal']}/"
                    f"{e['stages 3-8 against the stored chain output']['arrays compared']}, the 27 combinations "
                    f"{e.get('the 27 combinations against the stored ones', {}).get('equal', '-')}/"
                    f"{e.get('the 27 combinations against the stored ones', {}).get('arrays compared', '-')}: **{e['verdict']}**"
                    for e in exact)
        + "\n\nNothing is recomputed in the drawing code. The track MVAs' numbers are the point's stored evaluation of "
        "the same track. Truth (the particle's own clusters, starred; its helix in the last frame) is for the reader "
        "only."))
    for ex in json.load(open(WT.EXAMPLES))["tracks"]:
        cells.append(md(f"### {ex['name'].replace('_', ' ')}\n\n**Why this track:** {ex['reason']}.\n\n"
                        f"**Which:** sample {ex['sample']}, file {ex['file']}, run {ex['run']}, lumi {ex['lumi']}, event "
                        f"{ex['event']}, OT track index {ex['ot_track']} ({ex['collection']} collection)."))
        cells.append(code(f"play({ex['name']!r})"))
    cells.append(md(
        "# Cluster angles: true-matched against unmatched clusters\n\n## 2. The clusters' two angles, per surface, for the "
        "particle's own clusters and for the other clusters in the same window\n\n**Question:** the angles are what the "
        "sensor adds. Do the two angle inputs of the chain (the direction azimuth in the bending plane, and cot θ) look "
        "different for a track's true-matched cluster and for the unmatched clusters around it: the angle itself, and its "
        "difference to the projected track's angle, before the step-1 fit (naive projection, the OT track) and after it "
        "(informed projection)?\n\nFive figures per collection, each a grid of the eight surfaces (IL1-IL4 above, "
        "ID1-ID4 below): the angle itself and the difference to the track, for each of the two angle inputs; then one "
        "summary of resolution and separation per surface. Source: the Python chain's own values (the same re-run as the "
        "example tracks). The figures are also written to "
        + (f"`{os.path.join(figures, 'cluster_angles')}`." if figures else "the figure folder.")
        + "\n\n**" + BRG.PLACEHOLDER + "**"))
    for collection in ("prompt", "extended"):
        files = sorted(glob.glob(os.path.join(chain, f"AAAA_{collection}_notruncfloat__*.npz")))
        if not files:
            cells.append(md(f"### {collection.capitalize()} collection\n\n**Not shown:** no chain re-run file of the "
                            f"{collection} collection's point in `{chain}`."))
            continue
        A = BRG.load_angles(files)
        figdir = os.path.join(figures, "cluster_angles", A["meta"]["point"]) if figures else None
        absent = [BRG.SURF[si] for si in range(8) if (0, si) not in A]
        cells.append(md(f"### {collection.capitalize()} collection: point {A['meta']['point']}\n\n{A['meta']['n_events']} events of "
                        f"the validation-role files {', '.join(A['meta']['files'])}."
                        + (f" **No window cluster of a genuine track on {', '.join(absent)} in these files:** those panels "
                           "are empty." if absent else "")))
        cells.append(code(f"A = BRG.load_angles({files!r})\nangle_numbers = {{}}\npanels = BRG.angle_panels(A, angle_numbers)"
                          + (f"\nsaved = [pn.save({figdir!r}) for pn in panels]" if figdir else "")))
        for k, pn in enumerate(BRG.angle_panels(A, {})):
            cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
            cells.append(code(f"show(panels[{k}])"))
    n = 3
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
            if fn == "rankers_panels":
                cells += top_scores_cells(m["label"], m["collection"], scores, figures)
            n += 1
    files = sorted(f for f in glob.glob(os.path.join(chain, "AAAA_prompt_notruncfloat__*.npz")))
    cells.append(md(f"# The windows' contents, from the Python chain (full precision, prompt collection)\n\n## {n}. Clusters "
                    "in the naive and the informed projection\n\n"
                    "**Question:** is the particle's own cluster inside the window, and how many other clusters share "
                    "it, before the step-1 fit (the OT track's projection) and after it?\n\nThe clusters' angles in these "
                    "windows are section 2. The Kalman variant's counterpart (own cluster inside a 4 σ ellipse "
                    "before and after the outer updates) is in the 1a notebook, from the stored refit of an older build."))
    cells.append(code(f"D = BRG.load_projections({files!r})\npanels = BRG.projection_panels(D, numbers)"))
    for k, pn in enumerate(BRG.projection_panels(BRG.load_projections(files), {})):
        cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
        cells.append(code(f"show(panels[{k}])"))
    if compare:
        pn = BRG.quantization_panel(BRG.load_point(points[0]), BRG.load_point(compare), {})
        cells.append(md(f"# Full precision against trunc4744\n\n## {n + 1}. The same window and selection quantities at "
                        f"both precisions\n\n**Question:** what do quantized cluster values change in what the windows "
                        f"hold and what the chain keeps?\n\n{pn.caption}"))
        cells.append(code(f"show(BRG.quantization_panel(BRG.load_point({points[0]!r}), BRG.load_point({compare!r}), numbers))"))
    if scenarios:
        num = {}
        panels = BRG.scenario_panels(scenarios, num)
        figdir = os.path.join(figures, "scenarios") if figures else None
        missing = num["detector scenarios without a finished point"]
        cells.append(md(
            f"# What each scenario costs\n\n## {n + 2}. The other quantization scenarios and detector scenarios, on the "
            "same figures\n\n**Question:** against AAAA at full precision, what does each quantization scenario and each "
            "detector scenario cost in track resolution (d0, z0) and in clean tracks?\n\n"
            f"Light overlays: only finished matrix points (`MATRIX_DONE`) under `{scenarios}` are drawn, each from its own "
            "stored evaluation arrays; nothing is recomputed. Finished when this notebook was built: "
            + ", ".join(f"`{p}`" for p in num["finished points"]) + ".\n\n"
            + (f"**No finished point yet for: {', '.join(missing)}.** Nothing is shown for " + ("it" if len(missing) == 1 else "them")
               + "; the figures appear when this notebook is rebuilt after a point finishes.\n\n" if missing else "")
            + "The extended collection is shown for AAAA's quantization scenarios only; AAAA is the main target."))
        cells.append(code(f"panels = BRG.scenario_panels({scenarios!r}, numbers)"
                          + (f"\nsaved = [pn.save({figdir!r}) for pn in panels]" if figdir else "")))
        for k, pn in enumerate(panels):
            cells.append(md(f"**{pn.name.replace('_', ' ')}.** {pn.caption}"))
            cells.append(code(f"show(panels[{k}])"))
    return write(cells, out, "brgbl_companion")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--brgbl-point", action="append", default=[])
    ap.add_argument("--brgbl-chain", default=WT.TRACKS, help="the output folder of extract_chain_tracks.py")
    ap.add_argument("--brgbl-scores", default=None,
                    help="the folder of extract_chain_tracks.py's scores__*.npz files (the rankers' three highest scores)")
    ap.add_argument("--brgbl-compare", default=None, help="a quantization-scenario point to compare the first point with")
    ap.add_argument("--brgbl-scenarios", default=None,
                    help="the matrix's points folder: overlays of its finished points (other quantization and detector scenarios)")
    ap.add_argument("--pre4-nano", default=None)
    ap.add_argument("--kalman-nano", default=None)
    ap.add_argument("--geometry", default=None)
    ap.add_argument("--work", default=None, help="where the runner notebooks' studies write their JSON and caches")
    ap.add_argument("--figures", default=None,
                    help="where the section figures are written, each with its caption (sections_pre4/, kalman_v2p6pre2/)")
    ap.add_argument("--sample", default="the input", help="the two nanos' sample in words, for the captions")
    a = ap.parse_args()
    if a.brgbl_point:
        print(build(a.brgbl_point, a.out, a.brgbl_chain, a.brgbl_compare, a.brgbl_scenarios, a.figures, a.brgbl_scores))
    if a.pre4_nano:
        import omnibus_support as OSU
        if OSU.is_sealed(a.pre4_nano) or OSU.is_sealed(a.kalman_nano):
            raise SystemExit("a sealed file")
        for p in build_runners(a.out, a.pre4_nano, a.kalman_nano, a.geometry, a.work, a.figures, a.sample):
            print(p)
