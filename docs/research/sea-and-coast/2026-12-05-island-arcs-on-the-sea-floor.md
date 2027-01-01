# Island arcs on the sea floor

2026-12-05. Question: can the sea floor carry the volcanic arcs that stand behind
ocean-ocean trenches (the frontal arc, and the remnant arc a back-arc basin split off), at
Earth's position, height and width, without shoaling the sea past the shelf? They are the
fourth and last province of package 3 of the sea-floor port
([ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md); see the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms)), after the
[ridge-born plateaus](2026-12-04-ridge-born-plateaus.md), the ridge frame's
[fix](2026-12-04-one-ridge-pair-for-both-flanks.md), the
[hotspot tracks](2026-12-04-hotspot-tracks-on-the-sea-floor.md) and the
[continental fragments](2026-12-04-continental-fragments-on-the-sea-floor.md).

Built in the product as relief `sphere-mesh-stream-power-v67`
(`pipeline/planet_sea_arcs.py`, called from `pipeline/planet_sea_floor.py`; the trench's
gate is `ocean_trench_gate` in `pipeline/planet_sea_features.py`). Measured on one private
drawn world: the kept 3.2M ground of relief v62, with the floor recombined before the
volcanism stage, so before is v66 (the commit before the change) and after is the tree.
The recombined floor is the floor before volcanism; it is not a build of v67, and no 3.2M
build of v63 to v67 exists yet. No images are kept in Git. The scripts, logs and the
working note are in the ignored folder `artifacts/research-notes/sea-port-2026-12-03/` (`S`
below). Gates are the scorecard's: S1 the shelf share (band 6.18 to 9.75 % of the sea),
FS1 the far sea at 200 to 3,000 m (7.48 to 11.20 %), FS2 the far sea at 5 to 6 km (19.23
to 30.32 %). The step bound of the port is 412 m/km. Earth's figures are as the
[prototype](2026-12-03-sea-floor-in-the-plate-frame.md) measured them: profiles from the
deepest trench nodes to the overriding plate at Mariana, Izu-Bonin, Tonga, Kermadec, the
western Aleutians, South Sandwich and the New Hebrides (one per 50 km, 10 km steps). A
frontal arc has its crest 120 to 210 km behind the trench axis (median about 150), a top
0.4 to 1.9 km below sea level (site medians; the islands stand above) and a full width at
half height of 70 to 220 km (median 110). A remnant arc stands 450 to 850 km behind the
trench, with a top of 1.5 to 3.4 km (median about 2.5) and a width of 30 to 150 km
(median about 60). The far sea within 500 km of a trench carries 0.56 points of FS1, and
8.2 % of it is at 200 to 3,000 m. The prototype's arcs reached 0.20 points.

## Outcome

1. **Arcs are in, between the shallow basins and the continental fragments.** A ridge
   lifts the floor towards its top and never deepens it, and what it lifts stays 300 m
   deep, so the area the arcs make shallower than 200 m is zero by construction: 0 on
   every one of 20 sea seeds, and on the finished floor. The volcanism stage stands the
   islands.
2. **Position, height and width follow Earth.** On profiles from 269 trench-axis
   stations pooled over 20 seeds, the frontal crest stands 160 km behind the axis (median;
   Earth about 150), its top 1.70 km (0.4 to 1.9) and its width 110 km (median 110). The
   remnant crest stands 650 km behind (450 to 850), its top 2.84 km (1.5 to 3.4) and its
   width 70 km (median about 60).
3. **FS1 rises, still under its band.** From 6.330 to 6.963 % on the own seed (band 7.48
   to 11.20), and 6.971 % at the median of 20 seeds of the arcs. The arcs add 0.633 points
   on the own seed (0.567 / 0.641 / 0.679 over the seeds) where Earth's carry 0.56. S1
   does not move (5.794 %); FS2 and FS3 stay inside their bands.
4. **Near a trench the share at 200 to 3,000 m is 9.237 %** on the own seed (Earth 8.2 %),
   from 5.117 % before.
5. **No step over the bound.** No changed node over 412 m/km was steepened, on any seed.
6. **Package 3 is complete.** Ridge-born plateaus, hotspot tracks, continental fragments
   and island arcs are in. What is left of FS1 and S1 belongs to package 4 (the refit of
   the depth law on the corrected frame, then builds of both seeds).
7. **Accepted for now:** the near-trench share and the arcs' FS1 points are a little over
   Earth's, and the frontal arc's flank lifts its trench's axis by up to 1.0 km at a few
   nodes. **Open:** back-arc basins and their segments, and the arcs' look with the
   volcanism stage's islands.

## The rule

