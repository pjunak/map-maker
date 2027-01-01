# ADR-0115: Resume regional calibration runs on the drainage network of the run before

- Status: accepted (experimental product path)
- Date: 2026-11-08
- Refines [ADR-0109](0109-fit-regional-uplift-corrections-along-the-drainage.md)
  (the calibration loop) and follows up
  [ADR-0114](0114-regional-hillslopes-at-a-threshold-slope.md) (threshold
  hillslopes).
- Followed by [ADR-0124](0124-close-each-tiles-calibration-miss.md): after the
  last run, each tile closes what it still misses.

## Context

A regional tile fits a per-node uplift correction so that its relief, smoothed over
the parent spacing, matches the parent smoothed alike (ADR-0108, ADR-0109). Every
calibration run eroded the whole history again, from the starting surface.

Since hillslopes stand at a threshold slope (ADR-0114), tiles of the steepest
ranges did not settle. On Aethelara (`planet-3200k-v31`) the level-3 summit tile
of the range at 129.966° W 1.862° S ended 420 m RMS off its parent, its error
within 5 km of the summit going −109, +347, −266 and +104 m over four runs, and the
local map there stood 225 m above its province in 5 km means.

The swings are not divide noise: raising the correction uniformly by 1 % moved the
smoothed relief by 42 m RMS. Under the calibration's own updates, which vary by
±20 % within a few kilometres, each full rerun drew a different drainage network,
and the smoothed relief moved 1.5–2.3 times as far as predicted. In threshold
terrain the relief at one to five kilometres follows where valleys lie, since the
ridges stand at the threshold slope above them; a rebuilt network moved them.

## Decision

1. **Three whole runs.** The first three calibration runs erode the whole history
   from the starting surface. The first correction is fitted to the starting
   surface's drainage and can stand kilometres off (1.7 km on one level-3 tile),
   more than a shorter run erodes away. A network kept after one update also keeps
   what overlapping tiles' first corrections disagree on.
2. **Later runs resume the run before.** Each later run reruns the last third of
   the history, 10 of 30 Myr by default. It starts from the surface the run before
   had where its plateau pulse began, moved by the height the new correction builds
   along that run's drainage (ADR-0109's steady state, without the pulse). It keeps
   that run's drainage network and settles only what the model missed; the pulse is
   timed as in the whole history.
3. **Five updates.** Tiles take five calibration updates instead of three. Three
   whole runs and three resumed thirds cost four whole runs, as three updates did
   before.
4. **Resumable evolution.** `evolve` starts a history at a given step and keeps the
   surface where a given step begins.
5. The regional tile algorithm becomes `planet-blended-tiles-v23`.

## Alternatives considered

Measured on the summit tile above and the level-3 tile nearest 132.564° W
4.253° S, each rebuilt alone with five updates, and on the 20 km windows there
(T26 in the [method register](../decisions/regional-maps.md)).

- **A slope-limited calibration model** (the steady state lowered by
  `limit_slopes`): unbiased, but no better at predicting changes (correlation
  0.45–0.71 against 0.59–0.77); the summit ring ended 1,259 m too high.
- **Fits twice or four times as wide:** 292 m RMS after five updates (394 m), the
  summit ring still changing sign by 120–216 m.
- **Every later run resumed from the first run's pulse:** steady on the summit tile
  (195 m after five updates), but on the other tile the first run's 1.7 km excess
  could not erode away in 6 Myr: corrections reached their floor and the local map
  stood 811 m above its province (17 m with whole runs). Resumed 10–15 Myr before
  the end, the swings returned.
- **Later runs resumed from the run before without the predicted move:** the
  synthetic test region ended 15.3 m off its parent (whole runs 7.4 m): its
  drainage takes longer than the resumed span to settle, so later runs carried the
  old correction.
- **Two whole runs before resuming:** a little faster (3.3 whole runs) and as good
  on single tiles, but two overlapping level-1 tiles at the basin front then
  differed by more than 100 m over 3,408 km² of their overlap (92 km² with three
  whole runs, none with HEAD's three whole runs, 408 km² with five).
- **Three updates** (two whole runs, one resumed): at the summit range the local
  map stood 123 m above its province in 5 km means (five updates: 67 m).

## Consequences

Measured at three sites and at the basin front of ADR-0113 (details in the
[report](../research/regional-maps/2026-11-08-threshold-tile-calibration.md)):

| Aethelara, `v22` → `v23` | Steepest range | Same belt | Volcano |
|---|---:|---:|---:|
| Local − province, 5 km means: mean / RMS | +225 / 319 → +125 / 173 m | +17 / 91 → +9 / 27 m | +38 / 174 → −9 / 72 m |
| The same on the province's highest 1 %, 1 km means | +335 → −5 m | −544 → +84 m | +119 → −115 m |
| Final level-3 tile RMS (mean) | 203 → 112 m | 189 → 83 m | 133 → 70 m |

- Level-3 tiles of the steepest ranges settle on their parent, and nested local
  and province maps agree on their summits.
- Tiles at every level end closer to their parent: at the basin front 67 → 49,
  122 → 63 and 39 → 21 m RMS at levels 1, 2 and 3.
- Overlapping tiles agree more closely: the province tiles' spread there fell from
  150 to 48 m on average (1,249 to 268 m at the 99th percentile), the region
  tiles' from 7.8 to 3.4 m. Local tiles agree on rivers a little less (92 % of
  river nodes against 97 %), on a basin plain where a few metres decide.
- A tile costs as much as before.
- Local maps of the steepest range still read 13 luminance levels brighter than
  their province: their tone follows threshold slopes, not height.
- Regional tiles, window relief and exported GeoTIFFs change at every level.
