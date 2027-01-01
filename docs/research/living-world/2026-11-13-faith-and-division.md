# Faith and division: a cause for divided regions, with settings to edit — 2026-11-13

Follows [raids in a divided world](2026-11-13-raids-in-a-divided-world.md).
The disposition of a region to division still had no cause. The owner asked
to continue with it, to take religion into consideration, "its simulation
and impact", and to allow granular control again. Catalog entry: D35 in the
[decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. What does the real city table say about faith: the frontier between two
   faiths, how lands of each are ruled, and the seats of a faith?
2. Can a simulated faith be the cause of division that was missing?
3. What else does faith then do to the history?
4. Can the owner steer it in detail: do edits hold, and how far do they
   reach?

## Answer in short

- **On Earth the frontier between two faiths is where rule changes and
  where plunder falls.** Within 300 km of it a tenth of cities were
  plundered in a century and an eighth changed the faith of their ruler;
  beyond 600 km none changed.
- **Lands of the two faiths were ruled very differently.** Under Christian
  rule capitals stood 298 km apart and 60 % of cities governed themselves;
  under Muslim rule 426 km and almost none.
- **So faith can be the cause of division.** Every faith in the prototype
  says whether its people govern themselves. Land of such a faith is
  disposed to division; the random field of the last reports is gone.
- **It works in both worlds.** Under a court of a faith of self-rule,
  capitals stand 166 and 162 km apart and 47 % of towns lie in a league's
  kingdom; under other faiths 315 and 318 km and 8 %. Division now also has
  a history: none before the first such faith is founded, 26 % of the
  people by the year 3000.
- **The frontier behaves as on Earth without being told to.** Rule changes
  faith in 13 and 12 % of towns at 100 to 300 km from it (Earth 12 %) and
  almost never beyond 600 km; plunder falls from 9 and 7 % there to 4 % far
  away (Earth 10 % to 3 %).
- **Everything is a setting with a generated default.** One document lists
  the faiths (when and where founded, self-rule, zeal, how fast they spread
  and convert) and pins (a region divided or united, a court that
  converts, people who convert, a high seat). Six hand edits all held, and
  87 to 100 % of the people more than 500 km from an edit kept the same
  kingdom, century by century.
- **Zeal matters little here.** Only 4 % of towns lie within 300 km of a
  frontier, because the faiths mostly fill separate lands.

## Method

**Earth.** The city table of Bosker, Buringh and van Zanden, 800 to 1800.
Its `muslim` says under whose rule a city falls, a Muslim or a Christian
sovereign, not what its people believe. Measured per city of 5,000 people
and more: the distance to the nearest such city under the other faith's
rule (the frontier), plunder and change of rule by that distance, how the
lands of each rule are governed, and the seats of bishops and archbishops.
Intervals are Wilson's, at 95 %. The table does not hold the faith of the
people.

**The prototype.** Two things are kept apart, as in the table: what the
people of a place believe, and the faith of the court that rules them.
Before any faith everyone follows the old ways, which change nothing.

- *Founding.* A faith is founded in a century at a place; the people within
  40 hours of travel take it at once, and so does the court there. By
  default eight faiths are founded between the years 500 and 2400, each in
  a great town as far from other faiths as can be found.
- *Spread.* Its word goes 120 to 260 hours of travel a century among people
  of the old ways. For its first three centuries it also wins people of
  other faiths, at 0.3 of that pace. People of the old ways take their
  court's faith (60 % a century); people of another faith do so slowly (10
  to 25 % a century, by the faith).
- *Courts.* A kingdom that goes on keeps its court's faith; a new one takes
  the faith most of its people hold. A court takes the faith that 60 % of
  its people hold. A client court takes its overlord's faith with a chance
  of 0.3 a century.
- *What follows.* Land whose people hold a faith of self-rule is disposed
  to division (seats stand closer there). A league is a pact of courts of
  one faith, and there is no alliance across faiths. Courts of two faiths
  are likelier rivals and raid each other more, by the zeal of both. Rule
  reaches 40 hours less far across a frontier between people of two faiths.
- *Seats.* The greatest towns of a faith's people become its seats, 120 km
  apart, and its high seats, 300 km apart. A seat stays while its town
  stands.

**Runs.** The settings were first chosen on a stored history, where faiths
spread over its kingdoms in a minute. Then twelve full histories: ten of
the first world and two of the second. All use the raid rules of the last
report, with neighbours raiding in 90 % of centuries in the final four.

