# Steep ground — 2026-11-15

Catalog entry: D11 in the [decision catalog](../../decisions/relief.md).
Follows [uniform relief](2026-11-14-uniform-relief.md#what-remains).
Decision: [ADR-0145](../../adr/0145-steep-channels-by-steepness-not-slope.md).

## Question

On the planet's 12 km cells Earth's steepest tenth of land falls 0.023 to its steepest
neighbour and Aethelara's 0.015, and range A stands lower than the Andes at
Chimborazo. Where is Earth's steep ground, and what keeps Aethelara's gentle?

## Earth against Aethelara

ETOPO 2022 averaged onto the planet's own 3.6M mesh
([hypsometry](2026-11-12-hypsometry.md)), Antarctica and Greenland left out, against
the 3.2M v42 build; steepest slope to a land neighbour.

**By height** (p50 / p90):

| | Below 200 m | 200–500 m | 500–1,000 m | 1–2 km | Above 2 km |
|---|---|---|---|---|---|
| Earth | 0.0011 / 0.0053 | 0.0023 / 0.0121 | 0.0054 / 0.0247 | 0.0101 / 0.0418 | 0.0256 / 0.0784 |
| v42 | 0.0013 / 0.0063 | 0.0034 / 0.0121 | 0.0052 / 0.0161 | 0.0089 / 0.0250 | 0.0305 / 0.0607 |

**By relief within 50 km** (R50: highest minus lowest land within four mesh hops), the
median slopes agree and Earth's steep cells are steeper:

| R50 | Earth land / p50 / p90 | v42 land / p50 / p90 |
|---|---|---|
| Under 250 m | 44 % / 0.0011 / 0.0039 | 38 % / 0.0010 / 0.0029 |
| 500–1,000 m | 19 % / 0.0077 / 0.0244 | 24 % / 0.0082 / 0.0152 |
| 1–2 km | 14 % / 0.0154 / 0.0463 | 11 % / 0.0147 / 0.0259 |
| 2–3 km | 3 % / 0.0281 / 0.0762 | 2 % / 0.0211 / 0.0425 |

**Ranges** within 150 km (12 km cells): the Andes at Chimborazo and Aconcagua, the
Himalaya at Everest, the Alps, Taiwan and the Southern Alps have a steepest tenth of
0.052–0.105; Aethelara's range A, basin-front range and Alps-like massif 0.045–0.066.
On slope maps Earth's ranges are speckled, steep cells beside gentle valley cells;
Aethelara's were smooth bands of moderate slope.

**Slope against drainage area.** Both worlds routed alike (steepest descent, area
counted in cells), slope p50 of cells draining 1 / 2–3 / 4–10 / 11–30 / 31–100 cells:

| R50 | Earth | v42 |
|---|---|---|
| Under 250 m | 0.0018 / 0.0012 / 0.0007 / 0.0004 / 0.0003 | 0.0013 / 0.0012 / 0.0009 / 0.0005 / 0.0003 |
| 500–1,000 m | 0.0128 / 0.0070 / 0.0036 / 0.0015 / 0.0008 | 0.0103 / 0.0090 / 0.0064 / 0.0038 / 0.0024 |
| 1–2 km | 0.0248 / 0.0139 / 0.0069 / 0.0026 / 0.0010 | 0.0173 / 0.0156 / 0.0120 / 0.0078 / 0.0040 |

From 1 to 11–30 cells Earth's slope falls about as area^-0.53 in lowlands and ^-0.73
to ^-0.78 in mountains, Aethelara's as ^-0.28 to ^-0.34 everywhere: its headwaters
too gentle, its valley floors too steep.

## Why

- **The process area.** Erosion adds 600 km² to every node's drainage area. On a
  12 km mesh (141 km² cells) that is four cells, so a headwater node erodes like a
  741 km² river and stands little steeper than its trunk. On a 48 km mesh it is a
  quarter of a cell: there Aethelara's headwaters stand as steep as Earth's (0.016
  against 0.018).
- **The threshold slope** of ADR-0141. Erosion grows as S (1 + S / S_c), so on fast
  ground the steady slope falls as (A + A0)^-m/2, half the concavity it keeps on slow
  ground. Earth's channels keep their concavity at every erosion rate, which is why
  the steepness index k_sn = S A^0.45 tracks erosion rate across Earth's 10Be basins.
  S_c 0.0174 on a 12 km mesh, seen through its 741 km² headwaters, is a steepness of
  about 170, where Earth's k_sn stops growing with erosion rate.

## Trials

3.2M builds of Aethelara (12 km cells):

| Build | Slope p25 / p50 / p90 | Flat | Range A p95 | Land above 1 km |
|---|---|---:|---:|---:|
| Earth | 0.0009 / 0.0028 / 0.0229 | 26.0 % | 3,884 m (Andes) | 17.8 % (no plateaus) |
| v42 (600 km², threshold slope) | 0.0010 / 0.0032 / 0.0150 | 24.5 % | 2,786 m | 15.5 % |
| 150 km², threshold slope | 0.0014 / 0.0041 / 0.0189 | 19.9 % | 3,238 m | 17.7 % |
| 600 km², threshold steepness 170 | 0.0011 / 0.0033 / 0.0147 | 23.9 % | 2,550 m | 12.8 % |
| 40 km², threshold steepness 170 | 0.0016 / 0.0050 / 0.0254 | 18.1 % | 3,656 m | 17.1 % |

(Land above 1 km here counts ice surfaces.) Only both changes together reach Earth's
steep tail: with 40 km² and the steepness threshold the slope–area contrast is area^-0.55
at every relief and mountain headwaters fall 0.028 (Earth 0.027).

**Across meshes.** With a process area below a cell, a 3.2M mesh resolves headwaters
a 200,000-node mesh cannot, and stood 13 % higher at the median. Coarse edges now
stand for that relief: each erodes at (spacing / 12 km)^0.23 times its length instead
of ^0.11.

**Rates.** Erodibility and k_c fitted on the 200,000-node planet with its climate pass
to ADR-0144's objective (land above 0.2–2 km, coast-band medians, k_sn by uplift,
bedrock above the snowline, flat share by height and median slope on 48 km cells),
20 runs: erodibility 3.33e-6, k_c 188, total error 2.39, against 3.01 for v42's law on
the same objective. Adding the shield uplift (25 runs) found nothing better.

