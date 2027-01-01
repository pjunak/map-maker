# Towns that recover: regrowth, fortune and resettled sites — 2026-11-11

Follows [troubles and falls](2026-11-11-troubles-and-falls.md), which left two
problems: towns that fall do not come back, and no town booms. The owner chose
these for the next round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How often did Europe's towns really come back after a fall?
2. How fast do people regrow after a pestilence?
3. What makes a town thrive beyond its place among towns?
4. What becomes of a deserted site?
5. Do falls and repeatability hold under the new rules?

## Answer in short

- **The earlier reading of Europe was wrong.** A third of Europe's towns were
  back at their old numbers within a century of a fall, but Europe's towns as
  a whole grew 18 to 36 % in most centuries. Measured against that growth only 8 %
  regained their place, and 82 % never did by 1800. Towns that lose their
  place mostly stay down on Earth too.
- **People now regrow as Europe did.** A land below the most people it has
  held regrows at 2 % a year, which takes it from 74 % to 96 % of its old
  numbers in a century, as Europe from 1400 to 1500. Beyond that it grows at
  the old slow rate.
- **Towns have a fortune.** Each century brings a town a turn of fortune drawn
  from its place and the century, and part of it lasts. Town changes now
  spread as Europe's: against the median of the century, × 0.59 at the lowest
  tenth and × 1.57 at the highest (Europe × 0.54 and × 1.67).
- **Recovery matches.** Of towns that lost a third of their place, 7 % regain
  it within a century and 15 % within two (Europe 8 % and 13 %).
- **A deserted site keeps its record.** When its market holds enough people
  again the old town is resettled before any new site is taken: 92 % of
  deserted sites, after one century at the median.
- **What happens to a town now repeats.** Under a 3 % richer harvest 85 % of
  towns change in the same direction in the same century (76 % before),
  because fortunes and calamities come from the place, not from the people.
- **Falls are judged more carefully.** 59 kingdoms fall into chaos. A growing
  kingdom with one bad decade no longer counts.
- **Open:** too many towns end far below their best (35 % under half of it;
  Europe 22 %), and a former capital keeps too little.

## Method

Scratch code in `artifacts/research-notes/living-world/`, world Aethelara,
3,000 years in steps of a century, the troubles of the last report. Every run
is repeated with farming 3 % richer.

- **Regrowth.** A place keeps the most people it has held. Below that, and
  below the land's capacity, it regrows at 2 % a year; otherwise at the
  people's own 0.7 %. The reason: the fields are already cleared.
- **Fortune.** A town's fortune is a number in logs. Each century it keeps
  0.6 of what it had and takes a turn of usual size 0.33 (× 1.39 or × 0.72),
  drawn from the town's place and the century alone. It multiplies the size
  the town's trade calls for. The capital is still chosen by lasting trade,
  not by fortune. A turn one and a half times the usual is marked as a sharp
  rise or fall.
- **Deserted sites.** A town that loses its market becomes a deserted site
  with its founding year and peak. Deserted sites are offered their market
  again before any new site, after the living towns.
- **Falls.** A kingdom has fallen if it does not go on, its land had lost 15 %
  of its people at the worst moment of the century, and the land ends the
  century with fewer people than it began.
- **Measure against the growth of the time.** Every town's size is divided by
  the median growth of towns up to its year, in Europe and in the model alike,
  so that a town is back when it holds its old place, not merely its old
  number. Europe's table covers 1,100 years, so the model is also measured
  over its last 1,100.

## 1. What Europe's towns did

Towns of 5,000 and more that fell by a third in a century (Buringh, 700 to
1800):

| | In plain numbers | Against the growth of the time |
|---|---:|---:|
| Back within 100 years | 34 % | 8 % |
| Back within 200 years | 49 % | 13 % |
| Never back by 1800 | 39 % | 82 % |

- **The median town grew 18 to 36 % a century**, except 1300 to 1400 (× 0.67,
  the Black Death) and 1600 to 1700 (× 1.00). A town back at its old number
  two centuries later had usually lost ground to its neighbours.
- **Against the growth of the time, 64 % of towns stood below their best in
  1800 and 22 % under half of it.**
- **The spread of changes is wide and even.** Against the median of the
  century a tenth of towns lose 46 % or more and a tenth gain 67 % or more
  (direct estimates, 1,720 town-centuries).

This corrects the last report, which compared a nearly full generated world
with a growing Europe in plain numbers and called the gap a problem.

## 2. People that regrow

| | Slow regrowth (last report) | Quick regrowth |
|---|---:|---:|
| People in year 3000, of the untroubled world | 89 % | 97 % |
| Place-centuries that end a tenth or more lower | 11 % | 8 % |
| The same at the lowest point of the century | not kept | 16 % |
| A quarter or more lower at the lowest point | not kept | 6 % |