## 1. Earth

| Distance to the nearest city under the other faith's rule | Cities | Plundered in a century | 95 % | Rule changes faith in a century |
|---|---:|---:|---:|---:|
| Under 100 km | 33 | 12.1 % | 4.8 to 27.3 | 27.6 % (8 of 29) |
| 100 to 300 km | 273 | 9.9 % | 6.9 to 14.0 | 11.6 % (28 of 242) |
| 300 to 600 km | 670 | 4.8 % | 3.4 to 6.7 | 3.8 % (23 of 607) |
| 600 to 1,200 km | 964 | 4.1 % | 3.1 to 5.6 | none of 874 |
| 1,200 km and more | 502 | 2.6 % | 1.5 to 4.4 | none of 445 |

- **Rule changed faith for 2.7 % of cities a century** (59 of 2,197): 30 to
  Christian rule, 29 to Muslim. Only 2 of 47 changed back in the next
  century.
- **The change came with plunder**: 20 % of those cities were plundered in
  the century (12 of 59) against 4.0 % of the others.
- **A capital seldom stayed one**: 7 of 14 whose rule changed faith were
  still capitals a century later, against 86 % of the others.
- **The city itself did not shrink**: its size against the growth of the
  time was the same as its neighbours'.

| | Christian rule | Muslim rule |
|---|---:|---:|
| Km from a capital to the nearest of the same rule (quartiles) | 197, 298, 373 | 317, 426, 1,057 |
| Cities under a large state | 62 % | 83 % |
| Cities that govern themselves (from 1200) | 60.5 % | 0.2 % |
| Cities under an active parliament (from 1200) | 56 % | 0.6 % |
| Cities plundered in a century | 3.4 % | 9.3 % |

| Seats under Christian rule | Bishop | Archbishop | Capital |
|---|---:|---:|---:|
| Share of cities | 33 to 54 % by century | 11 to 17 % from 1300 to 1700 | 8 % |
| Still a seat a century later | 97.7 % | 99.3 % | 91.4 % |
| Of cities of 5,000 to 10,000; 10,000 to 20,000; 20,000 to 50,000; 50,000 and more | 32, 41, 52, 33 % | 6, 10, 23, 50 % | 2, 3, 11, 56 % |
| Km to the nearest other seat (quartiles) | | 114, 160, 244 | 197, 298, 373 |

- **The seats of a faith are steadier than courts.** An archbishop's seat
  was lost in 2 of 293 centuries; a bishop's seat stayed through a change
  to Muslim rule in all 10 cases.
- **They follow size, not the court.** Half of the largest cities held an
  archbishop; 43 % of capitals did, and 22 % of archbishops' seats were
  capitals.
- **No growth was found from a seat**: a city that gained an archbishop
  grew like the others (7 cases).

## 2. The document

The settings are one document. Left out, it is generated; the history
writes it back with every value filled in, and that file is the one to
edit. The generated faiths of the test histories:

| Faith (placeholder name) | Founded | Self-rule | Zeal | Hours its word goes a century | Share of subjects it converts a century |
|---|---:|---|---:|---:|---:|
| The Lamp | 500 | | 1.3 | 123 | 0.18 |
| The Wheel | 800 | | 1.8 | 214 | 0.11 |
| The Two Rivers | 1000 | yes | 1.9 | 149 | 0.14 |
| The Open Hand | 1300 | | 1.3 | 160 | 0.25 |
| The Still Water | 1600 | yes | 2.0 | 240 | 0.12 |
| The Ninefold Way | 1900 | | 2.5 | 156 | 0.19 |
| The Ash Tree | 2100 | yes | 1.8 | 259 | 0.19 |
| The Veil | 2400 | | 2.0 | 182 | 0.12 |

Each also has its founding place. Pins, every one with a place and years:

- a **region** that is divided or united whatever its faith;
- a **court** that takes a faith in a year, and keeps it while its kingdom
  goes on or until a year given;
- **people** within a circle who take a faith in a year;
- a **high seat** of a faith in a town from a year on.

The numbers behind the rules (paces, shares, distances, how many faiths the
generator founds and when) are in the same document.

## 3. Division by faith

The final histories of both worlds, the last 1,000 years:

