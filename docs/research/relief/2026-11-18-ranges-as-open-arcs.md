# Ranges as open arcs — 2026-11-18

Catalog entry: D23 in the [decision catalog](../../decisions/relief.md).
Decision: [ADR-0154](../../adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md).

## Question

A review of the seed-1337 planet found mountain ranges that snake, coil and close into
rings. The living plan's next item was a second flaw in the same code: basins end at
straight lines where the nearest plate boundary changes
([flood-basalt provinces](2026-11-18-flood-basalt-provinces.md#what-remains)). How far
do Earth's ranges keep their direction, and where did the planet's shapes come from?

## Earth

ETOPO 2022 on the planet's 3.6M-node mesh at Earth's radius, as kept by the
[hypsometry](2026-11-12-hypsometry.md) item; no new download. Land under the ice
sheets is left out on both worlds.

**Rough ground** is land with at least a given relief within about 50 km (R50). Its
**strike** is the direction across the dominant slope of heights smoothed over 25 km
(structure tensor of the gradient, smoothed over 60 km), where one direction dominates
(coherence above 0.3). From each rough cell, a step along strike either lands on rough
ground again or leaves it; where it lands, the strike has turned by some angle.

**Share of steps that stay on rough ground / mean cos(2 × turn)** (1 same strike, 0
unrelated):

| Relief within 50 km, step | Earth | Seed 1337, v50 | Seed 1337, v51 | Seed 20261006, v50 | Seed 20261006, v51 |
|---|---|---|---|---|---|
| ≥ 500 m, 100 km | 74 % / 0.64 | 65 % / 0.51 | 68 % / 0.58 | 64 % / 0.53 | 66 % / 0.56 |
| ≥ 500 m, 200 km | 64 % / 0.48 | 51 % / 0.29 | 55 % / 0.41 | 49 % / 0.34 | 52 % / 0.39 |
| ≥ 500 m, 400 km | 51 % / 0.36 | 39 % / 0.19 | 43 % / 0.32 | 36 % / 0.24 | 38 % / 0.30 |
| ≥ 500 m, 800 km | 38 % / 0.25 | 28 % / 0.11 | 30 % / 0.22 | 26 % / 0.17 | 27 % / 0.19 |
| ≥ 1,000 m, 200 km | 56 % / 0.57 | 44 % / 0.40 | 51 % / 0.54 | 41 % / 0.49 | 47 % / 0.57 |
| ≥ 1,000 m, 400 km | 42 % / 0.47 | 30 % / 0.30 | 35 % / 0.47 | 27 % / 0.42 | 32 % / 0.50 |
| ≥ 1,000 m, 800 km | 29 % / 0.33 | 19 % / 0.19 | 21 % / 0.37 | 16 % / 0.32 | 18 % / 0.37 |
| ≥ 1,500 m, 200 km | 52 % / 0.65 | 40 % / 0.45 | 49 % / 0.58 | 38 % / 0.60 | 46 % / 0.69 |
| ≥ 1,500 m, 400 km | 36 % / 0.56 | 25 % / 0.36 | 30 % / 0.53 | 22 % / 0.54 | 29 % / 0.61 |
| ≥ 1,500 m, 800 km | 22 % / 0.44 | 13 % / 0.30 | 16 % / 0.47 | 11 % / 0.43 | 14 % / 0.49 |

Rough ground is 36.9 / 18.4 / 8.7 % of Earth's land at the three reliefs, and 40.4 /
20.4 / 10.9 % and 40.3 / 18.6 / 9.3 % of the two v51 builds'.

**Lowland shut in by ground with 500 m of relief**, per million km² of land:

| Size | Earth | Seed 1337, v50 | Seed 1337, v51 | Seed 20261006, v50 | Seed 20261006, v51 |
|---|---:|---:|---:|---:|---:|
| 2,000–20,000 km² | 0.56 | 0.35 | 0.35 | 0.25 | 0.30 |
| 20,000–200,000 km² | 0.11 | 0.16 | 0.11 | 0.12 | 0.13 |
| 200,000–2,000,000 km² | 0.02 | 0.01 | 0.02 | 0.05 | 0.02 |

- **Earth's ranges run on.** A step of 400 km along strike from ground with 500 m of
  relief stays on such ground half the time, and the strike there is still related
  (0.36). On ground with 1,500 m of relief it is 0.56.
- **The planet's rough ground lost its strike sooner.** At 400 km seed 1337 kept 0.19
  and seed 20261006 0.24, and a step stayed on rough ground 36–39 % of the time.
- **Shut-in lowland was not the difference.** Lowland of 20,000–200,000 km² enclosed by
  ground with 500 m of relief occurs 0.11 times per million km² on Earth (the Ordos,
  Sichuan and Junggar basins among them; the Tarim is larger) and 0.12–0.16 times on
  the two v50 builds. The
  rings the review saw were a matter of shape: narrow ridges of even height.

## Where the planet's shapes came from

The belt layout is measured before erosion, on an 800,000-node mesh: where a kind of
belt has more than a quarter of its full strength, the same strike measure on the
strength field itself, and the lowlands of 2,000 km² and more that the belt shuts in.

| Belts, 800,000 nodes | Seed 1337, v50 | Seed 1337, v51 | Seed 20261006, v50 | Seed 20261006, v51 |
|---|---:|---:|---:|---:|
| Active: strike kept at 200 / 400 km | 0.31 / 0.35 | 0.46 / 0.49 | 0.50 / 0.52 | 0.55 / 0.54 |
| Old: strike kept at 200 / 400 km | 0.61 / 0.34 | 0.55 / 0.55 | 0.54 / 0.22 | 0.68 / 0.74 |
| Minor: strike kept at 200 / 400 km | 0.41 / 0.25 | 0.67 / 0.52 | 0.45 / 0.46 | 0.52 / 0.66 |
| Old: steps of 400 km that stay on the belt | 13 % | 22 % | 4 % | 16 % |
| Minor: steps of 400 km that stay on the belt | 16 % | 25 % | 14 % | 8 % |
| Lowlands shut in by minor belts | 4 | 0 | 1 | 0 |
| Mean strength on land: active / old / minor (%) | 1.27 / 0.29 / 1.44 | 1.30 / 1.16 / 1.17 | 1.13 / 0.46 / 0.47 | 1.08 / 0.54 / 0.32 |
| Sharp basin edges (above 25 m per km) | 2,092 | 679 | 1,782 | 546 |
| … of them on a plate seam | 12 % | 0 % | 9 % | 0 % |

- **Old and minor belts stood on zero lines of noise.** A contour of noise closes on
  itself or wanders: minor belts kept 0.25 of their strike over 400 km on seed 1337
  and shut in four lowlands. Fold trains lie parallel to the belt axis, so inside a
  closed contour they coiled.
- **Plate values jumped at seams.** A node takes the closing rate and the foreland
  side from its nearest plate boundary. Inside a plate, on the line where the nearest
  boundary changes, both jump: 9–12 % of the edges where foreland and intermontane
  basin depth changes by more than 25 m per km lay on such a seam, and belts, plateaus
  and basins ended there along straight lines.
- **The closing rate was noisy.** It is taken across mesh edges that cross a boundary
  at any angle, so shear leaks into it; active belts changed strength every few cells
  and kept 0.35 of their strike over 400 km on seed 1337.

## Change

1. **Sutures of older plates.** Old orogens follow the boundaries of 30 older plates
   and minor belts those of 300 terranes, drawn like the planet's 18 present plates,
   where they closed fast enough. A boundary runs as arcs between junctions, and a
   plate closes on its neighbours along part of its edge only.
2. **Continuous seams.** The closing rate is blended over 100 km. What lies on one side
   of a boundary (side ranges, plateau, basins, bends, trenches) fades out within
   120–240 km of a seam; the main range runs through.
3. **Boundaries bend at the scale of their plates.** With one warp for all sizes,
   terranes met along ruled lines with right-angled corners.
4. **The amount is kept.** Over eight seeds on one mesh, old and minor belts add
   14.1 m/Myr of uplift as a land mean (13.6 before): the planet's heights were fitted
   to Earth's with that amount.

Belts ringing a whole plate are rare: with these gates 13 of 2,400 terranes and none of
240 older plates over eight seeds.

## Result

Both Aethelara seeds were rebuilt at 3.2M nodes (`planet-3200k-v51`, `-v51-s1337`).

- **Ranges hold their strike.** Over 400 km, ground with 500 m of relief keeps 0.32 and
  0.30 of its strike (0.19 and 0.24 under v50; Earth 0.36), and ground with 1,000 m
  keeps 0.47 and 0.50 (0.30 and 0.42; Earth 0.47). A step of 400 km stays on rough
  ground 43 % and 38 % of the time (39 % and 36 %; Earth 51 %).
- **No more lowland is shut in than on Earth:** 0.11 and 0.13 lowlands of
  20,000–200,000 km² per million km² of land (Earth 0.11).
- **The review's box** (126–161°E, 11°S–15°N on seed 1337) had a ring, a coil of folds
  and snaking ridges; it now has arcs that meet at a knot, parallel fold ridges and one
  basin between ranges.
- **Basins no longer end at seams.** In the saved builds 1.5 % of the land edges on a
  seam carry a step of more than 300 m in basin depth, from 7.7 % and 7.1 %; what is
  left are platform basins that cross a seam.
- **Heights and slopes keep their fit to Earth.**

| 3.2M builds | Seed 1337, v50 | Seed 1337, v51 | Seed 20261006, v50 | Seed 20261006, v51 | Earth |
|---|---:|---:|---:|---:|---:|
| Ice-free land, median height (m) | 335 | 336 | 407 | 395 | about 380 |
| Above 1 km / 2 km (%) | 11.4 / 2.1 | 11.8 / 2.5 | 17.5 / 1.8 | 17.4 / 1.8 | 20 / 5.7 |
| Slope p50 / p90 on 12 km cells | 0.0035 / 0.0242 | 0.0035 / 0.0245 | 0.0037 / 0.0235 | 0.0036 / 0.0229 | 0.0028 / 0.0229 |
| Nearly flat land (%) | 24.5 | 24.1 | 23.9 | 24.1 | 26.0 |
| Relief within 50 km of 500 m or more (%) | 40.7 | 40.2 | 42.2 | 40.2 | 36.8 |
| Lakes, share of land (%) | 0.78 | 0.69 | 0.65 | 0.75 | 0.81 |

**Side effects of the blended closing rate.** The rate at a boundary node was noisy
enough to change sign from node to node, so stretches of every boundary counted as
opening.

- **Mid-ocean ridges** now lie only where plates part. The sea floor's mean age rises
  from 52.5 to 63.9 Myr on seed 1337 and from 48.5 to 55.7 Myr on seed 20261006; Earth's
  is 64.2 Myr (Seton et al. 2020, doi:10.1029/2020GC009214). Older floor is deeper:
  the mean depth is 3,921 and 3,860 m (3,813 and 3,772 m; Earth 3,698 m), depths of
  200–3,000 m cover 13.4 and 13.2 % of the sea (14.2 and 14.4 %; Earth 17.4 %) and
  30.1 and 24.3 % of it lies at 5–6 km (24.2 and 20.5 %; Earth 20.2 %).
- **Rift volcanoes** number 192 and 132 (267 and 199), and emergent sea volcanoes 222
  and 211 (259 and 253): none stand along boundaries that close or slide.

A build takes about half a minute longer at 3.2M nodes (three plate sets instead of one).

## What remains

- **Earth's rough ground runs on further.** A step of 400 km from ground with 500 m of
  relief stays on such ground 51 % of the time on Earth and 38–43 % on Aethelara:
  active belts still break into massifs and gaps every few hundred kilometres.
- **Minor belts are narrow and even.** A terrane suture carries one ridge of even
  height or a fold train; some read as thin straight walls 1,000 km long.
- **The old sea floor is too deep,** more so now that ridges lie only where plates
  part: the plate-age depth is bare rock without sediment, plateaus or seamount
  provinces ([continental slope and rise](../sea-and-coast/2026-11-18-continental-slope-and-rise.md#what-remains)).
- **The closing rate is still taken across mesh edges.** Blending hides the noise; a
  rate across the boundary's own normal would not need it.
- Next in the review's order: rain inland and at high latitudes against Earth's, great
  rivers, dry-land drawing.

## Reproduction

Scripts are in the git-ignored `artifacts/research-notes/range-shapes/`:
`relief_shapes.py earth | BUILD` (rough ground, shut-in lowland, strike),
`earth_shut.py` (Earth's shut-in lowlands by place),
`forcing_shapes.py SEED NODES src` (the belt layout without eroding, with pictures),
`amounts.py NODES src` (uplift by belt kind over eight seeds), `rings.py NODES COUNT
GATE` (plates ringed by belts), `seam_steps.py SEED BUILD` (basin edges on seams) and
`scorecards.sh OUT BUILD...` (the Earth scorecards of earlier items).
