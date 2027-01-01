# ADR-0135: Intermittent rivers are drawn dashed

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines [ADR-0134](0134-maps-draw-rivers-by-the-water-they-gather.md) (decision
  catalog D28).
- Evidence: [intermittent rivers, and valleys by climate](../research/maps-and-app/2026-11-12-intermittent-rivers-and-valleys-by-climate.md).
- Refined by [ADR-0136](0136-world-maps-draw-intermittent-rivers.md): the world maps
  draw intermittent rivers too, each reach is drawn as the node it flows out of
  runs, and regional maps count water by the planet's mean runoff.

## Context

Since ADR-0134 a regional map draws the rivers that gather as much water as its
threshold area of land at the mean runoff, so dry ground's channels are not drawn at
all. Earth's maps draw them as intermittent streams. Over Earth's rivers (GIRES)
51 % of the length runs dry for a month or more a year. How likely a river is to run
dry depends on how much water its basin runs off and on its size: half the length of
rivers of 18 km² runs dry below 249 mm a year of runoff, of 5,600 km² below 106 mm and
of 560,000 km² below 8.5 mm, as big rivers are fed by wetter headwaters.

## Decision

1. **Which rivers run dry.** A river whose basin runs off less than the runoff at
   which half of Earth's rivers of its size run dry for a month a year
   (`INTERMITTENT_RUNOFF`, half-decade size classes from GIRES) is intermittent. Its
   basin's runoff is the mean runoff times its runoff-weighted drainage over its
   area.
2. **Which are drawn.** An intermittent river is drawn once it drains the level's
   threshold area or gathers that much water; a river that runs all year, once it
   gathers that much water (ADR-0134).
3. **How.** Intermittent stretches are drawn dashed (6 pixels drawn, 4 left out, each
   dash shortened by its width) and at 0.6 of a river's ink, in the atlas, relief,
   topographic and parchment themes; drylands green along them as along rivers.
   Waterfalls and oxbow lakes stay on rivers that run all year.
4. **Valleys stay carved by drainage area.** At a given erosion rate Earth's relief
   about a mesh does not follow climate (2,215 dated basins, 0.93–1.15 of the law in
   every aridity class), so display valleys are not carved by runoff.
5. Display only: tiles, exported relief and the algorithm identifiers do not change.

## Alternatives considered

- **Every channel that falls short of the discharge threshold as intermittent.** A
  temperate river of 2,200 km² at 240 mm a year runs all year on Earth; it would be
  drawn dashed.
- **A logistic fit on log area and log runoff.** It follows the small streams that
  make up most of the length and misses the big rivers' fall, so a big dry-land river
  fed from wet headwaters would be drawn dashed.
- **Valleys carved by runoff-weighted drainage.** Dry ranges would carry far less
  relief about their mesh than Earth's dry basins at the same erosion rate.

## Consequences

- Dry ground draws its channels again, dashed: the dry interior's region, province
  and local maps 8–12 dashed ink per 1,000 land pixels beside its big river drawn in
  full, the volcano's desert 4.5–9.8 beside 0–2.6 drawn in full.
- In the temperate lowland, where the local map's ground runs off 160 mm a year, a
  third of the province's river ink and over half of the local map's is dashed; wet
  ground is almost unchanged.
- Overlapping maps draw intermittent rivers in the same places (all river ink within
  two pixels: 0.977–1.000), though their dashes start where each map's line starts.
