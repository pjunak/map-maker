# The sea depth's refit and the builds of relief v68

2026-12-05. Question: with the four provinces of package 3 in, do the sea floor's depth
for age and its long wave still lie where Earth's do, and how do planet builds of two
seeds score against Earth on the sea gates? This is package 4 of the sea-floor port
([ADR-0189](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md); see the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms)): the refit
of the depth law on the corrected frame, then builds of both seeds at 800k and 3.2M nodes.
It follows the [island arcs](2026-12-05-island-arcs-on-the-sea-floor.md), the
[continental fragments](2026-12-04-continental-fragments-on-the-sea-floor.md), the
[hotspot tracks](2026-12-04-hotspot-tracks-on-the-sea-floor.md), the
[ridge-born plateaus](2026-12-04-ridge-born-plateaus.md) and the ridge frame's
[fix](2026-12-04-one-ridge-pair-for-both-flanks.md).

Built in the product as relief `sphere-mesh-stream-power-v68`
(`pipeline/planet_sea_floor.py` and `pipeline/planet_sea_features.py`: constants only).
Measured on one private drawn world: the kept 3.2M ground of relief v62, with the floor
recombined before the volcanism stage (part 1), and on four planet builds of the same
world (part 2). No images are kept in Git. The scripts, logs and the working notes are in
the ignored folder `artifacts/research-notes/sea-port-2026-12-03/` (`S` below). Gates are
the scorecard's: S1 the shelf share (band 6.18 to 9.75 % of the sea), FS1 the far sea at
200 to 3,000 m (7.48 to 11.20 %), FS2 the far sea at 5 to 6 km (19.23 to 30.32 %), FS3 at
4 to 5 km (34.56 to 45.53 %), FS4 to FS9 the margin's and the far sea's depth profile. The
step bound of the port is 412 m/km. Earth's figures (Seton et al. 2020 ages with ETOPO
2022) are as the [prototype](2026-12-03-sea-floor-in-the-plate-frame.md) and the reports
after it measured them. The form of build evidence follows the
[v62 build](../relief/2026-12-04-relief-v62-at-3.2m-nodes.md).

## Outcome

1. **The depth for age and the long wave are refitted to Earth on the corrected frame's
   ages; their form is unchanged.** The mean signed miss of the median over the age
   bands falls from +74.4 to +2.1 m; the far sea's median is no longer deeper than
   Earth's in nearly every band. The worst misses (p10 / p50 / p90) fall from 1,136 /
   160 / 321 m to 947 / 93 / 377 m.
2. **FS1 rises on the recombined floor** from 6.963 to 7.120 %, FS2 falls from 26.81 to
   24.52 % and FS3 rises from 39.22 to 42.52 %; every gate that was inside its band stays
   inside. S1 does not move (5.794 to 5.793 %).
3. **Planet builds of both seeds exist for relief v68** (3.2M and 800k nodes). They are
   the first planet builds since v62; v63 to v67 were scored on recombined floors only.
   Against v62, FS2 moved into its band on both seeds, FS5 and FS6 on the main seed and
   FS6 and FS9's p10 on seed 1337; FS3, FS7 and FS8 stay inside, and no sea gate moved
   out of its band.
4. **Outside the band on the builds:** S1 and FS1 on both seeds, and FS4 and FS5 on seed
   1337. S1 is short because the drawn world has less coast than Earth, not because its
   shelves are narrower; FS1 is short by the share that Earth carries on submerged
   continental crust and marginal seas. Tested directly: on Earth's own coastline the
   generator's S1 is 7.21 % at the median of eight floors, inside the band.
5. **A change of the sea floor leaves the drawn land, its rivers and its lakes exactly as
   they were**, on both seeds: only volcanic islands, and with them their climate, move.
6. **Package 4 is done and the sea-floor port is complete.** The sea is closed for now;
   what is still outside its band is accepted for now with its numbers
   ([accepted for now](../../strategy/accepted-for-now.md)), and the sea's open items stand
   in [TODO](../../../TODO.md).

## Part 1: the refit

### The rule

The law's form is unchanged ([ADR-0186](../../adr/0186-the-sea-floor-follows-earths-depth-by-age.md)):
`RIDGE_DEPTH_M + SUBSIDENCE_M * sqrt(t)` up to `OLD_FLOOR_FROM_MYR`, then an approach to
`OLD_FLOOR_DEPTH_M` at `OLD_FLOOR_RATE` per Myr, continuous at the join. The long wave's
form is unchanged too (frequency, octaves and age bands as they were; centred to a zero
median in each age band). No term and no noise field was added; provinces, margins,
trenches, basins and fabric are as in v67. Constants, v67 to v68
(`planet_sea_floor.py`, `planet_sea_features.py`):

