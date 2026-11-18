# Ordered terrain implementation plan

Updated 2026-11-18. **Active milestone: M6, nested deterministic regional and local
maps.** Map views run alongside it. The plan is world-first: one whole-planet
relief, made by uplift and erosion on a sphere mesh, feeds climate, map views and
regional zoom ([decision D00a](../research/decision-catalog.md)).

Keep one active milestone and at most one experiment needed to choose its next
step. This file owns execution order. [TODO](../../TODO.md) keeps the feature
backlog, and [status](../research/status.md) records what works now.

At the owner's request (2026-11-10) a research track on land cover and generated
civilization runs beside M6: scratch prototypes and dated reports only, no product
code ([survey and programme](../research/2026-11-10-vegetation-and-civilization-survey.md)).
The programme is complete; its [synthesis](../research/2026-11-10-vegetation-and-civilization-synthesis.md) proposes six
ADRs and the order of slices, and its four open decisions are
[tested](../research/2026-11-10-living-world-open-decisions.md) with recommended answers, for the owner to decide.
What is known about each town (position, people, age, kind, realm) is
[prototyped](../research/2026-11-10-settlement-gazetteer.md) as a gazetteer, ahead of town shapes.
Kingdoms and the relations between them are [placed before the towns](../research/2026-11-10-realms-first.md),
so trade, capitals and fortresses answer to borders. Strongholds are
[placed for defence](../research/2026-11-11-sites-for-defence.md), on the ways an enemy would take.
A [chronicle](../research/2026-11-11-wars-and-unions.md) follows every kingdom by its land and names how it began and ended.
People meet [troubles](../research/2026-11-11-troubles-and-falls.md), under which kingdoms fall and towns shrink, and every result is a layer that can be shown or hidden.
Towns [regrow, thrive or languish by a fortune of their own](../research/2026-11-11-towns-that-recover.md), and a deserted site keeps its record.
A capital [keeps what real capitals kept](../research/2026-11-11-former-capitals.md) when its court leaves, and [stays while it lies in its kingdom](../research/2026-11-11-steadier-courts.md).
Every kingdom has [a ruling house](../research/2026-11-11-ruling-houses.md) that falls of itself and may move the court.
An overlord [keeps his clients while his house stands](../research/2026-11-11-house-falls.md).
Armies and raiders [plunder towns](../research/2026-11-11-costly-wars.md), the rich ones and the same ones again.
A raid [follows a way, and a stronghold may stop it](../research/2026-11-11-raids-and-strongholds.md).
A stronghold [stands where the ground helps, and stays](../research/2026-11-12-sited-strongholds.md).
On local ground it [goes to the water and takes the height over it](../research/2026-11-12-strongholds-on-local-ground.md).
At a landing it [stands at the shore, with its port](../research/2026-11-12-strongholds-at-the-shore.md).
The shore of a local map [is warped by design, and read by a test](../research/2026-11-12-the-shore-of-local-maps.md).
Behind a divide it [stands in the valley below the pass, not on it](../research/2026-11-12-strongholds-below-the-pass.md).
A divide [is a barrier only where it is a pass](../research/2026-11-12-divides-that-are-passes.md).
A raid [seldom takes the capital](../research/2026-11-13-capitals-and-plunder.md).
A conqueror [moves into the city he took](../research/2026-11-13-a-conqueror-moves-in.md).
Small states [stand in divided regions and hold together by pacts](../research/2026-11-13-small-states-and-pacts.md).
A raid [needs strength, and a league keeps peace within](../research/2026-11-13-raids-in-a-divided-world.md).
A faith [divides or unites its land, and every faith and pin can be edited](../research/2026-11-13-faith-and-division.md).
A situation [can be set directly: a faith that rises, wars of unification, a pinned war](../research/2026-11-13-frontiers-of-faith-and-authored-situations.md).
A unification [merges its kingdoms into one, which lasts while its house stands](../research/2026-11-13-kingdoms-that-merge.md).
An overlord [absorbs long-held clients within reach of his court; raids go by people, unrest by distance from the court](../research/2026-11-14-annexation-with-a-reach.md).
A far province [rises against its court and may break away](../research/2026-11-18-provinces-that-break-away.md).
A client [rises against its overlord, and strength decides](../research/2026-11-18-clients-that-rise.md).
A kingdom [yields to a crown with twice its people, without a sack](../research/2026-11-18-kingdoms-that-yield.md).
Land is [disposed to division where river towns stand thick, not by a faith](../research/2026-11-18-self-rule-by-river-towns.md).

## Milestones

| Milestone | State | Deliverable | Completion evidence |
|---|---|---|---|
| **M1** | implemented, experimental | Context-bound local rough terrain: one landmass, AEQD (ADR-0084). | [Evidence](../research/2026-09-28-context-bound-rough-terrain.md). |
| **M2** | implemented, experimental | **Whole-planet relief** (ADR-0085), with geology recipes as uplift and erodibility. Includes plates, volcanism, sediment basins and ocean floor. `map-maker world planet` exports a GeoTIFF, a mesh archive, rivers and lakes. | Coast invariant, descending receivers, isotropic flow, mesh-converged statistics, deterministic repeats. See the [planet guide](../world-planet.md). |
| **M3** | implemented, experimental | **Provisional climate:** seasonal temperature, winds, moisture with orographic lift and, below the moisture mesh, linear-theory orographic rain (ADR-0125), runoff, biomes and Köppen; ice sheets from mass balance and shallow-ice flow (ADR-0093). | Controlled windward/leeward and coastal/interior responses; closed water budget ([report](../research/2026-10-08-continentality-and-koppen.md)). |
| **M4** | partly implemented | **Coupled, inspectable workflow:** runoff-weighted erosion and lakes (done); a World-tab stage with cancel and stale state (done); a single map view with background jobs and drill-down through every level (ADR-0089); guided steps with geology edited in place and following world edits (ADR-0096, done); wonders regenerated without eroding again (ADR-0097, done); compare and regenerate. | A user can run, inspect, change an input and regenerate, and sees nonconvergence. |
| **M5** | queued | **Accepted parent and native core:** reference-world realism gates, an adoption ADR, and a port of the stable kernels to a native core with differential tests. Decide what replaces the local composed generator. | Metric thresholds; Python/native agreement within tolerance; dependency audit. |
| **M6** | **ACTIVE** | **Regional and local zoom.** Fixed blended tiles (ADR-0086) and nested levels are done: region (5 km), province (1 km) and local (200 m), each enriched from the level above (ADR-0088). Display detail is world-anchored and scaled per level, every level is coloured and shaded by slopes scaled to level 1 (ADR-0105) and is as warm as the planet at its height (ADR-0107) and keeps the height of the level above at that level's spacing (ADR-0108); sediment plains keep the planet's height at every level and big rivers one course through them all; fine tiles branch; waters are worked out on cells fixed to the sphere, so overlapping maps draw the same rivers (ADR-0112); every level takes the planet's basins, lakes and forcing where its relief holds them; province and local drainage match reference terrain, with hillslopes held at a threshold slope (ADR-0114); tiles calibrate there too, resuming each later run on the drainage network of the run before (ADR-0115), and nested maps on mountain flanks agree in tone (ADR-0116) and texture (ADR-0122) at any pixel size (ADR-0118), tinted and contoured at the tiles' height (ADR-0119) and coloured alike (ADR-0120), also when zoomed out (ADR-0121); display detail adds Earth's relief about each level's mesh and slopes steepen between levels as Earth's do (ADR-0122), and the relief warp spares the octaves a level resolves (ADR-0123); each tile closes its own calibration miss, so overlapping tiles and nested maps agree in height (ADR-0124); regional maps take the rain shadows the planet now draws below its moisture mesh (ADR-0125) and draw lakes below the planet mesh where Earth has them (ADR-0126) and oxbow lakes beside meandering rivers (ADR-0127), whose meanders overlapping maps now draw alike (ADR-0128), with inherited rivers kept from leaving beside their entry (ADR-0129), and every level weights inherited drainage by runoff (ADR-0130), with meanders as sinuous as Earth's (ADR-0131); next: relief about a mesh by erosion rate. | Overlapping and nested requests agree; inherited flow is conserved; revisits do not age terrain again (ADR-0048). |
| **Views** | implemented, experimental | **Map themes and projections** (ADR-0087): an interactive globe (zoom, grab-to-turn, ADR-0101) that shows opened regional maps when zoomed in, down to their own resolution (ADR-0103, ADR-0104), glTF globe models with opened regional maps (ADR-0102, ADR-0111), spinning globes as animated WebP (ADR-0110) and polar views; atlas, relief, climate, topographic, parchment, plates, sea-floor age, basins and geology themes. Political and civilization views need overlays above a theme; a generated civilization from authored peoples and pins is under research. | Themes are registered once; projections are deterministic and verified against the build. |
| **M7** | deferred | Water and materials, plus selected landforms (discharge widths, lake storage, glacial, karst), when integrated results show a need. | A control and a conservation ledger for each mechanism. |
| **M8** | deferred | Accepted ecology and stronger planetary models. | Traceable classifications and uncertainty. |

