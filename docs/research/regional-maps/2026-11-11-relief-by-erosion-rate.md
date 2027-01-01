# Relief about a mesh by erosion rate — 2026-11-11

Decision: [ADR-0132](../../adr/0132-display-detail-grows-with-erosion-rate.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "relief about a mesh by erosion rate" item, found in the
[province slopes report](2026-11-09-province-slopes-against-earth.md#what-remains).

## Question

Display detail adds Earth's relief about each level's mesh spacing s,
`s × 0.115 (1 − exp(−t / 0.22))` rms at resolved slope t, fitted on five ranges
(ADR-0122). The two that erode fastest, the Annapurna and Taiwan, carried
1.11–1.14 times it and the Zagros, Apennines and Nevada 0.79–0.83, and no slope or
relief at coarser scales explained the difference. Does relief about a mesh follow
erosion rate across many dated basins, and by how much at each level's spacing?

## Data and method

- **Erosion rates.** OCTOPUS v.2, the CRN Denudation Global collection (Codilean and
  Munack, University of Wollongong, CC BY 4.0, doi:10.25900/g76f-0h45, the 43 MB
  shapefile of basin outlines): basin-averaged denudation rates from cosmogenic
  ¹⁰Be in modern river sediment. 2,215 basins of 20–5,000 km² carry a rate
  (5–95 %: 5–1,700 mm/kyr, that is m/Myr). A basin dated in several grain sizes
  counts once, with the median of its rates.
- **Terrain.** Copernicus DEM GLO-90 and GLO-30 (© DLR e.V. 2010–2014 and © Airbus
  Defence and Space GmbH 2014–2018, provided under COPERNICUS by the European Union
  and ESA; public AWS buckets), averaged onto an azimuthal equidistant square about
  each basin: 100 m pixels for a 1 km spacing (all basins), 500 m for 5 km (basins of
  500 km² or more) and 30 m for 200 m (basins of 20–300 km² on the 160 GLO-30 tiles
  that hold most of them). Pixels off the data hold the nearest height.
- **Relief about a mesh**, as in ADR-0122: the surface's Gaussian mean over half a
  spacing, its slope smoothed alike (the resolved slope t), and the rms of the rest
  over a spacing, per spacing. Each basin's **ratio** is the median, over its pixels
  resolved at t ≥ 0.08, of that relief over the law above.

## Relief grows with erosion rate at every spacing

Median ratio by erosion rate (basins in brackets):

| mm/kyr | 200 m | 1 km | 5 km |
|---|---:|---:|---:|
| Below 10 | 0.72 (55) | 0.91 (113) | 0.64 (5) |
| 10–30 | 0.81 (145) | 0.98 (262) | 0.84 (41) |
| 30–100 | 0.86 (276) | 1.05 (465) | 0.97 (66) |
| 100–300 | 0.90 (265) | 1.12 (414) | 1.19 (44) |
| 300–1,000 | 0.89 (187) | 1.19 (350) | 1.36 (68) |
| 1,000–3,000 | 0.91 (81) | 1.20 (170) | 1.48 (52) |
| Over 3,000 | 0.95 (18) | 1.21 (52) | 1.45 (18) |

- Relief rises with the rate and then stops rising: ground eroding fast enough stands
  at threshold slopes about that spacing. The rate where it stops grows with the
  spacing, and so does the rise: relief about 200 m stops rising near 0.1 mm/yr,
  as mean hillslope angles do in the San Gabriel Mountains (DiBiase and others,
  2010), relief about 5 km only near 1.4 mm/yr.
- **At the same resolved slope.** About a 1 km mesh at t of 0.08–0.15, basins below
  10 mm/kyr have relief of 0.040 of the spacing, those over 1,000 mm/kyr 0.063–0.069;
  at 0.25–0.4, 0.081 against 0.100–0.102.
- **Within studies.** In the 86 studies with five or more basins spanning half a
  decade of rates, the 1 km ratio grows by 7 % per tenfold rate (13 % over all
  basins), the 200 m ratio by 9 % (9 %). Within a range the rate explains about
  half of the rise about 1 km; the climate, rock and setting that go with fast
  erosion explain the rest.
- **Confounds.** The rise holds on basins below and above a median height of
  2,000 m and within and beyond 30° of the equator, at every spacing. About 1 and
  5 km, basins beyond 30° carry 0.05–0.2 more at the same rate; about 200 m,
  basins above 2,000 m carry 0.05–0.15 less.
- **The reference ranges.** The Annapurna and Taiwan carry what the fast basins do
  (1.1–1.5 about 1 km). The Zagros (dated at a median 38 mm/kyr), Nevada and the
  northern Apennines (390–450 mm/kyr in its dated basins) carry less than their
  rates give, the Apennines' weak rock by far. About 200 m dated basins carry less
  than the law, which Taiwan's window had raised.

## A law by rate and spacing

Fitted per spacing to the basins' ratios (each weighted by one over the square root
of its study's count, robust loss), with 5–95 % ranges from 200 bootstraps over
studies: relief about the mesh is the law times the share at saturation from the
saturation rate up, and that share divided by a factor for each tenfold slower rate.

| Spacing | Share at saturation | Saturation rate | Factor per tenfold slower |
|---|---:|---:|---:|
| 200 m | 0.89 (0.87–0.91) | 0.10 mm/yr (0.04–0.20) | 1.19 (1.13–1.31) |
| 1 km | 1.19 (1.17–1.22) | 0.57 mm/yr (0.32–1.09) | 1.16 (1.13–1.21) |
| 5 km | 1.55 (1.47–1.61) | 1.39 mm/yr (0.66–1.66) | 1.39 (1.35–1.50) |

Ground slower than 5 mm/kyr, the slowest dated, counts as 5 mm/kyr.

## Slopes steepen less below 1 km on fast ground

Median growth of each basin's mean slope tangent between its DEM averaged to pixels
a third of each level's spacing (basins in brackets):

| mm/kyr | 1,667 → 333 m | 333 → 67 m |
|---|---:|---:|
| Below 10 | ×2.22 (35) | ×1.61 (64) |
| 10–30 | ×2.11 (78) | ×1.60 (146) |
| 30–100 | ×2.10 (126) | ×1.61 (269) |
| 100–300 | ×2.17 (76) | ×1.54 (259) |
| 300–1,000 | ×2.19 (86) | ×1.39 (183) |
| 1,000–3,000 | ×2.14 (53) | ×1.33 (81) |
| Over 3,000 | ×1.90 (19) | ×1.47 (18) |

From region to province pixels slopes steepen ×2.1–2.2 at every rate (the slope
factor takes ×2.02). From province to local pixels they steepen ×1.6 on ground
eroding slower than 100 mm/kyr and ×1.33–1.39 at 300–3,000 mm/kyr: fast ground
already stands near threshold slopes at 333 m pixels (a median tangent of
0.39–0.43 against 0.10–0.22). Fitted alike, the growth is ×1.67 (1.63–1.73) below
150 mm/kyr and ×1.36 (1.31–1.40) above 840 mm/kyr, log-linear between. Over all
basins the slope at 333 m explains the growth better than the rate: fitted with
both, the rate's own effect is small and of the other sign.

## Aethelara

The planet's rock uplift stands in for the rate, as at steady state
(`planet-3200k-v33`; it has no pulse uplift). Over its land the rate is 32, 96 and
521 mm/kyr at the 10th, 50th and 90th percentiles and 1,207 at the 99th; range A
rises at 3,080 mm/kyr, C at 1,540, the volcano at 830, the basin plain at 210 and
the dry interior and temperate lowland at about 60. At its median, detail about a
5 km mesh is 1.06 times the law, about 1 km 1.06 and about 200 m 0.88; on range A
1.55, 1.19 and 0.89.

Display detail followed the law above at each band, and the slope factor below a
1 km mesh steepens ×1.61 on ground eroding slower than 0.15 mm/yr and ×1.33 faster
than 0.84 mm/yr, log-linear between (ADR-0132). Windows were composed before and
after on the same tiles (`planet-blended-tiles-v31`): the region 150 km across
512 pixels, province 60 km and local map 20 km across 1,024 pixels, at the earlier
report's sites.

| Site, uplift | Level | Relief about the mesh ÷ Earth's at its rate | Slope, > 1.6 km relief within 5 km | Slope, 0.8–1.6 km |
|---|---|---:|---:|---:|
| Range A, 3,080 mm/kyr | Region | 0.48 → 0.62 | 13.1° → 15.7° | 9.4° → 11.4° |
| | Province | 0.94 → 1.01 | 25.4° → 27.9° | 15.9° → 17.2° |
| | Local | 1.37 → 1.25 | 34.8° → 33.7° | 27.3° → 26.7° |
| Range C, 1,540 mm/kyr | Region | 0.50 → 0.63 | 13.5° → 15.4° | 9.2° → 10.9° |
| | Province | 0.97 → 1.06 | 20.6° → 22.0° | 17.3° → 19.3° |
| | Local | 1.34 → 1.19 | 24.6° → 24.4° | 19.7° → 19.3° |
| Volcano, 830 mm/kyr | Region | 0.39 → 0.51 | 11.4° → 13.4° | 5.0° → 6.9° |
| | Province | 0.70 → 0.79 | 20.6° → 22.2° | 11.2° → 12.7° |
| | Local | 1.30 → 1.17 | 27.5° → 27.1° | 16.9° → 17.4° |

- **Provinces** of the fast ranges now carry Earth's relief about their mesh at their
  rate; the steepest stands at 27.9° on ground with more than 1.6 km of relief,
  against the Annapurna's 30.0°.
- **Local maps** draw less detail where their tiles already carry the relief, and
  lose some speckle while keeping their ridges; the Annapurna's local window stands
  at 34.5°.
- **Region maps** gain relief about their 5 km mesh (0.73 → 0.96 of the five-range
  law on range A) but stay at 0.51–0.63 of what Earth's basins carry at their rate.
- **Slow ground** changes little: the basin plain's province moved from 0.69 to 0.75
  of Earth's relief at its rate and its local map from 1.00 to 0.98; maps of the
  temperate lowland and dry interior, with no ground resolved at 0.08 or steeper,
  kept their mean luminance.

**Nested tone.** Mean luminance over the central 20 km on land, local − province, in
the atlas images:

| Site | Before | Relief by rate only | Adopted |
|---|---:|---:|---:|
| Range A | +2.0 | +3.9 | +2.6 |
| Range C | +3.7 | +5.7 | +4.2 |
| Volcano | +0.7 | +1.9 | +0.5 |

With the relief law alone, local maps of the fast ranges read up to two levels
brighter against their province than before: their slopes steepen from province to
local about as the Annapurna's do (×1.22 on range A at pixels a third of the
spacing, ×1.43 before), and the slope factor took them to steepen ×1.61. With the
slope factor by rate the step is within half a level of before. Measured with levels
drawn at a third and an eighth of their spacing (`tone_matrix`), every step at the
four sites keeps within 4.4 luminance levels (3.8 before), and the step between
province and region moves by up to 1.9 levels as region maps of the fast ranges gain
relief.

**In the app.** Driven through region (600 km), province (150 km) and local (30 km)
maps at range A on a 200,000-node planet, the app drew every level in the relief,
topographic and atlas themes; the province is more deeply incised, and the faint
rectangular pattern on the local map is there before the change too.

## What remains

- **Region maps of fast ranges** carry 0.51–0.63 of the relief Earth's basins have
  about a 5 km mesh at their rate, though their detail adds the whole deficit; why
  is not measured yet.
- **Slope growth** below 1 km follows the slope at 333 m pixels more closely than the
  rate; scaling by the window's own slope would follow it directly.
- **Rate alone** explains about half of the rise about 1 km within a range; the
  climate, rock and setting that go with fast erosion carry the rest, and weak rock
  eroding fast at low relief (the northern Apennines) is not modelled.

## Disposition

Adopted as ADR-0132. Display relief only: tiles, exported relief and the regional
algorithm identifier do not change. Scripts are kept locally in
`artifacts/research-notes/erosion-relief/` (`shp.py`, `tiles.py`, `fetch.sh`,
`measure.py`, `analyse.py`, `within.py`, `shape.py`, `confound.py`, `fitlaw.py`,
`uplift.py`, `windows.py`, `compare.py`, `tone.sh`, `crops.py`), not tracked in the
repository; the OCTOPUS shapefile and the DEM tiles were deleted after the
measurements.
