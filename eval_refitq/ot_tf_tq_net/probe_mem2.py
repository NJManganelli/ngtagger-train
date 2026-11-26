"""Probe (no output files): build_otb's particle loop on events 0-5 with memory after each step."""
import os, resource, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def rss(tag): print(time.strftime("%H:%M:%S"), tag, f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9:.3f} GB", flush=True)
import numpy as np, uproot
import tqcommon as C
t = uproot.open(C.nano_path("ttbar", 8))["Events"]
a = t.arrays(["L1TOTStub_tpIdxInner", "L1TOTStub_tpIdxOuter", "L1TOTStub_layer", "L1TTP_pt"], entry_start=0, entry_stop=10, library="np")
for e in range(6):
    ci = np.asarray(a["L1TOTStub_tpIdxInner"][e], np.int64); co = np.asarray(a["L1TOTStub_tpIdxOuter"][e], np.int64)
    lay = np.asarray(a["L1TOTStub_layer"][e], np.int64); ntp = len(a["L1TTP_pt"][e])
    print("event", e, "stubs", len(ci), "ntp", ntp, "ci max", ci.max(), "co max", co.max(), "lay", lay.min(), lay.max(), flush=True)
    si = np.arange(len(ci)); tps = np.concatenate([ci, co]); sis = np.concatenate([si, si]); ok = (tps >= 0) & (tps < ntp)
    rss(" concat")
    pairs = np.unique(np.stack([tps[ok], sis[ok]], 1), axis=0); rss(" pairs %d" % len(pairs))
    nst = np.bincount(pairs[:, 0], minlength=ntp); rss(" nst")
    pl = np.unique(np.stack([pairs[:, 0], lay[pairs[:, 1]]], 1), axis=0); rss(" pl")
    nl = np.bincount(pl[:, 0], minlength=ntp); rss(" nl")
