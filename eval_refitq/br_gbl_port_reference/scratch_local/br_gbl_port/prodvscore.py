"""The cmsRun BR-GBL tables against the core harness on the same inputs (the nano's OT tracks and clusters): isolates
what the producers' inputs change. python -B prodvscore.py <cmssw nano> <core harness root>"""
import sys
import awkward as ak
import numpy as np
import uproot

t = uproot.open(sys.argv[1])["Events"]
C = uproot.open(sys.argv[2])["tracks"].arrays(library="np")
P = "L1TSmartPixelsBRGBLTrack_"
A = t.arrays([P + c for c in ("l1TrackIdx", "d0", "z0", "rInv", "phi", "tanL", "keptCombination", "chi2")] +
             ["run", "luminosityBlock", "event", "L1TTrack_z0", "L1TTrack_tanL"], library="ak")
n = ak.num(A[P + "z0"])
rep = lambda x: np.repeat(ak.to_numpy(x), ak.to_numpy(n))  # noqa: E731
key = list(zip(rep(A["run"]).tolist(), rep(A["luminosityBlock"]).tolist(), rep(A["event"]).tolist(),
               ak.to_numpy(ak.flatten(A[P + "l1TrackIdx"])).tolist()))
kc = {k: i for i, k in enumerate(zip(C["run"].tolist(), C["lumi"].tolist(), C["event"].tolist(), C["track"].tolist()))}
o = np.array([kc[k] for k in key])
fit_c = np.stack(C["fit"])[o] if C["fit"].dtype == object else C["fit"][o]
for j, c in enumerate(("d0", "z0", "rInv", "phi", "tanL")):
    x = ak.to_numpy(ak.flatten(A[P + c])).astype(np.float64)
    d = np.abs(x - fit_c[:, j])
    print(c, "median", np.median(d), "99 %", np.quantile(d, 0.99), "max", d.max(), "exact", (d == 0).mean())
best = ak.to_numpy(ak.flatten(A[P + "keptCombination"]))
print("winner agreement", (best == C["best"][o]).mean())
z0ot = ak.to_numpy(ak.flatten(A["L1TTrack_z0"])).astype(np.float64)
print("OT z0 |value| median", np.median(np.abs(z0ot)))
