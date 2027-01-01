# Ruling houses: a change of house inside a kingdom that goes on — 2026-11-11

Follows [steadier courts](2026-11-11-steadier-courts.md), which found that a
generated kingdom of millions lasts six centuries where a real state lasts a
century and a half, because no ruling house ever changes. The owner chose
ruling houses for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. How do real ruling houses end: how long do they last, does the size of the
   state matter, and does the realm break up?
2. Measured the same way, what does the generated history lack?
3. Which rules for a ruling house close the gap?

## Answer in short

- **A real house lasts about 150 years whatever the size of its state.** Few
  end young (29 % in the first century); after that two in three end in each
  century.
- **Most real successions leave the realm whole.** The next state is about as
  large in 45 % of cases, much smaller in 22 % (the realm broke up) and much
  larger in 32 % (the region was taken into a greater state).
- **The generated history already had Earth's break-ups and take-overs.**
  Counted by the sovereign over a place (the head of its bloc), it lacked only
  the change that leaves the realm whole: 0.06 a century against 0.28.
- **So nothing breaks up that did not before.** Every kingdom now has a ruling
  house that falls of itself; the next house takes the throne and may move
  the court.
- **With houses the sovereign over a place changes as often as on Earth**:
  0.62 and 0.64 times a century in the two test worlds (Earth 0.62; before
  0.32), and the new one is about as large in 51 and 57 % (Earth 45 %).
- **Capitals now lose their court as often as real ones**: 15 and 16 % of
  capitals of 5,000 and more in a century (Earth 17 %; before 7 %).
- **Houses repeat under a change of settings**: 73 % of new houses come in the
  same century in a world with a 3 % richer harvest.
- **Not right yet:** a court returns to a former capital too often, too few
  houses end young, and the fall of a house does nothing but move the court.

## Method

**Earth.** The Seshat databank, as in the last report: 151 states with a
capital, the periods of one state joined. New here is the territory Seshat
gives a state in each century. Where a region passes from one state to the
next, the successor's territory in its first century there is set against the
predecessor's in its last: under half is "smaller", over twice is "larger".
Both figures are known for 99 of 174 successions.

**Generated.** The sovereign over a place is the kingdom at the head of the
bloc its kingdom belongs to (itself, if it has no overlord), together with that
kingdom's ruling house. Its size is the people of the bloc. Places are the 100
largest towns at the end; a change is a century in which the sovereign is
another than the century before. This is nearer to Seshat than following a
kingdom by its land, as the last report did: Seshat lists the sovereign state
over a region, and a change of dynasty ends it.

**Rules tested** (mode `house` of `t2_towns.py`; seven variants on one world,
the chosen one on both):

| | |
|---|---|
| A house | Every kingdom has one. It rules for a time drawn with a median of 170 years (a lognormal, spread 0.65), fixed by the kingdom's heart and the year the house began. It also ends when its kingdom ends. |
| The next house | Takes the throne in the year the house before fell. |
| Its seat | A town of the kingdom the court could hold (no less than a third of the largest town well inside), drawn by size. The sitting capital counts for half its size. A town that held a court within five centuries is left out. |
| The draw | Belongs to the town and the century, so the same town tends to win under other settings. |
| The court | Half the old size, leaving over 150 years, as in [former capitals](2026-11-11-former-capitals.md). |

The land of the kingdoms does not change, so the chronicle of kingdoms is that
of the last two reports.

## 1. Real houses

| Seshat, 151 states with a capital | |
|---|---:|
| Years a state lasts (quarter, median, three quarters) | 96, 145, 212 |
| Ended in the first century | 29 % |
| Of those that reached 100 years, ended in the next 100 | 60 % |
| Of those that reached 200 years | 67 % |
| Of those that reached 300 years | 71 % |
| Median years: smallest, middle and largest third by territory | 151, 131, 152 |
| The successor is smaller, about as large, larger (99 successions) | 22 %, 45 %, 32 % |
| It sits in a capital of the state before: smaller, about as large, larger | 36 %, 53 %, 44 % |
| More than 25 years between two states | 22 % |