| Constant | v67 | v68 |
|---|---|---|
| `RIDGE_DEPTH_M` | 2,871 | 2,765 |
| `SUBSIDENCE_M` | 310 | 298 |
| `OLD_FLOOR_DEPTH_M` | 5,678 | 5,537 |
| `OLD_FLOOR_RATE` | 0.0286 | 0.0301 |
| `OLD_FLOOR_FROM_MYR` | 17.6 | 19.4 |
| `LONG_WAVE_YOUNG_M` | 200 | 276 |
| `LONG_WAVE_OLD_M` | 800 | 587 |
| `LONG_WAVE_AGE_MYR` | 40 | 138 |
| `LONG_WAVE_DEEP_SIDE` | 0.5 | 0.6 |

These values replace the fitted values of ADR-0186 and of the long wave's first fit.
ADR-0186's form and its rule stand: the composed floor's median follows Earth's median by
age, and the curve itself lies deeper.

### Why a refit

The law was fitted (ADR-0186) on ages of a ridge frame that had a defect (fixed in v64),
and the long wave on a prototype without the provinces. On v67 the far sea's median was
deeper than Earth's in nearly every age band (table below), the deep side 65 to 321 m
deeper, and the young floor's shallow side 134 to 167 m deeper. Earth's youngest floor is
partly shallower than 3,000 m (0 to 5 Myr: p10 2,558, p50 3,115 m), so a young floor that
is too deep also costs FS1.

### What was fitted to what

- **The law:** the composed floor's far-sea median by age, spread and provinces included,
  to Earth's median by age, on the build's own seed.
- **The long wave:** the composed floor's p90 by age from 0 to 140 Myr and its p10 below
  30 Myr to Earth's, averaged over 21 sea seeds (the own seed and 20 more).
- **Ground:** the kept 3.2M-node planet ground of a private drawn world, floor
  recombined before volcanism.

### Method

Each node's response to a change of the law and of the long wave was measured once on the
own seed (p1 / p50 / p99 of the response: law 0 / 0.99 / 1, wave 0 / 1 / 1; a node a
province lifts towards a top responds less). The constants were then fitted offline on
the recorded floors and confirmed by recombining the floor: three recombination rounds in
all (before; round 1 with everything refitted; the final floor after a second fit of the
law alone on round 1's floors). The offline prediction matched the recombined table to
within 1 m.

`LONG_WAVE_DEEP_SIDE` stopped at 0.6, a bound set so that the rule the test states stays a
rule: the field is skewed shallow (`-p10 > 1.5 * p90`, so the deeper side stays scaled
under two thirds).

### What the fit reached against its aims (own seed unless stated)

- **Law, median (p50) by age band.** The mean signed miss over the bands is +2.1 m (aim:
  within 20 m): met. Every band within 60 m: **not met**. 0 to 70 Myr is within 25 m;
  70-80 +45, 80-90 −6, 90-100 −83, 100-120 +64, 120-140 +93, 140-160 −87 m; the worst
  band is 93 m. The leftover misses change sign from band to band, following where the
  provinces lift the median (measured: without the provinces' nodes the misses are
  one-signed, see below); a monotone law cannot follow that without a new term, and none
  was added (inferred from the form).
- **Long wave.** p90 within 150 m in every band from 0 to 140 Myr: met, largest 78 m
  (20-seed median: 108 m). p10 within 150 m below 30 Myr: met; the four young bands miss
  by +42, +59, +81 and +24 m (20-seed median: within 75 m). Over the individual seeds the
  largest p90 miss is 146 m at 100-120 Myr and 166 m at 120-140 Myr.

Depth by age, far sea, planet minus Earth, p10 / p50 / p90 in m:

| Age (Myr) | Earth p10 / p50 / p90 | v67 | v68 |
|---|---|---|---|
| 0-5 | 2,558 / 3,115 / 3,584 | +167 / +98 / +95 | +42 / −3 / +10 |
| 5-10 | 2,912 / 3,470 / 3,902 | +166 / +115 / +65 | +59 / +5 / −41 |
| 10-20 | 3,221 / 3,805 / 4,255 | +134 / +117 / +151 | +81 / −1 / −9 |
| 20-30 | 3,531 / 4,163 / 4,600 | +6 / +98 / +211 | +24 / −14 / +19 |
| 30-40 | 3,657 / 4,426 / 4,905 | −49 / +105 / +222 | +10 / +23 / +26 |
| 40-50 | 3,741 / 4,651 / 5,177 | −236 / +66 / +179 | −95 / +2 / −29 |
| 50-60 | 3,856 / 4,840 / 5,362 | −158 / +38 / +144 | +6 / −24 / −51 |
| 60-70 | 3,896 / 4,939 / 5,461 | −125 / +67 / +225 | +8 / +17 / +1 |
| 70-80 | 3,883 / 4,977 / 5,553 | −281 / +91 / +259 | −160 / +45 / +25 |
| 80-90 | 3,895 / 5,027 / 5,635 | −754 / −8 / +226 | −596 / −6 / −16 |
| 90-100 | 4,010 / 5,122 / 5,743 | −1,136 / −56 / +167 | −947 / −83 / −78 |
| 100-120 | 3,785 / 5,063 / 5,668 | −775 / +127 / +321 | −550 / +64 / +72 |
| 120-140 | 3,504 / 5,004 / 5,686 | +52 / +160 / +216 | +196 / +93 / −18 |
| 140-160 | 3,193 / 5,025 / 5,962 | +10 / +22 / −120 | +170 / −87 / −377 |

- Worst misses p10 / p50 / p90: 1,136 / 160 / 321 m before, 947 / 93 / 377 m after. The
  377 m is the 140-160 Myr band, which holds 0.06 points of FS1. Mean p50 miss +74.4 to
  +2.1 m.
- The provinces' nodes (lifted by more than 100 m by plateaus, or by arcs, fragments and
  tracks together) are 19.7 % of the far sea. **Without them** the p50 miss is +118 to
  +359 m before (mean +200) and +14 to +239 m after (mean +100); worst misses p10 / p50 /
  p90 531 / 359 / 383 before, 466 / 239 / 343 m after. So the law's own curve lies deeper
  than Earth's median and the provinces bring the composed median up to Earth's, as
  ADR-0186's rule intends.
