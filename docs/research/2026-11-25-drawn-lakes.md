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
- A course through a lake is cut into a stretch draining into the lake and one from its
  outlet; the lake's nodes are neither lowered nor used as neighbours. On the final
  ground the outlet stretch starts below the lake read at its lowest rim.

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
376.0 m, its rim 377.0 m, 284,080 km² of water over 100 % of its outline, outflow 0 m³/s
in this climate; the water leaves onto the course below the lake (two nodes past the
outlet, which lies along the shore), no course node is held on the lake, no
non-descending receiver. The routing follows 94 % of the line (lake part left out) and
reaches the sea 163 km from the drawn mouth, so the river is not honoured; without the
lake the same river follows 95 % and reaches the sea 163 km from its mouth too, so the
miss is the river's, at its mouth, not the lake's.

**The tests' fixture** (20,000 nodes, 6 Myr, no climate): course 1 through Fullmere
(300 km, always full, 13 nodes): level 769 m, 100 % covered, open; a feeder 900 km into
Rainmere (300 km, climate, 10 nodes): followed 100 %, the lake closed at 65 m over 70 %
of its outline; Tinymere (60 km, 0 nodes) skipped, needs 370,000 nodes. 40,000 nodes:
Fullmere 100 % covered.

## Rivers on lowland: the lake floods up the river

On four-shores with the example geology, Ironflow (the river report's 13,193 km river
across the belt) through Glassmere, a 114,233 km² ellipse on its middle bend
(source-map centre 200, 90.5; half-axes 2° and 1.5°):

| | 50,000 nodes | 200,000 nodes (the app check) |
|---|---|---|
| Lowest rim / level (m) | 42.4 / 31.3, closed | – / 18, open, 19,644 m³/s |
| Water over the lake (km²) | 899,823 | 630,371 |
| of which outside the outline | 805,050 | – |

A drawn river descends at least 0.5 m from one node to the next. Ironflow comes down
from 271 m to the lake over about 100 nodes of lowland and reaches the 1 m land floor
some 20 nodes before the lake. The lake stands at its rim, so it fills the river's valley
back for 1,000–3,000 km. Tried and undone: reading the lake below the river entering it
(level = min(rim, entering node − 0.5 m), the bed cut below that) put Glassmere's level
at the floor and it held no water at all. A per-stretch floor at the lake's level for
the river into it would stop the valley below the lake, but would change the shared
kernel and make long flat reaches; the remedy is the next package.

## Regional maps

The river tests' 20,000-node fixture with course 1 through a 300 km always-full lake,
three lake positions along the first leg; a tile of 20 km nodes on an 800 km patch
centred on the lake (`enrich`, 600 km² process area, 3 iterations), and windows of
levels 1 (30 km, 150 km radius) and 2 (10 km, 60 km) at its centre.

| Lake centre along the first leg | 0.3 | 0.5 | 0.7 |
|---|---|---|---|
| Planet lake level / rim (m) | 769.2 / 769.7 | 501.1 / 502.6 | 336.2 / 337.2 |
| Water leaves at the outlet / onto the course below | yes / yes | no / yes, 2 nodes on | no / yes, 1 node on |
| Tile: water heights (m) | 768.4–769.2 | 500.3–501.1 | 335.2–336.2 |
| Tile: course kept above / below the lake | 1.00 / 1.00 | 1.00 / 0.53 | 1.00 / 1.00 |
| Tile: stretches into / out of the lake | 1 / 1 | 1 / 1 | 1 / 1 |
| Tile: outlet against the lake node it starts below (m) | 545.9 / 769.2 | 500.6 / 501.1 | 291.1 / 336.2 |
| Window 1: lake pixels' heights (m) | 769.2–769.4 | 501.0–501.1 | 327.2–338.1 |
| Window 2 | 769.2 | 501.1 | 336.2 |
| Non-descending receivers (planet, tile, windows) | 0 | 0 | 0 |

