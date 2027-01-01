# Geographic context

The **Geographic context** tool measures a drawn world on a latitude-longitude grid: land coverage,
connected water, openings between cells, distance to the shore and exposure to water. It is for
inspection and export. The planet does not read it: it measures its own coast distance, climate
and runoff ([planet guide](world-planet.md)).

## In the app

1. Open or import a world ([world guide](terrain-worlds.md)) and check its frame and radius.
2. Open **Geographic context** under **More tools** and choose the grid: **Coarse**, **Standard** or
   **Fine** have 90, 180 or 360 rows, which are cells of 2°, 1° or 0.5°.
3. Click **Generate context**. The status bar shows progress; **Cancel** stops at the next
   checkpoint.
4. Choose **Context** above the map and a layer ([below](#what-the-layers-mean)). The compass
   selector turns the exposure layers. Hovering reads the cell.
5. **Export context…** writes a new folder with the inputs, arrays, previews and a manifest. A
   cancelled or failed export has no `context.json`.
6. **Open context…** reads a `context.json`, checks it and restores the inputs and layers. Saving
   the world afterwards asks for a new `.world.json`.

Changing the source, assignments, frame or grid discards the result in memory. The Geology step can
show a context layer behind its map.

## On the command line

```powershell
map-maker world context examples/world/four-shores.world.json --output artifacts/four-shores-context --latitude-cells 180
map-maker world inspect-context artifacts/four-shores-context
```

`--latitude-cells` takes 4 to 360 rows (180). The output folder must not exist. `inspect-context`
verifies a folder or its manifest. Nothing here is random, so there is no seed.

A build is not completed when the terrain sources or the runtime change while it runs. A bundle
made by other software versions still opens, and the command says so; exporting it again needs
the software that made it. Only context format 4 opens.

## What the layers mean

| Layer | Meaning |
|---|---|
| Land coverage | Share of land in each cell, 0 to 1, tiny islands and holes included. |
| Connected water | Water bodies joined across the map's edge. A cell shows the body with the most area in it. |
| Water openings | Cell edges: blue fully open, orange partly, dark closed. Hover gives the widths in km. |
| Water connectivity | Blue: one piece of water in the cell; gold: several; green: dry. Pink: a body whose links are unresolved. |
| Shore distance | From 0 km (cream) to 3,000 km and more (purple), lake shores included. Hover gives the bound of its error. |
| Water exposure | Share of water looking in the chosen direction, near water counting more. Land does not block the view. |
| Exposure support | How much of that view lies in mixed coastal cells. Not an error bound. |
| Resolution support | Orange: no land at the cell's centre; cyan: no water there; violet: separate waters in one cell; amber: other mixed cells. |

Water IDs are ranked by area. They belong to one result and are not names of seas.

## How it measures

- **Grid.** Cells cover the whole sphere; longitude wraps. Cell area is
  `R² · Δλ · (sin φn − sin φs)`. At most 360 by 720 cells. Coastal cells are cut with the drawn
  shapes, and land and water areas match the source within `max(sphere area · 1e-9, 1e-8 km²)`.
- **Openings.** Each cell stores the longest continuous wet stretch of its east and south edges,
  in km along the edge. Separate gaps are not added. Touching at a point, or at a pole, does not
  connect waters. An opening is not a strait's width, a depth or a passage.
- **Water pieces.** Each separate piece of water in a cell is a node, and each shared wet stretch
  of an edge a link, so two waters in one cell are never joined by mistake
  ([ADR-0078](adr/0078-retain-water-piece-connectivity.md)). Slivers too thin to cut exactly are
  listed as `fragmented_bodies`; a reader must check that list before tracing routes.
- **Shore distance.** To the nearest point sampled on the shore, with gaps of at most 25 km and a
  quarter of a cell. It is never too short, and too long by at most half the largest gap. A world
  without shores has no distances (NaN).
- **Exposure.** Along great circles in eight compass directions, up to 3,000 km (or a quarter of
  the way round a smaller world), with 32 to 256 samples weighted `exp(−3 · d / range)`. It is
  not a forecast of wind or rain.

**Limits of one run:** 500,000 shore samples, 500,000 water pieces, 1,000,000 links, 4,096 pieces
in a cell, 2,000,000 clipped points and 8,192 wet stretches on one piece's edge. Single geometry
operations cannot be interrupted.

## Export contract

The [context schema](../schemas/world/context-v4.schema.json) owns the manifest: algorithm, input
and output hashes, runtime, grid, water bodies, checks and limits. `input_sha256` identifies the
source, settings and algorithm, `context_sha256` the whole manifest.

| File | Contents |
|---|---|
| `input.world.json` | The world, complete. |
| `geography.npz` | Grid arrays, below. |
| `exposure.npz` | `shore_distance_km` Float64 [rows, columns]; `water_exposure` and `exposure_mixed_support` Float32 [8, rows, columns], in the order N, NE, E, SE, S, SW, W, NW. |
| `connectivity.npz` | Water pieces and links, below (`cell-water-pieces-v1`). |
| `land.png`, `water.png`, `support.png`, `gateways.png`, `shore-distance.png`, `exposure-north.png`, `exposure-support-north.png`, `connectivity.png` | Previews at the grid's size; `gateways.png` has three pixels for each cell. |
| `context.json` | The manifest, written last. |

`geography.npz` (rows run north to south, columns along the source frame from west to east):

| Field | Type and shape | Meaning |
|---|---|---|
| `land_fraction` | Float64 [rows, columns] | Share of land |
| `water_body` | Int32 [rows, columns] | Largest water body; 0 is none |
| `support_flags` | UInt8 [rows, columns] | Bits: 1 mixed, 2 separate waters, 4 no land at the centre, 8 no water there |
| `cell_area_km2` | Float64 [rows] | Area of a cell in the row |
| `latitude_deg`, `longitude_deg` | Float64 [rows], [columns] | Cell centres; longitudes in [−180°, 180°), not always sorted |
| `east_opening_km`, `south_opening_km` | Float64 [rows, columns] | Longest wet stretch of the edge; the last south row is 0 |

`connectivity.npz`, with `N` pieces and `M` links:

| Field | Type and shape | Meaning |
|---|---|---|
| `cell_offsets` | Int32 [rows · columns + 1] | Where each cell's pieces start, row by row |
| `water_body` | Int32 [N] | Water body of the piece |
| `area_km2` | Float64 [N] | Its area on the sphere |
| `sample_uv` | Float64 [N, 2] | A point inside, in the unit frame (u east, v south); not a centre |
| `link_nodes` | Int32 [M, 2] | The two pieces, stored once, towards east or south |
| `link_axis` | UInt8 [M] | 0 east, 1 south |
| `link_interval` | Float64 [M, 2] | Start and end on the unit edge, north to south or west to east |
| `link_width_km` | Float64 [M] | Length of the shared stretch |

Load the archives with `allow_pickle=False`. Opening a bundle checks names, sizes, hashes, types,
ranges and geometry, and rebuilds the links from the source. Files are bounded: manifest 4 MiB,
world 32 MiB, `connectivity.npz` 64 MiB, others 24 MiB.

The reasons are in [ADR-0073](adr/0073-generate-spherical-geographic-context.md) and the
[authoring decisions](decisions/authoring.md), the measurements in the
[water-piece report](research/authoring/2026-09-25-water-piece-connectivity.md).
