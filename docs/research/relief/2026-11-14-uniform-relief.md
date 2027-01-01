# Uniform relief — 2026-11-14

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [the fastest belts](2026-11-14-fastest-belts.md#what-remains).
Decision: [ADR-0144](../../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md).

## Question

On the planet's 12 km cells Earth's land has more nearly flat ground and steeper steep
ground than Aethelara's at every height. Where is Earth's flat land, and what keeps
Aethelara's from being flat?

## Earth

ETOPO 2022 averaged onto the planet's own meshes
([hypsometry](2026-11-12-hypsometry.md)), Antarctica and Greenland left out; a cell is
flat when it falls less than 1 m per km (0.001) to its steepest neighbour.

| Cells | Slope p25 / p50 / p90 | Flat | Flat below 200 m / 200–500 m / 500–1,000 m / 1–2 km / above 2 km |
|---|---|---:|---|
| 12 km (3.6M) | 0.0009 / 0.0028 / 0.0229 | 26.0 % | 47 / 26 / 12 / 10 / 6 % |
| 48 km (225k) | 0.0006 / 0.0015 / 0.0098 | 38.6 % | 70 / 42 / 17 / 12 / 6 % |

**Not only along rivers.** Routed alike on the 12 km cells, land within 30 km of a river
draining 100,000 km² is 47 % flat, 30–100 km away 34 %, 100–300 km 24 % and farther 16 %.

**Drier land is flatter.** Classed by the planet's own climate run on Earth's relief
(the [mountain-ice](../climate-and-water/2026-11-13-mountain-ice.md) harness), land below 500 m is 42 % flat
under 250 mm a year and 26 % over 2,000 mm; at 500–1,500 m, 16 and 3 %.

## Aethelara

On the 3.2M v39 build: slope 0.0021 / 0.0044 / 0.0161, 11.0 % flat, 25 / 11 / 3 / 1 / 0 %
by height. Flat land was short everywhere: 34 / 14 / 9 / 4 % by distance from a big
river, and about half Earth's in every rainfall class (land below 500 m 5–20 % flat, at
500–1,500 m 0–6 %).

**Why.** Procedural shields, swells and plateaus rose steadily for the whole run, so
every interfluve eroded to the slope that balances its uplift. Rivers of 1,000 km² on
shields rising 17 m/Myr with a median erodibility of 7e-7 settle at about 0.002, the
median slope of Aethelara's land below 200 m. The inherited relief is too smooth to
matter at the mesh scale (its finest octave, about 150 km, gives slopes of 0.0003).
Earth's flat uplands are old surfaces raised in pulses, with rivers cutting in from
their edges (the African plateaus, the Colorado Plateau).

## Trials

On the 200,000-node planet with its climate pass (48 km cells, against Earth's 48 km
figures), as multipliers of v39's rates:

| Shields | Swells | Inherited relief | Late share | Flat | By height | Land above 0.2 / 0.5 / 1 / 1.5 / 2 km |
|---:|---:|---:|---:|---:|---|---|
| 1 | 1 | 1 | 0 | 21.7 % | 47 / 23 / 8 / 2 / 1 | 74.6 / 43.2 / 16.3 / 6.4 / 2.5 |
| 0.5 | 1 | 1.5 | 0 | 27.5 % | 60 / 21 / 9 / 2 / 0 | 68.0 / 40.0 / 15.1 / 5.9 / 2.3 |
| 0 | 1 | 2 | 0 | 33.3 % | 68 / 19 / 8 / 1 / 0 | 61.1 / 35.5 / 13.3 / 5.1 / 2.1 |
| 1, late | 1, late (and plateaus) | 1 | 1 | 22.5 % | 36 / 37 / 17 / 18 / 1 | 94.3 / 68.8 / 36.9 / 19.7 / 6.2 |
| Earth | | | | 38.6 % | 70 / 42 / 17 / 12 / 6 | 70.8 / 38.3 / 17.8 / 6.9 / 3.0 |

Slower shields flatten the lowlands, late uplift the uplands; each alone moves the
heights away from Earth's.

