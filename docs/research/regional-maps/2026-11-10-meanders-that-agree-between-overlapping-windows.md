# Meanders that agree between overlapping windows — 2026-11-10

Decision: [ADR-0128](../../adr/0128-meanders-that-agree-between-overlapping-windows.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "meanders that agree between overlapping windows" item and
the [oxbow report](2026-11-10-oxbow-lakes-beside-meandering-rivers.md#what-remains).

## Question

Overlapping province maps 12 km apart drew 73 % of a big river's oxbow pixels,
and about 70 % of its bends, alike. Bends are fixed to the place at landmark
nodes (ADR-0112), so the difference had to come from the river itself. What
makes one river's meanders differ between windows, and how can every window
draw them alike?

## Method

- **Pairs.** Aethelara `planet-3200k-v33`, 1,024-pixel windows composed from
  cached tiles: a window and one shifted east, with each window's routed flow,
  river lines and oxbows captured. Cells are fixed to the sphere, so the two
  flows are compared cell by cell. Meander agreement is the share of window B's
  meandering river points inside both discs that lie within 1 (or 0.5) pixel
  of window A's river lines; pairs count only rivers both windows draw (B's
  lines whose cells mostly lie on A's), variants and sensitivity all of B's
  meandering points. For oxbows and river ink it is the share of B's ink pixels
  within a pixel of A's (as in the oxbow report).
- **Sensitivity.** Window A's river network redrawn with its drainage area
  scaled by 1.02-1.35, and window B's redrawn with A's area on the cells both
  hold.
- **Earth's bends.** ESA WorldCover 2021 water around eight meandering rivers
  (the oxbow report's windows). The main channel's centre line is the cheapest
  path through it, cost 1/depth² in its distance transform, from where it enters
  the window to where it leaves; its width is the median width along that line.
  The line is smoothed over 1.5 widths, inflections are sign changes of its
  curvature, half-bends shorter than two widths merge into their neighbours, and
  each half-bend's chord (inflection to inflection) is measured in channel
  widths. Drawn rivers are measured the same way.

## Why one river's bends differed

Basin plain province (56.9° E, 30.7° N, 40 km, level 2) and the same shifted
12 km east, before this change:

- B redrawn with A's drainage area draws A's meanders exactly (agreement
  1.000); as drawn, 0.903 within 1 pixel. The difference is all discharge.
- The big river's drainage area in B is 10 % above A's where it enters both
  maps, and 3.6 % above 140 km on. Most of it comes from each window's own
  coarser-level parent, a level-1 patch built about the window: at a patch node
  both share, the river drains 29,178 km² in A's and 32,228 km² in B's. Of the
  shared patch nodes on rivers over 2,000 km², 42 % agree within 2 %; 5-95 % of
  the ratios lie between 0.82 and 1.13.
- The planet counts each node's own area once (each node adds exactly its area
  to what reaches it), but a level parent weights its own nodes by the runoff
  weight its tiles erode with, 0.11-13 within 300 km of this site (5-95 %),
  while the planet's rivers enter it unweighted. Where a patch's rim cuts a
  river decides how much of its basin is weighted, so overlapping windows'
  parents disagree.
- With one parent shared by both windows, the windows' own routing circles still
  differ by 0.5-3 % on the river, and agreement is 0.931 (0.952 with
  unweighted parents).
- Meanders magnified small differences. A river 5 % wetter kept 92.6 % of its
  bends within a pixel, 10 % wetter 88.9 %, 35 % wetter 71.3 %. Landmarks lay
  at least two wavelengths apart; between two of them a river runs the whole
  number of bends nearest its own wavelength, and a few per cent more wavelength
  over four or more bends flips that number and moves every bend between them.

## Earth's bend lengths

| River | Channel width | Half-bends | Median chord, widths | Coefficient of variation | 10-90 %, × median | Sinuosity |
|---|---:|---:|---:|---:|---:|---:|
| Juruá | 282 m | 49 | 7.2 | 0.34 | 0.56-1.47 | 2.56 |
| Purus | 319 m | 67 | 4.3 | 0.59 | 0.59-2.64 | 2.14 |
| Madre de Dios | 298 m | 51 | 4.4 | 0.59 | 0.38-1.88 | 1.57 |
| Koyukuk | 270 m | 70 | 6.5 | 0.56 | 0.41-1.78 | 2.68 |
| Mississippi | 1,030 m | 14 | 5.7 | 0.47 | 0.48-1.73 | 1.29 |
| Irtysh | 465 m | 21 | 7.1 | 0.57 | 0.40-1.94 | 1.80 |
| Ural | 112 m | 79 | 9.0 | 0.61 | 0.31-1.97 | 2.00 |
| Brazos | 79 m | 83 | 7.3 | 0.39 | 0.58-1.59 | 1.72 |
| Drawn, landmarks two wavelengths apart | | | 5.5 | 0.11 | 0.87-1.17 | 1.28 |
| Drawn, adopted | | | 5.3 | 0.29 | 0.71-1.49 | 1.31 |

Drawn rivers: 30 synthetic rivers 2,000 pixels long at 40 and 12 pixels a
wavelength (both give the same figures). Earth's half-bends vary in length by
0.34-0.61 of their mean; the bends drawn between landmarks two wavelengths
apart, by 0.11. Earth's meandering reaches are also more sinuous than the
drawn ones (1.3-2.7 against 1.3), which this change does not address.

## Variants

On the basin plain pair with unweighted parents (B's meandering points against
A's meandering lines; 0.958 with landmarks two wavelengths apart); bend shapes
on 40 synthetic rivers per wavelength:

| Variant | Pair, within 1 px | Area ×1.1, within 1 px | Rivers whose loops touch | Half-bend CV | Bends per wavelength |
|---|---:|---:|---:|---:|---:|
| Landmarks 2 wavelengths apart, bend rate fitted per stretch | 0.958 | 0.822 | 0 / 40 | 0.11 | 1.00 |
| Landmarks 1 wavelength apart | 0.942 | 0.909 | | 0.15 | |
| Landmarks 0.5 wavelength apart | 0.983 | 0.961 | 2-7 / 40 | 0.27-0.28 | 1.08 |
| 0.5, bend rate eased through landmarks | 0.984 | 0.968 | 0 / 40 | 0.29-0.30 | 1.08 |
| 0.35, eased | 0.986 | 0.972 | 0 / 40 | 0.34-0.36 | 1.27 |
| 0.5, eased, whole bends nearest in ratio | | | 0 / 40 | 0.27-0.28 | 1.13 |
| **0.5, eased, wavelength stretched 1.07 (adopted)** | 0.992 | 0.960 | 0 / 40 | 0.29 | 1.00 |

- Close landmarks with a rate fitted per stretch changed the bend length
  abruptly at each landmark, and loops met in 2-7 of 40 rivers. A monotone cubic
  through the landmarks' phases (Fritsch and Carlson 1980) eases the rate from
  one stretch to the next.
- Landmarks under a wavelength apart add bends: the fit never runs fewer than
  half the bends a stretch's own wavelength gives. Stretching the river's own
  wavelength by 1.07 keeps one bend per wavelength on average (0.98-1.01 at 6,
  12 and 40 pixels a wavelength on straight and winding valleys).
- Whole bends nearest in ratio rather than in number added more bends.
- Landmarks 0.35 wavelengths apart agree no better and add more bends.
- The reach factor that makes some reaches wind more than others was drawn per
  eight bends counted from a landmark; with landmarks a wavelength apart that
  count rarely reaches eight. The reach factor now comes from the nodes' marks,
  rehashed and smoothed down the river over 1.5 wavelengths.

## Overlapping windows

| Pair, 1,024 pixels | Meanders within 1 px, before → after | Oxbow pixels | River ink |
|---|---:|---:|---:|
| Basin plain province, 12 km apart | 0.911 → 0.991 | 0.73 → 0.95 | 0.94 → 0.99 |
| Basin plain province, 25 km apart | 0.696 → 0.959 | 0.35 → 0.87 | 0.84 → 0.98 |
| Temperate lowland province (27.1° E, 41.8° S), 12 km apart | 0.999 → 0.995 | (4 px) → 0.99 | 1.00 → 1.00 |
| Basin plain local map (10 km), 3 km apart | 1.000 → 0.969 | 1.00 → 1.00 | 1.00 → 0.99 |
| Basin plain local map, 8 km apart | 0.15 → 0.20 | 0 → 0 | 0.56 → 0.63 |

- The big river's drainage differed by 29 % between the province maps 25 km
  apart, now by 8 %.
- On the local maps 3 km apart, one stretch within eight wavelengths of window
  A's rim, where the two windows' drainage differs by 2 %, moved its bends; the
  old landmarks happened to hold there. With one river in the overlap, a pair
  this close tells little either way.
- On the local maps 8 km apart, window B takes the 28,000 km² river in at its
  routing rim and drains it straight back out 50 pixels on, so B's interior
  draws only a 2,000 km² tributary along the course where A draws the river.
  Both versions do this; it is a seam in how windows take inherited rivers in,
  not in meanders.
- In the temperate lowland, where runoff weights are below 1, unweighted
  drainage is larger and more of the rivers meander (5,173 points against 1,391).
- Nested levels now give a big river the same drainage. Where the region map's
  river lies within 2.5 of its cells of the province's, the province's
  drainage was 1.30-1.65 times the region's and is now 0.90-0.98.
- Province and local rivers in wet basins drain less than before, so they are
  drawn narrower, with shorter bends and smaller oxbows; small rivers' oxbows
  shrink to faint specks a pixel or two across.

## What remains

- A window can drain an inherited river back out across its routing rim near
  where it takes it in, so a local map 8 km from another misses the big river
  the other draws.
- Windows still cut a river's catchment in different places and route it
  0.5-8 % more or less water. Meanders mostly absorb that, but drawn widths
  follow it.
- Tiles still mix weighted and unweighted drainage: their own nodes are weighted
  by runoff, the planet's rivers entering them are not. Weighting the planet's
  inherited rivers by the runoff where it fell would make every level count
  alike and let windows' rivers carry their basins' runoff.
- Earth's half-bends vary more than the drawn ones (0.34-0.61 against 0.29),
  and its meandering reaches are more sinuous.
- Oxbows of rivers a pixel or two wide are drawn as faint specks.

## Disposition

Adopted as ADR-0128 (`planet-blended-tiles-v28`). Scripts are kept locally in
`artifacts/research-notes/meander-agreement/` (`discharge.py`, `upstream.py`,
`parents.py`, `patch_budget.py`, `sensitivity.py`, `shape2.py`, `bias.py`,
`bias2.py`, `bend_lengths.py`, `pair_meanders.py`, `ink_agree.py`, `figure.py`,
`nested.py`, `pairs.sh`, `rerun.sh` and the variant modules), not tracked in the repository; the WorldCover windows were
deleted after the measurements.

## References

- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200. Zenodo,
  doi:10.5281/zenodo.7254221.
- Langbein, W. B. and Leopold, L. B. (1966). River meanders: theory of minimum
  variance. *USGS Professional Paper* 422-H.
- Leopold, L. B. and Wolman, M. G. (1960). River meanders. *Geological Society of
  America Bulletin* 71, 769-794.
- Fritsch, F. N. and Carlson, R. E. (1980). Monotone piecewise cubic
  interpolation. *SIAM Journal on Numerical Analysis* 17, 238-246.
