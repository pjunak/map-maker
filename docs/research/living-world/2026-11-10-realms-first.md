# Realms first: borders, relations and the towns under them — 2026-11-10

Follows [towns as information](2026-11-10-settlement-gazetteer.md). The owner
asked whether the generated towns make sense for the geography and the politics
around them, and proposed to start from borders and from the relations between
kingdoms and empires, and to place towns with those in hand.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Do the towns of the stored gazetteer fit the land, and fit the realms?
2. Can kingdoms be drawn from the land before any town competes?
3. Which relations between kingdoms follow from the map, and which must be authored?
4. What do towns take from borders and relations?
5. Does the result hold under small changes, and under pins?

## Answer in short

- **Geography was sound, politics was not.** In the stored gazetteer 94 of the
  100 largest towns stand on a navigable river and none in hills. But realms
  came last, from a contest among cities, so nothing in a town knew of a
  border: 45 % of people traded with a great city in another kingdom, borders
  ran through dense land a third more often than chance, and there were no
  relations at all.
- **Realms first works.** Kingdoms are placed from the population landscape:
  seats a reach apart on the best sites, territory by whose rule arrives first.
  Borders then follow drainage divides for 53 % of their length (34 % before).
- **Kingdoms must not remember.** Settled from each year's people alone, 97 %
  of people keep their kingdom through the whole history under a 3 % richer
  harvest, and 88 % of kingdom seats stay on their site. With elder seats
  given first claim, as towns have, it is 77 % and 21 %, no better than
  before. The price: kingdoms end and begin.
- **Relations follow from two measured things:** how open a border is, and how
  the people of the two sides compare. That gives overlords and clients,
  empires, rivals and allies, all of which a pin can override.
- **Towns answer to them.** Trade across a border is discounted by the
  relation, the capital is the kingdom's greatest town well inside its
  borders, and the roads between rival seats are guarded by fortress towns.
- **Town sites did not move.** Politics changes which towns grow, which rule
  and which are fortified, not where a market stands. Villages are untouched.
  Cities and capitals still change with a small change of settings.

## What replaced what

| Part | Stored gazetteer | Tried here |
|---|---|---|
| Order of work | Towns, trade, then seats and realms | People, realms and relations, then towns |
| Royal seats | Winners of a contest for rule among cities | Best sites a reach apart, ranked by people within reach and the site's worth |
| Territory | Whose rule arrives first | The same, with rule slowed in thinly peopled land, and carried over sea |
| Kingdoms in time | Seats keep what they held (memory) | Settled anew from each year's people; a lineage follows the seat |
| Capital | The seat | The kingdom's largest town well inside its borders; it can move |
| Empires | A second contest among royal seats | An overlord and its clients, from open borders and unequal weight |
| Relations | None | Client, rival, ally, neutral per pair of neighbours; pins override |
| Trade | Blind to borders | Discounted across a border by the relation |
| Border fortress | Any town on a main road across a border | Towns on the cheapest roads between the seats of rivals |

## Method

Aethelara `planet-3200k-v32`, the people and settings of the stored gazetteer,
3,000 years. Town sites, sizes by order, the freight graph and the history
steps are those of [towns as information](2026-11-10-settlement-gazetteer.md);
only what is listed here is new. One world, one seed; every constant is a
prototype's.

- **Hours of rule.** As before on land (walking, a barrier at rivers, the
  relief of drainage divides). New: rule crosses sailable water at sailing
  pace with a 12-hour landing at each shore.
- **Potential.** The people within about R hours of rule of each place, from
  one sparse solve per R. R = 15 hours marks thinly peopled land; R = 100 hours
  ranks seats.
- **Seats.** Candidates are the market sites of the year's people (the town
  rule in one pass), ranked by the 100-hour potential times the square of the
  site bonus (river, coast, mouth). A seat stands at least 140 hours of rule
  from every better seat and needs 300,000 people within 140 hours who are
  nearer to it than to any better seat. Each seat then moves to the best site
  of its realm at least 49 hours inside the borders.
- **Territory.** Each place follows the seat whose rule reaches it first. Rule
  is slowed where the 15-hour potential is under 20 people per km², by up to
  30 times. Land with a potential under 0.5 is nobody's.
