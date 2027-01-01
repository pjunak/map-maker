# Troubles and falls: towns that feel their kingdoms — 2026-11-11

Follows [wars and unions](2026-11-11-wars-and-unions.md), where every kingdom
got a history but no town felt it and nothing ever went wrong for the people:
they only grew. The owner asked for towns that feel a kingdom's fall or
founding, for kingdoms that split or fall into chaos with nothing replacing
them, and for every result as a separate layer that can be shown or hidden.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How much did real towns shrink, and how often did they come back?
2. What makes people fall, so that a kingdom can fall with them?
3. Can a kingdom cease with nothing in its place, and for how long?
4. What should a town feel: a sack, a lost court, a new court, lawless land?
5. Does the same history still come out after a small change of settings?
6. Can every result be its own layer?

## Answer in short

- **Real towns shrank often.** Of Europe's towns of 5,000 and more, 32 % were
  smaller a century later, 23 % by a fifth or more and 7.5 % by half or more
  (700 to 1800, direct estimates only). Under the old rules the generated
  towns lost a fifth in 2 % of town-centuries and never half.
- **Troubles give the people setbacks.** A schedule of pestilences, droughts
  and cold spells, fixed by a seed and the world, cuts the people of a place
  by a tenth or more in 11 % of its centuries. The world ends 11 % below the
  untroubled one.
- **Kingdoms now fall into chaos.** A kingdom that ends while its land loses
  15 % of its people leaves the land beyond one reach of any standing seat to
  nobody. 45 kingdoms fall this way in 3,000 years; the land is ruled again a
  century later, about half the time by a new kingdom.
- **Towns feel it.** A sacked capital loses 45 % of its people in the century,
  a capital that only loses its court 32 %, a town in lawless land 67 %; a
  town that wins a court grows 2.8 times. Thousands of market towns are
  abandoned in a bad century.
- **The history still repeats for kingdoms, not for towns.** Under a 3 %
  richer harvest 97 % of people are in the same kingdom and 88 % of the ends
  happen again in the same century. Capitals still move (48 % within 30 km),
  so only three in ten sacks strike the same town.
- **Every result is a layer.** One page per map with a switch for each of 22
  layers and a slider through the centuries. Politics needs one stored field,
  the kingdom of every place; borders, empires, relations and lawless land
  are drawn from it.
- **Not solved:** towns that fall do not come back (3 % within a century;
  Europe 34 %), and no town booms. Both are taken up in
  [towns that recover](2026-11-11-towns-that-recover.md), which finds the 34 % to be mostly
  Europe's general growth.

## Method

Scratch code in `artifacts/research-notes/living-world/`, world Aethelara
(6,000 km radius, build `planet-3200k-v32`), 3,000 years in steps of a century.
Every run is repeated with farming 3 % richer to see what a small change of
settings does.

**People.** The closed formula for people is replaced by the same growth
stepped by decades, so that it can be set back. With no troubles the two agree
exactly.

**Troubles.** Drawn from a seed, the century and the world only, never from
the people, so two worlds with different settings meet the same troubles:

| Kind | Per century, whole planet | Extent | Effect |
|---|---:|---|---|
| Pestilence | 3 | 150 to 2,000 freight hours from where it breaks out; ships carry it | Kills 15 to 50 % at once, less at the edge, patchy |
| Drought | about 7 | Round, 600 to 3,000 km in radius, 50 to 220 years | Capacity worked out again with up to 35 % less water |
| Cold spell | about 5 | The same | Capacity worked out again with summers up to 2 °C colder |

A lean spell (drought or cold) lowers the land's capacity through the same
habitat rule that set it, so dry and cold margins lose most and good land
little. People above the capacity fall to it within a generation. The level of
troubles is one setting (none, few, some, many); the figures here are for
"some".

**Falls.** Kingdoms are still settled from each year's people alone. One rule
looks back a century: a kingdom that does not go on, and whose land has lost
15 % of its people since, has fallen. Rule moves into fallen land no further
than one reach (140 hours) in that century, so land beyond a reach of every
standing seat is nobody's on that map. A fall is named *fell into chaos* when
a fifth or more of the kingdom's people are left under nobody. A second rule
was tried: the same pace in every later century (*slow return*).

