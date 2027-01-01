# Intermittent rivers, and valleys by climate — 2026-11-12

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [rivers by runoff report](2026-11-11-rivers-by-runoff.md#what-remains).
Decision: [ADR-0135](../../adr/0135-intermittent-rivers-are-drawn-dashed.md).

## Question

Since ADR-0134 maps draw rivers by the water they gather, so dry ground's channels
are no longer drawn at all, where Earth's maps draw them as intermittent streams. And
display valleys are still carved by drainage area, so dry basins' valleys are cut as
deep as wet ones'. Should valleys follow runoff, and which channels should be drawn
as intermittent?

## Valleys: relief does not follow climate at a given erosion rate

The 2,215 basins dated by cosmogenic ¹⁰Be (OCTOPUS) of the
[erosion rate report](../regional-maps/2026-11-11-relief-by-erosion-rate.md), with CHELSA V2.1
annual precipitation and Penman PET for 1981–2010 averaged over each basin's
bounding box (Karger et al.). Relief about each mesh over Earth's law at the basin's
erosion rate (ADR-0132), median by aridity index P/PET:

| Mesh | Under 0.2 | 0.2–0.5 | 0.5–0.65 | 0.65–1 | 1–2 | Over 2 |
|---|---:|---:|---:|---:|---:|---:|
| 200 m (1,027 basins) | 1.15 | 1.02 | 0.93 | 0.99 | 1.03 | 1.00 |
| 1 km (1,826 basins) | 1.07 | 0.94 | 1.03 | 1.01 | 1.03 | 1.02 |
| 5 km (294 basins) | 0.94 | 0.99 | 1.07 | 0.97 | 1.04 | 0.97 |

Per tenfold wetter climate the log ratio moves by −0.05 to +0.09 pooled and +0.03 to
+0.18 within studies (whose aridity spans a tenth of a decade). Climate reaches relief
through the erosion rate, which display detail already follows; carved by runoff, the
valleys of dry ranges would cut far less than Earth's dry basins have about their
mesh. Display valleys stay carved by drainage area.

## Which rivers run dry

GIRES v1.0 (Messager et al. 2021): for each of 8.1 million HydroRIVERS reaches, the
predicted class of at least 30 days a year without flow, with its upstream area and
mean discharge. A river's runoff depth is its discharge over its upstream area. Over
all reaches, 51 % of river length runs dry for a month a year (56 % for a day).

Share of length dry for a month, by runoff depth and upstream area:

| Runoff (mm/yr) | 20–200 km² | 200–2,000 km² | 2,000–20,000 km² | Over 20,000 km² |
|---|---:|---:|---:|---:|
| Under 30 | 0.98–0.99 | 0.98–0.99 | 0.95–0.99 | 0.64–0.94 |
| 30–50 | 0.94 | 0.93 | 0.84 | 0.46 |
| 50–100 | 0.85 | 0.82 | 0.68 | 0.27 |
| 100–300 | 0.58 | 0.51 | 0.33 | 0.12 |
| 300–1,000 | 0.19 | 0.16 | 0.06 | 0.01 |
| Over 1,000 | 0.03 | 0.09 | 0.01 | 0.00 |

Big rivers flow at far lower basin runoff, fed by wetter headwaters: at under 30 mm a
year, rivers of 10–30 m³/s are 0.79 dry and those over 300 m³/s none. The runoff
below which half a size class's length runs dry, in half-decade classes of upstream
area, is 249 mm a year at 18 km², 192 at 560 km², 106 at 5,600 km², 51 at 56,000 km²
and 8.5 at 560,000 km². A logistic fit on log area and log runoff missed the big
rivers' fall (55–80 mm a year above 60,000 km²), so the classes themselves are used.

Of the channels a map chose by area before ADR-0134 and no longer draws, 0.86–0.99
run dry for a month where their basin runs off under 50 mm a year and 0.46–0.66 at
100–300 mm; of the rivers chosen by discharge, 0.14–0.31.

## Adopted

A river runs dry part of the year where its basin runs off less than the half-way
runoff of its size class (log-interpolated; its basin's runoff is the mean runoff
times its runoff-weighted drainage over its area). Such a river is drawn once it
drains the level's threshold area or gathers that much water, dashed and at 0.6 of a
river's ink; one that runs all year once it gathers that much water (ADR-0134).

## Effects

Windows at the app's sizes (region 600 km, province 150 km, local 30 km; 900 pixels)
at six sites, against ADR-0134; river ink per 1,000 land pixels, region / province /
local:

| Site | Before | After, in full | After, dashed |
|---|---|---|---|
| Dry interior | 9.4 / 11.0 / 10.5 | 5.3 / 4.1 / 6.4 | 9.1 / 11.6 / 8.1 |
| Volcano (dry) | 5.4 / 2.1 / 0 | 2.6 / 0 / 0 | 8.4 / 9.8 / 4.5 |
| Temperate lowland | 21.4 / 18.5 / 14.7 | 21.2 / 12.5 / 4.9 | 1.4 / 5.9 / 6.9 |
| Basin plain | 18.7 / 34.1 / 27.2 | 18.1 / 31.0 / 24.2 | 2.4 / 3.2 / 1.8 |
| Range A (wet) | 26.5 / 30.8 / 14.3 | 25.2 / 29.0 / 11.0 | 2.7 / 4.1 / 2.9 |
| Alps-like range | 25.5 / 40.1 / 34.1 | 25.2 / 40.0 / 34.1 | 1.1 / 0.2 / 0 |

- **Dry ground** draws its channel network again, as dashed washes beside the rivers
  that run all year; the dry interior's big inherited river (537 m³/s from wetter
  headwaters) stays in full.
- **The temperate lowland**, whose local map runs off 160 mm a year, draws over half
  its local streams dashed, as GIRES gives for streams of that size and runoff
  (0.58 dry a month a year).
- **Overlapping maps** draw all river ink in the same places (within two pixels,
  0.977–1.000 at provinces and local maps); rivers in full agree as before, except
  where the temperate local map's few remaining full stretches end at different
  places (0.82–0.83).
- **Nesting** of rivers in full is as before at wet sites and 0.68–0.71 at the dry
  interior, whose dashed tributaries are not counted.
- **Composition** takes no longer (447 s for 24 windows against 388 s, within the
  runs' spread).

- **In the app.** Driven through region (600 km), province (150 km) and local (30 km)
  maps on a 200,000-node planet in the relief, topographic and atlas themes, the dry
  interior draws dashed washes at every level beside its rivers in full, and the
  topographic theme draws them as pale blue dashes; range A's wet maps are unchanged.
- **Nested tone** (`tone_matrix`, four sites) moves by at most 0.2 luminance levels.

## What remains

- **The planet's maps** draw no intermittent rivers.
- **Dashes between maps.** Overlapping maps draw an intermittent river in the same
  place, but its dashes start where each map's line starts.

Scripts are kept locally in `artifacts/research-notes/erosion-relief/` (`climate.py`,
`relief_climate.py`) and `artifacts/research-notes/river-runoff/` (`gires.py`,
`gires_q.py`, `gires_fit.py`, `gires_half.py`, `eval_windows.py`, `metrics.py`), not
tracked in the repository; the GIRES tables were deleted after measuring.

## References

- Karger, D. N. et al. (2017). Climatologies at high resolution for the earth's land
  surface areas. Scientific Data 4, 170122.
- Messager, M. L. et al. (2021). Global prevalence of non-perennial rivers and
  streams. Nature 594, 391–397.
