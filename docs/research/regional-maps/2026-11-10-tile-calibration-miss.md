# Overlapping tiles and their calibration miss — 2026-11-10

Decision: [ADR-0124](../../adr/0124-close-each-tiles-calibration-miss.md).
Catalog entry: D25 in the [decision catalog](../../decisions/regional-maps.md).
Follows [world-fixed tile nodes](2026-10-26-world-fixed-tile-nodes.md#what-still-differs)
and [T24](../../decisions/regional-maps.md#t24---share-uplift-corrections-between-overlapping-regional-tiles).

## Question

Overlapping province tiles share their nodes and targets (ADR-0113) but each fits
its own uplift correction. At the basin front they differed by 48 m on average
([threshold tile calibration](2026-11-08-threshold-tile-calibration.md#basin-front)).
Do they need to exchange corrections or heights, as the plan's next step said?

## Method

Aethelara (`planet-3200k-v31`), province windows (level 2) at four places: the
basin front (56.869° E 30.703° N, 150 km), the steepest range (129.966° W
1.862° S), the same belt (132.564° W 4.253° S) and the volcano (117.091° W
22.238° N), 100 km each. Each version generated its own tiles.

- **Overlap:** on a grid of half the level spacing, for each pair of tiles both
  weighing at least 0.25, the difference of their heights, split by a Gaussian of
  half the parent spacing (2.5 km) into the parent's scale and the rest; the
  correlation of the rest; and the range of the covering tiles at each point, as
  in the earlier reports.
- **Relief kept by the blend:** detail energy over two spacings of the blend
  against the weighted energy of its tiles, by the largest weight at a point.
- **Against the planet:** the level-1 and level-2 blends on a 1 km grid less the
  planet surface, in Gaussian means of half the planet spacing.
- **Nesting:** 20 km province and local windows at the steepest range and the
  belt, local minus province in 5 km means, as in the threshold report.

## The tiles disagree by their own misses

| `planet-blended-tiles-v24` | Basin front | Steepest range | Same belt | Volcano |
|---|---:|---:|---:|---:|
| Overlapping tiles, mean / 99th percentile | 47.6 / 268 m | 4.6 / 43 m | 16.7 / 234 m | 45.3 / 168 m |
| At the parent's scale, RMS | 48 m | 5 m | 25 m | 55 m |
| Below it, RMS (correlation) | 34 m (0.85) | 4 m (0.997) | 24 m | 15 m |
| Tiles' final miss of their parent, RMS | 27–130 m | 19–85 m | 22–89 m | 11–108 m |
| Province blend against the planet, RMS | 141 m | 174 m | 130 m | 59 m |

- Where tiles disagree, most of it lies at the parent's scale. At the basin front
  the worst pairs differed by 148, 83 and 81 m RMS there and 23–37 m below it.
- At the steepest range overlapping tiles agree within 5 m and draw the same
  valleys, yet each misses its parent by 19–85 m: they miss it alike. Agreement
  between tiles is not agreement with the parent, so an exchange between tiles
  would fix neither the province's height nor nesting.
- Blending barely smears: where two or three tiles mix, the blend keeps 0.98–1.06
  of its tiles' relief at three places, and 0.89 on the volcano's gentle flanks.
- Local maps stood above their province by 112 m at the steepest range and 35 m at
  the belt in 5 km means (305 and 132 m on the highest fifth), and the belt's local
  summit at 7,777 m beside the province's 6,289 m. Local tiles missed their parent
  by 102–139 m RMS on average, the worst 290–299 m.

## Candidates

Each closes, after the last calibration run, what the tile still misses: the
relief smoothed over the parent spacing less the wanted surface, where uplift
built relief (`b² / (b² + 50 m²)`, as the correction's fit weighs it), in four
passes, then routes the surface again.

| Basin front, province | Mean / 99th percentile | Parent's scale | Tiles' miss | Blend − planet | Relief about the parent-scale mean |
|---|---|---:|---:|---:|---:|
| HEAD | 47.6 / 268 m | 48 m | 27–130 m | 141 m | 1 |
| Moved at the parent spacing, hollows filled | 15.2 / 163 m | 2 m | 1–10 m | 17 m | 0.70–0.73 |
| The same, rivers breached | 15.2 / 169 m | 3 m | 1–9 m | 17 m | 0.71–0.74 |
| Each node's height above its receiver scaled | 28.5 / 221 m | 14 m | 14–42 m | 63 m | 0.83–0.96 |
| Moved over the fit width, rivers breached | 28.5 / 196 m | 17 m | 15–55 m | 83 m | 0.97–1.02 |

- **At the parent spacing** the move took the tile's own valleys a few parent
  spacings wide for its parent's: relief fell by 26–30 % whether hollows were
  filled or rivers breached, and the province's southern range lost its deep
  valleys.
- **Scaling each node's height above its receiver** keeps every path descending,
  but threshold slopes cannot steepen, so ground above 2 km ended 35–53 m low, and
  relief still fell by up to 17 %.
- **Over the fit width** (two valley spacings, 9.8 km at the province) the tiles
  keep their relief within 3 % and close the miss at the scale where nested levels
  share their valleys.

## The adopted closure at every place

| Over the fit width (HEAD) | Basin front | Steepest range | Same belt | Volcano |
|---|---:|---:|---:|---:|
| Overlapping tiles, mean | 28.5 (47.6) m | 9.8 (4.6) m | 19.5 (16.7) m | 17.8 (45.3) m |
| 99th percentile | 196 (268) m | 236 (43) m | 290 (234) m | 74 (168) m |
| At the parent's scale, RMS | 17 (48) m | 5 (5) m | 18 (25) m | 12 (55) m |
| Below it, RMS | 34 (34) m | 30 (4) m | 31 (24) m | 13 (15) m |
| Province blend against the planet, RMS | 83 (141) m | 143 (174) m | 110 (130) m | 29 (59) m |
| Local − province, 5 km means: mean / RMS | | −4 / 9 (+112 / 221) m | −0 / 2 (+35 / 90) m | |
| Local tiles' miss, mean / worst | | 52 / 74 (139 / 290) m | 29 / 63 (102 / 299) m | |

- Overlapping tiles agree at the parent's scale wherever they had disagreed, and
  nested maps stand on each other: the local maps' snowlines follow their
  province's, and the belt's local summit stands 6,353 m beside 6,240 m.
- Below the parent's scale, where overlapping tiles draw different valleys they
  still do. That part moved either way, as the changed parents let networks form
  anew: at the steepest range one pair of summit tiles now carves one valley
  differently over a few kilometres (its 99th percentile 43 → 236 m).
- At the basin front the province's highest ground stood 4,016 m where the region's
  stands 3,514 m, and drew snow the region did not; it stands 3,581 m. Its
  dissected hills keep their valleys.
- On the synthetic test planet, a tile calibrated once misses its parent by 35 m;
  closed, by 6 m, keeping 0.93 of its relief below the fit width.

## Disposition

Adopted as ADR-0124 (`planet-blended-tiles-v25`). The tile boundary exchange is
not needed: overlapping tiles disagreed by their own misses of the parent, which
each tile now closes alone, without ordering tile generation. Scripts and images
are kept locally in `artifacts/research-notes/tile-exchange/` (`overlap.py`,
`tile_diff.py`, `vs_planet.py`), not tracked in the repository.