Behind an ocean-ocean trench, on the overriding plate, stands the **frontal arc**; past
the back-arc basin behind it stands the **remnant arc**, the older arc the basin split
off (the module's docstring and constants hold the numbers). Both are ridges under water:
a ridge lifts the floor towards its top, `weight * max(depth - top, 0)`, never deepens it,
and whatever it lifts stays at least 300 m deep, so arcs make no land and nothing
shallower than 200 m by construction.

- **The gate.** `ocean_trench_gate` gives where an ocean-ocean trench stands (the
  presence: closing boundaries away from land, in segments) and how deep it runs along
  strike (the strength, 0.55 to 1). The trench takes their product, as before (without
  arcs the floor equals v66, largest difference 0.0004 m). The frontal arc takes the
  presence alone: it stands where its trench stands, and its height does not follow the
  trench's depth.
- **Frontal arc.** Crest 110 km behind the boundary, 25 km nearer or farther along strike
  (features of 400 km), so about 150 km behind the trench axis, which lies 40 km on the
  other side; half width at half height 55 km; lumps along strike 0.8 to 1 (120 km); top
  drawn from 0.4 to 1.9 km below sea level (500 km).
- **Remnant arc.** Crest 60 km past the back-arc basin's far edge (the basins' own width
  field, `back_arc_weight`), only beside a basin (faded out from 100 to 250 km from a
  basin's core) and 300 to 1,000 km behind the boundary; half width 30 km; lumps 0.6 to 1
  (100 km); top 1.5 to 3.3 km (400 km); faded in over 100 to 200 km from land, and out
  where the nearest boundary changes.
- **No fade of the frontal arc from land** is written: the trench's gate is already 0
  within 150 km of land.
- **Streams.** The noise fields use the `planet.sea-floor` stage seed with offsets of
  their own (4101 to 4105); no stage identifier is added.

## The order

`planet_sea_floor.py`, both branches: floor and fabric, shallow basins, island arcs,
continental fragments, hotspot tracks, then (authored seas only) the authored targets.
Arcs come after the fabric, as every step that lifts floor towards a top does. An
authored area scales the arcs by the share of structure it keeps, and its targets are met
after them.

## Three things found while building it

### 1. The remnant arc's ends

Without the fade where the nearest boundary changes, on 3 of 20 sea seeds 1 or 2 changed
nodes were steepened past 412 m/km, up to 664 m/km: a remnant's end with weight 0.77
stood beside a node 6 km away with weight 0, because the distance behind the nearest
boundary jumps there. With the fade (the basins and the trench already have it) no changed
node over 412 m/km is steepened on any seed (`S/p3p_diag.py`).

### 2. The frontal arc's top

With the trench's strength scaling the arc's weight and lumps of 0.65 to 1, the top per
profile came to 1.38 / 2.42 / 3.26 km (p10 / p50 / p90 of 2,623 profiles over 20 seeds)
against Earth's 0.4 to 1.9 km, the one profile measure outside Earth's range: the crest
stopped short of its drawn top because its weight rarely reached 1. The arc now takes the
gate's presence alone, and one round of four variants set lumps and top (pooled over 21
seeds; crest median 160 km and width median 110 km in all four; nothing deepened, nothing
made shallower than 200 m, no changed node over 412 m/km steepened in any;
`S/p3q-fit.json`):

| Variant | Top p10 / p50 / p90, m | FS1 points added, min / median / max | Near-trench share at 200 to 3,000 m, median |
|---|---|---|---|
| A: lumps 0.65 to 1, top 0.6 to 2.4 km | 1,004 / 2,172 / 3,036 | 0.416 / 0.508 / 0.557 | 8.33 % |
| B: lumps 0.8 to 1 | 912 / 1,993 / 2,837 | 0.479 / 0.567 / 0.616 | 8.84 % |
| C: top 0.4 to 1.9 km | 773 / 1,900 / 2,742 | 0.504 / 0.576 / 0.621 | 8.91 % |
| **D: both (adopted)** | 702 / 1,707 / 2,495 | 0.567 / 0.636 / 0.679 | 9.43 % |

Adopted: the variant whose median top lies inside Earth's 0.4 to 1.9 km (C's is 1,900.3
m, just past). Earth carries 0.56 points of FS1 from the far sea within 500 km of a
trench, and 8.2 % of that setting is at 200 to 3,000 m: D is a little over both
(accepted for now).

### 3. No fade of the frontal arc from land

The trench's gate is already 0 within 150 km of land, so the frontal arc has no fade of
its own from land.

## Tests

Six tests in `tests/test_planet_sea_arcs.py`:

