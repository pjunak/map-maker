# Steadier courts: why courts move, and how long real states last — 2026-11-11

Follows [former capitals](2026-11-11-former-capitals.md), which found that a
generated court stays one century at the median against two on Earth. The owner
chose steadier courts for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. Why do generated courts move?
2. How long do real states last, and how often does a successor keep the
   capital of the state before?
3. Which rules keep a court where real courts stayed?

## Answer in short

- **The last report measured the wrong towns.** The Earth city table holds
  only cities that reached 10,000 people in its thousand years. The generated
  measure counted every town, and so the small seats of small kingdoms.
  Measured alike, a generated court already stayed two centuries at the median
  (Earth two; mean 3.1 against 2.9).
- **Generated courts in sizeable towns are steadier than real ones.** Of
  capitals of 5,000 and more, 10 % lose the court in a century. On Earth 17 % do.
- **Real states are short-lived.** In the Seshat databank a state lasts 145
  years at the median. Looked at once a century, 47 % of real states are seen
  once; of the generated kingdoms that began and ended in the history, 54 %.
- **The difference is in size.** Small generated kingdoms come and go; large
  ones last six centuries at the median. Real states, which are mostly large,
  last a century and a half.
- **A real successor keeps the capital in a third of cases** (36 % of 174
  successions). A generated one did in 15 % at the 100 largest towns.
- **Most moves inside a lasting kingdom came from one rule.** 323 of 372
  followed a border that had come near the capital, because a capital had to
  stand well inside its borders.
- **Two rules fix what the data supports.** A capital that sits stays while it
  lies in its kingdom, and a kingdom without a capital in its land sits in the
  greatest old seat of that land. A successor then keeps the capital in 22 %.
- **Courts should not be made steadier than this.** What is missing is a
  change of ruling house inside a large kingdom, which is the next question.

## Method

**Earth.** Two sources.

- The city table of Bosker, Buringh and van Zanden, as in the last report. Its
  appendix says a city is in the table if it had 10,000 people at some time
  between 800 and 1800. The generated towns are now chosen the same way: those
  that reached 10,000 in the last 1,000 years.
- The Seshat databank (Equinox release): the polities that held each of its
  regions one after the other, with dates, capitals and how each stood to the
  one before. Used here: polities with a named capital that are not
  quasi-polities and that began and ended between 2000 BCE and 1800 CE (172),
  with the periods of one state joined by name (151 states).

A Seshat polity is a regime: a change of dynasty ends it. A generated kingdom
is followed by its land. The two are compared with that in mind.

**Rules tested** (mode `stay` of `t2_towns.py`; six variants on one world, the
chosen one on both):

| | Before | Tested |
|---|---|---|
| A capital that sits | Moves when another town scores 3 times higher; a border coming near lowers its own score | Stays while it lies in its kingdom; only a town well inside that is 3 times its size takes the court |
| A kingdom with no capital in its land | Takes its largest town well inside (a kingdom that begins: the capital of the kingdom most of its people lived in, if in its land) | Sits in the greatest old seat of its land: a town that held a court within two centuries |
| Court | Half the old size, leaving over 150 years | 0.4 of the old size, leaving over 300 years |

Kingdoms do not depend on towns, so the chronicle is unchanged.

## 1. Why courts moved

Every court that left a town in 3,000 years, under the rules of the last report:

| The court left because | Courts |
|---|---:|
| The kingdom goes on and moved it, the old capital still in its land | 372 |
| The kingdom goes on, the old capital now lies outside it | 93 |
| The kingdom ended; the town is in a kingdom that stood before | 330 |
| The kingdom ended; the town is in a kingdom that began | 193 |
| The kingdom ended; nobody rules the town | 76 |
| The town was deserted | 8 |

- **Of the 372 moves inside a kingdom, 323 followed a border.** The old
  capital was no longer well inside. In 38 another town was three times its
  size; 11 had neither cause.
- **193 courts were lost to a new kingdom that chose another town**, though
  the old capital lay in its land.
- **A kingdom that begins seldom has its parent's capital.** Of 1,063 kingdoms
  that began, 135 held the capital of the kingdom most of their people had
  lived in, and 83 took it. But 280 held some capital of the century before
  and 532 some former capital.
