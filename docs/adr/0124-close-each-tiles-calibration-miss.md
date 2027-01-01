# ADR-0124: Close each tile's calibration miss over two valley spacings

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Refines [ADR-0109](0109-fit-regional-uplift-corrections-along-the-drainage.md)
  and [ADR-0115](0115-resume-regional-calibration-on-the-last-drainage.md) (the
  calibration loop), to keep [ADR-0108](0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md)
  (each level keeps its parent's height at the parent spacing). Replaces the tile
  boundary exchange that [ADR-0113](0113-regional-tiles-on-world-fixed-nodes.md)
  recorded as the next step.
- Evidence: [tile calibration miss](../research/regional-maps/2026-11-10-tile-calibration-miss.md).
- Revised 2026-11-17: held basin plains do not move
  ([revision](#revision-2026-11-17-held-basin-plains-stay-put)).
- Revised 2026-12-03: held plains drain where the planet's do
  ([revision](#revision-2026-12-03-held-plains-drain-where-the-planets-do)).

## Context

Every regional tile fits its own uplift correction (ADR-0109). After five updates
a tile still misses its parent, smoothed alike, by what the last run's drainage
network made of the last correction: 20–130 m RMS at levels 1 and 2 on Aethelara,
up to 300 m at level 3 in threshold terrain. Overlapping tiles share their nodes
and targets (ADR-0113), so where they disagree, they disagree by those misses.

On `planet-blended-tiles-v24`, province windows of 100–150 km at four places
(the basin front at 56.869° E 30.703° N, the steepest range and the same belt at
129.966° W 1.862° S and 132.564° W 4.253° S, the volcano at 117.091° W 22.238° N)
showed:

- overlapping province tiles differed by 48 m on average at the basin front
  (99th percentile 268 m) and 45 m at the volcano, mostly at the parent's scale
  (48 and 55 m RMS after a Gaussian of half the parent spacing). At the steepest
  range and the belt they differed by 5 and 17 m: there the tiles missed their
  parent alike;
- blended, the province missed the planet by 59–174 m RMS in means over the planet
  spacing, and local maps stood above their province by 112 m (steepest range) and
  35 m (belt) in 5 km means, 305 and 132 m on the highest fifth.

Exchanging corrections or heights between neighbouring tiles would make overlaps
agree on a shared value, but not with the parent; at the steepest range they
already agreed and all stood off it. It would also order tile generation. A
correction shared by overlapping tiles calibrated worse and moved the
disagreement (T24).

## Decision

1. **After its last run, each tile closes what it still misses.** Interior ground
   moves by the smoothed miss, the relief smoothed over the parent spacing less the
   wanted surface, taken over the width a correction is fitted on (two valley
   spacings, at least half the parent spacing), in four passes
   (`CLOSURE_PASSES`).
2. **Where uplift built the relief.** The move is scaled by
   `b² / (b² + 50 m²)`, `b` the smoothed height the tile's uplift builds above
   where it drains, as the correction's fit is: plains and deposits stay put.
3. **Drainage holds.** Rivers cut through ground the move raises across them
   (`priority_breach`), hillslopes keep the threshold slope (ADR-0114) and the
   surface is routed again, so every node still drains.
4. **Identity.** Tiles of every level change: the regional algorithm becomes
   `planet-blended-tiles-v25`.

## Alternatives considered

- **Exchanging corrections or heights between neighbours** (domain
  decomposition): agreement without the parent's height, a generation order
  between tiles, and T24's evidence that borrowed corrections calibrate worse.
- **Closing at the parent spacing** (ground moved by its miss smoothed over the
  parent spacing alone): every tile ended within 1–10 m of its parent and the
  basin front's tiles agreed within 15 m on average, but the move erased each
  tile's own valleys a few parent spacings wide for its parent's: relief about
  the parent-scale mean fell by 26–30 %, as much with rivers breached as with
  hollows filled.
- **Scaling each node's height above its receiver** along the run's drainage, so
  every path keeps descending: relief fell by up to 17 %, and threshold slopes
  could not steepen, so ground above 2 km ended 35–53 m low.

## Consequences

| Province windows (level 2) | Basin front | Steepest range | Same belt | Volcano |
|---|---:|---:|---:|---:|
| Overlapping tiles, mean difference (was) | 28.5 (47.6) m | 9.8 (4.6) m | 19.5 (16.7) m | 17.8 (45.3) m |
| The same at the parent's scale, RMS (was) | 17 (48) m | 5 (5) m | 18 (25) m | 12 (55) m |
| Blend against the planet, RMS (was) | 83 (141) m | 143 (174) m | 110 (130) m | 29 (59) m |

- Local maps stand on their province: −4 m (+112 m) at the steepest range and
  −0 m (+35 m) at the belt in 5 km means, within 9 and 2 m RMS (221 and 90 m), so
  their snowlines follow the province's. The belt's local summit stood 7,777 m
  beside its province's 6,289 m; it stands 6,353 m.
- Local tiles end 29–52 m RMS off their parent on average (102–139 m), the worst
  63–74 m (290–299 m).
- Province maps stand where their region does: at the basin front the province's
  highest ground stood 4,016 m where the region's stands 3,514 m, and drew snow the
  region did not; it stands 3,581 m.
- Relief below the fit width is kept: the basin front's tiles keep their relief
  about the parent-scale mean within 3 %; over overlaps it moved by −2 to −3 % at
  three places and from 15 to 13 m on the volcano's gentle flanks.
- Where overlapping tiles' drainage networks differ, they still differ: their
  difference below the parent's scale moved either way (4 → 30 m at the steepest
  range, 34 → 34 m at the basin front) as networks formed anew on the changed
  parents.
- Cached tiles of every level are rebuilt on first use.

## Revision (2026-11-17): held basin plains stay put

Point 2 meant plains and deposits to stay put, but `b` is smoothed across the parent
spacing, so a sediment basin's plain beside hills took up to 0.94 of the move. Where a
tile's relief fell short of the wanted surface, near its rim, the move raised the
plain, and the floor that holds it kept the move from lowering it elsewhere: on the
regional tests' synthetic parent a 400 km tile held its plain up to 55 m above the
planet's 350–385 km from its centre, 1.6 m on average. The move is now also scaled by
1 − basin (basin depth over 200 m), as uplift and starting roughness are, so a full
basin's plain does not move.

On six plain sites of that parent, held plains now stay within 1 m of the planet's
(up to 55, 36, 6 and 4 m at four before). On four level-1 tiles of Aethelara
(`planet-3200k-v45`) on basin plains beside higher ground, plain more than 1 m above
the planet's falls from 6.6, 7.0, 1.9 and 0.1 % to 1.2, 0.7, 0.1 and 0 %, and the
tiles' miss of their parent changes by under 0.2 m RMS. What remains, 0.55 and 0.78 %
of two tiles' plain more than 5 m up and at most 72 m, is ponded and filled during the
erosion run behind ground rising across the plain. The regional algorithm becomes
`planet-blended-tiles-v33`; cached tiles of every level are rebuilt on first use.

## Revision (2026-12-03): held plains drain where the planet's do

**Measure.** A held plain node is land off the tile's rim, off parent channels, with
a full basin. Lake margins are left out: nodes with lake cover where the planet's
ground lies below the lake's level, and nodes the tile's starting surface already
fills to an open lake's level. Ground below a lake fills to it; the 120 m maximum on
tile 1215 below was such a margin, not plain.

**Causes, traced step by step.** Every rise was a pond filled during a route, and
erosion then kept the filled surface as ground: the plain erodes at 3 % of the rate
and its floor holds it.

- Ground rising across the plain's way out. On the basin's margin (basin depth
  50–180 m) uplift of 0.002–0.05 mm/yr raised the sill the plain drains over, 5–150
  km off, 1–2 m per step early in the run. The plain ponded behind it: 16 m on the regional tests'
  parent (tile at -24.46, -47.90, sills 90–150 km off), 36 m on Aethelara tile 1215.
  In the second run the sill rose again from the resumed surface.
- Filling after the closure. On the tests' parent tile at -136.03, -15.28 the plain
  ponded 4.4 m during the run; the breach after the closure then filled it 5 m more.
- Not the plain's own floor, which holds full-basin nodes at the planet's plain and
  never above it, and not neighbour tiles: the figures are single tiles before
  blending.

**Rule.** A held plain is the planet's. Its nodes and every node of the descent from
them to a fixed node stay at or below the planet's plain, drained to the outlets with
the channels cut, as a route fills it (`plain_ceiling`). That route sees the plain's
way out as the run does: drawn rivers held on their courses, open lakes crossed by
their exits, each lake's outflow held below it ([ADR-0086
revision](0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet)).
Routed without the courses, the ceiling cut a valley beside a drawn river, and a tile
kept 0.76 of it. The ceiling joins the lake outflow's ceiling and holds at the start, after every
erosion step and after the closure, breach and slope limit. Each node of that descent
stands below the node above it, so ground held at or below it fills nowhere on the
plain above the planet's. There is no new setting or tolerance; full-basin nodes now
sit exactly on the planet's plain, as their floor already held them from below. On
Aethelara about 500–1,100 nodes of a tile off the plain carry the ceiling, along the
planet's way out.

**Figures** (plain more than 5 m above the planet's, before → after):

| Tile | Held plain nodes | > 5 m | Maximum |
| --- | --- | --- | --- |
| Tests' parent, -136.03, -15.28 | 63 | 15.9 % → 0 | 9.5 → 0.0 m |
| Tests' parent, -24.46, -47.90 | 416 | 4.8 % → 0 | 16.1 → 0.0 m |
| Tests' parent, basin test site | 1,007 | 0 → 0 | 0.0 → 0.0 m |
| Aethelara 800k, 1181 (35.5, -64.0) | 14,989 | 0.41 % → 0 | 18.8 → 0.0 m |
| Aethelara 800k, 1215 (34.0, -67.0) | 25,479 | 0.24 % → 1 node | 35.7 → 7.3 m |
| Aethelara 800k, 1160 (32.7, -57.3) | 17,917 | 0.12 % → 3 nodes | 21.3 → 13.0 m |

Aethelara is `planet-800k-v56-rift-s1337`. Plain more than 1 m below the planet's
stays at 0–1 %. The tiles and windows of `test_planet_rivers.py`'s plain parent change
and are re-pinned; the old digests come back without the plain's ceiling. Tile build times are unchanged (16.9, 16.2, 13.8 s before; 16.7,
16.0, 13.7 s after, best of two).

**What stays open.** The four nodes left above 5 m are lake shore (lake cover
0.11–0.45, below the core) on the side of an open lake whose level stands 13–53 m
below them, where the young landforms under the lake lower it; the lake has no named
exit there and spills over higher ground, which fills them. Lake margins themselves,
up to 120 m on tile 1215, are lake by the planet's measure and stay out of the bound.

**Reproduce.** Scripts in `artifacts/research-notes/gates-batch-2026-12-03/z1`:
`z1measure.py small` and `z1measure.py tiles BUILD LON,LAT ...` print the figures and
the sills through the run; with `PYTHONPATH` on a `git archive` copy of the commit
before, they print the before figures. `z1time.py` times the tiles. The test
`test_tiles_keep_a_held_basin_plain_at_the_planets` holds the first two tiles. The
regional algorithm becomes `planet-blended-tiles-v43`; cached tiles of every level
are rebuilt on first use.
