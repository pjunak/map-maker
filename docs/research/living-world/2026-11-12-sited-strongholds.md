# Sited strongholds: a stronghold stands where the ground helps — 2026-11-12

Follows [raids and strongholds](2026-11-11-raids-and-strongholds.md), where a
stronghold was the first town of a kingdom on a raider's way. The owner chose
strongholds sited on the ground for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Where on a way into a kingdom should its stronghold stand?
2. Does a stronghold placed by the ground stay where it is, and does it come
   out in the same place under a change of settings?
3. Do raids still plunder as real armies did?

## Answer in short

- **No new Earth figure was needed or found.** Plunder is judged by the city
  table of the last two reports, and the place of a castle within a few
  kilometres by [sites for defence](2026-11-11-sites-for-defence.md). What is
  new is measured inside the generated world.
- **A raid marches.** Its way is the cheapest way of march over the land,
  where the last report took the cheapest way for freight. The barriers of the
  ground are met on a way of march.
- **A kingdom stands behind the strongest barrier within 30 hours' march of
  its border**: a divide in 38 % of cases and a landing in 26 %. Where the
  way crosses no barrier (36 %) it stands in its first town. A river is
  almost never the barrier (0.3 %).
- **A stronghold sited afresh every century does not stay.** Only 28 % stood
  within 15 km of one a century before, because rivals change and their ways
  with them.
- **Two rules make it a place.** A kingdom fortifies the way from every
  neighbour outside its bloc, and a stronghold that stands is used again
  until no way has passed it for three centuries. Then 54 % stood in the same
  place a century before, and a stronghold stands two centuries at the median.
- **Sited strongholds repeat better under a change of settings**: 45 % have
  one within 30 km in the other world against 36 % for town strongholds, and
  54 and 58 % of those behind a divide or at a landing.
- **Plunder still fits Earth**, and by size better than before: 4.2 and 4.3 %
  of towns a century (Earth 4.8 %), from 1.8 % of the smallest to 9.6 % of
  the largest (Earth 2.4 to 12.6 %).
- **Strongholds turn back half the raids and cut plunder by two fifths**
  (4.2 % of towns of 5,000 and more against 7.3 % without them).

## Method

**Rules tested** (mode `site` of `t2_towns.py`; twelve variants on one world,
the chosen one on both, with a twin that has no strongholds):

| | |
|---|---|
| A raid's way | The cheapest way of march over the land from the raider's capital to its neighbour's: one search from all capitals, joined at the cheapest crossing between two of them. |
| Who is fortified against | Every neighbour outside the kingdom's bloc. Rivals raid in every century; other neighbours that are no allies raid with the chance 0.3. |
| The place | Behind the strongest barrier the way crosses within 30 hours' march of the border, if it adds 5 hours or more: a river to cross, a divide to climb or a landing. Else the kingdom's first town on the way. |
| Its town | A town within 15 km of the place. One stronghold in seven has none. |
| Holding | With the chance 0.6 behind a barrier, 0.4 in an open border town and 0.9 where its town is the capital. The draw belongs to the place and the century. |
| A raid | If the stronghold holds, the raid can take a prize only in front of it. If it falls, its town is plundered and the raid takes one prize among the kingdom's towns within 50 km of the way; a town counts for less the further it lies behind the border, and a capital for a twentieth of a town of its size. |
| Memory | A way that passes within 20 km of a stronghold that stands, within reach of the border, is defended by it. One that has stood on no way for three centuries is a ruin. |

The barriers are those of sites for defence: what each link of the land adds
to plain marching. Marches after a conquest and the cost of a plunder are as
before. The hold chances are choices; Earth gives no figure for them.

## 1. Where strongholds stand

Both worlds, the last 1,000 years; about 525 strongholds stand on a way in a
century.

| Stands behind | Share | With a town | Held, of those a raid came to | Stood there a century before | In the other world too |
|---|---:|---:|---:|---:|---:|
| A divide | 38 % and 37 % | 69 % and 70 % | 61 % and 60 % | 59 % and 58 % | 54 % |
| A landing | 26 % and 26 % | 95 % and 95 % | 78 % and 81 % | 67 % and 64 % | 58 % |
| An open border town | 36 % and 36 % | 99 % | 38 % and 43 % | 39 % and 39 % | 27 % |
| A river | 0.3 % and 0.2 % | | | | |
| All | | 86 % and 87 % | 57 % and 59 % | 54 % and 53 % | 45 % |

- **A divide adds 60 hours of march at the median, a landing 12.**
- **The ground holds a place still.** A stronghold behind a divide or at a
  landing stays and repeats; one in an open border town moves with the border.
- **A stronghold at a landing holds most often** because its town is often a
  capital on the coast.
- **Rivers hardly count.** A river adds 2 to 10 hours where a way crosses it,
  ways go round the large ones, and a divide or a landing nearby is stronger.
- **A raid comes to 47 and 48 % of strongholds in a century.**

## 2. What makes a stronghold stay

One world; the share of strongholds that stood within 15 km of one a century
before.

| Strongholds | Stood there a century before |
|---|---:|
| The first town on a rival's way (last report) | 33 % |
| Sited on the ground, against rivals only, built afresh | 28 % |
| The same, kept while in use | 33 % |
| Sited against every neighbour, built afresh | 48 % |
| The same, kept while in use (chosen) | 54 % |

- **The ground alone does not help**: the ways of this century's rivals are
  not those of the last.
- **Fortifying against every neighbour does most**, because neighbours and
  their capitals last longer than rivalries.

## 3. Plunder against Earth

