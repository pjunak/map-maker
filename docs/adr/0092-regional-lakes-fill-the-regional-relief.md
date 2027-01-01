# ADR-0092: Fill regional lakes on the regional relief, with refined outlines

- Status: accepted (experimental product path)
- Date: 2026-10-12
- Extends ADR-0086 (blended tiles) and ADR-0088 (nested levels); applies the
  outline refinement of ADR-0090 to lakes.

## Context

Regional windows drew a parent lake where the parent's lake cover exceeded 0.15
and the window relief lay no higher than the lake level. The cover is
triangle-linear on the parent mesh (about 24 km at 800k nodes), so its contours
are straight inside each parent triangle. Wherever the relief stayed below the
level beyond that contour, shores became straight edges 25–50 km long. Inside
wonder zones the gate was widened to the parent triangles touching the lake,
whose outer edges are straight too.

Tiles also fix parent lake nodes as water. They held them at the full lake
level, but tiles erode the surface without volcanoes and wonders, which windows
add back. A crater lake was therefore held a crater's depth too low in the
tile's frame, and appeared up to about 1,200 m below its own level in the
window. Tiles then eroded towards these pits.

Finally, the fixed lake area is the parent cover above 0.5, so tile lake flats
traced the same straight parent contours.

## Decision

1. **Lakes fill the window relief.** A lake is the window ground at or below
   its level (within 2 m) that is connected to the lake's core (where tiles hold
   the parent lake) and lies in a basin spilling no lower than the level. Shores
   are contours of the regional relief, and open lakes do not run down their
   outlet valleys. The wonder-zone widening is removed: crater and chasm lakes
   follow the sharp relief through the same rule.
2. **Lakes drain their basins.** Where a window holds a closed lake, river and
   pond routing ends in it, so its basin drains into it instead of filling to
   its rim, and no playa is drawn above it. Ponds are measured with open lakes
   as sinks too. Rivers route through an open lake, so its outflow keeps its
   upstream area. Where the window basin spills above the lake's level, the
   outflow is lowered to the level along the basin floor from the lake to the
   pour point and beyond, for routing only. The basin then drains into the
   lake rather than across a filled flat towards the pour point.
3. **Tiles hold lakes in their own frame.** A lake node is held at the lake level
   minus the young relief (volcanoes and wonders) the tile leaves out. Level
   parents carry the planet's young relief on top of their surface, as the planet
   does, so levels 2 and 3 agree.
4. **Lake outlines are refined below the parent spacing.** The parent lake cover
   is sampled at points displaced by the nested domain warp of ADR-0090. Octaves
   start at 4 parent spacings with an amplitude of 0.25 spacings (stage
   `planet.lake-outline`) and stop at twice the level spacing. Every level
   samples the planet's lakes, so a finer level only adds octaves.
5. The regional tile algorithm becomes `planet-blended-tiles-v7`.

## Consequences

- Lake and salt-pan shores bend with the relief and with outline detail at every
  level; the parent's straight triangle edges no longer appear.
- A lake can move by up to about half a parent spacing from its parent nodes,
  which the parent does not resolve. The world map keeps the parent outline.
- Lakes are bounded by the regional relief: one can shrink where the window
  relief drains it, or grow over low ground beside it, compared with the parent.
- Where the relief is smooth or planar at the level's resolution, shores are
  smooth too; finer detail comes from finer levels.
- Crater regions lose the rugged relief that tiles had eroded towards the pits.
- An open lake's outflow can cross a pass above the lake's level that the
  displayed relief does not cut, since only routing lowers it.

## Revision 2026-12-03: within the parent's outline the level holds the water

Tiles `planet-blended-tiles-v44`.

**What was wrong.** Whether a parent lake stood in a window was decided by the spill
test alone: ground at or below the level counted as lake only where the window's own
routing filled it to the level. That fill depends on how far the window routes (1.25
window radii). Where the tiles hold a lake's bed far below its level and a window's
routing rim crosses that bed, the rim drains the lake and the window drops it, while a
window placed a few kilometres away keeps it. On a 3.2M-node planet of v56, three
province windows (25 km radius) of the same ground about lake 152 (6,067 km², level
1,014.7 m, bed 21 to 245 m below it on the tiles) showed it: two drew lowland with a
river where the third drew 76 km² of lake.

