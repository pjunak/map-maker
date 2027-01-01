# Ridge-born plateaus on the sea floor

2026-12-04. Question: can the sea floor's ocean plateaus, drawn today as outlines dropped
on old floor, be provinces born at a spreading ridge, laid out in the frame of the ridge
pair that made their crust, at Earth's density and Earth's shape, with no wall in the
floor? This is the second step of package 3 of the
[sea-floor port](../../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) (the
provinces that carry the far sea at 200 to 3,000 m, each scored on its own) in the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms). The first
step was the [enclosed basins' default](2026-12-04-shelf-seas-basin-by-basin.md).

Built in the product as relief `sphere-mesh-stream-power-v63`: `ocean_plateaus` in
`pipeline/planet_sea_features.py`, called by the sea-floor stage with the ridge frame
(`pipeline/planet_sea_floor.py`). Measured on Earth on its 3.6M mesh (ETOPO 2022 depth,
Seton sea-floor ages) and on one private drawn world: the kept 3.2M ground of relief v62,
with the floor recombined before the volcanism stage, so before is v62 and after is the
tree. The recombined floor is the floor before volcanism; it is not a build of v63, and no
3.2M build of v63 exists yet. No images are kept in Git. The scripts, logs and the working
note are in the ignored folder `artifacts/research-notes/sea-port-2026-12-03/` (`S`
below). Gates are the scorecard's: S1 the shelf share (band 6.18–9.75 % of the sea), FS1
the far sea at 200–3,000 m (7.48–11.20 %), FS2 the far sea at 5–6 km (19.23–30.32 %). The
step bound of the port is 412 m/km.

## Outcome

1. **The rule is built.** Plateaus are provinces of massifs born at a ridge, six per
   123.2 M km² of eligible sea (floor 35 to 140 Myr old, over 500 km from land), which is
   Earth's density; the fraction is rounded by a draw. The measured world gets 7 or 8
   provinces per seed.
2. **Shape is fitted to Earth's plateaus, and solidity is not.** Pooled over 20 seeds the
   radius is 437 km (Earth 428), the top 2,734 m (2,900), the flank 87 km (91) and the
   top relief 1,270 m (1,600); the outline fills 0.73 of its convex hull (Earth's median
   0.54, range 0.39 to 0.80). Solidity did not move in any of 14 variants tried.
3. **A fade removes the wall the clip cut.** Without it the largest step at a changed node
   was up to 2,144 m/km on the measured world; with it 131 to 401 m/km per seed, under the
   bound of 412.
4. **No province keeps a conjugate on the measured world.** The cause is a defect of the
   ridge frame found on the way, not of the plateaus: the frame puts a ridge's two flanks
   in two different pairs. It is not fixed here; it is the next open item.
5. **The gates do not move into their bands.** FS1 rises 0.04 points at the median over
   20 seeds (0.09 on the world's own seed) and stays far under its band; S1 moves only by
   the shallow area the plateaus add (median 0.009 M km²). Plateaus are one of the
   provinces that carry the far sea; hotspot tracks with head plateaus, continental
   fragments and arcs remain.
6. **The far-sea difference of the 3.2M build is explained** (last section before
   "Reproduce"): volcanism adds islands and shallow tops the recombined floor does not
   hold.

## The rule as built

- **Count.** `PLATEAU_PER_M2` is 6 per 123.2 M km², times the area of eligible sea:
  water, more than 500 km from land, frame age 35 to 140 Myr. The fraction is rounded up
  when a draw from the stage's stream is below it. Earth's basis was measured on its 3.6M
  mesh: sea 35 to 140 Myr old and over 500 km from land is 123.2 M km², holding six
  provinces: Ontong Java Nui (Ontong Java, Manihiki and Hikurangi counted once),
  Kerguelen–Broken Ridge, Shatsky, Agulhas, the Mid-Pacific Mountains and the Caribbean.
  Five of the eight centres measured on Earth lie 307 to 438 km from land today (islands
  and arcs that came later); the floor ages at the eight centres are 92 to 151 Myr.
- **The draw.** Each province draws from its own stream of the `planet.sea-floor` stage
  seed; no stage identifier is added. A drawn point is the centre when its nearest node is
  eligible; that node gives the ridge pair's pole, the pair, the side (the sign of
  `across_m`, the distance across the axis) and the gap to the axis. Every value of a
  province (its massifs, the conjugate's extra depth and the tapers of both halves) is
  drawn before the mesh is read, so what one mesh refuses changes nothing else. Between
  meshes all but at most one province are shared: a draw whose nearest node sits at a gate's
  edge can flip. The old rule placed the same outlines on every mesh.
- **Shape.** Radius 220 to 700 km (log-uniform); 3 to 8 massifs with log-normal areas
  (sigma 0.7) summing to `PLATEAU_OVERLAP` (1.0) times the province's, laid out in the
  frame of the ridge pair's pole (the isochron is colatitude about the pole, the flow line
  a rotation about it), the spread stretched by an aspect of 0.6 to 2.0; every massif,
  the first too, is kept 50 km plus 1.2 of its radius short of the axis. The profile is
  exp(−ln 2 · ρ^p) with p from 6 to 8: smooth flanks and no rim. Tops are 1.5 to 3.6 km
  deep, a later massif (1 − h) × 1,800 m deeper for a height share h of 0.55 to 1,
  tapering 200 to 600 m deeper towards the axis, with 600 m rms of top relief at about
  80 km. The lift is the largest over massifs and halves; the floor is the depth less the
  lift, never deeper, and land is untouched.
- **The fade.** A half lifts only its own side of its ridge pair. It fades out over
  `max(100 km, 2.5 node spacings)` towards the other side of the pair: at the axis, and
  at seams, where the pair's two plates meet away from their ridge (a drawn world's
  ridges are oblique, and the nearest ridge, which gives the side, changes there). The
  fade runs from 0 at the nearest node of the other side to 1 at its length, so the edge
  falls no steeper than a flank, and never over less than 2.5 spacings, so a coarse mesh
  gets no wall.
