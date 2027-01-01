# Rifts in broad flanks — 2026-11-18

Catalog entry: D23 in the [decision catalog](../../decisions/relief.md).
Decision: [ADR-0156](../../adr/0156-rift-flanks-are-broad-and-the-floor-steps.md).

## Question

After [old ranges became low and broad](2026-11-18-old-ranges-low-and-broad.md), rift
shoulders were the last straight walls on the planet: two thin parallel ridges running
2,000 km across a plain. Sections had put their height and width within Earth's range.
What does a rift on Earth look like that the planet's did not?

## Earth

ETOPO 2022 on the planet's 3.6M-node mesh, as kept by the
[hypsometry](2026-11-12-hypsometry.md) item; no new download. Six rifts get a
hand-placed axis. Every 25 km along it, heights are read across strike to 300 km on
either side, relative to the median height 200–300 km out. Each section's two sides
are told apart by which stands higher 24–96 km from the axis.

**Mean height above the rift floor (m), by distance from the axis:**

| Rift | Higher side at 24 / 48 / 72 / 96 / 144 / 192 km | Lower side | Higher shoulder above the floor, median |
|---|---|---|---:|
| Kenya | 242 / 546 / 412 / 455 / 208 / 85 | 150 / 307 / 331 / 173 / 172 / −88 | 824 |
| Ethiopia | 478 / 730 / 743 / 788 / 359 / 96 | −141 / −85 / 49 / 199 / 232 / 147 | 1,122 |
| Tanganyika | 428 / 587 / 541 / 234 / 40 / 91 | 140 / 335 / 324 / 209 / 95 / 42 | 702 |
| Rhine Graben | 281 / 347 / 276 / 306 / 325 / 513 | 13 / 251 / 145 / 74 / 100 / 83 | 449 |
| Baikal | 188 / 361 / 589 / 325 / 418 / 422 | 252 / 300 / 211 / 123 / 245 / 262 | 645 |
| Rio Grande | −96 / 71 / 342 / 329 / −10 / −197 | −17 / 5 / 55 / 92 / 90 / −11 | 642 |
| **Mean of the six** | **254 / 440 / 484 / 406 / 223 / 168** | **66 / 186 / 186 / 145 / 156 / 72** | |

- **A rift is a trough in a broad rise.** The higher flank stands 440–480 m above the
  floor 50–70 km from the axis and is still 220 m up at 144 km; the heights are taken
  against ground 200–300 km out, which is itself raised on the East African and
  Baikal domes.
- **One side stands higher.** The lower flank stands about 0.4 of the higher one
  50–100 km out (0.07 in Ethiopia to 0.64 at Tanganyika).
- Drawn alike at 1,800 km across, East Africa and Baikal show valleys cut into
  uplands with ragged rims, and valleys that step sideways from basin to basin.

## The planet under v52

| Rifts, v52 | Higher side at 24 / 48 / 72 / 96 / 144 / 192 km | Lower side | Higher shoulder above the floor, median |
|---|---|---|---:|
| Seed 1337 | 138 / 415 / 697 / 616 / 22 / −30 | −41 / 105 / 280 / 188 / −64 / −119 | 994 |
| Seed 20261006 | 193 / 676 / 979 / 634 / 86 / −7 | −29 / 294 / 433 / 207 / −25 / −85 | 1,367 |

- **Each shoulder was a narrow ridge:** 0.7–1.0 km above the floor 70 km from the axis
  and gone by 144 km, where Earth's flanks still stand 220 m. Each rose at 1 mm/yr over
  a half-width of 25–45 km, 40–72 km from the axis.
- **The lower shoulder never dropped out.** It rose at a fifth of the higher one's
  rate, which still left a ridge: height answers weakly to the rate.
- **The valley ran straight.** Its axis bent with the plate boundary only.

## Trials

Seed 1337 at 800,000 nodes, flanks rising at a rate at the border faults and falling
away over a length, the lower flank at 0.3 of the higher:

