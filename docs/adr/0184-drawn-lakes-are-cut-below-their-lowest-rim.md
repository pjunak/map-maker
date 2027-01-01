# ADR-0184: Drawn lakes are cut below their lowest rim

- Status: accepted (experimental product path)
- Date: 2026-11-25
- Builds the lakes of the geology recipe of
  [ADR-0181](0181-geology-recipe-version-3.md) on the planet relief of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md), with the drawn rivers of
  [ADR-0183](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md).
  A recipe without lakes builds exactly what it built before, so the relief algorithm
  stays `sphere-mesh-stream-power-v56`.
- Evidence: [drawn lakes](../research/authoring/2026-11-25-drawn-lakes.md).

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

## Revision (2026-11-25): a lake on a long river

Evidence: [drawn lakes, a lake on a long river](../research/authoring/2026-11-25-drawn-lakes.md#a-lake-on-a-long-river).

The consequence above (a lake on a long lowland river floods back up its valley) had
another cause than the 1 m land floor. During erosion the lake's nodes were left out of
the course, neither lowered nor used as neighbours, while the rule took the course above
them below its banks. The lake stood as a dam on the line; the course above it was a
closed depression, filled every step and drained backwards near the river's source, and
erosion took the whole valley down to that outlet: on four-shores at 50,000 nodes
Ironflow above Glassmere ended at 25 m, against 516–677 m without the lake. On the
finished ground the rule then cut the course 0.5 m a node from that filled plain to the
land floor, and the lake's water filled the trench.

Decision 6 changes:

1. **During erosion** a course through a lake is held as one descending line, its lake
   nodes held like the rest (`Courses.held(size, lakes)`); the lake's other nodes are
   neither lowered nor used as neighbours. A course ending in a lake drains into it with
   no level to stay above, as before.
2. **On the finished ground** the same rule runs first, so the lowest rim is taken where
   the river leaves the lake, below its reach above. Then the bed is cut below that rim
   and the course is cut at the lake (`held(size, lakes, cut=True)`): the stretch into
   the lake has no level to stay above, the stretch from the outlet starts below the lake
   read at its rim, and no lake node is on a course.

Decision 7 changes: the lake line prints the water standing outside the outline when
any stands beyond the outline's ring of rim nodes, and a lake is honoured only when that
water covers at most `OUTSIDE_SHARE` = a quarter of the outline's area (one rim node is
an eighth of a lake of 8 nodes). A lake whose lowest rim lies less than `LAKE_EDGE_M`
above the land floor has no bed; its warning says so and advises higher ground.

Decision 8 changes for tiles: a stretch leaving a lake starts below the lowest node of
that lake's water in the tile ([ADR-0183, revision](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md#revision-2026-11-25-a-stretch-leaving-a-lake-starts-below-its-lowest-node)).

Glassmere on Ironflow (climate on, one pass):

| | 50,000 nodes, before / after | 200,000 nodes, before / after |
|---|---|---|
| Level (m) | 31.3 closed / 336.4 open | 18.4 open / 351.3 open |
| Water inside / outside the outline (km²) | 94,773 / 805,050 → 94,773 / 0 | 110,206 / 520,165 → 110,206 / 0 |
| Ironflow above the lake, finished ground (m) | 1.0–271 / 358–751 | 1.0–739 / 361–805 |
| Ironflow followed | 20 % / 100 % | 100 % / 100 % |

Considered and not adopted:

- **A per-stretch floor at the lake's level** for a river ending in a lake (the lake's
  lowest rim off the courses, during erosion and on the finished ground), with the lake
  held below the river's last node: on four-shores the basin then stood at its plateau's
  spill (1,046–1,055 m) and the river followed 0–5 % of its line; held as a raising
  floor it built a second lake on the river. A non-raising floor still flooded an
  always-full lake's basin (436,000 km² outside). Not adopted; the case stays open.
