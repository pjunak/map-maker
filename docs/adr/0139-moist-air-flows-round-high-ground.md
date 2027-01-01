# ADR-0139: Moist air flows round high ground

- Status: accepted (experimental product path)
- Date: 2026-11-12
- Refines the provisional climate (milestone M3) of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md); climate algorithm
  `planet-climate-v9`, relief algorithm `sphere-mesh-stream-power-v35`.
- Evidence: [orographic hotspots](../research/climate-and-water/2026-11-12-orographic-hotspots.md).

## Context

Aethelara's wettest 30 km got 21 m of rain a year, three times Earth's (WorldClim 7 m;
gauges 10–13 m at a point), and 0.77 % of its land got over 5 m, 14 times Earth's
share. Its wettest ground was high: the wettest 0.1 % of tropical land lay at a median
4.2 km, where Earth's lies at 84 m, and tropical land 4–5 km high got 2 m a year on
average against Earth's 0.5 m.

Two rules made it. Air carried up to a node 2–4 km higher held 1.3–2 times what air at
that node's temperature holds, and the whole surplus rained there; on Earth, low-level
air rises over a range only about U/N high and flows round the rest (Smith 1979), so
it rains on the lower windward slopes and the air crossing high summits is drier. And
a boundary current's side of its basin was read from the direction of each node's
nearest coast, so bays, headlands and islands flipped it: 8.3 % of neighbouring
coastal lowland nodes differed by more than 3 °C, and warm sea air rained out its
surplus over the cold patches: flat coastal land got 8.7–10.1 m a year.

## Decision

1. **Blocking.** Over a node z high, only the share min(1, U / (N z)) of the low-level
   air rises over it, with U the climate's wind speed (7 m/s by default) and
   N = 0.01 s⁻¹ (`BLOCKING_STABILITY_HZ`), about 700 m. Only that share of the
   supersaturation and of the upslope lift's rain falls there; the rest of the
   surplus flows round and leaves the column without raining.
2. **Currents by stretch of coast.** The side of the basin a node lies on is averaged
   over 300 km (`CURRENT_SIDE_M`) before it sets the current, so islands and bays share
   their coast's current.
3. The climate algorithm becomes `planet-climate-v9` and the relief algorithm, eroded
   by the new runoff, `sphere-mesh-stream-power-v35`.

## Alternatives considered

- **Weaker upslope rain.** Scaling the upslope lift's rain by 0.6 as well thins the
  extremes below Earth's share in 100 km cells (0.015 % over 5 m against 0.037 %).
- **Blocking only the supersaturation, by the local wind.** It leaves 0.24 % of the
  200,000-node planet over 5 m, and belts with little wind would block low hills.
- **Lifting 1–3.3 km** (up to a moist buoyancy frequency): on the 200,000-node
  planet it leaves the wettest 1 % of tropical land at 0.66–1.25 km and two to seven
  times Earth's share over 5 m in 100 km cells.
- **A cap on rain.** No physical basis, and it would leave the wettest ground high.

## Consequences

- On the 3.2M Aethelara the wettest 30 km get 9.2 m a year (21.3 m before) on
  windward slopes 0.4–1.5 km high under the trades; the wettest 1 % of tropical land
  lies at a median 676 m (2,141 m), and range A's local map runs off 2.9 m (13.8 m).
- Land over 5 m is still 4.7 times WorldClim's share in 30 km cells (14 times before),
  partly because WorldClim smooths Earth's wettest spots.
- Land runoff falls from 327 to 295 mm, arid land from 34 to 30 %, ice sheets from
  5.7 to 4.5 % of land. High ground erodes a little less: land above 3 km grows from
  3.8 to 4.3 % and the highest point rises to 8,236 m. The Alps-like range gets
  0.3 m a year instead of 1.7 m, and its ice thins from 4.3 to 1.3 km on average.
- Neighbouring coastal lowland nodes no longer differ by more than 3 °C (8.3 % did).
- Regional maps follow: range A's local map draws a little over half its former
  streams, and the Alps-like range's province map, a smooth ice sheet before, draws
  snowy, dissected mountains with rivers and lakes. Overlapping maps still draw river
  ink in the same places (0.966–1.000).