- The old floor's shallow p10 (−550 to −947 m at 80 to 120 Myr) is the provinces':
  plateaus, tracks, fragments and arcs stand on old floor. It is not the law's and was
  not fitted.

### Gates on the recombined floor (own seed, v67 to v68)

| Gate | Band | v67 | v68 |
|---|---|---|---|
| S1 shelf share of sea | 6.18 to 9.75 % | 5.794 | 5.793 |
| FS1 far sea at 200 to 3,000 m | 7.48 to 11.20 % | 6.963 | 7.120 |
| FS2 far sea at 5 to 6 km | 19.23 to 30.32 % | 26.81 | 24.52 |
| FS3 far sea at 4 to 5 km | 34.56 to 45.53 % | 39.22 | 42.52 |
| FS4 to FS8, m | inside | 459 / 1,426 / 2,357 / 3,371 / 4,098 | 458 / 1,422 / 2,365 / 3,358 / 4,072 |
| FS9 p10 / p50 / p90, m | inside | 3,513 / 4,683 / 5,613 | 3,476 / 4,628 / 5,416 |
| Far sea | – | 277.04 M km² | 277.13 M km² |

S3 (informational) goes from 21.95 to 20.05 %; S2 (informational, sea at 200 to 3,000 m,
total) from 13.04 to 13.21 % against 15.41 to 22.61. Every gate that was inside its band
stays inside. Over the 20 sea seeds, minimum / median / maximum: FS1 5.99 / 6.85 / 7.45
before, 6.50 / 7.40 / 8.03 after; S1 5.009 / 5.432 / 5.793 before, 5.009 / 5.427 / 5.791
after; FS2 25.0 / 26.8 / 27.8 before, 23.5 / 24.6 / 25.5 after. (Here the sea seed moves
the whole floor's seeded fields, unlike the arcs' report, where only the arcs varied: do
not compare the two spreads.)

- **S1** moved by 0.0013 points: the law does not reach the shelf, but the long wave fades
  in just past the shelf edge (119 nodes there left the band under 200 m, 86 joined it).
- **Where FS1's change comes from** (far sea at 200 to 3,000 m, M km², v67 to v68): 0-5
  Myr 3.71 to 5.07 (+0.49 points of FS1), 5-10 Myr 1.14 to 1.54 (+0.14); 30 to 140 Myr
  loses a little (40-50: 1.70 to 1.53; 120-140: 0.60 to 0.44), as the smaller long wave on
  old floor lifts less. Net +0.16 points.

### Areas, steps, time, tests

- Shallower than 200 m outside the shelf: 7.0701 to 7.0658 M km² (did not grow). Sea
  nodes at 0 m or above: 0 before and after (no land made).
- Edges over 412 m/km: 4 before, 4 after, none new; the whole floor's largest step 881.7
  to 889.3 m/km.
- Change at sea, after minus before: p1 −305 m, median −83 m, p99 +477 m, largest 998 m;
  the large deepenings are on old floor where the former 800 m long wave had raised it
  most.
- `ocean_floor` at 3.2M nodes: 62.6 to 61.1 s on the own seed (median of 21 floors 54.3 to
  54.4 s).
- **Tests.** The two rule tests in `tests/test_planet_sea_realism.py` (the law is
  continuous, deepens and levels off; the long wave is centred in each age band and
  skewed shallow) pass unchanged; no test states a figure of the refitted constants, so
  none was restated and no bound was raised. In `tests/test_planet.py` two digests are
  re-pinned with their reasons (sea floor: 7,691 of 8,384 sea nodes changed, 2,169
  deeper, median 122 m, largest 888 m; landform example: 10,709 of 11,145 changed, 2,949
  deeper, median 137 m, largest 876 m).
