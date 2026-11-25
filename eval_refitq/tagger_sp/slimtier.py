"""The grid-produced slim tagger tier (SPTaggerTier) as the tagger study's input (TAGGER_SP_TIER=slim).

  TAGGER_SP_TIER=slim python eval_refitq/tagger_sp/slimtier.py freeze [--samples ttbar htt] [--wait 180]
  TAGGER_SP_TIER=slim python eval_refitq/tagger_sp/slimtier.py status [--samples ttbar htt] [--wait 60]  (writes nothing)

Samples (SAMPLES): ttbar = RelValTTbar_14TeV (100 events per job), htt = RelValQQToHToTauTau_14TeV (50 per job).
Files: <ROOT>/<dataset>/slimtaggertier_slimtaggertier_SP<mask>_<dataset>/<timestamp>/0000/taggertier_<N>.root, one
CRAB task per sample and mask (N = the job number; it does NOT identify the same events in another mask).
A file is USABLE only if
  - complete: its size and mtime are equal across two checks `wait` seconds apart, and its mtime is older than
    `wait` (a file still being copied is never opened);
  - it opens and Events holds the sample's events per job;
  - its markers are right: smartPixelsTier starts with "SPTaggerTier" and the job configuration (ParameterSets)
    names the directory's mask (mask=<MASK>); SmartPixels masks: smartPixelsRefit starts with "v3 ", no accepted IT
    hit on an inactive layer (the OR of L1TSmartPixelsExtTrack_spixLayerHitMask has no bit of an I layer, IL_k /
    ID_k = bits k-1 / k+3) and every track has spixRefitVersion 3; IIII (the OT-only control, a passthrough): no
    smartPixelsRefit marker and no refit columns (its heads are the OT heads on L1TExtTrack).
`freeze` writes, PER SAMPLE, the usable files per mask (cache/slim_inventory_<sample>.json; rejected files with the
reason) and each file's event identities; every run re-scans, so files that arrived since are picked up. Masks are
paired by EVENT IDENTITY WITHIN A SAMPLE: the study uses only the sample's events present in every mask
(cache/slim_common_events_<sample>.npy); a file sharing events with an earlier usable file of its sample and mask (a
resubmitted job) is rejected, so no event enters twice. An identity (run, lumi, event) can repeat across samples
(RelVals), so every key, split and pairing carries the sample; the freeze counts such repeats.
Splits are by event identity and stable as files arrive: per sample, a 64-bit hash of (run, lumi, event) with the
sample's own seeds (HASH_SEEDS; TTbar's are the original ones, so its split is unchanged); test = 20 % of the events,
validation = 10 % of the rest.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

ROOT = os.environ.get("SLIMTIER_ROOT", "/Volumes/NJM256GBSD/smartpixels/slimtaggertier")
# sample: (dataset folder, events per job, the GEN-SIM-DIGI-RAW input as read from the jobs' FrameworkJobReports)
SAMPLES = {
    "ttbar": ("RelValTTbar_14TeV", 100,
              "/RelValTTbar_14TeV/CMSSW_20_0_0_pre1-PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU_16Aug26-v3"
              "/GEN-SIM-DIGI-RAW"),
    "htt": ("RelValQQToHToTauTau_14TeV", 50,
            "/RelValQQToHToTauTau_14TeV/CMSSW_20_0_0_pre1-PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU_16Aug26-v3"
            "/GEN-SIM-DIGI-RAW"),
}
PATTERN = "{ds}/slimtaggertier_slimtaggertier_SP{mask}_{ds}/*/0000/taggertier_*.root"
TIER_MARK, REFIT_MARK = "SPTaggerTier", "v3 "
EVENT_ID = ("run", "luminosityBlock", "event")
# per sample; TTbar's are the seeds of the first slim-tier run (its split must not change)
HASH_SEEDS = {"ttbar": {"test": 0x5EED_7E57, "val": 0x5EED_0A11, "subset": 0x5EED_5B5E},
              "htt": {"test": 0x7A07_7E57, "val": 0x7A07_0A11, "subset": 0x7A07_5B5E}}
# dev tests only: restrict the masks scanned and the files used per sample and mask (the study uses all)
DEV_MASKS = os.environ.get("SLIMTIER_DEV_MASKS", "").split() or None
DEV_MAX_FILES = int(os.environ.get("SLIMTIER_DEV_MAX_FILES", "0")) or None


def masks():
    return DEV_MASKS or C.MASKS


# SLIMTIER_INVENTORY_DIR: another folder for the frozen inventories and the common events (default: this run's cache).
# The prompt-collection runs of several quantization scenarios share one, so that they all use the same files and events.
# One inventory and one common-events file per sample (since the merge of tagger-slimtier, 2026-11-24; before, one file
# for TTbar alone: slim_inventory.json / slim_common_events.npy).
INVENTORY_DIR = os.environ.get("SLIMTIER_INVENTORY_DIR", "")


def inventory_path(sample):
    return os.path.join(INVENTORY_DIR or os.path.join(C.OUT, "cache"), f"slim_inventory_{sample}.json")


def common_path(sample):
    return os.path.join(INVENTORY_DIR or os.path.join(C.OUT, "cache"), f"slim_common_events_{sample}.npy")


def evid_path(sample, mask, job):
    d = os.path.join(C.OUT, "cache", "slim_evid")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, f"{sample}_{mask}_{job:04d}.npy")


def candidates(sample, mask):
    ds = SAMPLES[sample][0]
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, PATTERN.format(ds=ds, mask=mask)))):
        m = re.search(r"taggertier_(\d+)\.root$", p)
        if m:
            out.append((int(m.group(1)), p))
    out.sort()
    return out[:DEV_MAX_FILES] if DEV_MAX_FILES else out


def stat(p):
    s = os.stat(p)
    return s.st_size, s.st_mtime


def allowed_bits(mask):
    """spixLayerHitMask bits of the ACTIVE layers: letter k (IL_k and ID_k) -> bits k-1 and k+3."""
    return sum((1 << i) | (1 << (i + 4)) for i, c in enumerate(mask) if c == "A")


def config_mask(f):
    """The mask named in the file's job configuration (ParameterSets blob, raw bytes)."""
    br = f["ParameterSets"]["IdToParameterSetsBlobs"]
    raw = b"".join(bytes(br.basket(i).data) for i in range(br.num_baskets))
    found = set(m.decode() for m in re.findall(rb"mask=\+Z\(([AI]{4})\x00\)", raw))
    return found


