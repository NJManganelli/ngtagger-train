"""Compact markdown tables for COUNTS.md from the outputs of count_study.py and count_slim.py."""
import json

import numpy as np

from analyze import CHAINS, MASKS, OUT, RB, RL, load_study, sub

SP = ["AAAA", "AAAI", "IAAA"]


def wil(k, n):
    if n == 0:
        return "0/0"
    p = k / n
    c = (p + 1 / (2 * n)) / (1 + 1 / n)
    h = np.sqrt(p * (1 - p) / n + 1 / (4 * n * n)) / (1 + 1 / n)
    return f"{k}/{n} = {100 * p:.0f} % ({100 * max(c - h, 0):.0f}-{100 * (c + h):.0f})"


def pct(k, n):
    if n == 0:
        return "-"
    p = k / n
    return f"{100 * p:.0f} ± {100 * np.sqrt(max(p * (1 - p), 1e-9) / n):.0f} %"


def hw(x, unit=1e4):
    """68 % half-width in micrometres with a bootstrap-free uncertainty estimate hw / sqrt(n) * 1.3; n < 20: none."""
    x = x[np.isfinite(x)]
    if len(x) < 20:
        return f"(n={len(x)})"
    h = 0.5 * (np.percentile(x, 84) - np.percentile(x, 16)) * unit
    return f"{h:.0f} ± {1.3 * h / np.sqrt(len(x)):.0f}"


def rsel(r, i):
    return (r >= RB[i]) & (r < RB[i + 1]) if i is not None else np.ones(len(r), bool)


