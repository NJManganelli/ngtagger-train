"""Tables and plots from the outputs of count_study.py and count_slim.py. Prints markdown; writes summary.json and
the PNG plots of doc-archive/l1-flow-bphys-study/."""
import glob
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
DOC = os.path.expanduser("~/smartpixels/doc-archive/l1-flow-bphys-study")
MASKS = ["IIII", "AAAA", "AAAI", "IAAA"]
CHAINS = ["prompt", "extended"]
RB = [0, 1, 3, 10, 30, 1e9]
RL = ["r < 1", "1-3", "3-10", "10-30", "> 30"]
BLUE, ORANGE, AQUA, INK, MUTED = "#2a78d6", "#eb6834", "#1baf7a", "#0b0b0b", "#52514e"


def eff(k, n):
    """k/n with a Wilson 68 % interval half-width, as text."""
    if n == 0:
        return "- (0)"
    p = k / n
    z = 1.0
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return f"{k}/{n} = {100 * p:.0f} % (68 % interval {100 * (c - h):.0f}-{100 * (c + h):.0f})"


def hw(x):
    """68 % half-width: half the distance between the 16th and 84th percentiles; with its count."""
    x = x[np.isfinite(x)]
    if len(x) < 10:
        return f"n={len(x)}: too few"
    return f"{0.5 * (np.percentile(x, 84) - np.percentile(x, 16)):.3g} (n={len(x)})"


def load_study(mask):
    cnt, hist, jpsi, bm, gen = {}, {}, [], [], {}
    rec = {}
    for p in sorted(glob.glob(f"{OUT}/study_{mask}_f*.json")):
        d = json.load(open(p))
        for k, v in d["counters"].items():
            cnt[k] = cnt.get(k, 0) + v
        for k, v in d["hist"].items():
            hist[k] = hist.get(k, 0) + np.array(v)
        jpsi += d["jpsi"]
        bm += d["b_mesons"]
        for k, v in d["generic"].items():
            g = gen.setdefault(k, {})
            for kk, vv in v.items():
                g[kk] = g.get(kk, 0) + vv
        z = np.load(p.replace(".json", ".npz"))
        for k in z.files:
            rec.setdefault(k, []).append(z[k])
    rec = {k: np.concatenate(v) for k, v in rec.items()}
    return cnt, hist, jpsi, bm, gen, rec, d["bins"]


def sub(rec, kind):
    return {k[len(kind) + 1:]: v for k, v in rec.items() if k.startswith(kind + "_")}


def pion_table(P, sel, title, masks_have_refit=True):
    print(f"\n**{title}**\n")
    print("| decay radius (cm) | pions | outer-tracker track | refit, >= 1 accepted SmartPixels hit | >= 1 accepted hit that is the pion's own | mean accepted hits (own) | d0 half-width outer-tracker / refit (cm) | z0 half-width outer-tracker / refit (cm) |")
    print("|---|---|---|---|---|---|---|---|")
    for i in list(range(len(RL))) + [None]:
        q = sel & ((P["k0_r"] >= RB[i]) & (P["k0_r"] < RB[i + 1]) if i is not None else True)
        n = int(q.sum())
        m = q & (P["n_ot"] > 0)
        r1 = m & (P["refit"] > 0) & (P["n_hits"] > 0)
        o1 = m & (P["n_hits_own"] > 0)
        mh = f"{P['n_hits'][m].mean():.2f} ({P['n_hits_own'][m].mean():.2f})" if m.sum() else "-"
        print(f"| {RL[i] if i is not None else 'all'} | {n} | {eff(int(m.sum()), n)} | {eff(int(r1.sum()), n)} | {eff(int(o1.sum()), n)} | {mh} | "
              f"{hw(P['ot_d0'][m] - P['d0'][m])} / {hw(P['sp_d0'][r1] - P['d0'][r1])} | {hw(P['ot_z0'][m] - P['z0'][m])} / {hw(P['sp_z0'][r1] - P['z0'][r1])} |")


