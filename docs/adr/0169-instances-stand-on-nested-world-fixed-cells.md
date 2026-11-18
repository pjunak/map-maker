# ADR-0169: Instances stand on nested world-fixed cells

- Status: accepted (planned; not implemented)
- Date: 2026-11-18
- Evidence: [land cover and tree instances](../research/2026-11-10-land-cover-and-tree-instances.md),
  [open decisions](../research/2026-11-10-living-world-open-decisions.md) (tree edges),
  [synthesis](../research/2026-11-10-vegetation-and-civilization-synthesis.md) (proposal C).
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
