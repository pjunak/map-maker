# Current status

Updated 2026-12-29. This page says what works now. Order of work is owned by the
[living plan](strategy/README.md), method conclusions by the
[decision catalog](decisions/README.md), failed trials by the
[method register](decisions/README.md), and measurements by the dated
reports in the [research index](research/README.md).

Everything below is experimental unless marked otherwise. Generated terrain is
plausible and process-informed, not a validated physical model.

## Product paths

### World source

**Works now:** Retained SVG, full-sphere frame, continent/island mapping, bounded preparation,
World tab, portable saves, `map-maker world inspect`. **Improve coast** and
`world coast` preview a completed planet's inlets, headlands, coves and islands and can save the
proposal as a new SVG, with a world and a geology that holds the inlets' rivers ([checks](research/sea-and-coast/2026-12-14-coast-adoption.md),
[islands](research/sea-and-coast/2026-12-31-coast-step-second-version.md#1-islands-made-from-earths-statistics),
[headlands](research/sea-and-coast/2026-12-31-headlands-and-deltas.md),
[rivers](research/sea-and-coast/2027-01-01-rivers-held-in-inlets.md)).

**Limits:** Partial-draft saves; other projections.

**Owner:** [World guide](terrain-worlds.md)

### Geographic context

**Works now:** Spherical coverage, water topology, shore distance, exposure, verified exports; a
background in the Geology step.

**Limits:** The planet does not read it; nothing solves transport over its water graph.

**Owner:** [Context guide](world-context.md), ADR-0073

### Geology

**Works now:** Authored geology recipes, which the planet calibrates as uplift and erodibility.
A version 3 recipe (ADR-0181) also carries sea profiles and drawn ranges, rivers and lakes, the
planet builds the sea profiles (ADR-0182), drawn rivers (ADR-0183), drawn lakes (ADR-0184) and
drawn ranges (ADR-0185). Ranges, river courses and lakes are drawn and edited in the Geology
step, checked against the world as a build checks them, with the limits for the chosen build
size (a river ending in a lake the size skips is not enforced; a range too narrow for the size
is carried); a range is shown as the wandered crest and foot the build shapes for the Generate
step's seed; the Generate step lists the build's river and lake report.