- **Borders.** For every pair of neighbours: length, and the part that is
  *natural* (at sea, on a divide with 150 m of relief, across a river of
  300 m³/s, or through land with a potential under 5). The rest is *open*.
- **Clients and empires.** A neighbour presses with its people, in full across
  60 km of open border. A kingdom pressed by twice its own people becomes the
  client of whoever presses hardest. In one further round an overlord presses
  with the weight of its clients too, within 900 hours of rule of its seat.
  An overlord with at least three kingdoms and 8 million people is an empire.
- **Rivals and allies.** Blocs (an overlord with its clients, or a kingdom
  alone) within a factor of two of each other, with 60 km of open border, are
  peers. Each bloc's rival is the peer with the most people along their open
  border. Blocs that share a rival, and are not rivals, are allies.
- **Trade.** The competition of the stored gazetteer, with every pair of towns
  in different kingdoms discounted: 0.8 inside a bloc, 0.7 between allies, 0.5
  between neutrals, 0.2 between rivals. A capital draws trade as a site half
  again as good.
- **Capital.** The town with the most trade, counted in full only 49 hours
  inside the borders. It stays until another town scores 1.5 times as much. It
  holds 1 % of the kingdom's people, and 0.7 % of the empire's if it is the
  overlord's, as the seats did before.
- **Fortresses.** For each pair of hostile kingdoms, the roads between
  neighbouring towns across their border are ranked by hours of rule from seat
  to seat. Roads within 1.3 times the cheapest are guarded: the town at each
  end is a fortress. A kingdom's fortresses share 0.1 % of its people.
- **History.** Kingdoms, relations, trade and capitals are settled every 250
  years. A kingdom is the same as one of the step before when its seat lies
  within 60 km of that one's.

Borders at sea are left out of every comparison of what borders run through.
"One pass" means year 3,000 alone, on the towns of the stored gazetteer.

## 1. Do the stored towns make sense?

Share of each group at a kind of place, in the stored gazetteer:

| Place | All people | Towns | Great cities | 100 largest |
|---|---:|---:|---:|---:|
| On a navigable river | 6.9 % | 8.5 % | 76.6 % | 94 |
| On the coast | 6.0 % | 5.9 % | 20.4 % | 41 |
| At a river mouth | 0.3 % | 0.4 % | 19.0 % | 39 |
| In hills or mountains | 2.3 % | 2.3 % | 0.2 % | 0 |

Small towns sit where people are; large ones gather on water. That part needs
no change. The political part, against chance where chance is defined:

| Check | Stored gazetteer | Chance |
|---|---:|---:|
| Border length on a drainage divide | 33.9 % | 8.1 % |
| Border length through land over 20 people per km² | 54.1 % | 40.1 % |
| Border length through land under 5 people per km² | 19.3 % | 31.5 % |
| People whose city lies in another kingdom | 11.3 % | |
| People whose great city lies in another kingdom | 44.8 % | |
| People outside any kingdom | 3.5 % | |
| Seat is the kingdom's largest town | 86.3 % | |
| Seat within 25 km of a border | 2.8 % | |

Seats were central and large, because they were chosen among cities. Borders
were not: they fell wherever two seats' rule met, more often in dense land than
in empty land. Trade ignored them. A "border fortress" was any town where a
main road crossed any border, friend or foe.

## 2. Kingdoms from the land

Three attempts, the first two kept as findings.

**Natural regions alone.** Every place climbs the potential to a peak; peaks
merge across their highest saddle unless the saddle lies well below the lower
peak. This gives a nested set of regions with no settings but a threshold, and
it fails on plains: with the 15-hour potential and a 5 % threshold there are
1,016 regions, and the ten largest hold 51 % of all people; at 20 % they hold
81 %. A plain has no valley of people to stop at.

**Heartlands follow seats.** Seats where 1.5 million people live within reach,
then each region follows a seat across the highest saddles. Borders ran through
empty land as hoped, but seats could only stand on peaks, and the largest of
178 kingdoms held 70 million people.

**Seats a reach apart.** What limits a kingdom on a plain is how far rule
reaches. With seats at least a reach apart, in one pass:

