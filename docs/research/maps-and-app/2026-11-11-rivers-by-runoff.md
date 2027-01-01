# Rivers by the runoff they gather — 2026-11-11

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [runoff report](../regional-maps/2026-11-11-runoff-weighted-inherited-drainage.md#what-remains).
Decision: [ADR-0134](../../adr/0134-maps-draw-rivers-by-the-water-they-gather.md).

## Question

Regional maps drew every river with 2,000 km² of drainage area, at every level and in
every climate, so dry basins showed as many rivers as wet ones, only narrower. The
planet's maps already chose rivers by discharge. Should regional maps draw rivers by
the runoff they gather, and does anything break?

## Earth

HydroRIVERS v1.0 (Lehner and Grill 2013): 7.3 million reaches of Africa, Asia,
Australasia, Europe and the Americas (not Siberia or the Arctic), with upstream area
and modelled mean discharge, on land cells of about 300 × 300 km. A cell's runoff is what
its own catchments add to the rivers' discharge over its land. River length per
1,000 km² of land, median over the cells of each class:

| Runoff (mm/yr) | Cells | Over 2,000 km² upstream | Over 19 m³/s | Area-chosen length carrying under 1.9 m³/s |
|---|---:|---:|---:|---:|
| 0–10 | 167 | 12.7 | 0.0 | 73 % |
| 10–30 | 120 | 16.7 | 2.9 | 31 % |
| 30–100 | 196 | 18.4 | 7.4 | 11 % |
| 100–300 | 256 | 19.1 | 15.3 | 2 % |
| 300–1,000 | 355 | 18.5 | 25.1 | 0 % |
| 1,000–3,000 | 134 | 18.6 | 39.5 | 0 % |

19 m³/s is 2,000 km² at 0.3 m a year, about Earth's land-mean runoff (0.33 m in these
cells). Chosen by area, rivers are as dense in every climate, and in deserts three
quarters of their length is nearly dry. Chosen by discharge, density grows as runoff
to the power 0.58 above 30 mm a year. Thresholds of 200 and 20 km² behave alike (by
area 57–60 and 194–219 km per 1,000 km² in every class, by discharge 1.6–125 and
14–363). Over all land, discharge chooses 0.85, 0.79 and 0.73 of the length area does
at the three thresholds.

## Aethelara

`planet-3200k-v33`, `planet-blended-tiles-v31` tiles, code at f0f4a09. Windows at the
app's sizes (region 600 km, province 150 km, local 30 km radius; 900 pixels) at eight
sites from the dry interior (135.1° E 10.9° S) to range A, the Alps-like range at
63.51° E 46.67° N and the basin plain. While each window composed, its rivers were
also worked out by runoff-weighted drainage at the same threshold. River length per
1,000 km² of land in region and province windows:

| Runoff (mm/yr) | Windows | By area | By discharge |
|---|---:|---:|---:|
| Under 100 | 3 | 11.2–16.6 | 0–6.7 |
| 100–300 | 2 | 13.9–16.1 | 10.7–14.4 |
| 300–1,000 | 6 | 12.6–18.9 | 13.0–21.9 |
| 1,000–3,000 | 4 | 11.9–15.9 | 24.0–37.8 |

By area Aethelara draws Earth's even density; by discharge it follows Earth's rise
with runoff, somewhat below Earth's on the wettest ground. The dry interior's
province, left out of the table, keeps its big inherited river (20 km per 1,000 km²
against 36 by area).

## Candidates

Built on HEAD and on the change; the same windows plus, at three sites, province and
local windows shifted east by 0.4 of their radius. River ink is coverage over 0.3
per 1,000 land pixels; nesting the share of a coarser window's ink inside the finer
one's disc with the finer window's ink within one coarse pixel; agreement the share
of a shifted window's ink in the overlap within a pixel of the other's.

