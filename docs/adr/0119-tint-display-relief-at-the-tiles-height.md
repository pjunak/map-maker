# ADR-0119: Tint and contour display relief at the tiles' height

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Extends decision 2 of [ADR-0107](0107-regional-temperatures-follow-height-above-the-planet.md)
  (colour lapse-corrects display relief about its own mean) from temperature to
  every height a regional map is coloured or contoured by.

## Context

Display relief stands in for relief a level's mesh cannot resolve. Valley carving
cuts it down by up to the level's detail height and never raises it, so it stands
below the tiles. Since ADR-0107 the atlas climate sees only its departure from its
own mean over a mesh spacing. Everything else still read the display relief's own
height: the relief theme's hypsometric tints, the topographic theme's tints and
contours, the parchment theme, and the atlas's bare rock above 3,000 m.

On Aethelara (`planet-3200k-v31`, `v23` tiles), each level at pixels a third of its
spacing over a 20 km disc, display relief stood this far below the tiles on the
province's steepest 30 % of land:

| Site | Region | Province | Local |
|---|---:|---:|---:|
| Steepest range (129.966° W 1.862° S) | 1,391 m | 692 m | 338 m |
| Same belt (132.564° W 4.253° S) | 1,093 m | 560 m | 231 m |
| Volcano (117.091° W 22.238° N) | 978 m | 592 m | 227 m |
| Basin front (56.869° E 30.703° N) | 89 m | 74 m | 32 m |

Each finer level therefore tinted the same ground higher. In the relief theme, without
hillshade, the province read 9.1 luminance levels brighter than its region on the
steepest range's steep ground, and the local map 5.5 brighter than its province.
Each level drew its contours on ground lowered by its own amount.

## Decision

1. **Colours and contours see the tiles' height.** `display_height` is the ground,
   or an ice sheet's surface, plus the display relief's departure from its own
   Gaussian mean over one mesh spacing (`display_lift`, ADR-0107). Relief-theme
   tints, topographic tints and contours, the parchment theme and the atlas's
   high-altitude rock all use it, and the climate's lapse correction is written
   through it.
2. Hillshade, slopes, terrain position, ice cover and dunes still read display
   relief itself: they depend on its shape, not its height.

## Alternatives considered

- **Moving display relief itself to the tiles' local mean**, rejected for the
  climate in ADR-0107: it would change the hillshade at every level and remove
  level-1 ridges coarser than the mesh.
- **Tinting by the tile relief alone:** tints and contours would lose the ridges
  and gullies that display relief draws.

## Consequences

Over the same 20 km disc, between levels drawn at a third of their spacing:

| Relief theme, all land / steepest 30 % | Local − province | Province − region |
|---|---|---|
| Steepest range, unshaded | +0.1 / +1.1 (+2.6 / +5.5) | +1.1 / +2.0 (+2.4 / +9.1) |
| Same belt, unshaded | −1.0 / −1.3 (+1.7 / +4.1) | +0.4 / +0.9 (+3.1 / +6.8) |
| Volcano, unshaded | −0.6 / −0.2 (+0.7 / +4.7) | +1.3 / +3.1 (+0.5 / +5.4) |
| Steepest range, drawn | +0.3 / +2.4 (+1.9 / +5.2) | −0.3 / +1.4 (+0.1 / +6.1) |
| Same belt, drawn | −0.8 / −0.8 (+1.7 / +4.2) | −2.8 / −6.8 (+0.0 / −0.4) |
| Volcano, drawn | −0.5 / −0.4 (+0.6 / +3.7) | −0.4 / +2.4 (−1.4 / +4.0) |

Values before the change are in brackets.

- The height colours see stands within 100 m of the tiles at every level, so nested
  maps tint and contour the same ground alike. At the basin front nothing changes by
  more than 0.2 levels.
- The atlas changes by at most 0.3 levels.
- On the same belt's steep ground the province's hillshade reads about 7 levels darker
  than the region's, in the atlas as well (unshaded +1.5, drawn −5.0). The tint bias
  had offset that in the relief theme.
- The topographic theme stretches local tints over each map's own height range, so a
  summit's top tints can change with that range.
