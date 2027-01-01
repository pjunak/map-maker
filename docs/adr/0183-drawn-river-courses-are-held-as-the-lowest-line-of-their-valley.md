# ADR-0183: Drawn river courses are held as the lowest line of their valley

- Status: accepted (experimental product path)
- Date: 2026-11-25
- Builds the rivers of the geology recipe of
  [ADR-0181](0181-geology-recipe-version-3.md) on the planet relief of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md). A recipe without rivers
  builds exactly what it built before, so the relief algorithm stays
  `sphere-mesh-stream-power-v56`.
- Evidence: [drawn river courses](../research/authoring/2026-11-25-drawn-river-courses.md).

## Context

Recipe version 3 carries rivers, each a line from a source to a mouth in the sea or on
another river, but the planet refused them. The planet makes its rivers by
steepest descent over relief that uplift and stream-power erosion shape on a sphere
mesh, and lays them down again after wonders, young depressions and lakes. A drawn
course must therefore become a river of that routing, on every mesh a build erodes
(a 100,000-node calibration mesh, an 800,000-node coupling mesh, the final mesh), and
must survive the finishing steps.

Trials on a synthetic world drew three courses against the natural drainage, from far
inland to a coast in the direction opposite to the natural river; one crossed a
2,580 m belt. Without help the planet's rivers followed 2–5 % of them.

## Decision

1. **The rule.** After every erosion step and slope limit, each course's nodes are
   walked from the source: every node goes to at most 0.5 m (`COURSE_STEP_M`) below
   its lowest neighbour that lies on no course and is not water, and below the
   course node above it, never below the 1 m land floor. Steepest descent then picks
   the next course node by itself; no flow direction is forced and the implicit
   solver is untouched, so the course acts as a moving base level. One hook in
   `evolve` (`CoursePaths.hold`, a compiled kernel over node sequences and mesh
   adjacency) serves every mesh and is written for regional tiles to reuse.
2. **Courses that meet.** A river whose mouth lies within 1 km of another's line ends
   on it. Trunks are held before their tributaries, "off every course" excludes all
   held courses, and a course's last node stays 0.5 m above the node it drains into,
   so a tributary drains into its trunk and no course falls below its exit.
3. **On the final ground.** `_complete` applies the rule once more after volcano
   cones, wonder relief and crater floors and before ice and lakes, so it also holds
   after the wonder pass; a course cuts through whatever stands on it. Young
   depressions are zero on a course and its neighbours.
4. **On every mesh.** Each drawn line is snapped to each mesh as a chain of
   neighbouring nodes: to its first water node, or to where it first reaches its
   trunk. A mesh holds a course when the drawn line is at least three spacings long
   and at least three spacings from every earlier course, except within six spacings
   of a confluence or the coast (a tributary joining at 30° or more), and its trunk is held. Otherwise that mesh lets it
   drain as the land does. The final mesh decides what the build reports; nothing is
   refused for size, and a course the final mesh cannot hold is reported with the
   build size that would hold it.
5. **Province calibration** leaves held course nodes out of its measures, so a gorge
   does not pull a province's height.
6. **Checks against the world**, before any heavy work: a source at sea, a course
   crossing the sea on its way, a mouth reaching neither the sea nor another river,
   a course crossing itself or another (except where it ends on it) are refused with
   a message naming the river. A river ending in or crossing a drawn lake waits for
   the lakes package.
7. **Report.** `metrics.structures.rivers` lists every course: held or not and why,
   the size that would hold it, whether each coarser mesh held it, the share of the
   drawn line within one spacing of the river traced from its source by the finished
   planet's own routing, the drainage area and discharge where that river reaches the
   sea or its trunk, its distance from the drawn mouth, and the deepest cut below the
   banks. The command line prints one line per course.
8. **Maps and builds.** Held courses are drawn on every planet map and written to
   `rivers.geojson` whatever the river threshold, dashed where the climate leaves them
   dry; `PlanetResult.courses` and the `course_*` arrays of `planet.npz` mark them as
   authored, and the loader reads them back.
9. **Regional maps** of a build with drawn rivers are refused in `region_window`, keyed
   off the build's own courses, until regional tiles hold courses too.

## Alternatives considered

- **A groove in the starting surface:** uplift and erosion outlive it; the planet's
  rivers followed 5–53 % of the courses at 40,000 nodes and 2–65 % at 80,000.
- **A weak-rock corridor** (erodibility ×3): a valley forms but water leaves it where
  the slope says; 5–71 % and 2–68 %. Added to the rule it changed nothing and only
  lowered the course 150–160 m further.
