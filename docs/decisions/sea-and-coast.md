# Decisions: Sea floor and coast

## D21 — authored shelf/slope/basin bathymetry and mixed-layer ocean hypotheses

**Disposition and conclusion**

**2026-11-18:** the planet's display ocean floor falls from the shelf edge towards a 3.5 km foot
over lengths that differ along the coast (walls to borderlands) and rises to the plate-age floor
over 350 km, fitted to ETOPO 2022 on 12 km cells by distance past the shelf edge. The wall of
3.2 km over a fixed 90 km was **replaced**; depths of 200–3,000 m cover 14 % of the sea, from 6
% (Earth 17 %) ([ADR-0153](../adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md),
[report](../research/sea-and-coast/2026-11-18-continental-slope-and-rise.md)). **Removed** on 2026-11-25 (ADR-0182): the
separate bounded depth product gave way to sea profiles on the planet's own sea floor;
**candidate** physical coupling. Geography cannot uniquely recover ocean history/depth.
Depth/error support is not water volume, seasonal mixed-layer heat capacity or a circulation
solution.

**2026-12-03 (the floor's look):** Earth's sea floor sampled at the planet's 12 km mesh and
drawn as the planet is still reads as Earth, so an oriented fabric can reach the look; the
readable grain runs mostly along the spreading direction. The planet's floor puts 3.6–4.9 times
as much roughness at 160–1,000 km as at 24–160 km, against Earth's 0.9–1.2
([report](../research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md)).

**2026-12-03 (depth by age, relief v57):** the planet's floor was too deep for its age (GDH1
kept deepening to 5.6 km where Earth's median levels at 5.0–5.1 km; +0.3 km at 70–100 Myr,
+0.4–0.5 km beyond 100 Myr), so the plate floor now follows a curve fitted to Earth's depth by
age, with a spread about it that is skewed shallow, plateaus as chains of domes on 1 % of the
sea, and basins behind island arcs and narrow openings. Built at 800,000 nodes, seed 1337 fails
only FS5 and FS6 and seed 20261006 only FS5, near-margin medians that lie 350–400 m shallower on
that mesh than at 3.2M; no 3.2M build exists, so the gates are not confirmed where they are
judged ([ADR-0186](../adr/0186-the-sea-floor-follows-earths-depth-by-age.md),
[report](../research/sea-and-coast/2026-11-26-sea-floor-by-age.md)). The plateau outlines are not close to Earth's (owner,
2026-12-02). A prototype of the floor in the plate's own frame, on kept ground of a 3.2M v56
build, reads as a sea floor at ocean scale and passes the far-sea gates it scores but the share
at 200–3,000 m (4.98 % against 7.48–11.20 %); its port replaces the plateau and margin terms
([report](../research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md)).

**2026-12-03 (margins and trench, relief v59):** margins follow their type and the size of
their land part, fitted to Earth's measured margins rather than to the gates: per coast point a
shelf, slope and rise blended in log between passive and active medians, shortened on small
land parts, falling as 1 − exp(−(d / L)^1.4) (Earth's passive and active medians fit the
exponent at 1.37–1.44), the rise from the slope's foot. Passive medians come to 31, 75 and
125 km (Earth 31, 75 and 131 km) and the median depth past a passive shelf edge lies within
250 m of Earth's to 500 km. A coastal trench lies 110 km past the shelf edge on the side the
land's plate moves to, with the margin as its inner wall, and fades off shelves wider than
100 km. Where several lands' margins reach a node, the shallowest floor stands, which removes
the 4.7 km step where the nearest coast changed from an island to a continent. The shelf share
(4.14 %), the far sea at 200–3,000 m (3.37 %) and at 5–6 km (30.84 %) and the 0–25 km median
(2 m above its band) are left out of band: Earth carries that shallow sea with shelf seas, polar
shelves and more coast, which the provinces of the next package are to make. Active margins lie
224–409 m too deep beyond the trench's axis. A trench wall down to the trench's own depth and a
passive rise of 260 km were not adopted. Measured by recombining the floor on kept ground of a
3.2M v56 build; no planet build of v59 exists
([ADR-0189](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)).

