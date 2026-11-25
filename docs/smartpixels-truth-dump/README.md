# SmartPixels truth dump: particles crossing the Inner Tracker pixel sensors

The SmartPixels sensor team asked for the truth of every particle that crosses an Inner Tracker pixel module (TBPX,
TFPX, TEPX). This dump gives the position and angles at the sensor and the particle's kinematics and identity. On the
same entry it gives the module's position and orientation and the magnetic field there.

The first production is **100 events of TTbar with 200 pileup interactions** (RelVal, D121 geometry), produced on
2026-11-17 at 21:40–21:48 CST. **The tables were rewritten on 2026-11-18 at 19:30 CST: every module-frame column is
now in the PixelAV convention and named `pixelav_*`** (`SPEC.md`, sections 2 and 5). A copy made before that must be
replaced.
`/Volumes/WDMac/smartpixels_scratch/truth_dump/ttbar_file1/`

The dump has three parquet tables:

| table | one entry per | key | entries per event | bytes per event |
|---|---|---|---|---|
| `crossings.parquet` | crossing of a particle through a module | (run, lumi, event, particle_key, detId) | 189 979 | 16.4 MB |
| `particles.parquet` | particle with at least one crossing | (run, lumi, event, particle_key) | 30 195 | 1.33 MB |
| `sensors.parquet` | Inner Tracker pixel module | detId | 4 000 in total | 0.13 MB, once |

The dump covers all Inner Tracker pixel modules, whatever the detector scenario, because it is truth. The `surface`
column selects the SmartPixels surfaces: 1–4 are barrel layers 1–4 and 11–14 are discs 1–4 (the same numbering as the
nano's `L1TSmartPixelsCluster_surface`). The other discs are 15–18 (TFPX discs 5–8) and 19–22 (TEPX discs 9–12).

## Input

`RelValTTbar_14TeV_PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU-v1_file1.root` (12.6 GB, 100 events, SD
card). It was written by CMSSW_20_0_0_pre1 and has the D121 geometry (tracker T35), the geometry of the SmartPixels
studies. It is also the input of canon_v4 and canon_v5.

It was chosen over the Phase2Spring24 "Trk1GeV" TTbar file. In that file the TrackingParticles stop at pT > 1 GeV
(that is what "Trk1GeV" means), so only 7 % of pileup crossings could be given angles, against 71 % here. The Spring24
file was also written by CMSSW_14_0_9, before the data-format break of the CMSSW_20 line, and has D110 geometry. The
job can still read it (`sample=spring24`), in a release that reads that file.

## Where the truth comes from

**Sim hits cover the hard interaction only.** The 200 pileup interactions are mixed in at digitization from separate
files, and their sim hits are not stored. The file has no pixel crossing frame. All 344 481 Inner Tracker sim hits of
the 100 events belong to the hard interaction.

**Pixel digi sim links cover every interaction.** A link records which Geant4 track deposited which fraction of each
pixel's charge. Grouped by (particle, module), they give 189 478 crossings with charge per event:

- 2 944 per event are from the hard interaction (1.6 %). **Every one of these has a sim hit on that module.** There
  are 0 exceptions in 100 events.
- 186 535 per event are from pileup. They come from the in-time interactions plus three earlier bunch crossings,
  whose late hits make about 2 % of the links. Later bunch crossings deposit nothing.

**TrackingParticles exist for every interaction above a threshold.** The threshold is read from the file's stored
configuration (`mix.digitizers.mergedtruth.select`): pT > 0.1 GeV, charged, |rapidity| < 5, bunch crossings −3…+3,
signal and pileup. The ancestors of selected particles are added (`alwaysAddAncestors`). There are about 314 000
TrackingParticles per event.

## The three sources of a crossing (`crossings.source`)

| source | made from | entries per event | share |
|---|---|---|---|
| `sim hit` | one entry per Inner Tracker sim hit (hard interaction) | 3 445 | 1.8 % |
| `helix` | a pileup crossing whose particle is a charged TrackingParticle: its helix at the module | 132 677 | 69.8 % |
| `charge only` | a crossing with charge and neither of the above: the charge centroid only | 53 858 | 28.3 % |

- **`sim hit`**: the positions, the momentum at the sensor, the energy loss and the time of flight are Geant4's.
- **`helix`**: the TrackingParticle's helix, from its production vertex and momentum, in a uniform field equal to
  B_z at the origin (3.8 T). This is the same model as the nano's `tpLocalCotAlpha/Beta` (which carry the CMSSW names).
  - It is intersected with the module mid-plane, taking the crossing nearest the particle's charge centroid on that
    module.
  - Entry and exit are where the straight line through that point, along the helix direction, meets the two sensor
    faces.
  - 73.1 % of pileup crossings have a charged TrackingParticle. For 2.7 % of those the helix never crosses the module
    plane, and they become charge-only.
- **`charge only`**: the entry has the charge centroid, the number of pixels and the charge, but no momentum and no
  angles.

Every entry, whatever its source, carries the particle's digitized charge on that module (`n_pixels`, `charge_adc`,
`pixelav_charge_x/y`). The job can leave out the charge-only entries (`chargeOnly=False`).

