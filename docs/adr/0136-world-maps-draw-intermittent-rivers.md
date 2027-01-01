# ADR-0136: World maps draw intermittent rivers

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines [ADR-0135](0135-intermittent-rivers-are-drawn-dashed.md) (decision
  catalog D28).
- Evidence: [intermittent rivers on the world maps](../research/maps-and-app/2026-11-12-intermittent-rivers-on-the-world-maps.md).
- Refined by [ADR-0137](0137-maps-draw-rivers-by-the-present-climate.md): regional
  maps count water by the present climate, as the world maps do, so both call the
  same rivers dry.

## Context

Since ADR-0135 regional maps draw rivers that run dry part of the year dashed, but
the planet's world maps drew only rivers carrying the water of `river_km2`
(25,000 km² by default) at the land's mean runoff, so dry land showed almost no
rivers there. Over Earth's rivers of that size (GIRES), three quarters of the length
runs dry for a month a year where the basin runs off under 30 mm a year, and Earth's
atlases draw such rivers dashed.

Regional maps turned runoff-weighted drainage into water with a fixed 300 mm a year,
while the world maps used the planet's own mean (278 mm on Aethelara). A planet with
other rainfall would have drawn its regional rivers too wide or too narrow, and called
them dry or not by the wrong runoff.

## Decision

1. **World maps draw intermittent rivers.** A world-map river runs dry part of the
   year where its basin's runoff, its discharge over its drainage area, falls below
   the half-dry runoff of its size (`INTERMITTENT_RUNOFF`, ADR-0135). Such a river
   is drawn once it drains `river_km2`, dashed and at 0.6 of a river's ink, in the
   atlas, relief, topographic, parchment and basin maps. Waterfalls stay on rivers
   that run all year.
2. **Each reach is drawn as the node it flows out of runs.** A river line is cut
   where the reach leaving a node changes; the water or river it ends in flags none
   of it.
3. **Every level counts water by the planet's mean runoff.** Regional parents carry
   the land's mean runoff in the planet's climate (`mean_runoff_mm`), and windows
   turn runoff-weighted drainage into discharge and basin runoff with it;
   `MEAN_RUNOFF_M_YR` (0.3 m a year) remains for land without a climate.
4. **`rivers.geojson` keeps the rivers that run all year.**
5. Display only: tiles, exported relief and the algorithm identifiers do not change.

## Alternatives considered

- **Dryness from the runoff weights on the world maps too.** Regional maps inherit
  the planet's runoff-weighted drainage, so it would match them, but the weights come
  from the climate the planet eroded under, not the one the maps show; a river the
  world map draws by its discharge could then be drawn dashed. The two agree on 0.94
  of the drawn length.
- **Saving the mean the runoff weights are relative to.** It would convert the
  weights exactly, but it changes the build format; the final climate's mean is the
  one the world maps' threshold already uses.
- **Dashing a share of each runoff class by chance**, as Earth's rivers run dry by
  probability. A world-fixed mark per river could match Earth's dry share at
  50–300 mm a year, which the half-dry threshold leaves solid, but dashes would
  start and stop along rivers for no visible reason.

## Consequences

- Dry land shows its larger washes: on the app's 200,000-node Aethelara, arid land
  draws 4.1 km of river per 1,000 km² instead of 2.0, half of it dashed; other climates
  gain 0.04–0.21. A fifth of the drawn river length is dashed.
- By basin runoff, the world map of the 3.2-million-node build dashes 0.77 of the
  length of rivers over 25,000 km² under 30 mm a year (Earth 0.64–0.94) and 0.40 at 30–50 mm (0.46), but only 0.06 at
  50–100 mm and none above, where Earth's run dry 0.27 and 0.12 of their length.
- A river's last reach is drawn as the land it leaves, not as the sea or lake it
  ends in, which on the planet has no drainage area and would count as dry; on
  regional maps dashes start up to half a reach later or earlier.
- Regional rivers on Aethelara carry 0.93 of their former discharge and are called
  dry at 0.93 of their former runoff.
- World and regional maps call a river dry from different climates, the final one
  and the one the planet eroded under; they agree on 0.94 of the world map's drawn
  length.
