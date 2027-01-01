# ADR-0130: Weight inherited drainage by runoff at every level

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines how tiles take the planet's rivers in
  ([ADR-0086](0086-regional-planet-detail-from-blended-tiles.md),
  [ADR-0088](0088-nested-regional-detail-levels.md)) and how windows size their
  rivers (decision catalog D28); replaces the unweighted level-parent drainage
  windows took under [ADR-0128](0128-meanders-that-agree-between-overlapping-windows.md).
- Evidence: [runoff-weighted inherited drainage](../research/regional-maps/2026-11-11-runoff-weighted-inherited-drainage.md).
- Refined by [ADR-0134](0134-maps-draw-rivers-by-the-water-they-gather.md): maps also
  choose which rivers to draw by that weighted drainage, a tenth as large per level.
- Refined by [ADR-0137](0137-maps-draw-rivers-by-the-present-climate.md): maps count
  a river's water by the present climate's runoff, which the maps colour, instead of
  the runoff weights the planet eroded with.

## Context

The planet erodes by drainage weighted by each node's runoff relative to the
land mean, but keeps drainage that counts each node's own area once. Tiles and
level parents weight their own nodes by runoff, as the planet eroded, yet took
the planet's rivers in unweighted, though their code said the inherited area
was "already weighted by the runoff upstream", and cut the planet's channels as
deep as unweighted discharge. On Aethelara a river's weighted drainage is a
median 0.26 of its unweighted drainage among rivers over 10,000 km² (5-95 %:
0.05-3.5): a river through the dry interior counted as 9 times its runoff, the
basin plain's as a third. Windows drew every river's width and meanders from
unweighted drainage times 0.3 m a year, so the dry interior's main river was
drawn at 4,600 m³/s.

## Decision

1. **The planet's weighted drainage.** Each planet node adds what it adds to the
   drainage times its runoff weight, accumulated along the planet's receivers
   (`RegionalParent.runoff_area_m2`); without a climate it is the drainage.
2. **Tiles.** Inherited rivers come in with their weighted drainage, entry walls
   and planet channels are chosen by it, and channels are cut as deep as the
   discharge it gives.
3. **Level parents** route weighted drainage, their own nodes and the planet's
   rivers alike, and keep the unweighted drainage beside it: `area_m2` counts
   each node's own area once at every level.
4. **Windows** route and pick the rivers they draw by unweighted drainage, as
   before, but give each its discharge from runoff-weighted drainage (their
   cells weighted by the parent's runoff, inflows by theirs) times 0.3 m a year,
   Aethelara's land mean runoff being 0.28: widths, meanders and oxbows follow
   the runoff a river gathers.
5. **Identity.** Tiles and window outputs change: `planet-blended-tiles-v30`.

## Alternatives considered

- **Unweighted drainage at every level, tiles included.** The planet eroded by
  weighted drainage, so tiles would erode inherited rivers unlike the planet,
  and windows could not draw rivers by their runoff.
- **Picking the drawn rivers by weighted drainage.** Drawn rivers would thin
  out in dry climates and multiply in wet ones; that changes which rivers a map
  shows and is left to its own decision.

## Consequences

| Aethelara `planet-3200k-v33`, 1,024 pixels | Relief change, RMS | Big river's discharge | River ink | Oxbows |
|---|---:|---:|---:|---:|
| Basin plain region (150 km) | 50 m | 601 → 1,865 m³/s | +34 % | 0 → 65 px |
| Basin plain province (40 km) | 12 m | 283 → 821 m³/s | +67 % | +23 % |
| Basin plain local map (10 km) | 0.1 m | → 850 m³/s | +63 % | +151 % |
| Dry interior province | 0.5 m | 4,571 → 537 m³/s | −58 % | 0 → 8 px |
| Temperate lowland province | 0.1 m | 120 → 49 m³/s | −4 % | 89 → 10 px |

- Nested maps keep the river where the level above draws it: the province's big
  river lies a median 0.8 km from the region's river ink, as before.
- The region map's big river takes another course across the basin plain,
  where its tiles' channels now carry the runoff of a wet basin.
- Composition takes as long as before on cached tiles; every tile is rebuilt.
- Small rivers in dry basins keep being drawn, as narrow lines.
