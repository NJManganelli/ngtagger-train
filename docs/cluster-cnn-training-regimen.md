# SmartPixels cluster-CNN training regimen

2026-10-14

The angles in the canon_v3 nanos that come from a network (class C, 29% of clusters) use exactly two small CNNs. One serves all
four barrel layers IL1–IL4; the other serves the first four forward discs ID1–ID4 (TFPX 1–4).

Within each network every sensor is treated as the same: both module orientations, both z ends, every ladder and φ, and every
disc ring and facing. Nothing is flipped or mirrored. The network tells these sensors apart only through extra numeric inputs:
layer or disc number, orientation, z side, position and the direction from the origin.

TFPX 5–8 and TEPX have no network and are not emitted. The SmartPixels response added afterwards treats every surface as one
sensor.

![Inner-tracker surfaces by the network they share](cluster-cnn-sensor-groups.svg)

Every barrel layer shares one network and every TFPX disc 1–4 shares the other; the outer forward discs get none.

## Which sensors count as the same

There are two sensor groups, each sharing one network in training and in deployment. Inside a group, the only things that
separate one sensor from another are the network's numeric inputs.

| Sensor class | Shares a network with | Deployed network | Not distinguished | Told apart by (inputs) |
| --- | --- | --- | --- | --- |
| IL1: 3D sensor, 1 chip, no Lorentz drift; both orientations (incl. 36 rotated modules); both z ends | IL2, IL3, IL4 | `barrel_tiny` (`spix_emu_cnn_barrel_v2.onnx`) | ladder, φ | layer one-hot, is3D, orientation (axZr, axXr), z side, origin→hit direction, global r and z, local x and y, cluster shape |
| IL2: planar 1×2, tanLA 0.202; both orientations; both ends | IL1, IL3, IL4 | `barrel_tiny` | ladder, φ | as IL1 |
| IL3, IL4: planar 2×2, tanLA 0.202; both orientations; both ends | IL1, IL2 | `barrel_tiny` | ladder, φ, module size | as IL1 |
| ID1–ID4 (TFPX 1–4): both ends, both facings, rings 1–4 (1×2 and 2×2), no drift | each other only | `disc_tiny` (`spix_emu_cnn_disc_v2.onnx`) | ring index, φ, module size | disc one-hot, facing (axZz), z side, origin→hit direction, global r (the only ring separator) and z, local x and y, cluster shape |
| TFPX 5–8, TEPX 9–12 | — | none: not emitted in canon_v3 | — | — |

The barrel network was trained on 2.36M class-T clusters (38% IL1, 27% IL2, 19% IL3, 15% IL4). The disc network was trained on
3.0M class-T clusters, 24–26% per disc.

Two later stages treat even more sensors as one:

- **The SmartPixels response** (added to every cluster, class T and C) comes from one simulated dump for all eight surfaces. The
  only surface-dependent setting is a −0.312 shift of the α lookup key on the discs.
- **The published σ** is one table entry per surface (8 in all), crossed with |cot|. It pools orientations, ends, rings and φ.

Earlier designs drew the lines differently. The first disc model pooled all 12 discs (TFPX 1–8 and TEPX); a unified
barrel-plus-disc model was rejected because the separate disc model was better (σ_MAD on β 8.2° vs 8.8°).

## How pooled sensors are made comparable

No transformation is applied: images and targets stay in each module's own local frame (u = local x, 25 µm; v = local y,
100 µm; w = sensor normal). Pooling relies on the physics being identical in that frame.

- **Why flipped and unflipped modules can share a network.** Charge collects at w = −t/2 on every module, and the Lorentz angle
  is one value per layer for both orientations. In its own frame a flipped module is the same sensor.
- **What a flip does change is the prior.** It reverses u and w together, so for the same track cotα keeps its sign and cotβ
  reverses. The pixel image is nearly symmetric under v-reflection, so the sign of β cannot come from the pixels. It must come
  from the orientation and z-side inputs. The same holds for α on IL1 and on the discs, which have no drift.
- **Frames.** Barrel: v = −global z on every module; w = ±r̂. Discs: v = −r̂ on every module; w = ±ẑ (the facing).

Sign accuracy of β (and disc α) by input set, from the v2 study's validation:

| Inputs | Barrel β | Disc β | Disc α |
| --- | --- | --- | --- |
| image + layer only | 0.68 | 0.50 | 0.50 |
| + orientation | 0.68 | 0.57 | 0.50 |
| + orientation and z side | 0.88 | 0.996 | 0.50 |
| + origin→hit direction and position (deployed set) | 0.90 | 0.997 | 0.72–0.75 |

Orientation alone does not help; orientation combined with z side does. An explicit image flip ("canon" variant) gave the same
result as the side input and was not deployed.

The grouping rests on this frame argument, not on an ablation. No model per orientation, per ring or for IL1 alone was ever
trained (an IL1-only run was queued but never ran). An IL2–IL4-only model matched the pooled IL1–IL4 model on IL2–IL4 to within
0.03° in α and 0.1° in β.

## Inputs, targets and training