**Towns.** At every century a town:

- loses at once the share of people its market lost;
- gains a court within a generation and loses its people over about a century
  when the kingdom ends or the capital moves;
- is sacked, losing 35 %, if it was the capital of a kingdom taken by a rival
  or neighbour, partitioned or fallen;
- may meet a calamity of its own (fire, siege, flood): one town in ten per
  century loses 20 to 50 % in a year drawn from its place, and rebuilds;
- trades in lawless land as between enemies;
- moves towards the size its trade calls for within a lifetime (80 years up,
  60 down; the old rule was 200 both ways).

**Earth.** Buringh's table of 2,258 European towns by century, read with the
figures marked as imputed or proxied left out.

## 1. How real towns grew and shrank

Towns of 5,000 and more, change over one century, 700 to 1800, both ends
direct estimates (1,743 town-centuries):

| Measure | Europe |
|---|---:|
| Smaller a century later | 32 % |
| Smaller by a fifth or more | 23 % |
| Smaller by half or more | 7.5 % |
| Change: tenth, quarter, median, three quarters, nine tenths | 0.60, 0.84, 1.14, 1.50, 2.00 |
| Of the 100 largest, still among them after 100, 300, 500 years | 78, 60, 48 |
| After a fall by a third: back within 100 years, within 200, never by 1800 | 34 %, 49 %, 39 % |
| Towns that had reached 5,000: below their peak in 1800, under half of it | 32 %, 9 % |
| Growth of one century against the next (rank correlation) | −0.1 |

- **Quiet and troubled centuries differ sharply.** In 1500 to 1600 and 1700 to
  1800 about 19 % of towns shrank. In 1300 to 1400 (the Black Death) 63 % did,
  and in 1600 to 1700 49 %.
- **A lost court or a sack shows.** Toledo fell from 80,000 to 23,000 in the
  century after the court moved to Madrid. Kiev fell from 20,000 to 5,000 in
  the century of the Mongol sack, Magdeburg from 25,000 to 10,000 in that of
  1631. Córdoba and Granada lost a fifth to a third in the century they
  stopped being capitals.
- **Growth does not carry over.** A town that grew in one century is no more
  likely to grow in the next.

## 2. People with setbacks

The schedule holds 269 troubles in 3,000 years: 125 droughts, 83 cold spells
and 61 pestilences.

| | Troubled world |
|---|---:|
| Place-centuries that end a tenth or more lower (by people) | 11 % |
| The same, a quarter or more lower | 3 % |
| People in year 3000, against the untroubled world | 933 against 1,053 million |
| Died of pestilence in 3,000 years | 564 million |
| Lost to lean spells | 85 million |
| Largest pestilence (year 2777) | 94 million dead |
| Centuries in which the world's people fell | 1 |

- **Pestilence does most of the killing.** Lean spells bite only where land is
  full, so they matter late and on the margins.
- **Recovery is slow near capacity.** Growth of 0.7 % a year takes about 240
  years from 63 % to 90 % of capacity. Europe's towns took about two
  centuries after the Black Death.
- **The level is a choice.** Europe saw two general crises in eleven
  centuries; 11 % of place-centuries is the same order. No source gives a
  world figure.

## 3. Kingdoms that fall

| | Untroubled | Troubled |
|---|---:|---:|
| Kingdoms ever | 941 | 1,129 |
| Kingdoms that ended | 562 | 760 |
| Ends per kingdom and century | 10.3 % | 14.6 % |
| Fell into chaos | 0 | 45 |
| Rose from a fall | 179 | 270 |
| Ends per empire and century | 21 % | 33 % |
| Empires that ended lived (median, mean) | 200, 284 years | 200, 258 years |
| People who keep their kingdom over a century (median) | 86 % | 82 % |

- **Troubles make the map restless.** A seventh of kingdoms end per century
  instead of a tenth; one study of real states found over a quarter dead in
  two centuries.