- **A century's end hides the blow.** A pestilence early in a century is
  mostly made good by its end. The fewest people of every century are now
  kept beside the people at its end.
- **The rate rests on one case**: Europe from about 52 to 67 million between
  1400 and 1500, against 70 million before the Black Death.

## 3. Fortune

Two ways were tried.

- **As pull in the competition between towns: rejected.** A fortune that made
  a town a better or worse market reshuffled the whole order every century:
  of the 100 largest towns 51 were left after a century and 5 after five, and
  the median town of 5,000 halved. The order of towns is touchy, which is also
  why cities and capitals move under a small change of settings.
- **As a multiplier on the town's own size: kept.** It moves the town and
  leaves its neighbours alone.

What happens to a town in the century something happens to it (towns of 1,000
and more):

| What happened | Cases | Median change | The century after |
|---|---:|---:|---:|
| Fortune rose sharply | 6,643 | × 1.57 | × 0.81 |
| Fortune fell sharply | 6,734 | × 0.60 | × 1.08 |
| A calamity of its own | 10,026 | × 0.77 | × 1.12 |
| Sacked | 386 | × 0.55 | × 0.85 |
| Lost its court, not sacked | 731 | × 0.63 | × 0.65 |
| Won a court | 756 | × 3.03 | × 1.10 |
| In land that nobody rules | 570 | × 0.38 | × 0.77 |

A sharp rise fades and a sharp fall is partly made good, as the fortune
settles back.

## 4. Deserted sites

| | |
|---|---:|
| Desertions in 3,000 years | 39,600 |
| Resettled on the same site | 92 % |
| Centuries deserted (median) | 1 |
| Deserted at the end | 2,960 |
| Worst century (2700 to 2800) | 7,800 of 125,000 towns |
| Deserted towns that had reached 5,000 | 332 |

A resettled town keeps its founding year and its peak, so its record reads
"founded 500, deserted 600, resettled 700". Before, the town count dropped and
new towns with no past took the old sites.

## 5. Towns against Europe

Towns of 5,000 and more, from the year 1500 on:

| Measure | Europe | Last report | This round |
|---|---:|---:|---:|
| Change against the median of its century, lowest tenth | × 0.54 | × 0.66 | × 0.59 |
| The same, lowest quarter | × 0.78 | × 0.88 | × 0.78 |
| The same, highest quarter | × 1.28 | × 1.09 | × 1.25 |
| The same, highest tenth | × 1.67 | × 1.28 | × 1.57 |
| Of the 100 largest, still there after 100, 300, 500 years | 78, 60, 48 | 85, 69, 58 | 82, 66, 55 |
| Growth of one century against the next | −0.1 | 0.10 | 0.05 |

After a fall by a third, against the growth of the time, over 1,100 years:

| Measure | Europe | Last report | This round |
|---|---:|---:|---:|
| Back within 100 years | 8 % | 4 % | 7 % |
| Back within 200 years | 13 % | 7 % | 15 % |
| Never back | 82 % | 87 % | 67 % |
| Below their best at the end | 64 % | 87 % | 77 % |
| Under half their best at the end | 22 % | 35 % | 35 % |

- **Spread, turnover and recovery now fit.**
- **Too many towns end far from their best.** See the problems below.
- **In plain numbers few towns come back** (6 % within a century), because
  this world is nearly full and its median town does not grow. That is the
  world, not the towns: a growing age would show Europe's figure.

Three lives from the run:

- The largest town at the end is a hamlet of 244 people in 2000. It wins a
  court in 2100 (27,000), its fortune rises in 2300 (350,000), and it holds
  1.5 million in 3000.
- An imperial capital of 305,000 in 1800 is sacked and loses its court by
  2000 (74,000), is struck by a calamity in 2200 (12,700) and has 112 people
  in 3000.
- One town wins a court five times and is sacked four times in 3,000 years,
  swinging between 2,600 and 91,000 people.

## 6. Falls

| | Last report | This round |
|---|---:|---:|
| Kingdoms ever | 1,129 | 1,073 |
| Ends per kingdom and century | 14.6 % | 13.1 % |
| Kingdoms that ended in a century of loss | 67 | 84 |
| Of them fallen into chaos | 45 | 59 |
| Their land then went to a new kingdom, to one that stood | 20, 25 | 37, 22 |
| Lawless for one century only (by people) | 90 % | 94 % |

- **Judged at the worst moment, more kingdoms fall**, because quick regrowth
  hides a loss by the century's end. Pestilence struck 36 of the 59 hardest,
  drought 22, cold 1.
- **Without the third condition 13 of 72 falls were wrong**: frontier
  kingdoms whose land ended the century with more people than it began.
