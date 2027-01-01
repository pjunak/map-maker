# Rivers and the climate the maps show — 2026-11-12

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [world maps report](2026-11-12-intermittent-rivers-on-the-world-maps.md#what-remains).
Decision: [ADR-0137](../../adr/0137-maps-draw-rivers-by-the-present-climate.md).

## Question

The planet erodes under runoff weights taken from a climate worked out on the relief
of an earlier erosion run, then works out its climate again on the final relief. The
atlas, the climate maps and the world map's rivers show that last, present climate;
regional maps drew rivers by the weights. How far apart are the two, why, and which
should rivers follow?

## How far the climate moves between passes

Aethelara at the app's 200,000 nodes (settings of the 3.2M build), generated with one,
two and three climate passes, every climate recorded. At this size every pass erodes
and works out its climate on the same mesh, so the climates differ only through the
relief.

| Between | Relief moved (rms) | Runoff, log2 ratio p10 / p50 / p90 | Land changing runoff over twofold |
|---|---:|---|---:|
| Climate 0 and 1 | 756 m | −0.73 / +0.17 / +1.42 | 0.23 |
| Climate 1 and 2 | 491 m | −1.16 / +0.01 / +0.92 | 0.20 |
| Climate 2 and 3 | 467 m | −1.00 / −0.03 / +1.02 | 0.20 |

The first erosion run is unweighted; weighted by runoff, with deserts eroding at a
twentieth of the mean (`RUNOFF_WEIGHT_FLOOR`), dry ground stands higher and wet
ground lower. By the first climate's runoff, the land mean height moved by:

| Runoff of climate 0 (mm/yr) | Share of land | Height before | Moved by |
|---|---:|---:|---:|
| Under 30 | 0.32 | 650 m | +934 m |
| 30–100 | 0.26 | 512 m | +358 m |
| 100–300 | 0.22 | 525 m | +116 m |
| 300–1,000 | 0.13 | 612 m | −110 m |
| Over 1,000 | 0.07 | 1,077 m | −563 m |

Over 1,000 km the relief moves by 556 m from climate 0 to 1 and 197 m from 1 to 2;
PET falls on the higher ground and runoff changes by log2 −0.23 to +0.75 over
1,000 km (p10–p90). Further passes keep moving the relief and the climate by about
as much: they do not converge.

On the 3.2M build the present climate's runoff over the weights is 151, 335 and
798 mm at the 10th, 50th and 90th percentiles (the weights' own mean is about
335 mm): a factor of 0.45 to 2.4. Rivers integrate it but still differ: on the
200,000-node planet with one pass, the water gathered by rivers over 25,000 km² under
the present climate is 0.9 to 4.2 times that under the earlier one (p10–p90), and the
two climates choose the same rivers at that threshold over 0.59 of those either
draws, 0.73 at 2,000 km².

## Which climate rivers should follow

Earth's rivers carry the present climate's water, and their valleys are often older:
which climate maps should follow is measured by how river density follows the runoff
the maps show. Cells of about 300 km on the 3.2M build and on Earth (HydroRIVERS,
chosen by discharge as in the [rivers by runoff report](2026-11-11-rivers-by-runoff.md));
rivers gathering the water of 2,000 km² at the mean runoff, median km per 1,000 km²
of land by the cell's runoff:

| Runoff (mm/yr) | Cells | Chosen by the present climate | By the erosion weights | Earth |
|---|---:|---:|---:|---:|
| 0–10 | 128 | 0.44 | 3.54 | 0.00 |
| 10–30 | 135 | 3.46 | 3.15 | 2.93 |
| 30–100 | 267 | 5.76 | 4.49 | 7.41 |
| 100–300 | 440 | 10.16 | 7.38 | 15.28 |
| 300–1,000 | 344 | 17.15 | 14.44 | 25.07 |
| 1,000–3,000 | 61 | 26.76 | 29.51 | 39.46 |

Density ranks with the cells' runoff at 0.83 chosen by the present climate, 0.71 by
the erosion weights, and 0.86 on Earth. By the weights, ground the maps colour as
hyper-arid drew rivers in full. Aethelara draws less river length than Earth in every
class because the mesh draws rivers straight between nodes 12 km apart.

## Adopted

Regional parents carry the present climate's runoff over its land mean beside the
erosion weights; level parents route it on their own drainage, the planet's rivers
entering with their present-climate drainage, and windows gather it. Maps choose,
size and call rivers dry by it; tiles keep eroding by the erosion weights.

## Effects

- **World and regional maps** (3.2M build, on the planet mesh): both call the same
  rivers dry over 0.997 of the world map's drawn length (0.939 by the weights), and
  rivers the world map draws in full are in full on regions over 0.998 of it (0.953).

## Regional maps

Windows at the app's sizes (region 600 km, province 150 km, local 30 km; 900 pixels)
at six sites on the 3.2M build, against ADR-0136. River ink per 1,000 land pixels,
region / province / local, and the land's mean runoff over each disc in the present
climate and in the erosion weights (times their 335 mm mean):

| Site | In full, before | In full, after | Dashed, before | Dashed, after | Runoff, present (eroded), mm |
|---|---|---|---|---|---|
| Dry interior | 5.0 / 4.0 / 6.3 | 20.5 / 8.1 / 13.6 | 9.3 / 11.6 / 8.1 | 5.6 / 11.0 / 8.0 | 302 (110) / 14 (19) / 15 (17) |
| Volcano (dry) | 2.2 / 0 / 0 | 4.8 / 0 / 0 | 8.6 / 9.8 / 4.5 | 7.9 / 9.8 / 4.5 | 48 (34) / 13 (22) / 6 (17) |
| Temperate lowland | 20.7 / 11.7 / 4.7 | 22.9 / 16.0 / 17.9 | 1.8 / 6.4 / 7.0 | 0.7 / 3.0 / 0.8 | 214 (281) / 253 (398) / 299 (175) |
| Basin plain | 17.9 / 30.5 / 22.7 | 20.0 / 18.6 / 6.7 | 2.7 / 3.4 / 2.6 | 0.8 / 1.8 / 6.2 | 241 (488) / 327 (1,623) / 108 (470) |
| Range A (wet) | 25.0 / 28.8 / 10.7 | 35.5 / 56.0 / 69.0 | 2.9 / 4.2 / 3.1 | 2.7 / 1.5 / 0 | 1,078 (1,039) / 3,734 (1,999) / 13,808 (809) |
| Alps-like range | 25.0 / 40.0 / 34.0 | 30.1 / 39.4 / 34.7 | 1.1 / 0.2 / 0 | 0.1 / 0.2 / 0 | 542 (652) / 1,707 (2,150) / 2,262 (2,614) |

- **Maps follow the climate they colour.** The dry interior's region, whose present
  climate runs off 302 mm a year against 110 in the weights, draws its trunk river
  and tributaries in full; the basin plain's local map, at 108 mm against 470, draws
  a third of its former rivers in full and more dashed; range A's local map, on the
  wettest ground of the planet's present climate, draws a dense web of streams.
- **Overlapping maps** draw all river ink in the same places (within two pixels,
  0.994-1.000), and rivers in full now agree better on local maps (0.95-1.00, from
  0.53-1.00).
- **Nesting** of rivers in full moves within 0.63-0.89 (0.65-0.90 before).
- **Composition** takes as long (737 s for 24 windows against 695 s).
- **Hotspots.** Range A's local disc runs off 13.8 m a year in the present climate,
  more than Earth's wettest places receive as rain (about 12 m a year); the erosion
  weights had their own, elsewhere (up to 24 m). Both climates put 0.2-0.5 % of the
  land over 5 m a year.

## What remains

- **Orographic hotspots.** The planet's wettest spots run off more than Earth's wettest
  places receive as rain (13.8 m a year over range A's local disc), and maps now
  draw their streams.
- **Climate passes that settle.** Each pass moves the relief by about 500 m rms and a
  fifth of the land's runoff more than twofold, so the relief and the climate the
  planet ends with never agree, and ground dry in the first climate rises by 930 m
  on average when eroded by runoff; damped coupling, or a floor that lets deserts
  erode, are candidates.
- Big valleys can hold small rivers and the reverse where the climate changed, as
  misfit streams do on Earth.

Scripts are kept locally in `artifacts/research-notes/climate-passes/` (`passes.py`,
`drift.py`, `scales.py`, `cells_climate.py`, `world_vs_region.py`) and
`artifacts/research-notes/river-runoff/` (`eval_windows.py`, `metrics.py`), not
tracked in the repository.

## References

- Lehner, B. and Grill, G. (2013). Global river hydrography and network routing:
  baseline data and new approaches to study the world's large river systems.
  Hydrological Processes 27, 2171–2186.
