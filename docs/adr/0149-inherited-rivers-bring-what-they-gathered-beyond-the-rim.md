# ADR-0149: Inherited rivers bring what they gathered beyond the rim

- Status: accepted (experimental product path)
- Date: 2026-11-17
- Refines how windows take in the parent's rivers
  ([ADR-0112](0112-regional-waters-on-sphere-cells.md), decision 4, and
  [ADR-0129](0129-inherited-rivers-do-not-leave-beside-their-entry.md)); fixes the
  overlapping-window defect that the coverage of
  [ADR-0147](0147-plains-rise-inland-and-ranges-cluster.md) exposed.
- Revised 2026-12-03: where windows still rank a confluence differently
  ([revision](#revision-2026-12-03-where-windows-still-rank-a-confluence-differently)).

## Context

A window routes its waters within 1.25 radii of its centre. Each parent river step
that crosses into that circle brought in the drainage area of its upstream node,
the last parent node outside. That area includes the node's own ground: its share
of the mesh, which lies about the rim, partly inside the circle, where the window
routes it again, and partly beyond. A node with no river above it still entered as
a river of its own area.

With ADR-0147's coverage of ranges, two overlapping 300 km windows 120 km apart
over the regional tests' synthetic parent (20,000 nodes 160 km apart, 25,500 km²
each) disagreed at a confluence 222 km from window A's centre. Just beyond A's
rim, a parent node with no river above it entered A as an 18,384 km² river and
joined one branch, giving it 26,176 km² against the other's 14,107. Window B held
that ground and drained 2,305 km² of it into the same valley, 10,097 km² in all,
so B continued the other branch. The traced lines bent up to 254 m apart there,
where they otherwise agree within the few metres each window's map plane bends
them by, so the test parent had kept the old coverage.

## Decision

1. **What a river brings in.** A parent river crossing into a window's routing
   circle brings what it gathered beyond the node it last passes outside: that
   node's drainage area less its own area, and the present climate's water less
   that area times the node's present runoff weight (`river_crossings`). A node
   with no river above it brings nothing. Its ground beyond the rim is hillside
   like all other ground there that no river carries in; inside the rim the window
   routes it.
2. **Unchanged.** Exits keep all the water they carry, so where rivers leave the
   rim stays open as before. Tiles and level parents take the planet's rivers in
   as before (`parent_inflows`); a level parent's patch reaches far enough beyond
   the area it serves that the planet's rivers enter outside it.
3. **Identity.** Window outputs change: `planet-blended-tiles-v32`. Tiles are
   unchanged.

## Alternatives considered

- **Subtracting only the share of the node's ground inside the circle**, so
  nothing is counted twice. A still gave the branch about 18,500 km² against B's
  10,097 and kept the other branch: the parent puts all of a node's ground at the
  node, where the window's relief drains it into several valleys.
- **Ranking branches by something other than discharge.** Main stems and meander
  wavelengths both follow discharge; ranking alone would leave bends and widths
  differing.

## Consequences

- The overlapping windows over the regional tests' parent trace the same lines
  to under 0.1 m with ADR-0147's coverage (254 m before), and the test parent no
  longer pins the old coverage.
- On Aethelara (`planet-3200k-v45`, 141 km² per node), 40 level-1 windows 150 km
  in radius at random sites over 300 km inland see 1,141 river steps cross in,
  466 of them from nodes with no river above. Inflows the region maps draw lose a
  median 0.45 % of their water (p90 9.7 %, at most 30 %), and 2 of 83 enter below
  the size the map draws. Province and local maps take rivers in from level
  parents whose nodes hold about 25 and 1 km², an eighth and a twentieth of the
  land those maps draw rivers from at the mean runoff.

## Revision (2026-12-03): where windows still rank a confluence differently

Bringing in only what a river gathered beyond the rim did not settle every
confluence. Over the regional tests' parent with the old rates and today's belts,
a 44,975 km² parent river crossed the two windows' rims at points of its 160 km step
60 km apart. The tiles cut the river's channel along the step only into the ground
they start from, and their erosion moves the valley off it: along this step the
window relief stands 30–115 m above the lowest ground within 40 km, and the routed
river runs up to 97 km off the step. From A's entry the relief led the river into
one branch of a confluence below, from B's into the other, and the lines were drawn
up to 306 m apart (4 of 7,140 points).

Windows still take rivers in where the parent's step crosses their rim. They now
draw main stems in stretches between confluences, so lines agree whichever branch
continues (0 of 7,568 points apart;
[ADR-0112 revision](0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).
Holding each inherited river to a course fixed to the world along its step was
tried and rejected there: it drew straight rivers over filled ground. Discharges,
and so widths, still follow each window's water (at most 79 % apart on shared
river cells, 0.03 pixel in width at 160 pixels).
