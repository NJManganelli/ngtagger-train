"""v4 (CNN) refit calibration = the v3 methodology re-run on the CNN-angle nanos, plus a
comparison of how the CNN angle measurement is modelled.

v3 methodology (results/refit_calibration/run_fit_v10h.py, export_refit_calibration):
  * HYBRID SEED: each track's reported TTTrack C + a per (floor group, stub count 4/5/6+, pT bin)
    PSD deficit = cov(TTTrack - truth@POCA) - IT/gap kinks (Highland x1) - bin-mean reported C,
    PSD projection in correlation space normalised by the EMPIRICAL diagonal.
  * MATERIAL: tkLayout Phase-2 planes x1 (the ML scale is fitted only as a diagnostic).
  * R: F.build_R_tables (IL1, pT >= 5, |d0| < 50 um, primary): position widths by (size, |cot|);
    angle SCALES on the published sigma by |cotBeta|.

ANGLE OPTIONS (what enters R for alpha / beta; all but 'fold' are expressible in the v3 JSON):
  lut      Gaussian with the static CNN LUT sigma as published (scale 1)
  v3meth   the v3 recipe applied literally: IL1-built MAD scale by |cotB| (shown to FAIL: IL1 has
           no sign information, the MAD sees only the right-sign core, and one table serves all layers)
  nobeta   alpha = LUT, beta excluded (scale 1e4: no weight in updates or the innovation metric)
  noang    both angles excluded
  fold     OFFLINE ONLY: sign-folded, m' = sign(prediction) |m|, sigma = the folded residual's
           width per layer x |true cot| (built on f01-f02 + f03-f10 clean targets)
Evaluation (closure) on an independent track sample drawn from f03-f10 only.
"""
import sys, json, time
from pathlib import Path
import numpy as np
import awkward as ak
import uproot
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cnn_common as CC
F = CC.F
from ngtagger.truth_helix import KPT_CMSSW
from scipy.optimize import minimize_scalar

OUT = HERE / "fit_v4cnn.json"
BIG = 1e4
t00 = time.time()
D = CC.load()
prim = D["primary"]
tr = D["truth"]

# ---------------- R tables ----------------------------------------------------------------
Rt = F.build_R_tables(D)
old = json.load(open(HERE.parent / "refit_calibration" / "R_tables_tp.json"))
for nm in ("u", "v"):
    r = np.asarray(Rt[nm]["width_cm"]) / np.asarray(old[nm]["width_cm"])
    print(f"R table {nm}: CNN-nano / itot_tp width ratio {r.min():.3f} .. {r.max():.3f} (median {np.median(r):.3f})")
for nm in ("a", "b"):
    print(f"v3-method angle scale {nm} (IL1 MAD by |cotB|): " + " ".join(f"{x:.3f}" for x in Rt[nm]["scale"])
          + "   [v3 payload: " + " ".join(f"{x:.3f}" for x in old[nm]["scale"]) + "]")


def with_angle_scales(sa, sb):
    T = json.loads(json.dumps(Rt))
    T["a"]["scale"] = list(np.broadcast_to(np.asarray(sa, float), (len(T["a"]["scale"]),)).tolist())
    T["b"]["scale"] = list(np.broadcast_to(np.asarray(sb, float), (len(T["b"]["scale"]),)).tolist())
    return T


OPTS = {"lut": with_angle_scales(1.0, 1.0), "v3meth": Rt,
        "nobeta": with_angle_scales(1.0, BIG), "noang": with_angle_scales(BIG, BIG)}