def check_file(sample, mask, p):
    """(None, event ids) if usable, else (reason, None). Never called on a file still being copied."""
    import awkward as ak
    import uproot

    n_ev = SAMPLES[sample][1]
    try:
        f = uproot.open(p)
        t = f["Events"]
        if t.num_entries != n_ev:
            return f"{t.num_entries} events, not {n_ev}", None
        tier = str(f["smartPixelsTier"])
        if not tier.startswith(TIER_MARK):
            return f"tier marker {tier!r}", None
        cm = config_mask(f)
        if cm != {mask}:
            return f"configured mask {sorted(cm)} != {mask}", None
        keys = set(t.keys())
        if mask == "IIII":                       # the OT-only control: no refit (no marker, no refit columns)
            if "smartPixelsRefit" in [k.split(";")[0] for k in f.keys()]:
                return "IIII with a smartPixelsRefit marker", None
            if any(k.startswith(f"{C.TRACK_TABLE}_spix") for k in keys):
                return "IIII with refit columns", None
            A = t.arrays([*EVENT_ID], library="ak")
        else:
            refit = str(f["smartPixelsRefit"]) if "smartPixelsRefit" in [k.split(";")[0] for k in f.keys()] else ""
            if not refit.startswith(REFIT_MARK):
                return f"refit marker {refit!r}", None
            A = t.arrays([f"{C.TRACK_TABLE}_spixLayerHitMask", f"{C.TRACK_TABLE}_spixRefitVersion",
                          *EVENT_ID], library="ak")
            bits = int(np.bitwise_or.reduce(ak.to_numpy(ak.flatten(A[f"{C.TRACK_TABLE}_spixLayerHitMask"]))
                                            .astype(np.int64), initial=0))
            if bits & ~allowed_bits(mask):
                return f"accepted hits on an inactive layer (layer-hit bits {bits:#010b})", None
            ver = ak.to_numpy(ak.flatten(A[f"{C.TRACK_TABLE}_spixRefitVersion"]))
            if len(ver) and not np.all(ver == 3):
                return f"spixRefitVersion {sorted(set(ver.tolist()))} (not all 3)", None
        ev = np.column_stack([ak.to_numpy(A[c]).astype(np.int64) for c in EVENT_ID])
        return None, ev
    except Exception as e:                                       # a damaged or unreadable file
        return f"unreadable: {type(e).__name__}: {e}"[:300], None


