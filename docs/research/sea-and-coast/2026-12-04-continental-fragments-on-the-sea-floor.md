# Continental fragments on the sea floor

2026-12-04. Question: can the sea floor carry the slivers of continental crust that
rifted off a passive coast and were carried seaward as the ocean opened, at Earth's count
and area, without shoaling the sea past the shelf? They are the third province of package
3 of the sea-floor port
([ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md); see the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms)), after the
[ridge-born plateaus](2026-12-04-ridge-born-plateaus.md), the ridge frame's
[fix](2026-12-04-one-ridge-pair-for-both-flanks.md) and the
[hotspot tracks](2026-12-04-hotspot-tracks-on-the-sea-floor.md).

Built in the product as relief `sphere-mesh-stream-power-v66`
(`pipeline/planet_sea_fragments.py`, called from `pipeline/planet_sea_floor.py`). Measured
on one private drawn world: the kept 3.2M ground of relief v62, with the floor recombined
before the volcanism stage, so before is v65 (the commit before the change) and after is
the tree. The recombined floor is the floor before volcanism; it is not a build of v66,
and no 3.2M build of v63 to v66 exists yet. No images are kept in Git. The scripts, logs
and the working note are in the ignored folder `artifacts/research-notes/sea-port-2026-12-03/`
(`S` below). Gates are the scorecard's: S1 the shelf share (band 6.18 to 9.75 % of the
sea), FS1 the far sea at 200 to 3,000 m (7.48 to 11.20 %), FS2 the far sea at 5 to 6 km
(19.23 to 30.32 %). The step bound of the port is 412 m/km. Earth's figures are as the
[prototype](2026-12-03-sea-floor-in-the-plate-frame.md) measured them: 14 submerged
continental parts, 4.23 M km² in all (1.63 % of its 260 M km² of far sea), the largest
2.49 M km², gaps to the parent coast of 220 / 420 / 1,300 km (p10 / p50 / p90) and 1.18
points of FS1.

## Outcome

1. **Fragments are in, between the shallow basins and the hotspot tracks.** What a
   fragment lifts stays 300 m deep, so the area the fragments make shallower than 200 m is
   zero by construction: 0 on every one of 20 sea seeds, and on the finished floor.
2. **Count and area follow Earth.** 14 fragments on the own seed, 14 / 14 / 15 over 20
   seeds (minimum / median / maximum), every rank placed on every seed. With weight over
   0.5 they cover 1.786 % of the gate's far sea on the own seed (1.247 / 1.632 / 1.917 %
   over the seeds) against Earth's 1.63 %.
3. **FS1 rises, still under its band.** From 4.630 to 6.330 % on the own seed (band 7.48 to
   11.20), and from 4.723 to 6.021 % at the seeds' median. The fragments add 1.70 points
   (1.39 at the median) where Earth's carry 1.18. S1 does not move (5.794 %); FS2 and FS3
   stay inside their bands.
4. **Depth by age gets a tail miss that is the fragments' own.** Worst miss p10 / p50 / p90
   goes from 569 / 195 / 324 to 1,072 / 195 / 324 m; without the fragments' nodes it is 570
   / 201 / 336 m. Earth's fragments are in the sea without a sea-floor age, so the
   comparison without their nodes is the like one (an inference).
5. **No step over the bound.** No changed node over 412 m/km was steepened, on any seed.
6. **Open:** the fragments' nearly flat tops and smooth outlines by eye, and a fragment
   that can meet a margin feature at the shelf edge. Accepted for now: two meshes share
   about three quarters of the fragments.

## The rule

