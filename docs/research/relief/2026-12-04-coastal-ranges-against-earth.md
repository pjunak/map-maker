# Coastal ranges against Earth

2026-12-04. Question: with margin ranges on a smoothed coast (`L3m`) as the base, what
would still lift the planet's high ground? The analyses continue the
[high-ground report](2026-12-03-where-high-ground-is-lost.md#follow-up-what-a-drawn-coast-can-meet-and-margin-ranges-on-a-smooth-arc)
and are the steps L6 to L9 of the high-ground line in the plan's
[missing mechanisms](../../strategy/README.md#now-the-gates-missing-mechanisms):

- **L6:** why the smaller of the two large landmasses stands lower, how much the basin fill
  costs range continuity, and whether one authored province smooths the uplift of all land.
- **L7:** the margin range as one crest at a set distance inland, and a late lift tied to
  the ranges.
- **L8:** how far inland Earth's coastal ranges crest.
- **L9:** the crest in Earth's distance, width and height.

Measured on one drawn world built with two seeds, 20261006 ("main") and 1337, at 200,000 nodes
(both seeds) and in the forcing of the kept 3.2M builds of relief v56 (the 800k grounds
for the basin fill); Earth on its 225k mesh for the gates and on its 3.6M mesh for the
coastal ranges. No images were made. The scripts, logs and the four working notes are in
the ignored folder `artifacts/research-notes/high-ground-2026-12-03/` (`H` below).
Gates are named as in the earlier report: R4 flat land, R7 rough land, R8 rough land
below 500 m, R9 broad high ground, R10 the coastal belt, R11 range continuity at 400 km.

## Outcome

1. **The smaller landmass stands lower for two reasons, one per seed.** On main the late
   swell pulse, a noise field of about 3,000 km wavelength, falls on the larger
   landmass's belts (68 against 14 m/Myr) and all the imbalance arises in the last fifth
   of the history; another realisation of the field reverses it (5.4 against 6.0 % above
   1.5 km). On 1337 the smaller landmass's belts are two-thirds margin ranges 171 km from
   the coast, which stand at half the height per uplift of interior orogens (983 against
   1,792 m where uplift exceeds 400 m/Myr).
2. **The basin fill costs 0.6 (main) and 0.8 (1337) points of R11 at 400 km.** It is not
   what holds continuity down.
3. **The authored-province smoothing was a defect.** One authored province smoothed the
   uplift of all land, at any distance from it, by a different amount on each mesh.
   Fixed in relief `sphere-mesh-stream-power-v60`.
4. **A crest at a set distance inland passes the gate at 284 and 396 km and fails on
   main at 171 km, but Earth's first crest behind a trench coast stands at 138 km.**
   Earth's leading margins crest about 150 km inland.
5. **The crest in Earth's shape does not pass R11 on main** (40.9 against 42.9; 1337
   reaches 42.9) and behaves like the 171 km crest. Its remaining miss has a cause the
   crest's shape does not touch: coastal ranges lose continuity where the leading-edge
   gate ends.
6. **The late lift tied to ranges fails alone** and lowers broad high ground.

**Decisions** taken on these results:

- **The authored-province smoothing is fixed** (relief v60, commit `c067ed2`). A province
  now changes the forcing only across its own transition; land beyond keeps the
  procedural forcing exactly. The rule is in
  [authored world geology](../../world-geology.md#values-and-overlap-rules). Reason: the
  defect was a direct computation (step 3 below), not a trade against a gate.
- **The crest is not moved inland to pass the gate.** The distance and width stay
  Earth's. Reason: 284 km lies at Earth's 75th to 90th percentile and 396 km beyond its
  90th (L8); the gain came from moving margin volume into the reach of the interior
  belts' continuity, not from making coastal ranges continuous.
- **L7's "half-widths of 160 to 230 km" were the profile's parameter,** not the
  half-width at half height (100 to 144 km), which compares with Earth's 95 km.
- **The late lift tied to ranges is held.** Alone it fails and lowers R9 by 1 to 5
  points. A next version would keep part of the pulse on the uplands between belts.
- **The crest in Earth's shape lands with `L3m`'s parts as one product change,** though
  on main its continuity at 400 km stays below Earth's. Reason: against today's product
  land above 1, 1.5 and 2 km, R8, R10 and R11 move toward Earth on both seeds at 200k,
  rough lowland falls, and what remains has a named cause that the crest's shape does
  not touch. **The port is in progress and not committed; this is the next step, not the
  system's state.**
- **What remains, in order:** the length of leading stretches, then the crest's height.
  An analysis of Earth's and the planet's stretch lengths is running and is the next
  analysis.

## Method

Every run went through `tools/heavy.py`; the largest peak was under 7 GiB (the 3.2M
forcing), the 200k builds under 1 GiB.

- **Landmass analyses (L6 step 1).** `l5_land.py` on the 200k snapshots and on the kept
  3.2M builds: uplift by kind per landmass, coast distance of belts, erodibility, runoff,
  flow length, heights at fixed steps. Two patches on the product forcing in 200k builds:
  `swell2` (the late pulse from another realisation of the swell field, a diagnostic) and
  `arccore` (a hard crystalline core for margin ranges, a rule).
- **Basin fill (L6 step 2).** R11 scored on the eroded and on the filled ground of the
  kept 800k grounds (no 3.2M ground is kept).
- **Province smoothing (L6 step 3).** The all-land smoothing of the product forcing,
  applied alone to the procedural steady uplift with half-widths of 25, 100 and 250 km
  (median transitions of 50, 200 and 500 km), no erosion. "Far" is land more than
  1,400 km from a 400 km disc standing for the province (94 % of land).
- **Crests (L7, L9).** A crest is drawn on a smoothed coast (`l3lib.crest_margins`,
  `l9lib.earth_crest`) in place of L3m's margin band, with the leading gate and an
  along-arc height. Scored first in the forcing at 3.2M without erosion (matched and
  top-15 % continuity at 200, 400 and 800 km, the strike split of coastal starts, the
  400 km continuity of coastal and interior starts), then in one 200k build per seed.
  L7's crests solve their half-width for the area of L3m's band and hold its volume;
  L9's holds the volume only. The late lift (`l7lib.late_lift`) replaces the pulse by one
  spread over the belts and their hinterland, held within a cap between landmasses.
- **Earth's coastal ranges (L8).** A great-circle ray inland from every coast node of
  Earth's 3.6M mesh (about 11.9 km spacing; landmasses of at least 1e5 km² and under half
  ice: 38,497 coasts), sampled every 12.5 km to 800 km with a disc mean of about 50 km. A
  range is a profile maximum above 1,500 m within 600 km; the first crest is the first
  such local maximum; half-width is taken at half the crest height. Leading margin: a
  trench below −6,000 m within 400 km offshore (2,736 coasts). The same measure ran on
  both planet builds (about 31,000 coasts each; leading coasts are the margin gate) and,
  at 200k, on the comparison runs.
- **Pass rule (L7).** A variant passes when land above 2 km gains, R8 does not rise, the
  landmass gap does not grow by more than 4 to 5 points (one swell realisation moves it
  by 4 to 5), and R11 at 400 km reaches Earth's 42.9.

## 1. Why the smaller landmass stands lower (L6)

Larger | smaller landmass (50.7 M and 28.9 M km² at 200k), 200k `base` snapshots:

| | main | 1337 |
|---|---|---|
| Land above 1.5 km, final (%) | 7.19 \| 2.74 | 6.82 \| 3.44 |
| Above 1.5 km at step 240, before the pulse window (%) | 2.84 \| 2.52 | 4.65 \| 3.02 |
| Pulse on the top-15 % belts (m/Myr) | **68.0 \| 14.2** | **36.2 \| 8.8** |
| Belt uplift by kind: active / margins / plateau / old (%) | 43 / 48 / 1 / 1 \| 50 / 37 / 0 / 5 | 58 / 17 / 9 / 13 \| **23 / 62** / 2 / 2 |
| Belt coast distance, median (km) | 176 \| 194 | **413 \| 167** |
| Belt erodibility (relative to the land median) | 1.93 \| 1.52 | 1.55 \| 1.91 |
| Flow length to the sea on belts (km) | 573 \| 724 | 895 \| 621 |
| Mean height where steady uplift > 400 m/Myr (m) | 1,556 \| 1,400 | **1,988 \| 1,018** |

The kept 3.2M builds agree (above 1.5 km: 5.74 against 2.31 % and 5.17 against 2.80 %;
pulse on belts 68.1 against 14.4 and 38.6 against 8.7 m/Myr; height where uplift exceeds
400 m/Myr 1,407 against 1,304 and 1,792 against 983 m). Runoff does not differ.

- **Main: the heights part only in the pulse window.** Through the steady history the
  two landmasses stand alike (2.84 against 2.52 % at step 240). The pulse covers 79 % of
  the larger landmass and 50 % of the smaller.
- **1337: the heights part in the steady history and again in the pulse window.** The
  smaller landmass's belts are 62 % margin ranges with short rivers (621 against
  895 km) and higher erodibility, and at equal uplift stand at half the height.

