# ADR-0184: Drawn lakes are cut below their lowest rim

- Status: accepted (experimental product path)
- Date: 2026-11-25
- Builds the lakes of the geology recipe of
  [ADR-0181](0181-geology-recipe-version-3.md) on the planet relief of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md), with the drawn rivers of
  [ADR-0183](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md).
  A recipe without lakes builds exactly what it built before, so the relief algorithm
  stays `sphere-mesh-stream-power-v56`.
- Evidence: [drawn lakes](../research/2026-11-25-drawn-lakes.md).

## Context

Recipe version 3 carries lakes, each an outline with an "always full" flag and no
authored depth or level, but the planet refused them, and refused rivers that end in
or cross one. The planet has no lakes after erosion: closed depressions fill every
step, and lakes come afterwards from young depressions (rifts, sags, glacial scour)
that `balance_lakes` fills by inflow against evaporation. A drawn lake must become one
of those lakes, at a place the climate may not favour, and rivers must be able to end
in it and run through it.

The 2026-11-24 design trials (relief v55, synthetic world, 40,000 and 80,000 nodes)
compared a basin cut only after erosion (its site stood 507–628 m above the cut
level), a level held fixed during erosion (0–27 % of the outline under water) and an
outline without uplift during erosion followed by a cut (100 % open in a wet climate,
57–92 % closed in a semi-arid one, 0–3 % in a dry one).

## Decision

1. **During erosion** the outline gets no uplift, fading to the surrounding uplift over
   one mesh spacing outside it, measured from the outline, so a coarse mesh with no
   node inside still lowers the ground there. The outline's nodes are left out of
   province calibration's measures.
2. **On the final ground**, after volcanoes, wonder relief and crater floors, the bed is
   cut as a paraboloid from 0.5 m below the lowest land rim node at the outline to
   `LAKE_BED_M` = 100 m below it at the node deepest inside; it only lowers. Young
   depressions are zero on the lake and its rim, so the lowest rim stays the rim the
   bed was cut below.
3. **Water** comes from `balance_lakes`: a lake fills by its climate; an always-full lake
   (a depression holding one of its nodes) is held full to its spill whatever the
   balance (labelled fantastic: water from nowhere), its outflow its inflow less its
   evaporation, never below zero.
4. **Checks against the world**, before any heavy work: an outline that crosses itself
   or does not lie wholly on land, and lakes that overlap, are refused with a message
   naming the lake.
5. **Build size.** A lake needs `MIN_LAKE_NODES` = 8 nodes of the final mesh inside its
   outline. A smaller one is skipped (no fade, no basin, no water) and reported with
   the build size expected to hold it; nothing is refused for size. Coarser meshes
   fade the uplift of every lake the final mesh holds and treat it as a lake only where
   they have 8 nodes of their own.
6. **Rivers.** A river may end inside a lake (at the first point of its line in the
   lake) and may run through one, entering and leaving at most once; entering twice is
   refused. Lake nodes are left out of a course: it is cut into a stretch draining into
   the lake, with no level to stay above, and a stretch from the outlet (the first path
   node past the lake) that starts below the lake. During erosion that is the lake node
   before the outlet; on the final ground the rule reads the lake's nodes at its lowest
   rim, so the outlet stands at least 0.5 m below it and the lake spills into the
   course. Lake nodes are neither lowered nor used as neighbours (`CoursePaths.skip`).
   A river ending in a lake the mesh does not hold is not enforced on that mesh.
7. **Report.** `metrics.structures.lakes` lists every lake: built or skipped, nodes
   inside and the size it needs; for a built lake the level, area, closure and outflow
   of the lake water over its outline, the share of the outline under water, water
   outside the outline and the rim the bed was cut below. A lake is honoured when built
   and at least half its outline is under water; otherwise a warning says why. The
   command line and the Generate step print the lake lines after the river lines
   through one shared use case (`structure_report`).
8. **Maps.** A drawn lake is a planet lake: maps and regional tiles show it as water at
   its level by the existing machinery, and tiles cut a river through it at the lake
   (ADR-0183, revision 2026-11-25).

## Alternatives considered

- **A basin cut only after erosion:** the site stood 507–628 m above the cut level, so
  the cut was a pit, not a lake in a valley.
- **A level held fixed during erosion** (as regional tiles hold parent lakes): 0–27 % of
  the outline was under water; the land around eroded below or rose above the level.
- **Holding a river into a lake 0.5 m above the lake's lowest rim**, as a tributary is
  held above its trunk: the river is usually that lowest rim, so it stood above its own
  valley and its water left it (a feeder followed 32 % of its line).
- **An authored depth or level:** regional maps draw a lake as water at its level, so
  depth barely shows; a level would fight the climate and the rim.

## Consequences

- A recipe without lakes builds the same planet bit for bit, and a recipe with rivers
  and no lakes builds the same planet as before; no version moves.
- A lake the climate does not fill stays partly dry or closed and is reported so; an
  always-full lake is full in any climate.
- A lake's level is its spill, not authored; an open lake drains at its lowest rim, at
  the outlet of a river drawn through it.
- A drawn river descends at least 0.5 m per node, so a long one across lowland reaches
  the 1 m land floor before it reaches its lake. Then the lake, standing at its rim,
  floods back up the river's valley: on four-shores a 114,000 km² outline on a
  13,000 km river held 630,000 km² of water at 200,000 nodes and 900,000 km² at 50,000.
  Reading the lake below the river entering it instead left no water at all. Not
  solved here: an open defect, and the remedy is the next package.
- A regional tile holds a parent lake's water at its level less the young landforms
  sampled there, so its surface is uneven by up to about 0.8 m; a river through the
  lake can then leave the tile's lake by another outlet (one of three synthetic sites;
  accepted for now).
- The editor has no tool to draw lakes yet; lakes are written in the recipe file.
