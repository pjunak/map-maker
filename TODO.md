# Terrain tool backlog

The categorized backlog of open work. The [implementation plan](docs/strategy/README.md)
owns the order; [status](docs/status.md) says what already works, and Git
history and the [dated reports](docs/research/README.md) keep completed work.
Failed trials and revisit gates are in the
[method register](docs/decisions/README.md).

Labels: **P0** is a prerequisite within its feature; **P1** is high value once its
P0 exists; **P2** is a later extension; **Research** means compare approaches on
small synthetic terrain before choosing one.

## Current milestones (open items)

See the [plan](docs/strategy/README.md) for states and evidence.

- [ ] **The gates' missing mechanisms** (plan, [Now](docs/strategy/README.md#now-the-gates-missing-mechanisms);
  letters as in the [outside view](docs/research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)):
  - [x] S0: ceiling test of the sea floor's look. Earth's floor reads as Earth at the
    planet's mesh, so the look is within reach
    ([report](docs/research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md)).
  - [ ] S1: roughness in the plate's frame, stepped fracture zones, axial valley or
    high, ponded sediment. From S0: at this mesh Earth's grain runs mostly along the
    spreading direction (not along isochrons); the floor's cloud mottling is its two
    isotropic noise terms above 300 km, and the depth spread they carry has to move
    into structure or longer waves; the code's fracture zones run at a median 44° to
    its own flow lines. Prototyped with S2 on the S0 harness
    ([report](docs/research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md)); the port
    is the sea-floor item below.
  - [ ] S2: plateaus as events born at a ridge, split into conjugate pieces, with a
    swell, elongated ridges, a tail and a moat. After S1.
  - [ ] Look measures in the sea scorecard, as S0 chose them: roughness at
    160–1,000 km over roughness at 24–160 km (Earth 0.9–1.2, the planet 3.6–4.9), and
    directional band power on ridge flanks with a floor of about 100 m rms.
  - [x] Z2: overlapping windows draw a confluence's lines alike whichever branch
    continues: main stems are drawn in stretches between confluences
    ([ADR-0112 revision](docs/adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).
    Holding an inherited river to a world-fixed course was tried and rejected: it drew
    straight rivers over filled ground.
  - [ ] Z2 rest: where rims cut a confluence's catchment differently, discharges still
    follow each window's water (M6 item below). Ranking by the planet's area is no fix.
  - [ ] Z1: plains, lakes and outlets carried as objects into level-1 tiles. Lake outlets
    done: each open lake leaves by the planet's outlet, its outflow held below it
    ([ADR-0086 revision](docs/adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet));
    held plains done: a held plain and the land on its way out stay at or below the
    planet's plain, so it drains where the planet's does
    ([ADR-0124 revision](docs/adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do)).
  - [x] L0: continuity on the uplift field and on erosion snapshots; high ground and
    range gaps on fill paths; which gates move against each other over past scorecards
    ([report](docs/research/relief/2026-12-03-where-high-ground-is-lost.md)).
  - [x] L6 to L9: why the smaller large landmass stands lower, the basin fill's cost
    (0.6 and 0.8 points of R11 at 400 km), the authored province's smoothing, the margin
    crest at a set distance and in Earth's shape, and the late lift
    ([report](docs/research/relief/2026-12-04-coastal-ranges-against-earth.md)).
  - [x] An authored province changes the planet forcing only across its own transition
    (relief v60), where it had smoothed the uplift of all land.
  - [x] The margin crest in Earth's shape, belts at one height along strike and the
    smoothed closing rate and leading push are in the product (relief v61); the length of
    leading stretches was measured and the gate is not lengthened; the generated ranges'
    rock gives way under a drawn range
    ([ADR-0190](docs/adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md),
    [report](docs/research/relief/2026-12-04-the-coastal-crest-in-the-product.md)).
  - [x] The high-ground gates and the lakes are read on 3.2M builds of both seeds (relief
    v62, [report](docs/research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)): every short
    figure is closer and none is worse; seed 1337's terminal lake of 0.60 M km² at 800k is
    an open lake of 0.158 M km² at 3.2M, with an outlet to the south.
  - [x] Collision highlands behind long collisions (relief v69,
    [ADR-0191](docs/adr/0191-collision-highlands-rise-behind-long-collisions.md)): every
    high-ground gate is inside its band on both seeds at 3.2M. Land above 1.5 km
    5.33 → 9.31 and 4.76 → 9.51 %, above 2 km 2.56 → 5.59 and 2.42 → 5.95 %, broad high
    interior (M6) 0.45 → 3.23 and 0.79 → 4.18 %. What it leaves worse is in
    [accepted for now](docs/strategy/accepted-for-now.md#310-steep-slopes-and-rough-land-on-the-225k-screen)
    (3.10 to 3.12).
  - [ ] Range continuity at 400 km is inside its band on both seeds since relief v69
    (42.6 and 43.1 at 3.2M; 41.5 on the main seed with v62). The crest's height (2.1 to
    2.4 km against Earth's 3.8 km) and the first crest's place (212 to 225 km inland,
    drawn at 150, both v62): no mechanism, accepted for now
    ([accepted for now](docs/strategy/accepted-for-now.md#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests)).
  - [ ] Late lift tied to the ranges, held: a trade at every share (30 to 100 %). A next
    version needs more late volume on the ranges without taking it from the uplands
    between belts.
  - [ ] L1: closed basins as base levels during erosion, capped belt uplift (set aside
    with L4, a plate layout chosen from many for its spread over the continents).
- [ ] **Wonders** (ADR-0097 is the base for these):
  - [ ] More settings where wanted, such as a shattered volcano's breach direction
    (store it with the volcano) or a random tepui group's size.
  - [ ] Check suggestion scores against Earth analogues (where large craters,
    tepuis and escarpments actually survive) before trusting their ranking.
  - [ ] Cache aged wonders per wonder, so applying others does not age them again.
  - [ ] More kinds as needed (natural arches, sinkhole fields, ice canyons);
    below-sea-level floors for chasms and craters.
- [ ] **M2 planet relief:**
  - [ ] Conserving sediment deposition with flexure (a per-node G term was rejected).
    The outside view gives the two conditions the rejected trials lacked: spread
    sideways on low slopes, and room to subside in forelands and along passive
    margins (L2; after the gates).
  - [ ] Analytic steady-state finish or level-set parallel routing (faster fine builds).
  - [ ] Check the [polynomial albedo smoother](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#ice-albedo)
    on the actual inputs before lake formation and island placement. Compare both
    ice arrays, outlets, masks and repeat hashes before changing the algorithm.
  - [ ] Ice-sheet flow on a coarser mesh or with implicit steps: 119 s of a 508 s
    3.2M build, growing faster than the node count
    ([build speed](docs/research/engineering/2026-10-19-planet-build-speed.md)).
  - [ ] **Research:** Earth's rough ground runs on further than Aethelara's (a step of
    400 km along strike stays on it 51 % of the time against 37–40 %), and its high
    ground is broad: rough land below 500 m is 16 % of Aethelara's land against 11 %,
    and land 1–2 km high with little relief 4 % of seed 1337's against 8 %
    ([old ranges, low and broad](docs/research/relief/2026-11-18-old-ranges-low-and-broad.md#what-remains)).
  - [ ] **Research:** coastal land 25–100 km inland: 12 % nearly flat on 12 km cells
    against Earth's 22 %; no uplift or rock change tried moved it more than three
    points, as steady-state shields cannot be both as high and as smooth as Earth's
    ([coastal belt](docs/research/relief/2026-11-17-coastal-belt.md#what-remains)).
  - [ ] **Research:** rift flanks rise at one rate for all rifts, which puts the main
    seed's rifts at the high end of Earth's (shoulder 974 m, second only to Ethiopia's),
    and the lower flank stands 0.20–0.30 of the higher one against Earth's 0.39; try a
    rate that follows the opening speed
    ([rift flanks](docs/research/relief/2026-11-18-rift-flanks.md#what-remains)).
  - [ ] **Research:** the main seed has few minor belts, as the regional gate of
    ADR-0147 leaves most of its land without them
    ([old ranges, low and broad](docs/research/relief/2026-11-18-old-ranges-low-and-broad.md#what-remains)).
  - [ ] **Fix:** the closing rate at a plate boundary is taken across mesh edges at any
    angle, so shear leaks into it; blending over 100 km hides the noise
    ([ranges as open arcs](docs/research/relief/2026-11-18-ranges-as-open-arcs.md#what-remains)).
  - [ ] **Research:** how far river sediment moves the sea floor. On a 12k-node build,
    14 % more sediment (relief v69 against v68) moved 7,025 of 8,384 sea nodes by a
    median of 412 m, at a median of 1,269 km from the coast; one river mouth less moves
    the floor by up to 2.1 km as far as 900 km out. Earth's sediment builds shelves and
    fans near its mouths. First check whether it holds at 200k and 3.2M and whether it
    is a threshold or true spreading (`g2_pins.py` in
    `artifacts/research-notes/geography-2026-12-10/`; ADR-0191, open points).
  - [ ] **Research:** the swell loses height on the fine mesh. On Earth's land, ground
    1337+3, the swell land's mean falls 98 m from 225k to 3.6M (173 m in Africa, 143 m
    in South America) against 31 m on ground 20261006+1, which keeps 1337+3 under R2
    and R9 at 3.6M
    ([accepted for now](docs/strategy/accepted-for-now.md#312-one-fine-earth-ground-short-of-upland)). The
    drop grows with height and distance inland, not with rain; the process is unknown,
    and finding it needs a 3.6M run's runoff (`T5-why-1337-3.md` and `t5_swell.py` in
    the same notes).
  - [ ] **Fix (with the strips work):** a stretch with almost no closing gets a
    full-weight highland: it qualifies on the belts' floored closing rate, and the
    weight does not depend on the shortening budget, so a long, nearly strike-slip
    boundary gets one 190 to 310 km wide with a 2 km target (ADR-0191, open points;
    review finding 4 in `G2c-review.md`). Counted: rare, 2 of 258 stretches on 28 seeds
    qualify through the floored rate alone; low budgets are modest rates and short ages.
    The cure is the budget ramp of the highland-and-belt step below, not the unfloored
    rate ([report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)).
  - [ ] **Fix:** where two highland footprints overlap the target height jumps across
    one edge (up to 1.3 km near a triple junction; a weight-averaged target is the
    remedy), and `settled_forcing` leaves out the step clamp of `evolve`, so for steps
    above 1,250 kyr the saved uplift exceeds what the surface received (pass the step
    length through) (ADR-0191, open points).
  - [x] **Relief v70.** Apply the approved 300 km² floor in the plain head grade
    ([measurements](docs/research/relief/2026-12-15-plains.md)).
  - [x] Rebuilt both 3.6M Earth grounds and both 3.2M Aethelara planets. All
    previously passing gates held under the planet’s ice convention. Kept the
    current queue and [measured outlet changes by source area](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#plains-and-outlet-stability).
  - [ ] **The thin high strips, in this order** ([report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#what-is-open-in-order)).
    Margin crests make 49 to 80 % of what is left on v69, and no margin change passes
    alone (lowering the crest loses R11 and high land on ground 1337+3):
    - [ ] C5: one consultation on the margin and grain system with T8 to T10 in hand.
    - [ ] A two-class margin, trialled at 3.6M: a low rough coast range (the crest at a
      gain of 0.55 on range rock, or lower) and at most one broad cordillera of 250 to
      450 km on the leading stretch with the best length times seaward rate, allowed to
      be absent (the plate model has no subduction margins to select by).
    - [ ] The highland-and-belt step: a ramp on the collision budget from about 400 km, a
      wider minimum so a core above 1.5 km is at least 250 km wide, and the belt under a
      small budget held low and rough with its rock taken from its shape.
    - [ ] The product package with its ADR, superseding decisions 4 and 5 of ADR-0190
      (the crest's volume held, its rock the band's). Scored by the thin length at 1.5
      and 1.0 km at 3.6M, then the quiz remade from new builds.
  - [ ] **Research, before more work on the strips:** relief from another source than the
    long erosion, which erases the grain (direction coherence of valleys 0.22 against
    Earth's 0.33) of every tested start, Earth's own relief included
    ([report](docs/research/relief/2026-12-29-relief-look-comes-from-the-long-erosion.md)). A rock fabric failed too
    ([report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#7-a-rock-fabric-t9)).
    - [x] A first window stitched from Earth's patches over the planet's broad heights:
      the spurs are gone by eye and hollows are as common as on Earth.
    - [x] The same on the whole sphere, in the generator as `--relief stitched`
      ([ADR-0193](docs/adr/0193-relief-may-be-stitched-from-earths-patches.md),
      [report](docs/research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)): the spurs are
      gone, and no land gate is lost on two seeds generated at 3.2M nodes. Hollows are drained by
      valleys, not by erosion.
    - [x] The zoom of a stitched planet: levels 1 and 2 read the same places on Earth at 5 km and
      1 km, with the planet's rivers and lakes laid into that ground
      ([ADR-0194](docs/adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md),
      [report](docs/research/regional-maps/2026-12-29-regional-levels-read-from-earth.md)).
    - [ ] Make `stitched` the only relief and drop the setting: waits for a way to hand over the
      205 MB of Earth's relief.
    - [ ] FS5 on stitched relief: 1,722 m on the first seed at v73 (1,716 m before the new
      volcanoes and valleys), at most 1,708 m, from delta shelves at other river mouths (v70's
      eroded planet passes by 2 m).
    - [x] Seamounts stay put when a shelf changes
      ([ADR-0189](docs/adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md), relief v73).
    - [x] Ordinary volcanoes on stitched relief: Earth's sizes, high ones only in rough country
      ([ADR-0196](docs/adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)).
    - [ ] Calderas are perfect circles at 1 km.
    - [ ] Rifts and foreland basins on stitched relief: narrower than the 200 km the erosion
      keeps, so the patches overwrite them.
    - [x] Valleys of a stitched planet widen with the land their rivers drain
      ([ADR-0195](docs/adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)).
    - [ ] Measure the memory of a planet build with stitched relief, with drawn ranges, rivers
      and lakes, and with a few maps: the memory check was measured without them and counts any
      set of maps but relief alone as every map.
    - [x] A learned generator, Terrain Diffusion, on the same window: weak for the world
      map, strong for the zoom to 90 m under the stitched relief
      ([report](docs/research/relief/2026-12-29-terrain-diffusion-trial.md)).
    - [ ] The regional levels from Terrain Diffusion, held to the stitched relief, with a
      step that connects the rivers; beside today's regional maps in one place. Optional,
      because it needs a graphics card and an environment of its own.
  - [ ] **Research, after the strips:** gentle interiors of highlands. Earth's
    convergent plateaus have 32.5 % of their area under 1 km of 50 km relief, v69's
    mature cores 0 to 3.1 %; candidates are basins inside mature cores that drain
    inward and fill, and less incision in the core. Likely cure for R5 and R7 near
    their ceilings ([report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#4-what-the-remaining-strips-are-t7)).
- [ ] **M3 climate:** monthly outputs, below-sea-level basins and an energy-balance check.
  - [ ] Separate advection error from wind convergence with a rotating tracer and
    the pressure winds. Correcting diffusion alone left the largest rain misses
    ([water ledger](docs/research/climate-and-water/2026-12-13-flood-ice-and-moisture.md#atmospheric-moisture)).
  - [ ] **Research:** in winter, Siberia gets a sixth of Earth's rain and Mongolia and
    north-east China four to six times theirs. The climate's high sits over 55–70°
    instead of about 48°, polar easterlies blow over Siberia, and the storm belt peaks
    at 47°N. Europe is too wet in winter under a trough too far south
    ([winter snow](docs/research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md#what-remains)).
  - [ ] **Research:** mid-latitude rain shadows are weaker than Earth's (Patagonia's lee
    860 mm against 200) ([rain follows rising air](docs/research/climate-and-water/2026-11-21-rain-follows-rising-air.md#what-remains)).
  - [ ] **Research:** subtropical west coasts get five to seven times Earth's rain
    (Chile at 30°S, Namibia), and the Paraná and southern Brazil a tenth to a fifth.
    Poleward air now rises (ADR-0178), which wets east coasts to 0.7–0.9 of Earth's;
    winds fitted to Earth's lost India's monsoon, and a second pass in which rain heats
    the air needed an unphysical low
    ([east coasts](docs/research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#what-remains)).
  - [ ] Ice shelves in cold embayments and seasonal sea ice; mountain glaciers
    below the mesh spacing ([ice report](docs/research/climate-and-water/2026-10-13-ice-sheets.md)).
- [ ] **M4 workflow:** switch between two builds in one view in the World tab.
- [ ] **Authored geography** (plan step 1; recipe version 3), in order:
  - [x] Tiles: a held course stays above its exit, with its banks above it, where
    the ground beside it drains to a lower outlet (tiles v40, ADR-0183 revision of
    2026-12-01; [measurements](docs/research/authoring/2026-11-25-drawn-river-courses.md#a-course-beside-ground-that-drains-elsewhere)).
  - [ ] Tiles hold a closed lake on a volcano's flank at its level less the
    edifice, far below the ground (−269 to −409 m beside Cedar), with or without
    drawn rivers; tile rivers near it drain into it.
  - [ ] Tile courses stand a median 23–28 m below the planet's (80,000-node
    parent); a level-3 tile on a low reach keeps 0.28 of its course (not
    examined).
  - [ ] Rework the window's inner course and its mouth level (the level-2 window's
    course is a filled flat for about 80 km; raised it spills sideways), then try the floor
    at the planet's course line in a tile's erosion again: a tile's course on a low reach
    starts up to 65.9 m under the planet's line, and the expected failure
    `test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet` reopens it
    ([accepted for now](docs/strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design),
    [T45](docs/decisions/regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion)).
  - [x] A second river into a lake is held only above the lake, so it cannot pull
    the lake down (ADR-0184, revision of 2026-11-29;
    [measurements](docs/research/authoring/2026-11-25-drawn-lakes.md#a-second-river-into-a-lake)).
  - [x] Maps, tiles and windows draw only the part of a river into a lake that the
    build held (ADR-0184, revision of 2026-12-01).
  - [ ] An honoured second river's water wears the lake's outlet down (Northfeed
    leaves Glassmere 25 m lower at 200,000 nodes, none at 50,000): decide whether a
    drawn lake's level should ignore its drawn inflow.
  - [ ] Planet rivers into planet lakes on regional maps: a big river graded to its
    lake lies within the 2 m a window lets lake water stand, so the lake may reach
    up its valley; drawn rivers are held to 2 level spacings since the ADR-0183
    revision of 2026-11-25, other rivers untested.
  - [ ] Drawn ranges (built, ADR-0185), still open:
    - a single ridge drawn beside a plate belt: the belt's rivers cross it and
      hold stretches down (9–11 % rms at 800k; reported with what to do, not
      fixed);
    - regional windows stand 5–10 % above the planet's crests, over drawn ranges
      and plate belts alike; a rise towards a tile's rim was not confirmed (no
      trend by distance from the tile centre), 1–3 % is the smooth sampling of
      the planet, the rest is not traced (paused 2026-12-01; next runs in the
      [trace](docs/research/authoring/2026-11-26-drawn-ranges.md#a-trace-by-distance-from-the-tile-centre));
    - level-3 windows over a crest shift as a whole against the planet (96–236 m
      up over the drawn range, 156 m down over a belt at 3.2M), which decides
      their crest; it is level 2's detail (15 km squares of level 2 scatter by
      90–210 m); levels 1–2 agree as plate belts do (2 % and 5 % above);
    - one level-3 window over the single ridge stands 126 m above its level-2
      window (the other 11 agree within 2 m); not traced.
  - [x] Sea realism, one relief version: relief v57
    ([ADR-0186](docs/adr/0186-the-sea-floor-follows-earths-depth-by-age.md)), depth
    by age, a spread about it, plateaus as chains of domes, basins behind arcs and
    narrow openings. Landed on 800k builds: seed 1337 fails only S5 and S6, seed
    20261006 only S5, near-margin medians that lie 350–400 m shallower at 800k
    than at 3.2M, as on v56; authored sea areas keep their targets.
    The owner found the plateau outlines not close to Earth's (2026-12-02); relief v63
    replaced them with ridge-born plateaus (the port below).
  - [ ] Port the plate-frame prototype
    ([report](docs/research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md#order-of-terms),
    [ADR-0189](docs/adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)) in four
    parts:
    - [x] P1, relief v58: the ridge frame; fabric, fracture zones, axial relief, plains
      and seamounts; the long wave in place of the depth spread; no isotropic hills;
      `relief_m` sets the fabric's rms. Checked against the prototype on kept 3.2M
      ground; no planet build of v58 yet.
    - [x] P2, relief v59: margins by type and land-part size in place of the shelf-width
      and slope-length noise; the coastal trench on the side the land's plate moves to.
      Checked against P1 and the prototype on kept 3.2M ground; no planet build yet.
      Slope and rise fitted to Earth's margins by type (shape exponent 1.4, rise from
      the foot, passive rise 300 km); the trench's inner wall is the margin; where
      several lands' margins overlap the shallowest floor stands, and later stages read
      that standing margin; the trench fades off shelves wider than 100 km. The shelf
      share and the far sea at 200–3,000 m and 5–6 km stay out of band for P3: Earth
      carries them with shelf seas, polar shelves and more coast (1.67 km per 1,000 km²
      of sea, the planet 1.24).
    - [ ] Active margins lie within 190 m of Earth's to 100 km past the shelf edge and
      307 / 409 / 224 m too deep at 100–150 / 150–300 / 300–500 km, past the trench's
      axis (28 active segments; the wide-shelf fade and the ball front moved which
      segments count as active, 36 before them)
      ([ADR-0189](docs/adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)).
    - [ ] The median depths just past the shelf edge on the relief v68 3.2M builds
      ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)): main passes FS4 and FS5 (508.5 m and 1,700 m, FS5 8.5 m inside
      its deep edge of 1,708); seed 1337 is 13 m and 21 m too deep (534.3 m against
      521 m, 1,730 m against 1,708 m). Before the volcanism stage the main seed's floor
      reads 458 and 1,422 m: the builds' deeper medians come with the volcanic islands,
      which are coast with steep flanks (inferred from the two readings; not separated by
      island and mainland margins, not read for seed 1337). Accepted for now; reopens
      with the islands' flanks (an apron or shelf about a volcanic island) or with the
      active margins (the item above).
    - [ ] On Earth's own coastline the generator's shelf share is inside Earth's band
      (6.52 / 7.21 / 8.32 % over eight floors), so a drawn world's low share is its
      shorter coast's
      ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
      Open: the shelf stands elsewhere than Earth's (about half shared on a map): an even
      coastal strip and drawn enclosed basins instead of Earth's few very wide shelves,
      and shelf in enclosed basins that are deep on Earth. On the same floors FS1 is
      under its band on every floor (5.85 to 7.31 %), S2 under (13.3 to 14.4 %), and FS2
      over on one plate set (32.6 to 34.0 % against 30.32): too little floor between
      200 m and 3 km and too much at 5 to 6 km, also on Earth's coast. The gate S1 reads
      the drawn coast as much as the generator: shelf per km of coast would test the
      generator alone (not built).
    - [ ] P3 or P4: the plate-frame relief steepens two edges beyond the step test's
      bound (614 m/km against 412, at lon −140.8°, lat −19.6°, 264 km off the coast of
      the 3.2M kept ground); without it the steepest is 387 m/km. On relief v64 the
      steepest is 882 m/km at one axial nodal deep (floor 0.2 Myr old, 2,915 m below the
      floor without plate-frame relief, on an edge of 2.1 km: the slow-ridge valley, the
      segment end, the trace and a fracture-zone trough add up on an axis that now
      exists); four edges lie over 412 m/km, the other three seamount flanks, and the
      floor without plate-frame relief has none. A deep of that size is judged plausible
      beside Earth's nodal deeps at slow ridges, not measured
      ([report](docs/research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)). Not fixed.
      That step is 889.3 m/km on the recombined floor of relief v68 and
      889 m/km on the main seed's 3.2M build (at −27.8°, −6.4°, 5,690 m deep, 377 km off
      the coast; 617 m/km on the v62 build, which did not have the nodal deep); seed
      1337's largest step is 827 m/km
      ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).
    - [ ] P3 or P4: a seamount clamped at the minimum sea depth leaves single nodes at
      20 m beside deep floor, and takes their surroundings out of the scorecard's far
      sea.
    - [ ] P3, in this order
      ([report](docs/research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md),
      [ADR-0189 revision](docs/adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md#revision-2026-12-04-package-3-starts-with-enclosed-basins-drawn-one-by-one)):
      - [x] The seeded default for enclosed basins nobody authored: a draw basin by
        basin at Earth's frequency by latitude (0.28 below 40°, 0.69 from 40° up),
        a drawn basin shallow throughout on Earth's shallow-basin profile, falling to
        the floor outside over its open side (90 % of the way at 436 km); an authored
        sea area sets any basin. In the product as relief v62
        ([report](docs/research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md#9-the-default-in-the-product-relief-v62)).
        On the kept ground over 20 seeds it adds 3.02 / 4.47 / 5.77 Mkm² and takes S1
        to 5.01 / 5.43 / 5.80 % (band 6.18–9.75); the largest step at a changed node is
        512.8 m/km (see the open item below).
      - [x] Ridge-born plateaus of massifs in place of v57's plateau outlines: six
        provinces per 123.2 M km² of sea 35 to 140 Myr old and over 500 km from land
        (Earth's density), laid out in the frame of the ridge pair, each half fading
        out towards the other side of its pair; in the product as relief v63
        ([report](docs/research/sea-and-coast/2026-12-04-ridge-born-plateaus.md)). On the kept ground over 20
        seeds the radius is 437 km, the top 2,734 m, the flank 87 km and the top relief
        1,270 m (Earth 428 km, 2,900 m, 91 km, 1,600 m), solidity 0.73 against 0.54,
        FS1 3.62 % at the median; the largest step at a changed node is 131 to
        401 m/km.
      - [x] The ridge frame's defect: `plate_sea_floor_age_myr` put ridge nodes on both
        plates of an opening boundary (the test `across_m >= 0` also took the other
        plate's boundary nodes, at −0.0), so the two flanks of one ridge got reversed
        pair numbers, each with a positive side
        ([found in the plateau report](docs/research/sea-and-coast/2026-12-04-ridge-born-plateaus.md#the-frame-defect)).
        Fixed in relief v64: the ridge is the boundary nodes of the lower-numbered plate,
        so both flanks share one pair, one pole and one set of segments
        ([report](docs/research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)). Ridge
        edges with one pair across them rise from 0.6 to 99.6 %, ridge length with two
        flanks wider than 500 km from 1.9 to 47.4 %, conjugates kept from 0 to 10 over
        20 seeds (7 of them); no gate changes side. One of 32 opening boundaries has no
        ridge now (two nodes at the edge of the opening threshold), kept as the simpler
        rule.
      - [ ] The shallow patch 436 km from land at −62.1°, 36.4° (11 nodes shallower than
        1,000 m within 60 km, down to 20 m) whose flank holds a 515 m/km step in the
        floor, above the step bound of 412; the floor held it before the basins' draw,
        which lessens it. Not located before, and what makes it is not determined. The
        3.2M build of relief v62 has the same step at the same place (512.8 m/km).
      - [x] The far-sea area on the 3.2M build of relief v62 is 264.28 M km² against
        275.82 recombined on the v56 ground: the volcanism stage's 1,716 islands above
        sea level and 2,297 submerged tops shallower than 200 m, put into the recombined
        floor, take it to the build's figure exactly. Before and after figures of a
        sea-floor change are read on the recombined floor
        ([report](docs/research/sea-and-coast/2026-12-04-ridge-born-plateaus.md#the-far-seas-difference-explained)).
      - [x] Hotspot tracks with head plateaus: laid on the finished floor as its last
        step (a track lifts floor to no shallower than 300 m), fitted to Earth's ridge
        and chain; in the product as relief v65
        ([report](docs/research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md)). On the
        recombined floor FS1 rises from 3.723 to 4.630 % (band 7.48–11.20) and FS2 falls
        from 30.544 to 27.717 %, inside its band.
      - [x] Continental fragments: slivers of continental crust off passive coasts at
        Earth's count and area, standing off any land, laid after the shallow basins
        and before the tracks; in the product as relief v66
        ([report](docs/research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md)).
        On the recombined floor FS1 rises from 4.630 to 6.330 % (band 7.48–11.20).
      - [x] Island arcs, the last province of package 3, which is complete: a frontal
        arc behind each ocean-ocean trench and a remnant arc past its back-arc basin,
        laid after the shallow basins and before the fragments; in the product as
        relief v67
        ([report](docs/research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)). On the
        recombined floor FS1 rises from 6.330 to 6.963 % (band 7.48–11.20); nothing
        shallower than 200 m is made.
      - [ ] Open: back-arc basins take their segments from a field of their own, so a
        basin and its remnant arc can stand without a trench or frontal arc, and a
        basin reads as a rectangle by eye. On the relief v68 3.2M build the largest one
        (0.85 M km²) is box-shaped with straight sides, its remnant arc runs through the
        middle of the basin and the frontal arc beside it is two short scraps, so the
        order arc, basin, remnant arc does not read; the basins show no clear depth
        contrast ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md), by eye).
      - [ ] Open: island arcs read as ridges, not as island chains. On the relief v68
        3.2M build the longest arc (2,297 km) has a continuous deep trench (7,348 m) and
        a clean line parallel to it, but only 6 nodes above sea level; the volcanism
        stage's volcanoes (19 above sea level and 56 below in the view) form a chain
        100 to 150 km behind it, so the two stages do not share a line (by eye).
      - [ ] Open: the fragments' nearly flat tops and smooth outlines. On the relief v68
        3.2M build the largest (3.77 M km², 865 km off the coast) reads as a plateau with
        a clear scarp and a lobed outline, its top uniformly flat without banks or
        troughs and none of it above sea level (shallowest 20 m, where a track crosses)
        (by eye).
      - [ ] Open: a fragment can meet a margin feature at the shelf edge, since the
        stand-off is measured from land.
      - [ ] Open: an on-ridge plume's bank at the cap (about 600 by 300 km, the fabric
        smoothed under it) looks too smooth by eye. On the relief v68 3.2M build it is a
        broad smooth swell (relief 2,740 m, track 156 km), shallowest 306 m, with no
        island and no volcano ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md), by eye).
      - [ ] Open: the volcanism stage does not know the sea floor's hotspot tracks. On
        the relief v68 3.2M build an off-ridge track (2,472 km, 71 edifices, a head
        plateau at its old end) reads as a chain of elongated seamounts with a
        convincing head plateau, but no edifice stands above sea level and the
        volcanism stage puts no volcano on the line (by eye).
      - [ ] Open: some plateaus and banks are smooth ovals or near-perfect ellipses, and
        in places two sets of fabric lines cross in a cross-hatch, with a wormy texture
        at the mesh's scale ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md), by eye).
      - Not adopted: a rule per node for shelf seas, a flat chance of 0.5 and the shelf
        length by coast class
        ([T40, T41](docs/decisions/sea-and-coast.md#t40---a-rule-per-node-for-shelf-seas-enclosure-or-a-crust-definition-from-the-plate-model)).
      - [ ] Open: how the enclosed shortfall below 60° (1.70 Mkm² after the median draw)
        splits between the drawn world's shorter coast and the draw; whether blending
        widened and unchanged shelf segments removes the 543 m/km step of the shelf-length
        change; a crust field of the planet's own (a continental block with a stretched
        margin set per coast from the plate history), to which Earth's edge rule would
        apply; former ice as a predictor of Earth's polar shelves and its basins (no
        data on disk); Earth's crust type (CRUST1.0) in place of "no sea-floor age".
    - [x] P4, relief v68: builds of both seeds at 800k and 3.2M nodes scored by the
      scorecard, and a refit of the depth for age and of the long wave on the corrected
      ridge frame's ages ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)). The mean signed miss of the median by age band
      falls from +74.4 to +2.1 m and the worst misses p10 / p50 / p90 from 1,136 / 160 /
      321 m to 947 / 93 / 377 m. On the 3.2M builds FS2 is inside its band on both seeds
      and no sea gate left its band against v62; the drawn land, rivers and lakes are
      identical to the v62 builds', only volcanic islands move. With it the sea-floor
      port (ADR-0189) is complete and the sea is closed for now: S1, FS1 and seed 1337's
      FS4 and FS5 are accepted for now
      ([accepted for now](docs/strategy/accepted-for-now.md)), and the sea's open items
      here can be taken up one by one when the owner says so.
      - [ ] The median depth by age is within 93 m of Earth's in the bands older than 70
        Myr, not the 60 m aimed at, because the provinces lift the median unevenly (the
        law's own curve lies deeper than Earth's and the provinces bring the composed
        median up to Earth's).
        Accepted for now.
      - [ ] Open: FS1 is 1.3 to 1.6 points higher at 800k than at 3.2M nodes (8.004 and
        7.363 % against 6.423 and 6.019 %, read with the scorecard's code without its
        spacing check); why it depends on the mesh is not determined.
      - [ ] Open: the scorecard's long/short and A(flow) look measures are not read on a
        build: the plate-frame prototype's script reads its own parts file and removes
        its own depth law, so it would have to be ported.
  - Not carried from the retired generator: flat maps without a planet, look
    settings (height ceiling, roughness, coastal rise), brush strokes and single
    height points, depression and diagnostic overlays, the water-budget forecast,
    and context bound into coastal relief.
- [ ] **Planet path tidy** (plan step 2):
  - [ ] Window relief, waters and flow out of `adapters/planet_region.py`, and meander
    geometry out of `adapters/planet_natural.py`, into the pipeline.
  - [ ] One shared `smoothstep` in place of the six private copies in the planet
    modules.
  - [x] Cursor queries go through the application layer. The desktop and renderers
    share `MapViewport` in the rendering adapters (ADR-0187).
  - [ ] Shorten status.
- [ ] **M5 adoption:**
  - [ ] The scorecard (`python -m benchmarks.planet.scorecard`, ADR-0180) scores
    relief and sea gates. Remaining packages: move Earth's caches to
    `artifacts/earth/` with a tutorial and tools that rebuild each from public
    data; water gates (lakes, basins, runoff, dry land); climate gates, with the
    NCEP source recorded; mountain ice on Earth's relief; regional gates on
    refreshed windows (agreement of overlapping and nested maps, ponds on held
    plains, lake districts, colour slopes, nesting); then the first full run and
    the adoption ADR.
  - [ ] The generator on Earth's own land as the first reading of a gate, before the
    drawn world (the owner's rule of 2026-12-05,
    [plan](docs/strategy/README.md#follow-ups-and-large-checks)): Earth's land on
    Earth's 3.6M-node mesh as the input, the result beside Earth's real figure and the
    band. Done once for the sea floor, without deltas and volcanism, by a trial script
    ([report](docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
    The land's relief (uplift and erosion) on Earth's land is run by the geography
    track's trial scripts (relief v69, ADR-0191). Not built: a command for either in
    `benchmarks/planet`.
  - [ ] Gates and bounds as the owner chose on 2026-11-25, recorded in
    [accepted for now](docs/strategy/accepted-for-now.md): gates are sea-floor depths,
    high ground and the agreement of regional maps; steep ground, rough lowlands, the
    coastal belt, great river basins and the rain are accepted for now within bounds.
  - [ ] Unblock two checks: record the NCEP source of the temperature check, and
    rerun the planet's climate on Earth's relief for mountain ice (ADR-0142). The same
    ice hides highlands at high latitude from every gate: a core of 1.15 M km² at 65° S
    on the drawn world (seed 20261006) is 89 % under the build's own ice, and on Earth's
    land a mature highland of ground 1337+3 at 62.7° N is 98.8 % under it at 3.6M
    (ADR-0191, open points). Counted in Earth's convention, the steep slopes under that
    ice put R5 over its ceiling on ground 20261006+1 (0.0299 against 0.0274)
    ([report](docs/research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md#2-two-scoring-conventions)).
  - [ ] After every gate passes, return to each accepted item for a solution or a
    patch (plan step 7).
  - [ ] Both seeds accepted against it, and an adoption ADR.
- [ ] **M6 regional and local zoom:**
  - [ ] Acceptance thresholds for parent/child and neighbouring windows, in the
    scorecard.
  - [x] Overlapping regional windows drew a confluence up to 306 m apart where they
    ranked its branches differently; lines drawn in stretches between confluences
    agree (0 of 7,568 points); the regional tests' overlap test runs on a parent with
    today's belts (the basin-plain test still needs the old ones)
    ([ADR-0112 revision](docs/adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).
  - [ ] **Fix (Z2 rest above):** widths and bends still follow each window's water. Two
    causes, both where a window's routing rim cuts a branch's catchment. With the
    test's old rates and today's belts, a 44,975 km² parent river enters each window
    where the parent's 160 km step crosses its own rim, and the finer relief leads it
    from A's entry into the other branch than from B's, 60 km further down the step.
    With today's rates and belts no river enters: A's rim cuts both branches (7,951 and
    5,173 km²), B's only one (8,810 and 11,599 km²). On the 1,672 river cells both
    windows draw, 140 carry discharges more than 10 % apart (at most 79 %; with today's
    rates 143 of 1,616, at most 43 %): widths differ by up to 0.03 pixel and meander
    wavelengths by 0.2 of 0.3 pixel at 160 pixels. The planet's area sampled at the
    donors would agree by construction but picks another main stem than the window's
    water at 115 of 209 confluences, 84 of them a branch with under half the water.
  - [ ] Accepted for now, the tile rework parked: overlapping province tiles draw
    different valleys where their drainage networks differ. On steep ground of a v56
    planet they differ by 19–100 m RMS (above the 40 m bound) and part at small streams
    (1 of 22 at 200 km²), but finished windows of the same ground agree within
    0.3–1.1 m RMS; the planet's erosion terms and a changed start fit in the tiles were
    not adopted. Reopen if a level reads raw tiles
    ([regional agreement](docs/research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md),
    [accepted for now](docs/strategy/accepted-for-now.md#agreement-of-regional-maps)).
  - [x] A parent lake whose tiles hold its bed below its level was dropped by a window
    whose routing rim crossed that bed: within the parent's outline the level now holds
    the water (tiles v44,
    [ADR-0092 revision](docs/adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water)).
  - [ ] Whether the tiles' own ground drains lake 115 at a sill beyond the routing
    reach (31 km): its windows grew it by 204–491 km² under the v44 rule. The run with
    a doubled reach needs 4.8 GiB free.
  - [ ] Accepted for now: a river head starts 1–6 km further down in a window whose
    routing reach cuts off part of its catchment; a doubled reach closed the case tried
    at twice the time per window.
  - [ ] Accepted for now: whether a hollow counts as a pond or a filled plain follows
    the parent rivers that enter where a window's reach crosses them (74 km² in one
    window only, with a doubled reach).
  - [ ] Local (level-3) windows over a province split: not checked.
  - [x] **Fix (Z1 above):** level-1 tiles no longer pond a held basin plain behind ground
    rising across its way out: no plain node off lake cover stands more than 5 m above
    the planet's on three Aethelara tiles (up to 36 m before); four lake-shore nodes
    still fill to their lake's spill, 5–13 m
    ([ADR-0124 revision](docs/adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do)).
  - [ ] **Fix (Z1 above):** level-1 tiles now drain each open lake by the planet's outlet,
    within 0.4–3.4 km on the traced lakes, into the planet's next lake; the rest: some
    rivers below such an outlet hold 0.06–0.50 of the planet's water further down,
    where the tile's own drainage takes another course, and lake 88's 0.88
    ([ADR-0086 revision](docs/adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet)).
- [x] **Map views (ADR-0087):** political and history views from overlays
  (package LW-I3 of the living-world plan).
- [ ] **Living world** ([plan](docs/strategy/living-world/README.md), ADR-0157 to
  ADR-0175): land cover, peoples and history, persons, notes and play. The research
  is complete ([synthesis](docs/research/living-world/2026-11-10-vegetation-and-civilization-synthesis.md));
  a history is built with `map-maker history build` (LW-A0 to LW-A3, LW-B0 to LW-B10),
  read as pages with names, search and local calendars (LW-C1 to LW-C5) and drawn on
  the map as overlays with a political theme (LW-I3); land cover, symbols and trees
  and natural features exist (LW-I1, LW-I2, LW-I6). A whole history of 3,000 years
  builds in half an hour and keeps the prototype's figures (LW-B9c); events can be set
  by hand (LW-E1), a town can be warded (LW-E2) and players get a filtered export
  (LW-G1); a campaign keeps the day of play, a forecast (LW-G0) and what the players
  were told (LW-G3, first step), and offers local events (LW-G6). Next: a rehearsal at
  the table and the map data of the areas shown (LW-G5); persons, disasters and the
  shaping tools follow in the board's
  [order of work](docs/strategy/living-world/work/README.md#order-of-work). Packages
  and their status are on the
  [board](docs/strategy/living-world/work/README.md#board):
  - [x] Track A: foundations (package, identities and rows, scenario, build container).
  - [ ] Track B: the history engine, ported rule group by rule group.
  - [ ] Track C: names, notes and pages, search, local calendars.
  - [ ] Track D: persons (temperament and reigns, residents, offices, great persons).
  - [ ] Track E: authored events, wards, disasters.
  - [ ] Track F: refined time, the present, continuing from a century.
  - [ ] Track G: knowledge, the player export, rumours, campaign and freeze.
  - [ ] Track H: races and peoples.
  - [ ] Track I: land cover, trees, overlays, villages, features, sites, town maps.
  - [ ] Track J: orders, deities, monsters, items, resources, itineraries and more.
  - [ ] Track K: shaping tools (finder, what changed, keep, dooms, situations, goals).
  - [x] Track R: rework, done before any other package.
  - What the research left open is listed as
    [known gaps](docs/strategy/living-world/rules.md#known-gaps).
  - [ ] An entry inside one century (LW-R8) can name only kingdoms that stand at that
    century's end: a bond of 602 to 612 with a kingdom that falls in 641 is refused.
  - [ ] A client that breaks free is seldom left without the enmity `REVOLT_FOE` gives it (22
    of 1,606 risings): the foes are named once, before the relations are worked out again.
  - [ ] A move of a court that the game master cancels leaves the old capital with a kingdom
    that ends later; the specification of LW-G0 does not cover it.
  - [ ] Small gaps of a campaign's present (LW-G0): a town whose holder changes without an
    event has no line for it on its page; when one of several homes is deserted, what only it
    knew is dropped; a stronghold built since the last snapshot takes its node and kind from
    the next one.
  - [ ] Residents go by whole years (LW-D2): 19 of 981 local events name somebody whose
    death falls earlier in the same year, and a town has nobody in the year it is given up.
  - [ ] `history cards` and every `history campaign` command that writes `now.md` take about
    38 s and 2.2 GiB on the 3.2M-node build: 16 s read the campaign, much of the rest is the
    names of a people's towns and the residents.

### Geographic context

- [x] **Coast step.** Preview river inlets and islands at strengths 0 to 2 from a
  completed build, then export a separate source map in the app or with `world coast`
  ([ADR-0192](docs/adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md), [checks](docs/research/sea-and-coast/2026-12-14-coast-adoption.md)).
- [x] **Coast step, islands:** made one by one in chains from Earth's statistics, clear of
  volcanic islands ([ADR-0192](docs/adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md#refinement-2026-12-31-islands-made-one-by-one)).
- [x] **Coast step, headlands and coves** from Earth's statistics; deltas measured and
  dropped ([report](docs/research/sea-and-coast/2026-12-31-headlands-and-deltas.md)).
- [ ] **Coast step, second version:** existing detail measured by region, strength by
  continent, inlets wider than a node, and chains that follow the
  strikes of ranges. Designed, not tried; run
  [the batch of trials](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#the-batch-of-trials)
  together, which ends with Aethelara built on its stepped coast.
- [x] **Coast step, rivers of the second build:** held in their inlets as drawn rivers
  ([report](docs/research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)).
- [ ] Types of coast below 12 km on zoomed maps (fjords, skerries, built coasts, rock),
  from the same [design](docs/research/sea-and-coast/2026-12-31-coast-step-second-version.md#6-types-of-coast-below-12-km).
- [ ] **Source-quality follow-up:** add zoom-to-conflict navigation and broader
  native/high-precision export comparison when needed. Current reports highlight
  affected shapes but do not automatically zoom or diagnose every export setting.
  Draft mapping saves and bounded import cancellation remain separate follow-ups.
- [ ] **Exposure follow-up:** compare alternate geographic ranges/weighting
  when downstream scenarios need them; distinguish connected-ocean fetch from
  the current all-water geographic score. Retain coarse-cell and quadrature
  aliasing limits, including features missed without a mixed-support flag.
- [ ] **Geology follow-ups:** multipart/holed or polar-winding provinces, explicit
  world rebasing, optional per-field inheritance and broader complexity/memory
  controls only as needed. Current inputs have a hard categorical partition, simple
  rings and complete-profile replacement.

## Features

### Project portability

- [ ] **P2 — Evaluate a portable project bundle.** A bundle could package the
  JSON and authored source assets while retaining readable hashes; plain JSON
  plus relative files remains the default until portability justifies it.
- [ ] **P2 — Expose the engine through a hosted interface.** Keep local use
  complete and put job management, limits, authentication, and storage outside
  the deterministic engine.
- [ ] **P1 — Select a public project license before distribution.** Recheck the
  licenses and distribution implications of every optional scientific engine
  included in a hosted or downloadable build.

### Potential separate feature

Direct sculpting or manual patching of completed maps could belong in a
separate module or program. This is a possibility only, with no implementation
plan or dependency on the active input editor.

### Climate and environmental layers

- [ ] **P1 — Extend world-source usability after measured need.** Checkpoint/cancel
  long imports, profile dense curved coastlines and decide whether incomplete
  mapping drafts need a separate format. The current world save requires valid
  geography and complete assignments.
- [ ] **P1 — Define shared climate and epoch forcing.** Inputs include orbital,
  rotational and atmospheric assumptions, rough relief, ocean scenarios and
  authored overrides. Outputs need seasonal units, validity, budgets, provenance
  and uncertainty. Fixed modern geography is an explicit historical assumption.
- [ ] **P1 — Author climate-region guidance before generation.** Once consumed by
  a backend, let the user specify intended aridity/desert areas over the previous
  map, with conflicts and uncertainty visible. Do not expose a no-op paint tool.
- [ ] **P0 — Preserve world-to-region consistency.** Share one parent revision,
  global present, history and boundary forcing. Changes to macro relief or gateways
  can invalidate distant climates. Local aging must not replay time twice.
- [ ] **P2 — Add versioned climate-zone classification views.** Köppen–Geiger exists
  on the planet; add an ecological Holdridge-like view from continuous fields;
  keep thresholds, limitations and classification-version metadata explicit.
- [ ] **P2 — Generate biome suitability and display classes.** Partly done: fuzzy
  cover fields and classes from climate, slope, position and rivers (LW-I1, ADR-0168);
  aspect, substrate and authored exceptions remain. Use climate,
  elevation, growing season, slope, aspect, wetness, substrate and authored
  exceptions, preserving fuzzy transitions or confidence.
- [ ] **P2 — Generate separate overlapping environmental layers.** Bogs/wetlands
  are hydrology/ecosystem results, plains are landforms, tundra is a biome and
  fields are cultural land use. Forest, desert, marsh, fen, floodplain, alpine and
  coastal types belong only in layers with the corresponding semantics.
- [ ] **Research — Compare optional world engines when a specific gap warrants it.**
  Climlab supplies energy controls; GPlates/GPlately need specified plate histories;
  ExoPlaSim is an external full-climate comparator. Evaluate reduced ocean heat
  transport, GEOCLIM7, Isca/ROCKE-3D, alternate spherical meshes or learned
  surrogates only behind their own data, license, cost and validation gates.

## UI / UX improvements

The World workspace guides creation through numbered steps with explained defaults,
and geology is a step whose recipe follows world edits
([ADR-0096](docs/adr/0096-guided-world-steps.md)). A control must have a real backend
consumer.

- [ ] **P1 — Reflow long World source summaries in compact windows.** The separate
  nine-continent source summary below the map can still clip horizontally at
  1160 x 760; bind its wrapping width or give it a bounded scrollable region.
- [ ] **P1 — Fewer symbols on the world map of a history.** At world scale the stars of
  all capitals cover the settled land; show the greatest realms' first and the rest on
  zooming in, as towns do.
- [ ] **P1 — A map to hand out:** title, legend, scale and grid drawn into a saved image,
  and a history's layers in `world region` and `world view`.
- [ ] **P1 — From the map to the record:** click a town to read its page; rename it and
  add a note without building the history again.
- [ ] **P1 — Build a history from the app,** from the planet shown.
- [ ] **P2 — Start without a drawing:** generated continents as a source map.
- [ ] **P1 — Add recoverable autosave.** Keep autosave outside the authored
  project, identify recovery state clearly, and never treat recovery data as a
  completed user save.
- [ ] **P1 — Add recent projects and clear validation summaries.** Surface
  missing inputs, unsupported versions, conflicts, and output paths
  in language useful to a map author.
- [ ] **P2 — Improve keyboard and accessibility support.** Provide focus order,
  non-mouse authoring alternatives where practical, scalable text, sufficient
  contrast, and controls that do not depend on colour alone.
- [ ] **P2 — Prepare a hosted UI without changing the engine contract.** Reuse
  the same project schema and build operation; add upload, job, quota, and
  download UX only at the service boundary.
