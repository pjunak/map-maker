# ADR-0148: Plains carry shallow valleys

- Status: accepted (experimental product path)
- Date: 2026-11-17
- Refines the basin plains of
  [ADR-0146](0146-platforms-sag-into-broad-basins.md) and
  [ADR-0147](0147-plains-rise-inland-and-ranges-cluster.md); relief algorithm
  `sphere-mesh-stream-power-v46`.
- Evidence: [lowland plains](../research/relief/2026-11-17-lowland-plains.md).
- Refined by [ADR-0150](0150-rivers-build-delta-plains.md): delta plains rise from the
  sea at the floor gradient, without fans.

## Context

Basin plains were graded at one gradient (3e-4) from where they spill, so 90 % of
their 12 km cells were nearly flat (falling less than 0.001 to their steepest
neighbour). On Earth's plains (more than 1 km of sediment, under 250 m of relief
within 50 km) half the cells are: those draining only themselves fall a median 0.0016,
those draining 4–10 cells 0.0006 and big rivers 0.0003, so plains carry shallow
valleys between low interfluves. At a given drainage area Earth's cells vary about
fourfold between quartiles, in dry plains as in wet (47–54 % flat in every rainfall
class).

## Decision

1. **Plains graded by drainage area.** Each plain node rises from where its plain
   spills at 0.0011 × (A / 150 km²)^-0.6, no gentler than 0.00027 (`PLAIN_HEAD_SLOPE`,
   `PLAIN_HEAD_AREA_M2`, `PLAIN_SLOPE_EXPONENT`, `PLAIN_SLOPE`), A being the area the
   node drains on the eroded surface before the basin sinks.
2. **Plains differ.** The head gradient varies smoothly from plain to plain by a
   log-normal factor of spread 0.8 (`PLAIN_SPREAD`), from its own stage seed
   (`planet.plains`).
3. The relief algorithm becomes `sphere-mesh-stream-power-v46`.

## Alternatives considered

- **Keeping more of the relief above a plain** (ADR-0147): flooded parts of a basin
  stay flat regardless.
- **Grading by drainage area alone**: medians matched Earth's, but only 5 % of the cells
  draining no neighbour were flat (Earth 32 %), and plains 34 % (Earth 50 %).
- **Gradient by rainfall**: Earth's plains are as flat in dry climates as in wet.

## Consequences

- On the 3.2M Aethelara 50.7 % of plain cells are nearly flat (89.8 % under v45, Earth
  50.1 %), their slope p25 / p50 / p75 0.00042 / 0.00098 / 0.00198 (Earth 0.00038 /
  0.00100 / 0.00208).
- 22.5 % of all land is nearly flat (30.8 %, Earth 26.0 %): 39 / 25 / 12 / 8 / 0 % below
  200 m, at 200–500 m, 500–1,000 m, 1–2 km and above 2 km (Earth 47 / 26 / 12 / 10 / 6).
  Lowlands outside basins are 20 % flat, where Earth's on less than 1 km of sediment are
  41 %; the flat plains had masked that.
- Interfluves lift the plains: ice-free land above 200 m is 74.2 % (70.2, Earth without
  its plateaus 69.4), the median 405 m (392, Earth 379). Smooth land at 200–500 m is
  15.8 % (13.1, Earth 16.9).
- 687 lakes cover 1.6 % of the land (665 and 1.7 %).
- On the regional map of a plain, rivers gather into branching networks instead of
  running in parallel down an even ramp; the app's 200,000-node globe barely changes.

## 2026-12-15. A minimum area for head grades

Relief v70 uses the larger of the drainage area and 300 km² in the slope
power law. At a head draining one node, its own area could vary by two orders
of magnitude and the slope copied the mesh into the plain. The regional slope
variation, lower slope limit, delta rule, drainage areas and flood order stay
as before. The [floor trial](../research/relief/2026-12-11-plain-floor-margins-and-rock-fabric.md)
selected 300 km² on both Earth grounds. See the [implementation checks](../research/relief/2026-12-15-plains.md)
for the scope of validation. Rebuild the planet to use the new grade.
