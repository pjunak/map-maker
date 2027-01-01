# Decisions: Maps, globe and the app

## D28 — scientific colour maps, shaded relief and scale-aware water display

**Disposition and conclusion**

**Used** derived previews and large-water visibility rules. Map themes (atlas, topographic,
parchment, thematic) are registered once and shown in flat, globe and polar projections
([ADR-0087](../adr/0087-map-themes-and-projections.md)). Real small-river generation remains
**planned**. Display smoothing or hidden channels cannot establish better ground. Scientific
plots and illustrated presentation have separate purposes.

**2026-10-12:** ridged display detail is damped by a continuous slope; damping by the
sign-flipping ridged gradient had drawn scarps along the value-noise lattice.

**2026-10-15:** the app draws a planet's themes on demand: Generate and Apply draw the map
shown, and others are drawn in the background when first chosen and kept; builds still write
every theme.

**2026-10-17:** atlas and relief images anti-alias coasts by each coast pixel's supersampled
share of land, with the other side's colour taken from its neighbours; regional lake shores are
softened as world lakes are. A hard pixel-centre mask had drawn coasts as pixel stair-steps.

**2026-10-17:** globe and polar views are drawn by compiled per-pixel kernels: the world-frame
image is box-filtered east-west by `1/cos φ` and mip-mapped, and each pixel blends the two
levels its ground footprint needs, so a frame takes about 10 ms and coasts no longer shimmer; a
cube map, a tiled level-of-detail pyramid and a GPU widget were not needed
([ADR-0101](../adr/0101-interactive-globe-views.md)). Maps are also saved as glTF globe models
(`.glb`): the map unchanged from 60° N to 60° S and azimuthal images on the polar caps, because
one equirectangular texture drew radial streaks around the poles in three.js
([ADR-0102](../adr/0102-globe-models-in-gltf.md)).

**2026-10-18:** world-map hillshade sees volcano edifices, drawn at pixel scale, at half their
height: the 13x exaggeration that brings out mesh-smoothed relief shaded them as glossy domes.
Thirty per cent read flat on Aethelara. Wonders keep full shading.

**2026-10-18:** the app draws maps of meshes finer than 400,000 nodes (Detailed and Fine) 4,096
pixels wide, so zoomed globes and maps show their valleys; Quick and Standard keep 2,048, about
three pixels per mesh spacing. Drawing 4,096-pixel maps in the background whenever a view zooms
in was not chosen: on a 200,000-node planet the atlas took 25 s instead of 9 s and its shared
inputs peaked at 5.1 GB (0.35 GB held at 2,048, 1.3 GB at 4,096). Regional rivers are drawn at
least as wide as their channel (4.8 sqrt(Q) m, Leopold and Maddock), and narrower ones taper by
discharge against a fixed 10,000 m3/s instead of the window's largest river, which had kept
every big river two pixels wide at any zoom and let other rivers change a river's width.

**2026-10-18:** regional meanders are laid about each river's valley line, its routed pixel path
smoothed over half a wavelength, as sine-generated curves in closed form; each bend draws its
own swing, scaled by reach, and the swing shrinks where the valley line turns tightly. Offset
along each pixel step's normal, they had crossed into tangles once a 1,500 m3/s river reached a
39 m-pixel local map, and reaches too steep or too small to meander had drawn a pixel-scale
wobble; they now follow the routed path. The meander-belt wander was dropped, since the routed
path already wanders, and rivers join a meandering river where it is drawn.

**2026-10-18:** globe and polar views show the opened regional maps of the shown theme over the
planet map, sampled through each window's azimuthal equidistant mapping with its own mip levels,
fading out over the outer 4% of the radius, the deepest level on top; pixels coarser than a
world texel skip them, and a draped region's outline gives way to its map once that shows in
full ([ADR-0103](../adr/0103-regional-detail-on-the-globe.md)). Drawing regional themes on
demand for the globe was not chosen: it would queue slow regional rendering with the globe's
frames.

