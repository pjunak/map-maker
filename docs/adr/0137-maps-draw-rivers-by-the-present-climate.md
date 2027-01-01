# ADR-0137: Maps draw rivers by the present climate

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines how regional maps count a river's water
  ([ADR-0130](0130-weight-inherited-drainage-by-runoff.md),
  [ADR-0134](0134-maps-draw-rivers-by-the-water-they-gather.md),
  [ADR-0136](0136-world-maps-draw-intermittent-rivers.md); decision catalog D28).
- Evidence: [rivers and the climate the maps show](../research/maps-and-app/2026-11-12-rivers-and-the-climate-the-maps-show.md).
- Refined by [ADR-0138](0138-erosion-weights-runoff-weakly.md): erosion weights runoff
  weakly, so climate passes nearly settle and the two climates differ less.

## Context

The planet erodes under runoff weights from the climate of the relief before its last
erosion run, then works out its climate again on the final relief: the present
climate, which the atlas, climate maps and world-map rivers show. Regional maps chose,
sized and called rivers dry by the runoff weights. On Aethelara the two climates
differ by half to twice at a node, because the relief moves 760 m rms between the
runs (560 m over 1,000 km), and further passes do not settle: each moves the relief
another 470–490 m and a fifth of the land's runoff by more than twofold.

## Decision

1. **Regional maps draw rivers by the present climate.** Regional parents carry the
   present climate's runoff over its land mean (`present_weight`) beside the erosion
   weights; level parents route it on their own drainage with the planet's rivers
   entering, and windows gather it from their cells and inherited rivers. A river's
   choice (ADR-0134), width, meanders and whether it runs dry (ADR-0135) follow the
   water it gathers, times the land mean runoff of the same climate.
2. **Tiles keep eroding by the erosion weights**, as the planet did: valleys carved
   under the earlier climate hold today's rivers, as Earth's inherited valleys do.
3. Display only: tiles, exported relief and the algorithm identifiers do not change.

## Alternatives considered

- **More climate passes.** They do not converge: after three, a fifth of the land
  still changes its runoff more than twofold per pass, and maps would choose
  different rivers with each.
- **Eroding tiles under the present climate.** Their channels would follow today's
  rivers, but tiles would no longer refine the relief the planet eroded, and every
  tile would be made again.

## Consequences

- Rivers chosen by the present climate follow the runoff the maps show as Earth's
  follow theirs: over 300 km cells of the 3.2-million-node build, river density ranks
  with the cells' runoff at 0.83 (Earth, HydroRIVERS: 0.86; chosen by the erosion
  weights 0.71), and cells under 10 mm a year draw a median 0.44 km of rivers in full
  per 1,000 km² instead of 3.5 (Earth: none).
- World and regional maps call the same rivers dry over 0.997 of the world map's
  drawn length (0.94 before), and rivers the world map draws in full are in full on
  regions over 0.998 of it (0.95).
- Maps follow the climates they colour: on Aethelara the dry interior's region map,
  whose present climate runs off 302 mm a year against 110 in the weights, draws its
  trunk river in full, and the basin plain's local map, at 108 mm against 470, draws
  a third of its former rivers; overlapping maps agree as before or better.
- Big valleys can hold small rivers and the reverse, where the climate changed.
- The present climate's orographic hotspots now draw their streams: range A's local
  disc runs off 13.8 m a year, more than Earth's wettest places receive as rain.
