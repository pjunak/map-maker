# Decisions: Living world

How the land is covered and how a history is generated on it: what is used, what was rejected
and why, and what would reopen each question. The dated reports are in the
[research index](../research/living-world/README.md), the accepted decisions are
[ADR-0157 to ADR-0175](../adr/README.md). How to use what is built is in the
[history guide](../world-history.md); what is planned is on the
[board](../strategy/living-world/work/README.md#board).

## What holds now

**A history is a build of its own.** `map-maker history build` takes one scenario and one finished
planet build and writes a separate directory; the planet stays as it is. Everything in it is a
hypothesis about a drawn world
([ADR-0157](../adr/0157-a-generated-history-is-a-scenario-build-beside-the-planet.md)). It steps by
century from the year 100 to 3000. Each century reads only the snapshot before it, and every draw
is a hash of an identity, a year and a named salt. So a build repeats and can continue from any
century ([ADR-0161](../adr/0161-one-loop-per-century-over-snapshots.md)). What happened is kept as
entities, events and facts
([ADR-0158](../adr/0158-history-is-a-record-of-entities-events-and-facts.md)).

**What the rules are fitted to.** They were found on a research prototype and ported module by
module. The Earth data behind them:

| Data | Used for |
|---|---|
| Bosker, Buringh and van Zanden: 793 cities, 800 to 1800 | plunder, capitals, self-rule, faith |
| Buringh: European towns, 700 to 1800 | growth, shrinking and recovery of towns |
| Seshat databank | life, size and succession of states |
| Correlates of War | risings of dependencies and who won them |
| Castles of OpenStreetMap on Copernicus GLO-90 heights | where strongholds stand |
| Wikidata: 1,162 sieges, 3,531 battles | how long a war lasts |

Most of it is European. The rules at their defaults are that fit; a race, an override or an entry
of the owner is a declared departure from it
([ADR-0163](../adr/0163-races-are-multipliers-on-the-fitted-rules.md)).

**How close a whole history comes** (3.2 million nodes, years 100 to 3000,
[report](../research/living-world/2026-11-20-the-whole-history.md)). "References" are three
histories of the prototype that differ only in their seeds.

| Figure, a century unless said otherwise | Earth | History | References |
|---|---:|---:|---:|
| Towns plundered, % | 4.8 | 5.0 | 4.8 to 5.1 |
| Place kept by a plundered town after 1, 2, 3 centuries | .79, .64, .56 | .81, .64, .58 | |
| Towns under a large state, % | 64.9 | 71.3 | |
| Of those, no longer under one a century later, % | 11.3 | 13.1 | |
| Capitals that lose the court, % | 17.0 | 21.8 | |
| Kingdoms of 10 million or more that grew, % | 26.1 | 22.5 | |
| The same that lost a half to four fifths, % | 6.5 | **14.3** | 10.6 to 11.3 |
| Unions of crowns that break up, % | 15.0 | 14.0 | |
| Towns whose rule changes faith, % | 2.7 | 4.2 | |
| Towns within 300 km of a frontier of faith, % | 12.5 | 9.1 | |

- In the year 3000 the world has 967 million people, 135,318 towns (1,066 of 10,000 people or
  more) and 485 kingdoms, 224 of them clients. There are 8 kingdoms in the year 100, 92 in 1000
  and 223 in 2000.
- The bold figure is the clearest miss: great kingdoms fall too far, too often. The other known
  misses stand under "Open" in their sections.
- The owner's rule: no figure is fitted further unless the miss shows on the map. The figures are
  a report; they fail no build
  ([how they are read](../strategy/living-world/rules.md#figures-to-keep)).
- The build took 27 minutes and 5.6 GB of memory and wrote 648 MB. The potential solve takes about
  85 % of the time ([kingdoms](#kingdoms-courts-and-houses)).

**Limits of the evidence.** One drawn world, few seeds, mostly Europe. A whole history is chaotic:
event totals of one build cannot judge a rule. A rule is judged on what it touches directly, or on
several seeds against the spread between them.

**Researched, not built:** disasters (LW-E3), several races and traits other than 1 (LW-H1,
LW-H2), strongholds on local ground (LW-I7), a world already full at the start (LW-B11).
**Decided, not built:** the town key by mesh node
([record](#the-record-and-its-identities)) and the strict reach of a kingdom
([kingdoms](#kingdoms-courts-and-houses)).

## D34 — land cover as continuous fields with classes on top; tree instances on nested world-fixed cells

**Used.** Land cover is four continuous fields: trees, grass, bare ground and wetland. 21 classes
are drawn on top of them (`pipeline/planet_cover.py`,
[ADR-0168](../adr/0168-land-cover-is-a-derived-layer-of-continuous-fields.md)). Trees and map
symbols are points worked out from cells fixed on the world (`pipeline/planet_instances.py`,
`adapters/map_instances.py`,
[ADR-0169](../adr/0169-instances-stand-on-nested-world-fixed-cells.md)). Regional things keep one
identity at every zoom, decided at one level
([ADR-0170](../adr/0170-regional-units-have-world-fixed-identity-and-one-deciding-level.md)).

**Why.** Cover must be a property of the world, not of a picture.

- At one map level a forest's border stays put whatever the pixel size: an overlap of 0.997.
- Between levels it moves by less than one spacing of the coarser mesh (median 0.14 and 0.28 of
  it). Finer ground changes the answer, so each level keeps its own cover.
- Overlapping windows hold identical trees. A coarse view shows an exact part of a finer one, at
  0.98 to 1.01 of the density asked.
- The smallest cells are 4.49 m (level 21), with at least 3 m between trees. 429,000 trees are
  placed a second. Single trees are drawn on local maps of 5 m a pixel or finer.
- River belts are a meander's wavelength wide: 53 m for each square root of m³/s.
- Thinning and ordering need hashes of their own. With one hash for both, density drifts by up to
  30 %.

**Rejected.**

- *Recursive Wang tiles:* they tile a plane, not a sphere.
- *Simulated competition between plants:* on a map it mostly buys clumping.
- *Classes first, fields after:* borders then jump with the pixel size.
- *One cover for every level:* a 300 km window would need 613 local tiles. Averaging over 500 m
  halves the differences, but takes a tenth of the local forest off its own relief.
- *Stored instances* and *trees or villages moved by the relief of a window:* the first is too
  large, the second depends on the request.

**Open.**

- On a 12 km mesh only a quarter of Earth's wetlands are found.
- 12 to 21 % of forest symbols differ on the next finer level, all at forest margins. In dry
  country nine tenths of riverside trees differ, because each level draws more rivers.
- Two overlapping windows agree in cover to a few thousandths, not exactly: terrain position
  reads averages from beyond the window.
- Not modelled: clearing by people (LW-I4), soils, natural clumping, species, slope aspect.

Evidence: [land cover and tree instances](../research/living-world/2026-11-10-land-cover-and-tree-instances.md),
[regional units](../research/living-world/2026-11-10-regional-units-and-local-detail.md).
**Reopen** for a map that needs species or parcels, or when people clear land.

**Natural features** (`world features`) use the same idea: 4,289 features on the planet of 3.2
million nodes, in 42 seconds and 3.2 GB. Generated rivers are not among them (LW-I6): their identity
does not yet survive a change of level.

## D35 — generated civilization: staged growth on the planet mesh, kingdoms before towns, one step a century

**Used.** People grow on the planet mesh from homelands. In each century kingdoms are settled
first, from where people live; courts, wars, towns and faith follow. The stages and their modules
are in the [rules](../strategy/living-world/rules.md).

**Rejected as a whole** ([survey](../research/living-world/2026-11-10-vegetation-and-civilization-survey.md),
[realms first](../research/living-world/2026-11-10-realms-first.md)):

- *Placing everything in one pass.* Regular patterns, no old cores, and a history that has to be
  told afterwards.
- *States that grow from a contest of cities.* 45 % of people traded with a great city in another
  kingdom, and borders ran through dense land. With kingdoms first, 53 % of borders follow divides,
  against 34 %.
- *Kingdoms from natural regions alone.* Ten realms for the whole planet.
- *Steps shorter than a century for kingdoms.* The political map has no memory. Every step draws
  it again and explains the difference as wars and falls. Over 1,000 years decade steps ended 352
  kingdoms and century steps 156, in the same world of people
  ([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#could-history-run-in-shorter-steps)).

**Reopen** if play needs kingdoms that change inside a century by their own rules. That needs a
political model with memory, not a shorter step.

### The record and its identities

**Rule.** An identity is a hash of what the thing is: its kind, the cell of about 2.3 km where it
began, and the century it began in. Wars and raids are keyed by who acts and the way they take;
sacks by their cause and the town. No event's identity holds its date.

**Why.** A note, a name and a pinned card hang on an identity. It must not change because something
else was added, or was worked out in another order.

**Decided by the owner, not built**
([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#what-identifies-a-thing)):
*a town is keyed by its mesh node alone.* Today two towns founded in one century in one cell stop
the build. 1,211 pairs of land nodes share a cell at 3.2 million nodes, and a history on 800,000
nodes stopped in 2100. A town founded again on its old site is the same town; that holds already.

**Rejected:** a counter by rank (removing one twin hands its key and its notes to the other); a hash
of stored coordinates (2.9 of 3.2 million nodes change when they are worked out again).

**Rule for entries.** What the owner sets is imposed forward in time, and the history is generated
around it. Of two overrides the narrower scope wins, then the later one in the file. Each entry
reports its fate: honoured, in part or overridden
([ADR-0159](../adr/0159-one-scenario-document-with-overrides-and-authored-events.md),
[ADR-0172](../adr/0172-entries-have-an-order-and-report-their-fate.md)).

**Open.** An [outside view](../research/living-world/2026-12-03-outside-view-on-the-living-world.md)
proposes that two overrides of equal scope are reported as a conflict, so that reordering a file
changes nothing. The owner decides.

### Ground and people

**Rule.** People spread over land by what it can feed and by hours of travel. Arable land carries 55
people a km²; that figure is a declared calibration. Travel is 5 km/h on foot, by boat on rivers of
100 m³/s or more, and by sea. Homelands are the best place of each large landmass and the best
places far from those: eight on the reference world. Land below the most people it ever held
regrows at 2 % a year.

Two kinds of trouble strike: 12 lean spells a century (radius 600 to 3,000 km, 50 to 220 years) and
3 pestilences (15 to 50 % die, as far as 150 to 2,000 hours of freight carry them).

**Why.**

- A mesh of 800,000 nodes and one of 3.2 million agree on people within 4 %.
- Which town leads is fragile. One pass and eight epochs of growth share 93 % of town sites but
  only 26 of the hundred largest towns. A harvest 3 % richer keeps 97 % of people in the same
  kingdom and 23 % of cities on the same site. So a history is a stored build that is edited by
  entries, never one that is built again.
- 2 % a year is Europe's regrowth from 1400 to 1500: from 74 to 96 % in a century.
- Troubles leave the world 11 % below an untroubled one. A place ends a century a tenth lower 11 %
  of the time.
- Travel by sea raises the world's people by 20 to 38 %, mostly because sailing along a coast is
  faster than walking, not through new islands.

**Rejected.** Scaling the capacity of the land alone to choose how full the world is: thin worlds
lose their towns.

**Open.** Filling the world to a chosen number of people by a chosen year was recommended and is not
built (LW-B11). A pestilence kills in town and country alike, and nobody moves between towns.

Evidence: [civilization on the mesh](../research/living-world/2026-11-10-civilization-on-the-planet-mesh.md),
[open decisions](../research/living-world/2026-11-10-living-world-open-decisions.md),
[troubles and falls](../research/living-world/2026-11-11-troubles-and-falls.md).
**Reopen** for farming data that give another capacity, or when people move between places.

### Towns and markets

**Rule.** Markets are placed best site first, wherever 5,000 people live within 10 hours. That is
England's pattern of about 1300. Trade flows between them by size and hours of travel (Harris and
Wilson's model), and trade sets a town's size. Each town carries a *fortune*, a factor on its own
size drawn from its place and the century. Towns grow slowly and shrink a little faster (80 and 60
years). Deserted sites are resettled before new ones are opened.

**Why.**

- 94 of the 100 largest towns stand on a navigable river.
- Against the median, the lowest tenth of towns falls to 0.59 of its size in a century and the
  highest grows by 1.57 (Europe 0.54 and 1.67).
- Of towns that lost a third of their place, 7 % regain it within a century (Europe 8 %).

**Rejected.**

- *Fortune as a stronger pull on trade:* one town's turn then reshuffled all others.
- *Towns on rings of mesh cells:* their number followed the mesh.

**Open.** 35 % of towns end under half of their best size (Europe 22 %). The cause is the fortune,
which turns without a reason, so a page cannot say why a town fell.

Evidence: [settlement gazetteer](../research/living-world/2026-11-10-settlement-gazetteer.md),
[towns that recover](../research/living-world/2026-11-11-towns-that-recover.md).
**Reopen** when fortunes get causes (a silted harbour, a mine, a fair).

### Kingdoms, courts and houses

**Rule.** Kingdoms are settled afresh each century. A seat needs 300,000 people within 140 hours of
rule, and seats stand that reach apart. Land goes to the court whose rule arrives first. Rule is
slowed in empty land and ends at six reaches. A kingdom of this century is the heir of the one whose
land it holds.

- *Courts.* A court adds half of a capital's greatness. That comes over 300 years and leaves over
  150. A capital that sits stays while it lies in its kingdom; a kingdom without one sits in the
  greatest old seat of its land.
- *Houses.* A ruling house lasts 170 years in the median. Its fall may move the court, frees the
  clients and may break a union.

**Why.**

- Without memory 97 % of people stay in the same kingdom when the harvest is 3 % richer. With elder
  seats first it was 77 %.
- About 10 % of kingdoms end in a century, and empires last 200 years in the median, like Earth's.
- Former capitals keep 75, 61 and 57 % of their people after one, two and three centuries (Earth
  78, 62 and 53 %).
- The sovereign over a place changes 0.62 to 0.64 times a century (Earth 0.62).

**Rejected.**

- *A stronger, faster court:* a town that won one grew by 131 % in the century, where Earth's grew
  by 21 %.
- *A capital must stand well inside its borders:* 323 of 372 moves inside a lasting kingdom only
  followed a border that had come near.
- *A sack when a house falls:* real capitals that kept their court were plundered like any other
  city, 4.3 against 4.6 %.
- *A kingdom is weak in the century its house fell:* it falls under a neighbour for one century and
  is free again. The setting `STRIFE` stays at 1, which is off.

**Open.**

- *Strict reach.* A kingdom takes one link of the mesh beyond its limit, at any cost: 7.2 % of
  ruled places on one map. The strict rule is decided and not built; it takes 5.3 % of ruled land
  and 0.9 % of ruled people. Markets and the founding of faiths overshoot in the same way
  ([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#how-far-a-kingdom-rules)).
- *A kingdom without land.* A seat can be chosen where nobody may rule: one in 4,264
  kingdom-centuries.
- *Speed.* The potential is solved from nothing twice a century. A factorisation in kernels of our
  own is estimated to cut a history from about 21 minutes to between 2 and 5.5
  ([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#the-potential-solve)).
  Today's solve also gives other bytes with another number of threads.
- A few houses rule over a thousand years (4 of 3,606): the tail of the drawn lives, not a defect.
- Courts return to a former capital too often (15 to 38 % by measure, Earth 2 to 4 %). Too few
  houses end young (20 %, Earth 29 %). Nearly every large town is a capital (7 in 10, Earth 47 %),
  and capitals of all kingdoms are too many.

Evidence: [realms first](../research/living-world/2026-11-10-realms-first.md),
[former capitals](../research/living-world/2026-11-11-former-capitals.md),
[steadier courts](../research/living-world/2026-11-11-steadier-courts.md),
[ruling houses](../research/living-world/2026-11-11-ruling-houses.md),
[house falls](../research/living-world/2026-11-11-house-falls.md).
**Reopen** courts if the map shows capitals that wander.

### Relations, wars and peace

**Rule.** A kingdom that presses with twice a neighbour's people makes it a client. It keeps the
client down to 0.6 of that, and as long as its own house stands. A bloc of 8 million people and 3
kingdoms is an empire. Small neighbours stand together in leagues, whose members never fight each
other. Trade across a border keeps 0.8 inside a bloc, 0.7 to an ally, 0.5 to a neutral and 0.2 to an
enemy.

Wars come from changes of the map: land that passes to another kingdom was conquered, yielded,
united or partitioned.

- *Yielding.* A kingdom yields to a crown with twice its people: no storm, no plunder on the march.
  It never yields to another faith. In divided land it yields on terms.
- *A conqueror moves in.* He moves his court into the largest town he stormed when its trade is at
  least half of his capital's.
- *Partition* is a war only for the parts an enemy took.
- *Cost.* A plunder costs a town 0.1 to 0.55 of its trade (in logs): half of it in that century, 0.6
  of what is left in each later one. It fades by 5 % a century.
- *Length.* A war has marches, seasons, battles and sieges. An army goes 20 km a day; a siege lasts
  47 days in the median ([plan of a war](../strategy/living-world/rules.md#the-plan-of-a-war)).

**Why.**

- With the overlord tied to his house, 72 to 74 % of break-ups come when the house falls, and
  everything else keeps its fit.
- Before yielding, all 103 and 96 capitals taken by force in two worlds were plundered, though the
  taker had 18 to 22 times the loser's people.
- A town that wins a court is now plundered in 9 to 12 % of cases (Earth 16.7 %, from 8 of 48).
- A quarter of raids ran between members of one league until they stopped being rivals.

**Rejected.**

- *Yielding only to five times the people:* much the same, with one more number to choose.
- *Wars of faith twice as harsh:* they add little plunder and put it where Earth has none.
- *Borders moved by a rival's pressure:* it moves land in 59 % of rivalries, and the land goes back
  when the rivalry ends. Relations are worked out twice a century and never move a border.

**Open.**

- Great kingdoms lose a half to four fifths of their people too often (14.3 %, Earth 6.5 %), and
  break up all at once.
- Towns outside large states change hands too often and are plundered more than Earth's (3.5
  against 2 %).
- Leagues were not checked against Earth. No rule forms a coalition against an aggressor; that
  waits for races (LW-H2). Nobody invades from outside the map. Deaths in war are set to zero.

Evidence: [wars and unions](../research/living-world/2026-11-11-wars-and-unions.md),
[costly wars](../research/living-world/2026-11-11-costly-wars.md),
[a conqueror moves in](../research/living-world/2026-11-13-a-conqueror-moves-in.md),
[small states and pacts](../research/living-world/2026-11-13-small-states-and-pacts.md),
[kingdoms that yield](../research/living-world/2026-11-18-kingdoms-that-yield.md).
**Reopen** for data on leagues, or for a history whose large states visibly flicker.

### Raids and strongholds

**Rule.** A kingdom sends one raid a century for every 3 million people, shared among its neighbours
by the length of the border. A rival always raids, a neutral neighbour with the chance 0.9. A raid
is made only as the raider matches what the other side stands with, itself or its league; kingdoms
under 2.1 million people raid that much less often. Two raids over one border go at least 150 km
apart. A raid meets the strongholds on its way, then takes one prize by worth and luck. A capital
counts for a hundredth of a town of its size.

A stronghold stands behind the strongest barrier within 30 hours' march of the border: a pass, a
landing, seldom a river. Only a divide that adds 70 hours to a march counts as a pass. With no
barrier the first town on the way is the stronghold. A sited one holds 0.6 of the time, an open one
0.4, a capital 0.9. It is a ruin after 3 centuries without a raid.

**Why.**

- Strongholds turn back about half of the raids and cut plunder from 7.3 to 4.2 % of towns a
  century (Earth 4.8 %). A capital is plundered in 4.2 % of centuries (Earth 4.3 %, anything from
  2.3 to 7.9 % fits).
- 54 % of strongholds stand where one stood a century before. Sited afresh, 28 % did.
- The 70 hours keep 21 of 22 real passes and only 7 of 34 gentle watersheds.

**Rejected.**

- *A chance of plunder near a hostile border,* or *for every town within reach of a raid:* the
  first has no army behind it; the second plunders 8.9 to 12.9 % of towns, in clumps.
- *A raid for every border:* dividing the land then multiplies raids, and joining it ends them
  (plunder falls to 1.5 %).
- *A higher threshold for passes:* at 100 hours two in five real passes are lost.
- *A fortress on the pass itself:* of 411 real passes, 5 have a castle within 1 km.

**Found and not built: a stronghold's place on local ground** (LW-I7). The mesh knows a place to
about 12 km. Castles on Earth's heights, checked on local maps, give this rule:

1. *Hill or river.* Go to the nearest water within 1 km (2 km where the relief is 100 m or more).
   Take the highest ground within 300 m of it, if that is at least 5 m above the water.
2. *Landing.* Take the most seaward shore within 2 km. A port stands at a stream mouth within 3 km.
3. *Divide.* Take the valley below the pass: the first place 1 to 20 km down where the valley falls
   less than 40 m/km, a third of the ground is open and the stream drains 50 km². The median is
   9.7 km and 405 m below the pass.
4. *The shore* comes from the product's own test of land and sea (`Coastline.contains`), not from a
   picture. Local maps bend the coast by 5.5 km in the median, 20 km at most.
5. Work it out once and keep it: about 100 seconds a cell, 31 hours for 1,155 strongholds.

Rejected there: the highest ground within 1.5 km (too high, too far from water); a place that faces
the raiders' way (21 % would stay from one century to the next).

**Open.**

- On local maps 930 towns, 916 of them ports, have their place in the sea. No layer of villages or
  sites tests the shore yet.
- One divide stronghold in three stands at no pass. The chances 0.6, 0.4 and 0.9 are choices; no
  Earth figure exists.
- Large towns are plundered too seldom (50,000 people or more: 5 to 10 %, Earth 12.6 %), and so are
  towns plundered the century before (12 to 14 %, Earth 19.6 %).
- A stronghold built in a century can turn back a raid of the same century, so a few outcomes depend
  on the order in which raids are worked out.

Evidence: [raids and strongholds](../research/living-world/2026-11-11-raids-and-strongholds.md),
[sited strongholds](../research/living-world/2026-11-12-sited-strongholds.md),
[divides that are passes](../research/living-world/2026-11-12-divides-that-are-passes.md),
[capitals and plunder](../research/living-world/2026-11-13-capitals-and-plunder.md),
[raids in a divided world](../research/living-world/2026-11-13-raids-in-a-divided-world.md). On
local ground: [sites for defence](../research/living-world/2026-11-11-sites-for-defence.md),
[strongholds on local ground](../research/living-world/2026-11-12-strongholds-on-local-ground.md),
[at the shore](../research/living-world/2026-11-12-strongholds-at-the-shore.md),
[the shore of local maps](../research/living-world/2026-11-12-the-shore-of-local-maps.md),
[below the pass](../research/living-world/2026-11-12-strongholds-below-the-pass.md).
**Reopen** when local sites are drawn and look wrong.

### Faith and division

**Rule for faith.** Every place has a belief and every court a creed. Six faiths are founded
between 500 and 1900, and four schisms split from them between 1800 and 2700. A faith takes the
people within 40 hours of its founding place and its word goes 200 hours a century. People take
their court's faith (0.6 a century from the old ways, 0.3 from another faith). A court turns when
0.6 of its people believe something else. A frontier of faith adds 40 hours to rule. Towns of 5,000
people become seats, 120 km apart; high seats stand 300 km apart.

**Why.** Schisms raise the towns near a frontier of faith from 4 to 10 % (Earth 12 %). Without the
40 hours 22 % of the towns whose rule changed faith changed back in the next century; with them 4 to
5 % (Earth 4.3 %).

**Rule for division.** Land is disposed to small states where 80,000 people live in towns of 2,000
or more on rivers of 300 m³/s, within 150 km, a century before. Once disposed, it stays so. There
seats may stand as close as 0.3 of a reach.

**Why.** In Europe 73 % of cities on navigable rivers governed themselves, against 39 % elsewhere,
and 97 % still did a century later.

**Rejected.**

- *Seats closer everywhere:* empires end. Their share of people falls from 64 to 37 or 16 %.
- *A smooth random field for division:* a page could give no reason for it.
- *A faith of self-rule as the cause:* of 58 courts subjected in wars of faith 45 were then
  self-governing. With river towns it is 8 of 50.
- *A threshold of 50,000 people, a disposition that lapses, divided land that is harder to
  subject:* each fitted worse.

**Open.**

- A change of rule to another faith is too gentle: 11 to 12 % of its towns are plundered, Earth's
  20 %. Wars of faith do little by themselves, about five a century.
- High seats are too many (20 %, Earth 11 to 17 %), and faiths have no content.
- Self-rule and division are one thing here. The rule rests on Europe, spreads slower than it did
  there (2 against 16 % a century), and knows no moment when a town wins its freedom.
- Plunder stays level with division; Earth's falls. The pace of conversion rests on two summaries.

Evidence: [faith and division](../research/living-world/2026-11-13-faith-and-division.md),
[frontiers of faith](../research/living-world/2026-11-13-frontiers-of-faith-and-authored-situations.md),
[self-rule by river towns](../research/living-world/2026-11-18-self-rule-by-river-towns.md).
**Reopen** for data on self-rule from outside Europe.

### Unions, risings and clients

**Rule.**

- *A union* set by an entry takes every kingdom whose heart lies in its land. It outlasts the entry
  while its house stands. When the house falls it breaks with the chance 0.35.
- *Annexation.* A client of two centuries whose heart lies within 500 km of its overlord's is
  absorbed, in divided land too.
- *Provinces* of a merged kingdom rise with a chance of 0.3 a century, from 400 km from the court
  and in full beyond 600 km. One rising in two succeeds.
- *Clients* rise with a chance of 0.3, from 600 km and in full beyond 1,200 km, and 0.2 more under
  an overlord of another faith. Strength decides who wins.
- *Unrest* plunders towns far from their own court, over the same 400 to 600 km: a chance of 0.2 for
  a town of 20,000.

**Why.**

- 14 % of unions break up in a century (Earth about 15 %).
- Clients win 26 to 27 % of their risings (Earth 25 % of 57 wars).
- With provinces that rise, a town leaves a large state in 10 to 11 % of centuries (Earth 11.3 %;
  6 % before).

**Rejected.**

- *Annexation at any distance:* one kingdom of 212 million people, and 43 % of towns more than 500
  km from a capital (Earth 9 %).
- *A set chance of success for clients:* strength alone gives Earth's share.
- *Unrest in the lands of clients* (`UNREST_LORD` is 0): risings replaced it, with an army and a
  cause.
- *Clients rising more in divided land* (`REVOLT_FREE` is 0): it fits as well, but no data ask for
  it.

**Open.**

- Breaking away seldom lasts: 71 to 88 % of free provinces are clients of the old crown a century
  later. A rising that is put down leaves nothing behind.
- The only causes are distance and faith.
- 22 of 1,606 risings left a freed client without enmity to its old lord.

Evidence: [kingdoms that merge](../research/living-world/2026-11-13-kingdoms-that-merge.md),
[annexation with a reach](../research/living-world/2026-11-14-annexation-with-a-reach.md),
[provinces that break away](../research/living-world/2026-11-18-provinces-that-break-away.md),
[clients that rise](../research/living-world/2026-11-18-clients-that-rise.md).
**Reopen** when the temperament of rulers (LW-D1) gives risings a cause.

### Disasters and harm

**Rule for harm.** Every harm is judged on its own day against the wards of that day. An army whose
storm is turned away has spent its days; a raid goes on to its next prize. Each cause that plundered
a town has its own row. The harms of one century add up with less and less weight: the first in
order of date counts whole, the second half, the third a quarter
([ADR-0162](../adr/0162-events-act-through-shared-levers.md)).

**Why.** Judged by whole centuries, a ward from 1470 on changed the harm of a storm in 1453. The
owner wants several scars to be worse than one and never a catastrophe. Two or more lasting losses
in one century come about 110 times in 3,000 years, against about 5,900 single ones. On three seeds
the change moved no figure of a whole history by more than 1.1 errors, and it takes 0.1 to 0.3 % of
the people in towns. Single towns do change: on two of the three seeds a tenth of them has another
kingdom in 3000.

**Rejected.** Wards for whole centuries; one lasting loss a century and the rest forgotten; a second
pass over a fixed schedule; an engine of resumed armies.

**Rule for wards.** A ward spares a town the harms it lists, in the years it lists, and can hold its
size in a band. It is an entry, so its fate is reported, and a harm turned away leaves a `spared`
row.

**Disasters: researched, not built** (LW-E3).
[The report](../research/living-world/2026-11-19-disasters-for-the-living-world.md) gives a schedule:
380 earthquakes, 341 floods, 26 eruptions and 9 sea waves a century, placed by the world's own
plates, volcanoes, rivers and coasts. 3,000 years have 22,677 events, within 7 % of the rates asked.

**Open.** The planet build stores no plates; they are worked out again in 15 seconds. Small
earthquakes miss towns on 12 km cells. An earthquake and its sea wave are not tied together. When
disasters run, the fit of towns must be read again.

### Races

**Rule.** A race is a set of ten multipliers on the fitted rules: aggression, loyalty, separatism,
unity, economy, seafaring, lifespan, fertility, zeal and openness. Every place would hold shares of
several peoples. **Not built:** a build refuses any trait other than 1, a habitat of a race and
more than one people. Only the formula of residents can read a lifespan already.

**Why it can work** ([several races](../research/living-world/2026-11-19-several-races-in-one-history.md)).
Three peoples with all traits at 1.0 reproduce the history of one people exactly. Most traits move
their own figure the stated way: unity 2 gives 3.8 times the people in a kingdom, separatism 2 gives
3.2 times the kingdoms.

**What did not hold.**

- No trait moves one figure alone: 1 to 17 of the other 23 moved with it.
- Peoples stay where they first arrived. Default homelands never meet; where the owner interleaves
  four peoples, 4.1 % of people live on mixed land.
- A coalition against an aggressor is right only against a people with aggression above 1. Otherwise
  18.7 form in a century.
- Peoples that use the land differently need a second potential each century: 2 to 2.6 times the
  time of the reference.
- A hostile stance between peoples does nearly nothing. Seafaring falls out both ways.

**Reopen** as the first step of LW-H1. Solve the speed of the potential first.

### Persons

**Rule.** Residents are worked out by formula and never stored: a person is a town, a year of birth
and a rank ([ADR-0164](../adr/0164-persons-are-functions-of-place-and-time.md)). Ages follow a life
table of about 30 years at birth (Siler's formula at Coale and Demeny's West level 5). A family has
about 25 living members. An adult keeps the trade of the line with the chance 0.7. A city's trades
are the Paris tax roll of 1292; those of smaller places are declared.

**Why.** Any town can be opened in any year, and the same person comes back:

- over five synthetic towns and 26.6 million comparisons, no difference in identity, family, trade
  or death;
- in 99.8 % of 400 tests the number listed lies within about two square roots of the town's size;
- a town of 20,000 is listed in 0.01 to 0.04 seconds.

**Rejected.** Storing every resident (hundreds of millions of rows that nobody reads); simulating
every ruler (a step of a generation and a new fit of every rate).

**Open.** Rulers with a temperament, offices, notables and great persons are planned (LW-D1, LW-D3,
LW-D4); today a house rules without a named ruler. Residents go by whole years: of 981 local events
19 name somebody who dies earlier in the same year. Nobody moves between towns.

### Knowledge and the players' version

**Rule.** What somebody knows of a thing is a score: twelve times its importance, less the doublings
of distance (from 10 hours) and of age (from 25 years), plus bonds, less its secrecy
([formula](../strategy/living-world/rules.md#knowledge)). The score gives unknown, rumour, known or
detailed. Where no road leads, a thing is a rumour at most. The player version is a separate export.
It is filtered first; pages, search and map are then made from what is left. Real identities are
replaced by keys made with a secret that stays with the game master
([ADR-0166](../adr/0166-knowledge-is-derived-and-the-player-version-is-a-separate-export.md)).

**Why.** A hidden thing leaks through what is made from it. Two hostile checks of real exports found
eleven leaks: the order of rows, exact places, the length of an unfinished event, words of a
calendar. Each is closed and has a planted case in the tests. Twin tests compare the exports of two
worlds that differ only in something hidden (`tests/test_history_player_twin.py`).

**Rejected.** One build with hidden parts (whoever holds the file holds the secrets); a list of
knowers for each fact (millions of facts times thousands of towns).

**Open.** The leak check finds a writer that shows more than a level, not a wrong level. False
rumours and sources are planned (LW-G2). The weights of importance and distance rest on worked
cases, not on play.

### Campaign, local events and the record of play

**Rule for a campaign.** It is a folder of the owner beside a build it never changes. It keeps the
day of play, which only moves forward, and a forecast: the build's events after that day. An edit is
one line that moves or cancels an event. What has begun is never changed, and every reader gets rows
cut at the present ([ADR-0173](../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)).

**Rule for local events.** They are cards: a text with tests on the town, its state and its
residents. They are offered where they fit, in turns, and never write the history. The library has
66; a town fits 24 on average. A pinned or played card keeps its words, and a played one is not
offered again anywhere for 10 years. A card of the owner replaces the one of the same id
([ADR-0174](../adr/0174-local-events-are-cards-offered-where-they-fit.md)).

**Rule for the record of play.** The game master writes a journal by hand. The tool keeps a dated
*account* of everything told, in the words of that day. What an earlier player version showed and
the next would not becomes an account too. So nothing the players were told disappears
([ADR-0167](../adr/0167-a-campaign-freezes-what-was-shown.md)).

**Why a forecast and not a new build.** A rebuild changes events the game master has prepared for,
and a chaotic history cannot be held to thousands of shown details. Seven rules for running only the
present century again are agreed in outline
([review](../research/reviews/2026-12-21-outcome-of-the-development-review.md#when-harm-happens-and-what-a-later-change-may-touch)).
They are not built, so deeds that change the world wait for LW-F3 and LW-G3.

**Rejected.** Weather by day (a place has the state of its season, LW-I12, not built); cards that
write events into the record; copying a build into a campaign.

**Open.**

- Commands that write the page of the present take about 38 seconds and 2.2 GiB on the large build.
- No world is frozen for play yet. Names and map data shown to players must outlive later changes of
  the tool (LW-G5).
- Nothing was tested at a table. A rehearsal on one town is prepared and comes next; what it shows
  orders the rest.
- Whether a rebuild of a world in play is checked against what was shown, with waivers, is for the
  owner to decide.
