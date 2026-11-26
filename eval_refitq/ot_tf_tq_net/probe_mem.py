"""Probe (no output files): resident memory at each stage of build_otb's reading, one file."""
import os, resource, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def rss(tag): print(time.strftime("%H:%M:%S"), tag, f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e9:.3f} GB", flush=True)
rss("start")
import numpy as np, uproot; rss("imports")
import tqcommon as C
t = uproot.open(C.nano_path("ttbar", 8))["Events"]; rss("open")
a = t.arrays(["event"], library="np"); rss("event")
a = t.arrays(["L1TOTStub_tpIdx", "L1TOTStub_tpIdxInner", "L1TOTStub_tpIdxOuter", "L1TOTStub_layer"], entry_start=0, entry_stop=10, library="np"); rss("stubs 10 ev")
a = t.arrays([f"L1TTP_{c}" for c in ("pt", "eta", "phi0", "d0", "z0", "vx", "vy", "charge", "bx", "genFromB", "genFromC")], entry_start=0, entry_stop=10, library="np"); rss("TP 10 ev")
a = t.arrays([f"L1TTrack_{c}" for c in ("rInv", "phi", "tanL", "z0", "d0", "trkMVA1", "nStubs", "chi2XYRed", "chi2ZRed")] + ["L1TTrackStub_trackIdx", "L1TTrackStub_otStubIdx"], entry_start=0, entry_stop=10, library="np"); rss("trk 10 ev")
a = t.arrays([f"L1TExtTrack_{c}" for c in ("rInv", "phi", "tanL", "z0", "d0", "trkMVA1", "nStubs", "chi2XYRed", "chi2ZRed", "seedType")] + ["L1TExtTrackStub_trackIdx", "L1TExtTrackStub_otStubIdx"], entry_start=0, entry_stop=10, library="np"); rss("ext 10 ev")
sys.path.insert(1, "/Users/nmangane/smartpixels/scratch_local/ot_tf_brgbl")
import otcommon as OC; rss("otcommon")
