# ADR-0140: Heights follow Earth's land without its ice sheets

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines the relief process (milestone M2) of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the erodibility
  calibration of [ADR-0138](0138-erosion-weights-runoff-weakly.md); relief algorithm
  `sphere-mesh-stream-power-v36`.
- Evidence: [hypsometry](../research/relief/2026-11-12-hypsometry.md).
- Refined by [ADR-0141](0141-steep-channels-erode-faster-than-slope.md): rates refitted
  with steep channels eroding faster than in proportion to slope.
- Refined by [ADR-0145](0145-steep-channels-by-steepness-not-slope.md): each edge
  erodes at (spacing / 12 km)^0.23 times its length, as coarse nodes also stand for
  headwaters they do not resolve.

## Context

Uplift rates and erodibility were tuned to "about 29, 11 and 5 %" of Earth's land
above 1, 2 and 3 km. Those shares hold for land whose ice sheets count at their
surface: Antarctica stands about 2 km high. Measured on the planet's own meshes
(ETOPO 2022), Earth's land without Antarctica and Greenland has 20, 5.7 and 3.1 % above
1, 2 and 3 km and a median of 380 m, at 12 km cells as at 48 km. Aethelara, whose ice
sheets cover 4 % of its land, stood twice as high: 38 % above 1 km and a median of
770 m on the 3.2M build. Its stable interiors held most of the excess: land under
shield uplift stood at a median 440 m and land on broad swells at 1,050 m.

The app's 200,000-node planet also stood lower than the 3.2M build (9.2 against
12.7 % of land above 2 km). Flow paths lengthen as the mesh resolves more of a river's
bends, as spacing^-0.11 between 50 and 12 km, and stream power integrates along them,
so a coarser mesh's steady relief is lower. At 12 km the planet's paths wind as much
as Earth's routed on the same mesh (1.60 against 1.58 times the straight distance).

## Decision

1. **River length by mesh.** Planet erosion counts each edge at
   (spacing / 12 km)^0.11 times its length (`river_length_scale`,
   `RIVER_LENGTH_EXPONENT`), the length it would have on a 12 km mesh. Meshes coarser
   than the measured 48 km keep the 48 km scale. Regional tiles and wonder ageing keep
   their own lengths.
2. **Stable land rises slower.** Shield uplift falls from 50 to 14 m/Myr, as slowly as
   the slowest sixth of Earth's 10Be-dated basins erode, and swell uplift from 80 to
   36 m/Myr. The inherited relief grows from 300 to 400 m. The three are fitted on the
   200,000-node planet with its climate pass to Earth's shares of land above 0.2–2 km
   and its median heights at four distances from the coast.
3. Ranges, hills, margins and erodibility (3.3e-6) stay. The relief algorithm becomes
   `sphere-mesh-stream-power-v36`.

## Alternatives considered

- **Lower erodibility** (2.2e-6, fitted with the uplift rates to the whole curve). It
  matched Earth's land above 3 and 4 km, but Earth's there is the Tibetan Plateau and
  the Altiplano: without them only 0.5 % of its land stands above 3 km. It doubled the
  12 km cells above 6 km and made fast-rising belts steeper still, where they are
  already steeper than Earth's.
- **Faster belts** (×1.9) for the same high tail: range A would rise at 6 mm/yr,
  faster than all but a few of Earth's 10Be basins erode.
- **Erosion by the mean drainage area along each edge.** It lifts the 200,000-node
  planet as far as the length scale; with both, coarse meshes overshoot.

## Consequences

- The 3.2M Aethelara has 69 / 38 / 16 / 3.7 % of its land above 0.2 / 0.5 / 1 / 2 km
  (90 / 69 / 38 / 12.5 % before) and a median of 360 m, against Earth's 70 / 40 / 20 /
  5.7 % and 379 m; without Tibet and the Altiplano, Earth has 3.2 % above 2 km.
- The 200,000-node planet has 70 / 40 / 18 / 4.7 % and a median of 379 m. Without a
  climate pass, 50,000 to 800,000 nodes agree within 3 % in mean height (517–571 m
  without the length scale).
- Lower land is warmer: land mean 12.6 → 15.5 °C, runoff 296 → 264 mm, ice sheets
  4.5 → 3.5 % of land, Köppen E 12 → 8 % and A 19 → 23 %. Lakes cover 1.6 % of land
  instead of 0.9 %.
- Fast belts stay too steep: channels rising at 1–3 mm/yr are twice as steep as
  Earth's, and 1,585 of the 3.2M build's 12 km cells stand above 6 km (2,512 before),
  where Earth has 24.
- Regional maps follow the lower land: lowlands show more rivers, and overlapping and
  nested maps agree as before, though rivers near the dry threshold are drawn dashed in
  one local map and solid in the next more often. The regional tests keep a parent with
  edge-length rivers: on a rougher one a river junction near a window's rim is traced
  216 m apart by overlapping windows.
