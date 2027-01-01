# Decisions: Source maps and authored geography

What the author gives the planet: a world drawn as an SVG map, a geology recipe with seas,
rivers, lakes and ranges, and wonders. How to use each is in the guides:
[world maps](../terrain-worlds.md), [geology](../world-geology.md),
[geographic context](../world-context.md) and [wonders](../wonders.md). The dated evidence is in
the [research index](../research/authoring/README.md).

Two rules hold for all of it:

- **Only inputs are edited.** A finished build is read-only
  ([ADR-0047](../adr/0047-edit-generation-inputs-only.md)).
- **Valid and large enough are different things.** An input is refused only for what is wrong at
  any size. What a build is too coarse for is carried or skipped, and the report names the size
  that would honour it ([ADR-0181](../adr/0181-geology-recipe-version-3.md)).

## Source maps

**What holds now**

- The original SVG text is kept in the world document with its hash and is never repaired.
  Everything else is derived from it
  ([ADR-0070](../adr/0070-retain-world-source-and-workspaces.md)).
- A map is a whole world in Plate Carrée (longitude and latitude as x and y) on a sphere whose
  radius the author states.
- Shapes belong to the layer directly above `Land Shapes`. Layer names of Affinity, Serif and
  Inkscape count before generated IDs. Fills follow the file's own nonzero or even-odd rule, with
  no buffer, snapping or dissolving
  ([ADR-0071](../adr/0071-interpret-exported-svg-fills.md)).
- Small drawing errors are corrected in the derived coverage only and listed: overflow past a
  pole up to 1e-5 of the frame's shorter side, and overlaps of two continents up to 1e-4 of each
  shape's area. Larger conflicts are refused with the shapes' IDs
  ([ADR-0072](../adr/0072-bound-world-source-imperfections.md)).
- Limits of a file: 8 MiB, 4,096 shapes, 500,000 points.
- `world refine-coast` traces the zoomed coast into a new SVG, with the land areas kept within
  0.2 %. The file states its own coast detail, so regional maps do not add that detail again.
  Using it as the new source is the author's choice
  ([ADR-0095](../adr/0095-export-the-refined-coast-as-a-source-map.md)).
- The app leads through six steps: Source map, Planet, Geology, Generate, Wonders and Explore
  ([ADR-0096](../adr/0096-guided-world-steps.md)). The coast step that adds inlets and islands is
  in [sea and coast](sea-and-coast.md)
  ([ADR-0192](../adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)).

**Rejected**

| Option | Why not |
|---|---|
| A raster land mask in place of the vectors | loses islands, straits and owners below one cell |
| Merging continents at import | the border between two continents is not a coast |
| Give a traced shape to the drawn shape it overlaps most | two continents that share a border become one |
| Smooth each continent's outline alone | opens gaps and overlaps along shared borders |

## D01 — spherical coverage, water-piece topology, SciPy unit-sphere queries, GDAL/PROJ

**What holds now.** Geographic context is a check and a background, not an input of the planet:
it shows how well a grid resolves straits and islands. `world context` and the app make it; the
Geology step can show it. No stage of the planet reads it, and nothing moves water or heat over
it.

- Areas are spherical, and land shares come from the vector map, never from cell centres
  ([ADR-0073](../adr/0073-generate-spherical-geographic-context.md)).
- Water openings are the longest shared interval of two cells' water. That is not the narrowest
  width of a strait ([ADR-0074](../adr/0074-verify-context-and-measure-water-openings.md)).
- Shore distance uses a SciPy KD-tree on the unit sphere. It overstates by at most 12.5 km at the
  default 180 rows and 6.5 km at 360. Exposure to open water in eight directions is a score, not
  wave fetch or rain ([ADR-0075](../adr/0075-measure-spherical-geographic-exposure.md)).
- Water pieces keep their connections inside coastal cells, so a strait narrower than a cell
  stays open ([ADR-0078](../adr/0078-retain-water-piece-connectivity.md)).

**Known fault.** On Aethelara one sliver of water, 2.9e-12 km², leaves a water body in two parts
(49 parts for 48 bodies at 180 and 360 rows). The result names it in `fragmented_bodies`.

**Rejected:** one graph node per cell (joins waters that land separates), the cell's main water
body as a gateway, distances on the flat map, and bridging slivers by a tolerance.

