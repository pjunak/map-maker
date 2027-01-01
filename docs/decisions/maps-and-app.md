# Decisions: Maps, globe and the app

How planet and regional maps are coloured, shaded and inked, how they are shown and exported, and
what was rejected. How the terrain under a regional map is made is in
[regional maps](regional-maps.md).

## What holds now

- **Themes.** A theme says what a map shows. It is registered once (`adapters/map_views.py`) and
  drawn once on the world frame: atlas, relief, climate zones, land cover, volcanoes, rainfall,
  temperature, topographic, parchment, plates, sea-floor age, basins and geology. Regional maps
  draw atlas, relief, land cover, topographic and parchment.
- **Projections.** Any theme shows as a flat world, a globe or a polar view
  ([ADR-0087](../adr/0087-map-themes-and-projections.md)).
- **One map view** in the app, with drill-down from world to region, province and local, and
  inspection under the cursor ([ADR-0089](../adr/0089-one-map-view-with-drill-down-levels.md)).
- **Overlays** of a history build (kingdoms, towns, roads, names and more) and a political theme
  are drawn above any theme for a chosen year, in the app
  ([ADR-0171](../adr/0171-overlays-labels-and-history-themes-above-the-map-themes.md)). `world view`
  and `world region` do not draw them yet.
- **Files.** `world view` (image), `world globe` (`.glb` model), `world spin` (animated WebP), and
  the same from the app's Explore step.
- **The app** leads through six steps: Source map, Planet, Geology, Generate, Wonders, Explore
  ([ADR-0096](../adr/0096-guided-world-steps.md)).

Maps are derived. Display detail and display valleys are in no exported elevation, and smoothing a
picture is no evidence of better ground.

## D28 — how maps draw: colour, shading, rivers, lakes and display detail

### Colour

- Land colour is continuous: from aridity (rain over potential evapotranspiration) and from the
  temperature at the ground's height. One flat colour per biome read as patchwork
  ([report](../research/maps-and-app/2026-10-07-natural-map-rendering.md)).
- A regional map is as warm as the planet at its height. Display relief is corrected for
  temperature only about its own mean, because valley carving lowers that mean
  ([ADR-0107](../adr/0107-regional-temperatures-follow-height-above-the-planet.md)).
- Tints, contours and high rock see the tiles' height plus display relief about its own mean
  ([ADR-0119](../adr/0119-tint-display-relief-at-the-tiles-height.md)). Terrain position (valley to
  ridge) uses means over 3 and 15 km that reach past the window
  ([ADR-0120](../adr/0120-colour-nested-maps-by-the-same-terrain.md)).
- Above the treeline rock follows slope from gentle slopes on; below it only the steepest ground is
  bare; height alone draws none. Fitted to ESA WorldCover on the Alps and the Southern Alps
  ([ADR-0133](../adr/0133-rock-follows-slope-above-the-treeline.md)).

### Shading, and one tone across levels

Finer levels resolve steeper slopes, so colour and hillshade see slopes scaled to level 1
([ADR-0105](../adr/0105-regional-levels-see-level-1-slopes.md)).

- The factor is `((spacing + 300 m) / 5.3 km)^0.5`, as slopes steepen on Copernicus ranges. Below
  a 1 km mesh the exponent falls to 0.3 on fast-eroding ground
  ([ADR-0122](../adr/0122-display-detail-adds-earths-relief-below-each-mesh.md),
  [ADR-0132](../adr/0132-display-detail-grows-with-erosion-rate.md)).
- The hillshade counts the slope of relief smoothed over 2.5 km in full at every level and scales
  only the rest ([ADR-0116](../adr/0116-shade-level-one-slopes-in-full.md)). Colour scales the whole
  slope. Regions are shaded at 2.9 times their height, world maps at 13 times, and volcanoes on
  world maps at half their height, because they looked like glossy domes.
- **Result.** Before the erosion-rate rule, unshaded atlas levels lay within 1.0 luminance level
  of each other on steep ground and relief tints within 3.1, of 255
  ([report](../research/regional-maps/2026-11-09-nested-map-tone.md)). With it, local maps of fast
  ranges read 1.9–5.7 levels brighter than their province (ADR-0132).

