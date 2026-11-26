"""Magnetic field over the Phase-2 outer tracker, and the 1/R scale a uniform-field fit should show.

Field: CMSSW's tracker-volume parametrization (MagneticField/ParametrizedEngine, BCyl.h + TkBfield.cc, 3.8 T set;
TOSCA 1103l tuned on the 2006 MTCC field measurement; valid r < 1.15 m, |z| < 2.80 m), ported to numpy in double
precision. Module layout: the OT stub positions of TTbar training file 1 (canon_v5 AAAA), first N events.

Prediction: a charged particle from the origin is propagated through the field (RK4, 5 mm steps); its crossings
with the barrel layers and discs (radii, z positions and extents taken from the stubs) are fitted with a
uniform-field circle through the origin, phi(r) = phi0 - asin(r rho / 2), equal weights in r * dphi; the fitted
rho is converted with the L1 constant 3.8112 T, exactly as the OT chain and the truth comparison do.

  python field_layout.py [nevents]   -> out/field_numbers.json (+ the figure via plot_field.py)
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
NANO = "/Volumes/WDMac/smartpixels_scratch/canon_v5/spstudy_AAAA_f01_100ev.root"   # TTbar training file 1
B_L1 = 3.8112          # T, the constant the L1 track finding and the OT chain use
K = 0.299792458        # GeV / (T m)

# ---- CMSSW BCyl.h, 3.8T-2G parameter set (fpar4 of TkBfield.cc) -------------------------------------------
PRM = [4.24326, 15.0201, 3.81492, 0.0178712, 0.000656527, 2.45818, 0.00778695, 2.12500, 1.77436]
AP2 = 4 * PRM[0] ** 2 / PRM[1] ** 2
HB0 = 0.5 * PRM[2] * np.sqrt(1.0 + AP2)
HLOVA = 1 / np.sqrt(AP2)
AINV = 2 * HLOVA / PRM[1]
COEFF = 1 / PRM[8] ** 2


def _ff(u):
    u2 = u * u
    a = 1 / (1 + u2)
    a2 = -3 * a * a
    b = np.sqrt(a)
    f0 = u * b
    f1 = a * b
    f2 = a2 * f0
    f3 = a2 * f1 * (1 - 4 * u2)
    return f0, f1, f2, f3


def bfield(r, z):
    """r, z in m -> (B_r, B_z) in T (CMSSW's compute(); its Br is multiplied by r as getBrfz does)."""
    r = np.asarray(r, float)
    z = np.asarray(z, float) - PRM[3]
    az = np.abs(z)
    zainv = z * AINV
    fu = _ff(HLOVA - zainv)
    gv = _ff(HLOVA + zainv)
    rat = 0.5 * AINV
    rat2 = rat * rat * r * r
    br = HB0 * rat * (fu[1] - gv[1] - (fu[3] - gv[3]) * rat2 * 0.5)
    bz = HB0 * (fu[0] + gv[0] - (fu[2] + gv[2]) * rat2)
    br = br + PRM[4] * z * (az - PRM[5]) ** 2
    bz = bz - PRM[6] * (np.exp(-(z - PRM[7]) ** 2 * COEFF) + np.exp(-(z + PRM[7]) ** 2 * COEFF))
    return br * r, bz


def bxyz(p):
    r = np.hypot(p[0], p[1])
    br, bz = bfield(r, p[2])
    if r > 0:
        return np.array([br * p[0] / r, br * p[1] / r, bz])
    return np.array([0.0, 0.0, bz])


# ---- module layout from the stubs ------------------------------------------------------------------------
def layout(nev):
    import uproot
    cols = ["L1TOTStub_layer", "L1TOTStub_isBarrel", "L1TOTStub_isPS", "L1TOTStub_isTilted", "L1TOTStub_z",
            "L1TOTStub_r", "L1TOTStub_detId"]
    a = uproot.open(NANO)["Events"].arrays(cols, entry_stop=nev, library="np")
    cat = {k.split("_")[1]: np.concatenate(a[k]).astype(float) for k in cols}
    return cat


def surfaces(st):
    """Barrel layers: median r of flat modules, |z| extent of all its modules; discs: median |z|, r extent."""
    bar, dsk = [], []
    for lay in np.unique(st["layer"]):
        m = st["layer"] == lay
        isb = st["isBarrel"][m].mean() > 0.5
        az, r = np.abs(st["z"][m]), st["r"][m]
        if isb:
            flat = m & (st["isTilted"] < 0.5)
            rr = np.median(st["r"][flat]) if flat.any() else np.median(r)
            bar.append(dict(layer=int(lay), r=float(rr), zmax=float(np.percentile(az, 99.9)),
                            rmin=float(np.percentile(r, 0.1)), rmax=float(np.percentile(r, 99.9))))
        else:
            dsk.append(dict(layer=int(lay), z=float(np.median(az)), rmin=float(np.percentile(r, 0.1)),
                            rmax=float(np.percentile(r, 99.9)), zmin=float(np.percentile(az, 0.1)),
                            zmax=float(np.percentile(az, 99.9))))
    return bar, dsk


# ---- propagation and fit ---------------------------------------------------------------------------------
def propagate(eta, pt, q, smax=4.0, h=0.005):
    """RK4 in path length (m); returns the trajectory points (x, y, z)."""
    th = 2 * np.arctan(np.exp(-eta))
    p = pt / np.sin(th)
    u = np.array([np.sin(th), 0.0, np.cos(th)])          # starts along +x, phi = 0
    x = np.zeros(3)
    pts = [x.copy()]

    def f(x, u):
        return u, q * K / p * np.cross(u, bxyz(x))

    s = 0.0
    while s < smax:
        k1x, k1u = f(x, u)
        k2x, k2u = f(x + 0.5 * h * k1x, u + 0.5 * h * k1u)
        k3x, k3u = f(x + 0.5 * h * k2x, u + 0.5 * h * k2u)
        k4x, k4u = f(x + h * k3x, u + h * k3u)
        x = x + h / 6 * (k1x + 2 * k2x + 2 * k3x + k4x)
        u = u + h / 6 * (k1u + 2 * k2u + 2 * k3u + k4u)
        u /= np.linalg.norm(u)
        s += h
        pts.append(x.copy())
        if np.hypot(x[0], x[1]) > 1.15 or abs(x[2]) > 2.8:
            break
    return np.array(pts)


def crossings(tr, bar, dsk):
    """(r, phi) of the trajectory at each barrel radius (inside its z extent) and disc z (inside its r extent)."""
    r = np.hypot(tr[:, 0], tr[:, 1])
    phi = np.arctan2(tr[:, 1], tr[:, 0])
    az = np.abs(tr[:, 2])
    out = []
    for b in bar:
        R = b["r"] / 100
        i = np.searchsorted(r, R)
        if 0 < i < len(r):
            w = (R - r[i - 1]) / (r[i] - r[i - 1])
            zc = az[i - 1] + w * (az[i] - az[i - 1])
            if zc * 100 <= b["zmax"]:
                out.append((R, phi[i - 1] + w * (phi[i] - phi[i - 1]), "L%d" % b["layer"]))
    for d in dsk:
        Z = d["z"] / 100
        i = np.searchsorted(az, Z)
        if 0 < i < len(az):
            w = (Z - az[i - 1]) / (az[i] - az[i - 1])
            rc = r[i - 1] + w * (r[i] - r[i - 1])
            if d["rmin"] <= rc * 100 <= d["rmax"]:
                out.append((rc, phi[i - 1] + w * (phi[i] - phi[i - 1]), "D%d" % d["layer"]))
    return out


def fit_circle(pts):
    """Least squares in r * dphi of phi(r) = phi0 - asin(r rho / 2); Gauss-Newton from rho = 0."""
    r = np.array([p[0] for p in pts])
    ph = np.array([p[1] for p in pts])
    rho, phi0 = 0.0, 0.0
    for _ in range(30):
        arg = np.clip(r * rho / 2, -0.999, 0.999)
        res = r * (ph - (phi0 - np.arcsin(arg)))
        J = np.stack([r * np.ones_like(r), r * (r / 2) / np.sqrt(1 - arg ** 2)], 1)   # d(model*r)/d(phi0, rho)
        J[:, 1] *= -1
        d, *_ = np.linalg.lstsq(J, res, rcond=None)
        phi0 += d[0]
        rho += d[1]
        if np.abs(d).max() < 1e-12:
            break
    return rho, phi0


def predict(bar, dsk, etas, pt=10.0):
    rows = []
    for eta in etas:
        row = dict(eta=float(eta))
        for q in (+1, -1):
            tr = propagate(eta, pt, q)
            pts = crossings(tr, bar, dsk)
            if len(pts) < 3:
                continue
            rho, phi0 = fit_circle(pts)
            rho_nom = K * B_L1 / pt                     # 1/m, what a uniform 3.8112 T field gives
            row["scale_q%+d" % q] = float(abs(rho) / rho_nom - 1)
            row["dphi0_mrad_q%+d" % q] = float(phi0 * 1e3)
            row["surfaces"] = [p[2] for p in pts]
            # path-averaged fields between the first and last crossing
            rr = np.hypot(tr[:, 0], tr[:, 1])
            sel = (rr >= pts[0][0] * 0.999) & (rr <= max(p[0] for p in pts) * 1.001)
            br, bz = bfield(rr[sel], tr[sel, 2])
            row["mean_bz"] = float(bz.mean())
            row["mean_beff"] = float((bz - br * np.sinh(eta)).mean())
        rows.append(row)
    return rows


def main():
    nev = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    os.makedirs(OUT, exist_ok=True)
    st = layout(nev)
    bar, dsk = surfaces(st)
    np.savez_compressed(os.path.join(OUT, "stubs_layout.npz"), z=st["z"], r=st["r"], isPS=st["isPS"],
                        isBarrel=st["isBarrel"], isTilted=st["isTilted"], layer=st["layer"], detId=st["detId"])
    # field on a grid
    zg = np.linspace(0, 2.795, 281)
    rg = np.linspace(0, 1.145, 116)
    Z, R = np.meshgrid(zg, rg)
    BR, BZ = bfield(R, Z)
    np.savez_compressed(os.path.join(OUT, "field_grid.npz"), z=zg, r=rg, br=BR, bz=BZ)
    etas = np.round(np.arange(0.0, 2.41, 0.05), 3)
    rows = predict(bar, dsk, etas)
    rows3 = predict(bar, dsk, [0.2, 1.0, 1.8, 2.2], pt=3.0)
    pts_of_interest = {f"r{r}_z{z}": dict(zip(("br", "bz"), map(float, bfield(r, z))))
                       for r, z in [(0, 0), (0.2, 0), (0.6, 0), (1.1, 0), (0.6, 1.2), (0.3, 1.3), (1.1, 1.3),
                                    (0.3, 2.65), (0.6, 2.65), (1.1, 2.65)]}
    res = dict(barrel=bar, discs=dsk, nevents=nev, nstubs=int(len(st["z"])), B_L1=B_L1,
               points=pts_of_interest, predicted_pt10=rows, predicted_pt3=rows3,
               bz_range_OT=[float(BZ[(R >= 0.2)].min()), float(BZ[(R >= 0.2)].max())])
    with open(os.path.join(OUT, "field_numbers.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ("barrel", "discs", "points", "bz_range_OT")}, indent=1))
    for r in rows[::4]:
        print(r["eta"], {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r.items() if k != "eta"})
    print("pt 3:", [(r["eta"], round(r.get("scale_q+1", np.nan), 5)) for r in rows3])


if __name__ == "__main__":
    main()