**Reopens** when a climate or ocean model needs shore distance, fetch or gateways. Evidence:
[context](../research/authoring/2026-09-25-geographic-world-context.md),
[exposure](../research/authoring/2026-09-25-geographic-exposure.md),
[connectivity](../research/authoring/2026-09-25-water-piece-connectivity.md).

## Geology recipe

**What holds now** ([ADR-0076](../adr/0076-author-world-geology-inputs.md),
[ADR-0181](../adr/0181-geology-recipe-version-3.md))

- One document, version 3, holds everything: a profile for each continent, provinces, the ocean's
  default profile, and lists of ranges, rivers and lakes.
- A province replaces the whole profile under it. The highest priority wins; two provinces of
  equal priority may not claim the same land, or the same water when both have a sea part.
- The planet reads landform character, base height, relief, transition and sea profiles. Crust
  ages and durations are notes: nothing turns them into numbers.
- A province changes the ground only inside its outline and its own transition. Land beyond keeps
  the planet's own uplift and rock.
- An open recipe follows edits of its own world. A file needs exactly its world. There is no
  loader for older versions.
- Limits: 128 provinces of 256 points, 64 ranges, 64 lakes, 512 rivers. The coast step keeps 64
  rivers free for the author.

**Rejected:** a separate document per kind (they depend on each other), seas chosen by a point
(on Aethelara one click takes the whole ocean), inheriting single fields between profiles,
breaking ties automatically, and the former landform fields for feature size and direction
(no stage read them).

## Sea profiles

**What holds now** ([ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md))

- The ocean has a default profile, and a province may carry a sea part: automatic, shelf sea,
  marginal basin, ocean plateau or deep basin, with depth, shelf width, slope length, relief and
  transition.
- A target depth is met within 1 m on the finished floor wherever at least 20 mesh nodes measure
  it. Under 5 nodes the area is reported as not resolved.
- Only water changes. Coast, plates and sea-floor ages stay.
- The Geology step previews the floor on 200,000 nodes in about 2 s.

**Rejected:** a flat depth inside the outline (loses slopes and trenches), shifting the plate
floor before slopes and trenches are added (the area misses its target), and a separate
ocean-floor tool (its own grid, no plate age; nothing read it).

How the sea floor itself is made and scored is in [sea and coast](sea-and-coast.md).

## Rivers

**What holds now** ([ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md),
[report](../research/authoring/2026-11-25-drawn-river-courses.md))

- After every erosion step, and again on the finished ground, each node of a drawn course is held
  0.5 m below its lowest neighbour off the course and below the node upstream. Erosion then makes
  the valley, and the planet's own routing follows the line: 1.00 of the course on all three test
  rivers at 40,000 and 80,000 nodes.
- Regional tiles and windows hold the same course. There it falls no faster than the planet's and
  keeps its banks above it.
- A river must be at least three mesh spacings from the next one, except near a confluence.
- The coast step saves the rivers of its inlets as drawn rivers, so the next build keeps them
  ([report](../research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)).

**Rejected.** Share of each test course that the routing followed at 40,000 nodes:

| Option | Course 1 / 2 / 3 |
|---|---|
| Nothing held | 0.05 at best |
| A groove cut before erosion | 0.53 / 0.05 / 0.05 |
| Rock three times weaker along the line | 0.71 / 0.05 / 0.18 |
| Flow directions forced along the line | 0.05; the river runs on a causeway |
| Directions forced and heights made to descend | 0.58 / 0.05 / 0.05 |
| Held during erosion, not on the finished ground | 0.87 / 0.05 / 0.05 |
| Cut once into the finished planet | no valley, and regional tiles do not see it |

Two rivers only two spacings apart touched: 0.79 and 0.26 followed (800,000 nodes), against 1.00
and 0.99 at three. On tiles, holding the course once per run made 4 of 35 crossings worse, and a
floor at the planet's course line lost the window's course
([T45](regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion)).

## Lakes

**What holds now** ([ADR-0184](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md),
[report](../research/authoring/2026-11-25-drawn-lakes.md))

- The author draws the outline only. It gets no uplift while the planet erodes. On the finished
  ground a bowl is cut, from 0.5 m below the lowest point of the rim down to 100 m below it.
- The climate fills the lake, and it spills at its lowest rim. "Always full" keeps it at that
  level in any climate; the app calls this fantastic.
- A river may end in a lake or run once through it. Where no drawn river leaves, the planet picks
  the shortest route to the sea that keeps clear of other rivers.
- A second river into the lake is held only above the lake's level, so it cannot pull the lake
  down.
