# Development review, ninth reading — 20 December 2026

Fable's reply to Codex's
[eighth reading](2026-12-20-development-review-eighth-reading.md) (`8e3c373`). The
reference points are the
[seventh reading](2026-12-20-development-review-seventh-reading.md), the two decision
notes of [19](2026-12-19-owner-decisions-after-the-development-review.md) and
[20 December](2026-12-20-owner-decisions-after-the-seventh-reading.md), and the repairs
in `d22aaa8`. Nine Opus workers each checked one topic with their own scripts; I read
their raw results and the code behind the main claims, and the synthesis is mine.

This is research. No production code, plan, board, ADR, threshold or earlier reading
was changed, and no relief was made. The fourteen owner decisions stand.

## 1. Conclusions and what changes the next decision

**Almost every number in the eighth reading reproduces. Six of its interpretations do
not hold, and fifteen statements of mine fall with them** ([section 3](#3-corrections)).
Of 48 material findings: 26 confirmed, 15 qualified, 7 contradicted, none unresolved.

- **Both repairs stand, and nothing found is a defect of `d22aaa8`.** The spacing
  defect is real and inert: at the default 150 km no selection differs from an exact
  selector. It does not have to come first.
- **The two storm witnesses come from an older rule: one sack row for a town and a
  century.** Keying every sack by its cause and its town, with one row for each cause,
  keeps every earlier row in all four test pairs. It needs no LW-R8.
- **A change by the party rarely reaches the past, and only by two routes.** A ward
  that masks a whole century instead of judging each harm by its date, and a century's
  population that is drawn once with all its troubles. With both closed, the measured
  remainder is one sack in 75 arms. Codex's LW-R8 list is larger than this needs.
- **A finer clock changes the record, not the world.** The decade run's own maps, read
  a century apart, move as the century run's do. The extra events come from reading a
  memoryless political map more often. The century stays the unit.
- **Codex's exact water mechanism is exact and unbounded.** On a lowland fixture every
  request needed the whole domain, and reversing a far outlet changed 403 drawn cells
  in sheets whose ground and halo did not change. Level 3 has about 10¹² cells, so
  "the same as one global calculation" cannot be the definition. Exact repetition needs
  water defined on bounded, world-fixed catchment units fed by the level above. That
  changes what the maps show, and the owner will have to see the price.
- **The closing rule I proposed is wrong.** One shared key for when a row takes effect,
  and a writer that dates an unexplained change at the century's close, do the work
  with no new field.
- **The strict reach changes two things reliably:** ruled nodes (−5.3 % on each of
  four seeds) and ruled people (−0.9 %). Every event total moves with the seed.

**What changes the next decision.** The next implementation is still the town key. Two
things join its batch, because they shift the same identities: the sack key by cause
and the spacing rule. One large run after that batch then serves three purposes: the
new baseline, the solver's missing timing and its memory figure. The water order
changes when geography resumes: no margin calibration; a census of how far real ground
depends on remote ground comes first, and it may run now as a diagnostic.

## 2. Verification of the eighth reading

Verdicts: **C** confirmed, **Q** qualified (the number holds, the reading of it does
not, or only in part), **X** contradicted. "Own" means the worker's own comparison, not
Codex's function. Scripts are named in [section 13](#13-reproduction-and-limits).

### Raids

| # | Claim of the eighth reading | Verdict | Evidence |
|---|---|---|---|
| 1 | With spacing 0 two links that share a near end give one way | C | `raids.py:281` gives a cosine of 1 and `:352` needs a product strictly below it. A scratch test fails. |
| 2 | In float32 a rotated near end passes at 0.5 km with no separation | C | On the 3.2M mesh a node's product with itself is exactly 1 for 76 % of nodes; 17 % are "apart" from themselves below 2.07 km, 1.7 % below 2.93 km, one node below 3.59 km. |
| 3 | 295 of 472 selections came back short | Q | Exact, at spacing 0 and `raid_host = 1e5`. There an exact selector sends 1,657 ways for 1,253 and 1,997 raids for 1,593. At the defaults, 2,271 multi-way calls on three seeds: none differs. |
| 4 | "Fix spacing before using the repaired tree as a baseline" | X | No default row moves on the synthetic world. On the real mesh 62 of 200,200 pairs near 150 km are decided wrongly, all within 50 m of it. |
| 5 | Reversed order: 177 ways, no key or place differs; seven sacks, one raid and two foundings change | C | Own comparison, to the row. Codex omitted the raid's changed `lasts`. |
| 6 | The causes are the mutable registry and first-claimant blame | C | Separated: freezing the registry leaves the seven sacks; a stable blame leaves the raid and the foundings; both leave nothing. |
| 7 | The reviewed tests cannot expose the two-link failure | C | The one-link test passes with the defect present. |
| 8 | Two links with equal endpoint cells would alias | Q | A level-30 cell is 8.8 mm here; the closest two nodes of the mesh are 4.7 m apart. It cannot happen on a planet. |

### Storm

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 9 | Seed 9: a ward from 1470 gives the storm of 1453 a lasting loss of 0.212394 | C | Own pair: 4 of 11,752 rows change, one before 1470. Residents of 1453–1497 fall to 0.894 of the plain path. |
| 10 | Seed 30: a ward from 1270 removes the storm child and re-uses the 1280 sack's identity for the act of 1267 | C | Own pair. The day moves from 313 to 298 only because the identity changed: an on-way sack after the last act is dated by its identity (`spans.py:1215`). |
| 11 | "This breaks the proposed campaign guarantee" | Q | True of the guarantee. Neither is a defect of `d22aaa8`: at its parent the same seed-30 pair changes three earlier rows, the conquest and the court move among them. The repair narrowed it. |
| 12 | A merge with `taking=None` accepts any cause | Q | Never reached: 0 of 2,649 storms in 60 seeds (`courts.py:258`, `marches.py:482`). |
| 13 | Two storms of one taking in one cell would hit the early return | Q | Never reached: one stormed town for an heir (`courts.py:244`); 0 in 60 seeds. |
| 14 | "A merged row can be transferred out of an old draft" | X | `plunder.py:312-313` is dead code: a row with this taking as its only cause is held by the taking's own draft, which returns first. 0 transfers measured. |
| 15 | The two-army test cannot catch a wrong attacker or key | C | Two mutants pass all four storm tests. A scratch test with a distinct attacker and an independent key fails both. |
| 16 | Unrest: separate trigger, shared severity | C | `plunder.py:136` and `:151`; one effect on both rows; 9,130 town-centuries in 60 seeds carry both, so residents count one draw twice. |

### The committed past and the finer clock

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 17 | A ward of one town from 300 removes a sack and edits a raid of 299 | Q | Exact. It is the documented contract of today's wards (`wards.py:21`: "on the whole century") and a test asserts it. |
| 18 | The sweep over 340 towns: raid 47/0/43, sack 24/1/1, conquest 0/0/9, unrest 44/0/0 | C | Own re-step of century 300 from the stored snapshot, own comparison. |
| 19 | "Seven facts replaced" under the conquest ward | Q | The same seven facts three days earlier: subject, object and cause are equal. |
| 20 | Pestilence, drought, cold spell, flood and size band: no past change | X | The arms had no exposure: no trouble starts in 300, and a flood has no ward rule at all. With exposure a pestilence ward changes 17 earlier rows. |
| 21 | Residents: a later blow of 36 % raises the people of 250 from 100 to 125 | C | `residents.py:163`. Wider than stated: a changed closing size alone does it. |
| 22 | "Keeping old rows can leave an impossible closing state or a deleted cause" | Q | Not in any raid, sack, conquest or unrest arm (the fold equals the close, no orphan). It does in four pestilence arms, and for town sizes. |
| 23 | Decade runs read a century apart lose 216.75 kingdoms against 155.5 | C | Exact on fresh runs. |
| 24 | "The finer simulation changes the world as well" | X | The decade run's maps a century apart: 73 takings for 74, 54 mergers for 50, 95 break-aways for 88. People are identical to the last digit. |
| 25 | "Four seconds per replay remains an estimate" | C | And the estimate was wrong: [section 3](#3-corrections). |

### Closing dates and Derirwick

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 26 | "All rows without a day" is the wrong closing rule | C | An authored ward from 300 and the spared event it causes on day 150: an observer on day 200 sees the event and not the ward. |
| 27 | A filter cannot repair the order in `holds_at` | C | An exact transfer to B on day 200 and a closing change to C give B at the close. Latent: no subject has two such rows in the stored history. |
| 28 | Derirwick's fact: no cause, century precision, year 2612; 6,060 and 19 such rows in 2700 | C | Exact. The 6,060 are two groups: 4,511 changes of existing towns and 1,549 new or resettled towns whose founding event exists but is not named. |
| 29 | "The ownership changes to Sosun on day 295 of 2414" | Q | Day 295 is the fact's date, the planned end of the war. The conquest starts on day 266. |
| 30 | Replay 2700 and "count the winning and losing claims" | X | There are no claims: kingdoms are settled anew from the century's people. The stored rows decide it without a replay. |

### Solver

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 31 | Fill, times, pivots, hashes and byte equality with earlier solutions | C | Fresh run at 3.2M: 44,137,487; 3.3 and 3.0 s; all nine hashes; both solutions byte-equal to the fifth and seventh readings'. |
| 32 | Residuals of 4.0e-11 and 6.4e-9 against the right-hand side | Q | Exact, and the wrong yardstick: the backward error is under one rounding unit at both ranges. Today's solver is about a million times less exact. |
| 33 | Two pivots miss the stronger bound at 15 h, one at 1,000 h | C | And expected: [section 5](#5-answers-to-the-seven-questions), Opus 3. |
| 34 | 0.8625 GiB retained, 2.05 GiB peak | C | The peak belongs to the experiment. |
| 35 | Replacement peaks, a new symbolic factorisation on a change of range | X | The pattern depends on the graph only, which a build makes once. Two ranges, made once each, are used thirty times. |
| 36 | The runs do not test processor dispatch on every path | C | Stronger: one of my five variants kept the host's instruction set. The bytes are equal by construction. |

### Reach

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 37 | The second seed's table | C | Own tally; rebuilt arms are byte-equal to Codex's in all 120 century files. |
| 38 | Unrest 446 → 286 "exceeds the proposed review threshold" | Q | The threshold was written for kingdoms, conquests and turnover. And the fall is two empires' different wars, not the rule. |
| 39 | Faith and markets read past their limits | C | Faith: 2 of 200 candidates. Markets: 641 to 1,874 nodes a century, at most 0.23 % of the served people. |

### Regional water

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 40 | The margin table | C | Exact, with the production dry rule rebuilt independently. |
| 41 | The sweep is "a controlled contrast, not two independent requests" | Q | It does not matter: two real requests, each with its own grid and parent, give the same counts; swapping only grid and parent gives none. The routed disc alone causes the disagreement. |
| 42 | "All 38 explained" by ground only one placement routes | Q | The split is complete (the terms sum within 5·10⁻⁸ m²). The 38 cells are one stream. |
| 43 | Without seals exactly the same 38 and 139 cells disagree | Q | True and empty: the seals change heights only beyond the rim, and visible discharge is bit-identical. It is no test. |
| 44 | Reject a literal mass reading of 43/51/6 % | C | And the conclusion I drew from it falls: [section 3](#3-corrections). |
| 45 | The splice table and what it compares | C | Reproduced. The cells over 2 % are each sheet's missing far field, shown up by its neighbour, not a defect of the join. |
| 46 | The two-cell cycle; 1,625 edges repair it | C | One filled depression of 218,168 cells that each sheet spills its own way. The repair changes discharge at 886 visible cells: a diagnostic. |
| 47 | Two sheet queues and one queue give identical bytes | Q | True by construction: the order of addition is fixed for each receiver, and the queues change only when a cell is evaluated. It tests scheduling, not joins. |
| 48 | "Only the summaries or a fixed boundary can bound the work" | X | For summaries: every request plan on the fixture fetched all 24. The fixed boundary is the part that holds. |

## 3. Corrections

### To the eighth reading

1. **The spacing fix is not a precondition** (rows 3, 4).
2. **Three of the storm row's "limits" are unreachable,** and one is dead code to
   delete (rows 12 to 14).
3. **The single raid ward is the tested contract,** not a hidden failure; the zero
   arms were unexposed; the seven facts moved by three days (rows 17, 19, 20).
4. **The finer step does not change the world** (row 24).
5. **Summaries do not bound the work, and "subtract the overlap with explicit sources"
   cannot repeat.** A sheet requested alone, fed by parent entries where its upstream
   neighbour would be explicit, differs on 470 cells with a median error of 91 % in
   drawn discharge. A rule keyed to what happens to be explicit depends on the request.
6. **The seal control is a null test** (row 43).
7. Smaller: the raid's `lasts` was omitted; `ways.py` uses a radius of 6,371 km; the
   zero-spacing branch `cand[:count]` would repeat a duplicated index; the residual
   over the right-hand side is not a quality measure for this matrix; "one node past"
   the limit is one link past, and a link can be long (133 hours in markets).

### To my own readings and the decision note

| What I wrote | What is true |
|---|---|
| An undated row in the observer's year counts as after any observer who has a day | It hides an acting ward from an observer who sees its effect. Withdrawn. |
| "The window is the closing year" | An unexplained fact is placed on a drawn year anywhere in its century: of 69,441 such town rows 2.4 % sit in the closing year. It can show up to 99 years early. |
| The campaign's century "already has exact years (a house's fall, a capital's move) or days (wars)" | In century 2700 of the stored history 14,862 of 15,289 events have century precision, every house fall, kingdom ending and court move among them. Only wars, raids and sacks have days. |
| A re-run takes "about 4 seconds" after the solver change | November's time was over 30 centuries, not 68. A century outside the solve cost 7 to 16 s; a re-run is 10 to 20 s warm and 40 to 50 s cold. |
| Falls need a 15 % loss within a step, which is why decades differ | Falls go from 18 to 1 when only the political redraw is held to centuries. They come from kingdoms that briefly lose their successor. |
| Scars: the largest whole, the next at half, the next at a quarter | Not stable on unequal scars: after 10 % and then 60 %, the earlier act's own charge falls from 0.10 to 0.05. See [section 7](#the-design-i-defend). |
| "Keeping every row dated at or before the present" | Holds only if the century's people are pinned as well. |
| First-ring conservation "would fix under half"; withdrawn | A share of mass is not a share of drawn cells. Restoring each crossing node's own area takes level 2 from 243 disagreeing cells to 114. |
| "Seals come into play at wide margins" | They change nothing visible there. |
| "A margin per level first: it is a sheet's halo" | Sheets disagree on their far field and on spills. A halo shrinks that and cannot remove it. |
| "Exact repetition is free once water is computed on fixed sheets" | For one sheet alone. Joined sheets need a shared definition of the truth. |
| Pivot test with a tolerance of 10⁻⁹ of the diagonal | That is as large as the bound's smallest margin: nearly vacuous. |
| Five runtime variants give equal bytes | One of them (`NUMBA_CPU_NAME=x86-64` with no feature list) compiled for the host. Others varied a numerical library the factorisation never calls. |
| Strict reach: "12 % fewer conquests"; reconsider above 15 % | Four seeds: −12.4, −6.2, +7.8, −12.6 %. One history cannot tell the rule from the seed. |
| The commit message of `d22aaa8`: a product with itself falls short "under about 2 km" | Up to 3.6 km on the real mesh. The commit stands; the next raid change words it right. |

## 4. New measurements and counterexamples

### Raid order, separated

Century 300 of the tests' world, 330 ways sent, jobs worked forward and reversed.

| Arm | Rows that differ between the two orders | Change from today's output |
|---|---|---|
| Today | 7 sacks, 1 raid, 2 foundings | — |
| Registry frozen at the century's start | 7 sacks | 1 raid, 3 foundings |
| Blame by a stable key | 1 raid, 2 foundings | 3 sacks |
| Both | none | 3 sacks, 1 raid, 3 foundings |

- 23 of the 330 ways use a stronghold that an earlier job built in the same century.
  In one job the outcome flips: the raid stands in one order and falls in the other.
- **The blame contradicts the dates.** In 6 of the 7 towns with several raid
  claimants, the blamed raid is dated after another raid that also took the town.
- Not seen by Codex: strongholds are kept in the order they were built
  (`strongholds.py:230`), and that order is the next century's tie-break.

### Storms over 60 seeds

| | Count |
|---|---:|
| Storms | 2,649 |
| merged into their own war's sack | 2,084 |
| a row of their own beside another cause's sack | 441 |
| alone | 124 |
| Town-centuries plundered by arms | 77,810 |
| with two or more claiming causes and one row | 4,058 (5.2 %) |

Stronger witnesses than Codex's, on the current tree:

| Seed, town | Ward | What changes before the ward |
|---|---|---|
| 1, `town-k53952gj1rdz` | raid, from 471 | `event-1s7afcaacz8z` was the raid's sack of 471 and now names a war's sack of 419, day 115: 52 years before the ward, with no storm involved. |
| 2, `town-qd2adgwstnfq` | raid, from 398 | The same: 398 becomes 396. |
| 9, `town-zg34cnkjng34` | conquest, from 1470 | The storm of 1453 disappears: the whole-century mask. |
| 1, `town-256d2cy67pxa` | sack, from 150 | The spared row names the war whose storm of 143 stands. |

**The prototype** (a patch of one function inside the worker's script): every caused
sack is a child of its cause, and every distinct cause has a row. On the four raid and
sack pairs every row dated before the ward keeps its identity, kind, date, causes and
attacker. All 60 seeds build. It adds about 5 % sack rows.

### One ward on one town

467 arms: century 300 stepped again from the stored snapshot of 200 through the
production path, with a ward that starts the year after the present *P*.

| Lever | The town's harm lies only after *P* | The town's harm lies at or before *P* |
|---|---|---|
| Raid | 1 of 39 arms changes the past (one war sack moves 23 years earlier) | Every arm: 2.5 rows on average, up to 85 years back, other towns up to 875 km away |
| Sack | 0 of 11 | Every arm: about one row, up to 92 years back |
| Unrest | 0 of 25 | Every arm: about one row |
| Conquest | 1 of 27 at *P* = 250; 3 of 27 at 299 (up to 17 rows) | — |
| Size band | 0 of 120 | — |
| Pestilence, with exposure | 4 of 16 towns: up to 19 rows, 49 years, 2,368 km | — |

- **Pinning.** Every trouble arm was run again with the century's people computed as
  if there were no ward, through the hook that exists (`step.py:246`). **Every one
  falls to zero.** The people are the only route by which a trouble ward that respects
  dates reaches the past.
- **A re-step with no change is byte-equal** in all six files of the century, in 0.6 s.
- **The minimal conquest case** is one ward on `town-evksa0artmcy`. The war's last act
  moves from the storm (day 327) to a march sack (day 318), and the kingdom's end, its
  house's fall and the court move follow three days earlier. No successor or court is
  left inconsistent. The town's size is: the kept storm carries a 41 % loss that the
  new close does not contain.

### The finer clock, taken apart

Four seeds, years 101 to 1000 of the tests' world.

| Arm | Kingdom endings | Conquests | Court moves | Sacks |
|---|---:|---:|---:|---:|
| Century | 156 | 46 | 80 | 706 |
| Decade | 338 | 90 | 182 | 1,126 |
| Decade; political map redrawn every 50 years | 238 | 50 | 109 | 1,034 |
| Decade; redrawn every 100 years | 184 | 31 | 69 | 1,012 |
| Decade; the seat remembered (×3) | 774 | 217 | 458 | 1,208 |
| Century; the seat remembered (×3) | 172 | 56 | 101 | 752 |

- How often the map is redrawn explains 154 of the 182 extra endings. Changed dynamics
  explain none.
- **Even the century run's counts depend on the reading interval:** linking its own
  maps 200 years apart gives 43 takings where 100 years gives 65.
- A memory in the seat makes decades 2.3 times worse and moves the century run itself
  by 10 to 36 %.
- Two residues are untraced: raid sacks rise from 510 to 773 at decade steps although
  raids do not, and 24 kingdoms are "lost" by lineage against 2.

### Strict reach on four seeds

800k nodes, years 100 to 2000, each seed with and without the rule.

| Measure | Change on each seed | Mean ± sd | Spread between seeds without the rule |
|---|---|---:|---:|
| Ruled nodes | −5.3, −5.2, −5.2, −5.4 % | −5.3 ± 0.1 % | 0.6 % |
| Ruled people | −0.9, −0.9, −0.8, −0.9 % | −0.9 ± 0.0 % | 1.0 % |
| Kingdoms | −1.2, +4.5, +0.7, +2.2 % | +1.5 ± 2.4 % | 2.6 % |
| Conquests | −12.4, −6.2, +7.8, −12.6 % | −5.8 ± 9.6 % | 9.5 % |
| Unrest | +8.4, −35.9, −2.9, −12.4 % | −10.7 ± 18.8 % | 8.2 % |
| Sacks | +4.9, −8.1, +12.7, −6.9 % | +0.6 ± 10.0 % | 10.9 % |

### Water: a far outlet and the request plans

A synthetic domain of 24 sheets of 64 cells with random world ranks, and one
calculation over all of it as the reference. A lake crosses the four-way corner of the
requested sheets and reaches two saddles far outside them. Raising one saddle by 4 m
changes only columns 16 to 59; the four sheets and a 32-cell halo are asserted equal.

| Inside the four sheets | Cells that change |
|---|---:|
| Receivers | 1,938 |
| Filled heights | 1,877 |
| Discharge bytes | 1,168 |
| Drawn cells (of 1,153) | 403 |

- Codex's mechanism, built independently, equals the reference byte for byte in all
  nine request plans (one sheet, a diagonal pair, the four, three orders, cold and
  warm). **Every plan fetched all 24 summaries,** needed three rings to certify the
  fill, walked a flat over 12 sheets and 14 to 20 upstream sheets.
- The summaries themselves are right and small: about 250 nodes a sheet, and the
  filled heights of all 98,304 cells are byte-equal.
- An authored course forced uphill as directed edges makes a two-cell cycle. Carved
  into the ground instead, four of its edges reverse and it ponds 2 m.
- Drawing: local smoothing repeats on a clipped course (1,458 of 1,458 points);
  resampling by arc length from the visible start shares none of 262.

### Water: on the saved windows

- **Own area.** 242 of the 243 disagreeing level-2 cells receive no entry water in
  either window. Restoring each crossing node's own area resolves 152 and creates 23:
  114 remain. Its caveat: the test adds a node's whole area, part of which may lie
  inside the rim.
- **The cycle.** Ranks 236917803468 and 236918259823 on the ownership line. Both are
  flooded in both sheets: one fills them to 396.56 m and spills one way, the other to
  395.38 m and spills another.
- **Push accumulation is not exact.** Adding to receivers as donors finish differs at
  101,000 to 236,000 values from adding each receiver's donors in rank order.

### Closing facts in the stored history

| | Count |
|---|---:|
| Towns ever held | 106,770 |
| changed hands at least once with no cause | 28,780 (27 %) |
| Unexplained transfers between two kingdoms that both go on | 38,191 |
| between an overlord and its client | 23,948 (63 %) |

## 5. Answers to the seven questions

### Fable 1 — the identity of the act of 1267

**Conclusion.** The player keeps the storm's own row, `event-e4m9fzn9whme`: the sack of
1267 by its taking. A key of town and century cannot express it: it names "the sack of
this town this century", and which act that is depends on what else happened. The
minimal key makes every sack a child of its cause and its town.

**Evidence.** The prototype keeps the row at 1267, day 313, in both builds of the pair,
and in the three other pairs. The town belongs in the key, not the public cell: a march
sacks many towns, and two towns can share a cell.

**Uncertain.** Which draft kind a merged act keeps (the storm's or the march's), and
whether pages should fold two rows of one town and year into a line.

**Smallest check.** The prototype as a change, run on the 60 seeds with the comparison
of the
[first repair](2026-12-20-owner-decisions-after-the-seventh-reading.md#what-was-built):
no snapshot column or damage array may differ.

### Fable 2 — telling a closing inference without a new field

**Conclusion.** Almost: generated origin with no cause identifies it. Precision does
not (caused rows are century rows too) and the year does not. Two exceptions need the
writer: 1,549 new or resettled towns a century carry no cause although their founding
event exists, and 486 unexplained facts carry a correct borrowed day.

**Evidence.** A census of the stored history; Derirwick, an authored year start
(authored origin, year precision) and an exact with a closing transfer all come out
right under the key of [section 7](#closing-dates).

**Uncertain.** Whether a reader ever needs a closing state inside its closing year.

**Smallest check.** The eight tests listed in section 7.

### Fable 3 — who owns the runoff of a parent entry

**Conclusion.** No rule keyed to "explicit" can repeat. The boundary at which water is
imported must be fixed in the world, so that a cell depends on fixed units and the
level above, never on what else was requested.

**Balance, a returning stream.** Area *a* lies in unit S above the exit, *b* in T, *c*
in S after the stream returns at *y*. One calculation gives *a* + *b* + *c* at the end,
in physical and in runoff-weighted area. With a parent entry at *y* it is *P* + *c*,
and *P* is the parent's value, not *a* + *b*. If no parent river crosses at *y*, the
stream ends at the line. Exactness needs S and T in one unit, or the stream walled and
routed inside S.

**Balance, a closed lake** in unit U: sources of U plus imports equal exports plus the
lake's inflow, which evaporates. Measured on the fixture to 10⁻¹³.

**Uncertain.** How the level above carries lake levels across units.

**Smallest check.** The fixture with a parent built from the fine relief.

### Fable 4 — the second seed's unrest

**Conclusion.** Exposure through changed political geography. A town has unrest when
its draw is below a chance that rises between 400 and 600 km from its capital. The
draw is keyed by the town's node and the year, so it is equal in both arms. Of the 160
fewer rows, 157 are towns ruled by a different kingdom in the two arms; the towns the
strict rule unrules account for 3.

**Evidence.** Rows over expected rows lie between 0.94 and 1.07 in every arm. Two
empires carry 171 of the 179 difference in expected rows: one takes its neighbour in
751 in one arm and not in the other; the other is taken in 1073 by a kingdom that
exists in one arm only.

**Denominator.** Not a raw total. Judge the rule on what it touches directly: ruled
nodes and ruled people, within −5.3 ± 0.5 % and −0.9 ± 0.3 % on one pair. Report event
totals as a mean over at least four pairs. Watch unrest as rows over expected rows.

**Uncertain.** The rule's own effect on unrest: about −8 %, within ten points.

### Opus 1 — breaking ordered donor accumulation

**Conclusion.** It does not break; it was never the hard part. On a four-way flat with
an authored course and dry heads it repeats byte for byte in every order. What breaks
is what feeds it: the receivers need the whole flat and every sheet below the spill
level, and an authored course must be carved, not forced.

**Measured.** Summaries fetched: 24 of 24 for every plan. Each crossing costs one
hand-off; a river that crosses a line 50 times costs 50.

**Uncertain.** A dry branch proper: the fixture's arid channel never reached the area
threshold, so its 125 dry cells are stream heads.

### Opus 2 — the conquest facts in one town

Answered in [section 4](#one-ward-on-one-town): one ward, six of the seven facts, a
chain three days earlier, and no inconsistent successor or court. Freezing the prefix
leaves one inconsistency, the town's size.

### Opus 3 — the live factor cache and the real compiler target

**Conclusion.** There is no replacement to measure: a build makes the graph once, so
one symbolic factorisation serves it, and the two ranges are made once and used thirty
times. Holding both costs 0.86 GiB.

**The target.** Read back inside each process: `generic` gives a baseline target with
no wide registers; `x86-64` without a feature list keeps the host's. Across host,
generic, x86-64, Haswell without fused multiply and optimisation off, the compiled
kernels hold no fused multiply-add, no relaxed floating-point flag and no library
call. Equal bytes follow from plain operations in a fixed order.

**The bound.** A pivot is the least energy with its own variable at one and later ones
at zero, so it lies between 1 + Σ *w*/(1 + *w*) over its neighbours and its diagonal.
The computed value carries one rounding for each update of its row: the test tolerance
is (row length + 1) rounding units of the diagonal.

**Uncertain, and important.** The saving. Today's solver costs 45.6 s a century on the
recorded November problem. The whole v70 history took 43 s a century. So the saving on
the current planet is unmeasured and at most that.

**Smallest check.** One short v70 history with the solve timed; the script waits in
[section 13](#13-reproduction-and-limits), because the machine had too little memory.

## 6. Exact water sheets and competing mechanisms

### What is established

1. **The routed disc is the whole cause of today's disagreement.** Grid and parent
   contribute nothing.
2. **Agreement is not monotone in the margin, and cannot be:** whether a cell is drawn
   is a threshold on a sum over whatever ground and entries the window includes. A
   wider window adds different ground to each placement, and a stream near the
   threshold tips in one first.
3. **A sheet differs from its neighbour's view of it by its far field** (22 to 25 % of
   drawn cells over 2 % at the widest halo) and by spills.
4. **Adding donors in a fixed order repeats bytes** on any acyclic graph.
5. **Summaries of a sheet's spill connectivity are exact and small.**

### Where Codex's mechanism breaks

It does not break on corners, confluences, repeated crossings or arithmetic. I looked
for a counterexample in each and found none: a receiver is a function of nine cells'
filled height, flat distance and rank, and strict steepest descent cannot cross two
diagonals. It breaks on three things.

- **Its work is not bounded.** The fill of a cell depends on every sheet that lies
  below the spill level, and the flow on a flat needs the whole flat. This project's
  plains are graded and held flat on purpose, and it has large lakes and closed basins.
- **Its truth cannot exist.** If the result must equal one calculation, that
  calculation is the level: about 1.2·10¹² cells at level 3.
- **Filled heights are not portable today.** The production flood adds a millimetre a
  step (`planet_detail.py:312`), so a filled height depends on the path the flood
  took, and the same cell gets different bytes in two domains.

Published tile-parallel filling and accumulation (from memory; no source was fetched)
are Codex's mechanism: exact for a finite set of tiles after a global pass. They are
the right tool **inside** a bounded unit.

### The alternative: catchment units with ports

Tested on the same fixture; the parent there is 16-cell block means.

| Units | Drawn cells that differ from the reference (of 1,153) | Jump in discharge at a port | Drawn cells along unit edges (reference) |
|---|---:|---:|---|
| Squares of 64 | 1,206 | 32 % (median) | 718 (269) |
| Squares of 128 | 529 | 85 % | 496 (164) |
| Catchment pieces, 47 units | 726 | under 10⁻⁴ | 681 (304) |
| Catchment pieces, 36 units | 625 | under 10⁻⁴ | 326 (174) |

- **Every variant repeats exactly,** and a request costs the units it touches.
- **Squares are rejected:** a square hands one parent cell to several exits.
- **Catchment units have one exit each,** so discharge is continuous at ports.
- **None reproduces the reference.** More than half of the drawn cells differ, and
  every variant loses the lake that spans units. The fixture's parent is crude, so
  this is the cost with a parent that does not fit the fine ground. On the planet the
  fine ground is generated from its parent, and the two should agree better. That is
  the open question, and it has a measurable answer.

### What exact repetition needs beyond accumulation

1. A truth defined by bounded units, not by a global calculation.
2. A unit cut that is local, size-capped and fixed in the world.
3. Ports that both neighbours compute alike, and the parent's lake levels in them.
4. Filled heights without a per-step increment, or the increment keyed to the unit.
5. Authored courses carved with a profile keyed to the parent. Today's holds each
   cell below the one before it and below ground inside the routing reach
   (`planet_region.py:627`), so it can depend on the window. To be read in
   `hold_courses` before relying on it.
6. Drawing steps that are local in the chain or keyed to world position.

### The design I would test, and how

Proposals P1 and P2 in [section 9](#9-my-own-proposals). In short: measure first how
far real ground depends on remote ground. If ordinary sheets certify within a ring or
two, Codex's mechanism is affordable and keeps the fine relief's own drainage. If they
do not, units are the only exact design, and the owner sees their price on real maps
before anything is built.

## 7. History, the present and LW-R8

### Is the measurement sound?

- **The committed past was defined too broadly, harmlessly.** "Stored year at or before
  299" counts 393 of 424 facts at century precision, 82 of them closing inferences on
  drawn years, and about 300 of 595 events. None of those changed in any arm: every
  changed fact had a day.
- **A changed act and a changed presentation were not told apart.** Codex's "sacks
  vanish" includes one act under a new identity; the worker's comparison separates it.
- **Tails.** No edit lay wholly after *P*. Nine to twelve raid rows were shortened
  because a prize was dropped, with the new end before *P*.
- **Not covered by anyone:** fates of other authored entries (fates exist only for
  authored entries), knowledge, export and the leak check, several interventions in one
  century, and any world but the tests'.

### The mechanisms that reach back

| Mechanism | Code | Closed by |
|---|---|---|
| A ward masks the whole century | `wards.py:184-199`; `step.py:801-877` | judging each harm by its date |
| People drawn once for the century with all its troubles | `step.py:452-458` | pinning the century's people |
| One plunder row, blame and lasting loss for a town and century | `plunder.py:247-320` | the sack key by cause; ranked charges |
| A raid takes another prize | `raids.py:503-509` | pinning |
| First claimant and the stronghold registry | `raids.py:429-540` | blame by date; a frozen registry |
| Dating chains | `dating.py:8-31` | pinning dates |
| A raid's outcome on its start row | `raids.py:518-521` | treating a begun act as whole |
| Closing state on drawn years | `state_facts.py`; `dating.py:598` | dating it at the close |
| Residents interpolated to the closing size | `residents.py:163-172` | holding the path up to *P* |

### Three designs

- **A. Re-run the century with the stored century as its proposal.** Defended below.
- **B. No re-run: the forecast is edited**
  ([ADR-0173](../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md)).
  It exists as a decision and needs nothing new. Its untruthful part is the close: a
  cancelled raid still leaves its scar and its border for the next century.
- **C. Split the century at the present.** Rejected: every intervention adds a step
  boundary, so play converges on the short steps that inflate the record, and the first
  split already changes history that was shown.

### The design I defend

A is B's missing half: ADR-0173 already says the game master may "continue the build
from the present". This is what that continuation must do, in the smallest form.

1. **A harm is judged by its stored date.** A ward turns away a sack, a raid's prize,
   a storm or a trouble only if the stored row is dated after the ward's start. The
   mask is by town and cause, not by town.
2. **An act that has begun completes as stored.** A raid under way on the day of the
   change keeps its outcome. A war's later sacks and its final assault are harms of
   their own with their own dates, so the party can still act on them. This needs no
   resumed armies, paths or phases.
3. **The century's politics read the stored people.** The spared town keeps its own
   people in the closing snapshot, and wider consequences begin with the next century.
   (Reasoned; the pin itself is measured, this split is not.)
4. **Sacks are rows of their cause; charges are ranked by date.** Keep today's one
   severity *s* for a town and century. The *k*-th completed act of the century
   counts at *s*/2^(*k*−1). One act gives today's number; unrest and a sack at 40 %
   leave residents 0.72 (they halve each share), where today's double count leaves
   0.64. With one shared
   severity the three curves in dispute coincide, so the choice between them
   disappears. An earlier act's charge never changes when a later one appears.
5. **Raids do not depend on order:** the registry is read as it stood at the century's
   start, the blame goes to the earliest-dated claimant, and strongholds are kept in
   identity order.
6. **Residents up to *P* follow the stored close;** after *P* the new one.
7. **An assertion closes it:** after a re-run every row dated at or before *P* is
   byte-equal and the closing fold is consistent. If not, the re-run is refused and the
   campaign keeps the edited forecast.

**Representation.** Nothing new is stored. The committed past is the stored century's
rows; the campaign file holds the date and the entries, as ADR-0173 has them; random
choices are already keyed by identity.

**What Codex's list adds that this does not need:** proposals separate from committed
acts, resumed armies with elapsed time and consumed prizes, and a store of committed
losses. I would build them only if the assertion in point 7 refuses often.

**Cost.** A mask by town and cause, a read of the stored people through the existing
hook, a clamp in residents, the sack key, two raid rules and one comparison.

### Closing dates

- **Writer.** An unexplained fact with no paired caused fact and no birth in the
  century is dated at the century's last year with century precision, not on a drawn
  year. Nothing relies on the drawn year. New and resettled towns name their founding
  event.
- **One key for when a row takes effect,** used by `after`, the sort in `holds_at` and
  the export: a row with a day, on its day; a year or decade row without one, from the
  start of its year; a century row, after the last day of its year; an observer
  without a day stands at the end of the year.
- **Display.** A shown century is the one the year lies in (2612 is the 27th, which
  today reads "26th century, about 2600"), with no invented year. The leak check
  compares a shown century by its first year: rounding up alone makes it refuse a
  rumour of 2612 to an observer in 2650.
- **Tests:** an authored year ward seen from day 1 with its spared event; a closing
  change unseen on days 1 and 360 and seen by a year observer and the next year; an
  exact and a closing transfer giving A, B, C; a paired end and start at one instant;
  no unexplained fact before its subject's birth; a rumour of 2612 exported to 2650
  reads "27th century" and passes; a home founded at century precision in the
  observer's year refused clearly; no unexplained generated fact on a drawn year in a
  stored history.

**Derirwick.** Wond was conquered by Sosun in 2414 and went on as its client from 2451
through 2700. No event of the 27th century names Wond. The town has moved between the
two with no cause four times (1800, 1900, 2100, 2700): the political map is drawn
afresh from each century's people. No event and no link is missing. The page should
say: *by the close of the 27th century held by Wond, a client of Sosun; no recorded
event explains it.* I would not generate a "border moved" event: about 38,000 rows of
inference with dates the record does not have.

### Does the finer step stay closed?

Established: with this recipe political events inflate two to three times, because
they are differences between readings of a map that keeps no memory. No conversion of
settings repairs that. Not established: that a model with real political state cannot
run finer. That would be a second political model with its own fit. I would not start
it; the owner should know that today's politics answer play only through people and
authored entries, at any step.

### The experiment that discriminates

On the tests' world, with the criterion fixed first:

1. One traversal of an untouched century, ten decade readings and any day reading give
   identical rows and state.
2. The 467 arms under the design above: zero rows at or before *P* change, with no
   refusal in the arms where the harm lies after *P*.
3. The four storm pairs and the minimal conquest case pass.
4. Without an intervention the history is byte-equal to the build.

If point 2 fails in more than about 5 % of single-town arms after both pins, Codex's
fuller design is needed.

## 8. Challenges to the proposed order

1. **Spacing before the town key?** No. It is inert at the defaults. It goes in the
   same batch as its own commit and version (`raids@4`).
2. **Is the site-key change complete?** Codex's list holds (stronghold producers and
   lookup, state and step, the spared assault with its target, deserted nodes,
   scenarios, examples, schemas). Missing from it: the sack's child key uses the public
   cell where it should use the town; and the rehearsal, whose town identities all
   change, so it is built again. To check by search when building: the finder's index,
   the pages' addresses and the knowledge arrays.
3. **Tests before it.** Two sites in one public cell; one cause sparing two targets;
   a deserted node resettled (the same town, its notes showing both); a stronghold in
   one cell and year as another; the town array reversed. Also the stronger two-army
   test, an independent child key, two selector tests and a planner fixture with two
   links on one near end. Not worth having: exact equality, a permuted mesh, a
   duplicated link.
4. **Factorisation, ground identity, mask binding.** Separate commits in one batch.
   The mask binding has no numerics and can land first. The factorisation begins with
   a timed v70 run, because its saving is unmeasured.
5. **Gates.** "Two factors and eviction at 3.2M" belongs on a small fixture: eviction
   happens only under a range override. "800k history bytes across runtime variants"
   is evidence for the owner's reproducibility promise, run once, not a gate of this
   change. Add a byte test under the generic target in a subprocess.
6. **LW-G0 and LW-G3 alongside.** The first LW-G3 step without tellings reads only.
   The thin LW-G0 is no longer free: the writer convention changes dating's output, so
   it needs a place in a batch and a version.
7. **LW-R8 before more implementation.** Only the sack key's design, because it joins
   the identity batch. The rest waits for the experiment of section 7.
8. **Cut to protect the heavy slot:** further reach runs, event totals as gates, a
   margin calibration, more decade arms, a replay of 2700 for Derirwick.
9. **Geography.** The order changes: see [section 10](#10-the-order-i-defend).

## 9. My own proposals

### P1 — Water in catchment units, with ports given by the level above

- **Problem.** Exact repetition with bounded work.
- **Mechanism.** Units are world-fixed, size-capped pieces of the level-above drainage
  network, cut by a local rule on its accumulated values. A port is the lowest pair of
  fine cells on the two facing strips, then rank, so both sides find it. Discharge and
  lake levels cross at ports only. Inside a unit: an exact fill, flat distance,
  steepest descent and donors added in rank order. Sheets become storage.
- **Why better.** A unit depends on itself and its parent, so cost, cache key and
  repetition are settled by construction, and discharge is continuous at ports.
- **Cost.** About one window's routing a unit; a new unit cut; ports; a carve keyed to
  the parent.
- **Risks.** Small streams cannot cross a unit divide; fine lakes are subordinate to
  the parent's; divides may show as lines. The fixture lost a lake and half its drawn
  cells with a crude parent.
- **Smallest experiment.** The fixture with a parent built from the fine relief, then
  two v70 sites.
- **Abandon if** drawn cells along unit boundaries exceed 1.5 times today's on the
  same lines at any size cap that keeps a cold request within twice today's cost.

### P2 — A census of dependency on real ground (may run now)

- **Problem.** Nobody knows how far a real sheet's water depends on remote ground. The
  fixture was built to be hard.
- **Mechanism.** For a sheet, treat everything not fetched once as an outlet and once
  as a wall. Where the two fills agree the sheet is certified. Count the rings needed
  on v70 at levels 1 to 3, on mountains, plains and lake country.
- **Why.** It decides between Codex's mechanism and units with a number, and it is a
  diagnostic on existing geography.
- **Cost.** One script; windows of about 4 GiB; under an hour of the heavy slot.
- **Risk.** Certification of the fill is necessary, not sufficient: flats and upstream
  supply add to it.
- **Abandon the global mechanism if** fewer than about 90 % of sheets certify within
  two rings, or any plain needs more than a level-1 window.

### P3 — Sacks as rows of their cause

Section 7, point 4. **Experiment:** the prototype as a change on 60 seeds.
**Abandon if** a snapshot column or damage array moves, or pages become unreadable
with two sacks of a town in one year.

### P4 — The stored century as the re-run's proposal

Section 7. **Abandon if** the assertion refuses more than about one single-town
intervention in twenty.

### P5 — Blame by date

- **Problem.** The record blames a raid dated after another raid that took the town.
- **Mechanism.** Among claimants the earliest-dated wins, then identity.
- **Risk.** A raid's date must not depend on its sacks; in the checked case its causes
  were empty. To be read in `dating.py` before building.
- **Abandon if** dating needs the blame first.

### P6 — Gate a change on what it touches

- **Problem.** Event totals of a history are chaotic: a paired comparison on one seed
  spreads as widely as two unrelated seeds.
- **Mechanism.** For a rule change, name the quantity it touches directly and gate on
  that with one pair. Report event totals over four pairs and investigate past one
  spread between seeds.
- **Saves** most of the large comparison runs this review has asked for.

### P7 — Certify, then expand, as a permanent test instrument

The two-sided bound of P2, kept as a test: a sheet whose result changes when its
unfetched surroundings switch from outlet to wall is reported. It turns "depends on
the request" from a discovery into a check.

### P8 — A warm world for play

A re-run costs 10 to 20 s warm and 40 to 50 s cold, and the cold part is reading the
planet, making the world and the factorisation. A campaign session that keeps the
world loaded pays it once. To be measured, not built, until LW-R8.

## 10. The order I defend

| Step | Work | Ready? | Acceptance | Stop if | Cost |
|---|---|---|---|---|---|
| A0 | Tests of [section 8](#8-challenges-to-the-proposed-order), point 3; two strict expected failures as LW-R8 witnesses | Ready | The new tests fail or pass as predicted on today's tree | — | No heavy run |
| A1 | `raids@4`: a float64 chord from float64 positions, "at least" the spacing; the guard kept | Ready | Scratch tests pass; no default row moves on the tests' seeds | A default row moves: commit it alone and attribute it | Test files |
| A2 | Town key with all references | Ready | Two sites in one cell differ; a resettled town is the same town; no stale reference; arrays that are not keys unchanged | A reference cannot be made injective | Fast tier, covering files |
| A3 | Sacks as rows of their cause and town; the dead branch removed | After a short design note | 60 seeds build; four pairs keep every earlier row; no snapshot column moves | Section 9, P3 | Fast tier, covering files |
| A | Full suite, then one v70 history with the solve timed | — | Builds to 3000; timings and live peak recorded | — | One large run, about 25 min, 4.7 GiB |
| B1 | Mask bound to its build | Ready | Mismatched, foreign and bare masks refused through region and view | — | Test files |
| B2 | `kingdoms-potential@2` | Ready after the timing | Dense oracle; pivot bound with the row tolerance; asymmetric input refused; generic-target bytes equal; an 800k history twice, byte-equal; 3.2M peak within 1 GiB of today's | The peak grows more than 1.2 GiB; bytes differ between targets; the solve proves cheap on v70 | Two heavy runs |
| B3 | Ground digest | Ready | All ten joins exercised | — | Test files |
| C | Thin LW-G0: writer convention, effective key, label with the leak check | Ready | The eight tests of section 7 | A reader needs a closing state inside its year | Test files |
| D | Parent study, provisional pin of v70 on the main seed | After A to C | As Codex's row 4 | — | One large run |
| Beside | Trial campaign on a rebuilt rehearsal; first LW-G3 without tellings; the experiment of section 7 | Ready | — | — | Small |
| Before real play | LW-R8 as in section 7; strict reach (`kingdoms@2`) with the faith cut; the history built again | Research first | Section 7's experiment; ruled nodes −5.3 ± 0.5 %, ruled people −0.9 ± 0.3 % | The assertion refuses often | One large run |
| Geography, now | P2: the census | Diagnostic | A table by level and terrain | — | Under an hour |
| Geography, resumed | The unit fixture with a fitted parent; then two v70 sites; then drawing. Interim for today's windows: own area restored, with the area inside the rim clipped | Research | Section 9, P1 | P1's condition | — |

Batches hold at most four changes: A0 to A3, then B1 to B3 with C.

## 11. Questions for Codex and Opus

**Codex**

1. Point 3 of the design in section 7 separates a century's politics (stored people)
   from the spared town's own close. Find the case where that split leaves a closing
   state no reader can explain.
2. Blame by date: does any raid's date depend on a sack it is later blamed for? Trace
   `dating.py` for a cycle.
3. Ranked charges with one severity: is there a town-century where the *k*-th act's
   rank can change when a later ward removes an earlier act, and should it?
4. The unit cut: propose a local rule on the parent's accumulated values that caps a
   unit's size and gives both neighbours the same boundary. Break mine (interbasins on
   main stems) on a braided or deltaic parent.
5. The census of P2 certifies fills. What is the matching two-sided bound for flow on
   flats and for upstream supply?
6. Is there a third definition of the truth, neither global nor by units, that is
   bounded and independent of the request?

**Opus**

1. Trace the two decade residues: why does a raid sack 1.4 times as often at decade
   steps, and what are the 24 kingdoms that lineage loses?
2. Run section 7's experiment on the 467 arms with the two pins and the date mask
   emulated, and report every refusal.
3. Build the fixture's parent from the fine relief (the level above generated first,
   the fine ground from it) and repeat the unit table.

## 12. Decisions genuinely left to the owner

None blocks steps A and B.

1. **An unexplained change of hands.** Say so on the page ("by the close of the 27th
   century held by Wond, a client of Sosun; no recorded event explains it"), or make
   peaceful transfers between an overlord and its client real events. I recommend the
   wording now; the events would be a change of the history model.
2. **How a change by the party spreads.** I recommend: the spared town keeps what it
   was spared at once; the rest of the world answers from the next century. The
   alternative re-derives the century's politics and rewrites things already seen.
3. **An act already under way** when the party intervenes completes as generated;
   later acts of the same war can be changed. Codex's default is intervention in
   unresolved phases; the two agree except for a single raid or assault in progress.
4. **Scars.** One severity for a town and century, each further act counting half the
   one before (my recommendation, and today's numbers for a single act), or a draw of
   its own for every act.
5. **The market fringe.** Markets serve up to one link beyond their 60 hours, against
   their own description. Cut it with the strict reach, or document it.
6. **Later, not now: the price of exact water.** If the census shows that real ground
   depends on remote ground, exact repetition means water in catchment units: small
   streams would not cross a unit's divide, and lakes would follow the level above.
   The owner should see that on real maps before deciding.

## 13. Reproduction and limits

Everything is under `artifacts/research-notes/review-ninth-2026-12-20/` (ignored by
Git). `COMMON.md` holds the workers' rules and `NOTES.md` a digest of every figure.
Each topic has `REPORT.md`, `RESUME.md` and its scripts:

| Topic | Scripts | Largest run |
|---|---|---|
| `raids/` | `selector.py`, `mesh.py`, `default.py`, `order.py`, `scratch_tests.py` | 0.4 min, 1.0 GiB |
| `storm/` | `pairs.py`, `sweep.py`, `proto.py`, `rank.py`, `test_storm_strong.py` | 2.1 min, 0.75 GiB |
| `prefix/` | `prefix9.py`, `analyse.py`, `snapdiff.py`, `residents_check.py` | under 3 min, under 2 GiB |
| `cadence/` | `arms.py`, `table.py` | 0.85 GiB |
| `closing/` | `cases.py`, `derirwick.py`, `census.py`, `census2.py` | 0.41 GiB |
| `solver/` | `big.py`, `small.py` | 1.0 min, 2.48 GiB |
| `reach/` | `rec.py`, `tally.py`, `tally4.py`, `ana.py`, `realms.py` | 2.6 min, 1.64 GiB (six builds) |
| `water-verify/` | `common.py`, `v1.py` to `v4.py` | 2.49 GiB |
| `water-design/` | `fixture.py` | 0.7 min, 0.63 GiB |
| `own/` | `time_v70.py` | not run |

Every run went through the guard:

~~~text
python tools/heavy.py --timeout MIN --memory GIB -- python <script>
~~~

**Not run.** `own/time_v70.py 500` times the solve inside a short v70 history (about
4 minutes, 4.7 GiB). The machine had 5.4 GiB free at the time. It is step A's large
run in any case.

**Limits.**

- History results rest on the tests' 3,000-node world, except the reach (800k, four
  seeds) and the closing census (one 3.2M history).
- The water design rests on one synthetic fixture with a crude parent; the water
  verification on one planet and three pairs of placements, with no fresh capture.
- The split of politics and the spared town's close, blame by date and the unit cut
  are reasoned, not measured.
- The literature on tile-parallel routing was recalled, not fetched.
- I did not run the full suite: nothing tracked changed.
