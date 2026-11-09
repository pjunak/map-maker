# ADR-0121: Carve display valleys on the level's cells at any pixels

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Amends decisions 1 and 3 of
  [ADR-0118](0118-carve-display-valleys-at-their-level.md), which kept valleys of
  maps drawn coarser than a third of the spacing on cells of their pixels.

## Context

ADR-0118 carves display valleys on cells a third of the mesh spacing, so maps drawn
at finer pixels keep the same valleys. Maps drawn coarser still carved them on cells
of their pixels, and widened them over 1.3 of those. The app draws provinces and
local maps at up to two thirds of their spacing (900 pixels over 300 and 60 km) and
regions at up to 0.53 of theirs (1,200 km).

On Aethelara (`planet-3200k-v31`, `v23` tiles), over a window's land
(`pixel_tone.py`), mean atlas luminance at two thirds of the spacing less at a third:

| Site | Local | Province |
|---|---:|---:|
| Steepest range (129.966° W 1.862° S) | +1.4 | +2.2 |
| Same belt (132.564° W 4.253° S) | +1.0 | +1.3 |
| Volcano (117.091° W 22.238° N) | +1.2 | +1.1 |

Without valleys the same change was 0.0 to +0.6: the sparser network on coarser
cells shaded less. Without display detail it was at most +0.4.

## Decision

1. **Valleys are carved on the level's cells at any pixels:** the world's cells of
   the ladder size nearest a third of the mesh spacing (`valley_cell_m`), widened by a
   Gaussian of 1.3 of those cells in metres.
2. **A pixel holding two or more cells takes their mean incision.** Elsewhere the
   incision still comes from the four nearest cells. Sampled at pixel centres, cells
   finer than the pixels would miss the valleys between them.

## Alternatives considered

- **Valleys on the level's cells, sampled at pixel centres:** the same tone within
  0.3 levels, but valleys between pixel centres drop out of the drawing.
- **Drawing coarse maps at a third of the spacing and averaging the pixels down:**
  it would keep any map's tone, but a province at 300 km would compose four times as
  many pixels.

## Consequences

| Atlas luminance, two thirds less a third (half less a third) | Local | Province |
|---|---|---|
| Steepest range | +0.4 (0.0) | +0.9 (+0.5) |
| Same belt | +0.7 (+0.4) | +0.8 (+0.4) |
| Volcano | +0.6 (+0.4) | +0.5 (+0.3) |

- Maps drawn coarser now read at most 0.9 levels brighter (2.2 before); the
  remainder comes from relief their pixels average away.
- A region keeps its tone within 0.6 levels up to 0.67 of its spacing, as before.
  Coarser still, it reads darker (1.3-2.2 levels at 1.33 of its spacing), through its
  colours rather than its shading; the app draws no region that coarse.
- In the app, the coarsest province and local map draw a denser valley network: on
  its own 200,000-node planet their contrast about the 3-pixel mean rose from 4.1
  and 3.8 to 4.7 and 4.6, and their tone stayed within 0.2 levels. The coarse
  windows carve up to four times as many cells: the app took 7 s longer to build the
  province, of three minutes with its tiles, and 3 s longer for the local map, of
  four.
- On the test planet, a level-1 map at 18.75 km pixels holds valleys 9 % shallower
  on average than the same map at 4.7 km averaged to them (18 % deeper before): the
  rough relief they cut is still sampled at the pixels.
