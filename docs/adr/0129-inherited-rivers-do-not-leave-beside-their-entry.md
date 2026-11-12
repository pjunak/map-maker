# ADR-0129: Inherited rivers do not leave beside their entry

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines the entry walls of the inherited rivers in
  [ADR-0112](0112-regional-waters-on-sphere-cells.md) (rim walls, entry walls);
  found while measuring
  [ADR-0128](0128-meanders-that-agree-between-overlapping-windows.md).
- Evidence: [inherited rivers that drained back out](../research/2026-11-11-inherited-rivers-that-drained-back-out.md).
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
