# Land cover and tree instances: first measurements — 2026-11-10

First batch of the [vegetation and civilization programme](2026-11-10-vegetation-and-civilization-survey.md).
Catalog entries: D24 and D34 in the [decision catalog](../../decisions/living-world.md).

## Question

1. Do the planet's saved fields carry enough to class land cover (E1)?
2. Does the forest cover that regional maps compute today stay put when the pixel
   size, the level or the window changes (E2)?
3. Can single trees be placed repeatably, without storing them, so that coarser
   zooms show a subset of them inside the same borders (E4)?

Rivers across pixel sizes (E3) were not measured: see [Limits](#limits).

## Method

Aethelara `planet-3200k-v32` (3.2 million nodes, 11.9 km spacing, 105.9 million
km² of land), `planet-climate-v7`, `planet-blended-tiles-v23`, code at ff84a9f.
All prototypes are scratch scripts; nothing in `src/` changed.

- **E1.** Continuous fields on the mesh, each a function of world position: tree
  cover and vegetated cover as `vegetation()` computes them (water over
  evapotranspiration with the 300 km and 35 km mosaics, warm-season treeline),
  peat on flat, cool, humid ground, floodplain where a node stands less than
  2–12 m above the stream it drains to (streams above 30 m³/s), and the river
  belt's share of a cell. Slopes are the steepest neighbour gradient scaled to
  level 1 (ADR-0105). Twenty-one classes are thresholds over these fields within
  thermal zones; wetlands are an overlay, not a class.
- **E2.** One 20 km disc on range A (129.966° W 1.862° S) composed at level 2
  with 78, 39 and 19.5 m pixels, at level 1 (78 m) and level 3 (39 m), and at
  level 2 shifted 8 km east. Forest cover is computed exactly as
  `window_parchment` does, then with the river, terrain-position or slope input
  removed. Maps are compared on the 78 m grid, the shifted one by bilinear
  sampling. "Border shift" is the distance from one map's forest edge (cover
  above 0.5) to the other's.
- **E4.** Level `k` splits each face of the cubed sphere (`planet_grid.py`) into
  2^k × 2^k cells: 71.9 m at level 17, 4.49 m at level 21 at a face centre. Each
  cell owns one point: the point of one of its four children, chosen by a hash of
  the cell, down to level 24, where it is jittered. A point's `mark` is a second
  hash. A tree stands where `mark < density × cell area`. Points with a
  higher-priority point within 3 m are dropped; priority is the coarsest level
  that holds the point, then a third hash. The stand-in density is world-anchored
  noise with 1.5 km patches.

## The saved fields class land cover; wetlands need finer relief

| Group | Share of land |
|---|---:|
| Closed forest (taiga, temperate and tropical forests) | 27.8 % |
| Open woodland, savanna and mediterranean scrub | 11.1 % |
| Grassland and steppe | 26.4 % |
| Desert and semi-desert | 24.8 % |
| Tundra, alpine and polar barren | 6.3 % |
| Ice | 3.6 % |

- **Seasons suffice.** The two half-year rainfall rates separate summer-dry
  mediterranean ground (0.8 %) and seasonal tropical forest (7.7 %) from
  rainforest (10.2 %). Half-year rates average to the annual 800 mm.
- **Köppen agrees where the definitions match.** Thirteen classes lie 88–100 %
  in the expected Köppen group. Steppe is 57 % in group C and tropical classes
  17–40 %: the cover fields draw the forest edge at more water than Köppen's
  arid boundary, and "tropical" here is an annual mean of 18 °C, not Köppen's
  coldest month.
- **Wetlands are too few at mesh scale.** Peat covers 0.6 % of land, floodplain
  1.1 % and tidal flats 0.01 %, about 1.8 % together. The Global Lakes and
  Wetlands Database covers about 6.9 % of land and PEATMAP puts peat alone at
  2.84 %. A 12 km node sees neither small flats nor a coastal fringe.
- **Mean tree cover is 0.30** and river-belt forest in drylands 0.005 of land.

Against the orientation figures of the [first climate report](../climate-and-water/2026-10-06-planet-climate-v0.md),
tropical forest (17.9 % against about 15 %) and savanna with dry grassland
(16.3 % against 15 %) are close; boreal and temperate forest are about half
(6.7 % against 11 %, 6.9 % against 12 %) and steppe double. Those figures are
unsourced, and the differences mix the climate model, the thresholds and where
Aethelara's land lies, so no threshold was tuned to them.

## Forest borders hold across pixel sizes and refine between levels

