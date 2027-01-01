# Piedmont fans — 2026-11-13

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [basin-front nesting](../regional-maps/2026-11-13-basin-front-nesting.md#what-remains).
Decision: [ADR-0143](../../adr/0143-basin-plains-rise-in-fans-below-their-ranges.md).

## Question

Earth's lowland falls 3–6 m per km 5–10 km below a range; Aethelara's basin front fell
0.4, and on such level ground its local maps kept fewer of their province's rivers than
Earth's DEMs do. Where should piedmont fans be made, and what do they change?

## Where

Every regional level keeps the height of the level above at its spacing (ADR-0108).
Earth's fans stand 100–200 m above their plain over 10–40 km, which the planet's 12 km
mesh resolves, so they belong to the planet's plain; the regional levels hold that
plain and its refined margin and so carry the fans. The trial of the
[basin-front report](../regional-maps/2026-11-13-basin-front-nesting.md#trial-fans-on-the-planets-plains)
failed on how fans met the plain's drainage, not on where they were made.

## Design

Earth's median piedmont profile from that report, as a fall of
0.0104 × (distance / 2.5 km)^-0.7 out to 60 km: 4.9 / 3.0 / 1.9 / 0.6 m per km over
5–10 / 10–20 / 20–40 / 40–80 km (Earth 4.1 / 2.4 / 1.9 / 0.55). Heights above the
plain, about 225 m at the foot, are added to the filled plain by distance from the foot
of its ranges, at most 30 % of the nearest range's height above the plain.

Variants, refilled from the 3.2M v38 surface (`fan_iter.py`), by the plain's median
fall 0–12 / 12–24 / 24–48 km from its edge, over all plains and at the basin front:

| Variant | All plains | Basin front | Fault |
|---|---|---|---|
| Fans from the basin's margin, refilled | 1.1 / 0.8 / 0.5 | | Fans from hills in the plain; refills level the plains behind fan-raised outlets |
| From the foot of the slopes, outlets cut anywhere | 1.5 / 1.2 / 1.0 | 2.9 / 2.2 / 1.5 | 120 range nodes cut, by up to 92 m, to new outlets |
| Fans held below what drains to them along the plain's drainage | 0.7 / 0.8 / 0.6 | 1.4 / 1.0 / 1.2 | That drainage runs along the foot, so fans shrink |
| Dammed paths alone held | 0.7 / 0.6 / 0.4 | 1.3 / 0.8 / 1.0 | Dammed paths run the length of the plains |
| Trunk rivers of 50,000 km² keep the floor | 1.0 / 0.8 / 0.8 | 1.6 / 2.2 / 1.0 | |
| **Outlets cut through basin ground only, the rest filled** | 1.3 / 0.9 / 0.6 | 2.9 / 2.2 / 1.3 | 173 range-valley nodes fill by up to 31 m |

The last is kept: rivers cut through fans and sunk hills within basins (307 nodes, a
median 18 m), no range is cut, and the valleys that fill behind fans are as Earth's
tributary valleys aggrade behind a fan.

## Effects

The 3.2M build, `sphere-mesh-stream-power-v39`, against v38:

- **Plains.** Basin plains, by their own fall below 1 m per km in v38, fall 0.65 /
  0.61 / 0.49 m per km 0–12 / 12–24 / 24–48 km from their edge instead of 0.20 / 0.17 /
  0.16; many ranges beside a plain are low and cap their fans.
- **Heights.** 33,122 land nodes change, all in basins but 52, which move by at most
  14 m; basins rise by a median 0 m, 51 m at the 90th percentile, 225 m at most, and
  553 nodes are cut by up to 113 m. The median land height is 403 m (401), land above
  1 and 2 km 16.18 and 2.22 % (16.17 and 2.22). Climate and runoff are unchanged.
- **Lakes.** 554 instead of 540, 68 endorheic (70).
- **At 200,000 nodes**, the app's planet, nodes lie about 51 km apart and a fan spans
  about one: in the app's globe at the basin front 4,275 of 512,000 atlas pixels change
  at 16x and none at 62.5x.

**The basin front** (province window, 333 m pixels, fall over 3 km by distance from
ground falling over 20 m per km):

| | 5–10 km | 10–20 km |
|---|---|---|
| Earth (Kerman, Po plain, Terai) | 3.1–5.6 m per km, 0–10 % flat | 1.7–3.4 m per km, 2–9 % flat |
| v37 | 0.4 m per km, 57 % flat | 0.2 m per km, 91 % flat |
| v39 | 3.9 m per km, 12 % flat | 3.3 m per km, 7 % flat |

**Nesting** over the nine local maps of the basin front: 0.71 of the province's river
ink within a province pixel (v37 0.64, v36 0.74; Earth's DEMs 0.78–0.80). By the
province's fall under 0.5 / 0.5–2 / 2–10 / over 10 m per km: 0.53 / 0.67 / 0.64 / 0.75
(v37 0.47 / 0.55 / 0.61 / 0.72), with a fifth of the province's river on flat ground
that it had (220 pixels against 1,001).

**The six sites** of the [river-runoff report](../maps-and-app/2026-11-11-rivers-by-runoff.md), province
to local nesting (v37 → v39): the basin front 0.55 → 0.71, the temperate lowland 0.72 →
0.74, the arid site 0.92 → 0.85 (its local map draws twice the ink, 11.0 per 1,000
land pixels instead of 5.7), range A 0.87 → 0.84, the Alps-like range 0.82 both.
Region to province on the basin front falls from 0.81 to 0.73. Shifted twins agree at
0.98–1.00 within a pixel; the temperate lowland's local twins at 0.99 instead of
0.88–0.92.

## What remains

- **Plains below low ranges** stay flatter than Earth's: a fan stands at most 30 % of
  its range's height above the plain, and on the 12 km mesh the plains fall about
  0.5–0.65 m per km within 48 km of their edge.
- **Nesting** on the basin front, 0.71, stays below Earth's 0.78–0.80.
- **The app-sized planet** barely carries fans: at 51 km between nodes they span about
  one node.

Scripts are kept locally in `artifacts/research-notes/nesting/` (`fan_iter.py`,
`fan_fall.py`, `multi_local.py`, `pooled_fall.py`) and
`artifacts/research-notes/river-runoff/` (`eval_windows.py`, `metrics.py`), not tracked
in the repository.
