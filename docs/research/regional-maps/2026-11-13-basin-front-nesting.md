# Basin-front nesting — 2026-11-13

Follows [fast-rising belts](../relief/2026-11-13-fast-rising-belts.md#what-remains).
No decision: the planet-scale change tried here was reverted.

## Question

Since ADR-0141 the local map on the basin front (56.87° E, 30.70° N) draws 0.55 of its
province's river ink within one province pixel (333 m), where it drew 0.73. Is that a
regression, how well does Earth's own terrain nest by the same measure, and what makes
the basin front differ?

## Earth

**Nesting of real terrain.** Copernicus GLO-90 averaged to the province's 333 m pixels
over 150 km and GLO-30 to the local map's 67 m pixels over 75 km, both routed by the
same steepest descent (`grid_flow`), channels from 200 km² and 20 km². Province channel
pixels inside each 30 km local disc with a local channel within 333 m, at the site and
40 km east, west, north and south of it:

| Basin front | Discs | Nested | Fall under 0.5 / 0.5–2 / over 2 m per km |
|---|---:|---:|---|
| Kerman, below the Zagros (30.28° N, 57.08° E) | 5 | 0.78 | 0.83 / 0.75 / 0.78 |
| Northern Apennines and the Po plain (44.75° N, 10.35° E) | 5 | 0.79 | 0.72 / 0.71 / 0.93 |
| Terai, below the Himalaya (28.65° N, 80.6° E) | 4 | 0.80 | 0.77 / 0.76 / 0.87 |

Single discs range from 0.62 to 1.00. Even one DEM routed at two resolutions loses a
fifth of its channels at a one-pixel tolerance.

**Piedmonts.** On the same 333 m grids, ground that is not mountain (fall over 3 km
below 20 m per km) falls by distance from the nearest mountain:

| | 0–5 km | 5–10 km | 10–20 km | 20–40 km |
|---|---:|---:|---:|---:|
| Kerman | 12.5 | 5.6 | 3.4 | 3.5 m per km |
| Po plain | 9.5 | 3.5 | 1.7 | 1.1 |
| Terai | 9.2 | 3.1 | 2.1 | 1.2 |

Within 20 km of a range, 0–10 % of Earth's lowland falls less than 0.5 m per km:
alluvial fans slope away from every front.

## Aethelara

**Not one disc.** Nine local discs at the site and 40 and 80 km east, west, north and
south of it, against the same province window (3.2M builds, app-sized windows):

| | Pooled | Single discs | Fall under 0.5 / 0.5–2 / 2–10 / over 10 m per km |
|---|---:|---|---|
| v36 | 0.74 | 0.38–0.92 | 0.54 / 0.65 / 0.68 / 0.79 |
| v37 | 0.64 | 0.52–0.88 | 0.47 / 0.55 / 0.61 / 0.72 |

The drop is real but within what the guide promises: in the original disc every
province river lies within 6 km of the local map's, 96 % within 2 km, median 0.27 km
(0.15 km in v36). Other sites nest 0.72–0.92 in one disc; the mountains of range A
0.86–0.92 on every slope.

**What it is not.**

- **River size.** v37 is wetter here (precipitation 529 → 821 mm, runoff 88 → 254 mm),
  so both maps draw rivers about three times smaller. Drawn with v36's river sizes, v37
  pools 0.59, not better.
- **Tie-breaking roughness.** Tiles start from the coarser relief plus up to 5 m of
  random roughness at every level. Scaled to the node spacing (0.2 m at the local
  level), the disc nests 0.57 instead of 0.55.
- **Relief warps.** A local pixel and a province pixel sample the province relief a
  median 180 m apart (p90 365 m), alike at every site.
- **Planet rivers.** Every level cuts the planet's river links as channels, and their
  images agree to 0.99 between the province and the local map. Province rivers on a
  link nest 0.77; the others 0.42 (v36 0.83 and 0.62; range A 0.88 and 0.86).

**What it is.** Rivers below the planet's links on gentle ground are routed afresh at
each level, and the basin front's plain is nearly level. Within the local disc the
province relief falls 0.2 m per km on flat ground (0.9 in v36), where the local map adds
0.3 m of its own detail, so the two maps route small rivers differently; there is three
times as much province river on such ground in v37. Earth's lowland below a range falls
3–6 m per km 5–10 km out; the province window of the basin front falls 0.4 m per km
there and 0.2 m per km 10–20 km out, 57 and 91 % of it under 0.5 m per km (v36 0.9 and
0.7 m per km). The planet fills basins level from their spill at a grade of 1e-4 and
keeps only 4 % of the buried relief above the fill, so its piedmonts are an order of
magnitude flatter than Earth's.

## Trial: fans on the planet's plains

Alluvial fans were added to the planet's basin fill, falling away from the range at
Earth's median piedmont profile (10 m per km 2.5 km out, as distance^-0.7, the
plain's own grade by 60 km), at most 30 % of the range's height above the plain.

- **First build.** Pooled nesting 0.64 → 0.68 (flat ground 0.47 → 0.59); the basin
  front's lowland 10–20 km out fell 1.4 m per km instead of 0.2, 5–10 km out 0.7.
  Median land height and the share above 1 and 2 km were unchanged; 531 lakes instead
  of 540.
- **Faults found.**
  - A fan's floor taken from the nearest flooded node came from another, higher basin
    in the hard-rock massif and raised its margins by up to 700 m.
  - Capped at the ground's height before sinking, fans vanished from most flooded
    plains.
  - Fans raised narrow outlets, and the graded refill then levelled the plain behind
    them, halving the gradient.
  - Keeping large rivers on the plain's floor zeroed fans along every parallel flow
    line of a wide plain.
  - On the 12 km mesh the plains' fall reached about 1.1–1.2 m per km for 0–48 km from
    their edge.
- Each attempt took a 3.2M build and nine windows (about 90 minutes), and the gain was
  small, so the trial was reverted.

## What remains

- **Piedmonts are too flat.** Earth's fall 3–6 m per km 5–10 km below a range;
  Aethelara's basin front 0.4. Fans belong where the front is resolved: at the
  regional levels, which refine the basin margin below the planet mesh and hold the
  planet's plain. A fan profile added to the held plain by distance from the refined
  margin, with the same octaves at every level, would keep the levels nested.
- **Nesting** on the basin front pools 0.64 against Earth's 0.78–0.80 by the same
  measure; elsewhere single discs nest 0.72–0.92.

Scripts are kept locally in `artifacts/research-notes/nesting/` (`earth_nest.py`,
`fan_fall.py`, `multi_local.py`, `pooled_fall.py`, `links.py`, `warp_diff.py`,
`fan_iter.py` and the reverted `planet-fans-trial.patch`), not tracked in the
repository.
