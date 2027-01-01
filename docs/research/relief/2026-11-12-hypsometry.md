# Hypsometry — 2026-11-12

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [orographic hotspots](../climate-and-water/2026-11-12-orographic-hotspots.md#what-remains).
Decision: [ADR-0140](../../adr/0140-heights-follow-earths-land-without-ice-sheets.md).

## Question

The 3.2M Aethelara put 38.7 % of its land above 1 km against Earth's "about 29 %", and
the app's 200,000-node planet stood lower than it (9.2 against 12.7 % of land above
2 km). How is Earth's land spread over heights at the planet's scales, why does
Aethelara's differ, and why does the mesh change it?

## Earth's heights at the planet's scales

ETOPO 2022 surface heights at 60″ (NOAA; mountain glaciers and ice sheets at their
surface), averaged over 3 × 3 pixels and given to the nearest node of the planet's own
sphere mesh on a 6,371 km sphere. A node is land when most of its pixels are, and
stands at the mean of its land. Share of land above each height:

| Land | Cells | 0.2 km | 0.5 km | 1 km | 1.5 km | 2 km | 3 km | 4 km | Mean | Median |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| All | 48 km | 73.5 % | 44.6 % | 25.7 % | 15.2 % | 10.6 % | 4.9 % | 1.7 % | 796 m | 427 m |
| All | 12 km | 72.2 % | 44.2 % | 25.7 % | 15.4 % | 10.8 % | 5.0 % | 1.8 % | 794 m | 421 m |
| Without Antarctica and Greenland | 48 km | 71.6 % | 39.9 % | 19.8 % | 9.3 % | 5.5 % | 3.0 % | 1.9 % | 658 m | 387 m |
| Without Antarctica and Greenland | 12 km | 70.2 % | 39.5 % | 19.9 % | 9.5 % | 5.7 % | 3.1 % | 2.0 % | 657 m | 379 m |

- **The old reference counted ice sheets.** "About 29, 11 and 5 %" above 1, 2 and 3 km
  matches land whose ice sheets stand at their surface: Antarctica's is about 2 km high
  and covers a tenth of the land. Without the two ice sheets, a fifth of Earth's land
  stands above 1 km and half of it below 380 m.
- **Cell size hardly matters** between 12 and 48 km.
- **Earth's high tail is two plateaus.** The Tibetan Plateau and the Altiplano above
  3 km cover 2.5 % of the land. Without them, 17.8 % stands above 1 km, 3.2 % above
  2 km, 0.56 % above 3 km and 0.13 % above 4 km.
- **No 12 km cell stands above 6.4 km.** Only 24 of a million land cells stand above
  6 km.
- **Height by distance from the coast** (median, without ice sheets, 48 km cells):
  173 m within 100 km, 361 m at 100–300 km, 423 m at 300–700 km, 481 m at 700–1,500 km.

## Aethelara before

The 3.2M v35 build, mountain ice at its surface and polar ice sheets (ice poleward of
55°) left out: 89.6 / 68.6 / 38.4 / 22.1 / 12.5 / 4.3 / 1.6 % above 0.2 / 0.5 / 1 /
1.5 / 2 / 3 / 4 km, mean 1,044 m, median 774 m. Only a tenth of its land stood below
200 m, against Earth's 30 %, and the median rose from 288 m near the coast to 937 m at
100–300 km.

Most of the excess was on stable land. By the uplift that dominates each node (the
200,000-node planet with the mesh correction below, no climate pass):

| Dominant uplift | Land | Median | Above 1 km |
|---|---:|---:|---:|
| Shield (craton) | 44 % | 442 m | 9 % |
| Broad swell | 23 % | 1,052 m | 53 % |
| Hill country | 7 % | 916 m | 44 % |
| Active margin | 10 % | 1,199 m | 60 % |
| Minor range | 9 % | 1,337 m | 67 % |
| Great range | 6 % | 2,240 m | 81 % |

Shields rose at 50 m/Myr and swells at 80 m/Myr; a sixth of Earth's basins dated by
cosmogenic 10Be erode slower than 20 m/Myr and a quarter slower than 30 (OCTOPUS v.2,
2,215 basins of 20–5,000 km²). Since shields erode slowly, their height is mostly
their uplift over the 30 Myr history.

## Why the mesh changed the heights

Without a climate pass, Aethelara's land above 1 km grew from 30.6 to 34.7 and 36.5 %
between 200,000, 800,000 and 3.2M nodes, and its mean from 873 to 955 and 991 m. For
n = 1 stream power a steady height is U/K times the sum along the river to the sea of
L / (A + A₀)^m, and that sum grew by 23 % from the coarsest mesh to the finest:

| Nodes | Spacing | Flow path to the sea | Path ÷ straight distance |
|---|---:|---:|---:|
| 200,000 | 47.6 km | 735 km | 1.37 |
| 800,000 | 23.8 km | 802 km | 1.48 |
| 3.2M | 11.9 km | 908 km | 1.60 |