| | Earth: Christian and Muslim rule | Generated: a faith of self-rule and another faith |
|---|---:|---:|
| Km from a capital to the nearest of the same kind (median) | 298 and 426 | 166 and 315; 162 and 318 |
| The same, quartiles | 197 to 373 and 317 to 1,057 | 132 to 245 and 246 to 410; 126 to 238 and 249 to 402 |
| Towns under a large state (Earth) or in an empire | 62 and 83 % | 21 and 67 %; 26 and 65 % |
| Towns that govern themselves (Earth) or lie in a league's kingdom | 60 and 0.2 % | 47 and 8 %; 47 and 8 % |

People by faith and the land disposed to division, first world:

| Year | Old ways | People of the eight faiths, % | Disposed to division | Kingdoms |
|---|---:|---|---:|---:|
| 1000 | 60 % | 17, 19, 5 | none | 110 |
| 1500 | 36 % | 18, 26, 10, 12 | 10 % of people | 182 |
| 2000 | 1 % | 20, 27, 10, 20, 16, 7 | 25 % | 307 |
| 3000 | none | 24, 28, 9, 12, 11, 10, 6, 1 | 26 % | 534 |

- **The contrast is there, and sharper than Earth's.** Capitals of a faith
  of self-rule stand half as far apart as others; on Earth the two rules
  differ by a factor of 0.7.
- **Division has a beginning.** There is none under the old ways. It comes
  with the third faith, founded in 1000, and grows as the faiths of
  self-rule spread.
- **Another generated document gives the same contrast**: with another
  seed the faiths are founded elsewhere, the three of self-rule hold 45 %
  of the people, capitals stand 170 and 312 km apart and 52 and 8 % of
  towns lie in a league's kingdom.

## 4. The frontier

The final histories of both worlds. A town's rule has the faith of the
court of its kingdom; the frontier is the nearest town of 5,000 and more
under a court of another faith.

| Distance to the frontier | Plundered: Earth | Plundered: generated | Rule changes faith: Earth | Rule changes faith: generated |
|---|---:|---:|---:|---:|
| Under 100 km | 12.1 % | 11.6 and 6.2 % (43 and 32 towns) | 27.6 % | 29.4 and 14.8 % |
| 100 to 300 km | 9.9 % | 8.5 and 7.0 % | 11.6 % | 12.9 and 12.1 % |
| 300 to 600 km | 4.8 % | 5.9 and 5.6 % | 3.8 % | 3.8 and 4.3 % |
| 600 to 1,200 km | 4.1 % | 5.0 and 3.9 % | none | 0.5 and 0.4 % |
| 1,200 km and more | 2.6 % | 4.1 and 3.8 % | none | 0.1 and 0.2 % |

| | Earth | Generated |
|---|---:|---:|
| Towns within 300 km of the frontier | 12.5 % of the table | 4.0 and 3.8 % |
| Rule changes faith in a century, all towns | 2.7 % | 0.9 and 0.9 % |
| Changed again in the next century | 4.3 % (1.2 to 14.2) | 4.8 and 4.2 % |
| Plundered in the century: rule changed, rule kept | 20.3 and 4.0 % | 9.2 and 4.2 %; 8.7 and 3.8 % |
| A capital whose rule changed faith is still a capital | 50 % (7 of 14) | 78 and 83 % |
| People under a court of another faith | not in the table | under 1 %; 2.4 % in 2200 |

- **The pattern by distance is Earth's**, though no rule names the
  distance. It comes from kingdoms that shift their borders across the
  frontier and courts that turn to their people's faith.
- **The frontier had to be a barrier to rule.** Without the 40 hours, 22 %
  of the towns whose rule changed faith changed back in the next century;
  with them 4.8 and 4.2 % (Earth 4.3 %). Twice the hours changed nothing
  more.
- **Zeal moves little.** With no zeal, the generated zeal and twice it,
  raids number 249, 253 and 255 a century and plunder at 100 to 300 km
  from the frontier is 7.5, 7.5 and 7.9 %. Few borders lie between courts
  of two faiths.
- **A change of rule costs less than on Earth**: 9 % of such towns are
  plundered, not 20 %, and the capital mostly stays.

## 5. Seats of the faith

