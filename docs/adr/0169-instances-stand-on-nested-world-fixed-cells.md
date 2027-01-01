# ADR-0169: Instances stand on nested world-fixed cells

- Status: accepted (implemented: `pipeline/planet_instances.py`, package LW-I2)
- Date: 2026-11-18
- Evidence: [land cover and tree instances](../research/living-world/2026-11-10-land-cover-and-tree-instances.md),
  [open decisions](../research/living-world/2026-11-10-living-world-open-decisions.md) (tree edges),
  [synthesis](../research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md) (proposal C).
- Plan: [track I](../strategy/living-world/work/i-map-content.md), package LW-I2.

## Context

Single trees must be the same on every map that shows a place, and none can be
stored. Parchment tree symbols come from a running random generator today. The
prototype placed points on nested cells of a cubed sphere: overlapping windows gave
identical points, coarser zooms exact subsets, at 200,000 trees a second.

## Decision

1. Instances are points hashed from nested cells fixed to the sphere: level k has 2^k
   cells along a face edge (4.49 m at level 21 on a planet of 6,000 km radius).
2. A point shows when its rank is under the density of its place times the budget of
   the zoom, so a coarser set is a part of a finer one.
3. Thinning and ordering use separate hashes, and density is corrected for the size
   of the cell; without that it drifts by up to 30 %.
4. A level's instances follow that level's cover (ADR-0168). Single trees are always
   local.
5. Trees, map symbols and later rocks are streams of the same generator.

## Alternatives considered

- **A distance-to-border search for stand edges:** edges thin through the continuous
  tree share instead, with no search.
- **Stored instances:** a 2 km window holds hundreds of thousands of trees.

## Consequences

- Gates: identical points in overlapping windows, the subset property, density error.
- Natural clumping needs tuning by eye.

## Implementation references

- `instances` in `pipeline/planet_instances.py` finds a stream's points in a cap or
  on the whole sphere. A cell keeps its parent's point when that lies inside it and
  otherwise places a new one by a hash of the cell, so points are carried down from
  their cell of birth and nothing beyond the cell is needed.
- The rank is 4^(f - 1) (1 + 3 mark) for first level f: the points ranked under t
  number t per level-0 cell, so any budget, not only powers of four, keeps a coarser
  zoom a part of a finer one. Shown points: rank under density x budget x the area
  of a level-0 cell at the point.
- Trees (level 21, 3 m gap) drop a candidate with one of smaller order within the
  gap; the share the gap keeps is measured once on square cells against gap squared
  over cell area (`gap_survival`) and divides the density.
- `adapters/map_instances.py` gives each parchment symbol kind its own stream at a
  budget of one symbol per spacing squared of the map's pixels (on the world map by
  pixel area up to 60 degrees of latitude). Local maps with pixels of 5 m or finer
  draw single trees at the density whose crowns (3-6 m radius) cover the local
  level's tree cover; the crown share replaces tree cover in the atlas colours.