- **Nearly half the kingdoms that begin (501) hold no town of 5,000.** Their seats
  are the small capitals the Earth table never shows.

## 2. Real states

| Seshat, states with a capital | |
|---|---:|
| States, periods joined | 151 |
| Years a state lasts (quarter, median, three quarters) | 96, 145, 212 |
| Lasting under 100 years, under 200 years | 29 %, 70 % |
| Looked at once a century: seen once, of those seen at all | 47 % |
| Successions in one region, both states with a capital | 194 |
| The successor sits in a capital of the state before | 37 % |
| The same between two different states (174) | 36 % |
| The same where Seshat codes the successor as continuing the state before (131) | 44 % |
| The same where it came by migration or conquest, or is uncoded (63) | 24 % |

Generated kingdoms that began and ended in the history (693), by the most
people they held:

| Most people | Kingdoms | Seen in one century only | Centuries seen (median) |
|---|---:|---:|---:|
| Under 300,000 | 281 | 73 % | 1 |
| 300,000 to 2 million | 298 | 49 % | 2 |
| 2 to 10 million | 112 | 19 % | 6 |
| 10 million and more | 2 | 0 % | 16.5 |

- **Short lives are not a fault.** Over all, 54 % of generated kingdoms are
  seen once against 47 % of real states.
- **Large kingdoms last too long.** Seshat's states are mostly large, and they
  last a century and a half. A generated kingdom of millions lasts six
  centuries, because it ends only when its land is taken or its people die.
  Nothing changes its ruling house.

## 3. The rules against Earth

Towns that reached 10,000 in the last 1,000 years; sizes against the growth of
the time. Both worlds are given (the second has a 3 % richer harvest), because
the difference between them shows how much a figure moves by chance.

| Measure | Earth | Before | Tested |
|---|---:|---:|---:|
| Lost its court: in the century, one and two later | 0.78, 0.62, 0.53 | 0.75, 0.64, 0.60 and 0.68, 0.60, 0.55 | 0.72, 0.67, 0.64 and 0.71, 0.69, 0.68 |
| The same, not sacked | 0.84, 0.65, 0.57 | 0.78, 0.66, 0.54 and 0.75, 0.56, 0.47 | 0.75, 0.68, 0.56 and 0.73, 0.68, 0.71 |
| Won a court: in the century, one later | 1.21, 1.45 | 1.43, 1.66 and 1.45, 1.52 | 1.35, 1.54 and 1.40, 1.48 |
| Capitals of 5,000 and more that lose the court in a century | 17 % | 10 % and 10 % | 7 % and 7 % |
| Centuries a court stays (median, mean) | 2, 2.9 | 2, 3.1 and 2, 2.9 | 3, 3.3 and 2, 3.0 |
| Former capitals still 5,000 or more at the end | 83 % | 80 % and 73 % | 81 % and 70 % |
| Former capitals under half their best | 60 % | 62 % and 65 % | 64 % and 63 % |
| Former capital against a capital (median people) | 0.29 | 0.28 and 0.23 | 0.24 and 0.24 |
| Capitals that were a capital more than once | 2 % | 14 % and 15 % | 13 % and 12 % |
| New capitals that began under 5,000 | 34 % | 34 % and 38 % | 40 % and 42 % |
| A new holder of one of the 100 largest towns sits in the old capital | 36 % | 15 % and 12 % | 22 % and 23 % |
| The same where the new holder began that century | 44 % | 22 % and 18 % | 34 % and 30 % |
| Capitals within 30 km of a capital of the other world | | 47 % | 44 % |

- **On the city table the two sets of rules cannot be told apart.** The two
  worlds differ from each other as much as the rules do.
- **On successions the tested rules are nearer.** A new holder sits in the old
  capital in 22 % against 15 %, and a kingdom that begins in a third of cases.
- **Moves inside a lasting kingdom fell from 372 to 225**, and kingdoms that
  begin in an old capital rose from 110 to 207. In the centuries checked
  (1100 to 1600) the moves that remain were small first seats giving way to a
  town of the kingdom 5 to 300 times their size.
- **Courts in sizeable towns became steadier still**: 7 % lose the court in a
  century against 17 % on Earth.

The variants show what does the work:

