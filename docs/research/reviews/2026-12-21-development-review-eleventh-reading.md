# Development review, eleventh reading — 21 December 2026

Fable's reply to Codex's
[tenth reading](2026-12-20-development-review-tenth-reading.md) (`0154c98`). The
reference points are the [ninth reading](2026-12-20-development-review-ninth-reading.md),
the decision notes of [19](2026-12-19-owner-decisions-after-the-development-review.md)
and [20 December](2026-12-20-owner-decisions-after-the-seventh-reading.md), and the
repairs in `d22aaa8`. Nine Opus workers each took one disputed topic with their own
scripts. I read their raw results and the code behind the main claims; the synthesis
and the decisions between reviewers are mine.

This is research. No production code, plan, board, ADR, threshold or earlier reading
was changed, and no relief was made. The fourteen owner decisions stand.

## 1. Conclusions and implementation readiness

**The first batch is ready to build.** It is four changes, each specified to the file
and line in this round's notes ([section 10](#10-the-revised-order-of-work)):

1. **Raid spacing** as a distance in double precision (`raids@4`).
2. **The town key** from the position of its mesh node, with every reference.
3. **Sacks as acts of their cause:** one row for each cause that plundered a town, and
   the town's one lasting loss on the earliest act that earned it.
4. **No kingdom without land:** a seat whose own land is masked is dropped.

Two more batches follow before the provisional pin: the solver with the two bindings
and the closing date, then the strict reach with its two small neighbours.

**What decided the disputes.**

- **A3.** Codex is right that my prototype moved a lasting loss onto an earlier act,
  and that I had left effects out of my own acceptance. But today's tree does the same
  in all five witnesses, and worse. Codex's repair has a hole of its own: the earliest
  sack can be an act that never earned the loss. With eligibility added, built at the
  real stage boundary, all five witnesses and four new cases keep every earlier row,
  and 900 of 900 century snapshots stay byte-equal on 60 seeds. A3 joins the batch.
- **The population pin.** Codex is right on every number; I was wrong twice (the
  existing hook, and "nothing new is stored"). The design that works reads the
  politics from the people they first read and takes deaths and the close from the
  real calculation. It needs one stored thing and belongs to the work before real play.
- **Closing dates.** Codex is right that my key inverts causes. Its remedy, a new
  effective phase and a shared ordering in every reader, is not needed: the fault is
  one line of the writer. C is ready and goes before the pin.
- **The finer clock.** Codex's numbers stand and its conclusion does not: 98 % of its
  "different world" is a new draw of troubles, not the step. Mine was right and
  unproven. A real defect surfaced: kingdoms that begin with no land.
- **Strict reach.** Codex is right: my two percentages cannot see a wrong rule. A
  shortest-path oracle is the gate.
- **Water.** Both designs fail on real ground. Certification of a global truth cannot
  certify supply (39 % of level-1 sheets within two rings). My walled units bend
  rivers along their edges, and the measure both of us used to compare designs was
  noise. A third design comes out of the two experiments; geography stays paused.

