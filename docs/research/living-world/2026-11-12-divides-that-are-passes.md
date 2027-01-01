# Divides that are passes: a watershed is a barrier only where it is a pass — 2026-11-12

Follows [strongholds below the pass](2026-11-12-strongholds-below-the-pass.md),
which found that three strongholds "behind a divide" in five stand at no pass,
because the history counts any divide as a barrier from 17 m of relief. The
owner chose to re-run the history with a divide counted as a barrier only
where it is a pass. Catalog entry: D35 in the
[decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Which measure of the planet mesh tells a pass from a gentle watershed?
2. What becomes of the history when only such divides are barriers?
3. Do the strongholds that stay behind a divide stand at passes on local
   ground?
4. Must the stronghold's town and the raids move to the valley below the pass?

## Answer in short

- **The mesh already has the measure.** The hours a divide's link adds to a
  march (0.3 hours a metre of relief about its two ends) tell a pass from a
  gentle watershed better than ten other measures. From 70 hours, which is
  233 m of relief, 21 of the 22 sampled passes stay and 7 of the 34 gentle
  watersheds.
- **Strongholds behind a divide fall from 38 % of all to 17 %** (37 % to 15 %
  in the other world). A way that loses its divide is defended in the
  kingdom's first town on it, 22 km away at the median.
- **The rest of the history does not move.** Raids, towns and courts are the
  same to a few tenths of a percent.
- **Strongholds hold a little less often**: 53 and 55 % of those a raid came
  to, against 57 and 59 %. Towns plundered in a century rise from 4.2 and
  4.3 % to 4.4 % (Earth 4.8 %).
- **Two strongholds behind a divide in three now stand at a pass** (44 of 64
  read on province maps), against two in five before. On strongholds the test
  was not fitted on it does worse: 23 of 37, against 21 of 28.
- **The rest are nearly passes**: 17 of the 20 fall 50 to 100 m within 5 km on
  their lesser side, where a pass needs 100 m.
- **A stricter threshold drops passes faster than gentle watersheds.** From
  100 hours nine in ten are passes, but two passes in five are lost.
- **The town and the raids need not move.** The valley point lies 8.6 km from
  the mesh's place, in its cell or the next, and the stronghold's town is
  within 15 km of it at 29 of 33.

## Method

**The test on the mesh.** The first sample of the last report: 60 strongholds
behind a divide in the year 3000, the watershed found on a province map at 56,
a pass at 22 (100 m or more to fall within 5 km on both sides). Eleven
measures of the mesh at the divide's link were set against that: the hours
the link adds, the relief about each end (highest neighbour less lowest), the
steepest gradient, the height, and the fall one, two and three links down the
water from each end. A measure is scored by the share of pairs of one pass and
one gentle watershed that it puts in the right order, and by the threshold
that sorts most crossings right.

**The history.** Mode `site` of `t2_towns.py` as in
[sited strongholds](2026-11-12-sited-strongholds.md), with one change: a link
over a divide is part of a barrier only where it adds 70 hours or more. The
hours of rule, which shape the kingdoms and the ways of march, are unchanged,
and so are the chances that a stronghold holds. Both worlds, 3,000 years each.

**The check on local ground.** A second sample: 40 strongholds behind a divide
in the year 3000 of the new history, at random, 30 km apart and none at a
link of the first sample. Each got a province map (30 km, 250 m a pixel), and
the pass was read as in the last report: the lowest crossing of the watershed
within 8 km of the middle of the link.

## 1. The test on the mesh

The 56 crossings of the first sample, 22 of them passes:

| Measure of the mesh at the link | Pairs in the right order | Best threshold | Passes kept | Gentle kept |
|---|---:|---:|---:|---:|
| Hours the link adds | 93 % | 70 hours | 21 | 7 |
| Relief about the end with less relief | 92 % | 184 m | 21 | 7 |
| Greater fall two links down the water | 92 % | 429 m | 20 | 5 |
| Greater fall three links down | 92 % | 553 m | 20 | 5 |
| Steepest gradient at the gentler end | 91 % | 17 m a km | 18 | 3 |
| Relief about the end with more relief | 91 % | 371 m | 15 | 1 |
| Lesser fall three links down | 91 % | 517 m | 17 | 2 |
| Lesser fall two links down | 90 % | 312 m | 19 | 5 |
| Greater fall one link down | 90 % | 194 m | 20 | 8 |
| Lesser fall one link down | 86 % | 139 m | 15 | 5 |
| Height of the lower end | 75 % | 1,417 m | 18 | 9 |

- **The hours are relief.** A divide's link adds 0.3 hours for every metre of
  the mean relief about its two ends, so 70 hours are 233 m.
- **They follow the local ground**: their rank correlation with the lesser
  fall within 5 km of the crossing is 0.84.
- **No other measure does better**, so the history needs nothing new.

What each threshold keeps. The strongholds are those of the last 1,000 years
of the earlier history (the other world is within three points); the passes and
gentle watersheds are those of the first sample.

| A barrier from | Relief | Divide strongholds kept | Share of all strongholds | Passes kept (of 22) | Gentle kept (of 34) | Passes among the kept |
|---|---:|---:|---:|---:|---:|---:|
| 5 hours (the earlier rule) | 17 m | all | 38 % | 22 | 34 | 39 % |
| 25 hours | 83 m | 87 % | 33 % | 22 | 31 | 42 % |
| 50 hours | 167 m | 62 % | 24 % | 21 | 15 | 58 % |
| 60 hours | 200 m | 51 % | 20 % | 21 | 10 | 68 % |
| 70 hours | 233 m | 43 % | 17 % | 21 | 7 | 75 % |
| 75 hours | 250 m | 38 % | 15 % | 16 | 4 | 80 % |
| 90 hours | 300 m | 29 % | 11 % | 14 | 1 | 93 % |
| 100 hours | 333 m | 24 % | 9 % | 13 | 0 | all |
| 125 hours | 417 m | 18 % | 7 % | 10 | 0 | all |

- **70 hours sorts most of the sample right** and is the last threshold that
  keeps nearly every pass. It was run.

## 2. The history with passes only

Both worlds, the last 1,000 years. About 525 strongholds stand on a way in a
century, as before. Earlier values in brackets.

| Stands behind | Share | With a town | Held, of those a raid came to | Stood there a century before | In the other world too |
|---|---:|---:|---:|---:|---:|
| A divide | 17 % and 15 % (38, 37) | 67 % and 64 % (69, 70) | 63 % and 57 % (61, 60) | 66 % and 68 % (59, 58) | 58 % (54) |
| A landing | 26 % and 27 % (26, 26) | 95 % and 95 % | 78 % and 80 % (78, 81) | 66 % and 64 % (67, 64) | 57 % (58) |
| An open border town | 57 % and 57 % (36, 36) | 99 % | 38 % and 41 % (38, 43) | 44 % and 42 % (39, 39) | 34 % (27) |
| A river | 0.4 % and 0.2 % | | | | |
| All | | 92 % and 93 % (86, 87) | 53 % and 55 % (57, 59) | 53 % and 52 % (54, 53) | 44 % (45) |

- **A divide that still counts adds 105 hours at the median** (61 before).
- **The strongholds that remain behind a divide stay and repeat better** than
  divide strongholds did: they are the larger crossings.

The same way (raider, defender and century) in the two histories; 6,079 and
6,129 ways of the last 1,000 years:

- **83 and 81 % of ways are defended at the same place as before.**
- **Of the ways that stood behind a divide (2,043 and 1,987), 57 and 59 %
  stood behind one under 70 hours.** Of these 95 % are now defended in the
  kingdom's first town on the way, 4 and 5 % at a landing and under 1 %
  behind another divide.
- **Their stronghold moved 22 and 23 km at the median** (quartiles 8 and
  47 km; 10 and 52 km). Before, 70 and 74 % of them had a town; now 98 and 99 %.
- **A divide of 70 hours or more keeps its stronghold**: 99.9 and 97.8 % at
  the same place. In the year 3000 of the first world 102 strongholds stand
  behind a divide, 100 of them where one of the 221 stood before.

Raids and plunder:

| Measure | Earth | Every divide a barrier | Passes only |
|---|---:|---:|---:|
| Raids turned back (last 1,000 years) | | 48.5 % and 47.7 % | 47.3 % and 47.2 % |
| Towns plundered in a century | 4.8 % | 4.2 % and 4.3 % | 4.4 % and 4.4 % |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 2.4, 3.7, 5.6, 12.6 % | 1.8, 3.9, 6.6, 9.6 % and 2.3, 3.5, 6.8, 10.1 % | 2.0, 4.1, 6.9, 9.7 % and 2.3, 3.6, 6.9, 10.9 % |
| A town that was no capital | 4.6 % | 2.9 % and 3.2 % | 3.1 % and 3.2 % |
| A capital that kept its court | 4.3 % | 7.2 % and 7.8 % | 7.4 % and 8.4 % |
| A town at a stronghold; another town (same sizes) | | 10.6 %, 4.0 % and 10.3 %, 4.1 % | 11.8 %, 4.2 % and 10.4 %, 4.3 % |
| Plundered again the next century; other towns | 19.6 %, 4.1 % | 11.0 %, 4.0 % and 13.6 %, 4.1 % | 12.1 %, 4.2 % and 14.5 %, 4.2 % |
| A plundered town: in the century, one and two later | 0.79, 0.64, 0.56 | 0.79, 0.67, 0.55 and 0.80, 0.66, 0.56 | 0.78, 0.66, 0.55 and 0.78, 0.64, 0.54 |
| The same towns plundered in the other world that century | | 43 % | 41 % |

- **As many raids set out** (275 and 284 a century) and as many armies march
  after a conquest (899 and 904 in 3,000 years).
- **Fewer are turned back**, because an open border town holds with the
  chance 0.4 and a barrier with 0.6.
- **The rest of the history did not move.** Of the towns of 5,000 and more,
  54.1 % shrink over a century in both histories, and a capital that lost its
  court stands at 0.71, 0.59 and 0.48 of the growth of the time (0.71, 0.60
  and 0.49 before).

## 3. The passes on local ground

The second sample: 40 strongholds behind a divide of the new history. The
watershed was found at 37. Their lesser fall within 5 km is 84, 155 and 252 m
(quartiles; 53, 86 and 174 m in the first sample).

| Lesser fall within 5 km | Under 50 m | 50 to 100 m | 100 to 200 m | 200 to 400 m | Over 400 m |
|---|---:|---:|---:|---:|---:|
| Crossings | 3 | 11 | 10 | 9 | 4 |

| Strongholds behind a divide of 70 hours or more | Crossings | Passes |
|---|---:|---:|
| First sample (the threshold was fitted on it) | 28 | 21 (75 %) |
| Second sample | 37 | 23 (62 %) |
| Those of both that stand in the new history | 64 | 44 (69 %) |

- **Two in three stand at a pass**, against two in five (22 of 56) when every
  divide counted.
- **The test loses a sixth of its force out of sample**: 62 % against 75 %.
- **The 20 that are no passes are nearly all close to one**: 17 fall 50 to
  100 m on their lesser side.

Stricter thresholds, on the 65 crossings of both samples from 70 hours (44
passes):

| A barrier from | Crossings kept | Passes among them | Passes dropped |
|---|---:|---:|---:|
| 70 hours | 65 | 68 % | none |
| 80 hours | 48 | 77 % | 7 |
| 90 hours | 40 | 82 % | 11 |
| 100 hours | 30 | 90 % | 17 |
| 125 hours | 19 | all | 25 |

- **Each step up drops more passes than gentle watersheds.**
- **A second measure does not help.** Two that sorted the first sample's
  crossings from 70 hours well were tried on the second: a gradient of
  17 m a km at the gentler end (17 passes among 19 in the first sample) gave
  21 among 28, and a lesser fall of 448 m three links down (18 among 20) gave
  19 among 28.

The valley point of the last report at the 23 new passes: 9.0 km below the
pass (quartiles 7.6 and 10.5), 354 m lower (277 and 464), where 58 km² of
water have gathered, 8.2 km from the mesh's place (6.5 and 11.2). The first
sample gave 9.7 km, 405 m and 8.6 km. A stream of 50 km² placed it at 18, one
of 20 km² at one and the widest gentle place at four.

The other world: 196 and 182 strongholds were first sited behind a divide in
the last 1,000 years (589 and 577 before). Half have one at the same place in
the other world (45 % before), 98 % of those behind the same link.

## 4. The town and the raids

The 45 passes of both samples that have a valley point, against the mesh and
the towns of the year 3000:

- **The valley point lies 8.6 km from the mesh's place** (quartiles 5.9 and
  10.8); links of the mesh are 12 km long.