## Next

1. **M6 seamless local maps.**
   - Display detail is now world-anchored and scaled per level.
   - Rivers are routed over a padded window, so overlapping windows draw the
     same rivers (about 96 % agreement near the edges).
   - Rivers entering a map keep the drainage of the level above. A window's
     routing rim is a wall, so water leaves only down valleys; each parent river
     enters where it crosses, or in the window's own valley within one parent
     spacing. Level parents reach a planet step beyond the area they serve, so
     planet rivers cross into it, and tiles weight inherited drainage once
     (`planet-blended-tiles-v10`).
   - Wide rivers on fine maps meander about their valley line, the routed path
     smoothed over half a bend, instead of about each pixel step, where their
     bends crossed into tangles.
   - Valleys wind below the tile mesh: every level samples its tile blend along
     an area-preserving flow of nested noise octaves, so region maps no longer
     draw big rivers as straight runs between mesh nodes meeting at right angles
     (ADR-0106, `planet-blended-tiles-v12`).
   - Rock texture now follows each level's spacing, so fine tiles branch rather
     than cutting parallel gullies.
   - Regional coasts are refined below the drawing's precision, so local maps
     show bays and headlands instead of smooth traced curves (ADR-0090, tile
     algorithm `planet-blended-tiles-v6`). A map that already carries that detail
     (an exported refined coast) states it and gets only finer detail;
     `world refine-coast` exports that coast as a source map (ADR-0095).
   - Regional lakes fill the regional relief from the parent lake, with outlines
     refined below the parent spacing, so shores lose the parent mesh's straight
     edges; crater lakes are no longer pits (ADR-0092, `planet-blended-tiles-v7`).
     Open lakes drain their window basin, so no playa ring lines their shores.
     Hollows overflow when their catchment outruns evaporation, and big rivers
     fill shallow ones with sediment and run on; no water leaves a window
     where a river comes in.
   - Regional plains no longer show straight grid lines: display carving drains
     filled hollows along their thalweg, and ridged detail has no steps
     ([report](../research/2026-10-12-straight-display-lines.md)). Tiles are
     seeded from smooth parent fields on a more irregular lattice, so province
     and local relief no longer shows the parent's triangles as creased facets
     (`planet-blended-tiles-v8`).
   - Plains meet mountains along dissected fronts. Every level samples the
     planet's sediment-basin depth smoothly at points displaced by nested noise,
     as lake shores are refined, so plains run up valleys and spurs reach out
     into them, where the front was straight within each planet triangle. Level
     parents take planet forcing smoothly too (`planet-blended-tiles-v11`).
   - Smooth parent samples stay within each parent triangle's corner values:
     cubics overshooting a mountain front had set tile rings to sea level and
     drained big rivers to them (`planet-blended-tiles-v13`).
   - Every level is as warm as the planet at its height, and display detail
     warms or cools colour only about its own mean (ADR-0107).
   - Every level keeps the height of the level above at that level's spacing.
     Tiles are calibrated against the parent surface smoothed as they are,
     instead of the parent itself, which smoothing lowers at peaks. Provinces
     had stood 200–530 m above regions in mountains, and regions had drawn 5 km
     peaks over 2.4 km planet mountains (ADR-0108, `planet-blended-tiles-v14`).
   - Sediment-basin plains keep the planet's height at every level. Basin land
     never erodes below the planet's plain, breached where sampling leaves sills
     between parent nodes, and parent rivers keep bankfull channels along their
     links, so big rivers cross plains in their channels and overlapping tiles
     agree there (`planet-blended-tiles-v15`).
   - Mountain tiles calibrate as well as smooth ones. The uplift correction is
     fitted to the relief uplift builds along the drainage, from the steady state
     the starting surface drains to, so a valley's correction no longer lifts the
     ridges above it unseen. Level 1 ends at 43 m RMS against the smoothed parent,
     level 2 at 92 m, near the noise of its own erosion (ADR-0109,
     `planet-blended-tiles-v16`).
   - Maps no longer draw lakes where blended tiles disagree about an outlet.
     Tiles drain fully, so the hollows their blend closes are plains that
     sediment fills; only craters, chasms, calderas and volcanic dams drawn on
     top of the tiles hold ponds. The Aethelara region window lost its two such
     lakes, 2,240 and 1,470 km², while planet lakes are drawn as before
     (ADR-0086 revision, `planet-blended-tiles-v17`).
   - A big river keeps one course through every level. Every level cuts its
     channels along the planet's links where its relief carries them, on beds
     graded from one planet node to the next, so overlapping tiles cut one channel
     and no tile dams a plain behind a sill that smooth sampling raises. On the
     Aethelara basin plain the province and local maps follow the region's course
     instead of turning north at a junction (ADR-0086 revision,
     `planet-blended-tiles-v18`).
   - Rivers, lakes and ponds are worked out on the sphere and only drawn flat.
     Windows route on jittered, triangulated cells of an equiangular cubed sphere
     near their pixel size, the same cells for every window of that size, so
     overlapping maps draw the same waters, and rivers follow slopes in every
     direction instead of eight. Bends are fixed to the place (ADR-0112,
     `planet-blended-tiles-v19`).
   - Tiles stand on the sphere's own nodes. Every tile of a level erodes the
     cubed sphere's world-fixed nodes from ground and rock seeded per level, so
     overlapping tiles agree several times more closely and carve plains and
     channels alike. Each tile still fits its own uplift correction, which
     level-2 mountain tiles never settle (ADR-0113, `planet-blended-tiles-v20`).
     Sharing corrections between tiles moved the disagreement rather than
     removing it (T24).
   - Display valleys are carved on the routing cells, so zoomed maps shade
     branching gullies instead of straight grooves along the pixel grid
     (ADR-0112 revision).
   - Every level takes the planet's basins, lakes and forcing where its relief
     holds them, the point the relief warps carry each of its points to, as
     channels and plains were taken. Lake shores move half as far between levels
     (ADR-0106 revision, `planet-blended-tiles-v21`).
   - Province and local drainage networks are shaped like Copernicus DEM ranges.
     Hillslopes stand no steeper than 35° between tile nodes, so the steepest local
     map stands at a median 36.6° instead of 48.7°, near the Annapurna's 33.9°
     (ADR-0114, `planet-blended-tiles-v22`).
   - Tiles calibrate in threshold terrain. Three runs erode the whole history;
     each later run reruns its last third from the run before, moved by what the
     new correction builds along its drainage, so it keeps that drainage network.
     Rerun from the start, networks rebuilt after each update moved valleys and
     the threshold ridges above them. On the steepest range the local map stands
     125 m above its province in 5 km means instead of 225 m, and tiles take five
     updates for the cost of three (ADR-0115, `planet-blended-tiles-v23`).
   - Nested maps agree in tone on mountain flanks. Colours and hillshade count the
     slope of relief smoothed over 2.5 km in full at every level and scale only
     finer slopes to level 1; scaled whole, the flanks every level resolves were
     flattened, and each finer map of the steepest range read 3-11 luminance
     levels brighter than the one above (ADR-0116).
   - Nested maps carry Earth's relief. Display detail adds the relief Earth has
     about each level's mesh spacing and every coarser level's, where the window's
     relief lacks it, and valleys carry most of it; slopes are scaled to level 1 as
     Earth's steepen between levels, ×2 to the province and ×1.6 to the local map.
     Detail had followed tile height and shrunk as spacing^0.5, so region maps drew
     two thirds of Earth's relief about their mesh and local maps twice it (ADR-0122,
     superseding ADR-0117).
   - Maps keep their tone at any pixel size. Display valleys are carved on cells a
     third of the mesh spacing and widened over 1.3 of them; carved at the pixel
     size, finer pixels drew denser, narrower gorges, and the steepest range's local
     map read 9.5 luminance levels darker at a fifteenth of its spacing than at a
     third (ADR-0118).
   - Nested maps tint and contour the same ground alike. Tints, contours, the
     parchment theme and high-altitude rock see the tiles' height plus display detail
     about its own mean; display relief itself, which valley carving lowers by up to
     1.4 km at level 1, had tinted each finer level higher (ADR-0119).
   - Nested maps colour the same ground alike. Terrain position's means reach past
     the window, moved as the planet's surface beyond it moves them; over the
     window's disc alone a local map's 15 km means were mostly its own mean. Colours
     see the whole slope scaled to level 1, the hillshade the split gradient.
     Unshaded atlas levels now agree within 1.0 luminance levels on steep ground (up
     to 4.2 before) (ADR-0120).
   - Drawn, provinces still read up to 2 luminance levels darker than their region
     over all land: their pixels show relief finer than the region's can, which
     darkens hillshade. Making that relief tone-neutral moved the gap between sites
     and was rejected
     ([report](../research/2026-11-09-nested-map-tone.md#drawn-provinces-fine-relief-in-the-hillshade)).
   - Zoomed-out maps keep their tone too. Maps drawn coarser than a third of their
     spacing carve display valleys on the level's cells, each pixel taking the mean
     of the cells in it; carved on cells of their pixels, a province at two thirds of
     its spacing read up to 2.2 luminance levels brighter (ADR-0121).
   - Province maps are as gentle as region maps against Earth. Province tiles stand
     where the Annapurna stands averaged to their 1 km mesh. Drawn through the app's
     own shading beside Earth's ranges at the app's pixel sizes, the steepest range
     has 0.88–0.92 of fast ranges' colour slopes on regions, 0.80–0.93 on provinces
     and 0.93–1.14 on local maps; at an eighth of the spacing, where Earth steepens
     and the maps barely do, regions and provinces had three quarters
     ([report](../research/2026-11-09-province-slopes-against-earth.md),
     [Earth's slopes and rock](../research/2026-11-11-earth-slopes-and-rock-at-every-level.md)).
   - Fast-eroding ranges have more relief about a mesh: the Annapurna and Taiwan
     1.11–1.14 times Earth's five-range law, the Zagros, Apennines and Nevada
     0.79–0.83 ([report](../research/2026-11-09-province-slopes-against-earth.md#what-remains)).
     Display detail now follows the ground's erosion rate (ADR-0132, below).
   - Province and local maps keep the valleys their tiles resolve. The relief warp
     bends an octave fully up to three spacings of its level and not from six;
     bending every octave, it folded province and local valleys into marbled
     swirls, and the steepest range's most sinuous tenth of river paths stood at
     1.47 and 1.45 against the Annapurna's 1.37 and 1.28, now 1.40 and 1.41
     (ADR-0123, `planet-blended-tiles-v24`).
   - Overlapping tiles and nested maps agree in height. Tiles had disagreed by
     their own misses of the parent, not for want of an exchange; each tile now
     closes what its last calibration run misses, over two valley spacings, so
     overlapping province tiles at the basin front differ by 28.5 m on average
     instead of 47.6 m and local maps stand on their province within 9 m RMS in
     5 km means instead of 221 m (ADR-0124, `planet-blended-tiles-v25`,
     [report](../research/2026-11-10-tile-calibration-miss.md)).
   - Rain follows ranges narrower than the moisture mesh resolves. Moisture is
     carried 48 km apart, and Aethelara's rain below 50 km had not followed its
     relief (median correlation 0.19 against Earth's 0.52); downscaled rain now
     takes the windward and leeward contrast of the linear theory of orographic
     precipitation fitted to twelve Earth ranges, so ranges under steady trades
     dry in their lee over 20-60 km and every regional map draws it (ADR-0125,
     `planet-climate-v8`, `sphere-mesh-stream-power-v33`,
     [report](../research/2026-11-10-orographic-rain-below-the-moisture-mesh.md)).
   - Regional maps draw lakes below the planet mesh. Earth holds 8.8 natural
     lakes of 0.1-1 km² per 1,000 km² (HydroLAKES), most in cool, flat, wet
     lowlands; a density fitted to that by summer warmth, relief and P/PET, and
     gathered in the planet's lake districts, sets world-fixed sites, which every
     window digs into its relief and fills by its water balance. Regions draw
     lakes from 1 km², provinces from 0.1 km², local maps from 0.01 km², and nested
     maps share them. Hollows gather Budyko runoff, so dry basins are playas
     (ADR-0126, `planet-blended-tiles-v26`,
     [report](../research/2026-11-10-lakes-below-the-planet-mesh.md)).
   - Meandering rivers leave oxbow lakes. Along ten of Earth's meandering
     rivers (ESA WorldCover) a median 0.2 oxbows lie beside each wavelength of
     channel, a median 9 widths long and 0.4 wide; each bend, fixed to the place,
     now holds one with that chance, a loop of the sine-generated curve placed in
     its meander belt, and dry climates leave them as scars (ADR-0127,
     `planet-blended-tiles-v27`,
     [report](../research/2026-11-10-oxbow-lakes-beside-meandering-rivers.md)).
   - Overlapping maps draw a river's meanders and oxbows alike. Level parents
     had weighted their own nodes by runoff but taken the planet's rivers in
     unweighted, so where a parent's rim cut a river changed its drainage by up
     to 10 %; windows now take drainage that counts each node once. Bends are
     fixed every half wavelength, their rate eased through those landmarks, so
     a few per cent more water moves a bend or two, and bend lengths vary about
     as Earth's do. Overlapping province maps 12 km apart draw 99 % of their
     meanders and 95 % of their oxbows alike, from 91 % and 73 % (ADR-0128,
     `planet-blended-tiles-v28`,
     [report](../research/2026-11-10-meanders-that-agree-between-overlapping-windows.md)).
   - Inherited rivers no longer leave beside their entry. On a level basin
     plain the planet's channel crossed a local map's rim a kilometre from the
     parent's river, beyond the entry walls, and the map took a 28,000 km² river
     in and let it straight back out; where an inherited river's water leaves
     across the rim nearer an entry than an exit, the rim there is now closed
     and the water routed again. Local maps 8 km apart draw the river alike
     (meanders 0.97 within a pixel, from 0.20) (ADR-0129,
     `planet-blended-tiles-v29`,
     [report](../research/2026-11-11-inherited-rivers-that-drained-back-out.md)).
   - Every level weights inherited drainage by runoff, as the planet eroded.
     Tiles and level parents had weighted their own nodes but taken the
     planet's rivers in unweighted, a median quarter of their weighted
     drainage for big rivers on Aethelara; windows now draw each river with the
     runoff it gathers, so the basin plain's river carries three times as much
     and the dry interior's a ninth (ADR-0130, `planet-blended-tiles-v30`,
     [report](../research/2026-11-11-runoff-weighted-inherited-drainage.md)).
   - Meanders are as sinuous as Earth's. Measured alike, eight of Earth's
     meandering reaches (ESA WorldCover) run a median 1.52 times their valley
     and drawn rivers ran 1.27; bends now swing 0.85-2.0 radians, reaches by
     0.7-1.05, at most 1.95, so drawn rivers run 1.52 times their valley and
     loops never meet (ADR-0131, `planet-blended-tiles-v31`,
     [report](../research/2026-11-11-meander-sinuosity.md)).
   - Display detail grows with erosion rate. In 1,826 basins dated by cosmogenic
     ¹⁰Be (OCTOPUS) relief about a mesh grows with the rate until the ground
     stands at threshold slopes, about 200 m from 0.1 mm/yr, 1 km from 0.6 and
     5 km from 1.4; display detail follows it at the parent's uplift, and below
     a 1 km mesh slopes are taken to steepen ×1.33 on fast ground instead of
     ×1.61. The steepest province stands at 27.9° on ground with over 1.6 km of
     relief (Annapurna 30.0°), and local maps of fast ranges draw 1.2–1.25 times
     Earth's relief at their rate instead of 1.3–1.4 (ADR-0132,
     [report](../research/2026-11-11-relief-by-erosion-rate.md)).
   - Region maps of fast ranges carry 0.5–0.6 of Earth's relief about their
     5 km mesh: a band's noise puts about half its rms there, and only province
     and local valleys, cutting into coarser bands' relief, make up the rest.
     Raising regions alone darkened them against their provinces by up to 8.6
     luminance levels; drawn alike beside Earth, region and province maps carry
     alike shares of its colour slopes, so nothing was changed
     ([report](../research/2026-11-11-region-relief-about-its-mesh.md)).
   - Display detail is gradient noise, each octave on its own turned lattice. As
     value noise on one lattice it drew square blocks and straight creases, which
     cross north-up maps as north-south and east-west lines near the equator and
     the poles: about 10 km blocks on local maps of a range 2 degrees from the
     equator. Detail draws 0.8 of each band's deficit, so as much of it lies about
     the mesh as before; region maps keep their relief and provinces and local
     maps gain 2-11 % ([report](../research/2026-11-11-lattice-blocks-in-display-detail.md)).
   - Rock follows slope above the treeline. On seven of Earth's ranges drawn alike,
     ESA WorldCover shows forest belts 1-13 % bare at any drawn slope and wet alpine
     ground a fifth bare at colour slope 0.1 and three quarters from 0.35; the atlas
     drew rock by slope alone from 0.28, and by height from 3,000 m. Above the
     treeline rock now shows from gentle slopes on, below it the steep-slope curve
     stays, and height draws none (ADR-0133,
     [report](../research/2026-11-11-earth-slopes-and-rock-at-every-level.md)).
   - Maps draw rivers by the water they gather, as the planet's maps do: those
     gathering as much as 2,000 km² of land at the mean runoff on regions, 200 km² on
     provinces and 20 km² on local maps. On Earth (HydroRIVERS) rivers chosen by
     area are as dense in every climate and three quarters dry in deserts; chosen by
     discharge they grow denser with runoff, and Aethelara's now follow. Finer maps
     draw streams at about a region's ink per pixel, overlapping maps agree better
     and levels nest more closely; streams are hidden under perennial snow (ADR-0134,
     [report](../research/2026-11-11-rivers-by-runoff.md)).
   - Rivers that run dry part of the year are drawn dashed and fainter. Over Earth's
     rivers (GIRES) half the length of a size runs dry for a month a year below a
     basin runoff that falls with size, from 249 mm at 18 km² to 8.5 mm at
     560,000 km²; maps draw such rivers once they drain the level's threshold area,
     so dry ground shows its washes again beside the rivers that run all year.
     Display valleys stay carved by drainage area: at a given erosion rate Earth's
     relief about a mesh does not follow climate (ADR-0135,
     [report](../research/2026-11-12-intermittent-rivers-and-valleys-by-climate.md)).
   - The world maps draw intermittent rivers too, once they drain the river
     threshold: arid land had shown under half its rivers of that size, and now
     dashes about as much of its larger rivers' length as Earth's dry basins run
     dry. Each reach is drawn as the node it flows out of runs, so rivers no longer
     turn dashed into the sea, and regional maps count water by the planet's mean
     runoff instead of a fixed 300 mm a year (ADR-0136,
     [report](../research/2026-11-12-intermittent-rivers-on-the-world-maps.md)).
   - Regional maps draw rivers by the climate the maps show. Climate passes do
     not converge: each moves the relief about 500 m rms and a fifth of the land's
     runoff over twofold, so the runoff weights the planet eroded with differed from
     the present climate by a factor 0.45-2.4 at a node. Chosen by the present
     climate, river density follows the runoff the maps show about as closely as
     Earth's does, and world and regional maps call the same rivers dry; tiles keep
     eroding by the weights (ADR-0137,
     [report](../research/2026-11-12-rivers-and-the-climate-the-maps-show.md)).
   - Climate passes nearly settle. In 2,180 basins dated by cosmogenic 10Be, Earth's
     channel steepness at a given erosion rate hardly follows runoff, where the
     planet's full runoff weights made dry ground 930 m higher and moved the relief
     about 480 m rms with every pass. Erosion now weights runoff as its fourth root,
     normalised, and erodibility 3.3e-6 keeps Earth's share of land above 2 km;
     passes move the relief about 115 m, and deserts stand lower, warmer and
     dissected (ADR-0138, `sphere-mesh-stream-power-v34`,
     [report](../research/2026-11-12-climate-passes-that-settle.md)).
   - Moist air flows round high ground. Aethelara's wettest 30 km got 21 m of rain
     a year on summits 2–6 km high, where Earth's wettest (WorldClim, CHELSA) get
     about 7 m on low windward ground: carried up to a high node, air rained out
     all it held beyond what air there holds. Low-level air now rises over high
     ground only U/N, about 700 m, and flows round the rest, and boundary currents
     follow their stretch of coast instead of flipping at bays and islands. The
     wettest 30 km get 9.2 m on windward slopes 0.4–1.5 km high, range A's local
     map runs off 2.9 m instead of 13.8, and land runoff is 295 mm (ADR-0139,
     `planet-climate-v9`, `sphere-mesh-stream-power-v35`,
     [report](../research/2026-11-12-orographic-hotspots.md)).
   - Heights follow Earth's land without its ice sheets. The old reference, 29 %
     of land above 1 km, counted Antarctica's ice at its surface; ETOPO 2022 on the
     planet's own meshes puts a fifth of Earth's other land above 1 km and half below
     380 m, where Aethelara's stood at a median 770 m. Shields now rise at 14 m/Myr
     instead of 50 and swells at 36 instead of 80, with 400 m of inherited relief.
     Rivers erode each edge at its length on a 12 km mesh, (spacing / 12 km)^0.11
     times the edge with spacing at most 48 km, as coarser meshes resolve fewer
     bends; the 200,000-node planet had stood 13 % lower than the 3.2M build and now
     stands 7 % higher, and without climate meshes agree within 3 % (ADR-0140,
     `sphere-mesh-stream-power-v36`,
     [report](../research/2026-11-12-hypsometry.md)).
   - Steep channels erode faster than in proportion to slope. In 2,215 10Be-dated
     basins channel steepness grows about as the square root of the erosion rate
     (slope exponent about 2), where n = 1 made Aethelara's fast belts twice as steep
     as Earth's and let its land rise 4 km above the snowline, where Earth's ranges
     stop about 1.5 km above it. Erosion is K (A + A0)^m S (1 + S / S_c), linear on
     gentle ground, quadratic on steep, with S_c scaled by mesh spacing; land more
     than 1 km above the snowline falls from 0.38 to 0.10 % (Earth 0.04 %), and 4
     cells stand above 6 km instead of 1,585 (ADR-0141, `sphere-mesh-stream-power-v37`,
     [report](../research/2026-11-13-fast-rising-belts.md)).
   - Ice melts below its snowline as fast as Earth's glaciers. Used as a melt rate,
     the Ohmura curve lost about 2.2 mm w.e. per metre of descent below the
     equilibrium line, where Earth's glaciers lose 7.2 (WGMS elevation bands), so
     mountain ice covered 41-73 % of mid-latitude land within 500 m of the snowline
     where Earth's glaciers cover 4-6 %. The deficit is now three times steeper:
     on the 3.2M build mountain ice covers 0.087 % of land instead of 0.165 %,
     531 m thick instead of 808, and land more than 1 km above the snowline falls
     from 0.096 to 0.057 % (Earth 0.038 %) (ADR-0142, `planet-climate-v10`,
     `sphere-mesh-stream-power-v38`, [report](../research/2026-11-13-mountain-ice.md)).
   - Basin-front nesting was researched without a change. Pooled over nine local
     maps, the basin front keeps 0.64 of its province's rivers within a pixel (0.74
     before ADR-0141), where Earth's DEMs routed alike keep 0.78–0.80; the rivers
     each level routes afresh cross a nearly level piedmont. Fans on the planet's
     plains, fitted to Earth's, gained 0.04 and were reverted
     ([report](../research/2026-11-13-basin-front-nesting.md)).
   - Basin plains rise in alluvial fans below their ranges, at Earth's median
     piedmont profile (4.1 / 2.4 / 1.9 m per km 5–10 / 10–20 / 20–40 km from the
     foot), on the planet's plain, which every level keeps; rivers cut through fans
     that would dam an outlet, through basin ground only. The basin front's lowland
     falls 3.9 m per km 5–10 km out instead of 0.4, and its local maps keep 0.71 of the
     province's rivers instead of 0.64 (ADR-0143, `sphere-mesh-stream-power-v39`,
     [report](../research/2026-11-13-piedmont-fans.md)).
   - The fastest belts were researched without a change. Their channels' excess
     steepness sits in reaches near the law's threshold slope, where no law shape
     tried moves it without lowering every bin, and on the map Aethelara's steep
     ground is gentler than Earth's, not steeper
     ([report](../research/2026-11-14-fastest-belts.md)).
   - Swells and plateaus rise late and shields slowly. Risen steadily for the whole
     run, every interfluve eroded to the slope that balances its uplift, so 11 % of
     Aethelara's land was nearly flat on 12 km cells against Earth's 26 %, and its
     uplands almost none. Swells and plateaus now rise 80 % in the run's last fifth,
     shields at 8.7 m/Myr, fitted with erodibility 3.2e-6 to Earth's heights and its
     flat share by height: 24 % of the land is flat, 41 / 22 / 15 / 9 % below 200 m,
     at 200–500 m, 500–1,000 m and 1–2 km (Earth 47 / 26 / 12 / 10) (ADR-0144,
     `sphere-mesh-stream-power-v40`, [report](../research/2026-11-14-uniform-relief.md)).
   - Fine maps draw flood-basalt benches only where the flows lie flat, under no
     snow and wandering off the contours: ruled 150 m stairs had drawn contour lines
     across a 7.9 km fold-belt snowfield. Shields flatten into a lava apron instead of
     ending in a cliff, and closed lakes are saline water at their balance area, not
     salt pans up to 91,000 km²; playas are mottled crust and mud
     (`sphere-mesh-stream-power-v41`, [report](../research/2026-11-15-benches-shields-and-closed-lakes.md)).
   - Plateaus behind great ranges rise steadily again; only swells rise late. Raised
     late, a plateau on hard flood basalt on seed 1337 stood 9,216 m on 12 km cells;
     it now stands 7,216 m, and the default seed barely changes (ADR-0144 revision,
     `sphere-mesh-stream-power-v42`,
     [report](../research/2026-11-15-plateaus-on-hard-rock.md)).
   - Steep channels erode quadratically above a channel steepness, not a slope, with
     a 40 km² process area. On 12 km cells Earth's mountain headwaters fall 0.027 to
     a neighbour and its valley floors 0.003, Aethelara's fell 0.018 and 0.008: the
     600 km² process area was four cells, and a threshold slope halved the channels'
     concavity on fast ground. Coarse edges stand for the headwaters they do not
     resolve, at (spacing / 12 km)^0.23 times their length. The steepest tenth falls
     0.026 (0.015, Earth 0.023), range A stands p95 3,695 m (2,786; Andes 3,884), and
     ranges draw ridged with valleys in their flanks (ADR-0145,
     `sphere-mesh-stream-power-v43`, [report](../research/2026-11-15-steep-ground.md)).
   - Old platforms sag into broad basins between the swells. On CRUST1.0, 38 % of
     Earth's land lies on more than 1 km of sediment and holds half of its nearly flat
     land, mostly in basins over 0.5 million km²; Aethelara's basins lay only beside
     ranges and in rifts, 9 % of its land. Platform basins in the low swell field now
     cover a third of it, and 27.3 % of the land is flat on 12 km cells (18.5 %, Earth
     26.0 %) with its median height 374 m (Earth 379) (ADR-0146,
     `sphere-mesh-stream-power-v44`, [report](../research/2026-11-16-gentle-ground.md)).
   - Plains rise inland and ranges cluster. Basin plains graded at 1e-4 sat near sea
     level far inland while the rest of the land stood high and rough: half of it had
     500 m or more of relief within 50 km (Earth 37 %). Plains are graded at 3e-4, as
     Earth's flat sediment land rises inland; minor ranges, hill country and active
     margins cover less land; erodibility, shield and swell rates are refitted. Rough
     land falls to 42.7 %, smooth land at 200–500 m rises from 7.4 to 13.1 % (Earth
     16.9 %), and land above 1 km is 17.6 % (Earth 17.8 %) (ADR-0147,
     `sphere-mesh-stream-power-v45`, [report](../research/2026-11-16-mid-height-land.md)).
   - Plains carry shallow valleys. Graded at one gradient, 90 % of Aethelara's plain
     cells were nearly flat on 12 km cells; Earth's plains fall about as drainage
     area^-0.6, from 0.0016 where a cell drains only itself to 0.0003 along big
     rivers, half their cells flat. Plains are graded by the area each node drains,
     varying smoothly from plain to plain; 50.7 % of plain cells are flat (Earth
     50.1 %) (ADR-0148, `sphere-mesh-stream-power-v46`,
     [report](../research/2026-11-17-lowland-plains.md)).
   - Inherited rivers bring what they gathered beyond the rim. A parent node just
     beyond a window's routing rim entered with its own ground as an 18,000 km²
     river, where an overlapping window holding that ground drained 2,300 km² of it
     into the same valley, so the two continued different branches at a confluence
     and bent their lines 254 m apart. A river now brings its last outside node's
     drainage less that node's own area; the windows agree to under 0.1 m, and on
     Aethelara drawn inflows lose a median 0.45 % of their water (ADR-0149,
     `planet-blended-tiles-v32`).
   - Held basin plains stay put. A tile's closing move (ADR-0124) took its share
     from built height smoothed across the parent spacing, so near a tile's rim it
     raised a basin's plain beside hills up to 55 m above the planet's; it is now
     scaled by 1 − basin, as uplift is. On Aethelara's level-1 plain tiles, plain
     more than 1 m above the planet's falls from up to 7 % to at most 1.2 % (ADR-0124
     revision, `planet-blended-tiles-v33`).
   - Open lakes pass their rivers on in tiles. Held as outlets, they kept every
     river that entered them: a tile took a 1.5 million km² river in through a lake
     by its rim and drew only its own 0.2 million below. Lakes are now held at
     their level but crossed, each by its lowest exit; near Aethelara's biggest
     lake outflows, level-1 tiles carry a median 0.26 of the planet's water along
     its rivers instead of 0.02 (ADR-0086 revision, `planet-blended-tiles-v34`).
   - Lowlands outside basins were researched without a change. Inland they are as flat
     as Earth's; within 100 km of the coast they are 2 % flat (Earth's on little
     sediment 13–17 %), and land below 25 m is half Earth's share of coastal land.
     Neither the cratonic profile's marginal swell, late swells nor softer shields
     moved them ([report](../research/2026-11-17-lowlands-outside-basins.md)).
   - Rivers build delta plains. On Earth's 12 km cells the land below 25 m nearest a
     HydroRIVERS mouth grows about as its drainage area^0.46, two to five times
     Aethelara's. Low ground near each mouth draining 1,000 km² or more fills to a plain
     graded from the sea, 20 km across at 3,000 km² and growing as area^0.23; land
     within 25 km of the shore is now as flat as Earth's (22 / 21 % at 0–12 / 12–25 km,
     Earth 20 / 22 %) (ADR-0150, `sphere-mesh-stream-power-v47`,
     [report](../research/2026-11-17-coastal-plains.md)).
   - The coastal belt was researched without a change. 25–100 km inland Aethelara's
     shields carry 500–1,000 m of relief within 50 km where Earth's mostly carry under
     250 m; less coastal uplift, steady swells, softer shields or shields that stop
     rising late each gained one to three points of flat land, 12 against Earth's 22 %
     ([report](../research/2026-11-17-coastal-belt.md)).
   - Flood basalts are hard rock that no longer rises on its own, and rising ranges strip
     it. Provinces had risen at 150 m/Myr and stood at medians of 1.3–2.6 km, a third of
     seed 1337's highest land; Earth's on shields stand 0.4–0.85 km. They now stand at
     medians of 0.29–0.94 km (ADR-0151, `sphere-mesh-stream-power-v48`,
     [report](../research/2026-11-18-flood-basalt-provinces.md)).
   - Lake basins are scoured only where the ice of a colder age stood. Cool summers
     alone had scoured a fifth of seed 1337's land at 60–80°S into lakes; on Earth,
     land under ice 21,000 years ago holds 16 lakes of mesh size per million km² on
     3.8 % of it, and cool land ice never covered 2–5 on 0.2–0.5 %. The planet's ice
     rules, with summers 10 °C colder on the climate's coarse mesh, mark that land,
     and interior sags fade in wet climates. Lakes cover 0.8 % of seed 1337's land
     (2.4 %) and 2.7 % at 60–80°S (ADR-0152, `sphere-mesh-stream-power-v49`,
     [report](../research/2026-11-18-lakes-where-ice-stood.md)).
   - Continental slopes differ along the coast and rise to the plate's floor. The sea
     floor had fallen 3.2 km over a fixed 90 km past every shelf, a pale ring with a
     sharp edge on world maps. Earth's median floor (ETOPO 2022) is 0.5 km deep within
     25 km of the shelf edge, 2.5 km at 50–75 km and 4.3 km at 300–500 km, and a tenth
     of it is shallower than 0.6 km and a tenth deeper than 4.5 km at 50–75 km. Depths
     of 200–3,000 m now cover 14 % of the sea, from 6 % (Earth 17 %) (ADR-0153,
     `sphere-mesh-stream-power-v50`, [report](../research/2026-11-18-continental-slope-and-rise.md)).
   - Old orogens and minor belts follow the sutures of older plates (30 plates and 300
     terranes drawn like the present 18) instead of zero lines of noise, which coiled
     and closed into rings; and where a node's nearest plate boundary changes, the
     closing rate is blended and what lies on one side of a boundary fades out, so
     belts and basins no longer end at straight seams. Earth's ground with 500 m of
     relief within 50 km keeps 0.36 of its strike over 400 km (ETOPO 2022); Aethelara's
     keeps 0.30–0.32, from 0.19–0.24, with the same uplift, heights and slopes. Ridges
     now lie only where plates part, so the sea floor is older (64 and 56 Myr on the two
     seeds; Earth 64 Myr) and about 100 m deeper (ADR-0154, `sphere-mesh-stream-power-v51`,
     [report](../research/2026-11-18-ranges-as-open-arcs.md)).
   - Old orogens are worn low and broad. On those sutures they had risen at 0.45 of an
     active belt's rate and stood 1.7–1.9 km above the land beside them, 60 km wide:
     thin straight walls. Earth's (Urals, Appalachians, Scandes, Great Dividing Range)
     stand 0.4–0.7 km and are 85–130 km wide (sections on ETOPO 2022). They now rise at
     0.02 of that rate over half-widths of 100–250 km and stand 0.46–0.48 km high and
     about 100 km wide. Minor belts vary along strike, saddles stand higher, and old and
     minor belts end at rifts and at greater belts. Heights and slopes hold (ADR-0155,
     `sphere-mesh-stream-power-v52`, [report](../research/2026-11-18-old-ranges-low-and-broad.md)).
   - **Next,** from the 2026-11-18 review of seed 1337: rain inland and at high
     latitudes against Earth's; then great rivers; dry-land drawing.
   - Polar land is worked in true distance and a touched pole is covered, so the
     south polar ice sheet domes over the pole instead of ending in a spike
     (ADR-0094, relief algorithm `sphere-mesh-stream-power-v26`). Polar land is
     first smoothed east-west, so shapes drawn on the flat map no longer become
     radial fingers in polar views (ADR-0100, `sphere-mesh-stream-power-v30`).
   - Sediment-basin plains fall towards where they drain at an alluvial gradient
     of 1e-4 instead of lying level at their spill height, so a river crossing a
     plain has a direction at every zoom level (`sphere-mesh-stream-power-v31`).
   - Fold belts are trains of en echelon anticlines that wander, step sideways and
     plunge out, instead of parallel rails along a whole belt, which read as a
     stamped washboard on the world map (`sphere-mesh-stream-power-v32`).
