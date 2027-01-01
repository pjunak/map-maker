# ADR-0150: Rivers build delta plains

- Status: accepted (experimental product path)
- Date: 2026-11-17
- Refines the basin plains of
  [ADR-0146](0146-platforms-sag-into-broad-basins.md) and
  [ADR-0148](0148-plains-carry-shallow-valleys.md); relief algorithm
  `sphere-mesh-stream-power-v47`.
- Evidence: [coastal plains](../research/relief/2026-11-17-coastal-plains.md).

## Context

Within 25 km of the shore Aethelara's land was 10–13 % nearly flat on 12 km cells,
against Earth's 20–22 %, and only 8.6 % of the land within 100 km of the shore stood
below 25 m, against Earth's 16.3 %. Its land rose straight from its river mouths. On
Earth's 12 km cells, the land below 25 m nearest each ocean mouth of HydroRIVERS grows
about as the river's drainage area^0.46: a median 281 km² for rivers draining
1,000–10,000 km² and 2,400 km² for those draining 100,000–1,000,000 km², two to five
times Aethelara's.

## Decision

1. **Delta plains.** After erosion, ground below 100 m (`DELTA_MAX_HEIGHT_M`) within
   20 km × (A / 3,000 km²)^0.23 of a mouth draining A, at least 1,000 km² and at most
   80 km away (`DELTA_RADIUS_M`, `DELTA_REF_AREA_M2`, `DELTA_RADIUS_EXPONENT`,
   `DELTA_MIN_AREA_M2`, `DELTA_MAX_RADIUS_M`), sinks and fills like a sediment basin.
   It fills fully within two thirds of that radius and less towards its edge.
2. **Graded to the sea.** A delta plain rises from the sea at the gentlest plain
   gradient (`PLAIN_SLOPE`), and piedmont fans do not raise it.
3. **Held as a basin.** The build's basin depth includes delta plains, so regional
   levels hold them as they hold other sediment plains.
4. The relief algorithm becomes `sphere-mesh-stream-power-v47`.

## Alternatives considered

- **Deltas graded by drainage area like other plains, with fans** (radius 15 km):
  the grading and fans lifted the ground they filled, and low coastal land did not
  grow (2.03 against 2.04 % of the land).
- **Deltas of 40 km at 3,000 km², with fans**: low coastal land reached the same 2.92 %
  of the land, with deltas two to three times Earth's per river at the small end.
- **Deltas of 20 km raised by fans** where higher ground stands beside them: 2.46 %.
- **Less coastal uplift or softer shields**
  ([lowlands outside basins](../research/relief/2026-11-17-lowlands-outside-basins.md)): they
  lowered the land without flattening the coast.

## Consequences

- On the 3.2M Aethelara land within 12 / 12–25 km of the shore is 22 / 21 % nearly flat
  (10 / 13 % under v46, Earth 20 / 22 %), and 12.6 % of the land within 100 km of the
  shore stands below 25 m (8.6 %, Earth 16.3 %). Low coastal land is 2.92 % of all land
  (2.04 %, Earth 3.76 %), 81 % of it flat (Earth 79 %).
- Low land per mouth is about half to two thirds of Earth's at every river size.
  Land below 200 m is 42 % flat (39 %, Earth 47 %), all land 23.4 % (22.5 %, Earth
  26.0 %). Coastal land 25–100 km inland stays half as flat as Earth's.
- Seed 1337: low coastal land 3.37 % of its land (2.32 %), all land 24.1 % flat
  (23.1 %).
- Heights, ranges and lakes barely change (678 lakes, 1.6 % of the land).
