# Intermittent rivers on the world maps — 2026-11-12

Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the [intermittent rivers report](2026-11-12-intermittent-rivers-and-valleys-by-climate.md#what-remains).
Decision: [ADR-0136](../../adr/0136-world-maps-draw-intermittent-rivers.md).

## Question

Regional maps draw rivers that run dry part of the year dashed (ADR-0135), but the
planet's world maps drew only the rivers that carry the water of `river_km2`
(25,000 km²) at the land's mean runoff. Which world-map rivers run dry, should the
world maps draw them, and do they call the same rivers dry as the regional maps?

## World-map rivers on Aethelara

The 3.2-million-node build (`sphere-mesh-stream-power-v33`). A river's basin runoff is
its discharge over its drainage area; it runs dry where that falls below the
half-dry runoff of its size (GIRES, ADR-0135). River length per 1,000 km² of land,
by Köppen group:

| Group | Land (million km²) | By discharge (dry share) | Draining 25,000 km² (dry share) | Dry, added |
|---|---:|---:|---:|---:|
| A (tropical) | 21.6 | 4.87 (0.00) | 3.19 (0.00) | 0.01 |
| B (arid) | 29.1 | 2.07 (0.01) | 4.64 (0.47) | 2.16 |
| C (temperate) | 26.2 | 2.11 (0.00) | 1.90 (0.04) | 0.07 |
| D (continental) | 18.9 | 2.34 (0.00) | 2.83 (0.10) | 0.27 |
| E (polar) | 10.2 | 0.31 (0.00) | 0.49 (0.03) | 0.01 |

Rivers chosen by discharge run all year; arid land's rivers that drain as much
but run dry were not drawn, so arid land showed under half of its rivers of that
size.

Against Earth's rivers of that size (GIRES, rivers over 20,000 km²), the share of
length that runs dry for a month a year, by basin runoff:

| Runoff (mm/yr) | Aethelara length (km) | Aethelara dry | Earth dry |
|---|---:|---:|---:|
| Under 30 | 74,188 | 0.77 | 0.64–0.94 |
| 30–50 | 27,007 | 0.40 | 0.46 |
| 50–100 | 42,823 | 0.06 | 0.27 |
| 100–300 | 103,747 | 0.00 | 0.12 |
| 300–1,000 | 56,188 | 0.00 | 0.01 |
| Over 1,000 | 7,860 | 0.00 | 0.00–0.01 |

The half-dry threshold matches the dry classes and leaves the moderate ones solid,
where a share of Earth's rivers runs dry by chance: weighted by Aethelara's length,
Earth's shares would dash 84,000–106,000 km against the threshold's 70,500.

## Which climate calls a river dry

Regional maps inherit the planet's runoff-weighted drainage, and the runoff weights
come from the climate the planet eroded under (the first climate pass), relative to
that climate's land mean (335 mm a year on Aethelara); the world maps' discharge comes
from the final climate (land mean 278 mm). Over the rivers the world map draws, the
two call the same 0.94 of the length dry or not (0.937–0.939 with either mean). Per
node, the final climate's runoff over the weights is 151, 335 and 798 mm at the 10th,
50th and 90th percentiles: the climate moves by half to twice between the passes.

Regional maps had turned weights into water with a fixed 300 mm a year. They now take
the planet's land mean in its climate, as the world maps' threshold does, so a planet
with other rainfall draws regional rivers of the right size and calls them dry by
the right runoff.

## A river's last reach

On the planet, sea and lake nodes have no drainage area, so they count as dry. Lines
were cut by each node's state over half a reach on either side of it, so a first
draft dashed every river's last half-reach into the sea. Each reach now takes the
state of the node it flows out of, and the water or river a line ends in flags none
of it. On regional maps an outlet cell gathers its river's drainage, so this only
moves where dashes start by half a reach.

## Adopted

World maps draw a river that runs dry part of the year once it drains `river_km2`,
dashed and at 0.6 of a river's ink, in the atlas, relief, topographic, parchment and
basin maps; a river that runs all year, once it carries `river_km2`'s water at the
mean runoff. Regional maps count water by the planet's land mean runoff.
`rivers.geojson` keeps the rivers that run all year.

## Effects

The app's 200,000-node Aethelara (settings of the 3.2M build), maps 2,048 pixels
wide; river ink pixels per 1,000 land pixels:

| Group | Before | After, in full | After, dashed |
|---|---:|---:|---:|
| A | 70.9 | 70.9 | 0.8 |
| B | 30.4 | 30.1 | 23.0 |
| C | 35.0 | 35.0 | 0.7 |
| D | 32.1 | 32.1 | 1.9 |
| E | 3.5 | 3.5 | 0.2 |

- **Arid land** draws its larger washes: 4.1 km of river per 1,000 km² of land
  instead of 2.0, half of it dashed, in networks across the deserts; other climates
  gain 0.04–0.21 km. A fifth of the drawn river length is dashed.
- **Rivers that gain water downstream** are drawn dashed in their dry upper reaches
  and in full below.
- **Drawing** is no slower: the atlas took 3.1 s and the shared inputs 7.2 s, against
  4.0 s and 14.0 s before, one run each.

## Regional maps

Regional maps now count a river's water by Aethelara's land mean runoff, 278 mm a
year, instead of 300: their rivers carry 0.93 of their former discharge, and each
reach is drawn as the node it flows out of runs. Windows at the app's sizes (region
600 km, province 150 km, local 30 km; 900 pixels) at six sites, river ink per 1,000
land pixels, region / province / local:

