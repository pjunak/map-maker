# Winter snow under continental highs — 2026-11-22

Catalog entry: D19 in the [decision catalog](../../decisions/climate-and-water.md).
Follows [rain follows rising air](2026-11-21-rain-follows-rising-air.md#what-remains).
Decision: [ADR-0177](../../adr/0177-winter-highs-weaken-storms-without-stopping-them.md).

## Question

Under ADR-0176 high pressure stopped mid-latitude storm rain in full at 11 hPa and dried
the air. On Earth's relief, interiors under winter continental highs got almost no rain
or snow in their cold half-year. Do Earth's winter highs stop storms? If not, what should
the climate's highs do instead?

## Method

The climate was run on Earth's 225k-node mesh against WorldClim 2.1 (1970–2000), as in
the previous report, about 25 s a run. Each run gets three scores:

- **Annual score:** the previous report's combined score (0.4 × latitude and
  coast-distance bins + 0.3 × spread + 0.3 × 16 regions).
- **Winter score:**
  - half of it is the land-weighted mean |log(model / Earth)| of median cold-half-year
    rain in latitude and coast-distance bins poleward of 30°;
  - the other half is the same |log| for twelve mid- and high-latitude regions;
  - each field is normalised by its land-mean annual rain, with a floor of 30 mm a year.
- **Shadow term:** the mean |log| of the windward/lee rain ratios of six mid-latitude
  ranges, as before.

Two more measures are reported alongside:

- **Dry winters:** the share of land at 40–70°N that gets under 30 mm in its cold half-year
  (October–March in the north).
- **Region rain:** median cold-half-year rain in mm per half-year. Annual region figures
  are scaled to Earth's land-mean rain.

Earth's sea-level pressure is the NCEP/NCAR Reanalysis 1 long-term mean for 1991–2020,
averaged onto the mesh for each half-year in the previous item (`obs-winds-225000.npz`;
the downloads were deleted then). Ground above 800 m is masked where pressures are
compared, because reduction to sea level is unreliable there.

## Earth's winter highs do not stop storms

The table bins Earth's lowland at 40–70°N, below 800 m, by NCEP sea-level pressure from
October to March, measured from the global mean. Rain is WorldClim's median for the
cold half-year.

| Pressure (hPa) | Nodes | Cold-half rain (mm) | Coast distance (km) | Under 30 mm |
|---|---:|---:|---:|---:|
| −5 to 0 | 1,502 | 222 | 76 | 0 % |
| 0 to 3 | 1,810 | 239 | 150 | 0 % |
| 3 to 6 | 3,907 | 199 | 311 | 0 % |
| 6 to 9 | 3,928 | 191 | 482 | 0 % |
| 9 to 12 | 1,906 | 107 | 706 | 1 % |
| 12 to 15 | 1,075 | 103 | 848 | 6 % |
| 15 to 30 | 426 | 107 | 1,089 | 0 % |

- Under highs of 9 hPa or more, winter rain is about half that under weaker ones.
- It never stops, even under the core of the Siberian high.
- Part of the fall comes with distance from the sea, which grows with the pressure.

The climate's winter pressure was compared with NCEP's as departures from each
latitude's mean, from October to March:

| Band | Earth sd (hPa) | Model sd (hPa) | Correlation | Model on Earth slope |
|---|---:|---:|---:|---:|
| Land 35–50°N | 4.2 | 8.0 | 0.69 | 1.31 |
| Land 50–70°N | 5.2 | 11.2 | 0.84 | 1.82 |
| Sea 35–50°N | 3.9 | 3.6 | 0.73 | 0.68 |
| Sea 50–70°N | 4.0 | 4.4 | 0.69 | 0.77 |

- The winter highs over land sit in the right places relative to the oceans, but are
  about twice as strong as Earth's.
- Their core lies over 55–70°N. Earth's lies over Mongolia, about 48°N.
- The zonal mean is too low: the climate's belts put a winter trough of −7 hPa at 50°N,
  where Earth's zonal mean is +4 hPa.

A direct fit of the pressure constants to NCEP's pressure removed the summer heat lows
that place the monsoons, so the pressure field was left as ADR-0176 fitted it.

## Trials

Rows are single changes to the ADR-0176 climate unless stated.

