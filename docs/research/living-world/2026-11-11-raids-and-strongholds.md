# Raids and strongholds: a raid follows a way, and a stronghold may stop it — 2026-11-11

Follows [costly wars](2026-11-11-costly-wars.md), where a raid was only a
chance near a hostile border: no route, and no stronghold in its way. The
owner chose routes and forts for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Does real plunder follow the roads and the ground?
2. Can a raid with a route and strongholds in its way plunder as real armies
   did?
3. What do strongholds buy?

## Answer in short

- **Real plunder follows the roads, mildly.** At equal size 5.3 % of cities on
  a Roman road or a caravan way were plundered in a century and 3.4 % of
  those off them.
- **Rugged or high ground did not protect a city.** The most rugged third was
  plundered more often than the flattest (5.7 % against 3.9 %).
- **There is no Earth figure for strongholds.** How often one holds is a
  choice here; what is measured is what follows from it.
- **A raid now has a route.** A kingdom raids each neighbour of a rival bloc
  along the cheapest way from its capital to the neighbour's. The first town
  of the neighbour on that way is a stronghold. If it holds, the raid ends
  there; if it falls, it is plundered and the raid takes one prize, the
  richest town it can reach.
- **The pattern of real plunder comes out of that**, without the number that
  made "a town in the way" last time: plunder rises with size, does not clump
  by region, and falls on the same towns again (11 % against 4 % for others;
  Earth 19.6 % against 4.1 %).
- **Strongholds turn back six raids in ten and cut the plunder of towns of
  5,000 and more by 28 %** (3.9 % a century against 5.4 % without them). They
  pay for it: a stronghold is plundered four times as often as another town.
- **Two prices.** Plunder is a little rarer than on Earth (3.9 and 3.8 %
  against 4.8 %), and it repeats less under a change of settings (42 % of
  plundered towns against 71 %).

## Method

**Earth.** The city table of Bosker, Buringh and van Zanden marks each city's
place: a hub of Roman roads, on a Roman road, a caravan hub or way, on the
sea, on a river, the ruggedness and height of its ground. Plunder is compared
with and without each mark at the same mix of four size classes. The table
says nothing of walls or fortresses.

**Generated.** As in the last report, with three additions: plunder on and
off the greatest roads (those of the highest class, which 29 % of towns of
5,000 and more lie on), plunder of strongholds and of other towns, and a twin
history with no strongholds but the capitals.

**Rules tested** (mode `raid` of `t2_towns.py`; some twenty variants on one
world, the chosen one on both):

| | |
|---|---|
| The way | A kingdom raids each neighbour that belongs to a rival bloc, along the cheapest way between towns from its own capital to the neighbour's: about 80 hours of freight at the median. |
| Strongholds | The first town of the neighbour on that way; every town fortified before (the ends of the cheapest roads between hostile seats); and the capital. |
| Holding | A stronghold holds against the raids of a century with the chance 0.5, a capital with 0.9: one draw for the town and the century. If it holds, the raid ends before it. If it falls, it is plundered and the raid goes on. |
| The prize | A raid that gets through plunders one town, the richest it can reach. A town counts for less the further it lies behind the border (over 60 hours of the way; an hour off the way counts for one and a half), and the choice has some chance in it. |
| Dropped | The raid as a chance near a hostile border, and the part of that chance that belonged to the town alone. |

Marches after a conquest and the cost of a plunder are those of the last
report.

## 1. Real plunder, the roads and the ground

Cities of 5,000 and more, at the same mix of sizes:

| The city's place | Plundered in a century with it | Without it |
|---|---:|---:|
| On a Roman road or a caravan way (65 % of cities) | 5.3 % | 3.4 % |
| A hub of Roman roads | 5.1 % | 4.6 % |
| On the sea | 5.1 % | 4.8 % |
| On a river | 4.0 % | 6.3 % |

| Third of cities by their ground | Flattest or lowest | Middle | Most rugged or highest |
|---|---:|---:|---:|
| Ruggedness | 3.9 % | 4.8 % | 5.7 % |
| Height | 3.9 % | 4.7 % | 6.1 % |

- **Armies kept to the roads**, but not closely: a city off them was not safe.
- **A river city was plundered less.**
- **Hills are no shelter in these figures.** Rugged and high regions were the
  contested ones.

## 2. The generated history against Earth

| Measure | Earth | Last report | With routes and strongholds |
|---|---:|---:|---:|
| Towns plundered in a century | 4.8 % | 5.1 % and 5.7 % | 3.9 % and 3.8 % |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 2.4, 3.7, 5.6, 12.6 % | 2.5, 5.1, 7.6, 9.7 % and 2.7, 5.9, 8.4, 11.2 % | 1.3, 3.5, 7.9, 8.5 % and 1.5, 3.3, 6.8, 9.0 % |
| A town that was no capital | 4.6 % | 4.1 % and 4.9 % | 3.0 % and 3.0 % |
| A capital that kept its court | 4.3 % | 6.8 % and 6.8 % | 5.1 % and 4.6 % |
| A capital that lost its court | 16.3 % | 26.2 % and 23.9 % | 26.7 % and 24.1 % |
| With another plundered town within 150 km (by chance) | 26 % (21 %) | 13 % (10 %) and 15 % (13 %) | 13 % (9 %) and 12 % (9 %) |
| Plundered again the next century; other towns | 19.6 %, 4.1 % | 15.4 %, 4.7 % and 17.3 %, 5.2 % | 11.1 %, 3.8 % and 11.1 %, 3.6 % |
| A plundered town: in the century, one and two later | 0.79, 0.64, 0.56 | 0.75, 0.61, 0.55 and 0.79, 0.67, 0.58 | 0.74, 0.63, 0.52 and 0.78, 0.65, 0.60 |
| On a great road; off it (first world) | 5.3 %, 3.4 % | | 4.9 %, 3.6 % |
| The same towns plundered in the other world that century | | 71 % | 42 % |