| | Earth | Generated |
|---|---:|---:|
| High seats (Earth: archbishops), share of towns | 11 to 17 % | 16.5 and 16.4 % |
| By size, from 5,000 to 50,000 and more | 6, 10, 23, 50 % | 9, 14, 23, 40 % and 8, 12, 26, 41 % |
| Seats (Earth: bishops), share of towns | 33 to 54 % | 49 and 49 % |
| A high seat is still one a century later | 99.3 % | 100 % |
| Capitals that are a high seat | 43 % | 33 and 34 % |
| High seats that are capitals | 22 % | 45 and 48 % |
| Km to the nearest other high seat (median) | 160 | 341 and 351 |

- **Share, size and steadiness fit.** The year 3000 has 1,766 seats and 470
  high seats in the first world.
- **They stand twice as far apart as on Earth**, because generated towns of
  5,000 and more do.
- **A seat does nothing to its town**, as on Earth: no growth, no
  protection. It is a mark for the map and the gazetteer.

## 6. Granular control

The generated document with six hand edits, against the history from the
document as generated (first world):

| Edit | What it did |
|---|---|
| The fourth faith is given self-rule | Kingdoms with their heart in its land: 63 to 93 in 2000, 75 to 94 in 3000. People in a league's kingdoms there: 22 to 44 million |
| A region of 700 km around the greatest league is pinned united | Kingdoms there: 34 to 11 in 2000, 33 to 14 in 3000. People in a league's kingdoms: 21 to 4 million |
| A region of 700 km around the first faith's founding place is pinned divided from 2000 | Kingdoms there: 7 and 7 in 1500, 8 to 25 in 2000, 6 to 28 in 3000 |
| The court that rules that place takes the second faith in 2500 | It did. From 2600 the place had another kingdom, of the first faith again |
| A high seat of the second faith in a town far from its land, from 1500 | Held in every century to 3000 |
| The people within 300 km of the second faith's founding place take the third faith in 2200 | 98 % hold it in 2200 and still in 3000 |

- **Every edit held where it applies.**
- **Edits stay local, but not wholly.** More than 500 km from every edit,
  the people living under a kingdom with the same heart are 100 % in 1500,
  98.7 % in 2000, 95.1 % in 2500 and 92.9 % in 3000 (87 % in the worst
  century). The faith of those people is the same for 98.8 to 100 %.
- **A court that converts is an event, not a state.** It lasts while that
  kingdom goes on. With a year "until" the pin holds whoever rules the
  place: tried on the stored kingdoms, the court there held the pinned
  faith in every century from 2500 to 3000. That was not run as a full
  history.
- **Settings that touch only raids leave kingdoms and faiths as they
  are**: histories that differ in zeal or in the neighbours' raid chance
  have the same faith in every place and the same kingdoms.

## 7. The rest of the history

| | Earth | Tuned, random field (last report) | With faiths |
|---|---:|---:|---:|
| Kingdoms in 3000 | | 566 and 585 | 534 and 555 |
| Leagues and their share of the people | | 24 and 25; 22 % | 21 and 23; 19 and 20 % |
| People under an empire of 10 million and more | | 45 and 46 % | 44 and 44 % |
| Towns plundered in a century | 4.8 % (4.0 to 5.7) | 4.4 and 4.3 % | 4.5 and 4.0 % |
| A capital that kept its court | 4.3 % | 3.5 and 2.9 % | 3.7 and 2.8 % |
| A capital that lost its court | 16.3 % | 16.9 and 17.4 % | 16.4 and 13.3 % |
| A town that won a court | 16.7 % (8.7 to 29.6) | 10.6 and 9.4 % | 10.3 and 7.7 % |
| Km from a capital to the nearest (median) | 315 | 230 and 230 | 245 and 240 |
| Capitals with another within 200 km | 21 % | 39 and 42 % | 37 and 41 % |

- **The neighbours' raid chance had to rise again**, from 0.6 to 0.9: with
  0.6 plunder stood at 4.1 and 3.5 %.
- **The owner's first note still holds.** People and towns by what the land
  can carry are the same.
- **The owner's second note now has a cause**: a region is divided because
  of the faith its people hold, or because the owner pinned it.

## Layers

Four layers were added to the pages and looked at: "Faith of the people",
"Faith of the court (colour)", "Land disposed to division" (hatched) and
"Seats of the faith" (a diamond, larger for a high seat, ringed at the
founding place). The key lists the faiths; the pointer names the faith of
the people and of the court; the century's list tells of foundings and of
courts that changed faith. On the whole planet each faith fills a land of
its own, with the hatching on the lands of the three faiths of self-rule.
The regional page lies in the first faith's heartland: large kingdoms in
the generated history, a patch of small allied kingdoms inside the pinned
circle in the edited one.