**2026-12-15:** Globe and polar inspection uses the deepest fully drawn regional
map under the cursor. A blended colour has no single elevation. At a faded edge
inspection falls back to the parent map, and during the fade from the planet
it keeps the planet readout ([ADR-0103](../adr/0103-regional-detail-on-the-globe.md)).

**2026-10-18:** the globe zooms past 16x only towards ground inside an opened regional map,
until the finest one there shows a texel per screen pixel: 37.5x for a 150 km province and
187.5x for a 30 km local window on Aethelara in a 1,000-pixel-tall view; zooming out and turning
are unrestricted, and `world view` stays at 16x
([ADR-0104](../adr/0104-zoom-the-globe-into-regional-maps.md)). A fixed higher limit was not
chosen: it magnifies the planet map into blur away from the windows. Double precision keeps
screen positions within a ten-thousandth of a pixel at such zooms, even at the poles.

**2026-10-18:** nested regional windows agree in tone. Finer levels resolve steeper slopes
(median 1.9x region to province and 2.1x province to local on Aethelara, but 1.1x for half-width
pixels at one level), so with level-blind slope thresholds and hillshade a local window drew its
mountains brown and 10 levels of luminance darker than the province. Colour, hillshade,
waterfalls and sand seas now see each window's slopes scaled to the level-1 mesh by
`(spacing / 5 km)^0.5`, with hillshade exaggeration 2.9 at level 1 (1.3 at province, 0.58
local); terrain position takes its 3 and 15 km means over the window's disc only, since display
relief outside it had made a 30 km window read as ridge and its plains pale. Local minus
province luminance over shared ground went from +2.5 (steep ground −8.9, gentle +6.9) to −0.9
(+1.5, −1.0) on v10 tiles, and from +9.7 to −0.1 on v11 tiles
([ADR-0105](../adr/0105-regional-levels-see-level-1-slopes.md)). Scaling by pixel size was not
chosen: slopes follow the level, not the pixel. Keeping exaggeration 1.3 at level 1 was not
chosen: provinces lost their relief.

**2026-10-18:** every regional level is as warm as the planet at its height. Level parents had
sampled the planet's temperatures, which hold at the planet surface, but windows lapse-corrected
them from the coarser tiles, so on Aethelara a province was 6.5 °C too warm on level-1 mountains
1 km above the planet surface. That had browned its forests through higher evapotranspiration.
Colour also lapse-corrected the mean of display relief, which valley carving lowers 750 m below
level-1 tiles on steep ground, warming the region's mountains by 5 °C. Colour now lapse-corrects
display relief only about its own mean over a mesh spacing. Province minus region luminance on
the steepest 30 % went from +5.0 to +10.3, and on the gentlest from −2.9 to +0.8. The province
is brighter because its tiles stand 455–722 m above the region's in 5 km means above 3 km
height, and it draws them colder
([ADR-0107](../adr/0107-regional-temperatures-follow-height-above-the-planet.md)). Fixing only
the display was not chosen: its closer agreement came from the too-warm province offsetting the
higher tiles.

**2026-10-19:** a globe or polar view can be saved turning once as an animated WebP
(`world spin`, Explore step): full colour and 4.4 MB for the app's 120-frame, 720-pixel turn,
where an animated GIF took 29 MB and an animated PNG 49 MB; video was not chosen because it
needs an encoder dependency ([ADR-0110](../adr/0110-spinning-globes-as-animated-webp.md)).

**2026-10-19:** regional linear dunes follow the zero contours of world-anchored noise at the
2.5 km dune spacing, averaged over 30 km along the wind (line integral convolution, Cabral and
Leedom 1993). A phase measured across the wind from the window's corner, with varying spacing,
had drawn rings and whorls and changed with the window. Dunes fade out where pixels cannot
resolve their spacing.