| Reach, hours of rule | Kingdoms | People per kingdom, median |
|---:|---:|---:|
| 60 | 2,054 | 0.41 million |
| 120 | 710 | 1.04 million |
| 160 | 385 | 2.03 million |
| 250 | 156 | 5.43 million |

A reach of 140 hours, used from here on, gives kingdoms of 135,000 km² at the
median (47,000 to 303,000 for the middle 80 %), a circle of 207 km radius, and
2.3 million people. England is about 130,000 km². The reach was set to land
there; it is a setting, not a finding.

Two refinements mattered, both measured in one pass:

- **Centring.** Seats placed best-first tend to stand at the edge of the land
  left to them: 21 % were within 25 km of a border. Moving each to the best
  site well inside its own realm leaves 6 %.
- **Slow rule in thin land.** Without it, borders ran through dense land for
  45 % of their length; with it 38 % (sea borders included in both figures).

The result against the stored gazetteer, both through the full history:

| Check | Stored gazetteer | Realms first |
|---|---:|---:|
| Kingdoms | 388 | 379 |
| People per kingdom, median | 1.83 million | 2.27 million |
| Border on a drainage divide (chance) | 33.9 % (8.1) | 52.7 % (9.8) |
| Border on a divide, a river or thin land (chance) | 54.3 % (42.1) | 68.2 % (35.7) |
| Border through land over 20 people per km² (chance) | 54.1 % (40.1) | 46.9 % (44.9) |
| People outside any kingdom | 3.5 % | 0.4 % |
| People whose city lies in another kingdom | 11.3 % | 7.2 % |
| People whose great city lies in another kingdom | 44.8 % | 31.7 % |
| Great cities within 25 km of a border | 17.2 % | 10.2 % |
| Seat is the kingdom's largest town | 86.3 % | 93.7 % |
| Seat within 25 km of a border | 2.8 % | 2.4 % |
| Seat's distance from the people's centre, kingdom radii | 0.50 | 0.57 |

Borders now run through dense land about as often as chance, no longer a third
more. They still do not avoid it: 36 % of all border length is open country,
and that is where rivalries arise (section 4). The capital is slightly less
central than the old seat, because it is now the largest town, not the best
centre.

## 3. Do kingdoms hold?

One pass, the same change applied to both ways (realms first with its first
ranking, by the 40-hour potential):

| Change | Way | People in the same kingdom | Seats on the same site |
|---|---|---:|---:|
| Harvest 3 % richer | Competition among cities | 85.7 % | 70.9 % |
| Harvest 3 % richer | Realms first | 98.1 % | 85.0 % |

A richer harvest changes all places alike, which flatters a method that reads
the landscape. So the people of every place were also changed at random by 5 %,
smoothly over about a hundred kilometres. That test decided how seats are
ranked:

| Seats ranked by | People in the same kingdom | Seats on the same site |
|---|---:|---:|
| Potential at 40 hours | 76.6 % | 29.2 % |
| Potential at 40 hours × site bonus² | 88.0 % | 70.1 % |
| Potential at 100 hours | 79.4 % | 35.0 % |
| Potential at 100 hours × site bonus | 92.4 % | 75.8 % |
| Potential at 100 hours × site bonus² (used) | 92.9 % | 82.7 % |

On a plain many sites are nearly as good as each other, so a seat chosen by
people alone moves with any small change. A river junction or a mouth does not
move. Ranking by the site's worth ties seats to features of the land.

Through the whole history, against a 3 % richer harvest, three ways of carrying
kingdoms through time:

| Kept | Stored gazetteer | Elder seats stand first | Settled anew, seats on existing towns | Settled anew, seats on the year's market sites (used) |
|---|---:|---:|---:|---:|
| People in the same kingdom | 76.0 % | 76.8 % | 89.4 % | 96.9 % |
| Kingdom seats on the same site | 27.1 % | 21.4 % | 53.6 % | 88.4 % |
| Capitals on the same site | 27.1 % | 21.4 % | 31.1 % | 31.9 % |
| Fortress towns | | 8.3 % | 29.3 % | 52.7 % |
| Cities on the same site | 23.4 % | 23.0 % | 22.0 % | 22.8 % |
| Of the 100 largest towns, still among them | 23 | 23 | 29 | 36 |
| Kingdoms that ended, over the history | | none | 704 | 682 |
| Age of a kingdom, median | | 1,250 years | 500 years | 500 years |