def study():
    S = {m: load_study(m) for m in MASKS}
    for origin, oname in ((0, "hard interaction"), (1, "in-time pileup")):
        for c in CHAINS:
            P = {m: sub(S[m][5], "pion") for m in MASKS}
            sel = {m: (P[m]["origin"] == origin) & (P[m]["pt"] > 2) & (np.abs(P[m]["eta"]) < 2.4) for m in MASKS}
            print(f"\n**Study tier, {c} chain, pions of {oname} K0S (pT > 2 GeV, |eta| < 2.4)**\n")
            print("| decay radius (cm) | pions | with an outer-tracker track | d0 / z0 half-width of that track (um) | "
                  + " | ".join(f"{m}: >= 1 own SmartPixels hit; accepted hits (own); refit d0 / z0 half-width (um)" for m in SP) + " |")
            print("|---|---|---|---|" + "---|" * len(SP))
            for i in list(range(len(RL))) + [None]:
                row = []
                for m in MASKS:
                    p, q = P[m], sel[m] & rsel(P[m]["k0_r"], i)
                    t = q & (p[f"{c}_n_ot"] > 0)
                    if m == "IIII":
                        n0, k0 = int(q.sum()), int(t.sum())
                        row += [RL[i] if i is not None else "all", str(n0), wil(k0, n0),
                                f"{hw(p[f'{c}_ot_d0'][t] - p['d0'][t])} / {hw(p[f'{c}_ot_z0'][t] - p['z0'][t])}"]
                        continue
                    assert int(q.sum()) == n0
                    own = t & (p[f"{c}_n_hits_own"] > 0)
                    rf = t & (p[f"{c}_refit"] > 0) & (p[f"{c}_n_hits"] > 0)
                    mh = f"{p[f'{c}_n_hits'][t].mean():.1f} ({p[f'{c}_n_hits_own'][t].mean():.1f})" if t.sum() else "-"
                    row.append(f"{pct(int(own.sum()), n0)}; {mh}; {hw(p[f'{c}_sp_d0'][rf] - p['d0'][rf])} / {hw(p[f'{c}_sp_z0'][rf] - p['z0'][rf])}")
                    if int(t.sum()) != k0:
                        row[-1] += f" [track count {int(t.sum())}]"
                print("| " + " | ".join(row) + " |")
    # pairs
    print("\n**Study tier: hard-interaction K0S with both pions pT > 2 GeV, |eta| < 2.4 (408): both pions tracked**\n")
    print("| chain | detector scenario | both pions have a track | both have a track with >= 1 own SmartPixels hit |\n|---|---|---|---|")
    summ = json.load(open(f"{OUT}/summary_study.json"))
    for c in CHAINS:
        for m in MASKS:
            n, a, b = summ[f"pairs/{m}/{c}"]
            print(f"| {c} | {m} | {wil(a, n)} | {wil(b, n) if m != 'IIII' else 'no SmartPixels layers'} |")
    # generic
    gen = S["AAAA"][4]
    n_ev = S["AAAA"][0]["events"]
    print(f"\n**Study tier, AAAA: all in-time charged particles with pT > 2 GeV, |eta| < 2.4 ({n_ev} events)**\n")
    print("| species | production radius (cm) | particles (from the hard interaction) | prompt track | extended track | extended refit with accepted SmartPixels hits |\n|---|---|---|---|---|---|")
    rl = ["r < 1", "1-3", "3-10", "10-30", "30-60", "60-120", "> 120"]
    for spc in ("pion", "kaon", "proton", "electron", "muon"):
        for ri in range(5):
            t, nh = {}, 0
            for o in ("hard", "pileup_in_time"):
                g = gen.get(f"{o}/{spc}/r{ri}", {})
                nh += g.get("n", 0) if o == "hard" else 0
                for kk, vv in g.items():
                    t[kk] = t.get(kk, 0) + vv
            if t.get("n", 0):
                print(f"| {spc} | {rl[ri]} | {t['n']} ({nh}) | " + " | ".join(f"{100 * t[k] / t['n']:.0f} %" for k in ("prompt_track", "extended_track", "extended_refit_with_hits")) + " |")
    tot = sum(v["n"] for v in gen.values())
    print(f"\ntotal {tot} = {tot / n_ev:.0f} per event; from the hard interaction {sum(v['n'] for k, v in gen.items() if k.startswith('hard')) / n_ev:.0f} per event")
    # chain candidates
    print("\n**Study tier: J/psi from a b hadron with a hard-interaction K0S -> pi+ pi- whose line of flight passes within 1 um of the J/psi vertex**\n")
    for j in S["AAAA"][2]:
        for k in j["k0s_candidates"]:
            if j["from_b"] and k["line_to_jpsi_vertex_cm"] < 1e-4 and k["forward"]:
                print(f"- b hadron {j['b_ancestor_pdgId']}, J/psi pT {j['pt']:.1f} GeV, J/psi -> mu mu: {j['to_mumu']}; K0S pT {k['k0_pt']:.1f} GeV decaying at r = {k['k0_r']:.1f} cm; "
                      f"m(J/psi K0S) = {k['mass']:.3f} GeV")
    print("J/psi from b:", sum(j["from_b"] for j in S["AAAA"][2]),
          "; exclusive (|m - 5.280| or |m - 5.367| < 0.03):",
          sum(1 for j in S["AAAA"][2] for k in j["k0s_candidates"] if min(abs(k["mass"] - 5.2797), abs(k["mass"] - 5.3669)) < 0.03 and k["line_to_jpsi_vertex_cm"] < 1e-3))
    print("J/psi from b with a neutral K0S tracking particle descending from the same b hadron:",
          sum(1 for j in S["AAAA"][2] if j["k0s_tp_same_b_hadron"]))


