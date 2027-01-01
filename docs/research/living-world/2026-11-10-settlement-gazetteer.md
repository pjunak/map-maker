# Towns as information: where, how large, how old, of what kind — 2026-11-10

Follows the [open decisions](2026-11-10-living-world-open-decisions.md). The owner
asked to leave the shape of towns for a later step and first generate what is
known about each one: position, population, age and kind, and to try new ideas
even where they replace earlier prototypes.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Where are towns, in full and thin worlds alike?
2. How many people does each hold, and which become cities?
3. Who rules: which towns are seats, and what do their realms look like?
4. How old is each town, and what did it use to be?
5. What does each town live on?
6. Does the result hold under a small change, and under pins?

## What replaced what

| Part | Earlier prototypes | Tried here |
|---|---|---|
| Time | Eight epochs of 375 years, stepped | An arrival year per place and a growth curve: any year is read directly |
| Town sites | Peaks over two mesh rings with 20,000 people | Best sites first, each needing 5,000 people within 10 hours on foot |
| Cities | The largest town within 150 km and 600 km | Towns compete for the trade of their neighbours over freight costs |
| Sea | Every voyage calls at each port on the way | Ports have roadsteads; ships pay the port only at each end |
| Capitals | The metropolises | A separate competition for rule, by travel time over land |
| Realms | Floods from all towns, cities and metropolises | Floods from the royal and imperial seats |
| Size | Shares of the market and of two regions | Shares by order of trade and of rule, reached with a lag |
| Age | Founding epoch | Founding year to ten years, and the year each rank was gained |
| Kind | None | A function per town, a setting, and marks |

## Method

Aethelara `planet-3200k-v32`, one people with a 200 km crossing range (the
middle setting of the seafaring test), 3,000 years unless stated. One world,
one seed; every constant is a prototype's.

- **Time.** One least-cost flood from the homelands gives each place its
  arrival year, at 1 km of walking pace per year and three times slower across
  land that feeds nobody. From arrival, density follows a logistic curve from
  2 % of capacity. The homelands start 435 years ahead, at 30 %.
- **Towns.** Sites are taken best first (people nearby times the site bonus of
  the second batch). A site becomes a town when 5,000 people live within
  10 hours on ground no earlier town has claimed.
