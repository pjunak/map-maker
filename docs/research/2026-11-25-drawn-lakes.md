# Drawn lakes — 2026-11-25

Decision: [ADR-0184](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md).
Guide: [lakes in a geology recipe](../world-geology.md#lakes).

## Question

Geology recipe version 3 ([ADR-0181](../adr/0181-geology-recipe-version-3.md)) carries
lakes as outlines with an "always full" flag, but the planet refused them, and refused
drawn rivers ([ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md))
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

None is adopted: each changes the shared kernel and none keeps both the river and the
lake's outline. The case stays open; the report says it plainly.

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
694.8 m, none outside, Ironflow followed 100 %; ending: unchanged, not honoured.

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

## What remains

- **A river ending in a lake far inland floods** the river's lower reach when the lake
  has no outlet below the river's valley (Ironflow ended in Glassmere, above). It is
  reported not honoured, with the water outside; not solved.
- **The "wet" lake is closed**: no site on the synthetic world fills a 124,000 km²
  climate lake; wetter climates are untried.
- **No 3.2M or Aethelara build** with lakes; trials stop at 200,000 nodes.
- **Lake-ending rivers on coarser meshes** that do not hold the lake are not enforced
  there; no build tested a coarse mesh skipping a lake the final mesh holds.
- **No build produced a lake with no bed** (its rim at the land floor); the report's
  rule for it is pinned on a bare mesh only.
- **The level-1 region over Glassmere** (the app check, 200,000 nodes) shows Ironflow's
  river ending about 100 km before the lake's western shore, its water spreading in thin
  streams over the last reach; the outlet river runs about 150 km along the lake's
  south-eastern shore before it turns east. Not investigated.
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
described above; their code is not kept. The app check is the lakes package's app
script on four-shores with the example geology plus Ironflow and Glassmere
(`$S/w5_app/glassmere.geology.json`), Standard detail, climate on.
