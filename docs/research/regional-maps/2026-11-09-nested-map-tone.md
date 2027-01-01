# Tone of nested maps on steep ground — 2026-11-09

Decisions: [ADR-0116](../../adr/0116-shade-level-one-slopes-in-full.md),
[ADR-0117](../../adr/0117-display-detail-steepens-like-resolved-relief.md),
[ADR-0118](../../adr/0118-carve-display-valleys-at-their-level.md),
[ADR-0119](../../adr/0119-tint-display-relief-at-the-tiles-height.md),
[ADR-0120](../../adr/0120-colour-nested-maps-by-the-same-terrain.md) and
[ADR-0121](../../adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).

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

## Finer pixels: display valleys at their level

**Question.** Drawn with pixels an eighth of its spacing, a local map read 4.3-6.5
levels darker than its province. Was it the detail octaves finer pixels resolve?

**Method.** Each level drawn alone over its land (local 10 km, province 30 km and
region 120 km in radius) at pixels from two thirds to a fifteenth of its spacing,
the range the app's 900-pixel maps cover, measuring mean atlas luminance, the same
unshaded, hillshade, scaled slopes and texture. On the steepest range's local map,
one part of the display relief at a time was removed or changed
(`pixel_tone.py`, `pixel_parts.py`).

**Findings.**

- **Every level darkened.** From a third to a fifteenth of the spacing, mean
  luminance fell by 9.5, 8.7 and 4.2 levels at the steepest range's local, province
  and region maps, by 3.9, 4.7 and 2.0 at the same belt's and by 4.6, 4.9 and 0.8
  at the volcano's. At the steepest range it came mostly through colour, as steeper
  slopes added rock and shed snow; at the same belt through hillshade alone.
- **Valleys, not octaves.** From a third to an eighth of the spacing the local map
  darkened by 5.5 levels; without display valleys by 0.3. With only three detail
  octaves, or without the final half-pixel smoothing, it darkened as much as before.
- **Network and width.** Valleys were carved on routing cells of the pixel size and
  widened over 1.3 pixels, so finer pixels drew a denser network of narrower
  gorges. Width in metres alone left −1.5 levels, the level's cells alone −2.6, both
  −0.5.

