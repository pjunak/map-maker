# Former capitals: what a town keeps when the court leaves — 2026-11-11

Follows [towns that recover](2026-11-11-towns-that-recover.md), which found
that a capital lost 37 % of its people in the century its court left and 35 %
more in the next, and that former capitals were small towns again at the end.
The owner chose former capitals for this round.
Catalog entry: D35 in the [decision catalog](../../decisions/living-world.md).

Nothing here is adopted. The recommendations are for the owner to accept or change.

## Question

1. What did real capitals keep after losing their court?
2. What does a court add to a town, and how fast?
3. Which rules give generated capitals the same course?
4. Why do courts move so often?

## Answer in short

- **Real capitals sank slowly and kept a good deal.** Against the growth of
  the time, 43 capitals that lost their court kept 78 % of their people after
  one century, 62 % after two and 53 % after three. In 1800, 83 % of former
  capitals were still towns of 5,000 or more, at a third of their best as a
  capital.
- **A court adds less, and more slowly, than the model had it.** A real city
  that won a court grew 21 % in that century and 45 % by the next. The
  generated one grew 131 %.
- **The fitted rules follow Earth's course.** With a court half the size that
  comes over three centuries and leaves over one and a half, and a standing in
  trade that fades after it, a former capital keeps 75 %, 61 % and 57 %
  (before: 58 %, 44 %, 37 %).
- **Former capitals stay towns of note.** At the end 63 % stand under half
  their best as a capital (Earth 60 %), and the median former capital has
  0.29 of a capital's people (Earth 0.29) and 1.4 times an ordinary city's
  (Earth 1.7).
- **Courts still move too often.** A court stays one century at the median
  (Earth two). The cause is in the kingdoms: 38 % of them are seen in one
  century only, and a lasting kingdom moves its capital in 11 % of centuries.
- **A correction:** the last report blamed courts for towns that end far
  below their best. That share is unchanged (35 %; Europe 22 %), so the cause
  is the town's fortune, not the court.

## Method

**Earth.** The city table of Bosker, Buringh and van Zanden: 793 cities of
Europe, the Middle East and North Africa by century from 800 to 1800, with
people (from 5,000 up), whether the city is a capital and how often it was
plundered in the century. 84 cities are a capital at some time. A city under
5,000 has no figure there; it counts as "under 5,000" and as 2,500 in a
median, in the table and in the model alike. Sizes are read against the growth
of the time, as in the last report. The model is measured over its last 1,000
years, the table's length.

**Rules tested** (mode `seat` of `t2_towns.py`; four variants were run):

| | Before | Adopted |
|---|---|---|
| Court | 1 % of the kingdom's people, 0.7 % of the empire's | Half of that |
| Court arrives | Within a generation (30 years) | Over three centuries (300 years) |
| Court leaves | Over a century (120 years) | Over a century and a half (150 years) |
| Pull in trade of a seat | 1.5 | 1.2 |
| After the court leaves | Pull gone at once | 0.4 of the pull lasts each century; the town loses 0.3 of the place among towns its past gave it |
| A capital moves | When another town is 1.5 times its size | When another is 3 times its size |
| A kingdom that begins | Takes its largest town well inside | Takes the capital of the kingdom most of its people lived in, if that town lies in its land |

Kingdoms do not depend on towns, so the chronicle is the one of the last
report.

## 1. What real capitals kept

Cities of 5,000 and more, people against the growth of the time, as a share of
the people in the last century with the court:

| | In the century | A century later | Two centuries later |
|---|---:|---:|---:|
| Lost its court (43) | 0.78 | 0.62 | 0.53 |
| Lost its court, not plundered (36) | 0.84 | 0.65 | 0.57 |
| Lost its court and was plundered (7) | 0.67 | 0.47 | 0.29 |
| Plundered, court unchanged (101) | 0.81 | 0.67 | 0.57 |
| Won a court (48) | 1.21 | 1.45 | 1.21 |
| Stayed a capital (210) | 1.07 | 1.08 | 1.11 |
| Never a capital (1,923) | 0.96 | 0.89 | 0.84 |