- **Checks.** The seven stage files: 58 passed; covering files with the slow tests: 343
  passed and one expected failure (13.3 min, 3.14 GiB); fast tier: 1,447 passed (7.3 min,
  2.50 GiB); `ruff` and `pyright` clean. The full suite on a frozen copy of the commit
  before with the changed files: 1,866 passed and one expected failure (26.0 min, 7.37
  GiB).
- **By eye** on a sheet private to the machine (a judgement): the difference between the
  two floors is the long wave's blobs, about 1,000 to 3,000 km across; no seam, band or
  step follows an age contour; margins and shelves are unchanged.

## Part 2: the builds

### Builds

The same drawn world and settings as the [v62 builds](../relief/2026-12-04-relief-v62-at-3.2m-nodes.md)
(their `input.world.json`; seed, 3.2M nodes, volcanic islands, climate v14 defaults, one
climate pass), `--maps relief`, through the guard with `--memory 9`:

| Build | Seed | Time | Peak memory |
|---|---|---|---|
| `planet-3200k-v68` | 20261006 (main) | 8.1 min | 6.74 GiB |
| `planet-3200k-v68-s1337` | 1337 | 7.9 min | 6.74 GiB |
| `planet-800k-v68` | 20261006 | 3.2 min | 4.40 GiB |
| `planet-800k-v68-s1337` | 1337 | 3.2 min | 4.40 GiB |

The builds are kept under `A` (see Reproduce). They are the first planet builds since v62:
v63 to v67 were scored on recombined floors only.

### The scorecard

`python -m benchmarks.planet.scorecard` on the 3.2M pair: exit status 1 (a gate fails),
1.4 min, 3.37 GiB. It refuses the 800k pair (exit status 2: their node spacing, 23.78 km,
is not within 5 % of Earth's 11.90 km), so the 800k figures are read with the scorecard's
own code without the spacing check and **are not comparable with the bands**; they are
given for the mesh dependence only.

Sea gates on the 3.2M builds, v62 to v68 (bold = outside its band on v68):

| Gate | Band | Main v62 | Main v68 | 1337 v62 | 1337 v68 |
|---|---|---|---|---|---|
| S1 shelf share of sea, % | 6.18–9.75 | 5.892 | **5.889** | 4.690 | **4.681** |
| FS1 far sea at 200–3,000 m, % | 7.48–11.20 | 3.344 | **6.423** | 3.542 | **6.019** |
| FS2 far sea at 5–6 km, % | 19.2–30.3 | 31.11 | 25.14 | 31.26 | 26.94 |
| FS3 far sea at 4–5 km, % | 34.6–45.5 | 40.77 | 42.98 | 40.13 | 43.49 |
| FS4 median depth 0–25 km past the edge, m | 343–521 | 514.9 | 508.5 | 536.9 | **534.3** |
| FS5 median depth 25–50 km, m | 1,067–1,708 | 1,782 | 1,700 | 1,788 | **1,730** |
| FS6 median depth 50–75 km, m | 1,791–2,701 | 2,832 | 2,633 | 2,793 | 2,649 |
| FS7 median depth 100–150 km, m | 2,787–3,838 | 3,606 | 3,463 | 3,564 | 3,462 |
| FS8 median depth 300–500 km, m | 3,844–4,790 | 4,317 | 4,107 | 4,371 | 4,222 |
| FS9 p10 / p50 / p90 at 800–1,200 km, m | 2,884–3,741 / 4,107–5,122 / 4,819–6,090 | 3,691 / 4,810 / 5,743 | 3,584 / 4,687 / 5,480 | 3,801 / 4,889 / 5,675 | 3,606 / 4,827 / 5,470 |

S3 (informational, sea at 5–6 km, total) goes from 24.98 to 20.01 % and from 25.30 to
21.56 %, inside 13.65–23.4 (outside on both v62 builds, inside on both v68 builds). S2
(informational, sea at 200–3,000 m, total) goes from 10.15 to 13.27 % and from 10.76 to
13.21 %, under its band of 15.41–22.61.

- **Moved into their bands against v62** (verified against the cached v62 figures): FS2
  on both seeds (31.11 to 25.14 and 31.26 to 26.94), FS5 and FS6 on main (1,782 to 1,700
  against a deep edge of 1,708; 2,832 to 2,633 against 2,701) and FS6 and FS9's p10 on
  seed 1337 (2,793 to 2,649; 3,801 to 3,606 against a deep edge of 3,741). No sea gate
  moved out of its band. Main's FS5 is inside by 8.5 m only. (v62's cells outside their
  bands: main S1, FS1, FS2, FS5, FS6; seed 1337 S1, FS1, FS2, FS4, FS5, FS6, FS9 p10.)
