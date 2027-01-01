# Whole-planet relief, climate and land cover (experimental)

`map-maker world planet` turns a saved world (`.world.json`) into a whole-planet
map. It produces:
- relief made by uplift and river erosion;
- an ocean floor;
- a provisional climate (temperature, rain, runoff);
- land cover derived from the climate and terrain;
- lakes, both open and closed basins;
- river lines.

The planet keeps your coastline, except near the poles (see below); zoomed maps
only add detail finer than you drew it. An optional geology recipe (`.geology.json`)
says where mountains, plateaus, old worn ranges and basins should be. The
generator honours those elevations approximately and lets erosion shape every
valley and divide. The recipe's sea profiles say where the sea is a shelf sea, a
basin or a plateau, how wide shelves are and how deep the floor lies; each area's
median depth meets its target (see [Seas](world-geology.md#seas)).

**Near the poles** a flat world drawing breaks down, so the planet works polar land
in true distance ([ADR-0094](adr/0094-planet-polar-land-in-true-distance.md),
[ADR-0100](adr/0100-smooth-polar-land-east-west.md)):
- A drawing unit east-west shrinks toward a pole, so shapes that look ordinary on
  the flat map would become thin radial fingers. Poleward of 55°, land is
  smoothed east-west only, more strongly nearer the pole (up to 4 drawing units
  across at the pole). The coast keeps its north-south place and follows the
  average of fingers and fjords; where smoothing barely moves it, it stays as
  drawn.
- Land and water narrower than half a drawing unit are then removed, so traced
  stair-steps do not become radial streaks. Tiny islets stay.
- Land drawn down to the map's top or bottom edge along only part of its width
  would meet the pole as a wedge. The planet covers that pole with land about 4°
  across, with a natural coast, so an ice sheet can dome over it. The build's
  manifest reports the added area under `metrics.pole_cover`.

Your drawing and the world's Source view are unchanged.

This is experimental: its acceptance against Earth is still open. See [ADR-0085](adr/0085-generate-planet-relief-on-a-sphere-mesh.md) and the
evidence for [relief](research/relief/2026-10-06-whole-planet-erosion-relief.md) and
[climate](research/climate-and-water/2026-10-06-planet-climate-v0.md).

A completed planet build can carry a generated history of peoples, towns and
kingdoms, built from the command line with `map-maker history`; see the
[history guide](world-history.md).

## In the desktop app

Open or import a world in the **World** tab and work through its steps down the
left (Source map, Planet, Geology, Generate, Wonders, Explore; see the
[world guide](terrain-worlds.md#the-steps)). The map is on the right.

1. **Open the Generate step and choose the detail.** Each choice says how far
   apart the mesh points are and roughly how long it takes on a desktop:
   - Quick: 50k points, about 100 km apart; under a minute.
   - Standard (the default): 200k points, about 50 km; a minute or two.
   - Detailed: 800k points, about 25 km; a few minutes.
   - Fine: 3.2M points, about 12 km; ten minutes or more.
2. **Set the variation and features.**
   - The **Seed** picks one of many planets for the same world; **New seed** draws
     a random one. The same seed and inputs always give the same planet.
   - Keep **Climate, rivers, lakes and ice** on for the atlas, climate zone,
     land-cover, parchment, rainfall and temperature maps.
   - **Volcanic islands** and the [wonders](wonders.md) are optional. Wonders
     are added to the finished planet: placing or changing them later in the
     **Wonders** step, or generating again with only the wonders changed, does not
     erode the planet again.
   - The **Geology** line says what the planet uses: the recipe in the Geology
     step, saved or not, or automatic mountain ranges when there is none.
3. **Click Generate planet.** The status bar under the map shows progress.
   **Cancel** stops at the next checkpoint without installing a result. The app
   stays responsive while it works. When it finishes, the **Explore** step opens
   with a summary of the planet.
4. **Choose what the map shows** with the bar above it:
   - **Source · Context · Planet** picks the data.
   - The list beside it picks the map: every theme the planet has, such as
     atlas, relief, climate zones, land cover, topographic, parchment, plates, sea-floor age,
     drainage basins and geology. The map shown when the planet is ready (the
     one you last looked at, else the first in the list) is drawn with it. Any
     other is drawn in the background the first time you choose it, while the
     map says **Drawing this map…**, and is then kept. Maps are 2,048 pixels
     wide, or 4,096 for Detailed and Fine planets, whose finer mesh would blur at
     2,048; they then take about three times as long to draw.
   - The projection list picks **Flat world**, **Globe**, **North polar** or
     **South polar**. **Grid** draws latitude and longitude every 30°.

   On a flat map, drag to pan, use the wheel to zoom and press F to fit. On a globe:
   - drag to turn it: the ground you grab follows the cursor, with north kept up;
   - flick it to set it spinning; it slows to a stop, and a click stops it;
   - use the wheel to zoom towards the cursor, up to 16 times, or further over an
     opened regional map ([below](#zoom-into-regional-province-and-local-detail)),
     or + and - to zoom about the centre;
   - use the arrow keys to turn it;
   - press F to see the whole globe again.

   On a polar view, drag to turn it about the pole and use the wheel to show more
   or less of it. The globe fills the window and stays sharp while it turns
   ([ADR-0101](adr/0101-interactive-globe-views.md)). Opened regions are outlined
   on it, and zooming in over one shows its regional map
   ([below](#zoom-into-regional-province-and-local-detail)). A scale bar gives the
   distance at the centre of the view. Below the map:
   - the legend explains the current map;
   - **Under the cursor** reads out the ground height, lake, river discharge,
     temperature, rainfall, Köppen zone and any volcano.
5. **Save image…** above the map (or **Save the shown map as an image…** in
   Explore) writes what is shown as a PNG: a flat planet map at its full width, or
   the current globe or polar view as the window frames it, its shorter side
   2,048 px.
6. **Save the shown map as a 3D globe…** in Explore writes the whole-planet map
   you are looking at as a globe model (`.glb`) that 3D viewers, Blender and game
   engines can turn. See [Globe models](#globe-models).
7. **Save the shown globe spinning…** in Explore writes the globe or polar view
   you are looking at, turning once, as an animated WebP image that web pages and
   chats play. See [Spinning globes](#spinning-globes).
8. **Click Export planet build…** in Explore to write the same build folder as the
   command line.

Editing the world's frame or assignments discards the generated planet and returns to
the Generate step, so a stale planet is never shown as current. The names of the world
and its continents shape nothing: a new name keeps the planet, and an export carries the
names of that moment. Closing the app, or opening another world, asks first when the
generated planet is in no build yet.

### Open a planet build again

**Open planet…** at the top (or `map-maker terrain gui --planet FOLDER`) opens a
completed build with its world, without generating anything: its maps in every
projection, the readout, the zoom into regions and any history built on it. The map
pictures in the build are shown as they are when they are at least as wide as the app
draws them; other maps are drawn when chosen. At 3.2 million nodes opening takes about
40 seconds and 4 GiB, and drawing a map the build does not hold another 40 seconds and
about 8 GiB in all. Regional tiles are shared with the command line's (`FOLDER.tiles`).

A build does not keep the ground that wonders are added to, so changing the wonders of an
opened planet, asking for suggestions or exporting it again needs a new generation. A
geology recipe and placed wonders used by the build lie in its folder as
`input.geology.json` and `input.wonders.json`; open them in their steps first. The plates
and the sea floor's age are worked out again from the seed, so a build of an older relief
version offers those two maps only when it holds their pictures.

### Zoom into regional, province and local detail

With a planet shown, click **Zoom to region** above the map, or **Pick a region
on the map** in Explore:
1. Choose a radius, or keep **Auto**. Auto takes about half the visible width,
   from 150 to 1,200 km.
2. Click the map, flat, globe or polar. A circle shows the area before you click;
   Esc cancels.

Regional, province and local maps of a planet built with drawn rivers follow those
rivers as the planet does: each level holds them as the lowest line of their valley,
and the map draws them whatever its river threshold, dashed where they run dry
([rivers](world-geology.md#rivers)). A drawn lake is one of the planet's lakes, water
at its level on every map, and a river through it is held on both sides
([lakes](world-geology.md#lakes)).

The region opens in the same view, at about 5 km detail: ridges, valley networks,
altitude zones and rivers. From a region, **Zoom to province** builds 1 km detail
(30–300 km radius); from a province, **Zoom to local** builds 200 m detail
(6–60 km radius). Each level is enriched from the one above
([ADR-0088](adr/0088-nested-regional-detail-levels.md)), in overlapping pieces
eroded on points fixed to the planet, so neighbouring pieces carve the same valleys
([ADR-0113](adr/0113-regional-tiles-on-world-fixed-nodes.md)). Hillslopes stand no
steeper than about 35°, as landslides keep Earth's fast-rising ranges, so local maps
of the steepest mountains are about as steep as the Himalaya
([ADR-0114](adr/0114-regional-hillslopes-at-a-threshold-slope.md)). A river entering a map
from beyond its edge brings the drainage of the level above, so big rivers
continue through every level; it brings what it gathered beyond the edge
([ADR-0149](adr/0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md)).
Rivers are drawn in stretches between confluences, so overlapping maps draw a
confluence alike even where their edges give its branches different water
([ADR-0112](adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)).
Rivers are drawn at least
as wide as their channel, about 4.8 √Q metres for a discharge of Q m³/s, so a large
river widens as you zoom in. A river's discharge is the runoff its basin gathers,
so rivers from wet basins are drawn wider than rivers of the same area in dry ones
([ADR-0130](adr/0130-weight-inherited-drainage-by-runoff.md)). A map draws the rivers
that gather as much water as 2,000 km² of land at the mean runoff on a region, 200 km²
on a province and 20 km² on a local map, so dry ground shows few rivers, wet ground
many, and finer maps smaller streams; the atlas hides streams under perennial snow
and glaciers ([ADR-0134](adr/0134-maps-draw-rivers-by-the-water-they-gather.md)).
Rivers whose basin runs off too little to flow all year, as Earth's rivers of their
size do, are drawn dashed and fainter once they drain the level's threshold area, so
dry ground shows its washes
([ADR-0135](adr/0135-intermittent-rivers-are-drawn-dashed.md)); the world maps draw
theirs alike, and every level counts a river's water by the planet's mean runoff
([ADR-0136](adr/0136-world-maps-draw-intermittent-rivers.md)). Rivers carry the water
of the climate the maps show, though the relief was eroded under the climate of an
earlier pass ([ADR-0137](adr/0137-maps-draw-rivers-by-the-present-climate.md)). Rivers narrower than a pixel keep a thin line that
thickens with their discharge, whatever else the map shows. On gentle ground big
rivers meander along their valley, with bends about eleven channel widths apart
on average and varying in length as Earth's do, running about 1.5 times the
length of their valley as Earth's meandering rivers do
([ADR-0131](adr/0131-meanders-as-sinuous-as-earths.md)), and leave oxbow lakes on their
floodplain, about one for every five meander wavelengths of channel, fewer where
the climate is dry ([ADR-0127](adr/0127-oxbow-lakes-beside-meandering-rivers.md)).
Bends and oxbows belong to the place, so overlapping maps draw them alike
([ADR-0128](adr/0128-meanders-that-agree-between-overlapping-windows.md)).
Rivers, lakes and ponds are worked out on cells fixed to the planet near the map's
pixel size, then drawn into the map
([ADR-0112](adr/0112-regional-waters-on-sphere-cells.md)), so two overlapping maps at
the same scale draw the same rivers and bends.
- The path above the map (**World / Region … / Province …**) returns to any larger
  map. Each larger map outlines the smaller ones opened from it.
- Back on the world's globe or polar view, opened regions lie over the planet map
  wherever they have been drawn in the map shown. Zoom in over one and its
  regional map replaces the magnified planet map, fading into it over the outer
  4 per cent of its radius; a province or local window shows over its region
  in turn, and their outlines give way to the maps. Regional maps fade in where
  the planet map starts to be magnified, between about 1x and 4x zoom depending
  on the window and the planet's detail
  ([ADR-0103](adr/0103-regional-detail-on-the-globe.md)). A region drawn in
  another map adds nothing until you show this map in it. Saved globe images and
  globe models include regional maps.
- Hover over a fully visible regional map on the globe or a polar view to inspect
  its elevation and lake mask. The readout names the deepest map drawn there
  for the selected theme. In the faded rim it falls back to the underlying map.
  Where the view is too coarse for full regional detail, it uses the planet.
  Regional maps with pixels smaller than 1 km show offsets in metres and
  coordinates to four decimal places, both here and in the flat view.
- Over an opened regional map the globe zooms past 16x, until the deepest map
  under the cursor shows one of its pixels per screen pixel: in a 1,000-pixel-tall
  view of a 6,000 km world, about 37x for a 150 km province and 190x for a 30 km
  local window. Beside the maps it stops at 16x. A view turned away from a map
  keeps its zoom until you zoom out
  ([ADR-0104](adr/0104-zoom-the-globe-into-regional-maps.md)).
- Choose **Planet atlas**, **Planet relief**, **Planet land cover**, **Planet
  topographic** or **Planet parchment**. Each renders in the background and is kept. The topographic view
  stretches its tints over the window's own height range and draws contours at
  true heights.
- Coasts gain detail as you zoom. Regional, province and local maps smooth it at the precision you drew it, then
  add bays, headlands, coves and islets at every finer scale. Each deeper level
  only adds smaller detail, so a coast keeps its shape as you zoom in. The coast
  can move by up to about one drawing unit from your line, which is 13 km on an
  Earth-size world drawn 2,880 units wide
  ([ADR-0090](adr/0090-regional-coast-detail-below-drawing-precision.md)). If
  your map already carries that detail, for example one exported from a planet's
  refined coast, enter the finest detail it carries as **Coast detail already
  drawn** in the Planet step: zoomed maps then keep its coast unsmoothed and add
  only finer detail. `map-maker world refine-coast` makes such a map: see
  [The refined coast as a source map](#the-refined-coast-as-a-source-map).
- Volcanoes, impact craters and chasms are drawn sharply, chasm outlines down to
  the map's own scale. Ordinary volcanoes on land are elongated, lobed and cut by
  valleys. Shield volcanoes flatten into an apron of lava flows around their base. Flood-basalt plateaus weather into stepped benches where
  their flows lie flat, but not where a rising belt has folded them or snow and
  glaciers bury them, and the benches wander rather than trace the contours.
  Closed hollows deeper than 10 m (crater troughs, chasm floors, calderas) fill
  with lakes where it is wet. Where it is dry, a playa lies only in the lowest
  part: white salt crust in its middle, clay pan and damp mud towards its shore.
  A hollow whose catchment brings more water than its area evaporates overflows,
  so its river runs on. A river whose sediment would fill a hollow within about
  10,000 years crosses it on a plain. Hollows left
  where overlapping detail tiles drain a plain through valleys a few kilometres
  apart are plains too, never lakes. No water leaves a map where a river comes
  in, so a river fills the hollow it enters and spills onward.
- Planet lakes fill the zoomed relief up to their level, so shores follow its
  hills and valleys, including a crater's sharp trough. Their outlines also gain
  detail below the planet's mesh spacing, as coasts do. The world map draws the
  same outlines down to its own pixel size, so zooming in only adds smaller bays
  and points, though a shore can move a few kilometres. Rivers and closed hollows in a
  lake's basin drain into it, so no ring of playa or ponds lines its shore, and
  an open lake drains out over its basin's lowest pass
  ([ADR-0092](adr/0092-regional-lakes-fill-the-regional-relief.md)). Within the
  planet's outline of a lake, water stands at its level wherever the zoomed relief
  lies below it, so every map of that ground draws the same lake, however far the map
  routes its water; beyond the outline it stands only in a basin that holds it, and a
  salt lake's basin holds water up to that lake's level only. The regional
  relief puts that pass where the planet's lake drains, usually within 4 km, and its
  river on to where the planet's goes
  ([ADR-0086](adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet)).
- Where a sediment plain meets mountains, its edge gains detail as you zoom: the
  plain runs up valleys and spurs of the range reach out into it. Each deeper
  level only adds smaller bends, so the front keeps its course, usually within
  3 km of where the planet puts it and rarely more than 8 km.
- Sediment plains keep the planet's height at every level, with the fans below
  their ranges and the gentle fall towards their outlet that the planet gives them.
  A plain drains where the planet's does: no ground on its way out rises to dam it. Big rivers cross them in
  channels about as deep as their banks are high (about 5 m for a river draining
  160,000 km²), instead of cutting valleys into them. A big river takes the same
  course across a plain at every level, on average within about 2 km of where
  the region draws it.
- Valleys and rivers wind below the detail mesh. Each level's relief bends in
  an area-preserving flow, so a valley that the mesh holds as a straight line
  between its points winds instead, and rivers follow it. Heights and basins stay
  as the tiles made them. Each deeper level only adds smaller bends, so rivers
  keep their course: they move about 1.5 km on average and rarely more than 6 km
  ([ADR-0106](adr/0106-wind-regional-valleys-below-the-tile-mesh.md)).
- A scale bar shows distance. Hovering shows the place, the offset from the centre
  and the height.
- **Export region…** writes a local-projection GeoTIFF, previews and a manifest.

Every level is built from fixed, cached tiles. Zooming the same place again is
quick and gives identical values, whichever window you choose. Deeper levels
first build the coarser tiles they need, so a first province or local zoom takes
a few minutes.

### Views of a saved build

A saved build can be viewed the same way from the command line:

```powershell
map-maker world view my-planet --theme atlas --projection globe --lon 40 --lat 20 --graticule --output globe.png
map-maker world view my-planet --theme topographic --lon 40 --lat 35 --zoom 3 --output close.png
map-maker world view my-planet --theme koppen --projection north-polar --limit 30 --output arctic.png
```

`--theme` is a build image's name without `.png`: `atlas`, `relief`, `koppen`,
`cover` (land-cover classes), `volcanoes`, `precipitation`, `temperature`, and the thematic maps `plates`
(tectonic plates, boundary types and motion), `seafloor` (ocean-crust age),
`basins` (drainage basins) and `geology` (geological provinces), and `topographic`
(hypsometric tints with contours every 500 m on a 4,096-5,760 px world, every
fifth bold, and isobaths). A polar view's `--lon` is the
meridian below (north) or above (south) the pole, and `--limit` is the latitude
at its edge (0 = the equator). A globe's `--zoom` enlarges it from 1 (the whole
globe) to 16; views show the planet map alone, without regional maps. `--pixels`
sets the height and `--width` the width, for example `--pixels 1080 --width 1920`
for a wallpaper; globe and polar views fit the shorter side. Views are
deterministic and never overwrite a file
([ADR-0087](adr/0087-map-themes-and-projections.md),
[ADR-0101](adr/0101-interactive-globe-views.md)).

### Globe models

A globe model shows a planet map on a sphere in any 3D viewer, without Map
Maker. It is a glTF 2.0 binary file (`.glb`), the open standard for 3D scenes, so
Blender, game engines and browser glTF viewers can open it
([ADR-0102](adr/0102-globe-models-in-gltf.md)):

```powershell
map-maker world globe my-planet --theme atlas --output atlas.glb
```

- `--theme` is a build image's name, as for `world view`. The file must not exist.
- The model is a smooth desk globe one metre in radius, with north up and your
  map's central meridian facing the viewer. Its `extras` record the map, the
  planet's true radius and the build it came from.
- Between 60° N and 60° S the globe shows the map itself, unchanged, so it is as
  sharp as the build image (4,096 pixels wide by default). The app's **Save the
  shown map as a 3D globe…** embeds the map it has drawn, 2,048 pixels wide, or
  4,096 for Detailed and Fine planets.
- Poleward of 60° it shows two polar images drawn from the map, as sharp as the
  rest. A map stretched over the whole sphere would show radial streaks around
  the poles in viewers such as three.js.
- The app's model also carries the regional maps you opened in the map you save,
  at their own detail, fading into the map around them as on the app's globe; a
  province lies over its region. `world globe` shows the planet map alone,
  because builds hold no regional maps
  ([ADR-0111](adr/0111-regional-maps-in-globe-models.md)).
- Viewers that support glTF's unlit materials show the map's own shading; others
  light the globe as a matte ball.

### Spinning globes

A spinning globe is an animated WebP image of the globe turning once, eastward as
planets do, so the ground moves from left to right. Web browsers and most chat
and document tools play it, in full colour, looping without a jump
([ADR-0110](adr/0110-spinning-globes-as-animated-webp.md)):

```powershell
map-maker world spin my-planet --theme atlas --lat 20 --output atlas.webp
map-maker world spin my-planet --projection north-polar --limit 30 --seconds 10 --output arctic.webp
```

- It takes `world view`'s options for a globe or a polar view; `--lon` is where
  the turn starts. A polar view turns about its pole.
- `--frames` (120 by default, 3° each) and `--seconds` (6) set how smooth and how
  fast it turns. `--pixels` is 720 by default. A 720-pixel turn of a 4,096-pixel
  atlas is about 4 MB.
- The file must not exist. The same build and options always give the same file.
- The app's **Save the shown globe spinning…** turns the view as shown, its middle
  720-pixel square, with any regional maps it shows.

## Run it from the command line

```powershell
map-maker world planet my-world.world.json --output my-planet
map-maker world planet my-world.world.json --geology my-world.geology.json --output my-planet-geo
map-maker world planet my-world.world.json --wonders my-world.wonders.json --random-wonders crater,tepui --output my-planet-wonders
```

The output folder must not exist. Progress is printed. A cancelled or failed run
leaves no `manifest.json`, so it never looks complete.

| Option | Default | Meaning |
|---|---:|---|
| `--nodes` | 200,000 | Sphere mesh size. On an Earth-size world, 200,000 nodes are about 50 km apart, 800,000 about 25 km and 3,200,000 about 12 km. Use 3,200,000 for a final map: coarser meshes cannot resolve Earth-scale ranges and valleys and are previews, though they stand about as high. |
| `--geology` | none | A geology recipe for this exact world. Without one, ranges and margins are placed procedurally. Rivers, lakes and ranges drawn in it become rivers, lakes and ranges of the planet, and the build prints a line for each ([rivers](world-geology.md#rivers), [lakes](world-geology.md#lakes), [ranges](world-geology.md#ranges)). |
| `--calibrate` | 3 | How many times each geology region's uplift is corrected towards its target elevation. |
| `--climate-passes` | 1 | Climate → erosion couplings. 0 skips climate and land cover. |
| `--range-runs` | 4 | Extra relief runs on the final mesh that bring drawn ranges' crests to their drawn heights, each resumed at 70 % of the history (about half a run each). Only with ranges in `--geology`; 0 for a quick draft, which leaves a range about 35–60 % above its heights. See [ranges](world-geology.md#ranges). |
| `--wonders` | none | A `.wonders.json` file of wonders placed by hand for this exact world, from the Wonders step. See the [wonder guide](wonders.md). |
| `--random-wonders` | none | Wonder kinds placed at random: a comma-separated list such as `titan,chasm`, or `all`. Placed wonders replace random ones of their kind. Also checkboxes under Wonders in the Generate step. |
| `--wonder-age` | 0 | Erode the wonders for this many million years (0 keeps them fresh); placed wonders may set their own. See the [wonder guide](wonders.md#age). Also **Age** under Wonders in the Generate step. |
| `--volcanic-islands` | off | Let young volcanoes at sea rise as islands: hotspot chains of shield islands and island arcs behind ocean trenches. **Adds land beyond your coastline.** Also a checkbox in the Generate step. |
| `--relief` | eroded | Where the shapes within the broad heights come from: `eroded`, the erosion itself, or `stitched`, patches of Earth's land over the same broad heights ([below](#how-it-works-briefly), ADR-0193). Stitched ranges and plains look like Earth's, and regional maps read the same places on Earth finer. They need [one file of Earth's relief](#earths-relief-for-regional-maps) that Git does not carry. |
| `--erodibility` | 2.9e-6 | Lower values give higher overall relief. Geology targets are re-calibrated either way. |
| `--process-km2` | 40 | Drainage area added to every node. Below a mesh cell, headwaters stand as steep as Earth's on 12 km cells; larger values make them gentler and lower the ranges. |
| `--duration-myr` | 30 | Simulated history length. |
| `--seed` | 20261006 | Master seed. Mesh, forcing and initial noise each use a named stage seed. |
| `--width` | 4,096 | Width of the GeoTIFF and images. Height follows your SVG frame's aspect. |
| `--maps` | all | The map images to write beside `relief.png`: a comma-separated list of theme names, as for `world view`, or `all`. `--maps relief` is the quick build for iteration (see [Outputs](#outputs)). |
| `--river-km2` | 25,000 | River size threshold, as a catchment area at the planet's mean runoff. Rivers are selected by discharge, so dry regions show fewer; rivers draining that area whose basin runs off too little to flow all year are drawn dashed ([ADR-0136](adr/0136-world-maps-draw-intermittent-rivers.md)). |
| `--allow-low-memory` | off | Build even when less memory is available than the [memory check](#run-it-from-the-command-line) expects the build to need. |
| `--reuse-ground` | off | Start from the ground an earlier build with this option kept, and keep this build's ground (see [Outputs](#outputs)). |

Typical times with geology, the default single climate pass and 4,096 px maps, on half
of an 8-core, 16-thread desktop
([measurements](research/engineering/2026-12-02-planet-build-memory.md)):

| Run | Time | Peak memory |
|---|---:|---:|
| 200k nodes | 2.2 min | 5.7 GiB |
| 800k nodes | 3.3 min | 6.2 GiB |
| 1.6M nodes | 4.6 min | 7.0 GiB |
| 3.2M nodes | 7.7 min with `--maps relief` | 8.4 GiB (6.75 with `--maps relief`) |

About a minute of each is drawing and saving the maps, whatever the mesh size. The 3.2M
row with `--maps relief` is measured on relief v62
([report](research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)); the relief v68 builds took 8.1
and 7.9 min at 6.74 GiB for the two seeds measured
([report](research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).

**Memory check.** Before it starts, a planet or regional build estimates its peak memory
and refuses when the machine has less available, saying what it needs, what is free and
what to do. Add `--allow-low-memory` (both commands) to go ahead anyway; the app asks
with a "Build anyway" dialog. The desktop app checks free memory again before
exporting a planet. The 4,096 px export can require more space than the preview.
The export check budgets the base and raster workspace (about 6.6 GiB including
the safety margin) since the mesh is already loaded. Cancelling leaves the
destination untouched. When the available memory cannot be read, the check is
skipped. The estimate
([`build_memory.py`](../src/map_maker/terrain/application/build_memory.py)) is fitted to
the peak memory measured with the `four-shores` example and its geology (every map,
4,096 px unless noted):

| Planet nodes | 50k | 200k | 800k | 1.6M | 3.2M |
|---|---:|---:|---:|---:|---:|
| Peak memory | 5.5 GiB (1.9 with 2,048 px maps) | 5.7 GiB (2.0) | 6.2 GiB | 7.0 GiB | 8.4 GiB |

Map width matters as much as the mesh, because the maps are drawn at that width: peak
memory is about 0.6 GiB plus 0.3 GiB per megapixel of map, plus 0.9 GiB per million
nodes. With `--maps relief` it is about 0.2 GiB per megapixel (3.7 GiB at 200k nodes, 4.4
at 800k, 6.75 at 3.2M, at 4,096 px); any other choice of maps is estimated as every map.
Narrow maps do not take a large build below the memory its mesh needs (about 6 GiB at
3.2M). The estimate follows `--width` and `--maps`, adds 20% and comes, at 3.2M nodes with
4,096 px maps, to about 10 GiB with every map and 8 GiB with the relief only. A recipe
with drawn ranges, rivers and lakes was not measured.
A level-1 regional window peaks at 2.1-2.4 GiB on a 200k planet and at 4.0 GiB on a
3.2M one ([measurements](research/regional-maps/2026-12-03-regional-window-memory.md)): about 2.2 GiB
plus 0.5 GiB per million planet nodes plus 0.03 GiB per tile, for blending the window.
Tile processes share one copy of the parent planet; each holds 0.7 GiB plus 0.2 GiB per
million nodes of its own (1.4 GiB at 3.2M), and the estimate is whichever is more,
blending or the processes at work. Left to choose, a window takes as many tile processes
as the available memory has room for, so with little free it is slower, not refused.
More than two tile processes and levels 2 and 3 were not measured.

Regional detail for an exported planet:

```powershell
map-maker world region my-planet --lon 61 --lat -39.6 --radius-km 500 --output my-region
```

Tiles are cached in `my-planet.tiles/` beside the build and reused by later regions.
They are made from the planet without wonders, which windows draw on top, so they
are cached under its identity and outlast changes to the wonders.
Go deeper with `--level`. Each level is enriched from the level above it, and
windows at the same level agree wherever they overlap
([ADR-0088](adr/0088-nested-regional-detail-levels.md)).

| Level | Detail | Window radius | Example |
|---|---|---|---|
| 1 region | 5 km | up to 5,000 km | a kingdom, a mountain range |
| 2 province | 1 km | up to 300 km | valleys, a crater, a coast |
| 3 local | 200 m | up to 60 km | a few valleys, a town's surroundings |

```powershell
map-maker world region my-planet --lon 61 --lat -39.6 --radius-km 120 --level 2 --output my-province
```

The first deep window takes a few minutes, because it also generates the coarser
tiles it needs. Later windows nearby reuse the cache.

### Earth's relief for regional maps

Regional and province maps of a planet built with `--relief stitched` are not eroded: they
read the places on Earth that the planet was stitched from at 5 km and 1 km, and lay the
planet's rivers and lakes into that ground
([ADR-0194](adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)). The data are
one file of 205 MB, `src/map_maker/terrain/adapters/earth_ground.tif`, too large for Git.
Without it these maps stop with a message; eroded planets never need it. To make it:

1. Download `ETOPO_2022_v1_30s_N90W180_surface.tif` (1.5 GB, public domain) from
   [NOAA's ETOPO 2022 page](https://www.ncei.noaa.gov/products/etopo-global-relief-model).
2. Make the Earth mesh and run the tool as the head of
   [`relief_library.py`](../benchmarks/planet/relief_library.py) says (1.5 minutes, 3 GiB).
   It writes the library of patches, which must equal the packaged one, and the raster.
3. Copy `earth_ground.tif` to the folder above. The download can go.

A stitched planet built before this was possible does not know its patches: its world map
opens, and regional maps ask you to generate the planet again.

### Improve a planet's coast

In the World tab choose **Improve coast**, select a completed planet directory,
set the strength and choose **Preview**. Cyan marks new sea and orange marks new
land. Changing any setting clears the preview. **Save new SVG** writes the reviewed
map outside the build, and beside it the world and the geology to build it with. You can also preview or save at the command line.

```powershell
map-maker world coast my-planet --strength 1
map-maker world coast my-planet --strength 1 --output detailed.svg
map-maker world planet detailed.world.json --geology detailed.geology.json --output detailed-planet
```

- **0** copies the source SVG unchanged. **1** targets the detail of Earth's coast
  at about 12 km spacing. A 3.2M-node planet resolves more river mouths than a
  coarse build. Above 1, all districts can gain detail. River mouths widen into
  funnel bays up to **2**, and the numbers of islands, headlands and coves double.
- New islands are 150 to 12,000 km², long, and often in chains. Drawn islands count
  towards Earth's number in their size class, and long ones can start a chain. New ones
  touch no drawn land and stay 30 km from the planet's own volcanic islands. A higher
  strength keeps the islands of a lower one.
- Headlands and coves are wide and low, as on Earth: mostly one to seven nodes of the mesh.
  They close no strait and cut no neck of land.
- `--no-inlets` skips drowning river valleys, `--no-headlands` skips headlands and coves,
  and `--no-islands` skips the islands.
  `--no-ice` removes the preference of inlets for formerly glaciated coasts.
  If a build has no former ice mask, the preview reports that weighting is off.
- Length and areas are mesh estimates after import, including polar processing.
  The count covers connected land bodies of at least 150 km². Check the named intersections with authored lake
  outlines, river and range lines and wonder locations before adoption.

To adopt the coast, open the saved `.world.json`, open the `.geology.json` in its Geology
step, and generate with the original planet's seed, node count and relief. The original
drawing and build stay available.

- **The world** keeps the frame, the continents and the coast detail for regional zoom.
- **The geology** carries over the recipe of the original build, if it had one, and holds
  the rivers of the new inlets as [drawn rivers](world-geology.md#rivers) named *Inlet
  river 1* and so on, the largest first. Without them a quarter of the inlets lose their
  river in the new build. Move or delete any you like. Rivers too short for the mesh are left out,
  and the preview counts those held. Where the new coast breaks a river you drew, the preview
  says which; correct it in the Geology step. With more than 24 drawn rivers the build prints
  how many it honoured and only names the others.
- **Not carried:** wonders and history.

### The refined coast as a source map

Zoomed maps draw your coast with more detail than you drew, and the planet
reshapes polar land. To see, edit or adopt that coast, export it as a new SVG:

```powershell
map-maker world refine-coast my-world.world.json --output my-world-refined.svg
```

- `--detail-km` sets the finest coast wavelength drawn (10 km by default; finer
  detail means more points, and the export refuses maps the importer cannot read).
- `--seed` is the planet's master seed (the default matches `world planet`),
  since the coast detail depends on it.
- Each shape keeps its continent and its mainland or island role, and continents
  that share a land border stay apart.

Import the SVG in the World tab: its **Coast detail already drawn** is filled in,
so zoomed maps add only finer detail instead of the same detail twice. Your
original world is unchanged until you save the import as a world
([ADR-0095](adr/0095-export-the-refined-coast-as-a-source-map.md)).

Options:
- `--spacing-km` sets the level-1 detail spacing (5 km by default).
- `--pixels` sets the image size (1,024 by default).
- `--cache` puts the tile cache elsewhere.
- `--workers` sets how many tile processes run (0 = automatic: up to eight, as many as
  the available memory has room for). They share the compiled kernels' threads among
  them, so more processes do not crowd the processor. A number you give is used as it
  is, and the build is refused when the memory for it is not available.
- `--allow-low-memory` builds even when less memory is available than the memory check
  expects it to need.

A region writes `elevation.tif` (the blended tile relief, with its winding
valleys), `relief.png` and
`topographic.png`. With climate it also writes the natural-colour `atlas.png`,
the hand-drawn `parchment.png` and the land-cover classes in `cover.png`.

**What the images add.** Atlas and relief images draw small ridges, valleys and
texture below the mesh resolution, so slopes do not shade as smooth ramps. The
detail adds the relief Earth's terrain has about the mesh spacing of the level
shown and of every coarser level, more on steeper ground and on ground that
erodes faster (the planet's uplift rate stands in for it), wherever the detail
tiles lack it; valleys carry most of it
([ADR-0122](adr/0122-display-detail-adds-earths-relief-below-each-mesh.md),
[ADR-0132](adr/0132-display-detail-grows-with-erosion-rate.md)). This
detail, including small valleys carved into it, is for display only. It is not in `elevation.tif` and does not change
rivers, lakes or climate. See the [rendering report](research/maps-and-app/2026-10-07-natural-map-rendering.md).
Atlas and relief images also anti-alias coasts: each coast pixel mixes land and sea
by the share of it on land, so coasts do not step along the pixel grid. Lake shores
are softened the same way. The land mask in `elevation.tif` and the other outputs
still follows pixel centres. World-map hillshade exaggerates slopes, because the
mesh smooths them; volcanoes are drawn at pixel scale with their slopes intact, so
they are lit with half their height and do not shade as glossy domes.

**Levels agree in tone.** Finer levels resolve steeper slopes, as on Earth about
twice as steep from region to province and about one and a half times from
province to local (a third more on fast-eroding ground, which already stands near
threshold slopes), so region, province and local images all colour and shade the
slopes as a region would measure them: the same ground shows the same share of
rock, bare hills and vegetation, and the same overall shading, at every level,
while finer levels draw smaller ridges and gullies. Regions shade with the most
exaggeration and local maps with the least
([ADR-0105](adr/0105-regional-levels-see-level-1-slopes.md)). Every level is as
warm as the planet at the same height. Display detail changes the temperature
that colours see only by how far it departs from its own mean over a mesh
spacing, so snow and treelines follow its ridges and gullies, but carved valleys
do not warm whole mountains
([ADR-0107](adr/0107-regional-temperatures-follow-height-above-the-planet.md)).
Every level keeps the height of the level above at that level's spacing and only
adds smaller relief, so a province draws the region's mountains about as high and
as cold as the region does
([ADR-0108](adr/0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md)).
Each tile closes what its calibration still misses over two valley spacings, so
overlapping tiles agree and a local map's snowline follows its province's
([ADR-0124](adr/0124-close-each-tiles-calibration-miss.md)).

## Outputs

| File | Contents |
|---|---|
| `atlas.png` | Natural-colour shaded relief: land cover (see below), rock, snow, ice sheets, depth-tinted sea, lakes and rivers (needs climate). Local maps with pixels of 5 m or finer draw single trees. |
| `cover.png` | Land-cover classes in flat colours on soft relief, wetlands tinted, with lakes and rivers (needs climate). |
| `relief.png` | Hypsometric shaded relief with rivers. |
| `precipitation.png`, `temperature.png` | Annual climate previews. |
| `koppen.png` | Köppen–Geiger climate zones in their standard colours. |
| `volcanoes.png` | The atlas with land volcanoes marked: red for active, dark for extinct. |
| `topographic.png` | Hypsometric tints, contour lines (every fifth bold), isobaths, soft hillshade and water. |
| `parchment.png` | A hand-drawn fantasy map: inked coasts, mountain, hill, tree, marsh and dune symbols at points fixed to the world, and rivers on aged paper (needs climate). |
| `plates.png`, `seafloor.png` | Tectonic plates with boundary types and motion; ocean-crust age. |
| `basins.png`, `geology.png` | Drainage basins with divides; geological provinces. |
| `elevation.tif` | Float32 elevation in metres (land, and an ocean floor with mid-ocean ridges, sea-floor ageing, ocean plateaus, marginal and back-arc basins and trenches), on a geographic CRS for your world's sphere radius. |
| `rivers.geojson` | Polylines of the rivers that run all year, in world longitude/latitude, with discharge, contributing area and mouth (sea or lake). Rivers drawn in the geology recipe are written whatever the threshold and marked `"authored": true`. |
| `lakes.geojson` | Lake polygons with surface level, area and whether the lake is closed (endorheic). Outlines are the map's, refined below the mesh spacing. |
| `volcanoes.geojson` | Volcano points with kind (stratovolcano, shield, caldera, seamount), setting (arc, hotspot, rift, intraplate), activity, age, summit height and size. |
| `planet.npz` | The authoritative mesh: nodes, triangles, land, elevation, receivers, drainage area, forcing and climate fields, and ice thickness and mass balance. With wonders, also the surface, routing, lakes and volcanic relief of the planet without them, which regional tiles start from. |
| `former-ice-v1.npy` | Optional Boolean mask in mesh order. True where former ice cover exceeded one half. Used by the coast step. |
| `input.world.json`, `input.geology.json`, `input.wonders.json` | Snapshots of the inputs used. |
| `manifest.json` | Settings, wonder settings, stage seeds, input hashes, runtime, calibration, metrics, output hashes and two identities: `build_sha256` for this planet and `base_sha256` for the planet without wonders ([schema](../schemas/world/planet-build-v2.schema.json)). |

**A build with fewer maps.** With `--maps`, a build holds `relief.png` and the images
you name. It is the same planet: the data files and `base_sha256` are those of a full
build, so regional maps of both share one tile cache. Its `build_sha256` differs,
because the manifest lists other files. `--maps relief` suits a build made to be
measured or zoomed into: at 200,000 nodes and 4,096 px it took 92 s and 3.7 GiB where
the full build took 133 s and 5.7 GiB. Views, spins and globe models of such a build
offer the themes it holds; a missing one needs a new build.

**Starting from a kept ground.** Most of a build's time goes into the ground: the
relief from erosion and the climate. With `--reuse-ground` a build keeps its ground in
your user cache (`map-maker/planet-grounds`, the newest three), and a later build with
the option starts from it when the world, the recipe, every planet setting and the
generating code are the same. Wonders, lakes, ice, the sea floor and the files are made
as usual, and the build is the same as one that eroded. It serves a build made again
for other maps, another width or other wonders. A change to the code that makes the
ground erodes again; a change to the finishing pass (wonders, the sea floor), to
regional maps or to how maps are drawn does not
([ADR-0188](adr/0188-a-planet-build-can-start-from-a-kept-ground.md)). With
`--maps relief`, a build from a kept ground took 18 s at 200,000 nodes and 31 s at
800,000, where the builds that eroded took 92 s and 162 s; a ground takes about
0.5 KiB per node on disk.

**Aligning with your drawing.** Images and the GeoTIFF cover exactly your SVG
world frame: column 0 is the left edge and row 0 is the top. Scale a PNG to the
SVG's size and it lies under your coastline drawing.

### Natural features

```powershell
map-maker world features my-planet
```

finds the planet's natural features and writes them to `my-planet.features/` beside
the build (`--output` names another new folder). It reads the planet build only, and
the same build always gives the same files. A complete folder for the same build is
reused; one for another build, or one a failed run left without a manifest, is
refused and never overwritten. On 3.2 million nodes it takes about a minute and 3 GB.

| File | Contents |
|---|---|
| `features.npz` | Every feature but rivers: seas and oceans, gulfs, bays and inlets, straits, islands and continents, archipelagos, peninsulas, isthmuses, mountain systems and ranges, peaks and volcanoes, passes, landforms (hills, plateaus, plains, basins), forests, deserts, ice sheets and caps, and lakes. Each has its family and sub-kind, its anchor (the most stable point, which fixes its identity: the level-12 cell and a counter), its parent, a label point, a spine, its size and measures, and its extent as ranges of world-fixed cells. Per mesh node and family, the deepest feature holding it. |
| `manifest.json` | The planet's `build_sha256`, the algorithm (`planet-features-v1`), counts per family and the file's hash, written last ([schema](../schemas/world/planet-features-v1.schema.json)). |

Features are plausible, like the terrain: their limits are fixed (see the
[LW-I6 section](strategy/living-world/work/i-map-content.md#lw-i6-natural-features)),
and a finer mesh resolves more small ones. Names come later.

## How it works, briefly

1. **Mesh.** Nodes are spread evenly over the sphere and triangulated. There are no
   poles, seams or preferred directions.
2. **Uplift and erosion.** Land is uplifted, and rivers erode by drainage area and
   slope over millions of years: in proportion to slope where channels are gentle
   and faster where they are steep, so fast-rising ranges stand about as high as
   Earth's, with steep headwaters between gentle valleys, as on Earth's 12 km cells
   ([ADR-0145](adr/0145-steep-channels-by-steepness-not-slope.md)). The coast is
   sea level.
   Depressions fill up like sediment basins, so every river reaches the sea.
   In relief v70, basin plains use at least 300 km² of drainage area when computing
   the local slope. That keeps differences in mesh cell size from making small
   headwaters artificially steep. Actual drainage areas still determine river size.
   The change can shift river courses and lake outlets when you rebuild
   ([ADR-0148](adr/0148-plains-carry-shallow-valleys.md)).
   Below a range a basin's plain rises in alluvial fans, falling about 4 m per km
   5–10 km from the foot of its slopes and 2 m per km 20–40 km out, as Earth's
   piedmonts do; rivers cut through fans that would dam a plain's outlet
   ([ADR-0143](adr/0143-basin-plains-rise-in-fans-below-their-ranges.md)).
   With `--relief stitched` only the broad heights of this relief are kept, spread over
   200 km. The shapes within them come from 1,500 patches of Earth's land (ETOPO 2022),
   chosen by height, broad shape and roughness, turned or mirrored, and joined where they
   differ least. Hollows are drained by valleys, so rivers reach the sea
   ([ADR-0193](adr/0193-relief-may-be-stitched-from-earths-patches.md)). Where a river
   cuts through higher ground, its valley is the wider the more land the river drains
   ([ADR-0195](adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)).
3. **Geology.** Each region becomes an uplift rate and a rock hardness. For
   example, young belts are high and sharp, 300 Ma belts are low and smooth,
   plateaus are uplifted late, and basins are soft and low. Uplift is re-scaled
   until each region's elevation statistic is close to its target. Without a
   recipe, the world is split into 18 rotating tectonic plates. Ranges rise
   where plates collide inside continents, rift valleys open where they pull
   apart, and coasts on a plate's leading edge get coastal ranges and offshore
   trenches. A plate belt keeps one height along its strike and one closing rate
   smoothed along the boundary, so belts run on where the boundary bends; erosion
   raises the massifs and cuts the passes. A coastal range is one crest in Earth's
   shape: about 150 km inland (never nearer than 40 km, nor beyond 0.45 of the land's
   width), 69 km wide to seaward and 119 km inland at half height, drawn on the coast
   smoothed over 150 km and along a leading edge smoothed along the coast
   ([ADR-0190](adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md)).
   Volcanoes follow the plates: arcs inland of leading-edge coasts,
   hotspot tracks (shield volcanoes and calderas on land, seamount chains at
   sea) and rift volcanoes. On land they have the sizes of Earth's, half of them under
   about 1 km high, so most show only on regional maps; high ones stand in rough
   country, small cones on plains, and each on the highest ground near its place
   ([ADR-0196](adr/0196-ordinary-volcanoes-have-earths-sizes-and-stand-in-rough-country.md)).
   An old hotspot's first eruption leaves a flood-basalt
   plateau of hard lava at the far end of its track. On a shield it stands a few
   hundred metres high, as the Deccan does, and ranges rising through it strip it
   ([ADR-0151](adr/0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md)). Older, lower ranges and fold belts follow the sutures of
   older plates and small terranes long since welded into the continents, so they
   run as open arcs
   ([ADR-0154](adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md)).
   Old orogens are worn low and broad, a few hundred metres above the land beside
   them and about 100 km wide, as the Urals and Appalachians are
   ([ADR-0155](adr/0155-old-orogens-are-worn-low-and-broad.md));
   hill country fills in between, at scales from about 100 km to several thousand
   kilometres.
   Ranges have Earth-like widths (great ranges 120–350 km, minor ones 40–120 km)
   and lengths. Behind long collision belts with land on both sides stand broad
   collision highlands on the overriding plate, about 190 to 1,400 km wide and cut by
   deep valleys. Their uplift stops near a target of 2 to 4.6 km, but erosion balances it
   first, so highlands with high targets stand about 1 to 1.5 km under them (the drawn
   world's two largest at 2.95 and 3.02 km against 3.9 and 4.4 km); only targets near
   2 km are reached
   ([ADR-0191](adr/0191-collision-highlands-rise-behind-long-collisions.md)); other
   great ranges carry a narrower plateau behind them. Broad swells lift whole regions,
   over about a quarter of every world's land. Old shields rise and erode slowly, and swells rise
   mostly in the last fifth of the run, so their surfaces stay smooth
   and rivers cut into them from their edges: about a quarter of the land is nearly
   flat on 12 km cells, as on Earth
   ([ADR-0144](adr/0144-swells-and-plateaus-rise-late-shields-slowly.md)). Without a recipe, land stands
   about as high as Earth's outside Antarctica and Greenland: a fifth above 1 km and
   half below about 400 m. Rivers erode as if they wound as much as on a 12 km mesh,
   so coarser meshes stand as high as finer ones. Great ranges have frontal ranges,
   foothills and a hinterland range, with valleys between them where rivers run
   along the range. Above the snowline glaciers erode fast, so peaks stay within
   a few kilometres of it. In front of great ranges and between their parallel
   ranges the crust sags into basins that fill with sediment: plains that fall
   gently towards where they drain, about 30 cm per kilometre along big rivers and
   more steeply where they drain less, so that, like Earth's sediment plains, they
   carry shallow valleys and stand a few hundred metres high far inland, with rivers
   along their axis, and sometimes a long lake
   ([ADR-0148](adr/0148-plains-carry-shallow-valleys.md)). Where a river reaches the
   sea, low ground around its mouth fills to a delta plain, wider for bigger rivers
   ([ADR-0150](adr/0150-rivers-build-delta-plains.md)). Between the
   broad swells old platforms sag into wide basins that fill the same way, as the
   Congo, Chad and West Siberian basins do: about a third of the land, bounded by
   ranges, plateaus and flood basalts
   ([ADR-0146](adr/0146-platforms-sag-into-broad-basins.md)). Minor ranges, hill
   country and coastal ranges cover about as much of the land as Earth's rough
   ground does ([ADR-0147](adr/0147-plains-rise-inland-and-ranges-cluster.md)).
4. **Climate.**
   - **Temperature** comes from latitude, height and distance from the sea.
   - **Winds** blow from high to low sea-level pressure, turned by the planet's
     rotation. Pressure comes from latitude belts that follow the sun with the
     season, lowered over ground warmer than its latitude (summer heat lows) and
     raised over colder ground (winter highs). Between 30° and 45° latitude the winds
     blend into the westerly and polar belts (ADR-0176).
   - **Rain:** moisture travels with the wind and rains where air rises: in the
     equatorial trough, in mid-latitude storms, on rising ground, and in summer heat
     lows that moist westerly or poleward air feeds (monsoons). Under easterly trades
     a heat low stays dry beneath sinking air, as the Sahara's does, and high pressure
     dries the air (subtropical deserts). Winter highs over cold continents weaken
     storms but do not stop them, so interiors keep some winter snow (ADR-0177). In the
     subtropics air flowing poleward rises and air flowing equatorward sinks, so the
     western flanks of the subtropical highs, over east coasts, are wetter than their
     eastern flanks (ADR-0178). Rain leaves rain shadows behind ranges.
     Moisture is carried on a coarser mesh (about 48 km apart on a 3.2 million-node
     build); below it, windward slopes gain and lees lose rain by the linear theory
     of orographic precipitation, fitted to Earth's ranges, under each season's
     winds (ADR-0125). Moist low-level air rises over high ground only about 700 m (the
     wind speed over the air's stability) and flows round the rest, so rain
     falls most on lower windward slopes and high summits stay drier, as on
     Earth, whose wettest ground is low (ADR-0139). Weather systems also mix
     moisture sideways (strongest in the mid-latitude storm tracks), so desert
     edges grade over hundreds of kilometres. Cold ocean currents along
     subtropical west coasts cool them and suppress rain (coastal deserts); warm
     currents keep east coasts mild. A current follows its stretch of coast, so
     islands and bays share it.
   - **Runoff** is rain minus evaporation. It makes wet regions erode a little more
     in the next pass: as its fourth root, since Earth's channels at a given erosion
     rate are about as steep in dry and wet basins, so passes nearly settle
     ([ADR-0138](adr/0138-erosion-weights-runoff-weakly.md)).
   - **Ice sheets** grow where snowfall outweighs summer melt at the ice's own
     surface, which their height and brightness cool, and flow outward under
     their weight until melt at the margin balances them (ADR-0093). Below the
     snowline ice loses about 7 mm of water per metre of descent, as Earth's
     glaciers do (ADR-0142). Dry polar
     plains can stay bare; wet uplands carry ice caps. Large sheets are drawn
     with their own smooth surface, firn above the snowline and bare blue ice
     below it; mountain ice is drawn as snow and glaciers on the relief.
5. **Lakes.**
   - **Young depressions** are added where geology or climate says they belong:
     rifts, sedimentary basins, interior sags in dry climates, and lowlands that
     the ice sheets of a colder age covered, which hold about as many large lakes
     as the land Earth's ice left
     ([ADR-0152](adr/0152-ice-of-a-colder-age-scours-the-lake-basins.md)); none
     under ice.
   - **Open lakes:** where inflow beats evaporation, the depression fills and
     overflows.
   - **Closed (endorheic) lakes:** otherwise the lake shrinks until evaporation
     balances inflow, and rivers end there. The previews show them in grey;
     atlas maps draw them as saline water, paler and greener than fresh water, at
     that area in any climate, as the Caspian and the Aral are, not as dry salt
     pans.
   - **Smaller lakes** appear on regional maps (ADR-0126): as many as Earth has
     in the same summer warmth, relief and wetness (most in cool, flat, wet
     lowlands), gathered in lake districts. Regions draw lakes from 1 km²,
     provinces from 0.1 km² and local maps from 0.01 km², at the same places on
     every map; in dry climates their basins are playas.
6. **Land cover** is derived from the climate and the relief each map draws
   ([ADR-0168](adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md)). At
   every place it gives the share of tree cover, of grass and other plants and of
   bare ground, and how much of it is wetland:
   - Plants need water: growing-season rain over evaporative demand, varied by a
     mosaic of soils and groundwater fixed to the world, wetter in valleys and
     drier on ridges and steep slopes.
   - Trees need warm summers: the treeline is a mosaic near the 10 °C
     warmest-month isotherm, reaching further in sheltered valleys and along rivers.
     Plant cover thins towards the polar deserts, as in the Arctic's bioclimate
     subzones.
   - A river that runs all year waters dry ground across its belt, about a meander
     wavelength wide (1.7 km for 1,000 m³/s). Each pixel takes the belt's share of
     its ground, so the river ground is the same at any pixel size and on any map.
   - Bogs and fens lie on flat, low, cool and humid ground.

   The atlas, parchment and land-cover maps all read it; the land-cover map shows
   classes from taiga to savanna and desert, picked by the cover within thermal
   zones. Overlapping maps of a level draw the same cover at the same place, and
   nested maps keep its share.
7. **Symbols and trees** stand on points fixed to the world, of which none is
   stored ([ADR-0169](adr/0169-instances-stand-on-nested-world-fixed-cells.md)).
   Each face of a cube around the planet splits into nested cells, and each cell
   holds one point. A map shows a point where its rank is under the density of the
   place times the map's budget, so overlapping maps of one zoom draw the same
   symbols and trees, and a coarser map draws a part of a finer one's.
   - Parchment maps place their mountain, hill, tree, marsh and dune symbols on these
     points, about one per symbol spacing where the ground calls for them.
   - Local maps whose pixels are 5 m or finer draw single trees in the atlas: as
     many as the local level's tree cover needs for their crowns (6–12 m across,
     trunks at least 3 m apart, at most 300 a hectare) to cover that share of the
     ground, which shows between them. A 900-pixel local map 2 km in radius shows
     them as a fine stipple; finer pixels show each crown.

## Limits

- **Stitched relief.** Valleys widen with the land their rivers drain, not with their water.
  Local maps (level 3) add their last detail by erosion. Rift valleys and the basins
  along ranges are lost
  ([report](research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md)).
- **Ice.** There are no ice shelves or sea ice: sheets end at the coast. On a
  broad plain a dry sheet's margin follows the regional climate and stays smooth
  at world scale. Mountain ice is drawn as snow and glaciers.
- **Lakes.** Levels are a steady annual balance. Lakes smaller than the planet
  mesh appear only on regional maps, and basins below sea level are not modelled
  yet. Oxbow lakes are drawn beside meanders but hold no water balance. The ice
  of the colder age follows the planet's climate, which has no stationary waves,
  so it lies in bands of latitude more than Earth's did.
- **Climate.** It is an explainable annual-mean model, not a weather or ocean
  simulation. Its constants are tuned to look Earth-like; change the planet
  assumptions in code until UI controls exist. In winter, continental interiors
  at 55–70° get too little snow and those at 40–50° too much, and mid-latitude
  rain shadows are weaker than Earth's (ADR-0176, ADR-0177). Subtropical west coasts
  get several times Earth's rain, and east coasts somewhat less than Earth's
  (ADR-0178). Orographic rain
  below the moisture mesh is linear: round isolated high volcanoes, where air
  flows round rather than over, it overshoots.
  Builds of at most 200,000 nodes carry moisture on their own mesh and add none.
- **Land cover.** It follows the annual climate and has no soils, fire or grazing,
  and no clearance by people. Wetlands need finer relief than the planet mesh: the
  planet's maps draw few, and floodplain marshes and tidal flats are not drawn yet.
- **Trees and symbols.** Single trees have one kind of crown, no species or
  clumping, and closed canopy covers about 94 % of the ground. Symbols repeat
  between maps where the ground calls for them alike: mountains and hills follow
  each map's own ruggedness, and tree symbols each level's cover, so these differ
  between zooms at forest edges and in mountains.
- **Ocean floor.** It is display only. Shelf, slope and the rise that deepens to the
  plate's floor follow the margin type: passive coasts have wide shelves and long
  rises, active coasts narrow shelves, steep slopes and a trench on the side their
  plate moves to, and small islands rise from the deep with a narrow shelf and no rise;
  where the margins of several lands meet, the shallowest floor stands, so an island
  on a continent's shelf sits on the shelf
  ([ADR-0153](adr/0153-continental-slopes-vary-and-rise-to-the-plates-floor.md),
  [ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)).
  The floor's median deepens with crust age as Earth's far sea does (about 3.1 km at
  the ridges to 5.0 km on old floor), and a weak long wave of thousands of kilometres
  scatters it about that, more often shallower than deeper. Both are fitted to Earth's
  median by age on the corrected plate frame's ages (relief v68; the mean signed miss of
  the median over the age bands is +2 m, and no band's median is more than 93 m off,
  the worst at 120 to 140 Myr
  ([report](research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md))). Past the continental rise
  the floor is drawn in the frame of the plates
  ([ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md)): a grain of
  troughs along the plates' flow lines, stronger where the ridge spread slowly;
  fracture zones along the same flow lines where ridge segments are offset, continuing
  across the axis (both flanks of a ridge share one pair, one pole and one set of
  segments); a rift
  valley along slow ridges and a low high along fast ones; plains where sediment fills
  old floor near passive margins; and seamounts in clusters and chains along the flow.
  The texture's widths follow the mesh, so it is meant for 3.2M nodes and reads as
  softer relief on coarser meshes. Ocean plateaus are provinces of three to eight
  massifs born at a spreading ridge and laid out in the frame of its plate pair, on
  floor 35 to 140 million years old and over 500 km from land: six per 123.2 M km² of such
  sea (Earth's density; the fraction is rounded by a draw), so seven or eight on a world
  of Earth's size. A province is about 440 km in radius, its massifs have smooth
  flanks and no rim, and its top stands 1.5 to 3.6 km deep. A plateau lifts only its own
  side of its ridge and fades out towards the other side, at the axis and where two plates
  meet away from their ridge. Each province is drawn from its own stream of the sea-floor
  seed, so another seed gives other plateaus and a mesh change moves at most one;
  70 % of provinces try a conjugate half across the axis, found by walking the flow line,
  and keep it where the walk reaches the axis in the same pair (ten kept over 20 seeds on
  the measured world, in seven of them)
  ([report](research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md)); seas behind openings narrower than about 400 km are lifted towards 2.4 km, and
  separate basins of varying width 250–700 km behind ocean trenches towards 3.5 km. Plateaus and basins are placed by the planet: they are not where an
  Earth map would put them, and seas behind narrow openings follow your coastline, so
  a coast edit can move them
  ([ADR-0186](adr/0186-the-sea-floor-follows-earths-depth-by-age.md)). Island arcs
  stand behind ocean-ocean trenches: a frontal arc about 150 km behind the trench axis,
  with a crest 0.4 to 1.9 km below the sea and a half width of 55 km, where the trench
  stands (its height does not follow the trench's depth), and a remnant arc beside a
  back-arc basin, 60 km past the basin's far edge, with a crest 1.5 to 3.3 km deep and a
  half width of 30 km. Arcs are ridges under water that lift floor to no shallower than
  300 m; the volcanism stage stands the islands on them. They follow the shallow basins
  and precede the continental fragments
  ([report](research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)). Continental
  fragments are slivers of continental crust rifted off a passive coast and carried
  seaward: 14 on the measured world, Earth's count by area of sea, together 2.4 % of the
  sea at least 400 km from land as drawn. Each stands off any land by half its short axis
  plus 200 km, on its coast's flank, on younger floor than the coast and short of the
  ridge axis, long along the isochron, with a top 0.9 to 2.7 km below the sea and banks
  of 150 m. It replaces the floor and its fabric down to its top and lifts nothing above
  300 m depth, so fragments make no shelf sea; they follow the arcs and precede the
  tracks. Two meshes share about three quarters of them
  ([report](research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md)). Hotspot tracks are
  the floor's last step: where a plate carried floor over a fixed plume it left an
  aseismic ridge on floor that was young then, a lower and narrower ridge with a chain of
  edifices on floor that was old, a swell near the plume, a moat beside the load and, at
  40 % of the old ends at sea, a head plateau. The plumes are the tectonic ones (the
  volcanism stage stands its volcanoes on their ridge) and sea plumes of the floor's own
  (about 14 on the measured world, 400 km or more from land); a track ends at land, near
  land, on younger floor or at another plate. A track lifts floor to no shallower than
  300 m, so tracks make no shelf sea. An authored sea area keeps the share of a track
  that its structure setting keeps, and the area's targets are met after the tracks. On
  coarse meshes a chain on old floor is narrower than the node spacing and is partly
  missed (at 40k nodes, 106 km apart, 2 of 334 samples lay in a moat, none at 160k): a
  limit of the mesh
  ([report](research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md)). Enclosed seas
  (where at least 0.7 of 16 rays meet land within 1,000 km, 50,000 km² and more) are
  drawn shallow or left deep one by one, at Earth's frequency by latitude (chance 0.28
  below 40°, 0.69 from 40° up): a shallow one takes Earth's shallow-basin depth by coast
  distance, and its open side falls to the floor outside. Which basins are shallow
  depends on the seed, and the same basin keeps its draw at another node count unless
  its centre crosses a cell of a 300 km grid
  ([ADR-0189](adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md), last
  revision). The geology
  recipe's sea profiles draw a plateau or basin where you want one
  ([ADR-0182](adr/0182-the-sea-floor-takes-authored-profiles.md)); inside an
  authored area the planet's own plateaus, basins, long wave, axial relief and
  seamounts keep the setting's share of the floor's structure. The manifest
  reports each authored sea area's target against the measured median depth under
  `metrics.sea_regions`. Regional maps take the planet's floor as it is. On the
  measured world the shelf share of the sea and the far sea at 200 to 3,000 m stay under
  Earth's bands, because its coast is shorter than Earth's (given Earth's own coastline
  the generator's shelf share lies inside Earth's band) and Earth carries part of the
  second share on submerged continental crust and marginal seas far from the coast ([accepted for
  now](strategy/accepted-for-now.md)); the drawn land, rivers and lakes do not change with
  the sea floor.
- **Regional detail.** It blends overlapping tiles. Inside the blend zones, river
  lines may jog slightly. Regional maps draw the planet's lakes on their own
  relief, smaller lakes where Earth has them, and ponds in craters, chasms,
  calderas and behind volcanic dams.
  They take the planet's climate, with temperature lapse-corrected to their
  relief; rain does not vary below the planet mesh.