**Decision.** Within the parent's lake outline (cover above 0) the parent's level holds
the water: ground at or below the level, connected to the lake's core, is lake, and the
window's routing is not asked. Beyond the outline the spill test stays, so water still
does not run out down the outlet valley. This is the zoom rule of ADR-0048 and ADR-0086
applied to lakes: the level above says a lake stands there, and a finer map draws it.

**Measured** on 36 province windows of that planet (three overlapping windows on each
of twelve sites: four steep summit pairs, five planet lakes, three basin floors):

- the case is closed: both windows draw the 76.2 km² (0.1 and 0.3 km² in one only,
  before 0.6 and 75.9);
- lake drawn in one window only, on ground two windows share: 0.84 % of the lake area
  (50.5 of 6,024 km²), before 2.51 %; no lake over 1 km² stands in one window only;
- heights are unchanged (0.00 m in every window);
- lakes that windows had jointly cut are drawn larger: lake 115 by 204, 441 and
  491 km² in its three windows (they lie within 33 km of each other and lost the same
  part across their rims), 1,392 km² over all windows; four other sites change by
  under 7 km² or not at all.

**Rejected.** Dropping the spill test everywhere and confining water to the outline
closes the case too (0.71 %) but removes up to 445 km² of lake that the tiles hold
beyond the parent's outline. Walling the routing rim at the lake's level, inside the
outline only, does not close it (the water leaves across low rim ground just outside),
and walling every rim cell changes agreed lakes more (lake 115 by 283 to 920 km²).

**Consequences.**

- A parent lake now stands in a window even where the tiles' own ground would drain it
  (on lake 152 the tiles' sill lies 8 m below the level), so an outflow can start that
  much below the lake's surface.
- Two things still depend on a window's routing reach and are
  [accepted for now](../strategy/accepted-for-now.md): a river head starts 1 to 6 km
  further down in a window whose reach cuts off part of its catchment, and whether a
  hollow counts as a pond or a filled plain follows the catchment a window sees.
- Whether the tiles really drain lake 115 beyond 31 km was not determined (the run
  with a doubled reach needs 4.8 GiB, which the machine did not have free).

**Reproduce.** The measuring scripts and their logs are kept, outside Git, under
`artifacts/research-notes/gates-batch-2026-12-03/z3/`: `z5win.py` builds the three
windows of a site in one process, `z6diag.py` rebuilds them with a rule patched in
memory (`Z6FIX=union` is this decision, `cover`, `rim` and `rimall` the rejected
ones), `z6eval.py` and `z6pairs.py` compare lakes and heights between windows. The
test `test_a_parent_lake_stands_alike_in_windows_whose_reach_cuts_its_bed` holds the
case on a synthetic lake.

## Revision 2026-12-30: a lake spreads at its own level only

**The fault.** Each cell of a window took the level of the parent lake nearest to it. On the
owner's world at level 1 (143° E, 18° N) low ground near sea level beside a salt lake at 1 m lay
nearer to a lake at 55.7 m, so it held 55 m of water that belonged to no lake. As an open lake
that water needed an outlet, the outlet cut the divide of 66 m, and the planet's great river
(12,000 to 15,000 nodes of the planet's mesh) drained through it into the salt lake.

**Decision.**

- Water spreads from the cells that surely hold a lake (`core`) at that lake's level, and nowhere
  at another's. The rules of this document stay: connected ground up to the level plus the shore,
  inside the lake's own outline or in a hollow that fills to the level. Every lake takes its own
  outline first; a hollow two lakes could fill goes to the lower one. A window cell knows the
  core cell its water came from, and with it the lake's level and whether the lake is salt.
- The basin of a lake fills to that lake's level, not to its rim (`lake_brims`): what a salt lake
  gathers leaves by the air. Without this, a lake whose way out leads into a salt basin, or whose
  divide the regional relief wears below its level, floods the whole basin.
- An open lake above a salt lake runs into it. Its outflow was looked for without the salt lake
  as an end, so it was cut through the rim of the closed basin instead.
- Lakes of different levels that touch have an outlet each, also where a drawn river leaves one
  of them (`outlet_walls`).

Regional tiles become `planet-blended-tiles-v47`.

**Reproduce.** `test_low_ground_by_a_salt_lake_holds_no_water_of_a_higher_lake` fails under the
former rule. The traces and windows are described in the
[report](../research/regional-maps/2026-12-29-regional-levels-read-from-earth.md#on-the-owners-world).