### How good the helix is (measured on the hard interaction)

In the hard interaction, every crossing has both a sim hit and, for particles with a charged TrackingParticle, the
helix. The table compares them crossing by crossing. The selection is a sim hit made by the particle itself, the only
hit of that particle on that module, and a helix found: 176 000 crossings. The core width is half of the central 68 %
of helix − sim hit; the full RMS is also given.

| particle pT | crossings | `pixelav_cot_alpha` core / RMS | `pixelav_cot_beta` (bending) core / RMS | `pixelav_y` (bending direction) core / RMS | helix more than 1 mm / 1 cm from the sim hit |
|---|---|---|---|---|---|
| < 0.2 GeV | 35 413 | 0.018 / 1.1 | 0.016 / 0.44 | 4.7 mm / 4.3 cm | 70 % / 30 % |
| 0.2–0.5 GeV | 65 533 | 0.0044 / 5.5 | 0.0043 / 19 | 0.95 mm / 4.9 cm | 43 % / 13 % |
| 0.5–1 GeV | 38 370 | 0.0016 / 0.85 | 0.0016 / 0.37 | 0.31 mm / 6.2 cm | 17 % / 3.5 % |
| 1–2 GeV | 20 284 | 9.4e-4 / 0.23 | 8.4e-4 / 0.14 | 0.14 mm / 5.2 cm | 6.7 % / 2.0 % |
| 2–5 GeV | 10 823 | 5.7e-4 / 0.34 | 4.7e-4 / 0.12 | 60 µm / 5.4 cm | 2.6 % / 1.5 % |
| > 5 GeV | 5 958 | 2.1e-4 / 0.10 | 1.6e-4 / 0.074 | 16 µm / 1.8 cm | 1.2 % / 0.8 % |

- **Above 2 GeV (16 781 crossings).** Core widths:
  - `pixelav_cot_alpha` 4.1e-4 and `pixelav_cot_beta` 3.3e-4;
  - `pixelav_alpha` 2.8e-4 rad and `pixelav_beta` 3.3e-4 rad;
  - `pixelav_y` 40 µm and `pixelav_x` 48 µm.

  The full RMS (PixelAV cot α 0.28, cot β 0.11, α 0.080 rad, β 0.066 rad) comes from the 1–3 % of crossings where the
  helix misses the sim hit by more than 1 mm.
- **By barrel layer, above 2 GeV.**

  | barrel layer | `pixelav_cot_beta` core | `pixelav_y` core |
  |---|---|---|
  | 1 | 3.4e-4 | 1.2 µm |
  | 2 | 5.9e-4 | 15 µm |
  | 3 | 7.0e-4 | 38 µm |
  | 4 | 8.0e-4 | 63 µm |

  This is the multiple scattering the helix leaves out, growing outward.
- **Discs, above 2 GeV.** Core `pixelav_cot_beta` 2.3e-4 (TFPX) and 1.9e-4 (TEPX).
- **Pileup helix entries are 90 % below 1 GeV,** so the lower bins of the table describe most of them.
- **Their helix-to-charge-centroid distance (`helix_dist`) follows the same pattern.** The median is 2.9 mm below
  0.2 GeV, 0.35 mm at 0.5–1 GeV and 0.09 mm at 2–5 GeV.
- **19 % of helix entries lie outside the module's active area** (33 % below 0.2 GeV, 6–8 % above 2 GeV). There
  the helix passes beside the module that has the charge. At high pT this is mostly charge left on a neighbouring
  module by an unsaved secondary: 9 % of hard-interaction crossings above 2 GeV are hit only by secondaries.
  `helix_dist` flags all of these.