# sign-folded sigma: width of sign(true) |m| - true, per layer x |true cot| (clean), MAD and a 99%-cover
FOLD_EDGES = {2: [0, 0.05, 0.1, 0.2, 0.3, 0.5, 99], 3: [0, 0.3, 0.6, 1.07, 1.5, 2.5, 4, 99]}
fold_tab = {}
for k in (2, 3):
    e = FOLD_EDGES[k]
    tab = np.zeros((4, len(e) - 1))
    rf = np.sign(tr[:, k]) * np.abs(D["meas"][:, k]) - tr[:, k]
    for L in (1, 2, 3, 4):
        for j, (lo, hi) in enumerate(zip(e[:-1], e[1:])):
            m = D["clean"] & (D["layer"] == L) & (np.abs(tr[:, k]) >= lo) & (np.abs(tr[:, k]) < hi)
            tab[L - 1, j] = CC.rs(rf[m])[0] if m.sum() > 50 else np.nan
        row = tab[L - 1]
        tab[L - 1] = np.where(np.isfinite(row), row, np.nanmax(row))
    fold_tab[k] = tab
    print(f"fold sigma {'alpha' if k == 2 else 'beta'} per layer x |cot| {e[1:-1]}:")
    for L in (1, 2, 3, 4):
        print(f"   IL{L}: " + " ".join(f"{x:.3f}" for x in fold_tab[k][L - 1]))


def R_for(opt, pred_cot=None):
    """(n,4) R per record; bins use the TRUE angles offline (the truth ~ prediction at 1e-3)."""
    if opt == "fold":
        R = F.apply_R(OPTS["lut"], D["sizeX"], D["sizeY"], tr[:, 2], tr[:, 3], D["sig"])
        for k in (2, 3):
            b = np.clip(np.searchsorted(FOLD_EDGES[k], np.abs(tr[:, k]), side="right") - 1, 0, len(FOLD_EDGES[k]) - 2)
            R[:, k] = fold_tab[k][D["layer"].astype(int) - 1, b]
        return R
    return F.apply_R(OPTS[opt], D["sizeX"], D["sizeY"], tr[:, 2], tr[:, 3], D["sig"])


def folded_res():
    """Residual vs the seed with the measurement sign taken from the (seed) prediction."""
    res = D["res"].copy()
    for k in (2, 3):
        h = D["meas"][:, k] - D["res"][:, k]
        res[:, k] = np.sign(h) * np.abs(D["meas"][:, k]) - h
    return res


# ---------------- hybrid seed deficit (run_fit_v10h.py, verbatim method) --------------------
HP = ["rInv", "phi", "tanL", "z0", "d0"]
cols = HP + ["tp_pt", "tp_phi0", "tp_tanL", "tp_z0", "tp_d0", "tp_charge"]
A = uproot.concatenate([f"{CC.NANO.format(i)}:Events" for i in range(1, 11)], [f"L1TTrack_{c}" for c in cols])
N = {c: ak.to_numpy(ak.flatten(A[f"L1TTrack_{c}"])).astype(float) for c in cols}
assert np.mean(np.abs(N["tanL"][D["track"]] - D["tanL"]) < 1e-5) > 0.999, "track index join failed"
dres = np.stack([N[p] for p in HP], 1) - np.stack([N["tp_charge"] * KPT_CMSSW / N["tp_pt"], N["tp_phi0"],
                                                     N["tp_tanL"], N["tp_z0"], N["tp_d0"]], 1)
dres[:, 1] = np.angle(np.exp(1j * dres[:, 1]))


def pack(sel, R_all, res=None):
    Dx = D if res is None else dict(D, res=res)
    P = F.pack_tracks(Dx, sel, R_all)
    tk = D["track"][sel]
    ut, inv = np.unique(tk, return_inverse=True)
    ii = np.flatnonzero(sel)
    first = np.zeros(len(ut), np.int64); first[inv[::-1]] = ii[::-1]
    kept = F.floor_group(D)[first] >= 0
    P["ids"] = ut[kept]
    P["nst"] = np.clip(D["n_stubs"][first][kept], 4, 6) - 4
    P["file"] = D["file"][first][kept]
    assert len(P["ids"]) == P["n"]
    return P


INNER = [(2.25, 0.00227, "beam pipe"), (F.IT_R[1], 0.0185, "IL1 module")]


def kinks_to_ot(P, s_mat=1.0):
    K = np.zeros((P["n"], 5, 5))
    for r_s, x, _ in INNER + F.tkl_planes():
        K += F._kink_param_cov(np.full(P["n"], r_s), P["tanl"], F.highland_theta2(s_mat * x, P["p"], P["tanl"]))
    return K


