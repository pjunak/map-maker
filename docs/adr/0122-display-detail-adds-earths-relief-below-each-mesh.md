# ADR-0122: Display detail adds Earth's relief below each level's mesh

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Supersedes [ADR-0117](0117-display-detail-steepens-like-resolved-relief.md)
  (display detail height as spacing^0.5). Amends the slope factor of
  [ADR-0105](0105-regional-levels-see-level-1-slopes.md) and the valley depth of
  [ADR-0118](0118-carve-display-valleys-at-their-level.md).
- Refined by [ADR-0132](0132-display-detail-grows-with-erosion-rate.md): Earth's
  relief about each band, and the slope factor below a 1 km mesh, follow the
  ground's erosion rate.
- Evidence: [province slopes against Earth](../research/regional-maps/2026-11-09-province-slopes-against-earth.md).

## Context

Display detail stands in for relief a regional level's mesh cannot resolve. Its
height followed tile height and shrank as `spacing^0.5`, at six mesh spacings'
wavelength, and colour and hillshade scaled each level's slopes to level 1 by
`(spacing / 5 km)^0.5`. Both assumed that slopes keep steepening the same way at
every finer level.

On five Copernicus DEM ranges (Annapurna, Taiwan's Central Range, Zagros, northern
Apennines, Nevada), slopes at pixels a third of each level's spacing steepen
×1.7–2.4 from a 5 km to a 1 km mesh, as assumed, but only ×1.2–1.9 from 1 km to
200 m (×1.2–1.5 on threshold ranges): hillslopes are planar below a few hundred
metres. Earth's relief about a mesh spacing `s` (its rms about the Gaussian mean
over half a spacing) is `s × 0.115 × (1 − exp(−t / 0.22))` at every spacing from
200 m to 5 km, `t` the resolved slope.

Against that, on Aethelara (`planet-3200k-v31`, `v23` tiles; sites from the
report), drawn relief about the mesh had (rms, and residual slope):

| | Region | Province | Local |
|---|---:|---:|---:|
| Relief about the mesh ÷ Earth's | 0.67 | 0.92–1.15 | 1.91–2.08 |
| Its slope ÷ Earth's | 0.37 | 0.64–0.74 | 2.06–2.35 |

Local maps of the steepest range stood at 46.5° on ground with more than 1.6 km of
relief, where the Annapurna stands at 34.5°, and their tiles alone already at 36.3°.
Region maps drew two thirds of Earth's relief about their mesh, a third as steep,
much of it in rounded hills of the detail's 30 km wavelength.

## Decision

1. **The slope factor follows Earth's growth:** `((s + 300 m) / 5.3 km)^0.5`, so
   slopes steepen ×2.02 from region to province and ×1.61 from province to local
   (Earth: ×1.97 and ×1.57 on average). The 300 m is `REGION_HILLSLOPE_M`.
2. **Detail adds Earth's relief the window lacks, about every level's spacing.**
   For the window's own level spacing and every coarser one (the bands), detail
   adds `s × sqrt(max(T(t)² − own², 0))` rms, `T` Earth's relief above, `t` and
   `own` the resolved slope and relief about that spacing of the window's ground.
   Detail no longer follows height.
3. **Each band is ridged noise of two spacings' wavelength**, three octaves with a
   gain of `0.95 s / (s + 300 m)` (0.89 at 5 km, 0.73 at 1 km, 0.38 at 200 m: finer
   relief is smoother below the hillslope scale), seeded per band and of unit rms
   over the sphere. A coarser level's band keeps its two largest octaves, which are
   that level's own, so a province draws the large forms its region draws.
4. **Valleys carry most of the relief below a mesh:** they cut at most 20 times
   the rms detail the window's own band adds, so ground that already has Earth's
   relief gains no valleys.
5. Tiles and exported relief do not change; only drawn images do.

## Alternatives considered

Measured with windows recomposed per candidate.

- **The Earth-fitted slope factor alone:** local maps' relief stayed twice Earth's,
  so they read up to 2.9 levels darker than their province.
- **Also holding detail where tiles stand at a threshold slope:** 3.3 levels darker
  on the steepest range, whose province was still gentler than Earth's.
- **Detail about the window's own spacing only:** finer tiles lack the relief the
  region's detail draws at 5–15 km, so provinces read up to 5 levels brighter than
  their region at fine pixels and local maps lost texture.
- **Every coarser band with all its octaves:** they doubled the next band, and
  province and local maps of the same belt and the volcano drew 2–3.4 times
  Earth's relief.
- **Noise carrying the relief (detail twice the deficit, valleys four times):**
  Earth's relief in number, but speckle instead of valley networks; the volcano's
  flanks turned hairy.
- **Detail at 1.4 times the deficit and valleys at 10 times:** closer to Earth at
  the local level, but valley networks were smoothed away.

## Consequences

| | Region | Province | Local |
|---|---:|---:|---:|
| Relief about the mesh ÷ Earth's (was) | 0.76 (0.67) | 0.90–1.09 (0.92–1.15) | 1.18–1.45 (1.91–2.08) |
| Its slope ÷ Earth's (was) | 0.54 (0.37) | 0.70–0.80 (0.64–0.74) | 1.22–1.64 (2.06–2.35) |

- Province-to-local slope growth on the same ground is ×1.66, ×1.25 and ×1.44 at
  the steepest range, the same belt and the volcano (×2.10, ×1.89, ×2.02 before).
  The steepest range's local map stands at 39.0° on ground with more than 1.6 km of
  relief (46.5°; Annapurna 34.5°); its province at 25.6° (25.8°; 30.0°).
- Drawn through the app's shading beside the Annapurna and Taiwan, colour slopes on
  that ground are 0.71–0.74 of Earth's at the region, 0.79–0.83 at the province
  and 1.18–1.26 at the local level (0.74–0.78, 0.81–0.84 and 1.54–1.65 before).
- Region maps lose their rounded 15–30 km hills for finer ridges; local maps lose
  speckle and show their tiles' ridges; valley networks stay.
- Nested maps agree in tone within 3.5 luminance levels (3.3 before). Local maps
  now match their province within 0.1 levels on the same belt; on the steepest
  range the region's lowlands read up to 3 levels brighter than the province.
- Maps keep their tone with pixel size: from a third to a fifteenth of the spacing
  they darken by at most 1.2 levels, and at two thirds read at most 1.0 brighter
  (1.1 and 0.9 before).
- In the app (200,000-node Aethelara, the same belt), region maps at 1,200 km look
  as before; the 300 km province draws clearer ridges on its snow range and
  smoother gentle lowlands; the 60 km local map is softer but keeps its valley
  network. Over the nested-tone windows, texture (luminance rms about its 3-pixel
  mean) at the region, province and local level is 12.7, 13.0 and 10.4 on the
  steepest range (12.0, 12.3, 11.3), 10.0, 7.3 and 5.8 on the same belt (8.9, 7.4,
  6.5) and 8.6, 6.2 and 5.6 at the volcano (7.2, 5.8, 5.5).