- **Outside its band on v68:** S1 and FS1 on both seeds; FS4 and FS5 on seed 1337 (13 m
  and 21 m past the band's deep edge). Every other sea gate passes on both seeds.
- **Gates outside the sea** did not change side against the v62 builds (their relief on
  land is identical, see below). Failing on v68 as on v62: main R1 (on one landmass), R2,
  R3a, R3b, R9, R11; seed 1337 R2, R3a, R3b, R9. These belong to the high-ground gate, not
  to the sea.
- **800k (not comparable with the bands):** FS1 is 8.004 (main) and 7.363 (1337) against
  6.423 and 6.019 at 3.2M: 1.3 to 1.6 points higher on the coarser mesh. S1 5.743 and
  4.712; FS2 25.79 and 26.00; FS3 41.52 and 42.34; FS4 405.7 and 427.4; FS5 1,085 and
  1,167; FS6 2,309 and 2,309; FS7 3,455 and 3,379; FS8 4,129 and 4,248. Why FS1 depends on
  the mesh was not determined.
- **The build against the recombined floor (main):** FS1 is 6.423 % on the build and
  7.120 % on the recombined floor, the far sea 265.06 against 277.13 M km². The
  difference is the volcanism stage's, as on v62 (its islands are coast, so shallow floor
  around them is no longer far sea): the recombined floor differs from the build's on
  25,635 sea nodes, all the volcanism stage's (28,452 on v62). This was explained in
  numbers for v62 in the [ridge-born plateaus](2026-12-04-ridge-born-plateaus.md) report;
  for v68 it is inferred from the same node count, not re-derived. The medians just past
  the shelf edge differ the same way: FS4, FS5 and FS6 read 458, 1,422 and 2,365 m on the
  recombined floor and 508.5, 1,700 and 2,633 m on the build. Islands are coast with steep
  flanks, so floor just past their shelf edge is deep (inferred; not separated by island
  and mainland margins).

### The land is unchanged (measured, both seeds, v62 build against v68 build)

- The drawn land mask is identical; the largest elevation difference on drawn land is
  0.000 m.
- Lakes: 387 and 387 on main, 439 and 439 on seed 1337; the lake nodes are equal; lake
  level, water surface and ice differ by 0.
- Every difference is a volcanic island (a sea node the volcanism stage raises above sea
  level, outside the drawn land): main 1,271 nodes that are land in both builds changed
  height (largest 2,061 m) and 334 nodes changed between land and sea (289 lost, 45
  gained), island nodes 1,716 to 1,472; seed 1337 1,534 nodes (largest 2,667 m), 700
  changed state (611 lost, 89 gained), 2,289 to 1,767. Volcanic islands stand on the sea
  floor, so they follow a change of it.
- This is the evidence for the rule the planet build's order gives (the sea floor is
  computed after land, lakes and rivers): **a change of the sea floor leaves the drawn
  land, its rivers and lakes exactly as they were**; it moves volcanic islands and, with
  them, their climate. A later sea change needs a new relief identifier, so planet
  builds, regional tiles and a history are rebuilt, but the drawn land, rivers and lakes
  come out the same.

### The sea on the builds, v62 to v68

| | Main | Seed 1337 |
|---|---|---|
| Far sea, M km² | 264.28 to 265.06 | 266.53 to 266.37 |
| Volcanic islands, nodes / groups | 1,716 / 173 to 1,472 / 175 | 2,289 / 181 to 1,767 / 178 |
| Submerged tops shallower than 200 m, nodes / groups | 550 / 161 to 533 / 159 | 542 / 155 to 986 / 172 |
| Steps between neighbours, p99, m/km | 91.8 to 89.8 | 93.4 to 92.8 |
| Largest step, m/km | 617 to 889 | 869 to 827 |

Submerged tops are nodes 0 to 200 m deep in shallow patches that touch neither land nor an
island. Main's largest step on v68 (889 m/km at −27.8°, −6.4°; 5,690 m deep, 377 km from
the coast) is the step at an axial nodal deep of the plate-frame relief, already recorded
on the recombined floors since v64 (881.7 m/km, 889.3 after the refit); the v62 build did
not have it. Seed 1337's largest step
stays at the same place (−98.0°, 56.0°).

### Why S1 is under its band (measured; Earth from ETOPO 2022 on its 3.6M-node mesh)

| | Earth | Main | Seed 1337 |
|---|---|---|---|
| Coast, km per 1,000 km² of sea | 1.670 | 1.239 | 1.237 |
| Shelf, km² per km of coast | 42.4 | 47.5 | 37.9 |
| S1 at Earth's coast density, % | – | 7.94 | 6.32 |

