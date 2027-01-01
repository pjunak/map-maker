# Lattice blocks in display detail — 2026-11-11

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the app check in the [erosion rate report](2026-11-11-relief-by-erosion-rate.md#aethelara).

## Problem

In the app, the local map of Aethelara's steepest range (−129.97°, −1.86°, a
200,000-node planet, 30 km radius) showed faint axis-aligned blocks of slightly
different tone, about 10 km across, with straight north–south and east–west edges.
They were there before ADR-0132 too.

## Cause

Display detail (`eroded_fbm`, ADR-0122) was 3D value noise, every octave on the
same unrotated lattice in the planet's x, y and z.

- **The lattice meets the map's axes near the equator and the poles.** Its z planes
  cross every north-up map as parallels; near the equator its x and y planes cross it
  as meridians. Range A lies 1.9° from the equator.
- **Value noise draws its lattice.** It holds each lattice point's value over a flat
  neighbourhood and changes between them across the planes midway, so ridged detail
  (crests where the noise crosses zero) creases along those planes and reads as
  square blocks. The 5 km band's coarsest octave has a 10 km lattice, the size of
  the blocks.
- **Every octave shares the lattice,** so their lines fall on the same three
  directions and add up.

Split by stage on range A's windows (`planet-3200k-v33`, `planet-blended-tiles-v31`
tiles), the slope's spectral power on the image axes over the mean of rows and
columns 3–5 off them (1: no straight axis-aligned lines):

| Stage | Local, 20 km | Province, 60 km |
|---|---|---|
| Tiles | 1.14 / 1.24 | 0.56 / 0.48 |
| Noise detail added to the tiles | 8.86 / 3.30 | 5.98 / 2.42 |
| Valley incision | 1.42 / 0.91 | 0.86 / 1.12 |
| Drawn relief | 5.52 / 1.34 | 1.31 / 1.53 |

North–south slope / east–west slope. The detail's noise alone, with the window's
ridged shape and unit amplitude, has 10.2 on the local map; its amplitude
(`relief_deficit`) changes little whether `_wide_blur` interpolates linearly or by
cubic splines, so the lines are the noise's.

## Candidates

Noise like a 5 km band's (10 km wavelength, three octaves, gain 0.89, damping 0.1) on
60 km squares of 512 pixels at 40 random places: the four-fold harmonic of the slope's
spectral power by direction, at wavelengths of 2–15 km, over its mean (a square
lattice raises it; an isotropic random field has 0.047, p90 0.078).

| Noise | Plain, mean / p90 | Ridged, mean / p90 |
|---|---|---|
| Value noise (before) | 0.074 / 0.129 | 0.165 / 0.248 |
| Value noise, each octave's lattice turned | 0.068 / 0.108 | 0.126 / 0.187 |
| Gradient noise, one lattice | 0.069 / 0.104 | 0.054 / 0.084 |
| Gradient noise, each octave's lattice turned (adopted) | 0.065 / 0.090 | 0.046 / 0.076 |

- **Turning value noise's octaves** spreads their lines over three directions each
  but keeps each octave's creases: on range A's local map, the strongest single
  direction of the noise stands 2.4 times as high as directions 8–16° beside it
  (5.6 before; the tiles' own grain 2.2).
- **Gradient noise** is zero at its lattice points and changes sign across them,
  not along planes between them; ridged, it is as isotropic as a random field. On
  one lattice its weak structure still lines up with the map's axes at range A
  (axis ratio 2.7, its strongest direction 2.5 on the meridians); turned, 1.5 and
  1.55.

## Adopted

`eroded_fbm` is gradient noise with 256 lattice gradients spread evenly over the
sphere, and each octave's lattice is turned by its own fixed rotation; the
derivative damping adds the octaves' slopes in the world's frame.

- **Spread.** Scaled by 2.15, its plain fractal sums have value noise's spread
  within 3 % (0.222 against 0.220 over three octaves of gain 0.6); single octaves
  reach ±1.4 instead of ±1.0, sums stay mostly within ±1.
- **Damping.** Its slopes are 1.4 times value noise's at that spread; damping sees
  them times 0.71, so ridged sums keep value noise's spread within 9 % (0.189 against
  0.202) and the planet atlas's ridged detail its mean (0.174 against 0.192; the atlas
  subtracts 0.17).
- **Cost.** 1.5–2 times value noise's time: 7 ms against 4 ms for 400,000 points
  and three octaves.
