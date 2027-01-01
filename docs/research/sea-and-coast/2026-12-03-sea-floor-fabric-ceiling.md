# The sea floor's look: a ceiling test at the planet's mesh

2026-12-03. Question: at the planet's mesh (12 km between nodes) and in windows of 3,000 km
and 10,000 km, does Earth's own sea-floor fabric read as Earth? Does it still read as Earth
when it is laid on the planet's ridges? How far is the generated floor? No build, no
download. This is step S0 of the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms), named in the
[outside view](../reviews/2026-12-03-outside-view-on-geography.md). The sheets, logs and scripts are in
the ignored folder `artifacts/research-notes/sea-fabric-2026-12-03/`; the planet's floor
is relief v57's, which was not yet in the repository.

## Verdict

- **Earth at this mesh reads as Earth.** At 3,000 km the slow Mid-Atlantic Ridge and the
  equatorial Atlantic show dense flow-parallel lineations (fracture zones and their
  traces), a ridge-parallel grain, an axis and seamounts. The fast East Pacific Rise reads
  smooth, which is also how Earth looks at fast ridges. At 10,000 km the grain of both
  oceans is plain. The look is not out of reach at 12 km: S1 is worth doing.
- **The transplant reads as sea floor, but only in good ridge coordinates.** With
  flow-line coordinates (colatitude about the ridge pair's rotation pole) the Earth
  residual replaces the cloud mottling with a grain, and the window reads much closer to
  Earth. Three things spoil it. The planet's own fracture-zone troughs run across the
  ridge, while its flow lines (small circles about the poles) run at a median 44° to that.
  Earth's big edifices come across as mirrored blobs. Within 700 km of land the old noise
  stays, because the transplant fades in with the generator's own margin blend.
- **The generated floor is far off, and mostly at the wrong scale.** Its
  "cloud mottling" lies at 160–1,000 km, not in the fabric band. There its roughness is 235 m in the 3,000 km window, against
  117–186 m on Earth, and 326 m in the 10,000 km window, against 190–255 m. In the 24–160 km band it has a third to a half of Earth's, and
  its only grain is a few straight fracture-zone troughs about 300 km apart.

## Data

- Earth: the cached 3.6M-node Earth mesh (`hypsometry/earth-3600000.npz`: nodes, land,
  coast distance), its sea depths (`continental-slope/earth-sea-3600000.npz`, from ETOPO
  2022) and its sea-floor ages (`sea-age/earth-age-3600000.npz`, Seton et al. 2020 grid
  sampled to the nodes). Radius 6,371 km, spacing about 12 km. The raw grids are not
  needed.
- Planet: the 3.2M build `artifacts/aethelara/planet-3200k-v56-rift` (seed 20261006,
  mesh spacing 11.9 km, radius 6,000 km). Its ground (mesh, land, coast) and its plates
  are rebuilt with the v57 code in `artifacts/w17/repo`. The "as generated" floor is
  **v57's `ocean_floor` recombined on that v56 ground** (no river delta shelves). The
  v57 3.2M build (`v57-3200k-s20261006`) had no `manifest.json` when this work ended.
  `s0_sheets.py` takes its folder as a fourth argument and then uses its saved floor.
  It checks that the mesh and coast match.

## Method

1. `planet_parts.py` reruns the first half of `plate_sea_floor_age_myr`. It keeps what the
   code throws away: the owning axis node, the signed distance less the transform offset
   ("across"; isochrons are its contours), the pair's relative pole, the segment
   coordinate, and the local full opening rate |ω_rel × r|. The age it gets is identical
   to the code's (max difference 0). It also computes the v57 floor twice: as built, and
   with its two noise terms switched off ("quiet": the isotropic hills `fbm3(seed+909, 5
   octaves, 6 per radius)` and the depth spread `spread_field`).
2. `s0_sheets.py` draws every panel the same way: the w15 colour ramp and hillshade, north
   up, triangle-linear at 6 km pixels (3,000 km) or nearest node at 12 km pixels
   (10,000 km).
   - Earth windows are centred on an axis node (age < 1 Myr). The slow ridge is at
     12.5°W, 19.5°S, the fast one at 112.5°W, 15.0°S and the fracture-zone window at
     16.6°W, 0.1°S. Half rates measured from the age gradient are 17, 77 and 16 mm/yr.
   - Planet window: an axis node picked automatically for open sea, a straight ridge and
     a middling rate (61.0°E, 18.3°S, near-E-W ridge, local full rate 52–111 mm/yr). A
     second window at a polar triple junction (179.8°W, 84.5°N) was the first choice of
     an earlier rule and is kept as a stress case.
   - Residual = depth less the depth-by-age curve (`plate_floor_depth_m`, the planet's
     Earth fit).
   - Transplant = quiet planet floor + Earth's residual, high-passed at 1,000 km, sampled
     at each planet node. It is read from a ridge-aligned Earth grid (6,000 km across ×
     5,000 km along; outside it the grid is mirrored) at x = planet "across" and
     y = planet flow-line coordinate. Between 90 and 700 km past the shelf it fades into
     the generated noise by the generator's own blend.
   - S1 mock = quiet floor + a band-limited (24–160 km) Gaussian field in the same
     coordinates. The field is a flow-parallel part (correlation 150 × 20 km) plus half
     as much isochron-parallel part (20 × 120 km). Its rms is set by the local rate
     (log-interpolated between Earth's measured slow and fast rms, 161 and 103 m). A
     stepped fracture zone (trough plus a transverse ridge on one side) is added at the
     code's own segment edges.
3. `s0_spectra.py`: directional band power on 1,200 km squares, 700 km off-axis on each
   flank, turned so the axis points up.

## Figures

Sheets: `s0-3000km.png`, `s0-10000km.png`. Variants:
`s0-3000km-owner.png` and `s0-10000km-owner.png`
use the owning axis node as the along coordinate. `s0-3000km-polar.png`
and `s0-10000km-polar.png` use the polar window. Every number is in
the `s0-figures*.json` files and the logs.

Measures over sea more than 300 km from land:

| Panel (3,000 km) | rms 24–160 km | rms 160–1,000 km | long/short | A (48–160 km) |
| --- | --- | --- | --- | --- |
| Earth, Mid-Atlantic Ridge (slow) | 161 m | 152 m | 0.9 | 0.30 / 0.35 (two flanks) |
| Earth, East Pacific Rise (fast) | 103 m | 117 m | 1.1 | 0.31 / 0.46 |
| Earth, equatorial Atlantic | 167 m | 186 m | 1.1 | 3.9 / 2.1 (strike picked along the transforms; see below) |
| Planet, as generated | 48 m | 235 m | **4.9** | 0.12 |
| Planet + Earth MAR residual | 181 m | 256 m | 1.4 | 0.87 |
| Planet + Earth EPR residual | 105 m | 170 m | 1.6 | 0.40 |
| Planet + S1 mock | 101 m | 138 m | 1.4 | 0.43 |

| Panel (10,000 km) | rms 24–160 km | rms 160–1,000 km | long/short |
| --- | --- | --- | --- |
| Earth, Atlantic | 215 m | 255 m | 1.2 |
| Earth, Pacific | 197 m | 190 m | 1.0 |
| Planet, as generated | 85 m | 326 m | **3.8** |
| Planet + Earth MAR residual | 200 m | 339 m | 1.7 |
| Planet + S1 mock | 129 m | 272 m | 2.1 |

- A is band power with wave vectors across the axis over power with wave vectors along it.
  A below 1 means lines that run along the flow (fracture zones and their traces). Earth's
  flanks give 0.3–0.46: at 12 km, **Earth's readable grain runs mostly along the flow**,
  not along the isochrons. True abyssal hills are below the mesh. In the equatorial
  Atlantic the axis-node fit took the long transforms as the strike, which turns A over.
  That window is also flow-dominated.
- The generated floor's A of 0.12 comes from a few deep straight troughs, not from a
  fabric. A alone does not tell the two apart; the band rms and the long/short ratio do.
- With the owner coordinate the transplant turns into bricks: graph-distance owners jump
  in blocks, and A rises to 1.6–2.1. In the polar window, isochrons drawn by graph
  distance from ridge ends become concentric rings.
- Directions are the main worry. Measured against the age gradient (C, from −1 to 1),
  Earth gives about 0 (−0.10 to +0.22), and so do the planet variants. That measure does
  not separate them, so drop it.

Measures to keep for the scorecard:
1. **long/short**: rms in 160–1,000 km over rms in 24–160 km of the depth-by-age residual
   on far sea. Earth gives 0.9–1.2 and the generated planet 3.6–4.9. It is cheap and
   needs no ridge frame.
2. **A on ridge flanks**, the directional band power in the ridge frame. Earth gives
   0.3–0.46. It only counts together with an rms floor, about 100 m in 24–160 km, so that
   a few troughs cannot pass it.

## What S1 needs from the code (w17 copy)

- **Rotation poles:** `Tectonics.rotation` (one angular velocity per plate, rad/yr) in
  `pipeline/planet_tectonics.py`, with `plate`, `across_plate`, `boundary_m`, `across_m`,
  `convergence`.
- **Sea-floor age, ridges, segments:** `plate_sea_floor_age_myr` in
  `pipeline/planet_sea_floor.py` (line 437).
  - Axis nodes: water boundary nodes that open faster than 5 mm/yr and lie more than
    80 km from the coast.
  - Age: graph distance from the nearest axis node (`multi_source_nearest`), less a
    transform offset, divided by **one global half rate** (24.3 mm/yr on this build).
  - Segments: the owner's colatitude about the pair's pole, about 300 km long, with
    offsets of ±120 km.
  - It returns only `(age, fracture)`. The owner, pole, signed distance and segment are
    computed and thrown away; S1 should return them, for example as a small dataclass.
- **Spreading rate per node:** missing. The local full rate is |ω_rel × r| at the owner:
  27 / 75 / 129 mm/yr (p10 / p50 / p90) at this build's axes. It is one line from the
  kept parts.
- **Flow-line and isochron directions:** missing, and the two definitions disagree.
  - The code's fracture zones and isochrons follow the graph distance, so they run
    perpendicular to the ridge.
  - True flow lines, small circles about the pair's pole, run at 23° / 44° / 68° to that
    in the main window.
  - S1 must pick one. Either run the fracture zones along the small circles (Earth's
    way; isochrons then meet them obliquely), or take the flow direction as the age
    gradient and accept orthogonal spreading.
  - The along coordinate must be smooth. The owner's position is blocky, as the owner
    sheet shows. The node's own colatitude about the pole worked here.
  - Graph-distance age draws round isochrons around ridge ends and triple junctions (the
    polar sheet).
- **What to replace:**
  - In `authored_ocean_floor`, the hills `fbm3(seed + 909, 5, 6.0)` with amplitude
    120 + 280·exp(−age/30). Their wavelengths run from about 6,300 km down to about
    390 km.
  - In `planet_sea_features`, `spread_field` (fbm3 at frequency 12, 3 octaves: about
    3,100–790 km), with σ rising from 350 to 700 m with age.
  - Together they have a std of 369 m at sea. They are the cloud mottling, and both lie
    above 300 km.
  - The spread was fitted to pass the depth-by-age gates (S4–S11), so taking it out
    changes the p10 and p90 of each age band. S1 must carry that spread in the fabric or
    keep a weaker, longer-wave spread.

**Cost estimate for S1: 5–7 working days.**

| Step | Days |
| --- | --- |
| Return the ridge frame (owner, pole, signed across, smooth along, local rate) | 0.5–1 |
| Decide and implement the flow-line / fracture-zone geometry; stepped fracture zones on the young side | 1.5 |
| Fabric term: flow-dominant band noise in ridge coordinates, amplitude by rate; drop the isotropic hills; cut the spread to long waves | 1–1.5 |
| Refit the depth gates on the 800k and 3.2M builds | 1–2 |
| Tests, the two scorecard measures, ADR | 1 |

The fabric term can use the existing `value_noise3` on (across/λx, along/λy, pair), so
nothing new is needed. Sediment ponding (part of S1 in the consultation) is not in this
estimate.

## Limits

- One planet window and seed, plus one stress window. The sea fabric was not tested on
  seed 1337.
- The transplant's Earth grids are straight-ridge approximations of curved Earth ridges.
  Outside them they are mirrored: 56 % of the main window's nodes fall outside in the
  flow-line coordinate, because colatitudes of the two plate pairs differ.
- The verdicts by eye are the experiment's; the owner judges the two main sheets.

## Rebuild

From `artifacts/research-notes/sea-fabric-2026-12-03/`, in Git Bash:

~~~sh
source ../designs-2026-11-24/seafloor/w17_env.sh
G="$PY L:/GitHub/map-maker/tools/heavy.py --timeout 10 --memory 6 --"
B=L:/GitHub/map-maker/artifacts/aethelara/planet-3200k-v56-rift
$G $PY -u planet_parts.py $B parts-v56-3200k.npz > planet_parts.log 2>&1      # 1 min, 3.5 GiB peak
$G $PY -u s0_sheets.py parts-v56-3200k.npz $B . > s0_sheets.log 2>&1           # 0.7 min, 1.7 GiB
ALONG=owner S0_TAG=-owner $G $PY -u s0_sheets.py parts-v56-3200k.npz $B . > s0_sheets-owner.log 2>&1
S0_TAG=-polar S0_CENTRE=-179.8,84.5 $G $PY -u s0_sheets.py parts-v56-3200k.npz $B . > s0_sheets-polar.log 2>&1
$G $PY -u s0_spectra.py parts-v56-3200k.npz 61.0,-18.3 -179.8,84.5 > s0_spectra.log 2>&1   # 0.1 min, 0.9 GiB
# with the v57 3.2M build once it exists (same mesh and coast required):
S0_TAG=-v57 $G $PY -u s0_sheets.py parts-v56-3200k.npz $B . L:/GitHub/map-maker/artifacts/w17/builds/v57-3200k-s20261006
~~~

`parts-v56-3200k.npz` (260 MB) is kept for the sheets; delete it when done.