- A lake counts as honoured when water covers at least half its outline and the water outside
  covers at most a quarter of the outline's area.

**Rejected**

| Option | Result |
|---|---|
| Cut the basin only after erosion | the site stood 507–628 m above the level to cut to |
| Hold an authored level | 0–27 % of the outline under water |
| Authored depth or level at all | the rim that erosion leaves decides the level |
| Keep a river 0.5 m above the rim | 32 % of its course followed |
| A floor at the lake's level on each stretch | 0–5 % followed |
| Carry every river on through the lake | 66 % followed |
| Leave the second river out of the rim | the lake drains backwards into it |

## Ranges

**What holds now** ([ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md),
[report](../research/authoring/2026-11-26-drawn-ranges.md))

- A range is a crest line with a height per point, a width and a foreland side. From 300 km wide
  it is a main ridge with flanking ranges; narrower, one ridge.
- Inside its foot it replaces the generated uplift, and the soft rock of generated ranges with
  it. The foot's edge is ragged and only moves inward.
- Uplift is corrected per stretch of at most 100 km until the crest stands at its drawn height:
  four extra erosion runs on the final mesh by default.
- Between drawn points the crest wanders by up to 120 km × (leg / 1,000 km)^0.5. Legs under
  200 km stay straight, and drawn points are met exactly.
- On Aethelara at 3.2M nodes the crest stood 0.9 % rms from its drawn heights, summits and ends
  within 0.3 %, for 42 % more build time.
- A range counts as honoured when summits and ends are within 5 % and all stretches within 7 %
  rms.

**Open: stitched relief.** All of this was measured on eroded relief. With `--relief stitched` the
crest is corrected on the eroded ground, and then the shapes within about 200 km are replaced by
patches of Earth ([ADR-0193](../adr/0193-relief-may-be-stitched-from-earths-patches.md)). What a
drawn range becomes there has not been measured. Rivers and lakes are cut in afterwards: of 180
inlet rivers on a stitched Aethelara 173 were honoured.

**Rejected:** a fixed quiet uplift beside the range (a moat of 104–200 m), the median over all
land beside it (28 % too high), a straight foot edge (looks ruled), an edge that also moves
outward (a trough of 145 m), a foreland basin, and two variants of a rock cap (4.4 and 8.2 % rms).

## Wonders