Rejected: scaling by pixel size (slopes follow the level, not the pixel); exaggeration 1.3 at level
1 (provinces lost their relief); making fine relief tone-neutral in the hillshade (closed a gap at
one site and opened one at another).

### Display detail and valleys

Detail is added where a mesh is smoother than Earth.

- It adds Earth's relief about the level's spacing and every coarser one, where the window lacks it:
  rms `0.115 (1 − exp(−t / 0.22))` per spacing at resolved slope `t`, from five Copernicus ranges
  ([ADR-0122](../adr/0122-display-detail-adds-earths-relief-below-each-mesh.md)). It grows with the
  ground's erosion rate, from basins dated by cosmogenic ¹⁰Be, with the parent's uplift standing in
  for the rate ([ADR-0132](../adr/0132-display-detail-grows-with-erosion-rate.md)).
- It is ridged gradient noise, each octave on its own turned lattice. Value noise on one lattice
  drew square blocks about 10 km wide and straight creases
  ([report](../research/regional-maps/2026-11-11-lattice-blocks-in-display-detail.md)).
- Valleys are carved on routing cells a third of the level's mesh spacing, whatever the pixel, and
  cut at most 20 times the detail ([ADR-0118](../adr/0118-carve-display-valleys-at-their-level.md),
  [ADR-0121](../adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md)). Carved on pixels
  they drew straight grooves and changed tone with the pixel size.
- Valleys follow drainage area, not climate: at a given erosion rate relief does not follow aridity
  ([report](../research/maps-and-app/2026-11-12-intermittent-rivers-and-valleys-by-climate.md)).
- **Against Earth drawn alike** at the app's pixel sizes, slopes are 0.80–1.14 of fast ranges'
  ([report](../research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md)).

Rejected: detail height shrinking with the spacing (maps looked smooth, ADR-0117 superseded);
detail about the window's own spacing only (levels no longer nested); noise alone in place of
valleys (speckle); steeper region maps alone, which came nearer Earth's relief but read up to 8.6
levels darker than their provinces
([report](../research/regional-maps/2026-11-11-region-relief-about-its-mesh.md)).

### Rivers

- **Which.** A river is drawn where it gathers the water of a given area of land at the planet's
  mean runoff: 25,000 km² on world maps (`--river-km2`), 2,000, 200 and 20 km² on regions, provinces
  and local maps ([ADR-0134](../adr/0134-maps-draw-rivers-by-the-water-they-gather.md)). On Earth,
  rivers chosen by area are as dense in every climate and three quarters dry in deserts; chosen by
  discharge their density grows as runoff^0.58 (HydroRIVERS).
- **Which water.** The climate the maps colour, not the runoff the relief eroded under. Climate
  passes do not converge, and river density then ranks with the shown runoff at 0.83 instead of
  0.71 (Earth 0.86) ([ADR-0137](../adr/0137-maps-draw-rivers-by-the-present-climate.md)).
- **Dry rivers** are dashed, at 0.6 of a river's ink. A river is dry where its basin runs off less
  than the runoff at which half of Earth's rivers of its size run dry for a month a year (GIRES). It
  is drawn from the threshold area on
  ([ADR-0135](../adr/0135-intermittent-rivers-are-drawn-dashed.md),
  [ADR-0136](../adr/0136-world-maps-draw-intermittent-rivers.md)). `rivers.geojson` holds only
  rivers that run all year.
- **Width** is at least the channel's, 4.8 √Q metres; narrower rivers taper against a fixed
  10,000 m³/s. Taper against the window's largest river let one river change another's width.
- The atlas hides rivers under perennial snow by the share the snow covers.

### Meanders and oxbow lakes

- Bends are sine-generated curves about the river's routed path, smoothed over half a wavelength.
  Landmarks half a wavelength apart fix each bend to the place, so overlapping maps wind alike
  ([ADR-0128](../adr/0128-meanders-that-agree-between-overlapping-windows.md)). Bends set off along
  each pixel step's normal had crossed into tangles.
- Bends swing 0.85–2.0 rad times a reach factor of 0.7–1.05, at most 1.95. Rivers then run 1.52
  times their valley, the median of eight Earth reaches
  ([ADR-0131](../adr/0131-meanders-as-sinuous-as-earths.md)). Swings skewed to open bends missed
  Earth's sinuosity; swings up to 2.1 made loops meet.
