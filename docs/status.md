# Current status

What works now, how well, and the main limits. The [plan](strategy/README.md) owns the order of
work, [TODO](../TODO.md) the backlog, the [decision pages](decisions/README.md) the reasons and
the [research index](research/README.md) the measurements.

Everything is experimental. Generated terrain and history are plausible, not real. Figures are
from planets of 3.2 million nodes (about 12 km apart) of the owner's world unless stated.

## Source map and geography

- **Source map.** An SVG world is kept as drawn, with continents, islands, radius and frame, and
  saved as one `.world.json`. Only full-sphere equirectangular maps can be imported, and a world
  must be complete before it can be saved.
  [World guide](terrain-worlds.md), [decisions](decisions/authoring.md).
- **Geographic context.** A separate tool measures coverage, connected water, distance to the shore
  and exposure on a grid. The planet does not read it. [Context guide](world-context.md).
- **Geology and drawn features.** A recipe sets regions, sea profiles and drawn ranges, rivers and
  lakes, edited on the map and checked as a build checks them. In the second build of a coast with
  180 drawn inlet rivers, 173 were honoured. What a mesh is too coarse for is reported, not forced.
  A range beside a plate belt is held down in places by the belt's rivers.
  [Geology guide](world-geology.md), [decisions](decisions/authoring.md),
  [accepted limits](decisions/authoring.md#accepted-for-now).

## Planet

- **Eroded relief** (the default). Uplift from plates or the recipe, cut by 30 million years of
  river erosion, on up to 4 million nodes; 3.2 million take about 8 minutes and 7 to 8.4 GiB.
  Heights and slopes match Earth in most gates, but valleys have too little common direction
  (coherence 0.24, Earth 0.33). In a blind quiz of 24 pictures, half of them Earth, the owner had
  all 24 right.
  [Planet guide](world-planet.md), [decisions](decisions/relief.md).
- **Stitched relief** (`--relief stitched`, command line only). The same broad heights with shapes
  from patches of Earth's land; about half a minute more. It looks more like Earth: coherence
  0.285, and a language model had 17 of 24 inland pictures without volcanoes right (24 with coasts
  and volcanoes, before volcanoes had Earth's sizes). It loses rift valleys and the basins along
  ranges, and slopes are somewhat gentle (90th percentile 0.019, Earth 0.022).
  [Decisions](decisions/relief.md),
  [report](research/relief/2026-12-29-stitched-relief-on-the-whole-planet.md).
- **Sea floor.** Depth by crust age, margins by the kind of coast, and ridges, fracture zones,
  plateaus, tracks, arcs and fragments in the frame of the plates. Depths past the shelf lie
  inside or just past Earth's ranges. The shelf share (5.9 and 4.7 % on two seeds, Earth 7.1) and
  the share at 200 to 3,000 m (6.4 and 6.0 %, Earth 8.5) are too small.
  [Decisions](decisions/sea-and-coast.md).
- **Coast step.** Adds inlets, headlands, coves and islands at a chosen strength and saves a new
  drawing with its world and geology. On the next build 82 % of the inlets keep their river, as 81 %
  do on Earth. Wonders and history are not carried over.
  [Guide](world-planet.md#improve-a-planets-coast), [decisions](decisions/sea-and-coast.md).
- **Climate.** Two seasons of wind, rain, runoff, snow and ice sheets, Köppen zones and land
  cover. Of 21 regions compared with Earth's rain, 15 pass. Deserts and subtropical west coasts
  are too wet, subtropical east coasts too dry, and mountain ice had about three times Earth's
  volume when last measured, with an older climate. No ocean model, sea ice or ice shelves.
  [Decisions](decisions/climate-and-water.md).
- **Water.** Rivers with discharge, and lakes that are open or closed by their water balance. Lakes
  are about as many as on land that Earth's ice left. Levels are annual; no land lies below
  sea level. [Decisions](decisions/climate-and-water.md).
- **Volcanoes and wonders.** Ordinary volcanoes have Earth's sizes, so most show only on regional
  maps. Nine kinds of wonder are placed by hand, at random or from suggested sites, fresh or aged,
  and can change without a new erosion. The climate does not react to them.
  [Wonder guide](wonders.md).

## Maps

- **Map views and globe.** Thirteen themes as a flat map, globe or polar view; also glTF models and
  spinning globes. On standard builds close views show the mesh's facets; zoom to a region for more.
  [Guide](world-planet.md#views-of-a-saved-build), [decisions](decisions/maps-and-app.md).
- **Regional maps.** Three nested levels (5 km, 1 km, 200 m) from cached tiles. Finished
  province maps of the same steep ground agree within 0.5 to 1.5 m RMS, though the raw tiles under
  them differ by 19 to 100 m. Region maps of the fastest-rising ranges draw 0.6 of the relief
  Earth's have. Regions and provinces of a stitched planet read Earth's ground and need a
  205 MB file that Git does not carry.
  [Guide](world-planet.md#zoom-into-regional-province-and-local-detail),
  [decisions](decisions/regional-maps.md).
- **Scorecard.** `python -m benchmarks.planet.scorecard BUILD` scores relief and sea floor against
  Earth. Stitched builds pass 17 and 18 of 22 gates on two seeds. Both miss the shelf share and the
  shares and depths of the upper sea floor; the first seed also misses high ground on one
  landmass. Water, climate and regional maps are not scored.
  [Benchmarks](../benchmarks/README.md), [accepted for now](strategy/accepted-for-now.md).

## History and play

- **Generated history.** Peoples, towns, kingdoms, wars, faiths and persons over 3,000 years on a
  planet build, in 27 minutes and 5.6 GB, with pages (6 minutes), search, map overlays and a
  comparison of two builds. Events can be set by hand and towns warded. Villages, holders of
  offices and sites are not built, and a scenario has one people with default traits.
  [History guide](world-history.md), [decisions](decisions/living-world.md),
  [board](strategy/living-world/work/README.md#board).
- **Campaign.** A campaign keeps the day of play, the party's place, a forecast the game master can
  shift or cancel, 66 kinds of local event for towns, and a journal of what was told. Apart from the
  forecast, nothing the party does changes the world yet.
  [Guide](world-history.md#play-a-campaign).
- **Players' version.** An export of only what the party knows, checked for leaks, with land it
  does not know left blank on maps. It takes nothing back that an earlier version gave.
  [Guide](world-history.md#give-the-players-what-they-know).

## Desktop app

Six guided steps from source map to exploring the planet, with geology, seas, structures and wonders
edited on the map, regional zoom, export and history layers. A finished build opens again without
generating it. The app cannot choose stitched relief or the other command-line settings, change the
wonders of an opened build, or show two planets side by side.
[World guide](terrain-worlds.md#the-steps), [planet guide](world-planet.md#in-the-desktop-app).

## Versions

| Part | Algorithm | File format |
|---|---|---|
| Planet relief | `sphere-mesh-stream-power-v73` | planet build 2 |
| Stitched relief | `earth-patches-v3` | |
| Climate | `planet-climate-v14` | |
| Regional tiles and maps | `planet-blended-tiles-v48` | region 1 |
| Coast step | `inlets-headlands-coves-and-islands-v3` | |
| Natural features | `planet-features-v1` | features 1 |
| Geographic context | `spherical-geography-v5` | context 4 |
| World, geology, wonders | | 1, 3, 2 |
| History step | `step@5` | history build 2 |
| Players' knowledge | `history-knowledge-v6` | player export 1 |

Only the current formats open. The other history rules carry their own versions in
`src/map_maker/history/pipeline/`, and the [schema index](../schemas/README.md) lists every format.
