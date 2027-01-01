# Regional calibration in threshold terrain — 2026-11-08

Decision: [ADR-0115](../../adr/0115-resume-regional-calibration-on-the-last-drainage.md).
Catalog entry: D25 in the [decision catalog](../../decisions/regional-maps.md). Rejected
variants: T26 in the [method register](../../decisions/regional-maps.md).

## Question

Since hillslopes stand at a threshold slope (ADR-0114), the level-3 tiles of
Aethelara's steepest range did not settle on their parent: within 5 km of the
summit a tile's error changed sign by hundreds of metres from run to run, and the
local map stood 225 m above its province in 5 km means
([reference terrain](2026-10-29-fine-level-drainage-against-reference-terrain.md#what-remains)).
Why, and what makes tiles there keep their parent's height?

## Sites and method

Aethelara `planet-3200k-v31`; HEAD `a6259a4` (`planet-blended-tiles-v22`) against
the change (`v23`). Three sites of the previous report:

- **range A** at 129.966° W 1.862° S, the planet's steepest ground;
- **range C** at 132.564° W 4.253° S, the same belt on other tiles;
- **a volcano** at 117.091° W 22.238° N, whose edifice is drawn on the tiles.

Each version generated its own tiles for the 20 km province and local windows at
each site, with every tile's calibration history. Local minus province is
measured in 5 km Gaussian means over shared land, and on the province's highest
1 % in 1 km means. The level-3 tiles nearest ranges A and C were also rebuilt alone and
traced through five updates. The basin front of
[ADR-0113](../../adr/0113-regional-tiles-on-world-fixed-nodes.md) (56.869° E
30.703° N: region, province and local windows) checks overlapping-tile spread,
plains, channels and the big river's course.

## Diagnosis

On the summit tile of range A (405399, 64,000 nodes):

- **Not divide noise.** Raising the first correction uniformly by 0.1 % and 1 %
  moved the tile's smoothed relief by 18 and 42 m RMS.
- **Rebuilt networks.** The calibration's updates vary by ±20 % within a few
  kilometres. After each, the whole history was eroded again from the starting
  surface, and each run drew a different drainage network: trunk valleys moved by
  kilometres. Ridges stand at the threshold slope above their valleys, so the
  smoothed relief moved 1.5–2.3 times as far as the drainage model predicted, and
  each update overshot.
- **Not the model.** Lowering the model's steady state to the threshold slope made
  it unbiased (the run's mean height within 10 m, where the uncapped model stands
  250–380 m above), but it predicted changes no better.

Resuming later runs from an earlier run's surface keeps its network. On the
summit tile, runs resumed from the first run where its plateau pulse begins
(the last 6 Myr) converged steadily. On the tile nearest range C (422445), the
first run stood 1.7 km too high, more than 6 Myr of erosion removes, and the tile
stalled 419 m too high with its correction at the floor. Resumed from the run
before, later runs carried the old correction wherever the drainage takes longer
than the resumed span to settle: the synthetic test region (20 km mesh, a 6 Myr
history) ended 15.3 m off its parent against 7.4 m with whole runs.

## Change

- The first three calibration runs erode the whole history.
- Each later run reruns the last third of it (10 of 30 Myr). It starts from the
  surface the run before had where its plateau pulse began, moved by the height
  the new correction builds along that run's drainage, so it keeps the network and
  settles only what the model missed.
- Tiles take five updates instead of three, for the same four whole runs' cost.

| Summit tile 405399, RMS (bias) per run | Whole runs (HEAD) | Change |
|---|---|---|
| Runs 0-2 | 730 (+401), 518 (+45), 343 m (+47) | the same |
| Run 3 (HEAD's last) | 420 m (+124) | 348 m (+123) |
| Run 5 (the change's last) | 394 m (+53) | 208 m (+68) |

On tile 422445 the change ends at 93 m RMS (HEAD 356 m), on the synthetic test
region at 8.7 m after four updates (whole runs: 7.4 m). Alone on the machine, the
summit tile took 36 s (HEAD 35 s) and tile 422445 18 s (17 s).

Keeping the network after only two whole runs was as good on single tiles and a
little faster, but it kept what overlapping tiles' first corrections disagreed
on: two level-1 tiles at the basin front (291 and 325) differed by more than 100 m
over 3,408 km² of their overlap, against 92 km² with three whole runs and none with
HEAD.

## Windows

| Site | Measure | HEAD | Change |
|---|---|---:|---:|
| Range A | Local − province, 5 km means: mean / RMS | +225 / 319 m | +125 / 173 m |
| | The same on the province's top fifth | +427 m | +215 m |
| | Local − province on its highest 1 %, 1 km means | +335 m | −5 m |
| | Final tile RMS, level 1 / 2 / 3 (mean) | 78 / 73 / 203 m | 58 / 53 / 112 m |
| | Worst level-3 tile | 420 m | 243 m |
| Range C | Local − province, 5 km means: mean / RMS | +17 / 91 m | +9 / 27 m |
| | Local − province on its highest 1 %, 1 km means | −544 m | +84 m |
| | Final tile RMS, level 1 / 2 / 3 | 76 / 106 / 189 m | 54 / 62 / 83 m |
| Volcano | Local − province, 5 km means: mean / RMS | +38 / 174 m | −9 / 72 m |
| | Local − province on its highest 1 %, 1 km means | +119 m | −115 m |
| | Final tile RMS, level 1 / 2 / 3 | 53 / 74 / 133 m | 31 / 44 / 70 m |

## Basin front

ADR-0113's region (600 km), province (150 km) and local (30 km) windows at
56.869° E 30.703° N, with the 36 km basin-plain box and the big river's course.
Spread is the range of the tiles weighing a quarter or more at each cell;
river agreement the share of one tile's river nodes within 1.5 spacings of the
other's.

| Measure | HEAD | Change |
|---|---:|---:|
| Spread, region: mean / p99 | 7.8 / 80 m | 3.4 / 53 m |
| Spread, province: mean / p99 | 150 / 1,249 m | 48 / 268 m |
| Spread, local: mean / p99 | 0.3 / 13 m | 0.3 / 6 m |
| River agreement, region / province / local | 1.000 / 0.850 / 0.971 | 1.000 / 0.920 / 0.922 |
| Final tile RMS, level 1 / 2 / 3 (mean) | 67 / 122 / 39 m | 49 / 63 / 21 m |
| Basin plain, level 1 / 2 / 3 | 713.3 / 713.7 / 714.2 m | 713.3 / 713.7 / 714.2 m |
| Big river from its level-1 course, level 2 / 3 (mean) | 1.03 / 1.37 km | 1.03 / 1.18 km |

Overlapping province tiles, which had differed by hundreds of metres in mountains
(ADR-0113), now agree three times as closely. Local tiles agree on height but
less on rivers: on the basin plain a few metres decide where a river runs.

## What remains

- **Tone.** The local map of range A still reads 12.9 luminance levels brighter
  than its province in the atlas theme (HEAD 13.0) though their heights now agree,
  and 3.5 at range C (3.7): the brightness follows threshold slopes, not height.
- **Summits** agree within about 100 m in 1 km means, where they were 335 m too
  high at range A and 544 m too low at range C; the steepest range still stands
  125 m high in 5 km means.
- **Highest province slopes.** Province maps of the steepest range remain gentler
  than the Annapurna's.

## Disposition

Adopted as ADR-0115 (`planet-blended-tiles-v23`). Scripts, traces and images are
kept locally in `artifacts/research-notes/threshold-calibration/`, not tracked in
the repository.
