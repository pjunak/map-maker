# Ordered terrain implementation plan

Updated 2026-12-30. **Active milestone: M6, nested deterministic regional and local
maps.** Map views run alongside it. The plan is world-first: one whole-planet
relief, made by uplift and erosion on a sphere mesh, feeds climate, map views and
regional zoom ([decision D00a](../decisions/README.md)).

Keep one active milestone and at most one experiment needed to choose its next
step. This file owns execution order. [TODO](../../TODO.md) keeps the feature
backlog, and [status](../status.md) records what works now.

At the owner's request a **living-world track** runs beside the active milestone:
land cover, a generated history from authored peoples, persons, notes and tools
for tabletop play. Its research (2026-11-10 to 2026-11-18) is complete, its
decisions are accepted as ADR-0157 to ADR-0175, and its foundations, every rule of
a century of history, names and pages, land cover and instances are built. It has
its own [plan](living-world/README.md) with work packages that may run beside
terrain work; the limit of one experiment applies to terrain.

## Milestones

| Milestone | State | Deliverable | Completion evidence |
|---|---|---|---|
| **M1** | retired (ADR-0179) | Context-bound local rough terrain: one landmass, AEQD (ADR-0084), removed with the local composed generator. | Evidence. |
| **M2** | implemented, experimental | **Whole-planet relief** (ADR-0085), with geology recipes as uplift and erodibility. Includes plates, volcanism, sediment basins and ocean floor. `map-maker world planet` exports a GeoTIFF, a mesh archive, rivers and lakes. | Coast invariant, descending receivers, isotropic flow, mesh-converged statistics, deterministic repeats. See the [planet guide](../world-planet.md). |
| **M3** | implemented, experimental | **Provisional climate:** seasonal temperature, winds from land–sea pressure contrasts with rain where air rises and where it flows poleward in the subtropics (ADR-0176 to ADR-0178), moisture with orographic lift and, below the moisture mesh, linear-theory orographic rain (ADR-0125), runoff, land cover (ADR-0168) and Köppen; ice sheets from mass balance and shallow-ice flow (ADR-0093). | Controlled windward/leeward and coastal/interior responses; closed water budget ([report](../research/climate-and-water/2026-10-08-continentality-and-koppen.md)). |
| **M4** | partly implemented | **Coupled, inspectable workflow:** runoff-weighted erosion and lakes (done); a World-tab stage with cancel and stale state (done); a single map view with background jobs and drill-down through every level (ADR-0089); guided steps with geology edited in place and following world edits (ADR-0096, done); wonders regenerated without eroding again (ADR-0097, done); switching between two builds in one view (open). | A user can run, inspect, change an input and regenerate, and sees nonconvergence. |
| **M5** | queued | **Accepted planet parent:** a scorecard of Earth-reference gates with thresholds in `benchmarks/planet`, both seeds accepted against it, and an adoption ADR. | Every gate is met on both seeds or recorded as an accepted limit; the scorecard reruns from the repository. |
| **M6** | **ACTIVE** | **Regional and local zoom.** Region (5 km), province (1 km) and local (200 m) maps from fixed blended tiles on the sphere's own nodes, each level enriched from the one above (ADR-0086, ADR-0088); waters worked out on world-fixed cells, so overlapping and nested maps draw the same rivers, lakes and meanders (ADR-0112, ADR-0126 to ADR-0131); tiles and levels agree in height, tone and colour (ADR-0105 to ADR-0109, ADR-0113 to ADR-0124); Earth's relief, slopes, rock and rivers by the water they gather at every level (ADR-0132 to ADR-0137). Lakes and held plains on tiles follow the planet's outlets, with remnants in [accepted for now](accepted-for-now.md#agreement-of-regional-maps). Finished province windows of the same steep ground agree within 1.1 m RMS ([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)); the raw tiles under them differ more, which is [accepted for now](accepted-for-now.md#agreement-of-regional-maps). Open: window acceptance by the scorecard (see Next), and local windows on steep ground are not checked. | Overlapping and nested requests agree; inherited flow is conserved; revisits do not age terrain again (ADR-0048). |
| **Views** | implemented, experimental | **Map themes and projections** (ADR-0087): an interactive globe (zoom, grab-to-turn, ADR-0101) that shows opened regional maps when zoomed in, down to their own resolution (ADR-0103, ADR-0104), glTF globe models with opened regional maps (ADR-0102, ADR-0111), spinning globes as animated WebP (ADR-0110) and polar views; atlas, land cover, relief, climate, topographic, parchment, plates, sea-floor age, basins and geology themes. History overlays (kingdoms, towns, roads, strongholds, faiths, names) are drawn above any theme for a chosen year of a history build, with a political theme (ADR-0171, LW-I3 of the [living-world plan](living-world/README.md)). | Themes are registered once; projections are deterministic and verified against the build. |
| **M7** | deferred | Water and materials, plus selected landforms (discharge widths, lake storage, glacial, karst), when integrated results show a need. | A control and a conservation ledger for each mechanism. |
| **M8** | deferred | Accepted ecology and stronger planetary models. | Traceable classifications and uncertainty. |