**Change.** Display valleys are carved on cells a third of the mesh spacing (the
pixels' own when coarser) and widened over 1.3 of those cells
([ADR-0118](../../adr/0118-carve-display-valleys-at-their-level.md)).

| Mean luminance at 1/3, 1/8, 1/15 of the spacing | Local | Province | Region |
|---|---|---|---|
| Steepest range | 47.2, 46.7, 46.5 | 44.6, 43.8, 43.5 | 44.0, 43.7, 43.5 |
| Same belt | 52.8, 52.2, 51.9 | 54.2, 53.6, 53.3 | 50.5, 50.6, 50.6 |
| Volcano | 40.6, 39.9, 39.7 | 55.2, 54.7, 54.6 | 65.0, 65.0, 65.0 |

Every map keeps its tone within 1.1 levels from a third to a fifteenth of its
spacing. Drawn at an eighth of its spacing, a local map reads 0.0, −3.9 and −2.6
levels against its province at a third (−4.3, −6.5 and −5.0 before). Below a third
of the spacing maps magnify: the steepest range's local texture about its 3-pixel
mean falls from 12.1 at a third to 5.9 at a fifteenth. On the test planet, the same
level-1 window at twice as many pixels carved valleys 4 % shallower on average,
correlating 0.96 with the coarser drawing (31 % shallower and 0.79 before).
Drawn at a fifteenth of its spacing, the steepest range's local map keeps the snow,
rock and forest of its drawing at a third; before, it turned dark, hatched with
thin gorges. The app drew its nested maps and globe frames with the change.

## Relief theme: tints at the tiles' height

**Question.** Unshaded, the relief theme's finer maps read up to 5.5 levels
brighter than the level above on steep ground. Where from?

**Findings.** The theme tints display relief by its own height, and valley carving
only lowers it. On the province's steepest 30 % of land, display relief stood
1,391, 692 and 338 m below the tiles at the steepest range's region, province and
local maps; 1,093, 560 and 231 m at the same belt; 978, 592 and 227 m at the
volcano; 89, 74 and 32 m at the basin front (`height_bias.py`). The topographic
tints and contours, the parchment theme and the atlas's rock above 3,000 m read the
same height. The tile height plus the display relief's departure about its own mean
over a mesh spacing, which the atlas climate has used since ADR-0107, stood within
100 m of the tiles at every level.

**Change.** Every height a map is coloured or contoured by is that one
(`display_height`, [ADR-0119](../../adr/0119-tint-display-relief-at-the-tiles-height.md)).

| Relief theme, all land / steep ground | Local − province | Province − region |
|---|---|---|
| Steepest range, unshaded | +0.1 / +0.9 (+2.6 / +4.9) | +1.1 / +0.5 (+2.4 / +3.4) |
| Same belt, unshaded | −1.0 / −0.7 (+1.7 / +1.6) | +0.4 / +0.5 (+3.1 / +1.8) |
| Volcano, unshaded | −0.6 / −0.2 (+0.7 / +5.0) | +1.3 / +3.1 (+0.5 / +5.5) |
| Steepest range, drawn | +0.3 / −0.1 (+1.9 / +2.5) | −0.3 / +2.5 (+0.1 / +3.8) |
| Same belt, drawn | −0.8 / −1.1 (+1.7 / +0.9) | −2.8 / −1.4 (+0.0 / +0.2) |
| Volcano, drawn | −0.5 / −0.5 (+0.6 / +3.9) | −0.4 / +3.0 (−1.4 / +4.7) |

Before the change in brackets; levels at pixels a third of their spacing; steep
ground is the steepest 30 % of the region's tile relief. The basin front's land
changes by at most 0.2 levels and the atlas by at most 0.3. The same belt's drawn
province now reads 2.8 levels darker than its region over its land, through its
hillshade, which the tint bias had offset. The app drew nested maps in the relief,
topographic and atlas themes with the change.

## Steep ground in the matrix

With the tint bias gone, the matrix showed the same belt's province 6.8 levels darker
than its region on steep ground, in hillshade. That steep ground had been the
steepest 30 % of the province's own display slopes (at pixels an eighth of its
spacing, over 1 km), which picks out its valley walls. Taken over each window's own
land instead, the hillshade means at the same belt are 1.14, 1.09 and 1.09 for the
region, province and local maps (0.62, 0.57 and 0.58 at the steepest range), and on
the steepest 30 % of the region's tile relief the province's hillshade reads 1.2
levels darker than its region's in the atlas and 1.9 in the relief theme. Steep
ground now comes from the region's tiles (`tone_matrix.py`); figures for the steepest
30 % in the earlier sections of this report used the province's slopes.

On that ground, between levels at a third of their spacing, atlas tone differences
come mostly from colour: unshaded, the steepest range's province reads 4.2 levels
darker than its region and the same belt's local map 3.7 darker than its province.

## Atlas colour: terrain position and slopes

**Question.** Where do those colour differences come from?

**Method.** Each input of the atlas colour was removed from every level in turn
(`colour_parts.py`), and the inputs and land-cover parts were averaged per level
over the 20 km disc (`input_stats.py`).

**Findings.**

- With terrain position, slopes and the climate's lapse correction removed together,
  every pair agreed within 1.1 levels unshaded. Rivers made no difference.
- **Position** alone took the same belt's local − province from −3.0 / −3.7 to
  −1.3 / −0.9 (all land / steep ground). Its 15 km means covered the window's disc
  only, and a 20 km local window's are mostly its own mean: the 15 km term averaged
  +0.15, +0.19 and −0.02 at the region, province and local maps over the shared
  land, but about −0.04 at the region and province with every level's means taken
  over the 20 km disc. The local map's steep ground read as lower and held 0.49 forest against the
  province's 0.29. Position also read display relief: at the steepest range the
  region's 15 km term was −0.09 and the province's +0.02 while their tiles agreed
  (+0.11 and +0.10), since valley carving lowers level-1 display relief unevenly.
