# ADR-0154: Old and minor belts follow the sutures of older plates

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines the procedural forcing of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md); relief algorithm
  `sphere-mesh-stream-power-v51`.
- Evidence: [ranges as open arcs](../research/relief/2026-11-18-ranges-as-open-arcs.md).
- Refined by [ADR-0155](0155-old-orogens-are-worn-low-and-broad.md), which replaces
  decision 5: old orogens are low and broad, and the uplift is no longer kept.

## Context

A review of the seed-1337 planet found ranges that snake, coil and close into rings.
Old orogens and minor belts stood on the zero lines of warped noise. A contour of
noise closes on itself, and fold trains laid parallel to one coiled inside it. Laid
out on an 800,000-node mesh, seed 1337's minor belts kept their strike over 400 km
with a mean cos(2 × turn) of 0.25 and shut in four lowlands.

The planet's own plates had a second defect. Each node takes the closing rate and
the foreland side of its nearest plate boundary, so both jump along the line inside
a plate where the nearest boundary changes. Foreland basins, plateaus and side ranges
ended at those straight seams: a tenth of the sharp edges of foreland and intermontane
basins lay on one.

On Earth (ETOPO 2022 on 12 km cells) ground with at least 500 m of relief within 50 km
keeps its strike over 400 km with a mean cos(2 × turn) of 0.36; Aethelara's kept 0.19
on seed 1337 and 0.24 on seed 20261006.

## Decision

1. **Seams are continuous.** `planet_tectonics` blends the closing rate by graph
   diffusion over 100 km (`SEAM_BLEND_M`) and gives every node a side weight: 0 on a
   seam, 1 beyond 120–240 km of it (`SEAM_FADE_M`, with a noise-varied margin).
   Everything that lies on one side of a boundary carries that weight: a belt's bends
   and sideways steps, its frontal, foothill and hinterland ranges, the plateau,
   foreland and intermontane basins, the polarity of rift shoulders, the rock bands
   along strike and ocean trenches. The main range, which is symmetric, runs through.
2. **Old orogens stand on the sutures of 30 older plates** (`OLD_PLATE_COUNT`), fading
   in where those closed at 2 to 4.5 cm/yr (`OLD_SUTURE_GATE`): the same composite
   belt as before, at 0.45 of an active belt's uplift.
3. **Minor belts and fold belts stand on the sutures of 300 terranes**
   (`TERRANE_COUNT`), fading in where those closed at −0.5 to 1 cm/yr
   (`TERRANE_GATE`), inside the regions the minor-belt gate already chose.
4. **One plate model serves all three.** `fossil_sutures(mesh, seed, count,
   generation)` draws plates and Euler poles as `plate_tectonics` does and returns the
   signed distance across the nearest suture, its closing rate and the side weight.
   The noise that bends plate boundaries scales with plate size, 5 cycles per radius ×
   √(count / 18), so small plates do not meet along ruled lines; the 18 present plates
   are where they were.
5. **The amount of uplift is kept.** Over eight seeds on one mesh, old and minor belts
   added 13.6 m/Myr as a land mean under v50 and add 14.1 m/Myr now (old 5.4 → 8.0,
   minor 8.2 → 6.1). The planet's heights were fitted to Earth's with that amount.
6. `smooth_over_land` and `land_smoother` move from `planet_forcing` to `planet_mesh`,
   where the plate model can use them. The relief algorithm becomes
   `sphere-mesh-stream-power-v51`.

## Alternatives considered

- **A limit on how tightly a noise contour may curve**, the plan's first idea for
  minor belts: it removes rings by cutting them into arcs of random direction, and a
  contour's curvature on the mesh needs second derivatives of four-octave noise.
  Sutures give open arcs by construction and belts with a shared cause.
- **Fading everything at a seam**, the main range too: continuous, and it leaves a gap
  200–300 km wide in every range at every plate junction.
- **Blending the two nearest boundaries' belts by distance:** what lies on one side of
  a boundary has no meaning on the far side of the junction, so the blend is not
  continuous across the third boundary.
- **A fixed boundary warp for all plate sizes:** terranes met along straight lines
  with right-angled corners.
- **A stricter terrane gate** (0.4–2 cm/yr, as for active belts): 4 of 2,400 terranes
  ringed by belts instead of 13, with a sixth less minor-belt uplift. Earth has such
  lowlands too (the Tarim, Sichuan), so the looser gate stays.

## Consequences

- On the 3.2M builds, ground with at least 500 m of relief within 50 km keeps 0.32
  (seed 1337) and 0.30 (seed 20261006) of its strike over 400 km, from 0.19 and 0.24
  (Earth 0.36); ground with 1,000 m keeps 0.47 and 0.50, from 0.30 and 0.42 (Earth
  0.47). Lowlands of 20,000–200,000 km² shut in by rough ground number 0.11 and 0.13
  per million km² of land (Earth 0.11).
- Laid out on 800,000 nodes, minor belts shut in no lowland on either seed (four and
  one before), and no sharp edge of a foreland or intermontane basin lies on a seam
  (12 % and 9 % before).
- Heights and slopes keep their fit: seed 1337's ice-free land has a median of 336 m
  (335 m) with 11.8 % above 1 km (11.4 %) and 24.1 % nearly flat (24.5 %); seed
  20261006's 395 m (407 m), 17.4 % (17.5 %) and 24.1 % (23.9 %).
- Over eight seeds, belts ring 13 of 2,400 terranes and none of 240 older plates.
- The blended closing rate also moves what else reads it. Mid-ocean ridges lie only
  where plates part, so the sea floor is older (mean 63.9 and 55.7 Myr, from 52.5 and
  48.5; Earth 64.2 Myr) and deeper (mean 3,921 and 3,860 m, from 3,813 and 3,772 m;
  Earth 3,698 m); depths of 200–3,000 m cover 13.4 and 13.2 % of the sea, from 14.2
  and 14.4 % under [ADR-0153](0153-continental-slopes-vary-and-rise-to-the-plates-floor.md).
  Rift volcanoes number 192 and 132, from 267 and 199.
- A build draws three sets of plates and takes about half a minute longer at 3.2M nodes.
- Earth's rough ground still runs on further (a step of 400 km stays on it 51 % of the
  time against 38–43 %), and minor belts are single ridges of even height.
