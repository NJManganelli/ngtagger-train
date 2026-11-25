"""Arithmetic of the FPGA resource estimate (explained/hardware.md). Every input is labelled: LOOKED UP (with source),
MEASURED (this study) or ESTIMATED / ASSUMED. Prints markdown tables; writes out/hw_estimate.json.

Throughput: one SmartPixels-side processing unit per track-finding processor (TFP) sees that TFP's tracks: 9 phi
sectors x 18x time multiplexing (one event every 18 x 25 ns), 2 links each with up to 104 tracks.
Resource model (ESTIMATED, hls4ml-style): every multiplication of the per-track arithmetic is one multiplier
operation; a pipelined design accepting T tracks per clock needs T x M multipliers busy every clock, whatever the reuse
factor (reuse R lowers the multipliers per instance by R and raises the instances needed by R).
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

# ---- LOOKED UP ---------------------------------------------------------------------------------------------------
VU13P = {"DSP": 12288, "LUT": 1728000, "FF": 3456000, "BRAM36": 2688, "URAM": 1280}   # fpgadeveloper AXVU13P page,
# consistent with the AMD UltraScale+ selection guide (94.5 Mb block RAM = 2,688 x 36 Kb; 1,728K LUT; 12,288 DSP)
KF_A = {"DSP_frac": 0.03, "LUT_frac": 0.01, "FF_frac": 0.01, "BRAM_frac": 0.06, "latency_ns": 894, "clock_MHz": 360}
# T. Schuh, "CMS Phase-2 Trigger Upgrade Using a track finder at Level-1", 2 March 2023 (DESY indico): Kalman filter of
# the alternative (Hough-transform based, prompt pT > 3 GeV) chain on a single VU13P at 360 MHz. Not the baseline chain.
KF_B = {"DSP_per_updater_4par": 52, "DSP_per_updater_5par": 67, "BRAM_per_updater_5par": 2.0, "workers_per_TFP_max": 18,
        "stubs_per_track": (4, 6)}
# T. James et al., arXiv:1910.12668 (2019): KF state updater per stub update, one stub per clock per worker,
# "no more than 18 [workers] per TFP", 4-6 stubs per track.
NEWER = {"Versal Premium VP1802 (7 nm, first Versal generation)": {"DSP": 14352, "LUT": 3360000},
         "Versal Premium Gen 2, largest published (family 'up to')": {"DSP": 7616, "LUT": 1496448}}
# VP1802: LUT 3,360K (iWave SoM page); DSP engines 14,352 (AMD Versal Premium table, read through a search summary,
# NOT verified on the page). Gen 2: cnx-software 2024-11-14 summary of AMD's family table ("up to").

# ---- PHYSICIST'S NUMBERS + ASSUMED CLOCK -----------------------------------------------------------------------------
T_EVENT_NS = 18 * 25.0
TRACKS_CAP = 2 * 104
TRACKS_MEAN = 187.4 / 9          # MEASURED: prompt OT tracks per TTbar event at 200 pileup, per phi sector
CLOCKS = (240.0, 360.0)          # 240 MHz: the baseline TFP firmware target (Schuh 2023); 360 MHz: the alternative chain


def main():
    D = json.load(open(os.path.join(C.OUT, "model_description.json")))
    kf_dsp = KF_A["DSP_frac"] * VU13P["DSP"]
    out = {"throughput": {}, "models": {}}
    for f in CLOCKS:
        clk = T_EVENT_NS * f / 1000.0
        out["throughput"][f] = {"clocks_per_event": clk, "tracks_per_clock_capacity": TRACKS_CAP / clk,
                                "tracks_per_clock_mean": TRACKS_MEAN / clk}
    T_cap = out["throughput"][240.0]["tracks_per_clock_capacity"]
    T_mean = out["throughput"][240.0]["tracks_per_clock_mean"]
    # per-track multiplications at the PROVISIONED (maximum) cluster count
    M = {"Kalman refit, 8 inner-tracker updates (estimate)": 8 * KF_B["DSP_per_updater_5par"] + 2 * (32 + 7 * 16),
         "window search (estimate)": 8 * 12 + 2 * 2 * (32 + 7 * 16)}
    for name, e in D["models"].items():
        if "jet tagger" in name:
            continue
        M[name] = e["macs"]["AAAA_max"]["total"]
    rows = []
    for name, m in M.items():
        d_cap, d_mean = T_cap * m, T_mean * m
        r = {"mult_per_track": m, "DSP_capacity": d_cap, "DSP_mean": d_mean,
             "VU13P_fraction_capacity": d_cap / VU13P["DSP"], "VU13P_fraction_mean": d_mean / VU13P["DSP"],
             "ratio_to_KF_A": d_cap / kf_dsp}
        for dev, cap in NEWER.items():
            r[f"factor_1x {dev}"] = d_cap / cap["DSP"]
            r[f"factor_4x {dev}"] = d_cap / (4 * cap["DSP"])
            r[f"factor_1x_int8x2 {dev}"] = d_cap / (2 * cap["DSP"])
        out["models"][name] = r
        rows.append((name, r))
    json.dump(out, open(os.path.join(C.OUT, "hw_estimate.json"), "w"), indent=1)
    print(json.dumps(out["throughput"], indent=1))
    print("KF (A) DSPs", kf_dsp, "LUT", KF_A["LUT_frac"] * VU13P["LUT"], "FF", KF_A["FF_frac"] * VU13P["FF"],
          "BRAM", KF_A["BRAM_frac"] * VU13P["BRAM36"])
    print("KF (B) DSPs 18 workers x 52/67:", 18 * 52, 18 * 67)
    print("| model | multiplications per track (provisioned) | DSPs at capacity (240 MHz) | VU13P fraction | "
          "x the KF's DSPs | VP1802: 1 device / 4 devices / 1 device INT8x2 | Gen 2 max: 1 / 4 / 1 INT8x2 | DSPs at mean occupancy |")
    for name, r in rows:
        k = list(NEWER)
        print(f"| {name} | {r['mult_per_track']:,} | {r['DSP_capacity']:,.0f} | {r['VU13P_fraction_capacity']:.2f} | "
              f"{r['ratio_to_KF_A']:,.0f} | {r[f'factor_1x {k[0]}']:.1f} / {r[f'factor_4x {k[0]}']:.1f} / "
              f"{r[f'factor_1x_int8x2 {k[0]}']:.1f} | {r[f'factor_1x {k[1]}']:.1f} / {r[f'factor_4x {k[1]}']:.1f} / "
              f"{r[f'factor_1x_int8x2 {k[1]}']:.1f} | {r['DSP_mean']:,.0f} |")


if __name__ == "__main__":
    main()


def windowed(names_map):
    """fisherTracks: tracks inside the z0 window ('gtt2', OT-only vertex) processed per processor per event, with a
    truncation at N; DSPs = multiplications x N / 108 (240 MHz). MEASURED occupancies: out/fishertracks_window.json."""
    D = json.load(open(os.path.join(C.OUT, "model_description.json")))
    M = {"seedlessRefit-like Kalman refit, 8 inner-tracker updates (estimate)": 8 * KF_B["DSP_per_updater_5par"] + 2 * (32 + 7 * 16),
         "window search (estimate)": 8 * 12 + 2 * 2 * (32 + 7 * 16)}
    for old, new in names_map.items():
        M[new] = D["models"][old]["macs"]["AAAA_max"]["total"]
    rows = []
    for name, m in M.items():
        r = {"mult": m}
        for N in (208, 32, 24):
            T = N / 108.0
            d = T * m
            r[N] = {"tracks_per_clock": T, "DSP": d, "VU13P": d / VU13P["DSP"],
                    "VP1802_1": d / NEWER["Versal Premium VP1802 (7 nm, first Versal generation)"]["DSP"],
                    "VP1802_4": d / (4 * NEWER["Versal Premium VP1802 (7 nm, first Versal generation)"]["DSP"]),
                    "Gen2_1": d / NEWER["Versal Premium Gen 2, largest published (family 'up to')"]["DSP"]}
        rows.append((name, r))
    json.dump({n: r for n, r in rows}, open(os.path.join(C.OUT, "hw_estimate_windowed.json"), "w"), indent=1)
    print("| network | multiplications per track (provisioned) | N = 208 (link capacity): DSPs / VP1802 factor | N = 32: DSPs / VU13P fraction / VP1802 1 device / 4 devices | N = 24: DSPs / VP1802 1 device |")
    print("|---|---|---|---|---|")
    for name, r in rows:
        a, b, c = r[208], r[32], r[24]
        print(f"| {name} | {r['mult']:,} | {a['DSP']:,.0f} / {a['VP1802_1']:.1f} | {b['DSP']:,.0f} / {b['VU13P']:.2f} / "
              f"{b['VP1802_1']:.2f} / {b['VP1802_4']:.2f} | {c['DSP']:,.0f} / {c['VP1802_1']:.2f} |")


NAMES = {"fit-free, full size": "network fed OT track + vertex + clusters, 1.1M multiplications per track (3.4M at 52 cluster slots)",
         "fit-free, 12x": "network fed OT track + vertex + clusters, 116k (233k at 27 slots)",
         "fit-free, 5.6x": "network fed OT track + vertex + clusters, 56k (128k at 27 slots)",
         "fit-free, 2.5x": "network fed OT track + vertex + clusters, 25k (49k at 27 slots)",
         "refit + classifier network": "network fed the refit's outputs (on top of seedlessRefit), 50k",
         "refit + clusters to the classifier": "network fed the refit's outputs and clusters, 1.1M (3.4M at 52 slots)",
         "OT + vertex only (floor)": "network fed OT track + vertex only, 47k"}

if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "windowed":
    windowed(NAMES)