Both seeds' S1 at Earth's coast density lies inside the band (6.18–9.75); Earth's own S1
at the planet's coast density would be 5.25 %, under the band. **The shortfall is the
drawn world's shorter coast, not narrower shelves**: per km of coast the main seed makes
more shelf than Earth. On seed 1337 the shelves are about 11 % narrower than Earth's,
mostly the polar ones (25.7 km² per km against Earth's 64.7).

### The generator on Earth's coastline (a direct test of S1)

The scaling above is indirect, so the claim was tested directly. Earth's land on Earth's
3.6M-node mesh (the scorecard's caches) was given to the generator, which made its own
plates there (`plate_tectonics`) and its sea floor (`ocean_floor`, relief v68); the floor
was scored with the scorecard's sea measures. No river sediment was passed (Earth's land
has no generated rivers here), so there are no delta shelves, which can only lower the
shelf share; no sea was authored, so the seeded draw of enclosed basins ran. The rule was
set before the run: confirmed if S1 lies inside 6.18–9.75 % at the median of the tested
seeds, not confirmed if it lies under.

- **The check.** Earth's real floor through the same script gives S1 7.0797 % (the
  reference: 7.07967) and every other sea gate to the reference's last digit; the product's
  coast distance on Earth's land equals the cache's (largest difference 0.0 m).
