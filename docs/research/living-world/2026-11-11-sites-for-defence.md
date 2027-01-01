# Sites for defence: where strongholds and towns stand — 2026-11-11

Follows [realms first](2026-11-10-realms-first.md), which left fortresses
standing wherever a market already was. The owner chose sites picked for
defence as the next round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Where do real castles and towns stand, in numbers?
2. Which places of a kingdom must be defended?
3. Where inside its 12 km cell does a stronghold stand, and where the town?
4. Do these places hold under a change of settings, under a pin, and between
   overlapping maps?

## Answer in short

- **Real castles stand over water, real towns at it.** Of 378 defensive
  castles in three hilly regions of Europe, half are within 370 m of a stream
  and 40 m above it; 30 % stand on a spur above a stream, 18 % on a high point
  and 15 % low by the water (random ground: 7, 8 and 6 %). Towns are as close
  to the stream but 13 m above it.
- **The earlier fortress towns guarded the wrong roads.** They stood on the
  roads between rival capitals. Seen from the enemy's side, they lie on ways
  that carry 45 % of the people who would come.
- **A kingdom is entered in few places.** Five ways carry 91 % of a kingdom's
  enemies at the median. A stronghold on each great way gives 569 strongholds:
  337 at the open edge, 127 behind a pass, 104 at a landing, one behind a
  river. At this scale rivers are roads, not walls.
- **Guard the way to the heart, not to the capital.** Capitals change with a
  small change of settings; the heart of a kingdom does not. Under a 3 %
  richer harvest 71 % of strongholds keep their place when ways lead to the
  heart, 51 % when they lead to the capital.
- **Inside the cell, the town comes first.** The town stands where the way
  crosses a stream; the stronghold on the highest ground within 1.5 km of it.
  Generated towns then sit 260 m from a stream and 11 m above it, as Earth's
  do. Strongholds gain less height than Earth's castles, because the sampled
  ground offers less.
  ([Strongholds on local ground](2026-11-12-strongholds-on-local-ground.md) corrects this: on ground
  as gentle as these cells real castles gain no height, so the rule
  over-climbed, and it is replaced.)
- **A site must be worked out once and kept.** Chosen from a locally routed
  road, 4 of 10 strongholds moved kilometres when the map window was shifted.
  Placed against the straight way, 9 of 10 stay within a pixel. Each cell
  takes two minutes, so only strongholds and capitals can be sited this way
  now, not 146,000 towns.

## Method

**Real sites.** OpenStreetMap `historic=castle` and `place=town|city` in four
boxes: Bohemia (49–51° N, 13–15° E), the middle Rhine (49–51° N, 6–8° E),
Wales (51–53° N, 5–3° W) and the Dutch–German lowland (52–53° N, 5–7° E).
Castles tagged defensive, fortress or citadel count as defensive; manors,
palaces and stately homes are kept apart. The ground is Copernicus GLO-90 on a
90 m grid; streams are cells that drain 20 km² or more. Per site:

- height above the mean ground within 500 m ("height gained");
- rank of that height among all ground within 5 km;
- distance to the nearest stream and height above it; slope; relief within 1 km.

Classes, in this order: *spur above a stream* (within 500 m of a stream and
20 m or more above it), *high point* (top tenth within 5 km), *by the water*
(within 300 m and under 10 m above), *other*. 20,000 random points of ground
per region give the baseline.

**Ways of the enemy.** For every kingdom with a hostile bloc, the people of
its enemies walk the cheapest way to the kingdom's heart, over the hours of
rule of realms first. Neutral dry land is closed to them; the sea is open. The
ways merge like streams. Where a way enters the land of the kingdom's bloc is
a gate; a way carrying 3 % or more of the kingdom's enemies is a great way.

**Strongholds.** On each great way, within 30 hours of march of the bloc's
edge: behind the strongest barrier of 5 hours or more (a river to cross, a
divide to climb, a landing), or at the edge where there is none.

