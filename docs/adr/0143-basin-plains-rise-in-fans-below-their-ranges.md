# ADR-0143: Basin plains rise in fans below their ranges

- Status: accepted (experimental product path)
- Date: 2026-11-13
- Refines the basin fill of
  [ADR-0085](0085-generate-planet-relief-on-a-sphere-mesh.md) (plains graded at 1e-4
  since `sphere-mesh-stream-power-v31`); relief algorithm
  `sphere-mesh-stream-power-v39`.
- Evidence: [basin-front nesting](../research/regional-maps/2026-11-13-basin-front-nesting.md),
  [piedmont fans](../research/relief/2026-11-13-piedmont-fans.md).

## Context

The planet filled sediment basins level from their spill at a grade of 1e-4 and kept
4 % of the buried relief above the fill. On Copernicus GLO-90 below the Zagros at
Kerman, the northern Apennines and the Himalaya, lowland 5–10 / 10–20 / 20–40 km from
the foot of a range falls a median 4.1 / 2.4 / 1.9 m per km, and 0–10 % of it falls
less than 0.5 m per km. Below Aethelara's basin-front range it fell 0.4 and 0.2 m per
km 5–10 and 10–20 km out, 57 and 91 % of it under 0.5. On such level ground each
regional level routed rivers that the planet does not carry by its own few tenths of
a metre of detail, and the local maps kept 0.64 of their province's rivers, where
Earth's DEMs routed alike keep 0.78–0.80.

## Decision

1. **Fans.** After the plain is filled, every flooded basin node rises by
   `fan_height_m` of its distance from the foot of the range: ground above the plain
   that reaches land beside the basin. The fall is 0.0104 × (distance / 2.5 km)^-0.7,
   Earth's median profile, out to 60 km, about 225 m at the foot. A fan stands at most
   30 % of the nearest range's height above the plain. Hills standing in the plain
   grow no fans.
2. **Outlets.** Where fans dam a plain's outlet, the river cuts through them, through
   basin ground only; ranges are not cut, and what stays closed fills.
3. The relief algorithm becomes `sphere-mesh-stream-power-v39`. Regional levels hold
   the planet's plain as before, so they carry the fans.

## Alternatives considered

- **Fans at the regional levels only.** Every level keeps the height of the level
  above at its spacing (ADR-0108), and fans of 100–200 m over 10–40 km are resolved
  at the planet's 12 km.
- **Refilling behind fan-raised outlets** levelled the plains behind them again,
  halving their fall.
- **Cutting outlets anywhere** let a few plains breach ridges to new outlets, by up to
  90 m.
- **Keeping fans off the plain's drainage paths** (every dammed path, or every trunk
  river of 5,000–50,000 km²) left plains with half to two thirds of the fall: on a
  wide plain those paths run its whole length.

## Consequences

- Below the basin-front range the province map's lowland falls 3.9 m per km 5–10 km
  out and 3.3 m per km 10–20 km out, 12 and 7 % of it under 0.5 m per km (Earth 3.1–5.6
  and 1.7–3.4 m per km, 0–10 %); it fell 0.4 and 0.2.
- Its nine local maps keep 0.71 of the province's rivers within a pixel (0.64 before;
  Earth's DEMs 0.78–0.80). Elsewhere province-to-local nesting moves by at most 0.07
  (the arid site 0.92 → 0.85), and shifted twins agree at 0.98–1.00.
- Planet-wide, plains fall 0.5–0.65 m per km within 48 km of their edge instead of
  0.16–0.20: a fan below a low range is capped by its height. Median land height, the
  share above 1 and 2 km, climate and runoff are unchanged; 554 lakes form instead of
  540; 553 basin nodes are cut by up to 113 m, and 52 range nodes move by at most 14 m.