- **Conjugates.** 70 % of provinces try a mirrored half across the axis, 0.35 to 1 of the
  first's size (scaled by the square root), its top 0 to 600 m deeper. The mirror's
  centre is found by walking the flow line from the province's centre to the axis
  crossing (steps of 25 km or one spacing, up to 6,000 km) and turning as far again. The
  walk takes a sign change of `across_m` as the axis only where the samples either side
  lie within twice the transform offset and one step of the axis; a sign change away from
  the axis is a seam and gives no conjugate, and so does a walk that leaves the pair
  first. The mirror is kept only if its node is water, over 500 km from land, of the same
  pair and on the other side.

## Where it departs from the prototype

The prototype laid out the same massifs but placed plateaus as a fixed seven.

- **The count's rule.** Earth's density over eligible floor in place of a fixed seven.
  On the measured world the rule gives 7 or 8 per seed.
- **The first massif is kept short of the axis too.** Every massif, the first as well,
  is kept 50 km plus 1.2 of its radius short of it.
- **The towards-axis probes.** The sign of the way to the axis compares |across| at the
  nearest nodes of two probes 500 km either way along the flow. The prototype's 100 km
  probe flipped on test meshes, because a transform segment's offset (up to twice 120 km)
  jumps |across|.
- **No top edifices.** The prototype's 0 to 2 volcanic edifices on a plateau's top are
  dropped: the fabric's seamounts already stand there. One noise field of its own (150 km
  lobes, and 80 km for the top relief) replaces per-province noise seeds.
- **The fade.** A half was clipped where `across_m * side` changes sign, which assumes
  the sign changes only at the axis. On the measured world it changes also at seams, far
  from the axis, and the clip cut walls (see "Two faults"). The fade replaces the clip.
- **The walk.** The mirror was the centre turned by twice its gap about the pole. On the
  measured world that lands short of the axis or in another pair (see "Two faults");
  the walk along the flow line replaces it.