PTB = [2, 3, 5, 10, 20, 1e9]
R_lut = R_for("lut")
tracks = np.unique(D["track"][prim & (D["pt"] >= 2)])
Pall = pack(prim & np.isin(D["track"], tracks), R_lut)
pt_all = Pall["p"] / np.sqrt(1 + Pall["tanl"] ** 2)
Kall = kinks_to_ot(Pall)
E = {}
v3 = json.load(open(HERE.parent / "refit_calibration" / "fit_v10h.json"))
print("\nhybrid seed deficit: sqrt diag / median reported (CNN nanos), and v4/v3 ratio of sqrt(diag deficit + reported)")
for g in range(F.N_GROUP):
    for ns in range(3):
        for b in range(len(PTB) - 1):
            m = (Pall["g"] == g) & (Pall["nst"] == ns) & (pt_all >= PTB[b]) & (pt_all < PTB[b + 1])
            x = dres[Pall["ids"][m]]
            if m.sum() < 150:
                E[(g, ns, b)] = None
                continue
            med = np.median(x, 0); mad = 1.4826 * np.median(np.abs(x - med), 0)
            keep = np.all(np.abs(x - med) < 4 * mad, 1)
            Emp = np.cov(x[keep].T)
            Ce = Emp - Kall[m][keep].mean(0) - Pall["C"][m][keep].mean(0)
            sd = np.sqrt(np.diag(Emp))
            w, V = np.linalg.eigh(Ce / np.outer(sd, sd))
            Ce = ((V * np.maximum(w, 0.0)) @ V.T) * np.outer(sd, sd)
            E[(g, ns, b)] = Ce
            Cr = np.median(Pall["C"][m], 0)
            o = np.asarray(v3["seed"][f"{g},{ns},{b}"])
            rat = np.sqrt((np.diag(Ce) + np.diag(Cr)) / (np.diag(o) + np.diag(Cr)))
            print(f"  {F.FLOOR_GROUPS[g][0]:18s} {ns + 4}{'+' if ns == 2 else ''} pT [{PTB[b]:g},{PTB[b + 1]:g}) n {m.sum():6d}: "
                  + " ".join(f"{p} {np.sqrt(Ce[i, i] / Cr[i, i]):.2f}" for i, p in enumerate(HP))
                  + "  | v4/v3 " + " ".join(f"{x:.3f}" for x in rat))
for (g, ns, b), v in list(E.items()):
    if v is None:
        near = sorted((abs(nn - ns) * 10 + abs(bb - b), nn, bb) for (gg, nn, bb), vv in E.items() if gg == g and vv is not None)
        E[(g, ns, b)] = E[(g, near[0][1], near[0][2])]


def with_seed(P):
    pt = P["p"] / np.sqrt(1 + P["tanl"] ** 2)
    b = np.clip(np.searchsorted(PTB, pt, side="right") - 1, 0, len(PTB) - 2)
    P2 = dict(P)
    P2["C"] = P["C"] + np.stack([E[(g, ns, bb)] for g, ns, bb in zip(P["g"], P["nst"], b)])
    return P2