2. **Wonder layer** ([wonder guide](../wonders.md)). Titans, shattered and
   giant active volcanoes, craters, chasms, great cliffs, tepuis, oases and a
   splitting river are done; wonders age on their own patches (ADR-0091) and
   rivers fall as waterfalls off their cliffs.
   - Wonders are a pass on a base planet without them (ADR-0097): random kinds
     are wonder settings, placed wonders have their own `.wonders.json` document,
     Wonders step and seed each, and applying or regenerating them never erodes
     again. Regional tiles come from the base, so wonder edits keep them. A run
     draws only the map shown; the others are drawn when first chosen.
   - Each kind's settings are declared once in the catalog (ADR-0098), and
     wonders are placed on the planet's maps.
   - The Wonders step suggests plausible sites per kind, scored by stated
     hypotheses, to keep or reject (ADR-0099). Next: more kinds as needed.
3. **Political and civilization overlays** as registered themes. Research first
   ([programme](../research/2026-11-10-vegetation-and-civilization-survey.md)): land cover classes from the saved climate
   and repeatable tree instances are measured ([report](../research/2026-11-10-land-cover-and-tree-instances.md)).
   Capacity, staged growth, roads, states and sample peoples run on the planet
   mesh in seconds ([report](../research/2026-11-10-civilization-on-the-planet-mesh.md)): density follows the world, town
   rank is fragile, rivers are the spines of states. Villages and road links
   built from world-fixed cells are identical in overlapping and nested windows;
   what reads a window's relief is not ([report](../research/2026-11-10-regional-units-and-local-detail.md)). The open
   decisions are tried in their variants ([report](../research/2026-11-10-living-world-open-decisions.md)): symbols follow
   their own level, fullness needs a target and an age, seafaring is cheap, and
   three state levels nest bottom-up. Town information is prototyped
   ([report](../research/2026-11-10-settlement-gazetteer.md)): 146,301 towns with people, founding year,
   function and realm in about 80 seconds; a change of settings re-rolls the
   history, a pin stays local, so the gazetteer is a stored build. Realms
   first ([report](../research/2026-11-10-realms-first.md)): kingdoms settled from each
   year's people, a reach apart on the best sites, follow drainage divides for
   half their borders and hold under a change of settings (97 % of people keep
   their kingdom through the history, 76 % before); relations follow from open
   borders and unequal weight; trade, capitals and fortresses answer to them.
   Town sites, cities and capitals are unchanged in kind. Sites for defence
   ([report](../research/2026-11-11-sites-for-defence.md)): real castles stand as near a stream as towns
   and three times as high above it; a kingdom is entered on about five ways,
   so 569 strongholds at bloc edges, passes and landings replace the fortress
   towns; inside its cell a town stands at the stream crossing and the
   stronghold on the height over it, and the site must be worked out once per
   cell and stored. Wars and unions ([report](../research/2026-11-11-wars-and-unions.md)):
   kingdoms settled every century and followed by their land give a chronicle
   in which a tenth of kingdoms end per century and empires live 200 years, as
   on Earth, and 87 % of the ends happen again under a change of settings;
   memory for seats or overlords buys calm with stability, and rivalry names
   an event without deciding it. Troubles and falls ([report](../research/2026-11-11-troubles-and-falls.md)):
   a seeded schedule of pestilences and lean spells sets people back, a
   kingdom that ends while its land loses people leaves it to nobody for a
   century, and towns feel a sack, a lost or won court and lawless land, so
   that a tenth lose a third in a century as Europe's did; kingdoms still
   repeat under a change of settings and towns do not; towns that fall do not
   come back; every result was drawn as its own layer. Towns that recover
   ([report](../research/2026-11-11-towns-that-recover.md)): measured against the growth of
   the time Europe's fallen towns seldom regained their place either; people
   regrow fast to their old numbers, each town has a partly lasting fortune
   drawn from its place and century, and deserted sites are resettled first,
   so town changes spread and recover as Europe's did and repeat under a
   change of settings; former capitals still keep too little. Former capitals
   ([report](../research/2026-11-11-former-capitals.md)): real capitals that lost their court
   kept 78 %, 62 % and 53 % of their people over three centuries; a court half
   the size that comes over three centuries and leaves over one and a half,
   with a standing in trade that fades, gives 75 %, 61 % and 57 %; courts still
   move too often because kingdoms are short-lived. Steadier courts
   ([report](../research/2026-11-11-steadier-courts.md)): that was a fault of the measure; among
   towns that reached 10,000, as the Earth table is built, a court already
   stayed two centuries, and generated courts in sizeable towns are steadier
   than real ones (10 % lose the court in a century against 17 %). Real states
   last 145 years at the median and a successor keeps the capital in a third
   of cases; a capital that stays while it lies in its kingdom and a kingdom
   that sits in the old seat of its land bring that from 15 % to 22 %. Large
   kingdoms last six centuries because no ruling house changes. Ruling houses
   ([report](../research/2026-11-11-ruling-houses.md)): a real house lasts about 150 years
   whatever the size of its state, and 45 % of real successions leave the realm
   whole; counted by the sovereign over a place, the generated history had
   Earth's break-ups and take-overs and lacked only that change. A ruling house
   of 170 years at the median, whose successor may move the court, brings the
   changes of sovereign from 0.32 to 0.62 a century (Earth 0.62) and the
   capitals that lose their court from 7 % to 15 % a century (Earth 17 %).
   House falls ([report](../research/2026-11-11-house-falls.md)): a real capital that kept
   its court was plundered no more often than any other city, so the fall of a
   house brings no sack; an overlord who keeps his clients while his own house
   stands moves three in four break-ups of empires to the fall of the house
   (60 % before) and keeps the fit to Earth, at the price of empires that
   repeat in 85 % of people under a richer harvest against 89 %; a kingdom
   made weak by the fall only comes under a neighbour for a century. Costly wars
   ([report](../research/2026-11-11-costly-wars.md)): real plunder struck 4.8 % of cities in a
   century, the rich ones most (12.6 % of those of 50,000 and more) and the same
   ones again (19.6 % against 4.1 %), and a plundered city stood at 0.79, 0.64
   and 0.56 of its place over three centuries. Marches after a conquest alone
   plunder 1 to 2 % of towns; with raids between rival kingdoms, a defended
   capital, towns that stand in the way and a loss of trade that comes half at
   once and half later, two worlds give 5.1 and 5.7 %, 15 and 17 % plundered
   again, and 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58. Raids and strongholds
   ([report](../research/2026-11-11-raids-and-strongholds.md)): real plunder follows the roads mildly
   (5.3 % on them against 3.4 % off, at equal size) and rugged ground did not
   protect a city. A raid now goes by the cheapest way from the raider's capital
   to its rival neighbour's; the first town of the neighbour on it is a
   stronghold that holds one time in two and, if it falls, is plundered before
   the raid takes one prize. That gives 3.9 and 3.8 % of towns plundered, the
   same towns again in 11 % (others 4 %), and strongholds that turn back six
   raids in ten and cut the plunder of towns of 5,000 and more by 28 %; plunder
   repeats in 42 % of towns under a richer harvest against 71 %. Sited
   strongholds ([report](../research/2026-11-12-sited-strongholds.md)): a raid marches over the land,
   and a kingdom stands behind the strongest barrier within 30 hours' march of
   its border, a divide (38 %) or a landing (26 %), or in its first town; a river
   is almost never the barrier. Sited afresh against rivals a stronghold does not
   stay (28 % stood there a century before); fortifying the way from every
   neighbour and keeping what stands gives 54 %, and 45 % repeat under a richer
   harvest against 36 %. Plunder stays near Earth (4.2 and 4.3 %), and
   strongholds turn back half the raids. Strongholds on local ground
   ([report](../research/2026-11-12-strongholds-on-local-ground.md)): on gentle ground real castles
   gain no height, and two strongholds in three stand on such ground, so the
   rule of sites for defence over-climbed; a place set against the raiders'
   way moves when the way turns (21 % stay within 150 m); from the ground
   alone a stronghold goes to the nearest water within 1 km (2 km in rugged
   ground) and takes the highest ground within 300 m of it, which matches
   Earth's castles on like ground and is the same in every century and world;
   the place is worked out once in a window fixed to it and kept. Strongholds
   at the shore ([report](../research/2026-11-12-strongholds-at-the-shore.md)): real castles of the
   coast stand at the very shore (a third within 500 m of the sea, five times
   as dense in the first 250 m as inland), and the towns at landing
   strongholds are ports of 26,000 people; the local map's shore lies 1 to
   17 km from the place where the mesh has it at 6 to 8 km, so it is found on
   a map; the stronghold goes to a point of the shore and takes the highest
   ground within 300 m, the port to a stream's mouth within 3 km. The shore of
   local maps ([report](../research/2026-11-12-the-shore-of-local-maps.md)): regional levels warp
   the drawn coast by design (ADR-0090), by 5.5 km at the median and 20 km at
   most, so 16 % of the places of land beside the sea are sea on a local map
   and 930 towns, 916 of them ports, have their place in the sea; the
   product's coast test gives a local map's land exactly and the nearest
   shore in milliseconds, so the civilization reads land and shore from it
   and the coast rule can stay. Strongholds below the pass
   ([report](../research/2026-11-12-strongholds-below-the-pass.md)): real castles do not
   stand on a pass (5 at 411 road passes) but about 11 km down the valley, on
   gentle, open ground with a river; a divide of the mesh is one link, and at
   two crossings in five the local watershed has a pass; the stronghold goes
   to the first gentle, open ground with a stream of 50 km² on the defenders'
   side, found on a province map, and stands there by the rule of local
   ground; a gentle watershed keeps its place. Divides that are passes
   ([report](../research/2026-11-12-divides-that-are-passes.md)): the hours a divide's link
   adds on the mesh tell a pass best; with a divide a barrier only from
   70 hours (233 m of relief) strongholds behind a divide fall from 38 to
   17 % of all and two in three of them stand at a pass on local ground
   (two in five before); a way that loses its divide is defended in its
   first town, and the rest of the history does not move; the stronghold's
   town and the raids stay at the mesh's place. Capitals and plunder
   ([report](../research/2026-11-13-capitals-and-plunder.md)): a real capital that kept its
   court was plundered in 9 of 210 centuries (4.3 %, anything from 2.3 to
   7.9 % fits) and no more often when large; a generated one in 7 and 8 %,
   mostly as a raid's prize, because the way of a raid leads to it; counted
   for a hundredth of a town as a prize, with neighbours raiding in 45 % of
   centuries, capitals stand at 4 %, other towns at 3.6 % and all at 4.3 and
   4.1 % (Earth 4.8 %), and the rest of the history does not move. A
   conqueror moves in ([report](../research/2026-11-13-a-conqueror-moves-in.md)): a real
   city that won a court was plundered in that century in 8 of 48 cases, a
   generated one in 4 and 3 %, because a conqueror kept his seat; moving
   into the largest town he took by force, if it has half the trade of his
   capital and counted as taken by storm, gives 12 and 9 %, and capitals
   that lost their court fall from 27 and 20 % to 21 and 16 % (Earth 16 %).
   The owner's notes of 2026-11-13 are checks from now on: poorer land does
   hold fewer people, towns and roads, and unity does vary by region and
   with the ground, but there are no regions of small states held together
   by pacts. Small states and pacts
   ([report](../research/2026-11-13-small-states-and-pacts.md)): real capitals stand
   closer where cities are many (345 km apart with few around, 148 km with
   many) and generated ones do not, because seats stand 140 hours apart
   everywhere; seats closer in full land everywhere end the empires, but
   only in regions disposed to division they fit Earth; with every cluster
   of neighbouring small kingdoms a league, 24 leagues hold 22 % of the
   people and 45 % still live under a large empire; raids rise by two
   thirds and plunder to 8 %, so the rules wait for raids tuned again.
   Raids in a divided world
   ([report](../research/2026-11-13-raids-in-a-divided-world.md)): real divided
   lands were plundered less (2 % of cities in a century with three and
   more capitals within 300 km, 6 % with none); the pact rule let members
   of one league be rivals, raids were counted by borders and every
   partition was a war; with peace in a league, raids by strength and by
   people, and partitions that are wars only for an enemy's share, 4.4
   and 4.3 % of towns are plundered in a century (Earth 4.8 %) and 2.8 and
   2.4 % of a league's towns, and leagues and empires stay as they were.
   Faith and division
   ([report](../research/2026-11-13-faith-and-division.md)): on Earth rule
   changes faith and plunder falls near the frontier between two faiths,
   and lands of the two faiths were ruled very differently (capitals 298
   and 426 km apart, 60 % and no cities governing themselves); a faith of
   self-rule is now the cause of division (capitals 166 and 315 km apart,
   47 and 8 % of towns in a league's kingdom), the frontier behaves as on
   Earth, and one generated document of faiths and pins can be edited:
   six hand edits held and stayed mostly local.
   Frontiers of faith and authored situations
   ([report](../research/2026-11-13-frontiers-of-faith-and-authored-situations.md)):
   with four of ten generated faiths founded as schisms, 10 % of towns lie
   near a frontier between faiths (4 % before) and rule changes faith for
   3.3 % of towns a century (Earth 2.7 %); wars of faith add little; real
   states grew tenfold in a century in one case in twenty; a faith set to
   rise, wars of unification and a pinned war each came about as set, in
   both worlds where tried, and a union lasts as long as its pin.
   Kingdoms that merge
   ([report](../research/2026-11-13-kingdoms-that-merge.md)): a real state that
   had grown fivefold stayed large for three centuries at the median; a
   pinned union now merges its kingdoms into one (15 into one of 43
   million people, in both worlds) that lasts while its house stands and
   breaks up at Earth's pace; the courts of the circle go and the
   unifier's city grows; an overlord who absorbs long-held clients makes
   capitals as rare and as far apart as on Earth but undoes the tuning of
   raids, and stays a setting.
   Annexation with a reach
   ([report](../research/2026-11-14-annexation-with-a-reach.md)): real towns
   under a large state were plundered as often as others, and most far
   from any capital; raids counted by people, unrest far from the court
   and annexation within 500 km keep plunder at 4.5, 4.7 and 4.3 % without
   and with annexation and in the second world (Earth 4.8 %), with
   states that grow and shrink as on Earth in the first world; without
   the reach one kingdom takes a fifth of the world; annexation can be
   set by hand; towns outside large states are still plundered too much.
   Provinces that break away
   ([report](../research/2026-11-18-provinces-that-break-away.md)): real states
   lost a part about as often as most of their land; a province far from
   the court now rises, the crown marches on it, and one rising in two
   breaks it away; great kingdoms then lose a part in 11 and 17 % of
   centuries and towns leave large states at Earth's rate, in both
   worlds; most provinces are clients of their old crown again within a
   century; risings do not replace the reach of annexation; a flaw of the
   annexation prototype is corrected without changing its conclusions.
   Clients that rise
   ([report](../research/2026-11-18-clients-that-rise.md)): a quarter of real
   places stood under a client state, and a dependency that rose in arms
   won one war in four (modern wars); a client far from its overlord's
   court or of another faith now rises, the overlord marches on it, and
   strength decides: one rising in four wins, in both worlds; the
   risings replace the nameless unrest in clients' towns, plunder stays
   at 4.5 and 4.6 %, and half of it now has an army and a cause; a
   rising does not change who leaves; risings can be set by hand.
   Kingdoms that yield
   ([report](../research/2026-11-18-kingdoms-that-yield.md)): real towns
   that stayed outside large states were the safest of all, and cities
   that governed themselves were seldom plundered; the prototype
   plundered the capital of every kingdom it took, mostly small ones
   taken by a crown twenty times their size; a kingdom now yields to a
   crown with twice its people, never to another faith, and the plunder
   that goes is returned as unrest far from the court; towns inside
   large states are then plundered 4.5 and 5.1 %, outside 4.9 and 4.5 %
   (Earth 5.2 and 4.0 %); self-rule tied to a faith stays open.
   Self-rule untied from faith
   ([report](../research/2026-11-18-self-rule-by-river-towns.md)): real cities
   governed themselves by region and time, on navigable rivers, in large
   states as in small; the land disposed to division now comes from
   river towns standing thick and no longer from a faith; wars of faith
   then fall on 8 of 50 and 26 of 70 self-governing courts where they
   fell on 45 of 58 and 47 of 62; an overlord may absorb such clients,
   or empires grow unsteady; plunder and its balance hold, and great
   kingdoms gain and lose land as on Earth; self-rule and division are
   still one thing, where Earth had two.
   Next: the
   owner's decision on the [proposed path](../research/2026-11-10-vegetation-and-civilization-synthesis.md); its first two
   slices, a land-cover layer and world-fixed symbols and trees, need none about
   civilization.

## Integration and adoption checks

| Always required, including experiments | Required before default adoption or stronger claims |
|---|---|
| Source geography and authored-input roles preserved. Explicit units, coordinates, dependencies and deterministic seeds. | Reference-world realism metrics and authoring coverage; accepted relief/river correspondence. |
| Finite numeric state, valid masks, declared corrections, cancellation, and honest incomplete results. | Calibrated physical assumptions, conservation evidence, parent consistency, and a license review. |
| Supported inputs enforced, failures told apart from unsupported cases, and experimental status kept on save and reopen. | A reviewed adoption decision on the integrated application, not only a benchmark. |

## Deliberately deferred

Further polish of the local composed generator, noise-certification bounds, GPU
work and speculative tuning. The native rewrite waits for M5, so it ports the
stable planet core rather than the local generator.

## Keep this plan current

In the same commit as any substantive implementation or experiment, update:

1. This page's date, milestone states and **Next** list.
2. Affected [TODO](../../TODO.md) items and [status](../research/status.md).
3. The affected [decision](../research/decision-catalog.md). Failed methods go to
   the [method register](../research/terrain-method-decisions.md).
4. A dated report for new measurements, and an ADR when architecture changes.
5. Links and the [file inventory](../FILE_INDEX.md) when files are added or removed.
