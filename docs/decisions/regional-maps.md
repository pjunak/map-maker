# Decisions: Regional maps and zoom

How a region, province or local map is made from a planet build, how well neighbouring and
nested maps agree, and what was tried. How such a map is coloured, shaded and inked is
[D28](maps-and-app.md#d28--how-maps-draw-colour-shading-rivers-lakes-and-display-detail).

## What holds now

`map-maker world region` and the app draw three nested levels. Each keeps the heights, coast,
rivers and lakes of the level above and adds finer ones. The same request always gives the same
map, and nothing is written back to the planet
([ADR-0048](../adr/0048-keep-zoom-driven-detail-generation.md),
[ADR-0086](../adr/0086-regional-planet-detail-from-blended-tiles.md),
[ADR-0088](../adr/0088-nested-regional-detail-levels.md)).

| Level | Node spacing | Tiles apart + halo | Process area | Draws rivers from | Draws small lakes from |
|---|---:|---:|---:|---:|---:|
| 1 region | 5 km | 600 + 150 km | 600 km² | 2,000 km² | 1 km² |
| 2 province | 1 km | 120 + 30 km | 24 km² | 200 km² | 0.1 km² |
| 3 local | 200 m | 24 + 6 km | 0.96 km² | 20 km² | 0.01 km² |

The river figure is land at the planet's mean runoff that gives the same water.

Versions in the code: `planet-blended-tiles-v48`, on planets of relief
`sphere-mesh-stream-power-v73` and `planet-climate-v14`. The last three steps read the levels of
stitched planets from Earth (v46), let a lake spread at its own level only (v47) and gave
volcanoes Earth's sizes (v48).

**How a map is made.**

1. **Tiles.** Fixed tiles on a Fibonacci lattice are each made once and cached by planet, version,
   level and settings. Any point blends the tiles around it with Wendland weights, so a map does
   not depend on the window asked for. Tiles stand on world-fixed nodes.
2. **Relief of an eroded planet** (the default). A tile is eroded from the level above and fitted
   until it keeps that level's height at that level's spacing.
3. **Relief of a stitched planet** (`--relief stitched`). Levels 1 and 2 are not eroded: they read
   the same places on Earth at 5 km and 1 km, and the planet's rivers and lakes are laid into
   that ground. Level 3 is eroded from level 2
   ([ADR-0194](../adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)). This needs
   `earth_ground.tif`, 205 MB that Git does not carry; without it the map stops with a message.
4. **Waters.** Each window works out rivers, lakes and ponds on the blend, on routing cells fixed
   to the sphere, and then draws them flat.

**How well maps agree.** Overlapping windows agree in height but not fully in water: small rivers
follow the disc a window routes its water on
([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)).
Most figures are from relief v62 or older. None covers all measures on the present versions, and
the regional gates of the scorecard are not built.

| Question | Last figure | Measured on |
|---|---|---|
| Heights of finished province windows on the same steep ground | 0.5–1.5 m RMS, p99 2.0–6.8 m | [3.2M nodes, relief v62, tiles v45](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#5-regional-agreement) |
| Raw province tiles under such windows | 19–100 m RMS, p99 74–420 m | [3.2M, v56, tiles v43](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md) |
| River lines of two overlapping windows | 0 of 7,568 points over 1 m apart | [test planet, tiles v41](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches) |
| Cells drawn as river in one of two windows only | 0 at level 1, 243 at level 2, 354 at level 3 | [relief v70](../research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree) |
| Meanders of overlapping province windows, within a pixel | 0.991 (12 km apart), 0.959 (25 km) | [Aethelara, tiles v28](../research/regional-maps/2026-11-10-meanders-that-agree-between-overlapping-windows.md) |
| Lake drawn in one window only, on shared ground | 0.84 % of the lake area | [3.2M, v56, tiles v44](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window) |
| A big river from level 1 to 3 | one course; level 2 within 1 km of level 3 along all of it, level 1 along 95 % | relief v62, as above |
| Lake outline between levels (overlap) | 0.90 (1 to 2), 0.995 (2 to 3) | relief v62, one lake |
| Local map against its province, 5 km means | within 9 m RMS | [Aethelara, tiles v25](../research/regional-maps/2026-11-10-tile-calibration-miss.md) |
| Province rivers found again on local maps | 0.71 at the basin front; Earth 0.78–0.80 | [planet v39](../research/relief/2026-11-13-piedmont-fans.md) |
| Planet rivers followed on a stitched planet | 0.89–1.00 at level 1, 0.67–1.00 at level 2 (few nodes) | [3.2M, stitched](../research/regional-maps/2026-12-29-regional-levels-read-from-earth.md#on-the-owners-world) |

**Cost.** On an eroded 3.2M-node planet, level-1 windows of five tiles take about 2 minutes and
4.8 GiB with two tile processes; each process holds 1.4 GiB. A window left to choose takes as
many processes as memory has room for
([report](../research/regional-maps/2026-12-03-regional-window-memory.md)). On a stitched planet a
new level-1 or level-2 window took 19–35 s in one process, where the eroded one took 89–149 s.

## D25 — nested levels from fixed, blended tiles

**Tiles, not windows.** Two windows eroded separately differed by 238 m RMS, because erosion is
not local. Hence fixed tiles and a blend
([report](../research/regional-maps/2026-10-06-regional-enrichment-tiles.md)).

- **World-fixed nodes** ([ADR-0113](../adr/0113-regional-tiles-on-world-fixed-nodes.md)). Tiles and
  level parents take the nodes of an equiangular cubed sphere, anywhere in their cell, with
  texture and roughness seeded per level. Overlapping level-1 tiles came from 47.6 to 7.8 m apart.
  Nodes held within 0.4 of a cell bent flow up to 5° towards the grid's axes.
- **Smooth, bounded samples of the level above** (Clough-Tocher cubics, kept within the corner
  values of their parent triangle). Linear samples left the parent's triangles as facets;
  unbounded cubics overshot steep fronts by up to 1,100 m.
- **A relief warp** ([ADR-0106](../adr/0106-wind-regional-valleys-below-the-tile-mesh.md),
  [ADR-0123](../adr/0123-relief-warp-spares-octaves-a-level-resolves.md)). Relief is sampled along
  an area-preserving flow, so valleys wind below the mesh and heights are kept. An octave bends
  fully up to three spacings of its level and not at all from six; bending what a level resolves
  folded its valleys into swirls. Basins, lakes, uplift, rock and runoff are sampled where the
  warp carries each point; climate, coast, volcanoes and wonders stay in place. Levels read from
  Earth have no warp.
- **Hillslopes of at most 35°** between nodes
  ([ADR-0114](../adr/0114-regional-hillslopes-at-a-threshold-slope.md)). Without the limit the
  steepest local map stood at a median 48.7°; with it at 36.6°, the Annapurna at 33.9°.

**Keeping the parent's height.**

- The target is the parent smoothed as the tile is smoothed; against the unsmoothed parent, tiles
  chased peaks into overshoots
  ([ADR-0108](../adr/0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md)).
- The uplift correction is fitted to the relief that uplift builds along the drainage
  ([ADR-0109](../adr/0109-fit-regional-uplift-corrections-along-the-drainage.md)). Ratio-only,
  catchment-mean, damped and capped updates, Gauss-Newton and measured gains did no better.
- Three runs erode the whole history; later ones repeat only its last third on the drainage of the
  run before, so summits settle
  ([ADR-0115](../adr/0115-resume-regional-calibration-on-the-last-drainage.md)).
- After the last run each tile closes its remaining miss over two valley spacings
  ([ADR-0124](../adr/0124-close-each-tiles-calibration-miss.md)). Tiles disagreed by their own
  misses of the parent, so an exchange between neighbours was not needed. Closing at the parent's
  spacing erased 26–30 % of the tiles' own relief.

**Basin plains and big rivers**
([ADR-0086 revisions](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-10-19-sediment-basin-plains)).

- A sediment plain is a deposit, so a tile never erodes it below the planet's plain and never lets
  it, or the land on its way out, stand above. Sills that only sampling makes are breached.
- Every level traces the planet's own river links, carried through the warps, and grades the
  channel bed from the planet's height at one node to the next. So a big river keeps one course.
  Re-deriving the course at each level split it at junctions (T21, T23).
- Basin margins are refined with noise octaves from four planet spacings down to twice the
  level's own.
- Open lakes are crossed by their rivers and leave by a drawn river, else by the planet's outlet,
  with the outflow held below the lake.

**Windows** ([ADR-0112](../adr/0112-regional-waters-on-sphere-cells.md)).

- Waters are worked out on one jittered node per cell of a cubed sphere, joined by spherical
  Delaunay, at the size of a fixed ladder nearest the pixel. On a tilted plane paths follow the
  slope within 2.3° (median) in every direction. Routing on a window's own pixels followed eight
  directions and differed between windows. HEALPix, icosahedral grids, H3 and flat charts were
  not chosen ([comparison](../research/regional-maps/2026-10-26-sphere-routing-grid.md)).
- A window routes over 1.25 of its radius. The rim is a wall except where rivers leave. A parent
  river enters where it crosses the rim and brings what it gathered beyond its last node outside
  ([ADR-0149](../adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md)). Where it
  would leave beside its entry the rim is closed, and a drawn river leaves at its own mouth
  ([ADR-0129](../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md)).
- Inherited drainage is weighted by runoff, as the planet eroded
  ([ADR-0130](../adr/0130-weight-inherited-drainage-by-runoff.md)).
- Main stems are cut at every confluence and each stretch is smoothed and wound on its own, so the
  line does not depend on which branch a window ranks first.

**Stitched planets.** Both read levels read the planet, not each other, so a valley keeps its
place and level 2 needs no level-1 tiles. Rivers that drain eight planet nodes or more are laid
through the ground; smaller streams follow it. Rejected: level 2 from level 1's surface (carries
errors down), patches cut at 1 km in the package (three times the data), lossy compression (still
141 MB, with 4 m steps on plains). Terrain Diffusion is strong at 90 m but needs a graphics card
and invents what Earth gives; it stays a candidate for level 3
([report](../research/relief/2026-12-29-terrain-diffusion-trial.md)).

**Reopen** the tile rework when a level or a map reads a raw tile without the blend, or finished
windows cross their bound. The untested cures are corrections fitted once per level and shared, or
overlap heights taken from one tile.

## D30 — regional lakes and ponds

**What holds** ([ADR-0092](../adr/0092-regional-lakes-fill-the-regional-relief.md),
[ADR-0126](../adr/0126-lakes-below-the-planet-mesh.md)).

- **Planet lakes** spread over the window's relief from the cells that surely hold them, at their
  own level only. Inside the parent's outline that level holds the water; beyond it the lake
  takes only ground whose basin spills no lower. The basin fills to the lake's level, not to its
  rim. Outlines take the nested warp of refined coasts
  ([D29](sea-and-coast.md)), on world maps and in `lakes.geojson` too.
- **Closed lakes** are saline water at the area their balance gives, and sinks for routing. Open
  lakes drain over an outflow lowered to their level.
- **Lakes below the planet mesh** stand at world-fixed sites, as many as Earth has in the same
  summer warmth, relief and wetness (fitted to HydroLAKES). They are dug to the lowest ground of
  their footprint, by at most three basin depths.
- **Ponds** form only in relief drawn on the tiles: craters, chasms, calderas and valleys that a
  volcano dams. Hollows that the blend of tiles closes are plains.
- **A hollow** gathers the Budyko runoff of its catchment. It overflows when that exceeds what it
  evaporates, and becomes a plain when its rivers would fill it with sediment within 10,000 years.
  Dry closed hollows are playas
  ([report](../research/relief/2026-11-15-benches-shields-and-closed-lakes.md)).

**Rejected.**

- A gate at the parent's linear cover: straight shores inside the parent's triangles. A smooth or
  distance cover alone: round shores that ignore the relief.
- The level of the nearest lake: a great river ran over a divide into a salt lake.
- Basins of fixed depth (T28). Other rules for a lake cut by a window's rim (T37).
- A blend that follows the lower tile: still 490–1,370 km² of false hollows, with land 8–24 m low.
- Lowering an open lake's whole path across its basin: the floor beside it drained back to the
  lake as a parallel river.

**Evidence:** [lake shores](../research/regional-maps/2026-10-12-regional-lake-shores.md),
[lakes below the mesh](../research/regional-maps/2026-11-10-lakes-below-the-planet-mesh.md),
[nested levels](../research/regional-maps/2026-10-19-nested-regional-levels.md).
**Reopen** when tiles hold lake beds and storage of their own.

## Trials that failed

Sites are on Aethelara at 3.2M nodes unless named. Versions say what the trial ran on.

## T20 - Straighten regional rivers in routing, over display detail or by a plain warp

**Tried** (planet v30, a 250 km level-1 window) against long straight runs with right-angle
junctions, measured as the share of big-river cells in runs of ten equal steps (0.15).
- Resolving flats: 0.19, with parallel channels across them.
- Routing over the display relief: 0.08, but filled land rose from 1 to 11 % and small rivers moved.
- A plain domain warp: 0.128 at steepness 0.08; at 0.15 it folds the relief.

**Why.** Routing was faithful: the tile relief itself is straight between nodes. **Instead** the
relief is sampled along an area-preserving flow (ADR-0106): 0.058
([report](../research/regional-maps/2026-10-12-straight-display-lines.md#straight-regional-rivers--2026-10-18)).
**Reopen** only with relief that resolves valley floors below the pixel.

## T21 - Hold regional basin plains at the sampled parent surface, or refill them

**Tried** (planets v30 and v31, tiles of levels 1 to 3; four rivers on the test planet), because
tiles eroded plains 335–433 m below the planet's.
- A floor at the sampled parent surface held the plains 49–59 m too high: sampling between nodes
  makes sills of 60–80 m.
- Breaching the sills in the floor but not in the start left level 1 18 m high.
- On level plains no course was marked, and the 160,000 km² river was lost at the next level.
- Filling the basins again after erosion dammed valleys just outside them by 8–29 m.
- Channels as deep as a narrow channel lowers a coarse cell (0.2 m) vanished when resampled.

**Why.** A sampled surface does not drain on a finer mesh, and a plain that barely erodes keeps
every metre of fill. **Instead** the planet grades its plains, tiles start from the breached
surface with bankfull channels, and the plain is a floor and a ceiling (ADR-0086, ADR-0124).

## T23 - Carry a big river's course through every regional level

**Tried** (planet v31, a 160,000 km² river on a basin plain) because levels 2 and 3 took another
branch than level 1.
- Channels along the planet's links at the nodes' own places: lost 6 km after the entry.
- Each link traced by stepping towards its receiver: drifts an eighth of its length off the line.
- Without graded beds, one tile dammed the plain at a sill of 696 m and filled 2,400 km².
- Routing the level parents in the channels too: no course changed.

**Instead** links are traced along their line at the points the warps give, with beds graded from
node to node; the courses then lay 1.2–2.0 km from level 1's. Rivers that the planet does not
resolve still take each tile's own course.

## T24 - Share uplift corrections between overlapping regional tiles

**Tried** (tiles v20): a last run of every tile with one blended correction field; and halos two
and three times as wide.
- Some pairs improved (8.0 to 0.8 m, 521 to 259 m), others worsened (20.6 to 37.0 m, 287 to 312 m),
  and the tiles missed their parent by more (18–31 to 30–39 m).
- A triple halo moved the pooled difference from 18.0 to 15.3 m for 1.6 times the nodes.

**Why.** A correction partly makes up for its own tile's drainage; borrowed, it fits worse.
**Instead** each tile closes its own miss (ADR-0124)
([report](../research/regional-maps/2026-10-27-display-valleys-on-cells.md#shared-uplift-corrections)).
**Reopen** only with a joint solve.

## T25 - Cap hillslopes per receiver, and settle threshold tiles by their calibration model

**Tried** (tiles v21, the steepest range): each node capped above its receiver; the same cap in the
calibration model; halved, damped and longer updates.
- The receiver cap left slopes of 42° against a limit of 35°.
- The capped model predicted the change worse than the plain one.
- Every update rule still swung by hundreds of metres near the summit.

**Why.** Receivers change from step to step, so a limit needs every neighbour. **Instead** the
exact limit `limit_slopes` with the plain model (ADR-0114), then resumed runs (ADR-0115).

## T26 - Calibrate threshold tiles with a slope-limited model, wider fits or runs resumed from the first

**Tried** (tiles v22, two level-3 tiles and a test region).
- A slope-limited model: no bias, but a worse prediction; the summit ring ended 1,259 m too high.
- Fits two and four times as wide: still changing sign by 120–216 m.
- All later runs resumed from the first: steady at one site; at another the tile stalled 419 m high.
- Runs resumed without moving the surface by the predicted change: twice the error (15 m, not 7).

**Why.** Under threshold slopes relief follows where the valleys lie, and each full run draws a new
network. **Instead** three whole runs, then resumed ones moved by the prediction (ADR-0115)
([report](../research/regional-maps/2026-11-08-threshold-tile-calibration.md)).

## T28 - Small lake basins of fixed depth, and lake districts normalised over land

**Tried** (planet v33, the densest lake district). Basins 6–13 m deep: the median lake filled 15 %
of its area on regions and 40 % on provinces, and none of 10–100 km² held water. Districts scaled
to a mean of one over land: the planet's small lakes fell from 4.5 to 2.8 per 1,000 km².

**Why.** Tiles drain fully, so lowland slopes everywhere and a larger lake needs deeper carving.
**Instead** basins are carved to their footprint's lowest ground, and districts keep the
density-weighted total (ADR-0126).

## T29 - Wide oxbow loops placed close to the channel

**Tried:** loops as open as the bend at cut-off (1.6–2.4 rad), within 0.6 wavelengths of the bends.
They were too closed (extent 0.38–0.49 of their length, Earth 0.57) and too few (0.13–0.17 per
wavelength, Earth 0.22).

**Why.** Earth's oxbows are partly filled crescents across the whole belt. **Instead** 1.0–1.9 rad,
five candidates, one wavelength out
([ADR-0127](../adr/0127-oxbow-lakes-beside-meandering-rivers.md)).

## T30 - Close meander landmarks with a bend rate fitted per stretch

**Tried:** landmarks half a wavelength apart with one bend rate for each stretch. Windows agreed on
0.983 of the meanders, but loops met in 7 of 40 rivers and rivers ran 7.6 % too many bends.

**Why.** The rate jumped at each landmark. **Instead** it is eased through them, with the
wavelength stretched by 1.07
([ADR-0128](../adr/0128-meanders-that-agree-between-overlapping-windows.md)).

## T33 - A compiled, parallel loop for the regional smoother

**Tried:** Numba in place of SciPy's sparse product. The numbers were the same bit for bit and
eight threads were five times as fast, but one thread was a quarter slower. With the usual eight
tile processes a window gained 1–2 of 48 s.

**Why.** Tile processes already keep every processor busy. **Instead** the processes share the
kernel threads (`planet_tiles.kernel_threads_each`): 13 % less time, the same files.

## T34 - Rank confluence branches by the planet's area

**Tried** so that overlapping windows continue the same branch. The planet's area at the donors
agrees between windows, but picks another main stem than the window's water at 115 of 209
confluences, 84 of them a branch with under half the water.

**Why.** The windows differ where a rim cuts a branch's catchment; the planet's area cannot rank
water it does not see. **Instead** stems are drawn in stretches (ADR-0112 revision).

## T35 - Hold an inherited river to a course fixed to the world

**Tried:** each parent step routed over world cells within half a parent spacing, and every window
taking the river in on that course. Lines agreed (0 of 7,627 points apart), but the courses ran
17–32 % of their cells over filled ground and drew straight rivers up to 100 km long beside the
valley, and windows needed more tiles.

**Why.** The tiles' erosion moves the valley up to 97 km off the parent's step. **Instead**
stretches, as in T34. The patch is in `artifacts/research-notes/gates-batch-2026-12-03/z2`.

## T36 - The planet's erosion terms or a linear start fit in regional tiles

**Tried** (planet v56, tiles v43, pairs of province tiles) to bring overlapping tiles together on
steep ground, where they differed by 75–100 m.
- The planet's steep-channel and snowline terms: 161–207 m. The steep term alone removes about
  90 % of an unfitted tile's overshoot, but the tiles' linear fit then pulls them apart again.
- A start fitted to the tiles' own law: better on two pairs (87 and 53 m), worse on two (33 to
  137 m on one), with the map moved by 105–124 m RMS. Finished windows agreed as before.

**Why.** At the right level the difference comes from each tile's own extent and its own correction
([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#2-why-the-tiles-part)).
**Reopen** with context shared between tiles, if a level comes to read raw tiles.

## T37 - Decide a parent lake in a window by the cover or by a walled rim

**Tried** (planet v56, 36 province windows) because a window whose rim crossed a lake's bed drained
it. Lake drawn in one window only was 2.51 % of the lake area.
- Water only within the parent's cover: 0.71 %, but lakes on flats lost up to 445 km².
- The rim walled inside the cover: 2.34 %, and the case stayed.
- The whole rim walled: 0.68 %, but one lake grew by 283–920 km².
- A doubled reach: both windows found the tiles' lower sill and dropped the lake.

**Instead** the parent's level holds the water inside its outline, with the spill test beyond:
0.84 % (ADR-0092 revision).

## T45 - A floor at the planet's course line in a tile's erosion

**Tried** (the river tests' synthetic world) because a tile's drawn course on a low reach starts up
to 65.9 m under the planet's line. The floor brought the largest gap to 35.2 m. But the level-2
window then keeps only 0.608 of the course: its inner course is a filled flat for about 80 km, and
raised it spills sideways. A tributary's last node also came to stand 0.06 m above its trunk where
a test asks for 0.5 m.

**Why.** The tile's erosion grades the entering river to the lowest start downstream, which is a
smooth sample of a basin plain at its triangle's low corner.
**Reopen** after the window's inner course and mouth level are reworked. The expected failure
`test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet` turns the suite red the day the
bound is met
([accepted for now](authoring.md#accepted-for-now),
[report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).

## Accepted for now

### Agreement of regional maps

Agreement of regional maps is one of the owner's gates. The bounds below are the gate; what
follows them is known and left open. Sites and bounds come from the scorecard design. The figures
are not refreshed for relief v63 to v73 or tiles v46 to v48.

| Gate | Last figure | Bound |
|---|---|---|
| Overlapping windows draw the same confluence | 0 of 7,568 and 0 of 7,325 line points over 1 m apart (tiles v41) | lines within 0.002 pixel (7.5 m), ink within 1.5 pixels |
| Held basin plains stay put | none more than 5 m above the planet's on four of six tiles; 4 lake-shore nodes on the other two, 13.0 m at most (tiles v43) | above 1 m on under 2 % of the plain and none above 5 m; below −1 m on under 2 %; mean rise under 1 m |
| Lake districts pass their water on | median 0.97–1.11 of the planet's water on three 800,000-node tiles (v42) | at least 0.9 |
| Finished windows agree on steep ground | 0.5–1.5 m RMS, p99 2.0–6.8 m (tiles v45) | RMS under 10 m |
| Heights nest between levels | not recorded for current builds | RMS under 10 m, mean bias under a tenth of the mean height |
| Rivers nest, province to local | 0.71 at the basin front (planet v39) | 0.70–0.88, pooled over nine local discs |

The share of a held plain that rises more than 1 m was not computed again after tiles v43.

**Left open, each with its bound or reason.**

- **Raw province tiles on steep ground** differ by 19–100 m RMS (bound on other ground: 40 m) and
  part at small streams, once at drawn size (1 of 22 at 200 km², up to 3.2 km apart). The blend
  hides it. Tried: T24, T36. Reopens if a level or a map reads raw tiles, or finished windows
  cross their bound.
- **Two windows draw some small rivers differently,** as the table above shows; trunks agree within
  0.06 %. The routed disc alone causes it. A wider disc helps, but not steadily. The target the
  owner chose on 2026-12-20, not built: work the water out on world-fixed sheets with a fixed halo, with exits and
  inflow from the level above. Its price is broken streams at the seams. Drop it if more than
  about 5 % of drawn cells change there
  ([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#do-regional-windows-agree)).
- **River heads follow a window's reach.** Where the reach cuts off 20–35 % of a head's catchment,
  the river starts 0.6–5.7 km further down: 1–9 % of a window's river pixels on three steep sites.
  A doubled reach closed the case tried, at twice the time (38–66 s against 16–31 s).
- **Pond or filled plain** depends on which parent rivers the reach takes in. One case: 74 km²,
  found only with a doubled reach.
- **Widths and bends follow each window's water.** Where rims cut a catchment differently, 140 of
  1,672 shared river cells carry discharges over 10 % apart: at most 0.03 pixel of width.
- **Rivers below some lakes.** Three Aethelara lakes' rivers hold 0.88, 0.45 and 1.95 of the
  planet's water, and four test-parent rivers 0.06–0.50 further down, where the tile's own
  drainage takes another course. Measured at 800,000 nodes only.
- **Lake-shore nodes.** Four stand 5–13 m above the planet's plain, beside open lakes whose level
  lies 13–53 m lower. Lake margins are lake by the planet's measure and stay out of the bound.
- **Three lines read once at 3.2M** ([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#5-regional-agreement)):
  rivers drawn in one window only reach 35 % of the river pixels on one pair; on the leading
  coast's crest (73.82° E, 5.58° N) the courses of levels 1 and 2 run 1–3 km apart; at the outlet
  of lake 189 (156.605° E, 2.142° S) the windows' lake passes the planet's outlet and its river is
  drawn about 20 km away.

Limits of drawn rivers, lakes and ranges on regional maps stand with
[authored geography](authoring.md#accepted-for-now).
