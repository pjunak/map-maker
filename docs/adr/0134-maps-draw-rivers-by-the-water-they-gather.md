# ADR-0134: Maps draw rivers by the water they gather

- Status: accepted (experimental product path)
- Date: 2026-11-11
- Refines which rivers regional maps draw since
  [ADR-0130](0130-weight-inherited-drainage-by-runoff.md) (decision catalog D28).
- Evidence: [rivers by the runoff they gather](../research/maps-and-app/2026-11-11-rivers-by-runoff.md).
- Refined by [ADR-0135](0135-intermittent-rivers-are-drawn-dashed.md): rivers that
  run dry part of the year are drawn dashed once they drain the level's threshold
  area.
- Refined by [ADR-0137](0137-maps-draw-rivers-by-the-present-climate.md): maps count
  a river's water by the present climate's runoff, which the maps colour, instead of
  the runoff weights the planet eroded with.

## Context

Regional maps drew every river with 2,000 km² of drainage area, at every level. Since
ADR-0130 a river's discharge is the runoff its basin gathers, but the choice of rivers
was by area alone, so dry basins drew as many rivers as wet ones, and the planet's
maps, which choose rivers by discharge, could draw a river its region did not.
Province and local maps drew only those big rivers, a quarter and a twentieth of a
region's river ink per pixel; most local maps drew none.

On Earth (HydroRIVERS), rivers over 2,000 km² are about as dense in every climate,
and in deserts three quarters of their length is nearly dry. Rivers over the
discharge that area gathers at the mean runoff grow denser with runoff, as its power
0.58.

## Decision

1. **Rivers by discharge.** A regional map draws a river where it gathers as much
   water as `river_km2` of land at the land's mean runoff: its runoff-weighted
   drainage reaches that area. The river carrying more water continues at a
   confluence, and rivers entering or leaving a window are held by the same measure.
2. **A tenth per level.** Unless given, `river_km2` is 2,000 km² for regions, 200 for
   provinces and 20 for local maps (`LEVEL_RIVER_KM2`): each threshold spans about
   1,000–4,500 routing cells, and finer maps keep about a region's ink per pixel.
3. **Hidden under perennial snow.** The regional atlas draws rivers under perennial
   snow and glaciers by the share of ground the snow leaves bare, as it already hid
   them under ice sheets.
4. Display only: tiles, exported relief and the algorithm identifiers do not change.

## Alternatives considered

- **Discharge at 2,000 km² at every level.** It gives the climates their density, but
  finer maps stay nearly empty of rivers.
- **A twenty-fifth per level** (the same ink per pixel). Local maps would draw rivers
  of 3 km², under a hundred nodes of their tiles, where their valleys start to blur.
- **Keeping area-chosen rivers and fading dry ones.** Dry channels would still be
  drawn as rivers; Earth's maps draw those as intermittent streams, which the atlas
  has no style for yet.

## Consequences

- Dry ground draws few rivers and wet ground many: by discharge, Aethelara's region
  and province maps draw 0–6.7 km of river per 1,000 km² of land below 100 mm of
  runoff a year and 24–38 above 1,000 mm, against 11–19 everywhere by area (Earth:
  0–7.4 below 100 mm, 39.5 at 1,000–3,000 mm).
- Provinces and local maps draw streams: the basin plain's local map 27 river-ink
  pixels per 1,000 land pixels instead of 13, range A's 14 instead of none.
- Overlapping maps agree better (local maps 0.97–1.00 against 0.82–0.92) and levels
  nest more closely (0.77–0.82 of a region's rivers within a region pixel of its
  province's, against 0.53–0.71); composition takes no longer.
- Rivers of dry ground are no longer drawn, nor the green corridors along them.
