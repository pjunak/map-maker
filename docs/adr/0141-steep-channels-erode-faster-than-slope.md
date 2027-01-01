# ADR-0141: Steep channels erode faster than in proportion to slope

- Status: accepted (experimental product path)
- Date: 2026-11-13
- Refines the relief process (milestone M2) of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the rates of
  [ADR-0140](0140-heights-follow-earths-land-without-ice-sheets.md); relief algorithm
  `sphere-mesh-stream-power-v37`.
- Evidence: [fast-rising belts](../research/relief/2026-11-13-fast-rising-belts.md).
- Threshold superseded by [ADR-0145](0145-steep-channels-by-steepness-not-slope.md):
  erosion turns quadratic above a channel steepness, not a slope, so channels keep
  their concavity on fast ground.

## Context

The planet eroded by stream power linear in slope (n = 1), so a channel's steepness
grew in proportion to the uplift it keeps pace with. In 2,215 of Earth's basins dated
by cosmogenic 10Be, steepness grows about as the square root of the erosion rate: the
slope exponent is 1.9 pooled and 1.7 within studies by reduced major axis. Aethelara's
channels rising at 1–3 mm/yr were twice as steep as Earth's (k_sn 358 against 181),
its land above 2 km twice as steep between 12 km cells, and its land stood up to
4.4 km above the snowline, where Earth's 12 km cells stand at most 2.2 km above it
(the same snowline function on both).

## Decision

1. **Erosion grows faster than slope on steep ground:**
   K (A + A0)^m S (1 + S / S_c). Gentle channels erode as before; channels much steeper
   than S_c erode as the square of slope, so steady relief grows as the square root of
   uplift there. Each node's drop to its receiver solves a quadratic in the implicit
   step. Slopes between nodes fall as the spacing grows, so S_c is 0.0174 on a 12 km
   mesh (`STEEP_SLOPE`) and falls as spacing^-0.4 (0.010 at 48 km, held beyond), which
   holds heights across meshes.
2. **Rates refitted.** Erodibility 2.9e-6 (3.3e-6), shield uplift 17 m/Myr (14), swell
   uplift 43 m/Myr (36) and inherited relief 440 m (400), fitted on the 200,000-node
   planet with its climate pass to Earth's land without its ice sheets, the Tibetan
   Plateau and the Altiplano, its coast-band medians, its channel steepness by erosion
   rate and its land standing over 1 km above the snowline.
3. Regional tiles and wonder ageing keep linear erosion; they are fitted to the
   planet's heights. Geology-target calibration divides each correction by the power
   of uplift its last correction showed. The relief algorithm becomes
   `sphere-mesh-stream-power-v37`.

## Alternatives considered

- **Slope exponent 2 everywhere.** It brought every channel's steepness to Earth's,
  but gentle interiors eroded so slowly that in 16 fitted variants they stood more
  than twice as high as Earth's 700–1,500 km from the coast.
- **A stronger glacial buzzsaw** alone, not tried: it would leave channels away from
  glaciers as they were, and ice-free channels rising fast were twice as steep as
  Earth's.

## Consequences

- On the 3.2M Aethelara, land more than 1 km above the snowline falls from 0.378 to
  0.096 % (Earth 0.038 %), the steepest slopes above 2 km from a median 0.047 to 0.028
  (Earth 0.026), and k_sn at 1–3 mm/yr from 358 to 249 (Earth 181); 4 of its 12 km
  cells stand above 6 km instead of 1,585, and the highest point is 6,135 m instead of
  7,872.
- Heights keep Earth's curve: 15.8 % of land above 1 km and 2.2 % above 2 km (Earth
  without its plateaus 17.8 and 3.2 %), median 399 m. Without a climate pass,
  200,000 to 3.2M nodes agree within 3 % in mean height.
- Runoff falls from 264 to 245 mm, ice from 3.5 to 2.7 % of land.
- Mountain ice still averages 801 m thick, about three and a half times Earth's
  glaciers, and lifts land above the snowline that bedrock does not.
- Range A, rising at 3.1 mm/yr on the equator, stands 3,111 m at its 95th percentile
  within 150 km (6,398 m before), as the Andes at Chimborazo stand 3,884 m; regional
  maps draw lower ranges with less snow, overlapping maps agree as before or better,
  and the local map on the basin front nests less closely in its province (0.55 of its
  province's rivers, 0.73 before).