- **The fall takes three centuries**, not one.
- **A court is won slowly too.** The third figure for a court won is lower
  because some of those cities had lost it again.
- **Former capitals in 1800** (42 that had held 5,000 as a capital): 83 % are
  still 5,000 or more; they hold 0.33 of their best as a capital at the median
  (a quarter of them under 0.15, a quarter over 0.68); the median has 23,500
  people against 82,000 for capitals and 14,000 for cities never a capital.
- **Courts stay.** A court that left had stayed two centuries at the median,
  and only 2 % of capitals were a capital more than once.
- **A third of new capitals began in places under 5,000.**
- **China agrees in size.** Over a thousand years a prefecture that became a
  provincial capital gained 40 to 50 % in density and one that lost the rank
  lost as much (read in a summary).

## 2. The model against it

Towns of 5,000 and more, the last 1,000 years, against the growth of the time:

| Measure | Earth | Before | Now |
|---|---:|---:|---:|
| Lost its court: in the century | 0.78 | 0.58 | 0.75 |
| The same, a century later | 0.62 | 0.44 | 0.61 |
| The same, two centuries later | 0.53 | 0.37 | 0.57 |
| Not sacked: in the century, one and two later | 0.84, 0.65, 0.57 | 0.66, 0.46, 0.36 | 0.78, 0.62, 0.52 |
| Sacked: in the century, one and two later | 0.67, 0.47, 0.29 | 0.45, 0.36, 0.39 | 0.68, 0.58, 0.69 |
| Won a court: in the century | 1.21 | 2.31 | 1.39 |
| The same, a century later | 1.45 | 2.55 | 1.67 |
| Former capitals still 5,000 or more at the end | 83 % | 62 % | 71 % |
| Their share of their best as a capital (median) | 0.33 | 0.28 | 0.37 |
| Under half their best | 60 % | 78 % | 63 % |
| Under a fifth of their best | 33 % | 38 % | 26 % |
| Former capital against a capital (median people) | 0.29 | 0.14 | 0.29 |
| Former capital against an ordinary city | 1.7 | 1.1 | 1.4 |
| Capital against an ordinary city | 2 to 6 | 8.0 | 6.2 |
| Centuries a court stays (median) | 2 | 1 | 1 |
| Capitals that were a capital more than once | 2 % | 12 % | 12 % |
| New capitals that began under 5,000 | 34 % | 61 % | 58 % |

- **The course after a lost court now fits**, to within a few points in each
  of three centuries.
- **A new court still adds too much at once**: 39 % in the first century
  against 21 %.
- **A sacked capital recovers where Earth's kept sinking.** Earth's figure
  rests on seven cities.

**Correction:** the generated columns count every town, while the Earth table
holds only cities that reached 10,000. Measured alike in
[steadier courts](2026-11-11-steadier-courts.md), the course after a lost court still fits, a
court stays two centuries and 34 % of new capitals begin under 5,000.

The variants show what does the work. A court of the old size that comes and
goes over three and a half centuries left former capitals too high (0.83,
0.78, 0.75). A quick court of half the size fitted the first century but then
levelled off (0.76, 0.69, 0.66): the town kept the place among towns that the
court had given it. Letting that place fade by 0.3 a century brought the later
centuries down.

Two lives from the run:

- A town of 12,000 wins a court in 1400 and has 30,000 people a century later.
  The court is gone by 1600 (35,000). Four centuries on it has 11,000 and it
  still has 11,000 in 3000.
- The largest former capital is a trading city of 800,000 that won and lost a
  court three times and never fell below 450,000.

## 3. The rest of the towns

Nothing else moved. Town changes against the median of their century still
span × 0.59 to × 1.55 (Europe × 0.54 to × 1.67), the 100 largest turn over as
before (82, 65, 54 left after one, three and five centuries), and 7 % of towns
that lost a third of their place regain it within a century.

