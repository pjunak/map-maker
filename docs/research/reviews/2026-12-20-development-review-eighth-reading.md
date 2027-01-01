# Development review, eighth reading — 20 December 2026

Review of the [seventh reading](2026-12-20-development-review-seventh-reading.md)
at `268825b`, the full `d22aaa8` change and the
[owner's decisions](2026-12-20-owner-decisions-after-the-seventh-reading.md)
at `e2e9251` on Codex. The [six earlier decisions](2026-12-19-owner-decisions-after-the-development-review.md)
and all eight new ones stand. This is research. No change to the plan, board,
ADRs, thresholds, production code or relief.

## 1. Conclusions

- **Keep both repairs. Fix spacing before using the repaired tree as a baseline.**
  With zero spacing, 295 of 472 requests for multiple ways on multi-link borders
  returned fewer than the requested number or available links, whichever was less.
  One link cannot be picked twice. Two distinct links still interfere.
- **A storm in 1453 changes when a ward starts in 1470.** The date, cause and
  identity stay fixed. Its lasting loss changes from absent to 21.24 %. This
  breaks the proposed campaign guarantee even if all dates are frozen. The repair
  does solve the two-army scheduling cycle.
- **Exact arithmetic across sheets is tractable once receivers and sources are
  settled.** At halo 62 on two pairs, both sheet processing orders gave the same
  bytes as one calculation for area and runoff. No drawn crossing stopped on
  ordinary land. The unsolved cost is agreeing on outlets and upstream supply
  beyond the pair. A larger disc cannot guarantee either.
- **Keep the strict reach.** A second 800k seed gives 6.2 % fewer conquests,
  compared with 12.4 % on the main seed. Unrest changes sign and exceeds the
  proposed review threshold. Investigate before attributing a general effect size.
- **Build the site keys and all their references together.** Keep numerical
  changes separate. Prove a zero-change past on tiny histories now, before
  committing to an interactive replay design. The rehearsal can proceed.

## 2. Code review of d22aaa8

### Raid identity and the failing spacing case

[The key](../../../src/map_maker/history/domain/ids.py#L204) separates its hash
domain and encodes kind, century, attacker and **ordered** endpoints.
[The caller](../../../src/map_maker/history/pipeline/raids.py#L580) uses the constant
raid kind for both outcomes. It passes the selected border link `(x,y)` even
if the actual first entry or truncated path differs. This avoids dependence on
the defender's identity, fort, outcome, list position and mesh numbering.
It assumes one job per attacker and directed way per century. Two parallel
links with identical endpoint cells would alias. The exception detects that
case, but cannot distinguish it from a repeated job. Keep it and report both
links and cells. Test reversed direction, two far ends in one public cell,
a permuted mesh and a deliberately duplicated link. Level 30 is for the key.
Keep public places at their present precision.

**Reproduced defect.** [The setting](../../../src/map_maker/history/domain/settings.py#L292)
says “0: any two links”. The room calculation now avoids division by zero.
[The selector](../../../src/map_maker/history/pipeline/raids.py#L341) still requires
a dot product strictly below 1. With candidates [2, 5], count 2 and two identical
near ends (1, 0, 0), it returns [2]. Rotate both to (√½, √½, 0) in float32 and
it returns [2, 5]. At **0.5 km** the latter also passes despite zero separation.
The explicit `free[q] = False` prevents reselection of that array position only.

This occurs on actual links. On the synthetic default through 300 with
`raid_host=1e5` and zero spacing, the first short selection was [10942, 10941],
count 6, result [10942]. The 295 misses above count selector calls, including
planning, not missing raid events. For zero, take the first requested distinct
links in the planner's existing order. For positive distance compare squared
chords of normalised float64 vectors against
`4 sin²(min(π, km/R)/2)` with strict separation and retain the explicit guard.
Bound the room calculation before dividing by very small positive distances.
Test the two rotations, equality, beyond a half circumference, and ordinary
settings against existing output. Version any output change separately.

**Order.** The [reversal test](../../../tests/test_history_raid_identity.py#L71)
properly asserts identity and place on the intersection. In its century 300
fixture I found 177 ways both ways round, zero key or place differences. Comparing
whole dated events by ID found seven changed sacks (cause and date, five also
participants), one changed raid (participants and date) and two additional
foundings. [Marching](../../../src/map_maker/history/pipeline/raids.py#L429)
consults a mutable standing registry, breaks ties by first encounter, gives
the first claimant blame at lines 527–533 and writes the registry at 540.
A stable key is a real improvement. It does not settle those outcomes.
The [one-link test](../../../tests/test_history_wars.py#L206) cannot expose the
two-link failure. The seed 1 and 9 regressions run the step and check uniqueness.
They do not round-trip a stored build or compare effects.

### Storm row, damage and draft

[Storm](../../../src/map_maker/history/pipeline/plunder.py#L283) merges the town's
ordinary sack when unclaimed or claimed only by this taking. Otherwise it gives
the storm a child key from the taking and the **public place cell**, including
when there was no previous row. The original army retains its row and draft.
A matching taking draft receives the new sack as target only for its stormed
target, otherwise on-way or other. A merged row can be transferred out of an
old draft. With no matching draft the event survives without an assignment.
The separate branch consults lasting **sack** effects, excluding unrest. The
merge checks only that row. That works with today's one ordinary row and one
winning occupier per site.

Two limits matter. With `taking=None` the merge accepts any cause, but
[marches](../../../src/map_maker/history/pipeline/marches.py#L481) fills missing
causes before making court wars. I found no normal counterexample on that
branch. And two storms of the same taking in one public cell would hit the
early duplicate return. [Move-in](../../../src/map_maker/history/pipeline/courts.py#L242)
selects one best seat per attacker and stores one per heir. I would test that
invariant rather than add a counter. If this ever becomes a many-target rule,
include the target key.

[The two-army test](../../../tests/test_history_wars.py#L472) checks the first
draft, second assignment, unchanged damage and distinct causes. Its second
plan copies the first attacker. It cannot catch attribution to the wrong
attacker or a different but unique key. The temporary-only test passes no
draft. Add distinct attackers, an independent expected child key, own-target
merge and transfer, absence of the old edge, repeat application and a stored
date check. A same-army merge still deserves one row.

**The changed ward test.** [It](../../../tests/test_history_wards.py#L514)
selects a raid by start year, then accepts any spared raid matching a fate
note. It never binds that raid back to the selected ID or compares the actual
sack date. In this fixture it really is the right one. Raid
`event-3r33khjdv123` begins on day 269 of 299, sack `event-kjte68akn18c`
falls on day 283, and the ward starts in 300. The same raid turns back and
the spared row names it and the ward. Assert all four links, including the
target, and choose by completed harm. Keep this as evidence of current LW-R5
behaviour. Reverse its retrospective expectation when LW-R8 takes effect.

## 3. Verification and verdicts

### Histories and reach

I compared the recorded per-century hashes independently and included the
prefixes of failed histories as a second check.

| Comparison | Complete paired centuries | All available paired centuries | Different ID/start hashes, complete / all | Different column sets or hashes, effects, damage |
|---|---:|---:|---:|---:|
| Before → raids | 225 | 294 | 225 / 294 | 0 |
| Raids → both | 285 | 299 | 122 / 130 | 0 |

Confirmed 15, 19, 20 successes among the first 20, all 60 on both repairs,
111 / 149 / 0 two-cause sacks on the respective successful sets, no double
lasting **sack** there. The pre-change 50/60 is from the separate sweep.
“Every century” applies only to the first contrast or the combined change
against the original. `snap.py` hashes (ID, start) pairs, so changing only the
ID suffices. It hashes raw column bytes without dtype or shape, and sorts
effects without owner, cause or date. These are step runs and truncated
digests. They neither prove arbitrary seeds build nor meet the proposed
50-pair snapshot and per-moved-war attribution checks.

I read both saved histories for seed 20261118 and built both arms of seed 20261119 on
planet-800k-v68 to 2000. Only the return of `kingdoms.flood` was changed in
the strict process, on every call. Means cover 600–2000 inclusive. Event counts
cover **all** 20 centuries. “Ruled” counts nodes, not surface area.

| Measure | Main today → strict | Second today → strict |
|---|---:|---:|
| Ruled nodes | 39,379.8 → 37,301.5 | 39,846.0 → 37,757.7 |
| Ruled people, million | 210.245 → 208.407 | 208.925 → 207.081 |
| Kingdoms | 119.13 → 117.73 | 111.8 → 116.8 |
| Towns | 18,045 → 18,045 | 18,161.2 → 18,161.2 |
| Conquests | 161 → 141 | 178 → 167 |
| Kingdom endings | 282 → 294 | 276 → 308 |
| Successful raids | 264 → 290 | 291 → 294 |
| Unrest | 428 → 464 | 446 → 286 |
| Sacks | 774 → 812 | 912 → 838 |

The main figures agree to presentation precision. Second-seed unrest falls
35.9 %. If 15 % applies to all listed totals, this crosses it. If limited to
conquests, say so. No retuning follows from two seeds. Distinguish exposure
(town-years under a distant court) from the conditional unrest draw.

### 3.2M solver

I reused the recorded year-1000 graph, assembly and research kernels, refactored
both ranges, checked the full solution bytes against the saved leaf-32 thinned
arrays and recomputed residuals. All nine fresh SHA-256 prefixes matched all
five logged processes. This tests 902,612 live rows in a 3.2M-node world.

| Range | Entries in L below diagonal | Numeric seconds | Solve seconds | Minimum pivot | max abs residual / max abs RHS |
|---|---:|---:|---:|---:|---:|
| 15 h | 44,137,487 | 3.12 | 0.225 | 1.00008989 | 4.02e−11 |
| 100 h | 44,137,487 | 2.81 | 0.082 | 1.00399528 | 6.38e−9 |

First calls include JIT costs. The previous warm ~0.09 s solves, ~0.5 s
order and 42,215,688 entries for leaf 8 (4.35 % less) are credible. My
residual uses the infinity norm, Fable's the two-norm. The 1.64 GiB high
water in `num3200.jsonl` occurs in the unthinned arm. My guarded peak was
1.49 GiB with one factor at a time. Pointers, indices, values and pivots take
0.507 GiB per factor. Two independent copies already exceed 1 GiB. Sharing
the identical int32 row indices and pointers across ranges saves about
0.17 GiB. I then retained both sets of values and pivots, checked the row
indices for equality and counted the shared structure, both permutations
and elimination tree once. **0.8625 GiB retained, 2.05 GiB process peak**,
including temporary assembly, duplicate indices and comparisons. Both
solutions also matched the fifth reading's saved arrays byte for byte.
Write the second set of values against a checked shared pattern and evict
before allocating a replacement. Verify the incremental peak with a live
history before promising a sub-GiB increase.

**Correction.** Two pivots miss the stronger bound at 15 h, zero at 100 h.
The third is at **1,000 h**, a stress case. My worst slack at 15 h was
−0.1962 in units of ε times original diagonal. Use a scale-aware tolerance
and an independent residual check. Reject asymmetry before factorisation.
The five runs include a warm repeat, and compiler and BLAS settings are
requested through environment variables. They test this recorded problem,
not CPU dispatch on every production path or byte equality of the earlier
factor arrays. The one-pass disconnected ordering also needs its own check
if adopted instead of the measured `iorder.order`.

### Regional water and decade steps

I rebuilt the major-cell predicate from area, discharge, runoff-weighted area,
receivers and water masks, joined by world rank and restricted both placements
to their shared visible disc. Here and below “drawn” is this network test,
before styling, with no extra authored override. See
[river_network](../../../src/map_maker/terrain/adapters/planet_region.py#L1510).

| Pair | XOR counts by increasing pad 1.25, 1.5, 1.75, 2.25, 3 | p90 relative runoff difference in the same order |
|---|---|---|
| L2 | 243, 0, 0, 0, — | 29.36, 8.75, 4.35, 3.22, — % |
| L3 flat | 354, 193, 29, 38, 0 | 92.49, 71.87, 6.84, 50.03, 4.37 % |
| L3 control | 129, —, 139, 0, — | 12.91, —, 19.80, 1.63, — % |

- **Pad.** Counts confirmed. Zero XOR can hide material Q error. `pad.py`
  changes both parent extent and routing reach and reuses A's parent for
  both routing centres. This is a useful controlled contrast, not two
  independent application requests.
- **Cut parent.** Rejoining 2,012 A and 20,024 B cut ranks to weighted cell
  areas gives 290.66, 342.42 and 41.82 km² equivalent, or 43.1, 50.7 and
  6.2 %. Accept the arithmetic, reject a literal mass attribution.
  `cut_parent.py` assigns nearest parent, follows at most 400 links and
  measures distance from a chord crossing to the other catchment. Its “never”
  bucket also includes starting inside. One node is assigned 87.5 weighted
  km² against 26.6 km² geometric own area. These are different quantities.
  A nearby crossing is no proof of delivery. The 3.47 km figure is a
  percentile. It does not bound all misses. Tag actual entry loads and
  accumulate their downstream contributions before predicting what fraction
  of the 243 classifications a repair would change.
- **Held courses.** Confirmed L1 / flat / control XOR 206 / 289 / 235 and
  0 / 144 / 60 with all qualifying courses held. On AA alone, L1 held
  shares 5,367 drawn cells with baseline and changes membership at 2,111.
  My symmetric relative Q test on common cells gives 375 over 1 % versus
  the report's 376. The gate fails either way. The AA log records 164.58 m
  maximum cut, six climbing steps and two raised nodes. `held.py:239–264`
  passes a path if it ever becomes visible, reaches water or ends near **any**
  exit. The recorded 85.2 km² leak and three failures without seals concern
  that proxy. Passing it cannot establish the intended outlet or conserved Q.
- **Sheets.** On six pairs every stored array of sheet 1 repeated byte for
  byte. This is the same process, same inputs, sheet 2 in between. I reproduce
  the join counts below. The comparison is owner versus a splice of two discs.
  It is not a count of lost streams at the line.
- **Decades.** I re-ran all four seeds at both cadences. All event totals
  and all ten checkpoint summaries per run match the saved records. Means
  for century → scaled decade are 541.5 → 557.75 raids, 155.5 → 351.75
  endings, 45.5 → 94 conquests, 80.5 → 187 court moves. The raw decade
  controls average 3,106.5 raids. `steps.py` patches two integer names in
  loaded history modules and converts selected settings, including a rounded
  raid cap. This tests that recipe, not every possible shorter clock.

## 4. Corrections to Fable and to my sixth reading

**Mine.** I withdraw the general split from the [sixth reading](2026-12-20-development-review-sixth-reading.md).
It duplicated a single army's own act. One cause per planned sack already
removes the cross-war waits. My scratch raid key used the outcome kind and
my collision explanation missed a second defender. I accept Fable's corrections
on those, the incomplete effect comparison, the partition mismatch behind
2.185, the meaning of the drowned-Earth warning and the additional L1 leak
risk. I have not rerun the Earth study. I accept moving the first visibility
check to LW-G0 and allowing a disposable trial before R8.

**Fable's.** The repairs recover the sampled builds. They do not yet meet
the spacing promise or establish cause-stable replay. The stronger pivot
count, “every century”, strict-reach spread, named outlet, and “the closing
year only” need the qualifications here. The decision for exact sheets
stands. The evidence supports testing the join before paying for a wider
default margin. A trial location on v70 supersedes our earlier v32 assumption.

## 5. New measurements

### The same storm with a later intervention

Two paired full synthetic builds give stronger counterexamples than sorting
sack dates alone. Both use a single ward on the named town.

| Seed, town | Plain record | Later intervention | Earlier record after rerun |
|---|---|---|---|
| 9, `town-zg34cnkjng34` | Storm `event-z7mjy0504087`, 1453 day 89, no effect. Other army's sack 1498 day 275 carries 0.212394. | Protect against sack from 1470 | The **same** storm, day, attacker and taking gain 0.212394. Unrest in 1498 still carries the same share. |
| 30, `town-y8x8gg8zv962` | Storm child `event-e4m9fzn9whme`, 1267 day 313. Raid sack `event-z3r7btzkbzzy`, 1280 day 332, carries 0.132758. | Protect against raid from 1270 | The child disappears. The 1280 sack ID now identifies the conqueror's sack in 1267 on day 298 with that share. The raid is spared in 1280. |

In seed 30 the court move stays on day 316. Neither date sorting nor a diff
of damage masks catches the change of meaning. In seed 9 the second army
can decide whether the first army inflicted a lasting loss 45 years earlier.
That is an R8 failure under the proposed schedule, not a violation of today's
once-per-century damage budget.

### What changes before the present

I used the ward tests' synthetic scenario with faith, common years 100 and
200, a present at the end of 299, and a change starting in 300. For each
lever I warded **all 340 towns standing at 200** independently of who was
harmed. Each arm uses one lever or harm on all towns, one arm per build.
Earlier entity, event and fact rows compare equal through 200. Through the
present within the last century the control has 595 events, 144 entities
and 424 facts. Counts use the stored year, even at coarse precision.

| Change at 300 | Events removed / added / same ID edited | Changed facts, old → new | What moved |
|---|---:|---:|---|
| Raid | 47 / 0 / 43 | 0 | 47 sacks vanish, 39 raids change outcome, four sacks change attacker, cause and date |
| Sack | 24 / 1 / 1 | 0 | Sacks and a surviving effect |
| Conquest | 0 / 0 / 9 | 7 → 7 | Three sacks, two war durations, house fall, kingdom end, court move and client date |
| Unrest | 44 / 0 / 0 | 0 | Unrest rows disappear |
| Pestilence, drought, cold spell, flood, size band, separately | 0 / 0 / 0 each | 0 | No evidence of a past change in this sample |

No entity differences. The seven fact replacements are three capital, two
ownership, one ruling and one overlord. Facts are compared as multisets,
events and entities by ID plus full payload. Removal includes movement past
the cutoff. These are contrasts, not additive totals. The smallest failing
case is the single raid ward in §2, which removes one sack and edits one
raid. A zero for an unexposed lever proves little. This screen excludes
fates, reader output, generated residents and revisions to running-event
tails that a player may never have seen.

A separate, exact counterexample affects play even if the row count reaches
zero. [Resident interpolation](../../../src/map_maker/history/pipeline/residents.py#L163)
with endpoint populations 100 in 200 and 300 gives 100 in 250. Add a future
36 % blow in 290 and it gives **125** in 250, still 100 in 300. The formula
compensates in advance. Freeze the population path already used in play too.

### A finer clock with the observation interval held fixed

I counted identities present at a checkpoint and absent at the next on
the **same** trajectories. No rule was changed to do the recount.

| Seed | Century run, 100-year samples | Scaled decade run, 10-year samples | Same decade run, 100-year samples | Short observed spans still alive at 1000 |
|---|---:|---:|---:|---:|
| 20261118 | 158 | 402 | 228 | 22 |
| 1 | 166 | 394 | 234 | 32 |
| 2 | 149 | 297 | 193 | 26 |
| 3 | 149 | 314 | 212 | 29 |

The mean falls from 351.75 to 216.75 when viewed every century, still
above 155.5. The coarse comparison starts at 100 and hides early churn too.
These are checkpoint losses, not a causal decomposition. The 183–276
“short lives” include right-censored lives and the century arm's zero follows
from adding one full step to each observed span. The finer simulation
changes the world as well as how often we observe it.

## 6. Answers

### The seven questions in the seventh reading

1. **Whose lasting effect?** Seed 9 in §5 breaks the rule for an immutable
   history. If a storm alone deserves a scar, a later assault cannot take
   it away. In the repaired century model the choice conserves one trade
   shock, so I would keep the repair pending R8. Which later acts merit a
   second distinct scar is a modelling choice. Replay just this pair, fixing
   the 1453 prefix and accepting a distinct later marginal loss only on a
   completed harmful act.
2. **Where does a raid lie?** Keep the entry. [Pages](../../../src/map_maker/history/pipeline/pages.py#L738)
   and the [finder](../../../src/map_maker/history/adapters/index.py#L268)
   use event location for proximity and text. The fort remains a participant
   and the draft's encounter. [Spared](../../../src/map_maker/history/pipeline/wards.py#L330)
   uses the protected town's own coordinates. A fort-centred geographic query
   can lose the raid, even though its participant link survives. Test a route
   whose entry, fort and spared target are farther apart than the query
   radius. Expect one entry hit and separate participant and cause links.
   Add a labelled encounter location only if the rehearsal needs that search.
3. **Break the closing rule.** Keep the owner's closing convention. Reject
   “all rows without a day” as its implementation. A year-only authored ward
   from 300 is active in 300 under [wards](../../../src/map_maker/history/pipeline/wards.py#L21).
   Hiding it from a day observer while applying its intervention is inconsistent.
   Conversely Derirwick's uncaused state dated 2612 would be visible by 2613,
   long before 2700. [holds_at](../../../src/map_maker/history/domain/knowledge.py#L894)
   filters on `after` then sorts dayless rows first. A filter alone cannot
   repair ordering. Test an exact transfer and a closing SET for the same
   subject in one year, plus an authored start. Use effective dates before
   coarsening the display. See §8 for the unresolved policy boundary.
4. **Unrest.** Its trigger is separate, its severity draw is shared.
   [scar_shock](../../../src/map_maker/history/pipeline/towns.py#L431) is town
   and century keyed. [Plunder](../../../src/map_maker/history/pipeline/plunder.py#L212)
   attaches the same lasting share to both events. Town growth applies the
   boolean shock once. [People](../../../src/map_maker/history/application/people.py#L118)
   halves each damage share and multiplies survival, as the seed 9 record
   illustrates. Respect diminishing scars, but assigning full weight to the
   largest retroactively can rewrite an earlier small loss. Try two 40 %
   scars (0.8 × 0.9 = 0.72 survival), then 10 % followed by 60 % and reverse
   them. Count distinct completed causes chronologically or charge only the
   increment in a cumulative loss function. Keep temporary blows separate.
5. **Inherited course.** [The region adapter](../../../src/map_maker/terrain/adapters/planet_region.py)
   can carve a known drawn course. A parent crossing is an imported budget
   with a possibly displaced head, unknown downstream connection and an
   entry wall. A straight walk can meet a fixed cell or merge with another
   course before its intended exit. [N16](2026-12-20-development-review-sixth-reading.md#n16--separate-the-three-drainage-problems)
   can reject an infeasible vertical profile. It cannot find the correct
   valley or allocate the load. Compare just the 85.2 km² entry with a
   warped path and a free route on identical ground, requiring the named
   downstream reach, volume balance, descending links and neighbouring
   tributary survival. Warping remains a hypothesis.
6. **Loose readers.** [Faith](../../../src/map_maker/history/pipeline/faith.py#L450)
   tests infinity where the setting asks how far. [Markets](../../../src/map_maker/history/pipeline/markets.py#L434)
   deliberately has two radii, 10 h and 60 h. The first is strict, while
   `served_all` accepts any finite owner and feeds freight demand. I would
   compare faith distance to its own limit and market distance to 60 h,
   independently of kingdom ownership. The comments support that reading.
   Whether the extra settlement fringe is desirable is unmeasured. Try paths
   just below, exactly on and one costly edge beyond each limit. Trace every
   consumer of the owner array before changing it. Separate model changes.
7. **What is safe now?** Keep 1a and 1b with the small spacing follow-up.
   1c is safe only as a complete reference change with an injective site
   mapping. The [stronghold](../../../src/map_maker/history/pipeline/strongholds.py#L286)
   still uses a coarse cell plus build year. A spared event with a cause
   hashes the cell and cause, omitting the target. Exercise two sites in one
   public cell, the same attacking cause, a deserted node and a resettlement.
   Require distinct simultaneous sites and continuity through the gap. A
   numerical solver change in this comparison would obscure the evidence.

### The six open problems in the decisions note

| Problem | Answer and evidence | Remaining doubt and smallest decisive check |
|---|---|---|
| 1. Joins | Solve a single directed network with exact per-edge transfers. Two 62-cell tests pass for a fixed union, §7. | Boundary supply remains conditional. Shift a four-sheet request across the same confluence and compare the identical interior against a larger independent reference. |
| 2. Margin | The mismatches move to disjoint sets of ranks. Imported water does not account for the new flat mismatches, §7. | Trace the upstream branches of the two named ranks with the same parent and a moved rim. |
| 3. Rerun | The answer is already nonzero for four ward families, §5. | Run a positive exposure for each zero arm and a cutoff inside a siege. Check every reader as well as storage. |
| 4. Derirwick | An ownership fact has no explanatory event. The page has no causal link to follow. | Count the winning and losing claims on node 2134079 in a replay of 2700 to decide whether there was a qualifying unrecorded taking. |
| 5. Raid order | Outcome dependence survives the key repair, §2. | Freeze the opening registry, then change only blame reduction, then both. Reverse and shuffle jobs in each arm. Compare claims, forts, drafts, outcomes and dates. |
| 6. Strict reach | Second seed confirms direction for conquests, weakens magnitude, contradicts unrest stability. | Inspect the first divergent frontier and normalise by exposures on these two builds before spending another full run. Two pairs cannot estimate a general spread. |

**Derirwick in detail.** The stored ownership changes to Sosun on day 295
of 2414 with `event-r7kt34jnvf48`. Node 2134079 is still held by
`kingdom-pgnxex7w67w4` at 2600 and by Wond, `kingdom-b4qgkzbxth56`, at
2700. The latter folder's `facts.jsonl:4097` has `by=null`, precision
century, year 2612. No event in that century names Wond or this town.
[The writer](../../../src/map_maker/history/pipeline/state_facts.py#L305)
tries a new kingdom, a matching taking and the former kingdom's end.
[Dating](../../../src/map_maker/history/pipeline/dating.py#L581) can fall back
to a subject-based placement. The fact is real within the generated
record. The apparent year is no evidence for a conquest. Of town ownership
SETs in 2700, 6,060 have no cause and century precision, another 19 no
cause and day precision. Show “held by Wond by the close of 2700, cause
unrecorded” on the timeline, retaining the preceding known state. Do not
invent a battle or label every null cause a bug.

## 7. Hard problem A — water that repeats across a join

### The margin moves the cut

At flat L3, widening 1.75 → 2.25 removes all 29 former mismatches and creates
38 others. At rank 236926929582 the two totals go from 17.2132 / 17.7609 to
19.9967 / 21.0672 km² runoff equivalent, straddling 20. The receiver on
each new mismatch is unchanged across pads. Separately accumulating entry
water, local sources routed by both, and local sources routed by only one
placement explains **all 38** by that last term alone. The maximum difference
is 1.07049 km². At an old mismatch, rank 236934687514, the new totals
83.52 / 38.88 both pass while their imported contributions are 64.56 / 16.67.
Membership can improve just as amounts get worse.

On the control, 1.25 → 1.75 loses all 129 and gains 139. Six new mismatches
change their own receiver across pads. At rank 236889052265 the new totals
are about 41.31 / 0.0009 km². Of the 139, the largest absolute term is
exclusive local ground on 114, entry water on six and rerouting of common
ground on 19. Terms can cancel and these are cells along streams, not
independent watersheds.

**Controlled removal of seals.** I recaptured both wider pairs from v70,
leaving entry walls on. Ranks, ground, walls and inflow arrays match the
recorded sealed counterparts. Removing seals changed 577 / 184 receivers
on the flat and 237 / 0 on the control. **Exactly the same 38 and 139 ranks
disagree**, with the same attribution counts. Seals are active but unnecessary
for either reversal. A larger disc replaces one exclusive crescent with
another, moves entry crossings, can change the spill that wins on shared
ground and can bring one side across a threshold first. Even a monotone
increase in both totals need not give monotone agreement. Do not prescribe
a bigger margin as the join algorithm.

### Repeating the splice and breaking the cycle

I reconstructed the midpoint from the stored centres and used projected
half-open ownership. I accumulated from leaves forward, independently of
the earlier outlet-back traversal. Counts below compare visible owner
cells against the splice. The final column is the earlier wet threshold
comparison before repairing cycles.

| Pair and halo | Original major cells | Over 2 % off | Membership differences |
|---|---:|---:|---:|
| Flat 62 | 5,387 | 1,773 | 727 |
| Flat 160 | 5,535 | 1,829 | 126 |
| Flat 320 | 5,409 | 1,183 | 0 |
| Control 62 | 5,715 | 2,159 | 788 |
| Control 160 | 6,601 | 2,078 | 95 |
| Control 320 | 6,770 | 1,720 | 99 |

The “218,168” control result counts cells in **or feeding** a cycle. After
peeling donors, two remain at y ≈ 11.65 km, outside the ±5 km squares.
Changing one successor to the neighbour's alternative produced another
two-cycle. A node removed by donor peeling may still drain into the cycle.

For a diagnostic repair I allowed either recorded successor in the overlap.
From terminals, run reverse shortest paths with cost 1 per owner edge and
N+1 per alternate on N nodes. Use the owner edge if it attains the best
distance, else the alternate. The cost minimises deviations **along a path**,
not the number of edited edges overall. Positive cost makes the distance
strictly decrease. Every node must reach a legal terminal. On the finite
control union this changed 1,625 edges, none visible, and removed the cycle.
After rerouting and recalculating the network, 52 visible memberships differ
from owners. It is not a physically justified spill rule. The experiment
counts exits from the outside of the two discs as boundary exports. At 62
there were 142 / 116 such non-outlet edges, all with real receiver ranks,
none inside the squares.

### A mechanism for exact repetition

**One owner for geometry, one result per directed edge.** Use a fixed
partition of level-grid ranks, including deterministic corner ownership.
Use the halo for terrain and candidate neighbours only. Start at the tested
nominal 62 (512-cell side in the sheet script, about 0.60M cells per disc).
The script defines halo using 10 km / 512 while the saved cell spacing is
19.03 m. Budget by metres and actual cells in the app.

1. **Agree on drainage before accumulating.** Build a single graph over
   owned cells. For unresolved flats and depressions exchange boundary
   components and lowest saddle edges, including permitted lake outlets.
   A local minimum spanning forest on undirected edges weighted by the
   higher endpoint elevation preserves minimax spill heights. For any cut
   along its tree path the removed alternative cannot lower that maximum.
   Keep the subtree connecting boundary and outlet terminals, compress
   degree-two runs with their maximum and a stable edge witness, and retain
   local paths for expansion. Combine across boundaries with the real
   cross-edges. Solve minimum spill to legal outlets, then expand locally.
   Exclude forbidden crossings. Directed authored constraints need their
   own explicit edges and feasibility check, outside the undirected proof.
2. **Prove termination.** On the resulting filled surface choose a
   descending admissible neighbour by one slope and rank rule. On equal
   flats compute distance to a lower exit across the entire connected flat.
   Require every edge to decrease (filled height, flat distance)
   lexicographically. Break equal choices by stable rank. A closed lake
   must be an explicit terminal or have a spill. A component with no
   admissible exit is unresolved. Expand its dependency region or fail
   visibly. Never turn the edge of a requested viewport into a drain.
3. **Own the sources once.** Each cell contributes physical area and
   runoff-weighted area once. An internal crossing sends its donor's
   contribution once, with the donor and receiver ranks. It never adds
   another parent entry. At a fixed outer hydrological boundary, account
   for the upstream region represented by each parent contribution and
   subtract any overlap with explicit local sources in the same units.
   Use disjoint upstream source sets or expand the region. A nearest
   parent and its full accumulated load are insufficient. Balance input
   against outlet, storage and exported loads, with explicit loss terms
   where applicable.
4. **Preserve arithmetic order.** A sheet can precompute all cells
   independent of incoming crossings. Retain the remaining downstream
   paths and their fixed side contributions. A receiver becomes ready
   only after every donor is final. Add local source then individual
   donors in ascending world rank, separately for both areas. Convert
   with the same runoff mean. A path may leave and re-enter a sheet.
   Readiness is per edge, never a topological sort of whole sheets.
5. **Draw once.** Resolve wet, dry, authored and stop flags globally from
   those results. At a confluence use the same donor and tie rule for
   width, tangent and continuation. Store the segment keyed by its donor,
   with control points in world coordinates and a common boundary sample.
   Each sheet clips the same segment, including strokes entering from
   outside. Use the same input identity, level, algorithm and fixed
   partition on either side. Request order and cache contents cannot
   participate in identity.

**What ran.** At halo 62 the two unions had 546 / 532 crossing edges.
166 / 183 lead to another crossing before a terminal. Summarising a sheet
by total loads at its exits conserves mass to rounding, but changes 2,549 /
3,507 float values relative to a cell traversal. Integer test loads matched
exactly after quantisation, which would change the model. The simpler
solution is the ordered donor sum above.

| Pair at 62 | Cells dependent on crossings | Visible drawn cells after accumulation | Drawn crossings inside squares | Original crossings to undrawn receivers / new breaks on ordinary land |
|---|---:|---:|---:|---:|
| Flat | 10,398 of 1,032,213 | 5,302 | 5 | 2 → 0 |
| Control | 8,683 of 1,032,145 | 6,097 | 5 | 1 → 0 |

Two sheet queues started in either order and one monolithic queue gave
identical bytes for both accumulated arrays. The recalculated masks also
agree. The largest relative balance discrepancy at 62 was 6.3e−15 or less.
The same byte test passed at 320 after the control repair. The queue
experiment peaked at 1.22 GiB across all four cases, excluding tile and
relief creation. **Conditional result.** It uses the owner's recorded
sources per cell and fixed candidate graph. It conserves those supplied
loads. It cannot certify their physical completeness, global spill
summaries, authored reaches or rendered curves. It is possible to repeat
the wrong river exactly.

**Smallest next experiment when geography resumes.** Build a 2×2 fixed
fixture with a flat crossing a corner, two competing remote outlets, a
returning tributary, an imported main stem and a dry branch. Use a single
larger-domain flood as oracle with the same external loads. Reverse the
lower remote outlet without changing any local halo cells. Compare
per-rank receiver, area, Q, dry flag and clipped segment bytes in four
request orders, cold and warm, then on these v70 sites. Require no
unaccounted sources, cycles, broken crossings or order differences.
Measure peak, number of summaries fetched and cold latency against the
existing window. Reject the design if ordinary requests require building
the level globally. A fixed halo alone cannot distinguish the two remote
outlets. Only the summaries or a deliberately fixed hydrological boundary
can bound the work without relying on what happened to be open.

## 8. Hard problem B — a dated century that can be replayed

A rerun from the preceding snapshot is a useful **control**, not yet a safe
way to continue play. The failures in §5 have different causes. Whole-century
ward masks affect earlier targets. A single sack and its effect are allocated
before dates. Duration and cause constraints move other events. Ownership
and offices follow closing state. Residents interpolate towards an endpoint
that can change. Keeping old rows after computing a new century can leave
an impossible closing state or a reference to a deleted cause.

### The smallest gate

Use the stored 200 snapshot, same scenario, seeds and schedules, P at the
end of 299, and the one-town raid-only ward from 300. First replay without
a change and require byte equality. Then require an unchanged raid and
sack in 299, an applicable intervention in 300, and a consistent closing
state. Add the two storm pairs, a siege spanning P, a ward covering only
occupation, an exact office change, a multi-year trouble and a closing
abandonment. Each test needs a control showing the relevant harm, plus
a real downstream difference where the intervention can act. An inert
replay would pass a prefix comparison.

Count deleted, inserted, redated, payload-edited and retargeted rows by
rule. Use IDs for entities and events, canonical multisets for facts,
and compare ordered effects, links and fate notes. Run two views of the
gate. Preserve every committed raw row through P. Also compare what an
observer could read then, including knowledge, export, resident results,
places, indexes and the leak check. Check the same instant at day precision,
the last day, year-only and next day. Preserve uncertainty in displayed
dates. Check endpoint state against a fold of committed actions, with no
orphan causes or backwards dependencies.

### What LW-R8 must contain

- **Separate a proposal from a committed act.** Keep century-scale pressure,
  political candidates and planned paths. A proposal may use a forecast.
  Materialise effects, prizes, blame and office facts only in effective
  order. Tie-break simultaneous claims by a stable rule. A later proposal
  cannot change an earlier winner. Avoid giving an ongoing raid a mutable
  outcome on its start row. Either record the outcome at resolution as a
  consequence or commit that outcome at start and disallow subsequent
  changes to it. The former supports intervention during the raid.
- **Resume real state.** Fold the unchanged prefix from the previous
  snapshot. Carry continuing armies, paths, phases, elapsed time, consumed
  prizes, years of trouble, active protections, committed losses and
  referenced identities. Preserve past random choices by causal identity.
  Resolve only the suffix. A ward on the final assault consumes the three
  days. A ward on a later occupation cannot undo a completed assault.
  Raids continue to the next eligible prize. Never clamp a past act to
  tomorrow to hide a dependency error.
- **Give effects stable owners.** A completed storm keeps its own act key
  and earned loss even if another sack appears or disappears. Merge only
  two descriptions of the same act. Reduce simultaneous claims before
  emitting rows. Apply diminishing marginal scars to distinct acts, keep
  unrest's trigger explicit and separate lasting and temporary components.
  Decide whether trade and residents use the same cumulative loss curve.
  Record no spurious second loss just because two rules described it.
- **Use effective time for state.** Explicitly dated actions take effect
  when committed. A closing state for Y is available after its last day,
  or in a completed year-Y summary. Represent an uncaused snapshot change
  at its actual close, not at a hash-selected narrative year. Preserve
  dated authored starts. Pair END and SET at the same effective instant.
  Test a mixed exact and closing transition before deciding whether a
  writer convention and one shared comparison suffice. Round a displayed
  century up with `century_of`, and check the formatter and export validator
  together so a label cannot imply knowledge of a future outcome.
- **Freeze the past that play used.** Recalculate future population from
  the already committed level at P. No future shock may alter prior people
  or residence. Rematerialise a new derived branch or build from immutable
  inputs. The previous build is evidence and stays read-only. Initially a
  small ordered list of committed actions and open phases suffices. Measure
  recomputation before adding another cache or persistence mechanism.

**Challenge to the finer-step conclusion.** Keep a century as the political
decision interval. Step to the next dated action, expiry or intervention
inside it. A decade view can sample that schedule without calling
[kingdom selection](../../../src/map_maker/history/pipeline/kingdoms.py#L177),
[marches](../../../src/map_maker/history/pipeline/marches.py#L462) and falls
ten times. First require one traversal, ten reads and arbitrary day reads
of a no-intervention schedule to yield identical committed rows and close.
Then allow one mid-interval shock, with no extra political redraw until
its specified decision point. This tests finer **resolution of play**.
A genuinely finer political model would need persistence and transition
rules of its own. The current results neither validate that model nor rule
it out. Four seconds per 3.2M replay remains an estimate.

## 9. Order I defend

| Order | Work and boundary | Acceptance before moving on |
|---|---|---|
| 0 | Separate spacing correction and two-link fixtures. Preserve the current default baseline. | Selector rotation and duplicate tests pass. Explain any default movement. Keep the two storm witnesses as R8 failures. |
| 1 | Town key and all dependent references as one coherent change. Use [N1's site position](2026-12-18-development-review-third-reading.md#n1-a-towns-key-is-its-mesh-node), never an array index. Keep a stronghold's build epoch. | Same public cell, distinct site keys. Resettlement restores the same town and its notes show abandonment and rebuilding. Cover stronghold producers, lookup, state and step, spared assault and deserted nodes, authored scenarios, examples and schemas as applicable. No stale references. Compare non-key arrays before changing numerics. |
| 2 | Factorisation with the corrected flood description. Keep reach behaviour fixed. | Tiny dense oracle, disconnected and isolated nodes, symmetry, pivot slack, residual, verified permutations and both ranges. Compare repeated 800k history bytes across actual runtime variants. Measure two factors and eviction on 3.2M against the proposed incremental budget. |
| 3 | History ground digest and exact build binding for maps in one verification matrix, separate changes. The mask fix can land earlier. | Exercise all ten joins including the reference harness. A history-equivalent ocean-height edit may pass history. Keep real coast distance, sea climate, geometry, radius and derivation identity. Refuse v32/v70 mismatch, foreign and bare masks through region and view, overlays and reader caches as appropriate. No dependency from terrain to history. |
| 4 | Matched parent study on main seed, provisional v70 pin. | Predeclare predictions, use same rules and runtime, compare first divergence, include the former 2100 failure and finish 3000. No new seed election, relief or format freeze. |
| Alongside | Trial campaign, LW-G0 visibility and century label, first LW-G3 without tellings. Design the small prefix tests now. | Derirwick shows the unexplained transfer honestly. Day, close, next-year, mixed-precision and leak checks pass. Trial data remains disposable. |
| Before real play | Strict reach separately, raid claim order, dated R8 and diminishing scars. | Attribute unrest, pass the prefix and positive-change gates, then regenerate the selected history on the final rules. |
| Geography resumes | First the small joint routing oracle, then cache and halo cost, then course alternatives. | Meet §7 including crossing geometry. Wider margins and warped paths compete on the same fixtures. No threshold relaxation. |

Do not combine a new solver, reach policy and town keys into one baseline.
Use the scarce large run for the combined verified tree after focused
comparisons. The paired history and map checks share inputs but answer
different questions. Keep the plan's existing batch and test rules.

## 10. Questions for Fable and Opus

**Fable**

1. In seed 30 what identity should a player retain for the 1267 act after
   protecting against the 1280 raid? Can a single ordinary town-century
   sack key express that without aliasing?
2. Can the writer distinguish every closing inference from every dated
   action without a new field? Try Derirwick, an authored year start and
   an exact and closing transfer for the same subject.
3. Which source owns the runoff already represented by a parent entry
   once the receiving sheet's upstream neighbour is explicit? Give a
   balance for one returning stream and one closed lake.
4. Is second-seed unrest driven by exposure, changed capitals or a change
   in the draw population? Which denominator should trigger investigation?

**Opus**

1. Try to break ordered donor accumulation on a four-way flat, including
   an authored constraint and a dry stream. Measure summaries fetched,
   resident bytes and visible edge equality.
2. Minimise the seven changed conquest facts to one town and one action.
   Does freezing the prefix alone leave an inconsistent successor or court?
3. Measure the live factor cache at range replacement and verify the
   actual compiler target and numerical library dispatch in each arm.

## 11. Decisions left to the owner

None blocks the site change. The fourteen decisions remain in force. Two
choices affect later play. My defaults are to count a distinct later harm
at diminishing weight in chronological order, and to let players intervene
in unresolved phases of an ongoing campaign. A largest-first formula can
instead be evaluated cumulatively, charging only its incremental loss.
Choose between those curves on two unequal scars. For the trial, judge
whether “known by the close, cause unrecorded” answers the question about
Derirwick or whether unexplained peaceful transfers deserve their own
generated event. Evidence does not warrant assigning a particular war.

## 12. Reproduction and limits

All new scripts and measurements are local, ignored by Git, under
`artifacts/research-notes/review-eighth-2026-12-20/`. The neighbouring
`review-seventh-2026-12-20/` supplied `impl`, `solver`, `reach`, `water`,
`present` and the rehearsal. Solver kernels and recordings also come from
the fifth and third rounds. The water replay uses the fourth-round centre.
Do not overwrite the existing builds. For fresh outputs copy the new
scripts into a new sibling folder and point `$r` at that copy. The scripts use the repository root as
working directory. Run one command at a time after checking available
memory. The following PowerShell helper shows the guard and bounds used.

~~~powershell
$p = '.\.venv\Scripts\python.exe'
$r = 'artifacts/research-notes/review-eighth-2026-12-20'
function Invoke-ReadingCheck($name, $minutes, $gib) {
    & $p tools/heavy.py --timeout $minutes --memory $gib -- $p "$r/$name.py" @args
}
Invoke-ReadingCheck second 6 4 base
Invoke-ReadingCheck second 6 4 strict
Invoke-ReadingCheck tally 2 2
Invoke-ReadingCheck factor 2 4
Invoke-ReadingCheck paired 2 4
Invoke-ReadingCheck ways 3 2
Invoke-ReadingCheck prefix 3 2
Invoke-ReadingCheck wide 3 2
Invoke-ReadingCheck witness 2 2
Invoke-ReadingCheck cadence 5 2
Invoke-ReadingCheck flow8 3 4
Invoke-ReadingCheck ports 3 4
Invoke-ReadingCheck repair 2 4
Invoke-ReadingCheck exact 2 4
Invoke-ReadingCheck extra 2 2
Invoke-ReadingCheck unseal 4 6 l3 2.25
Invoke-ReadingCheck unseal 3 6 t3 1.75
Invoke-ReadingCheck ablate 2 2
& $p tools/heavy.py --timeout 2 --memory 3 -- $p -m pytest -q -p no:cacheprovider tests/test_history_raid_identity.py tests/test_history_wards.py tests/test_history_wars.py
~~~

`numbers.txt`, `factor.txt`, `paired.txt`, `ways.txt`, `prefix.txt`, `wide.txt`,
`witness.txt`, `results.jsonl`, `flow.txt`, `pad.jsonl` and `matched.txt`
hold the checks. The two new 800k histories peaked at 1.63 GiB each.
The seal controls peaked at 3.77 and 3.29 GiB. A cold first capture nearly
used its four-minute bound. The focused run passed 50 tests. I audited
the three saved trees and five solver logs, reran the numerical pipeline
on one runtime, and used saved window fields for the join experiments.
I did not rebuild all historical trees, run the full suite, prove the
ultimate outlet on the whole planet or test a production campaign UI.
The two-seed comparison uses v68, the water and Derirwick checks v70.
No production implementation or new relief was made.