**Inside the cell.** Local windows of the generated world, 9 km in radius at
90 m a pixel, as the Earth data. Streams are the world's rivers from 20 km² of
catchment. The straight way through the cell runs from where the enemy comes
to where he goes.

- The town stands where that way crosses a stream, on gentle dry ground of the
  inner bank; in the middle of the cell if no stream is crossed.
- The stronghold takes the highest buildable ground (slope under 15°) within
  1.5 km of the town. Where less than 5 m is to be gained, it stands at the
  town's crossing.
- The road is the cheapest path across the cell through the town.

The sample is 20 cells: 15 strongholds (seven open, five behind a pass, three
at a landing; the greatest of each kind, at least 400 km apart, from a first
version of the rule), the three largest capitals and two cities at random. Ten
cells have a twin window shifted 3 km east and a twin at 45 m a pixel.

## 1. Where real castles and towns stand

Three hilly regions together; lower quartile, median, upper quartile:

| | Random ground | Defensive castles (378) | Towns (509) |
|---|---:|---:|---:|
| Distance to a stream, km | 0.74, 1.65, 2.82 | 0.18, 0.37, 1.57 | 0.18, 0.38, 1.35 |
| Height above that stream, m | 31, 72, 127 | 13, 40, 93 | 5, 13, 31 |
| Height gained over the ground within 500 m, m | −7, 0, +7 | −8, +1, +26 | −8, −2, +2 |
| Rank of that height within 5 km | 0.25, 0.50, 0.75 | 0.21, 0.59, 0.92 | 0.23, 0.42, 0.67 |
| Slope, degrees | 2.4, 4.6, 8.1 | 2.8, 6.1, 11.0 | 1.1, 2.2, 3.7 |

| Class | Random ground | Defensive castles | Other castles (622) | Manors and palaces (539) | Towns |
|---|---:|---:|---:|---:|---:|
| Spur above a stream | 7 % | 30 % | 18 % | 9 % | 9 % |
| High point | 8 % | 18 % | 12 % | 5 % | 2 % |
| By the water | 6 % | 15 % | 19 % | 19 % | 31 % |
| Other | 79 % | 37 % | 50 % | 67 % | 57 % |

- Castles and towns share the stream; what separates them is height. A castle
  is as near the water as a town and three times as high above it.
- Castles are of two kinds. A quarter hold a point in the top 8 % of their
  surroundings; another quarter sit lower than most ground around them.
- In the lowland there are four defensive castles, too few to count. Its 71
  towns stand higher than 72 % of the ground within 1 km (random: 51 %): in
  flat country a town takes the dry rise.
- GLO-90 is a surface model: trees and buildings add height, most visibly in
  the lowland.

## 2. Ways and strongholds on the planet

| | |
|---|---:|
| Kingdoms with an enemy | 178 of 379 |
| Places where enemy ways enter the bloc, per kingdom (median) | 36 |
| Great ways per kingdom (median) | 5 |
| Share of a kingdom's enemies on its great ways (median) | 91 % |
| Great ways | 929 |
| Strongholds | 569 |
| Kingdoms that hold one | 151; two each at the median, 18 at most |
| Open hostile border per stronghold | 41 km |

What strongholds stand behind:

| | Strongholds |
|---|---:|
| Nothing: the open edge | 337 |
| A pass | 127 |
| A landing | 104 |
| A river | 1 |

Rivers hardly ever bar the way. Kingdoms grew along them, borders seldom run on
them (2 % of border length), and an enemy comes down a valley more often than
across it. A river counts here from about 400 m³/s; smaller ones matter inside
the cell (section 3).

Strongholds and towns: 50 % of strongholds stand on a town's place and 45 %
beside one (the next place of the mesh); 5 % stand alone. 283 towns are
strongholds, 46 of them cities and 31 capitals.

Against the earlier rule:

| | Earlier fortress towns | Strongholds |
|---|---:|---:|
| Places | 1,544 | 569 |
| Great ways with one on them | 57 % | all |
| Enemy people on those ways | 45 % | all on great ways |
| Strongholds that were fortress towns | | 24 % |