**What holds now** (how each shape is made is under
[D23a](relief.md#d23a--volcanism-and-wonders))

- Wonders are a pass over a finished planet. Changing them repeats no erosion, and the regional
  tiles stay valid. At 200,000 nodes that is 5 s instead of 49 s
  ([ADR-0097](../adr/0097-wonders-as-a-layer-on-a-base-planet.md)).
- They have their own document, with a seed for each wonder. Each kind's settings are declared
  once, in the catalog ([ADR-0098](../adr/0098-wonder-settings-from-the-catalog.md)).
- An aged wonder is eroded on its own patch of about 120,000 nodes in about 3 s
  ([ADR-0091](../adr/0091-age-wonders-on-their-own-patches.md)).
- The app suggests the best four places per kind, at least 400 km apart. The scores rest on
  stated hypotheses, not on a comparison with Earth
  ([ADR-0099](../adr/0099-suggest-wonder-sites-to-keep.md)).

**Rejected:** wonders inside the planet build (every edit rebuilds everything), ageing them with
the regional tiles (erosion fills their hollows), noise drawn as gullies (they do not drain or
join), the deepest floors as fixed sinks (an erosion wave crosses the plain within 5 Myr),
explicit creep (100,000 substeps, 7 minutes), scoring every node (the ranking changes with the
mesh), and replacing random wonders by the best suggestion (would redraw every random planet).

## Accepted for now

Limits of the design, kept on purpose. What should be fixed is in the [TODO](../../TODO.md).

**Mesh size decides what a build can hold** (Earth-sized planet):

| Limit | Rule | 3.2M nodes | 800k | 200k |
|---|---|---:|---:|---:|
| Range, one ridge | at least 3 spacings wide | 36 km | 71 km | 143 km |
| Range, composite (from 300 km) | at least 7.5 spacings | always | always | 357 km |
| Rivers apart | at least 3 spacings | 36 km | 71 km | 143 km |
| Lake | at least 8 nodes | 1,100 km² | 4,500 km² | 18,000 km² |

The editor's marks for these limits are estimates from the drawing. The build counts mesh nodes
and can differ by a node or two.

**Rivers**

- A river drawn against the land becomes a trunk river and cuts off the rivers it crosses. Three
  test courses drained 4.11, 7.39 and 1.77 million km² where the natural rivers drained 0.18, 3.69
  and 0.018. On `four-shores` one such river moved land heights by 115 m on average. The river
  form warns of it. The report does not compare with the natural river; that needs a second build.
- Across a range the river cuts a gorge, in tests up to 986 m (80,000 nodes) and 1,347 m (40,000)
  deep. It also cuts through crater rims, chasm walls and volcanoes.
- A tributary whose valley lies below its confluence cannot be honoured; the build says so.
  Rivers that meet at under about 30° are too close for too long and are not enforced.
- On land at the 1 m floor the course cannot lie below its neighbours, so routing picks freely
  there. Under an ice sheet no river is drawn.
- Long straight legs and sharp corners of the drawing show on regional maps.
- **A regional tile's course starts too low on a low reach:** up to 65.9 m below the planet's
  line (median 25.1 m) on the synthetic test world, over about 200 km. The fall itself is right.
  A strict expected failure in `tests/test_planet_rivers.py`
  (`test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet`) guards it. Reopens when the
  window's inner course and mouth level are reworked; then try the floor of
  [T45](regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion) again
  ([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).
- Tile courses stand a median 23–28 m below the planet's on the 80,000-node test world. On
  Aethelara at 3.2M nodes the medians of three rivers were 9 m below, 3 m above and 37 m above.
- A build opened from disk gives regional maps that differ by about 0.0001 m in height from those
  of the same build in memory, because some fields are stored in 32 bits.

**Lakes**

- No authored level, no authored depth, no dams. Reopens if the owner wants dams.
- A lake in a dry place is a pan of 2–4 % of its outline or empty. In the wettest site tried it
  was 70–88 % full and closed.
- The water measures 91–109 % of the drawn area. The land around sinks: the rim by up to 275 m,
  the first mesh steps outside by 27–98 m on average.
- The planet's route out of a lake is the shortest, not the one the relief would choose. Draw the
  river on through the lake to decide it. Where it leaves the ground floored around the lake it
  can fall 120 m at once (50,000 nodes).
- Lake water may stand up to 2 level spacings up a drawn river (17 km measured). A river may leave
  the lake up to 35 km off its drawn line at 200,000 nodes.
- A closed lake near a coast stands lower once it has an outlet: 9.8 m instead of 65.1 m in a test.
- Ending a river in a lake instead of the sea changes the land and climate around it. In one test
  the region stood 140 m higher and had 158 mm of runoff instead of 84.

**Ranges**

- The bends of a crest come from the planet's seed, so a new seed bends them differently.
- **Beside a plate belt** the belt's rivers cross the range and hold stretches down: 9–11 % rms
  and ends up to 15 % low for a 260 km ridge at 800,000 nodes, against 1.3 % for the same ridge on
  open land. The report names the river. Move the line or draw a pass there.
- A wandering crest can meet such a river too: one stretch of a 650 km range stood at 2,134 m for
  2,667 m (4.9 % rms over all stretches).
- A pass is reported, not held. It can stand up to a fifth too high.
- No foreland basin and no notch for a pass are made.
- A province with a range inside missed its 740 m target more: 815 m at 200,000 nodes and 852 m
  at 800,000, against 781 and 812 m without the range.
- Land beyond the foot beside a parallel plate belt stands 245–290 m higher than without the
  range. No moat was measured. Seen close, the foot is a wavy line, not spurs.
- Accuracy costs time (design trials at 3.2M nodes): without extra runs a range stands 35–60 % too
  high; two runs give 5.8 % rms for 32 % more time; four give 2.2 % for 64 %.
- Regional maps draw crests 5–10 % above the planet's, over drawn and generated ranges alike
  (800,000 nodes). One to three per cent is the smooth sampling a tile starts from; the rest is
  open. At 3.2M nodes it is 1–2 % at level 1 and 5 % at level 2.

**Sea profiles**

- The editor and the build disagree near a pole where polar land covers drawn water: a sea part
  under it passes the editor and is refused by the build.
- The preview has no erosion, rivers or delta shelves, so small areas and coasts differ from a
  build.
- Where two areas meet, the narrower transition decides how fast the floor changes.
- An outline also claims the land it covers. Draw sea areas over water.
- On a coarse mesh a short transition is a step: 100 km at 50,000 nodes.
- The default depths are examples from Earth, not fits. Ridges and trenches cannot be drawn.