- **The outlet stretch below the lowest node of the tile's lake alone** did not cure the
  tile that kept 0.53 below its lake on the old planet: that tile's ground beside the
  lake stood 40 m below the lake (the planet's dam), and the lake drained there. On the
  revised planet every site keeps 1.00 with or without it; it is kept as the rule that
  a lake's water drains at the course's outlet.

Consequences:

- Builds without drawn lakes are bit-identical, and so are builds with drawn rivers and
  no lakes; no algorithm identifier moves. Planets with a river through a drawn lake
  change (the synthetic lakes trials' Fullmere: 434 m instead of 769 m), and so do their
  regional tiles.
- **A river ending in a lake** far inland still floods: the lake has no outlet below
  the river's valley, and its basin fills the river's lower reach (Ironflow ended in
  Glassmere: 1,051,712 km² outside the outline at 50,000 nodes). The build reports the
  lake not honoured with the water outside; an open defect.
- A lake whose river reaches the land floor before it has no bed and holds no water; it
  is reported so.

## Revision (2026-11-25): a lake a river ends in drains by a course the planet picks

Evidence: [drawn lakes, a lake on a long river](../research/authoring/2026-11-25-drawn-lakes.md#a-lake-on-a-long-river).

The open defect above had this cause, measured on four-shores at 50,000 nodes (Ironflow
cut to end in Glassmere, climate on): during erosion the river's held trench and the lake
were one closed depression. From the fifth step on, the water from the lake's lowest node
ran back up the course from its last node to its 6th and left it there, near the source
and the coast; the course's nodes 6 to 100 were all raised by the depression fill, at
25 m by the end of erosion. The lake, a dead end, had no outlet below the river's valley.

Decision 6 changes for a river ending in a lake:

1. **The planet picks an outlet.** For each lake the final mesh holds that a drawn river
   ends in and no drawn river runs through, the first river ending in it (in course
   order) is carried on across the lake and on to the sea (`carry_through_lakes`); on
   every mesh it is then snapped and held as one course, like a river drawn through a
   lake, and cut at the lake on the finished ground as such a river is. Other rivers
   ending in the lake drain into it as before.
2. **The route** is the shortest path over the final mesh from the node where the river
   enters the lake, across the lake and out of it once, then over land to the first sea
   node, or onto a drawn river that reaches the sea (it then ends on it as a tributary
   does). It keeps three spacings of the coarsest eroded mesh that holds the lake from
   the drawn line of every river that ends in a lake (this one's included), except where
   those lines lie within that distance of the lake's outline; it crosses none of their
   nodes and keeps off other drawn lakes and their rims. It is picked once and handed to
   every mesh as a line, so each mesh snaps the same course; ties go to the lower node
   index, so it is the same on every run. Where no route exists the lake keeps no outlet
   and the report says so; nothing is refused.
3. **Not a drawn river.** The carried part is not in `metrics.structures.rivers` and
   gets no verdict of its own. `Courses.drawn_nodes` counts each course's nodes along its
   drawn line (saved as `course_drawn_nodes` in `planet.npz`): maps mark only those as
   drawn, the river report measures only those, and erosion, regional tiles and province
   calibration hold the whole course.
4. **Rivers converging on a lake** may come closer to each other near its mouth, as
   rivers may near a confluence: the mouths of rivers ending in lakes count as
   confluences for the separation rule of ADR-0183.

Decision 7 gains the lake entry's `outlet` (the river carried, whether held and found,
`reaches`: `sea` or the joined river's ID, `mouth_lonlat`, `length_km`; null when the
planet picked none) and one clause in the lake's line: *the planet picked its outlet: a
2,216 km course to the sea near -8.4°, 0.9°*, or that no route keeps clear of the
lake's river and other lakes.

Ironflow ended in Glassmere, before (1854573) / after:

| | 50,000 nodes, climate | 50,000, always full | 50,000, the tests' settings | 200,000, climate |
|---|---|---|---|---|
| Level (m) | 42.3 closed / 515.1 open | 42.3 / 515.1 | — / 696.8 | 22.2 closed / 567.5 open |
| Water outside the outline (km²) | 1,051,712 / 0 | 1,051,712 / 0 | 1,051,712 / 0 | 771,066 / 0 |
| Ironflow followed | 8 % / 100 % | 8 % / 100 % | — / 100 % | 8 % / 100 % |
| Lowest drawn node above the lake less the level (m) | −41 / +1.5 | −41 / +1.5 | — / +1.5 | — / +3.5 |
| Outlet: length, mouth | 2,216 km, −8.4°, 0.9° | same | same | 2,153 km, −8.5°, 1.8° |
| Lake water on the outlet line (within a spacing) | 100 % | 100 % | 100 % | 100 % |

Non-descending receivers are 0 in every build.

Considered and not adopted:

- **Carrying every river ending in the lake** (the others into the first's line, or
  into a river drawn through the lake, inside the lake as tributaries): a second river
  from the north-west was raised at the junction to 0.5 m above the trunk's lake node,
  its trench filled at 300 m behind that dam and drained backwards; with a river through
  the lake Ironflow followed 66 % and the lake covered 62 % of its outline. Left draining
  into the lake, the same river was followed 100 % and the lake stayed full (148 m); with
  two rivers ending in the lake both were followed 100 % either way.
- **The full separation from the rivers' lines up to the outline**: with two rivers
  ending in Glassmere at 50,000 nodes no rim node lay three spacings from both, and no
  route was found.
- **A route over the filled pre-erosion ground** (the drainage the planet would have had
  at the start): that ground is texture and a gentle rise from the coast, so its paths
  run to the nearest coast like the shortest route, but differ from mesh to mesh; not
  tried.
- **A closed terminal basin held as a base level** (the second remedy): not needed.

Consequences:

- Builds with no river ending in a drawn lake are bit-identical, so no algorithm
  identifier moves. Builds with a river ending in a lake change: planets, their tiles,
  and the separation and needs of rivers whose mouths lie in lakes.
- A lake a river ends in drains to the sea by a valley the planet cut, carrying the
  lake's whole catchment: Glassmere's outflow is 45,277 m³/s at 50,000 nodes.
- A river ending in a lake sets the lake no higher than its last reach, so a second
  river drawn into the lake from low ground pulls the lake down: from Ironflow's coastal
  lowland into Glassmere, the lake stood at 10 m at 50,000 nodes and at the land floor,
  with no water, at 200,000; reported not honoured.
- Rivers converging on a lake may be held closer together near it than before.

## Revision (2026-11-25): a course leaves a lake from the last shore node it runs along

Evidence: [drawn lakes, regional maps](../research/authoring/2026-11-25-drawn-lakes.md#regional-maps).

Snapped to a mesh, a river's path out of a lake may run on along the shore, over nodes
beside the lake, before it turns away. Held as one descending line, the last of those
nodes is then the lowest rim, the lake spills there, and the first runs back into the
lake. On four-shores at 200,000 nodes (Ironflow through Glassmere, climate on) the path's
first node past the lake stood 0.5 m above the lake and drained into it; the lake left
by the next path node, 45 km along the shore, and regional maps drew the river along the
shore.

Decision 6 changes: on every mesh, where a course past a lake runs on over nodes beside
it, it is taken instead through the lake to the last of them, by the shortest walk in
hops over the lake's nodes, ties to the lower index, keeping off every node the path
holds before and after it, so a path that comes back into the lake visits no node twice
(where no such walk exists the path is kept) (`leave_from_shore`, in `place_courses`).
The lake's lowest rim is then the course's first node past the lake.

Ironflow through Glassmere, climate on, before / after:

| | 50,000 nodes | 200,000 nodes |
|---|---|---|
| Level (m) | 336.4 / 336.4 (unchanged) | 351.3 / 357.2 |
| Water outside the outline (km²) | 0 / 0 | 0 / 0 |
| The lake drains at the path's first node past it | yes / yes | no, 45 km on / yes |
| Ironflow followed | 100 % / 100 % | 100 % / 100 % |

Consequences: builds without drawn lakes, and builds whose courses do not pass beside a
lake after leaving it, are bit-identical (Glassmere on Ironflow at 50,000 nodes and
Ironflow ending in it at 200,000: same elevation and path); no algorithm identifier
moves. Planets where a course passes beside a lake after leaving it change, and so do
their regional tiles: Ironflow through Glassmere at 200,000 nodes, and probably the
synthetic trials' lakes at 0.5 and 0.7 along course 1, whose courses ran along the shore
(not measured; their tests pass). A course that comes back beside its lake far
downstream is cut through the lake to there, so a drawn line that does so loses that
loop; the lake would spill there anyway, since the course descends.

## Revision (2026-11-26): a picked outlet leaves the lake clear of the river it carries on

Evidence: [drawn lakes, a river ending in a small lake](../research/authoring/2026-11-25-drawn-lakes.md#a-river-ending-in-a-small-lake-on-a-coarse-planet).

On four-shores at 50,000 nodes with Ironflow ending in Glassmere (8 lake nodes), the
route the planet picked left the lake by the lake node the river entered by: the route
kept apart from the lines of rivers ending in lakes only beyond that distance (309 km,
three spacings of the coarsest eroded mesh) from the lake's outline, and the 320 km of
Ironflow's line within it counted as free ground. Its first land node lay 0.4 km
outside the outline and 146 km from the river's line (the drawn line the rule uses, cut
at its first point in the lake; so are the distances below). On regional maps the river's
stretch into the lake and the outlet's stretch touched, and the river ran past the lake
into its outlet.

Decision 2 of the second revision changes: the route keeps the separation from the
whole drawn line of the river it carries on (up to its mouth, the first point of its
line in the lake), not only beyond the outline's reach; other rivers ending in the lake
keep the exemption near the outline. Where no route keeps clear, the lake keeps no
outlet and the report says so, as before. No new constant: the separation is the one
the route already used.

| Ironflow ending in Glassmere | 50,000 nodes before / after | 200,000 nodes before / after |
|---|---|---|
| Lake nodes the route crosses | 1 / 3 | 5 / 7 |
| Where it leaves, km from where the river enters | 0 / 243 | 161 / 219 |
| First land node of the route, km from the river's line | 146 / 349 | 216 / 268 |
| Level (m) | 515.1 / 514.0 | 567.5 / 561.8 |
| Water outside the outline (km²) | 0 / 0 | 0 / 0 |
| Ironflow followed | 100 % / 100 % | 100 % / 100 % |
| Outlet length (km) | 2,216 / 2,184 | 2,153 / 2,168 |

At 200,000 nodes the old route's first land node lay 216 km from the line, within the
218 km the route keeps there (three spacings of the 100,000-node calibration mesh),
so that planet changes too. On a bare 20,000-node mesh a
lake of the least size the build holds (8 nodes, 220 km about its centre) with a river
ending in it from the sea's side finds a route that keeps the 479 km separation (three
spacings) from the river; asked for 1,500 km, it reports none.

The route alone did not take the river into the lake on regional maps: the tiles held
the lake as fixed water while the ground beside it eroded 120 m below it, and the river
ran along the shore to the outlet. Tiles now floor that ground at the lake's level
([ADR-0183, revision](0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md#revision-2026-11-26-the-ground-about-a-lake-a-river-meets-stands-no-lower-than-the-lake)).

Consequences: planets with a river ending in a drawn lake change where the old route
came within the separation of the river's line (both Glassmere builds above); every other
planet is bit-identical, since the rule touches only the picked outlet.

## Revision (2026-11-29): a river into a lake is held only above the lake

Evidence: [drawn lakes, a second river into a lake](../research/authoring/2026-11-25-drawn-lakes.md#a-second-river-into-a-lake).

The second revision left a consequence: a second river drawn into a lake from low ground
pulls the lake down. Traced on four-shores (Ironflow ending in Glassmere, Eastfeed drawn
into it from Ironflow's coastal lowland), the cause is how the second river is held, not
the outlet the planet picks, which is the same route with and without it:

- Built without Eastfeed, the ground under its line starts at 520 m (200,000 nodes,
  climate on; 639 m at 50,000 nodes and the tests' settings), crosses ground up to
  2,730–2,850 m and meets the lake's shore at 590–980 m, while the lake stands at
  562 m (696 m): Eastfeed starts below the lake.
- Held from its source as a descending line with no level to stay above, Eastfeed was a
  trench below its source through that ground and into the lake.
- **200,000 nodes, during erosion:** from the 25th step of each pass the lake's water
  left backwards along that trench, by Eastfeed's first node; the lake's fill level fell
  from 650 to 60 m by step 150 while its outlet stayed at 661–635 m; then the course
  through the lake fell with the ground about it (the outlet from 635 to 67 m between
  steps 125 and 150) and reached the 1 m land floor by the end of each pass. On the
  finished ground Eastfeed's last node, at the floor, was the lowest rim: the lake had
  no bed and no water.
- **50,000 nodes, the tests' settings:** the lake stood at its outlet through erosion
  (696 m) and Eastfeed's trench was filled flat at 313 m. On the finished ground the
  hold cut Eastfeed from 312 to 287 m, its last node was the lowest rim, and the lake
  was cut at 287 m.
- The same held for Northfeed, drawn from the high ground to the north-west and reported
  honoured: it was held down to the lake's lowest rim, and the lake stood at 216 m
  instead of 696 m (the tests' settings), 149 m instead of 514 m (50,000 nodes, climate)
  and 82 m instead of 562 m (200,000 nodes).

Decision 6 changes: a river ending in a lake that another held course leaves (the river
the planet carries on, or one drawn through the lake) is held above the lake. While the
ground changes the lake is read at the first node past the lake of the course leaving
it, where it drains; on the finished ground at the lake node the river ends at, then at
the lake's rim. Each node of the river is held at least as many `COURSE_STEP_M` above
that as nodes remain to the lake, so it can still descend there: where a bank lies
lower, the node is held at that height instead of below the bank; from the first node
whose own ground, or the river's node before it, lies lower (the river would have to
climb to the lake) it is left as it lies, neither lowered nor raised
(`Courses.held_above`, `CoursePaths.levels`, `hold_courses`). Regional tiles hold such a
river's stretch into a lake, or to their rim, only above the fixed node it reaches, in
the same way. A river ending in a lake no course leaves (no route found) is held as
before.

Decision 7 changes: a river ending in a lake reports the lake's level (`lake_level_m`)
and its source's height (`source_m`), and a river held only above its lake how far along
its line the ground first lies below the lake (`below_lake_from_km`: 0 when it starts
below, null when no part does). Such a river is not honoured, and the reason says where
it starts, the lake's level and what the author can do: *it starts at 544 m, below
Glassmere's level (562 m), so it cannot run into the lake and drains as the land does;
start it on ground higher than the lake, or end it elsewhere.*

Glassmere with Ironflow ending in it (before = 1eea78d):

| | Without a second river | Eastfeed, before / after | Northfeed, before / after |
|---|---|---|---|
| 50,000 nodes, the tests' settings: level (m) | 695.8 | 286.9 / 695.8 | 216.3 / 695.8 |
| 50,000 nodes, climate: level (m) | 514.0 | 14.9 / 514.0 | 148.5 / 514.3 |
| 200,000 nodes, climate: level (m) | 561.8 | no water, rim 1.0 / 561.8 | 81.6 / 536.4 |
| 200,000: outline under water, water outside (km²) | 100 %, 0 | 0 % / 100 %, 0 | 100 %, 0 / 100 %, 0 |
| 200,000: outflow (m³/s) | 27,970 | — / 27,686 | 29,987 / 27,463 |
| 200,000: Ironflow's drawn part, finished (m) | 566.3–804.9 | 26.9–804.8 / 566.3–804.9 | 86.2–804.9 / 540.9–804.9 |
| 200,000: the second river followed, honoured | — | 100 %, yes / 2 %, no | 100 %, yes / 100 %, yes |

The outlet is the same route in every build (2,168 km to the sea near −8.5°, 1.8° at
200,000 nodes; 2,184 km at 50,000), Ironflow is followed 100 % and no receiver is
non-descending. Eastfeed's report gives its source at 639 m (the tests' settings), 77 m
(50,000 nodes) and 544 m (200,000), below the lake in each.

Considered and not adopted:

- **Leaving the second river out of the lowest rim** on the finished ground: at 50,000
  nodes (the tests' settings) the next lowest rim stood at 672.9 m, below the outlet
  (696.4 m; 814.3 m without Eastfeed), worn down beside Eastfeed's trench during
  erosion; at 200,000 nodes the lake was at the floor before the finished ground.
- **Holding its last node above the lake**, as a tributary is held above its trunk: the
  raised node is an embankment across the trench behind it, which fills and drains
  backwards (the tributary trials of the second revision).
- **Leaving the river as it lies from the first node held below the lake, banks
  included** (the first form tried): at 200,000 nodes a bank beside Northfeed's source
  lay below the lake, so Northfeed was never held and its rivers followed 2 % of it.
- **Reading the lake at the leaving course's last node before the lake**, a few metres
  higher: Glassmere with Northfeed at 200,000 nodes stood at 536.3 m against 536.4 m;
  no gain.

Consequences:

- Builds with no river ending in a lake that another course leaves are bit-identical:
  the pinned planet and sea floor, the river tests' planet, Glassmere with no river, with
  Ironflow through it and with Ironflow ending in it; no algorithm identifier moves.
  Planets with such a river change, and so do their regional tiles.
- A river into a lake is honoured only where the land falls to the lake along its line;
  one drawn from lower ground is not held from where it would climb, drains as the land
  does there and is reported not honoured.
- **Open:** Northfeed, honoured, still leaves Glassmere 25 m lower than without it at
  200,000 nodes (536.4 m against 561.8 m; 514.3 against 514.0 m at 50,000). Not by the
  hold: its water. The outlet routes 23 % more drainage, and an erosion step then lowers
  the outlet's first node (2.8 m at the 26th step of the last pass) where without
  Northfeed uplift outpaces erosion there and the hold keeps the outlet below the lake;
  the lake follows its outlet down. Whether a lake's level should ignore the water of
  the rivers drawn into it is the owner's call.
- **Open:** maps still mark a river not held as a drawn river: a planet map draws its
  line's nodes whatever their discharge (`Courses.authored`), and the level-1 window
  over Glassmere has drawn-course cells within two cells of 14 % of Eastfeed's line at
  200,000 nodes (none without Eastfeed). Telling maps which part a build held needs the
  finished ground's hold to say so (`pipeline/planet.py`).
- A river's nodes still count as a course where not held: they are no banks for other
  courses, the young depressions keep off them and province calibration leaves them
  out. The planets are not bit-identical to those without the river, but with Eastfeed
  the lake's level and Ironflow's drawn part match them to 0.1 m.

## Revision (2026-12-01): maps draw only what a build held of a river into a lake

Evidence: [drawn lakes, what a build held of a river into a lake](../research/authoring/2026-11-25-drawn-lakes.md#what-a-build-held-of-a-river-into-a-lake).

The previous revision left open that maps still marked a river the build did not hold
as a drawn river (14 % of Eastfeed's line on the level-1 window at 200,000 nodes).

1. **The build records what it held.** After the finished ground's hold, the planet
   reads where each river into a lake another course leaves stopped being held, by the
   hold's own test on the surface it gave the hold and the one it got back, and keeps
   per river how many of its path's nodes from the source were held
   (`Courses.held_length`). A build saves it as `course_held_nodes` only when it left a
   river in part.
2. **Maps, tiles and windows use it.** Planet maps draw only the held part as a drawn
   river; regional tiles and windows walk only that part, and its last stretch ends
   there with no level to stay above. The rest is drawn as the rivers the land makes.
3. **The report uses it.** Every enforced river gets `held_km`, the length of its drawn
   line held from the source, and `below_lake_from_km` is where the hold stopped.

Consequences: the ground does not change. Builds without drawn rivers are
bit-identical. Builds whose rivers were all held whole keep their planet, saved arrays,
tiles and windows; their river report entries gain `held_km`. A build that left a
river in part gains `course_held_nodes`, so its build hash, and with it its cached
tiles, are new, and its tiles and windows change along that river. Eastfeed's
deepest cut is now measured with its unheld nodes as banks (149 m → 4 m at 200,000
nodes). No algorithm identifier moves.