How exposed kingdoms are: on its greatest way, a kingdom's heart lies 68 hours
of march from where the enemy enters, at the median. A third lie within 16
hours. Half of all great ways meet no barrier of 5 hours between the edge and
the heart.

Three versions were tried:

| Version | Strongholds | Kept in place under a 3 % richer harvest |
|---|---:|---:|
| Ways to the capital; each kingdom defended at its own border; neutral land open | 611 | 51 % |
| The same, ways to the heart | 594 | 71 % |
| Ways to the heart; neutral land closed; the bloc defended at its edge (used) | 569 | 68 % (73 % within 15 km, 81 % within 50 km) |

The first two put strongholds deep inside empires, where an enemy had marched
through a neutral or an ally. The earlier fortress towns kept 53 % in the same
test.

A pin stays local: with the greatest rivalry made neutral, 63 strongholds
fall away, none appears, and all 63 lie in the two blocs.

## 3. The place inside the cell

Twenty cells of the generated world against the Earth figures of section 1
(lower quartile, median, upper quartile):

| | Generated towns | Earth's towns | Generated strongholds | Earth's defensive castles |
|---|---:|---:|---:|---:|
| Distance to a stream, km | 0.18, 0.26, 0.62 | 0.18, 0.38, 1.35 | 0.39, 0.65, 0.89 | 0.18, 0.37, 1.57 |
| Height above that stream, m | 4, 11, 16 | 5, 13, 31 | 16, 23, 51 | 13, 40, 93 |
| Height gained within 500 m, m | −2, −1, 0 | −8, −2, +2 | +5, +8, +16 | −8, +1, +26 |
| Slope, degrees | 0.9, 1.5, 4.2 | 1.1, 2.2, 3.7 | 0.7, 1.4, 2.6 | 2.8, 6.1, 11.0 |

- Towns match. Fourteen of twenty stand at a crossing; in six cells no stream
  crosses the way and the town stands in the middle.
- Strongholds: 13 on a high point, 4 on a spur above a stream, 1 by the water,
  2 other. The rule always takes the height, so 85 % hold a spur or a high
  point where 48 % of real castles do, yet they gain less: 8 m at the median
  against 26 m for the upper quarter of real castles.

They gain less because the ground offers less:

| Ground | Generated cells | Earth, hilly regions | Earth, lowland |
|---|---:|---:|---:|
| Relief within 1 km, m | 24, 40, 74 | 78, 117, 167 | 10, 16, 22 |
| Slope, degrees | 0.8, 1.6, 3.0 | 2.4, 4.6, 8.1 | 0.3, 0.6, 1.3 |
| Best height to gain within 5 km, m | 9, 12, 23 | 48, 62, 79 | 15, 17, 19 |
| Distance to a stream, km | 0.58, 1.41, 2.61 | 0.74, 1.65, 2.82 | 0.72, 1.62, 2.94 |

The sampled cells lie on peopled borders and coasts, between Earth's lowland
and its hill country in relief. For that relief they offer few outstanding
points: 12 m to gain where 40 m of relief lies within a kilometre. Whether the
local terrain lacks knolls and spurs, or the sample is simply gentle, this
round cannot say; the Earth figure also includes trees and buildings. Streams
are as dense as on Earth.

## 4. Do sites hold between overlapping maps?

The same cell seen in a window shifted 3 km, and at half the pixel size. A
pixel is 90 m.

| Rule | Strongholds that moved over 150 m (of 10) | Towns that moved over 150 m (of 10) |
|---|---:|---:|
| Beside a road routed in the window; shifted | 5 (four of them over 2 km) | 6 |
| Against the straight way, on the height over the town; shifted | 1 (2.1 km) | 0 |
| The same; half the pixel size | 1 (0.3 km) | 1 (0.9 km) |

A road routed across a window takes another course when the window moves, and
everything placed beside it moves with it. Placed against the straight way and
the world's own rivers, sites stay within about a pixel. The cases that still
move are near-equal heights.