**2026-12-04 (shelf seas, basin by basin):** no rule per node finds Earth's shelf seas
(T40). Enclosure matches Earth's shallow area in the zone 50 km and more from the coast but
half of what it selects is deep; the planet's plate model has no sea that no ridge made; no
crust definition from ridges, trenches and the land envelope places shallow water well
enough (precision 0.34 as a depth rule from the predicted edge, 0.70 on Earth's true edge).
Which enclosed basin is shallow is history the planet does not have: Earth's 68 enclosed
basins are shallow throughout or deep with partial shelves, and only latitude tells them
apart (9 of 32 mostly shallow below 40°, 25 of 36 from 40° up), while the planet's 55 are
low-latitude and deep. An authored sea area sets any basin (ADR-0181, ADR-0182); the default
for the rest is a seeded draw, basin by basin, at Earth's frequency by latitude (0.28 and
0.69), built next as relief v62 (below). On the kept ground over 20 seeds it adds 2.6 /
4.4 / 6.8 Mkm², takes the shelf share to 4.90 / 5.40 / 6.10 % (below its band, with about
half of the new shelf on floor deeper than 2 km today) and leaves the far-sea gates nearly
where they were. A flat chance of 0.5 and the shelf length by coast class (T41) were not
adopted. What stays short is largely the drawn world's shorter polar and enclosed coast,
accepted for now ([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-package-3-starts-with-enclosed-basins-drawn-one-by-one)).