# ---------------- 4D innovation KF (F.kf_innovations_v4 + angle pulls and the 4D metric) ----
def kf4(P, mat_scale=1.0):
    planes = F.tkl_planes()
    n = P["n"]
    Cst = P["C"].copy()
    dlt = np.zeros((n, 5))
    r_prev = F.OT_INNER_R
    out = []
    for L in (4, 3, 2, 1):
        rL = F.IT_R[L]
        for r_s, x, _ in planes:
            if rL < r_s <= r_prev + 1e-6:
                Cst += F._kink_param_cov(np.full(n, r_s), P["tanl"], F.highland_theta2(mat_scale * x, P["p"], P["tanl"]))
        r_prev = rL
        h = P["have"][:, L - 1]
        H = P["H"][h, L - 1]
        y = P["res"][h, L - 1] - np.einsum("nij,nj->ni", H, dlt[h])
        S = np.einsum("nij,njk,nlk->nil", H, Cst[h], H)
        S[:, np.arange(4), np.arange(4)] += P["R"][h, L - 1] ** 2
        dm = P["dimok"][h, L - 1]
        Suv = S[:, :2, :2]
        det = Suv[:, 0, 0] * Suv[:, 1, 1] - Suv[:, 0, 1] ** 2
        m2 = (Suv[:, 1, 1] * y[:, 0] ** 2 - 2 * Suv[:, 0, 1] * y[:, 0] * y[:, 1] + Suv[:, 0, 0] * y[:, 1] ** 2) / det
        Sm = S.copy()
        Sm[~np.repeat(dm[:, :, None], 4, 2) | ~np.repeat(dm[:, None, :], 4, 1)] = 0.0
        Sm[:, np.arange(4), np.arange(4)] = np.where(dm, Sm[:, np.arange(4), np.arange(4)], 1.0)
        ym = np.where(dm, y, 0.0)
        Si = np.linalg.inv(Sm)
        d4 = np.einsum("ni,nij,nj->n", ym, Si, ym)
        out.append({"L": L, "pu": y[:, 0] / np.sqrt(S[:, 0, 0]), "pv": y[:, 1] / np.sqrt(S[:, 1, 1]),
                    "pa": np.where(dm[:, 2], y[:, 2] / np.sqrt(S[:, 2, 2]), np.nan),
                    "pb": np.where(dm[:, 3], y[:, 3] / np.sqrt(S[:, 3, 3]), np.nan),
                    "m2": m2, "d4": d4, "pt": P["p"][h] / np.sqrt(1 + P["tanl"][h] ** 2),
                    "su": np.sqrt(S[:, 0, 0]), "sv": np.sqrt(S[:, 1, 1])})
        Hm = np.where(dm[:, :, None], H, 0.0)
        CHt = np.einsum("nij,nkj->nik", Cst[h], Hm)
        Kg = np.einsum("nik,nkl->nil", CHt, Si)
        dlt[h] += np.einsum("nik,nk->ni", Kg, ym)
        Cst[h] -= np.einsum("nik,njk->nij", Kg, CHt)
    return out


ZERO_FLOORS = np.r_[np.full(5 * F.N_GROUP, np.log(1e-9)), 0.0]


def nll_uv(P, s):
    """The v10h objective exactly: clipped (u, v) innovation NLL of F.kf_innovations_v4."""
    return F.kf_innovations_v4(P, ZERO_FLOORS, mat_scale=s)


rng = np.random.default_rng(2)
late = np.unique(D["track"][prim & (D["pt"] >= 2) & (D["file"] >= 3)])
fit_tr = rng.choice(tracks, 40000, replace=False)
indep = np.random.default_rng(7).choice(np.setdiff1d(late, fit_tr), 40000, replace=False)
results = {"R_tables_position_ratio_vs_v3": {nm: [float(np.min(np.asarray(Rt[nm]["width_cm"]) / np.asarray(old[nm]["width_cm"]))),
                                                  float(np.max(np.asarray(Rt[nm]["width_cm"]) / np.asarray(old[nm]["width_cm"])))]
                                             for nm in ("u", "v")},
           "v3meth_scales": {"a": Rt["a"]["scale"], "b": Rt["b"]["scale"]},
           "fold_sigma": {"alpha": fold_tab[2].tolist(), "beta": fold_tab[3].tolist(),
                          "edges_alpha": FOLD_EDGES[2], "edges_beta": FOLD_EDGES[3]}, "options": {}}
fres = folded_res()
print("\n== closure per angle option: independent 40k f03-f10 tracks, hybrid seed, material x1")
print("   per layer (visit order): u/v core MAD, (u,v) 4sig containment, alpha/beta innovation MAD + |pull|<3,"
      " 4D metric d4 (target) median and P(d4 > 16)")