**Limits:** A lake a river ends in drains to the sea by a course the planet picks. Another river
into it is held only above the lake, so it never pulls the lake down, and maps draw only the
part of it the build held; an honoured one's water can still wear the outlet down (Northfeed, 25
m at 200,000 nodes). Which rivers a build size would not enforce is estimated in the editor from
the drawn lines. Regional tiles, levels and windows hold drawn rivers (ADR-0183 revisions),
checked on 80,000-node and 3.2M parents: windows draw every course, and since tiles v40 a tile's
course falls no faster than the planet's and stays above its exit, its banks above it: every
tile crossing of the 80,000-node parent keeps 0.98 or more of its course and every Aethelara
tile 0.99 or more. A window lets a drawn river leave at its own mouth, where the planet's
routing may cross the window's rim elsewhere (`planet-blended-tiles-v45`, [ADR-0129
revision](adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md#revision-2026-12-04-a-drawn-river-leaves-a-window-at-its-own-mouth)).
A tile's course on a low reach can start up to 65.9 m under the planet's course line
([accepted for now](strategy/accepted-for-now.md#5-authored-geography-limits-accepted-by-design)).
Tiles hold closed lakes on volcano flanks far below their ground (open
defect). Sea profiles are edited in the Geology step; its sea-floor preview has no erosion or
rivers, so no delta shelves. A drawn range's crest wanders between its drawn points. A range
drawn beside a plate belt has stretches held down by the belt's rivers (reported), and its
regional crests stand 9–11 % above the planet's at 800,000 nodes (plate belts 1–2 %); regional
maps over a range are not measured on a 3.2M planet.

**Owner:** [Geology](world-geology.md)

### Planet relief (M2)

**Works now:** `map-maker world planet`. Builds up to 3.2M nodes (about 12 km), with uplift and
stream-power erosion. Includes plates, collision belts that keep one height along strike and run
on where the boundary bends (the erosion raises their massifs and cuts their passes), a coastal
range that is one crest in Earth's shape on each leading coast (ADR-0190), old orogens and
minor belts on the sutures of older plates as open arcs (ADR-0154), old orogens as low and broad
as Earth's (ADR-0155), rifts as troughs in broad flanks whose floor steps from side to side,
inside the range of Earth's rifts (ADR-0156), en echelon fold belts, rifts, volcanism, sediment
basins and flood basalts. Ocean floor from plate age with transform faults and trenches. The
floor's depth follows Earth's for its age, and basins behind island arcs and narrow
openings stand on it (ADR-0186). Ocean plateaus are ridge-born provinces of massifs, six
per 123.2 M km² of sea 35 to 140 Myr old and over 500 km from land, Earth's density, laid out
in the frame of the ridge pair and fading out towards the other side of it (ADR-0189,
relief v63). The deep floor is drawn in the frame of the
ridge pair that made its crust: a grain along the flow, fracture zones, an axis whose relief
follows the spreading rate, plains on old floor and clustered seamounts, with a long wave in
place of the depth spread (ADR-0189, relief v58). Margins follow their type and the size of
their land part: passive shelves, slopes and rises of Earth's median lengths (31, 75 and 125 km
against 31, 75 and 131 km), active ones shorter, both falling in Earth's profile shape; a
coastal trench lies on the side the land's plate moves to, with the margin as its inner wall;
where the margins of several lands meet, the shallowest floor stands (ADR-0189, relief
`sphere-mesh-stream-power-v59`). Each enclosed sea basin of 50,000 km² and more is drawn shallow
or left deep by the seed, at Earth's frequency by latitude, unless an authored sea area sets it
(ADR-0189, relief v62). A ridge's two flanks share one pair, one pole and one set of
segments, so fracture zones continue across the axis (ADR-0189, relief v64). Hotspot tracks (an
aseismic ridge, a chain of edifices, a swell, a moat and a head plateau where a plate carried floor
over a plume) are the floor's last step and lift it to no shallower than 300 m (ADR-0189, relief
v65). Continental fragments, slivers of continental crust carried seaward off passive coasts at
Earth's count and area (14), come before the tracks and lift the floor to no shallower than 300 m
(ADR-0189, relief v66). Island arcs, the frontal arc behind an ocean-ocean trench and the
remnant arc past its back-arc basin, come before the fragments and lift the floor to no
shallower than 300 m (ADR-0189, relief v67). The depth for age and the long wave are refitted to
Earth's median by age on the corrected frame's ages (ADR-0189, relief v68). Lakes, and rivers with discharge; lake basins
are scoured only where the ice of a colder age stood, about as many as on the land Earth's ice
left, and interior sags stay open only in dry climates (ADR-0152). Land stands as high as
Earth's without its ice sheets (median about 380 m), on any mesh: rivers erode each edge at its
length on a 12 km mesh (ADR-0140). Steep channels erode as the square of slope, so fast-rising
ranges stand about as steep as Earth's and stop near the snowline (ADR-0141). Basin plains rise
in alluvial fans below their ranges, as Earth's piedmonts do (ADR-0143). Swells rise late and
shields slowly, so about a quarter of the land is nearly flat on 12 km cells, as on Earth
(ADR-0144); the swell stands above half its height on 27 % of every world's land, so its
share no longer follows the seed. Collision highlands, broad high ground of 190 to 1,400 km
behind long convergent belts on the overriding plate, rise at 0.4 mm/yr towards a target of
2 to 4.6 km set by the collision's budget, with the flexural and platform basins and the
plateau term giving way under them (ADR-0191). An authored province changes the planet
forcing only across its own transition (half inside, half outside, measured through land);
land beyond it keeps the procedural forcing exactly, on every mesh. Under a drawn range the generated ranges' soft rock gives way as
their uplift does (ADR-0185). [Relief v70](research/relief/2026-12-15-plains.md) limits plain head
slopes below 300 km² of drainage area to suppress mesh-size artifacts.
Both Earth rebuilds met the texture tolerances. The two Aethelara builds kept
every previous pass. Drainage changed at the terminal node for 6.9% and 7.5%
of land, including nearby outlet shifts.
With `--relief stitched` a planet keeps only the broad heights of this erosion and takes its
shapes from patches of Earth's land, joined where they differ least and drained by valleys
(ADR-0193, [report](research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)). The straight spurs are
gone from the world map. Regional and province maps of such a planet read the same places on
Earth at 5 km and 1 km, with the planet's rivers and lakes laid into that ground (ADR-0194,
[report](research/regional-maps/2026-12-29-regional-levels-read-from-earth.md)); local maps still add their detail by
erosion. Valleys are the wider the more land their
rivers drain (ADR-0195). It is not the default yet: regional maps need a data file of 205 MB
that Git does not carry.

