# Several races in one history: shares, rulers, coalitions and extinction — 2026-11-19

The research round of work package
[LW-H0](../../strategy/living-world/work/h-races.md#lw-h0-several-races-in-one-history).
[ADR-0163](../../adr/0163-races-are-multipliers-on-the-fitted-rules.md) decided that a
race has ten traits, each a multiplier on rules already fitted, and that every place
holds a share of each people; its decisions 4 to 7 (shares, the ruling people,
extinction, the coalition against an aggressor) waited for this round. Every history
round since [civilization on the planet mesh](2026-11-10-civilization-on-the-planet-mesh.md)
ran one people. No Earth figure fits these rules: they are declared departures,
tested here for direction, size and repeatability. Catalog entry: D35 in the
[decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How is the people of a place split among several peoples, and how do the shares
   change: growth on land that fits a people, movement along trade, conquest?
2. Who rules a kingdom; which rules read the ruler's traits and which the subjects';
   how much more often do subjects of another people rise?
3. Can the three cases the owner named be made: a people of small settlements in hard
   places, a people of giant kingdoms, an aggressor whose neighbours ally against it?
4. When does a people die out, and what remains?
5. What do strict and loose habitats do?
6. Each trait moved alone to 0.5 and 2: direction and size, and whether anything else
   moves by more than the spread between the two worlds; several peoples at 1.0
   against the reference; the same in the second world.

## Answer in short

- **Several peoples at 1.0 are the reference.** The people of every place stay the
  reference's and are split among the peoples by shares; a trait of 1.0 changes no
  rule. Three peoples gave the reference history in every array and every record file,
  with or without the rules that tell peoples apart. That shows the new hooks do
  nothing at 1.0, not that they work.
- **The reference's homelands give separate peoples.** Their fronts meet in land that
  feeds nobody, so no kingdom ever spans two peoples. Peoples meet only where the
  owner places homelands on shared peopled land.
- **Peoples stay where they first arrived.** Where four peoples interleave on one
  landmass, 4.1 % of the world's people live on mixed land after 3,000 years (in both
  worlds), and 4 % of towns hold a second people of a tenth or more. Five times the
  mixing doubles that.
- **A kingdom's ruling people is its house's.** Rules about what a court does read
  its ruling people; rules about what a place does read the place's people. Clients of
  another people rose in 16 of 102 and 21 of 111 client-centuries (two worlds), against
  8.5 and 9.7 % for clients of the overlord's own people; much of that difference is
  the declared added chance itself. In 3000 under 1 % of kingdoms are ruled by a house
  of another people.
- **Most traits move their main figure the stated way in both directions,** beyond
  the spread between the worlds. Zeal does so only for wars of faith at 0.5; its rule
  changes of faith rise both ways. Loyalty at 0.5 leaves the count of client risings
  within the spread, though it doubles unrest. Unity and separatism act through area:
  at 2 a kingdom holds 3.8 times the people, or there are 3.2 times the kingdoms. They
  repeat in the second world within a few per cent; aggression repeats in direction,
  its size within a factor of two.
- **The test that nothing else moves failed.** On the land of the changed people 1 to
  17 of the other 23 figures move beyond the spread. The spread rests on one pair of
  worlds: on land left untouched 0 to 6 of 23 figures move beyond it, so counts at that
  level mean nothing. A people left at 1 keeps every kingdom to the year 2000.
- **A people of small settlements in hard places** is a habitat of steep, wooded,
  cool ground with separatism 2 and unity 0.5: 4.7 times as many kingdoms, nearly all
  in leagues, capitals 230 m higher, its larger towns plundered a sixteenth as often.
  No site score is needed. **A people of giant kingdoms** is unity above 1.
- **The coalition** forms against a kingdom that took land by force in two of three
  centuries, when its people's aggression is above 1. Every neighbouring bloc joins,
  for one to three centuries. It takes back half of the aggressor's gain in clients in
  the first world and all of it in the second, and frees its neighbours; it does not
  stop the aggressor's raids. Against every conqueror it would form 18.7 times a
  century, so it stays tied to aggression above the fitted level.
- **No people died out by itself.** A people of millions vanishes only by conquest of
  all its land again and again, or by a pin. Set by hand, its land goes to the peoples
  that can live there, and land nobody else reaches empties into deserted sites.
- **A strict habitat** matters only where the land carries under half of the
  reference for the people. For herders who farm poorly, strict leaves 115 million of
  the reference's people unsettled; loose keeps 61 % of the herders on land that
  carries under half of the reference for them.

## Method

**The prototype.** The reference history of the research prototype
([rules](../../strategy/living-world/rules.md#the-reference)), copied into a folder of its
own with the recommended settings, the faith document and the pinned product source.
The copy reproduces the reference in every array of its 122 files (against
`towns-sitefreeP`, the rerun of `towns-sitefreeF` that also saves the division mask
per place).

**Peoples.** A document lists peoples: homelands (reference homelands or places),
traits (1.0 unless set), a habitat, and settings. The people of every place stay the
reference's and are split among the peoples by land shares (section 2), so that with
every trait at 1.0 the kingdoms, towns and wars are the reference's by construction.
Only a habitat or economy that changes what the land carries, or land left to nobody,
changes the people of a place. Then the two potentials that settle kingdoms are the
reference's plus the potential of the difference, solved each century (the potential
is linear in the density; at a tolerance of 1e-3 the kingdoms of year 2500 were those
of 1e-4, against 91 % of people in the same kingdom with a cheaper approximation).
That solve is the cost of several peoples: such a history took 641 to 860 s of loop
time (economy, habitats), against 327 s for the reference and 188 s for interleaved
peoples at 1.0, on a machine shared with other work.

**Two worlds of peoples.**

- *Separate:* west (reference homelands 1, 4 and 6), east (0, 7), south (5, 2, 3).
  Their first lands touch only in empty land or across the sea (section 1). Each trait
  was moved alone here: the west at 0.5, the east at 2, the south left at 1.
- *Interleaved:* on the largest landmass red (homelands 0 and 5, and 2 elsewhere),
  blue (7 and a highland place at 132° E) and green (3 elsewhere and highland places at
  93° E and 72° E) meet on peopled land along about 2,200 mesh links; the west keeps
  its own landmasses. Subjects of another people, the coalition, hard places,
  habitats, extinction, fertility, openness and the peoples' stance were tested here.

**Measures.** Figures over the last 1,000 years, as in the earlier reports: the 20
values of the [figures to keep](../../strategy/living-world/rules.md#figures-to-keep) of
the whole world, by the LW-B0 figures tool, and 23 figures on the first land of each
people (where its front arrived first). A figure *moves* when it differs from the
reference of its world by more than the two reference worlds differ there.

**Histories.** 34 full histories, 27 in the first world and 7 in the second, and
three short ones to test the code. The separate world's first history was run again
after the homelands of east and south changed. Section 11 gives every peoples
document.

**What the spread can tell.** The spread rests on one pair of worlds. On land no
changed trait touches, 0 to 4 of the 23 figures by land move beyond it in the first
world and 1 to 6 in the second; in the interleaved world at 1.0 the second world moves
5 of the 20 figures to keep beyond it, each by under a point. Only a figure that moves
well past the spread, the same way in both worlds where both were run, is read as an
effect.

## 1. Several peoples at 1.0 are the reference

| History | Peoples | Rules that tell peoples apart | Arrays that differ from the reference |
|---|---:|---|---|
| One people (the copy) | 1 | | none of 122 files |
| Separate world | 3 | off | none; 31 files of shares added |
| Separate world | 3 | on | none; 31 files of shares added |
| One front: east at homeland 0, north at 7 | 4 | on | none; 31 files of shares added |
| Interleaved world | 4 | on | towns and steps differ; 0 of the 20 figures to keep and 2 of 92 figures by land move beyond the spread |

- **By construction** the people of every place stay the reference's and no rule reads
  a trait of 1.0, so the kingdoms, towns, wars and faiths are the same to the last
  array. The record files agree too: houses, unions, risings of clients and the
  century log are the reference's in the four histories, leaving out the keys this
  round adds (a house's people, a rising's flag for another people). This tests that
  the new hooks do nothing at 1.0, not that they work; sections 3 to 9 test that.
- **The reference's homelands give separate peoples.** With the rules that tell
  peoples apart switched on, the separate world is still the reference: its peoples
  never share a kingdom or a border. The fronts of east and south meet along 560 mesh
  links, none with people on both sides in 3000: two fronts meet where settlement is
  slowest, in land that feeds nobody. The west has landmasses of its own.
- **Where two homelands meet on peopled land** (east at 0 and north at 7, along 204
  links) the history was still the reference: 5 client-centuries of 2,679 were of
  another people, 0.2 % of people lived on mixed land in 3000, and no added chance
  happened to fire.
- **Interleaved peoples** change the history in its details. In the first world no
  figure to keep moves beyond the spread, and 2 of 92 figures by land do (plunder in
  red's land, risings of clients in blue's). In the second world 5 of 20 figures to
  keep move, each by under a point (towns plundered 4.99 % against 4.76 %), and 13 of
  92 by land, 8 of them in green's.

## 2. Who lives where

The **first split** gives each place to the people whose front from its homelands
arrived first, softly over 60 years of arrival. Each later century:

1. **New people** of the century (beyond the fewest it had) are shared by land share
   × fertility × what the land carries for the people.
2. **Movement along trade:** a tenth of a place's people, times its openness, takes
   the mix of its market town; a town's mix is seven tenths its own market and three
   tenths the towns it trades with directly.
3. **Conquest:** on land taken by force, the conqueror's people replaces a tenth of the
   others, divided by its openness.

| In 3000 | Separate | One front | Interleaved | Interleaved, mixing 0.5, trade 0.6, displacement 0.3 |
|---|---:|---:|---:|---:|
| People on mixed land (no people 90 % or more), % in 1000; 2000; 3000 | 0; 0; 0 | 0; 0; 0.2 | 0.4; 3.1; 4.1 | 0.6; 6.1; 8.8 |
| Towns with a second people of a tenth or more, % | 0 | 0.2 | 4.2 | 9.0 |
| Of each people, living outside its first land, % (west, red, blue, green) | 0 | 0 to 0.5 | 0, 1.6, 6.1, 0.8 | 0, 5.9, 8.9, 1.1 |
| Towns ruled by a house of another people, % | 0 | 0.3 | 2.3 | 2.5 |
| Kingdoms whose house is not of most of their people, % | 0 | 0 | 0.5 | 1.1 |

- **Peoples stay where they first arrived.** Where they interleave, 4.1 % of the
  world's people live on mixed land after 3,000 years, in belts along the fronts (4.1 %
  in the second world too). The mixing grows slowly (0.4 % in 1000, 3.1 % in 2000):
  movement along trade spreads a people about one market a century, and conquest moves
  the shares only of land a conqueror takes, about 50 times a century in the world.
- **Five times the mixing and three times the displacement** double the mixed land
  (8.8 %) and the towns with a minority (9.0 %), and others take 14 % of blue's first
  land.
- **Fertility moves the fronts.** With red at 0.5 and blue at 2 (the rules that tell
  peoples apart off, so the history is the reference's), blue ends with 132 million
  people against 102 in the interleaved history and red with 302 against 329; a
  quarter of blue's people live outside its first land, and others hold 8 % of red's.
- **Openness acts weakly** (red 0.5, blue 2): mixed land 4.5 % against 4.1 %; others
  hold 5.6 % of blue's first land against 3.8 %.

## 3. The ruling people, and subjects of another people

- **A kingdom's ruling people is its house's.** The first house of a new kingdom is of
  the people with most people in its land. When a house falls, the next is drawn among
  the kingdom's peoples by their people, the fallen house's people three times; a
  kingdom that goes on keeps its house.
- **A rule about what a court does reads its ruling people; a rule about what a place
  or its people do reads the place's people** (the geometric mean of the trait over
  the peoples of the place, by their people). Section 4 names which.
- **Subjects of another people** add a chance: a client 0.2 times the share of its
  people not of its overlord's ruling people (as `REVOLT_FAITH` adds 0.2 for another
  faith); a province of a merged kingdom 0.2 times the share of its heart's people not
  of the ruling people; unrest far from the court one more time the share of a town's
  people not of the ruling people.

Interleaved world, whole history:

| | First world | | Second world | |
|---|---:|---:|---:|---:|
| | Of the overlord's people | Of another people | Of the overlord's people | Of another people |
| Client-centuries | 2,577 | 102 | 2,691 | 111 |
| Clients that rose | 220 | 16 | 261 | 21 |
| The same, % a century (95 % interval) | 8.5 (7.5 to 9.7) | 15.7 (9.9 to 24.0) | 9.7 (8.6 to 10.9) | 18.9 (12.7 to 27.2) |
| Provinces that rose (won) | 133 (67) | 3 (1) | 131 (59) | 4 (2) |
| Towns of 5,000 plundered in unrest a century, %: foreign under a tenth; half or more | 1.23 | 2.37 | 1.23 | 0.82 |

- **Clients of another people rise more often:** 16 and 21 risings, 1.84 times the
  rate of the overlord's own people in the first world (1.15 to 2.93) and 1.95 times in
  the second (1.30 to 2.92). Most of that is the declared added chance of 0.2 times the
  foreign share, measured back; the numbers show the term acts, not how large it should
  be.
- **Unrest by foreign share does not repeat:** 2.37 % in the first world, 0.82 % in the
  second, on 12 and 4 plundered towns.
- **Subjects of another people are few.** Kingdoms rarely span two peoples: in 3000
  0.5 % of kingdoms had a house not of most of their people, and 102 client-centuries
  in 2,679 were of another people.

## 4. Each trait moved alone

Separate world: the west at 0.5, the east at 2, the south at 1. Figures on the
people's first land over the last 1,000 years.

| Trait | Settings it scales (whose) | Figure | Reference → 0.5 | Reference → 2 | Other figures moved: at 0.5, at 2, the south |
|---|---|---|---:|---:|---:|
| aggression | odds of a raid (raider's); people a crown must press with to make a client (crown's); who is a rival (the larger of two crowns') | raids a century | 35.4 → 28.4 (−20 %) | 27.2 → 47.0 (+73 %) | 6, 13, 2 |
| | | kingdoms that are clients, % | 55 → 31 | 24 → 35 | |
| loyalty | chance a client rises (client's); unrest (town's people); a union breaking (head's, with unity) | client risings per 100 client-centuries, whole history | 9.9 → 12.6 | 4.0 → 1.6 | 5, 8, 2 |
| | | unions that break up a century | 0.4 → 1.8 | 0.8 → 0.3 | |
| separatism | spacing of seats (place's); division by river towns (town's); provinces rising (province's); joining a league (kingdom's) | kingdoms | 145 → 101 (−30 %) | 98 → 310 (+217 %) | 13, 14, 3 |
| | | people in leagues, % | 15 → 1.3 | 24 → 99.8 | |
| unity | hours of rule over land (place's); a crown's reach and absorbing clients (crown's); a union breaking (head's) | people of a kingdom, millions | 2.29 → 0.80 (−65 %) | 1.63 → 6.15 (+277 %) | 14, 13, 4 |
| | | towns under a large state, % | 77 → 1.5 | 44 → 85 | |
| economy | what the land carries (place's) | people, millions | 325 → 163 (−50 %) | 163 → 325 (+100 %) | 15, 17, 3 |
| | | kingdoms | 145 → 90 | 98 → 218 | |
| seafaring | hours of rule at sea (the nearest land's people) | kingdoms on two landmasses or more, % | 6.5 → 5.3 (−19 %) | 8.0 → 10.0 (+26 %) | 12, 12, 3 |
| lifespan | life of a house (the house's people) | years a house lasts (median) | 153 → 91 (−40 %) | 158 → 207 (+31 %) | 9, 11, 2 |
| zeal | a court's zeal against a court of another faith (court's); raids across faiths (both courts'); conversion (court's over the place's) and missions (place's) | wars of faith a century | 1.4 → 0.6 | 0.3 → 0.6 (within the spread of 0.8) | 1, 7, 0 |
| | | rule changes faith, % of towns a century | 2.9 → 4.0 | 0.46 → 0.75 (up both ways) | |

The last column counts figures, of the 23 by land, that move beyond the spread other
than the trait's own. Fertility and openness change who lives where (section 2).
Loyalty's unions that break up were measured while loyalty still scaled their
break-up with unity; LW-H2 gives that to unity alone, so that row no longer describes
a rule. Loyalty's count of client risings over the last 1,000 years stays within the
spread at 0.5 (8.8 → 9.0 a century; the worlds differ by 1.9); the table gives risings
per client-century over the whole history instead, which move beyond it (the worlds
differ by 1.3); its unrest doubles at 0.5 (0.11 → 0.22 % of towns) and falls a third
at 2.

- **Most traits move their own figure the stated way in both directions,** beyond the
  spread: aggression, separatism, unity, economy, seafaring (for kingdoms spanning the
  sea) and lifespan. **Zeal does not:** its wars of faith fall at 0.5 but stay within
  the spread at 2, and its rule changes of faith rise both ways. **Loyalty** acts at 2
  and on unrest at 0.5; its risings at 0.5 are damped: clients that rise more often
  break free, so fewer far clients remain to rise.
- **The test that nothing else moves failed.** On the land of the changed people 1 to
  17 of the other 23 figures move beyond the spread. Below about 6 such a count means
  nothing (section Method: what the spread can tell); above it, the figures move
  because the trait remakes the kingdoms they count.
- **Unity and separatism act through area.** Unity scales the reach of rule, and a
  kingdom's land grows with the square of its reach: at 2 a kingdom holds 3.8 times
  the people. Separatism shrinks the spacing of seats the same way: at 2 there are 3.2
  times the kingdoms. At 0.5 separatism cannot widen the spacing past the reach, so it
  only undoes division (kingdoms −30 %).
- **Over the whole world** 8 to 19 of the 20 figures to keep move beyond the spread:
  the traits remake two of the three peoples' lands.
- **The south, left at 1, keeps its history.** Its kingdoms are the reference's to
  2000, every heart and every creed; after that 0 to 4 of its 23 figures move, by 1 to
  30 %. The channel is faith: schisms are founded from 1800 in the largest towns of
  the whole world and spread across the sea.
- **Seafaring moves kingdoms that span the sea,** not the share of towns ruled from
  another landmass (−49 % at 0.5, −15 % at 2): cheaper sea also brings seats across a
  strait within one reach, so fewer, larger kingdoms form (east: 98 kingdoms to 80).
- **Plunder of the people's larger towns** is no figure of aggression: it rose at 0.5
  in the first world (+19 %) and fell in the second (−13 %).

## 5. An aggressor and the coalition against it

Interleaved world, red at aggression 2.

- **When:** a kingdom took land by force in two of the last three centuries, and its
  ruling people's aggression is above 1. Red faced 62 coalitions, 3.9 a century in
  the last 1,000 years, in 19 spells.
- **Who joins:** every kingdom of every bloc that borders the aggressor's bloc; a
  median of 13.5 kingdoms in 7 crowns, with 1.84 times the aggressor bloc's people.
- **How long:** 1, 2 and 3 centuries in a row (quartiles); it ends at most two
  centuries after the aggressor's last conquest.
- **What it does:** each member resists the aggressor with the joined people of all
  members; the members are allies of each other and enemies of the aggressor. In the
  centuries it stood, the aggressor held 332 clients against 507 without it (−35 %);
  998 of 1,009 members stayed out of its bloc.

| First land, last 1,000 years | World | Red at 1 | Red at 2, no coalition | Red at 2, coalition | Blue at 1 (neighbour), red at 1 | Red at 2, no coalition | Red at 2, coalition |
|---|---|---:|---:|---:|---:|---:|---:|
| Raids a century (by the people's kingdoms) | first | 36.4 | 61.7 | 58.3 | 11.2 | 12.0 | 9.6 |
| | second | 42.2 | 57.1 | 57.0 | 11.9 | 11.3 | 11.9 |
| Kingdoms that are clients, % | first | 38.1 | 50.2 | 44.5 | 28.8 | 31.7 | 25.4 |
| | second | 39.5 | 54.7 | 37.6 | 29.5 | 30.9 | 20.9 |
| Towns under a large state, % | first | 64.8 | 73.5 | 69.2 | 40.9 | 40.8 | 34.5 |
| | second | 57.5 | 77.2 | 58.9 | 43.8 | 45.6 | 33.8 |

The two worlds differ by 4.8 raids, 1.25 points of clients and 6.8 points of towns
under a large state in red's land, and by 0.5, 0.7 and 2.7 in blue's.

- **The coalition takes back red's gain in clients:** half of it in the first world
  (12 points without it, 6 with it), all of it in the second (15 points without it,
  2 below red at 1 with it). In the first world that is the only figure of red's that
  moves beyond the spread; its towns under large states (9 and 4 points) and raids do
  not. In the second the towns under large states follow the clients (20 points
  without, 1 with).
- **It does not stop the aggressor's raids** (61.7 and 58.3 a century; 57.1 and 57.0).
- **The neighbours keep their freedom:** blue's kingdoms that are clients and its towns
  under a large state fall below their level without an aggressor, in both worlds
  beyond the spread.
- **A coalition against every conqueror** (one people at aggression 1, the threshold
  off) forms 18.7 times a century and lasts 3, 4 and 6 centuries (quartiles). It
  halves conquerors' clients (2,020 to 1,017) and moves 11 of the 20 figures to keep,
  two out of their band: towns no longer under a large state a century later 15.4 %
  (Earth 11.3, band 9.8 to 14.5), and kingdoms of 10 million that lose a half to four
  fifths 5.65 % (Earth 6.5, band 5.8 to 9.1). The fitted rules already hold Earth's
  breakups at aggression 1, so the coalition belongs to aggression above the fitted
  level. The aggressor at 2 leaves the bands too, with or without the coalition: two
  figures without it and none with it in the first world, three without it and two
  with it in the second (kingdoms of 10 million that lose a half to four fifths, 9.2
  to 11.4 % against a band up to 9.1).

## 6. A people of small settlements in hard places; a people of giant kingdoms

**Hard places.** Green in the interleaved world, at home on steep, wooded, cool ground
(summer comfort 4 to 26 °C, at home on steep ground, six people a km² from forest),
with separatism 2 and unity 0.5:

| Green's first land, last 1,000 years | Reference | Habitat only | Habitat, separatism 2, unity 0.5 |
|---|---:|---:|---:|
| People, millions | 170 | 159 | 159 |
| Kingdoms | 93 | 83 | 441 |
| People of a kingdom, millions (median) | 1.19 | 1.34 | 0.32 |
| Towns under a large state, % | 72 | 70 | 0 |
| People in leagues, % | 19 | 18 | 99.6 |
| Raids a century | 23 | 23 | 1 |
| Towns of 5,000 plundered, % | 3.7 | 3.6 | 0.2 |
| Median height of towns; of capitals, m | 434; 191 | 489; 188 | 489; 421 |
| Risings of provinces a century | 2.0 | 0.9 | 0 |

- **Small, independent and seldom plundered:** green's land breaks into 4.7 times as
  many kingdoms, nearly all in leagues of small neighbours that keep peace within and
  stand together; its larger towns are plundered a sixteenth as often.
- **In hard places without a site score.** The habitat moves green's towns 54 m
  higher; closer seats put its capitals 230 m higher (421 m against 191). A site score
  for remote ground is not needed.

**Giant kingdoms** are unity above 1 (section 4): the east at 2 has 26 kingdoms
against 98, holding 6.2 million people each against 1.6; 85 % of its towns are under
a large state against 44 %, and a town lies 412 km from its capital against 183.

## 7. Strict and loose habitats

A strict people does not live where its land carries under half of the reference for
it; a loose one thins out there.

- **A mild habitat** (green's habitat of section 6, traits at 1.0): strict and loose
  give the same history in every array; only the share files differ. Comfort in the
  capacity rule at most halves what heat leaves, so green's land never falls below
  half of the reference.
- **Herders who farm poorly** (green with a third of the farming yield, twice the
  herding, the same comfort):

| Green in 3000 | No habitat | Loose | Strict |
|---|---:|---:|---:|
| Its people, millions | 205 | 90 | 28.5 |
| Of them living where its land carries under half of the reference, % | | 61.5 | 0 |
| Others' share of green's first land, % | 2.5 | 15.9 | 36.0 |
| Reference people of land left empty, millions | 0 | 0 | 115 |
| People of the world, millions (reference 1,023) | 1,023 | 923 | 901 |

- **Loose:** the herders hold their land thinly, and others take a sixth of it.
- **Strict:** the herders leave farmland to the peoples that can farm it, more than a
  third of their first land; where no other people arrives (their own island) the land
  stays empty. The towns of green's first land of section 6 then stand 340 m higher
  at the median (772 m against 434 in the reference).

## 8. Extinction

- **A people dies out** when it has fewer than 20,000 people after a peak above that.
  Its shares go to nothing; its land goes to the peoples that can live there, or it
  is empty.
- **None died out by itself.** Blue, at fertility 0.5 beside red at aggression 1.5
  and openness 0.25 (a conquest by red replaces 40 % of others), kept 82 % of its first
  land and ended with 111 million people. Peoples of millions do not vanish by these
  rules in 3,000 years; it takes conquest of all of a people's land again and again,
  or a pin.
- **Set by hand** (green ends in 2500): on the shared landmass red and blue take its
  land at once (people on mixed land, weighted by the people that live there, 2.6 % of
  the world's in 2500 and 3.7 % in 3000); on its own island
  nobody else can live, and the island empties: 126 million fewer people in 3000, and
  19,100 deserted sites in 2500 against 3,200 in the reference.
- **What remains** is the record: its towns keep their names, given by its people;
  its kingdoms and houses keep their rows; deserted sites keep theirs and are
  resettled first if people return. A pin `survives` keeps a people in its homelands.

## 9. Peoples' stance

The matrix between peoples set red and blue hostile, blue and green allied. Hostile
multiplies the rivalry of two crowns of those peoples by 2; allied sets it to 0.

- **It changed almost nothing.** The history is the interleaved one until 2800.
  Borders between red and blue crowns were hostile in 24 border-centuries either way,
  with 27 raids between them; the alliance removed the 2 hostile border-centuries
  between blue and green.
- A crown takes only its one strongest rival, and rivalry needs near-equal blocs, so
  doubling the tension rarely makes a new rival; and crowns of two peoples border each
  other seldom (39 borders in 3000).

## 10. The second world

Harvests 3 % richer, the same documents:

| | First world | Second world |
|---|---:|---:|
| Aggression: raids, east at 2 | 27.2 → 47.0 (+73 %) | 28.9 → 41.0 (+42 %) |
| Aggression: kingdoms that are clients, west at 0.5, % | 55 → 31 | 49 → 12 |
| Unity: people of a kingdom, millions, at 0.5; at 2 | 2.29 → 0.80; 1.63 → 6.15 | 2.17 → 0.76; 1.61 → 6.19 |
| Separatism: kingdoms, at 0.5; at 2 | 145 → 101; 98 → 310 | 158 → 104; 102 → 322 |
| Interleaved: people on mixed land in 3000, % | 4.1 | 4.1 |
| Interleaved: clients of another people that rose, % a century (own people) | 15.7 (8.5) | 18.9 (9.7) |
| Coalition: a century in the last 1,000 years; centuries in a row (quartiles) | 3.9; 1, 2, 3 | 5.2; 1.75, 2.5, 4 |
| Coalition: the aggressor's clients without it → with it, in the centuries it stood | 507 → 332 (−35 %) | 889 → 508 (−43 %) |
| Red's kingdoms that are clients, %: red at 1; at 2 without the coalition; with it | 38.1; 50.2; 44.5 | 39.5; 54.7; 37.6 |
| Hard places: green's kingdoms; capitals' height, m | 93 → 441; 191 → 421 | 93 → 455; 190 → 428 |
| Hard places: people in leagues; larger towns plundered, % | 19 → 99.6; 3.7 → 0.2 | 21 → 99.7; 4.25 → 0.29 |

- **The structural traits repeat:** unity and separatism within a few per cent, the
  people of hard places and the mixing of interleaved peoples nearly exactly.
- **Aggression and the coalition repeat in direction, not in size.** In the second
  world the coalition takes back all of red's gain in clients, not half, and the
  separate world's east raids 42 % more at aggression 2, not 73 %.

## 11. The documents

Every history used the reference settings, faith document and product source. The
reference homelands are those of the reference world, in this order: 0 at 78.1° E
10.6° N, 1 at 126.0° W 8.7° N, 2 at 45.0° E 35.3° S, 3 at 13.1° W 18.1° S, 4 at 105.6° W
16.8° S, 5 at 143.0° E 6.1° S, 6 at 81.3° W 14.9° N, 7 at 56.5° E 34.1° N. "Off" below
means `REVOLT_PEOPLE`, `RISE_PEOPLE` and `UNREST_PEOPLE` at 0; every other setting
keeps its default, and every trait not named is 1.0.

| Document | Peoples (homelands) | Traits, habitat, settings |
|---|---|---|
| separate, every trait 1.0 | west (1, 4, 6), east (0, 7), south (5, 2, 3) | off; also once with the defaults |
| separate, each trait | the same | the trait at 0.5 for the west and 2 for the east; off |
| one front | west (1, 4, 6), east (0), north (7), south (5, 2, 3) | defaults |
| one people, coalition against anyone | one people (0 to 7) | off; `COALITION_FROM` 0 |
| interleaved | west (1, 4, 6); red (0, 5, 2); blue (7, and 132.27° E 9.45° N); green (3, and 93.27° E 20.77° N and 72.51° E 47.23° N) | defaults |
| interleaved, more mixing | the same | `MIX` 0.5, `TRADE` 0.6, `DISPLACE` 0.3 |
| aggressor | the same | red aggression 2; again with `COALITION` 0 |
| extinction | the same | red aggression 1.5 and openness 0.25, blue fertility 0.5; pin `extinct` green in 2500 |
| fertility; openness | the same | off; red 0.5 and blue 2 |
| hard places | the same | green separatism 2 and unity 0.5, habitat: summer comfort rising from 4 to 10 °C and falling from 20 to 26 °C, at home on steep ground (`highland` 1), 6 people a km² from forest; again with the habitat alone, loose and strict |
| herders | the same | green with the habitat of hard places and a third of the farming yield, twice the herding; loose and strict |
| stance | the same | `relations`: red and blue −1, blue and green 1 |

## What this settles

Recommendations, for the owner to accept or change:

1. **Land shares.** The people of a place stay the reference's (times what the land
   carries for each people, where a habitat or economy differs) and are split by land
   share: a first split by first arrival, then each century new people by fertility
   and fit, movement along trade (`MIX` 0.1, `TRADE` 0.3) and displacement at conquest
   (`DISPLACE` 0.1 over the conqueror's openness). With every trait at 1.0 this is the
   reference history in every array.
2. **A kingdom's ruling people is its house's,** and the table of LW-H2 says which
   settings read the ruler's traits and which the place's.
3. **Subjects of another people** add 0.2 to a client's and a province's chance to
   rise times the share of their people not of the ruling people, and raise unrest by
   that share.
4. **The coalition** forms against a kingdom that took land by force in two of the
   last three centuries and whose people's aggression is above 1: every bordering
   bloc joins, resists with the joined people of all members, and stands allied
   against the aggressor while the record holds.
5. **Extinction** below 20,000 people after a peak; pins to end or to keep a people;
   the land goes to the peoples that can live there or stays empty.
6. **Habitat:** what the land carries for each people, strict below half of the
   reference.
7. **No extra exponents** on unity and separatism: they scale the reach and the
   spacing of rule, and a kingdom's land follows as the square of the reach (by that
   square, unity of about 1.4 would double a kingdom's land; that was not run).
8. **Peoples meet only where their homelands do:** a generated default for several
   peoples should place homelands on shared peopled land where peoples are meant to
   meet.

The traits table of the [scenario document](../../strategy/living-world/scenario.md#races-and-peoples)
should change in four rows: `loyalty` no longer scales the break-up of unions (LW-D1
gives it to unity alone, and LW-H2 follows LW-D1); `economy` scales the harvest only,
since its town share, trade reach and recovery were not tested; `seafaring` scales the
hours of rule at sea, not ports; `openness` scales mixing and displacement, while
relations with other peoples belong to the matrix `relations`.

## Problems found

- **The reference's homelands never meet.** Peoples on them never share a kingdom, so
  most of what several peoples do needs homelands set by hand.
- **Peoples barely mix:** 4 % of the world's people on mixed land after 3,000 years
  where they interleave. Nothing on Earth was measured for this; the settings that
  govern it are declared.
- **Subjects of another people are few,** so the added chance of rising changes little,
  and the unrest of foreign towns does not repeat between the worlds.
- **Nothing makes a people die out by itself.**
- **A hostile stance does nearly nothing:** a crown takes only one rival, and doubling
  the tension rarely makes a new one. Letting a hostile stance lower the parity a
  rivalry needs, as aggression does, was not tried.
- **Seafaring's share of towns ruled across the sea falls at both 0.5 and 2.**
- **Faith couples peoples that never meet:** schisms are founded in the largest towns
  of the whole world.
- **The prototype's coalition overrode a relation set by hand;** LW-H2 lets the
  authored relation win (ADR-0159).
- **Tested here, left aside by LW-H2:** loyalty also scaled the break-up of unions
  (with unity), and zeal multiplied the raid factor by both courts' zeal; LW-D1 gives
  union break-ups to unity alone and the raid factor to the raider. The rows of LW-D1
  for `YIELD` (aggression) and `FAITH_LORD_TURNS` (zeal) were not tested here.

## Limits

- One world, Aethelara, in two harvests; homelands chosen by hand in two layouts.
- Each trait was moved for two peoples at once, at 0.5 and 2, on landmasses far apart;
  a trait on peoples that border each other may act differently.
- The interleaved world's measures of subjects and coalitions rest on a few hundred
  client-centuries and some 60 to 80 coalitions.
- Shares are kept per place, and a town's people come from its market's mix; no
  persons were drawn.
- Every people crosses ground at the reference people's cost; a habitat changes only
  what the land carries.
- Coalition spells are counted by the century they began.
- No Earth data were used: every rule here is a declared departure.
- No product code, schema or test changed.

## Files

Scripts and results are kept locally in
`artifacts/research-notes/living-world-races/`, not tracked. The changed copies of the
prototype are `t2_towns.py`, `polity.py`, `unions.py`, `faith.py` and `p1_realms.py`,
with `races.py` (peoples, shares, traits, the potential of the difference); the
unchanged modules and the inputs (`out/t/people-quick-*`, `out/t/steps-quick-*`,
`out/s/base-100.npz`) are read from `../living-world/` and never written. Histories:
`races.sh NAME WORLD [DOC]`, run in turn by `queue.sh` from `runs1.txt` and
`runs2.txt`, into `out/t/towns-NAME-quick-100|103`; peoples documents from
`make_docs.py` in `peoples/`. Checks: `reference_check.py`
(`out/measures/identity.txt`), `fronts.py` (where homelands meet, `out/fronts.json`),
`fields_test.py` (the potentials). Measures, into `out/measures/`: `r_measure.py`
(figures by the first land of each people), `r_compare.py`, `r_traits.py`, `r_figs.py`
with `figs.sh` (the LW-B0 figures tool on a frozen copy of the repository),
`r_shares.py`, `r_subjects.py`, `r_coalition.py`, `r_habitat.py`, run by
`measure_run.sh` and `remeasure.sh`; `report_tables.py` prints the figures of this
report into `out/report_tables.txt`.
