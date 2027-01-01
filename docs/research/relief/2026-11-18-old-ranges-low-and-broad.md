# Old ranges, low and broad — 2026-11-18

Catalog entry: D23 in the [decision catalog](../../decisions/relief.md).
Decision: [ADR-0155](../../adr/0155-old-orogens-are-worn-low-and-broad.md).

## Question

After [ranges became open arcs](2026-11-18-ranges-as-open-arcs.md), old and minor ranges
still read as thin straight walls of even height, and they crossed each other and the
rifts at right angles. How high, how wide and how even are Earth's ranges of each age?

## Earth

ETOPO 2022 on the planet's 3.6M-node mesh, as kept by the
[hypsometry](2026-11-12-hypsometry.md) item; no new download. Each range gets a
hand-placed axis. Every 25 km along it, heights are read across strike to 300 km on
either side:

- **crest above base:** the highest ground within 60 km of the axis, above the median
  height 150–300 km out on both sides;
- **width:** the length of the section standing above half of that.

| Range | Crest above base, 10th / 50th / 90th percentile (m) | Width at half crest, quartiles (km) |
|---|---|---|
| **Old orogens** | | |
| Urals | 239 / 430 / 633 | 60 / 84 / 108 |
| Appalachians | 260 / 560 / 911 | 96 / 132 / 168 |
| Scandes | 389 / 691 / 1,214 | 84 / 108 / 144 |
| Great Dividing Range | −97 / 404 / 1,129 | 84 / 108 / 144 |
| **Minor ranges and older fold belts** | | |
| Sudetes | 317 / 545 / 646 | 114 / 204 / 222 |
| Flinders | 387 / 464 / 534 | 39 / 48 / 69 |
| MacDonnell | 186 / 363 / 401 | 96 / 132 / 132 |
| Aravalli | 172 / 232 / 508 | 66 / 96 / 126 |
| Ouachita | 71 / 161 / 211 | 108 / 144 / 156 |
| Brooks Range | 723 / 1,236 / 1,449 | 108 / 132 / 156 |
| Verkhoyansk | 782 / 1,058 / 1,292 | 99 / 132 / 189 |
| **Young ranges** | | |
| Alps | 1,523 / 2,029 / 2,425 | 84 / 84 / 108 |
| Pyrenees | 732 / 1,680 / 1,909 | 60 / 84 / 147 |
| Caucasus | 891 / 1,545 / 2,585 | 60 / 72 / 108 |
| Zagros | 593 / 1,098 / 1,887 | 159 / 228 / 288 |
| Tian Shan | 1,891 / 2,615 / 3,122 | 165 / 210 / 243 |
| Himalaya | 1,775 / 2,914 / 3,425 | 312 / 324 / 336 |

- **Old orogens are low and broad.** Paleozoic ranges stand 0.4–0.7 km above the land
  beside them and are 85–130 km wide at half that height. Mesozoic ranges (Brooks,
  Verkhoyansk) stand 1.1–1.2 km, young ones 1.5–2.9 km.
- **Young ranges keep their height along strike.** The lowest tenth of the crest
  stands 0.44–0.75 of the median above the land beside it (Pyrenees 0.44, Zagros 0.54,
  Caucasus 0.58, Himalaya 0.61, Tian Shan 0.72, Alps 0.75).
- **Rifts** (Kenya, Ethiopia, Tanganyika, Rhine, Baikal, Rio Grande): the higher
  shoulder stands 0.45–1.1 km above the floor, highest 50–100 km from the axis, and
  the flank is still up to 0.4 km up at 150 km.
- The Himalaya's base mixes Tibet and the plain, and the Great Dividing Range's axis
  leaves the divide in places; both are rough.

## The planet under v51

The same sections on the 3.2M builds, along the axes of each kind of belt where it
stands (belts of all kinds; some lie beside another).

| Belts, v51 | Crest above base, 10th / 50th / 90th (m) | Width (km) |
|---|---|---|
| Old, seed 1337 | 950 / 1,917 / 3,237 | 36 / 60 / 84 |
| Old, seed 20261006 | 287 / 1,663 / 2,816 | 48 / 60 / 96 |
| Minor, seed 1337 | 580 / 1,105 / 1,592 | 48 / 72 / 120 |
| Minor, seed 20261006 | 286 / 964 / 1,340 | 60 / 84 / 120 |
| Active, seed 1337 | 1,171 / 2,540 / 4,274 | 72 / 96 / 132 |
| Active, seed 20261006 | 963 / 2,262 / 3,688 | 60 / 84 / 120 |

