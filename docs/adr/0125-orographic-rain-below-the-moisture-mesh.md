# ADR-0125: Rain on windward slopes below the moisture mesh

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Refines the planet climate's downscaling (decision catalog D19, the 2026-10-07
  [Earth-scale landforms](../research/relief/2026-10-07-earth-scale-landforms.md)
  report) and adopts the Smith-Barstad linear theory listed as D20. Every regional
  level ([ADR-0086](0086-regional-planet-detail-from-blended-tiles.md),
  [ADR-0088](0088-nested-regional-detail-levels.md)) takes the planet's precipitation, so
  it inherits the change.
- Refined by [ADR-0139](0139-moist-air-flows-round-high-ground.md): on the moisture
  mesh, low-level air rises over high ground only about U/N high, so summits no
  longer rain out the whole column.
- Refined by [ADR-0176](0176-rain-follows-rising-air-under-pressure-winds.md): each
  season's winds come from sea-level pressure instead of prescribed belts.
- Evidence: [orographic rain below the moisture mesh](../research/climate-and-water/2026-11-10-orographic-rain-below-the-moisture-mesh.md).

## Context

Moisture is carried on at most 200,000 nodes, about 48 km apart on a 6,000 km
world, and interpolated to the relief mesh. Its own orographic rain uses the
slopes of that coarse relief. On `planet-3200k-v32` Aethelara's precipitation
varied below 50 km about as much as Earth's (CHELSA 1981–2010, twelve ranges),
but not with its relief: below 50 km the linear-theory response at the planet's
own wind correlated with it at −0.46 to 0.58 (median 0.19) at nine ranges, where
Earth's correlates at 0.29–0.78 at eleven of twelve at their known winds. Rain
shadows of ranges narrower than a few moisture-mesh spacings were missing from
the world map and from every regional map, which colour vegetation, snow and
ponds by that precipitation.

## Decision

1. **Linear theory on the relief mesh.** When the planet downscales moisture to
   the relief mesh, each half-year's precipitation is multiplied by a factor from
   the Smith-Barstad (2004) linear theory of orographic precipitation over the
   relief mesh's land relief: `max(0.1, 1 + 2.8 s/m × steadiness × ascent)`,
   ascent being the condensation-weighted ascent of the theory with a 2,000 s
   condensation and fallout delay, moist stability 0.003 s⁻¹ and a 2,500 m
   moisture scale height, for rain-bearing flow of 10 m/s.
2. **Wind.** The flow blows along that season's wind belts. Its strength,
   *steadiness*, is the belt's speed against a belt at full strength, so the
   variable winds of belt edges give weak shadows.
3. **Only what the moisture mesh cannot hold.** The factor is divided by its own
   land mean in Gaussians of one moisture-mesh spacing, so means over that
   spacing, the water budget and the declared land mean stay the moisture
   model's.
4. **On the sphere.** The theory is solved by FFT on azimuthal-equidistant patches
   600 km apart, each reaching 800 km with its mean wind, and blended with
   Wendland weights. It takes about 20 s on 3.2 million nodes.
5. **Identity.** Climate-coupling passes see the new runoff, so relief changes
   too: `planet-climate-v8` and `sphere-mesh-stream-power-v33`.

## Alternatives considered

- **The theory without airflow dynamics** (an upslope model with delays, solvable
  on the mesh without patches): on Earth its correlation fell at eight of twelve
  ranges, and its best-fitting winds turned away from the known ones at the
  Western Ghats and the Alborz.
- **A finer moisture mesh:** moisture transport is the climate's cost; the theory
  adds the missing contrast for 20 s.
- **Keeping the moisture mesh's mean over half its spacing:** 98 % of land took
  factors of 0.91–1.07 instead of 0.85–1.13, though Aethelara's rain did not
  follow its relief below 100 km either (median correlation 0.25).
- **Regional levels running the theory on their own relief:** the delays smear
  rain over 20–40 km, so relief finer than the 12 km planet mesh adds little
  (Earth's precipitation below 6 km varies by 1–8 %); regional maps take the
  planet's.

## Consequences

| Aethelara, correlation with the theory below 50 km at the mean wind (was) | Wind | r |
|---|---|---:|
| Steepest range, 130.0° W 1.9° S | from 92°, 6.8 m/s | 0.77 (0.43) |
| Tropical range, 130.3° W 10.3° N | from 87°, 6.0 m/s | 0.82 (0.58) |
| Highest northern range, 69.5° E 20.8° N | from 85°, 3.5 m/s | 0.61 (0.25) |
| Mid-latitude range, 65.4° E 40.9° N | from 257°, 2.4 m/s | 0.24 (0.13) |
| Basin front, 56.9° E 30.7° N | from 64°, 1.2 m/s | 0.08 (−0.01) |

- Ranges under steady trades keep their wet windward flanks and dry over
  20–60 km on their crests and in their lees, on the world map and on every
  regional map: the tropical range's region map moves its forest edge from the
  lee valleys to the crest.
- Where winds are weak or turn with the seasons little changes.
- Coupled erosion moves land relief by 70 m RMS (98 % within ±200 m). Köppen
  groups move by less than a point (arid 26.8 → 27.5 %).
- Builds of at most 200,000 nodes carry moisture on their own mesh and are
  unchanged. Existing builds keep their climate until rebuilt.
- Linear theory overshoots round isolated high volcanoes, where air flows round
  rather than over (Hawaii on Earth), and where rain comes from several
  directions (Taiwan).