for opt in ("lut", "v3meth", "nobeta", "noang", "fold"):
    Ro = R_for(opt)
    res_o = fres if opt == "fold" else None
    Pc = with_seed(pack(prim & np.isin(D["track"], indep), Ro, res_o))
    rows = {}
    print(f"  -- {opt}")
    for d in kf4(Pc, 1.0):
        pa, pb = d["pa"][np.isfinite(d["pa"])], d["pb"][np.isfinite(d["pb"])]
        o = {"u": F.rs(d["pu"])[0], "v": F.rs(d["pv"])[0], "cont4": float(np.mean(d["m2"] < 16)),
             "a_mad": F.rs(pa)[0] if len(pa) > 30 else np.nan, "a_c3": float(np.mean(np.abs(pa) < 3)) if len(pa) else np.nan,
             "b_mad": F.rs(pb)[0] if len(pb) > 30 else np.nan, "b_c3": float(np.mean(np.abs(pb) < 3)) if len(pb) else np.nan,
             "d4_med": float(np.median(d["d4"])), "d4_gt16": float(np.mean(d["d4"] > 16)), "d4_gt25": float(np.mean(d["d4"] > 25)),
             "su_um": float(np.median(d["su"]) * 1e4)}
        rows[f"IL{d['L']}"] = o
        print(f"   IL{d['L']}: u {o['u']:.3f} v {o['v']:.3f} cont4 {o['cont4']:.4f} su {o['su_um']:.0f}um | alpha MAD {o['a_mad']:.2f} c3 {o['a_c3']:.3f}"
              f" | beta MAD {o['b_mad']:.2f} c3 {o['b_c3']:.3f} | d4 med {o['d4_med']:.2f} P>16 {o['d4_gt16']:.4f} P>25 {o['d4_gt25']:.4f}")
    results["options"][opt] = {"closure_x1": rows}

# ML material scale (diagnostic: the ~1.37x/1.70x mystery), non-linearised and linearised residuals
for opt in ("lut", "noang"):
    Ro = R_for(opt)
    Pf = with_seed(pack(prim & np.isin(D["track"], fit_tr), Ro))
    t0 = time.time()
    r = minimize_scalar(lambda s: nll_uv(Pf, s), bounds=(0.2, 5.0), method="bounded", options={"xatol": 1e-3})
    results["options"][opt]["ml_material_scale"] = float(r.x)
    print(f"== ML material scale ({opt}, hybrid seed): {r.x:.3f} ({time.time() - t0:.0f}s)", flush=True)

# linearised residuals (run_fit_v10h_lin.py): remove (truth - seed proj) - H (a_true - a_seed)
_mis = D["truth"] - (D["meas"] - D["res"]) - np.einsum("nij,nj->ni", D["J"], -dres[D["track"]])
res_lin = np.where(np.isfinite(_mis), D["res"] - _mis, D["res"])
Pf = with_seed(pack(prim & np.isin(D["track"], fit_tr), R_lut, res_lin))
r = minimize_scalar(lambda s: nll_uv(Pf, s), bounds=(0.2, 5.0), method="bounded", options={"xatol": 1e-3})
results["ml_material_scale_lin_lut"] = float(r.x)
print(f"== ML material scale (lut, LINEARISED residuals): {r.x:.3f}", flush=True)
Pc = with_seed(pack(prim & np.isin(D["track"], indep), R_lut))
print("-- closure at the ML scale (lut, non-linearised):")
s_ml = results["options"]["lut"]["ml_material_scale"]
for d in kf4(Pc, s_ml):
    print(f"   IL{d['L']}: u {F.rs(d['pu'])[0]:.3f} v {F.rs(d['pv'])[0]:.3f} cont4 {np.mean(d['m2'] < 16):.4f}")

json.dump({"pt_bins": PTB, "seed": {f"{g},{ns},{b}": v.tolist() for (g, ns, b), v in E.items()}},
          open(HERE / "fit_v4cnn_seed.json", "w"), indent=1)
for opt in ("lut", "nobeta", "noang", "v3meth"):
    json.dump(OPTS[opt], open(HERE / f"R_tables_cnn_{opt}.json", "w"), indent=1)
json.dump(results, open(OUT, "w"), indent=1, default=float)
print(f"wrote {OUT} ({time.time() - t00:.0f}s)")