**Towns that end under half their best are still 35 %** against 22 % in
Europe. Former capitals are 410 of some 5,400 such towns, so they were never
the cause. What is left is the town's fortune, whose swings are as wide as
Europe's from century to century but leave too high a mark over a thousand
years.

Under a 3 % richer harvest 86 % of towns change in the same direction, as
before. Capitals do not repeat better: 47 % lie within 30 km of a capital of
the other world.

## 4. Why courts move

| | |
|---|---:|
| Kingdoms in 3,000 years | 1,073 |
| Seen in one century only | 411 |
| Kingdoms that began with a new capital, in an old one | 953, 110 |
| Centuries in which a lasting kingdom kept its capital | 4,112 |
| Centuries in which it moved it | 501 |
| Of those moves, the old capital now outside the kingdom | 126 |

- **Short kingdoms make short courts.** Four in ten kingdoms last one century.
  The slow arrival of the court keeps them from raising a city, which is why
  the fit holds in spite of them.
- **Taking over the old capital seldom applies**: one new kingdom in ten
  begins with the old capital in its land.
- **Lasting kingdoms move their capital in 11 % of centuries.** A quarter of
  those moves follow the land: the old capital now lies in another kingdom.
  The rest happen while the old capital still lies in the kingdom. The likely
  cause, not checked, is the rule that a capital stands well inside its
  borders: when a border comes near, another town scores higher. Holding the
  capital until a rival is three times its size cut these moves by a quarter
  only.

## Layers

The two pages were rebuilt for this history (region 8.6 MB, whole planet
5.3 MB). No layer changed; the towns and capitals in them follow the new
rules. The pages were not opened again after the rebuild.

## What this settles

Recommendations, for the owner to accept or change:

1. **A court is half the size it was, comes over three centuries and leaves
   over one and a half.**
2. **A seat's pull in trade is 1.2**, and after the court leaves 0.4 of it
   lasts each century while the town gives up 0.3 of its place among towns.
3. **A capital moves only for a town three times its size**, and a kingdom
   that begins takes over the capital of its land.
4. **Capitals are compared with Earth as cities of 5,000 and more, against
   the growth of the time**, in the century of the change and the two after.

## Problems found

- **Courts move too often** because kingdoms are short-lived and borders
  shift. A capital should stay while it lies in its kingdom, whatever the
  border does; that rule was not tried.
  (Withdrawn in [steadier courts](2026-11-11-steadier-courts.md): measured as the Earth table
  is, a court stays two centuries, as on Earth.)
- **A new court adds too much in its first century.**
- **New capitals begin in small places** more often than on Earth (58 %
  against 34 %): many kingdoms have no city to take.
- **Fewer former capitals stay above 5,000** (71 % against 83 %).
- **Sacked capitals recover.**
- **Too many towns end far below their best**, and the cause is fortune.
- **Capitals still move under a change of settings.**

## Limits

- One world, one seed.
- The Earth table has 43 lost courts and 7 with a plunder; it joins Europe
  with the Middle East and North Africa and marks a capital without saying of
  what.
- The China figures were read in a summary, not in the paper.
- No product code, schema or test changed.

## Sources

- Bosker, M., Buringh, E. and van Zanden, J. L. (2013). From Baghdad to
  London. *Review of Economics and Statistics* 95.
  [Replication data](https://doi.org/10.7910/DVN/24747), Harvard Dataverse,
  CC0. Downloaded, measured and deleted.
- Bai, Y. and Jia, R.
  [How political hierarchy shaped a millennium of development in China](https://www.voxdev.org/topic/institutions-political-economy/how-political-hierarchy-shaped-millennium-development-china).
  Read as the authors' summary: 261 prefectures, AD 1000 to 2000.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world/`,
not tracked: `t2_towns.py` (mode `seat`), `t8_capitals.py` (capitals measured
as in the Earth table), `t9_courts.py` (why courts move), `t7_story.py`, with
results under `out/t/towns-seat-quick-100` and `-103` and the pages under
`out/layers`. The Earth measure is
`artifacts/research-notes/town-falls/earth_capitals.py`.