### What is missing or approximate

- **Pileup particles never have sim-hit truth.** Above the threshold they get the helix described above. The helix
  has no multiple scattering and no energy loss: |p| at the sensor is the production |p|. For a merged-bremsstrahlung
  TrackingParticle (several Geant4 tracks), the helix starts from the first track's production point and momentum.
- **Pileup particles below 0.1 GeV, and pileup particles that are not TrackingParticles,** get charge-only entries.
  They have no angles and no momentum, and their particles-table entry has `kinematics_source = none`. That is 35 % of
  all particles, and 28 % of crossings.
  - The hard interaction shows what kind of particles these are. Of its crossings by particles below 0.1 GeV, about
    70 % are electrons and about 20 % photons whose unsaved secondaries carry the charge.
  - The pileup ones should be the same kind. They cannot be checked, because the pileup has no stored SimTracks.
- **Neutral pileup particles** whose secondaries' charge is attributed to them get a charge-only entry, not a straight
  line. This follows "neutral particles only with sim hits".
- **Secondaries Geant4 did not save** (delta rays, Compton and conversion electrons, nuclear fragments) hand their hits
  and charge to the nearest saved ancestor's track id.
  - In the hard interaction, they are sim-hit entries of the ancestor, with their own `hit_pdgId` and `process_type`,
    and `hit_by_secondary = true`. That is 19.5 % of Inner Tracker sim hits. Their momentum and angles are the
    secondary's.
  - In pileup, their charge is folded into the ancestor's crossing.
- **Hard-interaction hits whose track id has no saved SimTrack** (5.1 % of sim hits) have a particle entry with
  `kinematics_source = none`.
- **Sim-hit entry and exit** are Geant4 step ends. For a particle created or stopped inside the sensor, they lie inside
  the sensor, not on its faces. 1.6 % of sim hits left no digitized charge (`n_pixels = 0`): they are late or below
  threshold.
- **Time of flight, energy loss, process type and hit particle type** exist for sim hits only. They are null on the
  other sources.
- **Generator links** exist for the hard interaction only: the file stores no generator particles for pileup.
- **Out-of-time pileup vertices** have only the bunch-crossing offset as their time: exactly −25, −50 or −75 ns. The
  file holds no time of their own.

## Conventions

- **Frame: PixelAV, for every module-frame column.** The full statement, the conversion to the CMSSW convention and
  where it was checked are in `SPEC.md`, section 2. In short:
  - cms_x = −pixelav_y, cms_y = −pixelav_x, cms_z = −pixelav_z (positions relative to the module centre, directions,
    field components, module axes);
  - cms_cot_alpha = +pixelav_cot_beta, cms_cot_beta = +pixelav_cot_alpha;
  - PixelAV x is the 100 µm pitch (parallel to the global z axis in the barrel), PixelAV y the 25 µm pitch (rφ, the
    bending direction, in the barrel), PixelAV z the sensor normal;
  - `pixelav_cot_alpha = pixelav_dir_x / pixelav_dir_z`, `pixelav_cot_beta = pixelav_dir_y / pixelav_dir_z` (β is the
    bending angle in the barrel); `pixelav_alpha`, `pixelav_beta` in (0, π), π/2 at normal incidence;
  - the same relations are stored in each table's metadata key `convention` and in the column descriptions.
- **Geometry without alignment**, the frame of the digitizer and of the sim hits.
- **Global position** = `centre + pixelav_x·pixelav_x_axis + pixelav_y·pixelav_y_axis + pixelav_z·pixelav_z_axis`. The
  axes are stored as global unit vectors. Which way PixelAV z points varies from module to module: see
  `pixelav_z_dot_radial` and `pixelav_z_dot_global_z`.
- **Units.** Lengths in cm, momenta and energies in GeV, times in ns, fields in T, angles in rad.
- The nano's `localCotAlpha/Beta` and `tpLocalCotAlpha/Beta` and the analyzer's intermediate TTree use the CMSSW
  names and frame.
- **Particle key.** `particle_key = (EncodedEventId << 32) | Geant4 track id`. This is the pair that sim hits and pixel
  links carry, so it is unique within an event. The particles table also gives it decoded: `bx`, `pileup_index` and
  `g4_track_id`. The hard interaction is `bx = 0, pileup_index = 0`.