## The fit

Measured on the kept v62 ground's recombined floor, sea seeds the world's own and 0 to 4,
45 halves per variant, 10 km grids with a 1,100 km half window. Medians:

| variant | r_eq km | top m | rise m | flank km | solidity | relief m |
|---|---|---|---|---|---|---|
| Earth | 428 | 2,900 | 2,400 | 91 | 0.54 | 1,600 |
| prototype shape (p 2.5–3.5, overlap 1.25, top 1.5–3.6) | 583 | 3,008 | 2,087 | 160 | 0.72 | 1,087 |
| p 4–6, overlap 1.0, top 1.5–3.6 | 443 | 2,917 | 2,256 | 121 | 0.75 | 1,015 |
| p 4–6, top 2.2–3.6 | 383 | 3,151 | 2,099 | 140 | 0.74 | 977 |
| p 4–6, top 2.0–3.8 | 383 | 3,154 | 2,052 | 123 | 0.73 | 983 |
| p 4–6, top 2.2–3.6, radius 200–600 | 357 | 3,182 | 2,130 | 120 | 0.75 | 967 |
| p 5–7, top 2.2–3.6 | 388 | 3,137 | 2,125 | 123 | 0.73 | 984 |
| p 4–6, overlap 0.8, top 2.2–3.6 | 361 | 3,178 | 2,134 | 123 | 0.75 | 953 |

Round one: the power of 4 to 6 meets radius and top; the flank stays at 121 km (Earth
91), the outline too solid (0.75 against 0.54) and the top relief too low (1.0 km against
1.6). Raising the top's bound made the measured top deeper, so it stays 1.5 to 3.6 km.

Round two varied the untried knobs on the round-one choice (same measure; r_eq, top,
rise, flank, solidity, relief):