- **The mesh node nearest to it is the place itself at 19**, the next node
  down the place's water at 8, the raiders' end of the link at 3 and another
  node at 15.
- **A town stands within 15 km of the place at 33 and of the valley point at
  36.** The place's town lies within 15 km of the valley point at 29 of the
  33, and within 20 km at 32.

So the stronghold keeps its town, and the raid that meets it is counted in
cells of 12 km, where a move of 9 km does not show. Only the site moves.

## 5. Cost

The test costs nothing: the hours are on the mesh already. The 40 province
maps took 38, 54 and 86 seconds each (quartiles, two composed side by side),
42 minutes in all.

## Layers and pictures

The two pages were rebuilt from the new history and opened; they load without
errors and the layers draw. In the year 3000 of the first world 1,168
strongholds stand (1,155 before): 734 in an open border town (499), 163
behind a divide (397), 266 at a landing (255) and 5 at a river (4). Of the
599 on a way in that century a raid came to 282; 155 held and 127 fell (278,
165 and 113).

One picture sets the hours of the mesh against the fall on the province map
for both samples. Each stronghold of the second sample has a province map
drawn as in the last report (a sheet shows nine passes and three gentle
watersheds).

## What this settles

Recommendations, for the owner to accept or change:

1. **A divide is a barrier only where its link adds 70 hours or more**, which
   is 233 m of relief about its two ends on the mesh.