- The old-seat rule alone changed little: the old seat was dropped again when
  it stood near a border.
- Taking seats older than two centuries added nothing.
- With both rules and the court of the last report, a capital lost too much
  in the century its court left (0.66). Courts now sit longer and have grown
  more, so the court was made smaller and slower to leave.

The rest of the towns did not move: the 100 largest turn over as before (81,
65 and 56 left after one, three and five centuries), and 86 % of towns change
in the same direction under the richer harvest.

## Layers

Two layers were added to the pages, under Settlement:

- **Centuries the court has sat**: a number beside every capital, red in a
  century when another kingdom took the seat over.
- **Former capitals**: a dashed square. The pointer box says how long ago the
  court left.

Both pages were rebuilt (region 9.0 MB, whole planet 5.5 MB) and opened; they
load without errors and the new layers draw. In the year 3000 the region shows
25 capitals, the oldest court 27 centuries old, and 51 former capitals.

## What this settles

Recommendations, for the owner to accept or change:

1. **Capitals are compared with Earth among towns that reached 10,000**, as
   the Earth table is built.
2. **A capital that sits stays while it lies in its kingdom.** Only a town
   well inside that is three times its size takes the court. Standing well
   inside counts for a new capital only.
3. **A kingdom without a capital in its land sits in the greatest old seat of
   that land**, a town that held a court within two centuries.
4. **The court is 0.4 of its old size and leaves over three centuries.**
5. **Courts are not made steadier.** The next step is a ruling house that
   changes inside a kingdom that goes on.

## Problems found

- **Large kingdoms never change hands from within.** They last six centuries
  where real states last a century and a half.
  ([Ruling houses](2026-11-11-ruling-houses.md) adds the change of house, and finds that a
  kingdom followed by its land should not be compared with a state at all.) A change of house, which moved
  the court in more than half of real successions, is the missing cause of
  court moves in large towns.
- **Courts return too often**: 12 to 15 % of capitals were a capital more than
  once against 2 % on Earth (2 cities of 84).
- **The tested rules cost a little repeatability**: 44 % of capitals lie within
  30 km of a capital of the other world against 47 %.
- **New capitals begin in small places more often** (40 to 42 % against 34 %),
  because fewer large towns win a court anew.
- **A conqueror seldom moves into the capital it took**: 6 and 13 % against
  24 % in Seshat's group of conquests and migrations.
- **A new court still adds too much at once** (35 to 40 % against 21 %), and
  sacked capitals recover.

## Limits

- One world and one changed harvest; a figure moves by several points between
  them.
- Seshat's regions are chosen heartlands and its polities are regimes. The
  capitals of two states were matched by name, which misses a town that
  changed its name and joins two towns of one name.
- The Earth city table has 43 lost courts.
- The cause of the moves that remain was read from six centuries of one run.
- No product code, schema or test changed.

## Corrections to the last report

In [former capitals](2026-11-11-former-capitals.md) the generated columns
count every town. Chosen as the Earth table is, the rules of that report give
the "Before" column above: the course after a lost court still fits, a court
stays two centuries and not one, and 34 % of new capitals begin under 5,000,
not 58 %. "Courts move too often" is withdrawn.

## Sources

- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse, CC0.
- Turchin, P. and others. Seshat: Global History Databank,
  [Equinox release](https://doi.org/10.5281/zenodo.6642229). CC BY-NC-SA by
  its README. Downloaded, measured and deleted.
- Scheffer, M. and others (2023).
  [The vulnerability of aging states](https://doi.org/10.1073/pnas.2218834120).
  *PNAS* 120. Read as a summary: the risk that a state ends rises over its
  first two centuries.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `stay`; the chosen run is `stay6`, with
`SEAT_OUT=300 COURT_SHARE=0.4`), `t8_capitals.py` (towns chosen as in the Earth
table), `t9_courts.py`, `t10_moves.py` (every court that left, and kingdom
lives by size), `t11_succession.py` (does a new holder sit in the old
capital), `t5_layers.py` with `layers_viewer.html`; results under
`out/t/towns-stay6-quick-100` and `-103`, pages under `out/layers`. The Earth
measure of states is `artifacts/research-notes/town-falls/earth_states.py`.
