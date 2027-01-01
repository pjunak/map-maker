# ADR-0145: Steep channels by steepness, not slope

- Status: accepted (experimental product path)
- Date: 2026-11-15
- Supersedes the threshold slope of
  [ADR-0141](0141-steep-channels-erode-faster-than-slope.md) and refines the process
  area of [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the river
  lengths of [ADR-0140](0140-heights-follow-earths-land-without-ice-sheets.md); relief
  algorithm `sphere-mesh-stream-power-v43`.
- Evidence: [steep ground](../research/relief/2026-11-15-steep-ground.md).

## Context

On ETOPO 2022 averaged onto the planet's 12 km cells, the steepest tenth of Earth's
land without its ice sheets falls 0.023 to its steepest neighbour, Aethelara's 0.015;
above 2 km 0.078 against 0.061. At the same relief within 50 km the two worlds have
the same median slope, but Earth's steep cells are steeper: its slopes are more
spread.

Routed alike, Earth's mountain cells that drain no neighbour fall a median 0.027 and
its cells draining 11–30 cells 0.0029: slope falls about as drainage area^-0.7 to
^-0.8 in mountains and ^-0.53 in lowlands. Aethelara's fell 0.018 and 0.0080, about as
area^-0.3 everywhere. Two parts of the erosion law flattened that contrast:

- **The process area.** A fixed 600 km² added to every node's drainage area is four
  12 km cells, so every headwater node eroded like a river of 741 km². On 48 km
  cells it is a quarter of a cell.
- **The threshold slope.** Erosion turned quadratic above a slope S_c, so on fast
  ground slope fell as (A + A0)^-m/2: half the concavity. Earth's channels keep their
  concavity on fast ground, which is why their steepness index k_sn = S A^0.45 is the
  measure that tracks erosion rate.

## Decision

1. **Steep channels by steepness.** Erosion is K (A + A0)^m S (1 + (A + A0)^m S / k_c):
   linear where channel steepness is low, quadratic where it is high, so channels keep
   their concavity m at every erosion rate. k_c is 190 (`STEEP_STEEPNESS`); Earth's
   10Be-dated channels stop steepening with erosion rate near k_sn 170–200. It
   replaces S_c and its spacing exponent: S_c 0.0174 on a 12 km mesh was this
   threshold seen through the mesh's headwater nodes.
2. **Process area 40 km²**, below a 12 km cell, so a fine mesh resolves its
   headwaters.
3. **Coarse edges stand for unresolved headwaters.** Each edge erodes at
   (spacing / 12 km)^0.23 times its length instead of ^0.11: a finer mesh resolves
   steeper headwaters near the divides, which a coarse node's height must include.
   The 200,000- and 3.2M-node Aethelara agree within 4 % at the median.
4. **Erodibility 3.3e-6**, refitted with k_c on the 200,000-node planet to the targets
   of ADR-0144 plus the flat share and median slope on 48 km cells (total error 2.39
   against 3.01 for v42's law on the same objective).
5. The relief algorithm becomes `sphere-mesh-stream-power-v43`.

## Alternatives considered

- **A smaller process area alone** (150 km², threshold slope kept) steepened every
  kind of ground alike: the steepest tenth reached only 0.019 while flat land fell
  to 19.9 %.
- **The steepness threshold alone** (600 km² kept) left 12 km slopes as they were
  (p90 0.0147) and lowered the ranges.
- **Shields rising late, as swells do**, to keep lowland flats: shield headwaters
  settle within a few Myr, so a late pulse leaves them at a fivefold steady slope;
  flat land on 48 km cells fell from 29 to 26 %.
- **Fitting shield uplift too** found nothing flatter than about 31 % on 48 km cells
  (Earth 38.6 %) without lowering land below Earth's.

## Consequences

- On the 3.2M Aethelara the steepest tenth falls 0.026 to a neighbour (0.015, Earth
  0.023): 0.0073 / 0.0168 / 0.0265 / 0.0415 / 0.0878 below 200 m, at 200–500 m,
  500–1,000 m, 1–2 km and above 2 km (Earth 0.0053 / 0.0121 / 0.0247 / 0.0418 /
  0.0784). Mountain cells that drain no neighbour fall a median 0.028 (Earth 0.027),
  and slope falls as drainage area^-0.55 at every relief.
- **Gentle ground is rougher.** The median slope is 0.0049 (0.0032, Earth 0.0028) and
  18.5 % of the land is nearly flat (24.5 %, Earth 26.0 %): 34 / 19 / 10 / 6 / 0 % by
  height (Earth 47 / 26 / 12 / 10 / 6). The old process area had hidden that
  Aethelara's gentle ground is rougher than Earth's at 48 km too (29 % flat against
  38.6 %). Mountain cells draining 11–30 cells fall 0.0058, twice Earth's.
- **Ranges stand nearer Earth's.** Range A stands 5,089 / 3,695 / 1,240 m within
  150 km (max / p95 / mean; 3,585 / 2,786 / 963 under v42; the Andes at Chimborazo
  4,189 / 3,884 / 1,661), its steepest tenth 0.099 (0.053, Andes 0.091). Ice-free
  land above 1 / 2 km is 15.3 / 1.9 % (13.9 / 1.3 %, Earth without its plateaus
  17.8 / 3.2 %), the median 407 m (376, Earth 379). Land more than 1 km above the
  snowline is 0.023 % (0.034, Earth 0.038).
- On the maps ranges draw ridged, with valleys cut into their flanks, and hill country
  is cut by branching valleys; shields barely change. Regional levels keep their own
  process area and linear erosion, and inherit the steeper planet.
- Seed 1337 peaks at 7,104 m (7,216 under v42), with 0.36 % of its land above 4 km.
