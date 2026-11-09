# Province slopes against Earth drawn alike — 2026-11-09

Follows [fine-level drainage against reference terrain](2026-10-29-fine-level-drainage-against-reference-terrain.md).
Catalog entry: D28 in the [decision catalog](decision-catalog.md).

## Question

On 2026-10-29, drawn province maps of Aethelara's steepest range stood at 24.6° on
ground with more than 1.6 km of relief within 5 km, against the Annapurna's 30.0°.
Are province maps too gentle, and if so, why?

## Reference terrain and method

Copernicus DEM, GLO-90 for windows of 150 and 60 km radius and GLO-30 for 20 km
windows (© DLR e.V. 2010–2014 and © Airbus Defence and Space GmbH 2014–2018,
provided under COPERNICUS by the European Union and ESA; read from the public AWS
buckets). The ranges are the Annapurna, Zagros, northern Apennines and Nevada from
the earlier report, plus Taiwan's Central Range (121.1° E 23.6° N for 60 km and
150 km windows, 121.2° E 23.6° N for 20 km windows), a second range that rises
fast enough to stand at threshold slopes.

Aethelara (`planet-3200k-v31`, `planet-blended-tiles-v23`, code at 18f5b4f) uses
the earlier report's sites: range A at 129.966° W 1.862° S (the steepest ground),
range C at 132.564° W 4.253° S (the same belt) and the volcano at 117.091° W
22.238° N. Windows are 150 km at 586 m pixels (region), 60 km at 117 m (province)
and 20 km at 39 m (local), so pixels are an eighth of the spacing at levels 1 and 2.

- **Slopes by relief:** as in the earlier report.
- **Relief below the mesh:** each surface is split into its mean over mesh-sized
  cells, interpolated back, and the residual below it. Per bin of the resolved
  slope, the residual's rms per spacing and its slope.
- **Earth drawn alike:** the DEM stands in for display relief in range A's window
  of the same level, with the DEM averaged to the level's spacing as its tiles and
  A's climate moved to the DEM's heights. Hillshade light and colour slope
  (`window_shading`) are then compared by relief.
- **Slope growth:** mean and median slope tangents of each DEM averaged to pixels a
  third of each level's spacing (1,667, 333 and 67 m). Aethelara's growth is the
  nested-tone harness's median slope of display relief over one 20 km disc.

## Province tiles carry Earth's relief at their spacing

| Ground with >1.6 km relief (0.8–1.6 km) | Slope |
|---|---:|
| Annapurna at 117 m | 30.0° (22.5°) |
| Annapurna averaged to 1 km | 21.3° (12.4°) |
| Range A tiles | 20.3° (12.3°) |
| Range A drawn | 25.8° (17.1°) |

The tiles stand where Earth stands when averaged to their 1 km mesh. The gap is in
display detail. Below 1 km it reaches Earth's rms on steep ground, 0.10–0.12 of the
spacing against 0.11–0.14, but more gently: its residual slopes are 14–17° against
18–28° on the Annapurna and Taiwan. It also adds 0.2–0.6 km of relief above the mesh,
mostly at 3–6 km, which the tiles already resolve: its wavelength is six mesh spacings.

## Drawn alike, provinces are as gentle as regions

Range A against Earth through the app's own shading, on ground with more than 1.6 km
of relief (0.8–1.6 km in brackets):

| Level | Hillshade light, A / Earth | Colour slope, A / Earth | A ÷ Earth |
|---|---|---|---:|
| Region | 0.66 / 0.64–0.66 | 0.32 / 0.41–0.43 (0.19 / 0.27–0.28) | 0.74–0.78 (0.67–0.70) |
| Province | 0.69 / 0.70–0.74 | 0.22 / 0.26–0.27 (0.14 / 0.19–0.20) | 0.81–0.84 (0.70–0.74) |
| Local | 0.58 / 0.78–0.83 | 0.21 / 0.13–0.14 | 1.54–1.65 |

Earth means the Annapurna and Taiwan. Ground with more than 1.6 km of relief is 2 %
of the region's land, so its middle bin counts more there. Region and province maps shade like Earth
drawn alike, and their colour slopes are about three quarters of Earth's. Colour
thresholds were set by eye on region maps, so they absorb that offset. Steepening
provinces alone would draw them rockier and darker than their region. Local maps
of the steepest range are the outlier: they shade far darker than Earth and have
1.6 times its colour slope. The local windows differ in ground, since the
Annapurna's holds glaciers, but Taiwan's has none and reads alike.

## Earth's slopes stop steepening below the province