- a frontal arc stands behind its trench and only where the trench does;
- a remnant arc stands past a back-arc basin's far edge and nowhere without one;
- arcs make no land, never deepen and lift nothing above 300 m depth;
- on the finished floor of a small planet arcs make nothing shallower than 200 m;
- arcs are fields of the seed, alike on two meshes (lift at a 40k mesh's nodes against a
  160k mesh's nearest nodes: p99 184 m; on the frontal arcs p99 630 m, at most 1,209 m;
  the worst, 1,696 m, at a remnant arc's end) and scaled by the share of structure kept;
- neighbouring nodes on an arc differ by at most 131 m/km (p99 65) against the port's
  bound of 412.

In `tests/test_planet.py` two digests are re-pinned with their reasons.

Checks: the seven stage files pass 58; the covering files with the slow tests pass 343
with one expected failure (12.9 minutes, 3.13 GiB); the fast tier passes 1,417 (6.6
minutes, 2.48 GiB); `ruff` and `pyright` are clean. The full suite, on a frozen copy of
the commit before with the change's files, passes 1,836 with one expected failure (24.8
minutes, 7.36 GiB).

## Evidence on the kept 3.2M ground

Recombined floor before volcanism, before (v66) and after (the tree), on the world's own
seed unless a line says seeds (`S/p3p-run.json`, `S/p3q_tables.log`).

**Gates** (S1 and FS1 to FS3 are percentages of the sea, FS4 to FS9 depths in metres):

| Gate | Band | v66 | v67 |
|---|---|---|---|
| S1 shelf share of sea | 6.18 to 9.75 % | 5.794 | 5.794 |
| FS1 far sea at 200 to 3,000 m | 7.48 to 11.20 % | 6.330 | 6.963 |
| FS2 far sea at 5 to 6 km | 19.23 to 30.32 % | 27.30 | 26.81 |
| FS3 far sea at 4 to 5 km | 34.56 to 45.53 % | 39.65 | 39.22 |
| FS4 to FS8 | inside | 459 / 1,426 / 2,358 / 3,382 / 4,124 | 459 / 1,426 / 2,357 / 3,371 / 4,098 |
| FS9 p10 / p50 / p90 | inside | 3,550 / 4,698 / 5,619 | 3,513 / 4,683 / 5,613 |
| Far sea | - | 277.04 M km² | 277.04 M km² |

S3 (informational) falls from 22.37 to 21.95 %. Over the 20 sea seeds (minimum / median /
maximum): S1 5.794 on every seed; FS1 6.897 / 6.971 / 7.009; FS2 26.74 / 26.78 / 26.81.
The trench stands by the forcing seed, so the sea seeds move only the arcs' tops, lumps
and crest lines, and the fragments and tracks keep the own seed: the spread is small.

**FS1 points added:** 0.633 on the own seed, 0.567 / 0.641 / 0.679 over the seeds (Earth
0.56).

**Near-trench share.** The trench set is the sea nodes where the ocean-ocean trench term
deepens the floor by 1 km or more (8,986 nodes, 1.27 M km²). The gate's far sea within 500
km of it covers 29.93 M km², of which 5.117 % was at 200 to 3,000 m before and 9.237 % is
after (9.059 / 9.47 / 9.798 over the seeds; Earth 8.2 %).

**Depth by age** (far sea; the fragments' nodes are included both times): worst miss, p10
/ p50 / p90:

| | p10 | p50 | p90 |
|---|---|---|---|
| v66 | 1,072 | 195 | 324 m |
| v67 | 1,136 | 160 | 321 m |

**Areas** (own seed; 20 seeds minimum / median / maximum): raised by more than 100 m 7.79
M km² (7.57 / 7.85 / 8.18); deepened 0; made shallower than 200 m 0, on every seed.

**Coverage** (own seed): the frontal arcs' weight is over 0.5 on 8,200 nodes (1.156 M
km²), the remnant arcs' on 5,529 nodes (0.781 M km²). Length along strike (50 km per
profile station with an arc): frontal 9,650 km (9,250 / 9,500 / 9,750 over the seeds),
remnant 5,100 km (4,650 / 5,325 / 6,050).

**Profiles** from 269 trench-axis stations, pooled over 20 seeds (p10 / p50 / p90):

| Measure | Planet | Earth |
|---|---|---|
| Frontal crest behind the axis (3,800 profiles) | 120 / 160 / 200 km | 120 to 210 km, median about 150 |
| Frontal top | 0.71 / 1.70 / 2.49 km | 0.4 to 1.9 km |
| Frontal full width at half height | 90 / 110 / 130 km | 70 to 220 km, median 110 |
| Remnant crest behind the axis (2,156 profiles) | 610 / 650 / 690 km | 450 to 850 km |
| Remnant top | 1.69 / 2.84 / 3.65 km | 1.5 to 3.4 km, median about 2.5 |
| Remnant full width at half height | 40 / 70 / 210 km | 30 to 150 km, median about 60 |