**Flat lowlands.** At 48 km Aethelara's land was already rougher than Earth's (29–32 %
flat against 38.6 %); the old process area had made 12 km headwaters gentle enough to
hide it. Within each R50 class the two worlds are about equally flat; Aethelara has too
little low-relief land. Two remedies failed:

- **Shields rising late**, as swells do: shield headwaters settle within about 3 Myr,
  so a late pulse leaves them at a fivefold steady slope; flat land on 48 km cells fell
  from 29 to 26 %.
- **Slower shields** in the fit raised flat land to about 32 % on 48 km cells only by
  lowering land below Earth's.

## Effects

**The 3.2M build** (`sphere-mesh-stream-power-v43`, 12 km cells, p50 / p90 by height):

| | Below 200 m | 200–500 m | 500–1,000 m | 1–2 km | Above 2 km |
|---|---|---|---|---|---|
| Earth | 0.0011 / 0.0053 | 0.0023 / 0.0121 | 0.0054 / 0.0247 | 0.0101 / 0.0418 | 0.0256 / 0.0784 |
| v43 | 0.0018 / 0.0073 | 0.0046 / 0.0168 | 0.0091 / 0.0265 | 0.0179 / 0.0415 | 0.0514 / 0.0878 |

- **Slopes.** p25 / p50 / p90 0.0016 / 0.0049 / 0.0256; the steepest tenth matches
  Earth's above 500 m, the median is 1.5–2 times Earth's at every height. Flat land
  18.5 % (34 / 19 / 10 / 6 / 0 % by height). Mountain cells draining 11–30 cells fall
  0.0058, twice Earth's.
- **Heights.** Ice-free land above 0.2 / 0.5 / 1 / 1.5 / 2 / 3 km 72.0 / 42.8 / 15.3 /
  4.7 / 1.9 / 0.4 % (v42 69.0 / 40.4 / 13.9 / 3.6 / 1.3 / 0.3; Earth without its
  plateaus 69.4 / 37.9 / 17.8 / 7.1 / 3.2 / 0.6), median 407 m (376; Earth 379). Land
  more than 1 km above the snowline 0.023 % (0.034; Earth 0.038). k_sn at <0.03 /
  0.03–0.1 / 0.1–0.3 / 0.3–1 / 1–3 mm/yr 12 / 55 / 98 / 143 / 225 (12 / 49 / 101 / 150
  / 238; Earth 48 / 86 / 112 / 168 / 181).
- **Ranges** within 150 km (max / p95 / mean, steepest tenth):

  | Range | v42 | v43 | Earth |
  |---|---|---|---|
  | Range A | 3,585 / 2,786 / 963 m, 0.053 | 5,089 / 3,695 / 1,240 m, 0.099 | Andes at Chimborazo 4,189 / 3,884 / 1,661 m, 0.091 |
  | Basin-front range | 3,343 / 2,886 / 1,894 m, 0.045 | 3,846 / 3,128 / 1,835 m, 0.069 | Andes at Aconcagua 4,939 / 4,261 / 2,198 m, 0.105 |
  | Alps-like massif | 5,879 / 5,323 / 3,804 m, 0.066 | 5,664 / 5,018 / 3,409 m, 0.088 | Himalaya at Everest 6,442 / 5,614 / 3,652 m, 0.101 |

- **Meshes.** The 200,000-node build stands 4 % higher at the median than the 3.2M and
  lower above 2 km (2.7 against 3.2 % of land, ice surfaces counted).
- **Water and ice.** 653 lakes (639), runoff 248 mm (244), mountain ice 0.057 % of land
  (unchanged).
- **Seed 1337** peaks at 7,104 m bedrock (7,216), 0.36 % of its land above 4 km
  (0.38 %), flood basalt p95 5,072 m (5,505).
- **Maps.** On the world atlas and shaded relief range A draws a sharp crest with
  valleys cut into its flanks instead of a smooth band, the Alps-like massif ridges
  instead of a dome, and hill country is cut by branching valleys; shields barely
  change. The app's globe at 200,000 nodes changes less: range A stands higher and
  more continuous. The level-1 regional window there (600 km across, 5 km nodes)
  draws a higher range with snow along a sharp crest.

## What remains

- **Gentle ground is rougher than Earth's.** 18.5 % of the land is flat on 12 km cells
  (Earth 26 %) and 29 % on 48 km cells (Earth 38.6 %); the median slope is 0.0049
  (Earth 0.0028). Earth's broad flat lowlands are largely sediment plains in slowly
  sinking basins (the Congo, West Siberian and Eyre basins, the Great Plains);
  Aethelara's procedural basins lie only in front of and between ranges and in rifts.
- **Valley floors in mountains** stand twice as steep as Earth's, which falls as
  area^-0.75 there against Aethelara's ^-0.55.

Scripts are kept locally in `artifacts/research-notes/steep-ground/` (`context.py`,
`slope_area.py`, `ranges.py`, `sidebyside.py`, `parts.py`, `ksn_law.py`, `kinds_late.py`,
`law_build.py`, `trials.sh`, `fit_ksn.py`, `baseline.py`), not tracked in the repository.