- **67 kingdoms end while their land loses 15 % of its people.** 45 leave a
  fifth or more of their people under nobody and count as fallen into chaos;
  the other 22 lie within reach of a neighbour and are taken.
- **The fallen are middling kingdoms.** A million people at the median (the
  largest 9 million). They lose 27 % of their people in the century and leave
  94 % of the rest under nobody. Pestilence struck 30 of them hardest, drought
  14, cold 1.
- **Chaos comes in waves.** Eleven kingdoms fall in the century of the great
  pestilence of 2777 and nine in the next; most centuries see none to three.
- **Lawless land is ruled again a century later.** By a kingdom that stood in
  25 cases and a new one in 20. By people, 90 % of lawless land is so for one
  century, 7 % for two and 3 % for longer. At the worst 11 million people
  (1.4 %) live under nobody.
- **A large kingdom survives its pestilence**, as Europe's did after 1350:
  the fall needs the seat to fail, and a seat needs 300,000 people in reach.

One case: the drought of 1896 to 1996 on the western continent. A kingdom of
3.7 million loses two thirds of its people and nine tenths of the rest are
left under nobody; two small neighbours fall with it. A century later the
land is ruled again, most of it by kingdoms that had held on beside it.

**Slow return.** If rule moves one reach per century into lawless land in
every century, not only the first, 42 % of lawless land (by people) stays so
for three centuries or more. But it piles up: 27 million people, 3 % of the
world, live under nobody at the end. Kingdoms repeat as well as before. Not
recommended as it stands; a pace between the two was not tried.

## 4. Towns that feel it

Towns of 5,000 and more, change over one century, from the year 1500 on:

| Measure | Europe | Old rules | New rules, no troubles | New rules, troubles |
|---|---:|---:|---:|---:|
| Smaller a century later | 32 % | 30 % | 35 % | 43 % |
| Smaller by a fifth or more | 23 % | 2 % | 9 % | 17 % |
| Smaller by half or more | 7.5 % | 0 % | 2 % | 6 % |
| Change at the lowest tenth | 0.60 | 0.96 | 0.83 | 0.66 |
| Change at the lowest quarter | 0.84 | 1.00 | 0.99 | 0.89 |
| Median change | 1.14 | 1.01 | 1.00 | 1.01 |
| Change at the highest quarter | 1.50 | 1.05 | 1.06 | 1.11 |
| Change at the highest tenth | 2.00 | 1.17 | 1.21 | 1.30 |
| Of the 100 largest, still there after 100, 300, 500 years | 78, 60, 48 | 91, 77, 66 | 88, 74, 63 | 85, 69, 58 |
| Growth of one century against the next | −0.1 | 0.72 | 0.25 | 0.10 |
| After a fall by a third: back within 100 years | 34 % | 1 % | 3 % | 3 % |
| The same, never back | 39 % | 98 % | 86 % | 82 % |
| Reached 5,000: below their peak at the end | 32 % | 50 % | 77 % | 83 % |

- **The lower half is now Earth's.** With troubles and the new rules a tenth
  of towns lose a third or more in a century, as in Europe, and growth no
  longer carries over from one century to the next.
- **The upper half is not.** Few towns grow by half. Part of that is the
  world: Europe's towns were growing as a whole, this world is nearly full
  after 1500.
- **Falls are too lasting.** See the problems below.

What happens to a town in the century something happens to it (troubled
world, towns of 1,000 and more):

| What happened | Cases | Median change | Lost a third or more |
|---|---:|---:|---:|
| Sacked | 403 | × 0.55 | 66 % |
| Lost its court, not sacked | 807 | × 0.68 | 49 % |
| Won a court | 825 | × 2.76 | 1 % |
| In land that nobody rules | 478 | × 0.33 | 77 % |
| A calamity of its own | 8,146 | × 0.84 | 26 % |
| A capital that stayed one | 3,970 | × 1.10 | 3 % |
| Every town | 81,841 | × 1.02 | 20 % |

- **The sizes of the blows match the cases.** Under the old rules a sacked
  capital lost 8 % and one that lost its court 10 %.
