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

## What remains

- **Regional maps** of builds with drawn rivers are refused. Without the regional
  remedy a level-1 window kept only 10 % of a course crossing a rising belt within two
  window spacings (71 % of a course head); with the rule applied to the course's node
  sequence in each tile, 100 % (design trials, 80,000-node parent). That is the next
  package.
- **The editor** cannot draw rivers yet; they are written in the recipe file.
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

The table of the synthetic courses comes from the test file's courses: a scratch
script built each size with and without them and printed each course's report entry,
and the share and drainage of the river traced from the same source on the build
without them (`planet_courses.trace` and `followed_share`). The design trials'
scripts are kept locally in `artifacts/research-notes/designs-2026-11-24/structures/`
(`river_trial.py`, `synth_fine.py`) and `authoring-review/` (`final_rule.py`,
`capture.py`), not tracked in the repository.
