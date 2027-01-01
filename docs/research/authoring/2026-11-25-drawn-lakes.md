# Drawn lakes — 2026-11-25

Decision: [ADR-0184](../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md).
Guide: [lakes in a geology recipe](../../world-geology.md#lakes).

## Question

Geology recipe version 3 ([ADR-0181](../../adr/0181-geology-recipe-version-3.md)) carries
lakes as outlines with an "always full" flag, but the planet refused them, and refused
drawn rivers ([ADR-0183](../../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md))
that end in or cross one. The 2026-11-24 design chose the mechanism (no uplift inside
the outline during erosion, a bed cut 100 m below the lowest rim afterwards, water from
`balance_lakes`, always-full lakes held at their spill). This package builds it, lets
rivers end in and run through a lake, and checks it on planet and regional maps.

## What was built

- The outline gets no uplift during erosion, fading to the surrounding uplift over one
  mesh spacing outside; its nodes are left out of province calibration.
- After volcanoes and wonders the bed is cut as a paraboloid 0.5–100 m below the lowest
  land rim node; young depressions are zero on the lake and its rim.
- `balance_lakes` fills it by its climate; a depression holding an always-full lake's
  node is held full to its spill.
- A lake with fewer than 8 final-mesh nodes is skipped and reported with the build size
  expected to hold it (8 × sphere area / outline area, rounded up).
- While the planet erodes, a course through a lake is held as one descending line, its
  lake nodes with it; the lake's other nodes are neither lowered nor used as neighbours
  (revised the same day: [a lake on a long river](#a-lake-on-a-long-river)). On the
  final ground the same rule runs first; then the bed is cut below the lowest rim and the
  course is cut into a stretch draining into the lake and one from its outlet, which
  starts below the lake read at that rim.

**A departure, found in the tests.** The design held a river into a lake like a
tributary into its trunk: its last node 0.5 m above the lake. The lowest rim is often
that river's own last node, so the river stood above its valley and its water left it:
the test feeder into a climate-filled lake followed 32 % of its line and its water
reached the sea. The stretch into a lake now has no level to stay above (it drains into
the lake); the feeder then followed 100 % and reached its lake 64 km from the drawn
mouth (20,000 nodes).

## Builds

Synthetic world `WorldSpec(seed=7, columns=512)` (radius 6,371 km), 30 Myr in 100 kyr
steps, one climate pass, seed 20261006. Two lakes 200 km in radius (124,223 km² outline):
one at the inland node of highest runoff more than 600 km from the coast and below
1,500 m (lon -63.9°, lat -7.5°: 2,098 mm/yr runoff on the build without lakes) and one
at the driest such node at least 3,000 km away (lon -67.3°, lat 22.4°: 0.007 mm/yr). Each
size was built three times: without lakes, with both lakes always full and with both
filled by their climate. "Ring" is land one to three mesh steps outside the outline.

| | 50,000 nodes | 100,000 | 200,000 |
|---|---|---|---|
| Nodes inside the outline (wet / dry) | 10 / 10 | 26 / 26 | 50 / 48 |
| **Always full, wet site:** level / lowest rim (m) | 123.0 / 123.0 | 94.3 / 94.3 | 98.0 / 98.0 |
| area (km²) / share of the outline under water | 112,649 / 1.00 | 132,409 / 1.00 | 127,522 / 1.00 |
| open, outflow (m³/s) | 236 | 1,587 | 2,513 |
| **Always full, dry site:** level / rim (m) | 341.9 / 341.9 | 352.3 / 352.3 | 402.3 / 402.3 |
| area / share | 113,167 / 1.00 | 135,145 / 1.00 | 122,968 / 1.00 |
| outflow (m³/s) | 0 | 0 | 0 |
| **Climate, wet site:** level (m), closed | 86.2, closed | 80.4, closed | 86.5, closed |
| area / share | 79,950 / 0.70 | 102,458 / 0.77 | 112,758 / 0.88 |
| **Climate, dry site:** level (m) | no water | 252.4, closed | 306.4, closed |
| area / share | 0 / 0.00 | 3,082 / 0.04 | 2,641 / 0.02 |
| Water outside the outline (km²), every lake | 0 | 0 | 0 |
| Mean runoff / potential evaporation inside, wet site (mm/yr) | 559 / 1,870 | 369 / 1,829 | 359 / 1,825 |
| Non-descending receivers | 0 | 0 | 0 |
| Build time without / with lakes (s) | 16 / 9 | 28 / 20 | 76 / 70 |

- An always-full lake covers its whole outline at every size and stands exactly at its
  lowest rim. Its area is the mesh nodes' area: 91–109 % of the outline.
- The "wet" site is wet only by its river runoff: inside the outline runoff is
  360–560 mm against 1,830–1,870 mm of open-water evaporation, so the climate-filled lake
  there is closed, its water covering 70–88 % of the outline. The dry site holds a pan of
  2–4 % or nothing; the build marks it not honoured and warns. No climate-filled lake
  spilled outside its outline.

**The land around** (medians of ground height, with the lakes / without them; the
always-full and climate-filled builds share their ground):

| | 50,000 | 100,000 | 200,000 |
|---|---|---|---|
| Wet site, inside the outline | 47 / 589 | 38 / 295 | 47 / 297 |
| rim | 254 / 252 | 199 / 241 | 180 / 277 |
| ring, mean change | −27 m | −55 m | −58 m |
| Dry site, inside | 276 / 657 | 298 / 531 | 348 / 505 |
| rim | 401 / 676 | 461 / 572 | 417 / 604 |
| ring, mean change | −44 m | −55 m | −98 m |

The uplift-free outline and the bed take 160–540 m off the ground inside. The rim falls
too, by up to 275 m, and the land one to three spacings out by 27–98 m on average: the
outline's rivers cut back into its surroundings. The fade is one spacing, so on finer
meshes the lowering reaches less far in kilometres but erosion carries it further in
nodes.

**A river through a lake, 200,000 nodes.** Course 1 of the river tests through a
300 km always-full lake a third along its first leg (111 nodes inside): the lake is at
96.0 m, its rim 96.6 m, 284,080 km² of water over 100 % of its outline, outflow 28 m³/s
in this climate (630c85f, the course cut at the lake during erosion: 376.0 m, rim
377.0 m, 0 m³/s); the water leaves onto the course below the lake, along the shore past
the outlet, and no receiver is non-descending. The routing follows 94 % of the line
(lake part left out) and reaches the sea 163 km from the drawn mouth, so the river is
not honoured; without the lake the same river follows 95 % and reaches the sea 163 km
from its mouth too, so the miss is the river's, at its mouth, not the lake's.

**The tests' fixture** (20,000 nodes, 6 Myr, no climate): course 1 through Fullmere
(300 km, always full, 13 nodes): level 434 m (769 m at 630c85f), 100 % covered, open,
905 m³/s; a feeder 900 km into
Rainmere (300 km, climate, 10 nodes): followed 100 %, the lake closed at 65 m over 70 %
of its outline; Tinymere (60 km, 0 nodes) skipped, needs 370,000 nodes. 40,000 nodes:
Fullmere 100 % covered.

## A lake on a long river

On four-shores with the example geology, Ironflow (the river report's 13,193 km river
across the belt) through Glassmere, a 114,233 km² ellipse on its middle bend
(source-map centre 200, 90.5; half-axes 2° and 1.5°), filled by its climate, one climate
pass. At 630c85f:

| | 50,000 nodes | 200,000 nodes |
|---|---|---|
| Lowest rim / level (m) | 42.4 / 31.3, closed | 19.4 / 18.4, open |
| Water over the lake / outside the outline (km²) | 899,823 / 805,050 | 630,371 / 520,165 |
| Ironflow nodes above the lake at the 1 m floor | 13 of 101 | 158 of 213 |
| Ironflow followed | 20 % | 100 % |

**Diagnosis.** Profiles along Ironflow from source to mouth (`w5b_glassmere.py`), with
and without the lake, at the end of erosion and on the finished ground, 50,000 nodes:

- **Without the lake** the reach above Glassmere's site lies at 751 m at the source and
  516–677 m down to the site, its banks 600–1,400 m. It is not at the land floor, so
  "a long lowland river reaches the floor before its lake" was not the cause.
- **With the lake, at the end of erosion**, the course from its 6th node to the lake is
  a filled flat at 25.2–25.3 m (1 mm a node, the depression fill), the source at 271 m.
  The lake's nodes along the course stand at 32.9, 62.9, 87.5, 44.9 and 175.4 m (no
  uplift, but no river through them), and the course below the lake starts 0.5 m below
  the last of them, at 174.9 m. The lake's nodes, left out of the course rule, were a
  dam on the line: the rule took the course above them below its banks every step, the
  course became a closed depression, filling put it level with its lowest exit, a bank
  beside its 6th node at 25.2 m, near the source and the coast, and the river drained
  backwards there. Erosion then brought the valley down to that outlet: banks of
  25–40 m beside the course's upper third (600–1,400 m without the lake), the source at
  271 m instead of 751 m.
- **On the finished ground** sediment filling left the course on a 42.3 m plain; the
  rule cut it 0.5 m a node from 42.3 m at its 5th node to the 1 m floor at its 88th,
  13 nodes before the lake. The bed was cut below the lowest rim before that cut,
  42.4 m, but the course node before the lake ended at 1.0 m, so the lake's water
  (31.3 m by its climate) filled the river's trench for 73 nodes: the 805,050 km²
  outside the outline is that trench (its banks, 54–890 m, stand above the water).
- 200,000 nodes alike: the course's lower reach above the lake filled flat at 19.4 m at
  the end of erosion, the lake's nodes 21.6–348.6 m along the course, and 158 of the 213 nodes
  above the lake at the floor on the finished ground.

The orchestrator's reading holds in its mechanism (the lake's nodes, skipped by the
rule, stay high while the rule takes the course above down; the lake is a dam on the
line) but not in its scale: the dam acts during erosion, reverses the river and lowers
the whole valley; without the lake the reach is not at the floor.

**Remedies tried.** A, adopted:

| | 50,000 nodes | 200,000 nodes |
|---|---|---|
| Level (m) | 336.4, open, 42,540 m³/s | 351.3, open, 26,581 m³/s |
| Water inside / outside the outline (km²) | 94,773 / 0 (8 nodes, 100 %) | 110,206 / 0 (43 nodes, 100 %) |
| Ironflow above the lake on the finished ground (m) | 358–751 | 361–805 |
| Lake nodes on the course, end of erosion → bed (m) | 337.8–342.2 → 236.9–311.7 | 353.3–360.7 → 253.8–317.6 |
| Lowest rim | the outlet, 336.4 m | the course node past the outlet, along the shore, 351.3 m |
| Ironflow followed, mouth | 100 %, 47 km | 100 %, 29 km |

A holds the course through the lake's nodes as one descending line during erosion (the
lake's other nodes still neither lowered nor neighbours), and on the finished ground
runs that rule first, takes the lowest rim on that ground, cuts the bed below it and
then cuts the course at the lake as before. The uplift-free outline wears down along the
river, the course through it standing 0.5–7.9 m above the outlet at the end of erosion.
No node of the river above the lake lies below its level. B (a floor from the lake
upstream) was not needed for a river through a lake; C's report is added for lakes with
no bed (below).

**A river ending in a lake.** Ironflow cut at Glassmere (its first three points, ending
in the lake) floods at 630c85f and after A alike (A leaves a course ending in a lake
as it was): 50,000 nodes, level 42.3 m closed, 1,051,712 km² outside the outline,
Ironflow followed 8 %; 200,000 nodes, 22.2 m, 771,066 km² outside, 8 %. The lake has no
outlet below the river's valley: during erosion the course into it is a dead end, filled
and drained backwards as above. Tried and undone (50,000 nodes unless stated):

- the lake held 0.5 m below the course's last node during erosion: the same flood
  (42.3 m, 1,051,712 km² outside); course and lake filled flat at 24.9 m;
- that, plus a floor per course in the kernel at the lake's lowest rim off the courses
  + 0.5 m: raising nodes to it, a second lake formed on the river (57.9 m over 69 course
  nodes) and Ironflow followed 27 %; never raising them, no water outside, but the basin
  stood at its plateau's spill (1,046 m; 1,055 m at 200,000 nodes) and Ironflow followed
  5 % (0 %); with an always-full Glassmere at the tests' settings it still left
  436,493 km² outside.

None of these is adopted: each changes the shared kernel and none keeps both the river
and the lake's outline.

**Where the dead end spills** (`w6_spill.py`, 50,000 nodes, climate on, at 1854573):
the erosion's routing was read every 25 steps. From the 5th step on, the water leaving
the lake's lowest node ran back along the course from its last node (index 100) to its
6th and left the depression there: at a course node (index 6, 0 km off the course) or,
in some steps, at a node 243 km from the lake; course nodes 6 to 100 (95 nodes) were
raised by the depression fill in every record, and each calibration round repeated it
(fill level 919 → 366 m, then 924 → 34 m in the last rounds). At the end of erosion the
course stood at 24.9–25.0 m from its 6th node to the lake, the finished routing ran
along the course only over its first 5 nodes. The orchestrator's reading holds: the
held trench and the lake are one closed depression spilling at a bank near the
river's source and the coast, and the river drains backwards.

**Adopted: the lake drains by a course the planet picks** (ADR-0184, second revision).
The first river ending in a lake no drawn river leaves is carried on across it by the
shortest route over the final mesh to the sea, as if drawn through the lake
(`carry_through_lakes`). Builds on four-shores with the example geology, Ironflow
ending in Glassmere (`w6_cases.py`); before = 1854573:

| | Level (m) | Outside the outline (km²) | Ironflow followed | Lowest river node above the lake less level (m) | Outlet |
|---|---|---|---|---|---|
| 50,000, climate, before | 42.3 closed | 1,051,712 | 8 % | −41.3 | none |
| 50,000, climate | 515.1 open, 45,277 m³/s | 0 | 100 % | +1.5 | 2,216 km to −8.4°, 0.9° |
| 50,000, always full | 515.1 (the climate fills it) | 0 | 100 % | +1.5 | same |
| 50,000, the tests' settings | 696.8 open | 0 | 100 % | +1.5 | same |
| 200,000, climate, before | 22.2 closed | 771,066 | 8 % | — | none |
| 200,000, climate and always full | 567.5 open, 27,232 m³/s | 0 | 100 % | +3.5 | 2,153 km to −8.5°, 1.8° |

Non-descending receivers are 0 in all. The lake's water leaves at the outlet's first
node and follows it to the sea (every outlet node within a spacing of the water's path;
on the path itself 22 of 25 nodes at 50,000 and 41 of 42 at 200,000, the rest a node
aside). A level-1 tile over the outlet (the tests' 20 km tile, `_held_in_tile`) keeps
it (share ≥ 0.95, no non-descending receivers; `test_a_river_ending_in_a_lake_drains_on_by_a_course_the_planet_picks`).

Two rivers ending in Glassmere (Ironflow and a second; only the first is carried):

| | Level (m) | Outside | Followed | Lowest above the lake less level (m) |
|---|---|---|---|---|
| Northfeed from the north-west high ground, 50,000 climate | 142.6 | 0 | 100 %, 100 % | +38.8, +0.5 |
| the same, tests' settings | 212.7 | 0 | 100 %, 100 % | +106.7, +0.5 |
| the same, 200,000 climate | 103 | 0 | 100 %, 100 % | +3.5, +4.3 |
| Eastfeed from Ironflow's coastal lowland, 50,000 climate | 10 | 0 | 100 %, 100 % | +69.3, +0.5 |
| the same, tests' settings | 278.9 | 0 | 100 %, 100 % | +419.5, +0.5 |
| the same, 200,000 climate | no water: rim at the 1 m floor | — | 100 %, 100 % | — |
| Eastfeed, 50,000 climate, before | 39.0 closed, 1,496,515 km² outside | | 14 %, 7 % | −38.0, −24.5 |

A river ending in a lake makes the lake no higher than its last reach: Eastfeed rises
beside the low valley that was Ironflow's lower reach, so it pulls the lake down, to the
land floor at 200,000 nodes, where the lake has no bed; the build reports it so.

A river through Glassmere plus Northfeed ending in it: nothing is derived; level 148 m
(climate) and 216.0 m (tests' settings), both rivers followed 100 %, nothing outside. At
1854573 Northfeed was not held at 50,000 nodes (78 km from Ironflow near the lake);
the mouths of rivers ending in lakes now count as confluences for the separation rule.
A river through the lake alone and the lake with no river give the same digests before
and after (50,000 nodes, climate: `558ca1fc4605ed66` / `1270195b6fe54b1d` /
`3a9b16a1ab3f8436` and `c2d0e8f096c62349` / `89366898e3beae8e` / `fcb208a0b735f103`).

The tests' fixture (20,000 nodes, no climate): Feeder into Rainmere followed 100 %
before and after, none outside; Rainmere's outlet runs 105 km to the sea, the lake is
still closed, at 9.8 m (65.1 m before), over 80 % of its outline (70 %). Fullmere and
Through are unchanged.

**Tried and dropped:**

- *Carrying every river ending in the lake*, the others into the first's line inside the
  lake as tributaries (held 0.5 m above the trunk's lake node): the north-west river
  drawn from (200, 70) and from (185, 75) were raised at the junction to 366 and 377 m,
  their trenches filled behind at 109 and 300 m and drained backwards; with a river
  through the lake, Ironflow followed 66 % and the lake held no water (the first line)
  or covered 62 % of its outline (the second). Left draining into the lake, the second
  was followed 100 % and the lake stayed full (148 m).
- *The full separation from the rivers' lines up to the outline*: with Ironflow and
  Eastfeed ending in Glassmere at 50,000 nodes no rim node lay three spacings (309 km)
  from both, no route was found and the lake flooded as before.
- *A route over the filled pre-erosion ground*: not tried; that ground is texture and a
  gentle rise from the coast, so its paths run to the nearest coast as the shortest
  route does, but differ by mesh.
- *A closed terminal basin* (the second remedy): not needed.

**Report.** The lake line prints the water outside its outline when any stands beyond
the outline's ring of rim nodes; a lake with more than a quarter of its outline's area
in water outside is not honoured: *WARNING: drawn lake Glassmere is not honoured:
1,051,712 km² of its water stands outside its outline, 921% of the outline's area: its
basin fills above its rim; draw it where its river runs on through it, or off the
river.* A lake whose lowest rim lies within 0.5 m of the 1 m land floor has no bed and
holds no water, and its warning says *at the land floor … draw it on higher ground,
higher up its river or off it* (pinned on a bare mesh; no build here produced one).

**The tests' settings** (6 Myr, no climate, 50,000 nodes, Glassmere always full): at
630c85f 1,051,712 km² outside, through and ending alike; after A, through: level
694.8 m, none outside, Ironflow followed 100 %; ending: unchanged, not honoured; with
the planet's outlet, ending: level 696.8 m, none outside, followed 100 %.

## Regional maps

The river tests' 20,000-node fixture with course 1 through a 300 km always-full lake,
three lake positions along the first leg; a tile of 20 km nodes on an 800 km patch
centred on the lake (`enrich`, 600 km² process area, 3 iterations), and windows of
levels 1 (30 km, 150 km radius) and 2 (10 km, 60 km) at its centre. After A and the
tile rule below:

| Lake centre along the first leg | 0.3 | 0.5 | 0.7 |
|---|---|---|---|
| Planet lake level / rim (m) | 434.2 / 434.7 | 259.2 / 260.7 | 167.1 / 168.1 |
| Water leaves at the outlet / onto the course below | yes / yes | no / yes, 2 nodes on | no / yes, 1 node on |
| Tile: water heights (m) | 433.4–434.2 | 258.4–259.2 | 166.1–167.1 |
| Tile: course kept above / below the lake | 1.00 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 |
| Tile: stretches into / out of the lake | 1 / 1 | 1 / 1 | 1 / 1 |
| Tile: outlet's first node against the lake's lowest water (m) | 315.7 / 433.4 | 257.9 / 258.4 | 165.6 / 166.1 |
| Tile: the lake drains onto | the outlet | the outlet | the outlet stretch's 2nd node, on the shore |
| Window 1: lake pixels' heights (m) | 434.1–434.2 | 259.2 | 167.1–169.1 |
| Window 2 | 434.2 | 259.2 | 167.1 |
| Non-descending receivers (planet, tile, windows) | 0 | 0 | 0 |

At 630c85f (the course cut at the lake during erosion) the planet lakes stood at
769.2, 501.1 and 336.2 m, and at 0.5 the tile kept 0.53 of the course below the lake.
"Kept" is the share of the course's planet links, 1 km apart and more than two tile
spacings from the tile's lake water, within two tile spacings of the river traced from
the course's first tile node. Window 1 at 0.7 counts other lakes and ponds of the window
among its lake pixels.

- Planet maps and windows show the drawn lake as water at its level: it is a planet
  lake, and the existing machinery carries it.
- A tile holds the lake at its level less the young landforms sampled there, so its
  water stands up to 1.0 m uneven, and a stretch leaving the lake started below the node
  it entered by, which may stand above the lake's lowest: on the revised planet at 0.7
  the outlet's first node stood 0.5 m above the lowest water. **The tile rule**: a
  stretch leaving a lake starts below the lowest node of that lake's water in the tile
  (`below_lakes`); at 0.7 the first node is then 0.5 m below all the water.
- **What 0.53 was.** On the 630c85f planet with the tile rule added, the 0.5 tile still
  kept 0.53 below the lake: the outlet stretch started at 499.8 m, below the lowest
  water (500.3 m), but a bank off the course beside the lake stood at 461.0 m, 39 m
  below the water, and the lake drained there, rejoining the course ten nodes on. The
  planet's dam had left the ground round the lake below the lake. On the revised planet
  the lowest bank off the course beside the tile's lake stands 11–16 m above the water
  at 0.5 and 0.7; at 0.3 one stands 83 m below it, but the course's outlet is lower
  still (315.7 m) and the lake drains there. All three keep 1.00 with or without the
  tile rule.
- At 0.5 and 0.7 on the planet the lake drains onto the course one or two nodes past
  the outlet, where the course runs along the shore.

### A river reaching its lake on a region map

The app check (four-shores, example geology, Standard detail of 200,000 nodes, climate
on, Ironflow through Glassmere) showed a level-1 region over the lake with Ironflow's
river band ending about 100–150 km before the lake's western shore, thin streams of
lake colour from there to the lake, and the lake's water leaving at its south-eastern
shore and running along it before turning onto the drawn line. Measured on the app's
own level-1 tiles (5 km nodes, 630 km patches, the level-1 grid's tiles nearest where
Ironflow enters and leaves the lake) and its level-1 window (400 km radius about the
lake, 0.86 km routing cells), 50,000 and 200,000-node parents, climate on:

**Inflow.** The guess that a tile stops holding the course a planet spacing before its
lake was wrong: in every tile the stretch into the lake ends one tile node from the
lake's water (3.1 km at 50,000 nodes, 4.8–5.2 km at 200,000). Two other causes:

- At 200,000 nodes the tile's walk of the course broke at a hole in the level's
  world-fixed nodes: a point of the course's link 1.00 tile spacings from every node, the
  limit at which a point counted as over the tile. The piece before the hole ran on by
  breadth-first search to the nearest fixed node, the lake 85 km off the line (35
  nodes), and the next piece started afresh. The tile's river from 150 km up the course
  took the run-on branch: 157 km off the course, entering the lake 73 km from it. Holes
  measured along Glassmere's tiles reach 1.00–1.22 spacings inside the patch.
- The window's lake water covered the last 154 km (200,000) and 363 km (50,000) of the
  river: a river draining 9–17 million km² graded to its lake lies within the 2 m above
  the lake's level that a window lets lake water stand, and the window's carve takes
  it lower still (to 15 m below the level 40 km up). Rivers end where lake water
  starts, so the band ended there and the lake's thin arm along the carve was drawn on.

**Outflow.**

- On the 200,000-node planet the path's first node past the lake ran along the shore:
  it and the next both border the lake. Held descending, the second was the lowest rim
  (351.3 m); the first stood 0.5 m above the lake and drained back into it, and the lake
  left 45 km along the shore. At 50,000 nodes the path leaves directly.
- A tile's lake drained at its lowest exit, not into the stretch leaving it: 24.7 km
  from the stretch's first node and 8.6 m lower at 50,000 nodes, 13.5 km away at the
  same height at 200,000. The ground beside a lake held as fixed water erodes freely.
- The window's lake water left 130 km (200,000) and 397 km (50,000) from where the
  path leaves it and ran along the shore to the course: at 200,000 nodes the course
  carried half the river's water only from 151 km past the lake; at 50,000 nodes the
  river ran round the lake's southern half. With the tiles draining into the river it
  still left 72 km away at 200,000 nodes, by a cell 2.1 m below the level where the
  tiles' blend left the shore low.

**Adopted** (planet: ADR-0184 revision; regional: ADR-0183 revision):

1. A course past a lake leaves it from the last node beside it: the path between is
   replaced by a walk through the lake that keeps off the rest of the path
   (`leave_from_shore`).
2. A tile walk counts a point as over the graph within 2 spacings, not 1
   (`GRAPH_REACH_SPACINGS`).
3. A tile's lake drains into the first node of the stretch leaving it, once that node
   stands below the lake (`course_exits` into `route`'s `single_outlets`); a part of
   the lake not joined to that node inside the lake drains as before.
4. A window's lake water reaches no farther up a drawn river than 2 level spacings from
   the parent's lake (`up_courses`), and a lake a drawn river leaves is walled 4 m
   above its level, in the routed relief only, on every shore cell more than 2 level
   spacings from the river's first cell (`outlet_walls`).
5. The regional algorithm moves to `planet-blended-tiles-v37`, since tiles of builds
   with drawn rivers change.

| Ironflow through Glassmere | 50,000 before | 50,000 after | 200,000 before | 200,000 after |
|---|---|---|---|---|
| Planet: lake drains at the path's first node past it | yes | yes | no, 45 km on | yes |
| Planet level (m) | 336.4 | 336.4 | 351.3 | 357.2 |
| Tile: stretches into the lake (run-on branches) | 1 (0) | 1 (0) | 2 (1) | 1 (0) |
| Tile: last held node to the lake's water (km) | 3.1 | 3.1 | 5.2 | 4.8 |
| Tile: river from 150 km up enters the lake, km from the course | 0 | 0 | 73 | 0 |
| Tile: lake drains, km from the outlet stretch's first node | 24.7 | 0 | 13.5 | 0 |
| Tile: river from the lake's exit follows the course below | 0.992 | 0.992 | 1.00 | 1.00 |
| Window: lake water up the course from the parent's lake (km) | 363 | 17 | 154 | 5 |
| Window: inflow, half the river's water to the lake water (km) | — | 1 | 1 | 1 |
| Window: lake's main exit, km from where the path leaves its water | 397 | 2.3 | 130 | 6.6 |
| Window: course carries half the water from (km past the lake) | 10 | 1 | 151 | 4 |
| Non-descending receivers (tiles, windows) | 0 | 0 | 0 | 0 |

"Before" is the 53259d0 tree. The "half the water" rows measure the largest discharge
within two cells along the planet's path every kilometre (a gap of 1 km is the step);
at 50,000 nodes before, the course 150 km above the lake carried almost none of the
river (1 m³/s), which ran beside it.

Ironflow ending in Glassmere, carried on by the outlet the planet picks (the planet is
the same before and after: digest `f19cbee29c4c977b` at 200,000 nodes):

| Ironflow ending in Glassmere | 200,000 before | 200,000 after | 50,000 after |
|---|---|---|---|
| Tile: stretches into the lake (run-on branches) | 2 (1) | 1 (0) | 1 (0) |
| Tile: river from 150 km up enters the lake, km from the course | 73 | 0 | never: it joins the outlet stretch beside the mouth |
| Tile: lake drains, km from the outlet stretch's first node | 0 | 0 | 0 |
| Tile: river from the lake's exit follows the course below | 1.00 | 1.00 | 1.00 |
| Window: lake water up the course from the parent's lake (km) | 289 | 5 | 17 |
| Window: inflow, half the river's water to the lake water (km) | 1 | 1 | 12 |
| Window: lake's main exit, km from where the path leaves its water | 2.8 | 2.8 | 8.4 |
| Window: course carries half the water from (km past the lake) | 8 | 8 | 4 |
| Non-descending receivers (tiles, windows) | 0 | 0 | 0 |

At 50,000 nodes the planet's route leaves Glassmere (8 nodes) from the one lake node
the river enters by, so in tiles and windows the river's stretch into the lake and the
outlet's stretch out of it touch beside the mouth, 157 m apart in height, and the river
runs straight into the outlet past the lake; the lake drains into the outlet there. Not
changed here (the route is ADR-0184's second revision); the 50,000-node "before" of
this variant was not measured.

**Tried and dropped.**

- Starting the outlet stretch in the window below the lowest cell beside the parent's
  lake (the tiles' `below_lakes` rule for windows), and again below the lowest cell
  beside the lake's water: no change at all (the same exit 72 km away), because the
  cells between the water and the river's first cell were parent-lake cells 31–39 m
  below the level, not lake water, so the lake's water never reached them.
- Walls 2 m above the level (the shore's own limit): lake water still stood on them,
  reached past them the valley the lake had run out by and drew a thin arm round its
  southern shore at 50,000 nodes (1,535 lake cells more than 20 km from the parent's
  lake, up to 58 km). Lake water computed on the ground under the walls did the same.

### A river ending in a small lake on a coarse planet

Four-shores, Ironflow cut to end in Glassmere, climate on, 50,000 nodes (Glassmere holds
8 nodes), the app's level-1 tiles and window as above.

**The route.** The planet's path entered the lake by node 20693 (16 km inside the
outline) and the picked route left by the same node: one lake node on the path. Its
first land node (21070) lay 0.4 km outside the outline and 146 km from Ironflow's line.
Distances to the river's line here are to the line the rule uses: the drawn line cut at
its first point inside the lake (`resolve_courses`), not the drawn line on to the lake's
middle. The route keeps 309 km (three spacings of this mesh) from the lines of rivers
ending in lakes only beyond 309 km of the lake's outline, and 320 km of Ironflow's line
lay within that reach, so the river's own approach counted as free ground. At 200,000 nodes the
route crossed 5 lake nodes and left 161 km from where the river entered, its first land
node 216 km from the line. The coordinator's reading was right for the route.

**The tile.** With the route crossing the lake (3 lake nodes, leaving 243 km from the
entry, its first land node 349 km from the line), the tile's river still never entered
the lake: the tile had cut the outlet 120 m below the lake (first node 394.4 m against
514.0 m), 140 of the lake's 279 shore nodes lay below the lake down to 394.9 m, and the
river's reach above the lake was cut to 394.9 m and left its last node into a shore
channel that ran along the lake's south-western shore to the outlet. At 50,000 nodes
through the lake 123 of 278 shore nodes lay below it too, but there the outlet is on the
far side and the river's reach drained into the lake. The window followed the tiles:
half the river's water left the course 12 km before the lake.

**Adopted.** (1) The route keeps the separation from the whole line of the river it
carries on (ADR-0184, revision of 2026-11-26). (2) A tile floors the land off the
courses that the parent lake's cover reaches, joined to a lake a drawn river's stretch
enters or leaves, at that lake's lowest node (`lake_floors`; ADR-0183, revision of
2026-11-26). The tile identifier moves to `planet-blended-tiles-v38`.

| Ending in Glassmere | 50,000 before | route only | both | 200,000 before | both |
|---|---|---|---|---|---|
| Lake nodes the route crosses | 1 | 3 | 3 | 5 | 7 |
| Planet level (m) | 515.1 | 514.0 | 514.0 | 567.5 | 561.8 |
| Water outside the outline (km²) / Ironflow followed | 0 / 100 % | 0 / 100 % | 0 / 100 % | 0 / 100 % | 0 / 100 % |
| Tile: shore nodes off the courses below the lake | — | 140 of 279 | 0 | 0 of 306 | 0 |
| Tile: river from 150 km up enters the lake, km from the course | never | never | 0 | 0 | 0 |
| Tile: lake exit, km from the outlet stretch's first node | 0 | 0 | 0 | 0 | 0 |
| Window: inflow, half the river's water to the lake water (km) | 12 | 12 | 1 | 1 | 1 |
| Window: lake's main exit, km from where the path leaves its water | 8.4 | 7.7 | 1.2 | 2.8 | 1.7 |
| Non-descending receivers (planet, tiles, window) | 0 | 0 | 0 | 0 | 0 |

The through variants keep their figures with the floor (the planets do not change):
at 50,000 nodes the lake's main exit lies 3.2 km from where the path leaves (2.3
before), at 200,000 nodes 3.2 km (6.6 before); river into the lake 0 km and the lake
draining at the outlet stretch's first node in all four tiles.

**The least lake.** On a bare 20,000-node mesh a lake of 8 nodes (220 km about its
centre) with a river ending in it from the sea's side: the old route left 186 km from the
river's line; the new one keeps the 479 km separation. Asked for 1,500 km, no route
exists and the outlet is reported missing (`found: false`).

**Tried and dropped.** The route rule alone (the "route only" column): the river still
ran past the lake in the tile and the window.

### The ending variant's rivers without a belt

The level-1 windows of 400 km about Glassmere at 200,000 nodes, through and ending:

| | through | ending |
|---|---|---|
| Belt coverage over land (pixels) | 8,993 | 9,694 |
| River ink / intermittent ink (pixels) | 3,622 / 853 | 4,635 / 531 |
| Precipitation / PET / P÷PET over land (shown climate) | 842 / 1,885 mm / 0.45 | 1,088 / 1,851 mm / 0.59 |
| Tree / grass cover over land | 0.16 / 0.69 | 0.46 / 0.52 |
| Mean height over land (m) | 1,014 | 1,132 |
| Planet over the disc: precipitation / runoff (mm) / height (m) | 801 / 84 / 882 | 1,045 / 158 / 1,020 |
| Ironflow above the lake: drainage (million km²), slope (m/km) | 8.7–8.9, 0.31 | 8.6–8.8, 0.13 |
| Lake level (m) | 357.2 | 567.5 |

The belts are drawn, slightly more of them in the ending variant; they are a band of
riparian green, and on ground with three times the tree cover they do not stand out.
The ending variant's planet stands 140 m higher over the region and gets 30 % more rain
(runoff nearly doubled): a different recipe (Ironflow's last two legs not drawn, the
outlet running south-west instead of east) eroded a different planet, whose climate is
wetter there. Nothing is changed for it.

## A second river into a lake

Decision: [ADR-0184, revision of 2026-11-29](../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md#revision-2026-11-29-a-river-into-a-lake-is-held-only-above-the-lake).

Four-shores with the example geology and Glassmere, Ironflow cut to end in Glassmere
(`IRONFLOW[:3]`, carried on by the outlet the planet picks), and a second river ending
in it: Eastfeed, drawn from (232, 100), Ironflow's fourth point in its coastal lowland,
to (201, 90.5); or Northfeed, from (185, 75) on the high ground to the north-west, to
(199.5, 89.7). Climate on, one pass, the lake filled by its climate, unless the tests'
settings are named (6 Myr in 250 kyr steps, no climate, Glassmere always full). Before
is 1eea78d.

**Where the second rivers run.** The ground under each line on the planet built without
it (nearest nodes every 20 km, from the source):

| | Eastfeed, tests' settings | Eastfeed, 200,000 | Northfeed, tests' settings | Northfeed, 200,000 |
|---|---|---|---|---|
| At its source (m) | 639 | 520 | 2,009 | 1,208 |
| Highest on its line (m) | 2,853 | 2,732 | 3,071 | 3,314 |
| At the lake's shore (m) | 981 | 592 | 933 | 571 |
| Glassmere's level (m) | 696 | 562 | 696 | 562 |

Eastfeed starts below the lake; Northfeed starts above it. Both lines cross a range.

**The trace** (`w16_trace.py`: the erosion's routing read every 25 steps on the final
mesh, the finished ground's lowest rims read where the bed is cut):

- 200,000 nodes, Eastfeed. Held from its source as a descending line into the lake,
  with no level to stay above, Eastfeed's last node stood at 626 m at the second step
  against the outlet's 667 m. From the 25th step of each pass the lake's water left by
  Eastfeed's first node, backwards along its trench; the lake's fill level fell from 650
  to 60 m by step 150 while the outlet stayed at 661–635 m; then the course through the
  lake fell with the ground about it (outlet 635 → 67 m between steps 125 and 150) and
  reached the 1 m floor at the end of each pass (outlet 1.0 m, Ironflow's last drawn
  node 1.65 m). On the finished ground Eastfeed's last node, at the floor, was the
  lowest rim (1.0 m): no bed, no water.
- 50,000 nodes, the tests' settings, Eastfeed. The lake's water left by the outlet
  throughout (fill 706 → 697 m), and Eastfeed's trench was filled flat at 313 m. On
  the finished ground the hold cut Eastfeed from 312 to 287 m; its last node, 287.4 m,
  was the lowest rim (the outlet stood at 696.4 m, and the next lowest rim at 672.9 m,
  worn down beside the trench; 814.3 m without Eastfeed). The bed was cut below 287 m.
- Northfeed alike: held down to the lake's lowest rim, it left the lake at 216 m (the
  tests' settings, its last node the lowest rim at 216.8 m), 149 m (50,000 nodes) and
  82 m (200,000), against 696, 514 and 562 m without it, and was reported honoured.

**The fix.** A river ending in a lake another held course leaves is held above the lake
(ADR-0184, revision of 2026-11-29): above the leaving course's first node past the lake
while the ground changes, above the lake node it ends at, read at the rim, on the
finished ground; each node at least as many 0.5 m steps above that as nodes remain;
where a bank lies lower the node is held at that height; from the first node whose own
ground lies lower, it is left as it lies. Glassmere with Ironflow ending in it:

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

With Eastfeed the lake's level, area and outflow route and Ironflow's drawn part are
those of the planet without it, to 0.1 m; Eastfeed's nodes still count as a course (no
banks for other courses, no young depressions, left out of calibration), so the planets
are not bit-identical. With Northfeed they match at 50,000 nodes (0.3 m) but not at
200,000 (below).

**Tried and dropped.**

- *The first form, releasing the river from the first node held below the lake, its
  banks included*: Glassmere kept its level with Eastfeed (561.4 m at 200,000 nodes),
  but a bank beside Northfeed's source lay below the lake, so Northfeed was never held;
  its rivers followed 2 % of it (lake 562 m).
- *Reading the lake at the leaving course's last node before it*, on the guess that
  Northfeed's valley wore down Ironflow's banks beside the lake (`w16_banks.py`): those
  banks stood at 640–1,100 m at the end of erosion, 100–490 m above Ironflow, and the
  lake stood at 536.3 m against 536.4 m.

**Northfeed at 200,000 nodes** (`w16_ratchet.py`: Ironflow's carried course from four
nodes above the lake to two past it, before and after each erosion step and hold, every
25th step). At the 26th step of the last pass, without Northfeed the outlet routes
5.96 million km², the erosion step raises the outlet's first node from 655.5 to 663.3 m
(uplift outpaces erosion) and the hold takes it back to 655.3 m, 0.5 m below the lake's
line; the lake's nodes on the course move by less than 0.3 m. With Northfeed the outlet
routes 7.35 million km² (+23 %), the erosion step lowers the outlet's first node from
639.9 to 637.1 m and the lake's nodes on the course by 0.1–2.8 m (a steeper line
through the lake: 655.9 to 641.9 m against 658.8 to 655.8 m), and the hold moves none
of them. The second river's water tips the outlet from held by the hold to cut by
erosion, and the lake follows it down: 536.4 m against 561.8 m at the end. At 50,000
nodes the level is the same (514.3 against 514.0 m). Not changed (Open): whether a
lake's level should ignore the water of the rivers drawn into it is the owner's call.

**Regional maps.** The app's level-1 window of 400 km about Glassmere (`w16_window.py`;
images in the session's scratchpad, not tracked):

| Level-1 window, 400 km about Glassmere | Without a second river | Eastfeed, before | Eastfeed, after | Northfeed, after |
|---|---|---|---|---|
| 200,000 nodes: lake core under lake water | 0.975 | 0 (no lake) | 0.976 | 0.975 |
| 200,000: lake water heights (m) | 549.0–563.8 | — | 549.0–563.9 | 523.6–538.4 |
| 50,000 nodes: lake core under lake water | 0.975 | 0.983 | 0.976 | — |
| 50,000: lake water heights (m) | 501.2–516.0 | 4.7–16.9 | 501.2–516.0 | — |
| Non-descending receivers | 0 | 0 | 0 | 0 |

Before, at 200,000 nodes, the window had no lake: Ironflow and Eastfeed ran as two big
rivers meeting in the dry basin; at 50,000 nodes the lake stood at 15 m with
Eastfeed a big river into it from the east. After, the window is that of the planet
without Eastfeed: the lake full at its level, Ironflow into it from the west and nothing
large from the east. Eastfeed is still marked: 14 % of the points of its line have a
drawn-course cell within two cells at 200,000 nodes and 3 % at 50,000 nodes (3 % before
the change too; none without Eastfeed): the window still holds stretches of it, which are drawn
whatever their discharge; which stretches is not traced (Open).

**Report lines.** Eastfeed at 200,000 nodes: *WARNING: drawn river Eastfeed is not
honoured: it starts at 544 m, below Glassmere's level (562 m), so it cannot run into the
lake and drains as the land does; start it on ground higher than the lake, or end it
elsewhere.* Its entry has `lake_level_m`, `source_m` and `below_lake_from_km` 0.0. The
source is the height of the first node of the river's path, which lies in the coastal
lowland (77–639 m in these builds).

**Bit-identity.** Unchanged on the final tree: the pinned planet and sea floor
(`test_the_landform_example_builds_a_pinned_planet`, `test_sea_floor_of_a_small_build_is_pinned`),
the river tests' planet (`5ab0e34d0ceb99b0`, `eb71fe4be5b4ce5e`, `ef759b34053b7c20`,
`w5_bitid.py`) and its tiles (`tests/test_planet_rivers.py`), and Glassmere at 50,000
nodes with Ironflow ending in it (`63159f5e137b899c`), through it (`558ca1fc4605ed66`)
and with no river (`c2d0e8f096c62349`).

**Tests.** `test_a_river_into_a_lake_is_held_only_above_the_lake` (a bare mesh: the
river into Amere from a lowland below the lake is left as it lies, from a plateau held
above the outlet; the finished ground reads the lake node; a regional graph gets the
same level) and `test_a_river_drawn_into_a_lake_from_below_it_leaves_the_lake_as_it_was`
(Eastfeed, the tests' settings: the lake within 5 m of its level without Eastfeed, the
same outlet, Eastfeed not honoured with its source below the lake) fail on 1eea78d; the
Northfeed test now also checks the lake's level against the build without Northfeed,
which fails on 1eea78d (216.3 against 695.8 m).

## What a build held of a river into a lake

Decision: [ADR-0184, revision of 2026-12-01](../../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md#revision-2026-12-01-maps-draw-only-what-a-build-held-of-a-river-into-a-lake).

The finished ground's hold leaves a river into a lake another course leaves as it lies
from the first node whose ground, or the node before it, leaves too little fall to the
lake. Maps, tiles and windows did not know that node: a planet map drew the river's
line whatever its discharge (`Courses.authored`), and tiles and windows walked the
whole line as a drawn river (`course_sequences`).

**The record.** After that hold the build reads, on the surface it gave the hold and the
one it got back, where each such stretch stopped (`record_held`: the hold's own test,
the nodes before it as held, the node itself as given), and keeps per course how many
of its path's nodes from the source were held (`Courses.held_length`, saved as
`course_held_nodes` only when a river was left in part). Planet maps draw that part,
tiles and windows walk only it and end its last stretch there, with no level to stay
above, and the report gives `held_km` for every enforced river and takes
`below_lake_from_km` from the record. The ground does not change.

**Four-shores, Eastfeed and Ironflow into Glassmere** (`w16_window.py two`, climate on,
the app's level-1 window of 400 km about the lake; before is the L6 tree above,
committed as aba44b7, after is this change):

| | 200,000 nodes, before | after | 50,000 nodes, before | after |
|---|---|---|---|---|
| Planet elevation digest | `f9ac4bc0df21064f` | the same | `a4c66185d6ba9940` | the same |
| Eastfeed's line points with a drawn-course cell within 2 cells | 14.4 % of 153 | 0 % | 3.3 % of 151 | 0 % |
| Lake core under lake water | 0.976 | 0.975 | 0.976 | 0.975 |
| Lake water heights (m) | 549.0–563.9 | 549.0–563.9 | 501.2–516.0 | 501.2–516.0 |
| Eastfeed's `deepest_cut_m` | 149.2 | 4.0 | 69.4 | 0.0 |
| Non-descending receivers (window) | 0 | 0 | 0 | 0 |

Eastfeed is left from its source (`held_km` 0, `below_lake_from_km` 0); Ironflow is held
whole. Its deepest cut is now measured with its own unheld nodes as banks. The window
(image in the session's scratchpad) shows Ironflow into the lake from the west and
nothing drawn from the east.

**A river held in part** (`test_only_the_part_of_a_river_into_a_lake_the_ground_held_is_drawn`,
a bare 20,000-node mesh): Eastling crosses a 900 m plateau, then a 300 m lowland before
Amere, read at 450 m. The record stops at the lowland's first node; the nodes before it
descend and stay above the lake, the rest lie as given; the planet map's drawn nodes, a
regional graph's course nodes and the saved and loaded record all end there, where the
course without the record walked the lowland too.

## Bit-identity

- Without drawn lakes the pinned planet (`test_the_landform_example_builds_a_pinned_planet`),
  sea floor (`test_sea_floor_of_a_small_build_is_pinned`) and tile and windows
  (`test_tiles_and_windows_without_rivers_are_unchanged`) are unchanged.
- With drawn rivers and no lakes, the river tests' planet (three courses and a
  tributary, 20,000 nodes) has the same elevation (millimetres), receivers and lakes on
  the frozen 3d02e9a and 630c85f trees and the working tree: `5ab0e34d0ceb99b0`,
  `eb71fe4be5b4ce5e`, `ef759b34053b7c20`; followed shares 0.994, 1.0, 1.0, 1.0. The
  river report entries gain `ends_in_lake` (null).
- Tiles of that build at a quarter, half and three quarters along each of its four
  courses have the same elevation and receivers with the tile rule and without it: no
  stretch there starts past a lake. The rule changes only tiles where a drawn river's
  stretch leaves a parent lake, drawn or not; A changes the planet, and so every tile, of
  builds with a drawn river through a drawn lake. Builds with lakes and no rivers change
  only in their report.

- **The regional package (W7).** Without drawn rivers the pinned tile and windows are
  unchanged (`test_tiles_and_windows_without_rivers_are_unchanged`). With drawn rivers
  and no lakes drawn (the river tests' planet, three courses and a tributary, 20,000
  nodes, 84 planet-lake nodes): the planet (`2a041c32b0119ebb`), twelve 20 km tiles at a
  quarter, half and three quarters along each course and the level-1 window are the
  same as on 53259d0; the level-2 window changes (`a179f95ccbcf4099` →
  `028d0dedc4ef0826`), through the walk's reach alone (with it at one spacing the digest
  is the old one; the lake rules and lake exits off change nothing there). Planets:
  Glassmere on Ironflow at 50,000 nodes `6afcddccef1f2940` and Ironflow ending in it at
  200,000 nodes `f19cbee29c4c977b` unchanged (elevation and path); Ironflow through it at
  200,000 nodes changes (`879e327c29c09672` → `1215f1cf3403e7e0`).

## What remains

- **A lake a river ends in** drains by a course the planet picks; where no route keeps
  clear of the lake's rivers and other lakes (no build here found none) it floods as
  before and is reported. A second river drawn into it is held only above the lake
  ([a second river into a lake](#a-second-river-into-a-lake)). Open: an honoured second
  river's water cuts the outlet faster (Northfeed leaves Glassmere 26 m lower at 200,000
  nodes); a river into a lake no course leaves is held as before; a second river into a lake a drawn river runs through was not
  built since this change.
- **A river joining another inside a lake**, or a river ending in a lake whose route
  joins a drawn river, is held as a tributary; the dead-end variant was kept for the
  former because the tributary junction dammed its trench. A route ending on a drawn
  river is checked on a bare mesh only.
- **Tiles cached** before `planet-blended-tiles-v38` are no longer used: the regional
  rules of [a river reaching its lake](#a-river-reaching-its-lake-on-a-region-map) and
  [a river ending in a small lake](#a-river-ending-in-a-small-lake-on-a-coarse-planet)
  moved the identifier.
- **The app check** (Standard, 200,000 nodes, Ironflow ending in Glassmere): the lake
  line reads *level 567 m … open, flowing out at 27,232 m³/s; the planet picked its
  outlet: a 2,153 km course to the sea near -8.5°, 1.8°*; Glassmere is full on the
  planet atlas and a level-1 region a third of the way along the outlet shows one large
  river through it. On the atlas the outlet, though it carries the lake's whole
  catchment, is drawn no wider than the many rivers of the wet belt it crosses, so it
  is hard to pick out; not investigated.
- **Refusal of crossings** measures a river ending in a lake along its whole drawn line,
  also the part inside the lake past its mouth (a river drawn to the lake's centre
  across a through river's line inside the lake is refused). Not changed.
- **The "wet" lake is closed**: no site on the synthetic world fills a 124,000 km²
  climate lake; wetter climates are untried.
- **No 3.2M or Aethelara build** with lakes; trials stop at 200,000 nodes.
- **Lake-ending rivers on coarser meshes** that do not hold the lake are not enforced
  there; no build tested a coarse mesh skipping a lake the final mesh holds.
- **No build produced a lake with no bed** (its rim at the land floor); the report's
  rule for it is pinned on a bare mesh only.
- **The level-1 region over Glassmere** now draws Ironflow's band up to the lake and
  from it ([a river reaching its lake](#a-river-reaching-its-lake-on-a-region-map)).
  Still: the river leaves the lake along the planet's path, which zigzags up to 35 km
  off the drawn line over its first nodes at 200,000 nodes, so the band turns north and
  back south within the first 100 km; a window's lake water still reaches up to 2 level
  spacings up a drawn river (17 km measured at 50,000 nodes, along the parent lake's
  refined outline), and the walls hold only lakes a drawn river leaves: planet rivers
  into planet lakes keep the 2 m shore rule, untested for the arm seen here. The
  window's walls stand on the routed relief only, so a tributary reaching such a lake
  through a low shore cell is filled up to 4 m behind the wall before it spills in. At
  50,000 nodes through the lake a small river runs along the lake's southern shore in
  the valley the lake drained by before. A tile floors the ground about a lake a drawn
  river meets at the lake's lowest node, so a lake's outlet can stand as a fall below
  the floored band (120 m at 50,000 nodes ending in Glassmere, as before); the floor
  reaches as far as the planet's lake cover, about one planet spacing past the outline.
- **The editor** has no lake tool; its river limits do not know that a river ending in
  a lake is not enforced where the lake is skipped.

## Steps to obtain the results again

From the repository root in Git Bash, one run at a time through the guard; `S` is
`artifacts/research-notes/designs-2026-11-24/structures` (the scripts are kept there,
not tracked), `B=$(cygpath -m $PWD)`, `X=$(cygpath -m $PWD/$S)` and
`W=$(cygpath -m $PWD/$S/w5b_base)`, the 630c85f tree (`git archive 630c85f src
benchmarks tests` extracted there):

```text
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w5_trials.py sites 50000
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 50000 50000
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 100000 50000
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 200000 50000
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5_trials.py river 200000
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5_trials.py river 200000 nolake
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.3
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.5
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.7
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5b_regional.py 20000 300 0.7 nofix
PYTHONPATH="$W/src;$W;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5b_regional.py 20000 300 0.5 patch
PYTHONPATH="$W/src;$W;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5b_tilediag.py 0.5 patch
PYTHONPATH="$B/src;$B;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5b_tilediag.py 0.7 nofix
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 25 -- .venv/Scripts/python.exe $S/w5b_tile_bitid.py
PYTHONPATH="$W/src;$W" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 50000 base
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 50000 nolake
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 50000 final
PYTHONPATH="$W/src;$W" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 200000 base
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 200000 final
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5b_glassmere.py 200000 feeder final
PYTHONPATH="$W/src;$W" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w5b_testsite.py 50000
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w5b_testsite.py 50000 feeder
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w5_fixture.py
```

`w5_trials.py` writes `results/w5_sites_50000.json`, `w5_lakes_N.json` and
`w5_river_200000*.json`; `w5_regional.py` prints one column of the regional table, and
`w5b_regional.py` the same with the tile rule left out (`nofix`, working tree) or added
(`patch`, a tree without it); `w5b_tilediag.py` prints where a tile's lake drains against
the outlet stretch; `w5b_glassmere.py` writes `results/w5b_glassmere_N[_nolake][_feeder]_TAG.json`
and `.npz` with Ironflow's profile and prints it (`feeder` ends Ironflow in Glassmere);
`w5b_testsite.py` prints the tests' Glassmere build; `w5_fixture.py` prints the tests'
fixture report. The planet bit-identity digests come from `$S/w5_bitid.py`, run once
with `PYTHONPATH` on `$W` (or the 3d02e9a extract `$S/w5_base`) and once on the working
tree (its docstring gives the commands). The tried and undone lake-ending variants are
described above; their code is not kept.

The outlet package (W6), with `W6=$(cygpath -m $PWD/$S/w6_base)` the 1854573 tree
(`git archive 1854573 src benchmarks tests` extracted there):

```text
PYTHONPATH="$W6/src;$W6" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_spill.py 50000
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_cases.py end 50000 [full|tests]
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w6_cases.py end 200000 [full]
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w6_cases.py twonw|two 50000|200000 [tests]
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_cases.py through|throughplus|lakeonly 50000 [tests]
PYTHONPATH="$W6/src;$W6" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_cases.py end|two|through|throughplus|lakeonly 50000 head
PYTHONPATH="$W6/src;$W6" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_fixture.py $W6
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w6_fixture.py $B
PYTHONPATH="$W6/src;$W6" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_bitid.py $W6
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_bitid.py $B
```

`w6_spill.py` prints the depression's fill level and spill along the course every 25
erosion steps and the final flow along it (results/w6_spill_N_TAG.json);
`w6_cases.py` prints the lake and river lines, the outlet, the lowest river node above
the lake against its level, whether the lake's water follows the outlet and digests
(results/w6_CASE_N[_full][_tests][_TAG].json; `profiles` prints each course's heights);
`w6_fixture.py` prints the tests' fixture report on a given tree. The app check is the
lakes package's app script on four-shores with the example geology plus Ironflow and
Glassmere (`$S/w5_app/glassmere.geology.json`), Standard detail, climate on; for the
outlet the same with Ironflow cut to end in Glassmere
(`$S/w5_app/glassmere-end.geology.json`) and a level-1 region a third of the way along
the outlet.

The regional package (W7), with `W7=$(cygpath -m $PWD/$S/w7_base/repo)` the 53259d0
tree and `I=$(cygpath -m $PWD/$S/w7_I/repo)` the changed tree, both extracted there by
`$S/w7_freeze.sh` (which archives the working tree into `$S/w7_TAG/repo`); `X` as above.
Each planet is pickled once per case, size and tree (`results/w7_planet_CASE_N_TAG.pkl`)
and reused by the tile and window scripts:

```text
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_planet.py through|end 50000|200000 base
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_tile.py through|end 50000|200000 base base
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_window.py through|end 50000|200000 base base
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w7_walk.py through 200000 base base inflow
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w7_gaps.py through 200000 base base inflow|outflow
PYTHONPATH="$I/src;$I;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_planet.py through|end 50000|200000 I
PYTHONPATH="$I/src;$I;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_tile.py through|end 50000|200000 I I
PYTHONPATH="$I/src;$I;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_window.py through|end 50000|200000 I I
PYTHONPATH="$W7/src;$W7;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w7_tile_bitid.py base
PYTHONPATH="$I/src;$I;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w7_tile_bitid.py I
PYTHONPATH="$I/src;$I;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w7_bitid_probe.py
```

`w7_planet.py` prints Ironflow's path around the lake (inside the outline, lake water,
heights, distance to the drawn line) and where the lake's water leaves; `w7_tile.py` makes
the level-1 tiles nearest Ironflow's entry and exit, prints the stretches, the river traced
from 150 km up the course, where the lake drains and the share followed below, and saves a
picture of each; `w7_window.py` makes the 400 km level-1 window about the lake, prints the
profile along the path every 10 km and the inflow and outflow measures, and saves the
window image and its routing cells (`.npz`); `w7_walk.py` prints the tile's walk of the
course near the lake; `w7_gaps.py` lists the links whose points lie farther than a spacing
from every tile node; `w7_tile_bitid.py` writes digests of the river tests' planet, twelve
tiles along its courses and two windows (`results/w7_bitid_TAG.json`), and
`w7_bitid_probe.py` the level-2 window with each rule switched off; `w7_return_probe.py`
and `w7_twopart_probe.py` run the returning-path and two-part-lake test geometries on a
tree. (Most figures were measured on intermediate trees G and H, whose planets, tiles and
windows the final tree I reproduces where rerun: Glassmere through at 50,000 and 200,000
nodes and ending in it at 200,000.) The app images
come from `$S/w7_app_shots.py through|end TAG` (PYTHONPATH on a tree, through the guard):
Standard, climate on, the build's tile stores cleared, a level-1 region of 400 km about
Glassmere, saved with zooms of 240 km about where Ironflow enters and leaves the lake.

The small-lake package (W8), with `L=$(cygpath -m $PWD/$S/w7_L/repo)` the changed tree
(`$S/w7_freeze.sh L`) and the planets pickled as in W7 (tag L in place of I; the through
planets are those of W7):

```text
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_planet.py end 50000|200000 L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w8_route.py 50000|200000 L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w8_route_cut.py 50000|200000 L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_tile.py end|through 50000|200000 L L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w8_inflow.py end|through 50000|200000 L L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w7_window.py end|through 50000|200000 L L
PYTHONPATH="$L/src;$L;$X" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w8_belts.py through|end 200000 L L
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 5 -- .venv/Scripts/python.exe $S/w8_smalllake.py
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w8_app_shots.py end TAG
```

`w8_route.py` prints the course's path around the lake and where the route leaves
(its distances are to the drawn line on to the lake's middle); `w8_route_cut.py` the
route's distance from the line the rule uses, cut at its first point in the lake, and
how much of that line lies within the separation of the outline (the figures above); `w8_inflow.py` the last nodes of the stretch into the
lake in a cached tile, where the river leaves the course and how many shore nodes lie
below the lake; `w8_belts.py` the window's belts, river ink, shown climate and land cover
and the planet's climate over the window; `w8_smalllake.py` the route from lakes of 8 to
31 nodes on a bare mesh; `w8_app_shots.py` the app images at Quick detail (50,000 nodes).
The "route only" figures are from tree J (the route rule without the floor).

The second river into a lake (W16), with `HD` the 1eea78d tree and `L` the changed tree,
both made by `$S/w16_freeze.sh TAG [FILE...]` (HEAD plus the named working-tree files,
into `artifacts/w16/TAG/repo`; the changed tree also gets `artifacts/w16/L-hold-levels.patch`
applied with `patch -p1`), `HD=$(cygpath -m $PWD/artifacts/w16/head/repo)`,
`L=$(cygpath -m $PWD/artifacts/w16/L6/repo)`:

```text
PYTHONPATH="$HD/src;$HD" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w16_trace.py two|end|twonw 200000|50000 [tests] [TAG]
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w16_trace.py two|end|twonw 200000|50000 [tests] L6
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w6_cases.py two|twonw|end|through|lakeonly 50000 w16L6
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w16_ratchet.py twonw|end
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w16_banks.py twonw|end 200000
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w16_window.py two|twonw|end 200000|50000 L6 OUT_DIR
PYTHONPATH="$HD/src;$HD" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w16_window.py two 200000|50000 head OUT_DIR
PYTHONPATH="$L/src;$L" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_bitid.py $L
bash $S/w16_run.sh L2 30 w16_window.py two 200000|50000 L2P OUT_DIR   # what a build held; L2: this change frozen in artifacts/w16/L2
```

`w16_trace.py` prints the lake's fill level, where its water leaves, the outlet's and
each river's last node every 25 erosion steps, the finished ground's six lowest rims, the
lake and river lines, each course's profile at the end of erosion and finished, and on a
build without Eastfeed or Northfeed the ground under its line
(results/w16_trace_CASE_N[_tests][_TAG].json); `w6_cases.py` as above (the cases `two`
and `twonw` are Eastfeed and Northfeed); `w16_ratchet.py` the carried course's nodes
from four above the lake to two past it before and after each erosion step and hold,
with their lowest banks and the outlet's drainage area; `w16_banks.py` those nodes'
lowest banks at the end of erosion; `w16_window.py` the planet's lake and river lines and
the app's level-1 window of 400 km about the lake (the share of the lake's core under
water, its heights, course cells along Eastfeed's line), saving the window image.
`$S/w16_batch_A.sh` … `w16_batch_I.sh` are the batches that ran them; A–G ran on
intermediate trees (L2 and L3 the first form, L4 the adopted kernel before the last
edits, L5 reading the lake at the last node before it), H and I on the final tree
(L6, L7 with the final tests) and on HEAD with the new tests (H3).
