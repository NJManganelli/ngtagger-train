# The networks of the fisherCondensate study, described exactly

2026-11-21, 17:50 CST. Read from the code in `~/smartpixels/scratch_local/fisher_condensate/` (`train_track.py`,
`train_small.py`, `train_jet.py`) and checked against the saved checkpoints: the parameter counts below are the code's
and the checkpoints' (identical for every model; `describe_models.py`, `out/model_description.json`).

Names (2026-11-21, the physicist's rule): networks are described by what they are fed and their size. Old labels,
once: "fit-free, full size" = OT track + vertex + clusters, 1.1M; "fit-free, 12x / 5.6x / 2.5x" = OT track + vertex +
clusters, 116k / 56k / 25k; "refit + classifier network" = OT track + vertex + refit outputs; "refit + clusters to the
classifier" = OT track + vertex + refit outputs + clusters; "teacher" = the 1.1M network of the same fold.

## The answer first

Every per-track model reads one OT track (41 numbers) and, for the cluster models, up to a fixed number of SmartPixels
clusters near the track's extrapolation (28 numbers each). It outputs:
- 2 parameter corrections (d0, z0);
- 3 numbers of their 2 × 2 covariance;
- 5 probabilities (b/c-hadron daughter, produced beyond 0.1 cm, produced beyond 2.75 cm, hard interaction, genuine).

| network (fed; mean multiplications per track) | file label | inputs | depth (layers in sequence) | parameters | multiply-accumulates per track, mean (AAAA) / provisioned maximum | trials per fold |
|---|---|---|---|---|---|---|
| OT track + vertex + clusters, 1.1M | "fc" | track 41 + up to 52 clusters × 28 | 2 track + 2 token + 1 transformer block (4 heads) + attention pooling (4 heads) + 3 output | 130,365 | 1,099,400 / 3,397,530 | 1 |
| OT track + vertex + refit outputs | "refit" | track 41 + refit 27 | 2 + 3 output | 51,028 | 50,440 / 50,440 | 1 |
| OT track + vertex + refit outputs + clusters, 1.1M | "fcref" | track 41 + refit 27 + up to 52 clusters × 28 | as the 1.1M network | 133,875 | 1,102,910 / 3,401,040 | 1 |
| OT track + vertex only | "floor" | track 41 | 2 + 3 output | 47,518 | 46,930 / 46,930 | 1 |
| OT track + vertex + clusters, 116k | "Bm" | track 41 + up to 27 clusters × 28 | 2 track + 2 token + 1 message round (2 layers) + gated pooling + 2 output | 22,065 | 115,891 / 232,826 | 3 |
| OT track + vertex + clusters, 56k | "Ce" | track 41 + up to 27 clusters × 28 | 2 + 2 + 1 transformer block (2 heads) + gated pooling + 2 output | 8,373 | 56,222 / 128,042 | 3 |
| OT track + vertex + clusters, 25k | "C" | track 41 + up to 27 clusters × 28 | 2 + 2 + gated pooling + 2 output | 6,149 | 25,339 / 49,418 | 3 |
| jet tagger (Deep Sets) | – | 16 constituents × 20 (candidates only) or × 31 (with per-track outputs) | 2 per constituent + pooling + 2 | 14,148 / 14,852 | 94,592 / 105,856 per jet | 5 (best 3 averaged) |

**Size and the Kalman refit, a correction.**
- **Earlier sizes:** earlier versions labelled the three reduced networks by their mean multiply-accumulate counts
  divided by 10^4, my earlier estimate of a Kalman refit's arithmetic per track.
- **The correction:** that estimate was too high. The Phase-2 track finder's Kalman state updater uses 52 (4-parameter)
  or 67 (5-parameter) DSP multipliers per stub update [T. James et al., arXiv:1910.12668], at 4-6 stubs per track. That
  is roughly 300-400 multiplications per track. A SmartPixels refit with up to 8 inner-tracker updates and candidate
  ranking comes to about 800 (estimated).
- **Against the real yardstick:** measured against that, the 25k network is about 30-60 times a Kalman refit's
  arithmetic (25-49k against ~0.8k), and the 1.1M network about 1,400-4,000 times. The hardware consequences are in
  `hardware.md`.

**One input caveat that applies to every per-track model.**
- **What the models read:** the "GTT vertex" input (`L1PV_z0`) was read from the AAAA nano files. In those files the
  GTT vertex is built from the refit tracks, because the variant injection rewires the vertex finder.
- **The size of the difference:** it differs from the OT-only vertex (IIII file) in 1,143 of 1,150 events, by more
  than 1 mm in 30 % of them (measured).
- **What it means:** the networks fed OT track + vertex + clusters therefore saw one refit-derived number per event. In all three cases of
  `cases.md` the vertex would be the one built from OT-only tracks. The per-track and jet numbers should be redone with
  the IIII vertex before they are quoted for those cases (not done: no new trainings in this desk study).
- **The vertices compared (measured, vertex − generator vertex):**

  | | TTbar core | TTbar > 1 cm | H→ττ core | H→ττ > 1 cm |
  |---|---|---|---|---|
  | OT-only vertex | 700 µm | 2.6 % | 1,610 µm | 13.7 % |
  | refit-chain vertex | 456 µm | 2.8 % | 767 µm | 17.4 % |

---

## 1. Inputs (all families)

**Track inputs, 41 numbers** (`build_tracks.F_TRK`), from `L1TTrack` (prompt collection) and the vertex:
- the curvature as charge/pT, ln pT, η, tan λ, d0 [mm], z0 − z_vertex, z0, z_vertex;
- ln(1 + χ²) for the r-φ, r-z and bend fits; the number of stubs; the OT track-quality score (trkMVA1);
- ln of the five diagonal covariance entries (curvature, φ0, tan λ, z0, d0); 7 hit-pattern bits;
- per surface (IL1-IL4, ID1-ID4): ln(1 + number of clusters in the track's window), and a flag that the extrapolation
  crosses the surface (16 numbers).

For a detector scenario, the window counts and crossing flags of inactive surfaces are set to 0.

**Refit inputs, 27 numbers** (`build_tracks.F_REF`), from `L1TSmartPixelsTrack` of the scenario's file:
- refit − OT for d0 [mm], z0 [mm], pT (relative), tan λ, φ0 [mrad]; the refit d0;
- refit performed; window truncated; number of crossings; accepted hits; 8 layer-mask bits;
- ln(1 + ·) of the maximum window multiplicity and of five χ² sums (−1 when absent); the log-determinant ratio;
- ln σ²(d0) and ln σ²(z0) of the refit.

**Cluster tokens, 28 numbers per cluster** (`build_tracks.F_TOK`). The clusters are those inside ±4 × the 68 %
own-cluster residual width of the OT-only extrapolation, per surface and pT bin (the 40-number width table), kept
nearest-first by normalised distance:
- **Caps:** full-size models keep up to 10 at IL1 and 6 on each other surface (52 at most; 17.2 on average in AAAA,
  16.2 AAAI, 6.5 IAAA). Reduced models keep up to 6 / 3 / 2 / 2 at IL1-IL4 and 4 / 4 / 3 / 3 at ID1-ID4 (27 at most;
  12.6, 11.7, 5.4 on average).
- **The 28 numbers:**
  - position residuals u = r Δφ and v (Δz on the barrel, Δr on the discs): normalised by the window width and in mm;
    the normalised distance; the distance rank;
  - the residual of the cluster's polar direction angle to the track's, with its reported σ and the pull;
  - the same for the sin θ-weighted azimuth of the direction;
  - the pull of the cluster's pointing to the vertex in z;
  - shape: ln(fired pixels), size x, size y, charge (in 10^4 electrons), charge per pixel; CPE σx, σy;
  - local cot α, cot β (clipped to ±10, ÷3) with their σ and saturation flags;
  - radius, |z|.
- **Surface:** given as a learned embedding (8 numbers for the full-size family, 4 for the reduced one).

All inputs pass the truth screen: TRUTH-ONLY titles and truth-like names are refused (`common.guard_inputs`,
`ngtagger.train.trackmva.refuse_truth_inputs`). Inputs are standardised with means and widths from the training tracks.

## 2. Outputs and loss targets (all per-track families)

| output | form | target (truth, labels only) | loss and weight |
|---|---|---|---|
| d0 correction μ₁, z0 correction μ₂ | linear | t = ((d0_true − d0_OT) / 0.05 cm, (z0_true − z0_OT) / 0.2 cm), clipped to ±40 | negative log of [0.95 · 2D Gaussian(t; μ, Σ) + 0.05 · Gaussian(t; μ, 20² · 1)]; matched tracks only; per-track weight √(flat-in-log10\|d0_true\| weight), 8 bins with edges at −3, −2.5, …, 0 (log10 cm), clipped to [0.05, 30] before the root, mean 1; weight 1 |
| ln σ₁, ln σ₂ | linear, clamped to [−7, 5] | (same likelihood) | (same) |
| correlation | 0.98 · tanh(linear) | (same likelihood) | (same) |
| P(b/c-hadron daughter), P(produced beyond 0.1 cm), P(beyond 2.75 cm), P(hard interaction) | sigmoid(linear) | from the matched TrackingParticle | binary cross-entropy, matched tracks only; mean over the four × 4 (= the sum of the four means) |
| P(genuine) | sigmoid(linear) | `L1TTrack_genuine` | binary cross-entropy on all tracks; weight 1 |
| own-cluster score per cluster (cluster models) | sigmoid(linear) | the cluster's dominant particle is the track's | binary cross-entropy per cluster, matched tracks; weight 0.3 |

The reduced networks add terms that match the 1.1M network of the same fold (section 4).

## 3. The full-size family (`train_track.Model`; d = 64)

The same network serves four input sets: OT track + vertex + clusters; OT track + vertex + refit outputs + clusters
(the 27 refit inputs added to the track inputs); OT track + vertex only, and OT track + vertex + refit outputs (both
without the cluster part).

| block | layer (in → out) | activation | applied | parameters |
|---|---|---|---|---|
| track MLP | 41 (68 with refit) → 128 → 64 | GELU, GELU | once | 13,632 (17,088) |
| surface embedding | 8 surfaces → 8 | – | per cluster | 64 |
| cluster token MLP | 28 + 8 + 64 (track embedding) = 100 → 96 → 64 | GELU, none | per cluster | 15,904 |
| transformer block (pre-norm) | LayerNorm 64; self-attention 4 heads (Q, K, V 64 → 192; output 64 → 64); LayerNorm 64; feed-forward 64 → 128 → 64 | ReLU in the feed-forward | over all clusters of the track | 33,472 |
| own-cluster score | 64 → 1 | sigmoid in the loss | per cluster | 65 |
| attention pooling | one query (the track embedding), keys/values = clusters + one learned "none" key; 4 heads (64 → 192, 64 → 64) | softmax | once | 16,640 + 64 |
| proposal readout | per cluster: proposal 64 → 2 plus 28 → 2 (linear in the raw cluster inputs); gate 64 → 1; softmax over clusters + a learned "none" logit; gate-weighted sum of proposals added to (d0, z0) | softmax | per cluster | 254 |
| regression output | [track 64, pooled 64] = 128 → 128 → 64 → 5 | GELU, (dropout 0.1), GELU | once | 25,093 |
| classification output | 128 → 128 → 64 → 5 | same | once | 25,093 |
| linear path | 41 (68) → 2, added to (d0, z0) | – | once | 84 (138) |

Without clusters (OT track + vertex only; OT track + vertex + refit outputs) the output networks read 64 instead of 128 numbers
(64 → 128 → 64 → 5).

**Multiply-accumulates per track** (AAAA, 17.2 clusters on average; convention in `describe_models.py`: a linear
layer counts in × out, attention counts the projections plus K·d for scores and K·d for the weighted sum per query):
- track MLP 13,440;
- cluster token MLP 270,488;
- transformer block 600,750;
- attention pooling 159,453;
- own-cluster score, proposals and gate 5,394;
- output networks 49,792; linear path 82;
- **total 1.10 M; 3.40 M at the provisioned 52 clusters.**

GELU, softmax, LayerNorm (mean, variance, square root, division) and tanh are not counted.

**Training.**
- **Optimiser:** AdamW (learning rate 2e-3, weight decay 1e-4), one-cycle schedule (10 % warm-up), batch 512 tracks,
  at most 30 epochs, early stopping after 6 epochs without improvement of the validation loss (all terms), gradient
  norm clipped at 5.
- **Folds:** four folds by file; one trial per fold.
- **Development:** the loss choices were made on fold 0's validation events. Fold 0's test events are the clean ones.

## 4. The reduced family (`train_small.Small`): networks fed OT track + vertex + clusters, 25k / 56k / 116k

Structure: the same idea at smaller width, with the clusters capped at 27 and no attention pooling. The track attends
to its clusters only through the gate softmax, which mixes both the proposals and the cluster states.

| block | 25k (C) | 56k (Ce) | 116k (Bm) |
|---|---|---|---|
| width d of the cluster states | 16 | 16 | 32 |
| track MLP | 41 → 32 → 16 (GELU, GELU) | 41 → 32 → 16 | 41 → 64 → 32 |
| surface embedding | 8 → 4 | 8 → 4 | 8 → 4 |
| cluster token MLP | 28 + 4 + 16 = 48 → 24 → 16 (GELU) | same | 28 + 4 + 32 = 64 → 48 → 32 |
| cluster interaction | none | one transformer block, pre-norm: 2 heads on 16, feed-forward 16 → 32 → 16 (ReLU), two LayerNorms | one message round: a first gate (32 → 1, softmax with a "none" logit) pools the cluster states and a provisional (d0, z0) (32 → 2 plus 28 → 2); each cluster state is updated by [state 32, pooled 32, provisional 2] = 66 → 32 → 32 (GELU), added to the state |
| own-cluster score | 16 → 1 | 16 → 1 | 32 → 1 |
| gate + proposals | gate 16 → 1, softmax over clusters + "none"; proposal 16 → 2 plus 28 → 2; the gate also pools the cluster states (gated mean) | same | same at 32 |
| regression output | [track 16, pooled 16] = 32 → 32 → 5 (GELU) | same | 64 → 64 → 5 |
| classification output | 32 → 32 → 5 | same | 64 → 64 → 5 |
| linear path | 41 → 2 | 41 → 2 | 41 → 2 |
| parameters | 6,149 | 8,373 | 22,065 |
| multiply-accumulates per track, mean / at 27 clusters (AAAA) | 25,339 / 49,418 | 56,222 / 128,042 | 115,891 / 232,826 |
| of which per-cluster parts (mean) | token MLP 19,352 + gate/proposals 1,713 | + transformer block 30,882 | token MLP 58,056 + message round 41,526 + 2,721 |
| mean, AAAI / IAAA | – | 52,096 / 25,178 | – |

The reduced models each carry one unused parameter vector of width d (a "none" key left over from the attention
pooling they do not use): 16 or 32 numbers, included in the counts.

**Loss.**
- **The reference:** the 1.1M network fed OT track + vertex + clusters of the same fold, trained on the events
  outside the fold and applied to those same events.
- **The sum:** 0.5 × (the label loss of section 2, with the own-cluster term) + 0.5 × (matching terms).
- **Matching terms:** 0.2 × Huber loss (δ = 3), summed over d0 and z0, of (μ_reduced − μ_1.1M) / max(σ_1.1M,
  0.1 target units), plus 5 × binary cross-entropy of the reduced network's five logits against the 1.1M network's
  probabilities.
- **What is not matched:** the 1.1M network's σ and correlation. In development, matching them dominated the loss and
  degraded every output.

**Training and selection.**
- **Optimiser:** AdamW (2e-3, weight decay 1e-4), one-cycle, batch 512, 30 epochs, early stopping after 6 epochs on
  the validation label loss (own-cluster term excluded), gradient clipping at 5.
- **Trials:** 3 per fold and size. A trial fails if its loss is non-finite or more than 3 × max(1.4826 MAD, 0.02) above
  the median; 2 of the 12 trials of the 25k network were flagged, none of the others.
- **Deployed form:** the best trial by validation ("best 1"). The mean of the best three is quoted as well.

**Development models not carried forward** (fold-0 validation, one trial; README section 5.1):
- a flat fixed-slot MLP (27 clusters × 11 inputs + the track → 32 → 32), 12.8k multiply-accumulates;
- a per-surface gated-slot model, 10.8k;
- its two-pass variant, 15.4k.

All three stalled near 600 µm in prompt z0.

## 5. The jet tagger (`train_jet.DeepSets`)

| block | layer | applied |
|---|---|---|
| per constituent | f → 64 → 64 (GELU, GELU), f = 20 candidate inputs or 31 (20 + 11 per-track outputs) | 16 constituent slots, masked |
| pooling | masked sum ÷ 16 and masked mean (64 + 64) | once |
| jet head | [sum 64, mean 64, ln jet pT, jet η] = 130 → 64 → 4 (GELU, dropout 0.1) | once |

- **Classes and loss:** 4 classes (b, c, light quark, gluon); cross-entropy.
- **Training:** AdamW (2e-3, weight decay 1e-3), batch 256, at most 60 epochs, early stopping after 8.
- **Trials:** 5 per fold; the best 3 by validation loss averaged.
- **Discriminant:** p_b / (p_b + p_light).
- **Size:** 14,148 / 14,852 parameters; 94,592 / 105,856 multiply-accumulates per jet.
- **The 11 per-track inputs:** d0 [mm], ln σ(d0), d0/σ(d0), z0 − z_vertex, ln σ(z0), the five probabilities, and a
  has-track flag.
