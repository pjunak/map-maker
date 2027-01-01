# Regional units, rivers and local detail — 2026-11-10

Third batch of the [vegetation and civilization programme](2026-11-10-vegetation-and-civilization-survey.md),
after [civilization on the planet mesh](2026-11-10-civilization-on-the-planet-mesh.md).
Catalog entries: D34 and D35 in the [decision catalog](../../decisions/living-world.md).

## Question

1. Do villages and their roads come out the same in overlapping and nested
   windows, and do they carry the planet's population (E9)? This decides whether
   regional civilization is feasible as designed.
2. How far do drawn rivers agree across pixel sizes, windows and levels (E3)?
   Bridges and riverside sites inherit that.
3. What do land use around villages and a town's footprint look like at the
   local level (E10, E11)?

## Method

Aethelara `planet-3200k-v32`, `planet-blended-tiles-v23`, source as committed at
3e5f0c8 (run from a frozen copy, because other work was editing `src/`). The
site is a town of 4,346 people on a river of 2,662 m³/s at 58.384° E 24.983° N,
from the eight-epoch run of the second batch. Windows: province (level 2) of
60 km radius at 117 m and 234 m pixels and one shifted 25 km east; local
(level 3) of 12 km radius at 23 m and 47 m pixels and one shifted 4 km east.
Local windows draw rivers from 200 km² of catchment, not the default 2,000.

- **Villages** are the leaves of a quadtree of world-fixed cells (the nested
  cubed-sphere cells of the first batch, 9.2 km at level 10 to 1.15 km at
  level 13). A cell splits while the people in it, the planet's density at its
  centre times its area, exceed 350. A leaf with at least 30 people holds one
  village at the cell's own hashed point.
- **Snapping** moves a village to the best of 17 world-fixed spots in its cell:
  dry, gentle ground about 300 m from a river, scored on the window's relief.
- **Roads** are the Gabriel graph of the villages: two are joined when no third
  lies in the circle between them. Links are straight.
- **Bridges** are where a road first meets river ink.
- **Parcels** are 144 m cells, farmed by the nearest village from the nearest
  outwards: 0.45 ha of crops and then 1.0 ha of pasture per person.
- **The town** fills 9 m cells from its centre outwards, at 150 people per
  hectare.

## Units from hashes and planet density repeat exactly

| Compared | Villages in the shared area | Differing | Position difference | Road links | Differing |
|---|---:|---:|---:|---:|---:|
| Province windows 25 km apart | 238 | 0 | 0 m | 462 | 0 |
| Local windows 4 km apart | 37 | 0 | 0 m | 41 | 0 |
| Province and local (nested) | 43 | 0 | 0 m | 56 | 0 |

People per village agree to the person. Nothing in these units reads a window:
the cells, their points and the planet's density belong to the world.

**They carry the planet's people.** The province disc holds 265 villages with
40,470 people against 42,898 from the planet's density (0.94); the local disc
43 villages with 6,772 against 7,007 (0.97). The rest are leaves under 30
people. The median village has 118 people and its nearest neighbour is 2.1 km
away; the province's 548 links total 2,075 km, 2.1 per village.

## Anything read from a window's relief does not repeat

| Snapped villages | Same spot | Difference, 90th percentile | Largest |
|---|---:|---:|---:|
| Province windows 25 km apart | 74 % | 1,206 m | 4,445 m |
| Local windows 4 km apart | 73 % | 1,774 m | 2,791 m |
| Province and local | 23 % | 2,080 m | 3,323 m |

A quarter of villages land elsewhere in an overlapping window of the same level
and pixel size: each window sees the distance to rivers only as far as it
reaches, and spots near its rim are not in it. Between levels the relief and
the rivers themselves differ. Terrain-aware placement therefore has to read the
relief and the rivers as functions of the world at one fixed level, at the
unit's own points, and be decided once.

## Rivers: stable at the province level, not below it

| Compared (river ink within 1.5 coarse pixels) | First near second | Second near first |
|---|---:|---:|
| Province, 234 m and 117 m pixels | 99.4 % | 97.5 % |
| Province windows 25 km apart | 100.0 % | 99.2 % |
| Local, 47 m and 23 m pixels | 88.5 % | 97.3 % |
| Local windows 4 km apart | 87.5 % | 45.0 % |
| Province and local, within 176 m | 41.9 % | 78.4 % |

- **Province rivers repeat** across pixel sizes and windows.
- **Small local rivers depend on the window.** The shifted local window drew
  twice the ink in the shared area: a catchment of 200 km² is reached in one
  window and not in the other. The default 2,000 km² was not compared.
- **The local map meanders off the province's line.** More than half of the
  province's ink lies over 176 m from any local ink.
- **Bridges follow.** The same roads met river ink 149 times at 117 m pixels
  and 142 times at 234 m, 73 % of them within 350 m of each other; locally 12
  and 12, with 58 % within 70 m.

## Land use and a town, drawn

- **Local map** (`local-fields-villages.png`): 43 villages, each ringed by
  crops and then pasture, 8.9 % and 19.9 % of the land; 16 bridges; trunk roads
  from the planet.
- **Town** (`town-footprint-3km.png`): 4,346 people on 29.0 ha with a wall,
  market, cathedral, a castle on the highest ground at the wall, streets
  towards the nearest villages, fields, and 4,227 single trees.

What is crude in them:

- Roads are straight and cross the river where the line happens to; trunk roads
  are the planet's 12 km segments and pass villages by.
- Parcels are square cells, and pasture is a ring by distance alone.
- The wall follows every noisy cell; it needs one smooth outline.
- The river is the local map's 23 m ink enlarged.
- The site is dry, so its tree cover is sparse; forest clearing is not shown.

## What this settles

- Regional civilization is feasible as designed for units built from world-fixed
  cells, hashes and planet fields: villages, their people, their road graph,
  parcels and footprints.
- A density-adaptive quadtree keeps the planet's population without storing or
  balancing anything.
- Terrain-aware choices need relief and rivers sampled as world functions, at a
  level fixed per kind of unit: villages at the province level, parcels and
  footprints at the local level.
- Bridges and riverside sites need rivers as world-fixed objects with their own
  identity; drawn ink is not enough.

## What remains

- Sampling tile relief at a unit's own points, and rivers that keep one line and
  one identity through levels.
- Road geometry: least-cost routes inside a fixed strip around each link, and
  trunk roads refined from the planet's.
- Parcels with a direction per village, strips and enclosures; clearance of
  forest around settlements feeding the cover; a smooth wall.
- Towns from the planet joined to the villages around them.

## Limits

- One site, in dry country with few trees and gentle relief.
- Snapping was scored on window rasters on purpose, to measure what that costs;
  a world-function version was not built.
- Road, parcel and town pictures show the mechanism, not a finished style.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `e9_windows.py`, `e9_regional.py`, and under `out/e9/` the results
(`results.json`, `landuse.json`) and pictures (`province-villages-roads.png`,
`local-fields-villages.png`, `town-footprint-3km.png`).