- **S1 of the generated floor on Earth's coastline**, by master seed (plates and margins)
  and sea seed (the stage's own seed and three more):

  | Master seed | Own sea seed | +1 | +2 | +3 |
  |---|---|---|---|---|
  | 20261006 | 6.615 | 6.519 | 6.723 | 7.059 |
  | 1337 | 7.970 | 7.364 | 8.321 | 7.474 |

  Minimum 6.52, median 7.21, maximum 8.32 %: all eight floors lie inside the band.
  **Confirmed: on a coast of Earth's length the generator makes a shelf share inside
  Earth's band, so the drawn world's 5.89 and 4.68 % come from its shorter coast.** The
  plate set moves S1 more than the sea seed does.
- **Per km of coast** the generated floor has 39.6 and 47.7 km² of shelf (the two master
  seeds' own sea seeds) against Earth's real 42.4; the coast is 1.6695 km per 1,000 km² of
  sea.
- **Where the shelf stands** (master seed 20261006, own sea seed; the classes of the
  margins' measurement, of which passive, active and shelf sea depend on the floor's depth,
  so their coast lengths differ between the two floors):

  | Class | Earth, M km² | Earth, km² per km | Generator, M km² | Generator, km² per km |
  |---|---|---|---|---|
  | Passive | 5.354 | 37.8 | 4.301 | 27.8 |
  | Active | 0.246 | 14.1 | 0.156 | 17.1 |
  | Shelf sea | 9.869 | 86.7 | 8.064 | 73.6 |
  | Polar | 3.281 | 64.7 | 3.325 | 65.6 |
  | Unmeasured | 6.837 | 24.4 | 8.078 | 28.8 |
  | All | 25.613 | 42.4 | 23.931 | 39.6 |

  On master seed 1337 the total is 28.83 M km² (47.7 km² per km): passive 4.61, shelf sea
  13.12, polar 2.66, unmeasured 8.37.
- **By eye** on a sheet of the two shelves (a judgement): the total is about right, the
  places are not. About half of the shelf is shared on the map (31,424 pixels of Earth's
  58,603 and the generator's 56,028; not weighted by area). The generator misses Earth's
  wide epicontinental shelves (the Siberian Arctic, Bering and Chukchi, Barents and the
  North Sea, Patagonia, Sunda, Arafura and Sahul, the Yellow and East China seas) and
  makes shelf of enclosed basins that are deep on Earth (Banda and Celebes, the Black Sea,
  the Sea of Japan and Okhotsk, Baffin Bay and the Canadian Arctic channels, the
  Caribbean), of the Pacific margin of North America and of a strip off West Antarctica.
  Its shelf is a fairly even coastal strip with drawn enclosed basins, not Earth's few
  very wide shelves.
- **The other sea gates on Earth's coastline, for information** (eight floors): FS1 is
  5.85 to 7.31 %, under its band on every floor, so FS1's shortfall is not the drawn
  coast's (the next section says what it is); S2 is 13.3 to 14.4 % (under); FS2 is 32.6 to
  34.0 % on master seed 20261006 (over its band's 30.32) and 28.3 to 30.2 % on 1337
  (inside); S3 is 25.8 to 26.7 and 22.6 to 24.0 % (band to 23.40). FS3 to FS9 are inside
  on the two own sea seeds.
- **The control on the drawn world.** The main seed's ground recombined the same way (no
  river sediment, before volcanism) gives S1 5.793 %, its build 5.889 %: delta shelves and
  the volcanism stage together carry about 0.10 points. The recombined floors of part 1
  are without delta shelves as well.
- **The run:** 9.6 min and 4.70 GiB at the peak (plates 14 s per master seed, a floor
  about 1 min at 3.6M nodes); the control 1.4 min and 4.93 GiB.

### Why FS1 is under its band (measured)

- Earth's FS1 is 8.53 %. Of it, 2.44 points come from far sea **without an oceanic age**
  (3.9 % of Earth's far sea, 62.5 % of it at 200 to 3,000 m): submerged continental
  slivers and marginal seas. Earth's far sea that has an age gives 6.34 %.
- The planet gives 6.42 % (main) and 6.02 % (seed 1337): its floor, provinces included,
  carries what Earth's aged ocean floor carries.
- At Earth's age mix the planet would give 6.64 and 6.49 %: the age mix is worth only 0.2
  and 0.5 points.
- So the shortfall is neither the depth law nor the age mix: it is the share Earth carries
  on submerged continental crust and marginal seas far from the coast, which a drawn
  world has where its author draws shelf seas or the seeded draw makes them (inferred
  from the three figures above).
- By band: the planet's floor at 5 to 20 Myr has less at 200 to 3,000 m than Earth's (10
  to 20 Myr: 3.7 and 2.2 % against Earth's 6.1 %), and floor older than 120 Myr is scarce
  on the planet.

### The look, by eye on the builds

Sheets private to the machine; a judgement, not a measurement; no images in Git. These are
the items the plan left "to be looked at on the first 3.2M build". The main seed's v68
build has 29 frontal arcs, 14 continental fragments, 59 back-arc basins and 2 on-ridge
plumes.

- **The world.** The land is identical. Against v62 the deep sea has more shallow banks
  and long-wave patches, sharper trenches and visible fracture-zone streaks. Some banks
  are smooth ovals that look artificial.
- **The longest island arc** (2,297 km): the trench is continuous and deep (7,348 m) and
  the arc is a clean line parallel to it. But it reads as a ridge, not as an island chain:
  the ridge is a smooth band of even width with only 6 nodes above sea level, and the
  volcanism stage's volcanoes (19 above sea level and 56 below in the view) form a chain
  of their own about 100 to 150 km behind the ridge, not on it. The two stages do not
  share a line. Remnant arcs are small scraps, and the back-arc basins show no clear depth
  contrast.
- **The largest continental fragment** (3.77 M km², 865 km off the coast, drawn top 1,386
  m): reads as a plateau with a clear scarp and a lobed outline; a hotspot track crosses
  it and continues as a chain of islands. Its top is uniformly flat, with no banks or
  troughs, and none of it stands above sea level (shallowest 20 m, where the track
  crosses).
- **A hotspot track** (off-ridge, 2,472 km, 71 edifices, a head plateau at its old end):
  reads as a chain of elongated seamounts with a convincing head plateau. No edifice stands
  above sea level and the volcanism stage puts no volcano on the line: it does not know
  the sea floor's tracks. A near-perfect elliptical plateau nearby looks artificial.
- **An on-ridge plume** (relief 2,740 m, track 156 km): a broad smooth swell, shallowest
  306 m, with no island and no volcano: a swell, not a bank with islands.
- **The largest back-arc basin** (0.85 M km², median depth 3,982 m): box-shaped with
  straight sides; its remnant arc (shallowest 1,579 m) runs through the middle of the
  basin, and the frontal arc beside it is two short scraps. The order arc, basin, remnant
  arc does not read.
- **Across the views:** in places two sets of fabric lines cross in a cross-hatch, and
  there is a wormy texture at the mesh's scale.

### Not measured

The look measures of the plate-frame prototype (the long to short ratio and A along the
flow) were not read on a build: the prototype's script reads the prototype's own parts
file (ridge nodes, two floor variants, age and coast distance) and removes the
prototype's depth law, and it gives A only. They stay in the notes and are not in the
scorecard.

## Decisions

- **Relief v68:** the depth for age and the long wave are refitted to Earth on the
  corrected frame's ages; the form of both is unchanged.
- **Package 4 is done and the sea-floor port is complete:** packages 1 to 4 are in the
  product, and the builds of both seeds are scored.
- **The sea is closed for now** (the owner's decision of 2026-12-05). Work on the
  geography returns to the other gates when the owner says so; the sea's open items stay
  in [TODO](../../../TODO.md) and can be taken up one by one later.
- **A later sea change is safe for the land** (measured above): it needs a new relief
  identifier, and the drawn land, rivers and lakes come out the same.

## Not determined and open

Outside its band or its aim, each with its numbers in
[accepted for now](../../strategy/accepted-for-now.md); the first is the drawn map's own, the
other three are accepted for now:

1. **S1**, the shelf share: 5.89 and 4.68 % against 6.18–9.75. The drawn world's shorter
   coast (1.24 against Earth's 1.67 km per 1,000 km² of sea); at Earth's coast density
   7.94 and 6.32 %, inside the band, and on Earth's own coastline the generator makes 7.21 %
   at the median. It is the drawn map's own, not a miss of the generator; it rises when the
   owner draws more coast or authors shelf seas.
2. **FS1**, the far sea at 200 to 3,000 m: 6.42 and 6.02 % against 7.48–11.20. The planet
   equals Earth's aged ocean floor (6.34 %); Earth's other 2.44 points stand on submerged
   continental crust and marginal seas. Reopens with authored or drawn shelf seas far from
   the coast, or a province for submerged continental crust beyond today's fragments.
3. **FS4 and FS5 on seed 1337:** 534 m and 1,730 m against band edges of 521 and 1,708 (13
   and 21 m too deep just past the shelf edge); the main seed passes both (508.5 and
   1,700, near the deep edge). Before the volcanism stage the main seed's floor reads 458
   and 1,422 m, so the builds' deeper medians come with the volcanic islands' flanks
   (inferred). Reopens with those flanks or with the margins (open items in TODO).
4. **The median depth by age** is within 93 m of Earth's, not the 60 m aimed at, in the
   bands older than 70 Myr (the provinces lift the median unevenly).

Open, in TODO (one item each, under the sea floor):

1. Island arcs read as ridges, not island chains: few nodes above sea level, and the
   volcanism stage's arc volcanoes stand 100 to 150 km behind the sea floor's arc.
2. The volcanism stage puts no volcano on the sea floor's hotspot tracks, and no edifice
   of a track stands above sea level.
3. Continental fragments have uniformly flat tops and none stands above sea level.
4. An on-ridge plume makes a smooth swell without islands.
5. Back-arc basins are box-shaped; a remnant arc can run through the middle of its basin.
6. Some plateaus and banks are smooth ovals or near-perfect ellipses.
7. Fabric lines of two sets cross in a cross-hatch in places; a wormy texture at the
   mesh's scale.
8. FS1 is 1.3 to 1.6 points higher at 800k than at 3.2M nodes; the cause is not
   determined.
9. The step at an axial nodal deep of the plate-frame relief (889 m/km on the main seed's
   build).
10. The look measures (long to short ratio, A along the flow) are not read on builds: the
    prototype's script would have to be ported.
11. On Earth's coastline the generator's shelf stands elsewhere than Earth's (about half
    shared on a map), and S1 as a gate reads the drawn coast as much as the generator:
    shelf per km of coast would test the generator alone (not built).

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, `A` is `artifacts/aethelara`, the planet's
ground is `A/planet-3200k-v62`, and every run goes through the guard
(`$P tools/heavy.py --timeout T --memory M -- $P script ...`). The before floors were
recorded on the tree before its constants changed; `record` with `--sens` also writes the
ground and the responses the fit and the report read.

~~~text
# The refit, each step on the 3.2M ground, about 4.7 to 4.9 GiB a run
bash $S/p4_run.sh record TAG [CONSTS.json] [SEEDS] [--sens]   # floors of 21 seeds, 21 to 23 min
bash $S/p4_run.sh fit BASE OUT.json [ROUNDS]                  # offline fit, 4.6 min, 0.89 GiB
bash $S/p4_run.sh report before after                         # misses by age band
bash $S/p4_run.sh tables                                      # gates and depth by age
bash $S/p4_run.sh time TAG                                    # ocean_floor at 3.2M nodes
bash $S/p4_run.sh sheets                                      # the sheets (private)
$P $S/p4_pins.py                                              # the two digests

# The builds (3.2M about 8 min, 6.74 GiB; 800k about 3 min, 4.40 GiB)
$P tools/heavy.py --timeout 20 --memory 9 -- map-maker world planet <input.world.json> \
  --output A/planet-3200k-v68 --seed 20261006 --nodes 3200000 --volcanic-islands --maps relief
$P -m benchmarks.planet.scorecard A/planet-3200k-v68 A/planet-3200k-v68-s1337 \
  --earth artifacts/research-notes --json $S/p4b-scorecard.json      # 1.4 min, 3.37 GiB
$P $S/p4b_gates.py BUILD ...   # the scorecard's figures without the spacing check, 0.8 min, 3.15 GiB
$P $S/p4b_land.py OLD NEW ...  # the land compared, under 1 GiB
$P $S/p4b_sea.py BUILD ...     # the sea on the builds, 0.8 min, 3.24 GiB
$P $S/p4b_shelf.py BUILD ...   # coast, shelf and FS1 by age, Earth first, 1.0 min, 4.29 GiB
$P $S/p4b_sheets.py            # the sheets, 1.3 min, 4.15 GiB
$P $S/p5_earth_coast.py earth  # the generator on Earth's coastline, 9.6 min, 4.70 GiB
$P $S/p5_earth_coast.py control   # the drawn world without river sediment, 1.4 min, 4.93 GiB
$P $S/p5_earth_coast.py sheet  # the two shelves (private)
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files, rivers,
regional, drawn lakes and ranges) take about 13.3 minutes and 3.14 GiB with the slow
tests; the fast tier takes 7.3 minutes and 2.50 GiB.