| Change | Annual | Winter | Dry winters | Shadows | W Siberia | Mongolia | US Plains | Congo (annual) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Earth | – | – | 6.1 % | – | 182 | 17 | 123 | 1,708 |
| ADR-0176 | 0.290 | 0.873 | 32.5 % | 0.711 | 0 | 0 | 0 | 885 |
| Storms stopped at 20 hPa | 0.287 | 0.538 | 12.4 % | – | 16 | 58 | 79 | 860 |
| Storms stopped at 40 hPa | 0.290 | 0.449 | 4.7 % | 0.777 | 38 | 115 | 136 | 841 |
| **… and drying 0.003 (adopted)** | **0.289** | **0.478** | **7.1 %** | **0.739** | **31** | **99** | **120** | **747** |
| … and drying 0.004 | 0.291 | 0.507 | 8.7 % | 0.708 | 27 | 88 | 107 | 686 |
| No storm stop, drying 0.004, fitted storm constants | 0.293 | 0.462 | 2.4 % | 0.727 | 46 | 145 | 166 | 646 |
| Cold highs at half strength (1.8 hPa/°C) | 0.284 | 0.478 | 4.8 % | 0.791 | 45 | 129 | 133 | 841 |
| Land highs count half for storms and drying | 0.282 | 0.486 | 4.9 % | 0.781 | 44 | 129 | 126 | 884 |
| Land highs not counted | 0.299 | 0.542 | 0.0 % | 0.824 | 125 | 291 | 282 | 879 |
| Belts fixed poleward of 30° | 0.331 | 1.076 | 37.4 % | 0.702 | 1 | 0 | 0 | 913 |

- **Every change that lets storms through under highs mends the winters by a similar
  amount** (winter score 0.45–0.54). None moves the core of the high. In all of them
  Siberia stays too dry and Mongolia and north-east China get too wet.
- **Stronger drying** keeps rain shadows and subtropical deserts, but dries the Congo.
  The adopted 0.003 sits between 0.0019 and 0.004.
