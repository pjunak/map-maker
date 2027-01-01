# The whole history: three thousand years of the reference world — 2026-11-20

The gate of work package
[LW-B9c](../../strategy/living-world/work/b-history-engine.md#lw-b9c-the-command-the-reader-and-the-whole-history):
the first history of the reference world from the year 100 to 3000, built with
`map-maker history build` at commit `9eac114`, its checks, and what it looks like.
Every rule had been compared with the research prototype century by century
([rules](../../strategy/living-world/rules.md)); no history had run past 600. Generated
history is plausible, not real.

Nothing here changes the product. The findings are for the owner and the orchestrating
session to act on.

## Question

1. Does a whole history build in the time and memory the plan expects?
2. Does it keep the [figures to keep](../../strategy/living-world/rules.md#figures-to-keep)
   within the band of the prototype's three reference histories, and where not, why?
3. Does a build repeat (C) and continue (B) to the same files?
4. Do the rules of dating and the facts of state hold over all thirty centuries?
5. Do search and pages work at this size?
6. Does every century still equal the prototype at the five dumped years?
7. What does the history look like?

## Answer in short

- **A whole history builds in 27 minutes at 5.6 GB.** Thirty centuries took 1,641.5 s,
  41.5 s a century at 100 and 65.3 s at 3000, at a peak working set of 5,592 MB reached
  in the first century. The two solves of the potentials take 85 % of the time.
- **It repeats and continues to the same files.** A build to 1500 has every century file
  of A (75 of 75); a build continued from A's 1500 has every file of 1600 to 3000 (75 of
  75).
- **Ten of the fifteen figures to keep lie in their band; five do not**, and no rule or
  band was changed. Three of the five (the leagues' share of people, the kingdoms of the
  last year, large kingdoms that lost half) follow the people: the reference histories
  read stale homelands, the people of an older mesh and one schedule of troubles that
  they share. With the people of those homelands and that schedule handed in, the
  product's rules put all three back in their band; no run separates homelands from
  schedule. Of the other two, large kingdoms that grow by a tenth (21 to 23 % against
  23.4 at least) lie within chance; provinces of unions rise too seldom (5.5 to 6.6 a
  century against 7.5 at least, 1.5 to 2.5 standard errors under), in the rules of
  risings. A band of three such histories is narrow: a fourth of the same process
  leaves it up to 31 % of the time for a figure.
- **Against three new reference histories** made at the current source with the
  product's homelands and seeds of their own, under the rule as decided (section 11: a
  history fails beyond three errors of the references), A and H pass with no value
  beyond two errors and A2 passes with two marks (risings −2.2, plundered under a large
  state −2.1). The old references were the weak part: the new ones leave the old band
  on the same figures.
- **Every century still equals the prototype** at 300, 500, 1000, 1800 and 2000, with the
  dump's and with the product's potentials; the product's solve moves at most one place
  of 3.2 million into another kingdom.
- **Dating holds in all thirty centuries;** 24 of 2,773 planned wars were shortened, 21
  of them after an authored faith founded in the century's last year.
- **The facts of state replayed to every snapshot but five times:** a kingdom whose first
  house fell in the year it began got two `ruled_by` sets of one date, which the record
  does not order. Fixed since in `d854eff` (state-facts@3): a build at the current
  commit replays to every snapshot and is otherwise A file for file (section 10).
- **The build holds 648 MB, 30 % over the data model's estimate,** with 149,739
  entities, 232,736 events and 807,222 facts.
- **Search works; pages do not finish.** The index (455 MB) is written in 134 s and
  questions take hundredths of a second. Pages wrote 70,490 of over 382,000 files in the
  30 minutes allowed, at 2.3 GB; the time of a page grows with the record. Every sack's
  page lacks the name of its town.
- **The history:** 8 kingdoms in 100, 92 in 1000, 223 in 2000 and 485 in 3000; 967
  million people and 135,318 towns at the end. Theamria held the largest crown for most
  of 2,000 years and broke into fourteen kingdoms in 2461; the old ways gave way to ten
  faiths, of which the first two hold two fifths of the people.

## Method

**Source.** A frozen copy of commit `9eac114` (`git archive`), run with the checkout's
`.venv` and `PYTHONPATH` set to the copy, so that no other session's edits could reach
a build (a build fingerprints its sources at start and finish). Every run below used it
but the confirming build of section 10.

**Scenario.** The reference scenario of the century comparisons
(`century.reference_scenario`): the prototype's settings and its ten faiths as the dump
of the year 300 holds them, seed 20261118, span 100 to 3000, one reference people, on
the reference planet `planet-3200k-v32` (3.2 million mesh nodes). Written by the
harness script `make_scenario.py`.

**Builds**, one at a time, each started with at least 8,000 MB available:

| Build | What | Command |
|---|---|---|
| A | 100 to 3000 | `map-maker history build` |
| C | 100 to 1500 | the same with `--until 1500` |
| B | from A's 1500 to 3000 | `continue_history(A, 1500, B)` (no command yet: LW-F3) |
| A2 | 100 to 3000 with seed 20261119 | `map-maker history build` |
| Ap | 100 to 3000 with the prototype's people handed to every century | `run_given_people.py` |
| H | 100 to 3000 at commit `9c229da` (section 10) | `map-maker history build` |

