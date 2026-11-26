# The magnetic field over the outer tracker, and the 1/R scale of the uniform-field fits

Written 2026-11-26, 11:50 CST. Figure: `field_over_ot_layout.svg` (PNG copy beside it). Code:
`scratch_local/ot_field/field_layout.py` (field, layout, prediction) and `plot_field.py` (figure); numbers in
`scratch_local/ot_field/out/field_numbers.json`.

## Why this note exists

Phase 3 of the OT study (RESULTS.md, P1b) found that fitted 1/R against truth runs from +0.5 % in the barrel to
−2.2 % forward, with opposite φ0 shifts for the two charges, and attributed it to the weaker field at large |z|. That
was an inference from the fit residuals; nothing in the study evaluated the field. This note evaluates it.

## What was done

- **Field:** CMSSW's tracker-volume parametrization (`MagneticField/ParametrizedEngine`, `BCyl.h` with the 3.8 T
  set of `TkBfield.cc`; the TOSCA 1103l model tuned on the field measured during the 2006 magnet test, valid
  r < 115 cm, |z| < 280 cm), ported to numpy from the public source. It gives 3.8112 T at the centre, the constant
  the L1 track finding and the OT chain use (`geom.C_B`).
- **Not checked:** which field map version the D121 simulation of these samples used, and how far it is from this
  parametrization inside the tracker (it needs the CMSSW container).
- **Module layout:** one segment per module from the OT stubs of TTbar training file 1 (20 events, 296,379 stubs,
  13,121 modules, 5,592 PS), folded to |z|.
- **Prediction:** a particle of pT 10 GeV from the origin is propagated through the field (Runge-Kutta, 5 mm steps).
  Its crossings with the barrel layers (inside their |z| extent) and the discs (inside their r extent) are fitted
  with a uniform-field circle, φ(r) = φ0 − asin(r ρ / 2), with equal weights in r·Δφ. The fitted ρ is converted with
  3.8112 T. The scale is pT-independent: at pT 3 GeV it agrees to 0.01 %. Equal weights mimic neither chain's fit
  exactly; the steps in the curve are where a track gains or loses a layer.

## How much the field varies

Over the outer tracker (r ≥ 20 cm), B_z runs from 3.650 to 3.823 T, that is −4.2 % to +0.3 % of 3.8112 T:

| point (r, \|z\|) | B_z [T] | against 3.8112 T | B_r [T] |
|---|---|---|---|
| centre (0, 0) | 3.8112 | 0 | 0 |
| outer barrel (110 cm, 0) | 3.8225 | +0.3 % | 0.000 |
| first disc, inner (30 cm, 130 cm) | 3.7782 | −0.9 % | 0.008 |
| first disc, outer (110 cm, 130 cm) | 3.7900 | −0.6 % | 0.028 |
| last disc, inner (30 cm, 265 cm) | 3.6682 | −3.8 % | 0.017 |
| last disc, outer (110 cm, 265 cm) | 3.6846 | −3.3 % | 0.063 |

A forward track moves mostly along z, so the radial component also bends it in φ. The field that bends a track
from the origin through (r, z) is B_z − B_r · z / r (panel B). Averaged along the path between the first and last
outer-tracker crossing, it is −1.5 % at |η| 1.2-1.6, −3.0 % at 1.6-2.0 and −3.8 % at 2.0-2.4. Locally it reaches
−8 % at the inner edge of the last disc.

## Prediction against the measured scale

Fitted 1/R ÷ true 1/R − 1 [%], measured on validation TTbar 8 (RESULTS.md P1b), and the field model's prediction
averaged over each bin:

| \|η\| | field model | ranking + broken-line chain | 4-parameter hybrid (emulated) | chain − model |
|---|---|---|---|---|
| 0-0.4 | +0.06 | +0.55 | +0.41 | +0.49 |
| 0.4-0.8 | −0.06 | +0.40 | +0.34 | +0.46 |
| 0.8-1.2 | −0.33 | −0.01 | +0.04 | +0.32 |
| 1.2-1.6 | −0.95 | −0.88 | −0.43 | +0.07 |
| 1.6-2.0 | −1.85 | −2.21 | −1.13 | −0.36 |
| 2.0-2.4 | −2.12 | −2.17 | −1.83 | −0.05 |

Median φ0 shift for positive charges [mrad] (negative charges are the mirror image):

| \|η\| | 0-0.8 | 0.8-1.2 | 1.2-1.6 | 1.6-2.0 | 2.0-2.4 |
|---|---|---|---|---|---|
| field model | −0.00 | −0.08 | −0.23 | −0.40 | −0.33 |
| chain, measured | +0.16 | +0.06 | −0.32 | −0.76 | −0.80 |

## Reading

1. **The forward 1/R deficit is the field.** The model predicts −1.9 to −2.1 % at |η| > 1.6 against the chain's
   −2.2 %, with no free parameter.
2. **The barrel's +0.4-0.5 % is not the field** (the model gives +0.06 to −0.33 %). A positive offset of about
   0.5 % runs under the whole chain curve and fades forward.
   - Not investigated.
   - One candidate is energy loss before the outer tracker: the particle's pT at the outer tracker is below its
     production pT, so its curvature there is larger. That would fall with pT.
3. **About half of the forward φ0 shift is the field** (−0.33 to −0.40 against −0.76 to −0.80 mrad). The rest is
   not explained here.
4. **The phase-3 correction is unaffected.** It is empirical: medians of fitted over true per seed type and |η|
   bin, from truth on the training files, applied after the fit. It removes the field part and the unexplained part
   together. What changes is the description.
   - "A uniform-field bias" is right forward and incomplete centrally.
   - A correction computed from the field map alone, with no truth, would remove only the forward part.
5. **The hybrid** sits at about half the model's value at |η| 1.2-2.0. Its Kalman filter weights the outer stubs
   differently from this equal-weight prediction.