Two tests in 200k builds (above 1.5 km, larger | smaller landmass; R7, R8, R11 at 400 km):

| Run | > 1.5 km landmasses | R7 | R8 | R11 @400 |
|---|---|---|---|---|
| main base | 7.2 \| 2.7 | 29.4 | 9.7 | 35.2 |
| main swell2 | **5.4 \| 6.0** | 30.7 | 10.0 | 34.4 |
| main arccore | 8.3 \| 3.2 | 30.9 | 10.1 | 34.9 |
| 1337 base | 6.8 \| 3.4 | 29.5 | 9.8 | 38.4 |
| 1337 swell2 | 4.7 \| 3.3 | 28.2 | 9.2 | 38.0 |
| 1337 arccore | 7.1 \| 4.3 | 31.3 | 10.6 | 38.3 |

**Reading.** The pulse lands by chance on one landmass; with another realisation the
imbalance reverses on main and narrows from 3.4 to 1.4 points on 1337. No rule for the
swell follows: Earth's dynamic topography is uneven too, and the imbalance gate must be
read knowing that one realisation moves it by 4 to 5 points. The hard core for margin
ranges (`arccore`) tests the erodibility part of the second cause: it raises the smaller
landmass on 1337 from 3.4 to 4.3 %, but raises R7 by 1.5 and 1.8 and R8 by 0.4 and 0.8,
so it does not pass. What is left of the second cause is the coast distance itself, which
a crest farther inland addresses (section 4). Confidence: high for the pulse (the
reversal is decisive), medium for the margins.