| Measure | Earth | Last report | With sited strongholds |
|---|---:|---:|---:|
| Towns plundered in a century | 4.8 % | 3.9 % and 3.8 % | 4.2 % and 4.3 % |
| By size: 5,000 to 10,000; to 20,000; to 50,000; larger | 2.4, 3.7, 5.6, 12.6 % | 1.3, 3.5, 7.9, 8.5 % and 1.5, 3.3, 6.8, 9.0 % | 1.8, 3.9, 6.6, 9.6 % and 2.3, 3.5, 6.8, 10.1 % |
| A town that was no capital | 4.6 % | 3.0 % and 3.0 % | 2.9 % and 3.2 % |
| A capital that kept its court | 4.3 % | 5.1 % and 4.6 % | 7.2 % and 7.8 % |
| With another plundered town within 150 km (by chance) | 26 % (21 %) | 13 % (9 %) and 12 % (9 %) | 13 % (9 %) and 15 % (10 %) |
| Plundered again the next century; other towns | 19.6 %, 4.1 % | 11.1 %, 3.8 % and 11.1 %, 3.6 % | 11.0 %, 4.0 % and 13.6 %, 4.1 % |
| A plundered town: in the century, one and two later | 0.79, 0.64, 0.56 | 0.74, 0.63, 0.52 and 0.78, 0.65, 0.60 | 0.79, 0.67, 0.55 and 0.80, 0.66, 0.56 |
| The same towns plundered in the other world that century | | 42 % | 43 % |

In the first world 4,440 raids set out in 3,000 years (276 a century in the
last thousand) and 2,145 were turned back; 899 armies marched after a
conquest.

- **The rate and the rise with size are nearer Earth.**
- **A capital is raided too often**: 7 and 8 % against 4.3 %.
- **The rest of the history did not move.** The 100 largest towns turn over
  as before (79, 61 and 48 left after one, three and five centuries; Europe
  78, 60, 48), a capital that loses its court stands at 0.72, 0.61 and 0.54,
  and 40 % of capitals lie within 30 km of a capital of the other world.

## 4. What strongholds buy

The first world and its twin, in which no stronghold stops a raid:

| | With strongholds | Without |
|---|---:|---:|
| Raids turned back | 48 % | none |
| Towns of 5,000 and more plundered in a century | 4.2 % | 7.3 % |
| Towns that are no strongholds | 4.0 % | 5.9 % |
| Towns at a stronghold | 10.6 % | 22.9 % |
| A capital that kept its court | 7.2 % | 18.5 % |
| Plundered again the next century; other towns | 11.0 %, 4.0 % | 24.9 %, 6.3 % |

- **Strongholds cut plunder by two fifths**, and by more for capitals.
- **A town at a stronghold is still plundered two and a half times as often
  as another town**, but less than half as often as without its walls.

What the variants showed:

- **Several prizes a raid clump the plunder**: with three, 29 % of plundered
  towns had another within 150 km against 9 % by chance.
- **A capital that is never a prize** leaves the largest towns too safe
  (4.9 % of those of 50,000 and more); one that counts for a tenth of its
  size is raided in 11 % of centuries.
- **More raids by neighbours that are no rivals** (0.4) raise the rate to
  5.2 % and the raids on capitals with it.

## Layers

**Strongholds** (under Settlement) now draws every stronghold that stands at
its own place, coloured by what it stands behind (a divide, a landing, a
river, an open border town), with a blue ring in a century it held and a red
cross in one it fell. The pointer box says what it stands behind, when it was
built and what befell it. **Raids on rivals** draws the ways of march.

Both pages were rebuilt (region 9.8 MB, whole planet 8.8 MB) and opened; they
load without errors and the layers draw. In the year 3000 the planet page
shows 1,155 strongholds standing: 877 that no raid came to, 165 that held and
113 that fell.

## What this settles

Recommendations, for the owner to accept or change:

1. **A raid takes the cheapest way of march over the land**, not the way of
   freight.
2. **A stronghold is a place**: behind the strongest barrier the way crosses
   within 30 hours' march of the border, or in the first town where there is
   none. It may stand without a town.
3. **A kingdom fortifies the way from every neighbour outside its bloc.**
4. **A stronghold stays while a way passes it** and is a ruin after three
   centuries without one.
5. **Rivals raid every century; other neighbours now and then** (0.3).

## Problems found

- **A capital is raided too often** (7 and 8 % against 4.3 %), and a town
  that is no capital too seldom (3 % against 4.6 %).
  ([Capitals and plunder](2026-11-13-capitals-and-plunder.md) takes this up.)
- **A river is almost never the barrier.** The owner asked for crossings;
  with these barriers the ground offers divides and landings.
- **A quarter of the strongholds stand at a landing**: ways of march between
  neighbouring capitals often cross water in this world. Whether that is too
  often was not checked.
- **The place was not taken down to local ground.** Whether the cell of a
  stronghold offers a height above a stream, as real castles have, is still
  the open question of sites for defence.
  ([Strongholds on local ground](2026-11-12-strongholds-on-local-ground.md) places it from the ground
  alone.)
- **A stronghold without a town has nothing in it**: no garrison, no people,
  and the garrisons of the older rule still stand in the towns' sizes.
- **Plunder repeats no better under a change of settings** (43 %), though the
  strongholds do.

## Limits

- One world and one changed harvest.
- The hold chances and the chance of a raid by a neighbour that is no rival
  are choices; the fit to Earth is of what follows from them.
- Stability is measured between centuries and between two worlds of the
  generator, not against Earth.
- No product code, schema or test changed.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `site`, with `march_raids` and `site_at`),
`defence.py` (barriers), `t15_sites.py` (strongholds as places: kinds, staying,
two worlds), `t14_plunder.py`, `t5_layers.py` with `layers_viewer.html`;
results under `out/t/towns-site-quick-100` and `-103` (the chosen run) and
`out/t/towns-sitebare-quick-100` (the twin without strongholds), pages under
`out/layers`.
