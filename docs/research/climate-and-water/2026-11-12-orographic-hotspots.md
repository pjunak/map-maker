# Orographic hotspots — 2026-11-12

Catalog entry: D19 in the [decision catalog](../../decisions/climate-and-water.md).
Follows [climate passes that settle](2026-11-12-climate-passes-that-settle.md#what-remains).
Decision: [ADR-0139](../../adr/0139-moist-air-flows-round-high-ground.md).

## Question

Range A's local map on Aethelara ran off 13.8 m a year, more than Earth's wettest
places receive as rain (about 12 m at Mawsynram and Lloró), and maps drew a dense web
of streams there. How wet are Earth's wettest places at the planet's scales, how wet
are Aethelara's, and what makes the difference?

## Earth's wettest ground

WorldClim 2.1 annual precipitation (1970–2000, 5′, about 9 km; Fick and Hijmans 2017)
with its mean elevation, land north of 60° S (mean 802 mm). Land-area-weighted means
over equal-area cells; share of land wetter than each amount:

| Scale | > 2 m | > 3 m | > 4 m | > 5 m | > 6 m | > 8 m | Wettest |
|---|---:|---:|---:|---:|---:|---:|---:|
| 9 km pixels | 8.2 % | 1.9 % | 0.26 % | 0.061 % | 0.020 % | 0 | 8.1 m |
| 30 km | 8.2 % | 1.9 % | 0.25 % | 0.056 % | 0.018 % | 0 | 7.1 m |
| 100 km | 8.2 % | 1.8 % | 0.22 % | 0.032 % | 0.002 % | 0 | 6.2 m |
| 300 km | 8.5 % | 1.6 % | 0.04 % | 0.001 % | 0 | 0 | 6.1 m |

The wettest 30 km cells lie in the Chocó (7.1 m) and on the Khasi Hills (6.5 m);
a one-pixel reading of 11.2 m on Clipperton Island is left out. Interpolated from
gauges, WorldClim smooths the very wettest spots: gauges there record 10–13 m, so
Earth's wettest 30 km may reach 8–10 m. CHELSA 2.1 (Karger et al. 2017), which models
orographic rain from winds and stores at most 6.55 m, gives the same order at twelve
ranges: the wettest 30 km reach 6.0–6.1 m in the Western Ghats, the Peruvian Andes
and Patagonia, and the wettest 100 km 5.1–5.6 m.

Earth's wettest ground is low. The wettest 1 % of tropical land lies at a median
136 m (10–90 %: 17–799 m), the wettest 0.1 % at 84 m; between 25 and 55° the wettest
1 % lies at 300 m (49–1,082 m). Tropical land 4–5 km high gets 546 mm on average, and
only 1 % of it more than 1.2 m.

## Aethelara's wettest ground

The 3.2M v34 build, the same cells (radius 6,000 km), land mean 800 mm:

| Scale | > 2 m | > 3 m | > 4 m | > 5 m | > 6 m | > 8 m | Wettest |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12 km nodes | 8.8 % | 3.6 % | 1.6 % | 0.81 % | 0.48 % | 0.19 % | 24.2 m |
| 30 km | 8.9 % | 3.5 % | 1.5 % | 0.77 % | 0.45 % | 0.16 % | 21.3 m |
| 100 km | 8.8 % | 3.1 % | 1.1 % | 0.47 % | 0.24 % | 0.08 % | 13.1 m |
| 300 km | 8.6 % | 1.8 % | 0.33 % | 0.12 % | 0.09 % | 0 | 6.4 m |

Land wetter than 2 m is Earth's share, but over 5 m it is 14 times Earth's at 30 km,
and the wettest 30 km get three times Earth's. These are high: the wettest 1 % of
tropical land lies at a median 2,141 m, the wettest 0.1 % at 4,227 m, and tropical land
4–5 km high gets 2,027 mm on average (1 % of it more than 14 m), up to 24 m. The wettest 30 km cells lie on an
equatorial range 100–170 km inland under steady trades, 2.4–5.6 km high, many of them
below freezing.

## Where the extremes come from

The climate's moisture is carried on a 200,000-node mesh (48 km apart) and downscaled.
Re-running that transport on the 200,000-node Aethelara and recording each kind of
rain:

- **Summits rain out the whole column's surplus.** Air carried from the lowland to a
  node 2–4 km higher arrives holding 1.3–2.0 times what air at the node's temperature
  holds, and all the surplus rains there: supersaturation makes 67–97 % of the rain at
  the wettest nodes, 80 % of the rain above 4 km and 6 % below 500 m. On Earth most of
  the low-level air does not rise over high ground: with a buoyancy frequency N about
  0.01 s⁻¹ and wind U, flow rises over a barrier only about U/N high and the rest goes
  round it (Smith 1979). The moist low-level air rains on the lower windward slopes,
  and the air that crosses the crest comes from higher up and holds less water, so
  Earth's tropical summits are dry (Houze 2012).
- **Coasts take patchy currents.** A boundary current's side of the basin is read from
  the direction of the nearest coast at each node, so bays, headlands and islands flip
  it: 8.3 % of neighbouring coastal lowland nodes between 8 and 50° differ by more
  than 3 °C (up to 8.8 °C). Warm sea air crossing a node a cold current has cooled
  rains out its surplus there, so flat coastal land 20–30 km inland, under 500 m high,
  got 8.7–10.1 m a year.

## Changes tried

On the 200,000-node Aethelara (its own relief, which has less land above 2 km),
against WorldClim averaged over 48 km cells. Mean rain (mm) on tropical land by
height, the median height of the wettest 1 % (tropics, 25–55°), and the share of land
over 3 and 5 m at the nodes and in 100 km cells:

| Variant | Tropics 0–0.5 / 0.5–1 / 1–2 / 2–3 / >3 km | Wettest 1 % at | > 3 / 5 m, nodes | > 3 / 5 m, 100 km | Wettest 100 km |
|---|---|---|---|---|---:|
| Earth, 48 km cells | 1,347 / 1,009 / 1,009 / 1,037 / 523 | 212 / 317 m | 1.86 / 0.052 % | 1.76 / 0.037 % | 6.2 m |
| v34 | 1,166 / 855 / 728 / 1,281 / 2,934 | 1,156 / 731 m | 2.74 / 0.558 % | 2.26 / 0.328 % | 11.7 m |
| Currents over 300 km | 1,167 / 870 / 749 / 1,321 / 3,018 | 1,313 / 1,334 m | 2.46 / 0.448 % | 2.08 / 0.283 % | 11.8 m |
| and lifted 3.3 km | 1,171 / 872 / 752 / 1,325 / 2,544 | 1,251 / 1,275 m | 2.42 / 0.426 % | 2.03 / 0.266 % | 11.8 m |
| and lifted 1.5 km | 1,196 / 892 / 756 / 945 / 1,401 | 875 / 1,019 m | 2.27 / 0.316 % | 1.96 / 0.180 % | 10.0 m |
| and lifted 1 km | 1,220 / 913 / 700 / 759 / 1,114 | 663 / 882 m | 2.21 / 0.261 % | 1.89 / 0.077 % | 8.8 m |
| **and lifted 700 m** | 1,251 / 917 / 640 / 663 / 949 | 484 / 766 m | 2.11 / 0.146 % | 1.74 / 0.037 % | 7.9 m |
| lifted 700 m, uplift rain × 0.6 | 1,244 / 911 / 657 / 695 / 1,064 | 570 / 794 m | 1.63 / 0.074 % | 1.40 / 0.015 % | 6.5 m |
| lifted 1 km, uplift rain × 0.6 | 1,213 / 905 / 710 / 800 / 1,285 | 814 / 903 m | 1.76 / 0.172 % | 1.48 / 0.038 % | 7.3 m |

"Lifted h" lets only the share min(1, h/z) of the air over a node z high rise over
it: that share of the supersaturation and of the upslope lift's rain falls there, and
the rest of the surplus leaves the column without raining. Blocking only the
supersaturation (with the local belt wind for U and currents over 300 km) leaves
0.24 % of nodes over 5 m. Mean rain by height is not a target in itself, since it depends on where a world's high ground
lies (Earth's is mostly dry interior plateaus), but tropical summits wetter than its
lowlands are not Earth's.

Lifting 700 m, the 7 m/s wind of the climate settings over N = 0.01 s⁻¹, matches
Earth's share of land over 3 and 5 m in 100 km cells and puts the wettest 100 km at
7.9 m; it keeps the rain the upslope lift gives below that height. Land runoff falls
from 277 to 254 mm and arid land from 33 to 30 %.

## The 3.2M Aethelara

`planet-climate-v9`, `sphere-mesh-stream-power-v35`, the v34 build's settings:

| | Earth | v34 | v35 |
|---|---:|---:|---:|
| Land over 3 m, 30 km cells | 1.9 % | 3.5 % | 3.0 % |
| Land over 5 m, 30 km cells | 0.056 % | 0.77 % | 0.26 % |
| Land over 5 m, 100 km cells | 0.032 % | 0.47 % | 0.098 % |
| Wettest node or pixel | 8.1 m | 24.2 m | 10.4 m |
| Wettest 30 km | 7.1 m | 21.3 m | 9.2 m |
| Wettest 100 km | 6.2 m | 13.1 m | 6.9 m |
| Wettest 1 % of tropical land lies at | 136 m | 2,141 m | 676 m |
| Wettest 0.1 % of tropical land lies at | 84 m | 4,227 m | 936 m |
| Wettest 1 % of land at 25–55° lies at | 300 m | 1,587 m | 1,002 m |
| Tropical land 4–5 km high, mean rain | 546 mm | 2,027 mm | 754 mm |
| Range A's local map, runoff | | 13.8 m | 2.9 m |
| Land runoff | | 327 mm | 295 mm |
| Arid land (Köppen B) | about 30 % | 34 % | 30 % |
| Ice sheets, share of land | | 5.7 % | 4.5 % |
| Land above 1 / 2 / 3 km | 29 / 11 / 5 % | 38.5 / 12.0 / 3.8 % | 38.7 / 12.7 / 4.3 % |
| Highest point | 8,849 m | 7,793 m | 8,236 m |

- **The wettest ground moves down to windward slopes.** The wettest 30 km cells lie
  0.4–1.5 km high, most of them 30–190 km inland, on equatorial coasts under the
  trades, as the Chocó, the Khasi Hills and Mount Cameroon's foot do on Earth, and
  get 7.4–9.2 m. Within 400 km of range A, ground above 5 km gets 1.9 m on average
  (7.1 m before, at most 5.7 m instead of 14.1 m), and ground below 1 km 1.6 m (1.5 m).
- **The share of land over 5 m** is still 4.7 times WorldClim's in 30 km cells and 3
  times in 100 km cells, where on the 200,000-node planet it matched in 100 km cells:
  the 3.2M relief, averaged onto the moisture mesh, stands higher, and downscaling adds
  the windward contrast of finer ranges. WorldClim smooths Earth's wettest spots, so
  part of the gap is the reference's.
- **Coasts.** Neighbouring coastal lowland nodes no longer differ by more than 3 °C
  (8.3 % did on the 200,000-node mesh, up to 8.8 °C), and the flat coastal land that
  got 8.7–10.1 m there gets 1.0–4.8 m.
- **Heights** change little. High ground that ran off less now erodes a little less
  under the runoff weights' fourth root: land above 3 km grows from 3.8 to 4.3 % and
  the highest point rises to 8,236 m. Within 150 km of the Alps-like range the
  ground stands 5.2 km high on average (4.9 km) and gets 0.3 m a year instead of
  1.7 m, and the ice on it thins from 4.3 to 1.3 km on average.

## Regional maps

The 24 windows of the [climate passes report](2026-11-12-climate-passes-that-settle.md#regional-maps)
(six sites, region 600 km, province 150 km and local 30 km at 900 pixels, and shifted
twins), tiles made afresh. River ink per 1,000 land pixels, region / province / local:

| Site | In full, v34 | In full, v35 | Dashed, v34 | Dashed, v35 |
|---|---|---|---|---|
| Dry interior | 11.8 / 5.0 / 2.4 | 8.9 / 3.6 / 2.5 | 7.7 / 11.0 / 8.2 | 8.2 / 11.0 / 8.4 |
| Volcano (dry) | 3.0 / 0 / 0 | 1.3 / 0 / 0 | 9.0 / 10.7 / 5.3 | 9.4 / 10.4 / 5.3 |
| Temperate lowland | 22.6 / 13.9 / 10.7 | 24.9 / 18.5 / 15.5 | 1.9 / 4.4 / 3.3 | 0.5 / 2.7 / 1.2 |
| Basin plain | 24.0 / 33.4 / 18.1 | 16.7 / 20.2 / 9.2 | 1.3 / 0.3 / 3.8 | 1.6 / 1.9 / 5.0 |
| Range A (wet) | 31.5 / 42.6 / 57.3 | 22.3 / 30.9 / 31.8 | 2.4 / 1.6 / 0 | 2.4 / 1.7 / 0 |
| Alps-like range | 13.4 / 0.1 / 2.6 | 21.5 / 18.2 / 10.0 | 0.5 / 0 / 0 | 0.4 / 0.5 / 1.5 |

- **Range A's local map** draws a little over half its former streams in full: its
  disc runs off 2.9 m a year instead of 13.8.
- **The Alps-like range** was a smooth ice sheet on its province map. Getting a fifth
  of its former snow, its ice thins to 1.3 km and the map draws snowy, dissected
  mountains with rivers and lakes.
- **Overlapping maps** draw all river ink in the same places (within two pixels,
  0.966–1.000); rivers in full agree 0.92–1.00 (the basin plain's local twins
  0.92 and 0.92, against 0.94 and 0.58 on v34).
- **Nesting** of rivers in full moves within 0.67–0.91.

## What remains

- **Hypsometry.** The 3.2M Aethelara puts 38.7 % of its land above 1 km against
  Earth's 29 %, and the 200,000-node planet stands lower than it (9.2 against 12.7 %
  of land above 2 km).
- **The wettest tail.** Land over 5 m a year is still three to five times WorldClim's
  share at 30 and 100 km on the 3.2M build; a reference that keeps Earth's wettest
  spots (satellite rain, gauges) would show how much of that is WorldClim's smoothing.
- **Blocking reads absolute height.** A high plateau's own weather systems also lose
  a share of their supersaturation, which keeps plateaus dry as Earth's are but has
  not been checked against plateau rain on Earth.

Scripts are kept locally in `artifacts/research-notes/hotspots/` (`cells.py`,
`planet_extremes.py`, `earth_extremes.py`, `elev_profile.py`, `metrics.py`, `diag.py`,
`variants.py`), not tracked in the repository. WorldClim 2.1 5′ annual precipitation
and elevation (`wc2.1_5m_bio.zip`, 180 MB, and `wc2.1_5m_elev.zip`, 5 MB, from
geodata.ucdavis.edu) were deleted after measuring.

## References

- Fick, S. E. and Hijmans, R. J. (2017). WorldClim 2: new 1-km spatial resolution
  climate surfaces for global land areas. International Journal of Climatology 37,
  4302–4315.
- Houze, R. A. (2012). Orographic effects on precipitating clouds. Reviews of
  Geophysics 50, RG1001.
- Karger, D. N. et al. (2017). Climatologies at high resolution for the earth's land
  surface areas. Scientific Data 4, 170122.
- Smith, R. B. (1979). The influence of mountains on the atmosphere. Advances in
  Geophysics 21, 87–230.