**2026-12-04 (the basins' default in the product, relief v62):** the seeded draw is built:
each enclosed basin of 50,000 km² and more is shallow with chance 0.28 below 40° and 0.69
from 40° up, keyed by the sea-floor stage seed and the cell of a 300 km grid that holds the
basin's centre, and takes Earth's shallow-basin depth by coast distance; its open side falls
to the floor outside, 90 % of the way at 436 km, Earth's measure. An authored sea area with a
setting other than automatic overrides the draw for its water. Over 20 seeds on the kept
ground it adds 3.02 / 4.47 / 5.77 Mkm² and takes the shelf share to 5.01 / 5.43 / 5.80 %,
below its band in every seed; FS1 3.57 % and FS2 30.74 % at the median. The open side's 90 %
(the prototype's was 100 %) puts FS1 about 0.1 point higher. The largest step at a changed
node is 512.8 m/km (514.8 before), the floor's own flank of a small shallow patch, not made
by the draw. The provinces of package 3 come next
([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#9-the-default-in-the-product-relief-v62),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-second-the-basins-default-is-built)).

**2026-12-04 (relief v62 at 3.2M nodes):** on 3.2M builds of both seeds the basins' default
reads as it did recombined: 56 and 58 basins found, 22 and 17 drawn, all of them under
200 m. S1 (5.89 and 4.69 %) and FS1 (3.34 and 3.54 %) stay below their bands, the
plate-frame floor's known state, not a new loss; the far-sea area differs from the
recombined floor's (264.3 against 275.8 M km² on main), by the volcanism stage's islands and
shallow tops, as the next paragraph's report shows
([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#2-enclosed-sea-basins-on-the-builds)).

**2026-12-04 (ridge-born plateaus in the product, relief v63):** the sea floor's ocean
plateaus are provinces of massifs born at a ridge, in the frame of its pair: six per
123.2 M km² of sea 35 to 140 Myr old and over 500 km from land (Earth's density, the
fraction rounded by a draw; 7 or 8 on the measured world), each from its own stream of the
sea-floor stage seed, with smooth flanks (profile power 6 to 8) and no rim. Fitted over two
rounds to Earth's plateaus; over 20 seeds on the kept ground the radius is 437 km, the top
2,734 m and the flank 87 km (Earth 428 km, 2,900 m, 91 km); solidity 0.73 against 0.54 did
not move in 14 variants and top relief is 1,270 m against 1,600 m. A half fades out towards
the other side of its pair, which takes the largest step at a changed node from up to
2,144 m/km to 131 to 401 m/km (bound 412). No province keeps a conjugate half: the ridge
frame puts a ridge's two flanks in reversed pair numbers (99.0 % of ridge-boundary edges),
a defect found on the way and left as the next open item. FS1 rises 0.04 points at the
median (3.58 to 3.62 %). The far-sea area's difference is explained: the volcanism stage's
1,716 islands and 2,297 submerged tops shallower than 200 m, put into the recombined floor,
take 275.82 to the build's 264.28 M km² exactly
([report](../research/sea-and-coast/2026-12-04-ridge-born-plateaus.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-third-ridge-born-plateaus-are-built)).

**2026-12-04 (one ridge pair for both flanks, relief v64):** the ridge frame's defect is
fixed: the ridge's nodes are the opening-boundary nodes of the lower-numbered plate of
each boundary, chosen by the plates' identity (the sign of a distance of −0.0 is no
choice), so both flanks share one pair, one pole and one set of segments. On the kept
ground, ridge-boundary edges with one pair across them rise from 0.6 to 99.6 % and ridge
length with two flanks wider than 500 km from 1.9 to 47.4 %; over 20 seeds conjugates are
kept in 7 (ten in all, none on the world's own seed). No gate changes side (FS1 3.604 to
3.723 %). Depth by age is the one reading that got worse (the median at 120 to 140 Myr
308 m deeper than Earth's, the 10th percentile at 90 to 100 Myr 441 m shallower): accepted
for now, its refit is package 4's. The whole floor's largest step rises from 617 to
882 m/km at one axial nodal deep. One of 32 opening boundaries has no ridge now, kept as
the simpler rule
([report](../research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-fourth-one-ridge-pair-for-both-flanks-of-a-ridge)).

**2026-12-04 (hotspot tracks with head plateaus, relief v65):** where a plate carried floor
over a fixed plume it left a track: an aseismic ridge on floor that was young then, a lower
and narrower ridge with a chain of edifices on floor that was old, a swell, a moat and, at 40 %
of the old ends at sea, a head plateau. The plumes are the tectonic ones and sea plumes of the
floor's own (14 on the measured world). The tracks are the floor's last step, a load that
lifts floor to no shallower than 300 m, so they make nothing shallower than 200 m (placed
among the sea features they added 0.024 M km² there, the fabric's hills drawn on floor lifted
to the cap); with authored seas the order is the floor, the shallow basins, the tracks, then
the authored targets. The ridge and chain are fitted to Earth's (ridge crest 1.43 km, a sea
plume's chain 1.81 km high and 60.1 km wide at half crest). On the own seed's recombined
floor FS2 falls from 30.544 to 27.717 % (inside its band, as on all 20 seeds) and FS1 rises
from 3.723 to 4.630 % (still under its band). The 10th percentile of depth at 90 to 100 Myr
is 569 m shallower than Earth's (441 before): accepted for now, package 4's refit. Open: an
on-ridge plume's bank looks too smooth by eye, and a tectonic track's finished look with the
volcanism stage's volcanoes is not verified
([report](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-fifth-hotspot-tracks-with-head-plateaus)).

**2026-12-04 (continental fragments, relief v66):** a fragment is a sliver of continental
crust rifted off a passive coast and carried seaward; where its weight is full it replaces
the floor and its fabric down to its top and never deepens it. Count and areas follow
Earth's 14 submerged continental parts (areas scaled to `FRAGMENT_SHARE` 0.024 of the sea
at least 400 km from land); a draw is moved to a passive coastline of a land part over 1 M
km² and carried along the ridge pair's flow line by a log-normal gap through 220 / 420 /
1,300 km. The fragments come after the shallow basins and before the tracks, which lift
them as they lift any floor; what they lift stays 300 m deep, so they make nothing
shallower than 200 m. A fragment stands off any land by half its short axis plus 200 km:
without that the coast fade removed half the nominal area at the median fragment and the
fit needed 0.035, 2.15 times Earth's share; with it 0.024 gives 1.641 % of the gate's far
sea at the median of 21 seeds against Earth's 1.63 %. The top's relief of 150 m is judged
by eye, no Earth figure being on record. On the own seed's recombined floor FS1 rises from
4.630 to 6.330 % (still under its band), S1 does not move, and no changed node over the
step bound was steepened. The fragments' nodes raise the 10th percentile of old floor's
depth by up to 500 m (the worst p10 miss 1,072 m, 570 m without them: package 4's refit).
Accepted for now: two meshes share about three quarters of the fragments, and the largest
is 1.4 times Earth's largest on the own seed. Open: the nearly flat tops and smooth
outlines by eye, and a meeting with a margin feature at the shelf edge
([report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-sixth-continental-fragments)).

**2026-12-05 (island arcs, relief v67):** behind an ocean-ocean trench stands a frontal arc,
and past its back-arc basin a remnant arc; both are ridges under water that lift floor
towards their top and never deepen it, and what they lift stays 300 m deep, so they make
nothing shallower than 200 m. The frontal arc takes the trench gate's presence alone, so it
stands where its trench stands and its height does not follow the trench's depth: with the
trench's strength scaling it the top per profile came to a median of 2.42 km against Earth's
0.4 to 1.9; lumps of 0.8 to 1 and a drawn top of 0.4 to 1.9 km give 1.70 km (the fit of four
variants over 21 seeds). The remnant arc fades out where the nearest boundary changes:
without that, changed nodes were steepened past the step bound on 3 of 20 seeds. Arcs come
after the shallow basins and before the fragments. On the own seed's recombined floor FS1
rises from 6.330 to 6.963 % (still under its band; the arcs add 0.63 points where Earth's
carry 0.56), S1 does not move, and no changed node over the step bound was steepened.
Package 3 is complete; the depth law's refit is package 4's. Accepted for now: the share
near a trench at 200 to 3,000 m (9.2 % against Earth's 8.2 %), the arcs' FS1 points and the
trench axis lifted by up to 1.0 km at a few nodes. Open: back-arc basins as a field of their
own, and the arcs' look with the volcanism stage's islands
([report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-05-seventh-island-arcs)).

**2026-12-05 (the depth refit and the builds, relief v68):** the depth for age and the long
wave are refitted to Earth's median by age on the corrected frame's ages; the form of both is
unchanged (ADR-0186), only the constants move (ridge depth 2,871 to 2,765 m, subsidence 310 to
298, old floor 5,678 to 5,537 m, long wave 200 / 800 m to 276 / 587 m with its age scale 40 to
138 Myr, its deep side 0.5 to 0.6). The law was fitted to the composed floor's median on the own
seed, the long wave to its p90 and p10 over 21 seeds. The mean signed miss of the median by age
band falls from +74.4 to +2.1 m and the worst misses p10 / p50 / p90 from 1,136 / 160 / 321 m to
947 / 93 / 377 m; the bands older than 70 Myr stay up to 93 m off, not the 60 m aimed at,
because the provinces lift the median unevenly and a monotone law cannot follow that without a
new term (none added). On the recombined floor FS1 rises from 6.963 to 7.120 %, FS2 falls from
26.81 to 24.52 % and S1 stays 5.793 %. Both seeds are built at 3.2M and 800k nodes, the first
planet builds since v62: FS2 is inside its band on both seeds (25.14 and 26.94 %), no sea gate
left its band against v62, and the drawn land, rivers and lakes are identical to v62's (only
volcanic islands move, so a later sea change leaves the land as it is). Accepted for now, with
numbers in [accepted for now](../strategy/accepted-for-now.md): S1 5.89 and 4.68 %, short
because the drawn world's coast is shorter than Earth's (at Earth's coast density 7.94 and
6.32 %); FS1 6.42 and 6.02 %, equal to Earth's aged ocean floor (6.34 %) while Earth's other
2.44 points stand on submerged continental crust and marginal seas; seed 1337's FS4 and FS5
13 and 21 m past their band; the depth by age in the old bands. Tested directly: on Earth's
own coastline the generator's S1 is 6.52 / 7.21 / 8.32 % over eight floors, inside the band on
every one, while its FS1 stays under (5.85 to 7.31 %). Open: the arcs, tracks,
fragments, plumes and basins by eye on the builds, FS1 higher at 800k than at 3.2M, the step
at an axial nodal deep and the look measures not read on a build
([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md),
[ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-05-eighth-the-depth-refit-and-the-builds-the-port-is-complete)).

**Evidence / reason to revisit**

Bathymetry evidence, world contract. **Next:** none
for the removed product; the planet's sea floor takes authored sea profiles (ADR-0182). The
plate-frame port is complete (packages 1 to 4) and the sea is closed for now. S1's shortfall
is the drawn map's shorter coast (tested on Earth's own coastline) and rises only when the owner
draws more coast or authors shelf seas; the sea reopens with shelf seas far from the coast or a
province for submerged continental crust (FS1), with the volcanic islands' flanks or the
active margins (FS4 and FS5 on seed 1337), or to take up an open item of the sea floor in [TODO](../../TODO.md)
([plan](../strategy/README.md#now-the-gates-missing-mechanisms)).

## D29 — regional coast detail: domain-warped drawn coast; terrain-coupled or vector-subdivided coasts

**Disposition and conclusion**

**Used (experimental):** regional levels smooth the drawn coast at 0.3 drawing units and add
nested, rotated noise octaves as a domain warp before the inside test; the planet keeps the
exact coast ([ADR-0090](../adr/0090-regional-coast-detail-below-drawing-precision.md)); a world
that states the coast detail it already carries is not smoothed and gets only finer octaves;
`world refine-coast` exports that coast as an importable source map
([ADR-0095](../adr/0095-export-the-refined-coast-as-a-source-map.md)). Midpoint subdivision of
the vector was not chosen: it needs per-segment seeds, can self-intersect and does not nest
across windows. Coast roughness that follows coast type (rocky uplifted against sedimentary) and
bays placed at drowned valleys are **deferred**.

**2027-01-01, the inlets' rivers are held in the next build as drawn rivers:** 81 % of inlets then
keep a river of half the size on Earth's coast, 73 % without, and 82 % on Aethelara's; holding only the 128 largest
gives 75 % ([report](../research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)).

**2026-12-31, headlands and coves adopted as `inlets-headlands-coves-and-islands-v3`; deltas
rejected at this scale:** against its 25 km line Earth's shore stands out and falls back alike
(2.42 and 2.43 km² per km), so one maker does both. River mouths have less land outside
the line than other shores, at every size of river
([report](../research/sea-and-coast/2026-12-31-headlands-and-deltas.md)).

**2026-12-31, islands adopted as `river-inlets-and-chained-islands-v2`; the rest of its second
version designed, not tried:** islands made one by one from Earth's statistics instead of
noise, two in five in chains, because Earth's are long, parallel and in line. Candidates:
existing detail measured by region, strength by continent. A rule of drowned valleys filled by
sediment was rejected on paper: it gave eight of ten deltas none. Copying
Earth's islands as outlines was rejected by the owner, because they could be recognised
([design](../research/sea-and-coast/2026-12-31-coast-step-second-version.md)).

**2026-12-14.** [ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md) is adopted as
`river-inlets-and-islands-v1`. Explicit export and reimport keep the decision with
the author. The [paired Earth check](../research/sea-and-coast/2026-12-14-coast-adoption.md) found no lost
required gate. The desktop preview and CLI measure the imported coast on the original mesh.

**2026-12-11, a coast step at planet scale (initial trial):** against its own
coast smoothed over 25 km, Earth's coast on the 12 km mesh is 1.64 times longer, with more
land outside the line than bays inside it, and the detail sits in a few districts. A scout
build gives the full build's coastal fields but no shapes; flooding the full build's relief
only drowns; noise shapes are blobs; coast type explains 8 % of where. The sea let in along
the full build's rivers plus islands as a population of their own, both by district, reach
Earth's length (1.69), island count (668 against 620) and thin inlets
([report](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md)). Open: the values, large islands, the second
build's rivers, and the coast below 12 km. Proposed as an optional step with one strength,
written as a new source map; its gates on Earth's land are met on three seeds ([ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)); the decision followed on 14 December.

**Evidence / reason to revisit**

[Coast detail report](../research/sea-and-coast/2026-10-11-regional-coast-detail.md). Revisit when coast type or sea-level
history is modelled, or when authored coastal places must stay on the shore.

## T40 - A rule per node for shelf seas: enclosure or a crust definition from the plate model

**Hypothesis.** Where Earth's shelf seas lie can be read off geometry the planet already
has (enclosure by rays to land, sea width, the land envelope, distance to a second
landmass), or off its plate model (sea that no ridge made stands for flooded continent),
so shallow water can be placed by a rule per node.

**Control and inputs.** Earth on its 3.6M mesh: sea under 200 m beyond 50 km of the coast
(13.04 Mkm² in the zone) and sea without a sea-floor age beyond 100 km (36.62 Mkm², 20.2 %
shallow). The planet: the kept 3.2M ground of relief v56 with the v59 floor, 18 plates,
12,204 ridge nodes; selected nodes take 70 m.

**Outcome.**
- The best enclosure rule (enc1000 by coast distance) selects 13.09 Mkm² against 13.04 and
  overlaps 45 % of Earth's shallow area at precision 0.45. On the planet it adds 8.19 Mkm²
  and takes S1 to 6.503 % (band 6.18–9.75) but FS1 to 3.160 (band 7.48–11.20).
- 91.5 % of the planet's sea lies on one of its ridge's two plates and 99.99 % is reachable
  from a ridge over sea; what no ridge made is straight-edged wedges in open ocean.
- On Earth the envelope `env600` has recall 0.369 and precision 0.595 against no age beyond
  100 km, land on the line from the ridge 0.222 and 0.354, a trench between 0.024 and 0.032.
  Earth's no age holds undated deep basins.
- Shelf at 69 m beyond 600 km of the continent's edge has precision 0.70 on Earth's true
  edge and 0.34 on the predicted one. On the planet it adds 5.26 Mkm² and takes S1 to
  5.657, FS1 to 3.310 and FS2 to 30.883, with 71 % of it on floor deeper than 2 km today
  and a step of 1,127 m/km.

**Diagnosed cause.** Enclosure finds where Earth's shelf seas lie but also its deep enclosed
basins on oceanic or thinned crust; the planet's enclosed basins are low-latitude and deep,
and its plate model carries no history of rifted margins from which to tell flooded
continent from basin.

**Disposition.** Not adopted. Which enclosed basin is shallow is history the planet does not
have, so an authored sea area sets it and the default is a seeded draw at Earth's frequency
by latitude ([catalog D21](sea-and-coast.md),
[report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#decisions)). Revisit with a continental
block drawn from the plate history, to which Earth's edge rule would then apply
([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#3-crust-definitions-on-earth-and-on-the-planet-p3b)).

## T41 - Widen the shelf-sea class by coast class, and a flat chance of 0.5 for the basin draw

**Hypothesis.** The planet's shelf is shorter than Earth's by coast class, so widening each
class to Earth's width closes the shelf share; and a flat chance of 0.5 per enclosed basin
is a fair default for the draw.

**Control and inputs.** Shelf widths by class on Earth and on the planet (coast 141,719 km
passive and 113,782 km shelf sea on Earth, 152,834 and 54,682 km on the planet); the same
kept 3.2M ground; 20 seeds of the draw under each chance.

**Outcome.**
- Only the shelf-sea class is narrower on the planet (median 68.8 against 93.8 km); the
  polar shelves are wider and the passive coasts match. Widening it adds 0.462 Mkm² (0.133 %
  of the sea): S1 4.139 to 4.273. Its largest step is 542.9 m/km against 269.8, over the
  bound of 412.
- A flat chance of 0.5 adds 4.42 / 6.16 / 7.89 Mkm² and takes S1 to 5.41 / 5.92 / 6.42 %
  (the latitude split: 2.62 / 4.36 / 6.80 Mkm², 4.90 / 5.40 / 6.10 %), but puts more of it
  in the low latitudes, where Earth's frequency is lowest.

**Diagnosed cause.** The planet's miss is in the length of its coast (4,257 km of northern
polar coast against 32,995 km; 54,682 km of shelf-sea coast against 113,782 km), not in the
width of its shelves. Latitude is the only basin measure that moves Earth's frequency.

**Disposition.** Neither adopted. A wider shelf-sea class would need blending across
segments before a port. The part of the miss that is the drawn world's coast is accepted for
now ([accepted for now](../strategy/accepted-for-now.md#36-the-shelf-share-on-the-drawn-world),
[report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#7-shelf-length-by-coast-class-p3c)).