"Kept" is the share of the course's planet links, 1 km apart and more than two tile
spacings from the tile's lake water, within two tile spacings of the river traced from
the course's first tile node. Window 1 at 0.7 counts other lakes and ponds of the window
among its lake pixels.

- Planet maps and windows show the drawn lake as water at its level: it is a planet
  lake, and the existing machinery carries it.
- A tile holds the lake at its level less the young landforms sampled there, so its
  water stands 0.8 m uneven. At 0.5 the outlet stretch started 0.5 m below the highest
  lake node, above the lowest, and the tile's lake drained by another outlet: the river
  below the lake kept 53 % of the course. Starting a stretch below the lowest node of the
  lake it leaves would fix it, but changes tiles of builds with rivers through planet
  lakes; it is fixed with the backwater, in the next package.
- At 0.5 and 0.7 on the planet the lake drains onto the course one or two nodes past
  the outlet, where the course runs along the shore.

## Bit-identity

- Without drawn lakes the pinned planet (`test_the_landform_example_builds_a_pinned_planet`),
  sea floor (`test_sea_floor_of_a_small_build_is_pinned`) and tile and windows
  (`test_tiles_and_windows_without_rivers_are_unchanged`) are unchanged.
- With drawn rivers and no lakes, the river tests' planet (three courses and a
  tributary, 20,000 nodes) has the same elevation (millimetres), receivers and lakes on
  the frozen 3d02e9a tree and the working tree: `5ab0e34d0ceb99b0`, `eb71fe4be5b4ce5e`,
  `ef759b34053b7c20`; followed shares 0.994, 1.0, 1.0, 1.0. The river report entries gain
  `ends_in_lake` (null).

## What remains

- **Lowland rivers flood back from their lake** (above). Not solved.
- **A tile's lake drains by another outlet** when young landforms make its water
  uneven (above).
- **The "wet" lake is closed**: no site on the synthetic world fills a 124,000 km²
  climate lake; wetter climates are untried.
- **No 3.2M or Aethelara build** with lakes; trials stop at 200,000 nodes.
- **Lake-ending rivers on coarser meshes** that do not hold the lake are not enforced
  there; no build tested a coarse mesh skipping a lake the final mesh holds.
- **The editor** has no lake tool; its river limits do not know that a river ending in
  a lake is not enforced where the lake is skipped.

## Steps to obtain the results again

From the repository root in Git Bash, one run at a time through the guard; `S` is
`artifacts/research-notes/designs-2026-11-24/structures` (the scripts are kept there,
not tracked) and `B=$(cygpath -m $PWD)`:

```text
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 20 -- .venv/Scripts/python.exe $S/w5_trials.py sites 50000
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 50000 50000
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 100000 50000
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 40 -- .venv/Scripts/python.exe $S/w5_trials.py lakes 200000 50000
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5_trials.py river 200000
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 30 -- .venv/Scripts/python.exe $S/w5_trials.py river 200000 nolake
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.3
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.5
PYTHONPATH="$B/src;$B;$(cygpath -m $PWD/$S)" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_regional.py 20000 300 0.7
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 15 -- .venv/Scripts/python.exe $S/w5_glassmere.py 50000 1
PYTHONPATH="$B/src;$B" .venv/Scripts/python.exe tools/heavy.py --timeout 10 -- .venv/Scripts/python.exe $S/w5_fixture.py
```

`w5_trials.py` writes `results/w5_sites_50000.json`, `w5_lakes_N.json` and
`w5_river_200000*.json`; `w5_regional.py` prints one column of the regional table;
`w5_fixture.py` prints the tests'
fixture report. The bit-identity digests come from `$S/w5_bitid.py`, run once with
`PYTHONPATH` on `git archive 3d02e9a` extracted to `$S/w5_base` and once on the working
tree (its docstring gives both commands). The 200,000-node Glassmere figures come from
the app run on four-shores with the example geology plus Ironflow and Glassmere
(written to `$S/w5_app/glassmere.geology.json` by the session's app script), Standard
detail, climate on.