- **Freight.** Costs in cart-hours: river boats a quarter of carts, ships a
  twelfth, 4 hours for each landing. Quoted ratios span land 8 to 52 times
  sea and river 4 to 10 times sea ([sources](#sources)). Towns are linked to
  their neighbours by the cheapest way over land and river; each port has a
  roadstead, and roadsteads are linked by sea.
- **Orders of trade.** The Harris-Wilson model of competing centres, as Rihll
  and Wilson used it for Greek city-states: each town's demand goes to centres
  in proportion to size^1.3 × site bonus × exp(−freight hours / range), and a
  centre grows towards what it receives. Centres under a floor give up. Run
  three times, each among the survivors of the last: cities (range 5 h, floor
  40,000 people served), great cities (14 h, 400,000) and metropolises (45 h,
  4 million).
- **Rule.** The same competition among cities, over the hours of rule of the
  state-levels test (rivers are barriers, divides cost their relief, no sea),
  exponent 1.5: royal seats (range 40 h, floor 600,000) and imperial seats
  (160 h, 8 million). A town follows the royal seat whose rule reaches it first
  within 250 hours; a kingdom follows the imperial seat that reaches its royal
  seat first within 600 hours.
- **Size.** A town holds 5 % of its market, a city 4 % of the people it
  serves, a great city 2 %, a metropolis 0.8 %, a royal seat 1 % of its
  kingdom and an imperial seat 0.7 % of its empire. Size moves towards that
  figure with a lag of 200 years.
- **History.** Towns are founded every 50 years, old towns first, and dated to
  ten years by when their ground first held 5,000 people. Trade and rule are
  settled every 250 years, each centre starting from what it held before.
- **Kind.** Each child town's demand is carried along the cheapest way to its
  centre; a route's class is the highest order that uses it. A town's function
  follows from how its trade arrives and what its roads cross.

Earth figures used as anchors: about 600 towns in England around 1300; towns
held up to 15 % of England's people; under 13 % of Europeans lived in towns
over 5,000; Hangzhou, the largest city of 1300, had 432,000 to 1.5 million
people in a world of 360 to 432 million ([sources](#sources)).

## 1. Time in closed form

The whole history costs one flood: 5 seconds. At 3,000 years it gives 1,053
million people against 995 million from eight stepped epochs, with 5.5 % of
people in other places and 66.6 % of habitable land settled against 65.0 %.

| Year | 750 | 1,125 | 1,500 | 1,875 | 2,250 | 3,000 | 4,500 | 6,000 | 9,000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| People, millions | 122 | 262 | 436 | 621 | 792 | 1,053 | 1,335 | 1,399 | 1,405 |

A year is now a number to read, not a run to repeat, so a town's founding year
can be solved for instead of rounded to an epoch.

## 2. Where towns are

| World | People, millions | Old rule: towns | within reach | spacing | New rule: towns | within reach | spacing |
|---|---:|---:|---:|---:|---:|---:|---:|
| Full: 3,000 years | 1,053 | 9,276 | 62 % | 46 km | 150,223 | 99 % | 13 km |
| Young: 1,500 years | 436 | 3,850 | 58 % | 47 km | 63,252 | 99 % | 13 km |
| Thin: one eighth of capacity, 9,000 years | 176 | 0 | — | — | 25,655 | 87 % | 32 km |

"Within reach" is the share of people within 10 hours of a town. Spacing is the
median distance to the nearest town.

Spacing now follows density, where the old rule gave 44 to 54 km in every
band above 8 people per km²:

| People per km² | 1–3 | 3–8 | 8–15 | 15–30 | 30–45 |
|---|---:|---:|---:|---:|---:|
| Spacing, km | 41.6 | 22.7 | 16.1 | 12.7 | 11.4 |
| km² per town | 5,783 | 1,380 | 539 | 288 | 233 |

- **Against England.** Land at 30 to 45 people per km² gets 558 towns per
  130,000 km²; England had about 600 around 1300. A need of 8,000 people
  gives 375, and 4,000 gives 688.
- **Reach matters only in thin worlds.** There, 6 hours leaves 35 % of people
  within reach of a town, 10 hours 87 % and 16 hours 97 %. In the full world
  the town count moves by 3 %.
- **Markets are even.** A town's market holds 4,339 to 9,934 people (10th to
  90th percentile).
- **Stable and fast.** A 3 % richer harvest keeps 97.9 % of towns at the same
  mesh node. The rule takes 1.1 seconds.
- **Limit.** A mesh node holds one town at most. At 30 to 45 people per km²
  the spacing has reached the mesh's 11.9 km, so denser land gains no towns.

## 3. How large: orders of centres

The freight network of the full world has 150,223 towns, 8,200 of them ports
with 6,563 roadsteads, 247,452 links by land and river and 7,274 sea lanes. It
builds in 3 seconds; the three competitions take 8 seconds.

| | Towns | Cities | Great cities | Metropolises |
|---|---:|---:|---:|---:|
| Count | 150,223 | 6,392 | 409 | 27 |
| Median spacing, km | 13 | 63 | 268 | 1,250 |
| Centres of the order below, median | — | 15 | 11 | 10 |
| Left without a centre in range | — | 2.3 % | 4.1 % | 2.4 % |

Sizes from trade alone, in one pass at year 3,000:

- **Largest town:** 1.06 million, 0.10 % of all people; 96 towns over 100,000,
  1,237 over 10,000, 3,040 over 5,000. The median town has 338 people.
- **Town dwellers:** 11.6 % of people, 5.8 % in towns over 5,000.
- **Rank and size:** slope −0.70 over the 75 largest and −0.82 over 3,000
  (−1 is the modern rule).
- **Water:** ports are 5.5 % of towns but 56 % of the 100 largest; towns on
  rivers over 300 m³/s are 4.8 % of towns but 68 % of the 100 largest.

**Against plain thresholds** (best sites first, each needing 60,000, 700,000
and 8 million people in reach): regions of equal size give capitals of equal
size, so the 75 largest fall off with a slope of only −0.20 and the largest
town has 192,000 people.

**Settings.** Each row changes one thing.

| Setting | Cities | Great cities | Metropolises | Largest | Ports among the 100 largest |
|---|---:|---:|---:|---:|---:|
| Chosen: exponent 1.3, ranges 5, 14, 45 h | 6,392 | 409 | 27 | 1.06 M | 56 % |
| Exponent 1.05 | 8,610 | 546 | 36 | 0.91 M | 66 % |
| Exponent 2.0 | 5,115 | 343 | 22 | 1.37 M | 43 % |
| Ranges × 0.6 | 11,369 | 772 | 51 | 0.52 M | 50 % |
| Ranges × 1.6 | 2,466 | 197 | 14 | 1.78 M | 43 % |
| No site bonus | 6,512 | 433 | 25 | 1.17 M | 47 % |
| No floors | 10,262 | 874 | 61 | 1.10 M | 57 % |

The ranges set how many centres there are; the exponent and the site bonus
matter little. With ranges × 0.6, 13 % of towns have no city in range.

**Freight costs** decide how concentrated the world is:

| Costs, land : river : sea | Cities | Great cities | Metropolises | Largest | Slope, 75 largest | Ports among the 100 largest |
|---|---:|---:|---:|---:|---:|---:|
| 50 : 7 : 1 | 5,436 | 238 | 10 | 3.20 M | −0.93 | 36 % |
| 12 : 3 : 1 (chosen) | 6,392 | 409 | 27 | 1.06 M | −0.70 | 56 % |
| 8 : 4 : 1 | 7,631 | 639 | 51 | 0.76 M | −0.66 | 62 % |
| 4 : 2.5 : 1 | 8,386 | 805 | 72 | 0.36 M | −0.47 | 53 % |
| Boats cost as carts, ships 2.5 times less | 9,230 | 1,001 | 91 | 0.29 M | −0.33 | 47 % |
| Chosen, but a landing costs 12 h | 7,131 | 523 | 31 | 0.96 M | −0.66 | 31 % |
| No seafaring | 5,209 | 490 | 44 | 0.56 M | −0.55 | 0 % |

Cheap water makes few, large centres and a steep fall of sizes; dear water
makes many small ones. The landing cost decides how many of the largest towns
are ports. Without seafaring, 74 of the 100 largest stand on big rivers.

**Roadsteads were needed.** In the first network every sea link ran from port
to port, so a long voyage paid each harbour on the way, and without the site
bonus only 2 % of the 100 largest towns were on a coast. With roadsteads 47 %
are ports: they grow large because of where they are, not because a bonus
says so.

**Shares.** With cities at 2 %, great cities 1 % and metropolises 0.4 %, the
largest town has 532,000 people and 2.4 % of people live in towns over 5,000.
With 6, 4 and 2 % it has 2.5 million and 11.2 %. The shares are the
calibration; the order of towns does not depend on them.

## 4. Who rules: seats and realms

With trade alone, 19 of the 20 largest towns were ports, nearly all at river
mouths, and all were "capitals". A separate competition for rule gives a
second kind of great town:

- **Seats:** 388 royal and 21 imperial. Of the royal seats 37 % are ports and
  35 % are great cities; 34 % of great cities are royal seats.
- **The top is mixed:** of the 100 largest towns 40 are ports and 80 are seats
  (26 both); of the 20 largest, 11 are ports and 15 are seats.
- **Imperial seats sit inland:** 17 of 21 are river ports, 3 are market towns
  on plains, 1 is a crossroads.

| Realm | Count | Area, km² (10 %, median, 90 %) | People (10 %, median, 90 %) | People inside | Detached pieces | Borders on divides |
|---|---:|---|---|---:|---:|---:|
| Kingdom | 388 | 31,000; 94,000; 399,000 | 0.84; 1.83; 5.49 million | 96.5 % | 7 | 32 % (chance 7.5 %) |
| Empire | 21 | 0.9; 2.4; 4.7 million | 16; 44; 73 million | 89.9 % | 0 | 23 % (chance 6.9 %) |

Kingdoms built from which city each town trades with were tried first and
rejected: 252 detached pieces among 202 kingdoms, and 11 % of borders on
divides. Trade areas interleave along rivers and coasts; rule needs the flood.

## 5. How old: history

A history of 3,000 years takes 66 to 88 seconds: 60 town steps, 12 steps of
trade and rule.

| Year | 250 | 500 | 1,000 | 1,500 | 2,000 | 3,000 |
|---|---:|---:|---:|---:|---:|---:|
| People, millions | 21 | 58 | 210 | 436 | 680 | 1,053 |
| Towns | 2,916 | 8,302 | 29,876 | 61,411 | 94,849 | 146,301 |

- **Ages:** a tenth of towns are under 350 years old, half under 1,330, a
  tenth over 2,300. Only 65 towns were ever given up: density only grows.
- **History changes the map.** Old towns keep their sites, so 83 % of town
  sites are those of one pass at year 3,000, and most cities are a different
  town of the same neighbourhood (18 % at the same node, 61 % within 30 km).
- **Age shows in rank.** Median age is 1,320 years for market towns, 1,440 for
  cities, 1,550 for great cities and royal seats, 1,750 for imperial seats and
  1,725 for the 100 largest towns. Among towns over 2,000 the rank correlation
  of age and size is 0.21.

**Memory.** Each step can start from nothing or from what each centre held.

| At year 3,000 | No memory | Full memory |
|---|---:|---:|
| Cities now | 6,347 | 6,354 |
| Former cities | 7,045 | 1,557 |
| Former great cities | 517 | 161 |
| Former royal seats | 415 | 96 |
| Former imperial seats | 49 | 12 |
| Towns under half their peak (peak over 5,000) | 1,310 | 129 |
| Median years a city has held its rank | 750 | 1,250 |

Without memory more towns have been cities than are cities, which is churn,
not history. With it, a former seat is rare enough to be worth a mark on the
map.

**Lag.** Without it, a town founded in year 2910 on an empty coast was a
capital of 312,000 people by year 3,000. With a 200-year lag, 14 towns are
under half the size their trade and rule call for, and 5 are over twice it.

Final sizes with trade, rule, memory and lag: the largest town has 1.19
million people, 138 towns are over 100,000, 12.8 % of people live in towns and
7.0 % in towns over 5,000. The rank-size slope is −0.63 over the 75 largest.

## 6. What kind

| Function | All towns | Great cities and above | 100 largest |
|---|---:|---:|---:|
| Market | 96,903 | 18 | 3 |
| Border town | 12,604 | — | — |
| River port | 11,080 | 222 | 55 |
| Frontier post | 8,797 | — | — |
| Sea port | 7,171 | 78 | 40 |
| Bridge, ford or ferry town | 5,658 | 8 | — |
| Border fortress | 2,518 | — | — |
| Crossroads | 954 | 75 | 2 |
| Fishing harbour | 538 | — | — |
| Pass town | 78 | — | — |

Marks, which a town can hold several of: 12,374 on a river that carries boats,
7,791 ports, 658 at a river mouth, 884 at a confluence, 1,087 at a head of
navigation, 16,768 on a kingdom's border, 11,903 on the frontier, 3,220 at a
meeting of three or more highways, 5,904 at a bridge, 2,707 at a ford, 199 at a
ferry. Each town also has a setting (plain, forest, mountains, coast, river
valley, marsh, island, steppe, hills, oasis, desert).

Routes fall into classes without a separate road model:

| Class | Carries | Land, km | of which by river boat | Sea lanes, km |
|---|---|---:|---:|---:|
| 4 | Great cities to metropolises | 127,000 | 86,000 | 120,000 |
| 3 | Cities to great cities | 507,000 | 128,000 | 67,000 |
| 2 | Towns to cities | 1,815,000 | 115,000 | 49,000 |
| 1 | Neighbours only | 2,286,000 | 68,000 | 80,000 |

Two thirds of the top class on land runs on rivers. Roads of class 2 and up cross
rivers at 3,020 fords, 7,017 bridges and 241 ferries.

**Passes barely exist.** Only 52 roads of class 2 and up climb 200 m above
their higher end; the 99th percentile is 31 m. The 12 km mesh has no passes to
find, and freight avoids mountains.

## 7. The gazetteer

One row per town: 146,301 rows and 25 columns, 18.7 MB as text.

- **Where:** node, longitude, latitude, elevation, river discharge, setting.
- **How large:** people now, people of its market, peak and the year of it.
- **How old:** founding year; the years it became a city, great city,
  metropolis, royal seat and imperial seat.
- **What kind:** order of trade, seat, function, marks.
- **Whose:** its city, great city and metropolis; its kingdom and empire.

The ten largest:

| People | Order | Seat | Function | Founded | Marks |
|---:|---|---|---|---:|---|
| 1,192,689 | Metropolis | | Sea port | 140 | River mouth |
| 1,056,321 | Metropolis | Royal | Sea port | 880 | River mouth |
| 945,490 | Metropolis | Royal | Sea port | 20 | River mouth, bridge |
| 938,123 | Metropolis | Royal | Sea port | 450 | River mouth, bridge |
| 922,387 | Great city | Imperial | River port | 50 | Bridge |
| 902,894 | Metropolis | | Sea port | 1590 | River mouth |
| 893,392 | Metropolis | | Sea port | 1450 | River mouth, crossroads |
| 753,336 | Metropolis | | Sea port | 1500 | River mouth, bridge |
| 725,100 | Metropolis | Royal | Sea port | 1690 | River mouth, bridge |
| 628,241 | Great city | Imperial | River port | 740 | Confluence, crossroads |

Pictures (kept locally): `gazetteer-world.png`, `gazetteer-region.png`,
`gazetteer-close.png`, `gazetteer-ages.png`, `gazetteer-history.png`.

## 8. Does it hold?

**Runs repeat exactly** (sites, orders, history).

**A 3 % richer harvest moves a great deal.** Share of each kind found again at
the same node (and within 30 km):

| | One pass at year 3,000 | History, 50-year steps | History, 10-year steps |
|---|---:|---:|---:|
| Towns | 97.9 % | 83.4 % | 78.3 % |
| Cities | 72 % (84 %) | 23 % (62 %) | 19 % (60 %) |
| Great cities | 68 % (73 %) | 24 % (33 %) | 19 % (31 %) |
| Royal seats | — | 27 % (36 %) | 22 % (32 %) |
| Of the 100 largest, shared | 74 | 23 | 20 |
| Towns over 5,000 within 10 % of their size | 44 % | 8 % | 7 % |
| People under the same royal seat | — | 16 % | 14 % |
| Founding year, median change | — | 60 years | 90 years |

Competition picks one of several near-equal neighbours, and history carries
each early pick forward. Finer steps do not help. Plain thresholds are worse
at the top (37 % of great cities and 23 of the 100 largest in one pass).
Evans and Rivers found the same in the Greek case: which site wins is
contingent, that some site nearby wins is not.

**Pins are local.** An ordinary market town of 374 people pinned as a royal
seat became one, ruling 1.61 million people, and grew to 16,478. A town pinned
where there was none stands from year 2200. Beyond 1,000 km, 99.5 % of people
keep their royal seat; over the whole world 99.7 % of cities stay and 99 of
the 100 largest are the same.

**A thin world has towns but few realms.** One eighth of the capacity gives
25,655 towns, 1,365 cities, 69 great cities and 5 metropolises, but only 32
royal seats, no imperial seat, and 49 % of people in a kingdom. The floors are
fixed numbers of people.

## What this settles

| Part | Recommended | Why |
|---|---|---|
| Time | Arrival year and growth curve | Any year in one flood; founding years follow |
| Town sites | Best sites first, a fixed number of people within reach | Works in thin worlds; spacing follows density; matches England |
| Cities | Competition for trade over a freight network with roadsteads | Sizes grade by themselves; ports and river towns win by position |
| Capitals | A separate competition for rule; realms by flood | Capitals differ from trade ports; realms are compact |
| Age | History in steps, full memory, lagged size | Founding years, ranks held, former seats |
| Kind | Function from how trade arrives, plus marks | Needs no extra model; gives a road hierarchy |
| Storage | The gazetteer is a saved build; pins are the editing tool | A small change of settings is a new history; a pin is local |

Changes to earlier recommendations:

- **State levels:** the open-decisions report picked seats in kilometres from
  smoothed density. Seats from a competition for rule are recommended instead;
  the areas stay bottom-up floods. There are now 388 kingdoms holding 96.5 %
  of people and 90 % of settled land, against 512 on 90 % of settled land.
- **Fullness:** an age is now a setting that is read directly. A target
  population can be solved for a year without repeated runs.
- **Before the civilization slice:** the town threshold and the port problem
  are solved here; a sea reach for states is still open.

Problems found that a slice must solve:

- **Settings re-roll history.** Any change of a people's numbers gives other
  capitals. The gazetteer must be stored and edited with pins, not regenerated.
- **Floors are fixed numbers of people,** so thin worlds lose their upper
  orders and realms.
- **A position is a mesh node,** 12 km apart. The river bank, harbour or hill
  is for the regional step.
- **No passes** at mesh scale; pass towns need regional relief.
- **Only growth.** No plague, war or failed harvest, so few towns are given up
  and decline comes only from competition.
- **The top trade towns are all river-mouth ports.** This follows the freight
  ratios and the landing cost.
- **Rule stops at the shore.** Island cities form their own small kingdoms or
  none; 3.5 % of people are outside any kingdom.
- **No resources and no wonders,** so no mining towns or pilgrim towns.

## Limits

- One world, one seed, one people. Constants are a prototype's, set to give
  about ten centres per centre above and plausible sizes, not fitted.
- Earth anchors are few. A table of city sizes for 1300 could not be retrieved,
  so counts of large towns are not compared.
- The freight graph charges coasting past each roadstead's waters; open-sea
  shortcuts are not modelled.
- The 3 % test changes all farm yields at once.
- No product code, schema or test was written.

## Sources

- Harris, B. and Wilson, A. (1978). Equilibrium values and dynamics of
  attractiveness terms in production-constrained spatial-interaction models.
  *Environment and Planning A* 10: 371–388.
- Rihll, T. and Wilson, A. (1987). [Spatial interaction and structural models in
  historical analysis](https://isidore.science/document/10.3406/hism.1987.1300).
  *Histoire & Mesure* 2.
- Evans, T. and Rivers, R. (2017). [Was Thebes necessary? Contingency in spatial
  modeling](https://www.frontiersin.org/articles/10.3389/fdigh.2017.00008/full).
  *Frontiers in Digital Humanities* 4:8. Also the source of the two citations
  above and of Bevan and Wilson (2013), *Journal of Archaeological Science* 40.
- Centre for Metropolitan History:
  [about 600 towns in England in 1300](https://archives.history.ac.uk/ihrcms/cmh/assets/sites/history.ac.uk/files/EoA_Report_Results.pdf),
  and the [gazetteer of markets and fairs to 1516](https://archives.history.ac.uk/cmh/gaz/fullintro.html).
- [List of largest cities throughout history](https://en.wikipedia.org/wiki/List_of_largest_cities_throughout_history):
  Hangzhou in 1300 after Chandler (432,000) and Morris (up to 1.5 million).
- Seen in summary only: Britnell's 15 % of England's people in towns around
  1300 (Cambridge Urban History of Britain);
  [under 13 % of Europeans in towns over 5,000](https://www.statista.com/statistics/1304890/urbanization-europe-1800/);
  freight ratios after Scheidel's ORBIS (sea 1, river 5 to 10, wagon 52) and a
  ratio of 1 : 4 : 8 quoted for 14th-century England.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `settle.py` (time, towns, freight graph, competition),
`s1_sites.py`, `s2_sizes.py`, `s2_freight.py`, `s3_history.py`, `s4_types.py`,
`s5_draw.py`, `s6_tests.py`, `s6b_steps.py`, with results, the gazetteer and the
pictures under `out/s`.
