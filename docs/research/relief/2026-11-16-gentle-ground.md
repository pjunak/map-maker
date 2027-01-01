# Gentle ground — 2026-11-16

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [steep ground](2026-11-15-steep-ground.md#what-remains).
Decision: [ADR-0146](../../adr/0146-platforms-sag-into-broad-basins.md).

## Question

With its headwaters resolved, 18.5 % of Aethelara's land is nearly flat on 12 km cells
(falling less than 0.001 to its steepest neighbour) against Earth's 26 %, and 29 %
against 38.6 % on 48 km cells. Where is Earth's flat land, and why does Aethelara have
less?

## Earth

ETOPO 2022 averaged onto the planet's meshes ([hypsometry](2026-11-12-hypsometry.md)),
Antarctica and Greenland left out; sediment thickness from CRUST1.0 (Laske et al.
2013; the top of the upper sediments less the top of the upper crust, on its
1-degree grid; `crust1.bnds`, 4.1 MB, from the
[jrleeman/Crust1.0](https://github.com/jrleeman/Crust1.0) mirror, fetched 2026-11-15
and deleted after the item).

| Sediment | Land | Flat, 12 km cells | Median slope | Share of flat land | Flat, 48 km cells |
|---|---:|---:|---:|---:|---:|
| Under 0.1 km | 30 % | 15.7 % | 0.0049 | 18 % | 23.9 % |
| 0.1–1 km | 32 % | 25.2 % | 0.0031 | 31 % | 36.7 % |
| 1–3 km | 22 % | 33.5 % | 0.0019 | 28 % | 49.7 % |
| Over 3 km | 16 % | 37.0 % | 0.0017 | 23 % | 53.3 % |

- **Half of Earth's flat land lies on more than 1 km of sediment**, 38 % of its land.
- **At every distance from the coast**: 42 / 32 / 39 / 43 % of the land within 100 km,
  at 100–300 km, 300–700 km and 700–1,500 km of it lies on more than 1 km of sediment,
  30–38 % of it flat.
- **In broad basins.** On the 1-degree grid, 81 % of thick-sediment land below 60°
  lies in basins over 0.5 million km². The largest are the Sahara basins (7.3 million
  km²), the Great Plains and Gulf coast (5.5), the Chaco and Amazon foreland (5.0), the
  Russian platform and Caspian (4.2) and central Australia (2.5), then the Ganges plain,
  the Congo, the Pannonian basin, West Siberia, the Ogaden, Chad and the Kalahari.

## Aethelara

On the 3.2M v43 build its basins (forelands, intermontane basins and rift floors) cover
9.4 % of the land: 6 / 8 / 10 / 13 % by the same coast bands. They are 45 % flat;
outside them the land is 15 % flat, like Earth's land on little sediment. By dominant
uplift, shields are 30 % flat, swells 28 %, hill country 9 % and every kind of range
under 8 %.

The procedural forcing already has a broad swell field (1,000–3,000 km) for dynamic
topography and uplifted shields, but only its high parts rise; nothing sinks where it
is low. Earth's platforms are a pattern of basins between swells (the Congo, Chad,
Taoudeni and Kalahari basins between the African swells).

## Trials

Platform basins in the low parts of the swell field, as deep as an intermontane basin
(800 m) and filled like it, bounded by ranges, margins, plateaus, rift shoulders and
flood basalts (procedural uplift above 0.02–0.1 mm/yr), hill uplift giving way inside
them (`pbasins.py`):

| Basins full below / none above (swell noise; share of land below it) | Basins | Flat | Flat by height | Median height | Slope p25 / p50 |
|---|---:|---:|---|---:|---|
| none (v43) | 10.0 % | 29.0 % | 60 / 26 / 16 / 7 / 0 | 430 m | 0.0009 / 0.0025 |
| -0.1 / 0 (21 / 34 %) | 32.8 % | 35.4 % | 71 / 27 / 15 / 8 / 0 | 394 m | 0.0005 / 0.0020 |
| 0 / 0.1 (34 / 53 %) | 46.5 % | 39.9 % | 77 / 23 / 15 / 8 / 0 | 344 m | 0.0002 / 0.0018 |
| Earth | 38 % on >1 km | 38.6 % | 70 / 42 / 17 / 12 / 6 | 379 m | 0.0006 / 0.0015 |

(The 200,000-node planet, 48 km cells; median heights of ice-free land.) Basins below
-0.1 to 0 come nearest Earth's flat share without lowering the land below it.

**Every seed alike.** Seed 1337's swell field runs lower: 47 % of its land lies below
-0.1 against 21 % on the default seed. With fixed thresholds its basins covered 52 % of
the land at 3.2M nodes, 40 % of it flat, and its median height fell from 309 to 209 m.
The basins now take the same shares of each world's land by its own swell field, full
over the lowest 21 % and fading out by the lowest 34 %: 33.1 % of the land on both
seeds at 200,000 nodes.

**Rates.** A Nelder-Mead fit of erodibility, shield and swell uplift with these basins
(ADR-0145's objective, 17 runs) moved the error from 2.41 to at best 2.24 (shields
× 1.24, swells × 1.13), while neighbouring runs scattered by 0.1; the rates stay.

## Effects

**The 3.2M build** (`sphere-mesh-stream-power-v44`, 12 km cells):

| | Slope p25 / p50 / p90 | Flat | By height |
|---|---|---:|---|
| Earth | 0.0009 / 0.0028 / 0.0229 | 26.0 % | 47 / 26 / 12 / 10 / 6 |
| v43 | 0.0016 / 0.0049 / 0.0256 | 18.5 % | 34 / 19 / 10 / 6 / 0 |
| v44 | 0.0008 / 0.0041 / 0.0257 | 27.3 % | 55 / 20 / 10 / 6 / 0 |

- **Basins** cover 31.9 % of the land, 34 / 30 / 37 / 27 % by coast band; 61 % of
  them is flat, 11 % of the land outside them.
- **Slopes by height** (p50 / p90): 0.0006 / 0.0059 below 200 m, 0.0046 / 0.0180 at
  200–500 m, 0.0090 / 0.0274 at 500–1,000 m (Earth 0.0011 / 0.0053, 0.0023 / 0.0121,
  0.0054 / 0.0247).
- **Heights.** Ice-free land above 0.2 / 0.5 / 1 / 1.5 / 2 / 3 km 66.2 / 40.7 / 14.8 /
  4.6 / 1.8 / 0.4 % (v43 72.0 / 42.8 / 15.3 / 4.7 / 1.9 / 0.4; Earth without its
  plateaus 69.4 / 37.9 / 17.8 / 7.1 / 3.2 / 0.6), median 374 m (407; Earth 379). Ranges
  and the steepest ground are unchanged (range A p95 3,689 m).
- **Water and climate.** 678 lakes, 111 closed, covering 2.2 % of the land (653, 95,
  1.8 %); runoff 247 mm; Köppen classes unchanged.
- **Seed 1337** gets 33.0 % basins at 3.2M nodes: 30.2 % of its land is flat (20.5 %),
  slope p25 / p50 / p90 0.0005 / 0.0037 / 0.0280, its median height 256 m (299), its
  highest bedrock 7,101 m.
- **Maps.** Hill country between the swells becomes broad plains crossed by rivers;
  ranges and the swells stand out from them. The level-1 regional window at 142.5° E
  34.4° N and the app's globe at 200,000 nodes show the same; on dry plains the
  intermittent rivers draw as many short parallel dashes.

## What remains

- **Mid-height land** (200–1,000 m) stays about twice as steep at the median as
  Earth's: basins fill to their outlets, mostly low, and the land below 200 m is now
  flatter than Earth's (55 % against 47 %).
- **Valley floors in mountains** stand twice as steep as Earth's
  ([steep ground](2026-11-15-steep-ground.md#what-remains)).

Scripts are kept locally in `artifacts/research-notes/gentle-ground/`
(`earth_sediment.py`, `basins.py`, `pbasins.py`, `pb_build.py`, `trials.sh`, `fit_pb.py`),
not tracked in the repository.

## References

- Laske, G., Masters, G., Ma, Z. and Pasyanos, M. (2013). Update on CRUST1.0 — a
  1-degree global model of Earth's crust. Geophysical Research Abstracts 15, EGU2013-2658.
