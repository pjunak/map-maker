# Tone of nested maps on steep ground — 2026-11-09

Decisions: [ADR-0116](../adr/0116-shade-level-one-slopes-in-full.md) and
[ADR-0117](../adr/0117-display-detail-steepens-like-resolved-relief.md).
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

## Faint fine relief: display detail

Local maps still looked smooth beside their province after ADR-0116, most of all on
the volcano and on gentle mountain ground. Below the mesh spacing a map's texture is
almost all display detail, whose height shrank as `spacing^1.2` (ADR-0088): its slopes
eased with each finer level, and the slope factor then scaled them down again. With
each level drawn at pixels a third of its spacing, the rms of atlas luminance about
its 3-pixel mean fell about threefold per level.

The candidates were composed afresh from cached tiles, so valley carving saw their
detail (slope exponent : detail exponent):

| Texture, region / province / local | 0.5 : 1.2 (old) | 0.5 : 0.5 | 0.4 : 0.8 | 0.3 : 0.7 |
|---|---|---|---|---|
| Steepest range | 12.7 / 9.5 / 6.9 | 12.7 / 12.7 / 12.0 | 12.7 / 11.7 / 9.5 | 12.7 / 13.3 / 12.2 |
| Same belt | 9.0 / 4.3 / 2.4 | 9.0 / 7.5 / 6.5 | 9.0 / 6.6 / 4.7 | 9.0 / 8.1 / 7.9 |
| Volcano | 7.0 / 1.9 / 0.6 | 7.0 / 5.7 / 5.4 | 7.0 / 4.2 / 3.1 | 7.0 / 5.8 / 5.7 |
| Basin front | 2.6 / 1.2 / 0.9 | 2.6 / 1.4 / 1.2 | | |

| Atlas, local − province / province − region | 0.5 : 1.2 (old) | 0.5 : 0.5 | 0.3 : 0.7 |
|---|---|---|---|
| Steepest range | −0.6 / +0.8 | +0.5 / −2.2 | −2.0 / −3.0 |
| Same belt | −4.2 / +1.4 | −3.2 / −1.8 | −4.7 / −2.5 |
| Volcano | −2.2 / −1.9 | −2.1 / −3.2 | −2.6 / −3.6 |
| Basin front | +0.3 / +2.6 | +0.3 / +2.5 | |

Detail that shrinks as `spacing^0.5`, the counterpart of the slope factor's
`spacing^0.5`, keeps texture nearly constant across levels, with tones between
levels within 3.2 luminance levels. On their own, local maps changed most: the
volcano from a smooth cone with a white cap to an eroded cone with gullies and
patchy snow, the steepest range from smeared forms to sharp ridges and gullies.
Provinces gain a deeper valley network. Plains stay smooth. Drawn at pixels an eighth of its spacing,
a local map resolves more detail octaves and reads 4.3-6.5 levels darker than its
province (0.8-4.3 before). The app drew its nested maps and globe drapes with the
change.

## What remains

- **Relief theme.** It colours each level by its display relief's height. Unshaded,
  the province reads 4.8 levels brighter than the region at the steepest range,
  11.3 on its steepest ground: level-1 valley carving lowers display relief there.
- **The same belt's colour.** Its local map is about 3 levels darker in the atlas
  than its province, in colour rather than shading.
- **Finer pixels read darker.** A local map drawn with pixels an eighth of its
  spacing reads 4-6.5 levels darker than its province, as its hillshade resolves
  more detail octaves.

## Disposition

Adopted as ADR-0116 and ADR-0117. Scripts and images are kept locally in
`artifacts/research-notes/threshold-calibration/` (`tone_parts.py`,
`tone_natural.py`, `tone_matrix.py`, `texture_matrix.py`, `shade_stats.py`,
`nest_image.py`, `local_image.py`, `app_check.py`), not tracked in the repository.