- **Forced flow directions along the course:** the implicit solver raises a node
  towards a higher receiver, so the course became a causeway with its source
  1,000–3,000 m up (5 % followed); without deposition, barriers of 2,500 m stayed;
  kept descending, neighbours still lay lower and water left (5–67 %).
- **A pass on the finished planet, like a wonder:** no valley forms around the course,
  and regional tiles start from the planet without wonders, so they would not see it.
- **The rule only during erosion:** basin filling, cones and young depressions broke
  the course afterwards (4–93 % followed on the final routing).
- **"Off this course only":** a tributary's end and the trunk beside it lowered each
  other every step (end node 210 m against 120 m).
- **Two spacings between courses:** the snapped courses touched and water crossed
  between them (0.79 and 0.26 followed).
- **Separation from the 100,000-node calibration mesh** (about 140 km): too coarse for
  drawing a world; coarser meshes skip what they cannot resolve instead.

## Consequences

- A recipe without rivers builds the same planet bit for bit; no version moves.
- A course drawn across the natural drainage becomes a trunk river and beheads the
  rivers it crosses: in the 40,000-node review run three courses drained 4.11, 7.39
  and 1.77 million km² where the natural rivers at the same mouths drained 0.18, 3.69
  and 0.018 million km².
- Where a course crosses a rising range it cuts an antecedent gorge, up to about
  1,000–1,350 m below its lowest bank in the trials.
- Heights along a river and a river's size cannot be authored.
- Regional maps of such builds are refused until the regional package lands; the
  editor's tools for drawing rivers come in a later package, so rivers are written in
  the recipe file for now.

## Revision (2026-11-25): regional maps hold the courses

Decision 9 is replaced: regional maps of a build with drawn rivers are made, and their
tiles, levels and windows hold each enforced course as the planet does. Evidence:
[drawn river courses, regional maps](../research/authoring/2026-11-25-drawn-river-courses.md#regional-maps).

1. **What tiles get.** `RegionalParent.courses` already carries each course's ordered
   node path on the planet mesh, from source to the sea or trunk node it ends in, in
   memory and from a saved build alike; level parents keep it on the planet mesh, as
   they keep the planet's river links.
2. **Stretches in a tile.** `course_sequences` walks each enforced course's line, node
   to node on the planet, over the tile's nodes a neighbour at a time (at every level,
   where its nodes lie in the planet's relief, as channels are traced), trunks first.
   It cuts the walk into stretches between fixed nodes: a stretch starts at the
   course's source or past the rim node or lake it enters by, and ends at the rim
   node, sea or lake it reaches, or on the trunk's stretch it steps onto or beside, at
   the trunk node farthest downstream. A stretch that would stop inside runs on to the
   nearest node it can drain to, so no stretch ends in a pit.
3. **One hook.** Tiles pass the stretches to the same `CoursePaths.hold` in `evolve`
   as the planet. The kernel gains `heads`: a stretch past a rim node or lake starts
   below that node (on the planet every course starts at its source, so nothing
   changes there). It is applied again after `enrich`'s closure, breach and slope
   limit, before the final routing.
4. **Exit level.** Only the node that drains straight to a fixed node or the trunk
   stays 0.5 m above it; nodes a tile cut below their exit are left to routing, which
   fills them into a level reach.
5. **Windows.** The same stretches are traced over the window's routing cells (where
   the window's relief shows each cell, carried into the planet's) and held by the same
   kernel with 0.1 m per cell on the routed relief only; cells beyond the routing reach
   give no level to stay above. The drawn relief is not changed. Authored courses are
   drawn from their cells whatever the window's river threshold, dashed where they run
   dry.
6. **Versions.** Without courses tiles and windows are bit-identical (pinned digests
   of a tile and level-1 and level-2 windows), so `planet-blended-tiles` keeps its
   version. Tiles are cached under the planet's identity, whose inputs include the
   geology recipe and so its rivers (`base_identity`).

Consequences: regional maps of builds with drawn rivers are no longer refused; the
course's valley at each level comes from the level's own erosion around the held line.

## Revision (2026-11-25): a stretch leaving a lake starts below its lowest node