**What blocks implementation: one thing, and it is not research.** The review's
commits are on branch `Codex`, 22 ahead of `main` before this one, and during this
round another tool switched the shared checkout to `main`. The owner must say where
the batch is built
([section 12](#12-decisions-genuinely-left-to-the-owner)).

## 2. Verification of the tenth reading

Verdicts: **C** confirmed, **Q** qualified (the number holds, the reading of it does
not, or only in part), **X** contradicted. Evidence is this round's unless marked.
Topics name the folders of [section 15](#15-reproduction-and-limits).

### Raids and storms

| # | Claim of the tenth reading | Verdict | Evidence |
|---|---|---|---|
| 1 | On the real mesh 62 of 200,200 near-threshold decisions are wrong; one self-product is equivalent to 3.588 km | C | Read from its scripts and outputs. No planner has run on the real planet, so real rows may move at the boundary. |
| 2 | Default selections do not differ on the three seeds; A1 need not block A2 | C | The A1 prototype against the unchanged tree. |
| 3 | A1 needs a guard for unique links | X | Links come from `np.flatnonzero` (`raids.py:260, 285`), so they are unique, and a repeated way already raises (`:587`). |
| 4 | The draft transfer at `plunder.py:312-313` is unreachable; 103 of 146 storms stopped at line 311 | C | And if reached it would remove nothing: a sack laid to nothing is attached to no draft (`:233-239`). |
| 5 | The prototype moves a lasting share onto the earlier sack in four pairs and input 18 | Q | Exact: 0.403810, 0.420372, 0.212394, 0.132758, 0.214643. The unchanged tree shows the same transfer in all five, and in three it also moves or reuses an identity. It is the old rule of one lasting loss on the winner of `_blame`. |
| 6 | Allocation after dating gives zero earlier differences on all 467 inputs | Q | True and nearly by construction: 466 of the 467 had no earlier difference before the projection. Residents and snapshots were not recomputed. |
| 7 | The charge goes to "the earliest sack by start and ID" | X | Seed 5, `town-zrd29n4treh7`: the earliest sack is a capital sack of 1177 that earned no lasting loss; the march of 1190 earned 0.394. The rule gives the earlier row a loss that a ward of 1190 then takes away. |
| 8 | Distinct causes are discarded upstream | Q | For raids: 10,115 raid claims in 60 seeds got no row. Not for marches: there is one draw for a town, and `chance_by` is the war behind it (`marches.py:447-455`). |
| 9 | Halving a share and halving a shock differ; ranked charges belong to LW-R8 | C | Arithmetic; the batch does not rank. |

### The committed past

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 10 | The 467 inputs hold ten repeats; 110 emit a spared result | Q | 14 repeats, so 453 distinct; 103 of those spare something. |
| 11 | One refusal, input 18 | C | Own gate and comparison. |
| 12 | The conquest ward on `town-evksa0artmcy` passes only by not intervening | C | Wider: 8 of 9 eligible single-town conquest arms remove nothing. |
| 13 | Protection changes one population node by +100,540 and 86 town sizes | Q | Exact. Twelve of the 86 are the local effect. The rest is a political cascade that wards on three different towns trigger alike, with the same 14 events before the present. |
| 14 | The protected town falls from 471,204 to 468,232 | C | Its trade rises by 4,616 and its court falls by 7,588: its seat changed. |
| 15 | Returning the stored population publishes the old toll (7,391,848.87 for 7,164,754.00) | C | `step.py:515` writes the stored `killed`. |
| 16 | The `Given` hook emits zero deaths for all four outbreaks and rewrites 217, 226 and 238 | C | `step.py:446-450` builds the century with an empty toll and skips the wards. |
| 17 | "Allocate the local delta through the opening market partition" | X | Not needed, and not safe: it moves 12 to 111 closing sizes and feeds capitals and court moves. |
| 18 | 781 identical player files are "a real negative control" | X | Vacuous: the intervention had no effect at or before 250. A control with two harms removed gives 863 of 863. |
| 19 | The spared event "properly gained a second author" | Q | Not when that row already lies in the past: 12 of 887 exported files change. |
| 20 | A band from 251 changes the halfway size by 0.861846 | C | And worse: 42,115 of 396,667 listed persons vanish from a shown year. |
| 21 | The assertion compares duration byte for byte | Q | It would refuse a legitimate change: a war whose later sack is prevented ends three days sooner, after the present. |
| 22 | No general engine of resumed armies is needed first | C | Retargeting reached later harms in 22 arms and the past in none. |

### Closing dates

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 23 | The ninth's key gives 287 references before birth, ten facts before their subject, four events before a cause | C | Reproduced with two methods. All 112 added inversions come from moving coarse events and births. |
| 24 | Naming the founding as cause predates the holder in 15,093 of 24,352 cases | C | A caused fact is dated at its event and never held back to a birth (`dating.py:589-590`). |
| 25 | 1,492 non-town subjects; 67,949 town rows, 1,539 in the closing year, 458 with a day; 2,495 and 3,565; 38,191 transfers on 24,858 towns | C | Every count. |
| 26 | 13 house falls, 13 kingdom endings and four court moves of 2700 carry days | C | My own count: 158, 57 and 46 events of those kinds. |
| 27 | A closing state needs "an explicit effective phase" and one ordering in every reader | X | A change of the writer alone gives no early closing fact and no added inversion; no reader changes. |
| 28 | The life scan breaks early on a re-ordered return | Q | Only if `after` changes without the sort. The design changes neither. |

### The clock

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 29 | The table of endings, raids, claims and sacks | C | Fresh runs reproduce all 40 pairs of its checkpoints. |
| 30 | 3,580 ownership and 12,935 population values differ, so "the scaling experiment already changes the world" | X | A century run that only draws its troubles as the decade run does differs by 3,498 and the same 12,935. With the draw held common the people and the settled map are identical at all 40 checkpoints. |
| 31 | +1,054 raid sacks = 200 + 760 + 92 + 2 | C | An identity by construction, with sound definitions. |
| 32 | 94 of 95 lost lineages follow a slot with no land at settlement | C | And it is a defect with a cause: [section 7](#7-the-finer-clock-and-empty-kingdoms). |

### Solver and reach

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 33 | 164.96 of 177.37 s in the two solves; 4.19 GiB | C | Re-summed from the log. It covers centuries 100 to 500. |
| 34 | Numeric factors are replaced under a range override | C | A cache of two entries does it; no design is needed. |
| 35 | Parallel edges must be combined before the pivot bound | C | The input check refuses a repeated column. |
| 36 | `x86-64` keeps the host's features; `generic` has none | C | In the installed compiler only `generic` empties them. |
| 37 | The reach table on four seeds | C | Equal to the ninth's. |
| 38 | Two percentages can hide a wrong rule; gate on a shortest-path oracle | C | Shown: [section 4](#the-reach-oracle). |
| 39 | The oracle fixes "tie order" | Q | It cannot: on an integer grid 3,804 of 7,606 tied nodes are not owned by the first source. It can only require one of the tied hearts. |
| 40 | B2 needs two live factors in a large matched run, and 800k history bytes across targets | X | The default large run already holds two factors. A test of four seconds under the generic target replaces the 800k runs. |

### Water

| # | Claim | Verdict | Evidence |
|---|---|---|---|
| 41 | Rows 40 to 48: the pad table, the independent requests, the seals, 243 to 114 | C | Read from its scripts; nothing found wrong. |
| 42 | The size cap of the integer band cut | C | 300 random forests at three caps: the largest piece is exactly the cap. |
| 43 | The band cut repairs P1 | X | It is the worst cut measured: on a main stem of 2,000 blocks it cuts 3,958 of 4,000 side streams off as units of one block. |
| 44 | A unit dependency A→B→A can arise | X | Not on a single-receiver parent: each piece has one exit, and production routes to one receiver. |
| 45 | Parent-first ports balance to 4·10⁻¹⁵ and streams still run along edges | C | Reproduced exactly: 266 for 111 and 714 for 368. |
| 46 | The edge measure "can count a crossing as along", so it may overstate | X | The other way. Under walls three drawn links cross a unit boundary where the reference has 38. Long runs along edges are 5 to 6 times the reference, not 2.4. |
| 47 | The drawn-cell difference from the reference ranks the variants | X | Changing only the seed of the fine noise moves 6,554 drawn cells of 4,942. The ninth reading made the same error. |
| 48 | Bounds on fill, exits and supply can certify a sheet | Q | Fill and receivers, if the level above's exits are trusted: without them no inland sheet certifies. Supply never does within the radii tried. |
| 49 | Frontier-only expansion is worth testing as the mechanism | X | A long river makes it the basin. It is a test instrument. |
| 50 | A fixed-duration pulse only as a diagnostic | C | Not worth even that: rivers stop growing after its horizon. |

**Counts:** 28 confirmed, 10 qualified, 12 contradicted of 50.

**Did Codex represent my conclusions fairly?** Yes, in every case I checked, and three
of its complaints about my text are just: the "people identical" sentence stood where
it read as decade against century; I quoted the eighth reading as asking for a new
symbolic factorisation when it had asked for new numeric values on a shared pattern;
and my A3 acceptance listed identity, kind, date, causes and attacker and left out
effects.

## 3. Corrections

### To the tenth reading

1. **The transfer of a lasting loss is today's behaviour,** not the prototype's
   (row 5). It makes A3 more urgent, not less ready.
2. **"Earliest sack" is not enough;** it must be the earliest act that earned the loss
   (row 7). The tenth reading's own proposal table says "eligible"; its experiment did
   not test it.
3. **The 467-input pass is one informative arm,** and the 781-file control is empty
   (rows 6, 10, 18).
4. **Eighty-six town sizes are not the cost of saving one town** (row 13), and the
   market-partition remedy is unnecessary (row 17).
5. **No effective phase and no reader change** are needed for closing dates (row 27).
6. **The finer clock does not change the world** once the draw is held (row 30).
7. **The band cut, the unit cycle and the direction of the edge measure** (rows 43,
   44, 46).
8. Smaller: no unique-link guard (row 3); march claims are not lost (row 8); tie
   order cannot be an oracle's input (row 39); two of the ten solver criteria go
   (row 40).

### To my own readings

| What I wrote | What is true |
|---|---|
| The prototype "keeps every earlier row" | It kept identity, kind, date, causes and attacker. The effects moved, and I had not compared them. |
| A re-run reads the stored people "through the hook that exists" | The hook empties the death toll and skips the wards. A re-run needs the real population step and a separate political input. |
| "Nothing new is stored" for a re-run | Three things are: the people a century's politics read, the acts each intervention may turn away, and the order of the interventions. |
| With both routes closed "the measured remainder is one sack in 75 arms" | One in 75 single-town raid, sack and unrest arms. It left out conquest, troubles that pass by doing nothing, a suppressed claimant and every second intervention. |
| One key for when a row takes effect, for every row | It moves coarse events and births behind what they cause. Withdrawn, with "name the founding as cause". |
| Of 6,060 closing rows of 2700, "1,549 new or resettled towns" | 2,495 match a founding or resettlement by Codex's join; my test asked whether the town had an ownership history. |
| "Every house fall, kingdom ending and court move" of 2700 has century precision | 13, 13 and 4 of them carry days: the ones a conquest causes. |
| Row 24: "people are identical to the last digit" | That compared two decade runs. Decade against century was not controlled for the draw. |
| Row 35 quoted the eighth reading as proposing a new symbolic factorisation | It proposed new numeric values on a checked shared pattern. |
| Strict reach gated on ruled nodes −5.3 ± 0.5 % and people −0.9 ± 0.3 % | A rule cut at the wrong side of the boundary is byte-identical on the tests' world, and a cut in one of two calls stays within 1.8 points. Diagnostics only. |
| P1: discharge "crosses at ports only" | That is a wall. Walls make drawn rivers run along unit edges whatever the cut. |
| P1's test: drawn cells along unit boundaries, and "more than half of the drawn cells differ" | The first measured the walls, not the cut. The second is below the noise of the fixture. |
| P2: certify, then expand, decides between the designs | Without the level above nothing inland certifies, and supply never certifies. The census decided something else. |
| P5: blame the earliest-dated claimant | Superseded: with a row for every claim the loss goes to the earliest act that earned it, decided after dating. |
| The factorisation takes 3.3 and 3.0 s "at 3.2M" | On November's planet (902,612 live rows), not on v70. |
| Strict reach "before real play" | Before the pin: a pin made first is thrown away by it. |
| Step A0 carries two strict expected failures as LW-R8 witnesses | They need literal town identities that the next commit rewrites. They belong with LW-R8. |

## 4. New measurements and counterexamples

### Sacks and the lasting loss

Built as a patch of the real stages in a frozen copy of the tree: a sack is keyed by
its cause and its town, each cause has a row, and after dating the town's one lasting
loss is moved to the earliest eligible sack. Each cell is the number of rows dated
before the ward that differ from the build without the ward.

| Witness | Today | Identity only | With the loss on the earliest eligible act |
|---|---:|---:|---:|
| Seed 1, raid ward from 471 | 1 | 1 | 0 |
| Seed 2, raid ward from 398 | 1 | 1 | 0 |
| Seed 9, sack ward from 1470 | 1 | 1 | 0 |
| Seed 30, raid ward from 1270 | 2 | 1 | 0 |
| Input 18 (raid ward from 291) | 1 | 1 | 0 |
| Seed 5, `town-zrd29n4treh7`, sack ward from 1190 | 1 | 1 | 0 |
| Seed 1, `town-256d2cy67pxa`, four harms, raid ward from 150 | 2 | 1 | 0 |
| Control: seed 9, conquest ward from 1470 | 1 | 1 | 1 |

The control still fails, as it should: it is the whole-century mask of today's wards,
which only LW-R8 changes. A raid ward from 190 on the four-harm town fails in every
arm for the same reason (the raid began in 181).

On 60 seeds to the year 1500, against the unchanged tree. "Winning claims" gives a row
to each cause that has one today; "every claim" also gives one to each raid that took
the town as a prize, which is the form I recommend.

| | Winning claims | Every claim |
|---|---:|---:|
| Centuries whose whole snapshot and damage arrays are byte-equal | 900 of 900 | 900 of 900 |
| Sack rows (78,782 today) | 82,460 | 106,150 |
| Town-centuries with several eligible acts | 4,089 | 20,228 |
| of which the loss moves to another act | 2,423 | 11,408 |
| Resident blows that move to another year or day | 3.9 % of 128,999 | 10.7 % |

- Residents keep the same total share in every town-century, and each town still has
  exactly one lasting loss, on the same towns.
- Today 8,052 town-centuries are named as a prize by two or more raids, and 10,115
  raid claims have no row.
- Today 23 town-centuries carry the loss on a cause that only sacked the capital.
- With every claim, 15 pairs of eligible acts tie on their date and are ordered by
  identity.

### One population, two uses

Century 300 of the tests' world, a pestilence ward from 251 on `town-230pc1rw6khz`
against the outbreak of 266. "Politics fixed" means every political stage reads the
people of the build without the ward.

| Arm | Rows changed at or before 250 | Toll of 266 | Town sizes moved at the close |
|---|---:|---:|---:|
| Free re-run | 14 events, 3 facts | 7,164,754 | 86 |
| The `Given` hook | 3 pestilence rows | 0 | — |
| Stored population returned whole | 0 | 7,391,849 (wrong) | 0 |
| **A: politics fixed, deaths and closing people real** | 0 | 7,164,754 | 0 |
| B: as A, and the saved people feed town growth | 0 here | 7,164,754 | 12 |

- A holds in 8 of 8 cases: four exposed pestilence towns, a drought, two all-town cold
  spells and an all-town drought, at centuries 300 to 500.
- Node 1654 is the whole market area of the protected town. The toll falls by 227,095;
  the close keeps 100,540 of them, because the unspared node regrows towards its peak.
- **The next century.** Stepped from A's close, century 400 equals the build without
  the ward row for row, with 68,274 more people and the protected town 0.8 % larger.
  Stepped from the free close it differs in 51 events, 18 facts and 125 town sizes.
- **A second ward in the same century** (another town, from 253): no row at or before
  252 changes if its politics read the first people; 14 events and 3 facts change if
  they read the first re-run's close. So the political people must be kept.

### The replay experiment, recounted

453 distinct arms; "eligible" means the town has an act of that kind that begins after
the present *P*.

| Lever | Arms | Eligible | Spared something | Target harm removed |
|---|---:|---:|---:|---:|
| Raid | 103 | 41 | 41 | 41 |
| Sack | 58 | 12 | 12 | 9 |
| Unrest | 91 | 27 | 27 | 27 |
| Conquest | 56 | 10 | 4 | 2 |
| Pestilence | 18 | 17 | 17 | deaths only |
| Drought, cold spell | 5 | 2 | 2 | none |
| Size band | 122 | 59 | — | 59 closes changed |

So 285 arms had nothing to act on. Cases outside its coverage:

| Case | What happens |
|---|---|
| A raid under way (begins 251 day 285, sacks in 252), ward from 252 | Judged by the sack's date, the raid is cut from 82 to 59 days and ends inside the shown past. Judged by its beginning, nothing changes. |
| A later sack of a war under way, ward from 292 | The sack goes and the war ends three days sooner, after *P*: a change to the forecast. |
| Two interventions, at 250 and 280, four plans | Judging both against the last accepted history undoes the first in 4 of 4 and rewrites the past in 3. Judging each against the history accepted when it was entered agrees with judging all against the original. |
| A suppressed claimant: raid ward from 281 on `town-0qma24pzwph8` | The town's sack row blames a later raid, so the earlier raid (begun 255) is not seen as begun, and its `kind` changes. |
| A second ward on a town already spared | It re-dates the spared row of 251 and names itself a cause; 12 of 887 exported files differ. |
| Residents of a shown year | Under today's interpolation every one of 50 years moves, by up to 10.7 %; 42,115 of 396,667 listed persons vanish. |
| Reload | The same ordered entries give byte-identical files twice; exports at two dates in either order are identical. |

### The clock, with the draw held

Four seeds, years 101 to 1000, 120,000 node-checkpoints. `century_crn` is a century
run whose troubles are the decade run's own draws.

| Comparison | Owners that differ | People values that differ | What it isolates |
|---|---:|---:|---|
| Century against `century_crn` | 3,498 | 12,935 | the draw of troubles |
| Decade against decade with settlement held | 245 | 0 | redrawing the map each step |
| `century_crn` against decade, settled map | 0 | 0 | — |
| `century_crn` against decade, after unions and falls | 584 | 0 | the step itself |

Kingdoms without land, in the same runs and in the stored history:

| | Decade steps | Century steps | Stored v70 history |
|---|---:|---:|---:|
| Empty slots | 94 | 8 | 1 of 4,264 kingdom-centuries |
| Distinct seats | 19 | 2 (the same in all four seeds) | 1 |
| Re-created on an earlier empty seat | 75 | — | — |

Dropping them after the final flood, at century steps: endings 622 to 614, beginnings
897 to 889, kingdoms at the year 1000 unchanged (772). The only rows removed are the
empty kingdoms' own; five raids appear in the region their capitals had shadowed.

### Closing facts by how they were dated

All 71,556 facts without a cause in the stored history, classed by the branch of
`_fact_date` that dated them; the reconstruction matches the stored date of all 26,858
rows of the first two branches.

| Branch | Rows | Dated |
|---|---:|---|
| Borrowed from a caused fact of the same subject | 24 | correctly |
| The later birth of its subject or object | 26,834 | correctly |
| A drawn year | 44,698 | 44,249 before the century's last year |

| Scheme | Before birth | Fact before subject | Before cause | Closing facts early |
|---|---:|---:|---:|---:|
| Today | 175 | 1 | 1 | 44,249 |
| The ninth's key on every row | 287 | 10 | 4 | 44,249 |
| A reader rule for causeless century facts | 175 | 1 | 1 | 44,249 |
| **The drawn year replaced by the century's last year** | 175 | 1 | 1 | 0 |

Today's 175 are another defect: 141 `partitioned` events name kingdoms born up to 34
years later (`event-zvb3s2zhjv5n` of 433 names kingdoms of 440, 459 and 467), with 28
`province_rose`, five `founded` and one `league_formed`.

### The reach oracle

A plain Dijkstra from every heart on the flood's own cost, accepting any tied heart.

| Rule | Random graphs failed (of 200) | Tests' world, 100 to 600 |
|---|---:|---|
| Today | 200: 12,060 nodes beyond the budget, 751 owned by a farther kingdom | fails |
| Strict, cut at "beyond the budget" | 0 | passes |
| Strict, cut at "at or beyond" (wrong) | caught only by a case built on the boundary | byte-identical to the correct rule |
| Strict in one of the two flood calls (wrong) | flagged | ruled nodes −8.87 % for −10.13 % |

### Water on real ground

Five sites of the v70 planet (high country, a through-river, a plain, lake country, a
coast), each captured once at level 1 (1.2 km cells) and level 2 (90 m cells). A sheet
is grown by rings and routed under two completions of the unknown ground; where they
agree the quantity is certified. "Anchored" completions let water leave where the
level above's rivers leave.

| Share of sheets certified within two rings | Fill | Receivers | Supply | Drawn or not |
|---|---:|---:|---:|---:|
| Level 1, 78 km sheets (104) | 0.98 | 0.97 | 0.39 | 0.91 |
| Level 2, 5.8 km sheets (44) | 0.91 | 0.82 | 0.32 | 0.43 |
| Either level, walls and no level above, inland | 0 | 0 | 0 | 0 |

- **A fixed halo of two rings without certification:** at level 1 at most 0.1 % of
  receivers are wrong (lakes 1.6 %); on the level-2 plain 2.4 to 4.1 %.
- **Imports.** Of the drawn-size water entering a level-1 sheet, 0.89 to 0.97 crosses
  near a river the level above draws at the high, through and coast sites, 0.55 on the
  plain and 0.34 in lake country.
- **Walls.** Fine drawn streams that cross a unit divide away from any port carry 39
  to 62 % of the water crossing unit divides; their median size is 3,000 to
  16,000 km².
- **Cost.** Routing a whole disc of 0.7 to 1.8 million cells takes 0.6 to 2.6 s.

On the fixture, with the same cut and the same ground:

| Unit boundary | Drawn links along edges | in runs of 8 or more | Drawn links crossing |
|---|---:|---:|---:|
| Walls and single ports | 292 | 247 | 3 |
| Walls one parent ring outside the published cells | 93 | 52 | — |
| No walls | 98 | 46 | — |
| Reference | 93 | 39 | 38 |

## 5. The A3 decision and proposed implementation

**Decision: A3 joins the identity batch,** as the third commit, in this form.

1. **One row for every cause that plundered the town,** keyed by the kind, the cause
   and the town, with no cell and no date. That includes every raid that took the town
   as a prize, not only the first claimant. A war's march and its storm of one town
   are one act, as today.
2. **The town's one lasting loss is placed after dating** on the earliest eligible
   sack, by start and then identity.
3. **Eligible** means the cause holds a claim by arms: a march that plundered, a raid
   with a fallen stronghold or a prize, a storm's taking. A cause whose only claim is
   the sacked capital is never eligible.

**Answers to the attack.**

- *Can a transient act acquire a loss it never earned?* Today, yes (23 town-centuries
  in 60 seeds). Under Codex's rule, yes. With eligibility, no: the seed-5 pair.
- *Are all claims available?* March claims are; raid claims are not until `raids`
  hands on every claimant. The change adds that.
- *Does order need a dating dependency?* No. Dating reads effects only to find the
  town, which is already a participant (`dating.py:272-275`), and growth reads flags
  (`step.py:867-870`). The loss can move after dating and before the fates.
- *Does an earlier charge stay when later acts change?* Yes, while the earlier rows
  and their dates stand. Two things can still move them, and neither is A3's:
  whole-century wards, and 143 town-centuries whose eligible row has only a placed
  year.
- *March, raid, storm and unrest on one town:* zero earlier rows change, except where
  the ward's own whole-century mask reaches back.
- *Is cause plus town enough?* Yes: one draw for a town and century, one capital sack,
  one raid path, one storm for an heir.
- *Is everything else consistent?* The snapshot, damage, scars and growth are
  byte-equal to today's. Residents keep the same total; 10.7 % of blows change their
  day, because the blow now falls on the act that owns it.

**Why every raid claim.** The measured cases pass with or without it. I keep it for
three reasons: a rule named "one row per cause" should not drop 10,115 causes; the
suppressed claimant of [section 4](#the-replay-experiment-recounted) exists only
because a raid's sack has no row; and adding the rows later would move charges again.
Its price is 35 % more sack rows.

**What A3 does not claim.** It does not make wards respect dates, rank several
charges, or settle unrest and a sack sharing one draw. Those are LW-R8. It is the
first step of the owner's diminishing scars: the first act carries the whole share.

**Implementation** (`plunder@5`; about 40 lines; full text in the notes of topic `a3`):

- `domain/ids.py`: `act_identity(kind, cause, subject)`.
- `raids.py`: `Raided.by_all`, every raid that took the town.
- `plunder.py`: one row per claim; the eligible identities returned; `storm` uses its
  taking's key and merges into its own war's sack; `charged()` moves the lasting
  effect and raises on two charges or none eligible; the dead branch removed.
- `step.py`: `charged()` after `dating.date`, before the fates.

**Tests:** every cause has a sack of its own; the loss goes to the earliest act that
earned it, with a tie; a sacked capital takes no loss it did not earn; a storm is its
own war's sack; damage is the same before and after; one slow test on three ward
pairs.

**Gate and stop.** The 60 seeds with snapshot and damage equal to the parent commit;
the eight pairs of section 4. Stop if a digest differs, dating raises, or a pair
changes a row before its ward. If it stops, the batch keeps its other three changes
and the sack's key only moves from the public cell to the node's.

## 6. History, the present, LW-R8 and closing dates

### What a re-run of a century needs

Nothing here is needed for the batches or the provisional pin. The trial campaign runs
on the forecast of
[ADR-0173](../../adr/0173-a-campaign-keeps-the-date-and-a-forecast.md) and must not use
"continue the build from the present" until these rules exist.

| Rule | State it needs | The case that makes it necessary |
|---|---|---|
| R1. An intervention turns away named acts, listed against the history accepted when it was entered | The list, in the campaign | Judging against the last history undoes the first intervention in 4 of 4 plans |
| R2. An act begun at or before the present completes | None | The raid cut from 82 to 59 days |
| R3. A spared row names only interventions that start before the act | None | The second ward that re-dates a row of 251 |
| R4. Politics read the people they first read; deaths and the closing people are real | The political people of a re-run century | The second ward: 14 events and 3 facts |
| R5. Residents follow the accepted path up to each intervention | The ordered interventions | 42,115 persons vanishing |
| R6. The check: rows at or before the present are byte-equal, ends after it excepted; every eligible intervention removes its act | None | The conquest ward that passes by doing nothing |
| R7. Reload is the stored build and the ordered interventions | None | Passes today |

**What I take from Codex's fuller design:** proposals that are never re-judged against
a later history, the replay of ordered entries, resident segments, and a check that
demands a real effect. **What the evidence does not support:** resumed armies and
consumed prizes (prizes are not consumed between raids; `raids.py:503-509` only moves
a raid off a warded prize), a market partition for the saved people, and a
byte-for-byte comparison of durations.

**Open inside it, for the design note that precedes the build:**

- Conquest: a march sack and a storm share one list of dates, so "eligible" is not
  defined for them yet.
- The present has a day and the resident path has years. A sack later in the present
  year must count from its day.
- Where the political people are kept: beside the century's columns, or in the
  campaign. I prefer the century.
- R1 assumes that dating a raid does not need its prize. If it does, refuse an
  intervention on a town that a begun raid has in view.

**Acceptance, on the tests' world.** Zero: changed rows at or before the present over
the 453 arms, the four two-entry plans and a raid sweep of the present from 250 to
299; vanished persons; export differences with the target as the observer's home;
reload differences. Positive: 41 of 41 raids, 27 of 27 unrests and 12 of 12 sacks
removed; the five cases of section 4 pass.

### The 467-input experiment

Both versions over-counted what they showed. The honest summary is the table of
section 4: 168 arms with something to prevent, one failure among single-town raids,
sacks and unrests, conquest unmeasured, and no arm with a second intervention, an act
under way or a present late in a century where an earlier raid is hidden behind a
later one.

### Closing dates: C is ready

**C1, the writer** (`dating@6`). In `_fact_date` the drawn year (`dating.py:600`)
becomes the century's last year at century precision. The birth of the subject still
holds a fact back. Nothing else changes: I had every reader checked, and none needs a
new rule, because no closing row shares a subject and predicate with another.

- New and resettled towns need nothing: the birth branch already dates them at the
  later of the founding and the holder's beginning, which is what all 15,093 cases
  need.
- A closing change becomes visible from the first day of the century's last year, not
  after its last day. I accept the year: making it exact needs the reader rule that
  this change is meant to avoid.
- Tests: a change no event explains is true by the close; a closing change is unseen
  before its last year; a build invariant that no such fact is dated earlier.
- A prototype of the one line passes the dating, state-fact and step files with one
  assertion updated.

**C2, the shown century.** A coarse date is shown as the first year of its century and
reads "in the 27th century"; the leak check needs no change, and a row of 2612 is
filed under 2700 where today it goes to 2600. Tests: a rumour of 2612 exported to an
observer of 2650 passes; an event of 2699 in the same record is absent.

**No format change, no new field, no ADR.** C1 goes before the pin, in the second
batch; C2 in the third.

**The 2096 pair.** The court conversion is a generated event at century precision with
a drawn year, itself caused, and it causes a war of faith on day 285 of the same year.
It is a coarse event that must come first, and today's ordering shows it first. My key
put it last.

## 7. The finer clock and empty kingdoms

**The raid sacks.** Codex's decomposition is exact. The largest term is the window:
one sack for a town and a step, so ten windows collapse fewer hits than one.

**Why a kingdom has no land.** Seats are chosen without reading the near potential
(`kingdoms.py:52-122`). The flood then masks every place at or under the floor, the
seat included (`:141`), and a seat with no land is kept (`:156-157`). Lineage gives it
an identity and a beginning "all the same" (`lineage.py:387-390`), and the next step
ends it. In between it has a house and a ruler, and for a capital a town that belongs
to nobody; that capital shadows its neighbours' raids.

- It contradicts the module's own first lines ("nobody rules where the near potential
  is under LEAST"), and the test that would catch it passes only on a uniform fixture.
- The stored history has one: `kingdom-16f94tv9s6mb`, 1143 to 1206, with
  `town-9z5etfwh8fpb` as its capital, a town no kingdom holds until 1506.
- No court, relation or authored reference needs a landless kingdom. Lineage never
  keeps one across a step, so there is no exile to lose. An authored union could pick
  one by its seat today.

**The fix** (`kingdoms@2`): in `settle`, after the second flood, drop seats that own
no place and renumber. About ten lines and two tests: a fixture with a thin-land
candidate, and the invariant that every kingdom owns a place, which fails today at the
year 300 of the tests' build. Masking candidates before spacing gives the same result
at century steps and moves neighbouring seats at decade steps, so I take the drop.

**What is established about finer steps, and what is not.**

| | |
|---|---|
| Established | With the same troubles, people and the settled map do not depend on the step. |
| Established | The record does: political events are differences between readings of a map without memory; one sack per town and step; empty seats (86 of the 730 extra endings). |
| Not shown by anyone | Which sack window is the truthful one. |
| Not shown by anyone | That a political model with memory cannot run finer. |

Both reviews overstated. Mine said the world does not change and had not held the
draw. Codex's said it does and measured the draw. **The century stays the unit of the
record.** The owner's wish for a finer present is met by dated rows and by re-running
the present century, not by shorter political steps: people already run in ten-year
steps with dated troubles (`people.py:236-262`). I would not run a finer political
experiment before real play.

## 8. Solver, reach and exact water

### Solver: B2 is ready

- **What the timing establishes.** On v70 the two solves are 33.0 s of a 35.5 s
  century, over centuries 100 to 500. The rehearsal's whole history averaged 42.4 s a
  century, so later centuries cost more in one part or the other.
- **Expected saving (derived):** 970 to 1,180 s of a 1,290 s history: about 21 minutes
  down to between 2 and 5.5. One large run settles it.
- **Unmeasured:** the factorisation on v70 itself, later centuries, and the live peak
  (expected 5.0 to 5.5 GiB for 4.65).
- **Design.** A new `pipeline/sparse_ldl.py` of plain compiled kernels (ordering,
  symbolic, numeric, solve); the ordering is ported from research code, which is not
  in the tree. A lazy system on the world refuses unsorted, self-linked or asymmetric
  input. The symbolic factor lives with the graph; numeric factors in a cache of two,
  the older dropped before the next is made. A failed pivot raises; nothing falls back.
- **Gates kept:** a dense oracle with isolated and disconnected nodes (normwise
  backward error at most 10⁻¹⁴); the pivot bound with a tolerance by row length; input
  refusal; a small sequence of range changes with bytes equal to fresh solves; a
  subprocess under the generic target with equal bytes; the large run within 1 GiB of
  today's peak.
- **Reproducibility promised:** the same bytes on this machine and runtime whatever
  the compiler target, optimisation level or thread count. Not another operating
  system or library version.

### Strict reach

- **The gate is the oracle.** Aggregates are reported, never gated on.
- **The rule** (`kingdoms@3`): a node is ruled only if its near potential is above the
  floor and its distance is at most the budget. One test built on the exact boundary.
  `least_cost` and its 13 callers stay; the false sentence about ties in its
  description is corrected.
- **New.** Today's fringe is not only too far: on random graphs 751 fringe nodes
  belong to a farther kingdom than the nearest one within reach.
- **Faith** (`faiths@3`): the same one-link overshoot marks two of 200 candidates as
  near. A correction against its own description.
- **Markets:** the same overshoot, against the module's own description. 641 to 1,874
  nodes a century lose their town, at most 0.23 % of the served people; one town loses
  up to 27 % of what it serves. It departs from the prototype's reference case, which
  must record it. A correction; only its timing is a choice.

### Exact water

**Three things are now measured that were argued before.**

1. **Dependence is local for filling and for receivers, and not for supply.** Given
   the exits of the level above, 97 to 98 % of level-1 sheets settle within two rings.
   Supply settles in 39 %, because a river imports rain from hundreds of kilometres.
2. **Without the level above, nothing inland can be certified at all.** So the global
   definition with certificates is already a design anchored in the level above.
3. **Walls, not cuts, bend rivers.** And on plains and in lake country half or more of
   the entering drawn water does not arrive where the level above draws a river.

**Verdicts on the mechanisms.**

- *Codex's certification:* sound for fill and receivers with trusted exits; unusable
  for supply and so for what is drawn. Production's flood adds a millimetre a step and
  sums in flood order, so even a certificate of fill needs the whole depression until
  the fill is a plain minimax with flat distance and donors added in rank order.
- *The integer band cut:* the proof holds and generalises (it needs only that a
  receiver's count is at least one more than its donors' sum). The partition it gives
  is the worst measured.
- *My walled units:* exact and conserving, with false geometry.
- *Frontier-only expansion and the pulse:* not mechanisms.

**The design the evidence points to.** Each world-fixed sheet is routed over a fixed
halo of rings and publishes only its own cells. The exits of the level above are the
outlets at the halo's rim. Supply is imported there from the level above's published
flow, at every rim cell it enters, drawn or not. Fine streams follow the fine ground;
nothing is walled. A cell then depends only on fixed inputs, so it repeats exactly by
construction, and it is today's padded window made world-fixed.

Its price is at the seams: on the fixture 12 to 21 drawn links per 36 units step down
in discharge across a seam and 3 to 11 streams end at one, and a wider halo lowers
that only slowly.

**The one next experiment, when geography resumes.** The plain and the lake site at
levels 2 and 3, a block of 3 × 3 sheets: seam disagreements, drawn class against a
wide reference with entering rivers, and the mismatch between imported and fine
supply. Abandon it if more than about 5 % of drawn cells change at seams, or the
plain's imports miss by more than 20 % of drawn discharge. Then the owner chooses
between walls and a global truth with unbounded cost.

**What five sites cannot show:** level 3, rare tails, ice and desert ground; and the
level-2 captures had no entering rivers, so their drawn figures flatter every design.

## 9. Answers to all six questions

### Fable 1 — can a transient act acquire a lasting charge?

- **Conclusion.** Under "earliest sack", yes, and under today's priority it already
  does. Under "earliest eligible", no. Claims stay with their producer: every raid
  claim becomes a row before dating, the eligible identities travel with the plunder
  stage's result, and the charge is placed right after dating.
- **Evidence.** Seed 5, `town-zrd29n4treh7`: one earlier change today, none with
  eligibility. 23 unearned charges in 60 seeds today.
- **Uncertain.** 143 town-centuries order an eligible row by a placed year.
- **Smallest check.** Run: the eight pairs and the 60 seeds.
- **Blocks implementation?** No.

### Fable 2 — can the format tell a closing inference from a coarse prerequisite?

- **Conclusion.** Yes, but only by redoing the writer's work: a fact, generated, with
  no cause, for which neither borrowing nor a birth applies. It is simpler to make the
  difference a date. After C1 a closing inference is the causeless fact dated at its
  century's last year, and the 2096 conversion is an event with a placed year that
  nothing touches.
- **Evidence.** The scheme table of section 4: no early closing fact, no added
  inversion.
- **Uncertain.** One year of earliness at the close.
- **Smallest check.** The build invariant of C1.
- **Blocks implementation?** No.

### Fable 3 — which market owns node 1654, and does it reconcile?

- **Conclusion.** The protected town's own market: the node is its whole area, at the
  opening and at the close. Everything reconciles under arm A of section 4: the toll
  falls by 227,095, the close keeps 100,540, the town's committed size is unchanged,
  and the next century builds with the saved people in it.
- **Evidence.** Section 4, and century 400 equal row for row to the build without the
  ward.
- **Uncertain.** Which political threshold every change of people trips; one world and
  one seed.
- **Smallest check.** Let politics read the real people one stage at a time and see
  where rows part.
- **Blocks implementation?** No; it is LW-R8's.

### Opus 1 — does the resident prefix disagree with its reconstruction?

- **Conclusion.** Only when the reconstruction skips the intermediate accepted
  history: then the path is off by 14.5 and 11.5 % over 49 years. Replaying the
  ordered entries reproduces it exactly. Two edits in one year cannot disagree at
  yearly resolution, but the present has a day and the path does not.
- **Evidence.** Section 4, and `residents.py:169-170`.
- **Uncertain.** Persons alive after the present were not checked against a ledger.
- **Smallest check.** A sack on a later day of the present year, a ward from the next
  day, and the residents of that year before and after.
- **Blocks implementation?** Not before LW-R8.

### Opus 2 — break the integer cap; cost secondary ports

- **Conclusion.** The cap cannot be broken under its assumptions. What fails is the
  partition, and behind it the walls. Secondary ports cost nothing today because
  production routes to one receiver. Counted separately, crossings fall from 38 to 3
  under walls and long runs along edges rise five- to sixfold.
- **Evidence.** Section 4, the fixture table.
- **Uncertain.** How strongly fine and parent drainage disagree at level 3.
- **Smallest check.** The seam experiment of section 8.
- **Blocks implementation?** It cannot block the history batches.

### Opus 3 — which empty slots share a seat, and does anything need them?

- **Conclusion.** 75 of the 94 re-create an earlier empty seat, 72 of them the
  previous step's. Nothing needs a landless identity.
- **Evidence.** Section 7.
- **Uncertain.** How often it happens at 3.2M under a finer step; there is one case at
  century steps.
- **Smallest check.** None needed for the fix.
- **Blocks implementation?** No. The fix is in the first batch.

### Three questions Codex should have asked

1. *Does today's tree already move the lasting loss?* It does; the answer changes A3
   from a risk to a repair.
2. *Is the different world of the decade run the step or the draw?* The draw.
3. *Do coarse events already precede their participants?* Yes, 175 times, before any
   change of keys.

## 10. The revised order of work

Every commit runs `ruff`, `pyright`, the fast tier and its covering files, slow ones
included. A batch ends with the full suite and one large run.

### Batch 1 — identities and rows (ready)

| Step | Verdict on Codex's row | What is built | Acceptance | Stop if |
|---|---|---|---|---|
| A0 | Changed | No commit of its own: each test lands with the change it guards. The two LW-R8 expected failures are dropped. | Each test fails before its change and passes after: shown on three frozen trees | — |
| A1 | Changed | `raids@4`: the spacing as a squared chord in double precision from the nodes' positions, "at least", no zero branch, no link guard | Fork fixture: zero spacing gives two raids, default one; below, at and above a represented distance; no row moves on three seeds | A default row moves: attribute it before A2 |
| A2 | Agree | A town's key from its node's finest cell, with no year, counter or index; a stronghold's adds its century. Lookups by key. The spared event keyed by the town. Old builds refused (build version 3). `town-sites@3`, `towns-courts@4`, `strongholds@3`, `wards@5` | Two towns of one public cell differ; a reversed array gives reversed keys; a resettled town is the same town and its page shows both events; twin and rebuilt strongholds differ; one cause sparing two towns gives two events; no stale name. On three seeds only the identity column differs | A reference cannot be made unique |
| A3 | Disagree with "defer" | [Section 5](#5-the-a3-decision-and-proposed-implementation); `plunder@5` | Section 5 | Section 5 |
| K1 | New | `kingdoms@2`: no kingdom without land | Section 7's two tests; on four seeds only the empty kingdoms' own rows go | A legitimate kingdom is dropped |
| Run | Agree | Full suite; one v70 history to 3000 with the solve timed (about 25 minutes, 4.7 GiB) | It completes with the uniqueness check live over 5,205 public cells that hold several nodes; the timing is the solver's baseline | — |

Facts the batch rests on: the owner's "mesh node" and Codex's "site position" are the
same key; 107,223 towns and 2,884 strongholds of the stored history give no collision
in 60 bits; 192 positions carry more than one stronghold, so its century must stay in
its key; resettlement already keeps a town's identity and must go on doing so; no
scenario, example or schema names a generated town.

### Batch 2 — speed, bindings and the close (ready)

| Step | Verdict | What is built | Acceptance | Stop if |
|---|---|---|---|---|
| B2 | Changed | `kingdoms-potential@2`, [section 8](#solver-b2-is-ready) | Section 8's gates | The peak grows more than 1 GiB after sharing storage; bytes differ between targets; the stage stays above about 5 s a century |
| B1 | Agree | The player export records its planet's hash; a mask is read only from an export folder; region, view and overlay refuse a mismatch | A wrong build, a foreign folder and a bare file, each through region and view | — |
| B3 | Changed | A hash of every array history reads from the ground, recorded beside the planet's and compared wherever a build is joined | Each of real coast distance, geometry, radius, climate and derivation changed alone is refused | — |
| C1 | Changed (was "disagree as written") | `dating@6`, [section 6](#closing-dates-c-is-ready) | Its three tests | A reader needs a closing change before its last year |
| Run | — | Full suite; one v70 history (a few minutes after B2) | Time and peak recorded against batch 1's | — |

### Batch 3 — rules at the frontier (ready)

| Step | What is built | Acceptance |
|---|---|---|
| K2 | `kingdoms@3`: strict reach | The oracle on designed cases, random graphs and the tests' world; aggregates reported |
| F | `faiths@3` | The two changed candidates named |
| M | Markets within their 60 hours (`town-sites@4`), unless the owner prefers to document the fringe | Changed customers reported; the reference case notes the departure |
| C2 | The shown century | The export pair of section 6 |
| Run | Full suite; one v70 history | — |

### After the batches

| Step | Verdict | Content |
|---|---|---|
| D | Agree | Parent study and the provisional pin of v70 on the main seed; the rehearsal rebuilt once, here |
| Beside | Changed | The trial campaign on the forecast only; the first LW-G3 step without tellings; the LW-R8 design note |
| Before real play | Changed | LW-R8 by the rules of section 6, with ranked charges; the dating of `partitioned` and its like; the history built again |
| Geography | Changed | Nothing now. When it resumes: the seam experiment of section 8, then the fill as a plain minimax |

**Cut to protect the heavy slot:** further reach seeds, 800k histories across targets,
a large run with two forced factors, more decade arms, a margin search, any water run
before geography resumes, and a rehearsal rebuild after each batch.

## 11. My own proposals

| Proposal | Problem | Mechanism | Cost and risk | Smallest experiment; abandon if |
|---|---|---|---|---|
| Q1. The loss on the earliest act that earned it | One row and one loss for a town and century | Section 5 | 40 lines; 35 % more sack rows | Run. A snapshot digest moves |
| Q2. Two populations for a re-run century | A pin either lies about deaths or rewrites the past | The stages read the political people; the toll and the close come from the real step | 30 lines, three optional columns | Run on 8 cases. Any row at or before the present changes |
| Q3. Closing as a date, not a class | Readers cannot tell an inference from a coarse event | The writer dates it at the century's last year | One line | Run on the stored history. A reader needs it earlier |
| Q4. Drop the landless seat | Kingdoms that begin and end with nothing | Section 7 | Ten lines | Run on four seeds. A scenario needs one |
| Q5. An oracle where a rule has a definition | Aggregates of a chaotic history cannot see a wrong boundary | Compare the rule with an independent computation of its definition on small graphs | One test file a rule | Run for reach. — |
| Q6. Sheets with a fixed halo and imports from the level above | Exact water at bounded cost without false geometry | Section 8 | A world-fixed halo, a plain fill, seam defects | The seam experiment. Section 8's condition |
| Q7. A census as a permanent diagnostic | "Depends on the request" is found by accident | The two-completion routing of this round, anchored, kept as a script | Exists | — |
| Q8. A record invariant: no participant before its birth | 175 events name kingdoms not yet begun | A check over a built history, then the fix in dating | A check; the fix is unsized | Count on the tests' build. The check shows nothing there |
| Q9. Name the branch in every frozen copy | A copy of "the current commit" was a copy of the wrong branch | Workers archive a named branch and print the module's path | None | — |

Machinery both reviews had begun to take for granted, and I would not build: a
general effective-time field; a resumed-army engine; a partition of saved people over
markets; certificates of supply; a finer political clock; unit cuts of any kind before
the seam experiment says the halo is not enough.

## 12. Decisions genuinely left to the owner

Codex's six, and what is left of each:

1. **An unexplained change of hands.** Both reviews recommend saying so on the page.
   After C1 the fact is dated at the close, so the sentence is true as written.
   Generating peaceful transfers would be a model change; nobody proposes it now.
2. **How a change by the party spreads.** A preference, and now concrete. Under the
   design I defend the saved people live at once, and the town's size, court and trade
   answer from the next century. The alternative grows the town at once and moves up
   to 111 other towns' sizes in a century already shown. I recommend the first.
3. **An act under way completes.** No longer a preference: it is required for the
   past to stay fixed. Later acts of the same war can be changed.
4. **Scars.** Decided in principle already; both reviews agree on one severity halved
   in order of date. Nothing to decide.
5. **The market fringe.** A correction against the module's own description. I have
   put it in batch 3; say so if the fringe should stay and be documented instead.
6. **The price of exact water.** Later, and now it has a shape: rare steps in a
   river's width or a small stream ending at a seam, against rivers bending along
   invisible lines. To be shown on real maps first.

**One decision is needed before implementation.**

7. **Where the batch is built.** The review's 22 commits, relief v70 and the raid
   repair among them, are on `Codex`; `main` has none of them. The project's rule is
   to work on `main`. I recommend moving `main` forward to `Codex` (it is a direct
   ancestor, so nothing is merged or lost) and building there.

**For information, no decision needed:** the record gains about 35 % more sack rows; a
closing change shows from the first day of its century's last year; the rehearsal is
rebuilt once, at the pin, and Derirwick is found again by its place.

## 13. Remaining disagreements

**None blocks the first batch.**

| Matter | State | Blocks |
|---|---|---|
| A3 in the batch or after LW-R8 | Codex said defer unless charge ownership is proven. It is measured now; I say build | Nothing, unless Codex finds a producer path my eligibility misses |
| An effective phase for closures | Codex proposed it; one line of the writer replaces it | Nothing |
| Whether a finer step changes the world | Settled by the common draw | Nothing |
| B2's criteria | Two of ten dropped or replaced | Nothing |
| Strict reach before or after the pin | I moved it before | Nothing |
| LW-R8: seven rules, three of them needing a design note | Agreed in outline | Real play only |
| Water: halo and imports against units or a global truth | Open until the seam experiment | Geography only |
| The dating of events that name later-born participants | Found this round, unsized | Nothing before the pin |
| A finer political clock | Not worth an experiment before real play | Nothing |

## 14. Questions for Codex

Only where a second, independent look would change the result.

1. **Eligibility.** Read the A3 prototype (`a3/repo` in this round's notes) for a
   producer path that writes a sack with a lasting loss whose cause holds no claim by
   arms, or an eligible row whose cause earned nothing. One real pair would reopen A3.
2. **The halo design.** It claims exact repetition by construction with imports from
   the level above, which is itself made of sheets with halos. Find a dependence on
   the request or a circularity between levels.
3. **`partitioned` naming kingdoms born later.** Is the event's year wrong, or the
   kingdoms' births? Trace one (`event-zvb3s2zhjv5n`) through dating and lineage.

## 15. Reproduction and limits

Everything is under `artifacts/research-notes/review-eleventh-2026-12-21/` (ignored by
Git). `COMMON.md` holds the workers' rules and `NOTES.md` a digest of every figure.
Each topic has `REPORT.md`, `RESUME.md`, its scripts and data:

| Topic | Scripts and data | Guard time, peak |
|---|---|---|
| `a3/` | `run.py`, `compare.py`, `compare-60.txt`; trees `head`, `repo`, `repo2` | 13 min, 0.67 GiB |
| `pin/` | `pin.py`, `pin2.py`, `results.jsonl`, `results2.jsonl` | 2 min, 0.75 GiB |
| `replay/` | `sweep.jsonl`, `table.txt`, `cases.txt`, `res.txt` | under 30 min, under 2 GiB |
| `closing/` | `census.py`, `census2.py`, `census.json` | 15 s, 0.27 GiB |
| `clock/` | `runs.py`, `table.py`, `stored.py`, `runs.jsonl` | 5 min, 0.85 GiB |
| `solver-reach/` | `oracle.py`, `oracle.jsonl` | 0.4 min, 0.71 GiB |
| `water-units/` | `partitions.py`, `diag.py`, `halo.py` | 0.3 min, 0.6 GiB |
| `water-census/` | `capture.py`, `census.py`, `summarize.py`, `summary.txt` | 28 min, 4.1 GiB |
| `batch/` | `keys.py`, `run_tree.py`, `compare_trees.py`, `scratch_tests/` | under 5 min, 1.7 GiB |

`batch/REPORT.md` is the build specification of A1, A2, B1 and B3, with every file and
line at `0154c98`; `a3/REPORT.md`, `closing/REPORT.md`, `clock/REPORT.md` and
`solver-reach/REPORT.md` hold those of A3, C, K1, B2 and the reach. Every run went
through the guard:

~~~text
python tools/heavy.py --timeout MIN --memory GIB -- python <script>
~~~

**The branch.** At 01:59 on 21 December another tool switched the shared checkout from
`Codex` to `main`, which lacks the raid repair and relief v70. No worker of mine did
it, and I did not switch it back. Every figure in this reading ran on a frozen copy of
`Codex` at `0154c98`, except where the changed files cannot matter, which each report
states: the clock's kingdom results (its sack totals run 0.1 to 1 % low for this
reason) and two level-1 water captures, whose routed ground was checked byte for byte
against an earlier capture. This reading was committed onto `Codex` without touching
the working tree.

**Limits.**

- History results rest on the tests' 3,000-node world and at most 60 seeds, except the
  closing census and the empty-kingdom count (the stored 3.2M history) and the key
  census (four meshes).
- No planner has run on the real planet with the new spacing: rows there may move at
  the boundary, and batch 1's large run will show it.
- The solver's saving on v70 is derived, not measured.
- The pin and the replay cases are one world and one seed; conquest eligibility and a
  town with two harms of one kind in different years could not be tested there.
- The water census is ten windows on one planet with no level 3; the fixture is
  synthetic. The halo design has not been built.
- I did not run the full suite: nothing tracked changed but this document and its two
  index entries.