## 2. Continuity before and after the basin fill (L6)

Kept 800k grounds, R11 on the eroded and the filled ground:

| | main eroded | main filled | 1337 eroded | 1337 filled |
|---|---|---|---|---|
| R11 at 200 / 400 / 800 km | 51.2 / **37.2** / 25.8 | 50.3 / **36.6** / 25.2 | 53.1 / **39.1** / 26.7 | 52.6 / **38.3** / 26.2 |
| Rough land below 500 m, R8 | 13.95 | 13.88 | 13.70 | 13.09 |

The fill costs 0.6 and 0.8 points at 400 km. On the eroded surface already, 14 % of
400 km steps end low on ground that becomes a held plain, and only 5 to 7 % on ground the
fill raises: the held-plain landings follow the layout (belts that end at flexural
basins), not the fill. The cost at 3.2M was not measured (no 3.2M ground is kept).

## 3. The authored-province smoothing (L6)

The owner's world has no authored province (`geology_sha256` is null on both v56
builds), so the kept builds never ran the step. What it would do once a province exists:
the all-land smoothing of `build_forcing` is linear, so outside a province's reach its
effect is smooth(U) − U whatever the province holds. Belt mean uplift (top 15 %,
m/Myr) after smoothing by median transition:

| Mesh, seed | none | 50 km | 200 km | 500 km |
|---|---|---|---|---|
| 3.2M main | 458 | 426 (−7 %) | 334 (−27 %) | 248 (−46 %) |
| 3.2M 1337 | 483 | 457 (−5 %) | 371 (−23 %) | 286 (−41 %) |
| 200k main | 474 | 474 (0 %, 0 steps) | 376 (−21 %) | 272 (−42 %) |

