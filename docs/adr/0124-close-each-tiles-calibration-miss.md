# ADR-0124: Close each tile's calibration miss over two valley spacings

- Status: accepted (experimental product path)
- Date: 2026-11-10
- Refines [ADR-0109](0109-fit-regional-uplift-corrections-along-the-drainage.md)
  and [ADR-0115](0115-resume-regional-calibration-on-the-last-drainage.md) (the
  calibration loop), to keep [ADR-0108](0108-calibrate-regional-relief-against-the-parent-smoothed-alike.md)
  (each level keeps its parent's height at the parent spacing). Replaces the tile
  boundary exchange that [ADR-0113](0113-regional-tiles-on-world-fixed-nodes.md)
  recorded as the next step.
- Evidence: [tile calibration miss](../research/2026-11-10-tile-calibration-miss.md).
- Revised 2026-11-17: held basin plains do not move
  ([revision](#revision-2026-11-17-held-basin-plains-stay-put)).

## Context

Every regional tile fits its own uplift correction (ADR-0109). After five updates
a tile still misses its parent, smoothed alike, by what the last run's drainage
network made of the last correction: 20–130 m RMS at levels 1 and 2 on Aethelara,
up to 300 m at level 3 in threshold terrain. Overlapping tiles share their nodes
and targets (ADR-0113), so where they disagree, they disagree by those misses.

On `planet-blended-tiles-v24`, province windows of 100–150 km at four places
(the basin front at 56.869° E 30.703° N, the steepest range and the same belt at
129.966° W 1.862° S and 132.564° W 4.253° S, the volcano at 117.091° W 22.238° N)
showed:

- overlapping province tiles differed by 48 m on average at the basin front
  (99th percentile 268 m) and 45 m at the volcano, mostly at the parent's scale
  (48 and 55 m RMS after a Gaussian of half the parent spacing). At the steepest
  range and the belt they differed by 5 and 17 m: there the tiles missed their
  parent alike;
- blended, the province missed the planet by 59–174 m RMS in means over the planet
  spacing, and local maps stood above their province by 112 m (steepest range) and
  35 m (belt) in 5 km means, 305 and 132 m on the highest fifth.

Exchanging corrections or heights between neighbouring tiles would make overlaps
agree on a shared value, but not with the parent; at the steepest range they
already agreed and all stood off it. It would also order tile generation. A
correction shared by overlapping tiles calibrated worse and moved the
disagreement (T24).

## Decision

1. **After its last run, each tile closes what it still misses.** Interior ground
   moves by the smoothed miss, the relief smoothed over the parent spacing less the
   wanted surface, taken over the width a correction is fitted on (two valley
   spacings, at least half the parent spacing), in four passes
   (`CLOSURE_PASSES`).
2. **Where uplift built the relief.** The move is scaled by
   `b² / (b² + 50 m²)`, `b` the smoothed height the tile's uplift builds above
   where it drains, as the correction's fit is: plains and deposits stay put.
3. **Drainage holds.** Rivers cut through ground the move raises across them
   (`priority_breach`), hillslopes keep the threshold slope (ADR-0114) and the
   surface is routed again, so every node still drains.
4. **Identity.** Tiles of every level change: the regional algorithm becomes
   `planet-blended-tiles-v25`.

## Alternatives considered

- **Exchanging corrections or heights between neighbours** (domain
  decomposition): agreement without the parent's height, a generation order
  between tiles, and T24's evidence that borrowed corrections calibrate worse.
- **Closing at the parent spacing** (ground moved by its miss smoothed over the
  parent spacing alone): every tile ended within 1–10 m of its parent and the
  basin front's tiles agreed within 15 m on average, but the move erased each
  tile's own valleys a few parent spacings wide for its parent's: relief about
  the parent-scale mean fell by 26–30 %, as much with rivers breached as with
  hollows filled.
- **Scaling each node's height above its receiver** along the run's drainage, so
  every path keeps descending: relief fell by up to 17 %, and threshold slopes
  could not steepen, so ground above 2 km ended 35–53 m low.

## Consequences

| Province windows (level 2) | Basin front | Steepest range | Same belt | Volcano |
|---|---:|---:|---:|---:|
| Overlapping tiles, mean difference (was) | 28.5 (47.6) m | 9.8 (4.6) m | 19.5 (16.7) m | 17.8 (45.3) m |
| The same at the parent's scale, RMS (was) | 17 (48) m | 5 (5) m | 18 (25) m | 12 (55) m |
| Blend against the planet, RMS (was) | 83 (141) m | 143 (174) m | 110 (130) m | 29 (59) m |

- Local maps stand on their province: −4 m (+112 m) at the steepest range and
  −0 m (+35 m) at the belt in 5 km means, within 9 and 2 m RMS (221 and 90 m), so
  their snowlines follow the province's. The belt's local summit stood 7,777 m
  beside its province's 6,289 m; it stands 6,353 m.
- Local tiles end 29–52 m RMS off their parent on average (102–139 m), the worst
  63–74 m (290–299 m).
- Province maps stand where their region does: at the basin front the province's
  highest ground stood 4,016 m where the region's stands 3,514 m, and drew snow the
  region did not; it stands 3,581 m.
- Relief below the fit width is kept: the basin front's tiles keep their relief
  about the parent-scale mean within 3 %; over overlaps it moved by −2 to −3 % at
  three places and from 15 to 13 m on the volcano's gentle flanks.
- Where overlapping tiles' drainage networks differ, they still differ: their
  difference below the parent's scale moved either way (4 → 30 m at the steepest
  range, 34 → 34 m at the basin front) as networks formed anew on the changed
  parents.
- Cached tiles of every level are rebuilt on first use.

## Revision (2026-11-17): held basin plains stay put

Point 2 meant plains and deposits to stay put, but `b` is smoothed across the parent
spacing, so a sediment basin's plain beside hills took up to 0.94 of the move. Where a
tile's relief fell short of the wanted surface, near its rim, the move raised the
plain, and the floor that holds it kept the move from lowering it elsewhere: on the
regional tests' synthetic parent a 400 km tile held its plain up to 55 m above the
planet's 350–385 km from its centre, 1.6 m on average. The move is now also scaled by
1 − basin (basin depth over 200 m), as uplift and starting roughness are, so a full
basin's plain does not move.

On six plain sites of that parent, held plains now stay within 1 m of the planet's
(up to 55, 36, 6 and 4 m at four before). On four level-1 tiles of Aethelara
(`planet-3200k-v45`) on basin plains beside higher ground, plain more than 1 m above
the planet's falls from 6.6, 7.0, 1.9 and 0.1 % to 1.2, 0.7, 0.1 and 0 %, and the
tiles' miss of their parent changes by under 0.2 m RMS. What remains, 0.55 and 0.78 %
of two tiles' plain more than 5 m up and at most 72 m, is ponded and filled during the
erosion run behind ground rising across the plain. The regional algorithm becomes
`planet-blended-tiles-v33`; cached tiles of every level are rebuilt on first use.