- Giving elder seats first claim, as the town rule does, makes early choices
  permanent, and early choices differ. Realms first then holds no better than
  the stored gazetteer.
- Settled anew from each year's people, kingdoms hold. They hold best when a
  seat may stand on any market site of that year, since the towns that history
  has founded so far are themselves only 83 % the same.
- The price is turnover. A kingdom whose seat moves more than 60 km counts as
  ended, and 682 end over eleven steps. That is an effect of settling anew,
  not a model of conquest; it reads as history but explains nothing.
- Capitals and cities do not gain. They come from the trade competition, which
  a small change still re-rolls, as the earlier report found. The stored
  gazetteer with pins remains the answer for towns.

"People in the same kingdom" counts the people of each kingdom who stay with
its majority; by the identity of the seat the earlier report found 16 %.

## 4. Relations

At year 3,000:

| | |
|---|---:|
| Kingdoms | 379 |
| Clients of an overlord | 196 |
| Overlords that are not empires | 21 |
| Kingdoms with neither overlord nor client | 127 |
| Empires | 35 |
| Kingdoms per empire, median and most | 5, 17 |
| People in an empire | 70 % |
| Largest three empires, share of the world's people | 6.4 %, 6.0 %, 5.2 % |
| Pairs of rival blocs | 51 |
| Pairs of allied blocs | 24 |
| Blocs with no rival | 57 % |

Border length by the relation across it, and how much of it is open country:

| Relation | Share of border length | Open |
|---|---:|---:|
| Inside a bloc | 43.3 % | 46.3 % |
| Neutral | 41.7 % | 19.9 % |
| Hostile | 13.8 % | 48.7 % |
| Allied | 1.2 % | 56.5 % |

Of all border length, 37 % runs on a divide with relief, 31 % through thin
land, 15 % at sea, 2 % on a large river, and 36 % is open (the first four
overlap).

Rivalry sits on open borders between equals, and peace on natural ones. Ten of
eleven triples of neighbouring blocs with a tie on each side are balanced: that
is nearly built in, since allies are defined by a shared rival. Real relations
are less tidy (see Sources).

How imperial the world is, is one setting. In one pass, with 378 kingdoms:

| Overlord presses with | Rounds with the bloc's weight | Empires | People in empires | Largest |
|---|---:|---:|---:|---:|
| 2 times a kingdom's people | 0 | 23 | 29 % | 2.1 % |
| 2 times | 1 (used) | 33 | 58 % | 4.2 % |
| 2 times | 2 | 26 | 78 % | 9.1 % |
| 3 times | 8 | 13 | 64 % | 15.1 % |

## 5. Towns under realms

**Trade.** With trade alone, in one pass, borders move great cities inland:

| Nearest border within 25 km | Great cities without borders in trade | With |
|---|---:|---:|
| None | 332 | 391 |
| Inside a bloc | 33 | 27 |
| Neutral | 26 | 16 |
| Hostile | 13 | 5 |
| Allied | 2 | 3 |

Towns up to city size within 25 km of a hostile border lose 5 % of their
people, near a neutral one 2 %. People whose city lies in another kingdom fall
from 10.2 % to 6.0 %.

**Capitals.** With the seat at the kingdom's heart, the seat was the kingdom's
largest town in only 32 % of kingdoms: the heart of the land is not where
trade gathers. With the capital chosen as the largest town well inside, it is
94 %, and the capital holds 2.8 % of the kingdom's people at the median
(62,000; an imperial capital 245,000). Of the capitals 85 % stand on a
navigable river or the coast (all towns: 14 %): 186 are river ports and 127
sea ports. All 20 largest towns are capitals, 14 of them ports; of the 100
largest, 97 are capitals. In 30 % of kingdoms the capital is the town at the
heart.

**Fortresses.** 1,035 roads between rivals are guarded by 1,544 fortress
towns, one for every 15 km of open hostile border. 119 kingdoms have any, ten
each at the median. A fortress holds 550 people at the median (all towns 352);
62 are cities. They are not placed for defence: 5 % stand at a river crossing
on a trade road, no more than towns in general (6 %).