- **Vertex times.** The SimVertex time is stored in seconds and converted to ns. A TrackingVertex time holds bunch
  crossing × 25 ns plus the vertex's own time in seconds; it is decoded to ns.
- **Nulls.** A quantity that does not apply to an entry is null in parquet. Examples: the time of flight on a helix
  entry, angles on a charge-only entry.

## Columns

### crossings

Each entry is one crossing of a particle through a module: one sim hit, one helix crossing, or one charge-only
crossing. Entries are ordered by event, then detId.

| column | type | unit / frame | meaning |
|---|---|---|---|
| run, lumi, event | uint32, uint32, uint64 | | event |
| particle_key | uint64 | | key into particles |
| detId | uint32 | | module; key into sensors |
| source | string | | `sim hit`, `helix` or `charge only` |
| pair_index, pair_entries | uint8 | | sim hits only: this hit's place, in time order, among the sim hits of the same (particle, module) pair, and their number (loopers re-entering, secondaries attributed to the same particle) |
| pixelav_entry_{x,y,z}, pixelav_exit_{x,y,z} | float32 | cm, PixelAV | sim hit: Geant4 entry and exit; helix: on the faces z = ±thickness/2; charge only: null |
| pixelav_{x,y,z} | float32 | cm, PixelAV | position of the crossing: sim hit: midpoint of entry and exit; helix: mid-plane crossing (z = 0); charge only: charge centroid (z = 0) |
| global_mid_{x,y,z} | float32 | cm, global | pixelav_{x,y,z} in global coordinates |
| p | float32 | GeV | sim hit: \|p\| at entry; helix: \|p\| at production; charge only: null |
| pixelav_dir_{x,y,z} | float32 | PixelAV, unit | direction of motion: sim hit (exit − entry)/\|exit − entry\| (null for zero length); helix: tangent at the crossing |
| global_p_{x,y,z} | float32 | GeV, global | p × direction |
| pixelav_cot_alpha, pixelav_cot_beta | float32 | – | pixelav_dir_x / pixelav_dir_z and pixelav_dir_y / pixelav_dir_z (β = bending in the barrel); cms_cot_beta = +pixelav_cot_alpha, cms_cot_alpha = +pixelav_cot_beta |
| pixelav_alpha, pixelav_beta | float32 | rad | PixelAV α and β in (0, π), π/2 − atan of the cotangent |
| energy_loss | float32 | GeV | sim hit only |
| tof | float32 | ns | sim hit only: time of flight at the hit, relative to the bunch crossing |
| process_type | int16 | | sim hit only: Geant4 process subtype that created the track making the hit (0 primary, 2 ionisation, 3 bremsstrahlung, 13 Compton, 14 conversion, 121 hadronic inelastic, 201 decay, …) |
| hit_pdgId | int32 | | sim hit only: species of the particle that made the hit |
| hit_by_secondary | bool | | sim hit only: hit_pdgId differs from the particle's pdgId, so the hit was made by an unsaved secondary attributed to this particle |
| n_pixels | uint16 | | pixels carrying a link of this particle on this module (0: the sim hit left no digitized charge) |
| charge_adc | float32 | ADC counts | Σ link fraction × digi ADC |
| pixelav_charge_x, pixelav_charge_y | float32 | cm, PixelAV | charge-weighted centroid of those pixels (pixel centres) |
| helix_dist | float32 | cm | helix: mid-plane crossing to charge centroid; sim hit: the particle's helix crossing to the sim-hit midpoint |
| helix_pixelav_cot_alpha, helix_pixelav_cot_beta, helix_pixelav_x, helix_pixelav_y | float32 | –, cm | sim hit only, when the particle is a charged TrackingParticle: its helix at this module (PixelAV), to measure the helix source |
| surface, part, subdet, layer, disc, side, ring | | | copied from sensors |
| centre_{x,y,z}, pixelav_{x,y,z}_axis_{x,y,z} | float32 | cm, global | copied from sensors: module centre and the PixelAV axes as global unit vectors (9 numbers) |
| b_global_{x,y,z}, pixelav_b_{x,y,z} | float32 | T | copied from sensors: field at the module centre, global and in the PixelAV frame |

### particles