So a site cannot be read off whatever map is open. It has to be worked out
once, in a window fixed to its cell, and stored with the place. A new cell
takes about two minutes of local terrain.

## What this settles

| Question | Answer |
|---|---|
| Where do fortresses belong? | On the few ways an enemy would take to a kingdom's heart, at the edge of its bloc or behind the first pass or landing. |
| How many? | 569 for 178 kingdoms with an enemy: the great fortresses, not every castle. Earth's three regions hold about one defensive castle per 250 km². |
| Capital or heart? | Heart. It holds under a change of settings; the capital does not. |
| Where inside the cell? | Town at the stream crossing, stronghold on the height within 1.5 km of it. |
| Does it look like Earth? | Towns do. Strongholds stand right but low, on gentler ground than Earth's castles had. |
| Can any map place them? | No. Sites must be fixed once per cell and stored. |

Changes to earlier recommendations:

- Fortress towns of realms first are replaced by strongholds on enemy ways;
  the towns at or beside them are the fortress towns.
- The gazetteer gains a stored site per stronghold and capital, worked out in
  a window fixed to the cell. Other towns keep the mesh place until local
  terrain is cheaper, or are sited when a map of them is first opened.
- The peoples document gains nothing; the rule has four numbers of its own
  (share of a great way, depth, barrier, reach of the height).

## Problems found

- **Not in the gazetteer.** Strongholds are a separate table. Town sizes,
  garrisons and functions are unchanged, and lone strongholds (5 %) are not
  places yet.
- **One kind of castle.** The rule always climbs. Real castles are also low by
  the water (15 %) or on ordinary ground (37 %). A draw per site with Earth's
  shares would give the mix; it was not tried.
- **Local ground may be too smooth.** 12 m to gain against Earth's 62 m in
  hill country. The sample is small and gentle, so this is a question for the
  terrain work, not a finding.
  ([Strongholds on local ground](2026-11-12-strongholds-on-local-ground.md) answers it: rugged cells
  offer as much height as Earth's.)
- **Capitals lie open.** A third of kingdoms are within two days of the
  enemy's entry and half the great ways meet no barrier. Nothing here moves a
  capital to safety or adds a second line.
- **Strongholds follow relations.** 68 % keep their place under a small change,
  because rivalries and hearts change; they need storing and pinning like towns.
- **Rivers as walls are missed** on the mesh below 400 m³/s, and passes are
  rare at 12 km (the earlier report found only 52 on trade roads).
- **Cost.** Two minutes a cell; 948 strongholds and capitals would take about
  30 hours.
- **Towns are not walled, villages untouched.**

## Limits

- One world, one seed, one people; four numbers set by hand.
- Twenty cells, chosen among the greatest strongholds and capitals, not at
  random; fifteen of them from a first version of the stronghold rule.
- Earth: four boxes in Europe, castles of all centuries as mapped by
  volunteers, towns at their present centres, a surface model with trees and
  buildings, and rivers that enter a box counted from its edge.
- No Earth data on where fortresses stand along a frontier was used.
- No product code, schema or test was written.

## Sources

- Castles and towns: © OpenStreetMap contributors, under the
  [Open Database Licence](https://www.openstreetmap.org/copyright), read through
  the Overpass API on 2026-11-11.
- Ground: Copernicus DEM, GLO-90 (© DLR e.V. 2010–2014 and © Airbus Defence and
  Space GmbH 2014–2018, provided under COPERNICUS by the European Union and
  ESA; read from the public AWS bucket). Tiles were deleted after the
  measurement.

## Files

Scripts and results are kept locally, not tracked. In
`artifacts/research-notes/defence-sites/`: `earth_sites.py` with
`earth-sites.json`. In `artifacts/research-notes/living-world/`: `defence.py`
(barriers, ways, strongholds), `sitefeat.py` (the site measures),
`p8_corridors.py`, `p9_windows.py`, `p10_sites.py`, `p11_draw.py`, with
results under `out/p` (`corridors-heart.json`, `strongholds.csv`,
`defence-region.png`) and `out/p9` (`sites.json`, pictures).