In the first world 2,421 raids set out in 3,000 years (160 a century in the
last thousand) and 1,438 were turned back; 900 armies marched after a
conquest.

- **The repeats now have a cause.** Last time a number drawn for each town
  made some towns "stand in the way" for ever. Now the ways and the
  strongholds on them do it, and the repeats are weaker but real.
- **Plunder follows the great roads about as on Earth.**
- **The rest of the history did not move.** Town changes span × 0.56 to
  × 1.53, the 100 largest turn over as before (81, 63 and 51 left after one,
  three and five centuries), a capital that loses its court stands at 0.72,
  0.60 and 0.55, and 40 % of capitals lie within 30 km of a capital of the
  other world.

## 3. What strongholds buy

The first world with strongholds and its twin with none but the capitals:

| | With strongholds | Without |
|---|---:|---:|
| Raids turned back | 59 % | 22 % |
| Towns of 5,000 and more plundered in a century | 3.9 % | 5.4 % |
| Towns that are no strongholds | 3.7 % | 5.2 % |
| Strongholds on a rival's way | 14.5 % | |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 1.3, 3.5, 7.9, 8.5 % | 1.9, 4.9, 11.2, 11.6 % |
| Plundered again the next century; other towns | 11.1 %, 3.8 % | 15.4 %, 5.2 % |

- **Strongholds shield the towns behind them**: 28 % less plunder among towns
  of 5,000 and more.
- **They take the blows themselves**: a stronghold is plundered in 14.5 % of
  centuries against 3.7 % for another town of its size. One of 5,000 and more
  turns a raid back in 63 % of its centuries.
- **Of the towns of 5,000 and more, 3 % are strongholds on a rival's way**;
  most strongholds are small border towns (137 stand on such ways in a
  century, of every size).
- **In the twin, a raid is turned back only by a capital** that is the first
  town on its way.

What the variants showed:

- **A raid that may plunder every town it reaches** plunders a corridor:
  8.9 to 12.9 % of towns, and in clumps (37 to 47 % with another within 150 km
  against 18 to 22 % by chance). A narrow corridor gave 2.3 %.
- **One prize a raid** gives the pattern of Earth: no clumps, and the same
  towns again.
- **A capital must be a stout stronghold.** Where the capital of a small
  kingdom was the first town on the way, capitals that kept their court were
  plundered in 8 to 10 % of centuries; holding with 0.9, in 5 %.
- **More prizes raise the rate past Earth's**: two prizes with strongholds
  that hold with 0.65 gave 4.7 % in one world, three prizes 7 %.

## Layers

- **Raids on rivals** (under Ways): the way of every raid, orange where it
  broke through and blue dots where a stronghold turned it back.
- **Strongholds** now also shows the strongholds on rivals' ways, with a blue
  ring in a century when one held. The pointer box says so.

The list of events names every raid ("Galeivar raided Rosaesia, but the
stronghold on its way held", "Galeivar raided Helugard and broke through").
Both pages were rebuilt (region 10.0 MB, whole planet 7.2 MB) and opened; they
load without errors and the layers draw. In the year 3000 the planet page
shows 204 raids, 112 of them turned back.

## What this settles

Recommendations, for the owner to accept or change:

1. **A raid has a route**: the cheapest way between towns from the raider's
   capital to its rival neighbour's.
2. **The first town of the neighbour on that way is a stronghold**, with the
   towns fortified before and the capital.
3. **A stronghold that holds ends the raid; one that falls is plundered.** It
   holds with the chance 0.5, a capital with 0.9. These two numbers are
   choices: Earth gives no figure for them.
4. **A raid that gets through takes one prize**, the richest town it can
   reach.
5. **No number makes a town stand in the way.** The ways and the strongholds
   do.

## Problems found

- **Plunder is rarer than on Earth**: 3.9 and 3.8 % against 4.8 %, and 3.0 %
  against 4.6 % for towns that are no capitals.
- **It repeats less under a change of settings**: 42 % of plundered towns
  against 71 %. A way and its stronghold shift with the kingdoms.
- **The same towns again, but less than on Earth**: 11 % against 19.6 %.
- **A stronghold is a town on a way, not a site.** The heights and crossings
  of [sites for defence](2026-11-11-sites-for-defence.md) are not used, and a
  river does not shield a town as it did on Earth.
  ([Sited strongholds](2026-11-12-sited-strongholds.md) puts the stronghold behind a divide or
  at a landing on a way of march.)
- **Only neighbours of rival blocs raid each other.** Wars between other
  neighbours, and raids from the sea, do not exist.
- **Unchanged from the last report:** a conqueror does not move into the city
  he took, a plundered town seldom falls under 5,000 (6 and 7 % against 21 %),
  and a capital that loses its court is plundered too often.

## Limits

- One world and one changed harvest.
- The Earth marks are of Roman roads and caravan ways, not of the roads of
  each century, and the size classes are four.
- The shield is measured between two generated histories, not against Earth.
- No product code, schema or test changed.

## Sources

- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse,
  CC0. Downloaded, measured and deleted.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `raid`), `t14_plunder.py` (plunder by road
and by stronghold), `t5_layers.py` with `layers_viewer.html`; results under
`out/t/towns-raidA-quick-100` and `-103` (the chosen run) and
`out/t/towns-raidAnofort-quick-100` (the twin without strongholds), pages
under `out/layers`. The Earth measure is
`artifacts/research-notes/town-falls/earth_plunder_where.py`.