| variant | r_eq km | top m | rise m | flank km | solidity | relief m |
|---|---|---|---|---|---|---|
| p 4–6 (round one's) | 441 | 2,898 | 2,271 | 120 | 0.74 | 1,008 |
| lobes 0.45 | 546 | 2,903 | 2,252 | 104 | 0.70 | 1,065 |
| step 0.7–1.3 | 464 | 2,907 | 2,301 | 123 | 0.73 | 1,054 |
| aspect 0.4–3 | 540 | 2,920 | 2,239 | 113 | 0.75 | 1,020 |
| relief 450 | 425 | 2,881 | 2,306 | 115 | 0.73 | 1,138 |
| relief 600 | 398 | 2,879 | 2,344 | 118 | 0.72 | 1,201 |
| low 0.3–1 | 424 | 2,919 | 2,238 | 122 | 0.74 | 1,046 |
| p 6–8 | 480 | 2,879 | 2,326 | 98 | 0.73 | 1,069 |
| p 6–8, relief 450 | 453 | 2,833 | 2,341 | 89 | 0.71 | 1,166 |
| **p 6–8, relief 600 (chosen)** | 413 | 2,769 | 2,372 | 94 | 0.71 | 1,222 |
| p 6–8, relief 750 | 371 | 2,730 | 2,413 | 85 | 0.71 | 1,290 |
| p 6–8, relief 600, low 0.3 | 393 | 2,793 | 2,383 | 97 | 0.72 | 1,163 |
| p 6–8, relief 600, step 0.7–1.3 | 438 | 2,812 | 2,463 | 94 | 0.70 | 1,195 |

Lobes (0.30 gave a radius of 544 km, 0.45 546 km) and the wider aspect pushed the radius
out of its window; solidity stays near 0.71 whatever is varied. The product takes p 6 to
8 and 600 m of top relief: the flank (94 km) and the relief (1,222 m) come nearest
Earth's with the radius and the top within a window. Solidity stays off Earth's median
and inside Earth's range of 0.39 to 0.80.

## Evidence on the kept 3.2M ground

Recombined floor, before (v62, from a frozen copy of HEAD) and after (the tree); the
world's own seed and the stage seeds of masters 0 to 19. Exact except where the enclosed
sea and back-arc basins, which lift nonlinearly, meet a plateau: the recombined floors
differ from the real ones at 392 nodes (0.055 M km²) on the own seed after, against 1,390
(0.196) before; the real floor's gates equal the recombined ones. Without plateaus the
recombined floor reads S1 5.795, FS1 3.178, FS2 31.406, far sea 276.03 M km², 4–5 and
5–6 km at 34.72 and 25.59 % of the sea.

The world's own seed, before → after:

| measure | before | after |
|---|---|---|
| raised by more than 100 m (M km²) | 3.81 | 6.30 |
| shallower than 200 m, added (M km²) | 0.001 | 0.004 |
| FS1 (%) | 3.510 | 3.604 |
| FS2 (%) | 30.803 | 30.469 |
| far sea (M km²) | 275.82 | 275.34 |
| depth 4–5 km (% of sea) | 34.63 | 34.57 |
| depth 5–6 km (% of sea) | 25.09 | 24.79 |
| provinces / halves / conjugates | – | 7 / 7 / 0 |
| largest step at a changed node (m/km) | 151 | 257 |

Twenty seeds, minimum / median / maximum, before → after:

| measure | before | after |
|---|---|---|
| raised by more than 100 m (M km²) | 3.56 / 3.86 / 4.54 | 3.37 / 4.23 / 5.97 |
| shallower than 200 m, added (M km²) | 0 / 0.005 / 0.068 | 0 / 0.009 / 0.087 |
| S1 (%) | 5.795 / 5.796 / 5.801 | 5.795 / 5.796 / 5.804 |
| FS1 (%) | 3.34 / 3.58 / 3.73 | 3.38 / 3.62 / 3.84 |
| FS2 (%) | 30.61 / 30.88 / 30.98 | 30.24 / 30.82 / 31.32 |
| far sea (M km²) | 274.95 / 275.71 / 276.03 | 274.31 / 275.42 / 276.03 |
| depth 4–5 km (%) | 34.40 / 34.57 / 34.87 | 34.17 / 34.44 / 34.91 |
| depth 5–6 km (%) | 24.92 / 25.13 / 25.23 | 24.60 / 25.09 / 25.38 |
| provinces | – | 7 / 7 / 8 |
| halves | – | 7 / 7 / 8 |
| conjugates | – | 0 / 0 / 0 |
| lift within 200 km of a coast (% of the lift) | 0 / 0.003 / 4.9 | 0 / 0 / 2.5 |

- **Gates.** S1 stays at 5.795 to 5.804 (5.795 without plateaus): the shallow area
  added is 0.087 M km² at most. FS1 rises 0.04 at the median (3.58 to 3.62) and stays
  far under its band. FS2 (median 30.82) and the 5–6 km share fall a little; FS2 stays
  above its band's top of 30.32 at the median.
- **Shape pooled over 20 seeds:** radius 437 km, top 2,734 m, rise 2,473 m, flank 87 km,
  solidity 0.73, top relief 1,270 m, against Earth's 428, 2,900, 2,400, 91, 0.54 and
  1,600: radius within 15 %, top within 200 m. Solidity and top relief stay off Earth's
  medians.
- **Steps.** The largest step at a changed node is 131 to 401 m/km per seed (the world's
  own 257), maximum 401 on seed 10, a node lifted 1 m beside the floor's own step; the
  bound of 412 holds. The step beside a coast is up to 221 m/km (before 353).
- **Time.** `ocean_floor` at 3.2M nodes 47.3 → 47.0 s (the plateaus 1.30 → 1.12 s); at
  200k nodes 6.87 → 6.66 s (0.22 → 0.06 s).
- **Checks.** The covering files (slow ones included) pass 319 tests with one expected
  failure, after two re-pinned digests (the sea-floor build, 7 provinces, 7 halves, no
  conjugate, 106 nodes lifted; the landform example, 1 province, 1 half, 434 nodes). The
  fast tier passes 1,328. `ruff` and `pyright` are clean.

Before the fade the same evidence gave a largest step of up to 2,144 m/km (seed 10; 626
at most for v62) and 435 m/km on the world's own seed.

## Two faults found on the measured world

1. **Cliffs at frame seams.** Seventeen of the 18 steepest steps in six seeds were a node
   lifted 2 to 3.4 km beside one lifted 0, of the same pair, with `across_m` changing sign
   between neighbours far from the axis (for example +1,141 and −1,105 km). A half's clip
   `across_m * side >= 0` assumes the sign changes only at the axis; where a pair's two
   flanks meet it cut a wall. The test world had no such seam. **Settled** by the fade
   (the rule above): a half fades out over at least 100 km towards the other side's nodes.
   The largest step fell from up to 2,144 m/km to 131 to 401 m/km, and two tests keep it.
2. **Conjugates almost never kept.** Of 43 provinces two would keep one (other pair 33,
   same side 34 of the reasons). Over 1,000 km of the rotation about the frame's pole,
   `across_m` changes only 12 to 75 % of the distance. A walk along the flow line to the
   axis crossing, uncapped, over 150 provinces of the own seed and 20 seeds: 116 walks
   leave the pair first (at 25 to 5,575 km, median about 1,800; 54 % before travelling the
   gap) and 34 cross. Of the 34, 19 cross at the true axis (|across| 0 to 37 km at the
   crossing) and all fail the mirror: the pair's other side runs only 50 to 175 km along
   the flow past the axis before another pair begins. The other 15 are seams. The 9
   mirrors that pass (7 with a conjugate drawn) all cross a seam, not the axis: false
   conjugates. **Settled** by the walk with the seam rule (a sign change is the axis only
   within twice the transform offset and one step, else no conjugate), with two tests: a
   seam gives none, and on a hand-built oblique axis conjugates stand on the same parallel,
   on the other side. Crossing distances were 238 to 3,363 km, so the walk's cap of
   6,000 km changes nothing here. The cause of the thin second flank is the next section.

## The frame defect

In `plate_sea_floor_age_myr` (`pipeline/planet_sea_floor.py`) ridge nodes are meant to
lie on one plate of each opening boundary. The test `across_m >= 0` also takes the other
plate's boundary nodes, whose distance is −0.0 (`planet_tectonics.py` gives `-distance`
on the plate that is not the foreland, and −0.0 passes `>= 0`). Measured:

