### What the pT-ranked cap still drops on barrel layer 1

Crossing clusters of prompt tracks (true pT ≥ 2 GeV) on barrel layer 1. Ranking quantity = the cluster's pT from the network's unquantized bending angle β, assuming d0 = 0 (a cluster with no usable value ranks last). The angles are placeholders, so this is a reading of the emulation, not of the sensor.

Scale to keep in mind (an estimate, not measured here): at the radius of barrel layer 1, about 3 cm, a 2 GeV track is bent by about 0.3 × 3.8 T × 0.03 m / (2 × 2 GeV) ≈ 9 mrad against the beam-line direction, and less at higher pT, while the emulated bending-angle residual is tens of mrad wide. A pT computed from one cluster's angle is then set mostly by the residual and comes out far below the true pT; the tables below show how far.

**AAAA** (70,443 crossing clusters): 7.2 % sit in a sub-area holding more than three clusters. Dropped by the pT-ranked cap: 1.48 % of all (20.5 % of those in such sub-areas); by the cap at random: 2.13 % (29.5 %). Ranking quantity ÷ true pT over all crossing clusters: 16 / 50 / 84 % quantiles 0.05 / 0.14 / 0.48; below half the true pT for 84.7 %; no value for 0.0 %. Dropped share by true pT: 2-3 GeV: 1.26 %, 3-5 GeV: 1.46 %, 5-10 GeV: 2.70 %, > 10 GeV: 5.37 %.

| group | n | pT from bending, 16 / 50 / 84 % [GeV] | below 2 GeV or no value | below 1 GeV or no value | true pT, 16 / 50 / 84 % [GeV] | median pT from bending ÷ true pT |
|---|---|---|---|---|---|---|
| kept, sub-area with more than three clusters | 4,033 | 0.21 / 0.44 / 1.44 | 88.6 % | 76.6 % | 2.15 / 2.63 / 4.61 | 0.15 |
| dropped | 1,042 | 0.08 / 0.14 / 0.26 | 100.0 % | 99.9 % | 2.16 / 2.78 / 5.56 | 0.04 |
| all crossing clusters | 70,443 | 0.16 / 0.38 / 1.31 | 89.5 % | 79.3 % | 2.14 / 2.56 / 3.79 | 0.14 |

![cap look](results/ptcap/fig/cap_look_AAAA.png)

**AAAI** (70,443 crossing clusters): 7.2 % sit in a sub-area holding more than three clusters. Dropped by the pT-ranked cap: 1.48 % of all (20.5 % of those in such sub-areas); by the cap at random: 2.13 % (29.5 %). Ranking quantity ÷ true pT over all crossing clusters: 16 / 50 / 84 % quantiles 0.05 / 0.14 / 0.48; below half the true pT for 84.7 %; no value for 0.0 %. Dropped share by true pT: 2-3 GeV: 1.26 %, 3-5 GeV: 1.46 %, 5-10 GeV: 2.70 %, > 10 GeV: 5.37 %.

| group | n | pT from bending, 16 / 50 / 84 % [GeV] | below 2 GeV or no value | below 1 GeV or no value | true pT, 16 / 50 / 84 % [GeV] | median pT from bending ÷ true pT |
|---|---|---|---|---|---|---|
| kept, sub-area with more than three clusters | 4,033 | 0.21 / 0.44 / 1.44 | 88.6 % | 76.6 % | 2.15 / 2.63 / 4.61 | 0.15 |
| dropped | 1,042 | 0.08 / 0.14 / 0.26 | 100.0 % | 99.9 % | 2.16 / 2.78 / 5.56 | 0.04 |
| all crossing clusters | 70,443 | 0.16 / 0.38 / 1.31 | 89.5 % | 79.3 % | 2.14 / 2.56 / 3.79 | 0.14 |

![cap look](results/ptcap/fig/cap_look_AAAI.png)

IAAA: no barrel layer 1 in this detector scenario.