- **Old orogens stood as high as the Pyrenees** and were half as wide as Earth's old
  ranges: they rose at 0.45 of an active belt's rate over half-widths of 40–100 km. That
  is what made them walls. Under v50 they were as high and covered two thirds as much
  land (a quarter as much on seed 1337).
- **Minor belts had one even crest** at the height of Earth's Mesozoic ranges.
- **Active belts dip lower between massifs than Earth's young ranges:** the lowest
  tenth of the crest stood 0.43–0.46 of the median.
- **Belts crossed.** Old, minor and active belts and rifts were laid independently and
  added up where they met.
- **Rifts are within Earth's range:** the higher shoulder stands 0.9–1.2 km above the
  floor, highest 70 km out. They are left as they are.
- By height and relief together, the planet has more rough low land than Earth (land
  below 500 m with 500 m of relief within 50 km: 16.8 % of seed 1337's land against
  10.9 %) and less high smooth land (1–2 km high with less than 1 km of relief: 3.4 %
  against 8.0 %): its high ground stands in narrow strips.

## Trials

Seed 1337 at 800,000 nodes, old belts away from other belts:

| Old belts rise at | Half-width | Crest above base, 10th / 50th / 90th (m) | Width (km) |
|---|---|---|---|
| 0.12 of an active belt | 72–180 km | 340 / 1,115 / 1,968 | 60 / 96 / 144 |
| 0.08 | 72–180 km | 148 / 879 / 1,718 | 60 / 96 / 144 |
| 0.045 | 100–250 km | 82 / 687 / 1,449 | 72 / 108 / 168 |
| 0.03 | 100–250 km | 33 / 504 / 1,229 | 84 / 108 / 168 |
| 0.02 | 100–250 km | 23 / 409 / 1,121 | 84 / 120 / 168 |
| 0.03, saddles at 0.3 | 100–250 km | 42 / 569 / 1,310 | 84 / 108 / 168 |

Height answers weakly to the rate: lower belts also get harder, shield-like rock. Along
sutures where no belt stands, the same measure gives −96 / 18 / 284 m, so about a
quarter of an old belt's length is a gap.

## Change

1. **Old orogens rise at 0.02 of an active belt's rate** (44 m/Myr) over half-widths
   of 100–250 km.
2. **Minor belts vary along strike** as great belts do: bends, width, massifs, saddles
   and gaps. There are 450 terranes instead of 300, so they keep about two thirds of
   their uplift.
3. **Saddles stand at 0.3 of a massif** instead of 0.15, on every kind of belt.
4. **A younger structure cuts an older one.** Old orogens and minor belts end at a
   rift, and a minor belt gives way where an old or active belt stands.

The uplift these belts add is no longer kept: over eight seeds old belts add 0.8 m/Myr
as a land mean (8.0 under v51) and minor belts 3.8 (6.1), while active belts add an
eighth more.

## Result

Both Aethelara seeds were rebuilt at 3.2M nodes (`planet-3200k-v52`, `-v52-s1337`).
Belts are measured where no other kind of belt stands within 100 km.

| Belts, v52 | Crest above base, 10th / 50th / 90th (m) | Width (km) |
|---|---|---|
| Old, seed 1337 | 35 / 462 / 1,251 | 72 / 108 / 180 |
| Old, seed 20261006 | −12 / 477 / 989 | 60 / 96 / 156 |
| Minor, seed 1337 | 463 / 953 / 1,299 | 48 / 72 / 108 |
| Minor, seed 20261006 | 76 / 665 / 1,223 | 36 / 60 / 96 |
| Active, seed 1337 | 1,424 / 2,646 / 4,254 | 72 / 96 / 132 |
| Active, seed 20261006 | 1,137 / 2,440 / 3,678 | 60 / 84 / 108 |
| Sutures without a belt, seed 1337 | −93 / 28 / 300 | |
| Sutures without a belt, seed 20261006 | −89 / 45 / 645 | |