Finer meshes resolve more of a river's bends, so the path lengthens as spacing^-0.11;
rivers are fractal, longer the finer they are measured (Tarboton et al. 1988).
Earth's heights routed the same way on the same meshes give 1.46 at 48 km and 1.58 at
12 km. At 12 km the planet's rivers wind as much as Earth's; at 48 km they run
straighter, because the coarse planet resolves less of the structure that bends them.
Averaging (A + A₀)^-m along each edge, with the drainage area growing from the inflow
to the node's own, lengthened the sum on coarse meshes less (from 232 to 250 against
286 on the finest).

Tried on the 200,000-node planet against the 3.2M one (mean 991 m):

| Variant | Above 1 / 2 / 3 km | Mean |
|---|---|---:|
| None | 30.6 / 7.7 / 2.4 % | 873 m |
| Edges at (spacing / 11.9 km)^0.11 times their length | 37.1 / 11.5 / 3.5 % | 1,013 m |
| Mean area along each edge | 34.9 / 10.5 / 3.4 % | 974 m |
| Both | 41.4 / 14.7 / 5.1 % | 1,124 m |
| 3.2M nodes | 36.5 / 10.8 / 3.2 % | 991 m |

The length scale alone brings 50,000, 200,000 and 800,000 nodes to 1,018, 1,013 and
1,025 m. Paths were measured between 48 and 12 km, and the 50,000-node planet (101 km)
overshoots slightly, so meshes coarser than 48 km keep the 48 km scale. On a continent
eroded to steady state under uniform uplift, 200,000 nodes stand at 0.92 of 800,000
without it and 0.99 with it.

## Fitting stable land to Earth

Shield, swell and the middle rates (hills, margins and minor ranges together), the
inherited relief and, in a first fit, the erodibility were fitted by Nelder–Mead on the
200,000-node planet: squared log errors of the shares above each height plus half those
of the four coast-band medians.