| column | type | unit | meaning |
|---|---|---|---|
| run, lumi, event, particle_key | | | key |
| bx | int16 | | bunch crossing (−3 … +3; 0 = in time) |
| pileup_index | uint16 | | interaction within its bunch crossing (0 with bx = 0 is the hard interaction) |
| g4_track_id | uint32 | | Geant4 track id |
| hard | bool | | hard interaction |
| kinematics_source | string | | `SimTrack` (hard interaction, 1.4 % of particles), `TrackingParticle` (pileup, 63.3 %), `none` (no kinematics stored, 35.3 %) |
| pdgId, charge | int32, int8 | –, e | |
| mass, pt, eta, phi, px, py, pz | float32 | GeV, –, rad | at production |
| vertex_{x,y,z}, vertex_t | float32 | cm, ns | production vertex (null for the later Geant4 tracks of a merged TrackingParticle) |
| end_{x,y,z}, end_t, end_source | float32, string | cm, ns | where the particle ends: hard interaction `SimVertex` (the first vertex where Geant4 destroyed the track: decay, inelastic interaction, conversion, annihilation, photo-electric absorption, capture); pileup `TrackingParticle decay vertex`; otherwise `none` |
| gen_index, gen_status | int32, int16 | | index into `genParticles` and its status; only for the generator particle itself (same species and momentum); hard interaction only |
| generator_made | bool | | the production vertex has no parent track: made by the generator, not by Geant4 |
| vertex_known | bool | | |
| parent_pdgId, parent_key, parent_in_table | int32, uint64, bool | | parent particle, and whether it is itself in this table |
| tp_index | int32 | | index in the event's TrackingParticle collection (groups the Geant4 tracks of one TrackingParticle) |
| n_crossings | uint16 | | entries in crossings |

### sensors

| column | type | unit | meaning |
|---|---|---|---|
| detId | uint32 | | |
| part | string | | TBPX, TFPX, TEPX |
| subdet, surface, layer, ladder, module, disc, side, ring, panel | | | CMSSW numbering (disc: 1–8 TFPX, 9–12 TEPX; on the discs the ring is `pxfBlade`) |
| is3D | uint8 | | 3D sensor |
| centre_{x,y,z} | float32 | cm, global | module centre (origin of the module frame) |
| pixelav_{x,y,z}_axis_{x,y,z} | float32 | global, unit | the PixelAV axes as global vectors |
| thickness, pixelav_pitch_x, pixelav_pitch_y | float32 | cm | pitch along PixelAV x (100 µm) and y (25 µm) |
| pixelav_n_x, pixelav_n_y | int16 | | pixels along PixelAV x (CMSSW columns) and y (CMSSW rows) |
| pixelav_half_x, pixelav_half_y | float32 | cm | surface bounds along PixelAV x and y |
| pixelav_active_x, pixelav_active_y | float32 | cm | pixelav_n_x × pixelav_pitch_x, pixelav_n_y × pixelav_pitch_y |
| b_global_{x,y,z}, pixelav_b_{x,y,z} | float32 | T | field at the centre |
| pixelav_z_dot_radial, pixelav_z_dot_global_z | float32 | | PixelAV z axis · radial direction, PixelAV z axis · beam axis (signed: which way the sensor faces) |
| tilt | float32 | rad | angle between the normal and the radial direction (barrel) or the beam axis (discs) |

## Joining and reading

The geometry and field are already copied onto each crossing, so most work needs only crossings and particles:

```python
import pyarrow.parquet as pq
d = "/Volumes/WDMac/smartpixels_scratch/truth_dump/ttbar_file1"
x = pq.read_table(f"{d}/crossings.parquet", filters=[("surface", "in", [1, 2, 3, 4, 11, 12, 13, 14])],
                  columns=["run", "lumi", "event", "particle_key", "source", "surface", "pixelav_alpha",
                           "pixelav_beta", "p", "pixelav_b_x", "pixelav_b_y", "pixelav_b_z"]).to_pandas()
p = pq.read_table(f"{d}/particles.parquet",
                  columns=["run", "lumi", "event", "particle_key", "pdgId", "pt", "hard"]).to_pandas()
xp = x.merge(p, on=["run", "lumi", "event", "particle_key"], how="left")
print(xp.groupby(["surface", "source"]).size())      # crossings per SmartPixels surface and source
print(xp[xp.source == "sim hit"].pixelav_beta.describe())   # bending angle, sim hits only
```