A fragment is a sliver of continental crust rifted off a passive coast and carried seaward
as the ocean opened (the module's docstring and constants hold the numbers). Where its
weight is full it replaces the floor down to its top, so the fabric under it goes; it
never deepens the floor.

- **Count and areas.** Earth's 14 submerged continental parts give the number per area of
  sea at least 400 km from land, and their areas in rank order are scaled so that their sum
  is `FRAGMENT_SHARE` (0.024) of that sea.
- **A draw** is a point on the sphere moved to the nearest passive coastline (margin kind
  under 0.1) of a land part over 1 M km² where the floor at the coast is older than 30
  Myr, within 300 km. The centre is carried along the flow line of the coast's ridge pair
  towards the axis by a gap (log-normal through 220 / 420 / 1,300 km) plus half the
  fragment's short axis. The centre must lie at sea, as far from any land as half its
  short axis plus 200 km (the far end of the coast fade), on the coast's flank, on younger
  floor than at the coast, short of the axis by half its short axis plus 150 km, and off
  any earlier fragment. A refused draw is drawn again, up to 2,000 times; a fragment that
  finds no place is counted ("not placed").
- **The reach to a passive coast** is read to the coastline (midway between a coast node
  and the mean of its land neighbours), not to the coast node.
- **Shape.** 2 to 5 massifs of the plateaus' builder, laid out long along the isochron
  (aspect 1.6 to 3.2); the top 0.9 to 2.7 km below sea level, lower massifs deeper by
  their height share; banks and troughs of 150 m rms; faded in over 100 to 200 km from
  land. Whatever a fragment lifts stays at least 300 m deep.
- **Streams.** Each fragment has its own stream of the `planet.sea-floor` stage seed and
  every value of a draw is drawn before the mesh is read; no stage identifier is added.
- Without a ridge frame there are no fragments.

## The order

`planet_sea_floor.py`, both branches: floor and fabric, shallow basins, continental
fragments, hotspot tracks, then (authored seas only) the authored targets. A track that
crosses a fragment lifts it as it lifts any floor. An authored area scales the fragments
by the share of structure it keeps, and its targets are met after them. Without fragments
the floor equals v65 (largest difference 0.0004 m).

## Three things found while building it

### 1. The top

The first build lifted every core to a level floor at exactly its top. The rule now uses
the plateaus' builder with the layout's height shares and a relief of its own. No Earth
figure for a fragment's top relief is on record: 150 m is judged by eye, and set so that
the top is less rough between neighbouring nodes than the open floor beside it where that
floor is rough. Measured on the 3.2M world before the stand-off rule, neighbour steps
p50 / p90 on the cores by relief (`S/p3n_relief.py`):

| Relief of the top | Step p50 / p90 on the cores, m/km |
|---|---|
| 600 m (the plateaus') | 8.6 / 23.8 |
| 300 m | 4.6 / 12.1 |
| **150 m (adopted)** | 2.4 / 6.4 |
| 0 m (a level floor) | 0.1 / 1.4 |
| The open floor within 300 km | 1.3 / 21.2 |

On the final rule the cores measure 2.7 / 7.3 m/km against 4.0 / 20.4 beside them.

### 2. Two meshes

Read to the nearest coast node, shared fragments stood up to 311 km apart on a 40k and a
160k mesh: the nearest coast node of a far point is the most seaward node of a jagged
coast ring. Read to the coastline they stand 65 km apart at the median (`S/p3n_mesh.py`,
`S/p3o_mesh.py`). On the final rule, over six seeds of the test world, 78 of 101 fragments
are shared between 40k and 160k nodes (81 of 101 between 90k and 160k), up to 206 km
apart. Of the 23 that differ, the first differing draw of 10 sat at the edge of the
stand-off from land, of 5 at the edge of the coast's reach, and of 8 on the faded edge of
an earlier fragment. These edges are read to a node's spacing: accepted for now.

### 3. The stand-off and the fit

Without the stand-off from land, the area with weight over 0.5 was half the nominal area
at the median fragment and none for a tenth of them (the coast fade removed them); the fit
needed `FRAGMENT_SHARE` 0.035 (2.15 times Earth's 0.0163) to reach Earth's share; and the
largest stood at 5.3 M km² with weight over 0.5 on the own seed, twice Earth's largest,
filling a gulf between two arms of a continent. With the stand-off the area with weight
over 0.5 is 0.639 / 0.818 / 0.949 of the nominal area (p10 / p50 / p90 of 303 fragments
over 21 seeds; `S/p3o_item3.py`), none is left without it, and the fit is
(`S/p3o-fit-1.json`):

| `FRAGMENT_SHARE` | Share of the gate's far sea with weight over 0.5, median of 21 seeds | FS1 points added, median |
|---|---|---|
| 0.0163 (Earth's share as the nominal sum) | 1.169 % (20 seeds 0.83 / 1.15 / 1.42) | 1.03 |
| 0.020 | 1.364 % | 1.18 |
| **0.024 (adopted)** | 1.641 % (20 seeds 1.25 / 1.63 / 1.92; own seed 1.79) | 1.39 |
| 0.028 | 1.902 % | 1.64 |

Target: Earth's 1.63 %, band 1.4 to 1.9 %. The nominal sum is over Earth's share because a
fragment's flanks fade out below weight 0.5 and part of its area lies within 200 km past
the shelf edge, outside the gate's far sea. FS1 points were not fitted: Earth's fragments
carry 1.18 points of FS1.

## Tests

Six tests in `tests/test_planet_sea_fragments.py`:

- a fragment lies off a passive coast of a large land part, standing off any land, on its
  flank, on younger floor, short of the axis;
- fragments make no land, never deepen, move only their own nodes and lift nothing above
  300 m depth;
- on the finished floor of a small planet fragments make nothing shallower than 200 m;
- a fragment is long along the isochron, replaces the fabric under a full weight and has
  a top that is no level floor;
- the same seed draws the same fragments, and two meshes share at least three quarters;
- count and area follow Earth's share.

In `tests/test_planet.py` two digests are re-pinned with their reasons.

Checks: the six stage files pass 52; the covering files with the slow tests pass 337 with
one expected failure (19.3 minutes, 3.06 GiB); the fast tier passes 1,349 (9.4 minutes,
2.35 GiB); `ruff` and `pyright` are clean. The full suite, run on a frozen copy of the commit
with the change, passes 1,763 with the one expected failure (34.8 minutes, 7.24 GiB,
on a machine in use); five more tests failed for the machine's state during that run
(four setups refused a planet build with 1.6 GiB available of the 2.2 GiB it needs,
and one background preview was still busy when it was checked) and pass when their
two files are run again (29 passed).

## Evidence on the kept 3.2M ground

Recombined floor before volcanism, before (v65) and after (the tree), on the world's own
seed unless a line says seeds (`S/p3o-summary.txt`, `S/p3m_tables.log`).

**Gates** (S1 and FS1 to FS3 are percentages of the sea, FS4 to FS9 depths in metres):

| Gate | Band | v65 | v66 |
|---|---|---|---|
| S1 shelf share of sea | 6.18 to 9.75 % | 5.794 | 5.794 |
| FS1 far sea at 200 to 3,000 m | 7.48 to 11.20 % | 4.630 | 6.330 |
| FS2 far sea at 5 to 6 km | 19.23 to 30.32 % | 27.72 | 27.30 |
| FS3 far sea at 4 to 5 km | 34.56 to 45.53 % | 40.66 | 39.65 |
| FS4 to FS8 | inside | 459 / 1,431 / 2,378 / 3,410 / 4,174 | 459 / 1,426 / 2,358 / 3,382 / 4,124 |
| FS9 p10 / p50 / p90 | inside | 3,595 / 4,711 / 5,627 | 3,550 / 4,698 / 5,619 |
| Far sea | - | 277.04 M km² | 277.04 M km² |

S3 (informational) falls from 22.70 to 22.37 %. Over the 20 sea seeds (minimum / median /
maximum): S1 5.794 on every seed; FS1 5.617 / 6.021 / 6.358 (v65: 4.428 / 4.723 / 5.048);
FS2 26.63 / 27.27 / 27.57.

**Depth by age** (far sea): worst miss, p10 / p50 / p90:

| | p10 | p50 | p90 |
|---|---|---|---|
| v65 | 569 | 195 | 324 m |
| v66 | 1,072 | 195 | 324 m |
| v66 without the fragments' nodes (weight over 0.5) | 570 | 201 | 336 m |

The fragments' own nodes raise the 10th percentile of 80 to 120 Myr floor by up to 500 m
(90 to 100 Myr: 2,938 against 3,441 m). Earth's fragment list is the sea without a
sea-floor age, so Earth's depth by age holds no fragment: the comparison without their
nodes is the like one. That is an inference.

**Areas** (own seed; 20 seeds minimum / median / maximum): raised by more than 100 m 7.58
M km² (5.14 / 6.78 / 7.53); deepened 0; made shallower than 200 m 0, on every seed, by
the fragments themselves and on the finished floor.

**Fragments:**

| | Own seed | 20 seeds minimum / median / maximum |
|---|---|---|
| Fragments | 14, every rank placed | 14 / 14 / 15, every rank placed on every seed, none "not placed" |
| Share of the gate's far sea with weight over 0.5 | 1.786 % | 1.247 / 1.632 / 1.917 % |
| FS1 points added | 1.70 | 0.987 / 1.391 / 1.728 |
| Largest, area with weight over 0.5 | 3.45 M km² (nominal 3.77 M) | 1.54 / 2.37 / 3.49 M km² |

Pooled over the seeds (p10 / p50 / p90): gaps 279 / 531 / 1,116 km (21 seeds; the draws
are Earth's 220 / 420 / 1,300, and the stand-off refuses the short ones, the axis the long
ones); tops 1,050 / 1,698 / 2,505 m; aspect 1.73 / 2.34 / 3.0; area with weight over 0.5
23,000 / 102,000 / 681,000 km². Refused draws per seed (minimum / median / maximum): far
from a passive coast 426 / 966 / 1,659; at the coast 25 / 75 / 132; land 29 / 69.5 / 115;
other flank 0 / 7 / 11; near the axis 0 / 2 / 7; on a fragment 0 / 1.5 / 7; older floor
0 / 1 / 4.

**Steps.** No changed node over 412 m/km was steepened, on any seed. Own seed: the largest
step at changed nodes is 250.4 m/km after against 338.7 before (66,370 nodes changed).
Over the seeds the largest step at changed nodes is 169.8 / 309.9 / 427.3 m/km after
against 159.0 / 347.2 / 428.9 before (the nodes over 412 were steeper before); the
most-steepened node reaches 132.5 / 232.9 / 314.9 m/km. The whole floor's largest step is
881.7 m/km before and after, at the same axial deep, untouched by fragments.

**Time.** The fragments take 2.0 s on 3.2M nodes (1.54 / 2.0 / 2.68 over the seeds) of an
`ocean_floor` of about 56 s (two timings, 57.9 s before and 55.7 s after, differ by more
than the step costs); at 200k nodes `ocean_floor` goes from 7.52 to 7.64 s, the fragments
taking 0.13 s.

## The look, by eye

A judgement, not a result: the sheets are private to the machine and no image is kept in
Git.

- At world scale the fragments are pale patches standing off the continents.
- The largest (3.45 M km², gap 865 km) is a broad lobed rise with deeper floor between it
  and its coast; a track's ridge crosses it, and the seamount clusters that stood there
  are replaced by its top.
- The second (0.49 M km², gap 2,115 km) is an hourglass of two smooth ovals whose outline
  reads as drawn, too regular beside Earth's.
- The third (0.44 M km², gap 913 km) is lobed with a narrow deeper trough to the shelf and
  meets an existing margin feature at the shelf edge at one end (the stand-off is measured
  from land, not from the shelf edge).
- The tops read as nearly flat with fine texture at 150 m of relief, and the edges as
  crisp.
- The finished look on a built planet is **not verified**: no planet build of v63 to v66
  exists.

## Not determined and open

- **The tops and outlines.** Nearly flat tops and smooth outlines by eye (the hourglass):
  to be looked at on the first 3.2M build of the new relief (package 4). The top's relief
  of 150 m is judged by eye; no Earth figure for it is on record.
- **A margin feature at the shelf edge.** A fragment can meet one, since the stand-off is
  measured from land.
- **Two meshes.** About three quarters of the fragments are shared between meshes (gates
  read to a node's spacing): accepted for now.
- **The largest fragment** is 1.4 times Earth's largest on the own seed (3.45 M km²
  against 2.49 M; the seeds' median is 2.37 M km²): accepted for now.
- **Depth by age.** The fragments' nodes raise the 10th percentile of old floor (see the
  evidence); the refit of the depth law is package 4's.
- **FS1** is still under its band (6.33 % on the own seed, 6.02 % at the seeds' median,
  against 7.48 %): arcs, the last province of package 3, and package 4's refit carry the
  rest.

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, the planet's ground is
`artifacts/aethelara/planet-3200k-v62`, and every run goes through the guard
(`P tools/heavy.py --timeout T --memory M -- P script ...`). The before is a frozen copy of
the commit before the change (`git archive HEAD | tar -x -C <scratch>/repo`, with
`PYTHONPATH` as a `C:/` path to its `src`).

~~~text
# Each step on the 3.2M ground, about 4.3 GiB a run
bash $S/p3m_run.sh before                  # the frozen v65 floor, 1.4 min
bash $S/p3m_run.sh run [SEEDS]             # the tree, evidence over 21 seeds, 5.4 min
bash $S/p3m_run.sh fit VARIANTS OUT        # one fit round, 16 to 18 min
bash $S/p3m_run.sh tables                  # gates, depth by age, from both floors
bash $S/p3m_run.sh time                    # ocean_floor at 3.2M and 200k nodes
bash $S/p3m_run.sh sheets                  # the sheets (private to the machine)
$P $S/p3m_evidence.py ...                  # the evidence modes (inside p3m_run.sh)
$P $S/p3m_sheets.py ...                    # the sheets' script
$P $S/p3m_pins.py                          # the re-pinned digests
$P $S/p3n_relief.py                        # neighbour steps by top relief
$P $S/p3n_mesh.py ; $P $S/p3o_mesh.py      # two meshes: nearest coast node, then coastline
$P $S/p3o_item3.py                         # placement by rank, area ratios, gaps
$P $S/p3o_testfigs.py                      # the test world's figures
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files, rivers,
regional, drawn lakes and ranges) take about 19 minutes and 3.1 GiB with the slow tests;
the fast tier takes 9.4 minutes and 2.35 GiB.