## What this settles

Recommendations, for the owner to accept or change:

1. **Faith is part of the generated history**, as two layers: the faith of
   the people of every place and the faith of every court.
2. **A faith of self-rule is the cause of division.** It replaces the
   random field. A region pin overrides it either way.
3. **One document holds the faiths and the pins**, generated by default and
   written back filled in.
4. **A league is a pact of courts of one faith**; there is no alliance
   across faiths.
5. **Rule reaches 40 hours less far across a frontier between faiths.**
6. **Seats and high seats of a faith** are marks on towns, 120 and 300 km
   apart, that stay.
7. **Neighbours that are no rivals raid in 90 % of centuries** with these
   rules.

## Problems found

- **Self-rule as a trait of a faith rests on one comparison.** The table
  has two faiths. Christian lands governed themselves and Muslim lands did
  not, but that says nothing about faiths in general, and the table's own
  self-government begins only around 1200.
  ([Self-rule untied from faith](2026-11-18-self-rule-by-river-towns.md) looks inside
  Christian lands and proposes river towns in place of a faith.)
- **The table gives the ruler's faith, not the people's.** How fast people
  convert, how fast a word spreads and when a court turns are settings
  without an Earth figure here.
- **Too few towns lie near a frontier** (4 % within 300 km), so the whole
  history feels little of it and zeal does almost nothing. The faiths fill
  separate lands; later faiths founded inside older ones stay small (6 and
  1 % of the people).
  ([Frontiers of faith and authored situations](2026-11-13-frontiers-of-faith-and-authored-situations.md)
  takes this up.)
- **A change of rule is too gentle**: plunder 9 % against Earth's 20 %,
  and the capital stays in four cases of five against one in two.
- **A second generated document changes back more often**: 15 % of its
  changes of rule reverse in the next century (74 cases).
- **Edits ripple.** Seven people in a hundred far from every edit live
  under another kingdom by the year 3000.
- **Too many capitals still stand close** (37 and 41 % within 200 km
  against 21 %), as in the last reports.
- **A faith has no content.** No rite, no holy days, no orders, no
  pilgrimage; the founding place is only a mark.

## Limits

- One table of one part of the world and two faiths; its cities lie around
  one frontier, so its share of cities near a frontier is not the world's.
- The final rules ran in four histories: the generated document in both
  worlds, and the edited document and another seed in the first.
- The pin "until" for a court was tested on stored kingdoms only.
- Names of faiths are placeholders.
- No product code, schema or test changed. The document's format is a
  scratch format, not a schema.

## Sources

- M. Bosker, E. Buringh and J. L. van Zanden, "From Baghdad to London:
  unraveling urban development in Europe, the Middle East, and North Africa,
  800–1800", *Review of Economics and Statistics* 95 (2013); data and
  variable description on the Harvard Dataverse,
  [doi:10.7910/DVN/24747](https://doi.org/10.7910/DVN/24747), CC0.
  Downloaded for the measurement and deleted afterwards; the tables are
  kept.

## Files

Scripts and results are kept locally, not tracked. In
`artifacts/research-notes/town-falls/`: `earth_faith.py`
(`earth-faith.json`). In `artifacts/research-notes/living-world/`:
`faith.py` (the document, the faith of people and courts, seats; settings
`FAITH`, `FAITH_DOC` and `FAITH_*`), `f1_spread.py` (faiths over a stored
history), `f2_docs.py` (the test documents in `out/f1/docs/`),
`t36_faith.py` (`faith.json` in each run), `t37_edits.py` (`edits.json`),
`show_faith.py`; hooks in `t2_towns.py`, `polity.py` (`creed`, `zeal`) and
`p1_realms.py` (`PRONE_MASK`); faith layers in `t5_layers.py` and
`layers_viewer.html`. Runs `out/t/towns-sitefaithA` to `sitefaithG` (steps
and variants), the final `towns-sitefaithH-quick-100` and `-103`,
`sitefaithJ` (the six edits) and `sitefaithK` (another seed); each holds
`faiths.json`, the document as used. Pages
`out/layers/towns-sitefaithH-quick-100.html` and `-world.html`, and the same
for `sitefaithJ`.
