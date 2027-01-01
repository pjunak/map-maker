# Accepted for now

Updated 2026-12-11. This page records what the planet leaves as it is, for now, and
what each such item needs to be finished. It is a living page: later work adds items,
and removes an item when it is finished or becomes a gate. Order of work is owned by
the [living plan](README.md); what works today is in
[status](../status.md).

## 1. How to read this page

On 2026-11-25 the owner sorted the known misses of the planet against Earth. Some must
be fixed before the planet is accepted. These are the **gates**. The others are
**accepted for now**. In the owner's words: once all gates are cleared, we will come
back to those points and try to find solutions or a patch, and the documentation must
stay detailed on what is only left as is for now, but not really finished.

- **Accepted for now is a bound, not a drop.** Each item has a figure it may not cross.
  A build that crosses it breaks the scorecard, as a failed gate would. The bound is one
  tenth of Earth's value worse than today's worst seed.
- **Revisited** after every gate passes (step 7 of the [plan](README.md#next)), and at
  every announced batch of relief or climate changes (step 6). A relief change can move
  these figures even when it aims at something else, so each batch re-measures all of
  them.
- **Blocked checks** (section 4) cannot be scored yet, for want of a data source or a
  rerun. They are on this page so they are not forgotten.
- **Not on this page:** work that is simply planned (see [TODO](../../TODO.md)).
- **New entries are one line** since 2026-12-01: what is left, where it shows and what
  would reopen it. They are not measured further before the return after the gates
  (the plan's [rule for follow-ups](README.md#follow-ups-and-large-checks)). Entries
  with figures stay as they are.
- **Where to start on the return:** the
  [outside view of 2026-12-03](../research/reviews/2026-12-03-outside-view-on-geography.md#6-ideas-ranked)
  names a mechanism for most items of section 3, none of them built or measured:
  deposition that spreads sideways on low slopes, with room to subside, for steep
  ground, rough lowlands and the coastal belt (its L2), with a late high base level as
  the cheap trial for the coast (L5); basin size, tested by routing uniform runoff,
  for great rivers (C1); and rain that dries the air it leaves, with blocking, for
  rain shadows (C2).

Figures come from the scorecard design, which is on disk and ignored by Git:
`artifacts/research-notes/designs-2026-11-24/scorecard-design/design-v3.md` with its
logs `artifacts/research-notes/scorecard/v3_earth.log` and `v3_planet.log`, and its
three reviews in `artifacts/research-notes/designs-2026-11-24/scorecard-review/`.
They were measured on the 3.2M-node builds of relief `sphere-mesh-stream-power-v56`
([ADR-0156](../adr/0156-rift-flanks-are-broad-and-the-floor-steps.md)) and climate
`planet-climate-v14` ([ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md)),
seeds 20261006 (**main**) and 1337. Every figure is area-weighted, on land without ice
sheets. Where a figure is older, its vintage is named.

**The rule behind "band" and "bound".**
- A planet-wide figure must lie inside a band: Earth's own figure recomputed with each
  large continent (at least 10 million km² of ice-free land) or ocean (at least
  50 million km² of sea) left out in turn, widened at both ends by a tenth of Earth's
  value.
- Each landmass of the planet of at least 17.4 million km² (the smallest reference
  continent) must also lie inside the range of Earth's large continents, widened the
  same way. Each seed has two such landmasses. The third, near 57°S (about 10.6 million
  km²), is under the cut-off and is not checked on its own. Three misses came only from
  it, and are informational: lakes 2.78 %, flat land 38.0 %, dry land 5.0 %.
- A bound for an item accepted for now is today's worst value, made one tenth of
  Earth's value worse and rounded toward the stricter side to three significant
  figures. A lower bound that would fall below zero is no bound.

## 2. The gates, for orientation

These must pass before the planet is accepted. They are listed with today's figures so
the whole picture is in one place. Values are Earth / main / seed 1337.

### Relief

| Gate | Earth | Main | 1337 | Band | Where it stands |
|---|---:|---:|---:|---|---|
| Median land height | 379 m | 374 | 383 | 293–438 | Both seeds pass (v56: 392 and 328). On v56 the main seed's largest landmass stood at 659 m against 212–532. |
| Land above 1 km | 19.9 % | 20.3 | 17.8 | 15.5–22.9 | Both seeds pass (v62: 17.9 and 11.5). The landmasses were not read again (v56: 28.3 % and 6.3 % against 11.1–25.2). |
| Land above 1.5 km | 9.5 % | 9.3 | 9.5 | 6.0–12.0 | Both seeds pass (v62: 5.3 and 4.8). |
| Land above 2 km | 5.7 % | 5.6 | 5.9 | 2.8–7.6 | Both seeds pass (v62: 2.6 and 2.4). |
| Broad high ground (1–2 km high, relief within 50 km under 1 km) | 8.0 % | 7.8 | 4.8 | 4.8–9.8 | Both seeds pass, seed 1337 at its floor (4.85 against 4.81; v62: 9.8 and 3.4). Lower on main, [3.11](#311-broad-high-ground-lower-with-the-highlands). |
| Range continuity (a step of 400 km along strike stays on rough ground) | 50.8 % | 42.6 | 43.1 | 42.0–57.5 | Both seeds pass (v62: 41.5 and 42.1). |
| Broad high interior (M6: land above 1.5 km at least 75 km inside such ground) | 4.6 % | 3.2 | 4.2 | 2.2–6.2 | Both seeds pass (v68: 0.45 and 0.79). |

The figures above are global results for relief v69 at 3.2M
([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)).
The [v70 comparison](../research/relief/2026-12-15-plains.md#aethelara-rebuilds)
also tested individual landmasses on both builds. R1, R2, R5 and R7 miss
on the largest landmass of seed 20261006 in both versions. R4 passes there
in v70. The sea-floor measures retain their previous status on both seeds.

What relief v61 and v62 leave without a mechanism is in
[3.7](#37-range-continuity-on-the-main-seed-and-the-height-of-coastal-crests), what v69
leaves worse in [3.10](#310-steep-slopes-and-rough-land-on-the-225k-screen) to
[3.12](#312-one-fine-earth-ground-short-of-upland).

### Sea floor

The sea gates score the sea more than 200 km past the shelf edge (the sea design's S1
to S9, here FS1 to FS9 to keep them apart from the scorecard's own S1 to S3). Aethelara
has less coastline than Earth: 16.4 % of its sea lies within 200 km of a shelf edge
against 20.8 % ([report](../research/sea-and-coast/2026-11-18-continental-slope-and-rise.md)). That
is authored, and it alone costs about 2.7 points of the sea at 200–3,000 m, so the total
shares are reported and not gated.

| Gate | Earth | Main | 1337 | Band |
|---|---:|---:|---:|---|
| S1 shelf share of the sea (0–200 m) | 7.1 % | 5.89 | 4.68 | 6.18–9.75 |
| FS1 share at 200–3,000 m | 8.53 % | 6.42 | 6.02 | 7.48–11.20 |
| FS2 share at 5–6 km | 26.2 % | 25.14 | 26.94 | 19.2–30.3 |
| FS3 share at 4–5 km | 39.4 % | 42.98 | 43.49 | 34.6–45.5 |
| FS4 median depth 0–25 km past the edge | 471 m | 508.5 | 534.3 | 343–521 |
| FS5 median depth 25–50 km | 1,532 m | 1,700 | 1,730 | 1,067–1,708 |
| FS6 median depth 50–75 km | 2,419 m | 2,633 | 2,649 | 1,791–2,701 |
| FS7 median depth 100–150 km | 3,459 m | 3,463 | 3,462 | 2,787–3,838 |
| FS8 median depth 300–500 km | 4,336 m | 4,107 | 4,222 | 3,844–4,790 |
| FS9 p10 / p50 / p90 at 800–1,200 km | 3,354 / 4,619 / 5,494 m | 3,584 / 4,687 / 5,480 | 3,606 / 4,827 / 5,470 | all three inside |

Every row is read on the 3.2M builds of relief v68
([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)), the first builds since v62; the figures of the v62 builds are in
[their report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md) and those of the v56
builds in the sea design below. Outside the band: S1 and FS1 on both seeds, and FS4 and
FS5 on seed 1337 (534.3 and 1,730 m, 13 and 21 m past the deep edges of their bands); every
other sea gate passes on both seeds. Main's FS5 is inside by 8.5 m only. S1's shortfall is the
drawn map's shorter coast, tested on Earth's own coastline
([3.6](#36-the-shelf-share-on-the-drawn-world)); accepted for now are FS1 in
[3.8](#38-the-far-sea-at-2003000-m), FS4 and FS5 in
[3.9](#39-the-margins-depth-just-past-the-shelf-edge-on-seed-1337). The bands were
proposed in the sea design and are fixed before any fitting; they are measured by
`python -m benchmarks.planet.scorecard`
([ADR-0180](../adr/0180-accept-the-planet-against-an-earth-scorecard.md)). Totals reported
for reference (Earth / main / 1337, relief v68): sea at 200–3,000 m 17.4 / 13.27 / 13.21 %
(S2, band 15.41–22.61, under it), sea at 5–6 km 20.2 / 20.01 / 21.56 % (S3, band
13.65–23.4, inside; it was outside on both v62 builds). Source of the gates:
`artifacts/research-notes/designs-2026-11-24/seafloor/design-v3.md`.

### Agreement of regional maps

The figures date from planets of v31 to v52 and are refreshed with the scorecard,
except the rows on confluences, held plains and lake districts, re-measured on
2026-12-03 (tiles v41 to v43). The test sites are in `design-v3.md` section 4.

| Gate | Last figure | Bound |
|---|---|---|
| Overlapping windows draw the same confluence near a routing rim | Since tiles v41 windows draw each main stem in stretches cut at its confluences ([ADR-0112 revision](../adr/0112-regional-waters-on-sphere-cells.md#revision-2026-12-03-main-stems-drawn-in-stretches)): 0 of 7,568 and 0 of 7,325 line points over 1 m apart on the regional tests' parents. Before: 306 m at 4 of 7,140 points. Widths and bends still follow each window's water | Traced lines within 0.002 of a pixel (7.5 m), ink within 1.5 pixels |
| Held basin plains stay put | Since tiles v43 a held plain and the land on its way out stay at or below the planet's plain ([ADR-0124 revision](../adr/0124-close-each-tiles-calibration-miss.md#revision-2026-12-03-held-plains-drain-where-the-planets-do)): plain more than 5 m above the planet's on none of four tiles (three test-parent sites and one Aethelara 800,000-node tile), and on 1 and 3 of 25,479 and 17,917 nodes of two more (7.3 and 13.0 m at most), all lake shore. Before, on 3.2M tiles of v45: 0.5–0.8 % of a plain, up to 72 m ([ADR-0124 revision of 2026-11-17](../adr/0124-close-each-tiles-calibration-miss.md#revision-2026-11-17-held-basin-plains-stay-put)). The bound's rise above 1 m was not recomputed | Rise above 1 m on under 2 % of the plain and none above 5 m; lowering below −1 m on under 2 %; absolute mean rise under 1 m |
| Lake districts pass their water on | Since tiles v42 each open lake leaves by the planet's outlet ([ADR-0086 revision](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-12-03-lakes-leave-by-the-planets-outlet)): the lakes' median share of the planet's water along their outflow river is 0.97–1.11 on three Aethelara 800,000-node tiles. Open: the cases below. Before: 0.15–0.17 ([ADR-0086 revision of 2026-11-17](../adr/0086-regional-planet-detail-from-blended-tiles.md#revision-2026-11-17-open-lakes-pass-their-rivers-on)) | At least 0.9 |
| Finished windows of the same steep ground agree | Two province windows of the same ground differ by 0.5–1.5 m RMS (p99 2.0–6.8 m, at most 0.3 % of shared land above 10 m) on four pairs of a 3.2M-node planet of relief v62, tiles v45; courses the same apart from three lines below, the blend band not visible ([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#5-regional-agreement)). On v56, tiles v43: 0.3–1.1 m RMS (p99 0.7–4.7 m, at most 0.1 % above 10 m) ([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#3-finished-windows)) | RMS under 10 m, as heights between levels |
| Heights nest between levels | Not recorded for the current builds | Against the parent: RMS under 10 m, absolute mean bias under a tenth of the mean height |
| Rivers nest between province and local | 0.71 on the basin front, planet of v39 ([piedmont fans](../research/relief/2026-11-13-piedmont-fans.md)); Earth 0.78–0.80 | 0.70–0.88, pooled over nine local discs |

Level-1 tiles follow the planet's way out since tiles v42 and v43 (Z1 of the plan's
[missing mechanisms](README.md#now-the-gates-missing-mechanisms)): each open lake
leaves where a drawn river leaves it, else by the planet's outlet, and a held plain and
the land on its way out stay at or below the planet's plain. What stays, from the two
ADR revisions:
- Lake 88's river holds 0.88 of the planet's water at its one measured point, lake 90
  of tile 1181 holds 0.45 and lake 97's river carries 1.95 times it. Four test-parent
  lakes leave within 7 km, but their rivers hold 0.06–0.50 of it further down, where
  the tile's own drainage takes another course.
- Four lake-shore nodes (1 and 3 on two tiles, lake cover 0.11–0.45) stand more than
  5 m above the planet's, on the side of an open lake whose level lies 13–53 m below
  them: it has no named exit there and spills over higher ground, which fills them.
  Lake margins, up to 120 m on tile 1215, are lake by the planet's measure and stay out
  of the bound. Plain more than 1 m below the planet's stays at 0–1 %.
- Measured on level-1 tiles of an 800,000-node planet of v56 and the regional tests'
  parent, not on a 3.2M planet.

The raw province tiles under those windows do not agree on steep ground: 19–100 m RMS
(p99 74–420 m) on the four summit pairs, against the 10 m target, and their streams part
at 24 km² (14 of 93) and, once, at 200 km² (1 of 22: up to 3.2 km apart over about
15 km). They part in their first erosion runs from identical inputs on the overlap,
from each tile's own extent and fit. The blend of the tiles hides it, so the general
tile rework is parked: it matters only if a level reads one tile without the blend.
The planet's steep-channel and snowline terms in the tiles (122–207 m RMS) and a changed
start fit (better on two pairs, worse on two) were not adopted
([report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md)). Reopen if a
level or a map reads raw tiles, or if finished windows cross their bound.

Province windows of the same ground still differ in two ways that follow a window's
routing reach (1.25 window radii), measured on a 3.2M-node planet of v56 with tiles v43
and v44 ([ADR-0092 revision](../adr/0092-regional-lakes-fill-the-regional-relief.md#revision-2026-12-03-within-the-parents-outline-the-level-holds-the-water),
[report](../research/regional-maps/2026-12-03-regional-agreement-on-steep-ground.md#4-what-depends-on-the-window)):
- **River heads.** A window draws a head where the catchment inside its reach passes
  the province threshold of 200 km². A window whose reach cuts off 20–35 % of that
  catchment starts the head 0.6–5.7 km further down: 1–9 % of one window's river pixels
  on three steep sites (catchments of 135–190 km² against 97–136 km² in the other
  window). A doubled reach closed the one case tried, at about twice the time per
  window (38–66 s against 16–31 s, 3.6 against 3.0 GiB).
- **Pond or filled plain.** A hollow counts as filled with sediment when its volume is
  small against its catchment, and the catchment includes parent rivers entering where
  the window's reach crosses them. In the one case found (with a doubled reach) one
  window drew a 74 km² pond that another drew as plain: 12,274 against 45,193 km² at
  the spill.
- **Lakes** drawn in one window only cover 0.84 % of the lake area on shared ground
  since tiles v44 (before 2.51 %), and none over 1 km².

Three more lines were read on the 3.2M builds of relief v62 with tiles v45, and are
accepted for now without further measurement
([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#5-regional-agreement)):
- **Rivers drawn in one window only.** On one pair of windows (20810/21043) one
  direction has 35 % of 467 river pixels more than 1 km from the other window's rivers
  (up to 6 km), the other 12 %; on another pair one window draws 41 pixels of river where
  the other draws none. On v56 such stretches were 1–9 %.
- **Courses of levels 1 and 2 on a steep crest.** At the leading coast's crest
  (73.82° E, 5.58° N) the level-1 and level-2 courses run 1–3 km apart (16 and 59 %
  within 250 m and 1 km); levels 2 and 3 agree (91 and 100 %).
- **A lake's outflow past the planet's outlet.** At the outlet of main's lake 189
  (156.605° E, −2.142°) the windows' lake extends past the planet's outlet node and the
  outflow river is drawn about 20 km east and south-east of it, while the outline nests
  (overlap 0.90 between levels 1 and 2, 0.995 between 2 and 3).

### Gates that pass today, and stay gates

Flat land (Earth 26.0 %; 23.6 / 24.3), slope p90 (0.0224; 0.0211 / 0.0216), rough land
with 500 m of relief or more (36.9 %; 40.7 / 39.3), the shelf, lakes (0.81 %;
0.82 / 0.67), water through basins over 0.1 million km² (52.7 %; 53.6 / 55.8),
sea-bound runoff (278 mm; 254 / 243) and dry land (21.9 %; 20.2 / 19.0), and the annual
rain error (0.263 against a limit of 0.347).

## 3. Accepted for now

Each section gives: what the item is, what one sees on a map, the figures, what was
tried, what has not been tried, how it is measured today, and what would reopen it.
Until the scorecard command exists, "measured by" names the script that gives the
figure. All scripts are under `artifacts/research-notes/` and are ignored by Git.

### 3.1 Steep ground

- **What it is.** The steepest tenth of slopes (p90) on land where the highest minus the
  lowest ground within 50 km is 1–2 km, on the planet's 12 km cells.
- **On a map.** Mountain sides are gentler than Earth's at the planet's scale. Earth's
  ranges are speckled with steep cells beside gentle valley cells; Aethelara's draw
  smoother bands of moderate slope.
- **Figures** (p90 slope):

  | | Earth | Main | 1337 | Band | Bound |
  |---|---:|---:|---:|---|---|
  | Planet-wide | 0.0448 | 0.0340 | 0.0348 | 0.0397–0.0499 | at least 0.0296 |
  | Largest landmass | | 0.0336 | 0.0352 | 0.0355–0.0507 | at least 0.0291 |
  | Second landmass | | 0.0348 | 0.0349 | 0.0355–0.0507 | at least 0.0291 |

  Planets built before v56 (climate v14, relief v55) gave 0.0348 and 0.0356, so the gap
  has widened a little. The planet's whole-land slope p90 is Earth-like (0.0211 and
  0.0216 against 0.0224), so the miss is in the mountains only. Seed 1337's third
  landmass (0.0267) is informational.
- **Tried.**
  - A threshold slope on steep channels, [ADR-0141](../adr/0141-steep-channels-erode-faster-than-slope.md).
  - A threshold on channel steepness with a process area of 40 km², adopted as
    [ADR-0145](../adr/0145-steep-channels-by-steepness-not-slope.md) (relief v43). Trials
    on the 3.2M mesh in the [steep ground report](../research/relief/2026-11-15-steep-ground.md):
    each change alone failed (a 150 km² process area reached only 0.019 for the steepest
    tenth of all land and cut flat land to 19.9 %; the steepness threshold alone left
    p90 at 0.0147). Both together matched Earth's steepest tenth by height above 500 m
    (v43: 0.0265 against 0.0247 at 500–1,000 m, 0.0415 against 0.0418 at 1–2 km).
  - Erodibility and the threshold refitted on the 200,000-node planet to the objective
    of [ADR-0144](../adr/0144-swells-and-plateaus-rise-late-shields-slowly.md).
- **Note on measures.** The scorecard measures steepness by relief class, not by height.
  The by-class figure at v43 is not recorded; at v42 it was 0.0259 against Earth's 0.0463
  (unweighted).
- **Why it still misses.** The report's open item: valley floors in mountains stand
  about twice as steep as Earth's. Earth's slope falls as drainage area to the power
  −0.75 there, Aethelara's to −0.55.
- **Not tried yet.** No next trial is recorded. The by-height match of v43 has not been
  re-measured on v56; do that first, since the scorecard's by-relief figure and the
  by-height figure may differ.
- **Measured by.** `python -m benchmarks.planet.scorecard`, gate R6.
- **Reopens when.** A relief batch for the high-ground gates lands (it changes erosion
  and uplift, so it moves this figure), or the figure falls below 0.0296.

### 3.2 Rough land below 500 m

- **What it is.** Land below 500 m with at least 500 m of relief within 50 km, as a share
  of land.
- **On a map.** Rugged hills reach down to low ground where Earth has smooth lowlands.
  The high ground, in turn, stands in narrow strips; plateaus are missing.
- **Figures.**

  | | Earth | Main | 1337 | Band | Bound |
  |---|---:|---:|---:|---|---|
  | Planet-wide | 11.0 % | 16.6 | 16.8 | 7.2–13.7 | at most 17.9 % |
  | Landmasses | | 15.4, 14.2 | 12.8, 15.9 | 4.2–15.8 | at most 17.0 % |

  The old ranges report (v52, unweighted) gave 15.6 % and 16.3 % against 10.9 %.
- **Tried.**
  - Old ranges worn low and broad ([ADR-0155](../adr/0155-old-orogens-are-worn-low-and-broad.md),
    [report](../research/relief/2026-11-18-old-ranges-low-and-broad.md)): six trials of the old
    belts' rise rate gave 409–1,115 m of crest at the median, and the change moved rough
    low land only from 16.8 and 16.0 % to 16.3 and 15.6 %.
  - Ranges as open arcs ([ADR-0154](../adr/0154-old-and-minor-belts-follow-sutures-of-older-plates.md),
    [report](../research/relief/2026-11-18-ranges-as-open-arcs.md)): better shapes, no change here.
  - Lowland remedies in the [steep ground report](../research/relief/2026-11-15-steep-ground.md#trials)
    (the flat-lowland trials): shields rising late (flat land fell from 29 to 26 % on
    48 km cells) and slower shields (flat land rose only by lowering the land).
  - Plains with shallow valleys ([ADR-0148](../adr/0148-plains-carry-shallow-valleys.md))
    for the opposite problem, plains that were too flat.
- **Not tried yet.** From the old ranges report: Earth's high ground is carried by
  plateaus, not ranges. A plateau-building mechanism, so that high ground is broad and
  the land below it smooth, has no trial. It is also the open question of the high-ground
  gates, so this item will probably move with them.
- **Measured by.** `python -m benchmarks.planet.scorecard`, gate R8.
- **Reopens when.** The high-ground work lands (if it builds plateaus this item may close
  without further work), or the figure passes 17.9 %.

### 3.3 The coastal belt, 25–100 km inland

- **What it is.** The share of land 25–100 km from the coast that is nearly flat on
  12 km cells.
- **On a map.** Hilly country right behind the coast, where Earth has coastal plains.
  Land within 25 km of the shore is as flat as Earth's (delta plains, below).
- **Figures.**

  | | Earth | Main | 1337 | Band | Bound |
  |---|---:|---:|---:|---|---|
  | Planet-wide | 22.1 % | 12.6 | 12.6 | 19.6–24.7 | at least 10.4 % |
  | Landmasses | | 7.5, 16.6 | 12.7, 12.5 | 18.2–26.5 | at least 5.34 % |

  The coastal belt report (v47) gave 12 % against 22 %, and its trials 11.8–14.7 %.
  On relief v62 at 3.2M the planet-wide share is 17.1 and 16.6
  ([report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md#1-the-gates-v56-against-v62));
  the landmasses were not read again. Relief v69 (collision highlands,
  [ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)) leaves the
  main seed at 17.1 and takes seed 1337 from 16.6 to 15.4 at 3.2M, outside the band
  before and after. On Earth's land at 3.6M it falls from 17.7 to 15.7 on ground 1337+3
  and from 17.9 to 17.4 on 20261006+1; at 225k its median is 31.3 against 31.6 over eight
  grounds, above the band (`g2b-tables.md` and `g2c-tables.md` in
  `artifacts/research-notes/geography-2026-12-10/`).
- **Tried** ([coastal belt report](../research/relief/2026-11-17-coastal-belt.md),
  [lowlands outside basins](../research/relief/2026-11-17-lowlands-outside-basins.md),
  [coastal plains](../research/relief/2026-11-17-coastal-plains.md)):
  - delta plains at river mouths, adopted as [ADR-0150](../adr/0150-rivers-build-delta-plains.md);
    they fixed the first 25 km only;
  - no marginal swell, half of it, swells rising steadily, shields twice as erodible,
    and shields that stop rising in the last fifth of the run (v47). Every change gained
    one to three points. Uplift and rock changes lower the land before they smooth it
    (land above 1 km fell to 8.6–9.6 % in two of them).
  - Why they fail: in steady state a shield's relief and height both follow uplift over
    erodibility, so the belt cannot be as high and as smooth as Earth's. Earth's
    coastal shields are old surfaces worn down over far longer than a run. Its low coastal
    land is largely built by deposition: deltas, passive-margin plains and plains
    emerged since the ice age.
- **Not tried yet.**
  - Building land by deposition. This needs a conserving sediment scheme with flexure;
    three per-node trials of Yuan's deposition term were rejected in
    [orogens, glaciers and speed](../research/relief/2026-10-08-orogens-glaciers-and-speed.md).
    It is a [TODO](../../TODO.md) item under M2.
  - Passive-margin plains away from river mouths and plains emerged since the ice age.
    The coastal plains report names them and does not test them.
- **Measured by.** `python -m benchmarks.planet.scorecard`, gate R10.
- **Reopens when.** A sediment scheme or a plateau mechanism exists, or the figure falls
  below 10.4 %.

### 3.4 Water through very large river basins

- **What it is.** The share of sea-bound water that runs through basins over
  1 million km². Outlets whose basin lies mostly under ice sheets are left out (1.38 % and
  1.89 % of the water on the two seeds).
- **On a map.** Few great rivers. Rain falls on short coastal rivers and not on big
  interior basins. The largest river carries 17.6k and 29.3k m³/s (c14 builds) where
  Earth's Amazon carries 206k; this is informational.
- **Figures.**

  | | Earth | Main | 1337 | Band | Bound |
  |---|---:|---:|---:|---|---|
  | Planet-wide | 34.7 % | 8.8 | 17.2 | 18.1–48.8 | at least 5.4 % |
  | Landmasses | | 10.0, 5.0 | 19.8, 12.8 | 13.9–71.9 | at least 1.5 % |

  The great rivers report (v52 builds) gave 2.5 and 3.5 %. The new rain raised it to 5
  and 9 % (ADR-0176) and 6.8 and 17.6 % (ADR-0178 report, not the scorecard's weighting
  and with ice-sheet outlets kept).
- **Tried.**
  - Rain that follows rising air ([ADR-0176](../adr/0176-rain-follows-rising-air-under-pressure-winds.md))
    and the later refits ([ADR-0177](../adr/0177-winter-highs-weaken-storms-without-stopping-them.md),
    [ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md)).
  - The [great rivers report](../research/climate-and-water/2026-11-19-great-rivers.md) checked the drainage.
    It is gathered as Earth's is: the largest continent drains as much through its largest
    basin as Eurasia does through the Ob.
  - It also estimated Earth-like rain on the v52 builds: the largest river rises to
    33.3k and 26.4k m³/s, and water through basins over 1 million km² to only 4 and
    8 %. So rain alone does not close the gap.
- **Why it misses.** Most million-km² basins lie 15–40° from the equator, in the dry
  belt. That is the drawn world, not the model. Seed 1337's two basins near the equator
  (1.9 and 1.1 million km²) get 815–845 mm of rain against 2,200 mm in the Amazon's.
- **Not tried yet.** Drawing continents with an interior in the wet tropics (authored
  geography, the owner's choice). No change of the climate aimed at tropical interiors
  is recorded; the Congo and western Amazon are still dry
  (0.60 and 0.72 of Earth's rain).
- **Measured by.** `scorecard/v3_figures.py` with `great-rivers/rivers.py`;
  `great-rivers/rain_fix.py` for the Earth-like rain estimate.
- **Reopens when.** The wet-tropics rain is changed, or a world is drawn with a wet
  interior, or the figure falls below 5.4 %.

### 3.5 Rain

The climate is scored on Earth's own relief, against WorldClim 2.1 rain, so one result
serves both seeds. Each region is a ratio of the model's rain to Earth's; the rule is a
factor of two either way. Bounds: a ratio may not move more than a tenth further out
than today. Values in the list are today's (climate v14); the bounds for C3 are worked
out here by the design's rule.

Scripts for the whole section: `scorecard/climate_v2.py` (log `climate_v2.log`),
`east-coasts/srccheck.py`, `winter-rain/winter.py`, `inland-rain/rainshadow.py`,
`inland-rain/earth_trial.py` and `great-rivers/east_sides.py` for the boxes.

#### 3.5.1 Deserts too wet

- **On a map.** Green where Earth is desert.
- **Regions** (model over Earth; Earth's rain in mm a year from the
  [rain follows rising air report](../research/climate-and-water/2026-11-21-rain-follows-rising-air.md)):

  | Region | Earth | Ratio | Bound |
  |---|---:|---:|---:|
  | Sahara | 25 mm | 4.79 | at most 5.27 |
  | Arabia | 101 mm | 2.05 | at most 2.26 |
  | Kazakh steppe | 156 mm | 3.02 | at most 3.32 |
  | Gobi | 112 mm | 2.06 | at most 2.27 |

  Before ADR-0176 the Sahara and Arabia got 10–15 times Earth's rain.
- **Tried.** Winds from land–sea pressure with rain where air rises, ADR-0176
  (the Sahara 365 to 151 mm, Arabia 1,155 to 205). Earth's own winds with Earth's own
  rising air gave the Sahara 24 mm, but that needs NCEP data the planet does not have.
  Winds fitted to Earth's and a second pass in which rain heats the air were tried
  as T31 and T32 and failed ([method register](../decisions/climate-and-water.md#t31---subtropical-circulation-fitted-to-earths-winds-with-a-rain-refit)):
  T32 gave Arabia 5.2 and the Sahara 7.5 times Earth's rain.
- **Why.** The climate has no evaporative cooling or cloud, so dry land is 5–7 °C too
  cold in summer and wet land too warm. Arabia keeps rain from summer air that comes
  onshore from the Arabian Sea (155 mm in the warm half-year against Earth's 32).
- **Not tried yet.** A temperature term that warms dry land and cools wet land after the
  rain is cheap but gains 0.1–0.3 °C ([east coasts report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md#what-remains)).
  A summer heat low over Arabia and Pakistan instead of Tibet: the low sits over Tibet
  because high ground is reduced to sea level, and neither counting part of the ground
  nor fading it on high ground moved it to Pakistan.
- **Reopens when.** The climate is refitted, or any ratio passes its bound.

#### 3.5.2 Winter rain

- **On a map.** Snowless winters in some continental interiors and snowy ones in others.
- **Figures.** The winter aggregate score is 0.466 (the rule is at most 0.347; bound at
  most 0.501). Cold-half-year rain, model over Earth:

  | Region | Earth, cold half-year | Ratio | Bound |
  |---|---:|---:|---:|
  | Siberia, west | 182 mm | 0.24 | at least 0.22 |
  | Siberia, east | 90 mm | 0.49 | at least 0.45 |
  | Eastern US | 531 mm | 0.33 | at least 0.30 |
  | Mongolia | 17 mm | 3.40 | at most 3.74 |
  | North-east China | 57 mm | 3.23 | at most 3.55 |

  Ratios carry a floor of 30 mm a year. Earth's mm are from the
  [winter snow report](../research/climate-and-water/2026-11-22-winter-snow-under-continental-highs.md).
  Seven other cold regions pass (Europe east 1.26, Russia 55°N 0.54, Canada 0.92, US Plains
  0.91, Kazakh steppe 1.92, Alaska 1.06, Argentina 0.80).
- **Tried** ([ADR-0177](../adr/0177-winter-highs-weaken-storms-without-stopping-them.md)):
  storms stopped at 20 and 40 hPa, with and without stronger drying; cold highs at half
  strength; land highs counted half or not at all; belts fixed poleward of 30°; two Powell
  fits of nine constants. All the changes that let storms through under highs mend winters
  by a similar amount (winter score 0.45–0.54), and none moves the core of the high.
  Winds fitted to Earth's lost India's monsoon (T31).
- **Why.** The winter high sits too far north: its core lies over 55–70° where Earth's
  stands over Mongolia (about 48°N). It is twice as strong as Earth's. Polar easterlies
  blow over Siberia, where Earth has weak south-westerlies. The storm belt peaks at
  47°N, over Mongolia and north-east China. The winter trough at 40–60°N is too deep and
  too far south (−7 hPa at 50°N against +4), which wets Europe in winter.
- **Not tried yet.** The report names these causes and tries none of them alone: the
  prevailing belts poleward of the 30–45° blend, the latitude of the storm belt, and the
  depth of the winter trough. A fit of the pressure constants to NCEP's pressure was
  tried and removed the summer heat lows, so a winter-only fit is the open version of it.
- **Reopens when.** A relief or climate batch changes pressure or winds, or a ratio
  passes its bound.

#### 3.5.3 Subtropical coasts and basins

- **On a map.** Wet west coasts where Earth has coastal deserts, and a dry Paraná basin.
- **Regions** (model over Earth):

  | Region | Ratio | Bound |
  |---|---:|---:|
  | Chile at 30°S | 6.97 | at most 7.67 |
  | Namibia | 5.36 | at most 5.90 |
  | California | 2.17 | at most 2.39 |
  | Niger, middle | 2.13 | at most 2.34 |
  | Paraná | 0.10 | at least 0.091 |
  | Southern Brazil | 0.19 | at least 0.173 |

  Fifteen of 21 boxes pass, among them the Mississippi 0.83, Ganges 1.17 and Yangtze 0.85.
  East coasts at 25–35° get 1.1–1.7 times their west coasts' rain on Aethelara; Earth's
  get about five times.
- **Tried.** Poleward air rises, which wets east coasts to 0.7–0.9 of Earth's
  ([ADR-0178](../adr/0178-poleward-air-rises-and-the-rain-constants-are-refitted.md); the
  south-eastern US 0.72, up from 0.32). T31: winds, rising-air belts and a poleward term
  fitted to Earth; wind direction agreement rose from 0.28 to 0.69–0.73, but the annual
  score worsened and the Ganges got 0.08–0.10 of its rain. T32: a second pass, which
  scored best (overall 0.681 against 0.765) only with a rain low about a hundred times
  Earth's, which wrecked the pressure pattern ([report](../research/climate-and-water/2026-11-23-east-coasts-and-the-monsoon.md)).
- **Why.** The Paraná stayed at 0.10–0.11 in every fit and moved only under the
  circulation changes that lost the monsoon. Low-level winds made from sea-level pressure
  cannot reach NCEP's 850 hPa winds, even from Earth's own pressure.
- **Not tried yet.** The reports list no untried change. Not recorded: whether cold
  boundary currents dry west coasts through anything but the stretch-of-coast rule of
  [ADR-0139](../adr/0139-moist-air-flows-round-high-ground.md).
- **Reopens when.** A new circulation idea has a physical basis (the two failed ones
  had a free knob on the winds), or a ratio passes its bound.

#### 3.5.4 Rain shadows

- **On a map.** Leeward sides of ranges as wet as their windward sides.
- **Regions** (the model's windward-over-lee ratio, divided by Earth's):

  | Range | Ratio | Earth's ratio, 225k / 3.6M mesh | Bound |
  |---|---:|---|---:|
  | Cascades | 0.40 | 4.54 / 4.81 | at least 0.36 |
  | Sierra Nevada | 0.38 | 2.7 / 3.0 (report) | at least 0.35 |
  | Patagonia | 0.12 | 10.8 / 10.7 (report) | at least 0.11 |

  Rockies and Norway pass. Scored only where each side has at least 20 nodes on
  Earth's 225k mesh; the Southern Alps (27 and 19 nodes; Earth's ratio 1.28 and 1.39) is
  informational. Patagonia's lee gets 860 mm against Earth's 200
  ([TODO](../../TODO.md)).
- **Tried.** Linear orographic rain below the moisture mesh, fitted to twelve Earth ranges
  ([ADR-0125](../adr/0125-orographic-rain-below-the-moisture-mesh.md)); a shadow term
  added to the ADR-0176 fit, with a refit of the six moisture constants; changing
  recycling, mixing and storm reach. No single constant restored the shadows, nor did
  confining rain under low pressure to the tropics or a stronger orographic share.
  ADR-0177 weakened them further in the Rockies (1.7 to 1.4).
- **Not tried yet.** No untried change is named in the reports.
- **Reopens when.** The moisture mesh or the downscaling of orographic rain is
  reworked, or a ratio passes its bound.

### 3.6 The shelf share on the drawn world

- **Verdict (2026-12-05): the drawn map's, not the generator's.** The shelf share is
  under its band because this world's coast is shorter than Earth's. Given Earth's own
  coastline the generator makes Earth's shelf share (tested directly, below), so nothing
  is owed in the generator for S1 and the gate will keep failing on this world as drawn.
  The share rises if the owner draws more coast or authors shelf seas. What stays open is
  where the generator puts its shelf, in [TODO](../../TODO.md).
- **What it is.** On the kept 3.2M ground of relief v56 with the product's floor
  recombined, the shelf (0–200 m) was 4.14 % of the sea before relief v62 and is 5.43 %
  at the median over 20 seeds of the draw (5.01 to 5.80), against a band of 6.18–9.75 %.
  The far sea at 200–3,000 m was 3.37 % and is 3.57 % (3.49 to 3.69) against
  7.48–11.20 %.
- **On the builds themselves.** On the 3.2M builds of relief v68
  ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md); 8.1 and 7.9 min, 6.74 GiB each) the shelf share is 5.89 and 4.68 % on
  main and seed 1337, below its band (6.18–9.75 %); the v62 builds read 5.89 and 4.69 %,
  and the v56 builds 7.52 and 7.59 %, the fall being the plate-frame floor's (v57, v59),
  not the draw's, since v56 carries the floor from before the plate frame. The v62
  builds found 56 and 58 enclosed basins and drew 22 and 17, which lie 100 % under 200 m.
  On v68 the far-sea area differs between the build and the recombined floor (265.06
  against 277.13 M km² on main) by the volcanism stage's islands and shallow tops: the
  floors differ on 25,635 sea nodes, all the volcanism stage's (inferred from the node
  count; explained in numbers for v62 in the
  [ridge-born plateaus report](../research/sea-and-coast/2026-12-04-ridge-born-plateaus.md#the-far-seas-difference-explained)).
  The far sea at 200–3,000 m is [3.8](#38-the-far-sea-at-2003000-m).
- **The coast, measured** (Earth from ETOPO 2022 on its 3.6M-node mesh):

  | | Earth | Main | Seed 1337 |
  |---|---:|---:|---:|
  | Coast, km per 1,000 km² of sea | 1.670 | 1.239 | 1.237 |
  | Shelf, km² per km of coast | 42.4 | 47.5 | 37.9 |
  | S1 at Earth's coast density, % | – | 7.94 | 6.32 |

  Both seeds' S1 at Earth's coast density lies inside the band; Earth's own S1 at the
  planet's coast density would be 5.25 %, under it. **The shortfall is the drawn world's
  shorter coast, not narrower shelves:** per km of coast the main seed makes more shelf
  than Earth. On seed 1337 the shelves are about 11 % narrower than Earth's, mostly the
  polar ones (25.7 km² per km against Earth's 64.7)
  ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).
- **Tested directly.** Earth's own coastline was given to the generator (Earth's land on
  Earth's 3.6M-node mesh, the generator's own plates and floor, no delta shelves): the
  shelf share is 6.52 / 7.21 / 8.32 % (minimum / median / maximum of eight floors, two
  plate sets with four sea seeds each), inside the band on every floor; Earth's real
  floor through the same script gives the reference's 7.08 %. So the generator makes
  Earth's shelf share on a coast of Earth's length. Its shelf stands elsewhere than
  Earth's, though: about half is shared on a map; it misses Earth's few very wide shelves
  (the Siberian Arctic, Barents and the North Sea, Patagonia, Sunda, Arafura) and makes
  shelf of enclosed basins that are deep on Earth (Banda, the Black Sea, the Sea of
  Japan, Baffin Bay) ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
- **On a map.** Gulfs, channels and enclosed seas that are 1.7–3.0 km deep where Earth's
  are shelf; few wide polar shelves.
- **What the default reaches.** The seeded draw of enclosed basins, at Earth's
  frequency by latitude, is in the product since relief v62
  ([ADR-0189](../adr/0189-the-deep-sea-floor-is-drawn-in-the-plate-frame.md), last
  revision). Over 20 seeds it adds 3.02 / 4.47 / 5.77 Mkm² (min / median / max) and
  takes the shelf share to 5.01 / 5.43 / 5.80 %: below the band in every seed. The
  prototype's seeds gave 4.90 / 5.40 / 6.10 %. About half of the shelf a draw makes lies
  on floor deeper than 2 km today (measured on the prototype). An authored sea area
  (`shelf-sea`, `marginal-basin` or `deep-basin`,
  [ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md)) sets any basin
  instead.
- **What stays short, and why.** The figures of this paragraph are the prototype's draw
  plus a wider shelf-sea class (not adopted); the product's draw is within its range. The
  shallow sea is 5.3 Mkm² short of Earth's share: polar 1.93, enclosed below 60° 1.70,
  the strip within 50 km of the coast 1.29, open shelves 0.35. Most of the polar part, and
  part of the enclosed part, is the drawn world's own coast, which no default fixes: 4,257
  km of northern polar coast against Earth's 32,995 km, and 54,682 km of shelf-sea coast
  against 113,782 km. The split of the enclosed part between the shorter coast and the
  draw could not be determined by class; in total the direct test above settles it: on a
  coast of Earth's length the share is inside the band.
- **Tried.** A rule per node from enclosure and from crust definitions (precision 0.34 to
  0.49, and the added shelf mostly on floor deeper than 2 km today), a flat chance of 0.5,
  and a wider shelf-sea class (0.13 % of the sea, a step of 543 m/km): none adopted
  ([report](../research/sea-and-coast/2026-12-04-shelf-seas-basin-by-basin.md)).
- **Reopens when.** Nothing reopens it in the generator. The share rises when the owner
  draws more coast (polar and enclosed) or authors shelf seas. The sea-floor provinces
  are built (relief v63 to v68) and leave S1 where it is. The
  shelf share is read on planet builds of relief v68 (above); the paragraph's other
  figures are on the kept ground.

### 3.7 Range continuity on the main seed and the height of coastal crests

- **What it is.** Two misses of the high-ground gates that relief v61
  ([ADR-0190](../adr/0190-margin-ranges-stand-as-one-crest-and-belts-hold-their-height.md))
  leaves without a mechanism: range continuity at 400 km on the main seed, and the
  height of coastal crests.
- **On a map.** Coastal ranges break where the leading coast bends, and where they stand
  they reach about 2 km where Earth's Andes reach 4 km.
- **Figures** (200,000 nodes, Earth on its 225k mesh; main / 1337).
  - Continuity at 400 km: 41.0 / 42.8 against Earth's 42.9 (today's product before v61
    35.2 / 38.4). Coastal starts at 400 km hold 39.8 and 36.1 against 61.0 and 59.2 for
    interior starts (forcing at 3.2M, the crest's prototype); coastal ranges lose
    continuity where the leading-edge gate ends.
  - Crest height on leading coasts, median: 2,138 / 1,952 m against Earth's trench coasts'
    3,838 m (today's product 1,670 / 1,769 m). Ranges above 1,500 m stand on 34.3 / 34.0 %
    of leading coasts against 28 % of Earth's trench coasts.
  - At 800,000 nodes (relief v60 → v61): continuity at 400 km 36.0 → 42.8 / 38.3 → 43.4;
    crest height 1,803 → 2,358 / 1,792 → 2,137 m; ranges above 1,500 m on 35.0 / 37.2 % of
    leading coasts.
  - At 3.2M (relief v62, both seeds; v56 in brackets;
    [report](../research/relief/2026-12-04-relief-v62-at-3.2m-nodes.md)): continuity at 400 km
    41.5 / 42.1 (36.4 / 38.1) against a band from 42.0, so main stays just below and seed
    1337 is just in. Ranges above 1,500 m stand on 27.5 / 27.1 % of leading coasts
    (13.5 / 13.8) against 28.4 % of Earth's trench coasts, **by the same measure** (a
    19-node disc, from which Earth's figure comes); 800,000-node builds read higher,
    37.2 / 39.3 % on a like disc and 35.0 / 37.2 % on the 24 km cell, so the share falls
    on the finer mesh. Crest height, median 2,375 / 2,075 m
    (1,790 / 1,736) against 3,838 m. The first crest stands 212 / 225 km from the coast
    (162 / 188) where it is drawn at 150 and Earth's stands at 138. Seed 1337's terminal
    lake of 0.599 M km² at 800,000 nodes is an open lake of 0.158 M km² at 3.2M, with an
    outlet to the south: nothing to fix.
  - At 3.2M on relief v69 (collision highlands): continuity at 400 km 42.6 / 43.1, inside
    the band on both seeds. Crest height and the first crest's place were not read
    again.
- **Why continuity stays short.** The gate ends where the coast turns against the plate's
  motion (two thirds of the ends; 3 and 5 are plate changes), and 43 and 47 % of the gaps
  between leading runs on one coast are under 100 km against 22 % on Earth (9 gaps). By
  coast share the leading stretches are not short: weighted median 1.6 to 1.8 thousand km
  at 3.2M against Earth's 1.36.
- **Tried** ([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md)).
  - Bridging gaps under 300 km in the gate: continuity at 400 km moves −0.2 to +0.1; coastal
    starts rise by 1.0 and 0.7 but the volume spreads over a fifth more land, so top-15 %
    continuity falls by 2.6 and 2.2. Smoothing the push over 1,000 km instead of 500 km:
    no change. Neither adopted.
  - Sharing the crest's volume by stretch length (`L3melen`): continuity holds (−0.2 / −0.1)
    and rough land falls, but the crest median stays at 2,022 / 2,021 m with the forcing's
    peak at 3.2 and 5.0 mm/yr against 1.23 and 1.31. Not adopted.
  - A share of the late lift tied to the ranges: 30, 50, 70 and 100 % trade rough lowland,
    continuity and land above 2 km for broad high ground, land above 1 km, flat land and
    the coastal belt at every share. Held.
- **Not tried.** More late volume on the ranges without taking it from the uplands, which is
  tuning the total, not a mechanism. Concentrating the uplift does not limit the crest's
  height; an earlier analysis found margin ranges standing at half the height per uplift
  of interior orogens (short rivers to the coast), for which no mechanism exists.
- **Measured by.** `python -m benchmarks.planet.scorecard`, gate R11; the height by the
  coastal-range measure of the high-ground notes.
- **Reopens when.** A mechanism for coastal crest height or for the crest's place exists.
  The 3.2M builds of relief v62 have read the gate (main just below its band).

### 3.8 The far sea at 200–3,000 m

- **What it is.** FS1, the share of the far sea (more than 200 km past the shelf edge)
  that is 200 to 3,000 m deep: 6.42 % on main and 6.02 % on seed 1337 on the relief v68
  3.2M builds, against a band of 7.48–11.20 % and Earth's 8.53 %.
- **On the builds.** The build's figure is below the recombined floor's (7.120 % on
  main, with the far sea 277.13 against 265.06 M km²) by the volcanism stage's islands
  (their coast takes shallow floor around them out of the far sea). On the 800k builds
  it reads 8.004 and 7.363 %, 1.3 to 1.6 points higher than at 3.2M; they are not
  comparable with the bands, and why FS1 depends on the mesh was not determined.
- **On a map.** Fewer shallow seas far from the coast than Earth has: the deep ocean
  carries its banks, tracks and fragments, but little of the marginal-sea and
  submerged-continent kind (inferred from the figures below; not looked at on a map).
- **Why** (measured). Of Earth's 8.53 %, 2.44 points come from far sea without an
  oceanic age (3.9 % of Earth's far sea, 62.5 % of it at 200 to 3,000 m): submerged
  continental slivers and marginal seas. Earth's far sea that has an age gives 6.34 %. The
  planet's floor, provinces included, gives 6.42 and 6.02 %: it carries what Earth's aged
  ocean floor carries. At Earth's age mix the planet would give 6.64 and 6.49 %, so the
  age mix is worth only 0.2 and 0.5 points. By band, the planet's floor at 5 to 20 Myr
  has less at 200 to 3,000 m than Earth's (10 to 20 Myr: 3.7 and 2.2 % against Earth's
  6.1 %), and floor older than 120 Myr is scarce on the planet. So the shortfall is
  neither the depth law nor the age mix; it is the share Earth carries on submerged
  continental crust and marginal seas far from the coast (inferred from the three
  figures). It is not the drawn coast's: on Earth's own coastline the generator's FS1 is
  5.85 to 7.31 % over eight floors, under the band on every one
  ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md#the-generator-on-earths-coastline-a-direct-test-of-s1)).
- **Tried.** The sea floor's provinces, each recombined on the kept ground: hotspot
  tracks (FS1 3.723 to 4.630 %), continental fragments (4.630 to 6.330 %) and island
  arcs (6.330 to 6.963 %); then the refit of the depth for age and of the long wave
  (6.963 to 7.120 % on the recombined floor, mostly the young floor: 0 to 10 Myr). Over 20
  sea seeds the refit moves FS1's minimum / median / maximum from 5.99 / 6.85 / 7.45 to
  6.50 / 7.40 / 8.03 %. No term for submerged continental crust beyond the fragments
  was added ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).
- **Reopens when.** Shelf seas far from the coast are authored or drawn, or a province
  for submerged continental crust beyond today's fragments is built.

### 3.9 The margin's depth just past the shelf edge on seed 1337

- **What it is.** FS4 and FS5, the median depths 0–25 km and 25–50 km past the shelf
  edge, on seed 1337 of the relief v68 3.2M builds: 534.3 m against a band of 343–521 m
  and 1,730 m against 1,067–1,708 m, so 13 and 21 m too deep. The main seed passes both
  (508.5 and 1,700 m, FS5 8.5 m inside its deep edge).
- **On the builds.** Seed 1337's v62 build read 536.9 and 1,788 m; the main seed's
  1,782 m for FS5 on v62 was outside its band and is inside on v68. The 800k builds are
  not comparable with the bands (their FS4 and FS5: 405.7 and 1,085 m on main, 427.4 and
  1,167 m on seed 1337).
- **On a map.** Not looked at. The figures say the floor just past the shelf edge lies a
  little deeper than Earth's at the same distance, on seed 1337 only.
- **Why.** Not determined for seed 1337. On the main seed the same floor before the
  volcanism stage reads 458 and 1,422 m, well inside both bands, and the build 508.5 and
  1,700 m: the deeper medians come with the volcanism stage, whose islands are coast with
  steep flanks, so floor just past their shelf edge is deep (inferred from the two
  readings; not separated by island and mainland margins). Seed 1337 has more volcanic
  island nodes than main (1,767 against 1,472).
- **Tried.** Nothing for these two medians. Against the v62 builds, FS5 and FS6 on main
  and FS6 on seed 1337 came into their bands with the provinces and the refit (relief v63
  to v68, which also changed the volcanic islands); no term was added for the margins or
  for the islands' flanks.
- **Reopens when.** The volcanic islands' flanks are taken up (an apron or shelf about an
  island), or the margins (the active margins' open item in
  [TODO](../../TODO.md)).

### 3.10 Steep slopes and rough land on the 225k screen

- **What it is.** R5, the steepest tenth of slopes on all land (p90), and R7, the share
  of land with at least 500 m of relief within 50 km, on Earth's land at 225,000 nodes:
  the screen on which a relief change is first scored, over eight grounds (forcing and
  highland seeds 20261006 and 1337, each plus 0 to 3). Relief v69 (collision highlands,
  [ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)) moves both out of their bands there. Both pass on
  the fine meshes and are gates that pass on the drawn world (section 2).
- **Figures** (planet's own ice convention; median (min–max) [inside of 8]; bands are
  Earth's on the same mesh):

  | | Band | v69 | Without highlands (control) |
  |---|---|---|---|
  | R5, Earth's land 225k | 0.00708–0.0114 | 0.0117 (0.0101–0.0137) [2] | 0.00999 (0.00899–0.0109) [8] |
  | R7, Earth's land 225k | 16.1–27.7 % | 32.5 (29.2–36.7) [0] | 28.5 (23.6–31.7) [3] |
  | R5, Earth's land 3.6M, 20261006+1 / 1337+3 | 0.0154–0.0274 | 0.0271 / 0.0246 | 0.0211 / 0.0207 |
  | R7, Earth's land 3.6M, 20261006+1 / 1337+3 | 25.4–44.3 % | 41.1 / 39.9 | 36.7 / 34.8 |
  | R5, drawn world 3.2M, 20261006 / 1337 | 0.0154–0.0274 | 0.0258 / 0.0269 | 0.0214 / 0.0220 (v68) |
  | R7, drawn world 3.2M, 20261006 / 1337 | 25.4–44.3 % | 41.6 / 43.3 | 38.1 / 38.0 (v68) |

- **On a map.** The highlands are broad high ground cut by deep valleys: more land
  stands steep and rough than before, on every mesh. Not looked at separately on the
  225k grounds.
- **Why.** The highlands add relief where they stand (on the fine meshes almost none of
  a high core has relief under 1 km in 50 km windows). On the 225k mesh that takes both
  figures past the top of Earth's band; at 3.6M and on the drawn world at 3.2M they stay
  inside, R5 near its ceiling (0.0271 against 0.0274 on Earth's ground 20261006+1). Why
  the coarse mesh reads higher against its band was not separated.
- **Why accepted.** The fine mesh is the product's; 225k is a screen for choosing
  changes, not a gate. A screen miss that the fine mesh does not repeat is recorded, not
  fixed.
- **Tried.** Nothing for these two figures. A lift in proportion to the highland's
  target (the remedy for highlands that stall under their targets, ADR-0191 open points)
  would change both and is not tried.
- **Measured by.** In `artifacts/research-notes/geography-2026-12-10/`:
  `g2b_earth.py batch 225000`, `batch 3600000` and `analyse` (tables in
  `g2b-tables.md`), and `g2c_analyse.sh` on the drawn world's builds (`g2c-tables.md`);
  the commands are in ADR-0191, "How to regather the data".
- **Reopens when.** R5 or R7 leaves its band at 3.2M or 3.6M.

### 3.11 Broad high ground lower with the highlands

- **What it is.** R9, land 1 to 2 km high with relief under 1 km within 50 km. It is a
  gate and passes on both seeds of the drawn world, but relief v69 (collision
  highlands, [ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)) lowers it wherever it adds highlands.
- **Figures.** Earth's land at 3.6M, ground 20261006+1: 7.95 → 6.88 % (band
  4.81–9.83). Drawn world at 3.2M, seed 20261006: 9.79 → 7.81 %, inside. Earth's land
  at 225k: median 8.24 under its floor of 8.34 (band 8.34–14.3), inside on 3 of 8
  grounds against 5 of 8 without highlands (median 9.67). Seed 1337 of the drawn world
  rises (3.40 → 4.85 %, into its band) and so does Earth's ground 1337+3 (2.53 → 4.29 %,
  still under; [3.12](#312-one-fine-earth-ground-short-of-upland)).
- **On a map.** Part of the land that stood as smooth upland at 1 to 2 km is inside a
  highland's footprint, higher and cut by valleys.
- **Why.** The highland stands on the overriding plate, which carries the smaller
  highlands. With the down-going plate allowed as before, two 225k grounds gave R9 of
  8.96 and 8.38 against 8.21 and 7.49 with the side rule.
- **Why accepted.** The side rule is kept. Loosening it (the down-going plate taking the
  highland where the overriding plate's land is under half of its own, instead of a
  quarter) raises the median core area over 28 forcing seeds only from 3.33 to 3.83 % of
  land, while the share of highland weight on the down-going plate rises from 0.03 to
  0.14 (`g2c-tables.md`): the down-going plate is where the foreland basin belongs.
  R9 stays inside its band on Earth's ground 20261006+1 and on both seeds of the drawn
  world.
- **Measured by.** As in [3.10](#310-steep-slopes-and-rough-land-on-the-225k-screen);
  the side rule's screen is `g2c_screen.py` (one minute, forcing only).
- **Reopens when.** R9 leaves its band at 3.2M or 3.6M, or the highlands' placement
  changes (the strips work, the near-zero closing in ADR-0191's open points).

### 3.12 One fine Earth ground short of upland

- **What it is.** On Earth's land at 3.6M, ground 1337+3 stays under two bands with
  relief v69 ([ADR-0191](../adr/0191-collision-highlands-rise-behind-long-collisions.md)): land above 1 km, R2, 14.2 % against a
  floor of 15.5 (9.41 without highlands), and broad high ground, R9, 4.29 % against
  4.81 (2.53). Its other high-ground gates enter their bands (land above 1.5 km 6.71,
  above 2 km 3.92, M6 2.23 against a floor of 2.22). Ground 20261006+1 passes all of them.
- **Why** (`T5-why-1337-3.md` in
  `artifacts/research-notes/geography-2026-12-10/`, measured on the trial form of the
  change).
  - **The swell loses height on the fine mesh.** From 225k to 3.6M the swell land's mean
    falls 98 m on 1337+3 against 31 m on 20261006+1, and its share above 1 km from 40.1
    to 30.9 % against 47.1 to 44.9 %. 1337+3's swell lies in the interiors of Africa
    (drop 173 m) and South America (143 m). The drop grows with height and distance
    inland, not with rain. Against 20261006+1 the swell gives 3.22 of 1337+3's gap of
    6.30 points in R2 and 3.05 of 3.20 in R9. Part of R9's fall is the measure (Earth's
    own R9 falls by a factor of 0.68 between the meshes, the swell's on 1337+3 by 0.63).
    The process is unknown.
  - **A seed poor in highlands.** On forcing alone over 28 seeds 1337+3 has the second
    lowest core area (1.81 % of scored land; median 3.44).
  - **Its mature highland under its own ice.** With v69 at 3.6M it lies at 62.7° N,
    98.8 % under the ground's own ice, which every gate leaves out. On the trial form
    the ice-covered core lay at 66.5° N (84 % under ice); raising it to its target with
    its ice taken off brought M6 into its band (2.27) but left R2 (13.9) and R9 (4.30)
    under theirs, so the swell, not the ice, holds those two down.
- **Why accepted.** One of two fine grounds, and the drawn world passes R2 and R9 on both
  seeds (20.3 and 17.8 %, 7.81 and 4.85 %). The swell's fall is a TODO item of its own.
- **Not tried.** Making the longest qualifying stretch always mature narrows the tail of
  highland-poor seeds (seeds under 1 % of mature warm core from 7 of 28 to 2) on forcing
  alone; no erosion run.
- **Measured by.** `g2b_earth.py batch 3600000` and `analyse` (two grounds, 6.4 GiB,
  about 18 minutes); the swell by `t5_swell.py`.
- **Reopens when.** The swell's fall on the fine mesh is explained
  ([TODO](../../TODO.md)), or R2 or R9 leaves its band on the drawn world at 3.2M.

## 4. Blocked checks

| Check | What it would measure | What unblocks it |
|---|---|---|
| **Temperature** | Half-year land temperature, RMS over land at 10–55° below 2.5 km: 3.45 °C in summer and 3.72 °C in winter today, proposed bound 4 °C each (not derived from Köppen; a proposal for the owner) | The NCEP/NCAR 2 m air temperature source is not recorded. The reports name the file (`air.2m.mon.ltm.1991-2020.nc`, 964 KB, NOAA PSL) and delete the download, but not the address or a hash. Record the address, size, licence and hash, rebuild `east-coasts/obs-t2m-225000.npz` from it, and settle how the file is read (h5py came from outside the project). Without it the score returns nothing. |
| **Mountain ice** | Ice per area of land equatorward of 55° on Earth's relief; Earth's glaciers hold 0.12 m (93 m thick) | The planet's climate must be run on Earth's 3.6M mesh under climate v14. The cached run (`mountain-ice/earth-climate-earth-3600000.npz`) is from an old climate. The Randolph Glacier Inventory 6.0 and the Farinotti et al. (2019) volumes need their addresses and hashes recorded. Then the owner sets the class and bound. |

Mountain ice today: [ADR-0142](../adr/0142-ice-melts-below-its-snowline-as-fast-as-earths-glaciers.md)
made ablation three times steeper. On Earth's relief the planet's rules then held 0.38 m
of ice per area of land, 435 m thick, on 0.087 % of land (the climate of that time,
v10). Status says about three times Earth's volume. Ice fills each 12 km cell as a slab
on gentle slopes, where Earth's glaciers fill steep valleys, and a hard-rock massif keeps
an ice cap ([report](../research/climate-and-water/2026-11-13-mountain-ice.md#what-remains)). Not tried:
glaciers below the mesh spacing ([TODO](../../TODO.md)). The figures above are stale; the
scripts are `mountain-ice/earth_glaciers.py`, `earth_ice.py` and `planet_share.py`.

## 5. Authored geography: limits accepted by design

Sea areas (ADR-0182), river courses (ADR-0183), lakes (ADR-0184) and ranges
(ADR-0185) are built. The designs are in the ignored
`artifacts/research-notes/designs-2026-11-24/` (`structures/design-v3.md`,
`structures/recipe-v3.md`, `seafloor/design-v3.md`, `seafloor/recipe-v3-sea.md` and the
three reviews in `authoring-review/`). Plan step 1 builds them, and their ADRs land with
the packages. Everything here is a limit of the design, to be written into the editor's
messages and the guide when built.

**Lakes**
- Only the outline is drawn, neither the level nor the depth. The level is the spill
  height of the drawn basin, which erosion sets. A trial showed a held level cannot be honoured
  without raising rims.
- "Always full" (labelled fantastic in the editor) holds the lake at spill level
  whatever the climate supplies. It creates water the climate does not supply.
- No raised rims or dams. A dam would be a new option if the owner wants it later.
- Lakes are built since [ADR-0184](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md) and drawn in the Geology step, which
  checks them as a build does and marks a lake the chosen size would skip, and a
  river ending in it as not enforced.
  - The marks are estimates from the outline's area; the build counts mesh nodes,
    which can differ by a node or two at the limit.
  - The tool was inspected in the running app at one window size, on four-shores.
- A drawn river through a lake is held while the planet erodes as one descending line
  through it, and the bed is cut below the rim where the river leaves it
  ([ADR-0184 revision](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md#revision-2026-11-25-a-lake-on-a-long-river)):
  four-shores Glassmere on Ironflow holds 94,773 km² (50,000 nodes) and 110,206 km²
  (200,000) inside its outline and none outside; Ironflow is followed 100 %. Not run
  with two rivers into one lake.
- A lake that a drawn river ends in and no drawn river leaves drains by a course the
  planet picks: the shortest route to the sea or onto a drawn river that reaches it
  ([ADR-0184, second revision](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md#revision-2026-11-25-a-lake-a-river-ends-in-drains-by-a-course-the-planet-picks)).
  Ironflow ended in Glassmere holds no water outside its outline and is followed 100 %
  at 50,000 and 200,000 nodes (before: 1,051,712 and 771,066 km² outside, 8 %).
  - The outlet is the shortest route, not the one the relief would choose, and the
    author does not control it except by drawing the river on through the lake.
  - It is not a drawn river: maps draw it by its discharge, like the planet's own
    rivers, and on the atlas it is hard to tell from the rivers around it.
  - A second river drawn into the lake is held only above it (ADR-0184, revision of
    2026-11-29): Eastfeed, which left Glassmere at 15 m (50,000 nodes) and at the
    land floor with no water (200,000), now leaves it at its level without Eastfeed
    (514.0 and 561.8 m) and is reported not honoured, with its source height, the
    lake's level and what to do ([measurements](../research/authoring/2026-11-25-drawn-lakes.md#a-second-river-into-a-lake)).
  - Maps, tiles and windows draw only the part of a river into a lake that the build
    held (`course_held_nodes`; ADR-0184, revision of 2026-12-01): Eastfeed's line has
    no drawn-course cell on the level-1 window (14 % of it before).
  - **Open, for the owner to decide:** an honoured second river's water wears the
    outlet down. Northfeed leaves Glassmere 25 m lower at 200,000 nodes (536.4 m
    against 561.8 m; 81.6 m before the revision), and no lower at 50,000. The lake's
    level is not authored, so this may simply be the world the recipe describes.
  - Not tried: a second river into a lake that a drawn river runs through; a river
    that starts above the lake and dips below it on a real build (pinned on a bare
    mesh only); 3.2M nodes.
  - A closed lake near the coast stands lower with its outlet: the tests' Rainmere at
    9.8 m instead of 65.1 m, covering 80 % of its outline instead of 70 %.
  - A route that joins a drawn river is tested on a bare mesh only; no build above
    200,000 nodes and none on Aethelara.
- Regional maps draw a drawn river up to its lake and from it
  ([ADR-0183 revision](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md), [ADR-0184 revision](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md),
  [measurements](../research/authoring/2026-11-25-drawn-lakes.md); tiles `planet-blended-tiles-v38`). On four-shores at
  50,000 and 200,000 nodes tiles hold Ironflow to one tile node from Glassmere and
  drain the lake into the river leaving it; the level-1 window's lake water reaches
  5–17 km up the river (before: 154–363 km) and its main exit lies 2–7 km from where
  the river leaves (before: 130–397 km).
  - Lake water may stand up to 2 level spacings up a drawn river (17 km measured).
  - The river leaves along the planet's snapped path, up to 35 km off the drawn line
    at 200,000 nodes, so the band turns aside and back within its first 100 km.
  - A window walls off only lakes a drawn river leaves, and only in the relief its
    waters are routed on; the drawn relief is unchanged.
  - At 50,000 nodes with the river through the lake, a small river runs along the
    southern shore in the valley the lake drained by before.
  - Planet rivers into planet lakes are untested for the same arm of lake water.
  - Measured on four-shores only; no window below level 1, none on Aethelara.
- A lake's picked outlet leaves it clear of the river it carries on, and tiles hold the
  ground about a lake a drawn river meets no lower than the lake
  ([ADR-0184](../adr/0184-drawn-lakes-are-cut-below-their-lowest-rim.md) and [ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md) revisions of 2026-11-26,
  [measurements](../research/authoring/2026-11-25-drawn-lakes.md#a-river-ending-in-a-small-lake-on-a-coarse-planet)).
  At 50,000 nodes Ironflow ending in Glassmere (8 lake nodes) now enters the lake in
  the tile and the window: half its water reaches the lake within 1 km (12 km before),
  and the lake's main exit lies 1.2 km from where the path leaves (8.4 km before).
  - A lake's outlet may still stand as a fall just past the floored ground: 120 m at
    50,000 nodes. The floor reaches only as far as the planet's lake cover, about one
    planet spacing past the outline.
  - A route that cannot keep clear of its river is reported as missing, not taken; the
    lake then has no outlet and its river stays a dead end. No four-shores build
    produced this; it is pinned on a bare mesh only.
  - Planets with a river ending in a drawn lake changed where the old route came
    within the separation of the river (both four-shores sizes).
- Not a defect: the build where Ironflow ends in Glassmere draws its belts as the other
  does (9,694 belt pixels against 8,993 at 200,000 nodes), but they do not stand out.
  Ending the river in the lake eroded a different planet over the region: 140 m
  higher, runoff 158 mm against 84 mm, tree cover 0.46 against 0.16, the lake at 568 m
  against 357 m. How a river is drawn changes the land and climate around it.
- A tile's stretch leaving a lake starts below the lowest node of that lake's water; three
  synthetic sites keep 1.00 of the course above and below the lake.
- A lake counts as honoured with water outside its outline up to a quarter of the
  outline's area (`OUTSIDE_SHARE`), a judged limit: floods measured 382–921 %, sound
  lakes 0. A lake with no bed (lowest rim at the 1 m land floor) is reported so, but no
  build has produced one; the warning is pinned on a bare mesh only.
- A climate-filled lake at the wet synthetic site stays closed, with 70–88 % of the
  outline under water at 50,000–200,000 nodes: open-water evaporation of about
  1,830 mm exceeds 360–560 mm of runoff. At the dry site it is a 2–4 % pan or empty,
  and the build warns.
- An always-full lake stands exactly at its lowest rim and may have no outflow (dry
  site).
- The outline and bed lower the land around: the rim by up to 275 m, land one to three
  mesh steps out by 27–98 m on average (synthetic, 50,000–200,000 nodes).
- A lake's water over its outline is measured by mesh-node areas: 91–109 % of the
  drawn area.
- A river into a lake has no level to stay above, so its last node may lie under the
  lake's level. The lake drains onto the course one or two nodes past the drawn
  outlet where the course runs along the shore.
- A coarse mesh that skips a lake the final mesh holds (so a river ending in it is not
  enforced there) is untested in a build. The size a skipped lake needs is an
  estimate: 8 × sphere area / outline area.
- Not run: builds with lakes above 200,000 nodes, and none on Aethelara.

**Ranges**
- Ranges are built since
  [ADR-0185](../adr/0185-drawn-ranges-replace-the-generated-uplift-under-them.md)
  ([measurements](../research/authoring/2026-11-26-drawn-ranges.md)). They are drawn in the Geology step,
  which shows the wandered crest and foot for the Generate step's seed and marks a
  range the chosen build size would carry.
  - The crest depends on the seed: changing the Generate step's seed bends a drawn
    range differently between the same points. After a seed change the crests stay
    as they were while a draft or a form edit is open, and are drawn anew on the
    next apply or when the step is shown again.
  - The foot of a wide range at a very sharp bend keeps the fold it encloses as part
    of the outline (checked on one 800 km range only).
  - Labels of neighbouring ranges overlap on the unzoomed map (placed at the first
    point, as rivers' are).
  - Not tried: a range drawn or dragged across the map's left/right edge.
  - The tool was inspected in the running app at one window size, on four-shores.
- The crest wanders between its drawn points (ADR-0185 revision of 2026-11-26): by up
  to 120 km × (leg / 1,000 km)^0.5, at most the range's width; legs under 200 km stay
  straight; the drawn points are held exactly. Every recipe with ranges builds a
  different planet than before the revision.
- **On the built code at 3.2M** (Aethelara with climate, the design's test range,
  wandering crest): stretches 0.9 % rms, summits and ends within 0.3 %, the pass 3 %
  high, 42 % added to the build (the four extra runs took 223 s on a 439 s build).
  The table below is from the design's trial code.
- On the synthetic world at 800,000 nodes without climate, with the wandering crest:
  the 650 km composite 4.9 % rms, summits and ends within 2 %, the pass 4 % low, and
  one stretch not reachable (2,134 m for a drawn 2,667 m, where a river draining
  6,147 km² crosses the crest); with the straight crest it stood 2.2 % rms with one
  summit 6 % high. A wandering crest can meet a river the straight line missed.
- **Limit:** a range drawn beside a plate belt has stretches held down by the belt's
  rivers crossing it (a 260 km ridge: 9–11 % rms at 800,000 nodes, ends up to 15 %
  low). The report names the river and says to move the line or draw a pass; nothing
  raises the stretch. Narrowness costs nothing measured (single ridges 3.05–3.6
  spacings wide: 0.9–1.1 % rms; the same 260 km ridge on open land 1.3 %).
- **Open, against the regional-agreement gate:** regional maps stand above the
  planet's crests. Read along each structure's top, level-1 windows stand 5–10 %
  above, over drawn ranges and plate belts alike (800,000 nodes; the drawn single
  ridge beside a plate belt 10 %, the others 5–8 %). A window is its tiles blended
  (within 0.7 %), and the excess belongs to the tiles, not to the drawn range.
  - The first reading, 4–5 % in a tile's core and 9–11 % towards its rim, did not
    hold: traced by distance from the tile centre on four tiles, the mean stays
    within 5 m of the planet and the crest within 2 % of the tile's fit target in
    every ring out to 1.4 supports, with no trend. Those figures compared different
    stretches of ridge
    ([trace](../research/authoring/2026-11-26-drawn-ranges.md#a-trace-by-distance-from-the-tile-centre)).
  - Known: 1–3 % is the smooth sampling of the planet that a tile starts from and is
    fitted to, which stands above the planet's triangles over high ground. The rest
    is likely finer crests on sharp ridges; not measured.
  - The tracing was paused on 2026-12-01 after its first run. Next: a tile centred
    on each site against the lattice tiles on the same ridge-top strip.
  - Level 3 follows level 2: 11 of 12 level-3 windows lie within 2 m on average and
    0.5 % at the crest of their level-2 window. One, over the single ridge, stands
    126 m above; not traced.
  - On a 200,000-node planet, too coarse for these ridges, windows over drawn ranges
    stood 9–19 % and, at level 2, 93–147 m above the planet.
  - On the 3.2M Aethelara build, read along each one's top on the planet, the drawn
    test range's windows stand 2 % and 5 % above the planet at levels 1 and 2, a
    plate belt's 1 % and 5 %: no difference. At level 3 the range's stand 8–9 % above
    and the belt's 4 % below, as each whole 15 km window stands 96–176 m higher or
    156 m lower than the planet. Any 15 km square of a level-2 window already stands
    90–210 m (one standard deviation) from the planet there, so the shift is level
    2's detail below the planet's spacing, not a level-3 defect; whether level 1
    carries it is not measured.
  - The 800,000-node figures are from the synthetic world, without climate.
- The foot's edge is drawn inward only, by up to 35 % of the foot, and varies over
  hundreds of kilometres: close up it is a wavy line, not spurs and embayments. Beside
  a parallel plate belt the land beyond the foot stands 245–290 m higher than without
  the range; nowhere measured is there a moat (0 to −7 m beside the composite).
- A province's target is met on the calibration mesh as before; with a range inside it
  the province stood 815 m (200,000 nodes) and 852 m (800,000) for a 740 m target,
  against 781 m and 812 m without the range.
- No foreland basin and no pass notch are built; a drawn lake inside a range's foot is
  allowed and built as any lake.
- A new planet setting (`range_calibration_runs`, default 4) is part of every build's
  identity, so tile caches made before it are not reused.
- A pass on a drawn range is reported, not guaranteed. At 3.2M after four correction runs
  a drawn pass stood 7 % high (15 % at 800k) in the design's runs, and 3 % high on the built code. A drawn pass may stand up to about a fifth
  above its height. Summits and ends are held within ±5 %, all stretches within 7 % rms.
- Crest accuracy costs build time. On Aethelara with climate at 3.2M:

  | Correction runs | Stretches rms | Summits | Build time |
  |---|---:|---|---|
  | none | | 35–60 % high; a pass up to 2.5 times its height | none added |
  | two | 5.8 % | within 1 %; the pass 11 % high | +32 % |
  | four (recommended) | 2.2 % | within 0.1 %; the pass 7 % high | +64 % (230 s added to 362 s) |

  Four runs are the default; the setting can be lowered for drafts.
- A range's vertices must be at least 100 km apart and its width at most 800 km. A range
  at least 300 km wide is a composite of a main ridge and flanking ranges; a narrower
  one is a single ridge.

**Size limits from the mesh** (the final mesh's spacing is `Δ`):

| Limit | Rule | 3.2M | 800k | 200k |
|---|---|---:|---:|---:|
| Range width, foot to foot | single ridge at least 3 Δ; composite (300 km and wider) at least 7.5 Δ | 36 km | 71 km | 143 km (composite 357 km) |
| River courses apart | at least 3 Δ | 36 km | 71 km | 143 km |
| Lake | at least 8 nodes | about 1,100 km² | 4,500 km² | 18,000 km² |

- A coarser build cannot draw what a finer one can. The limits are checked when a
  planet is built, not when something is drawn: a build too coarse for a structure
  carries a narrow range as its width-integrated uplift, does not enforce a river closer
  than three spacings to an earlier one, and skips a lake under eight nodes. Each is
  listed in the build's report with the size at which it would be honoured. The editor
  shows the limits in kilometres for the chosen build size as information. A recipe is
  refused only for what is invalid at any size.

**River courses**
- A river drawn against the natural drainage becomes a trunk river and cuts off the rivers
  it crosses. In the first design's 40k trial the three courses drained 4.11, 7.39 and
  1.77 million km² where the natural rivers at the same mouths drained 0.18, 3.69 and
  0.018. The build reports each course's drainage at its mouth; the river form in the Geology step warns of it. On the four-shores example at 200,000 nodes a river drawn across the continent's belt drained 19.3 million km² where the largest natural rivers drain 5–7, cut the highest ground on its path from 5,593 m to 805 m, and changed land height by 115 m on average over the planet ([drawn river courses](../research/authoring/2026-11-25-drawn-river-courses.md)).
- Rivers are built on the planet since [ADR-0183](../adr/0183-drawn-river-courses-are-held-as-the-lowest-line-of-their-valley.md); they are drawn and edited in the Geology step.
- A course is reported as honoured or not, with the reason, and the command line warns for each one that is not; the app lists the report and the warnings in the Generate step, one click back from Explore, whose summary counts the honoured rivers.
- A tributary whose own valley falls lower than its confluence cannot be honoured: its water runs back from the confluence into a lake. The build says so and suggests redrawing it to fall towards the confluence.
- Courses may come closer than three spacings only within six spacings of a confluence or the coast, so a tributary joining at under about 30° is not enforced.
- On land at the 1 m floor a course cannot lie below its neighbours, so routing there chooses among level nodes.
- The report does not compare a course with the natural catchment at its mouth; that needs a second build.
- A drawn river is not drawn where it lies under an ice sheet.
- When a tributary's water reaches the sea instead of its trunk, the report still says
  it "ends inland" (seen in the river tests' dipping tributary).
- The editor's marks for rivers a build size would not enforce are estimates from the
  drawn lines: the distance to the coast is measured from the drawn outline, not on
  the build's mesh, and a river that snaps to no land node of its own cannot be
  foreseen. On the four-shores example at 50,000 nodes the size the editor named
  matched the build's report in two trials; nothing wider was compared.
- The editor checks rivers against the drawn coast; a build checks them against the
  planet's world, where land that reaches a pole covers it. A river near polar water
  that the cover takes can pass the editor and differ in the build.
- Rivers are drawn along great-circle legs, but adding a point to a leg uses the
  straight line between its two points on the map, so on a long leg the click must
  fall near that straight line.
- While an opened recipe holds rivers the world refuses, every edit that changes
  rivers is refused until the refused river is fixed or deleted.
- At coarse build sizes a drawn river does not show on the atlas at full view (seen
  at 50,000 nodes).
- Changing the build size while a geology edit is being resolved is not tested. The
  limits are worked out on the interface thread and were tried with three rivers
  only, not with a recipe near the 128-river maximum.
- Where a course crosses a range it cuts a gorge. In the first design's trials the
  gorge ran up to 986 m (80k mesh) and 1,347 m (40k) below the lowest bank, like the
  Arun through the Himalaya. A course also cuts through a crater rim, a chasm wall or a
  hand-placed volcano it crosses.
- Regional maps hold drawn rivers since the ADR-0183 revision (2026-11-25). Measured on
  an 80,000-node synthetic parent at 5 km: tiles and level-1 windows keep 1.00 of a
  course across a rising belt, at a course head and on a low reach (without the rule:
  tiles 0.04 / 0.71 / 0.74, windows 0.75 / 0.66 / 0.76). Levels 2 and 3 are tested only
  on small synthetic levels (10 and 3 km on a 20,000-node parent), not at the real 1 km
  and 200 m.
- **Drawn rivers on tiles, against the regional-agreement gate**
  ([measurements](../research/authoring/2026-11-25-drawn-river-courses.md#a-course-beside-ground-that-drains-elsewhere)).
  Since `planet-blended-tiles-v40` a tile's course falls no faster than the planet's
  and stays above its exit, with its banks above it (ADR-0183 revisions of 2026-11-26
  and 2026-12-01). On the 3.2M Aethelara check (three drawn rivers of 2,145–2,456 km)
  the planet follows all three, level-1 windows draw each course along its whole
  length within one spacing, and every tile keeps 0.99 or more of its course. On the
  80,000-node synthetic parent every one of 35 tile crossings keeps 0.98 or more
  (0.33 at the worst before). A window's carve now falls with the cell size too: a
  level-3 window's course lay at the floor on 2,166 of 2,342 cells, on none now.
  Tried and not adopted: holding once per run instead of after every step (4 of 35
  crossings worse, one Aethelara tile at 0.02). Still open:
  - Tiles hold a closed lake on a volcano's flank at its level less the edifice (−269
    to −409 m for a lake at 176 m), with or without drawn rivers.
  - Tile courses stand a median 23–28 m below the planet's on the 80,000-node parent
    (a tributary 78 m).
  - On the 80,000-node parent the last 35–50 km of Course-2 and Course-3 before the
    sea lie at the floor, where the tile's refined coast grades the planet's last
    land node (24–35 m, 80 km from the sea) down.
  - A level-3 tile on a low reach keeps 0.28 of the course inside it (its level-3
    window 1.00), before and after; not examined.
  - Not rerun on the final code: the four 3.2M windows, the level-2 and level-3 tiles
    and the belt image. They were measured on the same rule before stretches leaving
    a lake were left unbounded; none of those places has such a stretch.
- **A tile's drawn course dips at its upstream entry on a low reach**
  ([report](../research/relief/2026-12-04-the-coastal-crest-in-the-product.md#7-what-the-full-suite-found-on-the-new-relief)).
  - **What it is.** Where a big river enters a tile on a low reach, the tile's drawn course
    is cut below the planet's course line and a monotone hold carries that level downstream.
    The promise of the earlier rule holds: a tile's course falls no faster than the planet's.
  - **On a map.** A tile's drawn river lies under the planet's course line where it
    enters, and the level it was cut to holds for about 200 km on.
  - **Figures** (the river tests' synthetic world). Largest gap 65.9 m, median 25.1 m, on
    relief v61's parent; 56.7 m (median 15.8 m) on relief v60's; 39 m (median 20 m) when
    the 60 m bound was set. Over the reach the tile falls 137 m against the planet's 148 m
    (142 against 149 before).
  - **Cause** (belt course's tile, relief v61's parent). The course starts 10 to 30 m under
    the planet's line (a channel cut of 10 to 11 m, and a smooth sample flat at 178.8 m over
    nodes 0 to 8). The tile's erosion cuts the entering big river's stretch from about 168 m
    to 87 m at node 10, grading it to the lowest starting level downstream; the closure
    lifts it to 106 m and the hold, which only lets a course descend, carries it about
    200 km on. The low start downstream (nodes 46 to 58: 79.7 m against a line of 114.7 m)
    is the smooth (Clough-Tocher) sample of a basin plain, clipped to its triangle's low
    corner; the linear sample gives 114 m.
  - **Tried** ([T45](../decisions/regional-maps.md#t45---a-floor-at-the-planets-course-line-in-a-tiles-erosion)).
    A floor at the planet's course line in the tile's erosion: gap 35.2 m (median 13.1 m),
    but the level-2 window keeps 0.608 of the course (its inner course is a filled flat for
    about 80 km, 350.6 m without the floor and 361.8 m with it; raised it spills sideways at
    372 m) and a tributary's last node stands 0.06 m above its trunk where a test asks
    0.5 m. Not adopted.
  - **Why accepted.** The defect is on a synthetic test world, breaks no invariant, and the
    owner's world has no drawn rivers.
  - **Measured by.** `test_a_tile_course_enters_a_low_reach_within_60_m_of_the_planet` in
    `tests/test_planet_rivers.py`, an expected failure (`xfail(strict=True)`; its bound
    stays 60 m); the rest of the old test stays strict.
  - **Reopens when.** The window's inner course and its mouth level are reworked, then the
    floor at the course line is tried again. The expected failure fails the suite the day
    the bound is met, which is the signal to remove its mark and this entry.
- On regional maps a drawn river follows its drawn great-circle legs closely, so long
  straight reaches and sharp corners at the drawn points show, with only small
  meanders. A very large drawn river's belt is drawn as a uniform wide band. In the
  four-shores Quick build the gorge across the belt is hard to see in the region and
  province shading, although the planet reports it up to 1,034 m below its banks.
- A parent lake on a course is tested only with a lake put on the course by hand in a
  test and with drawn lakes at three synthetic sites (see Lakes). A course
  that meets a closed lake inside a tile ends there.
- A window's carve can leave cells below the cell where a course leaves; routing fills
  them into a level reach, and how high that fill stands was not measured. The carve
  beside lake outflows and drawn hollows was run only on courses without lakes.
- A window holds no exit level where a course leaves across its routing rim; tiles
  hold the last node 0.5 m above the rim node they leave by.
- Levels trace the planet's own course lines at their nodes carried into the planet's
  relief, not the stretches of the level above; agreement between levels is measured
  only through each level following the planet's course within two of its spacings.
- A walk that comes back over its own stretch restarts the stretch there; no test
  exercises that case.
- A saved build makes regional maps that are not bit-identical to the same planet in
  memory, with or without rivers (the build stores some fields as 32-bit floats: the
  surface differs by about 0.0001 m, coast distance by about 0.12 m); the course
  stretches are identical.

**Sea** (profiles are built since [ADR-0182](../adr/0182-the-sea-floor-takes-authored-profiles.md); they are edited in the Geology step)
- The editor checks sea parts against the drawn coast; a build checks them against the
  planet's world, where land that reaches a pole covers it. A sea part lying only over
  polar water that the cover takes passes the editor and is refused by the build.
- The sea-floor preview runs the sea floor alone on 200,000 nodes: no erosion, rivers
  or delta shelves. A small area that a fine build resolves may be reported as not
  resolved there, and the floor differs in detail from a build's. It was timed only on
  the four-shores example (about 2 s).
- There is no helper that outlines a sea behind narrow openings; sea areas are drawn
  by hand.
- Selecting the ocean default does not highlight its water on the map.
- Where two sea areas meet, the narrower transition sets how fast the floor changes,
  because each area blends over its own width and the weights are normalised. A deep
  basin with an 800 km transition drawn inside the default ocean's 200 km changes over
  little more than 200 km.
- A sea area's outline also claims the land it covers, with the province's land
  profile. Draw sea areas over water.
- On a coarse mesh a short transition is about one mesh spacing, so an area's edge is
  nearly a step: at 50,000 nodes a shelf sea with a 100 km transition shows as a
  sharp-edged patch.
- The settings' default depths and reliefs are Earth examples, not fits; the sea
  realism package checks them.
- A depth target is met within 1 m on the normal measure. A small area measured by
  the fallback may miss it, and an area under five nodes is reported as not resolved
  at that mesh. The build's metrics say which.
- The trench factor of a setting is tested only indirectly; the fracture-zone factor
  is tested exactly.
- Ridges and trenches cannot be drawn at sea. Later, they could be line intents that shape
  depth and age only, never plates.
- The sea's total share at 200–3,000 m stays below Earth's by about 2.7 points because
  Aethelara has less coastline than Earth. That is authored, so the gates score the sea
  more than 200 km past the shelf edge (section 2).
- Sea realism is built as relief v57
  ([ADR-0186](../adr/0186-the-sea-floor-follows-earths-depth-by-age.md)) from the design
  (`seafloor/design-v4.md`). Earth's depth by plate age
  (Seton et al. 2020 ages on the Earth mesh; the grid was fetched for the experiment and
  deleted) shows the planet's floor too deep for its age, not wrongly placed: Earth levels
  off at 5.0–5.1 km past 80 Myr, the planet's curve ran on to 5.4–5.6 km. The design refits
  the depth-for-age curve and a spread about it, the upper slope, plateaus on 1 % of the
  sea, and basins behind island arcs and narrow openings. Scored on the saved floors of
  both v56 builds, every sea gate then passes. Built at 800,000 nodes, the main seed fails
  only FS5 (995 m) and seed 1337 only FS5 and FS6 (934 and 1,787 m): near-margin medians,
  which lie 350–400 m shallower at that mesh than at 3.2M, as on v56. No 3.2M build of
  v57 exists, so the gates are not yet confirmed where they are judged.
- Two things the sea design leaves as they are, to be entered in section 3 once 3.2M
  builds confirm them:
  - On the oldest floor (140–160 Myr, 1.4 % of the main seed's far sea and 2.6 % of seed
    1337's) the depth by age misses its tolerance in one band: the main seed's median is
    325 m shallower than Earth's against a tolerance of 300 m (353 m on the 800,000-node
    build).
  - Sea deeper than 6 km would cover 0.99 % (main) and 1.74 % (1337) of the sea against
    Earth's 0.9 % (1.00 and 1.49 % on the 800,000-node builds). A symmetric spread gave
    3.3–4.0 %; halving its deep side is the compromise.
  - On the ridge frame of relief v64 (one pair for both flanks of a ridge) the depth by
    age at 120 to 140 Myr stood 308 m deeper than Earth's against a tolerance of 300 m
    (241 m before), and its 10th percentile at 90 to 100 Myr 441 m shallower (283 m
    before). With the hotspot tracks of relief v65 the worst median miss is 195 m (inside
    the tolerance) and the 10th percentile at 90 to 100 Myr stands 569 m shallower than
    Earth's (Earth 4,010 m), on the main seed's recombined 3.2M floor. The depth law was
    fitted on the defective frame's ages; its refit is package 4's
    ([report](../research/sea-and-coast/2026-12-04-one-ridge-pair-for-both-flanks.md),
    [report](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md)). With the
    continental fragments of relief v66 the worst 10th-percentile miss is 1,072 m, and
    570 m without the fragments' nodes (median 195 m and 201 m); the fragments raise the
    10th percentile of 80 to 120 Myr floor by up to 500 m. Earth's depth by age holds no
    fragment, so the comparison without their nodes is the like one (an inference)
    ([report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md)). With the
    island arcs of relief v67 the worst 10th-percentile miss is 1,136 m and the worst median
    miss 160 m (fragments' nodes included, as before)
    ([report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md)). With the refit of
    relief v68 the worst misses p10 / p50 / p90 are 947 / 93 / 377 m and the mean signed
    miss of the median over the age bands is +2 m (it was +74 m); the bands older than 70
    Myr stay up to 93 m off, not the 60 m aimed at, because the provinces lift the median
    unevenly ([report](../research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md)).
  - The hotspot tracks' chain crest (1.81 km, a little under Emperor's 1.9 km) and moat
    (0.162 km, over Emperor's 0.13 km) stand a little outside Earth's single figures;
    left as they are, as Earth's figures there have no range
    ([report](../research/sea-and-coast/2026-12-04-hotspot-tracks-on-the-sea-floor.md#the-fit-against-earth)).
  - Two meshes share about three quarters of the continental fragments (78 of 101
    between 40k and 160k nodes over six seeds, up to 206 km apart): the gates that place
    them (the stand-off from land, the coast's reach, an earlier fragment's faded edge)
    are read to a node's spacing
    ([report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md#2-two-meshes)).
  - The largest continental fragment is 1.4 times Earth's largest on the own seed (3.45 M
    km² with weight over 0.5 against 2.49 M km²); the seeds' median is 2.37 M km²
    ([report](../research/sea-and-coast/2026-12-04-continental-fragments-on-the-sea-floor.md#outcome)).
  - The share of the far sea within 500 km of an ocean-ocean trench that stands at 200 to
    3,000 m is 9.2 % on the own seed after the island arcs (9.06 / 9.47 / 9.80 % over 20
    seeds) against Earth's 8.2 %, and the arcs add 0.63 points of FS1 (0.57 / 0.64 / 0.68
    over 21 seeds) against Earth's 0.56: a little over Earth's
    ([report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md#2-the-frontal-arcs-top)).
  - The frontal arc's flank lifts its trench's axis: by 30 m at the median, 667 m at the
    99th percentile and at most 1,023 m on the own seed (283 axis nodes by more than 100
    m)
    ([report](../research/sea-and-coast/2026-12-05-island-arcs-on-the-sea-floor.md#evidence-on-the-kept-32m-ground)).

## 6. Research items recorded, not gated

One line each; none has a gate, and each is picked up when it matters.

- **Rift flanks.** One rate for all rifts puts the main seed's rifts at the high end of
  Earth's (shoulder 974 m, second only to Ethiopia's), and the lower flank stands
  0.20–0.30 of the higher against 0.39. A rate that follows the opening speed is not
  tried ([rift flanks](../research/relief/2026-11-18-rift-flanks.md#what-remains)).
- **Few minor belts on the main seed:** a mean strength of 0.12 % of its land against
  0.61 % on seed 1337, because the regional gate of
  [ADR-0147](../adr/0147-plains-rise-inland-and-ranges-cluster.md) leaves most of its land
  without them
  ([old ranges](../research/relief/2026-11-18-old-ranges-low-and-broad.md#what-remains)).
- **Shear in the closing rate.** The rate at a plate boundary is taken across mesh edges
  at any angle, so shear leaks into it. Blending over 100 km hides the noise; a rate
  across the boundary's own normal would not need it
  ([ranges as open arcs](../research/relief/2026-11-18-ranges-as-open-arcs.md#what-remains)).
- **Sediment deposition with flexure.** A per-node deposition term was rejected; a
  conserving scheme with flexure is needed before alluvial plains can be revisited
  ([report](../research/relief/2026-10-08-orogens-glaciers-and-speed.md)). It also bears on
  section 3.3.
- **Missing climate outputs:** monthly values, basins below sea level and an energy-balance
  check ([TODO](../../TODO.md)); ice shelves and seasonal sea ice; small mountain
  glaciers below the mesh spacing ([ice sheets](../research/climate-and-water/2026-10-13-ice-sheets.md)).
  The plan waits until a map or the living world needs them.
- **Limits in [status](../status.md) with no gate:** no moving continents, no
  below-sea-level land basins, annual means only and no ocean model, summer temperatures
  that do not depend on rain, mountain ice drawn as snow, maps at other cell sizes that
  differ as their resolution does, region maps of the fastest ranges drawing 0.6 of the
  relief Earth's fast basins have about a 5 km mesh, slow ice-sheet flow
  ([TODO](../../TODO.md)), and orographic rain that overshoots round isolated high
  volcanoes. Minor-belt strength, rift sections, largest discharge, Köppen shares and
  land wetter than 5 m a year are informational in the scorecard design.
- **Thin high ground and grain** (reported measures, not gates). The length of thin
  regions above 1.5 km (elongation over 15) per 10 M km² of land, L2b, is 2,000 and
  2,226 km on the drawn world at 3.2M with relief v69 (v68: 3,510 and 2,933) against
  Earth's 476; the grain's coherence at 100 km, R4, is 0.227 and 0.224 (unchanged)
  against Earth's 0.327. They are the owner's two tells in a blind quiz between Earth
  and the planet, and the next two packages of the geography track (strips and grain);
  `g2c_strips.py` and `g2c-tables.md` in `artifacts/research-notes/geography-2026-12-10/`,
  the measures in `T2-eye-tells.md` there.
- **Province tiles' valleys.** Overlapping province tiles draw different valleys where
  their drainage networks differ, 13–34 m RMS below the parent's scale and up to 600 m at
  a point ([report](../research/regional-maps/2026-11-10-tile-calibration-miss.md)). The scorecard
  design gates the spread of shared tiles (median under 40 m, p90 under 150 m) and
  accepts for now the RMS below half the parent spacing, with a bound of 40 m, on the
  same terms as the items of section 3. On the steepest ground of a v56 planet (four
  summit pairs) the raw tiles differ by 19–100 m RMS, above that bound. That is
  accepted there: finished windows of the same ground agree within 1.1 m RMS, and no
  level reads a single tile without the blend
  ([section 2](#agreement-of-regional-maps)). The 40 m bound stands for other ground
  (11 m on the lowland pair measured with them).

## 7. Engineering left as it is

These are not misses in the planet. They are known costs, kept on purpose.

- **Six private copies of `smoothstep`** in the planet modules, kept until the tidy step
  of the plan merges them ([TODO](../../TODO.md)).
- **About 400 tuned module constants and unnamed seed offsets** in the planet pipeline.
  Naming or moving them would change every output, so they stay.
- **Drawing the planet's maps at 4,096 px holds about 3.7 GiB,** so even a 50,000-node
  build peaks near 5 GiB (measured for the memory check,
  [`build_memory.py`](../../src/map_maker/terrain/application/build_memory.py)).
  Nothing has been tried to lower it.
- **The memory check covers planet and regional builds only.** Saving 4,096 px maps
  from a planet already made is not checked, and the regional estimate is measured
  only for level 1 on planets up to 800,000 nodes with up to four processes.
- **Interface rough edges in the Geology step,** seen in screenshots at this machine's
  display scaling: the Undo button's label is clipped, a draft keeps the title "New
  province" after it is named, the draft's label can run into a neighbour's, and the
  list needs scrolling to reach its last rows at the default window height. A river's
  label on the map is cut where it reaches the map's edge, and the Geology legend
  fills four lines.
- **Long orchestration functions:** `generate_base` (209 lines),
  `procedural_forcing` (146) and `enrich` (207).
- **Window relief and waters** live in `adapters/planet_region.py`, meander geometry in
  `adapters/planet_natural.py`, and four render adapters import `MapViewport` from the
  interface. All three are planned in the tidy step (plan step 2).
- **Long rows of [status](../status.md), the five-step update checklist of the
  [plan](README.md#keep-this-plan-current) and the hand-kept file inventory**
  stay until they are agreed with the living-world track.
- **Dated reports and superseded ADRs** keep links that point at removed guides. They
  are records and are not rewritten.
- **The [decision catalog](../decisions/README.md) and the
  [method register](../decisions/README.md)** keep the retired
  generator's rows.
- **Regional figures that still date from planets of v31 to v52** (section 2). They are
  refreshed with the scorecard.
