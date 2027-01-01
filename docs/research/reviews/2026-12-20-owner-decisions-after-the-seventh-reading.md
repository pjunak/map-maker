# Owner decisions after the seventh reading — 20 December 2026

The owner answered the questions of the
[seventh reading](2026-12-20-development-review-seventh-reading.md#11-decisions-left-to-the-owner)
and authorised its first two repairs. This note records the answers, what was built and
measured since, and what stays open for Codex, Opus and Fable.

**Eight decisions are made, two repairs are committed, and four of the seventh reading's
conclusions changed under measurement.** The
[terrain plan](../../strategy/README.md) and the
[living-world board](../../strategy/living-world/work/README.md) are unchanged; they follow
when the work is scheduled. The earlier
[six decisions](2026-12-19-owner-decisions-after-the-development-review.md) stand.

## Decisions

| # | Question | Decision | In the owner's words |
|---|---|---|---|
| 1 | Build the raid key and the storm's own row | **Yes.** Done: commit `d22aaa8`. | "Yes, do that." |
| 2 | Play the rehearsal now | **Yes.** Prepared: see [below](#the-rehearsal). | "Yes, do that." |
| 3 | Is a kingdom's reach meant literally | **Recorded as the strict rule,** as its own change before a real campaign. The owner asked for an explanation and raised no objection to the recommendation; this is my reading, to be corrected if wrong. | — |
| 4 | One scar twice on residents | **Scars stack with diminishing weight:** several are worse than one, but not catastrophic. Designed in LW-R8; the repairs keep today's numbers. | "Perhaps the scars could 'stack diminishingly' so multiple scars would be worse than one, but not so catastrophic." |
| 5 | Maps: exact repetition, or agreement on what is drawn | **Exact repetition on world-fixed sheets is the target.** No shortcut that can surface later. | "Wouldn't A be the 'proper' solution? I would like to avoid taking shortcuts when those can bite us later." |
| 6 | The closing year | **Accepted:** a century's closing state holds after its last year. The owner would ideally have exact dates for large events and proposed [splitting history from the present](#history-and-the-present). | "I understand. Ideally we would have exact dates for such a large events like monarch changes or changing of a capital city." |
| 7 | The reproducibility promise | **Promise what is tested:** the same bytes on this machine and runtime, across processor kernels and compiler targets. | "ok" |
| 8 | The seed | **The main seed, for now.** In the product a seed is random or typed by the user. | "let's use the main for now. The seed will be randomly generated or inserted by the user in the real program, we can use the current for our purposes." |

Still open from the seventh reading: a closing occupation under a ward that covers only
the century's end (it waits for LW-R8).

A proposal for scars, to be judged in LW-R8: sort a town's scars of a century by size
and count the largest whole, the second at half weight, the third at a quarter. Two
scars of 40 % then keep 72 % of the residents, where today they keep 64 % and one keeps
80 %.

## What was built

**Both repairs are in commit `d22aaa8`; every synthetic history now builds.**

- **A raid is the way it was sent** (`raids@3`): the century, the raider and the two
  level-30 cells of the link it crossed between the two kingdoms. Its event lies where
  it entered the raided land. A link can no longer be sent twice, and a spacing of 0
  means any two links.
- **A storm of a town another army sacked is a sack of its own** (`plunder@4`), a child
  of the taking. I built the uniform variant: every storm that is not the army's own
  sack has the child identity.
- **Evidence** (the tests' 3,000-node world, years 100 to 1500):

  | | Before | Raid change only | Both |
  |---|---:|---:|---:|
  | Seeds that build, of the first 20 | 15 | 19 | 20 |
  | Seeds that build, of 60 | 50 (the workers' sweep) | — | 60 |
  | Sacks with two causes | 111 on 15 seeds | 149 on 19 seeds | 0 on 60 seeds |
  | Town-centuries with two lasting sack effects | 0 | 0 | 0 |

  Over 225 centuries compared with the commit before, and 285 between the two steps,
  no snapshot column, effect multiset or damage array differs. Dated rows differ in
  every century, as expected: dates are drawn from identities.
- **Checks.** `ruff` and `pyright` clean; the full suite: 1,944 passed, 1 expected
  failure. Seven new tests, among them a century worked out in the opposite order and
  the seeds 1 and 9 that once stopped.
- **One existing test changed.** A ward test started its ward in the last two years of
  a century and relied on the raid being dated earlier. With the new identity the raid
  fell on day 269 of the 99th year. The test now starts the ward the year after the
  raid's date in the plain build.
- **Recorded** as a refinement of
  [ADR-0158](../../adr/0158-history-is-a-record-of-entities-events-and-facts.md) and in
  the [data model](../../strategy/living-world/data-model.md).

## The rehearsal

**Ready to play:** `artifacts/research-notes/review-seventh-2026-12-20/rehearsal/README.md`
(ignored by Git).

- The stored Aethelara history is of build version 1, which the current code does not
  read. So a new one was built: relief v70, main seed, 3.2M nodes, years 100 to 3000,
  default scenario, with the repaired code. **21.5 minutes, 4.65 GiB, no failure:** the
  first whole history of the planet that is to be pinned.
- The town was picked by a fixed hash among the 103,692 standing in 3000: **Derirwick**,
  founded about 1627, abandoned about 2225 and resettled about 2400, at 128.41° W,
  19.51° S. Its pages and everything within 150 km are written (522 files), with four
  regional maps of 400 km around it.
- Seen on its first page already: it "belongs to Wond since about 2612" with no event
  of that year in its timeline; the maps show no towns, borders or names; and there is
  no "now".

## Measured after the reboot

### The solver holds at 3.2M

(Measured; `solver/REPORT-after-reboot.md` in the round's notes.)

- Fill 44,137,487; factor 0.50 GiB; about 3.0 s to factor one range; 0.09 s a solve;
  ordering 0.5 s; peak 1.64 GiB.
- The solutions are byte-identical to my earlier factorisation's, and all nine stage
  hashes are equal under five variants of kernel, thread count and compiler target.
- A leaf of 8 saves 4 % of the fill and no time: the leaf of 32 with thinning stays.
- **A correction to my pivot bound:** no pivot is below 1, but three miss the stronger
  bound by under 0.2 rounding units. Tests must assert it with a tolerance.

### The strict reach at 800k

(Measured on one seed, years 100 to 2000; `reach/cmp800.txt`.)

| | Today | Strict | Change |
|---|---:|---:|---:|
| Ruled nodes, mean from 600 | 39,380 | 37,300 | −5.3 % |
| Ruled people | 210.2 M | 208.4 M | −0.9 % |
| Kingdoms | 119.1 | 117.7 | −1.2 % |
| Towns | 18,040 | 18,040 | 0 |
| Conquests, total | 161 | 141 | −12 % |
| Kingdom endings | 282 | 294 | +4 % |
| Raids that went through | 264 | 290 | +10 % |
| Unrest | 428 | 464 | +8 % |

Under the 15 % at which I said to reconsider, so no retuning. Conquests fall as on the
small world; endings do not (−9 % there). One seed gives no spread.

### Regional water: three of my proposals change

(Measured on the saved windows of v70; `water/REPORT-after-reboot.md`. Every replay
check reproduced the saved figures first.)

- **A wider routing margin removes the disagreement in what is drawn.** Drawn cells in
  one placement only:

  | Margin (times the radius) | 1.25, today | 1.5 | 1.75 | 2.25 | 3 |
  |---|---:|---:|---:|---:|---:|
  | Level 2 | 243 | 0 | 0 | 0 | — |
  | Level 3, the leaking flat | 354 | 193 | 29 | 38 | 0 |
  | Level 3, the control | 129 | — | 139 | 0 | — |

  It is not monotone, and it costs with the square of the margin: up to 4.5 GiB and
  18 s of routing for a level-3 window at 3.
- **My "first-ring conservation" would fix under half of level 2.** Of the cut ground,
  43 % is a crossing node's own area, which is dropped; 51 % arrives in an entry that
  lands up to 3.5 km from the stream's catchment in the other window; 6 % the parent
  routes away. **Withdrawn in favour of a margin per level.**
- **Held courses, as I specified them, fail their gates.** They keep every inflow,
  which the seals do not (one river of 85 km² leaks at level 3 with seals, three
  without). But cells in one placement only rise (289 against a gate of 175 at level 3;
  206 against 0 at level 1), 2,111 drawn cells change at level 1, and the carve reaches
  165 m: a straight line between two planet nodes is not where the window's relief has
  its valley. The idea is untested in the form that could work: the planet's links
  traced through the relief's warp, as tiles already carve drawn rivers.
- **World-fixed sheets repeat exactly, and their joins are the open problem.** A sheet
  is bit-identical computed alone and after its neighbour. Where two sheets meet:

  | Halo, cells | 62 | 160 | 320 |
  |---|---:|---:|---:|
  | Drawn cells whose membership differs, leaking flat | 727 | 126 | 0 |
  | The same, control | 788 | 95 | 99 |
  | Drawn cells over 2 % off in discharge, leaking flat | 33 % | 33 % | 22 % |
  | Routed cells a sheet | 0.60 M | 0.91 M | 1.55 M |

  The control at the widest halo also loses a small stream at the join and has a cycle
  on the spliced graph.

**What this means for decision 5.** Exact repetition is free once water is computed on
fixed sheets. Agreement between neighbouring sheets is not: it needs the same distances
as the margin, and one site still fails at the widest halo. So the order when geography
resumes is: a margin per level (it helps today's maps and is a sheet's halo); then fixed
sheets; then the joins, by courses traced through the relief's warp. The seventh
reading's S3 stands as a direction and falls as a specification.

### History and the present

(Measured; `present/REPORT.md`. This corrects my first answer to the owner.)

**Splitting history from the present is right. Running the same rules at a shorter step
is not.** I told the owner to aim for the same rules at a finer step. A worker tried it:
1,000 years in decade steps, every per-century setting converted, 4 seeds.

| Over 1,000 years | Century steps | Decade steps |
|---|---:|---:|
| Kingdoms in the year 1000 | 193 | 202 |
| People | 1.72 billion | 1.71 billion |
| Raids that went through | 542 | 558 |
| Kingdoms ended | 156 | 352 |
| Conquests | 46 | 94 |
| Court moves | 80 | 187 |
| Kingdoms that lived under 100 years | 0 | 183 to 276 |

- **Why** (from code). The rules do not move kingdoms; they draw the political map
  afresh from where people live and explain the difference from the last map as wars,
  falls and moves (`kingdoms.py:177`, `marches.py:462-480`, `falls.py:63`). Looked at
  ten times as often, every small change becomes an event. The world would turn restless
  on the day a campaign starts.
- **What to do instead.** Keep the century build. The century that holds the campaign's
  date is a schedule: its events already have exact years (a house's fall, a capital's
  move) or days (wars). The campaign walks them in order. When the party or the game
  master changes something, only that century is run again from the snapshot before it,
  keeping every row dated at or before the present. This is ADR-0167's third decision
  and ADR-0173 made concrete.
- **Speed.** A step costs about the same whatever its length. At 3.2M a re-run should
  take about 4 s after the solver change (derived from November's total, not measured).
- **The real cost is LW-R8.** A re-run must change nothing dated at or before the
  present, and today decisions taken at a century's close reach back. The closing rule
  of decision 6 is the handover this needs.
- **Not run:** re-step one synthetic century with an entry from year *P* and count the
  rows dated at or before *P* that change. The gate is zero.

## What changed in the seventh reading's conclusions

| Seventh reading | Now |
|---|---|
| S3: hold inherited rivers on the parent's course | Fails as specified; the tracing must follow the relief's warp. Untested. |
| "Restore a crossing node's own area" beside S3 | Withdrawn: under half of the effect. A margin per level does it. |
| "Sheets only as a fallback" | The owner's target (decision 5). Their joins are unsolved. |
| Recommendation 5: agreement on what is drawn | Overruled by the owner. Kept as the acceptance instrument for joins. |
| Pivot bound as a test | With a tolerance; three pivots miss it by rounding. |
| The same rules at a finer step for the present (my answer in chat) | Measured wrong. A dated schedule, re-run by century. |
| Step 0 "on the existing history" | The existing history is unreadable; a new one on v70 was built. |

## The order now

1. **Done:** the raid key and the storm's own row.
2. **Next, ready to build:** the town key with its references (stronghold key and
   lookup, the spared assault, the deserted-node check). Then the factorisation
   (`kingdoms-potential@2`) with the flood's corrected description, the ground digest at
   ten joins, and the mask bound to its build.
3. **Then:** the parent study on v32 and v70, and the provisional pin on the main seed.
4. **Beside 2 and 3, no heavy slot:** LW-G0 thin with the closing rule and the century
   label; the first step of LW-G3 without tellings; a trial campaign.
5. **Before a real campaign:** the strict reach; the rest of LW-R8 with diminishing
   scars and "nothing dated before the present changes on a re-run".
6. **When geography resumes:** a routing margin per level; world-fixed water sheets;
   joins by warped courses; the scorecard printout.

## Open problems

1. **Joins between water sheets.** Which mechanism makes two neighbouring sheets agree
   on every drawn stream at a halo under 320 cells? Candidates: courses of inherited
   rivers traced through the relief's warp; ports at fixed crossings; one routing of a
   group of sheets.
2. **The margin is not monotone.** Why is level 3 worse at 2.25 than at 1.75, and the
   control worse at 1.75 than at 1.25? Seals come into play at wide margins.
3. **The re-run gate.** Which rules change a row dated before the present when a
   century is run again with a later change? This sizes LW-R8.
4. **A change of hands with no event.** Derirwick belongs to Wond "since about 2612"
   and its timeline has no row for it. Is an event missing, or its link to the town?
5. **Rule-level order dependence of raids.** The first raid to reach a town takes the
   blame, and a stronghold built earlier in the century changes a later raid. Identities
   no longer depend on order; a few outcomes still do.
6. **The strict reach on a second seed** at 800k, to tell −12 % conquests from noise.

## Reproduction

Scripts and results are under `artifacts/research-notes/review-seventh-2026-12-20/`
(ignored by Git): `impl/` (the three-tree comparison `run_snap.sh`, `diff_snap.py`; the
full suite's log), `rehearsal/`, `reach/cmp800.py`, `solver/` and `water/` with their
`REPORT-after-reboot.md`, and `present/` (`steps.py`, `summary.txt`). Every run went
through `tools/heavy.py`; the largest took 5.9 GiB (the full suite) and 27 minutes.

**Limits.** The repairs are measured on the synthetic world and on one whole Aethelara
history. Water results rest on one planet and three pairs of placements. The decade
experiment converts settings, not rules. Nothing was pushed.
