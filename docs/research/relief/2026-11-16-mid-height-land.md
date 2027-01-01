# Mid-height land — 2026-11-16

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [gentle ground](2026-11-16-gentle-ground.md#what-remains).
Decision: [ADR-0147](../../adr/0147-plains-rise-inland-and-ranges-cluster.md).

## Question

With platform basins (ADR-0146) Aethelara's land below 200 m was flatter than Earth's
on 12 km cells (55 % against 47 %), while at 200–1,000 m its median slope was about
twice Earth's. What is Earth's mid-height land, and why is Aethelara's rougher?

## Height and relief

ETOPO 2022 on the planet's meshes ([hypsometry](2026-11-12-hypsometry.md)), ice sheets
left out; R50 is the highest minus the lowest land within about 50 km. Share of the land
by height and R50 on 12 km cells:

| Height | Earth R50 <250 / 250–500 / 500–1k / 1–2k / >2k m | v44 |
|---|---|---|
| Below 200 m | 21.3 / 4.5 / 2.8 / 1.0 / 0.2 | 18.6 / 5.8 / 7.1 / 1.9 / 0.3 |
| 200–500 m | 16.9 / 6.9 / 4.7 / 1.9 / 0.3 | 7.4 / 5.9 / 8.0 / 3.7 / 0.6 |
| 500–1,000 m | 4.4 / 5.3 / 5.7 / 3.6 / 0.6 | 4.9 / 5.4 / 8.0 / 6.4 / 1.2 |
| 1–2 km | 1.8 / 2.0 / 4.2 / 4.8 / 1.4 | 1.4 / 1.2 / 3.4 / 5.1 / 1.8 |
| Above 2 km | 0.0 / 0.1 / 1.1 / 2.4 / 2.0 | 0.0 / 0.0 / 0.1 / 0.5 / 1.3 |

- **Too much rough land.** 49.4 % of Aethelara's land has 500 m or more of relief within
  50 km, Earth's 36.8 % (on 48 km cells 37.2 against 22.5 %).
- **Too little smooth land at 200–500 m**: 7.4 against 16.9 % (9.5 against 21.8 % on
  48 km cells).
- At the same height and relief the two worlds are about as steep; Aethelara's shields
  at 200–500 m are as smooth as Earth's land there (48 % with R50 under 250 m, Earth 55 %).

**Where the land stands.** Median heights by distance from the coast (0–100 / 100–300 /
300–700 / 700–1,500 km):

| | 0–100 km | 100–300 km | 300–700 km | 700–1,500 km |
|---|---:|---:|---:|---:|
| Earth, on more than 1 km of sediment | 85 | 208 | 324 | 370 |
| Earth, its flat part | 12 | 100 | 205 | 241 |
| Earth, on less sediment | 218 | 485 | 566 | 654 |
| v44 basins | 40 | 63 | 98 | 252 |
| v44 other land | 275 | 607 | 601 | 769 |

Earth's flat land on thick sediment rises about 0.26 m per km of distance from the coast
(least squares). Aethelara's basin plains, graded at 1e-4 from their outlets, sat at
nearly sea level far inland, and its other land stood above Earth's: the smooth land was
too low and the rest too high and rough.

**What the rough land is.** On the 200,000-node v44, land with 500 m or more of relief is
active margins 7.8 % of all land (median uplift 0.41 mm/yr), basins beside ranges 8.3 %,
minor ranges 7.0 % (0.25 mm/yr), great ranges 5.3 %, hill country 4.5 % and shields
3.1 %. Minor ranges, hill country and margins are placed by noise over every continent;
Earth's relief clusters in a few belts.

## Trials

On the 200,000-node planet with its climate pass (48 km cells):

| Change | Rough land | Smooth at 200–500 m | Flat by height | Median height |
|---|---:|---:|---|---:|
| v44 | 37.2 % | 9.5 % | 71 / 27 / 15 / 8 / 0 | 394 m |
| Minor ranges' uplift × 0.61 | 34.2 % | 9.9 % | | |
| Margins' uplift × 0.61 | 33.7 % | 10.0 % | | |
| Hill uplift × 0.61 | 35.1 % | 10.4 % | | |
| Minor ranges cover less (gate + 0.3) | 31.1 % | 10.6 % | 73 / 26 / 17 / 7 / 0 | 349 m |
| Plains graded at 2e-4 | 36.6 % | 12.0 % | | 402 m |
| Plains graded at 3e-4 | 36.0 % | 14.0 % | 67 / 39 / 18 / 8 / 0 | 420 m |
| Earth | 22.5 % | 21.8 % | 70 / 42 / 17 / 12 / 6 | 379 m |

Graded at 3e-4, basin plains stand a median 106 / 201 m at 100–300 / 300–700 km from the
coast, as Earth's flat sediment land (100 / 205 m).

**Fits.** Nelder-Mead on ADR-0146's objective plus the squared log errors of rough land
and of smooth land at 200–500 and 500–1,000 m:

- **Rates alone** (minor ranges, margins, hill country, swells; 30 runs): from 3.26 to
  3.11, rough land 36 %.
- **With plains at 3e-4 and the coverage of minor ranges, hill country and margins**
  (erodibility, shields, swells, hill uplift and three coverage shifts; 50 runs): 2.37,
  with erodibility × 0.89, shields × 1.24, swells × 1.17, hill uplift × 0.91 and the
  noise thresholds of minor ranges, hill country and margins raised by 0.24 / 0.07 /
  0.18. Rough land 31.6 %, smooth land at 200–500 m 14.9 %, flat by height 69 / 39 / 17
  / 12 / 0 %, land above 1 km 18.6 % (Earth 17.8 %).

The product rounds these: erodibility 2.9e-6, shields 11 m/Myr, swells 34 m/Myr, hill
uplift kept, thresholds raised by 0.25 / 0.1 / 0.2.

**Plains with more relief.** Keeping 10 or 20 % of the relief above a plain instead of
4 % left flat land at 36.5 and 35.8 % (36.8 %): flooded parts of a basin are flat
regardless.

## Effects

**The 3.2M build** (`sphere-mesh-stream-power-v45`, 12 km cells):

| | Earth | v44 | v45 |
|---|---|---|---|
| Rough land (R50 ≥ 500 m) | 36.8 % | 49.4 % | 42.7 % |
| Smooth land at 200–500 m | 16.9 % | 7.4 % | 13.1 % |
| Median slope at 200–500 / 500–1,000 m / 1–2 km | 0.0023 / 0.0054 / 0.0101 | 0.0046 / 0.0090 / 0.0178 | 0.0030 / 0.0083 / 0.0103 |
| Slope p25 / p50 / p90 | 0.0009 / 0.0028 / 0.0229 | 0.0008 / 0.0041 / 0.0257 | 0.0005 / 0.0036 / 0.0238 |
| Flat land | 26.0 % | 27.3 % | 30.8 % |
| Flat by height | 47 / 26 / 12 / 10 / 6 | 55 / 20 / 10 / 6 / 0 | 59 / 32 / 12 / 8 / 0 |
| Ice-free land above 0.2 / 0.5 / 1 / 2 km | 69.4 / 37.9 / 17.8 / 3.2 | 66.2 / 40.7 / 14.8 / 1.8 | 70.2 / 41.1 / 17.6 / 1.9 |
| Median height | 379 m | 374 m | 392 m |

(Earth's heights without its plateaus.)

- **Basin plains** cover 34.5 % of the land and stand 39 / 98 / 180 / 388 m by coast band;
  other land 293 / 634 / 659 / 867 m.
- **Ranges and peaks.** Range A stands p95 3,754 m; land more than 1 km above the
  snowline 0.030 % (Earth 0.038 %); k_sn at 0.1–0.3 / 0.3–1 / 1–3 mm/yr 112 / 159 / 286
  (98 / 142 / 225; Earth 112 / 168 / 181).
- **Water.** 665 lakes, 117 closed, covering 1.7 % of the land (678, 111, 2.2 %).
- **Seed 1337**: rough land 41.6 % (49.6), smooth land at 200–500 m 13.4 % (5.3), flat
  32.9 % (30.2), median height 302 m (256), highest bedrock 7,438 m (7,101).
- **Regional tests.** Over the regional tests' synthetic parent, the new coverage put a
  confluence near one window's routing rim whose two branches the two overlapping
  windows ranked differently; their traced lines bent up to 310 m apart there, where
  they otherwise agree within a few metres. The test parent keeps the old coverage, as
  it keeps its old rates.

## What remains

- **Lowland plains are too flat** on 12 km cells: 59 % of the land below 200 m against
  47 %, and 67 % of basin land against 35 % of Earth's land on thick sediment. A plain
  graded to its outlet is flat at any cell size, while Earth's plains carry shallow
  valleys (on 48 km cells the shares agree: 70 against 70 %).
- **Rough land** still covers 42.7 % against 36.8 %.
- **Regional confluences.** Overlapping windows can rank the branches of a confluence
  near a routing rim differently.

Scripts are kept locally in `artifacts/research-notes/mid-height/` (`relief_table.py`,
`kinds.py`, `basin_heights.py`, `gates.py`, `pfset.py`, `pf_build.py`, `trials.sh`,
`fit_mid.py`, `fit_mid2.py`, `overlap/far_points.py`), not tracked in the repository.