- **Size does not lengthen a state's life.**
- **A realm that passes whole keeps its capital in half the cases.**
- **The capital figures are slightly low.** I read the 111 successions counted
  as a changed capital: nearly all are real changes, most of them an outside
  empire taking the region; three to five are one town under two names.

## 2. The generated history, measured alike

Before houses (the tested rules of the last report), at the 100 largest towns:

| | Changes per place and century | Smaller, about as large, larger |
|---|---:|---:|
| Earth | 0.62 | 22 %, 45 %, 32 % |
| Kingdom over the place | 0.14 | 28 %, 42 %, 30 % |
| Sovereign over the place | 0.32 | 40 %, 20 %, 40 % |

- **Break-ups and take-overs were there already.** A sovereign gave way to a
  smaller one 0.13 times a century and to a larger one 0.13 times; Earth has
  0.14 and 0.20. They come from empires that form and dissolve.
- **The change that leaves the realm whole was missing**: 0.06 a century
  against Earth's 0.28.
- **A kingdom followed by its land is the wrong thing to compare with a
  state.** The six centuries of the last report are the life of a land, not
  of a regime.

## 3. With ruling houses

The two test worlds are given side by side, as before.

| Measure | Earth | Before | With houses |
|---|---:|---:|---:|
| Changes of sovereign per place and century | 0.62 | 0.32 and 0.30 | 0.62 and 0.64 |
| The new sovereign is smaller, about as large, larger | 22, 45, 32 % | 40, 20, 40 % and 39, 24, 38 % | 24, 51, 26 % and 21, 57, 22 % |
| It sits in the capital of the old one | 37 % | 3 % and 6 % | 39 % and 42 % |
| The same where it is about as large | 53 % | 5 % and 10 % | 66 % and 65 % |
| Years a house rules (quarter, median, three quarters) | 96, 145, 212 | | 108, 154, 222 and 110, 155, 221 |
| Houses that end in their first century | 29 % | | 20 % and 20 % |
| Of those that reached 100 years, ended in the next 100 | 60 % | | 62 % and 62 % |
| Capitals of 5,000 and more that lose the court in a century | 17 % | 7 % and 7 % | 15 % and 16 % |
| Lost its court: in the century, one and two later | 0.78, 0.62, 0.53 | 0.72, 0.67, 0.64 and 0.71, 0.69, 0.68 | 0.72, 0.64, 0.56 and 0.71, 0.61, 0.56 |
| The same, not sacked | 0.84, 0.65, 0.57 | 0.75, 0.68, 0.56 and 0.73, 0.68, 0.71 | 0.73, 0.65, 0.56 and 0.72, 0.61, 0.54 |
| Lost courts that came with a sack | 16 % | 38 % and 40 % | 18 % and 19 % |
| Won a court: in the century, one later | 1.21, 1.45 | 1.35, 1.54 and 1.40, 1.48 | 1.39, 1.60 and 1.44, 1.49 |
| Centuries a court stays (median, mean) | 2, 2.9 | 3, 3.3 and 2, 3.0 | 2, 3.1 and 2, 2.8 |
| Former capitals still 5,000 or more at the end | 83 % | 81 % and 70 % | 81 % and 80 % |
| Former capital against a capital (median people) | 0.29 | 0.24 and 0.24 | 0.27 and 0.25 |
| Capitals that were a capital more than once | 2 % | 13 % and 12 % | 15 % and 15 % |
| New capitals that began under 5,000 | 34 % | 40 % and 42 % | 25 % and 28 % |
| Capitals within 30 km of a capital of the other world | | 44 % | 41 % |

In the first world there are 3,290 houses in 3,000 years. Three in four end by
falling, one in four with their kingdom. A kingdom gets a new house in 37 % of
its centuries, and the court moves with it in 29 % of those (39 % in kingdoms
under a million people, 25 % in those of five million and more).

- **The rate, the mix and the lives of houses fit Earth.**
- **The court leaves a capital as often as on Earth, and without a sack as
  often.** Before, four lost courts in ten came with a sack, because a court
  left only when its kingdom was taken.
- **The course after a lost court fits again** with the court of the
  former-capitals report.
