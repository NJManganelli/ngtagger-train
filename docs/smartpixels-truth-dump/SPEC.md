# Truth dump for the SmartPixels sensor team: specification

2026-11-18, 19:40 CST (first version 09:50 CST; the tables were rewritten at 19:30 CST with every module-frame column
in the PixelAV convention, on the physicist's word). Describes the dump of 100 TTbar events, 200 pileup, D121 geometry:
`/Volumes/WDMac/smartpixels_scratch/truth_dump/ttbar_file1/`. The column-by-column list, counts, sizes and checks are in
`README.md` beside this file; this document fixes the three things a user must not get wrong:

1. which angle convention the columns are in (section 2);
2. which of three truth sources an entry comes from (section 3);
3. what each source can and cannot be used for: positions, angles, momentum, multiple scattering (section 4).

Section 5 records what changed on 2026-11-18.

## 1. The tables

| table | one entry per | key |
|---|---|---|
| `crossings.parquet` | crossing of a particle through an Inner Tracker pixel module | (run, lumi, event, particle_key, detId) |
| `particles.parquet` | particle with at least one crossing | (run, lumi, event, particle_key) |
| `sensors.parquet` | Inner Tracker pixel module (4,000) | detId |

Every crossing carries its module's centre, its three local axes as global unit vectors, and the magnetic field at the
module centre in global and in module coordinates. Units: cm, GeV, ns, T, rad.

## 2. Frames and angle conventions

### 2.1 Two frames: CMSSW and PixelAV

"SmartPixels convention" is ambiguous and is not used. Two conventions exist for the module frame and for α and β:

| | CMSSW convention | PixelAV convention |
|---|---|---|
| frame | CMSSW's module frame (`GeomDet::toLocal`, geometry without alignment; the frame of the digitizer and of the sim hits) | x_pix = −y_cms, y_pix = −x_cms, z_pix = −z_cms (a proper rotation) |
| x axis | the 25 µm pitch; along rφ, the bending direction, in the barrel | the 100 µm pitch; along the beam direction in the barrel |
| y axis | the 100 µm pitch | the 25 µm pitch; the bending direction in the barrel |
| z axis | the sensor normal | the sensor normal, opposite sense |
| cot α | direction x / direction z in the CMSSW frame | direction x / direction z in the PixelAV frame |
| cot β | direction y / direction z in the CMSSW frame | direction y / direction z in the PixelAV frame |
| bending angle (barrel) | α | β |
| used by | CMSSW pixel templates and CPE; the nano's `localCotAlpha/Beta`, `tpLocalCotAlpha/Beta`; the dumper's intermediate TTree | the PixelAV simulation files and the sensor team's networks trained on them |

### 2.2 What the files contain: PixelAV only

**Every module-frame quantity in the three tables is in the PixelAV convention, and its column name contains
`pixelav`.** No column is in the CMSSW module frame. Global quantities (`global_mid_*`, `global_p_*`, `centre_*`,
`b_global_*`, the particle kinematics) are in the CMS global frame and have no prefix.

| quantity | columns |
|---|---|
| position of the crossing on the module | `pixelav_x`, `pixelav_y`, `pixelav_z` |
| entry and exit points | `pixelav_entry_{x,y,z}`, `pixelav_exit_{x,y,z}` |
| direction of motion (unit vector) | `pixelav_dir_{x,y,z}` |
| angles | `pixelav_cot_alpha` = `pixelav_dir_x / pixelav_dir_z`; `pixelav_cot_beta` = `pixelav_dir_y / pixelav_dir_z`; `pixelav_alpha`, `pixelav_beta` = π/2 − atan of the cotangent, in (0, π), π/2 at normal incidence |
| charge centroid | `pixelav_charge_x`, `pixelav_charge_y` |
| the helix on a sim-hit entry | `helix_pixelav_x`, `helix_pixelav_y`, `helix_pixelav_cot_alpha`, `helix_pixelav_cot_beta` |
| module axes as global unit vectors | `pixelav_{x,y,z}_axis_{x,y,z}` |
| magnetic field at the module centre | `pixelav_b_{x,y,z}` |
| module sizes (sensors table) | `pixelav_pitch_x` (100 µm), `pixelav_pitch_y` (25 µm), `pixelav_n_x`, `pixelav_n_y`, `pixelav_half_x/y`, `pixelav_active_x/y` |
| which way the module faces (sensors table) | `pixelav_z_dot_radial`, `pixelav_z_dot_global_z` |

Global position = `centre + pixelav_x·pixelav_x_axis + pixelav_y·pixelav_y_axis + pixelav_z·pixelav_z_axis`.

### 2.3 Conversion to the CMSSW convention

Stored in the files themselves: the metadata key `convention` of each table, and the description of each column.

| CMSSW | = | PixelAV |
|---|---|---|
| cms_x | = | −pixelav_y |
| cms_y | = | −pixelav_x |
| cms_z | = | −pixelav_z |
| cms_cot_alpha | = | +pixelav_cot_beta |
| cms_cot_beta | = | +pixelav_cot_alpha |
| cms_alpha | = | pixelav_beta |
| cms_beta | = | pixelav_alpha |
| cms pitch_x, rows | = | pixelav_pitch_y, pixelav_n_y |
| cms pitch_y, columns | = | pixelav_pitch_x, pixelav_n_x |

- The three position lines hold for every vector: positions relative to the module centre, directions, field
  components, and the module axes (the CMSSW local x axis as a global vector is −`pixelav_y_axis`).
- The angles exchange names with no sign change, because both direction components change sign together.
- The cotangents do not depend on the sense of travel.
- The origin is the module centre in both frames. The PixelAV origin within a pixel or a pixel array is not defined
  by this dump.

### 2.4 How the modules sit in the PixelAV frame

| | barrel (TBPX) | discs (TFPX, TEPX) |
|---|---|---|
| PixelAV x | parallel to the global z axis on all 864 modules | the 100 µm pitch |
| PixelAV y | along rφ; follows the global φ direction on 432 modules and opposes it on the other 432 | the 25 µm pitch |
| PixelAV z | the normal; inward on half the modules and outward on the other half (`pixelav_z_dot_radial`) | the normal, along +z or −z (`pixelav_z_dot_global_z`) |
| field | along +PixelAV x on all 864 modules: `pixelav_b_x` = +3.81 T, the other two components below 0.001 T | along the normal: `pixelav_b_z` = ±3.81 T (TFPX), ±3.75 T (TEPX); in-plane components below 0.014 T |

**The modules are Phase 2 modules, not SmartPixels sensors.** The dump contains the D121 geometry: 25 × 100 µm pitch,
150 µm thick. "PixelAV" in the column names is a rotation of the frame and a naming of the angles only. Positions are
in cm on a Phase 2 module; the incidence angles are geometric and do not depend on the pitch.

Short maps to short and long to long. In both the Phase 2 module and the PixelAV simulation of the SmartPixels sensor
the short pitch (25 µm; 12.5 µm) is along the bending direction, perpendicular to the field, and is PixelAV y; the
long pitch (100 µm; 50 µm) is along the beam, parallel to the field, and is PixelAV x. The ratio is 4 in both. (The
SmartPixels pitches are quoted from the PixelAV dataset description, not read from this dump.)

### 2.5 Where the relation between the two conventions is established

The convention audit of the study (`ngtagger-train-spixbits/eval_spixel_angles/convention_audit/REPORT.md`) checked
the exchange and the absence of a sign change against the PixelAV sample used for the project's angle response, on
barrel modules with the field along +PixelAV x: the cluster-size minimum from the Lorentz drift sits at the same signed
bending angle (−0.15 in cotangent) on both sides. All 864 barrel modules of this dump have that field orientation, so
the relation holds for every barrel module. **On the discs there is no such check**: the field is along the sensor
normal, there is no Lorentz shift to fix a sign, and the relation is applied there as a definition.

## 3. The three sources of a crossing

`crossings.source` says where the truth of an entry comes from. Which one applies is decided by what the input file
stores, not by a choice in the dump.

| source | applies to | made from | per event | share |
|---|---|---|---|---|
| `sim hit` | the hard interaction | one entry per Geant4 sim hit (`PSimHit`) on an Inner Tracker pixel module | 3,445 | 1.8 % |
| `helix` | pileup particles that are charged TrackingParticles | the particle's helix from its production point and momentum, intersected with the module | 132,677 | 69.8 % |
| `charge only` | pileup crossings with neither | the digitized charge the particle left on the module (pixel digi sim links) | 53,858 | 28.3 % |

Why three:

- **Sim hits exist for the hard interaction only.** The 200 pileup interactions are mixed in at digitization and their
  sim hits are not stored. Every hard-interaction crossing with charge has a sim hit (0 exceptions in 100 events).
- **TrackingParticles exist for all interactions above a threshold:** pT > 0.1 GeV, charged, |rapidity| < 5 in this
  RelVal file. 73.1 % of pileup crossings have one; for 2.7 % of those the helix never meets the module plane.
- **The rest** are pileup particles below 0.1 GeV, pileup particles that are not TrackingParticles, and neutral
  particles whose secondaries left the charge. They are known only through the charge they deposited.

The matching column in `particles.parquet` is `kinematics_source`: `SimTrack` (hard interaction), `TrackingParticle`
(pileup) or `none`.

Every entry of every source also carries the particle's digitized charge on the module: `n_pixels`, `charge_adc`,
`pixelav_charge_x/y`.

## 4. What each source gives, and how good it is

### 4.1 Summary

| quantity | `sim hit` | `helix` | `charge only` |
|---|---|---|---|
| position at the sensor | Geant4 entry, exit and midpoint | helix point on the mid-plane; entry and exit by a straight line through the sensor | centroid of the digitized charge on the mid-plane; no entry or exit |
| position accuracy | exact (simulation truth) | core in the bending direction (PixelAV y) 16 µm above 5 GeV, 0.3 mm at 0.5–1 GeV, 4.7 mm below 0.2 GeV; tails of centimetres | barrel core 20 µm in PixelAV x and 9 µm in PixelAV y, with a 12 µm shift in y; discs 26–31 µm and 6–7 µm |
| direction, α and β | the chord from entry to exit | the helix tangent at the crossing | none (null) |
| angle accuracy (cotangent) | exact | core 2e-4 above 5 GeV, 1.6e-3 at 0.5–1 GeV, 0.017 below 0.2 GeV; RMS 0.1 to above 1 | – |
| momentum | \|p\| at entry into the sensor | \|p\| at production | none |
| multiple scattering and energy loss before the sensor | included | **not included** | – |
| energy loss in the sensor, time of flight, Geant4 process, species of the hitting particle | yes | null | null |
| magnetic field model | Geant4, the full field map | uniform 3.8 T along z | – |

The helix accuracies are measured, not estimated: in the hard interaction a crossing has both a sim hit and, for
charged TrackingParticles, the helix (72 % of sim-hit entries carry the `helix_*` columns). The numbers are the core
width (half of the central 68 %) of helix − sim hit over 176,000 crossings; the full table by pT is in `README.md`.

### 4.2 `sim hit`

- **Positions.** `pixelav_entry_*`, `pixelav_exit_*` are the ends of the Geant4 step through the sensor,
  `pixelav_x/y/z` their midpoint. For a particle created or stopped inside the sensor they lie inside it, not on its faces: 14.5 % of sim
  hits span less than 140 of the 150 µm.
- **Angles.** From the chord exit − entry, not from the momentum vector at entry. Over 150 µm of silicon the two differ
  by the scattering and curvature inside the sensor, which is small against every number in this document; the chord is
  the direction the charge deposit follows.
- **Momentum.** `p` is |p| at entry, after all energy loss upstream.
- **Multiple scattering.** Fully present: positions and directions are those of the scattered Geant4 track. This is
  the only source on which scattering can be measured. Two ways:
  - between surfaces: the change of global direction (`global_p_*`) of one `particle_key` from one surface to the next;
  - against the unscattered trajectory: `pixelav_cot_*` − `helix_pixelav_cot_*` and `pixelav_x/y` −
    `helix_pixelav_x/y`. Above 2 GeV this difference grows outward through the barrel, as accumulated scattering does:

    | barrel layer | `pixelav_cot_beta` (bending) core | `pixelav_y` (bending direction) core |
    |---|---|---|
    | 1 | 3.4e-4 | 1.2 µm |
    | 2 | 5.9e-4 | 15 µm |
    | 3 | 7.0e-4 | 38 µm |
    | 4 | 8.0e-4 | 63 µm |

    It also contains energy loss and the difference between the real field and the uniform one, so it is an upper
    bound on the scattering alone.
- **Which particle.** 19.5 % of sim hits were made by a secondary that Geant4 did not save (delta ray, conversion or
  Compton electron, nuclear fragment). The hit is then filed under the nearest saved ancestor, with
  `hit_by_secondary = true` and the secondary's own species in `hit_pdgId`; its position, angles and momentum are the
  secondary's, not the ancestor's. For a clean primary-particle sample require `hit_by_secondary = false` and
  `pair_entries = 1` (24 % of sim hits share their particle and module with another hit).
- **Statistics.** 3,445 per event: this is the hard interaction, so harder and more central than the pileup that
  makes 98 % of the occupancy.

### 4.3 `helix`

- **Model.** The TrackingParticle's production point and momentum, a perfect helix in a uniform 3.8 T field along z.
  No multiple scattering, no energy loss, no decay in flight, no field non-uniformity.
- **Positions.** The helix is intersected with the module mid-plane, taking the intersection nearest the particle's
  charge centroid on that module. Entry and exit are where the straight line along the tangent meets the two faces.
  The position is therefore where the unscattered particle would have crossed, not where it did.
- **Angles.** The tangent of that helix. Compared with the true direction it lacks the scattering angle accumulated
  from production to the sensor.
- **Momentum.** `p` is the production |p|.
- **Accuracy by pT** (helix − sim hit on the hard interaction):

  | particle pT | `pixelav_cot_alpha` core | `pixelav_cot_beta` core | `pixelav_y` core | helix more than 1 mm / 1 cm from the sim hit |
  |---|---|---|---|---|
  | < 0.2 GeV | 0.018 | 0.016 | 4.7 mm | 70 % / 30 % |
  | 0.2–0.5 GeV | 0.0044 | 0.0043 | 0.95 mm | 43 % / 13 % |
  | 0.5–1 GeV | 0.0016 | 0.0016 | 0.31 mm | 17 % / 3.5 % |
  | 1–2 GeV | 9.4e-4 | 8.4e-4 | 0.14 mm | 6.7 % / 2.0 % |
  | 2–5 GeV | 5.7e-4 | 4.7e-4 | 60 µm | 2.6 % / 1.5 % |
  | > 5 GeV | 2.1e-4 | 1.6e-4 | 16 µm | 1.2 % / 0.8 % |

  90 % of pileup helix entries are below 1 GeV, so the upper lines describe most of them.
- **Tails.** The RMS is tens to thousands of times the core (table in `README.md`). The tails are loopers on a later turn, charge left by an unsaved
  secondary of the particle, and particles that interacted. `helix_dist` (helix point to charge centroid) flags them;
  19 % of helix entries lie outside the module's active area.
- **Multiple scattering.** Cannot be measured on these entries and is absent from their angles and positions. A
  distribution of incidence angles built from helix entries is narrower than the real one by the scattering; for the
  mean incidence angle on a module this does not matter, for the angle of one particle at one sensor it is the error
  in the table above.
- **Use.** Angles as the ideal incidence direction of a pileup particle, with the pT-dependent error above, after a
  cut on `helix_dist` and on pT. Not for position residuals at the scale of the pixel pitch below about 5 GeV: there
  the charge centroid of the same entry is the better position.

### 4.4 `charge only`

- **Position.** (`pixelav_x`, `pixelav_y`, `pixelav_z`) = (`pixelav_charge_x`, `pixelav_charge_y`, 0): the charge-weighted mean of the centres of the
  pixels carrying this particle's charge. It is a property of the digitized deposit, not a particle position.
- **How far that is from the particle.** Measured on sim-hit entries, which carry both (charge centroid − sim-hit
  midpoint, single hits by the particle itself with charge):

  | part | `pixelav_x` (100 µm pitch) core | `pixelav_y` (25 µm pitch) core | median shift in `pixelav_y` |
  |---|---|---|---|
  | TBPX | 20–21 µm | 9 µm | −12 µm |
  | TFPX | 26–29 µm | 6–7 µm | 0 |
  | TEPX | 26–31 µm | 6–7 µm | 0 |

  The −12 µm shift in the barrel is the Lorentz drift in the 3.81 T field along +PixelAV x; it has the same sign on
  all barrel modules. On the discs the field is along the drift and there is no shift. The widths are the pixel
  granularity and the read-out threshold.
- **Angles, momentum, scattering.** None. The columns are null, and the particle's entry in `particles.parquet` has
  `kinematics_source = none`: no species, no kinematics, no production point.
- **What these particles are.** By the hard interaction, where the same kind of crossing can be identified: about 70 %
  electrons below 0.1 GeV and about 20 % photons whose unsaved secondaries carry the charge. For pileup this cannot be
  checked.
- **Use.** Occupancy and charge of the soft background on each module. Not for anything that needs a direction.

### 4.5 Consequences for a study mixing the sources

- The sources differ in population as well as in quality: sim hits are the hard interaction, the other two are
  pileup. A comparison between sources is also a comparison between those populations.
- Anything that needs the true angle of an individual particle at better than about 1e-3 in cotangent, or its true
  position at the pixel scale, or the scattering itself, must use `sim hit` entries: 3,445 per event before the clean-primary selection of 4.2.
- Sim-hit truth for pileup would need the mixing replayed with the same pileup input files, keeping the pixel sim-hit
  crossing frames. Those files are not local.

## 5. What changed on 2026-11-18

The first version of the tables (2026-11-17) had the angles in the PixelAV convention under the names
`smartpixels_*`, the positions, directions, field and module axes in the CMSSW module frame under the names
`local_*`, and a stored note that wrote "CMSSW/PixelAV" as if the two conventions agreed. The tables were rewritten
from the same intermediate ROOT files:

- every module-frame column is now PixelAV and named `pixelav_*` (section 2.2); the converter refuses to write a
  column named `local` or `smartpixels`;
- the stored note is replaced by the conversion of section 2.3, in the table metadata and in the column descriptions;
- the values are unchanged apart from the rotation: on the first 728,000 crossings each compared new column equals the
  old one with the sign of section 2.3, bit for bit; the helix-against-sim-hit widths, the containment counts and the
  module-to-global round trip are identical to the first version;
- new check: `pixelav_cot_alpha/beta` against `pixelav_dir_x/y / pixelav_dir_z`, largest relative difference 6e-8.

Sizes are unchanged (crossings 1,644 MB, particles 133 MB). Anyone holding the first version must replace it.

## 6. Provenance

- Input: `RelValTTbar_14TeV_PU_150X_mcRun4_realistic_v1_STD_D121_RegeneratedGS_PU-v1_file1.root`, 100 events.
- Code: CMSSW_20_1_0_pre1, package `SmartPixelsStudies/TruthDump`, local branch `smartpixels-truthdump`
  (analyzer `plugins/SmartPixelsTruthDumper.cc`, converter `test/truthDumpToParquet.py`, checks
  `test/checkTruthDump.py`).
- Numbers in section 4: helix against sim hit from `checks.json` and `README.md`; charge centroid against sim hit and
  the module orientation and field table measured for this document on the same 100 events.
- Re-conversion: lane job `truthdump-reconvert-pixelav`, 2026-11-18 19:29–19:30 CST
  (`~/smartpixels/cmssw/work/truth_dump/run_reconvert_pixelav.sh`).
- Convention relation: `ngtagger-train-spixbits/eval_spixel_angles/convention_audit/REPORT.md`.