**Fitted together.** A Nelder-Mead fit of shields, swells, inherited relief, erodibility
and the late share of swells and plateaus to the hypsometry targets of ADR-0140 and
ADR-0141 plus the flat share by height and the median slope (45 runs): shields × 0.39,
swells × 0.69, inherited relief × 1.79, erodibility × 1.06, late share 0.82, total error
2.21 against about 3.1 for v39. Held at 440 m of inherited relief, 30 runs reached 2.35 with
shields × 0.51, swells × 0.67 and erodibility × 1.12: the same flatness, and authored
low regions still reach their targets, which they did not with 790 m (ADR-0144).

## Effects

**At 200,000 nodes** with the product's rates (48 km cells): slope 0.0008 / 0.0023 /
0.0104, 29.9 % flat, 61 / 24 / 18 / 9 / 0 % by height (v39 0.0012 / 0.0027 / 0.0103,
21.7 %, 47 / 23 / 8 / 2 / 1; Earth 0.0006 / 0.0015 / 0.0098, 38.6 %, 70 / 42 / 17 / 12 /
6); land above 0.2 / 0.5 / 1 / 1.5 / 2 km 72.1 / 44.5 / 16.6 / 5.7 / 2.5 % (Earth 70.8 /
38.3 / 17.8 / 6.9 / 3.0).

**The 3.2M build** (`sphere-mesh-stream-power-v40`, 12 km cells):

| | Slope p25 / p50 / p90 | Flat | By height |
|---|---|---:|---|
| Earth | 0.0009 / 0.0028 / 0.0229 | 26.0 % | 47 / 26 / 12 / 10 / 6 |
| v39 | 0.0021 / 0.0044 / 0.0161 | 11.0 % | 25 / 11 / 3 / 1 / 0 |
| v40 | 0.0011 / 0.0032 / 0.0152 | 24.2 % | 41 / 22 / 15 / 9 / 0 |

- **Heights.** Median 382 m (v39 400, Earth 379); land above 0.2 / 0.5 / 1 / 1.5 / 2 /
  3 km 69.3 / 40.8 / 14.3 / 4.1 / 1.7 / 0.5 % (v39 73.9 / 41.1 / 15.9 / 6.0 / 2.2 / 0.5;
  Earth without its plateaus at 12 km 69.4 / 37.9 / 17.8 / 7.1 / 3.2 / 0.6): high ground
  stands a little lower. Coast-band medians 136 / 424 / 408 / 639 m (129 / 430 / 424 /
  653). Land more than 1 km above the snowline 0.045 % (0.057; Earth 0.038).
- **Ranges** within 150 km (max / p95 / mean): range A 3,585 / 2,786 / 963 m (3,988 /
  3,111 / 1,195), further below the Andes at Chimborazo; the basin-front range 4,472 /
  3,953 / 2,647 m (3,586 / 3,085 / 2,084), nearer the Andes at Aconcagua (4,939 / 4,261
  / 2,198); the Alps-like massif 5,465 / 4,784 / 3,469 m (5,537 / 4,992 / 3,626).
- **Lakes** 623 instead of 554; runoff 245 mm, ice 2.1 % of
  land, Köppen classes nearly unchanged.
- **Maps.** On the world maps and in the app's globe, broad interiors and plateaus draw
  smoother, with fewer hills, and the ranges stand out from them.

**Regional maps** at the six sites of the [river-runoff report](../maps-and-app/2026-11-11-rivers-by-runoff.md),
province to local nesting (v39 → v40): range A 0.84 → 0.85, the Alps-like range 0.82 →
0.86, the temperate lowland 0.74 → 0.68, the basin front 0.71 → 0.60 in one disc and
0.71 → 0.68 pooled over nine (Earth's DEMs 0.78–0.80). The arid site's local map now
draws all its rivers dashed, as seasonal, so it has no solid ink to nest. Shifted twins
agree at 0.98–1.00 within a pixel.

## What remains

- **Steep ground** stays gentler than Earth's on 12 km cells (p90 slope 0.0152 against
  0.0229), and range A stands further below the Andes at Chimborazo.
- **High ground** stands a little lower than Earth's (14.3 % of land above 1 km against
  17.8 %).

Scripts are kept locally in `artifacts/research-notes/uniform-relief/` (`flats_context.py`,
`flats_climate.py`, `spread.py`, `pulse_slow.py`, `fit_flat.py`) and
`artifacts/research-notes/fast-belts/try_q.py`, not tracked in the repository.