**Functions.** 1,519 towns are border fortresses, 1,871 border markets (a main
road across a border that is not hostile), 5,623 towns lie in a march (within
25 km of a hostile border).

## 6. History

| Year | Kingdoms | Empires | People in empires | Rival pairs |
|---:|---:|---:|---:|---:|
| 500 | 37 | 2 | 32 % | 4 |
| 1,000 | 115 | 6 | 36 % | 24 |
| 1,500 | 194 | 10 | 58 % | 28 |
| 2,000 | 262 | 18 | 61 % | 42 |
| 2,500 | 326 | 28 | 65 % | 48 |
| 3,000 | 379 | 35 | 70 % | 51 |

- Kingdoms are 500 years old at the median; a tenth are older than 1,750
  years and a tenth began in the last step.
- Capitals moved 46 times within a living kingdom; 41 towns are former
  capitals of kingdoms that still stand. Counting the capitals of ended
  kingdoms, 480 towns were once a capital and are not now.
- A client has been under its present overlord for 250 years at the median.
- Town history is as before: 146,301 towns, 6,468 cities, 432 great cities,
  30 metropolises, the largest of 1.17 million, 6.9 % of people in towns over
  5,000.

The history takes 13 minutes instead of 80 seconds; the two potentials take
about a minute at each of the twelve steps.

## 7. The tables