- **Detail drawn at 0.8 of each band's deficit** (`REGION_DETAIL_SCALE`). Gradient
  noise puts more of its rms about a band's mesh than value noise, which spent more
  of it at wavelengths the mesh resolves: about 5 km 0.66–0.67 against 0.52–0.56,
  about 1 km 0.59–0.64 against 0.47–0.52, about 200 m 0.45–0.54 against 0.31–0.41
  (unit band detail on a flat window, pixels a third of the spacing, plain and
  ridged). Drawn whole, every level gained relief and local maps moved further past
  Earth's; at 0.8 the shares are value noise's again (0.53, 0.47–0.51, 0.36–0.43),
  and valleys carved into the detail make up the rest of Earth's relief as ADR-0132
  measured.
- **Display only.** Every user is a display field (regional detail, the planet
  atlas's relief and colour textures, ice undulation, dunes); tiles, exported relief
  and the algorithm identifiers do not change. The app's caches key on the source,
  so they redraw.

## Effects

**Straight lines.** In the drawn maps of the three fast sites, the display detail
(drawn relief less the tiles) has 0.75–2.2 times as much north–south slope power on
the image axes as beside them, against 1.25–4.55 before; on range A 1.30, 1.27 and
0.75 at local, province and region (4.55, 2.46, 2.32 before). What lines remain at
range C's province follow its tiles (2.28) and the valleys carved along them (2.54);
the noise detail there has 1.13.

**Relief and slopes.** Windows of ranges A and C and the volcano as in the
[erosion rate report](2026-11-11-relief-by-erosion-rate.md#aethelara), relief about
each level's mesh over Earth's at the ground's rate (median on ground resolved at
0.08 or steeper), median slope on ground with more than 1.6 km of relief within 5 km
(from blocks of 4 pixels or more) and the atlas's mean luminance over the central
20 km on land:

| Range A / range C / volcano | Before | Gradient noise drawn whole | Adopted |
|---|---|---|---|
| Region relief ÷ Earth's | 0.62 / 0.63 / 0.51 | 0.69 / 0.71 / 0.60 | 0.59 / 0.61 / 0.51 |
| Province | 1.01 / 1.06 / 0.79 | 1.14 / 1.23 / 0.98 | 1.06 / 1.15 / 0.85 |
| Local | 1.25 / 1.19 / 1.17 | 1.29 / 1.36 / 1.42 | 1.27 / 1.29 / 1.30 |
| Province slope | 27.1° / 22.0° / 21.5° | 28.8° / 25.1° / 25.1° | 27.6° / 23.8° / 22.8° |
| Local slope | 33.7° / 23.4° / 26.8° | 34.8° / 27.1° / 31.1° | 34.1° / 25.8° / 28.9° |
| Atlas, province − region | −3.3 / +1.5 / +2.3 | +1.4 / +3.8 / +3.7 | −0.3 / +1.8 / +2.7 |
| Atlas, local − province | +2.6 / +4.2 / +0.5 | +2.8 / +4.8 / +0.2 | +2.8 / +4.8 / −0.0 |

Region maps keep their relief; provinces and local maps gain 2–11 %.

**Nested tone** (`tone_matrix`, levels drawn at a third and an eighth of their
spacing, product shading, four sites): every step between levels keeps within 3.9
luminance levels (4.4 before); range A's within 3.7 (4.1), range C's 3.9 (4.4), the
volcano's 2.4 (2.0) and the temperate lowland's 1.2 (0.7).

**In the app.** Driven through region (600 km), province (150 km) and local (30 km)
maps at range A on a 200,000-node planet in the relief, topographic and atlas themes,
the local map draws no square blocks or straight north–south and east–west edges,
with detail drawn whole or at 0.8; the coarse ridged band draws rounded ridges, and
the fine woven texture of value noise's finer octaves is gone. The planet atlas and relief globes at range A (zoom 4, 16 and 62.5)
differ from before only where their colour and relief textures moved: a mean of 1-4.5
grey levels, with the same mean tone within 2.

## Tests

`test_ridged_display_detail_draws_no_lattice_lines_where_the_lattice_meets_the_map`:
ridged detail on 60 km squares at the equator, 0.5° from it and 1° from the pole has
less than 1.5 times the slope power on the image axes as beside them (value noise
2.3–6.4).

Scripts are kept locally in `artifacts/research-notes/erosion-relief/` (`blocks.py`,
`blocks2.py`, `blocks3.py`, `rot_noise.py`, `old_detail.py`, `lattice_stats2.py`,
`axis_test.py`, `noise_share_cmp.py`, `windows_scaled.py`, `quick.py`, `app_globe.py`),
not tracked in the repository.
