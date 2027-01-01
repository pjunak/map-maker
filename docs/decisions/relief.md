# Decisions: Land relief

How the planet's land gets its heights and shapes: what is used, what was rejected and why, and
what would reopen each question. The dated reports are in the [research
index](../research/relief/README.md), the accepted decisions in the [ADR
list](../adr/README.md#land-relief). R1 to R11 are the land gates of the
[scorecard](../../benchmarks/planet/README.md); "the first seed" is 20261006, the other 1337.

## What holds now

Relief is `sphere-mesh-stream-power-v73`. `world planet --relief` chooses where the shapes come
from:

- **`eroded`, the default.** Plates, belts, swells and basins give uplift and rock on the sphere
  mesh. 300 steps (30 Myr) of stream-power erosion shape the land
  ([D11](#d11--landlab-reference-implicit-stream-power-conservative-hillslope-transport),
  [D23](#d23--plate-tectonics-in-house-kinematic-plates-gplates-pygplatesgplately-worldengineplatec)).
  Basins are then filled to graded plains with fans and deltas.
- **`stitched`, opt-in** (`earth-patches-v3`). The same history runs, but only its heights spread
  over 200 km are kept. The shapes within them are patches of Earth's land
  ([D36](#d36--shapes-of-planet-relief-patches-of-earth-over-the-erosions-broad-heights-erosion-alone-a-learned-generator)).
  Regional levels 1 and 2 read the same places on Earth finer. `stitched` is meant to become the
  only relief. It waits for a way to hand over the 205 MB data file of the regional levels, which
  Git does not carry.

Both then get climate, volcanoes, lakes, ice and the sea floor.

**Gates.** The drawn world at 3.2M nodes. Eroded relief was last scored at v70; since then only
volcanoes changed its land (ADR-0196). Stitched relief was scored at v73.

| Gate | Earth | Band | Eroded, first / 1337 | Stitched, first / 1337 |
|---|---:|---|---|---|
| R1 median land height, m | 379 | 293–437 | **371** / 379 | **382** / 387 |
| R2 land above 1 km, % | 19.9 | 15.5–22.9 | **20.3** / 17.8 | **20.3** / 17.3 |
| R3a land above 1.5 km, % | 9.5 | 5.9–12.0 | 9.3 / 9.5 | 8.6 / 8.4 |
| R3b land above 2 km, % | 5.7 | 2.8–7.6 | 5.6 / 5.9 | 4.6 / 5.1 |
| R4 flat land, % | 26.0 | 22.3–30.6 | 25.8 / 25.4 | 25.6 / 25.2 |
| R5 slope p90 | 0.0224 | 0.0154–0.0274 | **0.0258** / 0.0269 | 0.0187 / 0.0181 |
| R6 steep ground, slope p90 | 0.0448 | 0.0397–0.0499 | 0.0386 / 0.0380 * | 0.0391 / 0.0391 * |
| R7 rough land, % | 36.9 | 25.4–44.3 | **41.6** / 43.3 | 35.7 / 35.0 |
| R8 rough land below 500 m, % | 11.0 | 7.2–13.7 | 14.1 / 14.9 * | 8.7 / 9.3 |
| R9 broad high ground, % | 8.0 | 4.8–9.8 | 7.8 / 4.8 | 8.8 / 6.5 |
| R10 flat coastal belt, % | 22.0 | 19.6–24.7 | 19.4 / 17.0 * | 29.6 / 27.4 * |
| R11 range continuity, % | 50.8 | 42.0–57.5 | 42.7 / 43.2 | 44.3 / 43.0 |

- **Bold fails, and only for one landmass.** Every gate figure of the whole planet is in its band.
  The first seed's largest landmass stands too high (median 638 m, 32 % above 1 km, against limits
  of 532 m and 25.2 %). Eroded, it also exceeds the limits of R5 and R7 by a hair (0.0304 against
  0.0300, 51.9 against 51.6 %); stitched, the second landmass just misses R2 (11.02 %, limit
  11.09). Seed 1337 fails no land gate.
- **A star is [accepted for now](#accepted-for-now):** out of its band, within its bound.
- **On Earth's own land as input,** which is to be read before the drawn world (eroded v70, 3.6M
  nodes), ground 20261006+1 passes every land gate. Ground 1337+3 misses R2 (14.3 %) and R9
  (4.3 %), see [one fine Earth ground](#one-fine-earth-ground-short-of-upland). No such reading of
  stitched relief is recorded.
- **By eye.** The owner told all 24 pictures of eroded relief (v68) from Earth: by long thin high
  strips at 4,000 km and by valleys without grain at 1,500 km. Stitching removes the comb of
  spurs. Language models as judges still found every stitched picture, but on inland views took 7
  of 12 pictures of Earth for generated ones too. No quiz has judged v73.

## D02 — spherical climate grid, projected process domains, cubed sphere/JIGSAW

**Used:** one mesh of the whole sphere for every planet process: jittered Fibonacci nodes joined
by a spherical Delaunay triangulation
([ADR-0085](../adr/0085-generate-planet-relief-on-a-sphere-mesh.md),
[report](../research/relief/2026-10-06-whole-planet-erosion-relief.md)). It has no pole, seam or
preferred direction. 200,000 nodes are about 50 km apart, 3.2M about 12 km.

**Rejected:** a flat grid in longitude and latitude (poles and seam); projected local domains,
which went with the local generator ([retired](retired.md)). A cubed sphere or JIGSAW mesh was
never needed or tried. **Reopens** if the mesh itself is shown to distort a result.

## D11 — Landlab reference, implicit stream power, conservative hillslope transport

**Used:** an implicit stream-power solver of our own (Numba kernels, `planet_evolution.py`).
Landlab served only as a reference for the retired local generator and is in no code.

Rates and shapes are fitted to Earth's land on the planet's own mesh, without Antarctica and
Greenland:

- **Erosion law.** K (A + A0)^m S (1 + (A + A0)^m S / 190), with m 0.45 and A0 40 km²: linear
  where channels are gentle, quadratic where they are steep. In 2,215 basins dated by 10Be the
  slope exponent is about 2. With an exponent of 1 throughout, fast ranges stood twice too steep
  and 1,585 cells rose over 6 km (Earth 24); with 2 throughout, gentle interiors stood twice too
  high. The threshold is on channel steepness: a threshold slope halved the contrast between
  headwaters and valley floors ([ADR-0141](../adr/0141-steep-channels-erode-faster-than-slope.md),
  [ADR-0145](../adr/0145-steep-channels-by-steepness-not-slope.md), [steep
  ground](../research/relief/2026-11-15-steep-ground.md)).
- **Same heights on any mesh.** Each edge erodes at (spacing / 12 km)^0.23 times its length,
  because coarse meshes cut off a river's bends and headwaters
  ([ADR-0140](../adr/0140-heights-follow-earths-land-without-ice-sheets.md), ADR-0145).
- **Base erodibility 2.9e-6.** A lower one reached Earth's share above 3 km, which is Tibet and
  the Altiplano, only by making fast belts steeper still
  ([hypsometry](../research/relief/2026-11-12-hypsometry.md)).
- **Runoff weighs as its fourth root.** Earth's channel steepness hardly follows runoff. Full
  weights moved the relief by 480 m at each climate pass, now 115 m
  ([ADR-0138](../adr/0138-erosion-weights-runoff-weakly.md)).
- **Glacial buzzsaw.** Erodibility grows above the snowline, up to five times, so peaks stay near
  it ([orogens](../research/relief/2026-10-08-orogens-glaciers-and-speed.md)).
- **Slow land.** Shields rise at 11 m/Myr and swells at 34. Swells rise 80 % in the last fifth of
  the run, so their tops stay flat, and stand above half their height on 27 % of every world's
  land ([ADR-0144](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md)). Plateaus rise
  steadily: raised late on hard basalt, one stood 9,216 m high
  ([report](../research/relief/2026-11-15-plateaus-on-hard-rock.md)).
- **Platform basins.** Where the swell field is lowest, old platforms sag 800 m and fill with
  sediment. Half of Earth's flat land lies on more than 1 km of sediment; flat land rose from 18.5
  to 27.3 %. Basins over all of the low field (47 % of the land) stood the land too low
  ([ADR-0146](../adr/0146-platforms-sag-into-broad-basins.md), [gentle
  ground](../research/relief/2026-11-16-gentle-ground.md)).
- **Plains** fall by the area they drain: 0.0011 × (A / 150 km²)^-0.6, no gentler than 0.00027,
  times a smooth factor from plain to plain. One gradient for all made 90 % of plain cells flat,
  where Earth's are half flat ([ADR-0148](../adr/0148-plains-carry-shallow-valleys.md), [lowland
  plains](../research/relief/2026-11-17-lowland-plains.md)).
- **A floor of 300 km²** on that area. Without it the plains copied the sizes of the mesh's cells.
  Of seven floors only this one passes on both of Earth's grounds
  ([plains](../research/relief/2026-12-15-plains.md)). It is not in the routed area.
- **Fans and deltas.** Plains rise in fans below their ranges, by Earth's median piedmont
  ([ADR-0143](../adr/0143-basin-plains-rise-in-fans-below-their-ranges.md)). Rivers draining 1,000
  km² or more build delta plains that grow with their basins; they made land within 25 km of the
  shore as flat as Earth's ([ADR-0150](../adr/0150-rivers-build-delta-plains.md), [coastal
  plains](../research/relief/2026-11-17-coastal-plains.md)).
- **Minor ranges, hills and active margins** open only in parts of the land, fitted to Earth's
  share of rough land ([ADR-0147](../adr/0147-plains-rise-inland-and-ranges-cluster.md),
  [mid-height land](../research/relief/2026-11-16-mid-height-land.md)).

On regional tiles land stands no steeper than 35° between nodes
([ADR-0114](../adr/0114-regional-hillslopes-at-a-threshold-slope.md)). Nonlinear hillslope
diffusion was not chosen: it needs explicit time steps at node spacing.

**The limit of the method.** The long erosion erases the structure it starts from, whatever it is:
Earth's own relief keeps its grain for five steps and has lost it after 100
([report](../research/relief/2026-12-29-relief-look-comes-from-the-long-erosion.md)). So better
uplift, rock or starting relief cannot give Earth's look; D36 takes the shapes from elsewhere.

**Reopens** with a law or a process that keeps structure through the run, or if `stitched` is
dropped.

## D12 — Fastscape Python, Fastscapelib C++/Python and Fortran variants

**Not used.** The in-house solver does the job with Numba and no compiled dependency ([comparison
of
2026-09-24](../research/relief/2026-09-24-landscape-evolution-models.md#alternatives-and-why-they-are-not-the-first-integration)).
No algorithm of the family was rejected. **Reopens** if a build must ship without Numba or the
solver lacks something these have. Check platforms and licences again then.

## D13 — analytical erosion, particle/grid erosion, HighMap and MultiScaleErosion

**Rejected after a trial: the analytic steady state** (Steer 2021; Tzathas et al. 2024). It was
three times faster, but rivers became regular herringbones with straight trunks (main stems over
500 km fell from 154 to 51), ranges smoothed away and single nodes rose to 59 km. The history of
steps carries information the steady state lacks ([rejected
trials](../research/relief/2026-10-08-orogens-glaciers-and-speed.md#rejected-trials)). An analytic
finish on the fine mesh after a history on the coarse one is untried.

**Not tried:** particles, grid transport, HighMap, MultiScaleErosion
([survey](../research/relief/2026-09-24-landscape-evolution-models.md)). **Reopens** on a measured
cost of fine builds.

## D14 — SPACE bedrock/mobile-cover erosion and deposition

**Not used: deposition during erosion.** Basins are filled after the run instead (D11). Three
trials of Yuan's per-node deposition term failed: one oscillated, one rebuilt wide massifs (land
above 3 km from 1.7 to 5.1 %), one raised every lowland (median height 487 to 996 m) and diverged
([rejected trials](../research/relief/2026-10-08-orogens-glaciers-and-speed.md#rejected-trials)).
SPACE was only imported, never run.

**What a next trial needs:** a scheme that takes what it deposits out of the flow downstream,
spreads it sideways on low slopes, and lets forelands and passive margins sink under it ([outside
view](../research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked), L2). It is the
one named mechanism for steep ground, rough lowland and the coastal belt together. **Reopens**
after the gates, or sooner if a gate fails for want of it.

## D16 — LateralEroder, Lithology, resistant layers and canyons

**Not used, never run.** Layers of hard rock and sideways erosion are candidates for canyons.
Great chasms are placed as wonders today ([wonder guide](../wonders.md)). **Reopens** when a map
needs canyons that erosion makes; compare layered with uniform rock
([review](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md)).

## D17 — karst/conduit graphs, MODFLOW-CFP, caves and collapse

**Deferred.** Karst needs soluble rock, losing streams, springs and storage, and a surface with
one height per point cannot hold a cave
([review](../research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md)).
**Reopens** with a concrete need for caves in the terrain itself.

## D18 — stochastic geomorphological transport, geotransport, CUDA backends

**Not tried.** Read in the sources only; conservation, repeatable results and Windows support are
open ([survey](../research/relief/2026-09-24-landscape-evolution-models.md)). **Reopens** on a
measured compute limit, with a CPU control first.

## D23 — Plate tectonics: in-house kinematic plates; GPlates, pyGPlates/GPlately, WorldEngine/platec

**Used:** 18 noise-warped plates, each turning about its own pole
([report](../research/relief/2026-10-08-plate-tectonics-and-sediment.md)). They never move the
drawn coast; they decide where the land rises and sinks. Reconstruction tools and free tectonics
are deferred: they need authored plate histories or would change the drawn geography.

What stands on the plates, each in Earth's measured size:

- **Belts** rise where plates close on land, at one height along strike. The closing rate is
  smoothed over 500 km along the boundary and is at least a quarter of the plates' relative speed.
  Noise in height, ends and segments broke ranges into pieces; erosion cuts passes by itself
  ([ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)).
- **Coastal ranges** are one crest about 150 km inland (Earth's median 138 km), 69 km wide to
  seaward and 119 km inland, along the coast smoothed over 150 km. The crest holds the uplift and
  the rock of the band it replaced; with its own weight in the rock it became softer and lost half
  its gain (ADR-0190,
  [report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md)).
- **Collision highlands** stand behind convergent stretches over 1,000 km long (at full weight
  from 1,400 km) with land on both sides, on the overriding plate. Closing rate times an age of 10
  to 50 Myr sets their width (190 to 1,400 km) and target height (2 to 4.6 km); they rise at 0.4
  mm/yr until they reach it
  ([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)). Only uplift capped
  by height holds a broad pedestal: inherited relief, slow steady uplift and a floor under erosion
  all wore down.
- **Old orogens** stand on the sutures of 30 older plates, rise at 0.02 of an active belt's rate
  over half-widths of 100 to 250 km, and are low and broad as the Urals or Appalachians are
  ([ADR-0155](../adr/0155-old-orogens-are-worn-low-and-broad.md)).
- **Minor belts** follow the sutures of 450 terranes. Zero lines of noise, used before, coil and
  close into rings ([ADR-0154](../adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md),
  [ranges as open arcs](../research/relief/2026-11-18-ranges-as-open-arcs.md)). Some are trains of
  folds 45 km apart that plunge out and step sideways; even folds looked like a washboard.
- **Rifts** are troughs in broad flanks, 0.4 mm/yr at the border faults and gone over 70 km, the
  lower flank at half that rate; twin shoulder ridges were replaced
  ([ADR-0156](../adr/0156-rift-flanks-are-broad-and-the-floor-steps.md)).
- **Flood basalts** are hard rock without uplift of their own, stripped where ranges rise fast.
  Raised, they were the planet's highest massifs
  ([ADR-0151](../adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md)).
- **No seams.** Where the nearest boundary changes, rates blend over 100 km and one-sided features
  fade.
- **Authored input wins.** A province changes the forcing only across its own transition
  ([T38](#t38---smooth-the-uplift-of-all-land-over-the-median-province-transition)); a drawn range
  replaces uplift and rock under it
  ([ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md)).

**Designed, not built: a margin in two classes,** the next step against thin strips on eroded
relief. A low rough coast range (the crest at a gain of 0.55 on range rock, or lower) everywhere,
and at most one broad cordillera of 250 to 450 km on the stretch with the best length times
seaward speed, allowed to be absent. Then low collision budgets give low rough belts instead of
narrow highlands. A trial at 3.6M comes first; an ADR would replace decisions 4 and 5 of ADR-0190
([order of
work](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#what-is-open-in-order)).
It is worth doing only if strips still show on stitched relief, which blurs forcing narrower than
200 km. The strips of stitched relief are not measured.

**Analysed, not built:** closed basins kept as base levels, since almost no high ground sits on
filled hollows at any step; and a plate layout picked for how evenly its belts are spread, since
unequal heights come from equal shares of belt, not from where the belts lie
([report](../research/relief/2026-12-03-where-high-ground-is-lost.md)).

**Reopens** if authored plate histories are wanted, or plates that know the continents.

## D23a — Volcanism and wonders

**Used:** ordinary volcanoes are cones set on the finished relief of both kinds: arcs, hotspots
with tracks, rifts and seamounts ([report](../research/relief/2026-10-08-volcanism.md)).

- **Earth's sizes:** a median of 1,020 m on arcs and rifts, none over 3,100 m, on the highest
  ground within 28 km, and at most five times as high as the ground around them is rough. Lone
  round hills on gentle ground fell from 2.67 to 0.12 per million km² (Earth 0.16)
  ([ADR-0196](../adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)).
  Rejected: Earth's sizes alone (0.36 left); no move to high ground (cones dammed 166,000 km² of
  hollows instead of 35,000).
- **Shields** end in a lava apron at 1.25 radii instead of a cliff. Flood-basalt benches show only
  on flat flows without snow
  ([report](../research/relief/2026-11-15-benches-shields-and-closed-lakes.md)).
- **Volcanic islands** are opt-in, because they add land beyond the drawn coast. Their heights and
  lava are read from the sea surface, not from the sea floor.
- **Wonders** are a pass over a finished planet, so changing them repeats no erosion
  ([ADR-0097](../adr/0097-wonders-as-a-layer-on-a-base-planet.md), [wonder guide](../wonders.md)).

Arc volcanoes keep even spacing, though Earth's are spaced like random points; it no longer shows.
**Reopens** for eruption histories or floors below sea level.

## D32 — polar land: true-distance opening/closing and pole covering; Gaussian ring smoothing, radial cap outlines, pulling land back from the pole

**Used:** the drawing is a flat map, so near the poles its steps become radial streaks. Poleward
of 55° the land is worked in a polar plane with an opening and closing of 0.25 drawing units. Land
that touches a pole gets a 4° cap with an irregular outline
([ADR-0094](../adr/0094-planet-polar-land-in-true-distance.md)). Before that it is smoothed
east-west, by up to 4 units at the pole ([ADR-0100](../adr/0100-smooth-polar-land-east-west.md)).

**Rejected** ([trials](../research/relief/2026-10-13-polar-land.md)): smoothing along the rings in
true metres (thin streaks stay); a cap drawn as a radius by angle (a starburst); a larger opening
near the pole (removes islands and straits); islets stretched to flat-map proportions; pulling
land back from the pole (the owner chose to cover it). **Reopens** if worlds are drawn on a polar
or equal-area frame, or sea ice is modelled.

## D33 — planet relief between nodes: triangle-linear; Clough-Tocher cubics, a planar twist

**Used:** the surface is linear across each mesh triangle (ADR-0085). Cubics and a twist remove
the mesh's lines but are no closer to real ground
([T22](#t22---draw-planet-relief-between-nodes-with-cubics-or-along-a-twist)). Regional tiles use
a clipped cubic (ADR-0086) and a twist (ADR-0106) for purposes of their own.

## D36 — shapes of planet relief: patches of Earth over the erosion's broad heights; erosion alone, a learned generator

**Used, opt-in** ([ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md),
[report](../research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)):

- **Choice.** Blocks of 480 km stand 300 km apart. Each takes the patch of Earth, in one of eight
  positions, nearest in broad shape, height and roughness that joins its neighbours best. The
  library of 1,500 patches (4.6 MB) is in the package; its hash is part of a build's identity.
- **Order.** Basins are filled first, so plains ask for smooth patches. Stitching comes before the
  climate, so water and ice belong to the relief that is shown.
- **Drainage.** Every hollow is cut through its lowest rim; undrained, lakes covered 6.2 % of the
  land. The ground beside a cut is lowered by half as much every 20 km for a river draining 10,000
  km², farther with the area to the power 0.4 and less beside deep cuts
  ([ADR-0195](../adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)). Ground above
  great rivers is then within a factor of 1.2 of Earth's instead of 1.8.
- **Zoom.** Levels 1 and 2 read the same places on Earth at 5 and 1 km; level 3 is still enriched
  by erosion ([ADR-0194](../adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)).

**Costs.** Landforms of the geology narrower than about 200 km are lost, rift valleys and foreland
basins among them. Patches are real places; turned and blended they are hard to recognise, but a
famous range could be. Grain reaches 0.28 (Earth 0.33, eroded 0.24), not Earth's.

**Rejected:** half-filling hollows (broadens high ground, breaks ranges); holding valley sides to
a slope (wears down ranges far from any cut); one reach for every river (slots two to three times
too deep); reach by area alone (flattens gorges in high ground).

**A learned generator, Terrain Diffusion,** is not used. From broad heights alone it draws
crumpled ground without long ranges, on Earth's own window too. Given relief at 23 km it is strong
down to 90 m, so it stays a candidate for level 3. It needs a graphics card and an environment of
its own ([trial](../research/relief/2026-12-29-terrain-diffusion-trial.md)).

**Open:** the hand-over of the data, the lost rifts and forelands, a reading on Earth's own land,
and a blind quiz on v73. **Reopens** if patches are recognised as places, or the data cannot be
handed over.

## Trials that failed

Read the lessons first; each trial below them has its figures and its report. All trials on
strips, crests and grain concern **eroded** relief.

1. **One volume of uplift cannot pay twice.** Moving, sharing or re-timing it (T39, T42, T43, T44)
   trades one gate for another. What worked was a new mechanism: collision highlands.
2. **Height needs width.** On Earth every region above 1.5 km that is at least 1,500 km long is at
   least 242 km wide; the generator's narrowest are 48 to 78 km. Lowering a crest sinks strips, it
   does not widen them, and it takes away the most continuous rough ground (T49).
3. **The plates do not know the coast,** so nothing that looks for subduction at a drawn coast
   finds it (T51). Plate motion can choose a stretch; plate boundaries cannot.
4. **Rock does not give grain.** The relief ignores bands of harder rock at usable contrasts
   (T50), and the long erosion erases any start. The grain had to come from Earth's patches.
5. **Judge strips, gates and grain at 3.6M nodes.** Coarser meshes merge strips and reverse the
   order of trials (T47, T52). Forcing alone finds half of the strips at best (T47, T53).

### T39 - A margin crest at a set distance inland, and a late lift tied to the ranges

**Tried:** the margin's volume as one crest 171, 284 or 396 km inland; the late swell pulse moved
onto the ranges. **Result:** the crests at 284 and 396 km pass continuity (45 to 47 %) only by
reaching the interior belts. Earth's first crest stands at 138 km. The late lift alone lowers
broad high ground by 1.8 to 5.1 points, because uplands between belts lose it. **Instead:** the
crest in Earth's shape (D23). **Again only** with part of the pulse kept between the belts
([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md#4-the-margin-range-as-one-crest-at-a-set-distance-l7)).

### T42 - Bridge or smooth the leading gate further

**Tried:** longer coastal ranges, by bridging gaps under 300 km in the leading coast or smoothing
its push over 1,000 km. **Result:** continuity at 400 km moves by −0.2 to +0.1. The leading coast
already runs as long as Earth's trench coast (weighted median 1.6 to 1.8 thousand km against
1.36). It ends where the coast turns against the plate's motion, which no gate changes
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#1-how-long-leading-coasts-run-earth-against-the-planet)).

### T43 - Share the crest's volume by the length of its stretch

**Tried:** more uplift on long stretches, as the Andes have. **Result:** peak uplift rises from
1.2 to between 3.2 and 5.0 mm/yr, yet the crest's median height stays at 2.0 km (Earth 3.8).
Margin ranges stand at half the height per uplift of interior ones, for short rivers to the coast
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#2-sharing-the-crests-volume-by-stretch-length)).

### T44 - A share of the late lift tied to the ranges

**Tried:** 30, 50, 70 and 100 % of the late pulse on the ranges. **Result:** a trade at every
share. Rough lowland, continuity and land above 2 km gain; broad high ground, land above 1 km,
flat land and the coastal belt lose. **Again only** with more late volume, which would be tuning
the total
([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#3-a-share-of-the-late-lift-tied-to-the-ranges)).

### T46 - The collision highland's side at one half, and a lift scaled by its target

**Tried:** letting the down-going plate carry a highland when the overriding plate's land is under
half of the other's, not a quarter. **Result:** median highland area rises only from 3.33 to 3.83
% of land, the poorest seed stays at 0.59 %, and the weight on the wrong plate rises from 3 to 14
%. **Not run:** a lift that grows with the target. Height follows the lift rate (cores settle at
1.9 to 3.2 km under targets of up to 4.6), and seeds rich in highlands already overshoot
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#7-how-the-highland-rule-was-found-and-why-one-ground-falls-short)).

### T49 - Lower or re-rock the margin crest alone

**Tried:** margin crests make 49 to 80 % of the strips left. They were given a fixed gain, range
rock, and gains of 0.75 and 0.55. **Result:** 0.55 on range rock removes 94 and 75 % of the
margins' strips and loses no gate on ground 20261006+1. On 1337+3 it loses continuity (39.1 %,
floor 42.0) and land above 1.5 and 2 km. **Kept** as the low end of the two-class margin (D23)
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

### T51 - Select margins by a subduction test

**Tried:** Andes-like margins where an oceanic convergent boundary lies within 250 km of a leading
coast. **Result:** no ground of 32 has such a run of 2,000 km, since plates are drawn without
regard to land. By seaward motion the best stretch per ground is 2,971 / 3,940 / 5,564 km (p10 /
50 / 90). **Instead:** choose by motion, rarely
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#6-where-a-broad-cordillera-could-stand-t10)).

### T50 - A scalar rock fabric for the grain and range continuity

**Tried:** bands of erodibility 60 to 150 km wide along strike, at ±30 % and twice that contrast.
**Result:** grain gains 0.003 to 0.017 (0.03 asked) and continuity 0.1 to 0.9 points (4 asked).
The fabric explains 0.5 % of the relief's variance. A contrast strong enough would swamp the rock.
**Untried:** structure in the uplift, and contrasts of several times on narrow lines
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#7-a-rock-fabric-t9)).

### T47 - Strips read on a 225k ground, and the forcing as a score for strips

**Tried:** cheaper scores than a 3.6M run. **Result:** at 225k narrow strips merge and the order
of grounds reverses. A height guessed from uplift and rock finds 35 to 50 % of the strips
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

### T48 - Measures of the "veins" the eye sees at 1,500 km

**Tried:** valley spacing, its regularity, valley length, and how closely fine relief follows
drainage. **Result:** spacing is as regular as Earth's (66 to 67 km against 69); the best
candidate makes 3 errors on 12 pictures. **Instead:** grain is the measure of texture and a blind
quiz the test by eye
([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#6-plains-veins-and-a-screen-for-strips)).

### T52 - A 900k mesh as a trial mesh for strips and gates

**Tried:** a quarter of the run time. **Result:** thin length reads 45 to 50 % low, flat land 8
points high and grain 0.34 instead of 0.22. It may screen continuity outside the margins (within
1.6 points), nothing else. A 3.6M ground took about 8 minutes and 6 GiB
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#5-margin-crests-lowered-or-re-rocked-t8)).

### T53 - Prominence strips, and the refitted forcing proxy

**Tried:** ridges 500 m above their smoothed surroundings as a second strip measure; the proxy of
T47 refitted. **Result:** the measure sorts 9 or 10 of 12 pictures (11 asked); the proxy's recall
is 0.15 to 0.62. **Instead:** thin length above 1.5 and above 1.0 km
([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)).

### T54 - Settle the graded flood on pop at the planned 300 km² floor

**Tried:** the plains' flood fixes a node's height when it first reaches it, and a later route can
offer a lower one. Relaxing heights mends that. **Result:** with the 300 km² floor it fails the
texture limits on both grounds (3.66 edges against 3.34 ± 0.25; 0.058 against 0.05 on another
class). With 225 km² it passes but moves more river outlets. **Kept:** the present queue
([report](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability)).

### T38 - Smooth the uplift of all land over the median province transition

**Was in the product, a defect.** One authored province smoothed the uplift of every belt on the
planet, by 5 to 46 % with the transition's width, and differently on each mesh, because the reach
was a number of steps. **Instead:** a smoothstep over each province's own transition; land beyond
it does not change
([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md#3-the-authored-province-smoothing-l6)).

### T22 - Draw planet relief between nodes with cubics or along a twist

**Tried:** Clough-Tocher cubics and an area-preserving twist to hide the mesh's triangles,
rebuilding Earth and a fine synthetic planet from 50 and 25 km nodes. **Result on Earth:** 5 to 11
% more height error and no better likeness of the hillshade (0.34). On the smoother synthetic
planet cubics gain 0.03 to 0.04. The twist is the least accurate (8 to 21 % more error) and moves
features 8 to 16 km off their rivers. Between nodes Earth's ground is rough, so slopes guessed
from neighbours fall in the wrong places. **Again only** if nodes carry slopes or flow directions
of their own ([report](../research/relief/2026-10-19-curved-interpolation.md)).

## Accepted for now

Misses left open on purpose. A bound is the worst value allowed; a build that crosses it fails the
scorecard. Return to them after the gates pass, and read them again with each batch of relief
changes. Figures are for the drawn world at 3.2M nodes, first seed / 1337, eroded v70 and stitched
v73, unless named otherwise.

### Steep ground

**R6.** The steepest tenth of slopes where relief within 50 km is 1 to 2 km: 0.0386 / 0.0380
eroded and 0.0391 / 0.0391 stitched, Earth 0.0448, band from 0.0397. Bound: at least 0.0296, and
0.0291 on a landmass. It is now a hair short; mountain sides look slightly gentler than Earth's.

- **Why, on eroded relief.** Valley floors in mountains are twice as steep as Earth's: slope falls
  with drainage area to the power −0.55 against −0.75.
- **Tried:** a threshold slope; a small process area or a steepness threshold alone; both
  together, adopted ([ADR-0145](../adr/0145-steep-channels-by-steepness-not-slope.md)).
- **Untried:** deposition on valley floors (D14).

### Rough land below 500 m

**R8.** 14.1 / 14.9 % of eroded land, Earth 11.0, band to 13.7. Bound: at most 17.9 %, and 17.0 on
a landmass. **Stitched relief passes** (8.7 / 9.3 %). On eroded relief rugged hills reach down to
low ground.

- **Tried:** old ranges low and broad (half a point), ranges as open arcs, shields rising late or
  slower (nothing). Coastal ranges as one crest and unbroken belts (ADR-0190) took it from 16.6 /
  16.8 to 14.4 / 15.1 %.
- **Untried:** deposition that buries low hills (D14).

### The coastal belt, 25 to 100 km inland

**R10.** Nearly flat land in that belt: 19.4 / 17.0 % eroded, Earth 22.0, band 19.6 to 24.7.
Bound: at least 10.4 %, and 5.34 on a landmass. **Stitched relief misses on the other side** (29.6
/ 27.4 %): its belt is too flat, which the bound does not limit.

- **Why, on eroded relief.** In a steady state a shield's height and roughness both follow uplift
  over erodibility, so the belt cannot be as high and as smooth as Earth's. Earth's is old, or
  built by deposition.
- **Tried:** no marginal swell or half of it, steady swells, softer shields, shields that stop
  rising: one to three points each ([coastal belt](../research/relief/2026-11-17-coastal-belt.md),
  [lowlands](../research/relief/2026-11-17-lowlands-outside-basins.md)). Delta plains mended only
  the first 25 km. Coastal ranges as one crest gave 4 points, the 300 km² floor 1.6 to 2.3.
- **Untried:** deposition (D14), plains along passive margins away from river mouths, a late high
  base level.

### Water through very large river basins

**W2, not yet scored by the command.** Share of the water reaching the sea through basins over 1
million km²: 8.8 / 17.2 % (relief v56, climate v14), Earth 34.7, band from 18.1. Bound: at least
5.4 %, and 1.5 on a landmass. Few great rivers; the largest carries 29,351 m³/s on a stitched
build, the Amazon 206,000.

- **Why.** Most great basins of the drawn world lie 15 to 40° from the equator, in the dry belt.
  That is the map, not the model. Earth-like rain would lift the share by only a few points
  ([great rivers](../research/climate-and-water/2026-11-19-great-rivers.md)).
- **Tried:** the three rain refits (ADR-0176 to ADR-0178), from about 3 % to today's.
- **Reopens** with a world drawn with land in the wet tropics, or a wetter tropical interior in
  the climate.

### Range continuity and the height of coastal crests

**R11 passes,** near the foot of its band (42.0 %): 42.7 / 43.2 eroded, 44.3 / 43.0 stitched,
Earth 50.8. **Crest height has no gate:** ranges on leading coasts crest at a median of 2,375 /
2,075 m (v62), Earth's trench coasts at 3,838 m. The first crest stands 212 / 225 km inland where
150 is asked for.

- **Why.** Coasts bend, so coastal ranges break; short rivers to the coast keep margin ranges low
  for their uplift.
- **Tried:** T39, T42, T43, T44, T49. No mechanism for the height is known.
- **Reopens** with a mechanism for the height or the place of the crest, or if R11 leaves its
  band.

### Steep slopes and rough land on the 225k screen

On Earth's land at 225,000 nodes, where a change is first tried, R5 and R7 stand above their bands
since the collision highlands (v69): medians of eight grounds 0.0117 (band to 0.0114) and 32.5 %
(to 27.7). On fine meshes both pass for the planet as a whole, R5 close to its ceiling (0.0273
against 0.0274 on one of Earth's grounds; 0.0299 if land under the generator's own ice counts).
The fine mesh is the product, so the screen's miss is only recorded. Likely cure: gentle interiors
of highlands. **Reopens** if R5 or R7 leaves its band at 3.2M or 3.6M
([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)).

### Broad high ground lower with the highlands

**R9 passes** on the drawn world, seed 1337 at its floor when eroded (4.83 against 4.81).
Highlands stand on the overriding plate, where smooth upland was, and valleys cut them: 9.8 to 7.8
% on the first seed. Letting the down-going plate carry more of them gives back about a point and
puts them where the foreland basin belongs
([T46](#t46---the-collision-highlands-side-at-one-half-and-a-lift-scaled-by-its-target)).
**Reopens** if R9 leaves its band at 3.2M or the highlands move.

### One fine Earth ground short of upland

On Earth's land at 3.6M, ground 1337+3 has 14.3 % above 1 km (floor 15.5) and 4.3 % broad high
ground (floor 4.8). Ground 20261006+1 and both seeds of the drawn world pass both for the planet
as a whole.

- **The swell loses height on the fine mesh:** 98 m from 225k to 3.6M against 31 m on the other
  ground, more with height and distance inland. The cause is unknown and is a TODO item.
- **A seed poor in highlands,** the second lowest of 28; its one great highland lies at 62.7° N
  under the generator's own ice, where no gate counts it.
- **Untried:** making the longest collision always old, which helps such seeds on forcing alone.

### Blocked checks

- **Temperature.** Half-year land temperature misses by 3.45 °C in summer and 3.72 in winter; 4 °C
  is proposed as the bound, for the owner to settle. The source file is known by name only
  (`air.2m.mon.ltm.1991-2020.nc`, NOAA PSL). Record its address, size, licence and hash, and how
  it is read.
- **Mountain ice.** By the last reading (climate v10) the planet's rules hold 0.38 m of ice per
  area of land on Earth's relief, Earth's glaciers 0.12 m. Run climate v14 on Earth's 3.6M mesh,
  and record where the Randolph Glacier Inventory 6.0 and the volumes of Farinotti et al. (2019)
  came from. Then the owner sets the bound
  ([report](../research/climate-and-water/2026-11-13-mountain-ice.md#what-remains)).

### Smaller items without a gate

- **Strips and grain of eroded relief.** Thin high ground is 2,000 / 2,226 km per 10 M km² of
  land, Earth 476; grain is 0.24 against 0.33 (0.28 stitched).
- **Rift flanks** rise at one rate for all rifts. The first seed's stand at the high end of
  Earth's (974 m), and lower flanks at 0.20 to 0.30 of the higher ones against 0.39. A rate that
  follows the opening speed is untried ([rift
  flanks](../research/relief/2026-11-18-rift-flanks.md#what-remains)).
- **Few minor belts on the first seed:** mean strength 0.12 % of its land against 0.61 % on 1337
  (v52), from the regional gate of ADR-0147.
- **Shear in the closing rate.** It is taken across mesh edges at any angle. Smoothing hides the
  noise; a rate across the boundary's own normal would not need it ([ranges as open
  arcs](../research/relief/2026-11-18-ranges-as-open-arcs.md#what-remains)).
- **Gentle interiors of highlands.** On Earth's convergent plateaus 32.5 % of the area has under 1
  km of relief, on ours 0 to 3.1 %.
- **By design:** no moving continents, and no land below sea level.