| Rate, length | Higher side at 24 / 48 / 72 / 96 / 144 / 192 km (m above the floor) | Higher shoulder, median |
|---|---|---:|
| 0.3 mm/yr, 150 km | 120 / 298 / 436 / 522 / 387 / 241 | 604 |
| 0.15 mm/yr, 150 km | 107 / 228 / 309 / 342 / 229 / 134 | 402 |
| 0.3 mm/yr, 100 km | 118 / 292 / 421 / 478 / 303 / 146 | 577 |
| 0.2 mm/yr, 200 km | 109 / 252 / 353 / 429 / 335 / 219 | 516 |
| 0.3 mm/yr, 70 km | 124 / 297 / 397 / 421 / 219 / 84 | 560 |
| 0.4 mm/yr, 70 km | 137 / 340 / 463 / 494 / 260 / 99 | 645 |

The lower flank stood 0.2 of the higher one 50–100 km out, half of Earth's share, so it
rises at 0.5 of the higher flank's rate.

## Change

1. **Flanks are broad.** Each flank rises at 0.4 mm/yr at its border fault and falls
   away over 70 km, instead of a ridge 25–45 km wide beside the floor.
2. **The flank away from the master fault rises at half the rate.**
3. **The floor lies against the master fault:** 0.8 of its half-width to that side, so
   the valley steps from side to side where the master fault changes sides, every
   100–200 km.

## Result

Both Aethelara seeds were built at 3,200,000 nodes under v56 (`planet-3200k-v56-rift`,
`-v56-rift-s1337`) with the input and settings of the v55 builds `planet-3200k-c14`
and `-c14-s1337`, so each pair differs only by this change. Both seeds were also built
at 800,000 nodes under v55 (the commit before the change) and v56
(`planet-800k-v55-rift-s1337`, `-v56-rift-s1337`, `-v55-rift-s20261006`,
`-v56-rift-s20261006`).

**Mean height above the rift floor (m), by distance from the axis:**

| Rifts | Higher side at 24 / 48 / 72 / 96 / 144 / 192 km | Lower side | Lower : higher, 48–96 km | Higher shoulder above the floor, median |
|---|---|---|---:|---:|
| Earth, mean of the six | 254 / 440 / 484 / 406 / 223 / 168 | 66 / 186 / 186 / 145 / 156 / 72 | 0.39 | 731 |
| Earth, range of the six | −96–478 / 71–730 / 276–743 / 234–788 / −10–418 / −197–513 | | 0.07–0.64 | 449–1,122 |
| 3.2M, seed 1337, v55 | 126 / 366 / 628 / 532 / −11 / −50 | −42 / 86 / 250 / 158 / −85 / −130 | 0.32 | 915 |
| 3.2M, seed 1337, v56 | 94 / 268 / 461 / 411 / 104 / −31 | −68 / 38 / 105 / 89 / 13 / −82 | 0.20 | 626 |
| 3.2M, seed 20261006, v55 | 209 / 684 / 941 / 591 / 84 / 0 | −38 / 268 / 396 / 185 / −24 / −82 | 0.38 | 1,264 |
| 3.2M, seed 20261006, v56 | 198 / 560 / 705 / 642 / 235 / 79 | −37 / 150 / 224 / 189 / 80 / −24 | 0.30 | 974 |
| 800k, seed 1337, v55 | 122 / 415 / 617 / 573 / 114 / 6 | 3 / 89 / 182 / 200 / 114 / −30 | 0.29 | 856 |
| 800k, seed 1337, v56 | 132 / 333 / 462 / 496 / 258 / 94 | 17 / 72 / 119 / 145 / 158 / 79 | 0.26 | 617 |
| 800k, seed 20261006, v55 | 232 / 625 / 850 / 739 / 259 / 85 | 38 / 245 / 326 / 275 / 129 / 48 | 0.38 | 1,183 |
| 800k, seed 20261006, v56 | 222 / 543 / 752 / 773 / 461 / 272 | 50 / 191 / 273 / 297 / 287 / 196 | 0.37 | 940 |