def freeze(samples=("ttbar",), wait=180.0, log=lambda *x: print(*x, flush=True), write=True):
    """Scan, wait, re-scan; per sample, check (and with `write`, record) the usable files of every mask and the
    events common to all masks. Returns {sample: inventory}."""
    for s in samples:
        if s not in SAMPLES:
            raise ValueError(f"no slim-tier sample {s!r} (known: {sorted(SAMPLES)})")
    first = {(s, m): {p: stat(p) for _, p in candidates(s, m)} for s in samples for m in masks()}
    if wait > 0:
        log(f"slim tier: {sum(len(v) for v in first.values())} files seen; waiting {wait:.0f} s for size stability")
        time.sleep(wait)
    now = time.time()
    out, common = {}, {}
    for s in samples:
        inv = {"sample": s, "dataset": SAMPLES[s][2], "root": ROOT, "frozen": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
               "wait_s": wait, "masks": {}}
        sets = {}
        for mask in masks():
            use, rej, seen = [], [], {}
            for job, p in candidates(s, mask):
                st = stat(p)
                if p not in first[(s, mask)] or first[(s, mask)][p] != st or now - st[1] < wait:
                    rej.append({"path": p, "reason": "not stable yet (size/mtime changed or too recent)"})
                    continue
                why, ev = check_file(s, mask, p)
                if why:
                    rej.append({"path": p, "reason": why})
                    continue
                keys = [tuple(r) for r in ev.tolist()]
                if len(set(keys)) != len(keys):
                    rej.append({"path": p, "reason": "duplicate event identities inside the file"})
                    continue
                dup = sorted({seen[k] for k in keys if k in seen})
                if dup:                                              # a resubmitted job: the earlier file is kept
                    rej.append({"path": p, "reason": f"shares events with the usable job(s) {dup} of this mask"})
                    continue
                if write:
                    np.save(evid_path(s, mask, job), ev)
                for k in keys:
                    seen[k] = job
                use.append({"job": job, "path": p, "size": st[0], "mtime": st[1], "n_events": len(keys)})
            jobs = [u["job"] for u in use]
            if len(set(jobs)) != len(jobs):
                raise RuntimeError(f"{s} {mask}: two usable files with one job number (two task directories?)")
            inv["masks"][mask] = {"usable": use, "rejected": rej, "n_events": len(seen)}
            sets[mask] = set(seen)
            log(f"slim tier {s} {mask}: {len(use)} usable files, {len(rej)} rejected, {len(seen)} distinct events")
        cs = set.intersection(*sets.values()) if all(sets.values()) else set()
        common[s] = np.array(sorted(cs), np.int64).reshape(-1, 3)
        inv["common_events"] = int(len(common[s]))
        inv["runs"] = sorted({int(r) for r in common[s][:, 0]}) if len(common[s]) else []
        log(f"slim tier {s}: {len(common[s])} events common to {masks()}")
        out[s] = inv
    rep = repeated_identities(common)
    for s in samples:
        out[s]["identities_also_in_another_sample"] = rep[s]
        if DEV_MASKS or DEV_MAX_FILES:
            out[s]["DEV"] = {"masks": DEV_MASKS, "max_files": DEV_MAX_FILES}
        if write:
            os.makedirs(os.path.dirname(common_path(s)), exist_ok=True)
            np.save(common_path(s), common[s])
            with open(inventory_path(s), "w") as f:
                json.dump(out[s], f, indent=1)
    if len(samples) > 1:
        log(f"slim tier: (run, lumi, event) identities also present in another sample: {rep}")
    return out