Decision 3 of the revision above changes for lakes: in a tile, a stretch leaving a lake
starts below the lowest node of that lake's water (the parent lake's nodes, ties to the
lower index), not below the node it enters by (`below_lakes`). A tile holds a parent
lake at its level less the young landforms sampled there, so its water is uneven by up
to about 0.8 m, and a stretch starting below a higher node could start above the lake's
lowest. Builds without drawn rivers, and drawn rivers that leave no lake in a tile, make
the same tiles as before. Evidence and the decision on the planet:
[ADR-0184, revision](0184-drawn-lakes-are-cut-below-their-lowest-rim.md#revision-2026-11-25-a-lake-on-a-long-river).

## Revision (2026-11-25): a river reaches its lake on regional maps

Evidence: [drawn lakes, regional maps](../research/authoring/2026-11-25-drawn-lakes.md#regional-maps).
On four-shores at 200,000 nodes (Standard, climate on) a level-1 region over Glassmere
drew Ironflow's river ending about 150 km before the lake, then a thin arm of lake water
up its valley, and the lake's water leaving 72 km along its shore from the river. The
held course itself reached the lake in every tile measured; three other rules failed.

1. **A walk across holes.** A level's world-fixed nodes leave holes: a level-1 tile over
   Glassmere had a point of Ironflow's line 1.00 tile spacings from every node. A
   course's walk broke there (a point counted as over the graph within one spacing),
   its first stretch ran on to the nearest fixed node, the lake 85 km off the line, and
   the tile's river took that way. A point now counts within `GRAPH_REACH_SPACINGS` =
   2 spacings (`course_sequences`).
2. **A tile's lake drains into the stretch leaving it.** A tile holds a parent lake as
   fixed water at its level while the ground beside it erodes, so the lake's lowest exit
   lay 13.5–24.7 km from where the river leaves it, up to 9 m lower than the river's
   first node. Routing now drains such a lake into that stretch's first node, once it
   stands below the lake (`course_exits`, `single_outlets`): the lake's nodes joined to
   that exit inside the lake drain by it, and a part not joined to it (a lake cut in two
   by the tile's rim) drains as before. A stretch across an island back into the same
   lake does not count.
3. **Windows.** A big river graded to its lake lies within the 2 m a window lets lake
   water stand above its level for 150 km, so the lake reached up its valley as a thin
   arm and the river stopped there. Lake water now reaches no farther up a drawn river
   than `LAKE_COURSE_SPACINGS` = 2 level spacings from the parent's lake
   (`up_courses`). The tiles' blend left ground beside the lake's water a few metres
   below its level far from the river, and the lake ran out there; every cell beside
   the water of a lake a drawn river leaves, off the courses and farther than those 2
   level spacings from the river's first cell, now stands twice `LAKE_SHORE_M` (4 m)
   above the lake's level in the routed relief, above any shore (`outlet_walls`). The
   drawn relief is not changed.

Consequences: builds without drawn rivers make the same tiles and windows (the pinned
digests). With drawn rivers, tiles and windows change where a river's line crosses a
hole of the level's nodes, leaves a parent lake (drawn or not) or runs near one: of the
river tests' build (no lakes drawn), the planet, twelve tiles along its courses and a
level-1 window are unchanged, and its level-2 window changes through rule 1 alone.
Because tiles of builds with drawn rivers change, and a tile store is keyed by its parent
build and the regional settings, the regional algorithm moves to
`planet-blended-tiles-v37`; stores made before are no longer used.

## Revision (2026-11-26): the ground about a lake a river meets stands no lower than the lake

Evidence: [drawn lakes, a river ending in a small lake](../research/authoring/2026-11-25-drawn-lakes.md#a-river-ending-in-a-small-lake-on-a-coarse-planet).

A tile holds a parent lake as fixed water at its level, and the ground beside it erodes
freely. On four-shores at 50,000 nodes with Ironflow ending in Glassmere, the level-1
tile cut the outlet 120 m below the lake and 140 of the lake's 279 shore nodes below its
level, down to the outlet's 394.9 m; the river's reach above the lake was cut to that
level too and ran along the shore to the outlet, past the lake. On the planet that
ground stands no lower than the lake's lowest rim.

Decision 2 of the first revision gains a floor: in a tile, the land off the courses that
the parent lake's cover reaches (inside the planet's triangles at the lake), joined to a
lake a drawn river's stretch enters or leaves, never erodes below that lake's lowest
node (`lake_floors`, through the floor sediment basins already use). No new constant.

| Level-1 tile and window, ending in Glassmere at 50,000 nodes | before | after |
|---|---|---|
| Shore nodes off the courses below the lake (of 279) | 140 | 0 |
| River from 150 km up enters the lake, km from the course | never | 0 |
| Window: inflow, half the river's water to the lake water (km) | 12 | 1 |
| Window: lake's main exit, km from where the path leaves its water | 7.7 | 1.2 |

The through variants at 50,000 and 200,000 nodes and the ending variant at 200,000 keep
their figures (shore nodes below the lake: 123 of 278 before at 50,000 nodes through the
lake, none after in all three). Tiles of builds
whose drawn rivers meet a parent lake change, so the regional algorithm moves to
`planet-blended-tiles-v38`.


## Revision (2026-11-26): a tile's course falls no faster than the planet's

Evidence: [drawn river courses, lower reaches at the land floor](../research/authoring/2026-11-25-drawn-river-courses.md#lower-reaches-at-the-land-floor).

The rule held each node at least 0.5 m below the node before it, on every mesh. On the
planet that is a fall of at least 0.5 m per planet spacing (0.04 m/km at 3.2 million
nodes); on a 5 km tile it was 0.1 m/km, more than lowland reaches fall. A tile's stretch
of 400 nodes had to fall 200 m whatever the planet's course did, so tiles cut low reaches
tens of metres below the planet and laid them level at the 1 m land floor: on the 3.2M
Aethelara check Alder over 157 km, on the 80,000-node synthetic parent Course-1 and -2
over 378 and 275 km. Traced on a tile of Course-1, the first hold of the first step
already put 250 of its 397 course nodes at the floor; holding with the fall scaled to
the spacing removed it (321 km at the floor to none).

Decision 3 of the first revision changes: on a regional mesh each node stands
`COURSE_STEP_M` (0.5 m) times the mesh's spacing over the planet's below the node before
it and below its lowest neighbour off the courses (`CoursePaths.step_m`, set by
`region_courses`), so a course falls no faster than the planet holds it over the same
distance. The planet's meshes and windows keep their steps. No new constant.

Builds without drawn rivers make the same tiles and windows (the pinned digests). Tiles
of builds with drawn rivers change, so the regional algorithm moves to
`planet-blended-tiles-v39`.

## Revision (2026-12-01): a tile's stretch stays above its exit and its banks above it

Evidence: [drawn river courses, a course beside ground that drains elsewhere](../research/authoring/2026-11-25-drawn-river-courses.md#a-course-beside-ground-that-drains-elsewhere).

The rule holds a course below its lowest neighbour off the courses. On the planet that
neighbour drains into the course; in a tile it can drain to another outlet, below the
rim node the course leaves by. The hold then took the course down with it, below its own
exit; routing filled the course each step and the tile's river left it: on the
80,000-node synthetic parent three tiles of Course-3 kept 0.33, 0.88 and 0.5 of it, and
on the 3.2M Aethelara check Cedar's lowest three tiles kept 0.05, 0.61 and 0.86, their
level reach at the land floor draining into a closed lake beside it.

Decision 3 of the first revision keeps the hold after every step (it grows the valley
around the course as the ground rises: the trial windows across a rising belt kept 0.10
of a course without it) and adds, on regional tiles only (`CoursePaths.bounded`, set by
`region_courses`; `bank_courses` after `hold_courses`):

1. **Above the exit.** Each node of a stretch that has an exit stands at least as many
   steps above the exit as nodes remain to it. A stretch leaving a lake is not bounded:
   it must stand below the lake to drain it.
2. **Banks above the course.** Every neighbour of a stretch node that is on no course
   and not fixed stands at least one step above it.

The second changes ground off the courses, by at most what the course needs to stay the
lowest line of its valley. Tried and dropped: holding once after each run instead of
after every step kept the valley across the belt but lost other tiles (Course-3 0.64,
0.71 and 0.79 of three tiles that kept 1.00; Birch on the 3.2M planet 0.02 of one tile);
rule 1 alone lost three (Course-3 0.92 and 0.61, Alder 0.41); rule 2 alone set Cedar
right but left the three Course-3 tiles as they were, since the hold pulls the course
below its exit before the banks are raised.

Windows carve the routed relief with the same scaled fall: each course cell
`COURSE_STEP_M` times the cell size over the planet's spacing below the cell before it
(`course_carve`), not 0.1 m per cell, which made a level-3 window's routed course fall
1.5 m/km and lie at the land floor (2,166 of its 2,342 cells on the 80,000-node parent).

Builds without drawn rivers make the same tiles and windows (the pinned digests).
Tiles and windows of builds with drawn rivers change, so the regional algorithm moves to
`planet-blended-tiles-v40`.
