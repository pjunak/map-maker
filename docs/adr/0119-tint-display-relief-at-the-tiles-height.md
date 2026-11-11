# ADR-0119: Tint and contour display relief at the tiles' height

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Extends decision 2 of [ADR-0107](0107-regional-temperatures-follow-height-above-the-planet.md)
  (colour lapse-corrects display relief about its own mean) from temperature to
  every height a regional map is coloured or contoured by.
- Refined by [ADR-0133](0133-rock-follows-slope-above-the-treeline.md): the atlas
  draws no rock by height; cold high ground carries it through the treeline.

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
hillshade, finer maps read up to 5.5 luminance levels brighter than the level above on
steep ground (the steepest 30 % of the region's tile relief): the volcano's province
against its region, and 4.9 for the steepest range's local map against its province.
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

| Relief theme, all land / steep ground | Local − province | Province − region |
|---|---|---|
| Steepest range, unshaded | +0.1 / +0.9 (+2.6 / +4.9) | +1.1 / +0.5 (+2.4 / +3.4) |
| Same belt, unshaded | −1.0 / −0.7 (+1.7 / +1.6) | +0.4 / +0.5 (+3.1 / +1.8) |
| Volcano, unshaded | −0.6 / −0.2 (+0.7 / +5.0) | +1.3 / +3.1 (+0.5 / +5.5) |
| Steepest range, drawn | +0.3 / −0.1 (+1.9 / +2.5) | −0.3 / +2.5 (+0.1 / +3.8) |
| Same belt, drawn | −0.8 / −1.1 (+1.7 / +0.9) | −2.8 / −1.4 (+0.0 / +0.2) |
| Volcano, drawn | −0.5 / −0.5 (+0.6 / +3.9) | −0.4 / +3.0 (−1.4 / +4.7) |

Values before the change are in brackets.

- The height colours see stands within 100 m of the tiles at every level, so nested
  maps tint and contour the same ground alike. Over the basin front's land nothing
  changes by more than 0.2 levels.
- The atlas changes by at most 0.3 levels.
- The same belt's drawn province now reads 2.8 levels darker than its region over its
  land, through its hillshade (unshaded +0.4); the tint bias had offset that.
- The topographic theme stretches local tints over each map's own height range, so a
  summit's top tints can change with that range.