`gazetteer.csv` keeps the columns of the stored gazetteer and adds, per town:
kingdom, crown (the overlord's capital), empire, the relation across the
nearest border within 25 km, and the marks capital, imperial capital, former
capital, fortress and march.

`realms.csv` has one row per kingdom: capital and its people, people, founding
year, capital since, rank (imperial crown, overlord, client, kingdom),
overlord, crown and since when, rival and allied crowns, neighbours, open and
hostile open border in km, towns, fortresses, largest town.

## 8. Pins and a thin world

A pin sets the relation between two kingdoms. One pass, two pins:

| Pin | Fortresses | Towns changed by over 5 % | Within 1,000 km | Of the 100 largest, kept |
|---|---:|---:|---:|---:|
| The tensest rivalry (26 and 20 million people) made an alliance | 77 fewer | 135 | 90 % | 96 |
| A quiet open border made hostile | 19 more | 41 | 100 % | 98 |

No town further than 2,000 km changed by 5 % in either case. A repeat gives
identical kingdoms, relations, sizes and fortresses.

A thin world was the weak point of the stored gazetteer: with an eighth of the
capacity it had 32 royal seats and half the people in a kingdom. Here, with an
eighth of the people of year 3,000 everywhere, in one pass: 226 kingdoms
holding 97 % of people with the same need of 300,000, and 379 with the need
scaled to the world's people, 95 % of people in the same kingdom as in the
full world. There are no empires in either: the floor of 8 million people is
still absolute.

## What this settles

| Question | Answer |
|---|---|
| Do the towns make sense? | For the land, yes. For the realms, not in the stored gazetteer; with realms first trade, capitals and fortresses answer to borders. |
| Borders or towns first? | Borders. Kingdoms need the people and the land, not the outcome of the town competition, and hold far better without it. |
| Natural borders? | Half of border length follows divides. A third is open country, and no method can avoid that on a plain. |
| What limits a kingdom? | Reach. Natural regions alone give ten realms with most of the world. |
| Where is the seat? | Ranked by people within reach and by the site. The capital is the largest town well inside, and may differ from the heart. |
| Should kingdoms remember? | No. Settled from each year's people they hold under a change of settings; with elder seats first they do not. |
| Can relations be generated? | A first proposal can: client, rival, ally and neutral from open border and weight. They stay pins for the author to change. |
| What do towns take from politics? | Size (trade across borders), rank (capital), function (fortress, border market, march). Not their site. |

Changes to earlier recommendations:

- The synthesis's civilization build should order its steps people, realms,
  relations, towns. Seats from a contest among cities are dropped.
- The peoples document gains the reach of a kingdom, the weight that makes an
  overlord, and the discount on trade by relation. Relations join the pins.
- Kingdoms and borders can be generated again from the settings; towns,
  cities and capitals still need the stored gazetteer.
- The gate of the civilization slice gains: kingdoms hold under a local change
  of people and through the history, and a relation pin changes only its
  surroundings.

## Problems found

- **Town sites never move.** The owner asked for good places for towns and
  villages from the politics. Here politics picks among market sites; it adds
  none. A fortress stands where a market already was, not at the ford or the
  hill a commander would choose.
- **Villages are untouched.** They are a regional step. What this layer can
  hand down per place is the kingdom, the relation across the nearest border
  and the march; nothing was tested.
- **Kingdoms end for no reason.** Settling anew is what makes them hold, and
  it also ends 682 of them. A history of conquest and union would need its own
  rules.
- **Open borders stay.** A third of border length is open and as densely
  peopled as the interior. Thinning the people of the marches was not tried.
- **Relations are too tidy.** One rule each for client, rival and ally; no
  wars, no dynasties, no faith or people to divide or bind. Over half the
  blocs have no rival.
- **Nearly every large town is a capital.** With 379 kingdoms and the capital
  the largest town, 97 of the 100 largest are capitals. Great trading towns
  that rule nothing are missing.
- **Empires are the weakest part.** One setting moves the share of people in
  empires from 29 % to 78 %, and the floor is an absolute number of people.
- **Sea realms are plain neighbours.** Rule crosses the sea, but there are no
  sea powers, colonies or naval rivals.
- **Cost.** Ten times the run time of the stored gazetteer.

## Limits

- One world, one seed, one people. Reach, need, discounts and thresholds are a
  prototype's; the reach was set to give kingdoms the size of medieval ones.
- No Earth data on relations was used as a test. The sources below give the
  direction of each rule, and were mostly seen in summary only.
- The noise test was run on realms first only, in one pass.
- The sense checks are this report's own; they were written after seeing the
  stored gazetteer.
- No product code, schema or test was written.

## Sources

Seen in summary or abstract only unless stated.

- Bremer, S. (1992).
  [Dangerous dyads](https://ideas.repec.org/a/sae/jocore/v36y1992i2p309-341.html).
  *Journal of Conflict Resolution* 36: 309–341. Neighbours are the pairs most
  likely to go to war; pairs near equal in power more than unequal ones.
- Maoz, Z., Terris, L., Kuperman, R. and Talmud, I. (2007).
  [What is the enemy of my enemy?](https://cris.haifa.ac.il/en/publications/what-is-the-enemy-of-my-enemy-causes-and-consequences-of-imbalanc/)
  *Journal of Politics* 69: 100–115. States that share enemies are often allies
  and enemies at once: real relations are not balanced.
- Redding, S. and Sturm, D. (2008).
  [The costs of remoteness](https://collaborate.princeton.edu/en/publications/the-costs-of-remoteness-evidence-from-german-division-and-reunifi/).
  *American Economic Review* 98. West German towns near the new border grew
  0.75 points a year slower over forty years, about a third in all, from lost
  trade. The distance that defines "near" was not confirmed.
- McCallum, J. (1995) and Anderson, J. and van Wincoop, E. (2003), after
  [a summary](https://voxeu.org/article/estimating-border-effects-international-trade-user-beware):
  a peaceful modern border cuts trade by a third to a half; the first estimate
  was a factor of 22.
- Pounds, N. and Ball, S. (1964). Core-areas and the development of the
  European states system. *Annals of the Association of American Geographers*
  54: 24–40, after a
  [commentary](https://revistas.ucm.es/index.php/GEOP/article/download/47555/44576/79472):
  states that grew from a core area, with France as the model.
- [Frontière de fer](https://en.wikipedia.org/wiki/Fronti%C3%A8re_de_fer):
  Vauban's rule that no fortress on the northern border be out of hearing of
  cannon shot from another. No count or spacing was found.
- Azgaar's Fantasy Map Generator has had state relations since version 1.0
  ([changelog](https://github-wiki-see.page/m/Azgaar/Fantasy-Map-Generator/wiki/Changelog)).
  Its rules could not be read: the source file was not found at the paths tried.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `realm.py` (potential, seats, territory), `polity.py` (borders,
relations, trade with borders, capitals, fortresses), `p0_sense.py`,
`p1_realms.py`, `p2_towns.py`, `p3_history.py`, `p4_gazetteer.py`,
`p5_draw.py`, `p6_tests.py`, `p7_old_history.py`, with results, both tables
and the pictures under `out/p`.