Slope growth between pixels a third of each level's spacing, mean (median):

| | Region → province | Province → local |
|---|---:|---:|
| Annapurna | ×1.88 (1.95) | ×1.22 (1.19) |
| Taiwan | ×2.10 (2.14) | ×1.46 (1.46) |
| Zagros | ×1.74 (1.56) | ×1.61 (1.42) |
| Apennines | ×2.39 (2.51) | ×1.90 (2.06) |
| Nevada | ×1.76 (1.27) | ×1.64 (1.48) |
| Slope factor law, `spacing^0.5` | ×2.24 | ×2.24 |
| Aethelara A / C / volcano, median | ×2.60 / 2.23 / 2.05 | ×2.10 / 1.89 / 2.02 |

Earth's pairs come from different windows (60 km for the first column, 20 km for the
second); Aethelara's from one 20 km disc. Down to province pixels Earth steepens
about as the slope factor assumes. Below them its hillslopes are planar and steepen
much less, least on threshold ranges. Display detail is sized by the same law
(ADR-0117), so it makes local relief steepen ×2 as well: on range A it doubles
relief the tiles already carry. Its local tiles have Earth's relief below 200 m
(rms 0.10–0.11 of the spacing, residual slopes 12–15°); drawn, that relief has an
rms of 0.14–0.21 and slopes of 20–25°. Drawn, the local map stands at 46.5° on ground
with more than 1.6 km of relief and 46.3° in the median, against the Annapurna's
34.5° and 33.9°.

## Candidates

Each was applied with windows recomposed, so valley carving saw the new detail.

- **Earth-fitted slope factor (law):** `((spacing + 300 m) / 5.3 km)^0.5`, 0.495 at
  level 2 and 0.307 at level 3 (now 0.447 and 0.2). It gives ×2.02 and ×1.61,
  close to Earth's average growth (×1.97 and ×1.57). Detail height follows it as ADR-0117 requires, so it is 0.404
  and 0.130 of level 1's.
- **Held detail:** detail height is multiplied by `sqrt(1 − (tile slope / tan
  40°)²)`, so it adds no slope where tiles stand at a threshold.

| | HEAD | Law | Law and held |
|---|---:|---:|---:|
| Local A / C drawn, >1.6 km relief | 46.5° / 38.9° | 41.0° / 33.4° | 38.6° / 30.3° |
| Province A drawn, >1.6 km relief | 25.8° | 25.1° | 24.4° |
| Province A colour slope, >1.6 km relief | 0.216 | 0.231 | 0.224 |
| Province → local growth, A / C / volcano | ×2.10 / 1.89 / 2.02 | ×1.84 / 1.57 / 1.58 | ×1.75 / 1.54 / 1.57 |
| Atlas local − province, steepest 30 %, A / C / volcano | −1.2 / −0.6 / −0.8 | −2.9 / −1.3 / −1.2 | −3.3 / −0.9 / −1.1 |
| Local texture, A / C / volcano | 11.3 / 6.5 / 5.5 | 11.4 / 7.6 / 5.9 | 9.9 / 6.7 / 5.7 |

Tone and texture come from pixels a third of the spacing; at an eighth they move
alike. The law and held detail give C's and the volcano's local maps Earth's growth
and keep nested tone within 1.4 levels there (HEAD 1.0). Range A's local map loses its speckle
and shows its ridges, but reads 3.3 levels darker than its province on steep ground.
Its tiles alone already stand about as steep as the Annapurna, so it cannot become
gentler. Its province, three quarters as steep as Earth's, would have to steepen.
Neither candidate was adopted.

## What remains

- **Display detail calibrated to Earth at every level.** Region and province maps
  draw about three quarters of Earth's colour slopes, and local maps of threshold
  ranges more than Earth's. Detail standing in for Earth's relief below each mesh
  would carry it consistently. Measured here, that relief has an rms of about
  `(0.045 + 0.13 × resolved slope)` times the spacing, at wavelengths below about
  two spacings. Detail would lose its six-spacing wavelength and fill what the tiles
  lack, and the slope factor would follow Earth's growth. Region maps would change
  most: their detail is a third as steep as Earth's relief below 5 km (residual
  slopes 4–7° against 14–20°), and the hillshade's 2.9x exaggeration and the colour
  slope scale were tuned around it.

## Disposition

Province maps are not too gentle against region maps. They and region maps draw
about three quarters of Earth's slopes, while local maps of threshold ranges draw
more than Earth's. No code was changed. Scripts and images are kept locally in
`artifacts/research-notes/province-slopes/`, not tracked in the repository.