- **Slopes** alone took the steepest range's province − region from −2.5 / −4.2 to
  −0.7 / −2.2. Colours saw ADR-0116's split gradient, whose broad part counts in full
  at every level: the colour slope averaged 0.19, 0.28 and 0.26 there (0.15, 0.20 and
  0.18 at the same belt). Level 1's own slopes finer than 2.5 km average 0.07 at its
  pixels; the scaled finer slopes of provinces and local maps 0.19 and 0.21.

**Change.** Position takes each mean over the window's disc, moved as much as the
planet's surface beyond the disc moves the same mean of the planet's surface; a
constant offset between tiles and planet cancels. Its 3 km term reads display relief,
its 15 km term the height colours see. Colours, vegetation and waterfalls see the
whole slope scaled to level 1; the hillshade keeps the split
([ADR-0120](../../adr/0120-colour-nested-maps-by-the-same-terrain.md)).

| Atlas, all land / steep ground | Local − province | Province − region |
|---|---|---|
| Steepest range, unshaded | −0.6 / −0.3 (+0.3 / +0.4) | +0.1 / −0.5 (−2.5 / −4.2) |
| Same belt, unshaded | −0.5 / −0.3 (−3.0 / −3.7) | +0.7 / +0.6 (+1.0 / +1.2) |
| Volcano, unshaded | −1.0 / −0.3 (−2.2 / −0.4) | −0.2 / +0.2 (−1.8 / −1.1) |
| Steepest range, drawn | −0.3 / −1.2 (+0.5 / −0.5) | −0.4 / +1.3 (−2.2 / −1.1) |
| Same belt, drawn | −0.3 / −0.6 (−3.0 / −4.4) | −2.0 / −0.8 (−1.6 / 0.0) |
| Volcano, drawn | −1.0 / −0.8 (−2.1 / −0.8) | −1.9 / +0.3 (−3.2 / −0.8) |

Before the change in brackets; levels at pixels a third of their spacing. At an
eighth, unshaded pairs agree within 1.3 levels (up to 5.0 before). At the basin front
unshaded pairs move by at most 2.0 levels. The relief theme does not change. With
both position terms on the height colours see, which holds display relief only about
its mean over a mesh spacing, the same belt's local map drew its forest in soft
patches instead of along its valleys (`local_variants.py`); the 3 km term therefore
reads display relief. The app drew the same belt's region, province and local maps
with the change, on its own 200,000-node planet: the local map's forest follows its
valleys, with contrast about the 10-pixel mean down from 4.1 to 3.7. A 1,024-pixel local atlas draws in 1.9 s instead of 7.4 s, as the
position means are taken on cells an eighth of their sigma (`window_time.py`). With
the planet's surface itself standing for the ground beyond the disc, the tiles' offset
from it, from 74 m below to 82 m above over these discs (`planet_offset.py`), moved
positions near the edge; on the test planet a 60 km window's position averaged 0.09
higher than the same ground in a 300 km window.

## Drawn provinces: fine relief in the hillshade

**Question.** Drawn, the provinces of the same belt and the volcano read 2.0 and 1.9
levels darker than their regions over all land, through their hillshade. Can the
hillshade remove that?

**Findings.** Mean hillshade over each level's land in the 20 km disc
(`shade_parts.py`, region / province / local):

| Site | Drawn | Broad relief alone | Tiles alone |
|---|---|---|---|
| Steepest range | 0.620 / 0.575 / 0.582 | 0.648 / 0.656 / 0.641 | 0.638 / 0.582 / 0.588 |
| Same belt | 1.146 / 1.084 / 1.091 | 1.176 / 1.174 / 1.181 | 1.176 / 1.175 / 1.170 |
| Volcano | 0.902 / 0.860 / 0.861 | 0.922 / 0.900 / 0.900 | 0.871 / 0.873 / 0.885 |

