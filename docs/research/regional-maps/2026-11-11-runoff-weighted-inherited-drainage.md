# Runoff-weighted inherited drainage — 2026-11-11

Decision: [ADR-0130](../../adr/0130-weight-inherited-drainage-by-runoff.md).
Catalog entry: D28 in the [decision catalog](../../decisions/maps-and-app.md).
Follows the plan's "weight inherited drainage by runoff at every level" item,
found in the [meander report](2026-11-10-meanders-that-agree-between-overlapping-windows.md#what-remains).

## Question

The planet erodes by drainage weighted by runoff but keeps drainage that counts
each node once. Tiles and level parents weight their own nodes by runoff yet
took the planet's rivers in unweighted, and windows sized every river by
unweighted drainage. How far apart are the two counts on Aethelara, and what
changes when every level weights inherited rivers as the planet did?

## Method

- **The planet's weighted drainage.** On `planet-3200k-v33`, what each node adds
  to the stored drainage (its own area, at more than 99.8 % of land nodes) times
  its runoff weight (runoff over the land mean, at least 0.05), accumulated
  along the planet's receivers.
- **Windows.** The basin plain's region, province and local maps
  (56.9° E 30.7° N), the dry interior province (135.1° E 10.9° S) and the
  temperate lowland province (27.1° E 41.8° S), 1,024 pixels: before on cached
  tiles, after on tiles rebuilt with the change.

## Weighted and unweighted drainage

| Planet rivers | Weighted / unweighted, 5-25-50-75-95 % |
|---|---|
| Over 1,000 km² | 0.05 · 0.06 · 0.23 · 0.73 · 4.1 |
| Over 10,000 km² | 0.05 · 0.08 · 0.26 · 0.70 · 3.5 |
| Over 100,000 km² | 0.05 · 0.07 · 0.20 · 0.43 · 2.3 |

| Biggest river within 60 km | Unweighted | Weighted | Runoff weight there |
|---|---:|---:|---:|
| Basin plain | 37,358 km² | 126,267 km² | 5.7 |
| Temperate lowland | 14,159 km² | 6,166 km² | 0.68 |
| Southern lake district | 238,462 km² | 100,823 km² | 0.32 |
| Dry interior | 801,317 km² | 85,484 km² | 0.05 |

The land's area-weighted mean runoff weight is 0.98, so weighting keeps the
planet's total, but most big rivers drain mostly dry land: their weighted
drainage is a fifth to a quarter of their area. Tiles had eroded those rivers'
valleys as if their basins were as wet as the mean, and the basin plain's as if
it were a third as wet as it is.

## Before and after

| Window | Relief change, RMS (95 % within) | Big river's discharge | River ink pixels | Oxbow pixels | Lake pixels |
|---|---:|---:|---:|---:|---:|
| Basin plain region (150 km) | 49.7 m (100 m) | 601 → 1,865 m³/s | 2,372 → 3,172 | 0 → 65 | 1,059 → 1,003 |
| Basin plain province (40 km) | 12.4 m (28 m) | 283 → 821 m³/s | 3,419 → 5,726 | 222 → 274 | 309 → 311 |
| Basin plain local map (10 km) | 0.1 m (0.0 m) | → 850 m³/s | 9,668 → 15,800 | 451 → 1,130 | 147 → 86 |
| Dry interior province | 0.5 m (0.6 m) | 4,571 → 537 m³/s | 11,273 → 4,756 | 0 → 8 | 132 → 120 |
| Temperate lowland province | 0.1 m (0.2 m) | 120 → 49 m³/s | 2,428 → 2,324 | 89 → 10 | 3,551 → 3,611 |

- **Relief.** Level-1 tiles changed most where the wet basin's inherited rivers
  now carry three times their unweighted drainage: the region map's relief moved
  by 50 m RMS, and its big river took another course across the basin plain.
  Province and local maps, held to the level above, moved by 12 m and less; the
  dry and temperate provinces, on held plains, by under a metre.
- **Rivers.** The basin plain's river is drawn three times its former discharge,
  wider and winding more, with more oxbows; the dry interior's 480,000 km² river
  carries 537 m³/s instead of 4,571, like a dryland river (the Orange, the
  Murray) rather than the Danube, and is drawn narrower with small bends. The
  temperate lowland's rivers carry 0.4 times as much and draw a ninth of their
  oxbows.
- **Nesting.** The province's big river lies a median 0.83 km from the region
  map's river ink (90 %: 2.9 km), as before (2.6 km).
- **Time.** Composition on cached tiles took 15 s per window before and after.

## What remains

- Which rivers a map draws still depends on drainage area alone, so dry basins
  show as many rivers as wet ones, only narrower. Earth's drainage density
  rises with runoff; drawing rivers by weighted drainage would follow it.
- Windows take the planet's mean runoff as 0.3 m a year; Aethelara's land mean
  is 0.28.

## Disposition

Adopted as ADR-0130 (`planet-blended-tiles-v30`). Scripts are kept locally in
`artifacts/research-notes/runoff-drainage/` (`windows.py`, `run.sh`,
`compare.py`), not tracked in the repository.