| Compared | Forest share | Mean difference | Overlap of forest | Border shift, median / 90 % |
|---|---|---:|---:|---:|
| Level 2: 78 m and 39 m pixels | 0.453 / 0.454 | 0.002 | 0.997 | 0 / 78 m |
| Level 2: 78 m and 19.5 m pixels | 0.453 / 0.454 | 0.002 | 0.996 | 0 / 78 m |
| Level 2: two windows 8 km apart | 0.557 / 0.553 | 0.009 | 0.984 | 39 / 87 m |
| Level 1 and level 2 | 0.445 / 0.453 | 0.145 | 0.713 | 699 / 1,648 m |
| Level 2 and level 3 | 0.454 / 0.443 | 0.085 | 0.818 | 282 / 859 m |

- **Pixel size does not move the border** at one level: at most one coarse pixel.
- **Another window moves it by a pixel or two.** Without terrain position the
  two windows overlap 0.992 and the median shift is zero, so the cause is the
  position means, which are taken over each window's disc.
- **Each level redraws the border on its own relief.** The share holds within
  0.01, as ADR-0120 intended, but the edge moves by 0.14 (level 1) and 0.28
  (level 2) of the parent's mesh spacing at the median, and by a third and nine
  tenths at the 90th percentile. Without terrain position the overlap rises
  to 0.789 and 0.854, so position is part of it; the rest is the treeline
  following finer valleys. The pictures show one outline gaining detail, not a
  different forest.
- **Slope and rivers played no part here.** Removing either changed nothing: the
  slope term starts at 0.1, and the windows hold no drawn river.

So "the same borders" holds exactly for zooming within a level and to within
about one parent mesh spacing between levels.

## Trees repeat exactly and thin to subsets

| Check | Result |
|---|---|
| Two 600 m windows 308 m apart | 2,064 trees in the shared area of each; none differ; positions equal to 0 m |
| Levels 17, 19 and 20 against level 21 | 140, 2,086 and 7,755 trees; all are among level 21's |
| Density kept / asked, 20–350 trees per ha | 1.000–1.009 at the site; 0.994–0.998 on a cube-face edge; 0.984–0.995 at a corner |
| Spacing (Clark–Evans: 1 random, about 2 lattice) | 1.26 without a gap; 1.40 at 2 m; 1.49 at 3 m; nearest pair exactly the gap |
| Speed | 58,561 trees of a 2 × 2 km window in 0.3 s |
| Two runs | Identical digest of identifiers and positions |

- **Windows over cube-face edges and corners** (two and three faces) behave as
  one face does.
- **The thinning hash must not order the crowding.** With one hash for both,
  survivors had low marks and 20 trees per ha came out 31 % too dense.
- **A fixed gap crowds out more where cells are smaller.** Cells shrink towards
  face edges (643 to 700 candidates per ha at the three places), so 59 % survive a 3 m gap at the
  site and fewer on an edge: density there was 6 % low until the kept share was
  read from a curve in gap² over cell area.
- **Coarse levels hold more than a quarter per level** (0.39, 0.11, 0.007 of the
  trees against 0.25, 0.06, 0.004), because points of coarse levels are never
  crowded out. Icon density still follows tree density.

## What this settles

- Land cover can be a derived layer of continuous fields with classes on top,
  as D24 asks, from fields the planet build already saves.
- Mid-zoom symbols and local trees can be one set of world-fixed points. The
  parchment theme's sequential symbols can use the same points.
- Instances belong to a level: a level's trees follow that level's cover, and
  the next level redraws the edge within about a mesh spacing.

## What remains

- Wetlands, river forest and tidal flats from regional relief, with the mesh
  field as the parent mean.
- Terrain position that does not depend on the window, for exact agreement
  between windows.
- Natural clumping, species mixes per class and crown sizes; trees thinned by
  roads, fields and buildings.
- A cover class theme, and whether the `biome` field is retired.

## Limits

- **Rivers were not measured.** Regional maps draw rivers from 2,000 km² of
  catchment, and range A's 20 km disc holds none. E3 moves to the lowland site
  the regional civilization batch needs.
- One site on steep ground; forest borders there are treelines.
- Earth's biome areas were not retrieved, so class shares are not validated.
- Wetland references: Lehner and Döll's database as cited by a later paper
  (6.9 %), and Xu et al. 2018 (PEATMAP, 4.23 million km², 2.84 %).

## Files

Scripts, results and pictures are kept locally in
`artifacts/research-notes/living-world/`, not tracked: `common.py`,
`e1_cover.py`, `e2_borders.py`, `instances.py`, `e4_instances.py`, and under
`out/` the class and field maps (`e1-*.png`), forest by level
(`e2/forest-by-level.png`) and trees at 0.5 m and 5 m pixels (`e4-*.png`).