The range is that of the six rifts' own sections, ratios and medians.

- **At 3.2M both seeds' rifts lie inside the range of Earth's six at every distance**,
  and so does each shoulder's median. Under v55 the main seed's shoulder rose above it
  at 72 km (941 m against 743) and in the median (1,264 m against 1,122), and seed
  1337's flank stood at the range's lower edge at 144 km (−11 m against −10).
- **The flanks are broad.** On the 3.2M builds under v55 the higher flank kept at most
  a tenth of its crest at 144 km; under v56 it keeps a fifth (seed 1337) and a third
  (the main seed), and half or more at 800k (Earth's mean section 0.46).
- **Both seeds are closer to Earth's mean at 3.2M.** Summed over the six distances,
  seed 1337's higher side is 27 % closer than under v55 and its lower side 2 % closer;
  the main seed's are 41 % and 49 % closer. At 72–96 km seed 1337 stands within 25 m
  of Earth's mean.
- **The main seed stands at the high end.** Its section lies close to Kenya's within
  48 km and between Kenya's and Ethiopia's at 72–144 km; its shoulder's median, 974 m,
  is second only to Ethiopia's (1,122 m).
- **The lower flank stands lower than Earth's**: 0.20 of the higher one on seed 1337 and
  0.30 on the main seed at 3.2M (0.32 and 0.38 under v55), against 0.39 for Earth's
  mean section, though inside the six rifts' own range (Rio Grande 0.21, Ethiopia
  0.07).
- **At 800k** the main seed's v56 section left Earth's range at 72 km (752 m against
  743) and 144 km (461 against 418), and its summed error against the mean grew by 9 %
  on the higher side and 26 % on the lower; seed 1337 came 38 % and 34 % closer. The
  3.2M builds, the product's mesh, do not repeat the main seed's excess.
- Seed 1337 at 800k under v56 repeats the trial of 0.4 mm/yr and 70 km within 10 m at
  every distance.
- **Nothing else moves beyond the seeds' spread:**

| 3.2M builds (11.9 km cells) | Seed 1337, v55 | Seed 1337, v56 | Seed 20261006, v55 | Seed 20261006, v56 | Earth |
|---|---:|---:|---:|---:|---:|
| Ice-free land, median height (m) | 329 | 330 | 392 | 395 | about 380 |
| Above 1 km / 2 km (%) | 10.5 / 2.0 | 10.6 / 2.0 | 16.1 / 1.5 | 16.5 / 1.5 | 20 / 5.7 |
| Slope p50 / p90 on 12 km cells | 0.0034 / 0.0229 | 0.0035 / 0.0225 | 0.0036 / 0.0222 | 0.0037 / 0.0220 | 0.0028 / 0.0229 |
| Nearly flat land (%) | 24.8 | 24.3 | 24.1 | 23.6 | 26.0 |
| Relief within 50 km of 500 m or more (%) | 39.1 | 39.1 | 40.0 | 40.5 | 36.8 |
| Rough land below 500 m (%) | 16.8 | 16.5 | 16.6 | 16.3 | 10.9 |
| Basin heights, 10th / 50th / 90th / 99th (m) | 47 / 140 / 249 / 409 | 46 / 140 / 249 / 410 | 48 / 133 / 236 / 414 | 48 / 134 / 237 / 414 | |
| Lakes, share of land (%) | 0.60 | 0.64 | 0.95 | 0.79 | 0.81 |
| Strike kept over 400 km, relief ≥ 500 m | 0.27 | 0.24 | 0.30 | 0.29 | 0.36 |
| Strike kept over 400 km, relief ≥ 1,000 m | 0.46 | 0.42 | 0.54 | 0.51 | 0.47 |