2. **A way that loses its divide is defended like any open way**: in the
   kingdom's first town on it.
3. **The province map stays the judge of the pass.** A stronghold behind a
   divide gets its pass and valley point as in the last report. One in three
   will be found at a watershed short of a pass, and keeps its place and the
   rule of strongholds on local ground.
4. **The stronghold's town and the raids stay at the mesh's place.** Only the
   site goes to the valley point.
5. **No stricter threshold and no second measure.**

## Problems found

- **One stronghold behind a divide in three still stands at no pass**, though
  most of those are near one.
- **The test was fitted on 56 crossings and is weaker on others** (62 %
  against 75 %).
- **More than half of all strongholds now stand in an open border town.**
  These hold least (38 and 41 %) and move with the border (44 and 42 % stood
  there a century before).
- **A capital that kept its court is raided a little more often still**: 7.4
  and 8.4 %, against 7.2 and 7.8 % before and 4.3 % on Earth.
  ([Capitals and plunder](2026-11-13-capitals-and-plunder.md) takes this up.)
- **A pass of 70 hours holds as well as one of 400.** The chance that a
  stronghold holds does not grow with the barrier.
- **The hours of rule still charge every divide its relief**, so kingdoms'
  borders and the ways of march count gentle watersheds as before. That was
  not examined.
