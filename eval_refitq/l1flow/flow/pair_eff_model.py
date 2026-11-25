"""Close-pair efficiency: observed P(both particles have a prompt track) against the PROTOTYPE efficiency model's
prediction for independent particles, sum of p_a * p_b (second iteration, AAAA). Test files 4 and 6 and H->tautau
(the model did not train on them). Output: stats/pair_eff_model.json."""
import json, os, pickle, sys
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import proto_flow2 as P2
ck = pickle.load(open(os.path.join(HERE, "proto_AAAA_v2", "proto2_models.pkl"), "rb"))
DR = [0, 0.005, 0.01, 0.02, 0.05, 0.1, 0.4]
out = {}
for sample, files in (("ttbar_test", [4, 6]), ("htt", [1, 2, 3, 4, 5, 7, 8])):
    acc = np.zeros((len(DR) - 1, 3))
    for f in files:
        z = dict(np.load(os.path.join(HERE, "tp_tables", f"AAAA_{'ttbar' if sample != 'htt' else 'htt'}_f{f:02d}.npz")))
        sel = (z["tp_pt"] > 2) & (np.abs(z["tp_eta"]) < 2.4) & (np.hypot(z["tp_vx"], z["tp_vy"]) < 20)
        idx0 = np.nonzero(sel)[0]
        d = {k: z[k][idx0] for k in z if k not in ("ev", "ev_cols")}
        p = ck["eff"].predict_proba(P2.gen2(d))[:, 1]
        m = d["trk_idx"] >= 0
        ev = d["ids"][:, 2]
        for e in np.unique(ev):
            ii = np.nonzero(ev == e)[0]
            eta, phi = d["tp_eta"][ii], d["tp_phi0"][ii]
            dr = np.sqrt((eta[:, None] - eta[None, :]) ** 2 + np.angle(np.exp(1j * (phi[:, None] - phi[None, :]))) ** 2)
            a, b = np.triu_indices(len(ii), 1)
            dd = dr[a, b]
            k = np.searchsorted(DR, dd, "right") - 1
            ok = k < len(DR) - 1
            for kk in range(len(DR) - 1):
                s = ok & (k == kk)
                acc[kk] += [s.sum(), (m[ii[a[s]]] & m[ii[b[s]]]).sum(), (p[ii[a[s]]] * p[ii[b[s]]]).sum()]
    out[sample] = [{"dR": [DR[i], DR[i + 1]], "pairs": int(n), "P_both_observed": float(o / n),
                    "P_both_model_independent": float(x / n), "ratio": float(o / x),
                    "ratio_sd": float(np.sqrt(o) / x)} for i, (n, o, x) in enumerate(acc)]
json.dump(out, open(os.path.join(HERE, "stats", "pair_eff_model.json"), "w"), indent=1)
for s, rows in out.items():
    print(s)
    for r in rows:
        print("  ", r)
