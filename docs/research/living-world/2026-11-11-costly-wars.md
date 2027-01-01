# Costly wars: armies that plunder the towns on their way — 2026-11-11

Follows [house falls](2026-11-11-house-falls.md), which found that a war cost
the towns nothing. The owner chose costly wars for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Where did real plunder fall, how often, and what did it cost a city?
2. Which rules make generated armies plunder the same way?

## Answer in short

- **Real plunder falls on rich cities.** In a century 4.8 % of cities of 5,000
  and more were plundered: 2.4 % of those under 10,000 and 12.6 % of those of
  50,000 and more.
- **It falls on the same cities again.** A city plundered in one century was
  plundered in the next in 19.6 % of cases, another city in 4.1 %.
- **It does not fall on a region.** 26 % of plundered cities had another
  within 150 km in the same century; 21 % would by chance.
- **It costs for long.** A plundered city stood at 0.79 of its place in that
  century, 0.64 a century later and 0.56 two later. An unplundered one stood
  at 0.97, 0.92 and 0.87.
- **In the generated history only fallen capitals were plundered** (0.7 %).
- **Marches after a conquest are not enough.** They plunder 1 to 2 % of towns,
  and all in the conquered kingdom. Most real plunder must come from wars that
  move no border, so rival kingdoms now raid each other's towns.
- **With marches and raids the figures fit** in both test worlds: 5.1 and
  5.7 % of towns are plundered in a century, 15 and 17 % of them again in the
  next, and a plundered town stands at 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58.
- **Plunder repeats under a change of settings**: 71 % of the towns plundered
  in one world are plundered in the other in the same century.

## Method

**Earth.** The city table of Bosker, Buringh and van Zanden marks how often a
city was plundered in each century: 2,442 city-centuries that began with 5,000
people or more, 800 to 1800. Sizes are read against the growth of the time.

**Generated.** As for the capitals: towns that reached 10,000 in the last
1,000 years, in the centuries they began with 5,000 or more. A plunder is a
town plundered by an army or a capital sacked.

**Rules tested** (mode `war` of `t2_towns.py`; twelve variants on one world,
the chosen one on both):

| | |
|---|---|
| A march | When a kingdom is taken or partitioned by force, or loses land to a rival or a neighbour, an army goes from the taker's capital to the loser's by the cheapest way between towns. The loser's towns on the way are plundered with the chance 1 for a town of 20,000 (before the rules below), its other towns that changed hands with a fifth of that. |
| A raid | Kingdoms of rival blocs raid each other. The chance is 0.24 for a town of 20,000 at the border between them and falls off over 85 hours of rule behind it. |
| Size | The chance grows with the town's people, to the power 0.75. |
| A capital | A capital that sits is plundered with 0.3 of the chance. A capital whose kingdom is taken is sacked, as before. |
| Towns in the way | A part of the chance belongs to the town alone in every century (a lognormal of spread 1.2). |
| The cost | The town loses between 10 and 42 % of the trade its place calls for: half in the century of the plunder, the rest over the centuries after, healing by 5 % a century. No people are lost at once. |
| The draw | Belongs to the town and the century. |

Kingdoms, houses and courts are those of the last report.

## 1. Real plunder

| Cities of 5,000 and more at the start of a century | |
|---|---:|
| Plundered in the century | 4.8 % |
| Of them, more than once | 10 % |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 2.4, 3.7, 5.6, 12.6 % |
| A capital that kept its court; a city that was no capital | 4.3 %, 4.6 % |
| A capital that lost its court; a city that won one | 16.3 %, 16.7 % |
| With another plundered city within 150 km that century | 26 % (21 % by chance) |
| Plundered again the next century; other cities | 19.6 %, 4.1 % |
| A plundered city that was no capital: in the century, one and two later | 0.79, 0.64, 0.56 |
| An unplundered one | 0.97, 0.92, 0.87 |
| Plundered and under 5,000 at the century's end; unplundered | 21 %, 11 % |
| Plundered and a third lost in the century; unplundered | 40 %, 22 % |

- **The loss deepens after the plunder.** The city loses a fifth in the
  century and as much again in the next.
- **Plunder was more common early**: 13 % of cities in the ninth century, 3 to
  5 % from the fourteenth to the seventeenth, 1 % in the eighteenth.

## 2. The generated history against it

