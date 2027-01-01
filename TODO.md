# Backlog

Open work by area. It is a list, not an order: the [plan](docs/strategy/README.md) owns the
order, and the packages of the living world are on their
[board](docs/strategy/living-world/work/README.md#board). An item marked *Accepted for now*
is a known miss with a bound on its decision page; it waits for step 8 of the plan. The full
list of those is under [accepted for now](docs/strategy/accepted-for-now.md).

Each item says what is wrong or wanted, when it is done, the files it touches, what it needs
first and its size: small (up to a day's session), medium (a few sessions) or large (a package
of its own with a design). An item that starts with *Idea* was never decided on. Finished
items are deleted.

File paths are shortened: `pipeline/`, `adapters/`, `domain/` and `application/` lie in
`src/map_maker/terrain/`, and in `src/map_maker/history/` for the living world.

## Land relief

Why things are as they are: [decision page](docs/decisions/relief.md).

- **Make stitched relief the only relief.** `--relief stitched` loses no land gate and removes the
  comb of spurs, but stays opt-in because its regional maps need a 205 MB file of Earth's relief
  that Git does not carry. Done: a way to hand the file over, `stitched` always on, the setting
  gone. Files: `adapters/relief_library.py`, `pipeline/planet_stitch*.py`, `domain/planet.py`.
  Needs: "Hand over Earth's ground" in the technology section. Size: medium.
  [ADR-0194](docs/adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)
- **Blind quiz on relief v73.** The last quiz saw stitched relief before its hollows were drained,
  its valleys widened and its volcanoes got Earth's sizes. Tells named then: coasts with even
  scallops, neighbouring ground of different sharpness, ranges that end abruptly, valleys without a
  network. Done: a new set judged by the owner, its tells listed. Files: the quiz scripts in
  `artifacts/research-notes/stitched-planet/`. Needs: the owner. Size: small.
  [report](docs/research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md#the-blind-quiz)
- **Rifts and foreland basins on stitched relief.** They are narrower than the 200 km the erosion
  keeps, so patches overwrite them: a rift in the geology has no trough on the map. Done: both show
  on a stitched planet within the range of Earth's. Files: `pipeline/planet_stitch.py`. Needs:
  nothing. Size: medium. [ADR-0193](docs/adr/0193-relief-may-be-stitched-from-earths-patches.md)
- **Three small faults of the collision highlands** (`pipeline/planet_highlands.py`,
  `pipeline/planet_forcing.py`). A boundary with almost no closing gets a full highland with a 2 km
  target (2 of 258 stretches). Where two highlands overlap the target can jump by up to 1.3 km
  across one edge; a weighted mean mends it. `settled_forcing` passes no step length to `held_lift`,
  so with steps over 1,250 kyr the saved uplift is too high. The last two are written and tested in
  `artifacts/map-maker-experimental.bundle`. Needs: a new relief version. Size: small.
  [ADR-0191](docs/adr/0191-collision-highlands-rise-behind-long-collisions.md#open-points)
- **Calderas are perfect circles** on 1 km maps. Files: `pipeline/planet_volcanism.py`. Needs:
  nothing. Size: small.
  [ADR-0196](docs/adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)
- **Thin high strips of eroded relief: a margin in two classes.** Coastal crests make 49 to 80 % of
  the strips. First one consultation, then a trial at 3.6M of a low rough coast range with at most
  one broad cordillera, then low rough belts under small collision budgets, then one product change
  with an ADR replacing decisions 4 and 5 of ADR-0190. Needs: the strips' reading on stitched
  relief; drop it if they are gone there. Size: large.
  [decisions](docs/decisions/relief.md#d23--plate-tectonics-in-house-kinematic-plates-gplates-pygplatesgplately-worldengineplatec)
- **Gentle interiors of highlands.** On Earth's convergent plateaus 32.5 % of the area has under 1
  km of relief within 50 km, in the generator's mature cores 0 to 3.1 %. Candidates: inward-draining
  basins that fill, less incision in the core. Needs: a reading on stitched relief first. Size:
  medium.
  [report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)
- **The swell loses height on the fine mesh.** From 225k to 3.6M nodes it falls 98 m on Earth ground
  1337+3 and 31 m on 20261006+1, which keeps the first under R2 and R9. The cause is unknown. Needs:
  the runoff of a 3.6M run. Size: medium.
  [decisions](docs/decisions/relief.md#one-fine-earth-ground-short-of-upland)
- **Idea: deposition during erosion** that spreads sideways on low slopes, with forelands and
  passive margins that sink. The one named mechanism for steep ground, rough lowland and the coastal
  belt of eroded relief. Three per-node schemes failed. Size: large.
  [decisions](docs/decisions/relief.md#d14--space-bedrockmobile-cover-erosion-and-deposition)
- **Idea: a late high base level,** the cheap trial for the coastal belt of eroded relief. Size:
  small. [review](docs/research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
- **Idea: Terrain Diffusion for local maps,** held to the stitched relief, with a step that connects
  the rivers. Needs: a graphics card and an environment of its own. Size: large.
  [trial](docs/research/relief/2026-12-29-terrain-diffusion-trial.md)
- **Idea: an analytic finish** on the fine mesh after a history on the coarse one, for faster
  builds. The steady state alone failed. Size: medium.
  [decisions](docs/decisions/relief.md#d13--analytical-erosion-particlegrid-erosion-highmap-and-multiscaleerosion)
- **Idea: Classifier of Earth and generated patches,** with whole blocks held out, as a second eye
  on stitched relief. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)
- **Idea: which constants matter.** A screening of the relief's constants, to know which of them
  move a gate at all. Size: medium. [outside
  view](docs/research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)


## Sea floor and coast

Why things are as they are: [decision page](docs/decisions/sea-and-coast.md).

The owner closed the sea floor on 2026-12-05. Items marked *Closed with the sea floor* need the
owner's word before anybody starts one. The coast is open.

- **Score Aethelara on its stepped coast.** A stitched 3.2M build on the stepped coast exists
  (`artifacts/aethelara/planet-3200k-v73-stepped`), but only its inlet rivers were read. It should
  lose no gate that the unstepped build passes, and it would show whether the coast step brings the
  shelf share S1 (5.92 %, band from 6.18) inside its band, as it did on Earth. It was built without
  volcanic islands, which changes FS4 and FS5. Files: `benchmarks/planet/scorecard/`. Needs: one
  scorecard run; perhaps a new build with the islands. Size: small. [trial
  F](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#the-batch-of-trials)
- **Coast step, detail measured by region.** The step measures existing detail for the whole world,
  so one detailed continent takes islands and inlets from a smooth one. Done: with half of Earth
  smoothed, that half comes within 10 % of what it gets when all is smooth, and Earth's real coast
  gains under 10 % in length. A trial script is written, not run
  (`artifacts/research-notes/coast-regional/RESUME.md`). Files: `pipeline/coast_step.py`. Needs:
  nothing. Size: medium. [trial
  A](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#the-batch-of-trials)
- **FS5 on stitched relief, FS4 and FS5 on seed 1337.** *Closed with the sea floor.* FS5 reads 1,722
  and 1,728 m (at most 1,708): river sediment widens shelves at other mouths, and volcanic islands
  fall off steeply. Before volcanism the main floor reads 1,422 m. Done: the medians inside their
  bands, for example with an apron or shelf round each volcanic island. First separate island
  margins from mainland margins. Files: `pipeline/planet_sea_floor.py`,
  `pipeline/planet_volcanism.py`. Needs: two 3.2M builds to confirm. Size: medium.
  [report](docs/research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)
- **How far river sediment moves the sea floor.** *Closed with the sea floor.* On a 12,000-node
  build 14 % more sediment moved 7,025 of 8,384 sea nodes by a median of 412 m, at a median of 1,269
  km from the coast. One river mouth less moved the floor by up to 2.1 km, as far as 900 km out.
  Earth's sediment stays near its mouths. First check at 200,000 and 3.2M nodes whether this holds
  (`g2_pins.py` in `artifacts/research-notes/geography-2026-12-10/`). Needs: nothing. Size: medium.
  [ADR-0191](docs/adr/0191-collision-highlands-rise-behind-long-collisions.md)
- **Shelf in the right places.** *Closed with the sea floor.* On Earth's own coastline only about
  half of the generator's shelf lies where Earth's does. It lacks the few very wide shelves
  (Siberian Arctic, Barents, North Sea, Patagonia, Sunda) and makes shelf in basins that are deep on
  Earth. Done: a gate for shelf area per km of coast, which tests the generator and not the drawn
  map, and a better share. Idea: predict wide shelves from former ice or from a crust field of the
  planet's own; a crust map of Earth (CRUST1.0) would test that. Needs: the crust field, for the
  second half. Size: large.
  [report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)
- **Active margins too deep past the trench.** *Closed with the sea floor.* 307, 409 and 224 m too
  deep at 100–150, 150–300 and 300–500 km past the shelf edge. Files:
  `pipeline/planet_sea_floor.py`. Needs: nothing. Size: medium.
  [ADR-0189](docs/adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)
- **Arcs, basins and volcanoes do not share a line.** *Closed with the sea floor.* Island arcs read
  as ridges: the longest (2,297 km) has 6 nodes above the sea, and the volcanoes stand 100–150 km
  behind it. Back-arc basins take their segments from a field of their own, so the largest (0.85 M
  km²) is a box with its remnant arc through the middle. Hotspot tracks get no volcano on their
  line. Done: trench, arc with islands, basin and remnant arc in that order, judged by eye on a 3.2M
  build. Files: `pipeline/planet_sea_floor.py`, `pipeline/planet_volcanism.py`. Needs: nothing.
  Size: large. [by
  eye](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)
- **Shapes of the sea floor that look artificial.** *Closed with the sea floor.* Fragments have flat
  tops and smooth outlines, some plateaus and banks are near-perfect ovals, one bank on a ridge is
  too smooth, fabric lines cross in a hatch in places, and the finest texture is wormy. A fragment
  can also touch a shelf edge, because its distance is measured from land. Needs: the owner's eye.
  Size: medium.
  [fragments](docs/research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md)
- **Steps in the floor over the bound of 412 m/km.** *Closed with the sea floor.* One nodal deep on
  a ridge axis (889 m/km, at −27.8°, −6.4°); two more edges on seamount flanks; a shallow patch of
  unknown cause at −62.1°, 36.4° (513 m/km); single seamounts clamped at 20 m beside deep floor,
  which also take their surroundings out of the far sea. Files: `pipeline/planet_sea_floor.py`.
  Needs: nothing. Size: small.
  [report](docs/research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)
- **Inlets wider than a node.** The step's bays are 23 km wide and 88 km long, Earth's 42 and 43 km,
  and small bays are a quarter too few. Needs: the regional measure first. Size: medium.
  [design](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md)
- **Held rivers on every map.** Inlet rivers are drawn rivers, so maps show them below the size at
  which other rivers appear. A third of the inlets get no held river: too short for the mesh or too
  close to another. Files: `pipeline/coast_rivers.py`, map rendering. Needs: nothing. Size: small.
  [report](docs/research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md#limits)
- **FS1 depends on the mesh.** It reads 1.3–1.6 points higher at 800,000 nodes than at 3.2M; the
  cause is unknown, so coarse trials mislead. Needs: nothing. Size: small.
  [report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)
- **Idea: strength of the coast step by continent.** Zero leaves that continent's shore unchanged.
  Needs: the owner's choice. Size: medium. [trial
  E](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#the-batch-of-trials)
- **Idea: island chains that follow the strike of mountain ranges,** as off Dalmatia or Norway.
  Size: medium. [design](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md)
- **Idea: types of coast below 12 km on zoomed maps.** Fjords, skerries, barriers with lagoons,
  rocky shores. Today roughness is the same on every coast. Needs: a fine coastline of Earth to
  measure (the owner's word for the download). Size: large.
  [design](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#6-types-of-coast-below-12-km)

## Climate, ice and water

Why things are as they are: [decision page](docs/decisions/climate-and-water.md).

- **Does the moisture step lose water by error?** On Earth the carrying step loses 3.9–7.2 % of the
  gross rain. Nobody knows how much is error and how much is real convergence of the wind. Done: a
  passive tracer in a rotating wind separates the two, and every later rain fit stands on a known
  ledger. Files: `pipeline/planet_climate.py` (`departure_operator`). Needs: nothing. Size: small.
  [ledger](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)
- **Winter high and storm belt.** *Accepted for now* (step 8 of the plan). The winter high is twice
  as strong as Earth's and stands at 55–70° N instead of 48° N; storms peak at 47° N. Western
  Siberia gets 0.24 of Earth's winter rain, Mongolia 3.4 times. Untried: the storm belt's latitude,
  the belts poleward of 45°, the winter trough's depth, a fit for winter alone. Done: winter score
  0.466 at most 0.347 without losing the annual score. Files: `pipeline/planet_circulation.py`.
  Needs: nothing. Size: medium.
  [report](docs/research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md#what-remains)
- **Rain shadows too weak.** *Accepted for now* (step 8 of the plan). Windward over lee is 0.12 of
  Earth's ratio in Patagonia (lee 860 mm, Earth 200), 0.38 in the Sierra Nevada, 0.40 in the
  Cascades. Untried: rain that dries the air which goes on, with the blocking of ADR-0139. Files:
  `pipeline/planet_climate.py`, `pipeline/planet_orographic.py`. Needs: the tracer test first. Size:
  medium.
  [report](docs/research/climate-and-water/2026-11-21-rain-follows-rising-air.md#what-remains)
- **Subtropical west coasts and the Paraná.** *Accepted for now* (step 8 of the plan). Chile at 30°
  S gets 7 times Earth's rain, Namibia 5, the Paraná 0.10. Fits of the winds lost India's monsoon
  (T31, T32). Needs: a circulation idea with a physical basis. Size: large.
  [report](docs/research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#what-remains)
- **Temperatures do not know the rain.** *Accepted for now* (step 8 of the plan). Dry land is 5–7 °C
  too cold in summer and wet land 2–7 °C too warm, and the summer heat low sits over Tibet instead
  of Pakistan. The Sahara gets 4.8 times Earth's rain, Arabia 2.1. A rain-aware term alone gained
  0.1–0.3 °C. Untried: taking the heat low off high ground. Needs: perhaps an energy balance. Size:
  large.
  [T31](docs/decisions/climate-and-water.md#t31---subtropical-circulation-fitted-to-earths-winds-with-a-rain-refit)
- **Faster ice.** The ice takes 98–119 s of a 3.2M build. A Chebyshev smoother for the albedo saves
  about 49 s on replays. Before adoption compare both ice arrays, lake outlets, masks and repeat
  hashes on the inputs that the lakes really get. Further: flow on a coarser mesh or implicit steps.
  Files: `pipeline/planet_ice.py`. Needs: one 3.2M build. Size: small for the smoother, medium for
  the flow.
  [replays](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#ice-albedo), [build
  speed](docs/research/engineering/2026-10-19-planet-build-speed.md)
- **Mountain glaciers below the mesh.** Ice fills a 12 km cell as a slab, so it is 435 m thick on
  average where Earth's mountain glaciers are 93 m. Done: thickness by valley within the cell.
  Needs: the mountain-ice check first. Size: medium.
  [report](docs/research/climate-and-water/2026-11-13-mountain-ice.md#what-remains)
- **Where the colder age's ice stands.** It follows the zonal climate, so on Earth it would cover
  eastern Siberia and High Asia, and scour lakes there. Needs: a better winter circulation. Size:
  medium. [report](docs/research/climate-and-water/2026-11-18-lakes-where-ice-stood.md#what-remains)
- **Lakes in half-dry land.** Lakes cover 0.79 % of never-glaciated land at a wetness of 0.2–0.5
  (rain over evaporation), Earth 0.28 % without the Caspian. One closed lake of 50,100 km² near 36°
  E, 60° S is only 14 m deep. Needs: nothing. Size: small.
  [report](docs/research/climate-and-water/2026-11-18-lakes-where-ice-stood.md#what-remains)
- **Rain round lone volcanoes.** The linear theory overshoots at isolated high volcanoes. Files:
  `pipeline/planet_orographic.py`. Needs: nothing. Size: small.
  [report](docs/research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md)
- **The wettest ground.** Land over 5 m of rain a year has 3–5 times WorldClim's share. How much is
  WorldClim's smoothing is unknown, and the blocking was not checked on plateaus. Needs: a rain
  reference that keeps the extremes (a download). Size: small.
  [report](docs/research/climate-and-water/2026-11-12-orographic-hotspots.md#what-remains)
- **Idea: ice shelves and seasonal sea ice.** Sheets end at the coast today. Deferred in the plan
  until a map or the living world needs them. Size: medium.
  [report](docs/research/climate-and-water/2026-10-13-ice-sheets.md)
- **Idea: monthly climate, an energy balance, basins below sea level.** Deferred in the plan for the
  same reason. Twelve months are rebuilt from two half-years, so two rainy seasons cannot appear.
  Size: large. [plan](docs/strategy/README.md#deliberately-deferred)
- **Idea: climate regions set by the author.** Mark areas that should be dry or wet before a build,
  with conflicts shown. It must act on the build, not only on the map. Needs: the owner's choice.
  Size: large. [decision page](docs/decisions/climate-and-water.md)
- **Idea: more environmental layers.** A Holdridge-style view, and wetland, floodplain, alpine and
  coastal types as layers of their own; land cover does not know slope direction, soil or authored
  exceptions. Size: medium.
  [ADR-0168](docs/adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md)
- **Idea: shared settings of the climate's epoch.** Orbit, rotation, air and ocean assumptions as
  one input with units and limits. Obliquity, sea temperatures, lapse rate, wind speed, sense of
  rotation and mean rain can be set today. Size: medium. [decision
  page](docs/decisions/climate-and-water.md)
- **Idea: groundwater,** if a gap in drainage density is measured that the surface cannot close.
  Size: large.
  [review](docs/research/climate-and-water/2026-09-25-groundwater-and-terrain-architecture.md)
- **Idea: an outside climate model as a control** (Climlab, ExoPlaSim and others), only for a
  measured gap. Size: large.
  [D22](docs/decisions/climate-and-water.md#d22--exoplasim-isca-rocke-3d-generic-pcm-reduced-ocean-and-geoclim7)
- **Idea: Observed winds into the moisture solver,** to bound what a better circulation could gain.
  Needs: climate work to resume. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)

## Acceptance against Earth

The command is `python -m benchmarks.planet.scorecard`; its rule is
[ADR-0180](docs/adr/0180-accept-the-planet-against-an-earth-scorecard.md).

- **Accept the planet (milestone M5).** Every land gate passes for the whole planet. The first seed
  fails R1 and R2 on its largest landmass only (median 650 m, limit 532), while seed 1337 passes and
  one of two Earth grounds passes. Done: the owner says whether a landmass of the drawn map binds,
  both seeds are accepted, and an adoption ADR is written. Needs: the owner's choice, the scorecard
  item below. Size: small. [ADR-0180](docs/adr/0180-accept-the-planet-against-an-earth-scorecard.md)
- **Revise ADR-0180.** Its bands are about a third of the spread between continents, and three of
  Earth's four large continents fail them. Agreed on 2026-12-19: a landmass or a drawn world is
  read, not gated. Done: a replacing ADR and a print-out that gives Earth's figure, the range of its
  continents and one word (within, higher, lower). Files: `benchmarks/planet/scorecard/`. Needs: the
  owner's view on FS1 and S1 (gate or reading). Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#does-the-scorecard-test-the-right-thing)
- **Water and climate gates in the scorecard.** W1 to W6 and C1 to C6 are listed in
  `benchmarks/planet/scorecard/reference.toml` but not scored, so figures come from trial scripts
  and the water of the drawn world was last read on relief v56. Done: the command scores lakes,
  basins, runoff, dry land and the rain on Earth's relief. Needs: Earth's caches with a way to
  rebuild them. Size: large.
  [ADR-0180](docs/adr/0180-accept-the-planet-against-an-earth-scorecard.md)
- **Regional checks in the scorecard.** G1 to G7 have no scorer. Done: equal heights, equal
  receivers and discharge at fixed gauges, with the gate "no drawn cell loses over 2 %". Files:
  `benchmarks/planet/scorecard/`. Needs: nothing. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)
- **Look of the sea floor in the scorecard.** Two measures are chosen and not built: roughness at
  160–1,000 km over 24–160 km (Earth 0.9–1.2), and the strength of lines by direction on ridge
  flanks. Two more, trace length over width and anisotropy, live in a trial script that reads its
  own files. Files: `benchmarks/planet/scorecard/`. Needs: nothing. Size: medium. [ceiling
  test](docs/research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md)
- **Scorecard caches anyone can rebuild.** The scripts that make both Earth caches lie in
  `artifacts/`, which Git ignores. Done: they stand in `benchmarks/` and reproduce the recorded
  hashes. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#open)
- **Read stitched relief on Earth's own land.** The owner's rule is to rate the generator there
  first; only eroded relief has such a reading (v70). Measure also the thin high strips of stitched
  relief (Earth 476 km per 10 M km² of land, eroded 2,000 and 2,226), which decides whether the
  thin-strips item under land relief matters. Done: one command in `benchmarks/planet` that runs
  Earth's land as input and scores it, for both reliefs. Today it is trial scripts
  (`artifacts/research-notes/geography-2026-12-10/g2b_earth.py`). Needs: two 3.6M builds, about 6.4
  GiB and 10 to 15 minutes each. Size: medium. [decisions](docs/decisions/relief.md#what-holds-now)
- **A command for the generator on Earth's coastline.** The owner's rule is to score on Earth's
  shape first, but for the sea only a trial script does it. Done: one command under
  `benchmarks/planet`. Needs: Earth's caches with a way to rebuild them. Size: medium.
  [report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)
- **Blocked check: temperature.** Misses of 3.45 °C in summer and 3.72 in winter; the source file's
  address and hash are not recorded, and the owner has not settled the bound of 4 °C. Size: small.
  [decisions](docs/decisions/relief.md#blocked-checks)
- **Blocked check: mountain ice.** About three times Earth's volume by an old climate (v10). Run
  climate v14 on Earth's 3.6M mesh, record the glacier sources, then the owner sets the bound. Size:
  medium. [decisions](docs/decisions/relief.md#blocked-checks)
- **Highlands under the generator's own ice** count in no gate: a core of 1.15 M km² at 65° S (first
  seed, v69) is 89 % covered. Counting that land puts slopes (R5) over their ceiling on one Earth
  ground (0.0299 against 0.0274). Needs: the mountain-ice check. Size: medium.
  [report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#2-two-scoring-conventions)

## Source maps and authored geography

Why things are as they are: [decision page](docs/decisions/authoring.md).

- **Drawn ranges on stitched relief.** A range is raised to its drawn heights on the eroded ground,
  and then `--relief stitched` replaces all shapes within about 200 km by patches of Earth. Nobody
  has measured what the crest becomes. Done when a drawn range and a drawn lake are built with
  stitched relief and their reports read as on eroded relief, or the crest is corrected after
  stitching. Files: `src/map_maker/terrain/pipeline/planet_ground.py`, `planet_stitch.py`,
  `planet_ranges.py`. Needs: two builds at 800,000 nodes. Size: medium.
  [decision](docs/decisions/authoring.md#ranges)
- **Regional crests stand too high.** Level-1 maps draw crests 5–10 % above the planet's, over drawn
  and generated ranges alike (800,000 nodes); 1–3 % is explained by smooth sampling. One level-3
  window stands 126 m above its level-2 window. Next test: a tile centred on a site against the
  lattice tiles over the same strip. Eroded relief only. Files:
  `src/map_maker/terrain/pipeline/planet_regional.py`. Needs: a few tile builds. Size: medium.
  [report](docs/research/authoring/2026-11-26-drawn-ranges.md#a-trace-by-distance-from-the-tile-centre)
- **Closed lakes on a volcano's flank in tiles.** A lake at 176 m is held 269 to 409 m below sea
  level, because the tile takes the volcano's height off its level. Rivers near it drain into the
  hole. Done when the lake keeps the planet's level. Files: `planet_regional.py`. Needs: nothing.
  Size: small. [report](docs/research/authoring/2026-11-25-drawn-river-courses.md#what-remains)
- **Drawn rivers on a low reach of a tile.** *Accepted for now* (step 8 of the plan). The course
  enters up to 65.9 m below the planet's line (60 m allowed; a strict expected failure in
  `tests/test_planet_rivers.py`), and one level-3 tile keeps 0.28 of its course where the window
  keeps 1.00. First rework the window's inner course and mouth level, then try the floor at the
  course line again. Files: `planet_regional.py`, `src/map_maker/terrain/adapters/planet_region.py`.
  Needs: nothing. Size: medium.
  [decision](docs/decisions/regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion)
- **Lakes on a large planet.** No planet above 200,000 nodes and none of Aethelara has been built
  with drawn lakes. Untried as well: a second river into a lake that a river runs through, a river
  that dips below its lake, and a small mesh that skips a lake the final mesh holds. Done when one
  3.2M-node build with lakes reads as at 200,000. Needs: a long build. Size: small.
  [report](docs/research/authoring/2026-11-25-drawn-lakes.md#what-remains)
- **Lake water up the planet's own rivers.** Regional maps keep lake water from running up drawn
  rivers; the same arm of water on the planet's own rivers was never checked. Files:
  `planet_region.py`. Needs: nothing. Size: small.
  [report](docs/research/authoring/2026-11-25-drawn-lakes.md#what-remains)
- **Should a second river lower its lake?** An honoured river into a lake adds water, which wears
  the outlet down: 536 m instead of 562 m at 200,000 nodes, no change at 50,000. The level is not
  drawn, so this may be right. Needs: the owner's choice. Size: small.
  [decision](docs/decisions/authoring.md#lakes)
- **River report says "ends inland"** when a tributary's water reaches the sea instead of its trunk.
  Files: `src/map_maker/terrain/pipeline/planet_courses.py`. Needs: nothing. Size: small.
- **A refused river blocks every river edit.** While an opened recipe holds a river the world
  refuses, no other river can be changed until it is fixed or deleted. Files:
  `src/map_maker/terrain/world_geology_ui.py`. Needs: nothing. Size: small.
- **Wonder suggestions are not checked against Earth.** The scores rest on hypotheses. Compare them
  with where large craters, tepuis and escarpments really survive. Files:
  `src/map_maker/terrain/pipeline/planet_suggestions.py`. Needs: public data. Size: medium.
  [ADR-0099](docs/adr/0099-suggest-wonder-sites-to-keep.md)
- **Aged wonders are eroded again at every change.** Keep each one's result, so that changing one
  wonder does not repeat the others (about 3 s each). Files:
  `src/map_maker/terrain/pipeline/planet_wonders.py`. Needs: nothing. Size: small.
  [ADR-0091](docs/adr/0091-age-wonders-on-their-own-patches.md)
- **More wonder settings.** The breach direction of a shattered volcano (stored with the volcano)
  and the size of a random tepui group. Files: the wonder catalog. Needs: nothing. Size: small.
  [ADR-0098](docs/adr/0098-wonder-settings-from-the-catalog.md)
- **Import of large drawings.** An import cannot be cancelled, and 1,024 curved islands take 3.7 s.
  Profile dense curves and add safe points to stop. Files:
  `src/map_maker/terrain/adapters/world_svg.py`. Needs: nothing. Size: small.
  [report](docs/research/authoring/2026-09-25-world-source-workspace.md)
- **Zoom to a source conflict.** The report names and highlights the shapes in conflict but does not
  move the map there. Files: the World workspace. Needs: nothing. Size: small.
- **Save an unfinished mapping.** A world can be saved only with valid geography and every shape
  assigned. Decide whether drafts need a format. Needs: the owner's choice. Size: small.
- **Is geographic context still needed?** No stage reads it; it is a background and a check of
  straits. Either give it a use (shore distance and exposure for climate or cover) or retire it with
  its command, schema and tool. Needs: the owner's choice. Size: medium.
  [decision](docs/decisions/authoring.md)
- **Exposure as wave fetch.** Exposure counts all water in eight directions, lakes included. Tell
  connected ocean from other water and compare other ranges and weights. Needs: a use for context.
  Size: small. [ADR-0075](docs/adr/0075-measure-spherical-geographic-exposure.md)
- **Sliver splits a water body in context.** 2.9e-12 km² of water leaves 49 parts for 48 bodies.
  Needs: a use for context. Size: small.
  [report](docs/research/authoring/2026-09-25-water-piece-connectivity.md)
- **Drawn rivers cut their own head.** The kernel puts a source below its lowest neighbour off the
  course (55 m at the median at 200k) and can sink an interior node below its target (150 to 9.5 m).
  A tested rule cuts the source by 0.1 m. Files: `terrain/pipeline/planet_kernels.py`
  (`hold_courses`). Needs: a relief version. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#can-a-world-keep-its-rivers-when-it-is-built-again)
- **A recipe field without effect.** `evolution_duration_ma` ("Simulation span", under "Recorded
  only") is stored and shown, and no stage reads it; `--duration-myr` sets the run. Remove it, or
  let a build use it. Files: `schemas/world/geology-v3.schema.json`,
  `src/map_maker/terrain/domain/world_geology.py`, `src/map_maker/terrain/world_geology_ui.py`.
  Needs: a new recipe version. Size: small.
- **Wonders after the coast step.** `world coast` saves the world and the geology for the new coast,
  but not the wonder document, which belongs to the old world. Done when it writes the wonders for
  the new world and names those that now lie at sea. Files:
  `src/map_maker/terrain/application/coast.py`, `src/map_maker/terrain/adapters/coast_step.py`.
  Needs: nothing. Size: small.
  [ADR-0192](docs/adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)
- **Idea: provinces with holes, several parts or a pole inside.** Today a province is one simple
  ring. Size: medium. [ADR-0076](docs/adr/0076-author-world-geology-inputs.md)
- **Idea: inherit single fields** from the profile below instead of replacing the whole profile.
  Size: small.
- **Idea: use a recipe with another world** ("rebase"). A file now needs exactly its world. Size:
  medium.
- **Idea: outline a sea behind narrow openings** automatically. Size: medium.
  [ADR-0182](docs/adr/0182-the-sea-floor-takes-authored-profiles.md)
- **Idea: more wonders.** Natural arches, sinkhole fields, ice canyons, and chasms and craters with
  floors below sea level. Size: medium.
- **Idea: start without a drawing,** with generated continents as the source map. Size: large.
- **Idea: compare export settings of drawing programs,** and exports in full precision, when a
  drawing loses detail on import. Size: small.
- **Idea: limits for very complex recipes,** and provinces of several parts, with holes or round a
  pole, when a recipe needs them. Size: medium.


## Regional maps

Why things are as they are: [decision page](docs/decisions/regional-maps.md).

- **Measure agreement on the present versions.** Most figures are from relief v62 and tiles v45 or
  older; relief is v73 and tiles v48. Done when one batch reads heights, rivers and lakes of
  overlapping and nested windows, eroded and stitched, and the table on the decision page is new.
  Files: `benchmarks/planet/scorecard/`. Needs: the regional checks (reviews) and a 3.2M-node build.
  Size: medium. [decision page](docs/decisions/regional-maps.md#what-holds-now)
- **Local maps were never checked on steep ground or over a province split.** Level-3 windows over a
  crest stand 96-236 m above or 156 m below the planet as a whole, which comes from level 2's
  detail. Done when the local pairs are read like the province pairs. Files:
  `src/map_maker/terrain/pipeline/planet_regional.py`. Needs: level-3 tiles. Size: medium.
  [report](docs/research/authoring/2026-11-26-drawn-ranges.md)
- **Rivers below some lakes lose their water.** *Accepted for now* (step 8 of the plan). Three
  Aethelara lakes' rivers hold 0.88, 0.45 and 1.95 of the planet's water, and four on the test
  planet 0.06-0.50 further down, where the tile's drainage takes another course. At one lake
  (156.605° E, 2.142° S) the river is drawn about 20 km away. Files:
  `src/map_maker/terrain/adapters/planet_region.py`. Needs: nothing. Size: medium. [decision
  page](docs/decisions/regional-maps.md#agreement-of-regional-maps)
- **Large rivers on stitched plains at level 2.** They follow the planet in 0.67-0.71 of their nodes
  against 1.00 on eroded ground, where land lies at its lowest height of 1 m and no valley leads a
  river. The windows hold few nodes, so first read more of them. Files:
  `src/map_maker/terrain/pipeline/planet_stitch_levels.py`. Needs: `earth_ground.tif`. Size: medium.
  [report](docs/research/regional-maps/2026-12-29-regional-levels-read-from-earth.md#on-the-owners-world)
- **One world map for several windows.** Each `world region` call works the world map out again,
  16-20 s on Aethelara. Done when one call takes several windows, or the result is kept with the
  build. Files: `src/map_maker/cli.py`, `src/map_maker/terrain/application/`. Needs: nothing. Size:
  small. [guide](docs/world-planet.md)
- **A stall nobody explained.** A run with `--workers 1` stayed at "Level 1 detail tiles: 0 of 4".
  Seen once. Done when it is reproduced or dropped. Files:
  `src/map_maker/terrain/pipeline/planet_tiles.py`. Needs: nothing. Size: small.
  [report](docs/research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)
- **Do the parents of a level leak rivers?** 3 of 25 big inflows left province and local windows
  beside their entry until ADR-0129 closed the rim. A level's parent takes rivers in by the same
  kind of rule and was not measured. Needs: nothing. Size: small.
  [report](docs/research/regional-maps/2026-11-11-inherited-rivers-that-drained-back-out.md)
- **Water on world-fixed sheets.** Two windows over the same place draw other rivers: 243 cells
  differ at level 2 and 354 at level 3 on v70. The owner wants exact repetition. Next step: the
  plain and the lake site at levels 2 and 3, 3 × 3 sheets with a fixed halo, exits and inflow from
  the level above. Abandon if over about 5 % of drawn cells change at seams or the plain's inflow
  misses by over 20 %. Files: `terrain/adapters/planet_region.py`,
  `terrain/pipeline/planet_detail.py`. Needs: nothing for the experiment. Size: large.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)
- **Own area of crossing rivers.** *Paused by the owner on 2026-12-19.* What enters a window leaves
  out the crossing node's own area; restoring it takes level 2 from 243 differing cells to 114.
  Done: only the part outside the rim is added. Files: `terrain/adapters/planet_region.py`
  (`river_crossings`). Needs: a refinement of ADR-0149. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)
- **A lake floor fixed to its site.** *Paused by the owner on 2026-12-19.* Small lakes take their
  floor from the window's pixels: 3.6 m RMS and up to 23 m where the rim cuts one. Files:
  `terrain/pipeline/planet_small_lakes.py`. Needs: nothing. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)
- **Idea: full relief on region maps.** Regions of the fastest ranges draw 0.51-0.63 of Earth's
  relief about 5 km. Full relief reads up to 8.6 luminance levels darker than the province, so the
  colour thresholds must first be set anew on Earth drawn alike. Size: large.
  [report](docs/research/regional-maps/2026-11-11-region-relief-about-its-mesh.md)
- **Idea: tiles that end at catchments** instead of overlapping squares. World-fixed water sheets
  come first. Size: large. [outside
  view](docs/research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)


## Map views and desktop app

Why things are as they are: [decision page](docs/decisions/maps-and-app.md).

- **Stitched relief in the app.** The Generate step makes eroded relief only, so the relief that
  looks most like Earth's exists only as `world planet --relief stitched`. Done when the step offers
  the choice and says that its regional maps need `earth_ground.tif`. Files:
  `src/map_maker/terrain/planet_ui.py`, `src/map_maker/terrain/world_ui.py`. Needs: the hand-over of
  that file (technology section). Size: small.
  [ADR-0193](docs/adr/0193-relief-may-be-stitched-from-earths-patches.md)
- **Switch between two planet builds (last item of M4),** with a list of changed rivers, mouths,
  lakes and crossings by receiver edge. Needs: nothing. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#can-a-world-keep-its-rivers-when-it-is-built-again)
- **Wonders of an opened build.** A build opened with **Open planet…** cannot take other wonders or
  suggestions, because a build does not hold the ground they are added to. At 3.2 million nodes the
  planet must then be generated again (8 minutes). Done when the app finds the ground in the cache
  of `--reuse-ground`, or says before opening that it is missing. Files:
  `src/map_maker/terrain/world_ui.py`, `src/map_maker/terrain/adapters/planet_ground.py`. Needs: the
  kept ground in the app. Size: medium.
  [ADR-0188](docs/adr/0188-a-planet-build-can-start-from-a-kept-ground.md)
- **A map to hand out.** A saved image has no title, legend, scale or grid of its own, and `world
  view` and `world region` cannot draw a history's layers; only the app lays those and regional maps
  over the planet. Done when one command and the app save such a map, masked for players. Files:
  `src/map_maker/terrain/adapters/map_overlays.py`, `src/map_maker/cli.py`. Needs: nothing. Size:
  large. [ADR-0171](docs/adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md)
- **From the map to the record.** Click a town to read its page, rename it and add a note without
  building the history again. Files: `src/map_maker/terrain/world_view.py`,
  `src/map_maker/history/application/`. Needs: nothing. Size: large.
  [plan](docs/strategy/living-world/README.md)
- **Build a history from the app,** from the planet shown. Only the command line can. Files:
  `src/map_maker/terrain/world_ui.py`. Needs: nothing. Size: medium.
  [plan](docs/strategy/living-world/README.md)
- **Fewer symbols on the world map of a history.** The stars of all capitals cover the settled land.
  Show the greatest realms' first and the rest on zooming in, as towns do. Files:
  `src/map_maker/history/adapters/overlays.py`. Needs: nothing. Size: small.
  [ADR-0171](docs/adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md)
- **Look at the Geology step again.** Before the labels were reworked on 2027-01-01, river names
  were cut at the map's edge and the legend filled four lines. Files:
  `src/map_maker/terrain/world_structures_ui.py`. Needs: the app on screen. Size: small. [decision
  page](docs/decisions/maps-and-app.md#accepted-for-now)
- **Long source summaries in a small window.** The nine-continent summary below the map could clip
  at 1160 x 760. Labels wrap by themselves now, so this may be done; not looked at. Files:
  `src/map_maker/terrain/world_ui.py`. Needs: the app on screen. Size: small.
- **Recoverable autosave,** kept outside the authored project and never taken for a save. None
  exists. Files: `src/map_maker/terrain/world_ui.py`. Needs: nothing. Size: medium.
- **Recent projects, and what is wrong with this one.** The app starts empty and lists no project
  opened before, and its checks speak of schema keys. Done when the start offers the last projects,
  and every refusal names the input, what conflicts and where the output goes. Files:
  `src/map_maker/terrain/window.py`. Needs: nothing. Size: medium.
- **Keyboard and accessibility.** Nobody has checked the app. Done when the whole way from import to
  a saved map works by keyboard, text follows the system's scale, and no state is shown by colour
  alone; drawing without a mouse is decided on then. Files: `src/map_maker/terrain/ui_*.py`. Needs:
  nothing. Size: medium.
- **Snow line and treeline against Earth.** Rock was fitted to WorldCover; snow and treeline were
  not, nor rock in cold deserts. Files: `src/map_maker/terrain/adapters/planet_natural.py`. Needs:
  nothing. Size: medium.
  [report](docs/research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md)
- **Three wrong or missing words.** The help of `--theme` (`world view`, `world spin`) leaves out
  `cover`, which works. The Generate step's heading "Drawn rivers and lakes in the last planet" also
  covers ranges. `world context` ends with "climate and terrain follow later", but the planet does
  not read context. Files: `src/map_maker/cli.py`, `src/map_maker/terrain/planet_ui.py`. Needs:
  nothing. Size: small.
- **Idea: dry rivers in `rivers.geojson`.** The file holds only rivers that run all year. Size:
  small. [ADR-0136](docs/adr/0136-world-maps-draw-intermittent-rivers.md)
- **Idea: one sheet for a world:** relief, climate, capacity and a table by drawn continent on a
  page. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)
- **Idea: sculpt a finished map** in a program of its own. A possibility only; nothing here depends
  on it. Size: large.


## Living world: the history

Why things are as they are: [decision page](docs/decisions/living-world.md).

- **Town keys by mesh node.** Two towns founded in one century in one 2.3 km cell stop a build with
  "the mesh is too fine"; 1,211 pairs of land nodes share a cell at 3.2M, and an 800k history
  stopped in 2100. Done: the key is a hash of the node's level-30 cell with no year and no counter,
  strongholds follow, scenario entries that name a town are rewritten, and a removed twin moves no
  other key. Files: `history/pipeline/town_records.py`, `towns.py`, `strongholds.py`, `wards.py`,
  `domain/ids.py`, `adapters/overlays.py`. Needs: nothing; decided 2026-12-19; every history
  changes, so before the first real campaign. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing)
- **Strict reach of a kingdom.** A kingdom owns one link past its limit at any cost: 7.2 % of ruled
  nodes at 800k in the year 600, by up to 29,168 h. The strict rule removes 5.3 % of ruled nodes.
  Done: a shortest-path oracle on small graphs passes; the same cut in faiths ("far") and markets
  (60 h). Files: `history/pipeline/kingdoms.py`, `graphs.py`, `faith.py`, `markets.py`. Needs:
  nothing; decided 2026-12-20; before a real campaign. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#how-far-a-kingdom-rules)
- **No kingdom without land.** A seat can be chosen where nobody may rule; the stored history has
  one in 4,264 kingdom-centuries. Done: such seats are dropped after the second flood. Files:
  `history/pipeline/kingdoms.py`. Needs: together with the strict reach. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#how-far-a-kingdom-rules)
- **A raid's outcome depends on the order of raids.** 23 of 330 ways met a stronghold that an
  earlier job of the same century had built. Done: every raid meets the strongholds of the century's
  start, or the order is a stated rule. Files: `history/pipeline/raids.py`. Needs: nothing. Size:
  small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing)
- **Raid spacing in double precision.** At `raid_way_km = 0`, 295 of 472 selections came back short;
  no effect at the default of 150 km. Done: distances from float64 positions. Files:
  `history/pipeline/raids.py`. Needs: nothing. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#open)
- **Events that name kingdoms born later.** 175 in a stored history, 141 of them `partitioned`, by
  up to 34 years. The dating rules have changed since. Done: counted again on a current build, then
  an invariant of the record. Files: `history/pipeline/dating.py`, `falls.py`. Needs: a current
  build. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#problems-the-argument-found-that-are-still-open)
- **An entry inside one century with a kingdom that falls in it.** Such an entry can name only
  kingdoms that stand at that century's end: a bond of 602 to 612 with a kingdom that falls in 641
  is refused. Done: the entry holds on its days while the kingdom stands. Files:
  `src/map_maker/history/pipeline/authored.py`, `pipeline/step.py`. Needs: an `ALGORITHM` bump and
  the figures report. Size: medium. [plan](docs/strategy/living-world/scenario.md#events)
- **A freed client without an enemy.** `REVOLT_FOE` should make the old overlord an enemy, but 22 of
  1,606 risings end without that: the foes are named once, before the relations are worked out
  again. Done: every client that breaks free has the enmity, or the rule says when not. Files:
  `src/map_maker/history/pipeline/risings.py`, `pipeline/relations.py`. Needs: an `ALGORITHM` bump
  and the figures report. Size: small. [plan](docs/strategy/living-world/rules.md#known-gaps)
- **Residents go by whole years.** 19 of 981 local events name somebody whose death falls earlier in
  the same year, and a town has nobody in the year it is given up. Done: a person named on a day is
  alive on that day. Files: `src/map_maker/history/pipeline/residents.py`. Needs: best done with
  LW-D3, which has to keep shown persons in place. Size: small.
  [plan](docs/strategy/living-world/rules.md#residents)
- **Who rebuilt a deserted town.** The owner asked on 2026-12-19 that a town's notes record the
  desertion and the rebuilding. Both have dated rows with a sentence, but neither says who came
  back. Done: the resettling names its people or kingdom. Files: `history/domain/text.py`,
  `history/pipeline/towns.py`. Needs: nothing. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#19-december-2026)
- **Say when no event explains a change of hands.** 28,780 of 106,770 towns changed kingdom at least
  once with no event. Done: the page says "by the close of the 27th century held by …; no recorded
  event explains it". Files: `history/pipeline/pages.py`. Needs: the owner's choice of words. Size:
  small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#what-a-closing-date-means)
- **Parent study.** Nobody knows what another planet does to a history: v70 has 7.9 % more capacity
  than v32 and a median height of 375 m against 724 m. Done: one seed and one code on both planets
  (and a stitched one), compared by LW-K2's tools. Needs: two long builds, the factorisation first.
  Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#which-planet-carries-play)
- **Settings that do nothing.** Eleven rule settings are in the scenario and its schema and no rule
  reads them: `WAR_RAID`, `WAR_REACH`, `WAR_GATES`, `WAR_FORTS`, `WAR_EXPOSURE`, `FORT_HOLD`,
  `ROUTE_RAID`, `ROUTE_REACH`, `LIMIT_H`, `MIN_SHARE` and `PRESS_H`. They belong to rules that raids
  with a way replaced. An override of one is accepted and changes nothing. Done: they are gone from
  the settings and the schema, and the three tests that set `WAR_RAID` use a setting that acts.
  Files: `src/map_maker/history/domain/settings.py`, `schemas/history/scenario-v1.schema.json`,
  `tests/test_history_authored.py`, `tests/test_history_build.py`, `tests/test_history_step.py`.
  Needs: nothing. Size: small. [decision page](docs/decisions/living-world.md#raids-and-strongholds)
- **Towns in the sea on local maps.** Local maps bend the coast by up to 20 km, so 930 towns, 916 of
  them ports, have their place in the water there, 8 capitals among them. Done: whatever draws a
  town on a regional map takes its place from the product's coast test (`Coastline.contains`) and
  keeps it. Files: `src/map_maker/history/adapters/overlays.py`,
  `src/map_maker/history/pipeline/places.py`. Needs: LW-I7 builds the same for strongholds and
  ports; do it there or before it. Size: medium.
  [report](docs/research/living-world/2026-11-12-the-shore-of-local-maps.md)
- **How far a small edit spreads.** A harvest 3 % richer moves 77 % of the cities, but nobody has
  measured what one edit of a town does. Done: on three seeds, seats placed again with 1 % more or
  fewer people at ten towns each, half of them near a tie, and the distance seats move reported.
  Seats are held in place only if one edit moves a seat more than three spacings. Files: a script
  under `artifacts/research-notes/`, `src/map_maker/history/pipeline/kingdoms.py`. Needs: a long
  build or LW-B12. Size: medium.
  [report](docs/research/living-world/2026-12-03-outside-view-on-the-living-world.md#5-measurements-still-to-make)
- **Two overrides of equal scope.** The later one in the file wins, and of two circles the smaller,
  even where neither holds the other. So putting a file in another order changes the history without
  a word. Done: the owner keeps the rule, or the build names the conflict. Files:
  `src/map_maker/history/domain/overrides.py`. Needs: the owner's choice. Size: small.
  [ADR-0172](docs/adr/0172-entries-have-an-order-and-report-their-fate.md)
- **Causes for what happens to a town.** A town's fortune turns without a reason and decides that 35
  % of towns end under half their best (Europe 22 %); unrest far from a court, about a third of all
  plunder, has no cause in the record either. A page can only say that it happened. Done: a turn of
  fortune and an unrest name a cause that the world or the record holds (a silted harbour, a lost
  market, a hard overlord), with the figures unchanged. Files:
  `src/map_maker/history/pipeline/towns.py`, `pipeline/plunder.py`, `domain/text.py`. Needs: the
  rehearsal, to see whether a game master misses it; an `ALGORITHM` bump and the figures report.
  Size: large. [decision page](docs/decisions/living-world.md#towns-and-markets)
- **Words of a ward in two rare cases.** A drought that reaches a warded town's market area only in
  a later century, because the area moved, is turned away without a `spared` row; and the fate of a
  ward says "turned them away" also for a drought it only shortened. Done: each has its row and its
  word, with a test. Files: `src/map_maker/history/pipeline/wards.py`, `pipeline/fates.py`. Needs:
  nothing. Size: small. [plan](docs/strategy/living-world/scenario.md#wards)
- **Wetlands and exact edges of land cover.** The 12 km mesh finds a quarter of Earth's wetlands
  (1.8 against 6.9 %), and two overlapping windows agree in cover to a few thousandths, not exactly,
  because terrain position reads averages from beyond the window. Done: wetlands by region are
  within a third of Earth's on province maps, and the same place has the same cover in two windows.
  Files: `src/map_maker/terrain/pipeline/planet_cover.py`. Needs: world-fixed water sheets for the
  second part. Size: medium.
  [report](docs/research/living-world/2026-11-10-land-cover-and-tree-instances.md)
- **Idea: what the rules lack beside Earth.** No rising leaves a trace when it is put down; its only
  causes are distance and faith; nobody invades from outside the map; no plague drives people from
  town to country; war kills nobody outside the towns it plunders. Take one up when play asks for
  it. Size: medium each. [decision page](docs/decisions/living-world.md#unions-risings-and-clients)
- **Idea: Earth data outside Europe.** Self-rule by river towns rests on Europe, the pace of
  conversion on two summaries, leagues on nothing. One more region each would say whether the rules
  hold. Size: medium. [report](docs/research/living-world/2026-11-18-self-rule-by-river-towns.md)
- **Idea: keep the ways of marches and raids.** The map marks where they were decided. With the way
  stored it could draw the march. Size: small; it adds rows to every build.
  [guide](docs/world-history.md#see-a-build-on-the-map)
- **Idea: the history against Earth's regularities,** such as how long large states last, starting
  with one matched definition. Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)


## Living world: at the table

Why things are as they are: [decision page](docs/decisions/living-world.md).

- **Write down the planet for play.** The owner pinned relief v70 provisionally on 2026-12-19, and
  stitched relief (ADR-0193) has come since. Done: the plan names the pinned build and its hash.
  Files: `docs/strategy/README.md`. Needs: the owner's choice (v70 or a stitched planet), best with
  the parent study. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#which-planet-carries-play)
- **A history or a mask on the wrong planet.** The overlay adapter checks the node count and 64
  towns, which two planets on one mesh pass; `--mask` takes any file of the right shape. The app
  compares build hashes only for a planet opened from its build. Done: a ground hash at every join,
  and a mask that names its build. Files: `history/adapters/overlays.py`,
  `terrain/adapters/known_mask.py`, `cli.py`. Needs: nothing. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#which-planet-carries-play)
- **Names and notes in a running campaign.** A campaign reads names and texts from its build's
  `scenario.resolved.json`, whose hash is checked, and has no key of its own for them. So the game
  master cannot name a town or write a note on it during play: that needs a new build, and a
  campaign cannot move to one. Done when `names` and `text` rows can be set in the campaign's folder
  and every page, search, map and player version uses them. Files:
  `src/map_maker/history/application/reading.py`, `adapters/campaign_files.py`. Needs: nothing; the
  rule that names given to players win comes with it. Size: medium. [history
  guide](docs/world-history.md#shape-the-history)
- **Commands for the three hand edits of `campaign.json`.** Setting the present back, naming another
  home and sharing a folder of cards are done by editing a file that also holds the secret of the
  players' keys. Done when `history campaign` has an option for each. Files: `src/map_maker/cli.py`,
  `application/campaign.py`. Needs: nothing. Size: small. [history
  guide](docs/world-history.md#play-a-campaign)
- **Mark what is secret on the game master's pages.** `now.md` marks secret parts, the pages in
  `pages/` do not: a cult or the god behind a ward stands there like anything else, so reading a
  page out can give it away. Done when a row that the party's home may not know says so on its page.
  Files: `src/map_maker/history/pipeline/pages.py`, `adapters/pages.py`. Needs: nothing. Size:
  small. [history guide](docs/world-history.md#an-evening-at-the-table)
- **One command for the end of an evening.** Playing a card, moving the date, placing the party,
  pages, and the players' version are five commands that each open the build again: about 40, 40,
  40, 50 and 115 seconds. Done when one call does them over one opened campaign. Files:
  `src/map_maker/cli.py`, `application/campaign.py`. Needs: nothing. Size: medium. [history
  guide](docs/world-history.md#time-and-memory)
- **`history people` for play.** It takes a build but no campaign, and prints identities without
  names, although the local events name the same residents (`ResidentNames` in
  `application/cards.py`). Done when it takes a campaign at its present day and prints names. Files:
  `src/map_maker/history/application/people.py`, `cli.py`. Needs: nothing. Size: small. [history
  guide](docs/world-history.md#residents)
- **Memory check before a history command.** `history build` (6 GB), `know` and `export` of a whole
  history (4 GB) and the campaign commands (2 to 3 GiB) start however little memory is free; planet
  and region builds refuse. Done when they refuse with the figure and `--allow-low-memory`. Files:
  `src/map_maker/terrain/application/build_memory.py`, `cli.py`. Needs: nothing. Size: small.
  [history guide](docs/world-history.md#time-and-memory)
- **Keys that do nothing.** The scenario's `offices` and `fields` are read and checked, no rule uses
  them and no message says so; everything else a build cannot do is refused by name. Done when they
  are refused too until LW-D3 and LW-J4 build them. Files:
  `src/map_maker/history/application/build.py`. Needs: nothing. Size: small. [history
  guide](docs/world-history.md#build-the-history)
- **Effects of a played card.** An end of a card may carry `effects`; five of the tool's ends do.
  They are checked, but nothing applies or shows them. Done when they act through the journal
  (LW-G3, a rebuild of a world in play) or, until then, `campaign cards --played` prints them as a
  hint. Files: `src/map_maker/history/adapters/card_files.py`, `application/cards.py`. Needs: LW-G3
  for the acting. Size: small for the hint. [history guide](docs/world-history.md#write-a-card)
- **One form for `--near`.** `history pages` and `diff` take a place or an identity with a distance,
  `find` only a position, `cards` a town or a position. Done when all take the same. Files:
  `src/map_maker/cli.py`, `application/find.py`. Needs: nothing. Size: small. [history
  guide](docs/world-history.md#search)
- **Campaign commands take 38 s.** `history cards` and every `history campaign` command that writes
  `now.md` take about 38 s and 2.2 GiB on the 3.2M-node build: 16 s read the campaign, much of the
  rest is the names of a people's towns and the residents. Done: a command at the table answers in
  under 10 s. Files: `src/map_maker/history/application/campaign.py`, `pipeline/names.py`,
  `pipeline/residents.py`, `pipeline/places.py`. Needs: a profile first; one guarded run of a few
  minutes. Size: medium. [guide](docs/world-history.md#time-and-memory)
- **A cancelled court move.** When the game master cancels a move of a court, the old capital stays
  with a kingdom that ends later. Done: the rule for it is decided, written in ADR-0173 and tested.
  Files: `src/map_maker/history/pipeline/forecast.py`. Needs: a decision. Size: small.
  [ADR-0173](docs/adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)
- **Small gaps of a campaign's present.** A town whose holder changes without an event has no line
  for it on its page; when one of several homes is deserted, what only it knew is dropped; a
  stronghold built since the last snapshot takes its node and kind from the next one. Done: each is
  fixed or accepted by name, with a test. Files: `src/map_maker/history/pipeline/present.py`,
  `pipeline/accounts.py`, `pipeline/pages.py`. Needs: nothing. Size: medium.
  [plan](docs/strategy/living-world/rules.md#the-day-of-a-campaign)
- **Shown names before the first real campaign.** From then on a change of `pipeline/names.py` must
  keep every name the players were shown; nothing does that yet. Done: a name once shown stays, with
  a test that changes the formula. Files: `src/map_maker/history/pipeline/names.py`,
  `application/campaign.py`. Needs: the owner calls a campaign a real one. Size: medium.
  [ADR-0167](docs/adr/0167-a-campaign-freezes-what-was-shown.md)
- **Idea: take back a player version by command.** A version that was not given out after all is
  taken back by copying a folder over `last.player/`; `--preview` avoids it when remembered. Needs:
  nothing. Size: small. [history guide](docs/world-history.md#from-a-campaign)
- **Idea: fewer local events at once.** A town can be offered more events than a table can use.
  Raising the distance between offers (`apart` of a card) from 20 to 30 km is the first thing to
  try, after the rehearsal. Files: `src/map_maker/history/domain/cards.py`. Needs: the rehearsal.
  Size: small. [guide](docs/world-history.md#local-events)
- **Idea: move or call off a war under way.** The forecast can shift only what has not begun. An
  `ends` beside `start` in a line of `forecast.jsonl` would do it. Files:
  `src/map_maker/history/pipeline/forecast.py`, `schemas/history/campaign-v1.schema.json`. Needs:
  LW-G3 may make it unnecessary. Size: medium.
  [ADR-0173](docs/adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)
- **Idea: Repeatable test of the tools at the table.** Six questions on two towns and a road, timed.
  Needs: the rehearsal. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)
- **Idea: Clue check.** Count the independent sources through which a secret can reach the party.
  Needs: LW-G2. Size: small.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)
- **Idea: One dated ruin,** visible on the map before and after its event. Needs: LW-I4, LW-I7.
  Size: medium.
  [report](docs/research/reviews/2026-12-21-outcome-of-the-development-review.md#ideas-nobody-tested)

## Technology, speed and tests

Why things are as they are: [decision page](docs/decisions/engineering.md).

- **The full suite takes 41 to 47 minutes.** It was 13 minutes on 2026-12-01. Almost nine tenths of the
  time are in the slow files. Share built planets between tests and use smaller ones. Done when it
  is back under 20 minutes with the same coverage. Files: `tests/conftest.py`, the files in
  `SLOW_FILES`. Needs: one timed run (`--durations=0`). Size: medium.
  [decision](docs/decisions/engineering.md#tests)
- **Hand over Earth's ground.** Regional maps of stitched planets read a 205 MB file that is not in
  Git and must be made by hand from a 1.5 GB download. Until it can be fetched or made by one
  command, `stitched` cannot become the only relief. Files: `benchmarks/planet/relief_library.py`,
  `src/map_maker/terrain/adapters/earth_ground.py`. Needs: the owner's choice of where the file
  lives. Size: small. [guide](docs/world-planet.md#earths-relief-for-regional-maps)
- **A fixed planet for regional work.** Save one 200,000-node build and a few named windows, and
  give one command that builds the windows before and after a change and reports the differences.
  Files: `benchmarks/planet/`. Needs: nothing. Size: medium.
  [decision](docs/decisions/engineering.md#one-repository-one-package)
- **Move window work out of the adapters.** Window relief and waters are in
  `src/map_maker/terrain/adapters/planet_region.py` (2,417 lines) and meander geometry in
  `planet_natural.py` (1,527 lines), so they can only be tested with the drawing. Done when they are
  in the pipeline and maps are unchanged. Needs: no other session in these files. Size: large.
  [plan](docs/strategy/README.md)
- **One shared `smoothstep`.** There are 13 private copies, 11 in the pipeline and 2 in the
  adapters. Merge them where results stay equal to the bit. Needs: nothing. Size: small.
- **Long functions.** `generate_ground` (338 lines), `_complete` (294), `write_planet_build` (267),
  `enrich` (265) and `read_world_context` (236) each do several jobs. Split them when their package
  is changed anyway. Needs: nothing. Size: medium.
- **Climate diffusion is slow.** `neighbour_mix` takes 23 % of a 200,000-node build. Fewer or
  implicit steps change the climate slightly, so do it with the next climate version. Files:
  `planet_climate.py`, `planet_kernels.py`. Needs: a climate version. Size: medium.
  [decision](docs/decisions/engineering.md)
- **Keep lakes and ice outside the kept ground.** They are made inside it, so a change to either
  erodes the planet again. Files: `src/map_maker/terrain/pipeline/planet_ground.py`. Needs: nothing.
  Size: medium. [ADR-0188](docs/adr/0188-a-planet-build-can-start-from-a-kept-ground.md#refinements)
- **Kept ground in the app.** Only the command line can use it. Files: the Generate step,
  `src/map_maker/terrain/application/planet.py`. Needs: nothing. Size: small.
- **Measure memory where the check guesses.** Stitched relief with every map, recipes with rivers
  and lakes, a choice of several maps, more than two tile processes, and levels 2 and 3. Files:
  `src/map_maker/terrain/application/build_memory.py`. Needs: several long builds. Size: small.
  [decision](docs/decisions/engineering.md#memory)
- **Choose a licence** before anything is published, and check those of all packaged parts again.
  Needs: the owner's choice. Size: small. [register](docs/DEPENDENCIES.md)
- **Why the machine resets** when all cores are loaded is unknown, so heavy runs use 8 of 16
  processors, one run at a time. Needs: the owner (hardware). Size: unknown.
  [decision](docs/decisions/engineering.md#heavy-runs)
- **Settle the experimental branch of 13 December.** `artifacts/map-maker-experimental.bundle` holds
  9 commits that never reached `main`. What they measured is in the [flood, ice and moisture
  report](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md). Still missing on
  `main`, with tests there: two highland faults (see "Three small faults" under land relief), and a
  player export into a folder whose name holds `#`, `?` or `%` (`player_export.py` line 585;
  `index.py` does it right). Done when each is taken over or refused, and the file is deleted.
  Files: `history/adapters/player_export.py`. Needs: nothing. Size: small.
- **Idea: parallel drainage,** or an analytic end state for the last erosion steps. At most 17 % of
  an 800,000-node build is left to gain. Size: large.
- **Idea: less memory for maps.** Drawing at 4,096 px holds 3.7 GiB. Draw in strips or in 32 bits.
  Size: medium.
- **Idea: a planet at 6 km spacing** (12.8M nodes): about 25–35 minutes and 15 GiB by estimate. The
  limit is 4M nodes now. Needs: less memory for maps. Size: medium.
- **Idea: one file for a whole project,** with its JSON and its SVG inside. Size: small.
- **Idea: a hosted version.** Needs: a background worker, a cache of results, less memory for maps
  and a licence. Local use stays complete. Size: large.