**Limits:** No moving continents (the coastline is authored, with polar land worked in true
distance, smoothed east-west so drawn shapes do not become radial fingers, and touched poles
covered, ADR-0094, ADR-0100); no below-sea-level land basins. Mountain ice fills each 12 km cell
as a slab, about three times Earth's glacier volume on Earth's relief (ADR-0142); steep ground
is gentler than Earth's on 12 km cells (ADR-0144). The v57 sea floor is built and measured at
800,000 and 400,000 nodes only. The v58 to v67 floors were first measured by recombining them on the kept ground of a 3.2M v56
build; relief v62 is built at 3.2M on both seeds, and relief v68 at 3.2M and 800,000 nodes on both
seeds (see the v68 refit below)
([report](research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)): shelf share 5.89 and 4.69 %, far sea at
200–3,000 m 3.34 and 3.54 %, at 5–6 km 31.11 and 31.26 %, all out of their bands, and on the
main build the far-sea area is 264.3 M km² against 275.8 recombined: the volcanism stage's islands
and shallow tops, which the recombined floor (the floor before volcanism) does not hold, account
for all of it. Before the basins' draw (v62) the shelf share was 4.14 %, the
far sea at 200–3,000 m 3.37 % and at 5–6 km 30.84 %. With the draw, over 20 seeds, the shelf
share is 5.43 % at the median (5.01 to 5.80) against a band of 6.18–9.75 %, the far sea at
200–3,000 m 3.57 % (band 7.48–11.20 %) and at 5–6 km 30.74 %: all lie out of their bands, and the median
depth 0–25 km past the shelf edge stands 2 m above its band: Earth carries that shallow sea with
shelf seas, polar shelves and more coast, which the ocean-scale provinces still to come are to
make. Active margins lie 224–409 m too deep beyond the trench's axis.
The v63 plateaus
are measured on the recombined floor of the kept 3.2M ground, not on a 3.2M build
([report](research/sea-and-coast/2026-12-04-ridge-born-plateaus.md)): over 20 seeds 7 or 8 provinces (radius
437 km, top 2,734 m, flank 87 km against Earth's 428 km, 2,900 m and 91 km; the outline
fills 0.73 of its hull against Earth's median 0.54, and top relief is 1,270 m against
1,600 m), FS1 3.62 % at the median (3.58 before) and the largest step at a changed node
131 to 401 m/km. The ridge frame then gave a ridge's two flanks reversed pair numbers
(99.0 % of ridge-boundary edges), so no province kept a conjugate half across its ridge's
axis.

The v64 ridge frame ([report](research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)) takes the
ridge on the lower-numbered plate of each boundary: ridge-boundary edges with one pair
across them rise from 0.6 to 99.6 %, ridge length with two flanks wider than 500 km from
1.9 to 47.4 %, and over 20 seeds ten conjugates are kept, in 7 of the seeds (none on
the world's own seed). No gate changes side (FS1 3.604 to 3.723 % on the own seed, recombined
floor). Depth by age is the one reading that got worse: the median at 120 to 140 Myr is
308 m deeper than Earth's (241 before) and the 10th percentile at 90 to 100 Myr 441 m
shallower (283 before); the depth law's refit is package 4's. The whole floor's largest
step is 882 m/km (617 before), at one axial nodal deep. One of 32 opening boundaries has no
ridge now (two nodes at the edge of the opening threshold). Measured on the recombined
floor, not on a 3.2M build of v64.

The v65 hotspot tracks ([report](research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md)) are laid
on the finished floor, so they make nothing shallower than 200 m (zero on every one of 20
seeds). On the own seed, recombined floor: FS1 3.723 to 4.630 % (still under its band of
7.48 %) and FS2 30.544 to 27.717 %, inside its band, and inside on all 20 seeds; S1 stays
5.794 %. Depth by age: the worst median miss falls from 308 to 195 m, and the 10th
percentile at 90 to 100 Myr is 569 m shallower than Earth's (441 before; package 4's
refit). Ridge crest 1.43 km, a sea plume's chain 1.81 km high and 60.1 km wide at half
crest. The tracks' own steps stay under the bound (at most 157.2 m/km on the own seed, 276.0
over the seeds). An on-ridge plume's bank at the cap looks too smooth by eye, and the
finished look of a tectonic track with the volcanism stage's volcanoes is not verified.
Measured on the recombined floor, not on a 3.2M build of v65.

The v66 continental fragments ([report](research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md))
come after the shallow basins and before the tracks: 14 slivers at Earth's count and area
(1.64 % of the gate's far sea with weight over 0.5 at the median of 21 seeds against Earth's
1.63 %), each standing off any land by half its short axis plus 200 km and lifting floor to no
shallower than 300 m (zero shallower than 200 m on every seed). On the own seed, recombined
floor: FS1 4.630 to 6.330 % (6.021 % at the seeds' median), still under its band of 7.48 %; S1
stays 5.794 %; FS2 and FS3 stay inside their bands. Depth by age: the worst p10 / p50 / p90
miss is 1,072 / 195 / 324 m, and 570 / 201 / 336 m without the fragments' nodes (Earth's
fragments lie in the sea without a sea-floor age, so the second is the like comparison, an
inference); the refit is package 4's. No changed node over the step bound was steepened. The
tops read as nearly flat and the outlines too regular by eye, and two meshes share about
three quarters of the fragments. Measured on the recombined floor, not on a 3.2M build of
v66.