| Measure | Earth | Before | With armies |
|---|---:|---:|---:|
| Towns plundered in a century | 4.8 % | 0.7 % and 0.7 % | 5.1 % and 5.7 % |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 2.4, 3.7, 5.6, 12.6 % | 0.2, 0.6, 1.1, 2.4 % | 2.5, 5.1, 7.6, 9.7 % and 2.7, 5.9, 8.4, 11.2 % |
| A town that was no capital | 4.6 % | 0 % | 4.1 % and 4.9 % |
| A capital that kept its court | 4.3 % | 1.8 % and 1.5 % | 6.8 % and 6.8 % |
| A capital that lost its court | 16.3 % | 18.5 % and 18.1 % | 26.2 % and 23.9 % |
| A town that won a court | 16.7 % | 0 % | 1.9 % and 4.9 % |
| With another plundered town within 150 km (by chance) | 26 % (21 %) | | 13 % (10 %) and 15 % (13 %) |
| Plundered again the next century; other towns | 19.6 %, 4.1 % | | 15.4 %, 4.7 % and 17.3 %, 5.2 % |
| A plundered town: in the century, one and two later | 0.79, 0.64, 0.56 | | 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58 |
| An unplundered one | 0.97, 0.92, 0.87 | 0.96, 0.92, 0.88 | 0.97, 0.92, 0.88 and 0.97, 0.93, 0.88 |
| Plundered and a third lost in the century | 40 % | | 38 % and 32 % |
| Plundered and under 5,000 at the century's end | 21 % | | 9 % and 7 % |
| The same towns plundered in the other world that century | | | 71 % |

In the first world 899 armies march in 3,000 years, about 45 a century in the
last thousand, and some 570 of 120,000 towns of every size are plundered in a
century.

- **The rate, the rise with size, the repeats and the cost fit.**
- **The rest of the history did not move.** Town changes span × 0.55 to
  × 1.53 as before, the 100 largest turn over as before (80, 62 and 50 left
  after one, three and five centuries), 15 and 16 % of capitals lose the court
  in a century and 41 % of capitals lie within 30 km of a capital of the other
  world.

What the variants showed:

- **Marches and conquered land alone** plundered 1.0 to 2.1 % of towns, and in
  clumps: 40 % had another plundered town within 150 km against 6 % by chance.
- **Raids without a defended capital** plundered a capital that kept its
  court in 21 % of centuries.
- **A blow like a calamity** let a plundered town recover (0.71, 0.77, 0.77).
- **A lasting loss taken all at once** was too deep at first (0.65, 0.57,
  0.57). Half now and half later follows Earth.
- **Without towns that stand in the way** a plundered town was plundered
  again in 7 % of cases against 4 % for others.

## Layers

Two layers were added to the pages:

- **Marches of armies** (under Ways): the way of every march, as a dashed red
  line.
- **Plundered by an army** (under Settlement): a red cross on the town; the
  pointer box says so.

The list of events names every march ("Kalialan marched on Falysund and took a
part of it: 1 town plundered on the way") and the raids of a century ("4 towns
of Fenuvar were plundered in its war with Goramere"). Both pages were rebuilt
(region 9.5 MB, whole planet 6.4 MB) and opened; they load without errors and
the layers draw.

## What this settles

Recommendations, for the owner to accept or change:

1. **Plunder is measured as the Earth table has it**: by size, by the court,
   by its repeats and by the three centuries after.
2. **An army marches when land is taken by force**, and plunders the loser's
   towns on its way.
3. **Rival kingdoms raid each other's towns near the border between them**,
   the larger the town the likelier, a sitting capital less.
4. **Some towns stand in an army's way in every century.**
5. **A plunder costs trade, not people**: 10 to 42 % of what the town's place
   calls for, half at once and half over the centuries after.

## Problems found

- **A raid has no army.** Most plunder comes from raids, and a raid is a
  chance near a hostile border: no route is drawn and no stronghold stands in
  its way. A march plunders few towns: one or none in the events read.
  ([Raids and strongholds](2026-11-11-raids-and-strongholds.md) gives the raid a route and puts
  strongholds in its way.)
- **"A town in the way" has no cause.** It should come from the ground:
  crossings, passes and the ways between rival seats, as in
  [sites for defence](2026-11-11-sites-for-defence.md).
- **A conqueror does not move in.** A real city that won a court was plundered
  that century in 17 % of cases; a generated one in 2 and 5 %.
- **A plundered town seldom falls under 5,000**: 9 and 7 % against 21 %.
- **A capital that loses its court is plundered too often**: 26 and 24 %
  against 16 %.
- **The country is not harmed**, and a war still decides nothing beyond the
  land that the kingdoms' settlement gives.

## Limits

- One world and one changed harvest.
- The Earth table marks notable plunders of cities of 5,000 and more; what
  befell smaller towns is not known, and the generated chance for them is the
  same rule carried down.
- Distances between plundered towns are not comparable in level: the
  generated world holds fewer large towns in 150 km than Europe does.
- No product code, schema or test changed.

## Sources

- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse,
  CC0. Downloaded, measured and deleted.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `war`), `t14_plunder.py` (plunder measured as
in the Earth table, and in two worlds), `t5_layers.py` with
`layers_viewer.html`; results under `out/t/towns-war-quick-100` and `-103`,
pages under `out/layers`. The Earth measure is
`artifacts/research-notes/town-falls/earth_plunder.py`.
