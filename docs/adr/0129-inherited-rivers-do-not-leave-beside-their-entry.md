# ADR-0129: Inherited rivers do not leave beside their entry

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines the entry walls of the inherited rivers in
  [ADR-0112](0112-regional-waters-on-sphere-cells.md) (rim walls, entry walls);
  found while measuring
  [ADR-0128](0128-meanders-that-agree-between-overlapping-windows.md).
- Evidence: [inherited rivers that drained back out](../research/regional-maps/2026-11-11-inherited-rivers-that-drained-back-out.md).
- Refined by [ADR-0138](0138-erosion-weights-runoff-weakly.md): the stretch of rim
  closed doubles with each pass, as a river whose valley ran along the rim still
  leaked out after four.

## Context

A window takes each parent river that crosses its routing circle in near the
crossing. Beyond the circle the ground is a wall as high as the highest ground
inside beside it, so water leaves only where a valley reaches the rim, and
within a parent spacing of a big river's entry the rim is raised above any
spill, so the river cannot leave where it came in.

Two local maps of Aethelara's basin plain 8 km apart drew its 28,000 km² river
differently: one drew it across the map, the other only a 2,000 km² tributary
along that course. The second window took the river in on a plain level to a
few centimetres, beside the planet channel cut 2.4 m into it. The channel
crossed the rim a kilometre from where the parent's river does, beyond the entry
walls, and a sill 1.8 m high inside separated that reach from the rest. The
river filled the reach and left across the rim, up its own valley.

## Decision

1. **Sealed entries.** After routing, where the water entering a window as a
   river of the drawn size leaves across the rim nearer to where parent rivers
   enter than to where they leave, the rim within a parent spacing of that
   point is raised like an entry wall and the water routed again, up to four
   times (`sealed_entries`). The river then fills the reach and spills on.
2. **Unchanged elsewhere.** Water leaving nearer to where a parent river leaves,
   reaching the sea or a lake, and the window's own streams keep their outlets.
3. **Identity.** Window outputs change: `planet-blended-tiles-v29`.

## Alternatives considered

- **Entry walls reaching further.** A fixed reach is either too short for a
  channel that the warps carry further off the parent's crossing or closes the
  rim where small streams leave.
- **Walls along the whole rim but at exits.** Every stream near the rim would
  pond against them.
- **Entering only where the water runs inward.** On the plain no cell within
  1.3 km of the crossing drains more than 1.7 km inward.

## Consequences

- The local maps 8 km apart now both draw the river: their meanders agree
  within a pixel on 0.965 of the shared course (0.20 before), their river ink on
  0.99 (0.63) and their oxbows fully (none before), and their drainage within
  1.5 %.
- Of 25 inflows of rivers of the drawn size in twelve Aethelara windows, 3 had
  left beside their entry, all on the level basin plain: a 2,100 and a
  2,500 km² tributary in shifted province maps and the local map's river. None
  does now.
- Those tributaries now join the provinces' big river, bringing its drainage
  in province maps 12 and 25 km apart within 3 % of each other (5 and 8 %
  before). Their meanders agree on 0.980 and 0.981 of the shared course (0.991
  and 0.959), their oxbows on 0.93 and 0.94 (0.95 and 0.87).
- A window routes again at most four times; the windows measured needed it
  only where a river leaked.

## Revision (2026-12-04): a drawn river leaves a window at its own mouth

Evidence: [what the full suite found on the new relief](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief).

The planet's routing can leave one node of a drawn course out
([ADR-0183](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)). In the
river tests' synthetic world the belt course's node 8 drains to node 10, not 9, so the
parent river crosses a window's rim about 70 km from where the course leaves it. The window
took the course's own mouth for ground beside a river's entry and closed the rim there (the
entry walls and the seal); the carved course filled to a sill along the rim (409.8 m at
level 2, 433.7 m at level 3) and the river left at that sill. Windows kept 1.000, 0.608 and
0.710 of the course at levels 1, 2 and 3 (1.000 at all three on relief v60's parent).

A drawn river leaves a window at its own mouth. The cells beyond the routing reach beside
the last cell of each stretch that leaves (`course_mouths` in `adapters/planet_region.py`)
count as exits, with the cells where the parent's routing crosses the rim, for the entry
walls and for the seal (`window_flow`): the rim there stays open. With the rule the window
keeps 1.000 of the course at all three levels. Lowering the rim wall as well was tried and
is not needed.

Windows of builds with drawn rivers change; tiles, and builds without drawn rivers, do not
(their digests are pinned). The regional algorithm becomes `planet-blended-tiles-v45`.
