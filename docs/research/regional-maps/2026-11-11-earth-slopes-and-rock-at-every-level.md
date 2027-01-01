# Earth's slopes and rock at every regional level — 2026-11-11

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [region relief report](2026-11-11-region-relief-about-its-mesh.md#what-remains).
Decision: [ADR-0133](../../adr/0133-rock-follows-slope-above-the-treeline.md).

## Question

Drawn through the app's own shading beside the Annapurna and Taiwan, region and
province maps had about three quarters of Earth's colour slopes, and the colour
thresholds had been set by eye. Do Aethelara's maps reach Earth's slopes at every
level, and do the thresholds give the colours Earth's ground has at those slopes?

## Method

- **Windows at the app's sizes.** Region 600 km, province 150 km and local 30 km
  radius, 900 pixels each (1,333, 333 and 67 m pixels: a quarter to a third of each
  level's spacing). The earlier comparisons used 586, 117 and 39 m pixels.
- **Earth.** Copernicus DEM (GLO-90 overviews for region and province windows,
  GLO-30 for local ones; © DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH
  2014–2018, provided under COPERNICUS by the European Union and ESA), ESA WorldCover
  2021 v200 shares of each class per pixel (Zanaga et al. 2022) and CHELSA V2.1 mean
  temperature of the warmest quarter for 1981–2010 (Karger et al.), moved to each
  pixel's height at 6.5 °C/km. Seven ranges: the Annapurna, Taiwan's Central Range,
  the Southern Alps (fast), the Bernese Alps, the Zagros, the northern Apennines and
  central Nevada. All were read by HTTP range requests and deleted afterwards.
- **Drawn alike.** Each DEM stands in for display relief in range A's window of the
  same size, its tiles the DEM averaged over half the level's spacing and its slope
  factor at the range's erosion rate; colour slope and hillshade light come from
  `window_shading`, binned by relief within 5 km.
- **Aethelara.** `planet-3200k-v33`, `planet-blended-tiles-v31` tiles, code at
  7a2944c: ranges A and C and the volcano, as before, and two ranges that rise above
  the treeline: 63.51° E 46.67° N (3,181 m, 2,143 mm of rain a year) and
  61.29° E 28.78° N (4,757 m).

## Slopes drawn alike match Earth's at the app's pixels

Median colour slope on ground with 0.8–1.6 km (more than 1.6 km) of relief within
5 km:

| | Region, 1,333 m | Province, 333 m | Local, 67 m |
|---|---|---|---|
| Annapurna | 0.220 (0.287) | 0.167 (0.248) | 0.170 (0.240) |
| Taiwan | 0.212 | 0.165 (0.241) | 0.197 (0.242) |
| Southern Alps | 0.215 | 0.182 (0.254) | 0.206 (0.240) |
| Alps | – | 0.170 (0.240) | 0.168 (0.213) |
| Zagros, Apennines, Nevada | 0.188–0.221 | 0.108–0.128 | 0.082–0.107 |
| Range A | 0.194 | 0.146 (0.223) | 0.194 (0.226) |
| Range C | 0.185 | 0.154 (0.216) | 0.138 (–) |

Range A stands at 0.88–0.92 of the Annapurna, Taiwan and the Southern Alps on
regions, 0.80–0.93 on provinces and 0.93–1.14 on local maps. The three quarters came
from pixels an eighth of the spacing: Earth's slopes steepen with finer pixels and
the drawn maps' barely do. From 1,333 to 586 m pixels the Annapurna's colour slope on
ground with 0.8–1.6 km of relief rose from 0.220 to 0.279 and range A's from 0.194 to
0.204; from 333 to 117 m on provinces Earth's rose 15–32 % and range A's 5–6 %.

**Light.** On steep ground range A shades darker than Earth (0.65 against 0.73–0.78
on provinces, 0.59 against 0.69–0.85 on local maps), but only because its steep
slopes face south-east (130–140°, away from the north-west light) more than Earth's
windows' do. Averaged over the terrain and the terrain turned 180°, its light is
0.789 on provinces and 0.783 on local maps against 0.766–0.776 and 0.749–0.795.

## Rock on Earth follows slope above the treeline only

WorldCover's bare and sparse ground plus moss and lichen, as a share of ground not
under snow, by drawn colour slope (land-weighted over the ranges):

| Colour slope | 0–0.05 | 0.05–0.1 | 0.1–0.2 | 0.2–0.3 | 0.3–0.45 | 0.45–0.6 |
|---|---:|---:|---:|---:|---:|---:|
| Wet alpine ground (Alps, Southern Alps), region | 0.01 | 0.08 | 0.18 | 0.31 | 0.48 | – |
| province | 0.02 | 0.18 | 0.32 | 0.55 | 0.70 | 0.95 |
| local | 0.30 | 0.41 | 0.57 | 0.70 | 0.79 | 0.92 |
| Forest belts (six ranges), region | 0.00 | 0.01 | 0.01 | 0.02 | 0.03 | 0.04 |
| province | 0.01 | 0.01 | 0.01 | 0.02 | 0.03 | 0.05 |
| local | 0.01 | 0.01 | 0.02 | 0.03 | 0.05 | 0.08 |
| Atlas rock weight before | 0 | 0 | 0 | 0 | 0.03 | 0.18 |

Open ground has under 5 % trees within 2.5 km, forest belts over 30 %. Below the
treeline vegetation holds soil on all but the steepest ground; above it rock and
scree show from gentle slopes on. Where drylands are bare at any slope (the Zagros,
Nevada, the Tibetan side of the Annapurna) the atlas draws desert and bare dryland,
not rock.

The atlas drew rock by slope alone, from colour slope 0.28, plus a quarter of rock
from 3,000 to 4,500 m whatever the climate. On Earth drawn alike that draws almost no
rock on alpine ground and puts it on warm high ground, which on Earth is forest or
fields up to 3,500–4,000 m in the tropics. Below the treeline the old curve fits:
forested ground seldom reaches the slopes where it draws rock (rms over slope bins
0.010–0.024).

## Adopted

Above the treeline (the tundra weight `1 − smooth(summer, 7.5, 10.5)`) rock follows
`0.75 smooth(s, 0, 0.1 × slope_scale)`; below it the steep-slope curve stays; the
height term is gone. With CHELSA's warm season deciding the treeline, rock weight
against WorldCover's bare share of snow-free ground, Earth / before / after:

| | Region | Province | Local |
|---|---|---|---|
| Alps, alpine ground | 0.44 / 0.01 / 0.36 | 0.48 / 0.01 / 0.40 | 0.56 / 0.02 / 0.48 |
| Southern Alps, alpine ground | 0.26 / 0.00 / 0.29 | 0.45 / 0.00 / 0.43 | 0.66 / 0.01 / 0.51 |
| Annapurna, alpine ground | 0.63 / 0.25 / 0.16 | 0.67 / 0.25 / 0.28 | 0.78 / 0.25 / 0.49 |
| Taiwan, all ground | 0.01 / 0.00 / 0.00 | 0.01 / 0.00 / 0.00 | 0.01 / 0.01 / 0.01 |

The error over slope bins falls 2.5–4 times on the Alps and the Southern Alps and is
unchanged on the forested and dry ranges. The Annapurna's alpine ground is a cold
desert, bare at any slope, which the atlas draws through its vegetation; its region
loses the rock the height term put on the plateau. Taiwan's few summit pixels above
the treeline are grass on Earth, where the rule draws a third rock.

## Effects on Aethelara

- **Ranges A and C and the volcano** stay below the treeline: 0–0.9 % of their atlas
  pixels change by more than 10 RGB levels, and mean lightness within 0.3 L*.
- **The two cold ranges.** On the local map at 63.51° E rock not under snow covers
  0.21 of land instead of 0.07, and on its province 0.10 instead of 0.02. Rock and
  tundra are close in colour, (132, 122, 112) against (150, 146, 124), so alpine
  slopes turn a little greyer: mean lightness moves by up to 0.5 L* at any level, and
  0.3–3.8 % of pixels by more than 10 RGB levels.
- **In the app.** Driven through region (600 km), province (150 km) and local (30 km)
  maps at 63.51° E 46.67° N on a 200,000-node planet in the relief, topographic and
  atlas themes, every level draws; snow-free alpine slopes read greyer and less green.
  The planet atlas and relief globes there (zoom 4, 16 and 62.5) are unchanged: no
  pixel moves by more than 10 RGB levels.

## What remains

- **Snow and the treeline on Earth.** The alpine window at 63.51° E is half snow on
  its local map; WorldCover's snow share and treeline against the atlas's, on Earth's
  climate, are not measured.
- **Cold deserts and alpine grass.** Bare cold desert and Taiwan's summit grassland
  differ from the wet alpine ground the rule was fitted on.

Scripts are kept locally in `artifacts/research-notes/earth-slopes/` (`earth_fetch.py`,
`earth_warm.py`, `fetch_all.sh`, `app_windows.py`, `drawn_alike.py`, `light_diag.py`,
`aspect.py`, `cover_slope.py`, `cover_fit.py`, `cover_score.py`, `rock_check.py`,
`redraw.py`), not tracked in the repository; the Earth windows were deleted.

## References

- Karger, D. N. et al. (2017). Climatologies at high resolution for the earth's land
  surface areas. Scientific Data 4, 170122.
- Zanaga, D. et al. (2022). ESA WorldCover 10 m 2021 v200. Zenodo,
  doi:10.5281/zenodo.7254221.
