# Lowland plains — 2026-11-17

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [mid-height land](2026-11-16-mid-height-land.md#what-remains).
Decision: [ADR-0148](../../adr/0148-plains-carry-shallow-valleys.md).

## Question

Graded at one gradient from where they spill, Aethelara's basin plains are nearly flat
on 12 km cells almost everywhere, and 59 % of its land below 200 m is flat against
Earth's 47 %. How are Earth's plains shaped at that scale?

## Earth's plains

ETOPO 2022 on the planet's 3.6M-node mesh ([hypsometry](2026-11-12-hypsometry.md));
plains are cells on more than 1 km of sediment (CRUST1.0,
[gentle ground](2026-11-16-gentle-ground.md)) with under 250 m of relief within about
50 km, 23 % of Earth's land without its ice sheets. Both worlds are routed alike
(steepest descent, area counted in cells). Steepest slope to a neighbour by the cells a
cell drains:

| Drainage (cells) | Share | Earth p25 / p50 / p75 | Flat | v45 p25 / p50 / p75 | Flat |
|---|---:|---|---:|---|---:|
| 1 | 43 % | 0.00076 / 0.00164 / 0.00301 | 32 % | 0.00030 / 0.00039 / 0.00066 | 82 % |
| 2–3 | 23 % | 0.00046 / 0.00103 / 0.00194 | 49 % | 0.00030 / 0.00032 / 0.00044 | 89 % |
| 4–10 | 18 % | 0.00024 / 0.00061 / 0.00126 | 67 % | 0.00030 / 0.00030 / 0.00038 | 94 % |
| 11–30 | 10 % | 0.00009 / 0.00036 / 0.00087 | 79 % | 0.00030 / 0.00030 / 0.00034 | 96 % |
| 31–100 | 4 % | 0.00009 / 0.00032 / 0.00075 | 83 % | 0.00030 / 0.00030 / 0.00031 | 98 % |
| Over 100 | 2 % | 0.00012 / 0.00027 / 0.00058 | 90 % | 0.00030 / 0.00030 / 0.00030 | 98 % |
| All | | 0.00038 / 0.00100 / 0.00208 | 50.1 % | 0.00030 / 0.00030 / 0.00044 | 89.8 % |

Earth's plains fall about as drainage area^-0.6 from the smallest cells to rivers of
2,500 km², then level off near 0.0003: they carry shallow valleys between low
interfluves. Aethelara's plains were even ramps.

**Not by climate.** Classed by the planet's climate run on Earth's relief
([mountain ice](../climate-and-water/2026-11-13-mountain-ice.md)), Earth's plains are 51 / 47 / 50 / 52 / 54 %
flat under 250, 250–500, 500–1,000, 1,000–2,000 and over 2,000 mm of rain a year.

## Trials

3.2M builds of Aethelara, plains graded per node by the area it drains on the eroded
surface before the basin sinks:

| Grade | Plain cells flat | Cells draining 1 cell, p50 / flat | All land flat | Flat below 200 m |
|---|---:|---|---:|---:|
| 0.0003 everywhere (v45) | 89.8 % | 0.00039 / 82 % | 30.8 % | 59 % |
| 0.0016 (A / 150 km²)^-0.6, min 0.00027 | 34.0 % | 0.00193 / 5.5 % | 18.8 % | 29 % |
| 0.0013 × spread 0.8 | 46.1 % | 0.00191 / 22 % | 21.2 % | 36 % |
| 0.0011 × spread 0.8 (v46) | 50.7 % | 0.00167 / 27 % | 22.5 % | 39 % |
| Earth | 50.1 % | 0.00164 / 32 % | 26.0 % | 47 % |

Graded by area alone, every small cell fell alike; Earth's vary about fourfold between
quartiles at a given drainage area. A smooth log-normal factor on the head gradient
(spread 0.8, varying over about 750 km) lets plains differ as Earth's do.

**Lowlands outside basins.** With the plains Earth-like, the lowlands' shortfall moves
outside them: below 200 m on v46, Aethelara's basins are 45 % flat (Earth's land on
more than 1 km of sediment 51 %), its other lowlands 20 % (Earth's on less sediment
41 %).

## Effects

**The 3.2M build** (`sphere-mesh-stream-power-v46`, 12 km cells):

- **Plains**: 50.7 % flat, slope p25 / p50 / p75 0.00042 / 0.00098 / 0.00198; by drainage
  class 27 / 52 / 75 / 91 / 95 / 97 % flat (Earth 32 / 49 / 67 / 79 / 83 / 90). Basins
  cover 34.4 % of the land and are 40 % flat (Earth's land on thick sediment 35 %).
- **All land**: slope p25 / p50 / p90 0.0013 / 0.0039 / 0.0237 (v45 0.0005 / 0.0036 /
  0.0238; Earth 0.0009 / 0.0028 / 0.0229); 22.5 % flat, 39 / 25 / 12 / 8 / 0 % by height
  (59 / 32 / 12 / 8 / 0; Earth 47 / 26 / 12 / 10 / 6). Median slope below 200 m 0.0016
  (0.0005, Earth 0.0011).
- **Heights**: interfluves lift the plains. Basins stand 58 / 135 / 238 / 437 m by coast
  band (39 / 98 / 180 / 388; Earth's land on thick sediment 85 / 208 / 324 / 370).
  Ice-free land above 0.2 / 0.5 / 1 / 2 km 74.2 / 41.9 / 17.7 / 1.9 % (70.2 / 41.1 / 17.6
  / 1.9; Earth without its plateaus 69.4 / 37.9 / 17.8 / 3.2), median 405 m (392; Earth
  379). Smooth land at 200–500 m 15.8 % (13.1; Earth 16.9).
- **Water**: 687 lakes, 151 closed, covering 1.6 % of the land (665, 117, 1.7 %).
- **Seed 1337**: plains 47.6 % flat, all land 23.1 % (32.9 %), median height 332 m
  (302).
- **Maps**: the level-1 regional window over the plain at 142.5° E 34.4° N drew long
  parallel rivers down an even ramp under v45; under v46 they gather into branching
  networks. The app's globe at 200,000 nodes barely changes, its cells draining at least
  2,262 km².

## What remains

- **Lowlands outside basins** are 20 % flat below 200 m against 41 % for Earth's
  lowlands on less than 1 km of sediment, and land below 200 m is 25.8 % of the land
  against Earth's 29.8 %.

Scripts are kept locally in `artifacts/research-notes/lowland-plains/` (`plain_slopes.py`),
with the builds run through `artifacts/research-notes/mid-height/trials.sh`, not tracked
in the repository.