- **A fallen land is more often resettled by a new kingdom than taken**,
  because its people are back within the century.

## 7. Does the same history come out again?

Under a 3 % richer harvest:

| | Last report | This round |
|---|---:|---:|
| People in the same kingdom, per century (median, lowest) | 97 %, 91 % | 96 %, 90 % |
| Ends that happen again in the same century | 88 % | 86 % |
| Towns of 5,000 that change in the same direction | 76 % | 85 % |
| Towns that shrank: also shrank in the other world | 72 % | 87 % |
| Of the 100 largest towns, shared | 36 | 41 |
| Capitals within 30 km of a capital | 48 % | 48 % |
| Sacked: the same town in the same century | 31 % | 28 % |

- **What is drawn from the place repeats.** Fortunes, calamities and troubles
  are the same in both worlds, so most of what a town goes through is too.
- **What follows the capital does not.** Capitals still move, and with them
  sacks and lost courts.

## Layers

The two pages were rebuilt for this history (region 8.6 MB, whole planet
5.3 MB) with 23 layers. New: a layer for fortunes that rose or fell sharply,
and deserted towns that leave the map when they are resettled. The pointer box
also names a town won, resettled or turned by fortune in the century. Checked
in a small browser pane: switches, the century slider, play and the pointer
box work and no error is logged.

## What this settles

Recommendations, for the owner to accept or change:

1. **People regrow fast to their old numbers and slowly beyond.** The fewest
   people of each century are kept beside those at its end.
2. **A town has a fortune**, drawn from its place and the century, partly
   lasting, multiplying its own size and never its pull on trade.
3. **A deserted site keeps its record** and is resettled first.
4. **A fall is judged at the century's worst moment**, and only when the land
   ends the century lower.
5. **Towns are compared with Earth against the growth of the time.**
6. **Everything drawn from a place and a century is a value that can be
   overridden**: a trouble, a calamity, a turn of fortune. The owner asked for
   detailed settings for events, kingdoms, wars and wonders, generated by
   default and editable; that design is set aside for a session of its own.

## Problems found

- **Too many towns end far below their best**: 35 % under half of it over
  1,100 years against 22 % in Europe. Most are towns raised by a court.
  (Not so: with the court fitted to Earth in
  [former capitals](2026-11-11-former-capitals.md) the share is unchanged; the cause is the
  town's fortune.)
- **A former capital keeps too little.** It loses 37 % in the century the
  court leaves and 35 % more in the next. The 860 standing at the end have
  800 people at the median against 62,000 for capitals. Real former capitals
  mostly stayed towns of note.
- **Growth still carries over a little** (0.05) where Europe's reverses
  (−0.1).
- **Fortune has no cause.** It is not tied to a mine, a harbour or a road,
  though the town list already knows ports and crossings.
- **The order of towns is touchy.** Any change of pull reshuffles it. This is
  the root of cities and capitals moving under a change of settings, and it
  is not solved.
- **All falls still come from troubles**, none from within.
- **The regrowth rate rests on one case**, Europe after the Black Death.
- **Events are dated to the century.** The year of a calamity is drawn but not
  kept.

## Limits

- One world, one seed of troubles and of fortunes.
- Europe only, 700 to 1800. The measure against the growth of the time uses
  all of the table's figures, half of them imputed; the spread of changes
  uses direct estimates only.
- Europe's population figures were read on a secondary page.
- No product code, schema or test changed.

## Sources

- Buringh, E. (2021).
  [European urban population, 700–2000](https://doi.org/10.17026/DANS-XZY-U62Q).
  DANS Data Station, CC0. Downloaded, measured and deleted, twice more for
  the measures added here.
- Jedwab, R., Johnson, N. and Koyama, M. (2019).
  [Pandemics, places, and populations](https://cepr.org/voxeu/columns/pandemics-places-and-populations-evidence-black-death).
  As in troubles and falls: towns regained their people within two centuries
  on average.
- [Population trends](https://www.encyclopedia.com/history/news-wires-white-papers-and-books/population-trends),
  Encyclopedia.com. Secondary page: Europe about 70 million around 1300, 52
  million in 1400 and 67 million in 1500.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `troubles.py` (regrowth and the fewest people of a century),
`t0_people.py`, `t1_steps.py`, `fall.py` (the fall rule), `t2_towns.py`
(mode `luck`: fortune and deserted sites), `t3_chronicle.py`, `t4_measure.py`
(the measures against the growth of the time), `t5_layers.py` with
`layers_viewer.html`, `t6_draw.py`, `t7_story.py` (lives of single towns),
with results under `out/t` and the pages under `out/layers`. The Earth measure
is `artifacts/research-notes/town-falls/earth_towns.py`.
