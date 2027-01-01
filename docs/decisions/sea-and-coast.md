# Decisions: Sea floor and coast

The sea floor of the planet, its shelves and islands, the optional coast step, and the coast
detail of zoomed maps. Reports: [research index](../research/sea-and-coast/README.md).
Open work: [TODO](../../TODO.md).

## What holds now

**Sea floor** (relief `sphere-mesh-stream-power-v73`, `pipeline/planet_sea_floor.py`;
[ADR-0153](../adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md),
[ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md),
[ADR-0186](../adr/0186-the-sea-floor-follows-earths-depth-by-age.md),
[ADR-0189](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)). It is a display
product: only the volcanic islands read it. A change to it leaves drawn land, rivers and lakes
identical, but needs a new relief identifier. The floor is made in this order:

1. Floor depth by plate age; shelf, slope and rise by margin type; trenches.
2. Ocean plateaus; seas behind narrow openings and island arcs.
3. Fabric in the plate frame: flow traces, fracture zones, ridge axis, seamounts, plains.
4. Enclosed shallow basins, island arcs, continental fragments, hotspot tracks.
5. Authored sea areas, which override the rest. The volcanism stage adds islands afterwards.

**Coast.** A build keeps the drawn coast exactly. Two tools refine it:

- The [coast step](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
  (`inlets-headlands-coves-and-islands-v3`, `pipeline/coast_step.py`) proposes inlets, headlands,
  coves and islands at 12 km and writes a new source map. Command: `map-maker world coast BUILD
  --output NEW.svg`; in the app, "Improve coast" in the World tab.
- Regional levels add nested detail below the drawing's precision
  ([D29](#d29--regional-coast-detail-domain-warped-drawn-coast-terrain-coupled-or-vector-subdivided-coasts)).

**Gates** ([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md),
`python -m benchmarks.planet.scorecard`), 3.2M-node builds of relief v70, seeds 20261006 (main)
and 1337. Distances are measured past the shelf edge; the far sea lies 200 km and more past it.

| Gate | Earth | Band | Main | 1337 |
|---|---:|---|---:|---:|
| S1 shelf share of the sea | 7.08 % | 6.18–9.75 | **5.92** | **4.71** |
| FS1 far sea 200–3,000 m deep | 8.53 % | 7.48–11.20 | **6.41** | **6.09** |
| FS2 far sea 5–6 km deep | 26.2 % | 19.23–30.32 | 25.15 | 26.81 |
| FS3 far sea 4–5 km deep | 39.4 % | 34.56–45.53 | 42.98 | 43.35 |
| FS4 median depth, 0–25 km | 471 m | 343–521 | 511 | **535** |
| FS5 median depth, 25–50 km | 1,532 m | 1,067–1,708 | 1,706 | **1,724** |
| FS6 median depth, 50–75 km | 2,419 m | 1,791–2,701 | 2,637 | 2,642 |
| FS7 median depth, 100–150 km | 3,459 m | 2,787–3,838 | 3,464 | 3,469 |
| FS8 median depth, 300–500 km | 4,336 m | 3,844–4,790 | 4,108 | 4,235 |
| FS9 p10 / p50 / p90, 800–1,200 km | 3.4 / 4.6 / 5.5 km | see reference | passes | passes |

Bold figures miss. On stitched relief v73 FS5 also misses on the main seed (1,722 m; 1,728 m on
1337): river sediment widens the shelves at other mouths
([report](../research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)). Every miss is
[accepted for now](#accepted-for-now). The owner closed the sea floor for now; the sections below
name what reopens it.

## D21 — authored shelf/slope/basin bathymetry and mixed-layer ocean hypotheses

**Depth by age.** Ridges stand at 2,765 m, the floor sinks by 298 m per root of a million years,
and old floor levels off towards 5,537 m. A long wave of 276 m, growing to 587 m with age, gives
the spread. Both are fitted to Earth's floor (Seton 2020 ages, ETOPO 2022). GDH1 was rejected: it
deepens to 5.6 km where Earth's median levels at 5.0–5.1 km
([by age](../research/sea-and-coast/2026-11-26-sea-floor-by-age.md),
[refit](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).

**Margins.** Each coast point gets a shelf, slope and rise, blended between passive and active type
and shorter on small land. Passive margins come out at 31, 75 and 125 km (Earth 31, 75 and 131),
and their median depth stays within 250 m of Earth's out to 500 km. Where several coasts reach a
node the shallowest floor stands; otherwise the floor steps by up to 4.7 km. A
trench lies 110 km past the shelf edge where the land's plate advances, and fades off shelves wider
than 100 km. Rejected: one fixed 90 km wall (depths of 200–3,000 m then cover 6 % of the sea, Earth
17 %), a wall down to the trench's own depth, and a passive rise of 260 km.

**Fabric.** Earth's floor sampled at 12 km still reads as Earth, mostly by lines along the
spreading direction. So the texture is drawn in the frame of each plate pair. Isotropic hills and a
random depth spread were rejected: they put 3.6–4.9 times as much roughness at 160–1,000 km as
at 24–160 km (Earth 0.9–1.2). Both flanks of a ridge share one pair, taken from the lower-numbered
plate; one of 32 opening boundaries has no ridge under that rule
([ceiling test](../research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md),
[prototype](../research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md),
[ridge pair](../research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)).

**Enclosed basins.** An enclosed basin of 50,000 km² or more is shallow by a seeded draw: chance
0.28 below 40° of latitude and 0.69 from 40° up, as on Earth (9 of 32 and 25 of 36). Only latitude
tells Earth's shallow basins from its deep ones. An authored sea area overrides the draw. No rule
per node works ([T40](#t40---a-rule-per-node-for-shelf-seas-enclosure-or-a-crust-definition-from-the-plate-model),
[report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md)).

**Provinces**, fitted to Earth over 20 seeds
([plateaus](../research/sea-and-coast/2026-12-04-ridge-born-plateaus.md),
[tracks](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md),
[fragments](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md),
[arcs](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)). Arcs, fragments
and tracks lift the floor to 300 m deep at most, so they never add shelf.

| Province | Planet | Earth |
|---|---|---|
| Plateaus born at a ridge: radius, depth of the top | 437 km, 2,734 m | 428 km, 2,900 m |
| The same: share of the convex hull filled | 0.73 | 0.54 |
| Hotspot tracks: width of the chain at half height | 60 km | 48–60 km |
| Continental fragments: share of the far sea | 1.64 % | 1.63 % |
| Island arcs: distance behind the trench axis | 160 km | about 150 km |
| The same: depth of the top | 1.70 km | 0.4–1.9 km |

Plateaus drawn as chains of domes were rejected: the owner found their outlines unlike Earth's.

**Authored depths.** A drawn sea area sets its floor (shelf sea, marginal basin, deep basin and
so on), and its target depth is met within 1 m wherever the area alone governs at least 20 nodes.
The separate bathymetry product was removed: it knew no plate age and nothing read it. Using depth
for ocean heat or currents is only an idea; a display depth is not a water volume, a mixed-layer
heat capacity or a circulation.

**Reopens with:** shelf seas far from the coast or a province of submerged continental crust (S1,
FS1); flanks for volcanic islands or a refit of active margins (FS4, FS5).

## D29 — regional coast detail: domain-warped drawn coast; terrain-coupled or vector-subdivided coasts

**Below 12 km** ([ADR-0090](../adr/0090-regional-coast-detail-below-drawing-precision.md)).
Regional levels smooth the drawn coast by 0.3 drawing units and shift it with nested octaves of
noise, from 8 units down. The shift is at most 0.6 units and a quarter of each wavelength, so
zooms nest and no overhangs form. A world that states its `coast_detail_km` is not smoothed and
gets only finer octaves. `map-maker world refine-coast` writes that coast as a new source map
([ADR-0095](../adr/0095-export-the-refined-coast-as-a-source-map.md)). Roughness is the same on
every coast. Midpoint subdivision of the outline was rejected: it needs a seed per segment, can
cross itself and does not nest
([report](../research/sea-and-coast/2026-10-11-regional-coast-detail.md)).

**At 12 km: the coast step**
([ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)). It is
optional. The author keeps the decision: the step writes a new map, and building that map adopts
it. Strength runs from 0 to 2. What it adds, by districts as on Earth, and less where the coast is
already detailed:

- Inlets along the finished build's rivers (1,500 km² and more), stronger where ice once stood.
- Headlands and coves from one maker, because Earth's shore stands out and falls back alike
  (2.42 and 2.43 km² per km of coast).
- Islands one by one, many of them in chains, from Earth's sizes, shapes and spacing.
- The inlets' rivers, saved as drawn rivers that the next build holds, at most 448 of them.

| Strength 1, three seeds on Earth's 25 km line | Step | Earth |
|---|---:|---:|
| Coast length against the smooth line | 1.63–1.65 | 1.64 |
| Bays, km² per km | 2.53–2.65 | 2.89 |
| Land outside the line, km² per km | 3.56–3.61 | 4.13 |
| Land bodies near the coast | 425–439 | 467 |
| Inlets that keep a river of half the size (gate 80 %; one seed) | 81 % | |

Aethelara keeps 82 %. Without held rivers Earth's share is 73 %, with only the 128 largest held
75 % ([held rivers](../research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)). A build on the
stepped coast of Earth lost no required gate, and S1 and FS4 came inside their bands
([adoption](../research/sea-and-coast/2026-12-14-coast-adoption.md)).

Rejected:

| Alternative | Why |
|---|---|
| Flood the full build's relief | Only drowns; 5–8 times Earth's bay area |
| A coarse scout build | Right fields (correlation 0.99), no shapes: 1–5 % more coast |
| Islands and bays from noise | Blobs, 2–3 times the area; Earth's are long and in line |
| Place detail by coast type alone | Type explains 8 % of where it lies |
| Change the coast inside the build | Takes the drawn coast out of the author's hands |
| A rule for deltas at 12 km | Earth's mouths have less land outside the line than other shores |
| Copy Earth's islands | The owner refused: they could be recognised |

Sources: [trial on Earth](../research/sea-and-coast/2026-12-11-coast-step-on-earth.md),
[second version](../research/sea-and-coast/2026-12-31-coast-step-second-version.md),
[headlands and deltas](../research/sea-and-coast/2026-12-31-headlands-and-deltas.md).

**Limits.** Existing detail is measured for the whole world, not by region. Chains do not follow
mountain ranges. Inlets are one node wide (bays 23 × 88 km, Earth 42 × 43 km). A third of the
inlets have no held river. The second version's report holds designs, not built, for a regional
measure, strength by continent and coast types below 12 km (fjords, skerries, barriers and
lagoons, rocky shores).

## Trials that failed

## T40 - A rule per node for shelf seas: enclosure or a crust definition from the plate model

**Idea.** Read off geometry, or off the plate model, where the shallow seas lie.

**Result.** The best enclosure rule selects Earth's shallow area (13.09 against 13.04 Mkm²) but
overlaps only 45 % of it: half of what it picks is deep. In the plate model 91.5 % of the sea lies
on one of its ridge's two plates, so no sea is left that no ridge made. Crust found from ridges,
trenches and the land envelope places shallow water with precision 0.34 (0.70 on Earth's true
continental edge). On the planet, 71 % of the shelf it adds lies on floor deeper than 2 km, with
steps of 1,127 m/km.

**Cause.** Which basin is shallow is history that the planet does not have. Hence the draw by basin
and the authored sea areas. **Reopens with** a continental block kept through the plate history
([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#3-crust-definitions-on-earth-and-on-the-planet-p3b)).

## T41 - Widen the shelf-sea class by coast class, and a flat chance of 0.5 for the basin draw

**Result.** Only the shelf-sea class is narrower than Earth's (median 69 against 94 km). Widening
it adds 0.13 % of the sea and a step of 543 m/km (bound 412). A flat chance of 0.5 brings S1 to
5.41–6.42 % instead of 4.90–6.10 %, but puts the shelf in low latitudes, where Earth has least.

**Cause.** The planet's coast is short; its shelves are not narrow. Neither was adopted
([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#7-shelf-length-by-coast-class-p3c)).

## Accepted for now

**S1, shelf share: 5.92 and 4.71 % (band from 6.18 %).** The drawn map's shortfall, not the
generator's.

- The drawn coast is 1.24 km per 1,000 km² of sea, Earth's 1.67. At Earth's density S1 would be
  7.94 and 6.32 %. Most is missing in the north polar coast (4,257 against 32,995 km) and along
  shelf seas (54,682 against 113,782 km).
- On Earth's own coastline the generator gives 6.52–8.32 % over eight floors, always inside the
  band. Shelf area per km of coast is 47.5 and 37.9 km² (Earth 42.4). About half of that shelf
  lies where Earth's does.
- Tried: T40, T41. Over 20 draws of the basins S1 stays at 5.01–5.80 %.
- It rises when the owner draws more coast, authors shelf seas or adopts the coast step.

**FS1, far sea at 200–3,000 m: 6.41 and 6.09 % (band from 7.48 %).**

- Of Earth's 8.53 points, 2.44 stand on submerged continental crust and marginal seas without a
  sea-floor age. Earth's aged floor alone gives 6.34 %, and the planet equals that.
- On Earth's coastline the generator gives 5.85–7.31 %, under the band every time, and on one of
  two plate sets too much floor lies at 5–6 km (32.6–34.0 %). The mix of ages is worth only
  0.2–0.5 points.
- Builds with 800,000 nodes read 1.3–1.6 points higher; the cause is unknown.
- Reopens with authored or drawn far shelf seas, or a province of submerged continental crust.

**FS4 and FS5, the first 50 km past the shelf edge.** FS4 misses by 14 m on seed 1337. FS5 misses
by 14–20 m on seed 1337 and on stitched relief, and passes by 2 m on the eroded main build. Before
volcanism the main floor reads 458 and 1,422 m, so the steep flanks of volcanic islands are the
likely cause (inferred). Reopens with flanks for those islands or a refit of active margins.

**Depth by age.** The median stays within 93 m of Earth's. In floor older than 70 Myr the aim of
60 m is missed, because the provinces lift it unevenly. The tenth percentile misses by up to
947 m, from fragments that Earth's age grid leaves out.

**Smaller misses.** Two meshes of one world share about three quarters of the fragments. The
largest fragment is 1.4 times Earth's. Near trenches 9.2 % of the sea lies at 200–3,000 m (Earth
8.2 %). Arcs lift a trench axis by up to 1.0 km at a few nodes. Sea within 200 km of a shelf edge
covers 16.4 % (Earth 20.8 %), which follows from the short coast.