- 12,204 ridge nodes; 90 % have `boundary_m == 0`; `across_m` there is +0.0 on 5,522,
  −0.0 on 5,486 and above 0 on only 1,196. 31 of 32 opening boundaries hold ridge nodes
  on both plates (the minor plate's share, median 0.45).
- The pair is ordered (`near * 64 + far`), so the two flanks of one ridge get reversed
  pair numbers, each with a positive side. Across the 22,061 ridge-boundary edges the
  neighbour's pair is the reversed number on 99.0 % and the same on 0.6 %; both sides
  are +1 on 99.4 %.
- Over sea more than 80 km from land the side is +1 on 87.8 % of the area, `across_m` is
  below 0 on 13.5 % (12.1 % beyond the transform offset: seams).
- Along the flow line, ridge length whose two flanks both pass 500 km in the frame is
  1.9 % (200 km: 3.4 %; the narrower flank's median 0 km, 90th percentile 86 km). With an
  unordered pair number (min · 64 + max, the side by plate = min) it would be 46.6 % (the
  narrower flank's median 467 km, 90th percentile 1,457 km).
- Of the 19 true-axis crossings the pair changes 75 to 200 km past the axis; 18 go to the
  reversed number, whose ridge nodes lie 0 to 16 km away (the far plate's own boundary
  nodes), and the 19th to another opening boundary of the same plate.

The fabric, the ages and the fracture zones read the same frame, so the fix is a change of
its own with its own evidence: it is the next open item, not accepted. The plateaus read
the frame as it is, and are valid in it (each half stays on its own side); only the
conjugates wait on it.

## Not determined and open

- **The frame's fix** (above), and with it whether the 70 % of provinces that try a
  conjugate keep one. Measured: none are kept now; inferred: with one pair per boundary the
  second flank would be wide enough in about half of the ridge's length.
- **Solidity.** The outline fills 0.73 of its convex hull against Earth's median 0.54;
  none of 14 variants moved it. A different outline rule would be needed; not tried.
- **Top relief** is 1,270 m against Earth's 1,600 m at the chosen relief, 600 m.
- **Mesh dependence** that remains: a draw at a gate's edge can flip (that province
  and the count's last one), and a conjugate whose centre's nearest node lies in another
  transform segment moves by up to about 200 km.
- **The rest of package 3:** hotspot tracks with head plateaus, continental fragments and
  arcs; the rule's effect on a 3.2M build of v63 (the evidence is recombined).

## The far sea's difference, explained

The far sea counts sea at least 200 km from land or from sea shallower than 200 m. The
volcanism stage runs after the sea floor and adds, on the main build, 1,716 islands above
sea level and 2,297 submerged tops shallower than 200 m. Put into the recombined floor,
they take its 275.82 M km² to the build's 264.28 exactly. Islands alone take 266.70
(−9.1), the tops alone 269.36 (−6.5); the two overlap. Only 28,452 sea nodes differ by
more than 1 m between the build's floor and the recombined one (the volcanism stage's),
and the recombined figure is equal to the v56 ground's (same land); S1, FS1 and FS2 on
the recombined floor with all of them: 5.892, 3.324 and 31.134. So figures before and after a
change to the sea floor are read on the recombined floor, the floor before volcanism, and
the build's own far sea is smaller by what volcanism cuts out.

## Reproduce

From the repository root; `P` is `.venv/Scripts/python.exe`, `S` is
`artifacts/research-notes/sea-port-2026-12-03`, the planet's ground is
`artifacts/aethelara/planet-3200k-v62`, and every run goes through the guard
(`P tools/heavy.py --timeout T --memory M -- P script ...`). The before is a frozen copy
of the commit before the change (`git archive HEAD | tar -x -C <scratch>/repo`, with
`PYTHONPATH` as a `C:/` path to its `src`).

~~~text
# Earth's basis and shape: the 3.6M Earth mesh
$P $S/p3f_earth.py                                 # -> p3f-earth.json
# The fit: p3f-prep.npz is made from the v62 ground (300 MB); 7 variants 1.2 min, 1.2 GiB
$P $S/p3f_fit.py fit NAME ...                      # rounds one and two, --timeout 6 --memory 3
# The far sea's difference: 1.3 min, 4.2 GiB
$P $S/p3f_farsea.py artifacts/aethelara/planet-3200k-v62
# The evidence, before (frozen copy) and after (the tree): 3.4 min, 4.2 GiB each, 5 GiB
$P $S/p3g_evidence.py run artifacts/aethelara/planet-3200k-v62 before
$P $S/p3g_evidence.py run artifacts/aethelara/planet-3200k-v62 after
$P $S/p3g_evidence.py time artifacts/aethelara/planet-3200k-v62   # the stage's time
# The faults and the frame: the walks, the steps, the flanks
$P $S/p3g_diag.py                                  # cliffs and conjugates
$P $S/p3h_steps.py                                 # largest step at a changed node
$P $S/p3h_walk.py                                  # the uncapped walks
$P $S/p3i_flank.py                                 # the frame's flanks, 25 s, 3.2 GiB
~~~

The covering files (`tests/test_planet.py`, the `test_planet_sea_*.py` files including
`test_planet_sea_plateaus.py`, rivers, regional, drawn lakes and ranges) take about 12
minutes and 2.8 GiB with the slow tests; the fast tier takes 4.8 minutes and 2.05 GiB.
The sheets that show the provinces are private to the machine and are not part of the
results.
