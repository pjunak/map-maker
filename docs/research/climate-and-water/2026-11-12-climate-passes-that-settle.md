# Climate passes that settle — 2026-11-12

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [rivers and the climate the maps show](../maps-and-app/2026-11-12-rivers-and-the-climate-the-maps-show.md#what-remains).
Decision: [ADR-0138](../../adr/0138-erosion-weights-runoff-weakly.md).

## Question

The planet erodes by drainage weighted by runoff from the climate of an earlier pass.
On Aethelara each pass moved the relief 470–760 m rms and a fifth of the land's runoff
more than twofold, and ground dry in the first climate rose by 930 m on average.
How strongly does climate change channel steepness on Earth, and how strongly should
the planet weight erosion by runoff?

## Channel steepness against runoff on Earth

The 2,215 basins dated by cosmogenic ¹⁰Be (OCTOPUS) of the
[erosion rate report](../regional-maps/2026-11-11-relief-by-erosion-rate.md), GLO-90 reprojected to
90 m, routed by steepest descent (depressions filled). Channel steepness k_sn
(θ = 0.45, the planet's area exponent) is the slope of elevation against χ over
channel pixels draining 1 km² or more (Perron and Royden 2013), and alternatively the
median of S·A^0.45 over them. Runoff is Budyko-Fu runoff (the planet's own) from
CHELSA precipitation and Penman PET over each basin's box. 2,180 basins in 172
studies; runoff 67, 603 and 2,084 mm a year at the 10th, 50th and 90th percentiles.

Fits of log k_sn = a + b log E + c log R:

| Estimator | Pooled b | Pooled c (90 %, bootstrap over studies) | c within studies |
|---|---:|---:|---:|
| χ | 0.31 | −0.02 (−0.11 to +0.06) | +0.12 |
| S·A^0.45 | 0.55 | −0.17 (−0.31 to −0.02) | +0.14 |

Basins over 50 km² with 100 channel pixels, or eroding 10–1,000 mm/kyr, give the
same (χ: c −0.02 to −0.03; S·A^0.45: −0.17 to −0.18). Median k_sn by χ:

| Erosion rate (mm/kyr) | Runoff under 100 mm | 100–300 | 300–1,000 | Over 1,000 |
|---|---:|---:|---:|---:|
| Under 50 | 68 | 61 | 43 | 78 |
| 50–200 | 101 | 106 | 96 | 94 |
| Over 200 | 75 | 99 | 173 | 184 |

At a given erosion rate Earth's channels are about as steep in dry and wet basins;
among fast basins wet ones are steeper, as ranges catch rain on their steep fronts.
The planet's stream power with runoff weights w at n = 1 makes k_sn ∝ w^−0.45; with
weights w^β it predicts c = −0.45 β: β = 0.05 by χ (−0.14 to 0.25) and 0.38 by
S·A^0.45 (0.03 to 0.68). Full weights (β = 1) lie outside both.

## Coupling strength on the planet

Aethelara at 200,000 nodes (settings of the 3.2M build, erodibility 5e-6), three
climate passes, weights w^β with the 0.05 floor:

| β | Relief moved, pass 1 | Later passes | Land changing runoff over twofold, later passes | Dry / wet ground moved |
|---|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0 / 0 |
| 0.25 | 208 m | 102, 93 m | 3.4, 3.1 % | +208 / −161 m |
| 0.25, normalised | 179 m | 84, 82 m | 3.0, 2.9 % | +132 / −243 m |
| 0.5 | 401 m | 223, 209 m | 9.2, 8.6 % | +444 / −317 m |
| 1 (v33) | 756 m | 491, 467 m | 20.3, 19.9 % | +934 / −563 m |

Dry and wet ground are land running off under 30 and over 1,000 mm a year in the
first climate. Drift falls with β; at 0.25 later passes move the relief a fifth as
much as at full strength. Normalised to a land mean weight of 1, wet ground erodes
somewhat more and dry ground less than unnormalised.

## Heights

Full weights had held dry uplands high, and the uplift rates and erodibility were
tuned to Earth's hypsometry with them. Weighted at 0.25, the planet stood lower:
land above 1, 2 and 3 km, against Earth's about 29, 11 and 5 %
([orogens report](../relief/2026-10-08-orogens-glaciers-and-speed.md)):

| Erodibility | 200,000 nodes | 3.2M nodes |
|---|---|---|
| 5e-6, full weights (v33) | 33.6 / 11.6 / 4.0 % | 37.0 / 12.1 / 4.4 % |
| 5e-6 | 16.8 / 2.6 / 0.7 % | |
| 3e-6 | 35.9 / 10.6 / 3.3 % | 42.9 / 14.7 / 5.0 % |
| 3.3e-6 | 32.0 / 8.5 / 2.4 % | 38.1 / 11.9 / 3.8 % |
| 3.5e-6 | | 35.4 / 10.3 / 3.1 % |
| 4e-6 | | 29.6 / 7.2 / 2.0 % |

No erodibility matches all three shares; 3.3e-6 keeps Earth's share above 2 km at
3.2M nodes, as v33 had. The 200,000-node planet stands lower than the 3.2M one by
more than under full weights.

## Adopted

Runoff weights are raised to the power 0.25 and normalised to a land mean of 1, and
the default erodibility is 3.3e-6 (`sphere-mesh-stream-power-v34`). Where an inherited
river leaks out of a window beside its entry, the rim closed doubles with each pass.

## Effects

At 200,000 nodes and erodibility 3.3e-6 the first pass moves the relief 246 m rms and
later ones 118 and 114 m, with 5 % of the land changing runoff over twofold (v33:
756, 491 and 467 m, 20 %); dry ground rises 168 m and wet ground falls 338 m.

The 3.2M Aethelara build, v33 against v34:

| | v33 | v34 |
|---|---:|---:|
| Land above 1 / 2 / 3 km | 37.4 / 12.2 / 4.4 % | 38.5 / 12.0 / 3.8 % |
| Highest point | 6,966 m | 7,793 m |
| Hack exponent (Earth 0.46–0.55) | 0.51 | 0.54 |
| Land mean runoff | 278 mm | 327 mm |
| Köppen A / B / C / D / E | 20 / 27 / 25 / 18 / 10 % | 17 / 34 / 22 / 16 / 11 % |
| Ice sheets | 3.6 % | 5.7 % |
| Lakes | 507 | 446 |

Earth's Köppen shares are about 19 / 30 / 13 / 25 / 13 % (Peel et al. 2007).

- **Deserts** no longer stand as smooth high plateaus: lower and warmer, they are
  dissected by washes, and more of the land is arid; wet ranges stand higher, and
  more of them carry glaciers.
- **Rivers** follow the shown runoff as before (river density ranks with it at 0.81
  over 300 km cells; Earth 0.86), and world and regional maps call the same rivers
  dry over 0.997 of the world map's river length.

- **Heights move most where the climate is extreme.** Within 150 km of the
  Alps-like range the land rises from 2,845 to 4,935 m on average and now lies under
  ice; about the basin front it rises from 1,630 to 3,285 m, a third under ice. Land
  above 4 and 5 km grows from 0.80 and 0.14 % to 1.13 and 0.46 % (Earth about 2 and
  0.2-0.3 %).

## Regional maps

Windows at the app's sizes (region 600 km, province 150 km, local 30 km; 900 pixels)
at six sites on the v34 build, tiles made afresh, against ADR-0137 on v33. River ink
per 1,000 land pixels, region / province / local:

| Site | In full, v33 | In full, v34 | Dashed, v33 | Dashed, v34 |
|---|---|---|---|---|
| Dry interior | 20.5 / 8.1 / 13.6 | 11.8 / 5.0 / 2.4 | 5.6 / 11.0 / 8.0 | 7.7 / 11.0 / 8.2 |
| Volcano (dry) | 4.8 / 0 / 0 | 3.0 / 0 / 0 | 7.9 / 9.8 / 4.5 | 9.0 / 10.7 / 5.3 |
| Temperate lowland | 22.9 / 16.0 / 17.9 | 22.6 / 13.9 / 10.7 | 0.7 / 3.0 / 0.8 | 1.9 / 4.4 / 3.3 |
| Basin plain | 20.0 / 18.6 / 6.7 | 24.0 / 33.4 / 18.1 | 0.8 / 1.8 / 6.2 | 1.3 / 0.3 / 3.8 |
| Range A (wet) | 35.5 / 56.0 / 69.0 | 31.5 / 42.6 / 57.3 | 2.7 / 1.5 / 0 | 2.4 / 1.6 / 0 |
| Alps-like range | 30.1 / 39.4 / 34.7 | 13.4 / 0.1 / 2.6 | 0.1 / 0.2 / 0 | 0.5 / 0 / 0 |

- **The Alps-like range** draws almost no rivers on its province and local maps:
  they lie under its ice.
- **An inherited river leaked out beside its entry.** On the basin plain's local map
  shifted 12 km east, the 80,000 km² river entered the routing circle, ran along
  its rim and left 2 km from its entry: closing the rim one parent spacing at a time
  (ADR-0129), it still leaked after four passes, so one map drew the river and its
  overlapping neighbour did not (rivers in full 0.94 and 0.58 within a pixel).
  Doubling the closed stretch with each pass, up to six, seals it after four, and
  the two maps draw it on one course (0.94 and 0.92; all river ink 0.97 and 0.97).
  The other twins agree as before (all ink 0.993-1.000).
- **Tiles over open sea** took the mean change of their land, of which they have
  none, and warned; that diagnostic is now left at zero there.
- **Composition** of the 24 windows from cached tiles took 364 s (737 s on v33).

## What remains

- **Mesh dependence of heights.** With weak weights the 200,000-node planet stands
  lower than the 3.2M one (8.5 against 11.9 % of land above 2 km).
- **Hypsometry's shape.** Too much land stands between 1 and 2 km against Earth at any
  erodibility.
- **Orographic hotspots** remain wetter than Earth's wettest places.
- **Basin plains on taller planets.** On the regional tests' synthetic planet at the
  new erodibility, tiles over its biggest river's basin plain stand a median 2 m and
  up to 26 m (95th percentile) above the parent, against 0 and 1.6 m on the plain the
  old erodibility gives; the tests keep the planet they were written for
  (erodibility 5e-6).

Scripts are kept locally in `artifacts/research-notes/erosion-relief/` (`ksn.py`,
`ksn_climate.py`; the GLO-90 tiles were deleted after measuring) and
`artifacts/research-notes/climate-passes/` (`beta.py`, `passes.py`, `drift2.py`,
`hyps.py`, `cells_climate.py`, `world_vs_region.py`), not tracked in the repository.

## References

- Codilean, A. T. and Munack, H. OCTOPUS v.2, CRN Denudation Global collection.
  University of Wollongong, doi:10.25900/g76f-0h45.
- Karger, D. N. et al. (2017). Climatologies at high resolution for the earth's land
  surface areas. Scientific Data 4, 170122.
- Peel, M. C., Finlayson, B. L. and McMahon, T. A. (2007). Updated world map of the
  Köppen-Geiger climate classification. Hydrology and Earth System Sciences 11,
  1633–1644.
- Perron, J. T. and Royden, L. (2013). An integral approach to bedrock river profile
  analysis. Earth Surface Processes and Landforms 38, 570–576.
