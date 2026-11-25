"""Render the census tables (markdown) from out/census_summary.json -> out/census_tables.md (pasted into the README)."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

S = json.load(open(os.path.join(C.OUT, "census_summary.json")))
T, H = S["ttbar"], S["htt"]
L = []
p = L.append
names = [C.SURF_NAME[s] for s in C.SURFACES]


def pct(x, d=1):
    return f"{100 * x:.{d}f} %"


p("### Clusters per event and surface (measured; mean, 16-84 % range of events)\n")
p("| surface | " + " | ".join(names) + " | all |")
p("|---" * (len(names) + 2) + "|")
for lab, D in (("TTbar (800 events)", T), ("H→ττ (350 events)", H)):
    cells = [f"{D['clusters_per_surface'][n]['mean'] / 1e3:.1f}k ({D['clusters_per_surface'][n]['q16'] / 1e3:.1f}-"
             f"{D['clusters_per_surface'][n]['q84'] / 1e3:.1f}k)" for n in names]
    p(f"| {lab} | " + " | ".join(cells) + f" | {D['clusters_per_event']['mean'] / 1e3:.1f}k |")
p("")
p("### What the clusters are (measured, TTbar; TRUTH-ONLY columns read as labels only)\n")
p("| surface | linked to a TrackingParticle | not truth-matched | from the hard interaction | out of time | "
  "from a b/c hadron | particle pT ≥ 2 GeV |")
p("|---|---|---|---|---|---|---|")
for n in names:
    t = T["truth_link"][n]
    p(f"| {n} | {pct(t['stored_tp'])} | {pct(t['not_matched'])} | {pct(t['hard_interaction'], 2)} | "
      f"{pct(t['out_of_time'], 2)} | {pct(t['heavy_flavour'], 2)} | {pct(t['tp_pt_ge_2'], 2)} |")
t = T["truth_link_all"]
p(f"| all | {pct(t['stored_tp'])} | {pct(t['not_matched'])} | {pct(t['hard_interaction'], 2)} | "
  f"{pct(t['out_of_time'], 2)} | {pct(t['heavy_flavour'], 2)} | {pct(t['tp_pt_ge_2'], 2)} |")
p("")
p("### Clusters near an OT track's extrapolation (measured, TTbar; window ±4 × the 68 % width of the own-cluster "
  "residual, per surface and pT bin)\n")
p("| surface | OT tracks crossing per event | clusters in the window: mean (pT 2-3 / > 10 GeV) | 90 % of windows ≤ | "
  "own cluster inside | share of the surface's clusters in some window | share of hard-interaction clusters in some window |")
p("|---|---|---|---|---|---|---|")
for n in names:
    w = T["windows"][n]
    p(f"| {n} | {w['tracks_crossing_per_event']:.0f} | {w['mean_candidates']:.1f} ({w['mean_candidates_pt2-3']:.1f} / "
      f"{w['mean_candidates_pt10-1e+09']:.1f}) | {w['q90_candidates']:.0f} | {pct(w['own_in_window_eff'])} | "
      f"{pct(w['fraction_of_clusters_in_some_window'])} | {pct(w['fraction_of_hard_clusters_in_some_window'])} |")
tot = sum(T["windows"][n]["fraction_of_clusters_in_some_window"] * T["clusters_per_surface"][n]["mean"] for n in names)
p(f"\nAll surfaces: {tot:.0f} clusters per event ({pct(tot / T['clusters_per_event']['mean'])}) lie in at least one "
  f"OT-track window.\n")
p("### Clusters pointing at the GTT primary vertex in z (measured, TTbar, 5 % sample of clusters)\n")
p("Pointing: z_cl − r_cl · cotθ_cl − z_PV, with cotθ the cluster's own direction estimate (placeholder angles); "
  "σ = r_cl · σ(cotθ) as reported by the cluster.\n")
p("| surface | median σ of the pointing | within 3σ | within 1 cm | hard-interaction share: all → within 1 cm | "
  "hard-interaction clusters kept within 1 cm |")
p("|---|---|---|---|---|---|")
for n in names:
    q_ = T["pointing"][n]
    p(f"| {n} | {q_['median_sigma_cm']:.2f} cm | {pct(q_['frac_within_3sigma'])} | {pct(q_['frac_within_1cm'])} | "
      f"{pct(q_['hard_share_all'], 1)} → {pct(q_['hard_share_within_1cm'], 1)} | {pct(q_['hard_kept_within_1cm'])} |")
p("")
p("### Clusters inside jet cones (measured; L1puppiJetSC4, pT > 15 GeV, |η| < 2.4, ΔR < 0.4 around the jet axis, "
  "cluster η taken from the GTT vertex)\n")
p("| jets (TTbar) | number | clusters in the cone | of which hard interaction | of which from a b/c hadron | IL1 | IL2 | ID1 |")
p("|---|---|---|---|---|---|---|---|")
for k, lab in (("b", "b"), ("c", "c"), ("light_quark", "light quark"), ("gluon", "gluon"), ("unmatched", "no generator jet (pileup)")):
    j = T["jets"][k]
    p(f"| {lab} | {j['n']} | {j['mean_clusters_in_cone']:.0f} | {j['mean_hard_clusters_in_cone']:.0f} | "
      f"{j['mean_hf_clusters_in_cone']:.1f} | {j['per_surface']['IL1']:.0f} | {j['per_surface']['IL2']:.0f} | "
      f"{j['per_surface']['ID1']:.0f} |")
p(f"\nJets in acceptance per event: TTbar {T['jets']['per_event_in_acceptance']:.1f}, H→ττ "
  f"{H['jets']['per_event_in_acceptance']:.1f}. H→ττ adds {H['jets']['b']['n']} b and {H['jets']['light_quark']['n']} "
  f"light-quark jets.\n")
p("### OT-only tracks, GTT vertex and the refit chain (measured; matched tracks, residual = estimate − truth)\n")
p("Core = half of the central 68 % interval; RMS within ±5 × core; tail = share beyond 5 × core.\n")
p("| quantity | TTbar core | RMS (±5 core) | tail | H→ττ core |")
p("|---|---|---|---|---|")
o, oh = T["ot_tracks"], H["ot_tracks"]
p(f"| OT-only d0 | {o['d0']['core_um']:.0f} µm | {o['d0']['rms5core_um']:.0f} µm | {pct(o['d0']['frac_beyond_5core'])} | "
  f"{oh['d0']['core_um']:.0f} µm |")
p(f"| OT-only z0 | {o['z0']['core_um']:.0f} µm | {o['z0']['rms5core_um']:.0f} µm | {pct(o['z0']['frac_beyond_5core'])} | "
  f"{oh['z0']['core_um']:.0f} µm |")
for sc in C.SCENARIOS:
    r, rh = T["refit"][sc], H["refit"][sc]
    p(f"| refit {sc} d0 | {r['d0']['core_um']:.0f} µm | {r['d0']['rms5core_um']:.0f} µm | {pct(r['d0']['frac_beyond_5core'])} | "
      f"{rh['d0']['core_um']:.0f} µm |")
    p(f"| refit {sc} z0 | {r['z0']['core_um']:.0f} µm | {r['z0']['rms5core_um']:.0f} µm | {pct(r['z0']['frac_beyond_5core'])} | "
      f"{rh['z0']['core_um']:.0f} µm |")
pv, pvh = T["pv"], H["pv"]
p(f"| GTT vertex z − generator vertex z | {pv['core_um']:.0f} µm | – | > 1 cm: {pct(pv['frac_gt_1cm'])} | "
  f"{pvh['core_um']:.0f} µm (> 1 cm: {pct(pvh['frac_gt_1cm'])}) |")
p("")
p(f"OT d0 by pT (TTbar, core): " + ", ".join(f"{k.replace('-1e+09', '+')} GeV {v['core_um']:.0f} µm"
                                            for k, v in o["d0_by_pt"].items()) + ".")
p(f"Reported OT uncertainties (median): σ(d0) {o['median_reported_sigma_d0_um']:.0f} µm, σ(z0) "
  f"{o['median_reported_sigma_z0_um']:.0f} µm, i.e. {o['d0']['core_um'] / o['median_reported_sigma_d0_um']:.1f}x and "
  f"{o['z0']['core_um'] / o['median_reported_sigma_z0_um']:.1f}x below the measured core.")
p(f"OT tracks per event: TTbar {o['per_event']:.0f}, H→ττ {oh['per_event']:.0f}; matched to a particle {pct(o['matched_frac'])}, "
  f"genuine {pct(o['genuine_frac'])}; hard-interaction share of matched {pct(o['hard_interaction_frac_of_matched'])}; "
  f"hard-interaction tracks within 1 cm of the GTT vertex {pct(o['frac_hard_within_1cm_of_pv'])}, pileup tracks "
  f"{pct(o['frac_pileup_within_1cm_of_pv'])}.\n")
p("### Condensation objects (measured): particles with clusters on at least three distinct surfaces\n")
c, ch = T["condensation"], H["condensation"]
p(f"TTbar: {c['objects_per_event']:.0f} per event, {c['objects_pt_ge_1']:.0f} with pT ≥ 1 GeV, {c['objects_pt_ge_2']:.0f} "
  f"with pT ≥ 2 GeV, {c['hard_objects']:.0f} from the hard interaction; they hold {pct(c['fraction_of_clusters_in_objects'])} "
  f"of all clusters. H→ττ: {ch['objects_per_event']:.0f} / {ch['objects_pt_ge_1']:.0f} / {ch['objects_pt_ge_2']:.0f} / "
  f"{ch['hard_objects']:.0f}.\n")
p("### Labelled data per candidate target (measured counts on the 1,150 events)\n")
lt, lh = T["labels"], H["labels"]
p("| target | label source | TTbar (800 ev.) | H→ττ (350 ev.) |")
p("|---|---|---|---|")
p(f"| per OT track: refined d0, z0 | matched particle | {lt['ot_tracks_matched']:,} | {lh['ot_tracks_matched']:,} |")
p(f"| per OT track: heavy-flavour origin | particle with a b/c ancestor | {lt['hf_daughter_tracks']:,} | {lh['hf_daughter_tracks']:,} |")
p(f"| per OT track: start radius > 0.1 cm | particle production radius | {lt['tracks_r_prod_gt_0p1cm']:,} | {lh['tracks_r_prod_gt_0p1cm']:,} |")
p(f"| per OT track: start radius > 2.75 cm (beyond IL1) | same | {lt['tracks_r_prod_gt_2p75cm']:,} | {lh['tracks_r_prod_gt_2p75cm']:,} |")
p(f"| per OT track: from the hard interaction | particle event id | {lt['hard_interaction_tracks']:,} | {lh['hard_interaction_tracks']:,} |")
p(f"| per jet: b against light quark | generator jet flavour | {T['jets']['b']['n']:,} b / {T['jets']['light_quark']['n']:,} light | "
  f"{H['jets']['b']['n']} b / {H['jets']['light_quark']['n']} light |")
p(f"| per event: vertex z | generator vertex | 800 | 350 |")
p(f"| per cluster: object condensation | cluster's particle | {T['clusters_per_event']['mean'] * 800 / 1e6:.0f} M clusters, "
  f"{c['objects_pt_ge_1'] * 800 / 1e3:.0f}k objects pT ≥ 1 GeV | {H['clusters_per_event']['mean'] * 350 / 1e6:.0f} M |")
open(os.path.join(C.OUT, "census_tables.md"), "w").write("\n".join(L) + "\n")
print("\n".join(L))