| 800,000 nodes (23.8 km cells) | Seed 1337, v55 | Seed 1337, v56 | Seed 20261006, v55 | Seed 20261006, v56 |
|---|---:|---:|---:|---:|
| Ice-free land, median height (m) | 328 | 333 | 398 | 400 |
| Above 1 km / 2 km (%) | 11.3 / 2.1 | 11.3 / 2.1 | 16.2 / 1.7 | 16.5 / 1.7 |
| Slope p50 / p90 | 0.0024 / 0.0157 | 0.0024 / 0.0155 | 0.0026 / 0.0152 | 0.0027 / 0.0151 |
| Nearly flat land (%) | 33.6 | 33.2 | 31.8 | 31.2 |
| Relief within 50 km of 500 m or more (%) | 35.1 | 35.0 | 35.7 | 36.0 |
| Basin heights, 10th / 50th / 90th / 99th (m) | 40 / 126 / 220 / 370 | 40 / 126 / 220 / 379 | 40 / 112 / 210 / 411 | 40 / 113 / 211 / 414 |
| Lakes, share of land (%) | 0.67 | 0.56 | 0.72 | 0.70 |
| Strike kept over 400 km, relief ≥ 500 m | 0.28 | 0.25 | 0.25 | 0.22 |
| Strike kept over 400 km, relief ≥ 1,000 m | 0.45 | 0.41 | 0.50 | 0.47 |

  At 3.2M heights move by at most 3 m at the median and 0.4 points above 1 km, flat
  land by 0.5 points and slopes at the 90th percentile by 0.0004; the sea floor is
  unchanged. Lakes move both ways: at 3.2M seed 1337 gains a little (0.60 to 0.64 %)
  and the main seed loses a sixth (0.95 to 0.79 %), both towards Earth's 0.81 % and
  within the v55 seeds' gap of 0.35 points; at 800k seed 1337 lost a sixth. Rough
  ground keeps 0.01–0.04 less of its strike over 400 km, within the v55 seeds' gap of
  0.03 and 0.08, likely because the long shoulder walls had counted as straight rough
  ground (not checked). Slopes and flat land on 23.8 km cells are not comparable with
  Earth's 12 km figures.

## What remains

- **The main seed's rifts stand at the high end of Earth's:** inside the six rifts'
  range at 3.2M, but with a shoulder second only to Ethiopia's, and outside the range
  at 72 and 144 km on 800,000 nodes. The rate is one for all rifts; a rate that follows
  the opening speed, as `rift_half` already does, may fit both seeds. Not tried.
- **The lower flank stands 0.20–0.30 of the higher one** at 3.2M against 0.39 for
  Earth's mean section, lower than under v55 (0.32–0.38).
- Domes under the rifts (East Africa, Baikal) are left to the planet's swells.

## Reproduction

Scripts are in the git-ignored `artifacts/research-notes/range-shapes/`:
`rift_sections.py earth | SEED BUILD` (it finds the axis from the working tree's
`planet_forcing`; pass `PF_RIFT_STEP=0` for builds before v56, whose floor was not
stepped), `relief_view.py OUT.png earth|BUILD LON LAT HALF_KM` (Earth and the planet
drawn alike), `trials.sh` (seed-1337 trial builds with `PF_<NAME>` overrides of
`planet_forcing`'s constants), `scorecards.sh OUT.log BUILD...` (heights, slopes,
height by relief, basins, sea, lakes and range shapes), and those of the
[earlier reports](2026-11-18-old-ranges-low-and-broad.md#reproduction).

The builds of the Result are
`map-maker world planet artifacts/aethelara/planet-3200k-c14/input.world.json --output
DIR --seed SEED --nodes NODES --volcanic-islands` with the default settings, which are
those of the v55 builds `planet-3200k-c14` and `-c14-s1337`. The 800,000-node builds
were made once from the commit before the change (v55) and once with it (v56); the
3.2M v56 builds are compared with the existing v55 ones.