- **At 3 of the 40 no watershed lay within 8 km of the link's middle.**
- **Unchanged from the last report:** sites stand lower over the valley than
  real castles, no road is led over the pass, and a stronghold without a town
  has nothing in it.

## Limits

- One threshold was run. The table of thresholds is read from the earlier
  history and the first sample.
- Two samples of one year of one world: 56 and 37 crossings. The second holds
  only divides from 70 hours, so it tests what the threshold keeps; the
  passes it drops are known from the first sample alone (1 of 22).
- Passes were read at 250 m a pixel. The fall that makes a pass, 100 m, is
  the least of the Earth sample of the last report.
- The hold chances are choices; Earth gives no figure for them.
- The province maps were composed with the committed code of `d56943e`.
- No product code, schema or test changed.

## Files

Scripts and results are kept locally, not tracked, in
`artifacts/research-notes/living-world/`: `t2_towns.py` (mode `site` with
`PASS_H=70`; runs `out/t/towns-sitecol70-quick-100` and `-103`),
`t27_pass_test.py` (`fit`: the measures of the mesh; `ways`: the same way in
two histories; `valley`: valley points against the mesh and the towns),
`t21_passes.py new` (the second sample, with `PASS_SET=t28`),
`t22_pass_windows.py`, `t24_pass_sites.py` and `t25_pass_worlds.py` as before,
`t28_pass_figure.py`; results under `out/t27` (`fit.json`, `ways-*.json`,
`valley-t21-t28.json`, `pass-test.png`) and `out/t28` (`sample.json`,
`sites-p.json`, `sites-tables-p.json`, `province-*.png`, `sheet-p.png`); the
pages `out/layers/towns-sitecol70-quick-100.html` and `-world.html`.