| | HEAD | Discharge | Discharge, 2,000 / 200 / 20 km² |
|---|---|---|---|
| Ink, dry interior (region / province / local) | 23.2 / 12.8 / 8.7 | 9.4 / 7.1 / 7.3 | 9.4 / 11.0 / 10.5 |
| Ink, volcano (dry) | 19.1 / 3.9 / 0 | 5.4 / 0 / 0 | 5.4 / 2.1 / 0 |
| Ink, temperate lowland | 23.8 / 6.6 / 4.9 | 21.4 / 4.9 / 2.1 | 21.4 / 18.5 / 14.7 |
| Ink, basin plain | 18.2 / 6.0 / 12.6 | 18.7 / 10.9 / 12.8 | 18.7 / 34.1 / 27.2 |
| Ink, range A (wet) | 21.1 / 4.3 / 0 | 26.5 / 10.6 / 0 | 26.5 / 30.8 / 14.3 |
| Ink, Alps-like range | 20.2 / 4.7 / 0.8 | 25.5 / 13.5 / 5.3 | 25.5 / 40.1 / 34.1 |
| Nesting, region → province | 0.53–0.71 | 0.62–0.76 | 0.77–0.82 |
| Nesting, province → local | 0.67–0.95 | 0.74–0.86 | 0.71–0.90 |
| Agreement, provinces | 0.999–1.000 | 0.999–1.000 | 1.000 |
| Agreement, local maps | 0.82–0.92 | 0.92–1.00 | 0.97–1.00 |
| Composition, 24 windows | 678 s (building tiles) | 437 s | 388 s |

- **Discharge alone** draws dry ground's rivers sparse and wet ground's dense, but
  every level still draws only rivers of 2,000 km² at the mean runoff: provinces show a
  quarter of a region's ink per pixel and local maps of most sites none.
- **A tenth per level** gives finer maps about their region's ink per pixel: river
  length per area triples per level, as on Earth between those sizes, a little more
  than the radical law of map selection (√ of the scale step, 2–2.2 times as many
  features per level here).
  Each threshold spans about 1,000–4,500 routing cells and 100–500 tile nodes, so
  rivers start where a level resolves their valleys.
- **Nothing measured broke.** Overlapping maps agree as well or better, every level
  nests more closely, and composition takes no longer. On the steepest, snowiest local map 0.3 % of river
  pixels are white, so waterfall spray did not spread.

## Under snow

At 20 km² the Alps-like range's local map drew streams across its snowfields. The
atlas's snow stands for perennial snow and glaciers, beneath which streams run unseen,
as the atlas already drew them beneath ice sheets; the regional atlas now draws rivers
under that cover's share only.

## Effects

- **In the app.** Driven through region (600 km), province (150 km) and local (30 km)
  maps on a 200,000-node planet in the relief, topographic and atlas themes, range A
  draws its region's big rivers, a branching stream network in its wet forest province
  and parallel streams down its humid coastal plain on the local map; the dry interior
  draws its trunk rivers and their green corridors at every level, without the
  network of dry channels.
- **Nested tone** (`tone_matrix`, four sites, levels drawn at a third and an eighth of
  their spacing) keeps within 4.1 luminance levels (3.9 before); no step moves by more
  than 0.3.

## What remains

- **Display valleys** are still carved by drainage area: dry basins' valleys are cut
  as deep as wet ones'.
- **Intermittent rivers.** Dry ground's channels are no longer drawn; Earth's maps
  draw many of them as intermittent streams.

Scripts are kept locally in `artifacts/research-notes/river-runoff/` (`hydro.py`,
`rule_windows.py`, `table_rules.py`, `eval_windows.py`, `metrics.py`), not tracked in
the repository; the HydroRIVERS data were deleted after measuring.

## References

- Lehner, B. and Grill, G. (2013). Global river hydrography and network routing:
  baseline data and new approaches to study the world's large river systems.
  Hydrological Processes 27, 2171–2186.
- Töpfer, F. and Pillewizer, W. (1966). The principles of selection. The
  Cartographic Journal 3, 10–16.