The whole crossings table is 19 million entries. Selecting columns and surfaces as above, or streaming the file in
pieces (`pq.ParquetFile(...).iter_batches`), keeps memory small. The file is stored in pieces of 4 events each.

## Counts and sizes (measured, 100 events)

- **crossings:** 18 997 942 entries (189 979 per event), 1 644 MB: 16.4 MB per event, 86.5 bytes per entry. Per source,
  each written alone: sim hit 171 B, helix 106 B, charge only 33 B per entry (1.7 MB per event).
- **particles:** 3 019 514 entries (30 195 per event), 133 MB: 1.33 MB per event.
- **sensors:** 4 000 entries, 0.13 MB, once.
- **The copied geometry and field columns cost 0.17 MB per event**, 1.0 % of the crossings table. Dictionary and
  run-length encoding store each module's values once per run of entries.
- The analyzer's intermediate ROOT files are 14.8 MB per event (`part0`–`part3_numEvent25.root`, beside the parquet).
  They can be deleted once converted.

**Projected for 1 000 TTbar events:**

- about 18 GB of parquet;
- about 16 GB without the charge-only entries;
- plus about 15 GB of intermediate ROOT, which can be deleted after conversion.

The job takes about 3.7 s per event, plus about 15 s to start. It peaks at 2.5 GB of memory. 1 000 events
(10 files) would take about an hour of heavy-lane time.

## Checks (`checkTruthDump.py` on the 100 events; results in `checks.json`)

1. **Containment.**
   - All 344 481 sim-hit entry, exit and mid points lie inside the sensor thickness (±75 µm) and the active area.
   - All helix entries lie inside the thickness, by construction. 19 % lie outside the active area; see "How good the
     helix is".
   - All charge-only centroids lie inside the active area.
2. **Module-to-global round trip** against the module geometry:
   - sim hits agree to 0.15 µm at most, charge-only centroids to 0.01 µm;
   - helix crossings far outside their module agree to 9 µm at most, the float32 rounding of positions far from the
     module centre.
3. **Sim hit against helix:** the tables in "How good the helix is" above.
4. **Field direction.** |`pixelav_b_z`| / |B| is at most 0.0002 on the 864 barrel modules: the field lies in the sensor
   plane. It is 1.0000 on all 1 728 TFPX and 1 408 TEPX modules: the field lies along the normal.
5. **Angles against directions.** `pixelav_cot_alpha/beta` against `pixelav_dir_x/y / pixelav_dir_z`: largest relative
   difference 6e-8.
6. **Rewrite of 2026-11-18.** On the first 728 000 crossings every compared `pixelav_*` column equals the first
   version's column with the sign of the conversion, bit for bit; checks 1–4 give the same numbers as before.

## Not included, and what would add it

- **Link to reconstructed clusters**, a (detId, idxInDet) into the nano's SmartPixels cluster table. This is cheap:
  about 1 byte per entry. It needs the SmartPixels rec-hit chain run in the same job, as the cluster ntuple does
  (`ensureSmartPixelsRecHits`). Each crossing's pixels then fall into a cluster.
- **Sim-hit truth for pileup.** The only route is to replay the mixing with the same pileup input files and keep the
  pixel sim-hit crossing frames. The file stores the playback record (`CrossingFramePlaybackInfoNew_mix`). This needs
  the MinBias GEN-SIM pileup files, which are not local, and a digitization-sized job.

## Provenance

- **Code:** CMSSW_20_1_0_pre1 arm tree, local branch `smartpixels-truthdump`, package `SmartPixelsStudies/TruthDump`:
  - analyzer `plugins/SmartPixelsTruthDumper.cc`;
  - config `test/runTruthDump_cfg.py` (`sample=relval`);
  - converter `test/truthDumpToParquet.py`;
  - checks `test/checkTruthDump.py`.
- **Jobs:** heavy lane `truthdump-relval-f1-100ev`, driven by `~/smartpixels/cmssw/work/truth_dump/run_truthdump_full.sh`,
  with logs beside it. It ran in four parts of 25 events, because the container can write only to the internal disk.
  The 2-event smoke test is in `/Volumes/WDMac/smartpixels_scratch/truth_dump/smoke/`.
- **Truth-source study** (counts in "Input" and "Where the truth comes from"):
  `~/smartpixels/scratch_local/truth_dump/check/truth_source_check.py`, a raw reader of the CMSSW products that runs
  without CMSSW, on both files.
