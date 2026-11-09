# Tone of nested maps on steep ground — 2026-11-09

Decision: [ADR-0116](../adr/0116-shade-level-one-slopes-in-full.md).
Catalog entry: D28 in the [decision catalog](decision-catalog.md).

## Question

After threshold calibration ([report](2026-11-08-threshold-tile-calibration.md)) the
local map of Aethelara's steepest range agrees with its province in height, but it
still read 13 luminance levels brighter at equal 39 m pixels. Where does the
brightness come from, and does it show where nested maps meet?

## Method

Aethelara `planet-3200k-v31`, `planet-blended-tiles-v23` tiles, at the steepest range
(129.966° W 1.862° S), the same belt (132.564° W 4.253° S), a volcano
(117.091° W 22.238° N) and the basin front (56.869° E 30.703° N).

- **Parts.** The province and local windows drawn as they are, unshaded (hillshade
  1) and with their hillshade swapped.
- **Each map at its own pixels.** The 60 km province (117 m pixels) against the
  20 km local window (39 m).
- **A matrix.** Levels 1-3 each at pixels a third and an eighth of their mesh
  spacing (1,667 and 625 m, 333 and 125 m, 67 and 25 m), compared over a 20 km disc in
  2 km means: raw slopes, hillshade, atlas and relief luminance, under candidate slope
  scalings.
- **Nesting.** The local window pasted into its province at the province's pixels.

## Findings

- **Hillshade, not colour.** At equal pixels the local map read 12.9 levels brighter
  in the atlas; unshaded, 5.1; with the hillshade swapped, 5.2 darker. At each map's
  own pixels: +6.0 drawn (+10.8 on the steepest 30 %), +0.6 unshaded.
- **Slopes steepen per level as assumed.** At pixels a third of the spacing the raw
  slope medians at the steepest range were 0.18, 0.34 and 0.70 for levels 1-3, about
  the doubling per level that `spacing^0.5` assumes (ADR-0105). Scaled, they were
  0.18, 0.15 and 0.14.
- **The broad flanks were flattened.** The hillshade still averaged 0.62, 0.78 and
  0.86 of flat ground at the three levels. The disc lies on flanks that face away
  from the light. Scaling the whole gradient scaled their slope too, though every
  level resolves it alike, so only the region shaded them. Each finer level read
  brighter: province − region +8.4 and local − province +3.0 in the atlas.
- **Elsewhere the levels steepen less.** At the same belt the raw slopes were 0.15,
  0.17 and 0.21, at the volcano 0.13, 0.17 and 0.19: the local level there is only
  1.1-1.2 times as steep as the province, and its fine relief shades faintly. The
  local map there looked as smooth with v22 tiles, so calibration did not cause it.

## Change

The slope of display relief smoothed over 2.5 km counts in full, and only the rest
is scaled by the level's factor (ADR-0116).

| Atlas luminance difference, all land / steepest 30 % | Old | New |
|---|---|---|
| Steepest range, local − province, pixels spacing/3 | +3.0 / +5.5 | −0.6 / +0.4 |
| Steepest range, province − region, spacing/3 | +8.4 / +8.4 | +0.8 / −0.4 |
| Steepest range, local − province, spacing/8 | +5.3 / +9.0 | +1.4 / +3.5 |
| Steepest range, province − region, spacing/8 | +10.6 / +11.0 | +3.5 / +2.9 |
| Same belt, local − province / province − region, spacing/3 | −5.6 / −1.2 | −4.2 / +1.4 |
| Volcano, the same | −1.8 / +3.3 | −2.2 / −1.9 |
| Basin front, the same | +0.2 / +2.5 | +0.2 / +2.5 |
| Steepest range, each map at its own pixels | +6.0 / +10.8 | +2.0 / +4.9 |

On the steepest range the hillshade now averages 0.62, 0.60 and 0.59 at the three
levels. Nested into its province, the local map no longer shows as a pale disc;
the province gains the shading of its flanks. A lower exponent, with or without the
broad slopes in full, matched the tones worse (ADR-0116).

The app drew the region, province and local maps and their globe drapes at 16x,
62.5x and 312.5x zoom with the change, on its own 200,000-node planet.

## What remains

- **Relief theme.** It colours each level by its display relief's height. Unshaded,
  the province reads 4.8 levels brighter than the region at the steepest range,
  11.3 on its steepest ground: level-1 valley carving lowers display relief there.
- **The same belt's colour.** Its local map is 3.6-4.2 levels darker in the atlas
  than its province, in colour rather than shading.
- **Faint fine relief.** Where a finer level steepens only 1.1-1.2 times (the same
  belt, the volcano, gentle forest), the factor of 0.2 leaves local maps looking
  smooth beside their province. A lower exponent would sharpen them but darken
  their tone.

## Disposition

Adopted as ADR-0116. Scripts and images are kept locally in
`artifacts/research-notes/threshold-calibration/` (`tone_parts.py`,
`tone_natural.py`, `tone_matrix.py`, `shade_stats.py`, `nest_image.py`,
`app_check.py`), not tracked in the repository.
