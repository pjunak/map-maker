# Orographic rain below the moisture mesh — 2026-11-10

Decision: [ADR-0125](../../adr/0125-orographic-rain-below-the-moisture-mesh.md).
Catalog entries: D19 and D20 in the [decision catalog](../../decisions/climate-and-water.md).
Follows the plan's "regional lakes and climate" item: regional maps colour
vegetation, snow and ponds by the planet's precipitation, sampled at each pixel
and lapse-corrected only in temperature.

## Question

Moisture is carried on at most 200,000 nodes (48 km apart on Aethelara) and
interpolated to the 3.2 million-node relief mesh (12 km) and on to every regional
pixel. Does precipitation below the moisture mesh follow relief as Earth's does,
and if not, which model supplies it, and at which level?

## Method

- **Earth.** CHELSA V2.1 annual precipitation for 1981–2010 at 30″ (Karger et
  al.), read by HTTP range requests, and Copernicus GLO-90 relief averaged to the
  same grid, at twelve ranges: Hawaii, the Southern Alps, the Cascades, the
  Western Ghats, western Norway, Patagonia, the Sierra Nevada, central Nepal, the
  Alps, Taiwan, the central Peruvian Andes and the Alborz. Windows are ±3° (±1.2°
  at Hawaii, ±1.8° at Taiwan, ±2.5° in Norway and the Alborz); statistics use land
  at least 60 km inside them.
- **Aethelara.** `planet-3200k-v32` sampled on a 1/60° grid, ±3° about the
  highest ground of seven latitude belts and the volcano and basin-front sites.
- **Measures.** Log-precipitation rms in Gaussian bands (1–2.5, 2.5–6, 6–12,
  12–25 and 25–50 km); and the correlation of the log-precipitation anomaly
  below a Gaussian of *s* km (25, 50 or 100) with the same anomaly of a model's
  response to the relief.
- **Model.** The linear theory of orographic precipitation (Smith and Barstad
  2004), solved by FFT with rain-bearing flow of 10 m/s. Its gain β enters as
  log(max(0.1, 1 + β w)), w being the condensation-weighted ascent (m/s); β is
  fitted by least squares on each window.

## Earth's rain follows its ranges; Aethelara's does not

Log-precipitation rms by band, min / median / max over the windows:

| Band | 1–2.5 km | 2.5–6 km | 6–12 km | 12–25 km | 25–50 km |
|---|---:|---:|---:|---:|---:|
| Earth, 12 ranges | 0.010 / 0.028 / 0.055 | 0.024 / 0.054 / 0.077 | 0.036 / 0.056 / 0.087 | 0.065 / 0.092 / 0.170 | 0.088 / 0.157 / 0.220 |
| Aethelara v32, 9 ranges | 0.001 / 0.007 / 0.009 | 0.003 / 0.017 / 0.027 | 0.007 / 0.036 / 0.058 | 0.015 / 0.088 / 0.141 | 0.020 / 0.131 / 0.227 |

- Below 50 km Aethelara's precipitation varies nearly as much as Earth's, mostly
  through the moisture mesh's interpolated gradients. Below 6 km both vary by
  1–8 %.
- At the known rain-bearing wind, the linear theory's response correlates with
  Earth's anomaly below 50 km at 0.29–0.78 at eleven ranges and −0.06 at Taiwan,
  whose rain comes from several directions (median 0.52).
- At the planet's own mean wind, Aethelara's correlates at −0.46 to 0.58 (median
  0.19); below 100 km at −0.45 to 0.66 (median 0.25), against Earth's 0.48–0.80
  at six ranges at the best direction. Rain shadows of ranges narrower than a few
  moisture-mesh spacings are missing.

## The model

The best direction for each Earth window was searched in 15° steps, with relief
smoothed by a 6 km Gaussian as a 12 km mesh holds it:

| Linear theory, 12 Earth ranges, anomaly below 25 km | Mean r | Median β (s/m) |
|---|---:|---:|
| Delay 1,500 s; moist stability 0.003 / 0.005 / 0.008 s⁻¹ | 0.49 / 0.44 / 0.39 | 2.0 / 2.2 / 2.8 |
| Delay 2,000 s; moist stability 0.003 / 0.005 / 0.008 s⁻¹ | **0.52** / 0.49 / 0.45 | **2.8** / 3.4 / 4.0 |
| Delay 3,000 s; moist stability 0.003 / 0.005 s⁻¹ | 0.52 / 0.52 | 4.5 / 5.3 |

- **Airflow term.** On unsmoothed relief (2,000 s, 0.005 s⁻¹) the mean correlation
  fell from 0.57 to 0.52 without it, at eight of twelve ranges, and the
  best-fitting winds turned away from the known ones at the Ghats (from 315°) and
  the Alborz (from 120°).
- **Adopted:** 2,000 s delays, moist stability 0.003 s⁻¹, β = 2.8 s/m, the
  2,500 m moisture scale height the climate already uses. With the known winds
  and that β, the model removes 8–47 % of the anomaly's variance below 25 km at
  eight ranges (the Sierra Nevada 42 %, the Cascades 30 %, Nepal, the Ghats and
  the Southern Alps 22–23 %). It overshoots at Hawaii, where 4 km volcanoes turn
  the trades round rather than over them (Nh/U > 1, outside linear theory), at
  Taiwan, and in the Alborz.