- Relief finer than 2.5 km darkens the region by 0.02-0.03 and the province and local
  maps by 0.04-0.09. The region's pixels hold little of it (its display detail ends
  at 1.9 km); provinces and local maps agree with each other.
- Where it comes from differs by site. At the same belt the tiles shade alike, and
  the finer levels' display relief darkens them by 0.08-0.09 against the region's
  0.03.
  At the steepest range the province's tiles themselves shade 0.06 darker than the
  region's, from relief they resolve, and its display relief adds little.

**Candidates** (`tone_matrix.py`; drawn atlas at a third of the spacing, all land /
steep ground):

- **Fine relief adds contrast, not tone:** the light less its mean departure over
  5 or 15 km from the light of the broad relief alone. The same belt's province −
  region went from −2.0 / −0.8 to 0.0 / +0.9, but the steepest range's from
  −0.4 / +1.3 to +1.6 / +3.4.
- **Display relief adds contrast, not tone, against the tiles' own light:** the same
  belt −0.2 / +0.4 and the volcano −0.5 / +1.2, but the steepest range −2.3 / −0.4,
  and the relief theme's worst pair rose from 3.3 to 4.2. At half strength the
  atlas's worst pair fell from 2.0 to 1.4 at a third of the spacing but rose from 1.9
  to 2.1 at an eighth, and the relief theme's to 3.6.

**Outcome.** No change: each candidate moved the gap from one site to another. The
remaining differences, up to 2.0 levels over all land and 1.3 on steep ground, come
from relief the region's pixels cannot show. Nested into its region in the app, the
same belt's province shows no seam.

## Coarser pixels: valleys on the level's cells

**Question.** Provinces and local maps drawn coarser than a third of their spacing,
as the app draws them at its widest radii, read brighter. Why?

**Findings** (`coarse_sites.sh`, `pixel_parts.py`; atlas luminance over the window's
land at two thirds of the spacing less at a third). The steepest range's local map
and province read 1.4 and 2.2 levels brighter, the same belt's 1.0 and 1.3, the
volcano's 1.2 and 1.1. Without valleys the change was 0.0 to 0.6 and without display
detail at most 0.4: coarser pixels carved valleys on coarser cells, a sparser
network that shaded less. A region drawn coarser reads darker instead, through its
colours: 0.2-0.6 levels at two thirds of its spacing and 1.3-2.2 at 1.33.

**Change.** Valleys are carved on the level's cells at any pixels, widened over 1.3
cells in metres, and a pixel holding two or more cells takes their mean incision
([ADR-0121](../../adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md)).
At two thirds the local maps and provinces now read 0.4-0.7 and 0.5-0.9 levels
brighter, at half 0.0-0.4 and 0.3-0.5. Sampled at pixel centres instead, the tone
agreed within 0.3 levels. In the app the coarsest province and local map of the same
belt draw the denser network without speckle.

## What remains

- **Magnified local maps.** Below a third of its spacing a local map shows no finer
  forms, so its texture per pixel falls.

## Disposition

Adopted as ADR-0116, ADR-0117, ADR-0118, ADR-0119, ADR-0120 and ADR-0121; tone-neutral fine
hillshade rejected. Scripts and images are kept locally in
`artifacts/research-notes/threshold-calibration/` (`tone_parts.py`,
`tone_natural.py`, `tone_matrix.py`, `texture_matrix.py`, `shade_stats.py`,
`nest_image.py`, `local_image.py`, `app_check.py`, `pixel_tone.py`, `pixel_parts.py`,
`pixel_sites.sh`, `app_pixels.py`, `height_bias.py`, `app_themes.py`, `shade_parts.py`,
`valley_stats.py`, `colour_parts.py`, `input_stats.py`, `planet_offset.py`,
`window_time.py`, `local_variants.py`, `coarse_sites.sh`), not tracked in the repository.