def repeated_identities(common):
    """{sample: number of its common-event identities that another sample also holds} (keys carry the sample, so a
    repeat does not merge events; it is only counted)."""
    keys = {s: set(map(tuple, a.tolist())) for s, a in common.items()}
    return {s: len(k & set().union(*(keys[o] for o in keys if o != s))) for s, k in keys.items()}


def frozen_files(sample, mask):
    """[(job, path)] of the frozen usable files of a sample and mask."""
    inv = json.load(open(inventory_path(sample)))
    return [(u["job"], u["path"]) for u in inv["masks"][mask]["usable"]]


_COMMON = {}


def common_keys(sample):
    if sample not in _COMMON:
        _COMMON[sample] = np.sort(key64(np.load(common_path(sample))))
    return _COMMON[sample]


def key64(ev):
    """One int64 per (run, lumi, event) (run < 2^20, lumi < 2^20, event < 2^23 checked); WITHIN one sample."""
    ev = np.asarray(ev, np.int64).reshape(-1, 3)
    if len(ev) and (ev[:, 0].max() >= 1 << 20 or ev[:, 1].max() >= 1 << 20 or ev[:, 2].max() >= 1 << 23):
        raise ValueError("run / lumi / event beyond the key range")
    return (ev[:, 0] << 43) | (ev[:, 1] << 23) | ev[:, 2]


def in_common(sample, ev):
    k = key64(ev)
    c = common_keys(sample)
    i = np.clip(np.searchsorted(c, k), 0, max(len(c) - 1, 0))
    return (c[i] == k) if len(c) else np.zeros(len(k), bool)


def _u(sample, ev, which):
    """A uniform [0, 1) number per event from a splitmix64 hash of its identity and the sample's seed (stable as
    files arrive)."""
    x = key64(ev).astype(np.uint64) ^ np.uint64(HASH_SEEDS[sample][which])
    with np.errstate(over="ignore"):
        x = (x + np.uint64(0x9E3779B97F4A7C15))
        x = (x ^ (x >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)
        x = (x ^ (x >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)
        x = x ^ (x >> np.uint64(31))
    return (x >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def training_subset(sample, ev, n):
    """The n training events of `sample` (of the identities `ev`) with the smallest subset hash: a fixed,
    mask-independent subset (the data-volume check: train on fewer events, test on the same test set)."""
    ev = np.unique(np.asarray(ev, np.int64).reshape(-1, 3), axis=0)
    if n > len(ev):
        raise ValueError(f"{n} training events asked, {len(ev)} available")
    return np.sort(key64(ev[np.argsort(_u(sample, ev, "subset"), kind="stable")[:n]]))


def is_test(sample, ev):
    return _u(sample, ev, "test") < C.TEST_FRACTION


def is_val(sample, ev):
    return ~is_test(sample, ev) & (_u(sample, ev, "val") < C.VAL_FRACTION)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["freeze", "status"])
    ap.add_argument("--samples", nargs="+", default=["ttbar", "htt"], choices=sorted(SAMPLES))
    ap.add_argument("--wait", type=float, default=180.0)
    a = ap.parse_args()
    if C.TIER != "slim":
        raise SystemExit("set TAGGER_SP_TIER=slim")
    out = freeze(a.samples, a.wait, write=(a.what == "freeze"))
    if a.what == "status":
        for s, inv in out.items():
            for m, x in inv["masks"].items():
                print(s, m, len(x["usable"]), "usable;", "rejected:",
                      [(os.path.basename(r["path"]), r["reason"]) for r in x["rejected"]][:8])


if __name__ == "__main__":
    main()