**2026-10-20:** globe models saved from the app carry the opened regional maps as opaque
surfaces lifted 0.2 mm per level above the 1 m globe, their rim fade drawn into their images
against what lies below; blended surfaces were not chosen because three.js sorts them by object
and would draw a region over its province
([ADR-0111](../adr/0111-regional-maps-in-globe-models.md)).

**2026-11-09:** colours and hillshade count the slope of display relief smoothed over 2.5 km in
full at every level and scale only finer slopes to level 1. Scaled whole, the gradient flattened
the mountain flanks every level resolves: on Aethelara's steepest range the hillshade averaged
0.62, 0.78 and 0.86 at the region, province and local level, and each finer map read 3-11
luminance levels brighter; now 0.62, 0.60 and 0.59. A lower exponent matched tones worse
([ADR-0116](../adr/0116-shade-level-one-slopes-in-full.md),
[report](../research/regional-maps/2026-11-09-nested-map-tone.md)).

**2026-11-09:** display detail height shrinks as spacing^0.5, the counterpart of the slope
factor, instead of spacing^1.2; its slopes had eased with each finer level and were scaled down
again, so texture fell about threefold per level and local maps looked smooth (a volcano's local
map had a twelfth of its region's texture). Texture is now nearly constant across levels
([ADR-0117](../adr/0117-display-detail-steepens-like-resolved-relief.md)).

**2026-11-09:** display valleys are carved on cells a third of the mesh spacing and widened over
1.3 of them instead of at the pixel size; finer pixels had drawn denser, narrower gorges, and
the steepest range's local map read 9.5 luminance levels darker at a fifteenth of its spacing
than at a third. Maps now keep their tone within 1.1 levels; three detail octaves instead of
five changed nothing ([ADR-0118](../adr/0118-carve-display-valleys-at-their-level.md)).

**2026-11-09:** regional tints, contours, the parchment theme and the atlas's high-altitude rock
see the tiles' height plus display relief's departure about its own mean, as the climate has
since ADR-0107; display relief stood up to 1.4 km below the tiles at level 1, 0.7 km at level 2
and 0.3 km at level 3, so unshaded, finer relief-theme maps read up to 5.5 levels brighter than
the level above on steep ground, now within 3.1
([ADR-0119](../adr/0119-tint-display-relief-at-the-tiles-height.md)). Terrain position's means
reach past the window, moved as the planet's surface beyond it moves them, its 15 km term reads
that height, and colours see the whole slope scaled to level 1 while the hillshade keeps the
split; over the window's disc alone a local map's 15 km means were mostly its own mean, so
unshaded atlas levels differed by up to 4.2 levels on steep ground, now within 1.0
([ADR-0120](../adr/0120-colour-nested-maps-by-the-same-terrain.md)). Making relief finer than
2.5 km tone-neutral in the hillshade, against the broad relief's light or the tiles', was
rejected: it closed the remaining 2-level gap at one site and opened one at another
([report](../research/regional-maps/2026-11-09-nested-map-tone.md#drawn-provinces-fine-relief-in-the-hillshade)). Maps
drawn coarser than a third of their spacing carve valleys on the level's cells too, each pixel
taking the mean of the cells in it, so a province at two thirds reads at most 0.9 levels
brighter than at a third instead of 2.2
([ADR-0121](../adr/0121-carve-display-valleys-on-level-cells-at-any-pixels.md)).

**2026-11-09:** drawn through the app's shading beside Copernicus ranges, region and province
maps have about three quarters of Earth's colour slopes and local maps of threshold ranges 1.6
times, because display detail and the slope factor assume slopes steepen ×2.24 per level where
Earth's steepen ×1.2–1.9 below province pixels; an Earth-fitted slope factor with detail held at
threshold slopes was not adopted: the steepest range's local map read 3.3 levels darker than its
province ([report](../research/regional-maps/2026-11-09-province-slopes-against-earth.md)).

**2026-11-10:** display detail adds Earth's relief about each level's mesh spacing and every
coarser level's (rms `0.115 (1 − exp(−t / 0.22))` per spacing at resolved slope `t`, on five
Copernicus ranges at 200 m to 5 km) where the window's relief lacks it, valleys cutting up to 20
times it, and the slope factor is `((spacing + 300 m) / 5.3 km)^0.5`; relief about the mesh went
from 0.67, 0.92–1.15 and 1.91–2.08 of Earth's at the region, province and local level to 0.76,
0.90–1.09 and 1.18–1.45. Detail about the window's own spacing alone broke nesting, and noise
carrying the relief drew speckle instead of valleys
([ADR-0122](../adr/0122-display-detail-adds-earths-relief-below-each-mesh.md)). The Annapurna
and Taiwan carry 1.11–1.14 times that law and the Zagros, Apennines and Nevada 0.79–0.83;
neither the slope nor the relief over five or ten spacings explains it, so no erosion-rate term
was added ([report](../research/regional-maps/2026-11-09-province-slopes-against-earth.md#what-remains)).

**2026-11-10:** meandering rivers leave oxbow lakes: each bend, identified by its landmark and
count, holds one with chance 0.2 per wavelength of its channel, a loop of the sine-generated
curve turning 1.0-1.9 radians each way, a median 10 channel widths long and 0.3-0.7 of the
river's width, placed within the bends' amplitude plus a wavelength of the valley line and drawn
as a water line where it clears the rivers; it holds water from P/PET 0.2 to 0.5. Along ten of
Earth's meandering rivers (ESA WorldCover) a median 0.22 oxbows lie beside each wavelength of
channel, 9 widths long and 0.4 wide. Loops at cut-off (1.6-2.4 radians) were too closed, and a
narrower belt drew too few (T29,
[ADR-0127](../adr/0127-oxbow-lakes-beside-meandering-rivers.md)).

**2026-11-10:** overlapping maps draw a river's meanders alike: windows take a level parent's
drainage counted once per node, as the planet counts it, where the parent had weighted its own
nodes by runoff and changed a river's drainage by up to 10 % with where its rim cut it;
landmarks lie half a wavelength apart, the bend rate eased through them along a monotone cubic
and the river's own wavelength stretched by 1.07, and reaches' swings come from marks smoothed
over 1.5 wavelengths. Overlapping province maps 12 km apart draw 0.991 of their meanders within
a pixel (0.911) and 0.95 of their oxbow pixels (0.73), 25 km apart 0.959 (0.696) and 0.87
(0.35); half-bends vary in length by 0.29 of their mean, against 0.34-0.61 on eight of Earth's
rivers (WorldCover) and 0.11 before. A rate fitted per stretch made loops meet (T30,
[ADR-0128](../adr/0128-meanders-that-agree-between-overlapping-windows.md)).

**2026-11-11:** where a window's inherited river leaves across its routing rim nearer to where
parent rivers enter than to where they leave, the rim within a parent spacing of that point is
closed like an entry wall and the water routed again; on a level basin plain the planet's
channel had crossed a local map's rim a kilometre from the parent's river, and the map let a
28,000 km² river straight back out. 3 of 25 big inflows in twelve windows had leaked, all on
that plain ([ADR-0129](../adr/0129-inherited-rivers-do-not-leave-beside-their-entry.md)).

**2026-11-11:** every level weights inherited drainage by runoff, as the planet eroded: tiles
take the planet's rivers in, wall their entries and cut their channels by the planet's
runoff-weighted drainage, level parents route it alongside unweighted drainage, and windows draw
each river's width, meanders and oxbows from the runoff it gathers while picking rivers by area.
For Aethelara's rivers over 10,000 km² weighted drainage is a median 0.26 of unweighted
(0.05-3.5); the basin plain's river is drawn at 821 m³/s instead of 283 and the dry interior's
at 537 instead of 4,571 ([ADR-0130](../adr/0130-weight-inherited-drainage-by-runoff.md)).

**2026-11-11:** regional bends swing 0.85-2.0 radians times a reach factor of 0.7-1.05, at most
1.95, instead of 0.7-1.8 times 0.55-1.05: measured alike (channel over a valley line smoothed by
a wavelength), eight of Earth's meandering reaches (ESA WorldCover) run a median 1.52 times
their valley (1.28-1.75) and drawn rivers ran 1.27, now 1.52; Earth's tightest tenth of
half-bends reach 1.6-2.3 times their chord, drawn 2.0. Swings skewed towards open bends matched
Earth's median half-bend but not its sinuosity, and swings up to 2.1 made loops meet
([ADR-0131](../adr/0131-meanders-as-sinuous-as-earths.md)).

**2026-11-11:** Earth's relief about a band grows with the ground's erosion rate: in 1,826
basins dated by cosmogenic 10Be (OCTOPUS, Copernicus DEM) it is the law times 0.89, 1.19 and
1.55 about 200 m, 1 km and 5 km from 0.10, 0.57 and 1.4 mm/yr up, divided by 1.19, 1.16 and 1.39
for each tenfold slower rate, the parent's uplift standing in for the rate; below a 1 km mesh
slopes are taken to steepen x1.61 on slow ground and x1.33 on fast ground (x1.6 and x1.33 in the
basins). The steepest province went from 25.4 to 27.9 degrees on ground with over 1.6 km of
relief (Annapurna 30.0) and local maps of fast ranges from 1.3-1.4 to 1.2-1.25 times Earth's
relief at their rate; with ADR-0122's slope factor, their local maps read up to 5.7 levels
brighter than their province
([ADR-0132](../adr/0132-display-detail-grows-with-erosion-rate.md)).

**2026-11-11:** region maps of fast ranges carry 0.5-0.6 of Earth's relief about their 5 km mesh
at their rate: a band's noise puts 0.53-0.58 of its rms about its mesh (0.31-0.51 at finer
bands), and only province and local valleys, cutting into coarser bands' relief, make up the
rest. Dividing the 5 km band's noise by that share or carving region valleys on a ninth of the
spacing brought regions to 0.81-0.96 but darkened them against their provinces by up to 8.6
luminance levels; drawn alike beside the Annapurna and Taiwan, region and province maps both
carry three quarters of Earth's colour slopes, so no change was adopted
([report](../research/regional-maps/2026-11-11-region-relief-about-its-mesh.md)).

**2026-11-11:** display detail is gradient noise, each octave on its own turned lattice: as
value noise on one lattice, ridged detail drew square blocks and straight creases, north-south
and east-west near the equator and the poles (about 10 km blocks on local maps of a range 2
degrees from the equator). It draws 0.8 of each band's deficit, so as much lies about the mesh
as with value noise; region maps keep their relief and provinces and local maps gain 2-11 %
([lattice blocks](../research/regional-maps/2026-11-11-lattice-blocks-in-display-detail.md)).

**2026-11-11:** drawn alike at the app's pixel sizes, Aethelara's slopes are 0.80-1.14 of fast
ranges' at every level (three quarters only at an eighth of the spacing); above the treeline
rock follows slope from gentle slopes on, fitted to ESA WorldCover on the Alps and the Southern
Alps, and height draws none ([ADR-0133](../adr/0133-rock-follows-slope-above-the-treeline.md),
[Earth's slopes and rock](../research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md)).

**2026-11-11:** regional maps draw rivers by runoff-weighted drainage, as the planet's maps do,
at 2,000, 200 and 20 km² of land at the mean runoff on regions, provinces and local maps; on
Earth (HydroRIVERS) area-chosen rivers are as dense in every climate and three quarters dry in
deserts, discharge-chosen ones grow denser as runoff^0.58; overlapping maps agree better and
levels nest more closely; the atlas hides streams under perennial snow
([ADR-0134](../adr/0134-maps-draw-rivers-by-the-water-they-gather.md), [rivers by
runoff](../research/maps-and-app/2026-11-11-rivers-by-runoff.md)).

**2026-11-12:** rivers that run dry part of the year are drawn dashed once they drain a level's
threshold area, where their basin runs off less than the runoff at which half of Earth's rivers
of their size run dry for a month a year (GIRES; 249 mm at 18 km² to 8.5 mm at 560,000 km²);
display valleys stay carved by drainage area, as at a given erosion rate relief about a mesh
does not follow aridity (2,215 dated basins, CHELSA)
([ADR-0135](../adr/0135-intermittent-rivers-are-drawn-dashed.md), [intermittent
rivers](../research/maps-and-app/2026-11-12-intermittent-rivers-and-valleys-by-climate.md)).

**2026-11-12:** the world maps draw rivers that run dry part of the year dashed once they drain
`river_km2`, as regional maps do: arid land had shown under half its rivers of that size, and by
basin runoff the world map now dashes 0.77 of the length under 30 mm a year (Earth 0.64–0.94)
and 0.40 at 30–50 mm (0.46), though none at 50–300 mm, where a share of Earth's runs dry by
chance; each reach is drawn as the node it flows out of runs, and regional maps count water by
the planet's land mean runoff instead of a fixed 300 mm
([ADR-0136](../adr/0136-world-maps-draw-intermittent-rivers.md), [world
maps](../research/maps-and-app/2026-11-12-intermittent-rivers-on-the-world-maps.md)).

**2026-11-12:** regional maps choose, size and call rivers dry by the present climate's runoff,
which the maps colour, while tiles keep eroding by the runoff weights: climate passes do not
converge (each moves the relief about 500 m rms and a fifth of the land's runoff over twofold),
and over 300 km cells river density then ranks with the shown runoff at 0.83 against 0.71 by the
weights (Earth 0.86, HydroRIVERS); world and regional maps call the same rivers dry over 0.997
of the world map's river length
([ADR-0137](../adr/0137-maps-draw-rivers-by-the-present-climate.md), [rivers and the climate the
maps show](../research/maps-and-app/2026-11-12-rivers-and-the-climate-the-maps-show.md)).

**Evidence / reason to revisit**

[Colour ramp](../research/maps-and-app/2026-09-03-elevation-colour-ramp.md), [straight display
lines](../research/regional-maps/2026-10-12-straight-display-lines.md), [relief
research](../research/maps-and-app/2026-09-03-cartographic-relief-style.md), water
display, [first map
speed](../research/maps-and-app/2026-10-15-first-map-and-wonder-pass-speed.md), [nested
levels](../research/regional-maps/2026-10-19-nested-regional-levels.md), [oxbow
lakes](../research/regional-maps/2026-11-10-oxbow-lakes-beside-meandering-rivers.md), [meanders that
agree](../research/regional-maps/2026-11-10-meanders-that-agree-between-overlapping-windows.md), [inherited
rivers](../research/regional-maps/2026-11-11-inherited-rivers-that-drained-back-out.md), [runoff-weighted
drainage](../research/regional-maps/2026-11-11-runoff-weighted-inherited-drainage.md), [meander
sinuosity](../research/regional-maps/2026-11-11-meander-sinuosity.md), [lattice
blocks](../research/regional-maps/2026-11-11-lattice-blocks-in-display-detail.md), [Earth's slopes and
rock](../research/regional-maps/2026-11-11-earth-slopes-and-rock-at-every-level.md), [rivers by
runoff](../research/maps-and-app/2026-11-11-rivers-by-runoff.md), [intermittent
rivers](../research/maps-and-app/2026-11-12-intermittent-rivers-and-valleys-by-climate.md), [intermittent rivers on the
world maps](../research/maps-and-app/2026-11-12-intermittent-rivers-on-the-world-maps.md), [rivers and the climate the
maps show](../research/maps-and-app/2026-11-12-rivers-and-the-climate-the-maps-show.md). Fine river visibility only after
**M6** hydrology is resolved; political and civilization views need overlays above a theme
(D35).