- **Old orogens stand 0.46–0.48 km above the land beside them and are 96–108 km wide**
  (Earth 0.4–0.7 km and 85–130 km). The long walls are gone: the one that crossed the
  main seed's western continent and its rift is a broad dissected upland that ends at
  the rift.
- **Minor belts rise into massifs and fall to saddles:** 0.7–1.0 km at the median and
  1.2–1.3 km at the 90th percentile, between Earth's older fold belts and its Mesozoic
  ranges.
- **Active belts keep more of their height between massifs:** the lowest tenth of the
  crest stands 0.54 and 0.47 of the median (0.46 and 0.43; Earth 0.44–0.75).
- **Belts no longer cross.** Minor belts stop at old and active belts, and both stop at
  rifts.
- **Heights and slopes hold, and move a little towards Earth's:**

| 3.2M builds | Seed 1337, v51 | Seed 1337, v52 | Seed 20261006, v51 | Seed 20261006, v52 | Earth |
|---|---:|---:|---:|---:|---:|
| Ice-free land, median height (m) | 336 | 329 | 395 | 395 | about 380 |
| Above 1 km / 2 km (%) | 11.8 / 2.5 | 11.3 / 2.2 | 17.4 / 1.8 | 17.3 / 1.7 | 20 / 5.7 |
| Slope p50 / p90 on 12 km cells | 0.0035 / 0.0245 | 0.0035 / 0.0228 | 0.0036 / 0.0229 | 0.0036 / 0.0221 | 0.0028 / 0.0229 |
| Nearly flat land (%) | 24.1 | 24.5 | 24.1 | 24.3 | 26.0 |
| Relief within 50 km of 500 m or more (%) | 40.2 | 38.9 | 40.2 | 39.3 | 36.8 |
| Rough land below 500 m (%) | 16.8 | 16.3 | 16.0 | 15.6 | 10.9 |
| Lakes, share of land (%) | 0.69 | 0.60 | 0.75 | 0.73 | 0.81 |
| Strike kept over 400 km, relief ≥ 500 m | 0.32 | 0.28 | 0.30 | 0.31 | 0.36 |
| Strike kept over 400 km, relief ≥ 1,000 m | 0.47 | 0.46 | 0.50 | 0.54 | 0.47 |

- Seed 1337's rough ground keeps a little less of its strike (0.28, from 0.32; 0.19
  under v50): its old walls were straight, and as low uplands they no longer count as
  rough ground.
- Over eight seeds, belts ring 24 of 3,600 terranes. The sea floor is as under v51.

## What remains

- **Rift shoulders run as twin ridges** for 2,000 km without a break. Their height
  and width are Earth's; Earth's rifts are chains of basins that step sideways.
- **Rough low land** is 15.6–16.3 % of the land against Earth's 10.9 %, and **high
  smooth land** (1–2 km high with less than 1 km of relief within 50 km) is 3.7 % of
  seed 1337's land against 8.0 %: plateaus, not ranges, carry Earth's high ground.
- **Earth's rough ground runs on further:** a step of 400 km along strike stays on it
  51 % of the time, against 37–40 %.
- **Old orogens have gaps** on a third of their length, and their massifs reach
  1.0–1.25 km at the 90th percentile against 0.6–1.2 km on Earth's four.
- **The main seed has few minor belts** (a mean strength of 0.12 % of its land against
  0.61 % on seed 1337): the regional gate of
  [ADR-0147](../../adr/0147-plains-rise-inland-and-ranges-cluster.md) leaves most of
  its land without them.
- **Regional confluences.** With the new belts the regional tests' synthetic parent
  again put a confluence near a window's routing rim: two overlapping windows drew it
  306 m apart at 4 of 7,140 line points, the open defect of
  [ADR-0147](../../adr/0147-plains-rise-inland-and-ranges-cluster.md). The test parent
  keeps its old belts, as it keeps its old rates.
- Next in the review's order: rain inland and at high latitudes against Earth's, great
  rivers, dry-land drawing.

## Reproduction

Scripts are in the git-ignored `artifacts/research-notes/range-shapes/`:
`old_ranges.py earth | SEED BUILD` (sections across ranges), `rift_sections.py`,
`wall_shapes.py` (width and evenness of all rough ground), `trials.sh NAME "PF_X=v ..."`
(800,000-node builds with constants overridden), and those of the
[earlier report](2026-11-18-ranges-as-open-arcs.md#reproduction).