- **A calamity is made good:** such a town grows 19 % in the century after.
- **Former capitals fade.** The 896 standing at the end have 730 people at the
  median against 56,000 for capitals. Most kingdoms are small and their
  capital was an ordinary town raised by the court.
- **Market towns are abandoned in bad centuries.** 47,000 of the 145,000 that
  ever stood, 9,300 of them (7.5 %) in the century of the great pestilence.
  Only 197 had ever reached 5,000 people. Without troubles 22 are abandoned
  in the whole history.

## 5. Does the same history come out again?

Under a 3 % richer harvest, troubled world:

| | Kept |
|---|---:|
| People in the same kingdom, per century (median, lowest) | 97 %, 91 % |
| People in the same empire or in none | 93 %, 80 % |
| Ends that happen again in the same century | 88 % |
| Ends of the same kind in the same century | 81 % |
| Town sites shared | 83 % |
| Cities within 30 km of a city of the other world | 64 % |
| Capitals within 30 km of a capital | 48 % |
| Of the 100 largest towns, shared | 36 |
| Sacked: the same town in the same century | 31 % |
| Lost its court: the same town in the same century | 27 % |
| Towns of 5,000 that shrank: also shrank in the other world | 72 % |

- **Troubles cost no repeatability**, because both worlds meet the same ones.
  Kingdoms repeat as in the untroubled world (97 % and 87 %).
- **Shrinking repeats better with troubles** (72 % against 65 % without):
  a pestilence strikes the same towns in both worlds.
- **What a town feels follows its capital, and capitals move.** This is the
  finding of realms first again: the kingdoms and the chronicle can be derived
  each time, the town list with its events must be stored.

## 6. Layers

Every result is its own layer in one page, with a switch per layer, a slider
through the centuries, a list of what happened in the century and the facts
under the pointer. Two pages were built for the troubled world: the region of
the earlier pictures (8 MB) and the whole planet (5 MB, towns that reached
5,000 and great roads only). A page is one file and needs no server.

| Group | Layers | Changes with the century |
|---|---|---|
| Land | Relief, land cover, rivers | No |
| People | Population density, people lost in the century | Yes |
| Politics | Kingdoms (colour), kingdom borders, empires, relations on borders, land that nobody rules, kingdom names | Yes |
| Politics | Lands of earlier kingdoms inside present ones | Last year only |
| Settlement | Towns (from a chosen size), capitals, strongholds, sacked and court lost, local calamities, abandoned towns | Yes |
| Ways | Great roads, roads, sea lanes | Yes |
| Ways | Local tracks | Last year only |

What building it showed:

- **Politics is one stored field.** The kingdom of every place, with a small
  table per century (identity, overlord, empire, people, capital, relation of
  every pair of neighbours), yields six layers at drawing time. Storing
  borders or fills would repeat it.
- **Towns are a table**, one row per town that ever stood, with a size and a
  few marks per century. Abandoned towns are rows that end.
- **Roads need the network of every century.** Great roads and roads were
  kept per century as traced ways; local tracks only for the last year.
- **The whole history of a region is small**: about 20 kB a century for the
  kingdoms, 80 kB for people at half resolution and 65 kB for ways, and 1 MB
  for the 10,800 towns through all thirty centuries.
- **A layer needs four things**: a name, a kind (field over places, lines,
  points or labels), whether it changes with the year, and the build it comes
  from (planet, land cover, civilization, chronicle).

The page is a research tool, not product code. Kingdom names in it are
placeholders made from the kingdom's number.

## What this settles

Recommendations, for the owner to accept or change:

1. **People are stepped, with troubles.** A seeded schedule of pestilences and
   lean spells that depends on the world alone, with one authored level.
2. **A kingdom falls into chaos** when it ends while its land loses 15 % of
   its people; fallen land beyond one reach of a standing seat is nobody's for
   that century. The chronicle gains this kind of end and names the trouble.
3. **Towns carry what happened to them**: sacked, court won or lost, lawless,
   struck by a calamity, abandoned, each with its century, and sizes that
   answer within a lifetime.
4. **Layers**: every result is its own layer; politics is stored as the
   kingdom of every place and drawn in several ways; layers that change with
   the year are stored per century.