## Now: the gates' missing mechanisms

On 2026-12-03 three other models and a literature search were asked whether geography
needs another technique
([outside view](../research/reviews/2026-12-03-outside-view-on-geography.md)); the third also
reviewed the repository. Asked blind, all three designed this pipeline. They tie each
open gate to a mechanism the planet lacks, not to its constants, which matches the
trials that traded one miss for another. So shapes and constants are no longer tuned
against the gates. One batch adds the mechanisms. **Diagnostics come before building:**
for each gate the one-day test that decides its cost runs first
([the review's D1 to D4](../research/reviews/2026-12-03-outside-view-on-geography.md#9-a-third-model-blind-and-with-the-repository)).
The letters are the report's:

| Gate | Order of work | Cheap test first |
|---|---|---|
| Sea floor | Relief v57 ([ADR-0186](../adr/0186-the-sea-floor-follows-earths-depth-by-age.md)) has landed on 800k evidence: seed 1337 fails only S5 and S6, seed 20261006 only S5, near-margin medians that lie shallower at 800k than at 3.2M, as on v56; its plateau outlines were replaced by ridge-born plateaus (relief v63, below). The floor is built in the plate's own frame ([ADR-0189](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)), ported in packages, each checked by recombining the floor on the kept ground of a 3.2M build (v56, from the basins on v62); 3.2M builds exist for relief v62 and v68, none for v63 to v67. Package 1, the ridge frame and the deep floor's texture, is in (relief v58). Package 2 is in (relief v59): margins by type and land-part size, fitted to Earth's measured margins (passive shelf, slope and rise medians 31, 75 and 125 km against Earth's 31, 75 and 131 km; the median depth past a passive shelf edge within 250 m of Earth's to 500 km), the coastal trench on the side the land's plate moves to, with the margin as its inner wall, and the shallowest floor standing where several lands' margins meet. Out of band by decision, with no term added for them: the shelf share (4.14 % against 6.18–9.75 %), the far sea at 200–3,000 m (3.37 % against 7.48–11.20 %) and at 5–6 km (30.84 % against 19.23–30.32 %), and the median depth 0–25 km past the shelf edge (523.1 m, 2 m above its band). Earth carries its shallow share with shelf seas (flooded continental crust in narrow and polar seas), polar shelves and more coast (1.67 km per 1,000 km² of sea, the planet 1.24), which margins of Earth's length do not make; package 1 met the gates with margins three times as long as Earth's. Active margins lie 224–409 m too deep beyond the trench's axis (open). Three analyses of the shelf seas answered how package 3 starts ([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md)): no rule per node finds Earth's shelf seas (enclosure selects deep sea for half of what it selects; the planet's plate model has no sea that no ridge made; no crust definition from ridges, trenches and the land envelope places shallow water well enough, precision 0.34 as a depth rule), and on the planet both flood every enclosed basin. Which enclosed basin is shallow is history the planet does not have, so an authored sea area sets it ([ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md)) and the default is a seeded draw, basin by basin, at Earth's frequency by latitude (0.28 below 40°, 0.69 from 40° up). **That default is in the product (relief v62, [report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#9-the-default-in-the-product-relief-v62)):** each enclosed basin of 50,000 km² and more is drawn shallow or left deep by the seed, and an authored sea area with a setting other than automatic overrides the draw for its water; on the kept ground over 20 seeds it adds 3.02 / 4.47 / 5.77 Mkm² (min / median / max) and takes the shelf share to 5.01 / 5.43 / 5.80 %, below its band in every seed, the far sea at 200–3,000 m to 3.49 / 3.57 / 3.69 % and at 5–6 km to 30.67 / 30.74 / 30.80 %. **The ridge-born plateaus are in the product (relief v63, [report](../research/sea-and-coast/2026-12-04-ridge-born-plateaus.md)):** six provinces of massifs per 123.2 M km² of sea 35 to 140 Myr old and over 500 km from land (Earth's density), laid out in the frame of the ridge pair and fading out towards the other side of it; on the kept ground over 20 seeds the radius is 437 km, the top 2,734 m and the flank 87 km (Earth 428 km, 2,900 m, 91 km; the outline's solidity 0.73 against 0.54 does not move), FS1 3.62 % at the median and the largest step at a changed node 131 to 401 m/km. No province kept a conjugate half then, because the ridge frame gave a ridge's two flanks reversed pair numbers. **The frame's fix is in (relief v64, [report](../research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)):** the ridge is taken on the lower-numbered plate of each boundary, so both flanks share one pair, one pole and one set of segments; ridge length with two flanks wider than 500 km rises from 1.9 to 47.4 %, conjugates are kept in 7 of 20 seeds, and no gate changes side. Depth by age is the one reading that got worse (accepted for now; its refit is package 4's). **Hotspot tracks with head plateaus are in (relief v65, [report](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md)):** laid on the finished floor as its last step, so they make nothing shallower than 200 m; on the recombined floor FS1 rises from 3.723 to 4.630 % (still under its band) and FS2 falls from 30.544 to 27.717 %, inside its band on the own seed and on all 20 seeds. **Continental fragments are in (relief v66, [report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md)):** slivers of continental crust off passive coasts at Earth's count (14) and area, standing off any land and lifting floor to no shallower than 300 m; on the recombined floor FS1 rises from 4.630 to 6.330 % (still under its band; S1 does not move). **Island arcs are in (relief v67, [report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)):** a frontal arc behind each ocean-ocean trench and a remnant arc past its back-arc basin, at Earth's crest, top and width, lifting floor to no shallower than 300 m; on the recombined floor FS1 rises from 6.330 to 6.963 % (still under its band of 7.48 %; S1 does not move). Package 3 is complete. What stays short of the shelf share is the drawn world's shorter coast, not the generator's shelves ([accepted for now](accepted-for-now.md#36-the-shelf-share-on-the-drawn-world), [ADR-0189 revision](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-package-3-starts-with-enclosed-basins-drawn-one-by-one)). **Package 4 is done and the port is complete (relief v68, [report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)):** the depth for age and the long wave are refitted to Earth's median by age on the corrected frame (mean signed miss +74.4 to +2.1 m; worst p10 / p50 / p90 miss 947 / 93 / 377 m), and both seeds are built at 800k and 3.2M nodes. On the 3.2M builds FS2 is inside its band (25.14 and 26.94 %), no sea gate left its band against v62, and the drawn land, rivers and lakes are unchanged. **The sea is closed for now:** S1 (5.89 and 4.68 %) is the drawn map's own, tested directly (on Earth's own coastline the generator's shelf share is 7.21 % at the median of eight floors, inside the band); FS1 (6.42 and 6.02 %, Earth's submerged continental crust and marginal seas) and seed 1337's FS4 and FS5 (13 and 21 m past their band) are accepted for now with their numbers ([accepted for now](accepted-for-now.md)); they reopen when the owner draws more coast or authors shelf seas, with shelf seas far from the coast or a province for submerged continental crust, and with the volcanic islands' flanks or the active margins; the sea's open items stand in [TODO](../../TODO.md). **Read at 3.2M on both seeds (relief v62, [relief v62 at 3.2M nodes](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)):** the shelf share is 5.89 and 4.69 % and the far sea at 200–3,000 m 3.34 and 3.54 %, both below their bands as on the plate-frame floor recombined, the drawn basins lie 100 % under 200 m, and the far-sea area differs from the recombined floor's (264.3 against 275.8 M km² on main) by the volcanism stage's islands and shallow tops (explained in the plateaus report). | S0: Earth's floor at the planet's mesh, and Earth's residual laid along the planet's ridges. Done on 2026-12-03 ([report](../research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md)): Earth reads as Earth at this mesh. The prototype followed on the same harness ([report](../research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md)): at ocean scale it reads as a sea floor, and of the far-sea gates it scores all pass but the share at 200–3,000 m (5.0 % against 7.48–11.20 %), which is short in every setting and is not to be closed by tuning counts. Package 2 measured its margins against Earth's by coast segments and by depth past the shelf edge, by margin type, and Earth's shelf by margin class. Then (packages 3 and 4, the review's D3, both done): each province recombined on the kept 3.2M grounds one part at a time, with and without the broad long wave, each scored with the far-sea area held fixed beside the official count, and shallow area reported in km² by setting. The shelf analyses ran on Earth's 3.6M mesh and on the kept 3.2M ground of v56 with the v59 floor: node rules and crust definitions scored against Earth's shallow sea, Earth's 68 enclosed basins against the planet's 55, and a 20-seed draw scored on the three depth gates, the far-sea area and the step test. The draw was then built (relief v62) and scored the same way on the product's own floor; its largest step at a changed node is 512.8 m/km, the flank of a shallow patch the floor already held, which is open in [TODO](../../TODO.md). |
| Regional agreement | River lines drawn in stretches between confluences, so they do not depend on which branch continues (Z2, done on 2026-12-03, [ADR-0112](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches); ranking by the planet's area and a world-fixed course for inherited rivers were tried and rejected); lakes with their outlets and held plains carried into level-1 tiles (Z1, done on 2026-12-03: each open lake leaves by the planet's outlet, [ADR-0086](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet); a held plain and the land on its way out stay at or below the planet's plain, [ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do)). D1 is answered ([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)): on steep ground overlapping province tiles differ by 19–100 m RMS and part at small streams, rarely at drawn-river size (1 of 22 at 200 km²), diverging in their first erosion runs from identical inputs; finished province windows of the same ground agree within 0.3–1.1 m RMS, with the same courses and no visible blend band. So the general tile rework is parked and the raw-tile disagreement accepted for now. The planet's steep-channel and snowline terms in the tiles and a changed start fit of their correction were tried and not adopted. Landed: within a parent lake's outline the parent's level holds the water, so a window whose routing rim cuts the lake's bed no longer drops it (tiles v44, [ADR-0092](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water)). Accepted for now: river heads that start further down in a window whose reach cuts off part of their catchment, and the pond test's dependence on where inflows enter; these and the other remnants are in [accepted for now](accepted-for-now.md#agreement-of-regional-maps). Remains: whether the tiles' own ground drains lake 115 beyond the routing reach (a run of 4.8 GiB), local (level-3) windows, and the regional gates on refreshed windows in the scorecard. **Read at 3.2M (relief v62, tiles v45, [relief v62 at 3.2M nodes](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)):** finished windows of the same ground agree within 0.5–1.5 m RMS with the same courses, a big river keeps one course through levels 1 to 3, and three lines are accepted for now (rivers drawn in one window only, level-1 and level-2 courses 1–3 km apart on a steep crest, a lake's outflow drawn about 20 km from the planet's outlet). | Z1 and Z2 were checked on the two traced confluences, drawn 306 m and 232 m apart at four line points each (now alike); the basin ponded 72 m high (now no pond above 5 m on four of six traced tiles, four lake-shore nodes on the other two); one lake district (its lakes on the three Aethelara tiles leave within 0.9–3.4 km of the planet's outflow link, 17.5–227 km before). D1 ran on 2026-12-03 on a 3.2M-node planet of v56: the 2026-11-10 steep pair (now lowland, no split), four summit pairs of province tiles and a region pair followed stage by stage, controls without the fit, three finished windows per pair, and the window waters of five planet lakes and three basin floors. |
| High ground | Three analyses of existing builds (L0, [report](../research/relief/2026-12-03-where-high-ground-is-lost.md)): the eroded relief copies the forcing's belt layout; almost no high ground sits on depression fill; the plate layout is not what gathers the main seed's high ground. Belt continuity in the forcing (L3) reached 47 %, not the 50 % asked for ([follow-up](../research/relief/2026-12-03-where-high-ground-is-lost.md#follow-up-the-forcings-continuity-put-to-the-test)). The coast's shape is not what holds range continuity down ([second follow-up](../research/relief/2026-12-03-where-high-ground-is-lost.md#follow-up-what-a-drawn-coast-can-meet-and-margin-ranges-on-a-smooth-arc)); margin ranges on a coast smoothed at 150 km (`L3m`) are the first forcing change that raises continuity and high ground without rough lowland. Order (1) is answered ([report](../research/relief/2026-12-04-coastal-ranges-against-earth.md)): the smaller of the two large landmasses stands lower on main because the late swell pulse falls by chance on the larger one, and on 1337 because its belts are margin ranges at half the height per uplift of interior orogens; the basin fill costs 0.6 and 0.8 points of R11 at 400 km; one authored province smoothed the uplift of all land, a defect now fixed (relief v60: a province changes the forcing only across its own transition). (2) is settled: a crest at a set distance inland passes at 284 and 396 km but not at Earth's (Earth's first crest behind a trench coast stands at 138 km), so the distance and width stay Earth's. **The crest in Earth's shape is in the product (relief v61, [ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)) with the continuity changes as one change:** on a leading coast the margin range is one crest, and plate belts hold one height along strike with a closing rate smoothed along the boundary. Against today's product every high-ground figure at 200k moves toward Earth or holds on both seeds, except R7 and R9 on 1337; continuity at 400 km stands at 41.0 on main and 42.8 on 1337 against Earth's 42.9. The margin's rock weight is the old band's (the crest in the rock texture softened its own rock and took back half the gain), and the generated ranges' rock gives way under a drawn range ([ADR-0185 revision](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md#revision-2026-12-04-the-generated-ranges-rock-gives-way-under-a-drawn-range)). Tested and not adopted ([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md)): bridging or smoothing the leading gate further (the planet's leading coast already runs as long as Earth's trench coast by coast share; Earth's one long trench coast is the Andes), and sharing the crest's volume by stretch length (rough land falls, the crests stand no higher). **What stays, accepted for now without a mechanism:** continuity at 400 km on main, and the height of coastal crests (about 2 km against Earth's 3.8 km median), see [accepted for now](accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests). (3) the late lift tied to ranges is held at every share (30 to 100 %): rough lowland, continuity and land above 2 km gain, broad high ground (R9), land above 1 km, flat land and the coastal belt lose, so one volume cannot do both. Closed basins as base levels and a chosen plate layout (L4) are set aside. **Read at 3.2M (relief v62, [relief v62 at 3.2M nodes](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)):** every short high-ground figure is closer and none is worse; continuity at 400 km 41.5 on main (band from 42.0) and 42.1 on 1337, the coastal belt 17.1 and 16.6 and still short, ranges above 1,500 m on 27.5 and 27.1 % of leading coasts against Earth's 28.4 % on the same measure, crest height and the first crest's place accepted for now, and seed 1337's terminal lake at 800k an open lake at 3.2M. **Collision highlands are in (relief v69, [ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md), [report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md)):** broad high ground behind long collisions on the overriding plate, with the swell's land share fixed at 27 %. On the 3.2M builds every high-ground gate is inside its band on both seeds (v68 failed four and five); on Earth's own land at 3.6M one ground of two passes them all. The owner's blind quiz found two tells the gates do not score: thin high strips (four to seven times Earth's, a quarter to two fifths fewer on v69) and valleys without grain; they are the next steps. **Researched after v69 ([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md)):** margin crests make 49 to 80 % of the strips left; lowering them alone loses range continuity and high land on one of Earth's land grounds, so a two-class margin with at most one broad cordillera comes next; a scalar rock fabric does not give the grain. | (1) was the land's diagnostic (the review's D2 and the rest of D4): analyses of kept builds, a comparison of the forcing with and without the province's smoothing, no erosion. (2) was scored on the forcing's continuity at 3.2M without erosion, then in one 200,000-node build per seed against Earth on its 225k mesh, with Earth's coastal ranges measured on its 3.6M mesh for distance and width. Nothing is ported before its 200k build holds rough lowland (R8) no higher than today: met by the crest in Earth's shape (R8 8.3 and 9.3 against 9.7 and 9.8). The stretch lengths of Earth's trench coasts (3.6M mesh) were set against the planet's gate at 200k and in the 3.2M forcing, the crest's volume shared by stretch length was built at 200k, and a share of the late lift tied to the ranges was built at five shares. The port into the product was checked at 200k beside today's product, the prototype and Earth; why it first gained less was found by putting today's rock texture and basins back one at a time. At 800k, both seeds before and after, the figures move the same way (R11 at 400 km 36.0 → 42.8 and 38.3 → 43.4; land above 2 km 1.7 → 3.0 and 2.1 → 2.6 %); seed 1337 gains a terminal lake of 0.60 M km² behind a coastal range that now runs unbroken. The gate and the lakes are read on the next 3.2M builds. |

The three lines take turns in the one place for heavy runs. Left for the return after
the gates (step 7): deposition with lateral spread, a late high base level for the
coast, non-overlapping catchment tiles, the rain, and a screening of the constants.
Not adopted: another grid, moving continents, a learned generator.

## Next

In order. Open details are in [TODO](../../TODO.md), what already works is in
[status](../status.md), and each step's reasons are in its ADR and dated
report; the history of finished steps is in Git.

1. **Authored geography.** The optional [coast step](../research/sea-and-coast/2026-12-14-coast-adoption.md)
   is available from a completed planet. Finer coastal detail remains regional.
   The local composed generator is gone (ADR-0179). What it
   let the user draw comes to the planet path, together with control of the sea
   floor, as one change of the geology recipe (version 3). It was designed and
   trialled on 2026-11-24 and 25; the ADRs and dated reports land with the packages,
   in this order:
   - (the recipe, version 3, carries all of these since
     [ADR-0181](../adr/0181-geology-recipe-version-3.md), and the planet builds its
     sea profiles since
     [ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md) and its river
     courses since [ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md)
     and its lakes since [ADR-0184](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md)
     and its ranges since [ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md);)
   - river courses on regional tiles: a tile's course falls no faster than the
     planet's (tiles v39) and stays above its exit with its banks above it (v40);
     open: closed lakes on volcano flanks held far below a tile's ground
     ([drawn river courses](../research/authoring/2026-11-25-drawn-river-courses.md#a-course-beside-ground-that-drains-elsewhere));
   - ranges, still open: a single ridge drawn beside a plate belt (the belt's
     rivers hold stretches down; regional maps show its crest 9–11 % above the
     planet's), and regional maps over a range on a 3.2M planet and at level 3
     ([drawn ranges](../research/authoring/2026-11-26-drawn-ranges.md));
   - sea realism, as one relief version (v57): depth by age, broad rises on the old
     floor, a few plateaus, basins behind island arcs and narrow openings. Landed,
     built and measured at 800k and on the four-shores example at 400k; not yet built
     at 3.2M. The owner compared four plateau outlines on 2026-12-02 and found none
     close to Earth's; the version landed with the least bad, and the look continues under
     [Now](#now-the-gates-missing-mechanisms).
2. **Tidy the planet path.** Window relief and waters move from
   `adapters/planet_region.py`, and meander geometry from
   `adapters/planet_natural.py`, into the pipeline, so the M6 fixes are tested
   without drawing. Map probes now go through the application layer and
   `MapViewport` lives with the rendering adapters (the build fingerprint follows both,
   [ADR-0187](../adr/0187-a-build-fingerprints-only-the-sources-that-can-run-in-it.md)).
   Lakes and ice still run inside the making of the ground; apart from it, a kept
   ground would outlive changes to them too
   ([ADR-0188](../adr/0188-a-planet-build-can-start-from-a-kept-ground.md#refinements)). Shorten [status](../status.md), and the update
   checklist and file inventory together with the living-world track.
3. **Scorecard.** `benchmarks/planet` gains one command that scores a build, and a
   regional window, against Earth with a threshold for each gate. A planet-wide
   figure must lie within Earth's own figure with each large continent or ocean left
   out in turn, widened by a tenth; each landmass of at least 17.4 M km² must lie
   within the range of Earth's large continents. The owner's choice of 2026-11-25:
   sea-floor depths, high ground and the agreement of regional maps are gates; steep
   ground, rough lowlands, the coastal belt, great river basins and the rain are
   accepted for now, each within a bound. Every such item, with its figures, what was
   tried and what would reopen it, is in [Accepted for now](accepted-for-now.md). The first package is built: the rule, the
   reference file and the relief and sea gates
   ([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md),
   [report](../research/relief/2026-11-25-planet-scorecard.md)). Still to come: water and
   climate gates, the tools that rebuild Earth's caches, and the regional gates,
   whose figures still date from planets of v31 to v52.
4. **M6 regional and local zoom** (active), judged by the scorecard. The confluence fix
   (Z2) and the two on held plains and lake districts (Z1) are done, with Z1's remnants in
   [Accepted for now](accepted-for-now.md#agreement-of-regional-maps). Open:
   - Settle the valleys that overlapping province tiles draw differently.
   - Then accept parent/child and neighbouring windows.
5. **M4 workflow:** switch between two builds in one view, the last M4 item.
6. **M5 adoption.** Both seeds accepted against the scorecard, and an adoption ADR.
   From then on relief and climate versions change in announced batches, because
   the living-world track pins its reference history to one planet build.
7. **Realism research**, one experiment at a time.
   - First, where a gate fails or the owner's eye tells the relief from Earth's. The global
     high-ground measures passed on the drawn world in relief v69
     ([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)). The approved
     300 km² floor in [relief v70](../research/relief/2026-12-15-plains.md) passed both
     Earth and both Aethelara checks. The grain comes first now: the
     long erosion erases it from every tested start
     ([report](../research/relief/2026-12-29-relief-look-comes-from-the-long-erosion.md)), so
     relief can now be stitched from Earth on the whole sphere
     ([ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md), opt-in), and its
     regional and province maps read the same places on Earth finer
     ([ADR-0194](../adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)). Next are
     valleys shaped by the planet's own rivers, then volcanoes that fit the stitched ground. If that fails, in order ([report](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#what-is-open-in-order)):
     retain the [existing flood queue](../research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability)
     and tackle the thin high strips, which margin crests now make
     for the most part: a consultation on the margin and grain system, a trial at 3.6M of a
     two-class margin (a low rough coast range and at most one broad cordillera chosen by
     plate motion), the highland-and-belt step (a ramp on the collision budget, a wider
     minimum, a low rough belt under a small budget), then one product package with an ADR
     that supersedes decisions 4 and 5 of ADR-0190. No margin change alone passes, and a
     scalar rock fabric failed for the grain, which waits on the consultation. The blind
     quiz, remade from new builds, is the acceptance test by eye.
     Checks of their own: the swell's fall on the fine mesh, ice over high-latitude
     highlands and the reach of river sediment on the sea floor. The
     sea floor's gates are taken up by step 1's sea realism; at 800k they fail only
     near the margin, where that mesh lies shallower than 3.2M. The 3.2M builds of relief
     v62 read the shares (S1, FS1 and FS2, see Now); the near-margin medians (FS5, FS6)
     were not read there, so their confirmation at 3.2M stays open.
   - Then, once every gate passes, return to each item
     [accepted for now](accepted-for-now.md) and look for a solution or a patch: steep
     ground, rough lowlands, the coastal belt, great river basins (with great rivers
     under the new rain and dry-land drawing), and the rain (deserts too wet,
     continental winters, subtropical west coasts, rain shadows;
     [east coasts](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#what-remains)).
     The [outside view](../research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
     names a mechanism for each: deposition with lateral spread and room to subside
     for steep ground, rough lowlands and the coastal belt (L2, L5); basin size, not
     rain, for great rivers (C1); rain that dries the air it leaves for rain shadows
     (C2).
   - Recorded on that page without a gate: few minor belts on the main seed, and rift
     flanks that rise at one rate.
8. **Wonders:** more kinds and settings where wanted ([wonder guide](../wonders.md)).
9. **Living world**, beside the terrain work: land cover, a generated history with
   its notes, overlays above the themes and tools for tabletop play
   ([plan](living-world/README.md), ADR-0157 to ADR-0175). Its order and status are
   on its [board](living-world/work/README.md#board).

## Integration and adoption checks

| Always required, including experiments | Required before default adoption or stronger claims |
|---|---|
| Source geography and authored-input roles preserved. Explicit units, coordinates, dependencies and deterministic seeds. | Reference-world realism metrics and authoring coverage; accepted relief/river correspondence. |
| Finite numeric state, valid masks, declared corrections, cancellation, and honest incomplete results. | Calibrated physical assumptions, conservation evidence and parent consistency. |
| Supported inputs enforced, failures told apart from unsupported cases, and experimental status kept on save and reopen. | A reviewed adoption decision on the integrated application, not only a benchmark. |

## Deliberately deferred

Each waits for its trigger, not for a milestone.

| Deferred | Taken up when |
|---|---|
| A native core | A build must ship without Numba, or a profile shows more than a constant factor to gain. The hot loops are already compiled ([build speed](../research/engineering/2026-10-19-planet-build-speed.md)). |
| A project licence and a licence review | Before any distribution. |
| Monthly climate outputs, an energy-balance check, basins below sea level, ice shelves and sea ice | A map or the living world needs them. |
| Sediment deposition with lateral spread and room to subside | The return after the gates (step 7), or sooner if a gate fails on it. |
| Shear in the closing rate at plate boundaries | A gate of the scorecard fails on it. |
| GIS and mesh exports, authored passes and breaklines | Wanted for use. |
| GPU work, noise-certification bounds, speculative tuning | Not planned. |

## Follow-ups and large checks

- **A defect found while building a step** is fixed in that step only when it breaks an
  invariant or shows on the owner's world (the Aethelara reference builds) or on an
  example world. Anything else gets one line in [Accepted for now](accepted-for-now.md),
  with no further measurement, and waits for the return after the gates (step 7).
- **Checks on 3.2M-node builds and on regional levels 2 and 3** run once per batch, not
  per change.
- **The generator is rated on Earth's own shape first, then on the drawn world** (the
  owner's rule of 2026-12-05). Earth's land on Earth's mesh goes in as the input, and
  the result is set beside Earth's real figure and the gate's band. A part that is
  inside its band there is left as it is: a miss that then shows only on the drawn
  world belongs to the drawn map (its coast, its landmasses) and is no reason to change
  the generator. The shelf share showed why: under its band on the drawn world, inside
  it on Earth's coastline
  ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
  The climate is read this way already
  ([report](../research/climate-and-water/2026-11-19-rain-inland-and-at-high-latitudes.md)); the sea
  floor was once, by a trial script; the land's relief was on 2026-12-10, by a trial
  script ([report](../research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#terms)),
  and no command does it yet ([TODO](../../TODO.md)).
- **A batch** is at most four changes. It also ends before a pause, a hand-over or a
  push.

## Keep this plan current

**With each change,** in the same commit as the implementation or experiment:

1. Affected [TODO](../../TODO.md) items.
2. The change's own record: an ADR when architecture changes, a dated report for new
   measurements. Git keeps the results, how they were obtained, the reasoning and the
   steps to obtain them again. Reference data, builds, images and trial scripts stay in
   ignored `artifacts/`; only code that scores a gate belongs in `benchmarks/planet`.
3. The guide of a command or tool whose behaviour changed.

**Once per batch,** in one commit:

4. This page's date, milestone states and **Next** list, and
   [status](../status.md).
5. The affected [decision](../decisions/README.md). Failed methods go to
   the [method register](../decisions/README.md).
6. The indexes: the [architecture overview](../architecture/README.md), the
   file inventory, the [tests guide](../../tests/README.md), the
   ADR and research lists, and a link check.
