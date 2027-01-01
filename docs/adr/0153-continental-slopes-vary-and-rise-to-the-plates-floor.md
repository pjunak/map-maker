# ADR-0153: Continental slopes vary and rise to the plate's floor

- Status: accepted (experimental product path)
- Date: 2026-11-18
- Refines the ocean floor of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md); relief algorithm
  `sphere-mesh-stream-power-v50`.
- Evidence:
  [continental slope and rise](../research/sea-and-coast/2026-11-18-continental-slope-and-rise.md).

## Context

Past the shelf edge the planet's sea floor fell 3,200 m over a fixed 90 km on every
coast and then blended into the plate-age floor. World maps showed each coast ringed
by a pale shelf with a sharp edge, and depths of 200–3,000 m covered 6.4 % of the sea
against Earth's 17.4 % (ETOPO 2022 on 12 km cells). On Earth the median floor is 0.5 km
deep within 25 km of the shelf edge, 2.5 km at 50–75 km, 3.5 km at 100–150 km and
4.3 km at 300–500 km, and margins differ: at 50–75 km a tenth of the floor is
shallower than 0.6 km and a tenth deeper than 4.5 km.

## Decision

1. **A slope with a foot.** Past the shelf edge (140 m, `SHELF_EDGE_M`) the floor
   falls towards a foot at 3,500 m (`SLOPE_FOOT_M`) as 1 − exp(−distance / length).
2. **Lengths differ along the coast.** The length is 125 km (`SLOPE_LENGTH_M`) times
   exp(5.3 × three-octave noise) (`SLOPE_LENGTH_SPREAD`), kept within 15–800 km
   (`SLOPE_LENGTH_RANGE_M`): a quarter of the margins are walls shorter than about
   50 km and a quarter borderlands longer than 320 km. The shelf edge wanders with
   the shelf width, so lengths measured on the map are about two thirds of these.
3. **A rise to the plate's floor.** From the foot the floor deepens to the plate-age
   depth over an e-folding 350 km (`RISE_LENGTH_M`). Where the plate's floor is
   shallower than the foot, off young rifted coasts, the slope stops at it. The blend
   between margin and plate floor is gone; abyssal hills and fracture zones still
   fade in over 90–700 km.
4. The relief algorithm becomes `sphere-mesh-stream-power-v50`.

## Alternatives considered

- **One fall to 4,000 m** over lengths of 140 km: Earth's medians within 100 km, but
  steep margins stayed too shallow beyond it (90th percentile 4,678 m at 100–150 km
  against Earth's 5,054 m) until the blend reached the plate's floor.
- **A shorter slope** (length 70 km): 2.5 km deep at 25–50 km past the edge where
  Earth's median is 1.7 km.
- **A deeper foot and longer rise** (3,800 m, 135 km, 450 km): a closer fit within
  100 km and a floor 170 m too shallow at 300–500 km.
- **The bathymetry product** of the world context as the ocean floor: it carries
  authored depth hypotheses per margin and no plate age; still open.

## Consequences

- On the 3.2M seed 1337, depths of 200–3,000 m cover 14.2 % of the sea (6.4 % under
  v49; Earth 17.4 %). The median floor is 0.7 / 1.9 / 2.6 / 3.3 / 4.2 km deep at
  0–25 / 25–50 / 50–75 / 100–150 / 300–500 km past the shelf edge (Earth 0.5 / 1.7 /
  2.5 / 3.5 / 4.3 km), and at 50–75 km a tenth of it is shallower than 0.9 km and a
  tenth deeper than 4.3 km (Earth 0.6 and 4.5 km).
- The shelf is unchanged (7.7 % of the sea). The mean depth is 3,813 m (4,006 m;
  Earth 3,698 m).
- Seed 20261006: depths of 200–3,000 m cover 14.4 % of the sea (6.5 %) and the mean
  depth is 3,772 m (3,969 m).
- The ocean floor stays a display product. Only volcanic islands read it, as they
  rise from it: on seed 1337 the same 259 volcanoes emerge, and 59 of their 2,251
  island nodes change.
- Aethelara has less margin than Earth: sea within 200 km past a shelf edge is 16.4 %
  of its sea against 20.8 %. Beyond that, 5.3 % of the sea is 200–3,000 m deep against
  Earth's 6.2 %; the planet has no ocean plateaus or marginal basins.
- Old floor is deeper than Earth's: 24 % of the sea lies at 5–6 km against 20 %.

## Revision (2026-12-03): lengths by margin type

[ADR-0189](0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md) (P2, relief v59)
keeps the slope with its foot and the rise to the plate's floor (decisions 1 and 3) but
replaces how their lengths are set: the slope-length noise (`SLOPE_LENGTH_M`,
`SLOPE_LENGTH_SPREAD`, `SLOPE_LENGTH_RANGE_M`), the fixed 350 km rise (`RISE_LENGTH_M`)
and the shelf-width noise give way to shelf, slope and rise lengths by margin type and
land-part size at coast-segment scale. Slope and rise fall as 1 − exp(−(d / L)^1.4),
not as one exponential (decision 1), and the rise now starts at the foot, one slope
length past the shelf edge, as decision 3 says; the code had started it at the edge.
Where the margins of several lands reach a sea node, the shallowest of their floors
stands, so an island on a continent's shelf sits on the shelf; off leading coasts the
coastal trench's inner wall replaces the slope and rise landward of its axis.