5. **The town list stays a stored build.** Kingdoms, troubles and the
   chronicle can be derived; a town's own history cannot.

## Problems found

- **Towns that fall stay down.** 3 % are back within a century against 34 %
  in Europe, and 83 % of towns that reached 5,000 stand below their peak at
  the end against 32 %. Three causes: people regrow slowly near capacity,
  a town only follows its market, and a lost court or rank is lost for good.
  Real towns refilled from the countryside about a century before the
  countryside itself recovered. Read again in
  [towns that recover](2026-11-11-towns-that-recover.md): against the growth of the time only
  8 % of Europe's fallen towns regained their place within a century.
- **No town booms.** The highest tenth grows 1.3 times a century against 2.0.
- **Chaos is short or sticky.** One century under the first rule; a growing
  stock of lawless land under the second.
- **All falls come from troubles.** No kingdom falls from within (a failed
  succession, a civil war), and an empire never falls as a whole. Falls are
  6 % of all ends.
- **Abandoned towns lose their history.** When people return, a new town is
  founded on the old site with no memory of it. A site should keep its record:
  deserted, resettled. Real towns of this size were rarely given up; villages
  often were.
- **The level of troubles is set by hand**, against two crises in eleven
  centuries of one continent.
- **Pestilence kills town and country alike, and nobody moves.**
- **Calamities have no kind**, only a share and a year.
- **Buffer kingdoms are still the safest** (8 % end per century against 16 %),
  against Earth.
- **Cost.** Troubled people need their own kingdom maps: 21 minutes per world
  for the potentials, 8 for the towns.

## Limits

- One world and one seed of troubles; one level tested.
- Europe only, 700 to 1800; half its figures are imputed and were left out;
  the rest are estimates.
- The other Earth figures were read in abstracts and summaries, some from
  secondary pages, not in the papers.
- The pages were checked in a small browser pane: switches, slider and zoom
  work and no error is logged. The pointer box, the play button and the
  narrow layout were not exercised.
- No product code, schema or test changed.

## Sources

- Buringh, E. (2021).
  [European urban population, 700–2000](https://doi.org/10.17026/DANS-XZY-U62Q).
  DANS Data Station, CC0. 2,258 towns by century; the table was downloaded,
  measured and deleted.
- Jedwab, R., Johnson, N. and Koyama, M. (2019).
  [Pandemics, places, and populations](https://cepr.org/voxeu/columns/pandemics-places-and-populations-evidence-black-death).
  CEPR DP 13523, read as the authors' summary: the Black Death killed about
  40 % of Europe; towns regained their people within two centuries on average,
  by migration, about a century before the country around them.
- Scheffer, M. and others (2023).
  [The vulnerability of aging states](https://pmc.ncbi.nlm.nih.gov/articles/PMC10691336/).
  *PNAS* 120. Read as abstract: 324 states; the risk of ending rises over the
  first two centuries and then levels off.
- Turchin, P. and Nefedov, S. (2009).
  [Secular Cycles](https://press.princeton.edu/node/52401). Princeton. Read in
  reviews: cycles of 200 to 300 years in which growth ends in state breakdown
  and falling numbers.
- Luebke, D.
  [Village desertions in late medieval Germany](https://pages.uoregon.edu/dluebke/Reformations441/Wuestungen.html).
  Secondary page: about 170,000 settlements in 1300 and 130,000 in 1500.
- Fazal, T. (2007).
  [State Death](https://press.princeton.edu/node/19421). Princeton. As in
  wars and unions.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `troubles.py` (the schedule and the stepped people),
`t0_people.py`, `t1_steps.py` (kingdoms of the troubled world), `fall.py`
(the fall rule), `t2_towns.py` (towns through the centuries: old, feel, slow),
`t3_chronicle.py`, `t4_measure.py` (the town measures and the comparison of
two worlds), `t5_layers.py` with `layers_viewer.html` (the pages, under
`out/layers`), `t6_draw.py`, with results under `out/t`. The Earth measure is
`artifacts/research-notes/town-falls/earth_towns.py`.
