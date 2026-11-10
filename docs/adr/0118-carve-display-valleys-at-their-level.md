# ADR-0118: Carve display valleys at their level's resolution

- Status: accepted (experimental product path)
- Date: 2026-11-09
- Amends the [ADR-0112 revision](0112-regional-waters-on-sphere-cells.md#revision-2026-10-27-display-valleys-on-the-cells)
  (display valleys on the routing cells); follows
  [ADR-0116](0116-shade-level-one-slopes-in-full.md) and
  [ADR-0117](0117-display-detail-steepens-like-resolved-relief.md).
- Decisions 1 and 3 amended by
  [ADR-0121](0121-carve-display-valleys-on-level-cells-at-any-pixels.md): maps drawn
  coarser than a third of the spacing carve on the level's cells too.
- Valley depth amended by [ADR-0122](0122-display-detail-adds-earths-relief-below-each-mesh.md):
  valleys cut at most 20 times the detail their level's band adds.

## Context

A window shades valleys its mesh cannot resolve. It carves them into its roughened
relief with four implicit stream-power steps on the routing cells its hydrology
builds, which take the ladder size nearest its pixels. Each channel is cut at most
as deep as the detail amplitude and widened by a Gaussian of 1.3 pixels.

The app draws every level at 900 pixels over radii that span a factor of ten, so a
level's pixels range from about two thirds of its mesh spacing to a fifteenth of
it. A cell's carving rate grows with the square root of the number of cells that
drain through it, so channels start where a few cells drain together, and on finer
cells the network grew denser. Each valley also narrowed with the pixels. Its
walls steepened, adding rock, shedding snow and darkening the hillshade. On
Aethelara (`planet-3200k-v31`, `v23` tiles), mean atlas luminance over a window's
land, at pixels from a third to a fifteenth of the spacing:

| Site, level | 1/3 | 1/8 | 1/15 |
|---|---:|---:|---:|
| Steepest range (129.966° W 1.862° S), local | 47.2 | 41.7 | 37.7 |
| Same, province | 44.6 | 39.2 | 35.9 |
| Same, region | 44.0 | 41.8 | 39.8 |
| Same belt (132.564° W 4.253° S), local | 52.8 | 50.5 | 48.9 |
| Volcano (117.091° W 22.238° N), local | 40.6 | 37.8 | 36.0 |

At the steepest range's local map, drawing without valleys changed the luminance
by −0.3 between a third and an eighth of the spacing, against −5.5 with them. Only
three detail octaves, or no final half-pixel smoothing, made no difference. A local
map drawn at an eighth of its spacing read 4-6.5 levels darker than its province.

## Decision

1. **Valleys belong to the level.** They are carved on the world's cells of the
   ladder size nearest a third of the mesh spacing, or of the pixels when those
   are coarser (`valley_cell_m`). Windows reuse their routing cells when those
   have that size and otherwise build a disc of the same world grid
   (`valley_cells`). A window drawn at any pixels finer than its level's valley
   cells carves the same valleys.
2. **Valleys are as wide as their cells.** The incision is widened by a Gaussian of
   1.3 valley cells, in metres, instead of 1.3 pixels.
3. At pixels a third of the spacing or coarser nothing changes; this is the
   resolution at which ADR-0116 and ADR-0117 matched the levels' tone and texture.
   Tiles and exported relief do not change; only drawn images do.

## Alternatives considered

Measured on the steepest range's local map, from a third to an eighth of its spacing:

- **Valley width in metres alone** (cells of the pixel size): −1.5 levels instead
  of −5.5.
- **Valley cells of the level alone** (widened 1.3 pixels): −2.6.
- **A slope factor by pixel size**, scaling drawn slopes as finer meshes' are
  scaled (ADR-0105): it would hide the denser network rather than remove it. Not
  tried.

## Consequences

| Mean luminance at 1/3, 1/8, 1/15 of the spacing | Local | Province | Region |
|---|---|---|---|
| Steepest range | 47.2, 46.7, 46.5 | 44.6, 43.8, 43.5 | 44.0, 43.7, 43.5 |
| Same belt | 52.8, 52.2, 51.9 | 54.2, 53.6, 53.3 | 50.5, 50.6, 50.6 |
| Volcano | 40.6, 39.9, 39.7 | 55.2, 54.7, 54.6 | 65.0, 65.0, 65.0 |

- A map keeps its tone within 1.1 luminance levels from a third to a fifteenth of
  its spacing. A local map drawn at an eighth of its spacing reads 0.0, −3.9 and
  −2.6 levels against its province drawn at a third (−4.3, −6.5 and −5.0 before);
  at a third the levels compare as in ADR-0117.
- Below a third of the spacing, maps magnify: valleys and detail keep their size in
  metres. The local map's texture about its 3-pixel mean at the steepest range falls
  from 12.1 at a third of its spacing to 5.9 at a fifteenth. Finer drainage than a
  local map's would need a finer level or zoom-driven enrichment (ADR-0048).
- Maps drawn coarser than a third of the spacing still carve sparser valleys and
  read brighter: at two thirds of the spacing, the steepest range's local map reads
  2.0 levels brighter and its province 2.8.
- Fine-pixel windows carve fewer cells than they have pixels; they build a second
  cell disc for it.