def main():
    S = {m: load_study(m) for m in MASKS}
    cnt, hist, jpsi, bm, gen, rec, bins = S["AAAA"]
    n_ev = cnt["events"]
    summary = {"study_tier_events": n_ev}
    for m in MASKS:                              # truth is the same in the four detector scenarios
        for k in cnt:
            if k.startswith(("k0s_pipi", "jpsi", "b_mesons", "events_with")):
                assert S[m][0][k] == cnt[k], (m, k)
    print(f"## study tier, {n_ev} events; truth counters identical in the four detector scenarios: checked\n")
    print("| K0S -> pi+ pi- | hard interaction | in-time pileup | out-of-time pileup |\n|---|---|---|---|")
    for k in ("all_visible", "abs_eta_lt_2.4", "both_pions_p_gt_1", "both_pions_pt_gt_2_abs_eta_lt_2.4"):
        print(f"| {k} | " + " | ".join(f"{cnt[f'k0s_pipi/{o}/{k}']} ({cnt[f'k0s_pipi/{o}/{k}'] / n_ev:.2f}/event)"
                                       for o in ("hard", "pileup_in_time", "pileup_out_of_time")) + " |")
    print("\nsideband (0.45-0.55 GeV outside +-1 MeV):", cnt["pion_pair_vertices_sideband_0.45_0.55"],
          "of", cnt["pion_pair_vertices"], "two-pion vertices")
    for o in ("hard", "pileup_in_time"):
        for sel in ("all_visible", "abs_eta_lt_2.4", "both_pions_p_gt_1", "both_pions_pt_gt_2_abs_eta_lt_2.4"):
            for v in ("pt", "r"):
                h = hist[f"k0s_pipi/{o}/{sel}/{v}"]
                b = bins[v]
                tot = h.sum()
                if v == "r":
                    cum = np.cumsum(h) / max(tot, 1)
                    print(f"{o} {sel} r: n={tot}; share inside 1/3/10/30/60/120 cm: " + ", ".join(f"{100 * c:.1f} %" for c in cum[:6]))
                    summary[f"r_cumulative/{o}/{sel}"] = cum[:6].tolist()
                else:
                    print(f"{o} {sel} pT bins {b[:-1]}: {h.tolist()}  shares " + ", ".join(f"{100 * x / max(tot, 1):.1f}" for x in h))
                    summary[f"pt_hist/{o}/{sel}"] = h.tolist()
    print("hard all_visible |eta| bins", bins["abs_eta"][:-1], hist["k0s_pipi/hard/all_visible/abs_eta"].tolist())

    print("\n## neutral K0S tracking particles (hard):", {k: v for k, v in cnt.items() if k.startswith("k0s_neutral")})
    print("\n## J/psi:", {k: v for k, v in cnt.items() if k.startswith("jpsi")})
    print("events with:", {k: v for k, v in cnt.items() if k.startswith("events_with")})
    for j in jpsi:
        cands = [c for c in j["k0s_candidates"]]
        disp = float(np.linalg.norm(np.array(j["vertex"]) - np.array(j["primary_vertex"])))
        print(f"  J/psi pt {j['pt']:.1f} eta {j['eta']:.2f} from_b {j['from_b']} ({j['b_ancestor_pdgId']}) mothers {j['mothers'][:3]} daughters {j['daughters']} "
              f"flight {disp:.3f} cm; K0S tp same b hadron {len(j['k0s_tp_same_b_hadron'])}; hard K0S in event {j['n_hard_k0s_pipi_in_event']}; "
              f"K0S line within 100 um of J/psi vertex: {[(round(c['mass'], 3), round(c['k0_pt'], 2), round(c['k0_r'], 1), round(1e4 * c['line_to_jpsi_vertex_cm'])) for c in cands if c['line_to_jpsi_vertex_cm'] < 0.01]}"
              + (f" muons pt {j['muon_pt']} eta {j['muon_eta']}" if j["to_mumu"] else ""))
    b = np.array([(x["pdgId"], x["pt"], x["eta"]) for x in bm])
    for sp in (511, 531):
        q = np.abs(b[:, 0]) == sp
        print(f"\n{sp}: n={q.sum()} ({q.sum() / n_ev:.2f}/event), events with >=1: {cnt[f'events_with/{sp}']}; pT percentiles 16/50/84: "
              f"{np.round(np.percentile(b[q, 1], [16, 50, 84]), 1)}; |eta|<2.4: {(np.abs(b[q, 2]) < 2.4).sum()}; pT hist [0,10,20,40,80,inf): "
              f"{np.histogram(b[q, 1], [0, 10, 20, 40, 80, 1e9])[0].tolist()}")

    # ---- track level
    for m in MASKS:
        rec = S[m][5]
        for c in CHAINS:
            P = sub(rec, "pion")
            Pc = {k[len(c) + 1:]: v for k, v in P.items() if k.startswith(c + "_")}
            Pc.update({k: P[k] for k in ("k0_r", "d0", "z0", "pt", "eta", "origin", "partner_pt", "partner_eta", "cluster_mask")})
            acc = (Pc["pt"] > 2) & (np.abs(Pc["eta"]) < 2.4)
            pion_table(Pc, acc & (Pc["origin"] == 0), f"{m}, {c} chain: pions of hard-interaction K0S, pT > 2 GeV, |eta| < 2.4")
            pion_table(Pc, acc & (Pc["origin"] == 1), f"{m}, {c} chain: pions of in-time pileup K0S, pT > 2 GeV, |eta| < 2.4")
            both = acc & (Pc["partner_pt"] > 2) & (np.abs(Pc["partner_eta"]) < 2.4) & (Pc["origin"] == 0)
            # pair level: both pions tracked (records come in pairs: first half pi-, second half pi+ per event)
            key = np.stack([P["run"], P["lumi"], P["event"], P["k0_id"], P["origin"]], 1)
            _, inv = np.unique(key[both], axis=0, return_inverse=True)
            nm = np.bincount(inv, weights=(Pc["n_ot"][both] > 0))
            nr = np.bincount(inv, weights=((Pc["n_ot"][both] > 0) & (Pc["n_hits_own"][both] > 0)))
            print(f"\n{m} {c}: hard K0S with both pions in acceptance: {len(nm)}; both pions tracked: {eff(int((nm == 2).sum()), len(nm))}; "
                  f"both tracked with >= 1 own SmartPixels hit each: {eff(int((nr == 2).sum()), len(nm))}")
            summary[f"pairs/{m}/{c}"] = [int(len(nm)), int((nm == 2).sum()), int((nr == 2).sum())]
            if c == "prompt" and m == "AAAA":
                cm = Pc["cluster_mask"][acc & (Pc["origin"] == 0)]
                nl = np.array([bin(int(x)).count("1") for x in cm])
                rr = Pc["k0_r"][acc & (Pc["origin"] == 0)]
                print("\nSmartPixels surfaces with a cluster owned by the pion (any track or none), hard pions in acceptance, by decay radius:")
                for i in range(len(RL)):
                    q = (rr >= RB[i]) & (rr < RB[i + 1])
                    print(f"  {RL[i]} cm: n={q.sum()}, with >=1 surface {int((nl[q] > 0).sum())}, >=2 {int((nl[q] > 1).sum())}, >=3 {int((nl[q] > 2).sum())}, mean {nl[q].mean() if q.sum() else 0:.2f}")
            M = sub(rec, "muon")
            if M:
                print(f"{m} {c}: muons of J/psi: " + "; ".join(
                    f"pt {M['pt'][i]:.1f} eta {M['eta'][i]:.2f} track {int(M[c + '_n_ot'][i] > 0)} hits {int(M[c + '_n_hits'][i])} own {int(M[c + '_n_hits_own'][i])}"
                    for i in range(len(M["pt"]))))
        # generic charged particles
        gen = S[m][4]
        print(f"\n**{m}: generic charged particles, pT > 2 GeV, |eta| < 2.4, in-time (hard + pileup), by production radius**\n")
        print("| species | production radius (cm) | particles | prompt track | prompt refit with hits | extended track | extended refit with hits |\n|---|---|---|---|---|---|---|")
        rl = ["r < 1", "1-3", "3-10", "10-30", "30-60", "60-120", "> 120"]
        for spc in ("pion", "kaon", "proton", "electron", "muon"):
            for ri in range(7):
                t = {}
                for o in ("hard", "pileup_in_time"):
                    for kk, vv in gen.get(f"{o}/{spc}/r{ri}", {}).items():
                        t[kk] = t.get(kk, 0) + vv
                if t.get("n", 0) and (spc in ("pion", "muon") or ri == 0):
                    print(f"| {spc} | {rl[ri]} | {t['n']} | " + " | ".join(f"{t[k]} ({100 * t[k] / t['n']:.0f} %)" for k in ("prompt_track", "prompt_refit_with_hits", "extended_track", "extended_refit_with_hits")) + " |")
        tot = sum(v["n"] for k, v in gen.items())
        print(f"total {tot} ({tot / n_ev:.0f}/event); hard interaction {sum(v['n'] for k, v in gen.items() if k.startswith('hard'))}")

    # ---- plots
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": MUTED,
                         "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "figure.facecolor": "#fcfcfb",
                         "axes.facecolor": "#fcfcfb", "axes.grid": True, "grid.color": "#e6e5e0", "grid.linewidth": 0.6})
    cnt, hist, jpsi, bm, gen, rec, bins = S["AAAA"]
    P = sub(rec, "pion")
    hard = P["origin"] == 0
    one = hard & (P["charge"] > 0)                       # one entry per K0S
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    e = np.logspace(-1, 2.1, 32)
    ax[0].hist(P["k0_r"][one], bins=e, histtype="step", color=BLUE, lw=2, label=f"all visible ({one.sum()})")
    b2 = one & (P["pt"] > 2) & (abs(P["eta"]) < 2.4) & (P["partner_pt"] > 2) & (abs(P["partner_eta"]) < 2.4)
    ax[0].hist(P["k0_r"][b2], bins=e, histtype="step", color=ORANGE, lw=2, label=f"both pions pT > 2 GeV, |eta| < 2.4 ({b2.sum()})")
    for r_ in (2.85, 5.95, 10.3, 14.5):
        ax[0].axvline(r_, color=MUTED, lw=0.8, ls="--")
    ax[0].text(16, ax[0].get_ylim()[1] * 0.93, "SmartPixels barrel\nlayers 1-4 (dashed)", color=MUTED, fontsize=8, va="top")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("K0S transverse decay radius (cm)")
    ax[0].set_ylabel(f"K0S -> pi+ pi- per bin, {n_ev} TTbar events")
    ax[0].set_title("Hard-interaction K0S: where they decay", loc="left", fontsize=10)
    ax[0].legend(frameon=False, fontsize=8, loc="upper left")
    e = np.logspace(-1, 2, 28)
    ax[1].hist(P["k0_pt"][one], bins=e, histtype="step", color=BLUE, lw=2, label="all visible")
    ax[1].hist(P["k0_pt"][b2], bins=e, histtype="step", color=ORANGE, lw=2, label="both pions pT > 2 GeV, |eta| < 2.4")
    ax[1].set_xscale("log")
    ax[1].set_xlabel("K0S pT (GeV)")
    ax[1].set_ylabel("K0S -> pi+ pi- per bin")
    ax[1].set_title("Hard-interaction K0S: pT", loc="left", fontsize=10)
    ax[1].legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(DOC, "k0s_radius_pt.png"), dpi=140)

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    x = np.arange(len(RL))
    for a_, c in zip(ax, CHAINS):
        for m, col, off in (("IIII", MUTED, -0.2), ("AAAA", BLUE, 0.0)):
            Pm = sub(S[m][5], "pion")
            sel = (Pm["origin"] == 0) & (Pm["pt"] > 2) & (abs(Pm["eta"]) < 2.4)
            for what, mk, lab in (("track", "o", "outer-tracker track"), ("own", "s", ">= 1 own SmartPixels hit")):
                if what == "own" and m == "IIII":
                    continue
                y, lo, hi = [], [], []
                for i in range(len(RL)):
                    q = sel & (Pm["k0_r"] >= RB[i]) & (Pm["k0_r"] < RB[i + 1])
                    n = q.sum()
                    k = (q & (Pm[f"{c}_n_ot"] > 0) & ((Pm[f"{c}_n_hits_own"] > 0) if what == "own" else True)).sum()
                    p = k / n
                    cc = (p + 1 / (2 * n)) / (1 + 1 / n)
                    h = np.sqrt(p * (1 - p) / n + 1 / (4 * n * n)) / (1 + 1 / n)
                    y.append(p), lo.append(p - (cc - h)), hi.append(cc + h - p)
                colr = ORANGE if what == "own" else col
                a_.errorbar(x + off + (0.2 if what == "own" else 0), y, yerr=[lo, hi], fmt=mk, color=colr, ms=6, lw=1.5,
                            label=f"{m}: {lab}")
        a_.set_xticks(x)
        a_.set_xticklabels(RL)
        a_.set_xlabel("K0S transverse decay radius (cm)")
        a_.set_title(f"{c} chain", loc="left", fontsize=10)
        a_.set_ylim(0, 1)
    ax[0].set_ylabel("fraction of pions (pT > 2 GeV, |eta| < 2.4)")
    ax[1].legend(frameon=False, fontsize=8)
    fig.suptitle(f"Pions of hard-interaction K0S that get an L1 track, {n_ev} TTbar events (68 % intervals)", x=0.01, ha="left", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(DOC, "k0s_pion_track_fraction.png"), dpi=140)
    json.dump(summary, open(os.path.join(OUT, "summary_study.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