On the own seed: frontal (193 profiles) crest 120 / 150 / 180 km, top 0.62 / 1.76 / 2.54
km, width 80 / 110 / 130 km; remnant (102 profiles) crest 610 / 650 / 690 km, top 1.67 /
2.65 / 3.63 km, width 40 / 80 / 235 km. The remnant's wide tail comes from profiles where
it joins the lifted basin floor.

**The trench axis.** The frontal arc's flank reaches its trench: on the own seed the axis
is lifted by 30 m at the median, 667 m at the 99th percentile and at most 1,023 m; 283
axis nodes by more than 100 m.

**Steps.** No changed node over 412 m/km was steepened, on any seed. Own seed: the largest
step at changed nodes is 353.6 m/km after against 355.6 before (110,480 nodes changed).
Over the seeds the largest step at changed nodes is 190.2 / 276.1 / 353.6 after against
355.6 before. The whole floor's largest step is 881.7 m/km before and after.

**Time.** The arcs take 0.52 s on 3.2M nodes (0.50 / 0.51 / 0.57 over the seeds);
`ocean_floor` goes from 51.87 to 52.47 s. At 200k nodes `ocean_floor` goes from 7.15 to
7.14 s, the arcs taking 0.05 s.

## The look, by eye

A judgement, not a result: the sheets are private to the machine and no image is kept in
Git.

- A frontal arc reads as a continuous ridge with a bright crest behind and parallel to its
  trench, breaking where the trench's segments break and tapering where the trench ends.
  Its lumps along strike are subtle: a smooth ridge more than a chain of edifices. Where
  it meets an existing plateau it runs into it.
- A remnant arc reads as a second, lower ridge along the far edge of its back-arc basin.
- A back-arc basin reads as a rectangle with crisp edges and can stand with its remnant
  arc but without a trench or frontal arc in view: the basins' segments are a field of
  their own (as before this change).
- Near land the arcs fade out before the coast, with no seam.
- The finished look on a built planet, with the volcanism stage's islands on the arcs, is
  **not verified**: no planet build of v63 to v67 exists.

## Not determined and open

- **Back-arc basins** take their segments from a field of their own, so a basin and its
  remnant arc can stand without a trench or frontal arc, and a basin reads as a rectangle
  by eye.
- **The arcs' crests and the islands.** Smooth crests by eye, and the look with the
  volcanism stage's islands on them: to be looked at on the first 3.2M build of the new
  relief (package 4).
- **The near-trench share and FS1 points** are a little over Earth's (9.2 % against 8.2 %
  on the own seed; 0.63 points against 0.56): accepted for now.
- **The trench axis.** The frontal arc's flank lifts its trench's axis by up to 1.0 km at
  a few nodes (median 30 m): accepted for now.
- **Depth by age.** The worst miss at the 10th percentile is 1,136 m (1,072 m before); the
  refit of the depth law is package 4's.
- **FS1** is still under its band (6.96 % on the own seed, 6.97 % at the seeds' median,
  against 7.48 %), and S1 is unchanged (5.794 % against 6.18 %): package 4's refit and
  builds of both seeds carry the rest.

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, the planet's ground is
`artifacts/aethelara/planet-3200k-v62`, and every run goes through the guard
(`P tools/heavy.py --timeout T --memory M -- P script ...`). The before is a frozen copy of
the commit before the change (`git archive HEAD | tar -x -C <scratch>/repo`, with
`PYTHONPATH` as a `C:/` path to its `src`).

~~~text
# Each step on the 3.2M ground, about 4.3 GiB a run
bash $S/p3p_run.sh before                  # the frozen v66 floor, 1.5 min
bash $S/p3p_run.sh run [SEEDS]             # the tree, evidence over 21 seeds, 5.5 min
bash $S/p3p_run.sh fit VARIANTS OUT        # one fit round, 15.7 min
bash $S/p3p_run.sh tables                  # gates, depth by age, from both floors
bash $S/p3p_run.sh time                    # ocean_floor at 3.2M and 200k nodes
bash $S/p3p_run.sh sheets                  # the sheets (private to the machine)
$P $S/p3p_evidence.py ...                  # the evidence modes (inside p3p_run.sh)
$P $S/p3p_sheets.py ...                    # the sheets' script
$P $S/p3p_probe.py                         # the test world's figures
$P $S/p3p_diag.py                          # the steep nodes
$P $S/p3q_pins.py                          # the re-pinned digests
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files, rivers,
regional, drawn lakes and ranges) take about 12.9 minutes and 3.1 GiB with the slow tests;
the fast tier takes 6.6 minutes and 2.5 GiB.