- **Relief finer than 12 km** adds little: at the best direction the mean
  correlation is 0.56 on unsmoothed relief and 0.48 on relief smoothed as a
  12 km mesh, and the delays smear rain over 20–40 km downwind.

## On the planet

The theory needs a uniform wind over a grid, so it runs on azimuthal-equidistant
patches 600 km apart, each 1,600 km across at the relief mesh's spacing with the
mean seasonal wind within 300 km of its centre, blended with Wendland weights. Its
factor on precipitation is divided by its own land mean in a Gaussian of one
moisture-mesh spacing. With half that spacing, 98 % of land took factors of
0.91–1.07 (0.85–1.13 with the full spacing); the moisture mesh's own rain does
not follow relief below several of its spacings. Each half-year takes its own
wind belts; the gain scales with the belt's speed against full strength
(steadiness), so belt edges give weak shadows.

A synthetic 2.5 km range 70 km wide in full westerlies, under a 110 km moisture
mesh: +14 % on its windward flank, −19 % in its lee, recovering within 120 km;
flat land 600 km away is unchanged.

| `planet-3200k-v32` → `v33`, anomaly r at the mean wind, below 25 / 50 / 100 km | Wind | Before | After |
|---|---|---:|---:|
| Steepest range (A), 130.0° W 1.9° S | from 92°, 6.8 m/s | 0.23 / 0.43 / 0.54 | 0.67 / 0.77 / 0.78 |
| Tropical range, 130.3° W 10.3° N | from 87°, 6.0 m/s | 0.36 / 0.58 / 0.66 | 0.73 / 0.82 / 0.83 |
| Highest northern range, 69.5° E 20.8° N | from 85°, 3.5 m/s | 0.09 / 0.25 / 0.37 | 0.51 / 0.61 / 0.64 |
| Southern range, 33.5° E 39.2° S | from 282°, 3.8 m/s | −0.01 / 0.19 / 0.41 | 0.11 / 0.28 / 0.47 |
| Mid-latitude range, 65.4° E 40.9° N | from 257°, 2.4 m/s | 0.13 / 0.13 / 0.14 | 0.24 / 0.24 / 0.23 |
| Southern subtropical range, 105.9° W 21.4° S | from 97°, 3.3 m/s | 0.36 / 0.29 / 0.25 | 0.39 / 0.33 / 0.28 |
| Volcano (V), 117.1° W 22.2° N | from 83°, 3.0 m/s | −0.02 / −0.10 / −0.18 | 0.03 / −0.04 / −0.12 |
| Basin front (B), 56.9° E 30.7° N | from 64°, 1.2 m/s | −0.04 / −0.01 / 0.06 | 0.12 / 0.08 / 0.13 |

- Where the trades blow steadily, Aethelara's rain now follows its ranges as
  Earth's does: the steepest and tropical ranges keep their wet windward flanks,
  and their crests and lees dry over 20–60 km.
- Where winds are weak or turn with the seasons, little changes: the test uses
  the annual mean wind, which there is a small residue of opposite seasons.
- Coupled erosion sees the new runoff: land relief moved by 70 m RMS (98 % within
  ±200 m). Köppen groups moved by less than one point: arid B 26.8 → 27.5 %,
  tropical A 20.6 → 20.3 %, temperate C 25.2 → 24.8 %.
- The factors take 20 s on 3.2 million nodes; the build took as long as before.

## Regional maps

Regional maps take the planet's precipitation at each pixel, so every level
draws the new contrast and nested maps share it. Region maps (level 1, 200 km
radius) of `v32` and `v33`, each from its own build's tiles:

- **Tropical range** (130.3° W 10.3° N, trades from the east): the forest edge
  moved from the lee valleys up to the crest, the lee flank turned to dry grass
  and rock, and the windward foothills grew greener.
- **Steepest range** (130.0° W 1.9° S): the lee forest narrowed to a strip below
  the crest, a dry patch opened at the range's northern end, and the windward
  flank stayed in closed forest.
- Rivers moved where coupled erosion changed the relief.

## Disposition

Adopted as ADR-0125 (`planet-climate-v8`, `sphere-mesh-stream-power-v33`).
Regional levels take the planet's precipitation unchanged. Scripts and figures
are kept locally in `artifacts/research-notes/regional-climate/` (`earth_data.py`,
`earth_bands.py`, `known_wind.py`, `planet_bands.py`, `compare_builds.py`), not
tracked in the repository; the CHELSA and Copernicus windows are small and were
read remotely.

## References

- Smith, R. B. and Barstad, I. (2004). A linear theory of orographic
  precipitation. *Journal of the Atmospheric Sciences* 61, 1377–1391.
- Karger, D. N. et al. (2017). Climatologies at high resolution for the earth's
  land surface areas. *Scientific Data* 4, 170122 (CHELSA; V2.1 used).
- Copernicus DEM GLO-90 (European Space Agency).