The v67 island arcs ([report](research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)), the last province
of package 3, come after the shallow basins and before the fragments: a frontal arc behind
each ocean-ocean trench, standing where the trench stands (crest 160 km behind the axis, top
1.70 km below the sea, width 110 km at the median over 20 seeds, Earth's about 150, 0.4 to
1.9 and 110), and a remnant arc past a back-arc basin (crest 650 km, top 2.84 km, width 70
km). Arcs lift floor to no shallower than 300 m (zero shallower than 200 m on every seed).
On the own seed, recombined floor: FS1 6.330 to 6.963 % (6.971 % at the seeds' median), still
under its band of 7.48 %; S1 stays 5.794 %; FS2 and FS3 stay inside their bands. The arcs
add 0.63 points of FS1 where Earth's carry 0.56; the share near a trench at 200 to 3,000 m is
9.2 % against Earth's 8.2 %, accepted for now. Depth by age: the worst p10 / p50 / p90 miss is
1,136 / 160 / 321 m (1,072 / 195 / 324 before); the refit is package 4's. No changed node
over the step bound was steepened. Back-arc basins stay a field of their own, so a basin
reads as a rectangle by eye, and the arcs' look with the volcanism stage's islands is not
verified. Measured on the recombined floor, not on a 3.2M build of v67; package 3 is
complete.

The v68 refit and builds ([report](research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)), package 4, complete the sea-floor port. The depth law
and the long wave keep their form and take new constants fitted to Earth's median by age on the
corrected frame (mean signed miss of the median by age band +74.4 to +2.1 m; worst p10 / p50 / p90
miss 1,136 / 160 / 321 m to 947 / 93 / 377 m; bands older than 70 Myr are up to 93 m off, not the
60 m aimed at, because the provinces lift the median unevenly). On the own seed, recombined
floor: FS1 6.963 to 7.120 %, FS2 26.81 to 24.52 %, FS3 39.22 to 42.52 %, S1 5.793 %. Planet
builds of both seeds at 3.2M nodes (8.1 and 7.9 min, 6.74 GiB) and 800,000 nodes exist for v68,
the first since v62 (v63 to v67 were scored on recombined floors only). On the 3.2M builds
FS2 is inside its band on both seeds (25.14 and 26.94 %), no sea gate left its band against v62,
and S1 (5.89 and 4.68 %) and FS1 (6.42 and 6.02 %) stay under theirs, with FS4 and FS5 on seed
1337 13 and 21 m past theirs. S1 is short because the drawn world's coast is shorter than Earth's
(at Earth's coast density 7.94 and 6.32 %), FS1 because Earth carries 2.44 of its 8.53 points on
submerged continental crust and marginal seas; S1 is the drawn map's own and the other three are accepted for now. The drawn land,
rivers and lakes are identical to v62's; only volcanic islands move. Tested directly, the
generator's shelf share on Earth's own coastline is 7.21 % at the median of eight floors (6.52 to
8.32), inside Earth's band, though its shelf stands elsewhere than Earth's. The sea is closed for
now.

Relief v69 ([ADR-0191](adr/0191-collision-highlands-rise-behind-long-collisions.md),
[report](research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md)) adds the collision highlands and
the swell's fixed land share. Highland cores cover 4.67 and 4.45 % of the drawn land at 3.2M
(8 and 5 highlands, beds 1.9 to 3.0 km); they stand where erosion matches their lift, and
most cores with targets above 2.9 km stand 0.9 to 1.6 km under them. Builds of both seeds at
3.2M take 8.3 and 8.1 min and 6.8 GiB, as v68's. The sea-floor gates keep their side of their bands. A level-1 window inside a
highland has bias -1.1 m and RMS 249 m against its parent over 1,355 m of 50 km relief (v68 at
the same place 49 m over 288 m): the tile follows the roughness.

**Owner:** [Planet guide](world-planet.md), ADR-0085, ADR-0094, ADR-0100, ADR-0138, ADR-0140,
ADR-0141, ADR-0144, ADR-0152, ADR-0153, ADR-0156, ADR-0186, ADR-0189, ADR-0191

### Climate (M3)

The [December 13 replays](research/climate-and-water/2026-12-13-flood-ice-and-moisture.md) tested faster
ice albedo smoothing and measured atmospheric moisture drift. Both the ice
integrator and the v14 moisture solver remain unchanged in the application.

**Works now:** Two seasons with winds from land–sea pressure contrasts; rain where air rises, so
monsoons rain where moist westerly or poleward air feeds a summer heat low and subtropical
deserts lie under sinking air (ADR-0176); winter highs weaken storms without stopping them, so
continental interiors keep some winter snow (ADR-0177); in the subtropics air flowing poleward
rises and equatorward air sinks, which wets east coasts (ADR-0178). Continentality, orographic
rain, runoff, land cover and Köppen classes, coupled to erosion weakly, as Earth's channel
steepness hardly follows runoff, so climate passes nearly settle (ADR-0138). Moist low-level air
rises over high ground only about 700 m and flows round the rest, so the wettest ground lies on
lower windward slopes, and boundary currents follow their stretch of coast (ADR-0139). Below the
48 km moisture mesh, windward slopes gain and lees lose rain by the Smith-Barstad linear theory
fitted to twelve Earth ranges (ADR-0125). Ice sheets grown from mass balance by shallow-ice
flow, drawn with refined margins on the atlas and in regional windows (ADR-0093); below the
snowline ice melts as fast with descent as Earth's glaciers, so mountain ice no longer spreads
far below it (ADR-0142).

**Limits:** Annual means only; no ocean model. Subtropical east coasts too dry and west coasts
too wet; summer temperatures do not depend on rain. No ice shelves or sea ice; mountain ice is
drawn as snow and glaciers. Linear orographic rain overshoots round isolated high volcanoes.

**Owner:** [Köppen report](research/climate-and-water/2026-10-08-continentality-and-koppen.md), [ice
report](research/climate-and-water/2026-10-13-ice-sheets.md), [orographic
rain](research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md), [orographic
hotspots](research/climate-and-water/2026-11-12-orographic-hotspots.md), [rain follows rising
air](research/climate-and-water/2026-11-21-rain-follows-rising-air.md), [winter
snow](research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md), [east
coasts](research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md)

### Volcanoes and wonders

**Works now:** Arcs, hotspots, rifts, seamounts, calderas, and opt-in volcanic islands. On land
they have Earth's sizes, high ones only in rough country, so most show only on regional maps
([ADR-0196](adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)); shields
flatten into a lava apron 1.25 basal radii out
([report](research/relief/2026-11-15-benches-shields-and-closed-lakes.md)). Wonders: a titan shield, a shattered
and a giant active volcano, impact craters, a great chasm system with parallel troughs and side
canyons, great cliffs, tepuis, oases and a splitting river, each fresh or aged (ADR-0091),
either opt-in random (the same at every resolution) or placed by hand in their own
`.wonders.json` document, each with its own shape seed and the kind's settings it fixes
(ADR-0098), on the planet's maps, or kept from suggested sites scored by stated hypotheses
(ADR-0099). Wonders are a pass on the planet without them, so changing them reruns only that
pass and keeps regional tiles (ADR-0097).

**Limits:** The map under placed wonders is the planet as last made. Suggestion scores are
hypotheses and may order near-equal sites differently at another mesh resolution. The climate
does not see them. Calderas are perfect circles at 1 km. Crater and chasm floors stay above sea level.

**Owner:** [Volcanism report](research/relief/2026-10-08-volcanism.md)

### Map views

**Works now:** A theme registry with globe, polar and flat projections. Themes: atlas, relief,
climate, topographic, parchment, plates, sea-floor age, basins and geology.
`map-maker world view` (with globe zoom); the app's map view shows any theme in any projection
(ADR-0089). The globe fills the window, turns at about 55 frames a second with the grabbed
ground under the cursor, zooms to 16x and outlines opened and picked regions (ADR-0101); zoomed
in, it shows the opened regional maps over the planet map, the deepest on top (ADR-0103), and
zooms on into them until their pixels fill the screen's (ADR-0104). The cursor reads
the deepest fully visible regional surface on globe and polar views. `map-maker world globe` and
the Explore step save a map as a glTF globe model (`.glb`) that other 3D tools can turn
(ADR-0102), the app's with the opened regional maps (ADR-0111); `map-maker world spin` and the
Explore step save the globe turning once as an animated WebP (ADR-0110). World maps draw rivers
that run dry part of the year dashed once they drain the river threshold, as regional maps do
(ADR-0136).

**Limits:** Parchment symbols and the single trees of local maps stand on world-fixed instance
points (ADR-0169). Political and civilization views need overlays; a generated civilization
exists only as a research prototype
([survey](research/living-world/2026-11-10-vegetation-and-civilization-survey.md)). Globe detail is bounded by the
build width outside opened regions and by their own resolution inside them. Relief is
triangle-linear between planet nodes, so close-ups of Standard builds show facets; cubics and a
twist were measured not to bring it closer to real ground (T22).

**Owner:** ADR-0087, ADR-0101, ADR-0102, ADR-0103, ADR-0104, ADR-0136

### Generated history

**Works now:** `map-maker history build`, `pages`, `find`, `people`, `know`, `export`; history
overlays and a political theme in the app. 3,000 years of the reference world in 27 minutes at
5.6 GB, every century held against the research prototype, repeated and continued to the same
files, its figures within three errors of three reference histories; its pages in eight minutes.
Events set by hand and towns warded against listed harms, each harm judged on its own day; a
player version with a leak check. A campaign (`history campaign`) keeps the day of play and a
forecast the game master can shift or cancel; its pages, search, map and player version stop at
that day. 66 local events (`history cards`, `campaign cards`) are offered to the towns they fit,
told with the residents of the town. What the party is told stands in a journal the game master
writes; the player version keeps it as it was told, with its day, and takes nothing back that an
earlier version gave.

**Limits:** Nothing the party does changes the world yet.
Villages, holders of offices and sites are not built. Open points are in
[TODO](../TODO.md), the packages on the [board](strategy/living-world/work/README.md#board).

**Owner:** [History guide](world-history.md), [report](research/living-world/2026-11-20-the-whole-history.md)

### Regional detail (M6)

**Works now:** `map-maker world region --level 1-3` and app drill-down (world, region, province,
local). Nested levels from fixed blended tiles that do not depend on the window: region (5 km),
province (1 km) and local (200 m). Each level is enriched from the one above, seeded from smooth
parent fields so parent triangles leave no facets. Coasts refined below the drawing's precision
at every level, or only below the detail a refined map already carries (ADR-0090);
`world refine-coast` exports that coast as a source map (ADR-0095). Sharp volcanoes, craters and
chasms; shields flatten into a lava apron. Flood-basalt benches stand where the flows lie flat,
under no snow, and wander off the contours. Lakes fill the regional relief with refined outlines
(ADR-0092); within a parent lake's outline the parent's level holds the water, so windows
whose routing rim cuts a lake's bed draw it alike, and a lake spreads at its own level only, so
none stands in the basin of a lower one (ADR-0092 revisions,
`planet-blended-tiles-v47`); closed lakes are saline water, and playas mottled salt crust, clay and damp mud. Big
rivers fill shallow hollows on their course with sediment and run on; no water leaves a map
where a river comes in. Hollows closed by blending tiles are plains, not lakes: only craters,
chasms, calderas and volcanic dams hold ponds. Sediment-basin plains keep the planet's height at
every level, and big rivers cross them in their channels on one course at every level. Rivers
entering a map carry the drainage of the level above, so big rivers continue through every
level, and meander along their valley on gentle ground. Rivers, lakes and ponds are worked out
on jittered, triangulated cells of a cubed sphere near the map's pixel size, with no preferred
flow directions, and drawn into the map (ADR-0112). Tiles are eroded on the cubed sphere's
world-fixed nodes, with texture and roughness seeded per level, so overlapping tiles carve the
same plains and channels (ADR-0113). Valleys wind below the tile mesh: each level samples its
relief along an area-preserving flow, so rivers no longer run straight between mesh nodes
(ADR-0106). Atlas, relief, topographic and parchment images; every level colours and shades its
slopes scaled to level 1, so nested maps agree in tone (ADR-0105), and every level is as warm as
the planet at its height (ADR-0107). Each level keeps the height of the level above at that
level's spacing, so nested maps draw the same mountains equally high (ADR-0108). Each level
takes the planet's basins, lakes and forcing where its relief holds them, so plain edges and
lake shores stay put between levels (ADR-0106 revision). Hillslopes stand no steeper than 35°
between tile nodes, as landslides hold Earth's fast-rising ranges, so local maps of the steepest
ranges stand at the Annapurna's slopes instead of 49° (ADR-0114). Tiles calibrate there too:
after three whole runs, later runs resume the run before on its drainage network, so local and
province maps agree on their summits (ADR-0115). Colours and hillshade count the slopes of
relief every level resolves in full, so nested maps on mountain flanks agree in tone (ADR-0116).
Display detail adds the relief Earth has about each level's mesh and every coarser one where the
tiles lack it, and slopes are scaled between levels as Earth's steepen (ADR-0122). The relief
warp bends only octaves a level's mesh does not resolve, so province and local maps keep their
tiles' valleys (ADR-0123). After its last calibration run each tile closes what it still misses
of its parent over two valley spacings, so overlapping tiles and nested maps agree in height,
and held basin plains stay at the planet's (ADR-0124). A held plain and the land on its way out
stay at or below the planet's plain, so the plain drains where the planet's does (ADR-0124
revision, `planet-blended-tiles-v43`). Display valleys belong to their level, not to the pixels,
so a map keeps its tone at any pixel size (ADR-0118). Tints, contours and high-altitude rock see
the tiles' height plus display detail about its own mean, so nested maps tint the same ground
alike (ADR-0119). Terrain position's means reach past the window and colours see the whole slope
scaled to level 1, so nested maps colour the same ground alike (ADR-0120). Maps drawn coarser
than a third of their spacing carve valleys on the level's cells too (ADR-0121). Regional maps
take the planet's precipitation, whose rain shadows reach ranges a few tens of kilometres wide
(ADR-0125). They draw lakes below the planet mesh as many as Earth's in the same summer warmth,
relief and wetness, at world-fixed sites dug into their relief, from 1 km² on regions to 0.01
km² on local maps; hollows gather Budyko runoff (ADR-0126). Meandering rivers leave oxbow lakes,
as many per wavelength of channel as Earth's, which dry climates leave as scars (ADR-0127).
Overlapping maps draw a river's meanders and oxbows alike: windows take inherited drainage
counted as the planet counts it, and bends are fixed every half wavelength, varying in length
about as Earth's do (ADR-0128). Inherited rivers do not leave beside their entry: where one
would, the rim there is closed (ADR-0129). Tiles hold open lakes at their level and pass their
rivers on by each lake's outlet: the planet's, with the outflow held below the lake (ADR-0086
revisions, `planet-blended-tiles-v42`). They bring what they gathered beyond the last parent
node outside a map, not that node's own ground, so overlapping maps continue the same branch at
a confluence (ADR-0149). Windows draw each main stem in stretches between confluences, so
overlapping maps draw a confluence's lines alike whichever branch continues (ADR-0112 revision,
`planet-blended-tiles-v41`). Every level weights inherited drainage by runoff, as the planet
eroded, and rivers are drawn with the runoff they gather (ADR-0130). Meandering rivers run 1.5
times their valley, as Earth's do (ADR-0131). Display detail grows with the ground's erosion
rate, most about coarse meshes, and below a 1 km mesh slopes are taken to steepen less on fast
ground, as in basins dated by cosmogenic 10Be (ADR-0132).

**Limits:** Display detail is world-anchored, and rivers, lakes and ponds are worked out on
cells fixed to the sphere, so maps that share a cell size draw the same waters where they
overlap (ADR-0112); maps at another cell size differ as their resolution does. Where two
windows' routing rims cut a confluence's catchment differently, drawn widths still differ by up
to 0.03 pixel and meander wavelengths by up to 0.2 of 0.3 pixel at 160 pixels, because
discharges follow each window's water (ADR-0112 revision). Display valleys are carved on the
same cells, so they branch without grid directions (ADR-0112 revision). Below some lakes'
outlets the tile's own drainage still takes another course: rivers hold 0.88, 0.45 and 1.95 of
the planet's water on three Aethelara lakes and 0.06–0.50 of it further down on four test-parent
lakes (ADR-0086 revision), and four lake-shore nodes beside open lakes whose level lies below
them still fill, up to 13 m above the planet's (ADR-0124 revision). On steep ground of a
3.2M-node planet overlapping province tiles differ by 19–100 m RMS and part at small streams,
rarely at drawn-river size, but finished province windows of the same ground agree within
0.3–1.1 m RMS, with the same courses and no visible blend band ([regional
agreement](research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)). A window draws a river head 1–6 km
further down where its routing reach cuts off part of the head's catchment, and whether a hollow
is a pond or a filled plain follows the parent rivers its reach takes in; lake drawn in one
window only covers 0.84 % of the lake area on shared ground. Province and local drainage networks match
Copernicus DEM ranges in shape ([reference
terrain](research/regional-maps/2026-10-29-fine-level-drainage-against-reference-terrain.md)). Drawn alike at the app's
pixel sizes, the steepest range has 0.88–0.92 of the Annapurna's, Taiwan's and the Southern
Alps' colour slopes on regions, 0.80–0.93 on provinces and 0.93–1.14 on local maps, and shades
like them once its slopes' aspect is averaged out; at an eighth of the spacing, where Earth
steepens and the maps barely do, regions and provinces had three quarters. Region maps of the
fastest ranges draw 0.6 of the relief Earth's fast basins have about a 5 km mesh ([province
slopes](research/regional-maps/2026-11-09-province-slopes-against-earth.md), [erosion
rate](research/regional-maps/2026-11-11-relief-by-erosion-rate.md), [region
relief](research/regional-maps/2026-11-11-region-relief-about-its-mesh.md), [Earth's slopes and
rock](research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md)). Above the treeline the atlas shows
rock from gentle slopes on, as WorldCover shows on Earth's wet alpine ground; below it only the
steepest ground is bare (ADR-0133). Maps draw rivers by the water they gather, a tenth as large
per level (2,000, 200 and 20 km² of land at the mean runoff), so dry ground shows few rivers and
wet ground many, as on Earth (HydroRIVERS), and finer maps draw streams ([rivers by
runoff](research/maps-and-app/2026-11-11-rivers-by-runoff.md)); rivers that run dry part of the year, as Earth's of
their size and runoff do (GIRES), are drawn dashed (ADR-0135, [intermittent
rivers](research/maps-and-app/2026-11-12-intermittent-rivers-and-valleys-by-climate.md)), and every level counts a
river's water by the planet's mean runoff (ADR-0136) of the climate the maps show (ADR-0137).
Display detail is gradient noise on lattices turned for each octave, so maps near the equator
and the poles draw no square blocks along north-south and east-west lines ([lattice
blocks](research/regional-maps/2026-11-11-lattice-blocks-in-display-detail.md)).

