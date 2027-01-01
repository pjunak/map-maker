# ADR-0126: Lakes below the planet mesh on regional maps

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Extends [ADR-0092](0092-regional-lakes-fill-the-regional-relief.md) (regional
  maps draw the planet's lakes on their relief) and the hollows of the
  [ADR-0086 revision](0086-regional-planet-detail-from-blended-tiles.md) (only
  relief drawn on top of the tiles holds ponds), at every nested level
  ([ADR-0088](0088-nested-regional-detail-levels.md)).
- Evidence: [lakes below the planet mesh](../research/regional-maps/2026-11-10-lakes-below-the-planet-mesh.md).

## Context

The planet makes lakes of at least two mesh nodes, a few hundred square
kilometres on a 3.2 million-node world. Its tiles drain fully, so regional maps
drew only those lakes and ponds in craters, chasms, calderas and behind volcanic
dams. Earth's land holds 8.8 natural lakes of 0.1-1 km² per 1,000 km² below 75°
latitude (HydroLAKES), most of them in cool, flat, wet lowlands: 60-90 per
1,000 km² where the warmest quarter is below 11 °C, 2-3 above 23 °C; twenty
times fewer in mountains than on plains; almost none in deserts. A province map
of Aethelara's coldest lowlands showed none.

## Decision

1. **Density from Earth.** At load, each planet node gets the number of lakes of
   0.1-1 km² per km² that Earth's fit gives: a curve of warmest-quarter
   temperature (46 per 1,000 km² at 8 °C, 16 at 14 °C, 5 at 20 °C, 1.2 at 26 °C,
   at 50 m relief and P/PET 1), times relief (the elevation's spread over about
   30 km) to the power −0.66 and P/PET (up to 1.5) to the power 1.06, fitted by
   Poisson regression on HydroLAKES and WorldClim half-degree cells. Ice sheets
   hold none. The planet's own lake districts, where its glacial scour makes
   lakes, scale it by up to 55 times between patches, as Earth's cells scatter
   about the fit, without changing the planet's number of lakes.
2. **Sizes.** Decades of 0.01, 0.1, 1 and 10 km² hold 7.5, 1, 0.133 and 0.011
   times the density; within a decade areas follow N(>A) ∝ 1/A. Mean depth is
   3 m at 0.1 km², growing as area^0.15.
3. **Sites fixed to the world.** Each decade has cubed-sphere cells four of its
   largest lakes in area; a cell holds a lake with the probability its density
   gives, at a node hashed into it. Every window finds the same sites, and a
   level draws the decades whose smallest lake is at least a fifth of its spacing
   across: regions from 1 km², provinces from 0.1 km², local maps from 0.01 km².
4. **Basins dug into the window's relief.** Each site is a paraboloid twice the
   lake's mean depth, elongated up to 3.5 times along a grain shared by a
   district, its shores bent and warped by noise. It is carved down to the lowest
   ground of its footprint, by at most three basin depths, fading over the outer
   part, so on gentle ground the lake fills its footprint and on steeper ground a
   smaller lake its low part. Windows dig the basins on top of the tiles, as they
   draw craters.
5. **Water balance.** Hollows holding a dug basin fill to within 0.5 m of their
   spill level instead of 10 m, and sediment never fills them: glacial and
   thermokarst lakes outlast the Holocene. Every hollow now gathers its
   catchment's Budyko runoff from the climate over it, not an assumed 0.3 m a
   year, so in dry climates closed basins become playas.
6. **Identity.** Window outputs change: `planet-blended-tiles-v26`.

## Alternatives considered

- **Basins of fixed depth:** on Aethelara's lowland relief a lake filled 15 % of
  its intended area at the region level (median), and lakes of 10-100 km²
  none.
- **Districts normalised over land area:** they happened to lie off Aethelara's
  cold lowlands and dropped its small lakes from 4.5 to 2.8 per 1,000 km².
- **Lakes in the tiles:** tiles drain fully by construction (ADR-0086
  revision), and sizes below a level's spacing need the window's resolution.
- **A uniform lake density:** Earth's half-degree cells scatter about the fit
  with a log spread of 1.8; the typical cell holds a quarter of the mean.

## Consequences

| `planet-3200k-v33`, province windows (40 km) | Density, per 1,000 km² | Lakes drawn / expected | Land under small lakes |
|---|---:|---:|---:|
| Lake district, 80.7° E 61.4° N | 200 | 180 / 290 | 9.5 % |
| Southern district, 64.8° E 62.1° S | 78 | 142 / 193 | 4.7 % |
| Temperate lowland, 27.1° E 41.8° S | 2.1 | 18 / 12 | 0.43 % |
| Dry interior, 135.1° E 10.9° S | 1.9 | 2 / 11 | 0.01 % (playas 0.11 %) |
| Steepest range, 130.0° W 1.9° S | 0.01 | 0 / 0 | 0 |

- Aethelara holds 3.95 lakes of 0.1-1 km² per 1,000 km² of land, 45 % of
  Earth's 8.8, with 4 % of its land above 20.
- Lakes up to 10 km² fill 60-80 % of their footprint (median), larger ones
  43-61 %; merging and coasts keep counts at 60-75 % of the expected in dense
  districts.
- Nested and overlapping maps draw the same lakes (98 % of shared lake cells).
- Windows take no measurable extra time.
- In dry climates closed hollows, dug basins as well as craters and calderas,
  overflow less often and hold playas: in the dry interior 2 of 9 small lakes
  stay open where all 9 had.
- Builds without a climate draw no small lakes. Oxbow lakes are not drawn.
- Some larger lakes on sloping ground show a light rim where their carved bank
  stays dry.
