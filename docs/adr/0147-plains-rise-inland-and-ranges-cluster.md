# ADR-0147: Plains rise inland and ranges cluster

- Status: accepted (experimental product path)
- Date: 2026-11-16
- Refines the basin plains of
  [ADR-0146](0146-platforms-sag-into-broad-basins.md), the procedural forcing of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the rates of
  [ADR-0144](0144-swells-and-plateaus-rise-late-shields-slowly.md) and
  [ADR-0145](0145-steep-channels-by-steepness-not-slope.md); relief algorithm
  `sphere-mesh-stream-power-v45`.
- Evidence: [mid-height land](../research/relief/2026-11-16-mid-height-land.md).
- Refined by [ADR-0148](0148-plains-carry-shallow-valleys.md): plains are graded by
  the area each node drains, no gentler than 2.7e-4.
- The overlapping-window defect below is fixed by
  [ADR-0149](0149-inherited-rivers-bring-what-they-gathered-beyond-the-rim.md); the
  regional tests' parent no longer keeps the old coverage.

## Context

On 12 km cells Aethelara's land at 200–500 m had a median slope of 0.0046, twice
Earth's 0.0023. Half of its land (49 %) had 500 m or more of relief within 50 km,
against Earth's 37 %, and only 7.4 % of it was smooth (under 250 m of relief) at
200–500 m, against Earth's 16.9 %. The land was split in two:

- **Basin plains sat low.** Graded at 1e-4 from their outlets, they stood a median
  63 / 98 m at 100–300 / 300–700 km from the coast, where Earth's nearly flat land on
  more than 1 km of sediment stands 100 / 205 m, rising about 0.26 m per km.
- **Everything else stood high and rough**, 607 / 601 m against 485 / 566 m on Earth.
  Minor ranges, hill country and active margins, placed by noise, crossed every
  continent: Earth's relief clusters in a few belts.

Lower uplift for minor ranges, margins and hill country moved the rough share by only
1–4 points.

## Decision

1. **Plains rise inland.** Basin plains are graded at 3e-4 (`PLAIN_SLOPE`) from where
   they spill, so they stand at the height of Earth's flat sediment land inland.
2. **Ranges cover less land.** The noise ranges that open minor ranges, hill country
   and active margins narrow (`MINOR_GATE`, `HILL_GATE`, `MARGIN_GATE`); ocean trenches
   follow the margins.
3. **Rates refitted** with them on the 200,000-node planet to ADR-0146's objective plus
   Earth's share of land with 500 m or more of relief within 50 km and of smooth land
   at 200–1,000 m (48 km cells): erodibility 2.9e-6 (3.3e-6), shields 11 m/Myr (8.7),
   swells 34 m/Myr over a run (29). The error fell from 3.26 to 2.37 in 50 runs.
4. The relief algorithm becomes `sphere-mesh-stream-power-v45`.

## Alternatives considered

- **Slower minor ranges, margins and hill country** (30 runs): the error fell only to
  3.11, and rough land from 37 to 36 % on 48 km cells (Earth 22.5 %).
- **Plains keeping more of the relief above them** (10 or 20 % instead of 4 %): flat
  land barely changed, as the flooded parts of a basin stay flat.

## Consequences

- On the 3.2M Aethelara 42.7 % of the land has 500 m or more of relief within 50 km
  (49.4 % under v44, Earth 36.8 %), and 13.1 % is smooth at 200–500 m (7.4 %, Earth
  16.9 %). The median slope is 0.0030 / 0.0083 / 0.0103 at 200–500 m, 500–1,000 m and
  1–2 km (0.0046 / 0.0090 / 0.0178; Earth 0.0023 / 0.0054 / 0.0101); slope p25 / p50 /
  p90 is 0.0005 / 0.0036 / 0.0238 (Earth 0.0009 / 0.0028 / 0.0229).
- Basin plains stand 98 / 180 m at 100–300 / 300–700 km from the coast. Ice-free land
  above 0.2 / 0.5 / 1 / 2 km is 70.2 / 41.1 / 17.6 / 1.9 % (66.2 / 40.7 / 14.8 / 1.8;
  Earth without its plateaus 69.4 / 37.9 / 17.8 / 3.2), its median 392 m (374, Earth
  379).
- **Lowlands are too flat.** 30.8 % of the land is nearly flat (27.3 %, Earth 26.0 %):
  59 / 32 / 12 / 8 / 0 % by height (Earth 47 / 26 / 12 / 10 / 6). Graded plains are flat
  at any cell size: 67 % of basin land is flat on 12 km cells, against 35 % of Earth's
  land on thick sediment, whose plains carry shallow valleys.
- Channels rising 1–3 mm/yr are steeper (k_sn 286 against 225, Earth 181); land more than
  1 km above the snowline is 0.030 % (Earth 0.038). Range A stands p95 3,754 m. 665 lakes
  cover 1.7 % of the land (678 and 2.2 %).
- Seed 1337: rough land 41.6 % (49.6), smooth land at 200–500 m 13.4 % (5.3), median
  302 m (256), highest bedrock 7,438 m (7,101).
- Overlapping regional windows over the regional tests' synthetic parent rank the two
  branches of one confluence near a routing rim differently and bend their lines up to
  310 m apart there; the test parent keeps the old coverage, and the defect is on the
  TODO list.