**Owner:** ADR-0086, ADR-0088, ADR-0090, ADR-0092, ADR-0105, ADR-0106, ADR-0107, ADR-0108,
ADR-0112, ADR-0113, ADR-0114, ADR-0115, ADR-0116, ADR-0122, ADR-0123, ADR-0124, ADR-0125,
ADR-0126, ADR-0127, ADR-0128, ADR-0129, ADR-0130, ADR-0131, ADR-0132, ADR-0133, ADR-0134,
ADR-0135, ADR-0136, ADR-0137, ADR-0149, [planet guide](world-planet.md)

### Planet scorecard

**Works now:** `python -m benchmarks.planet.scorecard` scores a 3.2M build against Earth gate by
gate: relief and sea gates, with the owner's classes (ADR-0180).

**Limits:** The v56 builds fail high ground and the far sea on both seeds. Relief v57 (ADR-0186)
fails the far sea only near the margin at 800,000 nodes (FS5 on both seeds, FS6 on seed 1337);
no 3.2M build of v57 exists, so its gates are an indication only. Water, climate and regional
gates are not scored yet. Relief v61 (ADR-0190) moves every high-ground figure at 200,000 nodes toward
Earth or holds it on two seeds, except R7 and R9 on seed 1337; at 800,000 nodes the same figures
move the same way (continuity at 400 km 36.0 → 42.8 and 38.3 → 43.4). Relief v62 is read at 3.2M
on both seeds ([report](research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)): every high-ground figure that
was short is closer and none is worse. Range continuity at 400 km (R11) is 41.5 on main (band from
42.0) and 42.1 on seed 1337 (v56: 36.4 and 38.1); the coastal belt (R10) 17.1 and 16.6 against
12.6 and 12.5, still below its band; land above 1.5 and 2 km (5.3 and 4.8 %, 2.6 and 2.4 %) is
closer and still short. Ranges above 1,500 m stand on 27.5 and 27.1 % of leading coasts against
Earth's 28.4 % on the same measure (a 19-node disc; 800,000-node builds read 37 to 39 % on a
like disc).
Coastal crests stand 2.1 to 2.4 km against Earth's 3.8 km median and the first crest 212 to
225 km inland where it is drawn at 150, both accepted for now. Seed 1337's terminal lake of
800,000 nodes is an open lake of 0.158 M km² at 3.2M. On the v62 builds the sea gates S1 (5.89
and 4.69 %), FS1 (3.34 and 3.54 %) and FS2 (31.11 and 31.26 %) stood out of their bands. The sea
floor's provinces (the basins' default, the ridge-born plateaus, the ridge frame's fix, the
tracks, the fragments and the arcs) and the depth refit are in the product (ADR-0189, last
revisions), and the sea-floor port is complete. On the v68 builds ([report](research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)) S1 is 5.89 and
4.68 %, FS1 6.42 and 6.02 % and FS2 25.14 and 26.94 %: FS2 is inside its band, S1 and FS1
stay under theirs and are accepted for now. The sea is closed for now.
On the relief v69 builds ([report](research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md#8-relief-v69s-gate))
every high-ground gate is inside its band on both seeds (v68 failed four and five of them):
land above 1 km 20.33 and 17.83 % (Earth 19.9), above 1.5 km 9.31 and 9.51 % (9.48), above
2 km 5.59 and 5.95 % (5.67), broad high ground (R9) 7.81 and 4.85 % (7.99, floor 4.81), range
continuity at 400 km (R11) 42.6 and 43.1 (50.8, floor 42.0) and the broad high interior (M6)
3.23 and 4.18 % (4.64). Slope p90 (R5) and rough land (R7) stand near their ceilings on seed
1337 (0.0269 against 0.0274, 43.3 against 44.3). On Earth's own land at 3.6M one ground of
two passes them all; the other stays under R2 and R9 (its swell stands lower on the fine mesh,
its one mature highland lies under the generator's ice). Still open: steep ground (R6 0.0386
and 0.0380, Earth 0.0448), rough lowland (R8 14.09 and 14.92, Earth 11.0) and the coastal belt
(R10 17.07 and 15.37, Earth 22.0); highland cores at high latitude under the generator's own
ice, which no gate counts; and the two tells of the owner's blind quiz, which the gates do
not score: thin high strips (2,000 and 2,226 km per 10 M km² of land above 1.5 km with
length over width above 15, Earth 476) and missing grain (direction coherence of valleys
0.227 and 0.224, Earth 0.327).
The order of work on the open gates is the plan's [missing
mechanisms](strategy/README.md#now-the-gates-missing-mechanisms).

**Owner:** [Scorecard report](research/relief/2026-11-25-planet-scorecard.md), [accepted for
now](strategy/accepted-for-now.md), [outside view](research/reviews/2026-12-03-outside-view-on-geography.md),
[the coastal crest in the product](research/relief/2026-12-04-the-coastal-crest-in-the-product.md),
[strips, grain and the collision highlands](research/relief/2026-12-11-eye-tells-strips-grain-and-highlands.md),
[relief v62 at 3.2M nodes](research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md),
[ridge-born plateaus](research/sea-and-coast/2026-12-04-ridge-born-plateaus.md),
[sea-floor fabric ceiling](research/sea-and-coast/2026-12-03-sea-floor-fabric-ceiling.md), [sea floor in the plate
frame](research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md), [sea floor by
age](research/sea-and-coast/2026-11-26-sea-floor-by-age.md)

### Desktop app

**Works now:** World workspace in six guided steps (Source map, Planet, Geology, Generate,
Wonders, Explore) with explained fields and defaults, geology and wonders edited in place and
following world edits, province outlines edited by dragging, adding and deleting corners on the
map, the ocean default and sea parts edited in the Geology step with a background sea-floor
preview, river courses drawn and edited there with their limits for the chosen build size and
the build's river report in the Generate step, wonders applied without eroding again, planet
maps drawn when first shown, and a secondary tool (geographic context); layers, hover, export,
zoom and globe views (ADR-0096). A completed planet build opens again with its world, maps,
regional zoom and history, without generating it.

**Limits:** No side-by-side comparison of planets yet (M4).

**Owner:** [README](../README.md), [planet guide](world-planet.md)

## Research references, not adopted

- **Groundwater and canyon processes.** A literature and API review only. No
  coupled model has been measured.