At 3.2M the far belts changed by more than 5 % are 51 to 54 % at 50 km, 92 to 93 % at
200 km and 97 % at 500 km. With the default 50 km transition the same inputs give different belts by
mesh (5 to 7 % off at 3.2M, none at 200k), and the cap of 400 steps makes the reach
mesh-dependent again at the widest transitions. The forcing's own R11 rises with
smoothing, but the belts' uplift, hence high ground, falls. The rule that replaced it
blends each province across its own transition with a distance-to-edge smoothstep, so
the reach is in kilometres, not diffusion steps. Confidence: high (a direct computation).

## 4. The margin range as one crest at a set distance (L7)

The solved crest sits at 171, 284 or 396 km from the smoothed coast (171 km is the belts'
median coast distance; 396 km is 171 plus the 225 km by which interior orogens' rivers
outrun the margins'; 284 is midway). Forcing at 3.2M, matched continuity at 400 km and the
400 km continuity of coastal starts (main | 1337):

| variant | matched @400 | top 15 % @400 | coastal @400 |
|---|---|---|---|
| L3m | 48.6 \| 47.4 | 34.0 \| 35.5 | 37.8 \| 34.8 |
| crest 171 km | 49.1 \| 48.1 | 35.8 \| 37.5 | 38.6 \| 36.0 |
| crest 284 km | 51.1 \| 49.6 | 39.5 \| 40.5 | 41.5 \| 37.8 |
| crest 396 km | 53.0 \| 51.0 | 42.6 \| 43.8 | 42.6 \| 36.8 |

200k builds, final surface (Earth on its 225k mesh); gap is the larger landmass minus
the smaller above 1.5 km:

| run | > 2 km | R8 | R9 | R10 | R11 @400 | gap |
|---|---|---|---|---|---|---|
| Earth 225k | 5.5 | 5.3 | 11.7 | 26.3 | 42.9 | −0.4 |
| main L3m | 2.7 | 8.6 | 12.5 | 12.4 | 38.7 | 5.6 |
| main crest 171 km | 3.1 | 8.2 | 11.9 | 13.9 | **40.8** | 5.3 |
| main crest 284 km | 3.9 | 7.9 | 11.2 | 19.1 | 44.9 | 5.7 |
| main crest 396 km | 4.5 | 7.2 | 11.2 | 19.8 | 47.1 | 6.0 |
| 1337 L3m | 3.0 | 9.5 | 6.9 | 15.4 | 41.3 | 1.4 |
| 1337 crest 171 km | 3.1 | 9.2 | 6.7 | 19.4 | 43.1 | 1.4 |
| 1337 crest 284 km | 3.9 | 8.8 | 6.2 | 24.8 | 45.6 | −0.3 |
| 1337 crest 396 km | 4.4 | 8.6 | 5.6 | 24.9 | 47.0 | −0.6 |

Against the pass rule the crests at 284 and 396 km pass on both seeds; at 171 km it
fails on main's R11. The crests lift the smaller landmass more, which reverses 1337's gap,
as L6's second cause says. R10 nearly doubles because the uplift moved inland leaves the
25 to 100 km coastal belt flat. The solved half-widths were 160 to 230 km, the profile's
parameter; at half height the crests are 100 to 144 km wide (section 7). The strike split
hardly moves (75 to 77 % along the coast): the gain is coastal starts landing on the crest
more often, not turning.

**Late lift.** The pulse replaced by one spread over belts and their hinterland, held
within a cap of 1.5 between landmasses (the cap is not a measured figure; the uncapped
ratio was 1.86 and 2.16, and equal means gave nearly the same figures). Main | 1337:

| run | > 1 km | > 2 km | R9 | R10 | gap |
|---|---|---|---|---|---|
| base | 18.0 \| 12.6 | 1.9 \| 2.4 | 13.2 \| 6.9 | 12.3 \| 15.0 | 4.5 \| 3.4 |
| base + lift | 13.8 \| 11.2 | 2.1 \| 2.4 | 8.1 \| 5.1 | 6.3 \| 10.1 | 1.8 \| 2.3 |
| crest 396 km | 20.4 \| 14.8 | 4.5 \| 4.4 | 11.2 \| 5.6 | 19.8 \| 24.9 | 6.0 \| −0.6 |
| crest 396 km + lift | 17.4 \| 14.1 | 5.5 \| 4.8 | 6.4 \| 4.2 | 18.3 \| 19.0 | 4.2 \| −1.8 |

Alone the lift fails on 1337 (land above 2 km 2.4 against 2.4). With the crest it passes
every term and brings land above 2 km (5.5 | 4.8) and R8 (4.9 | 6.0) to Earth's 5.5 and 5.3,
but it takes broad high ground (R9 6.4 | 4.2 against Earth's 11.7), land above 1 km and
the flat coastal belt away: without it the pulse lifts wide old surfaces between the
belts into flat uplands, tied to the ranges it concentrates on belts already high.

The 3.2M R11 predicted for the 396 km crest was 46 to 48 (main) and 46 to 47.5 (1337),
against 39.9 and 41.0 for L3m, by a linear transfer from the 200k gains (R11 rose 1.4 to
1.8 times the forcing's matched gain); for 284 km, 43 to 44.5 and 44 to 45. Not built.

## 5. How far inland Earth's coastal ranges crest (L8)

Percentiles p10/25/50/75/90 of the first crest's distance from the coast (km):

| set | coasts | first crest | highest crest | crest height, median (m) | half-width at half height |
|---|---|---|---|---|---|
| all (landmasses ≥ 1e5 km²) | 38,497 | 62/125/200/300/462 | 88/150/238/406/550 | 2,102 | 44/62/100/181/256 |
| **trench coasts** | 2,736 | 62/100/**138**/175/212 | 75/112/**150**/188/300 | 3,838 | 38/69/**95**/162/219 |
| Andes, Pacific side | 1,411 | 100/138/162/200/225 | 112/138/175/225/375 | 3,802 | 56/69/100/156/212 |
| North American Cordillera | 1,054 | 150/212/275/388/498 | 188/262/388/531/600 | 1,844 | 75/150/200/262/319 |
| the planet, leading coasts, main | 7,892 | 112/138/162/262/450 | 112/138/162/300/488 | 1,790 | 44/62/81/131/212 |
| the planet, leading coasts, 1337 | 6,440 | 100/138/188/375/588 | 100/138/212/438/600 | 1,736 | 44/56/69/100/152 |

- Earth's leading margins crest about 150 km inland, with an along-coast spread of about
  100 to 200 km (p25 to p75). The range is asymmetric: about 69 km seaward and 119 km
  inland at half height. A wider box (adding the North American Cordillera, Central
  America and southern Alaska) gives a first crest of 112/150/200/272/388 on land at least
  800 km wide; the Cordillera alone is the far case (275 km), where the highest crest is
  interior ranges behind a low basin.
- Width matters only for narrow land: under about 400 km wide the crest stands near the
  middle, at 43 to 45 % of the width (about 60 km in for land under 200 km); on trench
  coasts it stays at 75 to 150 km whatever the width. A rule fits: d = min(D, 0.45 W)
  with D about 150 km.
- The planet's leading crests already stand where Earth's do (median 160 to 190 km
  against 140 to 200 km). What they lack is height and number: ranges above 1,500 m on
  13.5 and 13.8 % of leading coasts against 28 % of Earth's trench coasts, with median
  crest heights of 1,790 and 1,736 m against 3,838 m. They are not too close to the coast.

A crest at 396 km would move them past almost all of Earth's leading margins; 284 km is
defensible only as the Cordillera's case. Passive escarpments are plateau edges, not
ranges (the Great Escarpment: crest at 250 km, no inland fall in 90 % of profiles).

## 6. The crest in Earth's distance, width and height (L9)

Distance d = min(D, 0.45 W) with D drawn from a noise field mapped to a normal of mean
150 km and sd 74 km (p10/p90 55/245 km), floored at 40 km; half-width at half height
69 km seaward and 119 km inland; height along the arc, the leading gate and the coastal
fade as in L7; amplitude from the land-mean volume of L3m's band, area not matched
(`L3me`). The width limit binds on 6 to 8 % of leading land.

The crest's uplift at 200k, and at 3.2M:

| | main | 1337 |
|---|---|---|
| peak at 200k (mm/yr), L3m's band 1.00, active belts' cores 0.94 \| 1.05 | 1.05 | 1.16 |
| peak at 3.2M (mm/yr) | 1.23 | 1.31 |

**Holding the volume does not raise the crest.** L3m's band is already about as wide as
Earth's crest (69 plus 119 km at half height, 110 plus 190 km at the foot), so the same
volume gives a peak only 5 to 16 % higher at 200k and 23 to 31 % at 3.2M. The premise that
a narrower crest would be higher holds against L7's crests, not against the band.

Forcing at 3.2M (main | 1337):

| variant | matched @400 | top 15 % @400 | coastal @400 | interior @400 |
|---|---|---|---|---|
| L3m | 48.6 \| 47.4 | 34.0 \| 35.5 | 37.8 \| 34.8 | 61.3 \| 59.6 |
| crest 171 km | 49.1 \| 48.1 | 35.8 \| 37.5 | 38.6 \| 36.0 | 61.1 \| 59.4 |
| **L3me** | 49.8 \| 48.3 | 35.4 \| 37.4 | 39.8 \| 36.1 | 61.0 \| 59.2 |
| crest on every coast (diagnostic) | 51.2 \| 48.5 | 33.9 \| 31.7 | 47.1 \| 42.7 | 58.1 \| 58.2 |

The asymmetric form (69 and 119 km) does slightly better than a symmetric 95 km one
(matched @400 49.8 against 49.3 on main) and costs nothing, so it stays. The 200k forcing
gain (+0.8 | +0.9 matched @400) equals the 3.2M gain (+1.2 | +0.9), so 200k is not too
coarse to judge the narrow shape.

**Where the continuity is lost.** Two diagnostics, not candidates. Without the along-arc
height noise every figure is the same to 0.1. With a crest on every coast, coastal starts
at 400 km rise from 39.8 and 36.1 to 47.1 and 42.7 (93 and 91 % run along the coast), still
below the interior's 58 to 61, and the volume spread over every coast is too low to stand
out (top 15 % at 400 km falls). So coastal ranges lose continuity where the leading-edge
gate ends: leading stretches are shorter than the 400 km lag often enough to cap coastal
starts near 36 to 40 %, whatever the crest's distance, width or height noise.

200k builds, final surface (main | 1337):

| run | > 1 km | > 1.5 | > 2 km | R7 | R8 | R9 | R10 | R11 @400 | gap |
|---|---|---|---|---|---|---|---|---|---|
| Earth 225k | 19.8 | 9.3 | 5.5 | 23.1 | 5.3 | 11.7 | 26.3 | 42.9 | −0.4 |
| base, main | 18.0 | 4.6 | 1.9 | 29.4 | 9.7 | 13.2 | 12.3 | 35.2 | 4.5 |
| L3m, main | 19.6 | 6.1 | 2.7 | 29.2 | 8.6 | 12.5 | 12.4 | 38.7 | 5.6 |
| **L3me**, main | 19.2 | 6.5 | 3.3 | 28.4 | 8.3 | 11.4 | 15.3 | **40.9** | 5.9 |
| base, 1337 | 12.6 | 5.0 | 2.4 | 29.5 | 9.8 | 6.9 | 15.0 | 38.4 | 3.4 |
| L3m, 1337 | 13.9 | 5.8 | 3.0 | 30.5 | 9.5 | 6.9 | 15.4 | 41.3 | 1.4 |
| **L3me**, 1337 | 14.3 | 6.3 | 3.2 | 30.3 | 9.3 | 6.6 | 19.8 | **42.9** | 1.6 |

Against L3m the crest passes three terms on both seeds: land above 2 km gains (2.7 to 3.3,
3.0 to 3.2), R8 does not rise (8.6 to 8.3, 9.5 to 9.3), and the gap grows by 0.3 and 0.2.
R11 at 400 km is 40.9 on main (not passing) and exactly 42.9 on 1337. Against `base`,
the product today, land above 1, 1.5 and 2 km, R8, R10 and R11 at all three lags move
toward Earth on both seeds. R7 and R9 are mixed: R7 falls on main (29.4 to 28.4) and
rises on 1337 (29.5 to 30.3); R9 moves toward Earth on main (13.2 to 11.4, Earth 11.7) and
away on 1337 (6.9 to 6.6). The predicted 3.2M R11 at 400 km is about 41.6 to 42.1 (main)
and 42.3 to 42.6 (1337) by the same transfer, at the lower edge of the 3.2M band
(42.0 to 57.5) and below 42.9.

L8's measure on the leading coasts of these runs at 200k (main | 1337):

| | share of leading coasts with a range above 1.5 km | first crest median (km) | crest height median (m) |
|---|---|---|---|
| Earth, trench coasts | 28 % | 138 | 3,838 |
| base | 15.7 \| 14.6 % | 125 \| 125 | 1,670 \| 1,769 |
| L3m | 27.4 \| 24.1 % | 138 \| 138 | 1,895 \| 1,961 |
| L3me | 33.9 \| 35.1 % | 175 \| 188 | 2,121 \| 1,955 |

The base at 200k agrees with the 3.2M figures of section 5 (share 15.7 and 14.6 against
13.5 and 13.8 %), so the measure serves for comparisons between variants. The measured
first crest (175 and 188 km) lies further in than the forcing's d (median 143 and 141 km):
erosion wears the seaward flank faster. The eroded half-widths are Earth's or narrower
(69 to 94 km). What stays far from Earth is the crest's height (about 2 km against
3.8 km) and the number of leading coasts with a range (34 to 35 % against 28 %).

## 7. Found while reading

- **L7's "half-widths of 160 to 230 km" are `ridge_profile`'s half-width parameter,
  not the half-width at half height.** The profile falls to half at 0.625 of its
  parameter, so L7's crests were 100 to 144 km at half height, against Earth's 95 km (p75
  162). L8 compared them with Earth's half-height figure as if alike. They were not as
  broad as L8 says; what differs from Earth is height: the volume was spread over
  2 × 284 to 396 km of distance, not over width.
- The brief of L9 assumed that holding the volume makes a narrower crest higher; it does
  against L7's crests, not against L3m's band.
- The brief of L6 took the kept grounds for 3.2M builds and the province smoothing for
  one acting on the owner's world; the grounds are 800k and the world has no province.

## Not determined

- **The length of leading stretches.** Whether Earth's and the planet's stretch lengths
  differ, and what lengthening the gate along the coast beyond 500 km does to coastal
  continuity. An analysis of Earth's and the planet's stretch lengths is the next one;
  the gate smoothed or held further along the coast is untested.
- **The crest's height.** About 2 km against 3.8 km, with ranges on more leading coasts
  than Earth has (34 to 35 % against 28 %); more volume would raise it, and the gates are
  not to be tuned to it.
- **The late lift with part of the pulse on the uplands between belts**, which would keep
  R9 and land above 1 km while the belts gain. The landmass cap of 1.5 is not measured.
- **The imbalance's spread:** one alternate swell realisation per seed.
- **The basin fill's cost at 3.2M,** and why land above 1.5 km stands 0.16 to 0.24 points
  lower on the filled ground than on the eroded.
- **R11 at 3.2M for any crest:** predicted from the forcing, not built. Narrow landmasses
  (under 2 × 396 km wide) get no crest at 396 km; not measured per landmass.
- **Earth's coastal ranges:** the trench test misses Cascadia and Mexico north of the
  Middle America Trench; straight rays cross bays; no along-coast correlation length was
  measured, only the spread.
- **`L3menw`** (no width limit) was not run; the limit binds on 6 to 8 % of leading land.

## Reproduce

From the repository root, `H=artifacts/research-notes/high-ground-2026-12-03`, each run
through `.venv/Scripts/python.exe tools/heavy.py --timeout T --memory G -- …`. Times
and memory as the working notes give them.

- **L6.** Landmasses: `$H/l5_land.py artifacts/aethelara/planet-3200k-v56-rift
  artifacts/aethelara/planet-3200k-v56-rift-s1337` (1.3 min, 4.2 GiB) and
  `$H/l5_land.py snap $H/l5snap-<seed>-base.npz …` (0.1 min, 0.7 GiB); tables with
  `$H/l6_landtab.py`. Tests: `bash $H/l6_pair.sh base arccore|swell2` (`--timeout 6
  --memory 4`, 1.9 min, 1 GiB), then `$H/l5_snapcmp.py`. Basin fill: `$H/l6_fill.py
  b7074a58 45a1374c` (0.1 min, 1.2 GiB). Smoothing: `$H/l6_smooth.py snap
  $H/l5snap-20261006-base.npz $H/l5snap-1337-base.npz` (0.1 min) and `$H/l6_smooth.py` on
  the two 3.2M builds (`--timeout 8 --memory 10`, 2.4 min, 4.1 GiB), printed by
  `$H/l6_smoothtab.py`.
- **L7.** Forcing at 3.2M: `bash $H/l7_force.sh L3m L3mc171 L3mc284 L3mc396` (guarded
  inside, `--timeout 12 --memory 7`; 3.6 min per build, 4.42 GiB). 200k pairs: `bash
  $H/l7_pairs.sh L3mc171:none L3mc284:none L3mc396:none base:lift base:lift1
  L3mc396:lift L3mc284:lift` (`--timeout 6 --memory 4`; 2.0 min, 0.97 GiB). Table:
  `$H/l5_snapcmp.py` on the snapshots (0.4 min, 0.84 GiB).
- **L8.** `$H/l8_crest.py earth` (`--timeout 4 --memory 6`) and `$H/l8_crest.py` on each
  planet build (`--timeout 5 --memory 7`); 0.4 to 0.5 min each, 2.75 GiB (Earth) and
  3.24 GiB (each planet). Tables: `$H/l8_tables.py`. Earth's heights are
  `hypsometry/earth-3600000.npz` and the sea floor `continental-slope/earth-sea-3600000.npz`
  under `artifacts/research-notes/`.
- **L9.** 200k pairs: `bash $H/l7_pairs.sh L3me:none` (2.2 min, 0.98 GiB; the build's own
  check needs about 6.8 GiB available). Forcing at 3.2M: `bash $H/l7_force.sh L3m
  L3mc171 L3me L3mes` (3.9 min per build, under 7 GiB) and the diagnostics `bash
  $H/l9_force.sh L3meflat L3megate` (2 min per build). Table: `$H/l5_snapcmp.py` on the
  base, L3m, L3mc171 and L3me snapshots of both seeds (0.1 min). L8's measure on the
  200k runs: `$H/l9_crest.py <npz…>` (0.2 min, 0.81 GiB).
