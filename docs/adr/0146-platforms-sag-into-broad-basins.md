# ADR-0146: Platforms sag into broad basins

- Status: accepted (experimental product path)
- Date: 2026-11-16
- Refines the procedural forcing of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) and the uplift of
  [ADR-0144](0144-swells-and-plateaus-rise-late-shields-slowly.md); relief algorithm
  `sphere-mesh-stream-power-v44`.
- Evidence: [gentle ground](../research/relief/2026-11-16-gentle-ground.md).
- Refined by [ADR-0147](0147-plains-rise-inland-and-ranges-cluster.md): plains are
  graded at 3e-4 and rise inland.
- Refined by [ADR-0148](0148-plains-carry-shallow-valleys.md): plains are graded by
  the area each node drains.
- Refined by [ADR-0151](0151-flood-basalts-are-hard-rock-stripped-from-rising-ranges.md):
  flood basalts no longer rise, so their cover alone bounds platforms.

## Context

With headwaters resolved ([ADR-0145](0145-steep-channels-by-steepness-not-slope.md)),
18.5 % of Aethelara's land fell less than 1 m per km to its steepest neighbour on
12 km cells, against Earth's 26 %, and its median slope was 0.0049 against 0.0028.

On CRUST1.0 sediment thickness, 38 % of Earth's land without its ice sheets lies on
more than 1 km of sediment. That land is 35 % flat on 12 km cells and holds half of
Earth's flat land; land on less than 100 m of sediment is 16 % flat. 81 % of the
thick-sediment land lies in basins over 0.5 million km² (the Sahara basins, the Great
Plains, the Chaco, the Russian platform, the Eyre and Congo basins), at every distance
from the coast. Aethelara's procedural basins lay only in front of and between great
ranges and in rifts: 9 % of its land. Outside them its land was 15 % flat, like Earth's
land on little sediment.

## Decision

1. **Platform basins.** Where the broad swell field is lowest, old platforms sag into
   basins 800 m deep (`PLATFORM_DEPTH_M`): fully over the lowest 21 % of each world's
   land by that field, fading out by its lowest 34 % (`PLATFORM_FULL`,
   `PLATFORM_EDGE`), so every seed gets as many. They fill with sediment like the
   flexural basins, into plains graded towards where they drain.
2. **Bounds.** Ranges, margins, plateaus, rift shoulders and flood basalts rising
   faster than 0.02–0.1 mm/yr (`PLATFORM_BOUND_UPLIFT`) bound them, and hill uplift
   gives way inside them.
3. **Rates kept.** A fit of erodibility, shield and swell uplift with the basins on the
   200,000-node planet moved its error from 2.41 to at best 2.24, within the scatter of
   neighbouring runs; the rates stay.
4. The relief algorithm becomes `sphere-mesh-stream-power-v44`.

## Alternatives considered

- **Basins over more of the low swell field** (fully over its lowest 34 % of land,
  fading out by 53 %) covered 47 % of the land on 48 km cells and stood its median at
  344 m (Earth 379).
- **Fixed swell-noise thresholds:** seed 1337's swell field runs lower, and basins
  covered 52 % of its land, 40 % of it flat, with its median height 209 m.
- **Slower or late-rising shields** could not flatten land outside basins without
  lowering it below Earth's or roughening it
  ([steep ground](../research/relief/2026-11-15-steep-ground.md)).

## Consequences

- On the 3.2M Aethelara basins cover 32 % of the land, 27–37 % in every band of
  distance from the coast. 27.3 % of the land is nearly flat on 12 km cells (18.5 %
  under v43, Earth 26.0 %): 55 / 20 / 10 / 6 / 0 % below 200 m, at 200–500 m, 500–1,000 m, 1–2 km and
  above 2 km (Earth 47 / 26 / 12 / 10 / 6). Slope p25 / p50 / p90 is 0.0008 / 0.0041 /
  0.0257 (0.0016 / 0.0049 / 0.0256; Earth 0.0009 / 0.0028 / 0.0229). On 48 km cells
  35.4 % is flat (29.0 %, Earth 38.6 %).
- The median height of ice-free land falls to 374 m (407, Earth 379); land above
  200 m to 66.2 % (72.0, Earth without its plateaus 69.4), above 1 km to 14.8 % (15.3,
  Earth 17.8). Ranges and the steepest ground do not change.
- 678 lakes cover 2.2 % of the land (653 and 1.8 %).
- Seed 1337 also gets 33 % basins: 30.2 % of its land is flat (20.5 %), and its median
  height falls from 299 to 256 m.
- On the maps hill country between swells becomes broad plains crossed by rivers.
- Land at 200–1,000 m stays about twice as steep at the median as Earth's: basins fill
  to their outlets, mostly low.