- Oxbows: 0.2 for each wavelength of channel (Earth 0.22), from each bend's identity, with water
  from P/PET 0.2 to 0.5 on ([ADR-0127](../adr/0127-oxbow-lakes-beside-meandering-rivers.md)). They
  are drawn, not routed.

### Coasts, lakes and dunes

- Coasts are anti-aliased by each pixel's share of land; a hard mask drew stair-steps. Lake shores
  are softened the same way. Which lakes exist is [D30](regional-maps.md).
- Closed lakes are drawn as saline water. Only dry closed hollows are playas: mottled crust, clay
  and damp mud.
- Linear dunes follow noise fixed to the world, averaged 30 km along the wind, and fade out where
  pixels cannot resolve their 2.5 km spacing. A phase measured from the window's corner drew whorls.

### Globe, models and speed

- Globe and polar views are drawn by compiled kernels from the mip-mapped world image, about 10 ms a
  frame ([ADR-0101](../adr/0101-interactive-globe-views.md)). A cube map, a tile pyramid and a GPU
  widget were not needed.
- Opened regional maps lie over the globe, deepest on top, fading out over the last 4 % of their
  radius ([ADR-0103](../adr/0103-regional-detail-on-the-globe.md)). Zoom stops at 16× on planet
  ground and goes on inside an opened map until its pixels fill the screen's
  ([ADR-0104](../adr/0104-zoom-the-globe-into-regional-maps.md)). A fixed higher limit only
  magnified blur. The cursor reads the deepest map that is fully drawn there.
- Globe models keep the map from 60° N to 60° S and put azimuthal images on the poles; one image
  for the whole sphere drew streaks there
  ([ADR-0102](../adr/0102-globe-models-in-gltf.md)). Regional maps are opaque surfaces lifted
  0.2 mm a level, because viewers sort blended surfaces wrongly
  ([ADR-0111](../adr/0111-regional-maps-in-globe-models.md)).
- A turning globe is an animated WebP: 4.4 MB where a GIF took 29 MB and an animated PNG 49 MB.
  Video needs an encoder dependency ([ADR-0110](../adr/0110-spinning-globes-as-animated-webp.md)).
- The app draws a theme when it is first chosen, then keeps it; drawing all of them first took 11 s
  ([report](../research/maps-and-app/2026-10-15-first-map-and-wonder-pass-speed.md)). Maps are
  2,048 pixels wide up to 400,000 nodes and 4,096 above. Redrawing at 4,096 on every zoom was
  rejected: 25 s and 5.1 GB for the atlas of a 200,000-node planet.

### What would reopen D28

Colour thresholds set anew on Earth drawn alike, which would let every level take Earth's full
slopes; climate passes that settle, so relief and maps share one climate; or planet relief that
resolves what display detail now stands in for. Relief between planet nodes is linear on purpose:
cubics and a twist came no closer to real ground ([T22](relief.md#t22---draw-planet-relief-between-nodes-with-cubics-or-along-a-twist)).

## Trials that failed

The rejected alternatives stand under their subject in D28. Trials about drawn water have their own
numbers in [regional maps](regional-maps.md#trials-that-failed): T28 (small lakes), T29 (oxbows),
T30 (meanders), T34 and T35 (confluences).

## Accepted for now

- **Region maps of the fastest ranges** draw 0.51–0.63 of the relief that Earth's fast basins have
  about a 5 km mesh. Region and province then stand equally far from Earth; see "What would reopen".
- **A local map magnified** below a third of its spacing shows no finer forms.
- **Close-ups of world maps** of Standard planets show facets between nodes.
- **Dashes of a dry river** start where each map's line starts, so they differ between overlapping
  maps. Rivers that run dry by chance, at 50–300 mm of runoff, are drawn in full.
- **Snow and treeline** were not measured against Earth, nor rock in cold deserts.
- **Memory.** A build that draws every map 4,096 pixels wide takes 5.5 GiB even at 50,000 nodes
  (1.9 GiB at 2,048)
  ([report](../research/engineering/2026-12-02-planet-build-memory.md)). Saving maps of a planet
  already made is not covered by the memory check.
- **The Geology step:** a river's name is cut where it reaches the map's edge, and the legend fills
  four lines. Seen before the labels were reworked on 2027-01-01, not looked at since.
