"""The figure of doc-archive/br-gbl/PER_ANGLE_LOCAL_INPUTS.md: barrel and disc module frames, the track's predicted and the
cluster's measured direction, today's global-frame inputs (dph, dct) against the per-angle local inputs (delta cot alpha,
delta cot beta), and why the disc azimuth is poorly conditioned.
  python -B scenarios/make_per_angle_figure.py   -> doc-archive/br-gbl/figures/per_angle_local_inputs.{svg,png}
One convention throughout: cot alpha = CMS local cot alpha (bending plane), cot beta = CMS local cot beta (non-bending).
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon   # noqa: E402

OUT = os.path.expanduser("~/smartpixels/doc-archive/br-gbl/figures")
C_TRK, C_CL, C_AX, C_MOD = "#2a6fb0", "#c0392b", "#222222", "#95a5a6"
plt.rcParams.update({"font.size": 9, "svg.fonttype": "none", "font.family": "DejaVu Sans"})


def arrow(ax, p, d, color, lw=1.8, ms=12, z=3):
    ax.add_patch(FancyArrowPatch(tuple(p), (p[0] + d[0], p[1] + d[1]), arrowstyle="-|>", mutation_scale=ms, color=color,
                                 lw=lw, zorder=z, shrinkA=0, shrinkB=0))


def dot_out(ax, p, r, color):
    ax.add_patch(Circle(p, r, fill=False, color=color, lw=1.3, zorder=4))
    ax.add_patch(Circle(p, r * 0.28, color=color, zorder=4))


def dot_in(ax, p, r, color):
    ax.add_patch(Circle(p, r, fill=False, color=color, lw=1.3, zorder=4))
    d = r * 0.6
    ax.plot([p[0] - d, p[0] + d], [p[1] - d, p[1] + d], color=color, lw=1.2, zorder=4)
    ax.plot([p[0] - d, p[0] + d], [p[1] + d, p[1] - d], color=color, lw=1.2, zorder=4)


fig = plt.figure(figsize=(12, 13.5))
gs = fig.add_gridspec(3, 2, height_ratios=[1.05, 0.78, 0.72], hspace=0.22, wspace=0.12)

# ================================================================ (a) barrel module, in its own frame (transverse plane)
def insets(ax, rz_labels, along=True):
    if along:
        ins = ax.inset_axes([0.0, 0.68, 0.24, 0.3])
        th = np.linspace(0, 2 * np.pi, 200)
        ins.plot(np.cos(th), np.sin(th), ":", color="#7f8c8d", lw=0.8)
        phm = np.radians(60)
        cc, tt = np.array([np.cos(phm), np.sin(phm)]), np.array([-np.sin(phm), np.cos(phm)])
        ins.plot(*np.array([cc - 0.35 * tt, cc + 0.35 * tt]).T, color=C_MOD, lw=4)
        ins.plot([0], [0], "k+", ms=6)
        ins.text(0.05, -0.32, "beam", fontsize=7)
        ins.set_title("seen along the beam", fontsize=7)
        ins.set_xlim(-1.3, 1.5)
        ins.set_ylim(-1.3, 1.5)
        ins.set_aspect("equal")
        ins.set_xticks([])
        ins.set_yticks([])
    ins2 = ax.inset_axes([0.0, 0.36, 0.24, 0.3] if along else [0.0, 0.62, 0.24, 0.32])
    nl, yl, slope, txt = rz_labels
    ins2.set_title("same module, r-z view", fontsize=7)
    ins2.plot([0, 0], [-0.9, 0.9], color=C_MOD, lw=4)
    ins2.annotate("", xy=(0.75, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=C_AX))
    ins2.text(0.42, -0.25, nl, fontsize=7)
    ins2.annotate("", xy=(0, 0.8), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=C_AX))
    ins2.text(-0.72, 0.62, yl, fontsize=7)
    ins2.annotate("", xy=(0.7, 0.7 * slope[0]), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=C_TRK, lw=1.4))
    ins2.annotate("", xy=(0.7, 0.7 * slope[1]), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=C_CL, lw=1.4))
    ins2.text(-0.95, -0.8, txt, fontsize=7)
    ins2.set_xlim(-1.0, 1.0)
    ins2.set_ylim(-1.0, 1.0)
    ins2.set_aspect("equal")
    ins2.set_xticks([])
    ins2.set_yticks([])


ax = fig.add_subplot(gs[0, 0])
ax.set_title("(a) barrel module, transverse plane, drawn in the module frame", loc="left", fontsize=10)
o = np.array([1.0, 0.0])
ax.plot([-0.7, 2.9], [0, 0], color=C_MOD, lw=7, solid_capstyle="butt")
ax.text(-0.7, -0.32, "module (sensor plane)", color="#7f8c8d", fontsize=8)
arrow(ax, o, (1.3, 0), C_AX)
ax.text(2.05, -0.3, "local x (= φ̂)", color=C_AX)
arrow(ax, o, (0, 1.4), C_AX)
ax.text(0.9, 1.2, "normal n\n(= r̂, outward)", color=C_AX, ha="right")
dot_in(ax, (-0.45, 0.55), 0.07, C_AX)                      # phi-hat right, r-hat up => z-hat into the page
ax.text(-0.3, 0.5, "local y (= ẑ),\ninto the page", color=C_AX, fontsize=8)
x0 = np.array([1.35, 0.0])
a_p, a_m = np.radians(78), np.radians(67)                 # angle to the sensor plane: alpha
L = 2.0
arrow(ax, x0, L * np.array([np.cos(a_p), np.sin(a_p)]), C_TRK, lw=2.2)
arrow(ax, x0, L * np.array([np.cos(a_m), np.sin(a_m)]), C_CL, lw=2.2)
ax.text(*(x0 + L * np.array([np.cos(a_p), np.sin(a_p)]) + np.array([-1.05, 0.1])), "track, predicted", color=C_TRK)
ax.text(*(x0 + L * np.array([np.cos(a_m), np.sin(a_m)]) + np.array([0.1, -0.05])), "cluster,\nmeasured", color=C_CL)
ax.add_patch(Arc(x0, 1.1, 1.1, theta1=0, theta2=np.degrees(a_m), color=C_CL, lw=1.2))
ax.text(*(x0 + 0.68 * np.array([np.cos(a_m / 2), np.sin(a_m / 2)])), "α", color=C_CL, fontsize=11)
ax.text(-2.25, -1.55, "cot α = (d·x)/(d·n): the bending-plane angle (0 when the track crosses along n)\n"
        "today: azimuth of d = φ(normal) + atan(cot α): one angle only, so dph is fine here",
        fontsize=8.5, va="top", bbox=dict(fc="white", ec="#bbbbbb"))
ax.set_xlim(-2.3, 3.1)
ax.set_ylim(-2.7, 2.4)
ax.set_aspect("equal")
ax.axis("off")
insets(ax, ("n = r̂", "y = ẑ", (0.62, 0.8), "cot β = dz/dr\n(non-bending)"))

# ================================================================ (b) disc module, face-on, in its own frame
ax = fig.add_subplot(gs[0, 1])
ax.set_title("(b) disc module, seen along the beam (face-on), module frame", loc="left", fontsize=10)
ax.add_patch(Polygon([(-0.3, -1.2), (2.3, -1.2), (2.75, 1.95), (-0.75, 1.95)], closed=True, fc="#ecf0f1", ec=C_MOD, lw=1.2))
ax.text(1.7, -1.42, "module (sensor plane)", color="#7f8c8d", fontsize=8)
o = np.array([1.0, 0.0])
arrow(ax, o, (0, 1.15), C_AX)
ax.text(1.08, 1.12, "local y (= r̂, outward)", color=C_AX)
arrow(ax, o, (-1.3, 0), C_AX)
ax.text(-0.5, -0.32, "local x (= φ̂)", color=C_AX)
dot_out(ax, (-0.35, 1.62), 0.07, C_AX)
ax.text(-0.2, 1.58, "normal n (= ẑ), out of the page", color=C_AX, fontsize=8)
S = 4.5
pr = np.array([0.012, 0.27])
me = np.array([0.06, 0.235])
x0 = np.array([2.0, -0.95])
to = lambda v: np.array([-v[0], v[1]]) * S                                              # noqa: E731
arrow(ax, x0, to(pr), C_TRK, lw=2.2)
arrow(ax, x0, to(me), C_CL, lw=2.2)
ax.add_patch(Circle(x0 + to(me), 0.06 * S, fill=False, ls="--", color=C_CL, lw=1))
ax.text(*(x0 + to(pr) + np.array([0.1, 0.0])), "track,\npredicted", color=C_TRK)
ax.text(*(x0 + to(me) + np.array([-1.75, 0.35])), "cluster, measured", color=C_CL)
ax.text(*(x0 + np.array([0.12, -0.1])), "dashed circle:\nerror σ = 0.06 in cot", color=C_CL, fontsize=7.5)
ax.text(-2.25, -1.75, "the transverse part of d is (cot α, cot β) in (x, y), of length cot λ (|η| = 2: 0.28; drawn 4.5×)\n"
        "today: azimuth of d = φ(local y) + atan2(cot α, cot β): BOTH angles, over that short length;\n"
        "cot θ of d = 1/√(cot²α + cot²β)", fontsize=8.5, va="top", bbox=dict(fc="white", ec="#bbbbbb"))
ax.set_xlim(-2.3, 3.1)
ax.set_ylim(-2.7, 2.4)
ax.set_aspect("equal")
ax.axis("off")
insets(ax, ("n = ẑ", "y = r̂", (0.27, 0.235), "cot β = dr/dz\n(non-bending)"), along=False)

# ================================================================ (c) the two forms of the inputs
ax = fig.add_subplot(gs[1, :])
ax.axis("off")
ax.set_title("(c) the two angle inputs of a candidate (a cluster in a window of the OT track or of the step-1 track)",
             loc="left", fontsize=10)
left = [
    ("TODAY: global frame — dph and dct", True),
    ("per cluster: d = cot α·x + cot β·y + n, turned into the global frame", False),
    ("dph = azimuth(d_cluster) − azimuth(d_track at the cluster's radius)", False),
    ("dct = cot θ(d_cluster) − tan λ(track)", False),
    ("  barrel: azimuth(d) = φ_n + atan(cot α);  cot θ(d) = cot β / √(1 + cot²α)", False),
    ("  disc: azimuth(d) = φ_y + atan2(cot α, cot β);  cot θ(d) = 1 / √(cot²α + cot²β)", False),
    ("  on a disc dph needs BOTH angles, and its error is σ(cot) / cot λ (panel d)", False),
    ("a missing angle: replaced by the straight line from the origin through the", False),
    ("  cluster; an input that needs only missing angles is removed", False),
]
right = [
    ("PER-ANGLE LOCAL — Δcot α and Δcot β", True),
    ("per (track, surface, module): the track's direction d_t in the module frame:", False),
    ("  cot α_p = (d_t·x)/(d_t·n),   cot β_p = (d_t·y)/(d_t·n)", False),
    ("Δcot α = cot α (as sent) − cot α_p;   Δcot β = cot β (as sent) − cot β_p", False),
    ("  barrel: cot α_p = tan(φ_d − φ_n);  cot β_p = tan λ / cos(φ_d − φ_n)", False),
    ("  disc: cot α_p = sin(φ_d − φ_y)·cot λ;  cot β_p = cos(φ_d − φ_y)·cot λ", False),
    ("  each input uses one angle, in the sensor's own units and frame", False),
    ("a missing angle: its input is absent; nothing is substituted", False),
    ("φ_d = the track's direction azimuth at the surface; φ_n, φ_y = module azimuths", False),
]
for col, lines in ((0.0, left), (0.51, right)):
    y = 0.97
    for s, bold in lines:
        ax.text(col, y, s, fontsize=8.3, fontweight="bold" if bold else "normal", va="top", transform=ax.transAxes,
                color="#000000" if bold else "#333333")
        y -= 0.105
ax.plot([0.497, 0.497], [0.02, 0.98], color="#bbbbbb", lw=1, transform=ax.transAxes)

# ================================================================ (d) conditioning
ax = fig.add_subplot(gs[2, 0])
ax.set_title("(d) azimuth error per unit error in cot (today's dph)", loc="left", fontsize=10)
eta = np.linspace(1.2, 3.6, 200)
ax.plot(eta, np.sinh(eta), color=C_CL, lw=2, label="disc: sinh |η| (= 1 / cot λ)")
ax.axhline(1.0, color=C_TRK, lw=2, label="barrel: at most 1")
ax.set_xlabel("|η| of the track")
ax.set_ylabel("σ(azimuth) / σ(cot)  [rad per unit]")
ax.set_yscale("log")
ax.set_ylim(0.5, 40)
ax.grid(alpha=0.3, which="both")
ax.legend(loc="upper left", fontsize=8.5)
for e in (2.0, 3.0):
    ax.plot([e], [np.sinh(e)], "o", color=C_CL)
    ax.text(e + 0.06, np.sinh(e) * 0.72, f"|η| = {e:g}: × {np.sinh(e):.1f}", color=C_CL, fontsize=8)
ax = fig.add_subplot(gs[2, 1])
ax.axis("off")
ax.set_title("measured (own candidates, TTbar training file 1, both angles, notruncfloat)", loc="left", fontsize=10)
rows = [("", "barrel", "discs"),
        ("68 % of |dph| below", "0.084 rad", "1.55 rad"),
        ("68 % of |dct| below", "0.28", "3.3"),
        ("dph, cot β replaced", "same (6 × 10⁻⁶ rad)", "differs (median 0.27 rad)")]
y = 0.9
for r in rows:
    for xx, s in zip((0.0, 0.36, 0.7), r):
        ax.text(xx, y, s, fontsize=8.8, fontweight="bold" if y > 0.85 else "normal", va="top", transform=ax.transAxes)
    y -= 0.14
ax.text(0.0, 0.3, "On the discs today's dph barely localises the own cluster, because its transverse\n"
        "length (cot λ) is short and both angles' errors enter it. The per-angle inputs keep each\n"
        "angle in its own units. The angles are placeholders from a stand-in network.",
        fontsize=8.5, va="top", transform=ax.transAxes)

fig.suptitle("Per-angle local inputs against today's global-frame dph and dct\n"
             "one convention: cot α = CMS local cot α (bending plane; SmartPixels β), "
             "cot β = CMS local cot β (non-bending; SmartPixels α)", fontsize=10.5, y=0.985)
fig.subplots_adjust(top=0.93)
os.makedirs(OUT, exist_ok=True)
for ext in ("svg", "png"):
    fig.savefig(os.path.join(OUT, f"per_angle_local_inputs.{ext}"), dpi=120, bbox_inches="tight")
print("written", OUT)
