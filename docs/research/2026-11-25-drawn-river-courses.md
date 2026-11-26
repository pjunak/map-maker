# Drawn river courses — 2026-11-25

Decision: [ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md).
Guide: [rivers in a geology recipe](../world-geology.md#rivers).

## Question

The retired local editor let the owner draw valley lines; geology recipe version 3
([ADR-0181](../adr/0181-geology-recipe-version-3.md)) carries rivers as lines from a
source to a mouth, but the planet refused them. The planet's rivers come from
steepest descent over relief that uplift and implicit stream-power erosion shape on a
sphere mesh, routed again after wonders, young depressions and lakes. How can a drawn
course become a river of that routing, on every mesh a build erodes, without forcing
the water and without changing a planet that has no drawn rivers?

## Mechanisms tried

The design trials (2026-11-24, relief v55, synthetic world `WorldSpec(seed=7,
columns=512)`, 30 Myr in 100 kyr steps, no climate) drew three courses against the
natural drainage: from the three land nodes farthest from the coast to a coast
1,000–2,600 km away in the direction opposite to the natural river from that source,
bent through a waypoint. Course 2 crosses a 2,580 m belt. "Followed" is the share of
the drawn line within one mesh spacing of the river traced from the source node.

| Mechanism | 40,000 nodes, courses 1 / 2 / 3 | 80,000 nodes |
|---|---|---|
| None | 0.05 / 0.05 / 0.05 | 0.04 / 0.02 / – |
| Groove in the starting surface | 0.53 / 0.05 / 0.05 | 0.65 / 0.02 / – |
| Weak-rock corridor (erodibility ×3) | 0.71 / 0.05 / 0.18 | 0.68 / 0.17 / – |
| Forced flow directions | 0.05 / 0.05 / 0.05 | not run |
| Forced, kept descending | 0.58 / 0.05 / 0.05 | 0.67 / 0.02 / – |
| Forced, descending, corridor | 0.95 / 0.05 / 0.05 | 1.00 / 0.02 / – |
| **Lowest descending line of its valley** | **1.00 / 1.00 / 1.00** | **1.00 / 1.00 / 1.00** |

- **A groove** is outlived by uplift and erosion; **a weak-rock corridor** grows a
  valley that water still leaves where the slope says.
- **Forced flow directions** turn the course into a causeway: the implicit solver
  raises a node towards a higher receiver, and sources stood 1,000–3,000 m up; without
  deposition, 2,500 m barriers stayed behind; kept descending, neighbours still lay
  lower and water left.
- **A pass on the finished planet**, as wonders are made, grows no valley around the
  course, and regional tiles start from the planet without wonders.
- **The first valley-rule table measured its own surface.** Its 1.00 routed the
  eroded relief right after the rule had set it. On the final routing, after basin
  filling, cones and young depressions, the same run followed 0.87 / 0.05 / 0.05 at
  40,000 nodes. The review applied the rule once more on the final ground and kept
  young depressions off courses: the planet's final routing then followed all three
  courses at 1.00, with no non-descending receiver, mouths 107–183 km from the drawn
  mouth (1.0–1.6 spacings).
- **Courses that meet.** With "lowest neighbour off this course" a tributary's end
  and the trunk node beside it lowered each other every step (end node 210 m against
  120 m with "off every course").
- **Courses close together** (800,000 nodes, 25 km spacing): at 50 km (two spacings)
  the snapped courses touched and the final routing followed only 0.79 and 0.26; at
  75 km (three spacings) 1.00 and 0.99, the second skipped on the 100,000-node mesh.

## What the adopted rule does

After every erosion step and slope limit, on every mesh, each course's nodes are
walked from the source and set to at most 0.5 m below their lowest neighbour off every
course and below the course node above, never below the 1 m land floor; a course's
last node stays 0.5 m above the node it drains into. Trunks are held before their
tributaries. The rule runs once more on the final ground, after cones and wonders,
and young depressions are zero on and beside courses. Steepest descent then follows
the course; nothing is forced.

- **Capture.** A course drawn across the natural drainage is lower than all the land
  beside it all along, so every river it crosses drains into it. In the review's
  40,000-node run the three courses drained 4.11, 7.39 and 1.77 million km² where the
  natural rivers at the same mouths drained 0.18, 3.69 and 0.018 million km², on a
  world whose two largest natural rivers drain 7.45 and 4.19 million km².
- **Gorges.** Where a course crosses a rising belt, it holds its line while the belt
  rises round it and cuts an antecedent gorge: up to 1,347 m below its lowest bank at
  40,000 nodes and 986 m at 80,000 in the trials. Banks elsewhere stood a median
  14–36 m above the course.
- **Coarse meshes.** A mesh holds a course whose drawn line is at least three of its
  spacings long and from every earlier course (closer within six spacings of a
  confluence or the coast, so tributaries joining at 30° or more are held) and whose trunk it holds; otherwise the course drains as
  the land does there. The final mesh decides what the build reports.

## This package's builds

Tests in `tests/test_planet_rivers.py` draw the trial's three courses on the same
synthetic world, each with its last leg run on into the sea, and a tributary from
640 km aside to the middle of course 1's first leg. Builds of 6 Myr in 250 kyr
steps, no climate, seed 20261006, measured on each build's final routing
(`PlanetResult.flow`). "Natural" is the river traced from the same source on the
build without rivers.

| | 20,000 nodes (160 km) | 40,000 nodes (113 km) |
|---|---|---|
| Followed, courses 1 / 2 / 3 / tributary | 0.99 / 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 / 1.00 |
| Natural river followed | 0.06 / 0.07 / 0.03 / 1.00 | 0.04 / 0.04 / 0.04 / 0.49 |
| Drainage at the mouth (million km²) | 2.60 / 2.64 / 1.66 / 0.25 | 2.52 / 3.27 / 1.11 / 0.24 |
| Discharge at the mouth (m³/s, no climate: 250 mm/yr) | 20,591 / 20,935 / 13,162 / 1,973 | 19,936 / 25,923 / 8,755 / 1,864 |
| Mouth from the drawn mouth (km) | 176 / 83 / 214 / 100 | 113 / 66 / 101 / 101 |
| Deepest cut below the banks (m) | 230 / 1,310 / 295 / 113 | 263 / 1,075 / 289 / 53 |
| Highest ground on course 2 without / with the rivers (m) | 2,552 / 659 | 2,757 / 744 |
| Mean height change of the land | 8.2 m | 5.6 m |
| Non-descending receivers | 0 | 0 |
| Build time without / with rivers | 6.3 s / 1.7 s (the first build compiled the kernels) | 1.5 s / 2.0 s |

- Every course is followed over its whole length, and its mouth lies within two mesh
  spacings of where the drawn line reaches the sea (at most 1.3 spacings at 20,000
  nodes, 1.0 at 40,000). The tributary ends on its trunk.
- Course 2 crosses a belt that stands 2,552–2,757 m without it and cuts it to
  659–744 m, 1,075–1,310 m below its lowest bank.
- The coast and land mask are unchanged and every land node stays at least 1 m high.
- Two courses 400 km apart: a 20,000-node mesh (three spacings 479 km) does not hold
  the second (it comes within 390 km) and reports that it needs 31,000 nodes; a 40,000-node mesh holds both.
  With a 20,000-node coupling mesh before a 40,000-node final one, the coupling mesh
  skips the second, the final mesh holds it and its river follows it.
- Province calibration measures provinces without held course nodes; with them its
  measures differ in every province a course crosses.

**The four-shores example at 200,000 nodes** (51.5 km spacing, the example's geology
and one climate pass, 2,048 px maps; 1.5 minutes per build). One copy of the recipe
draws three rivers (see the steps below): **Ironflow**, 13,193 km from the west of
Westreach east across the cross-border active belt to the sea south of Eastreach,
against the drainage of everything it crosses; **Greenwater**, 6,312 km to the west
coast of Westreach; and **Brook**, 4,520 km, a tributary from the north of Eastreach
ending on Ironflow. The build's report:

```text
Greenwater: enforced at this size; the planet's rivers follow 100% of it; where it reaches the sea it drains 6,372,448 km² (34,221 m³/s), 8 km from the drawn mouth; it lies up to 306 m below its banks.
Ironflow: enforced at this size; the planet's rivers follow 100% of it; where it reaches the sea it drains 19,343,812 km² (65,856 m³/s), 29 km from the drawn mouth; it lies up to 1,223 m below its banks.
Brook: enforced at this size; the planet's rivers follow 100% of it; where it reaches Ironflow it drains 5,518,498 km² (10,864 m³/s), 60 km from the drawn mouth; it lies up to 216 m below its banks.
```

- **Capture.** Without the rivers the nodes where Ironflow, Greenwater and Brook end
  drain 6,489, 2,837 and 8,375 km²; with them 19.3, 6.4 and 5.5 million km². The
  largest natural rivers of the build without them drain 5.4–6.7 million km², so
  Ironflow becomes by far the largest river of the planet. The mean height of the land
  changes by 115 m, as the captured basins settle to their new base levels.
- **Gorge.** The highest ground on Ironflow's path is 5,593 m without it and 805 m with
  it; on Greenwater 743 and 494 m, on Brook 957 and 605 m.
- The 100,000-node calibration mesh (the example's province has a target) held every
  course too; the coast and land mask are unchanged; no non-descending receiver.
- **A tributary that falls below its confluence.** A first draft of Brook ran from the
  north of Eastreach down past its low north coast and back up into the belt, where
  Ironflow stands at 459 m. The rule held Brook descending all the way, so it reached
  the 1 m land floor near the coast and cut a trench at the floor up to the confluence,
  whose last node then stood 0.5 m above Ironflow, 458 m above the node before it.
  The water there ran back up Brook into a closed lake at 1 m: the report gave 77 %
  followed, its end 1,069 km from the drawn mouth. A tributary must run downhill to its
  trunk; where its own valley falls lower than the confluence, it cannot join there.
  The build now marks such a course as not honoured and warns (rebuilt as
  `rivers-draft`):

  ```text
  WARNING: drawn river Brook is not honoured: its water does not reach Ironflow: it ends inland near 18.1°, 15.0°, because its valley falls lower than Ironflow where it joins; redraw it to fall towards the confluence.
  ```

**Honoured.** Each report entry says whether the build honoured the course: enforced
at this size, at least 95 % followed (the share the tests assert; every trial gave
1.00), and its water reaching its outlet (the sea, or the river it ends on) within two
mesh spacings of the drawn mouth. Otherwise it gives the reason in plain words: not
enforced and the size that would enforce it; where the planet's rivers leave the
course; or that its water does not reach its outlet, naming a tributary whose valley
falls below its confluence. The command line prints a warning for each course not
honoured; nothing is refused. The remedy is to redraw such a tributary so its land
falls towards the confluence (or join it farther downstream), or, for a course not
enforced, to build at the size the reason names. The synthetic courses above and the
three rivers of `rivers-2` are all honoured; a test draws a tributary across low
ground up into course 2's belt crossing on the synthetic world and asserts the flag,
the reason and the warning.

## Regional maps

Regional tiles, levels and windows hold the courses since the revision of ADR-0183
(2026-11-25). Each enforced course is walked over a tile's nodes and cut into stretches
from where it enters (or its source) to where it leaves, reaches the sea or a lake, or
joins its trunk; the planet's own hook holds them after every step and once more after
the tile's closing steps. Windows carve the same stretches 0.1 m per cell into their
routed relief.

**Trial at 80,000 nodes** (79.8 km spacing; synthetic world `WorldSpec(seed=7,
columns=512)`, default settings without climate, the test file's three courses and
tributary). The planet's final routing followed Course-2 and Course-3 at 1.00 and
Course-1 at 0.96 (reported not honoured at this size: with that share, by where its
water reaches the sea). Tiles:
`enrich` on a `world_patch` of 250 km radius at 5 km, 600 km² process area, 3
calibration iterations. Windows: level-1 tiles of 5 km (600 km tiles) and the window's
routing cells at 1.67 km (`window_hydrology`, routed over 312 km). Measured as in the
design (§4.4): the share of the parent's own course links (1 km apart, inside 85 % of
the radius) within 10 km (two spacings) of the river traced from the course node
nearest the first link point; for windows the river's cells are carried to where the
window's relief shows them.

| Place | Course km inside | Tile without / with | Window without / with |
|---|---|---|---|
| Course-2 crossing its belt (parent 244 m on the course) | 540 | 0.04 / **1.00** | 0.75 / **1.00** |
| Course-1 head (730 m) | 306 | 0.71 / **1.00** | 0.66 / **1.00** |
| Course-1 low inland reach (234 m) | 623 | 0.74 / **1.00** | 0.76 / **1.00** |

- Within one spacing (5 km) the windows with the courses keep 1.00, 1.00 and 0.995.
- **Non-descending receivers** away from fixed nodes (sea, rim, lakes), on the filled
  surface that routing returns: 0 in every tile and window, with and without the
  courses. On a window's routed relief before filling there are 700–1,100 pits in
  every window, with or without the courses; routing fills them as it always has.
- The course head and the belt crossing match the design trial without the courses
  (0.71 there too at the head; 0.10 there, 0.04 here, at the belt crossing).
- Tiles took 2 s each; a window with its 5 km tiles about 1–2 minutes in one process.

**Check at 3.2 million nodes** (2026-11-26, code of `0bd6816`). The owner's Aethelara
world at 3,200,000 nodes (11.9 km spacing), seed 20261006, 30 Myr in 100 kyr steps, one
climate pass, volcanic islands, 2,048 px maps, with the scratch recipe's three straight
rivers Alder, Birch and Cedar (2,149, 2,456 and 2,145 km, each from an inland source to
the sea). The build took 7.3 minutes with 17.7 GiB available; the 800,000-node coupling
mesh enforced all three. Report (planet digest `5a9ae6b5052de184`):

| River | Followed | Mouth from the drawn mouth | Deepest cut | Drains at the mouth |
|---|---|---|---|---|
| Alder | 1.00 | 4 km | 214 m | 1.12 million km² (469 m³/s) |
| Birch | 1.00 (0.998) | 22 km | 1,271 m | 0.50 million km² (2,491 m³/s) |
| Cedar | 1.00 | 19 km | 3,263 m | 0.51 million km² (53 m³/s) |

All three are honoured, with no non-descending receiver. Tiles: the 25 default level-1
tiles (5 km, 600 km tiles, 600 km² process area, 5 calibration iterations; 53,000–66,000
nodes) whose blend support reaches a course, measured as in the 80,000-node trial inside
each tile's support. Windows: level 1 over 250 km, routed over 312 km on 1.67 km cells,
at the middle of Birch and where Cedar passes between two large volcanoes, 3,263 m below
their flanks (0.87 of its line).

| Place | 3.2M parent | 80,000-node parent |
|---|---|---|
| Tiles within two spacings, Alder (7 tiles) / Birch (11) | 0.993–1.00 / 1.00 | 1.00 at the three sites |
| Tiles within two spacings, Cedar (7) | 1.00 in the upper four; 0.86, 0.61 and 0.05 in the lowest three | – |
| Non-descending receivers, tiles and windows | 0 | 0 |
| Window at the middle of Birch: without / with the rule | 0.965 / **1.00** | 0.66–0.76 / **1.00** |
| Window on Cedar's pass between volcanoes: without / with | 0.009 / **1.00** | 0.75 / **1.00** (belt crossing) |
| Window's river from the course, Birch / Cedar (median, p90, max) | 0.75, 1.29, 2.48 / 0.79, 1.27, 2.94 km | – |
| Time | 5–20 s per tile (mean 12.5); a window 5 s from cached tiles | 2 s per tile |

- **Windows** draw the river on the whole course within one spacing (1.00 both), from
  where the course enters the routing reach to an outlet beyond it; the drawn river
  lies a median 0.6 km from the course. On the relief before filling they have 596 and
  870 pits (733 and 874 without the rule); filled, none drains uphill.
- **Across tile rims** neighbouring tiles share their world-fixed nodes, and their rivers
  coincide where both supports cover a course (median 0 km, at most 8.9 km), except
  Cedar's last pair (below).
- **A finer parent.** On a 12 km parent a 5 km tile is only 2.4 times finer, and the
  planet's own valley already carries the window along Birch without the rule (0.965).
  Between Cedar's volcanoes the tiles without the rule lose it (0.009).
- **Lower reaches at the land floor.** Tiles hold Alder at the 1 m land floor over
  157 km (5.6 % of its line, at 0.78–0.95 of it, where the planet stands 86–106 m) and
  Cedar over 185 km (6.5 %, from its pass at 0.85 to the coast, planet 37–177 m); Birch
  nowhere. The rule sets each node no higher than the one before and never below 1 m,
  so once a node reaches the floor the rest of the stretch lies level at 1 m and routing
  chooses among level nodes. Tiles cut the courses below the planet before that (Alder
  at 0.6 of its line 61 m against 126 m, its course at 1 m between banks of 57–111 m),
  and bare tiles below Cedar's pass keep 144 m where the tile with the course has
  1 m, so the drop comes from the course in the tile; why the tiles erode a held course
  deeper than the planet does was not found. On Cedar the level reach turns 17.6 km off
  the course into a closed parent lake (3 nodes, 25 km off the course on the planet),
  which the tile holds at its level less a young depression, −269 m: the tiles' river
  leaves Cedar there, and the windows, which carve the course, still draw it. **The
  80,000-node parent does the same:** rebuilt and tiled along its whole courses, its
  tiles hold Course-1, -2 and -3 at the floor over 378, 275 and 57 km (11, 8.4 and
  1.5 %) where the planet stands 24–117 m; the trial's three sites (234 m and up) did
  not sample those reaches. Three of its 35 tile crossings keep less of Course-3
  (0.36; 0.88 and, over its last 16 km, 0.5, ending in a lake), not examined further.

**Tests** (`tests/test_planet_rivers.py`, 20,000-node parent, 20 km tiles on 400 km
patches, windows of 30, 10 and 3 km levels): tiles keep 0.95 or more of the course at a
belt crossing, a course head and a mid reach with no non-descending receiver (a tile
without the courses keeps less than half across the belt); a tributary's stretch ends
0.5 m above its trunk's and its water reaches the trunk; a parent lake put on the trunk
stops a stretch at the lake and starts the next below its level; windows at levels 1,
2 and 3 follow the course within two of their spacings with no non-descending
receiver; a saved build traces the same stretches as the planet in memory and makes
regional maps. A tile and level-1 and level-2 windows of the planet without rivers keep
the digests they had before this change (`5881edf`).

**Departures from the design.**
- Levels trace the planet's own course lines at their nodes carried into the planet's
  relief (as channels are traced), instead of carrying the level above's region-node
  sequences down as points. Both put a finer level's course in the coarser level's
  valley; the planet's lines need no new field on the level parent.
- Windows hold only the last cell before the sea or a lake above it, as tiles do
  (§3.0's adopted setting), not 0.1 m per remaining cell: that floor held a tile's
  course above a gorge the tile cut below its exit and lost it (0.13 kept). A course
  leaving across the window's routing reach is held above nothing there.

## What remains

- **Tiles put low lower reaches at the land floor.** On the 3.2M Aethelara check and the
  80,000-node synthetic parent, level-1 tiles cut held courses below the planet and lay
  1.5–11 % of a course level at 1 m where the planet stands 24–177 m; on Cedar the level
  reach drains into a closed lake beside it. Windows still draw the course; the tiles'
  relief and routing there do not follow the planet. Why tile erosion cuts a held
  course deeper than the planet's is open.
- **The fill along a course in a window**: a window's carve can leave cells cut below
  the cell where the course leaves; routing fills them into a level reach. How high
  that fill stands was not measured.
- **Rivers and drawn lakes** wait for the lakes package; a river ending in or crossing
  a drawn lake is refused.
- **The natural catchment for comparison.** The report gives each course's drainage
  at its mouth but not what the natural river there would drain, which would need a
  second build without the river.
- **Courses under ice sheets** are not drawn there, as no river is.
- **A tributary whose valley falls below its confluence** is held descending and its
  water runs back from the confluence into a lake; the build marks it not honoured and
  warns, but cannot honour it. The editor's warning should catch it while drawing.
- **Courses on land at the 1 m floor** (wide plains at sea level) cannot descend below
  their neighbours there, so routing chooses among level nodes.

## Steps to obtain the results again

From the repository root in Git Bash, one run at a time through the guard:

```text
.venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe -m pytest -q -p no:cacheprovider tests/test_planet_rivers.py
.venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe -m map_maker world planet examples/world/four-shores.world.json --output artifacts/drawn-rivers/example --geology examples/world/four-shores.geology.json --width 2048
.venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe -m map_maker world planet examples/world/four-shores.world.json --output artifacts/drawn-rivers/rivers --geology four-shores-rivers.geology.json --width 2048
```

`four-shores-rivers.geology.json` is `examples/world/four-shores.geology.json` with
this `rivers` list:

```json
[
  {"id": "river-brook", "name": "Brook",
   "vertices": [[245.0, 62.0], [238.0, 80.0], [232.0, 100.0]]},
  {"id": "river-greenwater", "name": "Greenwater",
   "vertices": [[95.0, 55.0], [75.0, 70.0], [55.0, 80.0], [38.0, 84.0]]},
  {"id": "river-ironflow", "name": "Ironflow",
   "vertices": [[125.0, 100.0], [165.0, 88.0], [200.0, 90.0], [232.0, 100.0], [246.0, 112.0]]}
]
```

The first draft of Brook was `[[225.0, 58.0], [200.0, 90.0]]`.

The regional trial (from the repository root in Git Bash; `S` is
`artifacts/research-notes/designs-2026-11-24/structures`, which keeps the scripts):

```text
PYTHONPATH="$(cygpath -m "$PWD")" .venv/Scripts/python.exe tools/heavy.py --timeout 120 -- .venv/Scripts/python.exe $S/w4_regional.py 80000 5 250 --window
```

It prints one line per tile and window and writes `$S/results/w4_regional_80000_5_250.json`;
without `--window` it measures the tiles alone (a few seconds each). The digests the
tests pin come from `$S/w4_pin_hashes.py`, run once with `PYTHONPATH` on an extract of
the tree before the change (`git archive 5881edf src benchmarks`) and once on the
working tree; both printed tile `f34c9f1a9b1d10d7`, level-1 window `c87bcd4da50c785f`
and level-2 window `5ed9378ff38e9757`.

The scratch recipe for the 3.2M check is written by `$S/w4_aethelara_recipe.py` to
`artifacts/drawn-rivers/aethelara/rivers.geology.json`; it needs the owner's world
file, which is not in the repository. The check ran from a frozen copy of the committed
tree, so that edits elsewhere could not change the sources a build fingerprints
(`C` is that copy as a `C:/` path, made with `git archive 0bd6816 | tar -x -C
artifacts/w12/repo`); each script checks that `map_maker` loads from it:

```text
export PYTHONPATH="$C/src;$C"
.venv/Scripts/python.exe tools/heavy.py --timeout 120 -- .venv/Scripts/python.exe $S/w12_build.py "$C" artifacts/w12/planet
.venv/Scripts/python.exe tools/heavy.py --timeout 120 -- .venv/Scripts/python.exe $S/w12_regional.py "$C" artifacts/w12/planet --tiles --window Birch
.venv/Scripts/python.exe tools/heavy.py --timeout 60 -- .venv/Scripts/python.exe $S/w12_regional.py "$C" artifacts/w12/planet --window Cedar --at 0.87
.venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w12_floor.py saved "$C" artifacts/w12/planet
.venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w12_floor.py synthetic "$C" 80000
```

The planet build needs about 10.6 GiB available with 2,048 px maps (15.1 GiB with
4,096 px) and refuses below that; the regional runs peaked at 5.5 GiB. `w12_build.py`
runs `map-maker world planet` in-process; `w12_regional.py` writes the tiles to the
build's tile cache and the bare tiles of each window under a separate key;
`w12_floor.py` measures the floor reaches from those cached tiles, or rebuilds the
synthetic parent and its tiles along every course. `w12_inspect.py`,
`w12_lake_tile.py` and `w12_trace_tile.py` print the planet's lakes near a course and
follow a course node by node through one tile. Results are written to `$S/results/`.

The table of the synthetic courses comes from the test file's courses: a scratch
script built each size with and without them and printed each course's report entry,
and the share and drainage of the river traced from the same source on the build
without them (`planet_courses.trace` and `followed_share`). The design trials'
scripts are kept locally in `artifacts/research-notes/designs-2026-11-24/structures/`
(`river_trial.py`, `synth_fine.py`) and `authoring-review/` (`final_rule.py`,
`capture.py`), not tracked in the repository.
