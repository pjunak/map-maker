# Whole-planet relief, climate and maps (experimental)

`map-maker world planet` turns a saved world (`.world.json`) into a whole planet: relief
made by uplift and river erosion, an ocean floor, a provisional climate, ice, lakes, rivers,
land cover and map images. Regional maps add finer detail to any part of it.

- **Your coastline is kept,** except near the poles (below). Zoomed maps only add detail finer
  than you drew. New land or sea comes only from options you choose: volcanic islands, or
  the separate [coast step](#improve-a-planets-coast).
- **A geology recipe is optional** (`.geology.json`). It says where mountains, plateaus, basins,
  seas, rivers and lakes should be ([geology guide](world-geology.md)). Without one, ranges
  and basins follow generated plates.
- **The result is plausible, not real.** How well it matches Earth is in the
  [status](status.md); the reasons for each method are in the
  [decision pages](decisions/README.md).

**Near the poles** a flat drawing breaks down, so the planet works polar land in true distance
([ADR-0094](adr/0094-planet-polar-land-in-true-distance.md),
[ADR-0100](adr/0100-smooth-polar-land-east-west.md)):

- Poleward of 55° land is smoothed east-west only, more strongly nearer the pole (up to 4
  drawing units), so drawn shapes do not become thin radial fingers.
- Land and water narrower than half a drawing unit are then removed. Tiny islets stay.
- Land drawn down to the map's top or bottom edge along part of its width would meet the pole
  as a wedge. The planet covers that pole with land about 4° across. The manifest reports the
  added area under `metrics.pole_cover`.

Your drawing and the world's Source view do not change.

A completed build can also carry a generated history of peoples, towns and kingdoms
([history guide](world-history.md)); it needs the build's climate.

## In the desktop app

Open or import a world and work through the steps on the left
([world guide](terrain-worlds.md#the-steps)). The map is on the right.

1. **Generate: choose the detail.**

   | Detail | Points | Apart on an Earth-sized world | Time |
   |---|---:|---:|---|
   | Quick | 50,000 | 100 km | under a minute |
   | Standard (default) | 200,000 | 50 km | a minute or two |
   | Detailed | 800,000 | 25 km | a few minutes |
   | Fine | 3,200,000 | 12 km | ten minutes or more |

2. **Set the variation and features.**
   - The **Seed** picks one of many planets for the same world; **New seed** draws one. The
     same seed and inputs always give the same planet.
   - **Climate, rivers, lakes and ice** is needed by the atlas, climate-zone, land-cover,
     volcano, rainfall, temperature and parchment maps.
   - **Volcanic islands** add land you did not draw. [Wonders](wonders.md) are optional too.
     Changing wonders later does not erode the planet again.
   - **Geology** says what the planet uses: the recipe in the Geology step, saved or not, or
     automatic ranges.
   - Other settings exist only [on the command line](#run-it-from-the-command-line), among
     them relief stitched from Earth (`--relief stitched`).
3. **Generate planet.** The status bar shows progress; **Cancel** stops at the next checkpoint
   and installs nothing. Then the **Explore** step opens with a summary.
4. **Choose what the map shows** with the bar above it: **Source · Context · Planet**, the map
   theme, and the projection (**Flat world**, **Globe**, **North polar**, **South polar**).
   **Grid** draws latitude and longitude every 30°. A theme is drawn the first time you choose it
   and then kept. Maps are 2,048 pixels wide, or 4,096 above 400,000 points.

   | Map | Mouse and keys |
   |---|---|
   | Flat | Drag to pan, wheel to zoom, **F** to fit |
   | Globe | Drag to turn, flick to spin, click to stop; wheel zooms towards the cursor, up to 16 times or [further over a regional map](#zoom-into-regional-province-and-local-detail); **+** and **-** zoom, arrows turn, **F** shows the whole globe |
   | Polar | Drag to turn about the pole; wheel shows more or less |

   Below the map, the legend explains it and **Under the cursor** reads the height, lake, river
   discharge, temperature, rainfall, Köppen zone and any volcano or wonder.
5. **Keep it** from the Explore step:
   - **Export planet build…** writes the folder the command line writes ([Outputs](#outputs)).
   - **Save the shown map as an image…** (also **Save image…** above the map) writes a PNG: a flat
     map at full width, or the globe or polar view with its shorter side 2,048 pixels.
   - **Save the shown map as a 3D globe…** writes a [globe model](#globe-models).
   - **Save the shown globe spinning…** writes a [spinning globe](#spinning-globes).

Changing the world's frame, radius or assignments discards the planet. Changing only the names
of the world or its continents keeps it. Closing the app or opening another world asks first when
the planet is in no build yet.

### Open a planet build again

**Open planet…** (or `map-maker terrain gui --planet FOLDER`) opens a completed build with its
world: its maps in every projection, the readout, regional zoom and any history built on it.
The build's own pictures are shown when they are as wide as the app draws maps; others are
drawn when chosen. At 3.2 million nodes opening takes about 40 seconds and 4 GiB, and drawing a
map the build does not hold another 40 seconds and about 8 GiB in all. Regional tiles are
shared with the command line's (`FOLDER.tiles`).

- A build does not keep the ground that wonders are added to. To change the wonders, ask for
  suggestions or export again, generate the planet again.
- The recipe and wonders it used lie in the folder as `input.geology.json` and
  `input.wonders.json`; open them in their steps first.
- Plates and sea-floor age are worked out again from the seed, so a build of an older relief
  version offers those two maps only when it holds their pictures.

### Zoom into regional, province and local detail

Click **Zoom to region** above the map, or **Pick a region on the map** in Explore. Choose a
radius or keep **Auto** (about half the visible width), then click the map; a circle shows the
area and **Esc** cancels. From a region, **Zoom to province** goes deeper, and from a province
**Zoom to local**.

| Level | Detail | Radii offered | Widest radius (command line) | For example |
|---|---:|---|---:|---|
| 1 region | 5 km | 150, 300, 600, 1,200 km | 5,000 km | a kingdom, a mountain range |
| 2 province | 1 km | 30, 75, 150, 300 km | 300 km | valleys, a crater, a coast |
| 3 local | 200 m | 6, 15, 30, 60 km | 60 km | a few valleys, a town's surroundings |

- **Maps:** atlas, relief, land cover, topographic and parchment. Each is drawn in the background
  and kept.
- **Moving about:** the path above the map (**World / Region … / Province …**) returns to a larger
  map, which outlines the smaller ones opened from it. A scale bar and the cursor give the
  distance, place and height.
- **On the globe and polar views** opened regions lie over the planet map in every theme they have
  been drawn in, the deepest on top. They fade in between about 1 and 4 times zoom. Over one, the
  globe zooms until its pixels fill the screen's: on a 6,000 km world in a 1,000-pixel view
  about 37 times for a 150 km province and 190 for a 30 km local map.
- **Export region…** writes the folder described [below](#regional-maps-from-the-command-line).

The same request always gives the same map, and overlapping maps of a level show the same
ground; a few small rivers can differ ([why](decisions/regional-maps.md#agreement-of-regional-maps)). Tiles are cached, so a place seen before is quick; a first province or local map takes a
few minutes, because the coarser tiles it needs are made first.

**What the finer maps add** ([regional decisions](decisions/regional-maps.md)):

- **Relief.** Ridges and valleys from finer erosion, or read from Earth at levels 1 and 2 of a
  [stitched planet](#earths-relief-for-regional-maps). Each level keeps the heights of the level
  above and adds smaller forms. Hillslopes stand no steeper than about 35°.
- **Coasts.** Bays, headlands, coves and islets below your drawing's precision. The coast can
  move by up to about one drawing unit: 13 km on an Earth-sized world drawn 2,880 units wide.
  When your map already carries such detail, enter it as **Coast detail already drawn** in the
  Planet step ([refined coast](#the-refined-coast-as-a-source-map)).
- **Rivers.** A region draws rivers that gather as much water as 2,000 km² of land at the planet's
  mean runoff, a province 200 km² and a local map 20 km², so dry ground shows few. Those that run
  dry part of the year are dashed. Lines widen with discharge (about 4.8 √Q metres for Q m³/s).
  On gentle ground big rivers meander and leave oxbow lakes. Big rivers keep their course
  through the levels, on plains within about 2 km.
- **Lakes.** Planet lakes fill the finer relief to their level. Smaller lakes appear where Earth
  has them: from 1 km² on regions, 0.1 km² on provinces and 0.01 km² on local maps. In dry
  climates hollows hold salt and clay pans.
- **Drawn rivers, lakes and ranges** of the recipe hold on every level
  ([rivers](world-geology.md#rivers), [lakes](world-geology.md#lakes),
  [ranges](world-geology.md#ranges)).
- **Volcanoes, craters and chasms** are drawn sharply at the map's own scale. Most ordinary
  volcanoes on land are so small that only these maps show them.

## Run it from the command line

```powershell
map-maker world planet my-world.world.json --output my-planet
map-maker world planet my-world.world.json --geology my-world.geology.json --output my-planet-geo
map-maker world planet my-world.world.json --wonders my-world.wonders.json --random-wonders crater,tepui --output my-planet-wonders
```

The output folder must not exist. Progress is printed. A failed or cancelled run leaves no
`manifest.json`, so it never looks complete.

| Option | Default | Meaning |
|---|---:|---|
| `--nodes` | 200,000 | Mesh points, 2,000 to 4,000,000. On an Earth-sized world 200,000 are about 50 km apart, 800,000 about 25 km, 3,200,000 about 12 km. Use 3,200,000 for a final map; coarser meshes stand about as high but cannot show Earth-scale ranges and valleys. |
| `--seed` | 20261006 | Master seed, 0 to 4,294,967,295 ([seeds](terrain-seeds.md)). |
| `--geology` | none | A geology recipe for this exact world. The build prints a report line for each drawn river, lake and range. |
| `--calibrate` | 3 | Times each geology region's uplift is corrected towards its target height (0–10). |
| `--range-runs` | 4 | Extra runs that bring drawn ranges to their heights (0–10), about half a full run each. 0 is a quick draft that leaves ranges 35–60 % too high. Used only with drawn ranges. |
| `--relief` | `eroded` | `eroded`: shapes from erosion. `stitched`: the same broad heights, with shapes from patches of Earth's land. Stitched ranges and plains look more like Earth's; regional maps of them need [a file that Git does not carry](#earths-relief-for-regional-maps). |
| `--climate-passes` | 1 | Couplings of climate and erosion (0–5). 0 skips climate and land cover. |
| `--volcanic-islands` | off | Young volcanoes at sea rise as islands. **Adds land beyond your coastline.** |
| `--wonders` | none | A `.wonders.json` file of wonders placed by hand ([wonder guide](wonders.md)). |
| `--random-wonders` | none | Wonder kinds placed at random: a comma-separated list, or `all`. Placed wonders replace random ones of their kind. |
| `--wonder-age` | 0 | Erode the wonders for this many million years (0–500). Placed wonders may set their own. |
| `--erodibility` | 2.9e-6 | Lower values give higher relief. Geology targets are met either way. |
| `--process-km2` | 40 | Drainage area added to every node. Larger values make headwaters gentler and ranges lower. |
| `--duration-myr` | 30 | Length of the simulated erosion, 0.1–500 million years. |
| `--width` | 4,096 | Width of the GeoTIFF and images, 64–16,384 pixels. Height follows your frame. |
| `--maps` | `all` | Map images beside `relief.png`: theme names as for [`world view`](#views-of-a-saved-build), or `all`. `--maps relief` is the quick build for iteration. |
| `--river-km2` | 25,000 | River size on the world maps and in `rivers.geojson`, as a catchment at the planet's mean runoff. |
| `--reuse-ground` | off | Start from the ground an earlier build kept, and keep this one's ([below](#start-from-a-kept-ground)). |
| `--allow-low-memory` | off | Build although the memory check refuses. |

**Time and memory** with a geology recipe, one climate pass and 4,096-pixel maps, on half of an
8-core, 16-thread desktop ([measurements](research/engineering/2026-12-02-planet-build-memory.md)):

| Nodes | Time, every map | Peak memory, every map | Peak memory, `--maps relief` |
|---|---:|---:|---:|
| 50,000 | | 5.5 GiB | |
| 200,000 | 2.2 min | 5.7 GiB | 3.8 GiB |
| 800,000 | 3.3 min | 6.2 GiB | 4.4 GiB |
| 1,600,000 | 4.6 min | 7.0 GiB | |
| 3,200,000 | 8 to 9 min with `--maps relief` | 8.4 GiB | 6.8 GiB |

Map width matters as much as the mesh: with 2,048-pixel maps 200,000 nodes need 2.0 GiB (1.5 with
the relief only). Stitched relief adds about half a minute at 3.2 million nodes.

**Memory check.** Before it starts, a planet or regional build, a coast preview and the opening
of a build estimate their peak memory, add 20 %, and refuse when less is available; the message
says what is needed and what is free. `--allow-low-memory` (`world planet` and `world region`)
goes ahead anyway; the app asks for most of them with **Build anyway**. When the available memory
cannot be read, the check is skipped. At 3.2 million nodes the estimate is about 10 GiB with
every map and 8 GiB with the relief only. Recipes with drawn ranges, rivers and lakes were not
measured ([`build_memory.py`](../src/map_maker/terrain/application/build_memory.py)).

## Regional maps from the command line

```powershell
map-maker world region my-planet --lon 61 --lat -39.6 --radius-km 500 --output my-region
map-maker world region my-planet --lon 61 --lat -39.6 --radius-km 120 --level 2 --output my-province
```

| Option | Default | Meaning |
|---|---:|---|
| `--lon`, `--lat` | required | Centre of the window in degrees. |
| `--radius-km` | 500 | From 2 km to the level's widest radius: 5,000, 300 or 60 km. |
| `--level` | 1 | 1 region (5 km), 2 province (1 km), 3 local (200 m). |
| `--spacing-km` | 5 | Detail spacing of level 1, at most 30 km. Another value has its own tiles. |
| `--pixels` | 1,024 | Image size, 64–8,192. Maps of another pixel size show rivers and lakes as their resolution does. |
| `--cache` | `<build>.tiles` | Folder of the tiles, beside the build. |
| `--workers` | 0 | Tile processes. 0 takes up to eight, as many as the free memory has room for. A number you give is used as it is, and the window is refused when its memory is not free. |
| `--mask` | none | A player export of a history (or its `map/known.npz`): show only the land the party knows at this level, and leave the elevation of the rest empty ([history guide](world-history.md)). |
| `--allow-low-memory` | off | Build although the memory check refuses. |

Tiles are made from the planet without its wonders, so they stay valid when wonders change.
A level-1 window needs 2.1–2.4 GiB on a 200,000-node planet and 4.0 GiB on a 3.2M one, and each
further tile process 0.8 to 1.4 GiB. Levels 2 and 3 and more than two processes were not measured
([report](research/regional-maps/2026-12-03-regional-window-memory.md)).

The folder holds `elevation.tif` (heights in metres, in a local equal-distance projection),
`relief.png`, `topographic.png`, with climate also `atlas.png`, `parchment.png` and `cover.png`,
and the [manifest](../schemas/world/planet-region-v1.schema.json).

**What only the images hold.** Atlas and relief images draw small ridges, valleys and texture
below the mesh, as much as Earth has at that scale. This display detail is not in
`elevation.tif` and does not change rivers, lakes or climate. Colours and hillshade are scaled
so that region, province and local maps of the same ground agree in tone. Coasts and lake
shores are softened in the images; the other outputs follow pixel centres
([map decisions](decisions/maps-and-app.md)).

### Earth's relief for regional maps

Regions and provinces of a planet built with `--relief stitched` are not eroded: they read the
places on Earth that the planet was stitched from at 5 km and 1 km and lay the planet's rivers and
lakes into that ground
([ADR-0194](adr/0194-regional-levels-of-a-stitched-planet-read-earth-finer.md)). Their data is one
file of 205 MB, `src/map_maker/terrain/adapters/earth_ground.tif`, too large for Git. Without it
these maps stop with a message; the planet itself and eroded planets do not need it. To make it:

1. Download `ETOPO_2022_v1_30s_N90W180_surface.tif` (1.5 GB, public domain) from
   [NOAA's ETOPO 2022 page](https://www.ncei.noaa.gov/products/etopo-global-relief-model).
2. Make the Earth mesh and run the tool as the head of
   [`relief_library.py`](../benchmarks/planet/relief_library.py) says (1.5 minutes, 3 GiB). It
   writes the library of patches, which must equal the packaged one, and the raster.
3. Copy `earth_ground.tif` to the folder above. The download can go.

A stitched planet of an older version may not know its patches: its world map opens, and
regional maps ask you to generate the planet again.

## Views of a saved build

```powershell
map-maker world view my-planet --theme atlas --projection globe --lon 40 --lat 20 --graticule --output globe.png
map-maker world view my-planet --theme topographic --lon 40 --lat 35 --zoom 3 --output close.png
map-maker world view my-planet --theme koppen --projection north-polar --limit 30 --output arctic.png
```

| Option | Default | Meaning |
|---|---:|---|
| `--theme` | `atlas` | A build image's name without `.png`: `atlas`, `relief`, `koppen`, `cover`, `volcanoes`, `precipitation`, `temperature`, `topographic`, `parchment`, `plates`, `seafloor`, `basins` or `geology` ([Outputs](#outputs)). The build must hold it. |
| `--projection` | `globe` | `globe`, `north-polar`, `south-polar` or `equirectangular`. |
| `--lon`, `--lat` | 0 | The globe's centre. For a polar view `--lon` is the meridian below the north pole or above the south pole. |
| `--zoom` | 1 | Globe only, 1 to 16. |
| `--limit` | 0 | Latitude at the edge of a polar view. |
| `--pixels`, `--width` | 1,600, square | Height and width, 64–8,192. A flat world is twice as wide as high. |
| `--graticule` | off | A grid every 30°. |
| `--mask` | none | A player export (or its `map/known.npz`): paint over the land the party does not know. |

Views show the planet map alone, without regional maps or history layers. They never overwrite
a file, and the same build and options give the same file.

### Globe models

```powershell
map-maker world globe my-planet --theme atlas --output atlas.glb
```

A globe model is a glTF 2.0 binary file that Blender, game engines and browser viewers open
([ADR-0102](adr/0102-globe-models-in-gltf.md)). It is a smooth globe one metre in radius, north
up, with your map's central meridian facing the viewer. Between 60° N and 60° S it shows the map
unchanged; nearer the poles it shows two polar images, so nothing streaks. Its `extras` record
the map, the planet's true radius and the build. The app's model also carries the regional maps
you opened in the theme you save; `world globe` shows the planet map alone. The file must not
exist.

### Spinning globes

```powershell
map-maker world spin my-planet --theme atlas --lat 20 --output atlas.webp
map-maker world spin my-planet --projection north-polar --limit 30 --seconds 10 --output arctic.webp
```

An animated WebP of a globe or polar view turning once, which web browsers and most chats play
([ADR-0110](adr/0110-spinning-globes-as-animated-webp.md)). It takes `world view`'s options except
`--mask` and the flat projection; `--lon` is where the turn starts and `--pixels` is 720 by
default. `--frames` (120, from 8 to 720) and `--seconds` (6, from 1 to 120) set how smooth and how
fast it turns. A 720-pixel turn of an atlas is about 4 MB. The app saves the middle 720-pixel
square of the view as shown, with its regional maps.

## Improve a planet's coast

The optional coast step gives a smooth drawn coast the inlets, headlands, coves and islands of
Earth's at about 12 km. It reads a completed build and writes a new drawing; the build and your
drawing stay as they are
([ADR-0192](adr/0192-an-optional-coast-step-adds-inlets-and-islands-by-a-strength.md)).

In the app, click **Improve coast…**, select a completed planet folder, set the strength and
choose **Preview**. Cyan marks new sea and orange new land. Changing a setting clears the
preview. **Save new SVG…** writes the files. On the command line:

```powershell
map-maker world coast my-planet --strength 1
map-maker world coast my-planet --strength 1 --output detailed.svg
map-maker world planet detailed.world.json --geology detailed.geology.json --output detailed-planet
```

Without `--output` the command only prints the preview's figures.

| Option | Default | Meaning |
|---|---:|---|
| `--strength` | 1 | 0 copies the source SVG unchanged. 1 aims at the detail of Earth's coast. Up to 2, river mouths widen into funnel bays and the numbers of islands, headlands and coves double. A higher strength keeps the islands of a lower one. |
| `--no-inlets` | | Leave river mouths as drawn. |
| `--no-headlands` | | Add no headlands and no coves. |
| `--no-islands` | | Add no islands. |
| `--no-ice` | | Do not favour formerly glaciated coasts for inlets. |

- New islands are 150 to 12,000 km², long and often in chains. Drawn islands count towards
  Earth's number. New ones touch no drawn land and stay 30 km from the planet's own volcanic
  islands.
- Headlands and coves are wide and low. They close no strait and cut no neck of land.
- Use a 3.2M-node build: a coarse one resolves fewer river mouths.
- The preview lists the change in coast length, sea, land and land bodies of at least 150 km²,
  and names drawn lakes, rivers, ranges and wonders that new sea touches.

**To adopt the coast,** open the saved `.world.json`, open the `.geology.json` in its Geology step
and generate with the first planet's seed, node count and relief. The coast step saves:

- **the SVG and the world,** with the frame, continents and coast detail of the old one;
- **the geology:** the recipe of the first build, if any, and the main rivers of the new inlets
  as [drawn rivers](world-geology.md#rivers) named *Inlet river 1* and so on, the largest first
  (at most 448; 64 of a recipe's 512 places stay free). Without them a quarter of the inlets lose
  their river in the new build. Move or delete any you like. Where the new coast breaks a river
  you drew, the preview names it; correct it in the Geology step.

Wonders and history are not carried over.

## The refined coast as a source map

Zoomed maps draw your coast with more detail than you drew, and the planet reshapes polar land.
To see, edit or adopt that coast, export it as a new SVG
([ADR-0095](adr/0095-export-the-refined-coast-as-a-source-map.md)):

```powershell
map-maker world refine-coast my-world.world.json --output my-world-refined.svg
```

- `--detail-km` (10) is the finest coast wavelength drawn. Finer detail means more points, and
  the export refuses a map the importer cannot read.
- `--seed` (20261006) is the planet's master seed, since the coast detail depends on it.
- Each shape keeps its continent and its mainland or island role.

Import the SVG in the app: its **Coast detail already drawn** is filled in, so zoomed maps add only
finer detail. Your original world does not change.

## Outputs

| File | Contents |
|---|---|
| `manifest.json` | Settings, stage seeds, input hashes, runtime, calibration, metrics, output hashes and two identities: `build_sha256` for this planet and `base_sha256` for the planet without wonders. Written last ([schema](../schemas/world/planet-build-v2.schema.json)). |
| `planet.npz` | The authoritative mesh: nodes, triangles, land, elevation, drainage, forcing, climate and ice. With wonders, also the planet without them, which regional tiles start from. |
| `elevation.tif` | Heights in metres, land and ocean floor, in longitude and latitude on your world's sphere. |
| `rivers.geojson` | Rivers above `--river-km2`, with discharge, contributing area and mouth (sea, lake or inland). With drawn rivers each line says whether it is `authored`; drawn ones are written whatever their size. |
| `lakes.geojson` | Lake outlines with surface level, area and whether the lake is closed (endorheic). |
| `volcanoes.geojson` | Volcanoes with kind, setting, activity, age, summit height and size. |
| `former-ice-v1.npy` | With climate: where the ice of a colder age stood. The coast step uses it. |
| `input.world.json`, `input.geology.json`, `input.wonders.json` | Copies of the inputs used. |
| `atlas.png` * | Natural colours: land cover, rock, snow, ice, sea, lakes and rivers. |
| `relief.png` | Shaded heights with rivers. Every build has it. |
| `cover.png` * | Land-cover classes in flat colours. |
| `koppen.png` * | Köppen–Geiger climate zones. |
| `precipitation.png`, `temperature.png` * | Annual rain and temperature. |
| `volcanoes.png` * | The atlas with land volcanoes: red active, dark extinct. |
| `parchment.png` * | A hand-drawn fantasy map. |
| `topographic.png` | Height tints with contours (every fifth bold) and isobaths. |
| `plates.png`, `seafloor.png` | Plates, their boundaries and motion; age of the ocean crust. |
| `basins.png`, `geology.png` | Drainage basins; geological provinces. |

\* needs climate.

**Aligning with your drawing.** Images and the GeoTIFF cover exactly your world frame: column 0
is the left edge and row 0 the top. Scale a PNG to the SVG's size and it lies under your drawing.

**Fewer maps.** With `--maps` a build holds `relief.png` and the images you name. The data files,
`base_sha256` and regional tiles are those of a full build; `build_sha256` differs. Views, spins
and globe models can only show images the build holds.

### Start from a kept ground

Most of a build's time goes into the ground: erosion and climate. With `--reuse-ground` a build
keeps it in your user cache (`map-maker/planet-grounds`, the newest three, about 1.6 GiB each at
3.2M nodes). A later build with the option starts from it when the world, the recipe, every
planet setting and the code that makes the ground are the same. The result equals a build that
eroded. It serves other maps, another width, other wonders or a changed sea floor
([ADR-0188](adr/0188-a-planet-build-can-start-from-a-kept-ground.md)). With `--maps relief` such a
build took 18 s at 200,000 nodes and 31 s at 800,000, where eroding took 92 and 162 s.

### Natural features

```powershell
map-maker world features my-planet
```

writes the planet's natural features to `my-planet.features/` (`--output` names another new
folder): seas, gulfs, bays, straits, islands, continents, peninsulas, mountain systems and
ranges, peaks, passes, landforms, forests, deserts, ice and lakes. Each has an identity, its
parent, a label point, measures and its extent. They have no names yet. `features.npz` holds them
and the [manifest](../schemas/world/planet-features-v1.schema.json) their counts. A complete
folder for the same build is reused; any other existing folder is refused. At 3.2 million nodes
it takes about a minute and 3 GB. The limits that define each kind are in the [data
model](strategy/living-world/data-model.md#natural-features).

## How it works, briefly

1. **Mesh.** Points spread evenly over the sphere, joined into triangles. There are no poles,
   seams or preferred directions.
2. **Plates and geology** ([relief decisions](decisions/relief.md)). Without a recipe the world
   is split into 18 rotating plates. Ranges rise where plates collide and along leading coasts,
   with highlands behind long collisions; rifts open where plates part. Old, worn belts follow
   the sutures of older plates. Platforms and the forelands of ranges sag into basins that fill
   with sediment. Hotspots leave volcano tracks and flood basalts. A recipe's regions, ranges,
   rivers and lakes replace or steer these, and uplift is corrected until their heights are close
   to the targets.
3. **Erosion.** Land rises and rivers cut it for 30 million years, faster where channels are
   steep. Glaciers wear down peaks above the snowline. Plains rise in fans below ranges, and
   river mouths fill to delta plains. Every river reaches the sea or a lake.
4. **Stitched relief** (`--relief stitched`) keeps only the heights of step 3 averaged over about
   200 km. The shapes within them come from 1,500 patches of Earth's land (ETOPO 2022), chosen by
   height, broad shape and roughness, turned or mirrored, and joined where they differ least.
   Rivers then cut valleys that are wider the more land they drain
   ([ADR-0193](adr/0193-relief-may-be-stitched-from-earths-patches.md),
   [ADR-0195](adr/0195-valleys-of-stitched-relief-grow-with-their-rivers.md)).
5. **Volcanoes** stand on arcs, hotspots and rifts, with the sizes of Earth's: half of those on
   land are under about 1 km high, and high ones stand in rough country.
6. **Sea floor** ([sea decisions](decisions/sea-and-coast.md)). Its depth follows the age of the
   crust. Shelves, slopes and trenches follow the kind of coast. Ridges, fracture zones, abyssal
   hills, seamounts, plateaus, hotspot tracks, island arcs and continental fragments are laid out in
   the frame of the plates. Each enclosed sea is shallow or deep by the seed, unless the recipe
   sets it. A change of the coast can move such basins. Tracks, arcs and fragments stay at least
   300 m under water; only volcanoes stand islands on them.
7. **Climate** ([climate decisions](decisions/climate-and-water.md)). Two seasons. Winds follow
   pressure from latitude belts and from warm and cold land. Rain falls where air rises: on the
   equatorial trough, in storm tracks, in monsoons and on windward slopes. Ranges cast rain
   shadows, and cold currents dry subtropical west coasts. Runoff is rain less evaporation. Ice
   sheets grow where snow outweighs melt and flow under their weight.
8. **Lakes.** Depressions come from rifts, basins, dry interiors and ground that the ice of a
   colder age covered. Where inflow beats evaporation a lake overflows; otherwise it shrinks
   until they balance and is closed.
9. **Land cover** ([ADR-0168](adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md))
   gives each place its share of trees, grass, bare ground and wetland from climate and relief.
   Map symbols, and the single trees of local maps with pixels of 5 m or finer, stand on points
   fixed to the world ([ADR-0169](adr/0169-instances-stand-on-nested-world-fixed-cells.md)).

## Limits

- **Relief.** No moving continents and no land below sea level. Coarse meshes cannot hold
  Earth-scale valleys. Stitched relief loses rift valleys and the basins along ranges, and its
  local maps (level 3) still add their last detail by erosion.
- **Climate.** An explainable model of annual means from two seasons, not a weather or ocean
  simulation. Deserts and subtropical west coasts are too wet, subtropical east coasts and some
  rain shadows off ([accepted for now](decisions/climate-and-water.md#accepted-for-now)). Rain
  does not react to wonders. Round isolated high volcanoes it overshoots. Planet assumptions such
  as the axial tilt are fixed in code.
- **Ice.** No ice shelves and no sea ice. Mountain ice is drawn as snow and glaciers.
- **Lakes.** Levels are a steady annual balance. Lakes smaller than the mesh appear only on
  regional maps. Oxbow lakes hold no water balance.
- **Land cover.** No soils, fire, grazing or people. The world maps draw few wetlands, and
  floodplain marshes and tidal flats are missing. Single trees have one kind of crown.
- **Sea floor.** Plateaus and basins lie where the generated plates put them; use
  [sea profiles](world-geology.md#seas) to place one. The drawn floor is meant for 3.2M nodes and
  is softer on coarser meshes. Regional maps take it as it is.
- **Regional maps.** They take the planet's climate, corrected for height, and its rain. Map
  symbols and tree cover at forest edges can differ between levels.