| Site | In full, before | In full, after | Dashed, before | Dashed, after |
|---|---|---|---|---|
| Dry interior | 5.3 / 4.1 / 6.4 | 5.0 / 4.0 / 6.3 | 9.1 / 11.6 / 8.1 | 9.3 / 11.6 / 8.1 |
| Volcano (dry) | 2.6 / 0 / 0 | 2.2 / 0 / 0 | 8.4 / 9.8 / 4.5 | 8.6 / 9.8 / 4.5 |
| Temperate lowland | 21.2 / 12.5 / 4.9 | 20.7 / 11.7 / 4.7 | 1.4 / 5.9 / 6.9 | 1.8 / 6.4 / 7.0 |
| Basin plain | 18.1 / 31.0 / 24.2 | 17.9 / 30.5 / 22.7 | 2.4 / 3.2 / 1.8 | 2.7 / 3.4 / 2.6 |
| Range A (wet) | 25.2 / 29.0 / 11.0 | 25.0 / 28.8 / 10.7 | 2.7 / 4.1 / 2.9 | 2.9 / 4.2 / 3.1 |
| Alps-like range | 25.2 / 40.0 / 34.1 | 25.0 / 40.0 / 34.0 | 1.1 / 0.2 / 0 | 1.1 / 0.2 / 0 |

- Overlapping maps draw all river ink in the same places as before (within two
  pixels, 0.974–1.000); the temperate local map's few remaining stretches in full,
  1,085 pixels in one twin instead of 2,452, agree 0.53–0.95 (0.82–0.83 before).
- Nesting of rivers in full is unchanged (0.65–0.90), and composition took no longer
  (695 s for 24 windows against 761 s).

## What remains

- **Climates between passes.** Rivers on regional maps, and the valleys their tiles
  carve, follow the climate the planet eroded under; the maps colour the final one,
  which differs by half to twice at a node.
- **Rivers that run dry by chance.** Moderately dry rivers (50–300 mm a year) are
  drawn in full where a share of Earth's runs dry.
- **Dashes between maps** still start where each map's line starts.
- **`rivers.geojson`** holds no intermittent rivers.

Scripts are kept locally in `artifacts/research-notes/planet-intermittent/`
(`planet_rivers.py`, `dry_sources.py`, `world_maps.py`, `world_stats.py`,
`compare.py`) and `artifacts/research-notes/river-runoff/` (`eval_windows.py`,
`metrics.py`), not tracked in the repository.

## References

- Messager, M. L. et al. (2021). Global prevalence of non-perennial rivers and
  streams. Nature 594, 391–397.