- **Weaker cold highs and half-counted land highs** score slightly better annually but
  weaken rain shadows (0.79 and 0.78, the Sierra Nevada's ratio falling to 1.1) and wet
  Central Asia's winters further (Mongolia 129 mm, Kazakh steppe 275). Each also adds a
  constant to the pressure or ascent rule. The adopted change keeps ADR-0176's
  pressure field and changes only how high pressure acts on storms, which is what
  Earth's winter rain under its highs measures.
- **Belts that stay put poleward of 30°**, as Earth's subpolar troughs do, keep the
  winter subtropical highs at 30°. The eastern United States loses most of its winter
  rain (35 mm), India and southern China dry (760 and 1,047 mm), and the annual score
  worsens to 0.331.

Two Powell fits of nine constants (230 and 167 runs, winter weight 0.3 and 0.6, shadow
weight 0.3) set the storm stop at 40 hPa, its upper bound. With winter weight 0.3 they
set drying at 0.004, storm moisture reach at 12,000 km (both bounds), the storm table at
1.09 times and rain per hPa at 0.10. That scored 0.289 annual, 0.488 winter and 0.719 for
shadows. The four structural constants (cold-high strength, land-high share and the belt
shift at 30° and 60°) started at their bounds, and the fits never moved them. They were
tried by hand instead, as the table shows. The two-constant change scores about the
same as the fit (0.654 against 0.651 on the fit's objective), so the other fitted
constants were left as they were.

## The adopted climate on Earth

Median cold-half-year rain (mm) by latitude on land, north of the equator:

| Latitude | Earth | ADR-0176 | Adopted | Earth under 25 mm | ADR-0176 under 25 mm | Adopted under 25 mm |
|---|---:|---:|---:|---:|---:|---:|
| 30–40°N | 146 | 60 | 123 | 11 % | 37 % | 0 % |
| 40–50°N | 147 | 168 | 246 | 13 % | 29 % | 0 % |
| 50–60°N | 179 | 116 | 155 | 0 % | 32 % | 0 % |
| 60–70°N | 126 | 90 | 95 | 0 % | 31 % | 14 % |

Cold-half-year rain by region (mm):

| Region | Earth | ADR-0176 | Adopted |
|---|---:|---:|---:|
| Eastern Europe | 240 | 299 | 297 |
| Russia 55°N | 228 | 84 | 122 |
| Western Siberia | 182 | 0 | 31 |
| Eastern Siberia | 90 | 4 | 38 |
| Mongolia | 17 | 0 | 99 |
| North-east China | 57 | 183 | 233 |
| Kazakh steppe | 86 | 100 | 195 |
| Interior Canada | 130 | 86 | 132 |
| US Plains | 123 | 0 | 120 |
| Eastern US | 531 | 125 | 167 |
| Interior Alaska | 107 | 126 | 126 |
| Argentina 30–40°S | 167 | 69 | 146 |

Annual rain by region (mm, scaled to Earth's land mean):

| Region | Earth | ADR-0176 | Adopted |
|---|---:|---:|---:|
| Sahara | 25 | 135 | 131 |
| Arabia | 101 | 184 | 201 |
| Kazakh steppe | 156 | 418 | 506 |
| Gobi | 112 | 226 | 298 |
| India | 1,042 | 979 | 985 |
| Sahel | 538 | 836 | 821 |
| Southern China | 1,525 | 1,280 | 1,252 |
| Inland Australia | 263 | 158 | 166 |
| Western Europe | 795 | 706 | 752 |
| Western Siberia | 508 | 281 | 303 |
| Western Amazon | 2,503 | 1,671 | 1,653 |
| Congo | 1,708 | 885 | 747 |

Windward/lee rain ratios on the 225k mesh, then after downscaling to 3.6M nodes
(ADR-0125):

| Range | Earth | ADR-0176 (225k) | Adopted (225k) | ADR-0176 (3.6M) | Adopted (3.6M) |
|---|---:|---:|---:|---:|---:|
| Cascades 44–49°N | 4.5 (4.8) | 1.80 | 1.79 | 1.6 | 1.7 |
| Sierra Nevada 36–40°N | 2.7 (3.0) | 1.30 | 1.44 | 1.4 | 1.4 |
| Rockies 45–52°N | 1.7 (1.8) | 1.62 | 1.37 | 1.7 | 1.4 |
| Patagonia 40–50°S | 10.8 (10.7) | 1.54 | 1.52 | 1.5 | 1.5 |
| Norway 59–64°N | 2.4 (2.7) | 1.66 | 1.54 | 1.6 | 1.5 |
| Southern Alps 42–46°S | 1.5 (1.3) | 1.23 | 1.23 | 1.2 | 1.2 |
| Western Ghats 10–18°N | – (3.6) | – | – | 3.8 | 3.8 |

Earth's ratio is given on the 225k mesh, with the 3.6M mesh in brackets. Only the
Rockies lose much of their shadow (1.7 to 1.4 after downscaling).

A synthetic high-latitude continent (40–70°N, 120° wide, `test_planet.py`) builds an
18 hPa winter high. Its interior now gets 30 % of its west coast's winter rain, against
0.3 % before.

## Aethelara

The climate was run on Aethelara's 200k climate mesh with the v52 relief of both seeds:

| Seed | Dry winters at 40–70°, ADR-0176 | Adopted | Cold-half rain >1,000 km inland at 50–60° | Land under 250 mm a year |
|---|---:|---:|---:|---:|
| 20261006 | 33.7 % | 8.6 % | 0 → 40 mm | 22.9 → 21.2 % |
| 1337 | 34.7 % | 8.6 % | 1 → 46 mm | 21.6 → 20.2 % |

The 3.2M builds (`planet-climate-v13`, `sphere-mesh-stream-power-v54`) against the
ADR-0176 builds:

| Build | Seed 20261006, ADR-0176 | Adopted | Seed 1337, ADR-0176 | Adopted |
|---|---:|---:|---:|---:|
| Land at 40–70° under 30 mm in its cold half-year | 33.8 % | 8.6 % | 34.7 % | 8.5 % |
| Cold-half rain >1,000 km inland at 50–60° (mm) | 1 | 39 | 1 | 43 |
| Median rain at 20–30° (mm) | 233 | 240 | 269 | 273 |
| Median rain at 50–60°S (mm) | 421 | 473 | 443 | 496 |
| Land under 250 mm a year | 21.1 % | 19.7 % | 19.9 % | 18.6 % |
| Köppen B (dry) share of land | 36.5 % | 33.9 % | 35.3 % | 32.6 % |
| Mean runoff on land (mm) | 263 | 258 | 251 | 247 |
| Rivers over 5,000 / 10,000 m³/s | 25 / 4 | 26 / 4 | 23 / 7 | 23 / 7 |
| Water through basins over 0.1 M km² | 46 % | 47 % | 50 % | 50 % |
| Ice-free land: median height, above 1 km | 394 m, 16.0 % | 393 m, 16.2 % | 326 m, 10.4 % | 326 m, 10.5 % |

Dry climates come closer to Earth's share (about 30 %; Peel et al. 2007). Rivers and
heights hold.

## What remains

- **The winter high sits too far north.** Its core lies over 55–70° instead of about
  48°N, where Earth's Siberian high stands over Mongolia. Western and eastern Siberia
  get a sixth and two fifths of Earth's winter rain. Mongolia, north-east China and the
  Kazakh steppe get two to six times theirs.
  - Poleward of the 30–45° blend, the prevailing belts blow polar easterlies over Siberia
    in winter (3.3 m/s from the east). Earth's surface winds there are weak
    south-westerlies (NCEP 10 m), which bring Atlantic air.
  - The storm belt peaks 55° from the thermal equator, at 47°N in northern winter. That
    puts it over Mongolia and north-east China, where Earth's winter is dry under the
    Siberian high.
- **The winter trough at 40–60°N is too deep and too far south** (−7 hPa at 50°N against
  Earth's +4), and Europe and the Mediterranean are too wet in winter under it.
- **The Congo** dries further (747 mm against 1,708).
- **Mid-latitude rain shadows** stay much weaker than Earth's.

Scripts are kept locally in `artifacts/research-notes/winter-rain/`, not tracked in the
repository:

- `diag.py` prints winter rain and pressure by region;
- `slpcmp.py` compares the climate's pressure with NCEP's;
- `maps.py` draws both;
- `pfit.py` fits the pressure constants to NCEP's;
- `winter.py` scores a run, with hooks for the structural trials;
- `fit_winter.py` is the nine-constant fit (`fitw3.log`, `fitw6.log`);
- `aeth_winter.py` runs the climate on Aethelara's climate mesh.