- **Fitting the whole curve** asked for erodibility 2.2e-6 or belts uplifting 1.9 times
  as fast, to reach Earth's land above 3 and 4 km. Earth's there is Tibet and the
  Altiplano, which the procedural forcing does not make at that size (plateau uplift
  dominates under 1 % of Aethelara's land). Faster belts would lift range A at 6 mm/yr, beyond all but
  a few of Earth's 10Be basins. Lower erodibility made the 3.2M build's 12 km cells above
  6 km grow from 2,512 to 3,583, and its fast belts steeper (below).
- **Fitting up to 2 km** with the climate pass, at erodibility 3.3e-6, kept the middle
  rates within 7 % of their old values and asked for shield uplift ×0.28, swell ×0.45
  and inherited relief ×1.3.

Channel steepness k_sn (θ = 0.45) by erosion rate in 2,215 of Earth's 10Be basins
(OCTOPUS, Copernicus GLO-90; [relief by erosion rate](../regional-maps/2026-11-11-relief-by-erosion-rate.md))
against the planet's channels draining 1,000–100,000 km² by uplift rate:

| mm/yr | Earth | v35 | Erodibility 2.2e-6 | v36 |
|---|---:|---:|---:|---:|
| Below 0.03 | 48 | 31 | 23 | 16 |
| 0.03–0.1 | 86 | 65 | 70 | 51 |
| 0.1–0.3 | 112 | 137 | 170 | 127 |
| 0.3–1 | 168 | 251 | 250 | 227 |
| 1–3 | 181 | 330 | 1,007 | 358 |

## Adopted

Planet erosion counts each edge at (spacing / 12 km)^0.11 times its length, with
spacing at most 48 km. Shields rise at 14 m/Myr instead of 50, swells at 36 instead of
80, and the inherited relief is 400 m instead of 300; ranges, hills, margins and
erodibility stay (`sphere-mesh-stream-power-v36`).

## Effects

Mountain ice at its surface, polar ice sheets left out:

| | Earth (12 km) | v35 3.2M | v36 3.2M | v36 200,000 |
|---|---:|---:|---:|---:|
| Above 0.2 km | 70.2 % | 89.6 % | 69.2 % | 70.1 % |
| Above 0.5 km | 39.5 % | 68.6 % | 38.2 % | 40.4 % |
| Above 1 km | 19.9 % | 38.4 % | 16.3 % | 18.1 % |
| Above 1.5 km | 9.5 % | 22.1 % | 7.4 % | 8.8 % |
| Above 2 km | 5.7 % | 12.5 % | 3.7 % | 4.7 % |
| Above 3 km | 3.1 % | 4.3 % | 1.5 % | 1.9 % |
| Mean | 657 m | 1,044 m | 581 m | 621 m |
| Median | 379 m | 774 m | 360 m | 379 m |
| 12 km cells above 6 / 7 km | 24 / 0 | 2,512 / 634 | 1,585 / 264 | |

- **Mesh.** Without a climate pass the mean is 602, 618 and 612 m at 50,000, 200,000
  and 800,000 nodes (517, 534 and 571 m without the length scale). With it, the
  200,000-node planet now stands 7 % higher than the 3.2M build in mean height, where it
  stood 13 % lower.
- **Coast bands** (3.2M): medians 120 / 399 / 355 / 572 m within 100, at 100–300,
  300–700 and 700–1,500 km, against Earth's 150 / 379 / 444 / 491 m.
- **Climate.** Lower land is warmer: land mean 12.6 → 15.5 °C, runoff 296 → 264 mm,
  ice sheets 4.5 → 3.5 % of land, Köppen A / B / C / D / E 19 / 30 / 24 / 16 / 12 → 23 /
  31 / 21 / 16 / 8 %. Earth's are about 19 / 30 / 13 / 25 / 13 % (Peel et al. 2007).
- **Rivers and lakes.** Hack exponent 0.540 → 0.538; lakes 461 → 498, 59 of them
  endorheic (41), covering 1.6 % of land (0.9 %). The highest point is 7,872 m (8,236).

Regional windows at the six sites of the [river-runoff report](../maps-and-app/2026-11-11-rivers-by-runoff.md)
(region 600 km, province 150 km and local map 30 km across 900 pixels; v35 against v36):

- **River ink** per 1,000 land pixels (region / province / local): range A 22 / 31 / 32 →
  29 / 37 / 36, the temperate lowland 25 / 19 / 16 → 25 / 18 / 11, the Alps-like range
  22 / 18 / 10 → 21 / 20 / 14, the dry interior 9 / 4 / 3 → 9 / 3 / 6.
- **Overlap.** Shifted twins draw river ink in the same places, 0.957–1.000 within a
  pixel (0.966–1.000). Which rivers are drawn dashed differs more on two local maps: their
  solid ink agrees at 0.64–0.70 (0.92–0.97), as more of the lower, warmer ground's
  rivers run near the dry threshold.
- **Nesting** stays 0.69–0.88 (0.67–0.91).
- **Look.** The temperate lowland is a low plain with more rivers showing; range A's lee
  basin drains across a plain where a large lake stood; the Alps-like province keeps its
  snowy, dissected mountains.

## What remains

- **Fast belts are too steep.** At 1–3 mm/yr the planet's channels are twice as steep
  as Earth's (k_sn 358 against 181), and 1,585 of its 12 km cells stand above 6 km
  where Earth has 24. With n = 1, steepness grows in proportion to uplift; Earth's
  hardly grows past 0.3 mm/yr.
- **No Tibet.** Plateau uplift dominates under 1 % of Aethelara's land; Earth's
  plateaus above 3 km cover 2.5 %.
- **Climate passes and the mesh.** With its climate pass the 200,000-node planet stands
  7 % higher than the 3.2M build, which couples its climate on 800,000 nodes; without
  the pass 200,000 and 800,000 nodes agree within 1 %.
- **Dashed rivers between overlapping local maps.** Rivers near the dry threshold are
  drawn dashed in one map and solid in the overlapping one more often than before.
- **Regional tests on a rougher parent.** On the regional tests' 20,000-node synthetic
  parent eroded with the length scale, one river junction 87 % out from a window's centre
  is traced 216 m apart by two overlapping windows (the tests allow 7.5 m), and nested
  windows' slope ratio falls to 1.29 (1.3 required). The regional tests keep the parent
  they were written for, with edge-length rivers.
- **Slowly eroding ground is smoother than Earth's** (k_sn 16 against 48 below
  0.03 mm/yr), though Earth's slow 10Be basins are sampled where there is relief.

Scripts are kept locally in `artifacts/research-notes/hypsometry/` (`earth_hyps.py`,
`planet_hyps.py`, `components.py`, `runs.py`, `variants.py`, `chi.py`,
`chi_parts.py`, `earth_paths.py`, `fit.py`, `fit3.py`, `curve.py`), not tracked in the
repository. ETOPO 2022 was downloaded for the run and deleted.

## References

- NOAA National Centers for Environmental Information (2022). ETOPO 2022 15 Arc-Second
  Global Relief Model. doi:10.25921/fd45-gt74.
- Peel, M. C., Finlayson, B. L. and McMahon, T. A. (2007). Updated world map of the
  Köppen-Geiger climate classification. Hydrology and Earth System Sciences 11,
  1633–1644.
- Tarboton, D. G., Bras, R. L. and Rodriguez-Iturbe, I. (1988). The fractal nature of
  river networks. Water Resources Research 24(8), 1317–1322.
- Codilean, A. T. and Munack, H. OCTOPUS v.2, CRN Denudation Global collection.
  University of Wollongong, doi:10.25900/g76f-0h45.