- **The rest of the towns did not move**: the 100 largest turn over as before
  (80, 63 and 52 left after one, three and five centuries; Europe 78, 60, 48),
  and 85 % of towns change in the same direction under the richer harvest.

What the variants showed:

- A house of 250 years at the median gave too few changes (0.53 a century) and
  too few lost courts (13 %).
- With the sitting capital at its full size, a realm that passed whole kept
  its capital in 69 % of cases; at half its size, in 65 %.
- A smaller court that leaves over three centuries left former capitals too
  high (0.81, 0.72, 0.67).
- Letting a new house sit in a former capital raised the capitals that were a
  capital more than once from 16 % to 21 %.
- Drawing the seat by the town and not by the kingdom raised the capitals that
  repeat in the other world from 39 % to 41 %.

## Layers

One layer was added to the pages, under Politics:

- **Ruling houses**: the house under the name of every kingdom, red in a
  century when a new house took the throne, with a diamond on the capital (red
  when the court moved). The pointer box names the house, the year it began
  and its number in the kingdom, and the list of events names every new house.

Both pages were rebuilt (region 9.1 MB, whole planet 5.9 MB) and opened; they
load without errors, every kingdom carries a house and the layer draws. Names
of houses are placeholders, as those of kingdoms are.

## What this settles

Recommendations, for the owner to accept or change:

1. **A generated history is compared with real states by the sovereign over a
   place**: the head of the bloc and its ruling house.
2. **Every kingdom has a ruling house** that rules about 170 years at the
   median and ends of itself or with its kingdom. No break-up is added.
3. **A new house chooses its seat by size among the towns the court could
   hold**, the sitting capital at half its size, never a former capital, by a
   draw that belongs to the town and the century.
4. **The court is half its old size and leaves over a century and a half**,
   as in the former-capitals report.
5. **A house is a record**: its kingdom, its number, the years it ruled, how
   it ended and where it sat. It is a natural first thing for the editable
   settings of events and kingdoms to carry.

## Problems found

- **A court returns too often**: 15 % of capitals were a capital more than
  once against 2 % on Earth. Most of it was there before houses (12 to 13 %).
- **Too few houses end young**: 20 % in their first century against 29 %.
- **The fall of a house does nothing but move the court.** There is no war of
  succession, no sack, and an empire does not lose its clients when its house
  falls: break-ups happen as often as on Earth, but not when a house falls.
  ([House falls](2026-11-11-house-falls.md) ties the break-up of an empire to the fall of
  its house, and finds that the fall brings no sack.)
- **A realm that passes whole keeps its capital too often** (65 % against
  53 %), and one that shrinks or grows too seldom (11 to 12 % against 36 to
  44 %): here a smaller sovereign is mostly a kingdom that left an empire.
- **Capitals repeat less under a change of settings**: 41 % within 30 km
  against 44 % before houses and 47 % before the last report.
- **New capitals begin in small places less often than on Earth** (25 and 28 %
  against 34 %).

## Limits

- One world and one changed harvest.
- Seshat gives a territory once a century, and both are known for 99 of 174
  successions. Its regions are chosen heartlands, and its states include
  republics and periods of rule as well as houses.
- The Earth city table has 43 lost courts.
- No product code, schema or test changed.

## Sources

- Turchin, P. and others. Seshat: Global History Databank,
  [Equinox release](https://doi.org/10.5281/zenodo.6642229). CC BY-NC-SA by
  its README. Downloaded, measured and deleted.
- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse, CC0.
- Scheffer, M. and others (2023).
  [The vulnerability of aging states](https://doi.org/10.1073/pnas.2218834120).
  *PNAS* 120. Read as a summary: the risk that a state ends rises over its
  first two centuries, as it does in the figures above.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `house`), `t12_sovereigns.py` (who is
sovereign over a place and what a change is), `t13_houses.py` (lives of
houses, and whether they repeat in another world), `t8_capitals.py`,
`t5_layers.py` with `layers_viewer.html`; results under
`out/t/towns-house-quick-100` and `-103` (with `houses.json`, every house),
pages under `out/layers`. The Earth measure is
`artifacts/research-notes/town-falls/earth_houses.py`.