def slim():
    D = {m: json.load(open(f"{OUT}/slim_{m}.json")) for m in MASKS}
    Z = {m: np.load(f"{OUT}/slim_{m}.npz") for m in MASKS}
    c0 = D["IIII"]["counters"]
    for m in MASKS:
        for k in c0:
            if k.startswith(("jpsi", "b_mesons", "events_with")):
                assert D[m]["counters"][k] == c0[k], (m, k)
    n_ev = c0["events"]
    print(f"\n## slim tier, {n_ev} common events; generator counts identical in the four detector scenarios: checked")
    print({k: v for k, v in c0.items() if k.startswith(("jpsi", "b_mesons", "events_with"))})
    J = D["IIII"]["jpsi"]
    jp = np.array([j["pt"] for j in J])
    je = np.array([j["eta"] for j in J])
    fb = np.array([j["from_b"] for j in J])
    mm = np.array([j["to_mumu"] for j in J])
    print(f"J/psi: {len(J)}; from b {fb.sum()}; not from b {(~fb).sum()}; |eta|<2.4: {(abs(je) < 2.4).sum()}; pT 16/50/84 (from b): {np.round(np.percentile(jp[fb], [16, 50, 84]), 1)}; "
          f"(not from b): {np.round(np.percentile(jp[~fb], [16, 50, 84]), 1)}; pT hist [0,5,10,20,40,80,inf) all: {np.histogram(jp, [0, 5, 10, 20, 40, 80, 1e9])[0].tolist()}")
    print("b ancestor species of J/psi:", {str(k): int(v) for k, v in zip(*np.unique([abs(j['b_ancestor_pdgId']) for j in J], return_counts=True))})
    print("J/psi -> mu mu:", int(mm.sum()), "from b", int((mm & fb).sum()), "; both muons pT>2,|eta|<2.4:",
          sum(1 for j in J if j["to_mumu"] and min(j["muon_pt"]) > 2 and max(np.abs(j["muon_eta"])) < 2.4),
          "; of these from b:", sum(1 for j in J if j["to_mumu"] and j["from_b"] and min(j["muon_pt"]) > 2 and max(np.abs(j["muon_eta"])) < 2.4))
    print("J/psi -> e e:", sum(1 for j in J if sorted(j["daughters"]) == [-11, 11]))
    b = np.array([(x["pdgId"], x["pt"], x["eta"]) for x in D["IIII"]["b_mesons"]])
    for sp_, name in ((511, "B0"), (531, "B_s")):
        q = np.abs(b[:, 0]) == sp_
        h = np.histogram(b[q, 1], [0, 10, 20, 40, 80, 1e9])[0]
        print(f"{name}: {q.sum()} ({q.sum() / n_ev:.2f}/event), events with >= 1: {c0[f'events_with/{sp_}']}; |eta| < 2.4: {(np.abs(b[q, 2]) < 2.4).sum()}; "
              f"pT 16/50/84 %: {np.round(np.percentile(b[q, 1], [16, 50, 84]), 1)} GeV; pT shares [0-10, 10-20, 20-40, 40-80, > 80 GeV]: {np.round(100 * h / h.sum(), 1).tolist()}")
    np.save(f"{OUT}/slim_b_mesons_pdg_pt_eta.npy", b.astype(np.float32))

    # muons
    print("\n**Slim tier: muons of J/psi -> mu mu with pT > 2 GeV and |eta| < 2.4**\n")
    print("| chain | detector scenario | muons | with an outer-tracker track | d0 / z0 half-width of that track (um) | >= 1 own SmartPixels hit | mean accepted hits (own) | refit d0 / z0 half-width (um) |\n|---|---|---|---|---|---|---|---|")
    for c in CHAINS:
        for m in MASKS:
            M = {k[5:]: Z[m][k] for k in Z[m].files if k.startswith("muon_")}
            q = (M["pt"] > 2) & (np.abs(M["eta"]) < 2.4)
            t = q & (M[f"{c}_n_ot"] > 0)
            own = t & (M[f"{c}_n_hits_own"] > 0)
            print(f"| {c} | {m} | {q.sum()} | {wil(int(t.sum()), int(q.sum()))} | {hw(M[f'{c}_ot_d0'][t] - M[f'{c}_d0'][t])} / {hw(M[f'{c}_ot_z0'][t] - M[f'{c}_z0'][t])} | "
                  + (f"{wil(int(own.sum()), int(q.sum()))} | {M[f'{c}_n_hits'][t].mean():.1f} ({M[f'{c}_n_hits_own'][t].mean():.1f}) | {hw(M[f'{c}_sp_d0'][own] - M[f'{c}_d0'][own])} / {hw(M[f'{c}_sp_z0'][own] - M[f'{c}_z0'][own])} |" if m != "IIII" else "- | - | - |"))
    M = {k[5:]: Z["AAAA"][k] for k in Z["AAAA"].files if k.startswith("muon_")}
    both = (M["pt"] > 2) & (np.abs(M["eta"]) < 2.4) & (M["partner_pt"] > 2) & (np.abs(M["partner_eta"]) < 2.4)
    for c in CHAINS:
        t = (M[f"{c}_n_ot"] > 0)
        pairs = both.reshape(-1, 2)[:, 0]
        tt = t.reshape(-1, 2).all(1)
        print(f"AAAA {c}: J/psi with both muons in acceptance {int(pairs.sum())}, both tracked {int((pairs & tt).sum())}")

    # tracked K0S pions
    for c in CHAINS:
        print(f"\n**Slim tier, {c} chain: K0S with both pions reconstructed as L1 tracks (hard interaction + pileup), per pion track**\n")
        print("| decay radius (cm) | pion tracks in IIII (K0S: hard, pileup) | d0 / z0 half-width of the outer-tracker track (um) | "
              + " | ".join(f"{m}: pion tracks; >= 1 own SmartPixels hit; accepted hits (own); refit d0 / z0 half-width (um)" for m in SP) + " |")
        print("|---|---|---|" + "---|" * len(SP))
        for i in list(range(len(RL))) + [None]:
            row = [RL[i] if i is not None else "all"]
            for m in MASKS:
                p = {k[len(c) + 6:]: Z[m][k] for k in Z[m].files if k.startswith(f"pion_{c}_")}
                q = rsel(p["k0_r"], i)
                if m == "IIII":
                    row += [f"{int(q.sum())} ({int((q & (p['origin'] == 0)).sum()) // 2}, {int((q & (p['origin'] == 1)).sum()) // 2})",
                            f"{hw(p['ot_d0'][q] - p['d0'][q])} / {hw(p['ot_z0'][q] - p['z0'][q])}"]
                    continue
                own = q & (p["n_hits_own"] > 0)
                rf = q & (p["refit"] > 0) & (p["n_hits"] > 0)
                row.append(f"{int(q.sum())}; {pct(int(own.sum()), int(q.sum()))}; {p['n_hits'][q].mean():.1f} ({p['n_hits_own'][q].mean():.1f}); "
                           f"{hw(p['sp_d0'][rf] - p['d0'][rf])} / {hw(p['sp_z0'][rf] - p['z0'][rf])}")
            print("| " + " | ".join(row) + " |")
        for m in MASKS:
            cc = D[m]["counters"]
            print(f"  {m}: K0S with both pions tracked: hard {cc[f'{c}/k0s_both_pions_tracked/hard']}, pileup {cc[f'{c}/k0s_both_pions_tracked/pileup']}; "
                  f"sideband {cc[f'{c}/tracked_pion_pair_vertices_sideband_0.45_0.55']}; events with J/psi and such a hard K0S {cc[f'{c}/events_with/jpsi_and_tracked_hard_k0s']}, "
                  f"with J/psi -> mu mu {cc[f'{c}/events_with/jpsi_to_mumu_and_tracked_hard_k0s']}")
    print("\n**Slim tier: J/psi from a b hadron with a tracked hard-interaction K0S whose line of flight passes within 1 um of the J/psi vertex**\n")
    for m in MASKS:
        for c in CHAINS:
            n = 0
            for j in D[m]["jpsi"]:
                for k in j[f"{c}_tracked_hard_k0s"]:
                    if j["from_b"] and k["line_to_jpsi_vertex_cm"] < 1e-4:
                        n += 1
                        if m == "AAAA":
                            print(f"- {c}: b hadron {j['b_ancestor_pdgId']}, J/psi pT {j['pt']:.1f} GeV, J/psi -> mu mu: {j['to_mumu']}"
                                  + (f" (muon pT {j['muon_pt'][0]:.1f}, {j['muon_pt'][1]:.1f} GeV)" if j["to_mumu"] else "")
                                  + f"; K0S pT {k['k0_pt']:.1f} GeV at r = {k['k0_r']:.1f} cm; m(J/psi K0S) = {k['mass']:.3f} GeV")
            excl = sum(1 for j in D[m]["jpsi"] for k in j[f"{c}_tracked_hard_k0s"]
                       if min(abs(k["mass"] - 5.2797), abs(k["mass"] - 5.3669)) < 0.03 and k["line_to_jpsi_vertex_cm"] < 1e-3)
            print(f"  {m} {c}: {n} such chains; exclusive two-body (mass at B0 or B_s): {excl}")


if __name__ == "__main__":
    study()
    slim()