Each ran the command in a process that recorded, per century, the seconds of every
stage (the step's own `timings`), the working set and peak working set, and the dating
gate of LW-B9b: `violations` of `tests/test_history_dating.py` on every century's
undated and dated rows, wars shortened and what shortened them. A2 and Ap are not part of
the gate: they were run to tell chance, people and rule apart in the figures that fell
outside their band (section 3), with the people stage alone under thirteen schedules
of troubles and two sets of homelands.

**Checks on A.** `figures.py` beside the three reference histories; the facts of state
replayed century by century against every snapshot (`state-facts/gate.py check`);
rows by kind and disk per century; `map-maker history find` and `history pages`, each
watched for time and memory with limits of 30 minutes and 8 GB; `compare century` at
300, 500, 1000, 1800 and 2000 on the reference dump `towns-siteport-quick-100`, with
the dump's and with the product's potentials.

**The prototype for the reasons.** Where a figure fell outside, its value was followed
century by century in A, in the three reference histories and in
`towns-siteport-quick-100` (the prototype run on the port's source, to 2000), and the
cases behind it were traced to the events of the century that made them.

## 1. Time and memory

Build A took **1,641.5 s (27.4 minutes)** for thirty centuries: 8.2 s to read the
planet build, 12.1 s to make the world, 1,596.4 s in the thirty steps and about 25 s
writing centuries, reading each snapshot back and writing the manifest. A century took
41.5 s at 100, 48.7 s at 1000, 59.2 s at 2000 and 65.3 s at 3000. The **peak working
set was 5,592 MB**, reached in the first century and never passed: after each century
the process held 3,540 to 4,231 MB (3,936 MB after 3000). The plan's estimates (about
half an hour, under 6 GB) hold.

Seconds by stage (A; the dating stage includes the gate's own check, 0.09 s at 3000):

| Stage | 100 | 1000 | 2000 | 3000 | All 30 |
|---|---:|---:|---:|---:|---:|
| `history.kingdoms.potential` | 34.7 | 44.0 | 49.4 | 49.6 | 1,361 |
| `history.towns-courts` | 2.4 | 0.8 | 2.6 | 5.5 | 63 |
| `history.town-sites` | 2.6 | 1.1 | 2.0 | 2.8 | 50 |
| `history.kingdoms` | 0.8 | 0.9 | 1.6 | 2.0 | 38 |
| `history.dating` | 0.0 | 0.3 | 1.0 | 1.4 | 18 |
| `history.raids` | 0.3 | 0.3 | 0.5 | 0.7 | 13 |
| `history.faith-land` | 0.2 | 0.3 | 0.4 | 0.3 | 10 |
| `history.people` | 0.1 | 0.3 | 0.3 | 0.4 | 9 |
| `history.state-facts` | 0.0 | 0.1 | 0.4 | 0.6 | 8 |
| `history.houses` | 0.1 | 0.1 | 0.2 | 0.3 | 6 |
| `history.wars` | 0.0 | 0.0 | 0.2 | 0.6 | 5 |
| the other twelve stages | 0.3 | 0.3 | 0.6 | 1.0 | 15 |
| **century** | **41.5** | **48.7** | **59.2** | **65.3** | **1,596** |

The two sparse solves of the potentials take **85 %** of the time (45 s a century on
average). Everything else grows with the towns and the record, from 7 s a century at
100 to 16 s at 3000. C and B ran 6 and 19 % slower over the same centuries than A while
other sessions loaded the machine; A's times are the measure.

## 2. The figures to keep

`python -m benchmarks.history_reference.figures` as it was at `9eac114`, with the old
references and their band; section 11 replaces both. Over the last eleven centuries (the
last ten for raids and risings, the year 3000 for kingdoms and leagues). The band is the
range of the three reference histories, each end moved out by a tenth of itself. A2 and
Ap are not gate builds (section 3).

| Figure | Earth | Band | **A** | A2 | Ap | First world | Second world | First world, source of 2026-11-18 |
|---|---|---|---|---|---|---|---|---|
| Towns plundered, % | 4.8 | 4.1 to 5.5 | **5.0** | 4.6 | 4.7 | 4.6 | 4.8 | 5.0 |
| Cost of a plunder after 1, 2, 3 centuries | 0.79; 0.64; 0.56 | 0.70 to 0.88; 0.58 to 0.73; 0.51 to 0.66 | **0.81; 0.64; 0.58** | 0.82; 0.70; 0.57 | 0.77; 0.65; 0.58 | 0.80; 0.66; 0.57 | 0.79; 0.65; 0.58 | 0.78; 0.66; 0.60 |
| Plundered under a large state; under another, % | 5.2; 4.0 | 4.3 to 5.9; 3.7 to 4.8 | **5.0; 4.8** | 4.5; 4.7 | 5.1; 4.0 | 4.8; 4.1 | 4.9; 4.3 | 5.4; 4.4 |
| Towns under a large state, % | 64.9 | 54.2 to 78.4 | **71.3** | 69.5 | 62.5 | 71.3 | 69.5 | 60.2 |
| No longer under a large state a century later, % | 11.3 | 9.8 to 14.5 | **13.1** | 11.7 | 15.6 out | 10.9 | 12.5 | 13.2 |
| Capitals that lose the court, % | 17.0 | 17.6 to 23.2 | **21.8** | 20.8 | 21.7 | 21.1 | 19.6 | 21.1 |
| A kingdom of 10 million and more grew, % | 26.1 | 23.4 to 37.2 | **22.5 out** | 21.7 out | 21.3 out | 26.0 | 26.6 | 33.8 |
| It lost a half to four fifths, % | 6.5 | 5.8 to 9.1 | **14.3 out** | 11.4 out | 8.2 | 8.1 | 8.3 | 6.5 |
| Unions that break up, % | 15.0 | 9.9 to 14.3 | **14.0** | 12.4 | 13.6 | 13.0 | 13.0 | 11.0 |
| Rule changes faith, % | 2.7 | 2.9 to 4.4 | **4.2** | 3.6 | 3.5 | 3.7 | 4.0 | 3.2 |
| Towns within 300 km of a frontier of faith, % | 12.5 | 7.7 to 11.1 | **9.1** | 7.0 out | 8.3 | 9.3 | 10.1 | 8.5 |
| Kingdoms in the last year | | 498 to 644 | **485 out** | 498 | 586 | 553 | 585 | 558 |
| Raids a century | | 95.6 to 146.0 | **118.8** | 114.6 | 124.7 | 106.2 | 114.9 | 132.7 |
| Leagues; their share of people, % | | 31 to 48; 21.5 to 28.2 | **38; 15.3 out** | 35; 18.0 out | 39; 24.4 | 39; 23.9 | 34; 24.4 | 44; 25.6 |
| Risings of provinces; that break away, a century | | 7.5 to 10.0; 3.2 to 4.4 | **6.6; 3.6 out** | 5.5; 3.0 out | 6.0; 3.5 out | 8.3; 4.0 | 8.7; 3.6 | 9.1; 3.8 |

**Ten of fifteen figures of A lie in their band; five do not** (`figures.py A` exits
1), each named with how far out it is:

| Figure | A | Band | Out by |
|---|---:|---|---|
| A kingdom of 10 million and more grew, % | 22.5 | 23.4 to 37.2 | 0.9 points below |
| It lost a half to four fifths, % | 14.3 | 5.8 to 9.1 | 5.2 points above |
| Kingdoms in the last year | 485 | 498 to 644 | 13 below |
| Leagues' share of people, % | 15.3 | 21.5 to 28.2 | 6.2 points below (their number, 38, is in) |
| Risings of provinces a century | 6.6 | 7.5 to 10.0 | 0.9 below (those that break away, 3.6, are in) |

No rule or band was changed for them (finding 1).

## 3. Why five figures fall outside

**Not a rule that differs from the prototype.** Every stage of the five dumped centuries
equals the prototype with the prototype's draws, and the product's potentials move at
most one place (section 4). What differs over a whole history is what those comparisons
hand in: the draws, and the people, which `compare century` takes from the dump.

**What the histories are.** The comparison is of two product streams against one
prototype stream perturbed three ways. A and Ap share the seed 20261118 (Ap differs only
in its people); A2 has 20261119. The three reference histories share the prototype's
fixed seeds (`troubles.SEED` and `t2_towns.SEED` 20261111, `unions.SEED` 20261115,
`FAITH_SEED` 20261114) and its schedule of troubles; two of them (the first world and
the first world on the source of 2026-11-18) read the same people file. A band of three
such histories, widened by a tenth, says less than it seems.

**Not chance of the draws alone, at first sight.** A2 falls out on the same side as A
for four of the five (grew 21.7, lost half 11.4, the leagues' share 18.0, risings 5.5).
Its other figures move by chance: it is in for the kingdoms of the last year (498, the
band's low end) and out for the frontier of faith (7.0), where A is in.

**The people.** Both product histories hold fewer people than all three reference
histories in every century but 2800 and 2900, after the references' two great
pestilences of 2777 and 2871: 162 and 165 million in 1000 against 184 to 189, 559 and 525
in 2000 against 618 to 636, 967 and 964 in 3000 against 1,023 to 1,052. The people stage
alone, stepped from the year 0 to 3000 on the build's world (`people_schedules.py`,
`homelands.py`), gives the world's people (in millions; only these totals were
compared):

| People stage run with | 1000 | 2000 | 3000 |
|---|---:|---:|---:|
| the build's homelands, no troubles | 171.9 | 599.7 | 1,003.7 |
| the build's homelands, the prototype's schedule of troubles, six seeds | 149.1 to 165.1 | 522.7 to 581.6 | 909.9 to 987.6 |
| the build's homelands, the product's schedule by hash, six seeds (A and A2 among them) | 156.9 to 165.4 | 525.3 to 580.3 | 919.7 to 969.2 |
| the prototype's homelands, no troubles | 205.3 | 673.2 | 1,050.9 |
| the prototype's homelands and schedule | **178.8** | **609.7** | **1,021.2** |
| the people file of the port's reference dump (`people-quick-100`, 2026-11-19) | 178.8 | 609.7 | 1,021.2 |

The product's schedule of troubles by hash is as harsh as the prototype's generator:
the two spreads over six seeds overlap. The homelands differ: `people.homelands` on
today's capacity picks eight nodes, of which four lie 13 to 59 km from the prototype's,
two 133 and 354 km, one 378 km, and one 1,302 km (131.4° E, 1.7° S against 143.0° E,
6.1° S). The rule is the same in both (`e5_growth.homelands` in the prototype); the
prototype never applies it again, because `s2_sizes.build_base` reuses the `seeds` of
`out/s/base-100.npz`, written on 2026-11-10, whenever that file exists. By the product's
contract the product's homelands are right and the stored file is stale. With the
prototype's homelands and schedule, the product's people stage gives the people file of
the port's dump: the world's totals agree to a tenth of a million in the seven years
compared (100, 500, 1000, 1500, 2000, 2500, 3000); places were not compared. With its
own homelands, under the same schedule, the world holds 16 % fewer people in 1000, 11 %
in 2000 and 5 % in 3000.

The reference histories' people differ from today's world for a second reason. Their
people file (2026-11-11) and the port's (2026-11-19) have the same homelands and
schedule, but 210.4 against 205.3 million people without troubles in 1000, and they
agree place by place almost nowhere: the mesh changed between them (commit `5771c41`,
[rules](../../strategy/living-world/rules.md#the-reference)). (The check "capacity equal"
of `homelands.py` compared the product's capacity with itself and shows nothing.)

**Three of the five follow the people, homelands and schedule together.** Ap is the
reference scenario built with the port's people file handed to every century
(`run_given_people.py`, the step's `Given`): the prototype's homelands and its schedule
of troubles (seed 20261111), the one the three references share. Every other stage, the
potentials included, is the product's own. In Ap the share of leagues is 24.4 %, the
kingdoms of the last year 586 and the large kingdoms that lost half 8.2 %: all in their
band. No run separates the homelands from the schedule. The schedule matters most at
the end: after the pestilences of 2777 and 2871 people grow 10.6 % from 2900 to 3000 in
the references (925 to 1,023 million) and 10.5 % in Ap, against 2.7 % in A and 1.5 % in
A2, and the kingdoms jump with them (references 485 to 507 in 2900 and 553 to 585 in
3000, Ap 505 to 586, A 462 to 485, A2 485 to 498). So the kingdoms of the last year are
mostly a figure of one year taken just after a recovery only the references and Ap
share; in 2900 A2 lies inside the references' range. The leagues' share is a figure of
the last year too. In A, 68 % of the towns behind the lost half (217 of 320) went with
a kingdom that was itself partitioned in the next century.

**Two do not follow the people.** In all three product histories, A, A2 and Ap:

- **A large kingdom grew by a tenth in 21.3 to 22.5 % of its town-centuries,** 0.9 to 2.1
  points under the band (the reference histories: 26.0 to 33.8).
- **Provinces of a union rose 5.5 to 6.6 times a century,** 0.9 to 2.0 under the band
  (8.3 to 9.1). There are as many unions (167 to 178 union-centuries in the last thousand
  years in every history), but per union-century the product's provinces rose 0.32 to
  0.40 times and the prototype's 0.47 to 0.51.

**How far that is from chance.** A bootstrap over the window (`figures_se.py`: 2,000
resamples of its ten pairs of centuries, or of its last ten centuries for counts) gives
each figure a standard error. Measured from the references' mean in units of
sqrt(SE² of the history + the references' mean SE²):

| Figure | A | A2 | Ap |
|---|---:|---:|---:|
| A large kingdom grew, % (SE 3.4 to 6.7) | −0.7 | −0.9 | −0.9 |
| Lost a half to four fifths, % | +2.3 | +1.5 | +0.2 |
| Risings of provinces a century | −1.5 | −2.5 | −1.6 |

"Grew" is within chance: its standard error is large and the references spread from 26
to 34. The risings lie 1.5 to 2.5 errors under in every product history (an independent
reviewer, combining the errors otherwise, put them about 3 under and "grew" about 1.8):
more than chance, the **risings** group (LW-B7, a far province of a union rises). The
band itself is narrow for its purpose: drawing four histories from one process with the
references' errors, the fourth leaves the band of the other three, widened by a tenth,
up to 31 % of the time for a figure (lost half 26 %, faith changes 28 %, break-away 30 %,
grew 31 %). Ap also has one figure out by chance (no longer under a large state, 15.6 %).
This is finding 1.

## 4. The century comparisons

`compare century` on `towns-siteport-quick-100` at the same commit: the product's whole
century run from the prototype's carried state with the prototype's draws, every stage's
arrays and lists held against the dump, and the snapshot against the carried state.

| Year | Kingdoms | Towns | Events | Wars drafted; results | Dump's potentials | Product's potentials | Largest difference of `u_p`; `u_k` | Places of another kingdom |
|---:|---:|---:|---:|---|---|---|---|---:|
| 300 | 21 | 3,424 | 1,393 | 3; 0 | same | same | 7.4e-6; 1.4e-6 | 1 |
| 500 | 38 | 7,892 | 2,770 | 8; 1 | same | same | 2.5e-6; 1.0e-6 | 0 |
| 1000 | 98 | 25,669 | 6,158 | 37; 7 | same | same | 1.3e-5; 1.7e-6 | 0 |
| 1800 | 228 | 74,436 | 9,869 | 113; 25 | same | same | 6.1e-5; 1.6e-6 | 0 |
| 2000 | 278 | 86,038 | 12,900 | 143; 21 | same | same | 4.4e-5; 4.5e-6 | 1 |

The differences of the potentials are of the largest potential. With the dump's
potentials a run took 31 to 41 s (the world 20 to 26 s of it); with the product's,
75 to 99 s; the peak was 5,585 MB. Every stage still equals the prototype, and the
product's solve of the potentials moves at most one place of 3.2 million into another
kingdom. So nothing that differs over a whole history comes from a rule that differs
from the prototype or from the solve: it comes from what the comparisons hand in, the
draws and the people (section 3).

## 5. Repeat and continue

- **C (100 to 1500) repeats the first half:** all 75 files under `centuries/` have A's
  hash.
- **B (continued from A's 1500) repeats the second half:** all 75 files of 1600 to 3000
  have A's hash, and the 75 copied files of 100 to 1500 too. Its
  `scenario.resolved.json` is A's byte for byte (the three builds lie side by side).
  The manifests were not compared; B's names A as its parent.

## 6. Dating and the facts of state

**Dating holds in every century.** No violation of the rules of dating in any of the
thirty centuries of A, nor in those of B, C and A2. Ap, whose people were handed in, has
one (finding 3). Dating took 0.03 s at 100 and at most 1.51 s (2300).

**Wars shortened: 24 of 2,773 planned wars (0.9 %).** 21 of them follow, through the
century's causes, an authored faith founded or split in the century's last year, the
cause LW-B9b found for the two at the reference years: such a war must end by the end
of its century while it can start only after the faith. The other three are single wars
in 800, 1100 and 1500. What shortened them: 14 lost sieges, 6 lost marches, 4 only a
setback. The longest chain of wars caused by wars is one deep.

**The facts of state replay to every snapshot but five times.** Replayed century by
century, no fact of state comes before its subject or object began, and every fact's
`by` names an event of its century. But the replay differs from the snapshot in five
kingdom-centuries, and the stale value then lasts to 3000, past the kingdoms' ends (50
lines of difference in all):

| Century | Kingdom | The record leaves | The snapshot holds |
|---:|---|---|---|
| 900 | `kingdom-wnsxq32tz8p6` | `house-scpxvtq655hg` | `house-e4jr962axz0h` |
| 1800 | `kingdom-4k9ykectc0zf` | `house-etpjmqxz6291` | `house-sn6j235bmjjg` |
| 1800 | `kingdom-am8dnk42etsa` | `house-9dr6mgqe9rww` | `house-3bk9f5g20p12` |
| 2200 | `kingdom-zvhnw9h2ba19` | `house-yw7v0wx5ftks` | `house-hd5qe6wjmbm8` |
| 2600 | `kingdom-pmmh0s8nsh4g` | `house-pp38xn0e1g13` | `house-cash2k803xkw` |

Each is a kingdom begun in the century whose first house's drawn life ran out before
the kingdom's own date. Dating then puts the kingdom's beginning, its first house's
beginning and fall and the next house's beginning on one date (rules of dating: a new
kingdom and its first house begin on one date; a fall no earlier than its beginning).
So the kingdom gets two `ruled_by` sets of one date. Readers apply the facts of one
date in the record's order (the replay and the pages alike), and a record file orders
them by subject, predicate, operation and then their bytes, not by cause. A gets eight
such pairs: three happen to sort right, five sort the fallen house last. Pages and
`find --at` then name the fallen house as ruling the kingdom. No other
fact of state has two sets of one date. This is finding 2; another session fixed it
after this run in `d854eff` (state-facts@3: at most one change of each thing a century,
the state at its end), and build H shows the fix holds (section 10).

The facts of state are nearly the whole of the facts: 801,826 of 807,222 (2,237 at 100,
13,286 at 1000, 35,141 at 2000, 50,729 at 3000; 12 % without a `by`), 9.9 MB of the
10.0 MB `facts.jsonl` of 3000.

## 7. Rows and disk

| Century | MB | of it `state.npz` | `roads.npz` | Entities | Events | Facts |
|---:|---:|---:|---:|---:|---:|---:|
| 100 | 2.1 | 0.9 | 0.0 | 1,192 | 1,202 | 2,239 |
| 500 | 5.0 | 2.5 | 0.1 | 2,045 | 2,136 | 4,992 |
| 1000 | 12.2 | 5.6 | 0.5 | 4,253 | 4,701 | 13,354 |
| 1500 | 19.4 | 9.5 | 1.0 | 6,611 | 7,859 | 22,162 |
| 2000 | 27.8 | 13.7 | 1.6 | 6,717 | 9,234 | 35,367 |
| 2500 | 39.3 | 17.5 | 2.2 | 6,833 | 12,965 | 54,579 |
| 2700 | 43.0 | 18.7 | 2.3 | 7,266 | 17,212 | 61,258 |
| 3000 | 42.7 | 20.8 | 2.7 | 5,017 | 9,597 | 51,138 |

The thirty centuries hold **648 MB** (the largest 43.0 MB, 2700) and **149,739
entities, 232,736 events and 807,222 facts**. The data model estimated 20 to 34 MB a
century by 3000 and 0.3 to 0.5 GB in all: the build is about 30 % above the upper
end, half of it the snapshot (`state.npz`, 20.8 MB at 3000) and a quarter the facts of
state. This is finding 4.

Rows by kind at 1000, 2000 and 3000:

| | 1000 | 2000 | 3000 |
|---|---:|---:|---:|
| **Entities** | | | |
| town | 4,095 | 6,337 | 4,216 |
| stronghold | 63 | 181 | 378 |
| house | 62 | 147 | 297 |
| kingdom | 30 | 48 | 115 |
| league | 3 | 4 | 11 |
| **Events** | | | |
| founded | 4,158 | 6,518 | 4,594 |
| abandoned | 97 | 1,096 | 2,169 |
| resettled | 125 | 594 | 1,074 |
| sack | 19 | 187 | 290 |
| house began; fell | 62; 54 | 147; 152 | 297; 274 |
| unrest | 23 | 135 | 136 |
| kingdom began; ended | 30; 22 | 48; 53 | 115; 92 |
| became client; left overlord; client rose | 25; 7; 0 | 60; 10; 12 | 125; 31; 12 |
| raid; turned back | 9; 21 | 39; 43 | 82; 72 |
| court moved; converted | 13; 0 | 49; 15 | 71; 8 |
| conquest; yielded; partitioned | 7; 7; 5 | 20; 9; 11 | 41; 16; 37 |
| war of faith | 0 | 2 | 13 |
| union; broke; absorbed | 2; 0; 4 | 3; 1; 6 | 4; 2; 13 |
| province rose; fell into chaos | 2; 0 | 9; 2 | 4; 2 |
| league formed | 3 | 4 | 11 |
| pestilence; drought; cold spell | 3; 1; 2 | 4; 3; 2 | 5; 1; 6 |
| **Facts** | | | |
| belongs to: set; end | 8,642; 102 | 24,753; 1,781 | 39,788; 2,366 |
| state | 4,380 | 8,208 | 7,837 |
| ruled by: set; end | 62; 22 | 147; 53 | 297; 92 |
| capital of: set; end | 43; 35 | 97; 102 | 186; 163 |
| overlord: set; end | 25; 7 | 60; 10 | 125; 31 |
| member of: set; end | 18; 10 | 32; 22 | 72; 37 |
| creed; high seat of | 4; 4 | 61; 41 | 123; 21 |

## 8. Search and pages

**Search works at this size.** The first `map-maker history find` on A wrote the index
`index.sqlite`, **455 MB, in 134 s**, at a peak working set of 859 MB; the same question
asked again took 0.01 s. Questions after that, each in its own process, timed inside it:

| Question | Command | Found | Seconds |
|---|---|---:|---:|
| Every sack of the last century | `--kind sack --from 2901` | 290 | 0.01 |
| Towns within 300 km of Theamria's capital of 2000, founded by 1000 | `--near=-9.613,-20.028,300 --kind town --until 1000` | 358 | 1.18 |
| Every event linked to Theamria | `--linked kingdom-3nwwkz8cbfxp --kind event` | 6,446 | 0.08 |
| What held of Theamria in 2300 | `--at 2300 --linked kingdom-3nwwkz8cbfxp` | 4,500 | 0.05 |
| The word "Theamria" | `Theamria` | 1,319 | 0.03 |

The 4,500 facts of 2300 are 4,444 towns that belonged to it, 53 clients, its house, its
faith and its capital.

**Pages do not finish in 30 minutes, so the run was stopped there** (finding 5).
`map-maker history pages` read the record in 58 s and then held 2.07 to 2.26 GB, well
under the limit. In 30 minutes it wrote 70,490 files (181.7 MB) into `pages.pending`: all
10 faiths, 3,606 houses, 1,528 kingdoms, 190 leagues and 4,323 strongholds, and 60,833
of the 140,082 towns; none of the 232,736 events, nor the lists. A kingdom page took
0.11 s (they are long: Huthold's is 2.0 MB, Oll's 1.7 MB, Theamria's 1.5 MB, each listing
every town ever founded in its land), a town page 24 ms. On the build of 100 to 600 a
page took 1.4 ms (19,518 files in 27.7 s), so the time of a page grows with the record.
At the rate reached the remaining 79,249 towns would take 31 minutes and the events,
at the same rate, another 90: about two and a half hours for the whole wiki, for
something over 382,000 files. The pages run removes an unfinished `pages.pending` when
it starts again. The pages' own check (`state-facts/gate.py pages`) needs finished pages
and was not run.

**Every sack reads without its town** (finding 6). Its title is "A sack" in pages and in
search, and its sentence "A town near Thiby was sacked ..." on the sacked town's own
page: `plunder.py` names the town with the role `town`, while the sack's words in
`text.py` want `{target}`, so they fall back to the forms without it. Thiby
(`town-753yzgxd3v2v`), sacked six times, shows it on every one.

## 9. What the history looks like

| End of century | 500 | 1000 | 1500 | 2000 | 2500 | 3000 |
|---|---:|---:|---:|---:|---:|---:|
| People, millions | 48.3 | 161.9 | 353.5 | 559.0 | 773.8 | 967.0 |
| under a kingdom, % | 89.7 | 96.8 | 98.5 | 97.9 | 98.7 | 99.2 |
| Kingdoms | 37 | 92 | 147 | 223 | 396 | 485 |
| of them clients | 18 | 37 | 58 | 113 | 188 | 224 |
| Empires | 0 | 6 | 9 | 12 | 19 | 20 |
| Leagues; their kingdoms | 5; 13 | 13; 36 | 13; 49 | 18; 81 | 39; 165 | 38; 201 |
| Towns | 6,929 | 23,400 | 50,528 | 79,266 | 109,237 | 135,318 |
| of 10,000 people and more | 37 | 162 | 369 | 611 | 880 | 1,066 |
| The largest kingdom, millions | 6.7 | 17.0 | 36.0 | 30.4 | 27.7 | 21.6 |

**Kingdoms.** Eight kingdoms in the year 100, 92 by 1000, 223 by 2000 and 485 by 3000;
1,528 began in the whole history and 1,043 ended. From 600 the larger ones head empires
of clients: 3 in 600, 6 in 1000, 20 in 3000.

**The great empire.** Theamria rose about 64 under House Wan; its capital of 2000 stood
at 9.6° W, 20.0° S. It was the largest crown in sixteen of the twenty centuries from 500
to 2400, with 11.2 to 16.8 % of the world's people. At its height in 2300 it held 31
kingdoms and 95 million people. Its house fell in 2309 and again in 2391; the union
broke in 2394, two provinces rose, and in 2461, when its last house fell, it ended and
fourteen kingdoms took its land. After it no crown held a tenth of the world's people.
Huthold (about 840 to 2973) led from 2700 to 2900 with up to 25 kingdoms and 93
million people, and ended the same way, into eleven heirs. In 3000 the three largest
crowns, Somoth, Tild and Romria, hold 20 to 26 kingdoms and 6 % of the people each.
Oll, begun about the year 1, still stands in 3000.

**Faiths.** The old ways held 91 % of the people in 500, 73 % in 1000, 40 % in 1500,
2 % in 2000 and none by 2500. The first faiths spread furthest: in 3000 Betha (founded
500) holds 21 % of the people and 100 courts, Atharn (800) 19 % and 111 courts. Every
later faith holds 5 to 11 %; Hibroth (1100) has given way to its own schism Ridor (2700)
and keeps 1.5 %. The four schisms (Ibrurd 1800, Bromen 2100, Wimoth 2400, Ridor 2700)
hold 36 % between them.

**Towns.** 140,082 towns were founded in the whole history and 28,964 resettled;
36,492 towns and strongholds were abandoned. There were 3,975 sacks, 970 raids and 930
raids turned back, 507 conquests and 96 wars of faith; 4,323 strongholds were built.

Pictures (kept locally, not tracked, under `out/whole/pictures/`): `realms-1000.png`,
`realms-2000.png`, `realms-3000.png` (every place coloured by its crown),
`faiths-1000.png`, `faiths-2000.png`, `faiths-3000.png`, `counts.png`. The harness has
no drawing tool of its own: `pictures.py` draws them from the build with Pillow.

## 10. The facts of state at the current commit

While this report was written, other sessions committed state-facts@3 (`d854eff`, the fix
of finding 2), authored events and scoped overrides (LW-E1) and the player export
(LW-G1). Build H is the reference scenario again from 100 to 3000, made from a frozen
copy of `9c229da`, the commit after them, with the dating gate as before.

- **Everything but the facts of state is A's:** of the 150 century files, every
  snapshot, road, entity and event file has A's hash; only `facts.jsonl` differs, in 27
  of the 30 centuries. H writes 189 fewer facts of state (801,637), none for a house that
  began and fell inside one century.
- **The facts of state replay to every snapshot** in all thirty centuries
  (`state-facts/gate.py check`: replay same, 0 differences), and none comes before its
  subject or object began.
- **Dating holds in every century;** 24 wars shortened, as in A. H took 1,739.4 s
  (others loaded the machine) at a peak working set of 5,593 MB.

So the gate of the facts of state holds from `d854eff` on, and the figures to keep and
the rows other than facts stand for `9c229da` too: the files they read are the same.
The century comparisons, search and pages were not run again there.

## 11. Three new reference histories

The old band rested on stale homelands, the people of an older mesh and one stream of
the prototype's seeds. Three new prototype histories replace it (orchestrator's
decision: the product's homelands stand). They were run from a copy of the port's
prototype at a frozen source of `50e14ee`, whose numerical modules are those of
`9eac114`, with the reference settings (`reference-settings.env`,
`reference-scenario.json`) and, for each, the people run, the steps (potentials) and the
history (`run_refs.sh`):

- **Homelands computed afresh:** each history starts from an empty output folder, so
  `s2_sizes.py base` applies the homelands rule to today's capacity instead of reusing
  `base-100.npz`. All three got the product's eight nodes in the product's order.
- **Seeds of their own** (the prototype's seed constants, read from the environment;
  the old values in brackets): `troubles.SEED` (20261111), `t2_towns.SEED` (20261111),
  `unions.SEED` (20261115) and `FAITH_SEED` (20261114) set to 20261211, 20261212,
  20261213 and 20261214 for r1, 2026122x for r2 and 2026123x for r3. The field of land
  disposed to division (`p1_realms.prone`, a fixed generator) is unused with division by
  rivers and was left.
- Each took 26 to 27 minutes of work (the steps 1,305 to 1,355 s, the history 195 to
  226 s); r1 also waited 16 minutes for memory. Their
  schedules hold 108 to 134 droughts, 78 to 98 cold spells and 55 to 65 pestilences;
  their people in 3000 are 972, 954 and 957 million (without troubles 1,003.7, as the
  product's).

**The new references themselves leave the old band** on four or five values each,
the same four figures as A among them: large kingdoms that lost half (10.6 to 11.3 %)
and the leagues' share of people (18.5 to 21.2 %) in all three, risings of provinces
(7.4) in r1 and r3, and "grew" (19.9 and 23.1) in r1 and r2. So the old band's verdicts
on those figures were about the old references, not about the product.

**First analysis.** The figures of A, A2 and H with the three new references, with the
bootstrap standard error of each value (`figures_se.py`), the band the old rule makes
of them (their range widened by a tenth) and each product history's distance from the
references' mean in combined errors, sqrt(SE² of the history + the variance between the
three references). H has A's figures to the last digit (its snapshots and events are A's).

| Figure | New band | r1 / r2 / r3 (their SE) | A (SE) | A2 (SE) | A in errors | A2 in errors |
|---|---|---|---|---|---|---|
| Towns plundered, % | 4.3 to 5.6 | 4.8 / 5.0 / 5.1 (0.2) | 5.0 (0.1) | 4.6 (0.2) | +0.1 | −1.3 |
| Cost of a plunder after 1; 2; 3 centuries | 0.71 to 0.92; 0.55 to 0.73; 0.47 to 0.64 | 0.83 / 0.79 / 0.81 (0.02); 0.67 / 0.61 / 0.65 (0.03); 0.55 / 0.53 / 0.58 (0.02) | 0.81 (0.02); 0.64 (0.01); 0.58 (0.01) | 0.82 (0.02); 0.70 (0.05); 0.57 (0.05) | +0.1; −0.1; +0.9 | +0.2; +0.9; +0.4 |
| Plundered under a large state; under another, % | 4.5 to 5.8; 3.8 to 5.2 | 5.0 / 5.2 / 5.3 (0.3); 4.3 / 4.5 / 4.7 (0.4) | 5.0 (0.3); 4.8 (0.5) | 4.5 (0.3); 4.7 (0.3) | −0.3; +0.5 | −2.0; +0.6 |
| Towns under a large state, % | 62.8 to 78.7 | 70.1 / 71.5 / 69.8 (1.5) | 71.3 (1.3) | 69.5 (1.4) | +0.5 | −0.6 |
| No longer under a large state a century later, % | 11.2 to 14.0 | 12.7 / 12.4 / 12.4 (1.3) | 13.1 (1.5) | 11.7 (1.6) | +0.4 | −0.5 |
| Capitals that lose the court, % | 18.1 to 23.7 | 20.1 / 20.2 / 21.5 (1.1) | 21.8 (1.0) | 20.8 (0.9) | +0.9 | +0.2 |
| A kingdom of 10 million and more grew, % | 17.9 to 29.6 | 23.1 / 19.9 / 26.9 (5.3) | 22.5 (5.1) | 21.7 (3.4) | −0.1 | −0.3 |
| It lost a half to four fifths, % | 9.6 to 12.4 | 10.8 / 10.6 / 11.3 (2.8) | 14.3 (2.5) out | 11.4 (2.2) | +1.3 | +0.2 |
| Unions that break up, % | 10.3 to 15.0 | 11.4 / 13.7 / 13.1 (1.7) | 14.0 (2.0) | 12.4 (1.8) | +0.6 | −0.2 |
| Rule changes faith, % | 3.3 to 4.5 | 3.7 / 4.1 / 4.0 (0.7) | 4.2 (1.1) | 3.6 (0.8) | +0.3 | −0.4 |
| Towns within 300 km of a frontier of faith, % | 6.4 to 10.9 | 9.9 / 8.9 / 7.1 (1.0) | 9.1 (1.2) | 7.0 (0.7) | +0.3 | −1.0 |
| Kingdoms in the last year | 426 to 573 | 500 / 521 / 473 | 485 | 498 | −0.5 | +0.0 |
| Raids a century | 94.9 to 130.1 | 105.4 / 114.7 / 118.3 (6.0) | 118.8 (7.6) | 114.6 (7.2) | +0.6 | +0.2 |
| Leagues; their share of people, % | 37 to 55; 16.6 to 23.3 | 43 / 50 / 41; 19.7 / 21.2 / 18.5 | 38; 15.3 out | 35 out; 18.0 | −1.4; −3.3 | −2.0; −1.3 |
| Risings of provinces; that break away, a century | 6.7 to 9.3; 3.5 to 4.7 | 7.4 / 8.5 / 7.4 (0.9); 4.1 / 3.9 / 4.3 (0.6) | 6.6 (0.8) out; 3.6 (0.6) | 5.5 (0.7) out; 3.0 (0.4) out | −1.1; −0.8 | −2.5; −2.6 |

Against the new band A is out on three values (lost half 14.3, the leagues' share 15.3,
risings 6.6 against 6.66) and A2 on three (the number of leagues 35, risings 5.5 and
those that break away 3.0). In combined errors A lies within 1.4 of the references on
every value but the leagues' share of the last year (−3.3); A2 lies within 2.0 on all
but the risings (−2.5), those that break away (−2.6) and the number of leagues of the
last year (−2.05). The figures of the last year move with one century: as means over
2800, 2900 and 3000, the leagues' share is 16.7 % for A and 17.7 % for A2 against 17.1
to 19.7 % in the references (A −1.4 errors), and the kingdoms 465 and 476 against 440 to
494. A band of three histories widened by a tenth stays narrow: drawing four histories
from one process with the references' errors, the fourth leaves the band of the other
three up to 33 % of the time for a value (lost half 33 %, grew 30 %).

**The rule, as decided.** This analysis proposed keeping a value within two combined
errors, the history's own error included, and failing a history with more than one value
beyond two. The orchestrator adopted it with two changes (items 2 and 4), and it is now in
`figures.py` and the [rules](../../strategy/living-world/rules.md#figures-to-keep):

1. **References:** r1, r2 and r3 replace the three old histories.
2. **Error of a value:** `s · √(1 + 1/3)`, where `s` is the larger of the references'
   spread (the standard deviation of the three) and their root-mean-square bootstrap
   error over the window. The history's own error is not used: the question is whether
   the history is one of the references' process, and a history with fewer events would
   get a smaller error of its own and be marked more easily (A2's break-away is −2.6 with
   its own error, −1.5 with the references'). The spread of three values alone is too
   noisy (lost half: 0.32 against bootstrap errors of 2.3 to 3.4). The constants were
   worked out once with `figures_se.py` and lie in `FIGURES`; `figures.py` needs no
   bootstrap.
3. **Figures of the end** (kingdoms, leagues and their share) are means over the last
   three ends of centuries; their `s` is the references' spread alone.
4. **Passing:** a history is one of the references' process when no value lies beyond
   **three** errors (status 1 otherwise). A value beyond two errors is marked with its
   distance, for reading. With twenty independent values, two or more beyond two errors
   happen in 23 % of histories of the same process, one or more beyond three in 5 %.
5. **Output:** the references' mean and error per figure, each value's distance when
   beyond two (and `OUT` beyond three); the JSON gives every distance. The old band is
   gone.
6. **Later:** when a rule is changed on purpose, the prototype no longer follows it; the
   references then become product builds of three seeds at the commit before the change,
   and the bootstrap moves into the harness.

| Figure | References: mean ± error | A (H the same) | in errors | A2 | in errors |
|---|---|---|---|---|---|
| Towns plundered, % | 4.9 ± 0.3 | 5.0 | +0.0 | 4.6 | −1.5 |
| Cost of a plunder after 1, 2, 3 centuries | 0.81 ± 0.03; 0.64 ± 0.03; 0.55 ± 0.03 | 0.81; 0.64; 0.58 | +0.1; −0.1; +0.9 | 0.82; 0.70; 0.57 | +0.2; +1.6; +0.7 |
| Plundered under a large state; under another, % | 5.1 ± 0.3; 4.5 ± 0.4 | 5.0; 4.8 | −0.3; +0.7 | 4.5; 4.7 | −2.1; +0.6 |
| Towns under a large state, % | 70.5 ± 1.7 | 71.3 | +0.5 | 69.5 | −0.6 |
| No longer under a large state a century later, % | 12.5 ± 1.5 | 13.1 | +0.4 | 11.7 | −0.5 |
| Capitals that lose the court, % | 20.6 ± 1.2 | 21.8 | +1.0 | 20.8 | +0.2 |
| A kingdom of 10 million and more grew, % | 23.3 ± 6.1 | 22.5 | −0.1 | 21.7 | −0.3 |
| It lost a half to four fifths, % | 10.9 ± 3.2 | 14.3 | +1.0 | 11.4 | +0.1 |
| Unions that break up, % | 12.7 ± 1.9 | 14.0 | +0.7 | 12.4 | −0.2 |
| Rule changes faith, % | 3.9 ± 0.8 | 4.2 | +0.4 | 3.6 | −0.4 |
| Towns within 300 km of a frontier of faith, % | 8.6 ± 1.6 | 9.1 | +0.3 | 7.0 | −1.0 |
| Kingdoms, mean of the last three centuries | 470 ± 31 | 465 | −0.2 | 476 | +0.2 |
| Raids a century | 112.8 ± 7.7 | 118.8 | +0.8 | 114.6 | +0.2 |
| Leagues; their share of people, %, mean of the last three centuries | 39.8 ± 4.2; 18.6 ± 1.5 | 41.0; 16.7 | +0.3; −1.2 | 39.3; 17.7 | −0.1; −0.6 |
| Risings of provinces; that break away, a century | 7.8 ± 1.0; 4.1 ± 0.7 | 6.6; 3.6 | −1.1; −0.7 | 5.5; 3.0 | −2.2; −1.5 |

**Outcome.** A and H pass with no value beyond two errors (the farthest, the leagues'
share, at −1.2). A2 passes with two marks: the risings of provinces at −2.2 and towns
plundered under a large state at −2.1. As checks, r1, r2 and r3 each pass with nothing
beyond two, and Ap fails: its towns under a large state (62.5 %) lie 4.6 errors under and
its leagues' share 2.0 over. Ap was handed the people of the old homelands and schedule,
so it is not a history of this process, as expected.

## Findings

1. **Five figures to keep lie outside their band in A** (section 2), and no rule or band
   was changed for them. Three follow the people, homelands and schedule of troubles
   together: the leagues' share of people (15.3 % against 21.5 at least), the kingdoms
   of the last year (485 against 498) and large kingdoms that lost a half to four fifths
   (14.3 % against 9.1 at most). With the people of the prototype's stale homelands and
   its schedule handed in (Ap) all three return to their band; no run separates the two.
   The kingdoms and the leagues are figures of the year 3000 alone, just after a
   recovery from pestilence that only the references share. The references themselves
   are weak: one prototype stream with stale homelands, the people of an older mesh and
   one schedule, perturbed three ways. They should be made again on the current source,
   with the homelands computed afresh and seeds of their own. Of the two that do not
   follow the people, **a large kingdom grew by a tenth** (21.3 to 22.5 % against 23.4 at
   least) lies within chance (0.7 to 0.9 standard errors), and **provinces of a union
   rose** too seldom (5.5 to 6.6 a century against 7.5 at least, 1.5 to 2.5 errors under;
   0.32 to 0.40 risings per union-century after 2000 against the prototype's 0.47 to
   0.51). That is the risings group (LW-B7). Under the rule as decided, with three new
   references at the current source (section 11), A and H pass with no value beyond two
   errors and A2 passes with two marks (risings −2.2, plundered under a large state
   −2.1).
2. **The facts of state disagreed with the snapshot five times** (section 6): two
   `ruled_by` sets of one kingdom on one date, which the record orders by bytes, not by
   cause. Fixed after this run in `d854eff` (state-facts@3); build H at `9c229da`
   replays clean in all thirty centuries (section 10).
3. **Dating placed one sack outside its war in Ap** (century 1300): the conqueror's storm
   `event-r07rhykh663q` of the conquest `event-cbyrvhtjqq97` (1212, day 259, 38 days)
   is dated 1292 at precision `century`, with the court the conqueror moved
   (`event-zpgz4jcg7mme`, also 1292). A, A2, B and C have no violation, but Ap's
   century is one the step can reach. Fixed since in `0a3f1bf` (dating@4).
4. **The build is about 30 % larger than the data model expects:** 648 MB for thirty
   centuries and 42.7 MB in 3000, against 0.3 to 0.5 GB and 20 to 34 MB. Half is the
   snapshot, a quarter the facts of state.
5. **Pages of a whole history take hours** (section 8): 70,490 of over 382,000 files in
   30 minutes, the time of a page growing with the record (24 ms a town page at 3000,
   1.4 ms a page at 600), memory steady at 2.3 GB. For a later package (streaming
   pages): find what a page reads from the whole record, and keep a great kingdom's page
   from listing every town founded in its land (2.0 MB for Huthold).
6. **Every sack is told without its town:** "A sack", "A town near Thiby was sacked"
   (section 8). The role `town` of `plunder.py` against `{target}` in `text.py`. Fixed
   since in `bf34726`.
7. **Houses that rule a thousand years come from the rule:** House Uth has ruled since
   about 1790, 1,210 years by 3000, and three more ruled over a thousand years (Breley
   about 1391 to 2435, Obear about 1325 to 2348, Elosh since about 1986, 1,014 years). A
   house's life is lognormal with a median of 170 years and a spread of 0.65, which
   draws 1,200 years or more once in about 760 lives: about 4.8 among the 3,606 houses
   of A. The reviewer found the drawn lives' median at 178 and the same tail in the
   reference histories. A known property of the rule, not a defect.

## Limits

- One world, Aethelara, and one scenario: the reference people, the prototype's ten
  faiths, no authored rows. A2 and Ap are single runs; how far the figures of the product
  move by chance rests on two seeds.
- The figures' band comes from three histories that share the prototype's seeds, one
  schedule of troubles and one set of homelands, two of them the same people, so it is
  narrower than the spread of a history's own draws (A2 moved the frontier of faith out
  and the kingdoms of the last year in).
- Times are those of a machine shared with other sessions; A's are the measure, C and B
  ran 6 and 19 % slower.
- Every build but H ran at commit `9eac114`. H, at `9c229da`, differs from A only in
  its facts of state; nothing else was run at that commit.
- A session of LW-G1 wrote its knowledge cache `knowledge.npz` into build A during this
  work. It is a cache beside the build, like the search index; A's century files were
  unchanged when B and H were compared with them. The stopped pages run left
  `pages.pending` in A; the next pages run removes it.
- The pictures are drawn by a script of this report, not by a tool of the harness, and
  kept locally.

## Files

Scripts and results are kept locally in `artifacts/research-notes/living-world-port/`,
not tracked. Scripts in `whole/`: `run_whole.py` (a build or a continuation with the
time of every stage, memory and the dating gate per century), `run_given_people.py`
(Ap), `same_files.py` (hashes of century files), `account.py` (rows, disk, kingdoms,
towns, crowns and faiths per century), `series.py` and `lost_half.py` (the figures
outside their band by century and by cause), `people_schedules.py` and `homelands.py`
(the people stage alone), `watched.py` (search and pages under limits of time and
memory), `compare.sh` (the ten century comparisons), `pictures.py`, `figures_se.py` (the
figures with bootstrap errors). The new reference histories: the prototype copy
`artifacts/research-notes/living-world-refs/` with `run_refs.sh`, histories in
`out-r1/t/towns-siteref1-quick-100` to `out-r3/t/towns-siteref3-quick-100`. The facts of
state were replayed with `state-facts/gate.py check`. Builds and logs in `out/whole/`:
`reference.scenario.json` and `seed2.scenario.json`, the builds `A`, `B`, `C`, `A2`,
`Ap` and `H` with a `.log` and a `.run.jsonl` each, `figures-*.txt`, `series*.json`,
`rows-A.json`, `world-A.json`, `people-schedules.json`, `homelands.json`,
`facts-check-A.log` and `facts-check-H.log`, `figures-se-new.json` and
`figures-rule.txt` and `.json` (the rule as decided, on A, A2, H, Ap and r1 to r3),
`compare/`, `find-*` and `pages-*`, and `pictures/`.
