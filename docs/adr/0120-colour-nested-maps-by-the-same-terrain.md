# ADR-0120: Colour nested maps by the same terrain position and slopes

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Supersedes decision 3 of
  [ADR-0105](0105-regional-levels-see-level-1-slopes.md) (terrain position from the
  window's own ground) and amends decision 1 of
  [ADR-0116](0116-shade-level-one-slopes-in-full.md) (colours see the split slope).

## Context

After ADR-0116 to ADR-0119 nested maps shade and tint the same ground alike, but the
atlas still coloured it differently. On Aethelara (`planet-3200k-v31`, `v23` tiles),
each level drawn at pixels a third of its spacing and compared over a 20 km disc,
the unshaded atlas differed by this many luminance levels (all land / steep ground,
the steepest 30 % of the region's tile relief):

| Site | Local − province | Province − region |
|---|---|---|
| Steepest range (129.966° W 1.862° S) | +0.3 / +0.4 | −2.5 / −4.2 |
| Same belt (132.564° W 4.253° S) | −3.0 / −3.7 | +1.0 / +1.2 |
| Volcano (117.091° W 22.238° N) | −2.2 / −0.4 | −1.8 / −1.1 |

With terrain position, slopes and the climate's lapse correction removed from every
level's colour, all pairs agreed within 1.1 levels; rivers made no difference.
Two of them depended on the window:

- **Terrain position** (valley floor to ridge crest) compares height with its Gaussian
  means over 3 and 15 km, and since ADR-0105 those means covered the window's disc
  only. A local window's 15 km means were mostly its own mean. At the same belt the
  15 km term averaged +0.15 and +0.19 on the region's and province's land within the
  disc, but −0.02 on the local map; with every level's means taken over the 20 km
  disc alone, it was about −0.04 at the region and province. Lower ground holds more
  water, so the local map drew more forest there: 0.49 of its steep ground against
  0.29 on the province. Position also
  read display relief, which valley carving lowers unevenly over tens of kilometres
  at level 1: at the steepest range the region's 15 km term was −0.09 where the
  province's was +0.02, though their tiles agreed.
- **Slopes.** Colours saw ADR-0116's split gradient: slopes resolved over 2.5 km in
  full and only finer ones scaled to level 1. Over the disc the colour slope then
  averaged 0.19, 0.28 and 0.26 at the three levels of the steepest range (0.15, 0.20
  and 0.18 at the same belt; 0.16, 0.19 and 0.19 at the volcano): finer levels drew
  more rock and bare ground than their region.

## Decision

1. **Terrain position with means that reach past the window.** Within 3 km
   position compares the valleys and ridges the map draws, its display relief, with
   their Gaussian mean; over 15 km it compares the height colour sees
   (`display_height`), on which valley carving's uneven lowering of level-1 display
   relief leaves no broad valleys. Sea level counts at sea. Each mean is taken over
   the window's disc and moved by as much as the planet's surface beyond the disc
   moves the same mean of the planet's surface (`window_surroundings`, stored on the
   window as `surroundings_m`). A window's ground differs from the planet's surface
   by its relief and by a nearly constant offset, which cancels; the planet's
   surface carries the slopes and basins beyond the edge.
2. **Colours see the whole slope scaled to level 1.** Atlas colours, parchment
   vegetation and waterfalls see the gradient times the level's slope factor, as
   ADR-0105 set; their thresholds were calibrated on level 1. The hillshade keeps
   ADR-0116's split gradient.

## Alternatives considered

- **Both terms on the height colour sees:** it holds display relief only about its
  mean over a mesh spacing, so display valleys wider than that dropped out of the
  3 km term. The same belt's local map drew its forest in soft patches instead of
  along its valleys.
- **The planet's surface itself beyond the disc:** over the three 20 km discs the
  tiles stood from 74 m below to 82 m above the planet's surface on average, by
  level and site. On the test planet a 60 km window's position then averaged 0.09
  higher than the same ground in a 300 km window.
- **Composing a margin of ground around every window:** a 15 km mean needs about
  30 km beyond the edge, so a 6 km local window would need tiles over 36 km.
- **The coarser level's relief beyond the disc:** a level parent reaches only about
  15-20 km past small windows.
- **Colours on the split slope with a stronger factor for finer relief:** level 1's
  own relief finer than 2.5 km is faint at its pixels. Matching it at the steepest
  range would take exponents of about 1.1 for provinces and 0.8 for local maps.

## Consequences

Between levels drawn at a third of their spacing, over the same 20 km disc (all land
/ steep ground; before the change in brackets):

| Atlas | Local − province | Province − region |
|---|---|---|
| Steepest range, unshaded | −0.6 / −0.3 (+0.3 / +0.4) | +0.1 / −0.5 (−2.5 / −4.2) |
| Same belt, unshaded | −0.5 / −0.3 (−3.0 / −3.7) | +0.7 / +0.6 (+1.0 / +1.2) |
| Volcano, unshaded | −1.0 / −0.3 (−2.2 / −0.4) | −0.2 / +0.2 (−1.8 / −1.1) |
| Steepest range, drawn | −0.3 / −1.2 (+0.5 / −0.5) | −0.4 / +1.3 (−2.2 / −1.1) |
| Same belt, drawn | −0.3 / −0.6 (−3.0 / −4.4) | −2.0 / −0.8 (−1.6 / 0.0) |
| Volcano, drawn | −1.0 / −0.8 (−2.1 / −0.8) | −1.9 / +0.3 (−3.2 / −0.8) |

- Unshaded, every pair agrees within 1.0 levels at pixels a third of the spacing
  and within 1.3 at an eighth (before: up to 4.2 and 5.0). Drawn, the provinces of
  the same belt and the volcano still read 2.0 and 1.9 levels darker than their
  regions over all land, through their hillshade (ADR-0119).
- At the basin front, unshaded pairs move by at most 2.0 levels; its province still
  reads 2.4 levels brighter than its region over all land, as before.
- At the same belt, position now averages 0.26, 0.30 and 0.32 on the three levels'
  land, and forest covers 0.30, 0.29 and 0.28 of its steep ground (0.36, 0.29 and
  0.49 before).
- Colour slopes average 0.19, 0.22 and 0.21 at the steepest range and 0.15, 0.15
  and 0.14 at the same belt. At the volcano, whose flanks every level resolves, they
  are 0.16, 0.13 and 0.12: its province and local map draw less bare ground than
  their region (0.09 of the land against 0.13) and a little more rock, and their
  tone still agrees.
- The relief and topographic themes do not change. The parchment theme's vegetation
  sees the new position and slopes, and the sand seas that place dunes the new
  position.
- The atlas's colour texture eases slightly: at the steepest range, contrast about
  the 3-pixel mean fell from 12.8, 12.7 and 12.0 to 12.0, 12.3 and 11.3. Local maps'
  forest still follows their valleys, but in the app's local map of the same belt
  (its own 200,000-node planet) contrast about the 10-pixel mean fell from 4.1 to
  3.7; its province's stayed at 7.4-7.5.
- Drawing a 1,024-pixel atlas got faster (local map 7.4 s to 1.9 s, province 3.6 s
  to 2.0 s), as the position means are taken on cells an eighth of their sigma.
  Composing a window takes under a second longer for its surroundings.