Both deployed networks are the same small fp32 CNN (about 70k parameters), trained on class-T clusters of 125 PU200 TTbar events
from RelVal files 1–2.

| | Deployed CNN (`barrel_tiny`, `disc_tiny`) | A1 residual model (one per group) |
| --- | --- | --- |
| Image | 24 × 16 pixels (rows local x, columns local y), centred on the bounding box; 4-bit digi ADC; channels ADC/16, occupancy, x and y coordinate maps | none |
| Numeric inputs | 23 (barrel) or 21 (disc), listed in the grouping table; normalised inside the ONNX graph | CNN α, β, σα, σβ; sizeX, sizeY, log charge; r, \|z\|; local x, y; layer or disc one-hot. No orientation or side input |
| Target | signed atan(cotα), atan(cotβ) in the module frame, from the dominant TrackingParticle's helix; Lorentz drift learned, not removed | the residual true − CNN, drawn from a 156-bin learned histogram |
| Loss | Huber (SmoothL1) per angle + Gaussian NLL for σ + position and histogram auxiliaries | cross-entropy |
| Optimiser | AdamW, lr 2e-3, OneCycle, batch 1024; 6 epochs (barrel), 4 (disc); last epoch kept | Adam, lr 2e-3, cosine, 20 epochs; best epoch kept |
| Size, time | 69.8k / 69.7k parameters; about 3–4 min each on Apple MPS | 57k parameters |

The CNN's own σ output feeds only A1; it is not the published uncertainty. There is no η, pT, bunch-crossing or timing input.

## How CMSSW applies them

The same per-cluster rule runs on every surface, in `SmartPixelsRecHitProducer`:

1. **Class T** if the cluster's dominant TrackingParticle is charged and its helix crosses the module within 1 cm of the hit (no
   pT cut). **Class C** otherwise.
2. Pseudo-truth: the helix angle for class T; the CNN angle plus an A1 residual draw for class C. The CNN and A1 run only on
   class C.
3. Take the 32 nearest rows of the shared SmartPixels dump in (α, β), use their median residual as a bias, and pick one row r by
   a hash of (run, event, detId, cluster index).
4. Emit out = pseudo + bias + 1.5 · (r − bias), then cot = tan(out).
5. Publish σ from the static per-surface table.

Class-C fraction in canon_v3, per surface:

| IL1 | IL2 | IL3 | IL4 | ID1 | ID2 | ID3 | ID4 | All |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.20 | 0.29 | 0.37 | 0.43 | 0.25 | 0.27 | 0.30 | 0.32 | 0.293 |

CMSSW reproduces the Python reference on 20 events of file 3: identical class, CNN angles within 2.7e-4°, and identical A1 draws
except for 1.5e-5 of clusters.

## Known caveats

- **Pooling untested by ablation.** No per-orientation, per-ring or IL1-only model exists; the equivalence of flipped and
  unflipped modules is argued from the local-frame physics.
- **The β sign comes from geometry, not pixels.** The disc β sign and most of the barrel β sign come from the origin→hit
  direction and z-side inputs. For non-prompt clusters this prior can be wrong.
- **Class C is out of distribution.** Both the CNN and A1 were trained on class T only; class C is unlinked clusters, neutral
  particles, and clusters more than 1 cm from their helix (delta rays, loopers).
- **Barrel β has heavy tails.** The core is 2.7°, but the full RMS is 17° (21.5° on IL1), with 25% of clusters beyond 10°.
- **Disc β is limited by the response, not the CNN.** The emitted full RMS is about 18–19° for both classes. The shared dump
  simulates a different sensor (50 × 12.5 µm, 100 µm thick, against the IT's 25 × 100 µm, 150 µm), and its small-|β| plateau
  gives a facing-dependent offset (+8.0 / +8.7° vs −2.2°).
- **Training events are inside canon_v3 files 1–2.** No overfitting was seen (training vs test full RMS within 0.1°), but clean
  tests should use file 3 or later.

## Sources

All local; read on 2026-10-14. Full findings with line-level citations:
`/Volumes/WDMac/smartpixels_scratch/cluster_cnn_models/TRAINING_REGIMEN_FINDINGS.md`.

- Training code: `ngtagger-train/eval_spixel_angles/cluster_cnn/` (`fast_train.py`, `fast_models.py`, `fast_build_cache.py`,
  `fast_a1.py`, `emu_export_onnx.py`, `emu_sigma_table.py`; v2 study `v2_train.py`, `v2_common.py`).
- Models and logs: `smartpixels_scratch/emu_fast/` (models, `build_cache.log`, `queue.log`), `smartpixels_scratch/cluster_cnn_v2/`,
  `smartpixels_scratch/cluster_cnn_models/`.
- CMSSW application: `L1Trigger/Phase3SmartPixels/plugins/SmartPixelsRecHitProducer.cc` (class rule, model routing, inputs),
  `python/customizeSmartPixels_cff.py` (model files), `interface/SmartPixelsSurface.h` (emitted surfaces).
- Geometry: `SmartPixelsStudies/ClusterAdcNtuple` ntuple, `data_all/meta.parquet`.
