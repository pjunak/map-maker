# Region relief about its mesh — 2026-11-11

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [erosion rate report](2026-11-11-relief-by-erosion-rate.md#what-remains).

## Question

Since ADR-0132, display detail adds Earth's relief about each level's mesh at the
ground's erosion rate. Province maps of the fast ranges carry it, but region maps
carry 0.51–0.63 of what Earth's dated basins have about a 5 km mesh at their rate,
though detail adds the whole deficit. Where does the relief go, and should region
maps draw more?

## Method

- **Sites and windows** as in the erosion rate report: ranges A and C and the
  volcano on Aethelara (`planet-3200k-v33`, `planet-blended-tiles-v31` tiles, code
  at f8bd1da); region 150 km across 512 pixels, province 60 km and local map 20 km
  across 1,024.
- **Stages.** Each window's relief about its level spacing (the ADR-0122 split) over
  Earth's at its rate, on ground resolved at 0.08 or steeper: the tiles, the tiles
  plus noise detail (`display_rough` recomputed), and the drawn relief with valleys.
- **Each band's noise:** its unit-rms detail drawn on a flat window, and the share
  of it that is relief about the band's mesh.
- **Candidates** composed on the same tiles: noise detail divided by its band's share
  for the 5 km band only, or for every band; and region valleys carved on cells a
  sixth or a ninth of the spacing instead of a third.
- **Earth drawn alike**, as on 2026-11-09: Copernicus GLO-90 (© DLR e.V. 2010–2014
  and © Airbus Defence and Space GmbH 2014–2018, provided under COPERNICUS by the
  European Union and ESA) of the Annapurna and Taiwan stand in for display relief in
  range A's region and province windows, through the app's own shading: colour slope
  and hillshade light by relief within 5 km.

## Where the relief goes

Relief about the level's mesh ÷ Earth's at the ground's rate:

| Site | Level | Tiles | Tiles and noise detail | Drawn, with valleys |
|---|---|---:|---:|---:|
| Range A | Region | 0.23 | 0.60 | 0.62 |
| | Province | 0.40 | 0.69 | 1.01 |
| | Local | 0.96 | 1.00 | 1.25 |
| Range C | Region | 0.22 | 0.59 | 0.63 |
| | Province | 0.30 | 0.67 | 1.06 |
| | Local | 0.39 | 0.67 | 1.19 |
| Volcano | Region | 0.16 | 0.58 | 0.51 |
| | Province | 0.06 | 0.61 | 0.79 |
| | Local | 0.09 | 0.58 | 1.17 |

- **Noise registers about half.** Of a band's unit noise, 0.53–0.58 is relief about
  the 5 km mesh, 0.46–0.51 about 1 km and 0.31–0.41 about 200 m (ridged shape more);
  the rest lies at wavelengths the mesh resolves, since the largest octave is two
  spacings long.
- **Valleys make up the rest at province and local maps:** carved on cells a third of
  the spacing, they cut into the coarser bands' relief. Their incision is a median
  0.38 of the spacing at range A's province and its relief about the mesh 0.092 of
  the spacing.
- **Region valleys have no coarser band to cut into.** Carved on 1.7 km cells and
  blurred over 2.2 km, they are about as wide as the 5 km mesh and lower the range
  broadly: incision a median 0.05 of the spacing, its relief about the mesh 0.012.

## Candidates

| | Region ÷ Earth, A / C / V | Province | Local | Region slope on > 1.6 km relief, A / C / V | Atlas tone, province − region, A / C / V |
|---|---|---|---|---|---|
| Current | 0.62 / 0.63 / 0.51 | 1.01 / 1.06 / 0.79 | 1.25 / 1.19 / 1.17 | 15.7° / 15.4° / 13.4° | −3.3 / +1.5 / +2.3 |
| 5 km band ÷ its share | 0.95 / 0.96 / 0.81 | 1.06 / 1.10 / 0.91 | 1.24 / 1.13 / 1.09 | 22.1° / 21.0° / 19.1° | +1.2 / +8.6 / +6.2 |
| Every band ÷ its share | 0.95 / 0.96 / 0.81 | 1.30 / 1.39 / 1.23 | 1.85 / 2.26 / 2.31 | 22.1° / 21.0° / 19.1° | −0.6 / +5.5 / +4.0 |
| Region valleys on sixths | 0.73 / 0.78 / 0.52 | unchanged | unchanged | 18.3° / 18.0° / 14.5° | +1.9 / +6.1 / +3.1 |
| Region valleys on ninths | 0.81 / 0.86 / 0.55 | unchanged | unchanged | 20.7° / 20.1° / 16.0° | +4.6 / +8.6 / +4.2 |

Tone is the mean atlas luminance over the central 20 km on land; relief within 5 km
is measured on pixel blocks of about 500 m.

- Dividing noise by its share gives regions Earth's relief in number, but the image
  shows more contrasted noise blobs, not valley networks; for every band, provinces
  and local maps overshoot.
- Region valleys on finer cells draw sharper valley lines and ridges, more like
  eroded ranges, but carve on 4–9 times as many cells; on the app's 600 km region
  views that is millions of cells.
- Every candidate darkens region maps against their provinces, by up to 8.6
  luminance levels.

## Drawn alike, region and province stand alike against Earth

Colour slope (median) by relief within 5 km, 0.4–0.8 | 0.8–1.6 | over 1.6 km:

| | Region | Province |
|---|---|---|
| Annapurna | 0.152 · 0.279 · 0.434 | 0.127 · 0.205 · 0.285 |
| Taiwan | 0.130 · 0.268 · 0.412 | 0.087 · 0.218 · 0.297 |
| Range A, current | 0.108 · 0.204 · 0.338 | 0.083 · 0.153 · 0.236 |
| Range C, current | 0.109 · 0.199 · 0.309 | 0.077 · 0.161 · 0.188 |
| Range A, region valleys on ninths | 0.117 · 0.242 · 0.381 | – |
| Range A, 5 km band ÷ its share | 0.112 · 0.220 · 0.407 | 0.081 · 0.148 · 0.246 |

Region and province maps of the fast ranges both carry about three quarters of
Earth's colour slopes, as on 2026-11-09, an offset the colour thresholds absorb.
Relief about the 5 km mesh understates the region against its province: much of it
lies at 5–10 km, where it barely changes slopes at the region's pixels. At pixels a
third of each spacing, drawn slopes against dated basins of the same rate (mean
tangent) are, region: A 0.21 (basins over 3 mm/yr 0.26), C 0.17 (1–3 mm/yr 0.20),
volcano 0.16 (0.3–1 mm/yr 0.16); province: A 0.51 (0.41), C 0.36 (0.43), volcano
0.32 (0.39).

## Disposition

No change adopted. Drawn alike, region and province maps stand equally far from
Earth, so steepening regions alone makes them read darker than their provinces.
Bringing every level to Earth's slopes would need the colour thresholds set anew on
Earth drawn alike. Scripts are kept locally in
`artifacts/research-notes/erosion-relief/` (`diag.py`, `diag2.py`, `diag3.py`,
`noise_share.py`, `patch.py`, `run_patch.py`, `quick.py`, `pkl_windows.py`,
`light_run.py`), not tracked in the repository; the Earth DEM tiles were deleted.

## What remains

- **Earth's slopes at every level** with colour thresholds set on Earth drawn alike,
  rather than on region maps by eye; region valleys on finer cells would then draw
  valley networks where noise draws blobs.
